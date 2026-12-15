"""Faz 5 Adım 5.4b rapor üretimi: models/yerlesim_<sehir>_<is_turu>.json -> reports/model-faz5-yerlesim.md.
Hiçbir sayı elle yazılmaz; hepsi JSON'dan (koddan) gelir. Rapor yalnızca market modeli bölümünü ve ertelenen üç iş türü için tek satırlık durumu içerir.
Raporda mutlak yol, işletme adı, ciro/satış tahmini, nedensel dil ve 'başarılı' ifadesi yoktur (testle sabitlenir)."""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import yerlesim as ym
import yerlesim_isik as yi

ISIM = {"market": "Market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}
ERTELENEN_DURUM = "yalnızca endeks, yerleşim modeli yok (ertelendi; ikinci kaynak protokolü: `tasks/faz5-yeniden-degerlendirme.md`)"
AD_TR = {"istanbul": "İstanbul", "sakarya": "Sakarya"}
TUR_AD = {"lojistik": "lojistik regresyon", "agac": "ağaç (gradyan artırma)"}
FORM_AD = {"indirim": "indirim", "supermarket": "süpermarket", "mahalle_market": "mahalle market"}
MAKUL = ("Bu bir makullük testidir, kanıt değildir; vekil etiket (mevcut işletme konumu) iyi yer demek değildir. "
         "Ciro, satış veya talep tahmini değildir.")
ZORUNLU = {
    3: "İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı.",
    5: "5.4a kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması yoktur.",
}


def tr(x, nd=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "-"
    return f"{x:.{nd}f}".replace(".", ",")


def yuz(x, nd=1):
    if x is None:
        return "-"
    return "%" + f"{100 * x:.{nd}f}".replace(".", ",")


def bin_(n):
    return f"{int(n):,}".replace(",", ".")


def ar(a, nd=3):
    """Aralık metni '[p2,5; p97,5]'."""
    if not a or a.get("n", 0) == 0:
        return "-"
    return f"[{tr(a['p2_5'], nd)}; {tr(a['p97_5'], nd)}]"


def isr(x, nd=3):
    """İşaretli sayı (+0,004 / -0,006)."""
    if x is None:
        return "-"
    return ("+" if x >= 0 else "-") + f"{abs(x):.{nd}f}".replace(".", ",")


def tablo(baslik, satirlar):
    out = ["| " + " | ".join(baslik) + " |", "|" + "|".join("---" for _ in baslik) + "|"]
    for s in satirlar:
        out.append("| " + " | ".join(str(x) for x in s) + " |")
    return out


def isim(t):
    return ISIM.get(t, t.replace("_", " ").capitalize())


def _ayar_metni(sec, tur):
    if tur == "lojistik":
        return f"C = {tr(sec['loj_ayar']['C'], 2)}"
    a = sec["agac_ayar"]
    return f"öğrenme hızı {tr(a['ogrenme_hizi'], 2)}, yaprak ≤ {a['yaprak']}, en az örnek {a['min_ornek']}"


def iyelik_eki(n):
    """Sayıdan sonra gelen 3. tekil iyelik ekinin (-ı/-i/-u/-ü/-sı/-si/-su/-sü) okunuşa göre biçimi: 656 -> "sı" (altı), 1.808 -> "i" (sekiz), 3.875 -> "i" (beş)."""
    n = abs(int(n))
    if n == 0:
        return "ı"      # sıfır
    if n % 1_000_000 == 0:
        return "u"      # milyon
    if n % 1000 == 0:
        return "i"      # bin
    if n % 100 == 0:
        return "ü"      # yüz
    if n % 10 == 0:
        return {1: "u", 2: "si", 3: "u", 4: "ı", 5: "si", 6: "ı", 7: "i", 8: "i", 9: "ı"}[(n // 10) % 10]   # on, yirmi, otuz, kırk, elli, altmış, yetmiş, seksen, doksan
    return {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}[n % 10]


def sayi_yerlik(n):
    """'10'unda', '8'inde' biçimi (iyelik + bulunma eki, sayının okunuşuna göre)."""
    ek = iyelik_eki(n)
    yer = {"i": "inde", "ı": "ında", "u": "unda", "ü": "ünde", "si": "sinde", "sı": "sında", "su": "sunda", "sü": "sünde"}[ek]
    return f"{bin_(n)}'{yer}"


def sayi_iyelik(n):
    """'656'sı' biçimi (binlik noktalı)."""
    return f"{bin_(n)}'{iyelik_eki(n)}"


def _desen_adi(d):
    if d["negatif_kat"] == d["kat_sayisi"]:
        return "negatif"
    if d["pozitif_kat"] == d["kat_sayisi"]:
        return "pozitif"
    return "karışık"


def desen_metni(d, aralik=True):
    """Tanımlayıcı: 'negatif (5/5 katlama[; bootstrap aralığı 0'ı içeriyor])'."""
    ad = _desen_adi(d)
    if ad == "negatif":
        sayi = f"{d['negatif_kat']}/{d['kat_sayisi']} katlama"
    elif ad == "pozitif":
        sayi = f"{d['pozitif_kat']}/{d['kat_sayisi']} katlama"
    else:
        sayi = f"{d['negatif_kat']} negatif, {d['pozitif_kat']} pozitif katlama"
    ek = "; bootstrap aralığı 0'ı içeriyor" if (aralik and d["sifir_icinde"]) else ""
    return f"{ad} ({sayi}{ek})"


def isik_desenleri(isk):
    """Analiz 1-5 modellerinde `isik` katsayı deseni (anahtar -> yi.isaret_deseni)."""
    return {k: yi.isaret_deseni(m, 0) for k, m in isk["modeller"].items()}


def isik_ozet_cumleleri(isk):
    """Özet için en çok iki cümle (tanımlayıcı)."""
    d = isik_desenleri(isk)
    c1 = (f"Ek inceleme (keşifsel, sonuçtan sonra; Bölüm 13): `isik` katsayısı yalnızca `isik` içeren modelde {desen_metni(d['1_tek'])}, `nufus` eklenince {desen_metni(d['2_nufus'])}, "
          f"düzeltilmiş `poi` eklenince {desen_metni(d['3_poi'])}, `nufus` ve `poi` birlikte eklenince {desen_metni(d['4_tam'])}.")
    c2 = "Neden: bilinmiyor; bu bir neden açıklaması değildir ve ana model, skorlar ve eşik kararları değişmedi."
    return [c1, c2]


def _hipotezler(isk):
    d = isik_desenleri(isk)
    a1, a2, a3, a4 = (_desen_adi(d[k]) for k in ("1_tek", "2_nufus", "3_poi", "4_tam"))
    sp = isk["spearman"]
    rho = [abs(v) for v in sp.values()]
    out = []
    if a1 == "pozitif" and a4 == "negatif":
        out.append(f"**Hipotez (sınanmadı):** `isik`, `nufus` ve `poi` arasındaki yüksek sıra ilişkisi (Spearman mutlak değer {tr(min(rho), 2)}-{tr(max(rho), 2)}) altında, `isik`'in diğer ikisi "
                   "hesaba katıldıktan sonra kalan bilgisinin işareti, tek değişkenli ilişkinin işaretinden farklı olabilir. Bu raporda sınanmadı (kısmi ilişki ya da ortak doğrusallık tanısı yapılmadı).")
        if a2 != "negatif" and a3 != "negatif":
            out.append("**Hipotez (sınanmadı):** Ters işaretin yalnızca `nufus` ve `poi` birlikte modelde iken görülmesi, iki kontrolün birlikte `isik` ile ilişkili bilgiyi taşıdığıyla uyumlu "
                       "olabilir; bu ayrıca sınanmadı (kontrol sırası ve alt kümeleri bu incelemenin kapsamı dışındadır).")
    if not out:
        out.append("Bu desen için önceden yazılmış bir hipotez yoktur; hipotez yazılmadı.")
    return out


def isik_bolumu(s, ad, NOT):
    """Bölüm 13: gece ışığı katsayısı ek incelemesi (keşifsel, sonuçtan sonra). Tüm sayılar `isik_inceleme` alanından."""
    isk = s["isik_inceleme"]
    ay = isk["ayar"]
    m = s["meta"]
    ana = s["ana"]
    cv = ana["cv"]["katlamalar"]
    adlar = [o["ad"] for o in s["ozellikler"]["ana"]]
    j_isik = adlar.index(yi.ISIK) if yi.ISIK in adlar else None
    L = ["## 13. Ek inceleme: gece ışığı (`isik`) katsayısının işareti (keşifsel, sonuçtan sonra)\n"]
    L.append("**Etiket: keşifsel inceleme; 5.4b sonuçları görüldükten sonra yapıldı.** Kullanıcı kararıyla (karar 39) ve analizler çalıştırılmadan önce sabitlenen görev dosyasıyla "
             "(`tasks/faz5-yerlesim-b-isik.md`, commit 015354c, 2026-12-15) yapıldı. 5.4b sonuç dosyaları 4c97882 ile commit edilmişti; bu inceleme ondan sonra yapıldı. "
             "Ana model, skorlar, eşik kararları, endeks, ağırlıklar ve profil işaretleri değişmedi; model yeniden eğitilmedi. "
             "Bulgular tanımlayıcıdır, neden açıklaması değildir. Görev dosyasındaki 7 analizin hepsi raporlanmıştır.\n")
    L.append(f"**Komut (yalnızca ek inceleme; model yeniden eğitilmez, yalnızca `isik_inceleme` alanını yazar):** `python tools/yerlesim_calistir.py --sehir {m['sehir']} --is-turu {m['is_turu']} --asama isik`; "
             "ardından `--asama rapor`. `--asama` verilmeden çalıştırılan komut (hepsi) `isik_inceleme` alanını SİLMEZ: girdi (özellikler, etiket, bloklar, dış katlama) değişmediyse korur, "
             "değiştiyse uyarı verip yeniden hesaplar. Bu sürümün commit kimliği dosyanın içinde yer alamaz; `git log -- reports/model-faz5-yerlesim.md` ile görülür.\n")
    kk56 = [f["isaret"][j_isik]["katsayi"] for f in cv] if j_isik is not None else []
    neg56 = sum(1 for v in kk56 if v < 0)
    pr56 = (cv[0]["isaret"][j_isik]["isaret"] if j_isik is not None else "?")
    L.append(f"**Soru:** {ad} modelinde `isik` katsayısı {neg56}/{len(cv)} katlamada negatif, profil işareti \"{pr56}\" (Bölüm 5.6). İşaret `isik` tek başına da mı negatif, yoksa yalnızca `nufus` (ve `poi`) hesaba katılınca mı?\n")
    L.append(f"**Yöntem:** lojistik regresyon (C = {tr(ay['C'], 0)}, L2), log1p + standartlaştırma (analiz 5'te yalnızca `isik` için log1p yok; `nufus` log1p'li kalır), 5.4b'nin dış katlamaları "
             f"(her katlamada katsayı o katlamanın eğitim verisinden), tüm aday hücreler ({bin_(ay['n_hucre'])} hücre, {bin_(ay['n_pozitif'])} pozitif) üzerinde blok bootstrap "
             f"(çözünürlük {m['blok_res']}, {ay['blok_sayisi']} blok, {bin_(ay['boot_n'])} çekim, geçerli {bin_(ay['boot_gecerli'])}, seed {ay['seed_bootstrap']}, yüzde 95 aralık). "
             "Katsayılar standartlaştırılmış özellik başınadır (log1p'li ölçekte; analiz 5 hariç). 5.4b'de C iç döngüde seçildiği için 5.6'daki katsayılarla küçük farklar olur; "
             "iki değer kümesi yan yana verilmiştir. `nufus`: ana modeldeki `nufus` özelliği; `poi`: düzeltilmiş `poi` (kendi pozitif POI sayımı çıkarılmış).\n")
    # --- 13.1
    nk = ay["dis_kat"]
    L.append("### 13.1 `isik` katsayısı: analiz 1-5\n")
    satir = []
    for k, mm in isk["modeller"].items():
        d = yi.isaret_deseni(mm, 0)
        satir.append([f"{k.split('_')[0]}. {mm['aciklama']}"] + [tr(r[0], 3) for r in mm["kat_katsayi"]]
                     + [f"{d['negatif_kat']}/{d['kat_sayisi']}", tr(d["tum"], 3), ar({"p2_5": d["p2_5"], "p97_5": d["p97_5"], "n": 1})])
    if j_isik is not None:
        kk = [f["isaret"][j_isik]["katsayi"] for f in cv]
        satir.append(["Karşılaştırma: 5.6 ana model (`nufus` + `isik` + `poi`, C iç döngüde seçilir)"] + [tr(v, 3) for v in kk]
                     + [f"{sum(1 for v in kk if v < 0)}/{len(kk)}", "-", "-"])
    L += tablo(["Model"] + [f"Kat {i}" for i in range(nk)] + ["Negatif katlama", "Tüm veri", "Bootstrap aralığı"], satir)
    L.append("")
    fk = [(k, abs(a - b_), a, b_) for k, mm in isk["modeller"].items() if mm.get("tum_katsayi_siki_tol")
          for a, b_ in zip(mm["tum_katsayi"], mm["tum_katsayi_siki_tol"])]
    if fk:
        en = max(fk, key=lambda r: r[1])
        isr_ayni = all((a > 0) == (b_ > 0) for _, _, a, b_ in fk)
        ek4 = isk["modeller"]["4_tam"]
        ek2 = isk["modeller"]["2_nufus"]
        L.append(f"**Çözücü toleransı:** Katsayıların üçüncü ondalığı çözücü toleransına bağlıdır. Tablodaki \"tüm veri\" değerleri scikit-learn varsayılan toleransıyla (1e-4) hesaplandı; "
                 f"aynı veriden sıkı toleransla (tol = {ay.get('tol_siki', yi.TOL_SIKI):g}) hesaplanan değerler biraz farklıdır: örneğin tam modelde `isik` {tr(ek4['tum_katsayi'][0])} (varsayılan) ve {tr(ek4['tum_katsayi_siki_tol'][0])} (sıkı), "
                 f"nüfus kontrollü modelde {tr(ek2['tum_katsayi'][0])} ve {tr(ek2['tum_katsayi_siki_tol'][0])}; tüm katsayılarda en büyük fark {tr(en[1])} (model {en[0].split('_')[0]}). "
                 + ("Tüm katsayılarda işaret aynıdır. " if isr_ayni else "Bazı katsayılarda işaret farklıdır. ")
                 + "Bu nedenle üçüncü ondalığa anlam yüklenmemelidir; bootstrap aralıkları ve katlama katsayıları varsayılan toleransla hesaplandı.\n")
    # --- diğer katsayılar
    L.append("**Aynı modellerde diğer özelliklerin katsayıları (tüm veri; bootstrap aralığı):**\n")
    dk = []
    for k, mm in isk["modeller"].items():
        for j, o in enumerate(mm["ozellikler"]):
            if o == yi.ISIK:
                continue
            dk.append([k.split("_")[0], o, tr(mm["tum_katsayi"][j], 3), ar(mm["bootstrap"][j])])
    L += tablo(["Model", "Özellik", "Katsayı (tüm veri)", "Bootstrap aralığı"], dk)
    L.append("")
    # --- 13.2 grup
    L.append("### 13.2 Nüfusa göre 10 eşit büyüklükte grupta `isik` (analiz 6)\n")
    gr = isk["grup"]["tablo"]
    L += tablo(["Grup", "`nufus` aralığı", "Hücre", "Pozitif", "Pozitif oranı", "`isik` grup içi AUC", "AUC bootstrap aralığı (sonradan eklendi)", "Aralık 0,5'i içeriyor mu", "Yön (nokta)"],
               [[r["grup"], f"{tr(r['nufus_min'], 1)} – {tr(r['nufus_max'], 1)}", bin_(r["n_hucre"]), bin_(r["n_pozitif"]), yuz(r["pozitif_orani"]), tr(r["auc_isik"]),
                 ar(r.get("auc_aralik")) + (f" ({bin_(r['auc_aralik']['n'])}/{bin_(ay['boot_n'])} çekim)" if r.get("auc_aralik") and r["auc_aralik"]["n"] < ay["boot_n"] else ""),
                 "-" if r.get("aralik_0_5_icinde") is None else ("evet" if r["aralik_0_5_icinde"] else "hayır"),
                 ("hesaplanamadı" if r["auc_isik"] is None else ("ters (< 0,5)" if r["ters_yon"] else ("düz (> 0,5)" if r["auc_isik"] > 0.5 else "0,5")))] for r in gr])
    L.append("")
    go = isk["grup"]["ozet"]
    bol = sum(1 for r in gr if r["sinir_bolundu"])
    ic5 = [r["grup"] for r in gr if r.get("aralik_0_5_icinde") is False]
    L.append(f"AUC özeti ({go['auc_hesaplanan']} grup): en küçük {tr(go['en_kucuk'])}, ortanca {tr(go['ortanca'])}, en büyük {tr(go['en_buyuk'])} (grup {go['en_buyuk_grup']}, yalnızca {bin_(go['en_buyuk_grup_pozitif'])} pozitif); "
             f"0,5'in altında {go['ters_yon_grup']} grup, üstünde {go['duz_yon_grup']} grup. Gruplar `nufus` sırasına göre eşit büyüklükte bölünür; eşit `nufus` değerinde sıra hücre dizinine göredir"
             + (f" ({bol} sınırda eşit değer iki gruba bölündü)." if bol else " (hiçbir sınırda eşit değer bölünmedi).")
             + f" Grup içi AUC için %95 blok bootstrap aralığı **değerlendirici isteğiyle sonradan eklendi** (aynı çekimler: {bin_(ay['boot_n'])} çekim, seed {ay['seed_bootstrap']}; bir çekimde grupta pozitif ya da etiketsiz hücre yoksa o çekim o grup için atlanır, "
               "geçerli çekim sayısı 1.000'in altındaysa tabloda yazılıdır). "
             + f"Aralığı 0,5'i içeren grup sayısı {go['aralik_0_5_iceren_grup']}/{go['aralik_hesaplanan_grup']}"
             + (f"; içermeyen gruplar: {', '.join(str(x) for x in ic5)}." if ic5 else ".") + " Düşük `nufus` gruplarında pozitif sayısı azdır.\n")
    # --- 13.3 spearman
    sp = isk["spearman"]
    L.append("### 13.3 `isik`, `nufus`, `poi` arası Spearman (analiz 7; tüm aday hücreler)\n")
    L += tablo(["Çift", "Spearman"], [["`isik` – `nufus`", tr(sp["isik_nufus"])], ["`isik` – `poi`", tr(sp["isik_poi"])], ["`nufus` – `poi`", tr(sp["nufus_poi"])]])
    L.append("")
    # --- 13.4 bulgular
    d = isik_desenleri(isk)
    L.append("### 13.4 Bulgular (tanımlayıcı) ve yorum\n")
    L.append(f"- `isik` katsayısı: yalnızca `isik` modelinde {desen_metni(d['1_tek'])}; `nufus` eklenince {desen_metni(d['2_nufus'])}; düzeltilmiş `poi` eklenince {desen_metni(d['3_poi'])}; "
             f"`nufus` ve `poi` birlikte eklenince {desen_metni(d['4_tam'])}.")
    ayni = [k for k in ("2_nufus", "3_poi", "4_tam") if _desen_adi(d[k]) != _desen_adi(d["1_tek"])]
    L.append("- Tek değişkenli modele göre `isik` işareti " + (", ".join(f"{k.split('_')[0]}. modelde değişiyor" for k in ayni) if ayni else "hiçbir kontrollü modelde değişmiyor") + ".")
    L.append(f"- `isik` log dönüşümsüz: yalnızca `isik` modelinde {desen_metni(d['5a_tek_logsuz'])}; `nufus` kontrollü modelde {desen_metni(d['5b_nufus_logsuz'])} "
             f"(log1p'li karşılıkları: {_desen_adi(d['1_tek'])} ve {_desen_adi(d['2_nufus'])}"
             + (f"; `nufus` kontrollü modelde bootstrap aralığı log1p'li `isik` ile 0'ı {'içeriyor' if d['2_nufus']['sifir_icinde'] else 'içermiyor'}, "
                f"log dönüşümsüz `isik` ile {'içeriyor' if d['5b_nufus_logsuz']['sifir_icinde'] else 'içermiyor'}"
                if d["2_nufus"]["sifir_icinde"] != d["5b_nufus_logsuz"]["sifir_icinde"] else "")
             + ").")
    L.append(f"- Nüfus gruplarında `isik` grup içi AUC'si (nokta değer) {go['auc_hesaplanan']} grubun {sayi_yerlik(go['duz_yon_grup'])} 0,5'in üstünde, {go['ters_yon_grup']} grubunda altında "
             f"(en küçük {tr(go['en_kucuk'])}, en büyük {tr(go['en_buyuk'])}). Ancak bootstrap aralığı 0,5'i içeren grup sayısı {go['aralik_0_5_iceren_grup']}/{go['aralik_hesaplanan_grup']}; "
             f"bu gruplarda AUC'nin 0,5'ten ayrıldığı söylenemez. En büyük değer ({tr(go['en_buyuk'])}) yalnızca {bin_(go['en_buyuk_grup_pozitif'])} pozitifli gruptan (grup {go['en_buyuk_grup']}) gelir.")
    L.append(f"- `isik`, `nufus` ve `poi` arasındaki Spearman değerleri {tr(sp['isik_nufus'], 2)}, {tr(sp['isik_poi'], 2)} ve {tr(sp['nufus_poi'], 2)}.")
    L.append("")
    L.append("**Neden: bilinmiyor.** Bu incelemede işaretin neden değiştiği ayrıştırılmadı; yukarıdakiler yalnızca gözlenen desenlerdir.\n")
    for h in _hipotezler(isk):
        L.append(h + "\n")
    L.append("**Sınırlılıklar (ek inceleme):** Keşifsel ve sonuçtan sonra yapılmıştır; tek bir veri kümesi, tek bir blok bölümü ve tek bir C değeri (1) kullanıldı. Aralıklar yalnızca blok örnekleme "
             "belirsizliğini gösterir. Katsayı işareti özelliklerin dönüşümüne ve modeldeki diğer özelliklere göre değişebilir (analiz 5 yalnızca iki modelde `isik` log dönüşümünü kaldırdı). "
             "Vekil etiket, aday kuralı döngüselliği ve Overture kapsamı sınırlılıkları (Bölüm 11) aynen geçerlidir. `isik` değerinin ölçüm ve hücreye indirgeme sınırlılıkları bu incelemede ele alınmadı. "
             "Ağaç modelinin `isik` kullanımı bu incelemenin konusu değildir.\n")
    if NOT:
        L.append(NOT + "\n")
    return L


def rapor_uret(s):
    """Sonuç sözlüğünden (JSON) rapor metni. s['meta']['is_turu'] yalnızca başlıkta ve etiketlerde kullanılır."""
    m = s["meta"]
    tur = m["is_turu"]
    ad = ISIM.get(tur, tur)
    sehir = AD_TR.get(m["sehir"], m["sehir"])
    kn = m.get("kalite_notu")
    NOT = f"Not ({ad.lower()}): {kn}." if kn else ""
    E = s["esik_tablosu"]
    ana = s["ana"]
    olc = ana["olcutler"]["secilen"]
    tc = s["temel_cizgiler"]
    bt = s["bootstrap"]
    dis = s.get("dis_kontrol") or {}
    L = []

    def not_ekle():
        if NOT:
            L.append(NOT + "\n")

    L.append(f"# Faz 5, Adım 5.4b: vekil etiketli yerleşim modeli, yalnızca {ad.lower()} ({sehir})\n")
    L.append("Üretici: `tools/yerlesim.py`, `tools/yerlesim_calistir.py`, `tools/yerlesim_rapor.py`, `tools/dogrulama.py` (5.4b eklemeleri). "
             "Görev: `tasks/faz5-yerlesim-b.md` (onaylı), dayanak `tasks/faz5-yerlesim.md` 5.4b bölümü, eşikler `tasks/faz5-esikler.md`. "
             f"Overture sürümü {m['overture_surum']}; hücre = H3 çözünürlük 9; sayılar kodla üretildi (`models/yerlesim_{m['sehir']}_{tur}.json`). "
             "Komut: `python tools/yerlesim_calistir.py --sehir " + m["sehir"] + " --is-turu " + tur + "`.\n")
    if dis.get("git_notu"):
        gn = dis["git_notu"].rstrip()
        L.append(f"**Eşik dosyası ve görev sırası:** {gn}{'' if gn.endswith('.') else '.'}\n")
    L.append("**Ne değildir:** " + MAKUL + " Çıktı göreli sıralamadır. Etiketsiz hücre negatif değildir (pozitif-etiketsiz öğrenme).\n")
    L.append("**Zorunlu ifadeler:**\n")
    L.append(f"1. Sonuçlar yalnızca {ad.lower()} içindir; diğer iş türlerine genellenemez.")
    L.append(f"2. {ad} pozitif tanımı kalite eşiğindedir (40/50) ve M4 marka alanı kanıtına dayanır. {ad} sonucunun geçtiği her yerde \"{kn}\" notu taşınır."
             if kn else f"2. {ad} pozitif tanımının kalite durumu için `models/yerlesim_pozitif_*.json` (5.4a) bakılmalıdır; bu çalıştırmada kalite notu yoktur.")
    L.append(f"3. {ZORUNLU[3]}")
    L.append("4. Genişletilmiş model sonuçları yalnızca \"duyarlılık analizi\" başlığıyla (Bölüm 8) verilir; eşik tablosuna, eşik kararına ve final model "
             "seçimine girmez. Ana model bir değeri aşmazken duyarlılık modeli aşarsa \"duyarlılık analizinde fark var\" yazılır.")
    L.append(f"5. {ZORUNLU[5]}")
    L.append("6. `tasks/faz5-yerlesim.md` \"Bilinmeyenler ve sınırlılıklar\" maddelerinin hepsi Bölüm 11'dedir.\n")

    # ---------------- 1. Özet ----------------
    k1, k2, k3 = E[0], E[1], E[2]
    bi = bt["aralik"]
    L.append("## 1. Özet\n")
    L.append(f"Aday hücre {bin_(m['aday'])}; pozitif hücre {bin_(m['pozitif_hucre'])} (π_lab = {yuz(m['pi_lab'])}); etiketsiz hücre {bin_(m['etiketsiz_hucre'])}. "
             f"Final model türü: **{TUR_AD[ana['final_tur']]}** (dış katlamalarda seçilme: lojistik {ana['cv']['tur_sayimi']['lojistik']}, ağaç {ana['cv']['tur_sayimi']['agac']}). "
             f"Dış doğrulama: blok çözünürlüğü {m['blok_res']} ({m['blok_sayisi']['res6']} blok), {m['dis_kat']} katlama. Bu bir makullük testidir.\n")
    L += tablo(["Eşik", "Ölçüt", "Değer (nokta)", "Blok bootstrap aralığı", "Karar"], [
        [1, f"İlk %10 isabeti ≥ {tr(k1['esik'], 2)} (rastgele beklenti {tr(m.get('oran', 0.1), 2)} × 2)", tr(k1["deger"]),
         ar(bi["ana"]["isabet"]), k1["karar"]],
        [2, "Yaya akışı uyumu: Spearman ≥ 0,4", "-", "-", f"{k2['karar']} ({k2['neden']})"],
        [3, "İlk %10 isabeti, yalnızca-nüfus ve yalnızca-merkezilik temel çizgilerinden büyük",
         f"model {tr(k3['deger'])}; nüfus {tr(k3['nufus'])}; merkezilik {tr(k3['merkezilik'])}",
         f"fark (model − nüfus) {ar(bt['fark']['ana_eksi_nufus'])}; fark (model − merkezilik) {ar(bt['fark']['ana_eksi_merkezilik'])}", k3["karar"]]])
    L.append("")
    fn_, fm_ = bt["fark"]["ana_eksi_nufus"], bt["fark"]["ana_eksi_merkezilik"]
    d_n = olc["ilk10_isabet"] - tc["nufus"]["ilk10_isabet"]
    d_m = olc["ilk10_isabet"] - tc["merkezilik"]["ilk10_isabet"]
    pr_n, pr_m = tc["nufus"]["pr_auc"], olc["pr_auc"]
    kt = olc["katlama_isabet"]
    kn_ = tc["nufus"]["katlama_isabet"]
    uste = [i for i in range(len(kt)) if kn_[i] > kt[i]]
    cv0 = ana["cv"]["katlamalar"]
    sifir = lambda f: f["p2_5"] <= 0 <= f["p97_5"]
    L.append("**Eşik tablosunun okunması (\"geçti\" tek başına bir üstünlük ya da kanıt değildir):**\n")
    L.append(f"- **Model ile yalnızca-nüfus ayırt edilemiyor.** İsabet farkı (model − yalnızca-nüfus) {isr(d_n)}; blok bootstrap aralığı {ar(fn_)} "
             + ("ve 0'ı içeriyor. " if sifir(fn_) else "ve 0'ı içermiyor. ")
             + f"Model − yalnızca-merkezilik farkı {isr(d_m)}; aralığı {ar(fm_)} " + ("ve 0'ı içeriyor." if sifir(fm_) else "ve 0'ı içermiyor."))
    L.append(f"- **PR-AUC:** yalnızca-nüfus {tr(pr_n)}, model {tr(pr_m)}; yalnızca-nüfusun PR-AUC'si modelinkinden "
             + ("yüksek." if pr_n > pr_m else ("düşük." if pr_n < pr_m else "eşit.")))
    L.append("- **Katlama içi isabet:** " + (
        f"{len(kt)} dış katlamanın {len(uste)} tanesinde yalnızca-nüfusun katlama içi isabeti modelinkinden yüksek ("
        + "; ".join(f"kat {cv0[i]['kat']}: {tr(kn_[i])} > {tr(kt[i])}" for i in uste) + ")."
        if uste else f"yalnızca-nüfusun katlama içi isabeti hiçbir dış katlamada modelinkinden yüksek değil ({len(kt)} katlama)."))
    og_ = s["ablasyon"]["ozgu"]["ortak_ozgu_fark"]
    ozgu_c = (f"tam − ortak farkı isabette {isr(og_['isabet_tam_eksi_ortak'])}, PR-AUC'de {isr(og_['pr_auc_tam_eksi_ortak'])}"
              if isinstance(og_, dict) else f"tam − ortak farkı {og_}")
    L.append(f"- **Eşik 3'ün nokta değerle geçilmesi iş türüne özgü katkıyı kanıtlamaz.** Kalan özgü bileşen (`poi`) biçimseldir (kendi kategorisinin `poi_10dk` payı "
             f"{yuz(m['kendi_pay'])}); {ozgu_c} (Bölüm 6.1). Eşik 3 geçilmezse iş türüne özgü katkı kanıtlanmamış sayılır (karar 29); geçilmesi kanıtlandığı anlamına gelmez.\n")
    L.append("Karar nokta değerle verilir (`tasks/faz5-esikler.md`); aralık sınırlılık olarak yazılır. \"geçti\" ifadesi başarı ya da kanıt anlamına gelmez; "
             "vekil etiketli bir makullük testinin sonucudur.\n")
    L.append("Duyarlılık analizleri (blok çözünürlüğü 5, genişletilmiş model, kendi hücresi çıkarılmış model) ayrı bölümdedir (Bölüm 8) ve eşik kararına girmez.\n")
    isk = s.get("isik_inceleme")
    if tur == "market":
        L.append("**Karar 39 (kullanıcı, 2026-12-15):** Yerleşim modeli yalnızca bu raporda kalır; uygulamadaki market sıralaması endeksten gelir.\n")
    if isk:
        L.append(" ".join(isik_ozet_cumleleri(isk)) + "\n")
    L.append(f"İlk %10 isabeti {tr(olc['ilk10_isabet'])} (lift {tr(olc['lift'], 2)}), PR-AUC {tr(olc['pr_auc'])} (PR-AUC / π_lab = {tr(olc['pr_auc_pi_lab_orani'], 2)}), "
             f"AUC {tr(olc['auc'])}. Her sıralama iddiasında aralık ve sınırlılık Bölüm 5 ve 11'dedir.\n")
    not_ekle()

    # ---------------- 2. Kapsam ----------------
    L.append("## 2. Kapsam ve diğer iş türleri\n")
    L.append("Kod iş türü parametrelidir (`--is-turu`); iş türüne özgü her şey (pozitif küme, profil bileşenleri, sızıntı sınıfı, ortak/özgü ayrımı) dosyalardan okunur. "
             f"Bu çalıştırma yalnızca {ad.lower()} içindir (görev: `tasks/faz5-yerlesim-b.md`).\n")
    digerleri = m.get("diger_is_turleri") or []
    L += tablo(["İş türü", "Durum"], [[ad, "modellendi (bu rapor)"]] + [
        [isim(d_["is_turu"]), ERTELENEN_DURUM if d_["durum"] == "ertelendi" else "modellendi (ayrı çalıştırma ve rapor)"] for d_ in digerleri])
    L.append("")
    if any(d_["durum"] == "modellendi" for d_ in digerleri):
        L.append("**İş türleri arası ilk %10 Jaccard:** bu raporda hesaplanmadı (ayrı bir karşılaştırma görevidir). " + ZORUNLU[3] + "\n")
    else:
        L.append("**İş türleri arası ilk %10 Jaccard:** yapılamadı — tek iş türü modellendi. " + ZORUNLU[3] + "\n")

    # ---------------- 3. Etiket ve özellikler ----------------
    L.append("## 3. Etiket ve özellikler\n")
    L.append(f"**Pozitif küme (5.4a kesin küme):** {', '.join(m['pozitif_kume'])}. Aday hücrede (`aday_f5`, karar 24) en az bir pozitif POI varsa pozitif; diğerleri etiketsiz. "
             f"Pozitif POI {bin_(m['pozitif_poi'])}; pozitif hücre {bin_(m['pozitif_hucre'])}; 5.4a sayılarıyla tutarlılık denetimi kodda yapıldı "
             f"(pozitif hücre {bin_(m['tutarlilik_5_4a']['pozitif_hucre'])} = {bin_(m['tutarlilik_5_4a']['pozitif_hucre_5_4a'])}; düzeltilmiş poi toplamı "
             f"{bin_(m['tutarlilik_5_4a']['duzeltilmis_poi_toplam'])} = {bin_(m['tutarlilik_5_4a'].get('duzeltilmis_poi_toplam_5_4a', 0))}).\n")
    L.append(f"**Kendi kategorisi (tek cümle, sabit):** {ad}'in kendi kategorisi, 5.4a'da kesinleşen pozitif kümesidir; sızıntı kuralında çıkarılan sütunlar ve "
             "\"`poi_10dk` eksi kendi kategorisi\" düzeltmesi yalnızca bu kümeye göre yapılır. Toptan ve ad süzgecinden geçmeyen kayıtlar bu kümede değildir ve "
             f"`poi_10dk` içinde kalır. Kendi sayımın `poi_10dk` içindeki payı {yuz(m['kendi_pay'])}; bu nedenle düzeltilmiş `poi` özgülüğü **biçimseldir** "
             "(Bölüm 6 yorumu).\n")
    L.append("**Ana model özellikleri** (sızıntı kuralından sonra; hepsi 615,4 m yürüme eşiğinde, kuş uçuşu; kalibre edilmedi). İlçe kimliği özellik değildir.\n")
    L += tablo(["Özellik", "Aile", "Profil işareti", "Monoton kısıt (ağaç)", "Kaynak sütun(lar)", "Düzeltilmiş poi"],
               [[o["ad"], o["aile"], o["isaret"], o["mono"], ", ".join(o["kaynaklar"]), "evet" if o["poi_duzeltilmis"] else "hayır"] for o in s["ozellikler"]["ana"]])
    L.append("")
    L.append("**Sızıntı kuralı nedeniyle modelden çıkan özgü bileşenler** (5.4a sızıntı listesi):\n")
    L += tablo(["Bileşen", "Aile", "Profil ağırlığı", "Sızıntı sınıfı"],
               [[c["bilesen"], c["aile"], tr(c["agirlik"], 2), c["sizinti"]] for c in s["ozellikler"]["cikan"]])
    L.append("")
    L.append("**Modelde kalan özgü bileşenler** (düzeltilmiş sütunlarla): " + (", ".join(m["ozgu"]) if m["ozgu"] else "yok") +
             ". **Modelde kalan ortak bileşenler:** " + (", ".join(m["ortak"]) if m["ortak"] else "yok") +
             ". Mevcut (düzeltilmemiş) sütunlarla hiç özgü bileşen kalmaz; düzeltilmiş `poi` yalnızca biçimsel olarak özgüdür.\n")
    L.append("**Önceden yazılan gözlem (sonuçtan bağımsız):** Ana model yalnızca bu üç özelliği kullandığı için iki temel çizginin (yalnızca-nüfus, yalnızca-merkezilik) "
             "birleşimine çok yakındır; eşik 3'ün (temel çizgileri geçme) bu yapıyla zor olabileceği sonuçlar görülmeden yazılmıştır.\n")

    # ---------------- 4. Yöntem ----------------
    iz = m["izgara"]
    L.append("## 4. Yöntem\n")
    L.append(f"- **İç içe mekânsal blok CV.** Dış: `blok_ata` (çözünürlük {m['blok_res']}) ve `katlama_ata` ({m['dis_kat']} katlama, seed {m['seed']['dis']}); rastgele bölme yok. "
             f"İç: her dış katlamanın yalnızca eğitim blokları, {m['ic_kat']} iç katlama (seed {m['seed']['ic']}). Ayar ve model türü yalnızca iç katlamaların ortalama PR-AUC'siyle seçilir; "
             "dış test bloğu ayar, seçim ya da ön işlemde hiçbir aşamada kullanılmaz. Standartlaştırma yalnızca eğitim katlamasında öğrenilir.")
    L.append(f"- **Sabit ızgaralar (sonuçlardan önce):** lojistik C ∈ {{{'; '.join(tr(c, 2) for c in iz['lojistik_C'])}}}; ağaç öğrenme hızı ∈ {{{'; '.join(tr(c, 2) for c in iz['agac_ogrenme_hizi'])}}}, "
             f"yaprak sayısı üst sınırı ∈ {{{'; '.join(str(c) for c in iz['agac_yaprak'])}}}, yapraktaki en az örnek ∈ {{{'; '.join(str(c) for c in iz['agac_min_ornek'])}}}; "
             f"ağaç sayısı sabit {iz['agac_islem_sayisi']}.")
    L.append(f"- **Az pozitif kuralı:** bir dış katlamadaki iç katlamalardan birinde pozitif hücre sayısı {m['az_pozitif_esik']} altındaysa o dış katlamada iç seçim yapılmaz; "
             "varsayılanlar (lojistik C = 1; ağaç 0,1 / 31 / 20; model türü lojistik) kullanılır. Uygulama tablosu Bölüm 5.5'tedir.")
    L.append(f"- **Ağaç motoru:** {'LightGBM ' + str(m.get('lightgbm_surum')) if m['agac_motoru'] == 'lightgbm' else 'scikit-learn HistGradientBoostingClassifier'}; "
             "monoton kısıt: \"+\" → 1, \"−\" → −1, kümeleşme ve çakışan işaret → 0 (kümeleşme bileşenlerinde monoton kısıt yoktur: kümeleşme formu doygunluk içerebilir, karar 28). "
             "Lojistikte katsayı işareti kontrol edilir, ihlaller tabloda raporlanır (Bölüm 5.6).")
    L.append("- **Ölçütler** (bölme dışı skorlardan; `tools/dogrulama.py`): ilk %10 isabeti (ilk %10 hücredeki etiketli pozitiflerin tüm etiketli pozitiflere oranı; sınırdaki eşit skorlar kesirli dağıtılır), "
             "lift (= isabet / 0,10), PR-AUC (average precision) ve PR-AUC / π_lab, AUC; π duyarlılığı ve blok bootstrap aralığı.")
    L.append(f"- **π duyarlılığı:** c = P(etiketli | gerçek pozitif) ∈ {{{'; '.join(tr(c, 2) for c in m['c_degerleri'])}}}, yani π ∈ [π_lab; 2 π_lab]. **Bu aralık bir varsayımdır, ölçüm değildir**; "
             "düzeltme SCAR varsayımına dayanır (Bölüm 11).")
    L.append(f"- **Blok bootstrap:** {bin_(m['boot_n'])} çekim, dış bloklar yerine koymayla yeniden çekilir (aynı çekim tüm skorlar için; seed {m['seed']['bootstrap']}). "
             f"Rastgele temel çizgi: {bin_(m['rastgele_n'])} permütasyon (seed {m['seed']['rastgele']}).\n")

    # ---------------- 5. Sonuçlar ----------------
    L.append("## 5. Sonuçlar (bölme dışı)\n")
    L.append("### 5.1 Eşik tablosu ve temel çizgiler (aynı bölmeler, aynı etiket)\n")
    L += tablo(["Eşik", "Ölçüt", "Değer (nokta)", "Koşul", "Karar"], [
        [1, "İlk %10 isabeti", tr(k1["deger"]), f"≥ {tr(k1['esik'], 2)}", k1["karar"]],
        [2, "Yaya akışı uyumu (Spearman)", "-", "≥ 0,4", f"{k2['karar']} ({k2['neden']})"],
        [3, "İlk %10 isabeti, yalnızca-nüfus temel çizgisine göre", f"{tr(k3['deger'])} ve {tr(k3['nufus'])}", "model > nüfus", "geçti" if k3["nufus_gecti"] else "geçmedi"],
        [3, "İlk %10 isabeti, yalnızca-merkezilik temel çizgisine göre", f"{tr(k3['deger'])} ve {tr(k3['merkezilik'])}", "model > merkezilik", "geçti" if k3["merkezilik_gecti"] else "geçmedi"],
        ["3 (toplam)", "Her iki temel çizgiyi geçme", "-", "ikisi de", k3["karar"]]])
    L.append("")
    L.append("Temel çizgiler: yalnızca-nüfus = 615,4 m yarıçaptaki WorldPop nüfusu (`nufus_10dk`); yalnızca-merkezilik = 615,4 m yarıçaptaki POI sayısı eksi iş türünün kendi pozitif POI sayımı "
             "(modeldeki düzeltilmiş `poi` ile aynı tanım); rastgele beklenti 0,10. Temel çizgilerin skoru modelsizdir; sıralama tüm hücreler üzerinde yapılır.\n")
    r_is = tc["rastgele"]["ilk10_isabet"]
    r_pt = tc["rastgele"]["permutasyon_temel"]
    def satir(ad_, o, key):
        a = bi[key]
        return [ad_, f"{tr(o['ilk10_isabet'])} {ar(a['isabet'])}", tr(o["lift"], 2), f"{tr(o['pr_auc'])} {ar(a['pr_auc'])}", tr(o["pr_auc_pi_lab_orani"], 2),
                f"{tr(o['auc'])} {ar(a['auc'])}"]
    rows = [satir("Model (karma: her dış katta iç döngünün seçtiği tür)", olc, "ana"), satir("Lojistik (final tür; iç seçimli ayar, her katta lojistik skor)", ana["olcutler"]["lojistik"], "lojistik"),
            satir("Ağaç (iç seçimli ayar, her katta ağaç skoru)", ana["olcutler"]["agac"], "agac"), satir("Yalnızca-nüfus", tc["nufus"], "nufus"),
            satir("Yalnızca-merkezilik", tc["merkezilik"], "merkezilik"),
            ["Rastgele (permütasyon)", f"{tr(r_is['ortalama'])} [{tr(r_is['p2_5'])}; {tr(r_is['p97_5'])}]", tr(r_is["ortalama"] / 0.1, 2), "-", "-",
             f"{tr(r_pt['auc']['ortalama'])} [{tr(r_pt['auc']['p2_5'])}; {tr(r_pt['auc']['p97_5'])}]"]]
    L += tablo(["Skor", "İlk %10 isabeti [blok bootstrap %95]", "Lift", "PR-AUC [aralık]", "PR-AUC / π_lab", "AUC [aralık]"], rows)
    L.append("")
    tur_liste = "; ".join(f"kat {f['kat']}: {TUR_AD[f['secilen_tur']]}" for f in cv0)
    L.append(f"**Karma skor.** \"Model\" satırı karma bir skordur: her dış katta iç döngünün seçtiği türün bölme dışı skorlarının birleşimidir ({tur_liste}). "
             f"Final tür olan lojistiğin kendi değeri ayrı satırdadır (ilk %10 isabeti {tr(ana['olcutler']['lojistik']['ilk10_isabet'])}; karma skorda {tr(olc['ilk10_isabet'])}). "
             "Eşik kararı karma skordadır; bu kural (türün her dış katta yalnızca iç döngüyle seçilmesi ve bölme dışı skorların birleştirilmesi) `tasks/faz5-yerlesim.md` ve kodda "
             "sonuçlardan önce sabitti.\n")
    L.append("Aralıklar blok bootstrap (model ve temel çizgiler) ya da permütasyon (rastgele) aralığıdır; blok sayısı sınırlıdır ve aralıklar kararı değiştirmez, yalnızca belirsizliği gösterir. "
             "Katlamalar arası skor ölçeği farkı bölme dışı skorların birleştirilmesinde sıralamayı bulanıklaştırabilir (Bölüm 11).\n")
    not_ekle()
    L.append("**Blok bootstrap farkları (ilk %10 isabeti):**\n")
    fk = bt["fark"]
    L += tablo(["Fark", "Nokta fark", "Aralık [%95]"], [["model − yalnızca-nüfus", isr(d_n), ar(fk["ana_eksi_nufus"])],
                                                       ["model − yalnızca-merkezilik", isr(d_m), ar(fk["ana_eksi_merkezilik"])]])
    L.append("")

    L.append("### 5.2 π duyarlılığı (c ∈ [0,5; 1,0]; varsayım, ölçüm değil)\n")
    L.append("Etiketli pozitifler gerçek pozitiflerin yalnızca bir kısmı olabilir (Overture kapsamı doğrulanmadı). SCAR altında: gözlenen AUC = (1 − α) AUC_gerçek + α 0,5 "
             "(α = etiketsizler içindeki gerçek pozitif payı); gözlenen kesinlik = c × gerçek kesinlik, geri çağırma aynı kalır. İlk %10 isabeti bir geri çağırma ölçüsü olduğu için SCAR altında "
             "düzeltmeyle değişmez.\n")
    prow = []
    for ad_, o in (("Model", olc), ("Yalnızca-nüfus", tc["nufus"]), ("Yalnızca-merkezilik", tc["merkezilik"])):
        for c, d in o["pi_duzeltme"].items():
            if "tanimsiz" in d:
                prow.append([ad_, tr(d["c"], 2), "-", "-", "-", "-", d["tanimsiz"]])
            else:
                aucm = tr(d["auc"]) + (" (1'i aşıyor: bu c SCAR ile uyumsuz)" if d["auc"] > 1 else "")
                prow.append([ad_, tr(d["c"], 2), tr(d["pi"]), tr(d["alfa"]), aucm, tr(d["pr_auc"]), tr(d["pr_auc_pi_orani"], 2)])
    L += tablo(["Skor", "c", "π", "α", "AUC (düzeltilmiş)", "PR-AUC (düzeltilmiş)", "PR-AUC / π"], prow)
    L.append("")
    if any(isinstance(d.get("auc"), float) and d["auc"] > 1 for o in (olc, tc["nufus"], tc["merkezilik"]) for d in o["pi_duzeltme"].values()):
        L.append("Düzeltilmiş AUC 1'i aştığında değer olduğu gibi yazılmıştır (kırpılmamıştır): bu, gözlenen AUC'nin o c değerinde SCAR altında alabileceği en büyük değerin (1 − 0,5 α) üstünde "
                 "olduğunu gösterir; yani o c değeri bu skorla SCAR varsayımı altında tutarsızdır. Düzeltilmiş PR-AUC'de kesinlik 1'e kırpılır. Bu bir tutarlılık göstergesidir, c'nin ölçümü değildir.\n")
    not_ekle()

    cv = ana["cv"]
    L.append("### 5.3 Katlama başına sonuçlar (dış katlamanın kendi hücreleri içinde ilk %10 isabeti)\n")
    kr = []
    for i, f in enumerate(cv["katlamalar"]):
        kr.append([f["kat"], bin_(f["n_test"]), bin_(f["poz_test"]), tr(olc["katlama_isabet"][i]), tr(tc["nufus"]["katlama_isabet"][i]),
                   tr(tc["merkezilik"]["katlama_isabet"][i])])
    L += tablo(["Dış katlama", "Test hücresi", "Test pozitifi", "Model", "Yalnızca-nüfus", "Yalnızca-merkezilik"], kr)
    L.append("")
    L.append(f"Dış katlamalarda blok sayısı katlama başına yaklaşık {m['blok_sayisi']['res6'] // m['dis_kat']}; katlamalar arası dalgalanma belirsizliğin göstergesidir.\n")
    not_ekle()

    L.append("### 5.4 Seçilen ayarlar (her dış katlamada, yalnızca iç döngüyle)\n")
    sr = []
    for f in cv["katlamalar"]:
        sec = f["secim"]
        ic = sec["ic_pr_auc"]
        sr.append([f["kat"], TUR_AD[sec["tur"]], _ayar_metni(sec, "lojistik"), _ayar_metni(sec, "agac"),
                   tr(ic["en_iyi_lojistik"]) if ic else "-", tr(ic["en_iyi_agac"]) if ic else "-"])
    L += tablo(["Dış katlama", "Seçilen tür", "Lojistik ayarı", "Ağaç ayarı", "İç ort. PR-AUC (lojistik)", "İç ort. PR-AUC (ağaç)"], sr)
    L.append("")
    L.append(f"Final model türü, dış katlamalarda en çok seçilen türdür: {TUR_AD[ana['final_tur']]}. Eşik tablosu ve final model yalnızca ana modelden gelir.\n")
    not_ekle()

    L.append("### 5.5 Az pozitif kuralı (iç seçimin yapılmadığı katlamalar)\n")
    ar_t = []
    for f in cv["katlamalar"]:
        sec = f["secim"]
        ar_t.append([f["kat"], ", ".join(str(x) for x in sec["ic_pozitif"]), "evet (varsayılan ayarlar)" if sec["az_pozitif"] else "hayır (iç seçim yapıldı)"])
    L += tablo(["Dış katlama", "İç test katlamalarında pozitif sayısı", f"Kural uygulandı (< {m['az_pozitif_esik']})"], ar_t)
    L.append("")
    if not any(f["secim"]["az_pozitif"] for f in cv["katlamalar"]):
        L.append(f"Kural bu çalıştırmada hiçbir katlamada uygulanmadı ({ad.lower()}).\n")
    not_ekle()

    L.append("### 5.6 Lojistik katsayı işareti denetimi (profil işaretiyle)\n")
    adlar = [o["ad"] for o in s["ozellikler"]["ana"]]
    ir = []
    for j, a in enumerate(adlar):
        satirj = [a, cv["katlamalar"][0]["isaret"][j]["isaret"]]
        ih = 0
        for f in cv["katlamalar"]:
            c = f["isaret"][j]
            satirj.append(tr(c["katsayi"], 3))
            ih += 1 if c["ihlal"] else 0
        satirj.append(ih)
        ir.append(satirj)
    L += tablo(["Özellik", "Profil işareti"] + [f"Kat {f['kat']} katsayısı" for f in cv["katlamalar"]] + ["İhlal sayısı"], ir)
    L.append("")
    L.append("Katsayılar log1p dönüşümlü ve standartlaştırılmış özellikler içindir; ihlal = katsayı işaretinin profil işaretine ters olması (kümeleşme ve çakışan işaretlerde tanımsız). "
             "İhlaller gizlenmez; ihlal sayısı sıfır değilse ilgili özelliğin lojistik katsayısı yorumlanmaz.\n")
    ihl = [(a, sum(1 for f in cv["katlamalar"] if f["isaret"][j]["ihlal"])) for j, a in enumerate(adlar)]
    ihl = [(a, n_) for a, n_ in ihl if n_ > 0]
    if ihl:
        L.append("**İşaret ihlali:** " + "; ".join(f"`{a}` {n_}/{len(cv['katlamalar'])} katlamada profil işaretine ters" for a, n_ in ihl) +
                 ". Ağaç modelinde aynı özellik için profil işaretine göre monoton kısıt uygulanır; lojistikte kısıt yoktur. Nedeni (özellikler arası ilişki, log dönüşümü, vekil etiket örüntüsü) ayrıştırılmadı.\n")
        if s.get("isik_inceleme") and any(a == yi.ISIK for a, _ in ihl):
            L.append(f"`{yi.ISIK}` katsayısının işareti sonuçtan sonra, tek değişkenli ve kontrollü modellerle ayrıca incelendi: Bölüm 13 (keşifsel; neden: bilinmiyor).\n")
    not_ekle()

    L.append("### 5.7 Modele en çok katkı veren özellikler (permutation importance)\n")
    pr = []
    for j, a in enumerate(adlar):
        v = [f["perm_importance"]["ortalama"][j] for f in cv["katlamalar"]]
        pr.append([a, tr(float(np.mean(v)), 4), tr(float(np.std(v, ddof=1)), 4), tr(min(v), 4), tr(max(v), 4)])
    L += tablo(["Özellik", "Ortalama PR-AUC düşüşü", "Katlamalar arası std", "En küçük", "En büyük"], pr)
    L.append("")
    L.append(f"Bölme dışı (test katlaması) verisinde, katlama başına seçilen modelle, {m['perm_tekrar']} tekrar (seed {m['seed']['permutation']} + katlama); ölçüt average precision. "
             "Önem ölçüleri modele katkıyı gösterir, nedensellik göstermez; ilişkili özelliklerde (nüfus ve poi) önem paylaşılabilir.\n")
    not_ekle()

    L.append("### 5.8 Hücre başına açıklama\n")
    ac = s["aciklama"]
    if ac["verildi"]:
        sayi = ac["ilk10_en_buyuk_katki_sayimi"]
        L.append("Final model lojistik olduğu için hücre başına katkı (katsayı × standart değer) üretildi ve parquet'te `katki_*` sütunlarındadır (SHAP yok). Her hücrenin "
                 "\"modele en çok katkı veren üç özelliği\" bu sütunların sıralamasıdır (özellik sayısı üçtür). İlk %10 hücrelerde en büyük katkıyı veren özelliğin dağılımı:\n")
        L += tablo(["Özellik", "İlk %10'da en büyük katkı veren olduğu hücre sayısı"], [[a, bin_(v)] for a, v in sayi.items()])
        L.append("")
        L.append("Katkılar modele katkıdır, nedensel değildir.\n")
        ks = ac.get("karma_skor")
        if ks and ks["uyumsuz_kat_sayisi"]:
            kk_ = [f"kat {r['kat']} ({bin_(r['n_hucre'])} hücre; ilk %10'daki {bin_(ks['ilk10_toplam'])} hücrenin {sayi_iyelik(r['ilk10_hucre'])})" for r in ks["katlar"] if r["tur"] != "lojistik"]
            L.append("**Sınırlılık (karma skor):** `katki_*` sütunları ve yukarıdaki tablo her katta lojistik modelden gelir. Bu açıklamalar yalnızca bölme dışı skoru lojistik olan "
                     f"katlarda `skor_ana` değerini açıklar. İç döngünün ağacı seçtiği katlarda ({'; '.join(kk_)}) `skor_ana` ağaç skorudur; bu hücrelerin katkıları `skor_ana` değerini değil "
                     f"`skor_ana_lojistik` değerini açıklar. Etkilenen hücre: toplam {bin_(ks['uyumsuz_hucre'])}; ilk %10 kümesinde {bin_(ks['uyumsuz_ilk10_hucre'])}. "
                     "Tablo `skor_ana` ilk %10 kümesi üzerinden verilmiştir; lojistik skorun ilk %10'una göre ayrıca hesaplanmadı.\n")
    else:
        L.append(f"{ac['neden']}.\n")
    not_ekle()

    h = s["histogram"]
    L.append("### 5.9 Skor histogramı (Kapı 5)\n")
    L.append(f"Bölme dışı skorların histogramı: `reports/yerlesim_hist_{m['sehir']}_{tur}.png` (doğrusal ve log ölçek; pozitif ve etiketsiz hücre ayrı). Sayılar:\n")
    hr = []
    for i in range(len(h["pozitif"])):
        hr.append([f"{tr(h['kenar'][i], 3)}–{tr(h['kenar'][i + 1], 3)}", bin_(h["pozitif"][i]), bin_(h["etiketsiz"][i])])
    L += tablo(["Skor aralığı", "Pozitif hücre", "Etiketsiz hücre"], hr)
    L.append("")
    not_ekle()

    # ---------------- 6. Ablasyon ----------------
    L.append("## 6. Ablasyon\n")
    L.append("Her aile çıkarılıp model yeniden eğitildi; iç döngü seçimi her seferinde yeniden yapıldı (aynı dış/iç bloklar). Referans: tam model. Spearman ve Jaccard (ilk %10 kümeleri) tam modelin bölme dışı skoruyla.\n")
    ab = s["ablasyon"]["aile"]
    ar_ = []
    for r in ab:
        if "yapilamadi" in r:
            ar_.append([r["ad"], "-", "-", "-", "-", "-", "-", r["yapilamadi"]])
        else:
            ar_.append([r["ad"], ", ".join(r["ozellikler"]), tr(r["ilk10_isabet"]), tr(r["pr_auc"]), tr(r["auc"]), tr(r["spearman_tam"]), tr(r["jaccard_tam"]),
                        TUR_AD[r["final_tur"]] if r.get("final_tur") else "-"])
    L += tablo(["Model", "Özellikler", "İlk %10 isabeti", "PR-AUC", "AUC", "Spearman (tam model)", "İlk %10 Jaccard (tam model)", "Final tür"], ar_)
    L.append("")
    not_ekle()
    L.append("### 6.1 İş türüne özgü bileşen ablasyonu (karar 29)\n")
    og = s["ablasyon"]["ozgu"]
    orow = []
    for k_, ad_ in (("tam", "(i) tam model"), ("ortak", "(ii) yalnızca ortak bileşenler"), ("kalan_ozgu", "(iii) yalnızca modelde kalan özgü bileşenler")):
        r = og[k_]
        if "yapilamadi" in r:
            orow.append([ad_, "-", "-", "-", "-", "-", r["yapilamadi"]])
        else:
            orow.append([ad_, ", ".join(r["ozellikler"]), tr(r["ilk10_isabet"]), tr(r["pr_auc"]), tr(r["auc"]), tr(r["spearman_tam"]), tr(r["jaccard_tam"])])
    L += tablo(["Model", "Özellikler", "İlk %10 isabeti", "PR-AUC", "AUC", "Spearman (tam model)", "İlk %10 Jaccard (tam model)"], orow)
    L.append("")
    fark = og["ortak_ozgu_fark"]
    if isinstance(fark, dict):
        L.append(f"(i) ile (ii) arasındaki fark: ilk %10 isabeti {tr(fark['isabet_tam_eksi_ortak'])}, PR-AUC {tr(fark['pr_auc_tam_eksi_ortak'])}.\n")
    else:
        L.append(f"(i)–(ii) farkı {fark}.\n")
    L.append(f"**Yorum sınırı:** {ad}'te `poi` özgülüğü **biçimseldir** (kendi kategorisinin `poi_10dk` payı {yuz(m['kendi_pay'])}); (i)–(ii) farkı gerçek bir iş türü farkı olarak yorumlanmaz. "
             "(iii) modeli yalnızca-merkezilik temel çizgisiyle aynı bilgiyi kullanır; fark yalnızca model uydurmasından gelir. "
             "**Özgü katkı ablasyonu yalnızca sızıntı kuralından sonra modelde kalan özgü bileşenleri kapsar. İş türünün kendi kategorisinden türeyen rakip ve çekim bileşenlerinin katkısı bu modelde ölçülemez.**\n")
    not_ekle()

    # ---------------- 7. Endeks uyumu ----------------
    L.append("## 7. Endeksle uyum\n")
    L.append("Model skoru (bölme dışı, aday hücreler) ile aynı iş türünün endeks puanı arasında Spearman ve model ile endeksin ilk %10 hücre kümeleri arasında Jaccard, endeksin üç formatıyla ayrı ayrı. "
             f"Model `rakip` ve `cekim` bileşenlerini kullanmaz; endeks bunları kullanır (ağırlık {tr(sum(c['agirlik'] for c in s['ozellikler']['cikan']), 2)}). Bu nedenle uyum düşük çıkabilir; düşük değer tek başına modelin ya da endeksin hatalı olduğunu göstermez. "
             f"Yüksek Spearman da bağımsız bir doğrulama değildir: model ve endeks kalan ortak bileşenleri (nufus, isik, poi; endeks ağırlığının {tr(1 - sum(c['agirlik'] for c in s['ozellikler']['cikan']), 2)}) paylaşır; "
             "Spearman tüm hücreleri, Jaccard yalnızca ilk %10'u karşılaştırır.\n")
    ur = []
    for f, d in s["endeks_uyum"]["ana"].items():
        ur.append([FORM_AD.get(f, f), tr(d["spearman"]), tr(d["jaccard_ilk10"]), bin_(d["ilk10_kume_boyu"])])
    L += tablo(["Endeks formatı", "Spearman", "İlk %10 Jaccard", "İlk %10 küme boyu (hücre)"], ur)
    L.append("")
    L.append("İş türleri arası Jaccard: yapılamadı — tek iş türü modellendi.\n")
    not_ekle()

    # ---------------- 8. Duyarlılık ----------------
    d_ = s["duyarlilik"]
    ana_hepsi = all(e["karar"] == "geçti" for e in E if e["karar"] != "yapılamadı")
    D = []
    D.append("## 8. Duyarlılık analizi (eşik kararına ve final model seçimine girmez)\n")
    D.append("Bu bölümdeki modeller eşik tablosunda satır olarak yer almaz; eşik kararı ve final model yalnızca ana modelden gelir. Ana model bir değeri aşmazken buradaki model aşarsa "
             "\"duyarlılık analizinde fark var\" yazılır; bu bir eşik kararı değildir.\n")
    r5 = d_["res5"]
    D.append("### 8.1 Dış blok çözünürlüğü 5\n")
    D.append(f"Aynı model, aynı ızgaralar ve seed'ler; yalnızca dış bloklar çözünürlük {m['blok_res_duyarlilik']} ({m['blok_sayisi']['res5']} blok). Bu çalıştırmada final tür: {TUR_AD[r5['final_tur']]}.\n")
    ro = r5["olcutler"]
    D += tablo(["Model", "İlk %10 isabeti", "Lift", "PR-AUC", "AUC", "Spearman (ana model)", "İlk %10 Jaccard (ana model)"],
               [["Ana model, blok çözünürlüğü 5", tr(ro["ilk10_isabet"]), tr(ro["lift"], 2), tr(ro["pr_auc"]), tr(ro["auc"]), tr(r5["spearman_ana"]), tr(r5["jaccard_ana"])]])
    D.append("")
    D.append(f"Eşik 1 değeri: {r5['ifade_1']}. Eşik 3 değeri: {r5['ifade_3']}.\n")
    if NOT:
        D.append(NOT + "\n")
    gen = d_["genis"]
    D.append("### 8.2 Genişletilmiş model\n")
    D.append("**Sütun kuralı (model kurulmadan önce kodla üretildi, sonuca göre değiştirilmedi):** dört profilin bileşenlerinden, türediği kategori kümesi pozitif kümeyle kesişmeyen tüm sütunların birleşimi; "
             "`poi_10dk` bileşenleri düzeltilmiş `poi` ile değiştirilir; değerleri birebir aynı sütunlar bir kez alınır; çakışan işaretler kısıtsız (monoton kısıt 0) alınır. Sütun listesi:\n")
    gr = [[o["ad"], o["aile"], o["isaret"], o["mono"], ", ".join(o["kaynaklar"])] for o in s["ozellikler"]["genis"]]
    D += tablo(["Sütun", "Aile", "İşaret", "Monoton kısıt", "Birebir aynı sütunlar (profil.bileşen)"], gr)
    D.append("")
    D.append("Kural gereği çıkarılan bileşenler (kendi kategorisinden türeyen): " + ", ".join(f"{c['profil']}.{c['bilesen']}" for c in s["ozellikler"]["genis_cikan"]) + ".\n")
    go = gen["olcutler"]
    gb = bi["genis"]
    D += tablo(["Model", "İlk %10 isabeti [blok bootstrap]", "Lift", "PR-AUC", "AUC", "Final tür", "Spearman (ana model)", "İlk %10 Jaccard (ana model)"],
               [["Genişletilmiş model", f"{tr(go['ilk10_isabet'])} {ar(gb['isabet'])}", tr(go["lift"], 2), tr(go["pr_auc"]), tr(go["auc"]), TUR_AD[gen["final_tur"]],
                 tr(gen["spearman_ana"]), tr(gen["jaccard_ana"])]])
    D.append("")
    D.append(f"Eşik 1 değeri (≥ {tr(k1['esik'], 2)}): {gen['ifade_1']}. Eşik 3 değeri (iki temel çizgiden büyük): {gen['ifade_3']}.\n")
    D.append(f"Genişletilmiş modelin seçilen ayarları ve türleri: " + "; ".join(
        f"kat {f['kat']}: {TUR_AD[f['secim']['tur']]}" for f in gen["katlamalar"]) + ".\n")
    ue = s["endeks_uyum"]["genis"]
    D += tablo(["Endeks formatı", "Spearman (genişletilmiş model)", "İlk %10 Jaccard (genişletilmiş model)"],
               [[FORM_AD.get(f, f), tr(v["spearman"]), tr(v["jaccard_ilk10"])] for f, v in ue.items()])
    D.append("")
    gi = {}
    for f in gen["katlamalar"]:
        for c in f["isaret"]:
            if c["ihlal"]:
                gi[c["ad"]] = gi.get(c["ad"], 0) + 1
    D.append("Genişletilmiş modelde lojistik katsayı işareti ihlali (katlama sayısı): " + ("yok" if not gi else "; ".join(f"{a} {n_}/{len(gen['katlamalar'])}" for a, n_ in gi.items())) + ".\n")
    D.append("Genişletilmiş model kendi kategorisinden türeyen bileşenleri (rakip, çekim) içermez ama kümeleşme, ulaşım, ofis ve okul sayımlarını içerir; bunların pozitiflerle ortak yoğunluk bilgisini taşıması "
             "döngüsellik riskini ortadan kaldırmaz (Bölüm 11).\n")
    if NOT:
        D.append(NOT + "\n")
    if "kendi_haric" in d_:
        kh = d_["kendi_haric"]
        ko = kh["olcutler"]
        D.append("### 8.3 Kendi hücresi çıkarılmış model\n")
        D.append("`poi` özelliğinden hücrenin kendi tüm POI'leri (hücre içi, kendi kategorisi dışındakiler dahil) da çıkarılır (düzeltilmiş `poi` eksi hücre içi diğer POI); "
                 "diğer özellikler aynıdır. Emsal: `features/poi_market_haric_*.parquet` yaklaşımı.\n")
        D += tablo(["Model", "İlk %10 isabeti [blok bootstrap]", "Lift", "PR-AUC", "AUC", "Final tür", "Spearman (ana model)", "İlk %10 Jaccard (ana model)", "Fark: isabet (bu − ana)"],
                   [["Kendi hücresi çıkarılmış", f"{tr(ko['ilk10_isabet'])} {ar(bi['kendi_haric']['isabet'])}", tr(ko["lift"], 2), tr(ko["pr_auc"]), tr(ko["auc"]),
                     TUR_AD[kh["final_tur"]], tr(kh["spearman_ana"]), tr(kh["jaccard_ana"]), tr(ko["ilk10_isabet"] - olc["ilk10_isabet"])]])
        D.append("")
        D.append(f"Eşik 1 değeri: {kh['ifade_1']}. Eşik 3 değeri: {kh['ifade_3']}.\n")
    if NOT:
        D.append(NOT + "\n")
    metin_d = "\n".join(D)
    ym.duyarlilik_metni_denetle(metin_d, ana_hepsi)
    L.append(metin_d)

    # ---------------- 9. Teknik kararlar ----------------
    L.append("## 9. Alınan teknik kararlar\n")
    L.append("Görev dosyasının belirsiz bıraktığı noktalarda verilen kararlar. \"Önce\" = model sonuçları görülmeden kodda sabitlendi. Tek istisna: kod doğrulaması için yapılan ilk deneme çalıştırmasında "
             "dış katlamalara ait iç seçim PR-AUC değerleri ve seçilen türler yazdırıldı; bölme dışı ölçütler (isabet, AUC, temel çizgi karşılaştırması) bu çalıştırmada görülmedi ve hiçbir tasarım kararı bu bilgiye göre değiştirilmedi. \"Sonradan\" = ana çalıştırma sonuçları görüldükten sonra verilen sunum kararı (hesaplamayı değiştirmeyen).\n")
    tk = [
        ("Lojistikte özellikler log1p ile dönüştürülür, sonra standartlaştırılır (sayım/yoğunluk özellikleri çarpık). Ağaçta dönüşüm yok (monoton dönüşüme duyarsız). Negatif değer hata verir.", "önce"),
        ("Ağaç: LightGBM kuruldu; yaprak sayısı üst sınırı = `num_leaves`, yapraktaki en az örnek = `min_child_samples`. Ağaç sayısı sabit 100, erken durdurma ve alt örnekleme yok, tek iş parçacığı, deterministik. "
         "Kurulmasaydı HistGradientBoostingClassifier (`max_leaf_nodes`, `min_samples_leaf`, erken durdurma kapalı) kullanılacaktı (kod yolu testlidir).", "önce"),
        ("İç seçimde eşit PR-AUC'de ızgara sırasındaki ilk ayar; iki tür eşitse lojistik. Final model türü = dış katlamalarda en çok seçilen tür.", "önce"),
        ("Az pozitif kuralı iç TEST katlamalarındaki pozitif sayısına uygulanır (iç eğitim bölümleri daha büyüktür).", "önce"),
        ("İlk %10 kümesi: k = 0,10 × n kesirli kabul edilir; sınır skorundaki eşit gruplar kesirli dağıtılır (`tasks/faz5-esikler.md`). Jaccard için küme boyu ceil(0,10 × n); bağlarda indeks sırası.", "önce"),
        ("π düzeltmesi: AUC_gerçek = (AUC_gözlenen − 0,5 α) / (1 − α); α = (π − π_lab) / (1 − π_lab), π = π_lab / c. PR-AUC: kesinlik = min(1, gözlenen kesinlik / c). SCAR varsayımı (Bölüm 11).", "önce"),
        (f"Blok bootstrap {bin_(m['boot_n'])} çekim (aynı çekim tüm skorlar için); aralıklar yüzde 95 (p2,5–p97,5). Rastgele temel çizgi permütasyonla. Seed'ler: bootstrap {m['seed']['bootstrap']}, "
         f"permutation importance {m['seed']['permutation']}, rastgele {m['seed']['rastgele']}, model {m['seed']['model']}.", "önce"),
        ("Bölme dışı skorlar katlamalar arasında birleştirilip tek sıralama yapılır (görev tanımı). Katlama başına isabet ayrıca raporlanır (Bölüm 5.3).", "önce"),
        ("Genişletilmiş model: profil sırası hedef iş türü önce, sonra ad sırası; çakışan işaret kısıtsız; formata bağlı bileşenler (varsa) format başına sütun. Sızıntı sınıfı 5.4a kuralıyla (`sizinti_sinifi`) hesaplanır.", "önce"),
        ("Kendi hücresi çıkarılmış model: `poi` = düzeltilmiş `poi` − (hücre içi toplam POI − hücre içi pozitif POI); diğer özellikler ana modelle aynı.", "önce"),
        ("Özgü ablasyonda (ii) ortak ve (iii) özgü bileşen kümeleri 5.4a düzeltilmiş sütunlu ayrımından okunur (`kalacak_ortak_duz`, `kalacak_ozgu_duz`).", "önce"),
        ("Endeks karşılaştırması: Spearman endeks puanıyla (`endeks`); ilk %10 kümesi endeksin `ham_skor` değerinden (sürekli).", "önce"),
        ("Eşik 2 (yaya akışı uyumu) Adım 5.6'ya aittir; bu adımda \"yapılamadı\" yazılır, yerine başka test konmaz.", "önce"),
        ("Pozitif POI tablosu 5.4a koduyla aynı fonksiyondan (`yerlesim_pozitif_calistir.pozitif_tablolari`) alınır; sayılar 5.4a sayılarıyla kodda karşılaştırılır, uyuşmazlıkta çalışma durur.", "önce"),
        ("LightGBM kurulumu `pip install --no-deps --only-binary=:all: lightgbm` ile bir kez denendi (bağımlılık sürümleri değişmesin diye).", "önce"),
        ("Histogram: [0, en büyük skor] aralığında 20 eşit genişlikte bin; doğrusal ve log ölçek.", "önce"),
        ("Ara sonuçlar git dışı önbelleğe yazılır; önbellek anahtarı özellik adları, seed'ler, motor ve veri toplamını içerir.", "önce"),
        ("Düzeltilmiş AUC 1'i aşarsa kırpılmaz, değer ve \"bu c SCAR ile uyumsuz\" uyarısıyla yazılır (hesaplama aynıdır; yalnızca gösterim).", "sonra"),
        ("İsabet farkının blok bootstrap aralığı 0'ı içeriyorsa raporda \"aralık uyarısı\" yazılır; eşik kararı nokta değerle verilmeye devam eder (eşik dosyası değişmedi).", "sonra"),
        ("Lojistik katsayı işareti ihlali varsa raporda ayrı uyarı satırı yazılır (kod tablosu zaten ihlali sayıyordu).", "sonra"),
        ("Düzeltme 1 (değerlendirici Tur 1, RED; yalnızca rapor metni ve rapor üretici kod): Özet'e model − nüfus farkı, PR-AUC ve katlama içi karşılaştırma, \"eşik 3 geçildi = özgü katkı kanıtlandı\" "
         "okumasına karşı cümle; karma skor açıklaması ve `katki_*` sınırlılığı; kalite notunun 5.3-5.9 ve 8.1-8.2'ye eklenmesi; fark tablosuna nokta fark; rapor üretici kodun iş türünden bağımsızlaştırılması "
         "(ertelenen iş türleri 5.4a veri dosyasından, başka iş türünün raporu `reports/model-faz5-yerlesim.md` üzerine yazılmaz). Model yeniden eğitilmedi; skorlar, ölçütler ve eşik kararları değişmedi.", "sonra"),
        ("`aciklama.karma_skor` alanı (katlama başına tür, hücre sayısı, ilk %10 hücre sayısı) JSON'a eklendi; mevcut parquet'teki `kat_res6` ve `skor_ana` sütunlarından hesaplandı.", "sonra"),
    ]
    if s.get("isik_inceleme"):
        tk.append(("Ek inceleme düzeltme 1 (değerlendirici RED, yalnızca rapor ve ek inceleme kodu): grup içi AUC için blok bootstrap aralığı eklendi (aynı çekimler); katsayıların çözücü toleransına duyarlılığı "
                   "(sıkı tolerans) JSON'a ve rapora eklendi; `--asama` verilmeden çalışan komut `isik_inceleme` alanını korur (girdi parmak izi değiştiyse uyarıp yeniden hesaplar); commit kimlikleri güncellendi. "
                   "Analiz 1-5, nokta değerler ve ana model değişmedi.", "sonra"))
        tk.append(("Ek inceleme (Bölüm 13; `tasks/faz5-yerlesim-b-isik.md`, karar 39): 7 analiz önceden sabitlendi ve hepsi raporlandı; `isik_inceleme` JSON alanı eklendi; model yeniden eğitilmedi, parquet değişmedi. "
                   "Analiz 5'te \"log dönüşümsüz\" yalnızca `isik` için uygulandı (`nufus` log1p'li kaldı); bu, görev metninin yorumudur. C = 1 sabit (5.4b'de C iç döngüde seçilir).", "sonra"))
    for i, (t_, z) in enumerate(tk, 1):
        L.append(f"{i}. {t_} (karar zamanı: sonuçtan {z})")
    L.append("**Kod değişikliği beyanı (düzeltme 1, madde 7).** `tools/yerlesim.py` ilk tam çalıştırmadan yaklaşık bir dakika sonra (12:44) bir kez daha değiştirildi. "
             "Bildiğim değişiklik tek satırdır: ablasyon bölümünde \"tam\" satırına `final_tur` alanının eklenmesi (`abl[0][\"final_tur\"] = s_ana[\"final_tur\"]`); bu, ablasyon tablosunun \"Final tür\" "
             "sütununu \"tam\" satırı için doldurur (ilk raporda \"-\" idi). Hesaplamaya dokunmaz. İç içe CV sonuçları ilk çalıştırmada önbelleğe yazılmıştı (önbellek dosyalarının zamanı 12:41-12:42, "
             "kodun değiştiği 12:44'ten önce) ve ikinci çalıştırma bunları yeniden kullandı; yalnızca bootstrap (aynı seed) ve türetilen tablolar yeniden hesaplandı. İlk çalıştırmanın JSON ve parquet "
             "kopyasını saklamadım, bu yüzden iki çalıştırma arasında bayt düzeyinde karşılaştırma gösteremem. İlk raporu okuduğumda gördüğüm ana değerler (model 0,370; yalnızca-nüfus 0,366; yalnızca-merkezilik 0,341; "
             "blok çözünürlüğü 5: 0,368; genişletilmiş 0,381; kendi hücresi çıkarılmış 0,374; ablasyon 0,337 / 0,369 / 0,368) bu raporunkilerle aynıdır; bunun ötesinde kanıtım yoktur. "
             "Dosyanın 12:44 öncesi hâlinin kopyası olmadığı için başka bir değişiklik olmadığını kanıtlayamam; hatırladığım tek değişiklik yukarıdakidir. Düzeltme 1 sırasında `tools/yerlesim.py` "
             "dosyasına ayrıca `karma_skor_bilgisi` işlevi ve `aciklama.karma_skor` alanı eklendi (hesaplamayı değiştirmez).\n")

    # ---------------- 10. Yapılamayanlar ----------------
    L.append("## 10. Yapılamayan maddeler\n")
    L.append("- Eşik 2 (yaya akışı uyumu, Adım 5.6): bu adımda ölçülmedi.")
    L.append("- İş türleri arası ilk %10 Jaccard: tek iş türü modellendi.")
    ert = [isim(d_["is_turu"]) for d_ in (m.get("diger_is_turleri") or []) if d_["durum"] == "ertelendi"]
    if ert:
        L.append(f"- {', '.join(ert)}: yerleşim modeli kurulmadı (ertelendi; karar 35, 37).")
    L.append("- Kira ve bütçe modeli: kapsam dışı (karar 8). Ciro modeli kurulmaz.")
    L.append("- Genişletilmiş modelde aile ablasyonu ve permutation importance bu adımın gereği değildir; yapılmadı.")
    L.append("- Zamansal geçerlik: tek Overture sürümü olduğu için zamansal test yapılamadı (CLAUDE.md kural 13).\n")

    # ---------------- 11. Bilinmeyenler ----------------
    L.append("## 11. Bilinmeyenler ve sınırlılıklar\n")
    L.append("- **Vekil etiket:** Mevcut işletme konumu iyi yer demek değildir; etiket yalnızca mevcut yerleşime benzerliği ölçer.")
    L.append("- **Aday kuralı döngüselliği:** Aday kuralı (`poi > 0` ya da `nüfus > 0`) ile etiket arasında bağ vardır. Pozitif hücreler her zaman adaydır; bu, ölçütleri şişirebilir. "
             "Ölçülmedi.")
    L.append("- **Zaman:** Overture tek anlık görüntüdür. Bu adım kesitseldir; gelecekteki açılışları öngörme testi değildir; özellikler ve etiketler aynı anın görüntüsüdür (zaman sızıntısı ayrıştırılamaz).")
    L.append("- **Kapsam:** Kısmi kapsamlı ilçeler ve analiz dikdörtgeninin kenarı; pozitif hücrelerin kısmi kapsamlı ilçe payı tüm adaylarınkinden düşüktür (5.4a). Bölgesel kapsam farkı ölçülmedi.")
    L.append("- **SCAR varsayımı:** π düzeltmesi, etiketlenme olasılığının hücrenin özelliklerinden bağımsız olduğunu varsayar. Overture kapsamı şehir merkezinde çevreden daha iyi olabilir; "
             "bu durumda c merkezde yüksek, çevrede düşüktür ve SCAR bozulur. Kapsam farkı merkezilikle karışır: model ve yalnızca-merkezilik temel çizgisi, gerçek yerleşim örüntüsü yerine kısmen kapsam örüntüsünü "
             "öğrenmiş olabilir. Bu bu adımda ayrıştırılamaz.")
    L.append("- **c aralığı:** [0,5; 1,0] bir varsayımdır, ölçüm değildir; Overture kapsamı doğrulanmadı.")
    L.append("- **Özgü katkı:** Özgü katkı ablasyonu yalnızca modelde kalan özgü bileşenleri kapsar; kendi kategorisinden türeyen bileşenlerin katkısı ölçülemez. Düzeltilmiş `poi` özgülüğü biçimseldir.")
    L.append("- **Açıklama:** Önem ölçüleri modele katkıyı gösterir, nedensellik göstermez. Final model ağaçsa hücre başına açıklama yoktur.")
    L.append("- **Pozitif tanımı:** 5.4a pozitif tanımı kalite eşiğinde (40/50) ve M4 marka alanı kanıtına dayanır; marka alanı doğrulanmadı; tek bir satırın etiketi değişirse eşik sonucu değişirdi. "
             "5.4a kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması değildir.")
    L.append("- **Dolaylı sızıntı:** Kendi kategorisinden türeyen bileşenler çıkarılsa da nüfus, ışık ve POI yoğunluğu pozitiflerle ilişkili kalır; dolaylı ipuçları ölçülmedi.")
    L.append("- **Skor ölçeği:** Bölme dışı skorlar farklı katlama modellerinden gelir ve tek sıralamada birleştirilir; katlamalar arası ölçek farkı sıralamayı bulanıklaştırabilir.")
    L.append("- **Ağırlıklar ve kalibrasyon:** Model kalibre edilmiş olasılık üretmez; skor yalnızca göreli sıralama içindir. Yürüme eşiği (615,4 m) kuş uçuşudur; hız ve dolaşım katsayısı kalibre edilmedi.")
    L.append("- **Aralıklar:** Blok bootstrap aralıkları blok sayısı (çözünürlük 6) sınırlı olduğu için geniş olabilir; aralık yalnızca örnekleme belirsizliğini gösterir, veri kapsamı veya etiket hatasını içermez.\n")

    # ---------------- 12. Kontroller ----------------
    L.append("## 12. Testler, kontroller ve dosyalar\n")
    L.append(f"- Test: {dis.get('test_sayisi') or 'çalıştırılmadı (rapor aşamasında verilecek)'}.")
    L.append(f"- Ad taraması (`tools/ad_taramasi.py`): {dis.get('ad_taramasi') or 'çalıştırılmadı'}.")
    L.append(f"- Korunan dosyaların SHA-256 karşılaştırması (önce/sonra): {dis.get('sha_sonucu') or 'çalıştırılmadı'}.")
    L.append(f"- LightGBM kurulumu: {dis.get('kurulum_notu') or 'bilgi verilmedi'}.")
    L.append(f"- Depoya girecek: `tools/yerlesim.py`, `tools/yerlesim_calistir.py`, `tools/yerlesim_rapor.py`, `tools/dogrulama.py` (eklemeler), `tests/test_yerlesim.py`, `tests/test_dogrulama_yerlesim.py`, "
             + ("`tools/yerlesim_isik.py`, `tests/test_yerlesim_isik.py`, " if s.get("isik_inceleme") else "")
             + f"`models/yerlesim_{m['sehir']}_{tur}.json`, `reports/model-faz5-yerlesim.md`, `reports/yerlesim_hist_{m['sehir']}_{tur}.png`.")
    L.append(f"- Git dışı: `features/yerlesim_{m['sehir']}_{tur}.parquet` (h3, etiket, dış katlama, blok, bölme dışı skorlar; ana ve duyarlılık modelleri ayrı sütun), ara önbellek `data/islenmis/yerlesim_ara_*`.")
    L.append("- Değişmeyenler: endeks parquet dosyaları, profiller, `models/agirliklar.json`, 5.4a çıktıları. Bu adım git commit yapmaz.\n")
    if s.get("isik_inceleme"):
        L += isik_bolumu(s, ad, NOT)
    return "\n".join(L)
