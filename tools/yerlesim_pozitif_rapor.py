"""Faz 5 Adım 5.4a rapor üretimi: etiket dosyasını okur, iki raporu ve özet JSON'u yazar. Sayılar kodla üretilir.
Girdi: models/yerlesim_pozitif_ham_<sehir>.json, models/yerlesim_pozitif_ornek_<sehir>.csv,
       models/yerlesim_pozitif_etiket_<sehir>.csv (kural tablosundan üretilen etiketler + gerekçe),
       models/yerlesim_pozitif_kural_<sehir>.json (etiketleme kural tablosu),
       models/yerlesim_pozitif_etiket_tur1_<sehir>.csv (ilk tur etiketleri; önce/sonra tablosu için, varsa).
       models/yerlesim_pozitif_kontrol_karari_<sehir>.json (kontrol kararı katmanı: satır > kural > ajan etiketi),
       models/yerlesim_pozitif_ornek_tanim2_<sehir>.csv, models/yerlesim_pozitif_etiket_tanim2_<sehir>.csv (tanım 2; git dışı, adlı).
Çıktı: reports/model-faz5-yerlesim-pozitif.md (ADSIZ; yalnızca sayılar ve satır numaraları), models/yerlesim_pozitif_<sehir>.json,
       reports/yerlesim-pozitif-ornek-<sehir>.md (git dışı: 50 örneğin adlı listesi, eski Ek A),
       reports/yerlesim-pozitif-kontrol-tanim2-<sehir>.md (git dışı: tanım 2 kontrol tablosu).
reports/yerlesim-pozitif-kontrol-<sehir>.md (tanım 1 kontrol tablosu) ve yedeği YALNIZCA OKUNUR: bu modül onu yazmaz (yaz() engeller).
Raporlarda mutlak yol, koordinat, ciro tahmini yoktur; etiketler vekil etikettir."""
import json
import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sehir as sh
import yerlesim_pozitif as yp

IS_TURLERI = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
AD_TR = {"istanbul": "İstanbul", "sakarya": "Sakarya"}
ISIM = {"market": "Market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}
ESIK = f"{yp.ESIK_UYGUN}/{yp.ORNEK_N}"
TANIM2_TURLER = tuple(yp.TANIM2_KUMELER)
# Kullanıcı kararları (2026-12-11; yönetici iletisi). Notlar koddan üretilir.
MARKET_NOTU = f"kalite eşiğinde ({ESIK}), M4 marka alanı kanıtına dayalı"
KAFE_KARARI = "ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok"
KAFE_YENIDEN = "tasks/faz5-kafe-yeniden-degerlendirme.md"
KONTROL_KARARI_KAYNAGI = "Claude önerisiyle, kullanıcı onaylı"


def yaz(yol, metin):
    """Dosya yazar; tanım 1 kontrol tablosunu ve yedeklerini yazmayı reddeder (yalnızca okunur dosyalar)."""
    yol = pathlib.Path(yol)
    ad = yol.name
    if ad.startswith("yerlesim-pozitif-kontrol-") and "tanim2" not in ad:
        raise yp.PozitifHatasi(f"{ad}: yalnızca okunur kontrol tablosu/yedeği; üzerine yazılmaz")
    yol.write_text(metin, encoding="utf-8")


def tr(x, nd=1):
    return f"{x:.{nd}f}".replace(".", ",")


def bin_(n):
    return f"{int(round(n)):,}".replace(",", ".")


def yuzde(x, nd=1):
    return "%" + tr(100 * x, nd)


def _h(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def etiketleri_birlestir(ornek, etiket, turler=IS_TURLERI):
    """Örnek ve etiket tablolarını (tur, no, id) ile birleştirir; id'ler ve etiketler doğrulanır.
    Kontrol kararı sütunları yoksa son_etiket = ajan etiketi; ajan_notu yoksa boş."""
    out = {}
    for t in turler:
        o = ornek[ornek["tur"] == t].sort_values("no")
        e = etiket[etiket["tur"] == t]
        yp.etiket_dogrula(o["id"], e["id"], e["etiket"])
        kol = [c for c in ("id", "etiket", "gerekce", "marka_kaniti", "kural", "kontrol_karari", "son_etiket", "ajan_notu") if c in e.columns]
        m = o.merge(e[kol], on="id", validate="1:1")
        if len(m) != yp.ORNEK_N:
            raise yp.PozitifHatasi(f"{t}: örnek sayısı {len(m)} != {yp.ORNEK_N}")
        if "kural" not in m.columns:
            m["kural"] = ""
        if "kontrol_karari" not in m.columns:
            m["kontrol_karari"] = ""
        m["kontrol_karari"] = m["kontrol_karari"].fillna("")
        if "son_etiket" not in m.columns:
            m["son_etiket"] = m["etiket"]
        yp.etiket_sayimi(list(m["son_etiket"]))
        if "ajan_notu" not in m.columns:
            m["ajan_notu"] = ""
        m["ajan_notu"] = m["ajan_notu"].fillna("")
        out[t] = m.sort_values("no").reset_index(drop=True)
    return out


def _gerekce(r):
    k = str(r.get("kural", "") or "")
    return _h(r["gerekce"]) + (f" [{k}]" if k else "")


def _satir(r, kullanici=True, ajan_notu=False):
    return (f"| {r['no']} | {_h(r['ad'])} | {r['kategori']} | {tr(r['guven'], 2)} | {r['etiket']} | {_gerekce(r)} |"
            + (f" {_h(r['ajan_notu'])} |" if ajan_notu else "") + (" |" if kullanici else ""))


def gosterilen_nolar(m, seed=yp.SEED_UYGUN, notlu_goster=False):
    """Kontrol tablosunda görünen satır no'ları: uygun olmayanların hepsi + seed'li 10 uygun (ajan etiketine göre).
    notlu_goster=True (tanım 2): etiketi ne olursa olsun ajan notu dolu her satır da gösterilir. Döner (küme, seed'li 10 uygun)."""
    sec = yp.uygun_ornek(m["no"], m["etiket"], yp.UYGUN_GOSTER_N, seed)
    g = set(int(x) for x in m[(m["etiket"] != "uygun")]["no"]) | set(sec)
    if notlu_goster and "ajan_notu" in m.columns:
        g |= set(int(x) for x in m[m["ajan_notu"].fillna("") != ""]["no"])
    return g, sec


def notlu_ek_nolar(m, seed=yp.SEED_UYGUN_T2):
    """Tanım 2: uygun olmayan ve seed'li 10 uygun dışında, yalnızca ajan notu nedeniyle tabloya giren satır no'ları."""
    temel, _ = gosterilen_nolar(m, seed, False)
    tam, _ = gosterilen_nolar(m, seed, True)
    return sorted(tam - temel)


def kural_tablosu_satirlari(kurallar, t, m, goster_nolari):
    """Her kural için: etiket, ne zaman, uygulanan satırlar, kontrol tablosunda görünmeyenler."""
    L = ["| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |", "|---|---|---|---|---|"]
    v = kurallar[t]
    tum = [(r["id"], r["etiket"], r["ne_zaman"]) for r in v["kurallar"]] + [("V", v["varsayilan"]["etiket"], "Hiçbir kural eşleşmedi: " + v["varsayilan"]["gerekce"].rstrip("."))]
    for kid, et, nz in tum:
        nolar = sorted(int(x) for x in m[m["kural"] == kid]["no"])
        gizli = [x for x in nolar if x not in goster_nolari]
        L.append(f"| {kid} | {et} | {_h(nz)} | {', '.join(map(str, nolar)) or '-'} | {', '.join(map(str, gizli)) or '-'} |")
    return L


def kontrol_tablosu(sehir, birlesik, kurallar=None, onceki=None):
    L = [f"# Pozitif örnek kontrol tablosu ({AD_TR.get(sehir, sehir.capitalize())}), Adım 5.4a (düzeltme 1 sonrası)\n",
         f"Bu tablo kullanıcı içindir. Her iş türünün pozitif (mevcut işletme) kayıtlarından sabit seed ({yp.SEED_ORNEK}) ile {yp.ORNEK_N} kayıt seçildi; "
         "ajan her kaydı yalnızca **ad, Overture kategorisi ve güven değerine** bakarak, iş türü başına yazılı bir **kural tablosuna** göre etiketledi (başka kaynak yok; kurallar `models/yerlesim_pozitif_kural_istanbul.json` ve model raporunun 4.1 bölümünde). "
         f"Bu bölümlerde 'şüpheli' ve 'uygun değil' satırlarının hepsi ile 'uygun' satırlardan sabit seed ({yp.SEED_UYGUN}) ile seçilmiş {yp.UYGUN_GOSTER_N} satır vardır; "
         "gerekçenin sonundaki köşeli parantez uygulanan kuralın kimliğidir. Her bölümün başındaki kural özeti, hangi kalıba hangi etiketin verildiğini ve tabloda görünmeyen satırları gösterir. "
         "Son sütun (Kullanıcı) boştur: lütfen her satır için uygun / şüpheli / uygun değil yazın. "
         "**Kullanıcı kararı ajan etiketinden farklıysa kullanıcı kararı geçerlidir**; kalite kararı kullanıcı kontrolünden sonra kesinleşir.\n",
         "Etiket anlamı: *uygun* = ad ve kategori o iş türüyle tutarlı; *şüpheli* = addan anlaşılmıyor veya belirsiz; *uygun değil* = ad açıkça başka bir işletme türünü gösteriyor. "
         "Etiketler vekil etiket kalitesinin kaba bir kontrolüdür; işletmenin gerçekte ne olduğu doğrulanmadı.\n"]
    for t in IS_TURLERI:
        m = birlesik[t]
        gnolar, sec = gosterilen_nolar(m)
        goster = m[m["no"].isin(gnolar)].sort_values("no")
        s = yp.etiket_sayimi(list(m["etiket"]))
        L.append(f"## {ISIM[t]}\n")
        L.append(f"{yp.ORNEK_N} örnekte: uygun {s['uygun']}, şüpheli {s['şüpheli']}, uygun değil {s['uygun değil']}. "
                 f"Aşağıda {len(goster)} satır var ({s['şüpheli'] + s['uygun değil']} şüpheli/uygun değil + {min(yp.UYGUN_GOSTER_N, s['uygun'])} uygun).\n")
        if onceki is not None and t in onceki:
            eski = onceki[t]
            yeni_set, eski_set = set(sec), set(eski)
            L.append(f"Seed {yp.SEED_UYGUN} ile seçilen 'uygun' satırlar (no): {', '.join(map(str, sec))}. "
                     + ("Önceki sürümle aynı." if yeni_set == eski_set else
                        f"Önceki sürümde {', '.join(map(str, eski))} idi; değişti (uygun kümesi değiştiği için).") + "\n")
        if kurallar is not None:
            L.append("**Kural özeti** (bir kalıba bağlı ama bu tabloda görünmeyen satırlar son sütunda; hepsi model raporu Ek A'dadır):\n")
            L += kural_tablosu_satirlari(kurallar, t, m, gnolar)
            L.append("")
        if t == "market":
            n = int(m["marka_kaniti"].sum())
            L.append(f"Not: şüpheli satırların {n} tanesi kural M4'e bağlıdır: ad işletme türünü göstermiyor (çoğu 'semt/ilçe adı' kalıbında), Overture marka alanı adda geçmeyen bir marka gösteriyor. "
                     "Etiket yalnızca ada baktığı için şüpheli verildi. Marka alanını kanıt sayıyorsanız Kullanıcı sütununda 'uygun' yazabilirsiniz.\n")
        L.append("| no | İşletme adı | Overture kategorisi | Güven | Ajan etiketi | Kısa gerekçe | Kullanıcı |")
        L.append("|---|---|---|---|---|---|---|")
        for _, r in goster.iterrows():
            L.append(_satir(r))
        L.append("")
    return "\n".join(L)


def kontrol_tablosu_tanim2(sehir, birlesik2, kurallar=None):
    """Tanım 2 kontrol tablosu (git dışı; adlı). Biçim tanım 1 ile aynı + 'Ajan notu' sütunu (ajan etikete katılmıyorsa tek cümle; etiket değişmez)."""
    L = [f"# Pozitif örnek kontrol tablosu, tanım 2 ({AD_TR.get(sehir, sehir.capitalize())}), Adım 5.4a\n",
         "Bu tablo kullanıcı içindir. Tanım 2: ticari ofis yalnızca `corporate_or_business_office`, yazılım ofisi yalnızca `software_development`. "
         f"Her iş türünün aday hücrelerdeki pozitif kayıtlarından, önceki örnekten bağımsız, sabit seed ({yp.SEED_ORNEK_T2}) ile {yp.ORNEK_N} kayıt seçildi; "
         "ajan her kaydı yalnızca **ad, Overture kategorisi ve güven değerine** bakarak, **değiştirilmemiş** kural tablosuna göre etiketledi "
         "(kurallar `models/yerlesim_pozitif_kural_istanbul.json` ve model raporunun 4.1 bölümünde; yeni kural eklenmedi, kural silinmedi). "
         f"Bu bölümlerde 'şüpheli' ve 'uygun değil' satırlarının hepsi ile 'uygun' satırlardan sabit seed ({yp.SEED_UYGUN_T2}) ile seçilmiş {yp.UYGUN_GOSTER_N} satır vardır; "
         "gerekçenin sonundaki köşeli parantez uygulanan kuralın kimliğidir. "
         "**Ajan notu** sütunu: ajan bir satırın etiketine katılmıyorsa etiketi değiştirmez, tek cümleyle nedenini yazar (boşsa ajan etikete katılıyor). "
         "Son sütun (Kullanıcı) boştur: lütfen her satır için uygun / şüpheli / uygun değil yazın. "
         "**Kullanıcı kararı ajan etiketinden farklıysa kullanıcı kararı geçerlidir**; kalite kararı kullanıcı kontrolünden sonra kesinleşir.\n",
         "Etiket anlamı: *uygun* = ad ve kategori o iş türüyle tutarlı; *şüpheli* = addan anlaşılmıyor veya belirsiz; *uygun değil* = ad açıkça başka bir işletme türünü gösteriyor. "
         "Etiketler vekil etiket kalitesinin kaba bir kontrolüdür; işletmenin gerçekte ne olduğu doğrulanmadı.\n",
         "**Hangi satırlar gösteriliyor:** şüpheli ve uygun değil satırların hepsi; seed ile seçilen 'uygun' satırlar; ve ayrıca etiketi 'uygun' olsa bile **ajan notu dolu her satır** "
         "(ajan notu yazılan hiçbir satır tablo dışında kalmaz). Her bölümün başında bu üç grubun satır sayıları ayrı ayrı yazılıdır.\n"]
    for t in TANIM2_TURLER:
        m = birlesik2[t]
        gnolar, sec = gosterilen_nolar(m, yp.SEED_UYGUN_T2, True)
        ek = notlu_ek_nolar(m)
        goster = m[m["no"].isin(gnolar)].sort_values("no")
        sy = yp.etiket_sayimi(list(m["etiket"]))
        n_not = int((m["ajan_notu"] != "").sum())
        L.append(f"## {ISIM[t]}\n")
        L.append(f"{yp.ORNEK_N} örnekte: uygun {sy['uygun']}, şüpheli {sy['şüpheli']}, uygun değil {sy['uygun değil']}. "
                 f"Aşağıda {len(goster)} satır var ({sy['şüpheli'] + sy['uygun değil']} şüpheli/uygun değil + {min(yp.UYGUN_GOSTER_N, sy['uygun'])} seed'li uygun + {len(ek)} yalnızca ajan notu nedeniyle gösterilen uygun satır). "
                 f"Ajan notu yazılan satır: {n_not} (hepsi tabloda). "
                 f"Seed {yp.SEED_UYGUN_T2} ile seçilen 'uygun' satırlar (no): {', '.join(map(str, sec))}."
                 + (f" Yalnızca ajan notu nedeniyle gösterilen 'uygun' satırlar (no): {', '.join(map(str, ek))}." if ek else "") + "\n")
        if kurallar is not None:
            L.append("**Kural özeti** (bir kalıba bağlı ama bu tabloda görünmeyen satırlar son sütunda; hepsi git dışı örnek listesindedir):\n")
            L += kural_tablosu_satirlari(kurallar, t, m, gnolar)
            L.append("")
        L.append("| no | İşletme adı | Overture kategorisi | Güven | Ajan etiketi | Kısa gerekçe | Ajan notu | Kullanıcı |")
        L.append("|---|---|---|---|---|---|---|---|")
        for _, r in goster.iterrows():
            L.append(_satir(r, ajan_notu=True))
        L.append("")
    return "\n".join(L)


def ornek_listesi(sehir, birlesik, birlesik2=None):
    """Git dışı adlı liste (eski model raporu Ek A): tanım 1'in 200 örneği, varsa tanım 2'nin 100 örneği (+ son etiket)."""
    L = [f"# 50 örneğin tamamı ({AD_TR.get(sehir, sehir.capitalize())}), Adım 5.4a (git dışı: işletme adları içerir)\n",
         "Bu dosya depoya girmez (CLAUDE.md kural 14). Model raporu satır numaralarıyla bu listeye atıf yapar. Etiketler ajan etiketidir; "
         "'Son etiket' sütunu kontrol kararı katmanından sonraki değerdir (karar yoksa ajan etiketiyle aynı).\n"]

    def blok(baslik, d, turler):
        L.append(f"## {baslik}\n")
        for t in turler:
            L.append(f"### {ISIM[t]}\n")
            L.append("| no | İşletme adı | Overture kategorisi | Güven | Ajan etiketi | Son etiket | Kısa gerekçe [kural] |")
            L.append("|---|---|---|---|---|---|---|")
            for _, r in d[t].iterrows():
                L.append(f"| {r['no']} | {_h(r['ad'])} | {r['kategori']} | {tr(r['guven'], 2)} | {r['etiket']} | {r['son_etiket']} | {_gerekce(r)} |")
            L.append("")
    blok("Tanım 1 (dört iş türü; ilk örnek, seed " + str(yp.SEED_ORNEK) + ")", birlesik, IS_TURLERI)
    if birlesik2 is not None:
        blok("Tanım 2 (ticari ofis, yazılım ofisi; yeni örnek, seed " + str(yp.SEED_ORNEK_T2) + ")", birlesik2, TANIM2_TURLER)
    return "\n".join(L)


def kesinlestirme_sayilari(birlesik, t):
    """Bir iş türü için ajan etiketi sayıları, son_etiket sayıları, değişen satırlar ve karar (son_etiket'e göre)."""
    m = birlesik[t]
    ajan = yp.etiket_sayimi(list(m["etiket"]))
    son = yp.etiket_sayimi(list(m["son_etiket"]))
    d = m[m["etiket"] != m["son_etiket"]].sort_values("no")
    return {"ajan": ajan, "son": son, "kontrol_verilen": int((m["kontrol_karari"] != "").sum()),
            "degisen": [(int(r.no), r.kural, r.etiket, r.son_etiket) for r in d.itertuples()],
            "karar": yp.kalite_karari(son)}


def tur_notu(t, karar=None):
    """Kullanıcı kararı notları (koddan): market ve kafe-restoran."""
    if t == "market":
        return MARKET_NOTU
    if t == "kafe_restoran":
        return KAFE_KARARI
    return ""


def _sizinti_tur(t, z, cikan_etiket="Modelden çıkacak bileşenler (tam sızıntı)", baslik="###"):
    """Bir iş türünün sızıntı tablosu ve maddeleri (satır listesi)."""
    L = []
    L.append(f"{baslik} {ISIM[t]}\n")
    L.append("| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for b in z["bilesenler"]:
        ku = b["kume"]
        kume = "tüm POI (`poi_10dk`)" if ku == "__tum_poi__" else (", ".join(ku) if ku else "-")
        sz = {"yok": "yok", "tam": "TAM (çıkar)", "kismi_kategori": "KISMİ (çıkar)", "kismi_tum_poi": "KISMİ: tüm POI'yi sayar (değiştirilecek)"}[b["sizinti"]]
        f = lambda s: "ortak" if s == "ortak" else "özgü"
        L.append(f"| {b['bilesen']} | {tr(b['agirlik'], 2)} | {kume} | {sz} | {f(b['sinif'])} | {f(b['sinif_alt'])} | {f(b['sinif_duz'])} | "
                 f"{', '.join(b['ayni_sutun']) or '-'} | {', '.join(b['ayni_sutun_duz']) or '-'} |")
    L.append("")
    j = lambda x: ", ".join(x) if x else "yok"
    L.append(f"- **{cikan_etiket}:** {j(z['cikacak_tam'])} (profil ağırlığı {tr(z['cikan_agirlik'], 2)}).")
    if z["degistirilecek"]:
        L.append(f"- **Değiştirilecek bileşen (karar verildi):** {j(z['degistirilecek'])} (profil ağırlığı {tr(z['kismi_agirlik'], 2)}): modelde `poi_10dk` yerine `poi_10dk` eksi iş türünün kendi kategorisi kullanılacak.")
    else:
        L.append("- Değiştirilecek bileşen: yok (profilde `poi` bileşeni yok).")
    L.append(f"- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** "
             + (j(z["kalacak_ozgu"]) if z["kalacak_ozgu"] else "YOK (özgü bileşen kalmıyor)") + ".")
    L.append(f"- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** "
             + (j(z["kalacak_ozgu_duz"]) if z["kalacak_ozgu_duz"] else "YOK (özgü bileşen kalmıyor)") + ".")
    L.append(f"- Modelde kalacak ortak bileşenler (mevcut sütunlarla): {j(z['kalacak_ortak'])}.")
    if t == "ticari_ofis":
        L.append(f"- Not: mevcut sütunlarda 3 profilli ayrımda `poi` özgü sayılır (kalacak özgü, `poi` dahil: {', '.join(z['kalacak_ozgu_alt'])} ve `poi`); 4 profilli ayrımda `poi` marketin `poi` sütunuyla birebir aynı olduğu için ortaktır. Düzeltilmiş sütunlarla iki ayrım aynıdır.")
    if z["ozgu_yok"]:
        L.append("- **Mevcut sütunlarla bu iş türünde hiç özgü bileşen kalmıyor:** kalan bileşenler diğer iş türleriyle aynı sütunlardır"
                 + (f"; düzeltilmiş `poi` ile yalnızca `poi` özgü hâle gelir (biçimsel, yukarıdaki açıklama)." if z["kalacak_ozgu_duz"] else "; düzeltilmiş sütunlarla da özgü bileşen yok.")
                 + " Ayrışma kaynağı kalan ortak bileşenlerden gelemez.")
    L.append("")
    return L


def _sizinti_bolumu(ham):
    pd_ = ham.get("poi_duzeltme", {})
    L = ["## 6. Sızıntı ön listesi (tanım 1)\n",
         "Kural: değerlendirilen iş türünün kendi pozitif kategorisinden türeyen özellikler (rakip, kümeleşme, sektör sayımı, Huff çekim) modelden tamamen çıkarılır. "
         "Bir bileşen, türediği kategori kümesi pozitif kümeyle kesişiyorsa 'çıkacak' sayılır (`tools/yerlesim_pozitif.py::sizinti_listesi`). "
         "`poi_10dk` tüm POI'leri saydığı için pozitifleri de içerir; **karar verildi:** modelde `poi_10dk` yerine \"`poi_10dk` eksi iş türünün kendi pozitif POI sayımı\" (aynı 10 dk eşiği) kullanılacak (bu bölümde 'poi düzeltilmiş' diye anılır; sütunun üretimi 5.4b'dedir, burada yalnızca ortak/özgü sınıfı için hesaplandı). "
         "Ortak/özgü ayrımı `tools/endeks_ozgu.py::ortak_ozgu_ayrimi` ile (ham sütun değerleri birebir eşitse ortak) üç farklı sütun kümesiyle yapıldı: "
         "**mevcut sütunlar, 4 profil** (market de karşılaştırmaya katılır), **mevcut sütunlar, 3 profil** (5.3d raporundaki gibi yalnızca kafe/ofis/yazılım) ve **düzeltilmiş sütunlar, 4 profil** (`poi` yerine düzeltilmiş `poi`). "
         "Düzeltilmiş sütunlarla 3 ve 4 profilli ayrım aynı çıktı (kodla doğrulandı).\n"]
    L.append("Düzeltilmiş `poi` (yalnızca `poi` bileşeni olan iş türleri):\n")
    L.append("| İş türü | `poi_10dk` toplamı (aday hücreler) | Kendi pozitif POI sayımı toplamı | Düzeltilmiş `poi` toplamı | Kendi sayımın payı | Düzeltilmiş `poi` en küçük değer |")
    L.append("|---|---|---|---|---|---|")
    for t in IS_TURLERI:
        if t in pd_:
            z = pd_[t]
            L.append(f"| {ISIM[t]} | {bin_(z['poi_10dk_toplam'])} | {bin_(z['kendi_toplam'])} | {bin_(z['duzeltilmis_toplam'])} | {yuzde(z['kendi_toplam'] / z['poi_10dk_toplam'])} | {bin_(z['duzeltilmis_min'])} |")
    L.append("")
    L.append("Düzeltilmiş `poi` sütunları iş türleri arasında artık birebir eşit değildir (her biri kendi kategorisini düşer); sütun eşitliği kuralına göre özgü olurlar. "
             "Ama düzeltme `poi_10dk` toplamının yalnızca küçük bir kısmını düşürdüğü için (yukarıdaki pay), özgü sınıfı **biçimseldir**: düzeltilmiş `poi` büyük ölçüde ortak kentsel yoğunluk bilgisi taşımaya devam eder (yakınlık ölçülmedi). "
             "Bu yüzden 'özgü' ifadesi iş türüne özgü ayrışma kanıtı değildir.\n")
    for t in IS_TURLERI:
        L += _sizinti_tur(t, ham["sizinti"][t])
    L.append("Dolaylı sızıntı uyarısı: liste yalnızca bileşen düzeyinde kategori kesişimine bakar. Kategori kesişimi olmasa da pozitiflerle birlikte bulunan kategoriler "
             "(ör. kafe için `shopping_mall` içeren `cekim_noktalari`; ofis ve yazılım ofisi için komşu ofis sayımları) dolaylı ipucu taşıyabilir; bu düzey ölçülmedi. "
             "Ayrıca özellikler 10 dk yürüme eşiğinde sayılır ve hücrenin kendisini de kapsar; kendi kategorisinden sayım çıkarılsa bile ortak yoğunluk bileşenleri "
             "(nüfus, ışık, ulaşım) pozitiflerle ilişkili kalır.\n")
    return L


def degisen_satirlar(birlesik, eski_etiket):
    """İlk tur etiketleriyle karşılaştırma: etiketi değişen satırlar (yön fark etmez)."""
    out = []
    for t in IS_TURLERI:
        m = birlesik[t].merge(eski_etiket[eski_etiket["tur"] == t][["id", "etiket", "gerekce"]].rename(
            columns={"etiket": "eski_etiket", "gerekce": "eski_gerekce"}), on="id", validate="1:1")
        for _, r in m[m["etiket"] != m["eski_etiket"]].sort_values("no").iterrows():
            out.append({"tur": t, "no": int(r["no"]), "ad": r["ad"], "eski": r["eski_etiket"], "yeni": r["etiket"],
                        "kural": r["kural"], "gerekce": r["gerekce"]})
    return out


def kararlar_hesapla(birlesik, birlesik2=None):
    """karar_ajan: tanım 1 ajan etiketi; ks: kesinleştirme sayıları (son_etiket); karar2: tanım 2 (ajan etiketi);
    karar_son: market/kafe-restoran son_etiket'e, ticari ofis/yazılım ofisi tanım 2'ye göre (tanım 2 yoksa tanım 1 ajan etiketine göre)."""
    karar_ajan = {t: yp.kalite_karari(yp.etiket_sayimi(list(birlesik[t]["etiket"]))) for t in IS_TURLERI}
    ks = {t: kesinlestirme_sayilari(birlesik, t) for t in IS_TURLERI}
    karar2 = ({t: yp.kalite_karari(yp.etiket_sayimi(list(birlesik2[t]["etiket"]))) for t in TANIM2_TURLER}
              if birlesik2 is not None else {})
    karar_son = {t: (karar2[t] if t in karar2 else ks[t]["karar"]) for t in IS_TURLERI}
    return karar_ajan, ks, karar2, karar_son


def _dagilim(sy):
    return f"{sy['uygun']} / {sy['şüpheli']} / {sy['uygun değil']}"


def _tanim2_riskleri(ham, birlesik2):
    if birlesik2 is None or "tanim2" not in ham:
        return []
    t2 = ham["tanim2"]
    yz = t2["tur"]["yazilim_ofisi"]
    n_not = sum(int((birlesik2[t]["ajan_notu"] != "").sum()) for t in TANIM2_TURLER)
    n_ek = sum(len(notlu_ek_nolar(birlesik2[t])) for t in TANIM2_TURLER)
    return [
        "Tanım 2 etiketleri, değiştirilmemiş kural tablosuyla verildi; kural tablosu tanım 1 örneğine bakılarak yazılmıştı ve tanım 2 örneğine bakılarak değiştirilmedi. "
        f"Etiketler yalnızca ad, kategori ve güvene dayanır; ajan etikete katılmadığı {n_not} satıra 'ajan notu' yazdı (etiketi değiştirmedi); not yazılan satırların hepsi git dışı tanım 2 kontrol tablosunda görünür "
        f"({n_ek} tanesi etiketi 'uygun' olup seed'li 10 uygunun dışında kaldığı hâlde yalnızca notu nedeniyle eklendi). "
        "Tanım 2 örnekleri de 50 kayıttır; oranların belirsizliği büyüktür (en kötü durumda yaklaşık ±%14).",
        "Tanım 2 pozitif kümeyi daraltır: coworking_space ve information_technology_company kayıtları artık pozitif sayılmaz; yalnızca bu kayıtların bulunduğu hücreler etiketsiz sayılır ve "
        "etiketsiz hücre negatif değildir. Daraltmanın etiketli oran (π_lab) üzerindeki etkisi Bölüm 11.2'dedir.",
        "Tanım 2'de ticari ofis `ofis_yogunlugu` bileşeni, coworking_space'i de içerdiği için (pozitif küme corporate_or_business_office ile kategori kesişimi) tamamen çıkar; "
        "coworking_space'ten ayrı türetilmiş bir bileşen bu adımda kurulmadı. Yazılım ofisinde `sektor_kumesi` aynı nedenle çıkar.",
        f"Yazılım ofisi tanım 2: aday hücrelerdeki software_development kayıtlarının güven ortancası {tr(yz['guven_ortanca'], 2)}, 0,5 altı oranı {yuzde(yz['guven_050_alti_oran'])}; "
        "güven etiketi değiştirmez, yalnızca gerekçeye not düşer. Yazılım kategorisi Overture'da gürültülü olabilir (kategori hataları doğrulanmadı).",
        "Zaman sızıntısı ve döngüsellik tanım 2'de de geçerlidir: tek Overture sürümü, pozitifler ve özellikler aynı anın görüntüsüdür; kendi kategorisinden türeyen bileşenler çıkarılsa bile ortak yoğunluk bileşenleri pozitiflerle ilişkili kalır.",
    ]


def _kesinlestirme_bolumu(sehir, birlesik, ks, kk):
    L = ["## 10. Kesinleştirme: kontrol kararları (market, kafe-restoran)\n",
         f"Dayanak: `tasks/faz5-yerlesim-a-kesinlestirme.md`. Kontrol tablosu kararları **{KONTROL_KARARI_KAYNAGI}** (2026-12-11); bağımsız insan doğrulaması değildir. "
         f"Kararlar ayrı bir katmandır (`models/yerlesim_pozitif_kontrol_karari_{sehir}.json`): öncelik satır kararı > kural kararı > ajan etiketi; kural tablosu "
         f"(`models/yerlesim_pozitif_kural_{sehir}.json`) değişmedi. Etiket dosyasına `kontrol_karari` ve `son_etiket` sütunları eklendi; `etiket` sütunu ajan etiketi olarak kalır. "
         f"Tanım 1 kontrol tablosu (`reports/yerlesim-pozitif-kontrol-{sehir}.md`) ve yedeği yeniden üretilmedi, üzerine yazılmadı.\n"]
    if kk:
        L.append("Kararlar (satır numaraları 50 örneğin `no` sütunudur):\n")
        for t in IS_TURLERI:
            v = (kk or {}).get(t) or {}
            kur = v.get("kural_kararlari") or {}
            sat = v.get("satir_kararlari") or {}
            ps = [f"kural {kid}: {', '.join(map(str, r.get('satirlar', [])))} → {r['karar']}" for kid, r in kur.items()]
            ps += [f"satır {no} → {kar}" for no, kar in sat.items()]
            L.append(f"- {ISIM[t]}: " + ("; ".join(ps) if ps else "kontrol kararı yok (tanım 1 satır etiketlerinde değişiklik yok; sonuç Bölüm 11'de, tanım 2)") + ".")
        L.append("")
    L.append(f"| İş türü | Ajan etiketi: uygun / şüpheli / uygun değil | Kontrol kararı verilen satır | Ajan etiketinden değişen satır | Son etiket: uygun / şüpheli / uygun değil | Eşik sonucu (≥ {yp.ESIK_UYGUN} uygun) | Not |")
    L.append("|---|---|---|---|---|---|---|")
    for t in ("market", "kafe_restoran"):
        k = ks[t]
        L.append(f"| {ISIM[t]} | {_dagilim(k['ajan'])} | {k['kontrol_verilen']} | {len(k['degisen'])} | {_dagilim(k['son'])} | "
                 f"{k['son']['uygun']}/{yp.ORNEK_N}: {yp.esik_metni(k['karar'])} | {tur_notu(t)} |")
    L.append("")
    L.append("Ajan etiketinden değişen satırlar (no, kural, önce → sonra):\n")
    for t in ("market", "kafe_restoran"):
        k = ks[t]
        L.append(f"- {ISIM[t]}: " + (", ".join(f"{no} ({kural}, {e0} → {e1})" for no, kural, e0, e1 in k["degisen"]) or "yok") + ".")
    L.append("")
    L.append(f"- **Market:** son etiketle {ks['market']['son']['uygun']}/{yp.ORNEK_N} 'uygun'; {yp.esik_metni(ks['market']['karar'])}. "
             f"Market 5.4b'de modellenebilir (kullanıcı kararı 2026-12-11). Sonuç: {MARKET_NOTU}.")
    L.append(f"- **Kafe-restoran:** son etiketle {ks['kafe_restoran']['son']['uygun']}/{yp.ORNEK_N} 'uygun'; {yp.esik_metni(ks['kafe_restoran']['karar'])}. "
             f"**Kafe-restoran: {KAFE_KARARI}.** Kafe için endeks kalır; eşik ({ESIK}) değişmedi. "
             f"Kafe yeniden değerlendirmesi 5.4b'den sonra ayrı görevle yapılacak (`{KAFE_YENIDEN}`); bu adımda kafe için başka iş yapılmadı.")
    L.append("- **Ticari ofis, yazılım ofisi:** tanım 1 satır etiketlerinde değişiklik yok (kontrol kararı 0). Bu iki iş türünün kalite kararı tanım 2'nin yeni 50 örneğiyle verilir (Bölüm 11); tanım 1 sonuçları iz için Bölüm 5'te kalır.")
    L.append("- Ad temizliği: eski Ek A, git dışı `reports/yerlesim-pozitif-ornek-" + sehir + ".md` dosyasına taşındı; bu rapor adsızdır.\n")
    return L


def _tanim2_bolumu(sehir, ham, birlesik, birlesik2, kurallar, karar2):
    t2 = ham["tanim2"]
    mt = t2["meta"]
    m = ham["meta"]
    L = ["## 11. Tanım 2 (ticari ofis, yazılım ofisi)\n",
         "Dayanak: `tasks/faz5-yerlesim-a-tanim2.md` (sonuçlardan önce sabit; kullanıcı kararı 2026-12-11). "
         "Ticari ofis pozitif kümesi yalnızca `corporate_or_business_office` (`coworking_space` çıkarıldı); yazılım ofisi yalnızca `software_development` "
         "(`information_technology_company` çıkarıldı). Market ve kafe-restoran tanımları değişmedi. Etiket kuralı, aday hücre evreni ve kalıcı kapalı süzgeci tanım 1 ile aynıdır. "
         "Bu bir vekil etikettir; ciro, satış veya talep tahmini değildir. Model kurulmadı.\n",
         "### 11.1 Tanım ve sabitler\n",
         "| İş türü | Tanım 1 kümesi | Tanım 2 kümesi | Tanım 1'den çıkan kategori: Overture'daki kayıt |",
         "|---|---|---|---|"]
    for t in TANIM2_TURLER:
        v = t2["tur"][t]
        L.append(f"| {ISIM[t]} | {', '.join(mt['tanim1_kumeler'][t])} | {', '.join(mt['kumeler'][t])} | "
                 + ", ".join(f"{k}: {bin_(n)}" for k, n in v["tanim1den_cikan_kategori"].items()) + " |")
    L.append("")
    L.append(f"Yeni örnek seed'i {mt['seed_ornek']} (kimlikler sıralanıp tekilleştirilir, yerine koymasız basit rastgele örnek; evren: tanım 2 pozitif kümesindeki, aday hücrelere düşen POI'ler); "
             f"kontrol tablosunda gösterilecek {yp.UYGUN_GOSTER_N} 'uygun' satırın seed'i {mt['seed_uygun']}. Yeni örnek eski örnekten bağımsız çekildi; örtüşme dışlanmadı.\n")
    L.append("### 11.2 Pozitif POI, pozitif hücre ve etiketli oran (π_lab), tanım 2\n")
    L.append(f"Aday hücre sayısı {bin_(m['aday'])}; bunların {bin_(m['aday_kismi_ilce'])}'i ({yuzde(m['aday_kismi_ilce'] / m['aday'])}) kısmi kapsamlı ilçelerdedir.\n")
    L.append("| İş türü | Tanım | Pozitif POI | Aday hücredeki pozitif POI | Aday dışı pozitif POI | Pozitif hücre | Etiketsiz aday hücre | π_lab | Pozitif hücrelerin kısmi kapsamlı ilçe payı | Pozitif hücrede POI ortanca / p90 / maks | Tek POI'li pozitif hücre |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for t in TANIM2_TURLER:
        for ad, v in (("tanım 2", t2["tur"][t]), ("tanım 1 (iz için)", ham["tur"][t])):
            k = v["kismi"]
            L.append(f"| {ISIM[t]} | {ad} | {bin_(v['poi_pozitif'])} | {bin_(v['poi_aday_hucrede'])} | {bin_(v['poi_aday_disi'])} | {bin_(v['pozitif_hucre'])} | {bin_(v['etiketsiz_hucre'])} | "
                     f"{yuzde(v['pi_lab'])} | {yuzde(k['pozitif_pay'])} ({bin_(k['pozitif_hucre_kismi'])}/{bin_(k['pozitif_hucre'])}) | "
                     f"{tr(v['pozitif_hucre_poi_ortanca'], 0)} / {tr(v['pozitif_hucre_poi_p90'], 0)} / {bin_(v['pozitif_hucre_poi_maks'])} | {bin_(v['tek_poili_hucre'])} ({yuzde(v['tek_poili_hucre'] / v['pozitif_hucre'])}) |")
    L.append("")
    L.append(f"Karşılaştırma için: tüm aday hücrelerin kısmi kapsamlı ilçe payı {yuzde(m['aday_kismi_ilce'] / m['aday'])}. "
             "Güven (Overture `confidence`) dağılımı, aday hücrelerdeki tanım 2 pozitif POI'ler (bilgi amaçlı, süzgeç uygulanmadı):\n")
    L.append("| İş türü | Güven ortanca | Güven 0,5 altı oranı | Güven ≥ 0,5 pozitif POI (aday hücrelerdeki) | Yalnızca güven ≥ 0,5 POI'lerle pozitif aday hücre (π_lab) |")
    L.append("|---|---|---|---|---|")
    for t in TANIM2_TURLER:
        v = t2["tur"][t]
        g = v["guven_050_ustu"]
        L.append(f"| {ISIM[t]} | {tr(v['guven_ortanca'], 2)} | {yuzde(v['guven_050_alti_oran'])} | {bin_(g['poi'])} | {bin_(g['pozitif_hucre'])} ({yuzde(g['pozitif_hucre'] / v['aday'])}) |")
    L.append("")
    L.append("### 11.3 Yeni 50 örnek kalite kontrolü ve eşiğe göre öneri\n")
    L.append(f"Etiketler değiştirilmemiş kural tablosuyla (Bölüm 4.1) verildi; eşik değişmedi (en az {ESIK} 'uygun'). "
             "Aşağıdaki sayılar ajan etiketidir; kullanıcı kontrol tablosundan sonra kesinleşir (`reports/yerlesim-pozitif-kontrol-tanim2-" + sehir + ".md`, git dışı).\n")
    L.append(f"| İş türü | Tanım 2: uygun | şüpheli | uygun değil | Eşik sonucu | Tanım 1 (ajan etiketi; iz için): uygun / şüpheli / uygun değil | Eski örnekle örtüşen kayıt | Ajan notu yazılan satır (hepsi kontrol tablosunda) | Kontrol tablosundaki toplam satır |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for t in TANIM2_TURLER:
        sy = yp.etiket_sayimi(list(birlesik2[t]["etiket"]))
        s1 = yp.etiket_sayimi(list(birlesik[t]["etiket"]))
        o = t2["ortusme"][t]
        L.append(f"| {ISIM[t]} | {sy['uygun']} | {sy['şüpheli']} | {sy['uygun değil']} | {yp.esik_metni(karar2[t])} | {_dagilim(s1)} | {o['ortusen']}/{o['yeni']} | {int((birlesik2[t]['ajan_notu'] != '').sum())} | {len(gosterilen_nolar(birlesik2[t], yp.SEED_UYGUN_T2, True)[0])} |")
    L.append("")
    L.append("Tanım 2 satır numaralarına göre uygulanan kural kimlikleri (kural tablosu değişmedi; numaralar yeni örneğin `no` sütunudur):\n")
    for t in TANIM2_TURLER:
        L.append(f"**{ISIM[t]}**\n")
        gnolar, sec = gosterilen_nolar(birlesik2[t], yp.SEED_UYGUN_T2, True)
        L += kural_tablosu_satirlari(kurallar, t, birlesik2[t], gnolar) if kurallar is not None else []
        L.append("")
        ek = notlu_ek_nolar(birlesik2[t])
        L.append(f"Seed {yp.SEED_UYGUN_T2} ile kontrol tablosuna alınan 'uygun' satırlar (no): {', '.join(map(str, sec))}."
                 + (f" Yalnızca ajan notu nedeniyle eklenen 'uygun' satırlar (no): {', '.join(map(str, ek))}." if ek else "") + "\n")
    L.append("### 11.4 Sızıntı ön listesi (tanım 2)\n")
    L.append("Kural tanım 1 ile aynıdır: değerlendirilen iş türünün kendi pozitif kategorisiyle kesişen kategorilerden türeyen bileşenler modelden tamamen çıkarılır. "
             "Çıkarılan kategori (coworking_space, information_technology_company) artık pozitif olmasa da bileşen kümesi kalan pozitif kategoriyle kesiştiği için bileşen tümüyle çıkar. "
             "Ortak/özgü ayrımı `tools/endeks_ozgu.py::ortak_ozgu_ayrimi` ile (ham sütun değeri eşitliği) yapıldı; düzeltilmiş `poi`, tanım 2 kendi pozitif sayımıyla hesaplandı.\n")
    for t in TANIM2_TURLER:
        L += _sizinti_tur(t, t2["sizinti"][t], "Modelden çıkacak bileşenler (kendi kategorisiyle kesişen)", "####")
    L.append("Kendi kategorisinin `poi_10dk` içindeki payı (10 dk yürüme yarıçapı, aday hücreler; tanım 2):\n")
    L.append("| İş türü | `poi_10dk` toplamı | Kendi pozitif POI sayımı toplamı (tanım 2) | Kendi sayımın payı (tanım 2) | Kendi sayımın payı (tanım 1) | Düzeltilmiş `poi` toplamı (tanım 2) | Kendi sayımı sıfırdan büyük hücre |")
    L.append("|---|---|---|---|---|---|---|")
    p1 = ham.get("poi_duzeltme", {})
    for t in TANIM2_TURLER:
        kp = t2["kendi_pay"][t]
        d2 = t2["poi_duzeltme"].get(t)
        pay1 = yuzde(p1[t]["kendi_toplam"] / p1[t]["poi_10dk_toplam"], 2) if t in p1 else "- (profilde `poi` bileşeni yok; tanım 1 için hesaplanmadı)"
        duz = bin_(d2["duzeltilmis_toplam"]) if d2 else "- (profilde `poi` bileşeni yok)"
        L.append(f"| {ISIM[t]} | {bin_(kp['poi_10dk_toplam'])} | {bin_(kp['kendi_toplam'])} | {yuzde(kp['pay'], 2)} | {pay1} | {duz} | {bin_(kp['kendi_sifirdan_buyuk_hucre'])} |")
    L.append("")
    L.append("Pay küçük olduğu için düzeltilmiş `poi` büyük ölçüde ortak kentsel yoğunluk bilgisi taşımaya devam eder; 'özgü' sınıfı biçimseldir (tanım 1 ile aynı sınırlılık). "
             "Dolaylı sızıntı (komşu ofis sayımları, ortak yoğunluk) ölçülmedi.\n")
    L.append("### 11.5 Sonuç\n")
    for t in TANIM2_TURLER:
        sy = yp.etiket_sayimi(list(birlesik2[t]["etiket"]))
        L.append(f"- {ISIM[t]}: {sy['uygun']}/{yp.ORNEK_N} 'uygun'; {yp.esik_metni(karar2[t])}.")
    L.append("- Eşik ve seed'ler değişmedi; kesin karar kullanıcı kontrol tablosunu inceledikten sonra verilir.\n")
    return L


def model_raporu(sehir, ham, birlesik, test_sayisi, kurallar=None, eski_etiket=None, birlesik2=None, kontrol_kararlari=None):
    m = ham["meta"]
    karar, ks, karar2, karar_son = kararlar_hesapla(birlesik, birlesik2)
    ofis_yaz_ozeti = ("Ticari ofis ve yazılım ofisi: " + "; ".join(
        f"{ISIM[t].lower()} {yp.etiket_sayimi(list(birlesik2[t]['etiket']))['uygun']}/{yp.ORNEK_N} uygun, {yp.esik_metni(karar2[t])}"
        for t in TANIM2_TURLER) + ". ") if birlesik2 is not None else ""
    L = [f"# Faz 5, Adım 5.4a: yerleşim modeli için pozitif tanımı ve kalite kontrolü ({AD_TR.get(sehir, sehir.capitalize())})\n",
         f"Üretici: `tools/yerlesim_pozitif.py`, `tools/yerlesim_pozitif_calistir.py`, `tools/yerlesim_pozitif_rapor.py`. Görev: `tasks/faz5-yerlesim-a.md`, düzeltme: `tasks/faz5-yerlesim-a-duzeltme1.md`, kesinleştirme: `tasks/faz5-yerlesim-a-kesinlestirme.md`, tanım 2: `tasks/faz5-yerlesim-a-tanim2.md`. "
         f"Overture sürümü {m['overture_surum']}; hücre = H3 çözünürlük {m['res']}; sayılar kodla üretildi (`models/yerlesim_pozitif_ham_{sehir}.json`).\n",
         "**Ne değildir:** Bu adımda model kurulmadı, skor veya tahmin üretilmedi. Yalnızca pozitif (mevcut işletme) tanımı, kalitesi ve sızıntı listesi var. "
         "Pozitif etiket bir vekil etikettir; ciro, satış veya talep tahmini değildir. Etiketsiz hücre negatif değildir (pozitif-etiketsiz öğrenme). "
         "Endeks dosyaları, profiller ve ağırlıklar değişmedi.\n",
         "**Sonuç özeti (kesinleştirme ve tanım 2 sonrası):** Market ve kafe-restoran için son etiket (kontrol kararlarıyla: " + KONTROL_KARARI_KAYNAGI + "; Bölüm 10), "
         "ticari ofis ve yazılım ofisi için tanım 2'nin yeni 50 örneği (ajan etiketi; Bölüm 11) kullanıldı. "
         + yp.sonuc_ozeti({t: k for t, k in karar_son.items() if t != "kafe_restoran"}, yp.ESIK_UYGUN, yp.ORNEK_N, ISIM)
         + f" Market: {MARKET_NOTU}. Kafe-restoran bu listeden ayrıdır ve kullanıcıya sorulmaz: {ISIM['kafe_restoran']} {KAFE_KARARI} "
         f"(son etiket {ks['kafe_restoran']['son']['uygun']}/{yp.ORNEK_N} 'uygun', {yp.esik_metni(ks['kafe_restoran']['karar'])}). "
         + ofis_yaz_ozeti
         + "Etiketler yalnızca ad, kategori ve güvene dayanır; 'şüpheli' çoğunlukla 'addan anlaşılmıyor' demektir. Kesin karar kullanıcıdadır; "
         f"tanım 1 kontrol tablosu `reports/yerlesim-pozitif-kontrol-{sehir}.md`, tanım 2 kontrol tablosu `reports/yerlesim-pozitif-kontrol-tanim2-{sehir}.md` (ikisi de git dışı).\n"]
    # --- 1 tanım
    L.append("## 1. Pozitif kategori kümesi (tanım 1)\n")
    L.append("Küme, profilin `rakip_kumelesme.kategoriler` alanıdır (`models/profiller/*.json`); market için endeksin rakip saydığı kategoriler. "
             "Pozitif POI = kümedeki kategoriye sahip ve `permanently_closed` olmayan kayıt (market: marketler dosyasındaki mağaza noktaları; toptan ve mağaza dışı adlar zaten dışarıda). "
             "Kümeleşme bileşeni olan profillerde küme, bileşenin kümesiyle birebir aynı olduğu kodla doğrulandı.\n")
    kap = {t: ham["tur"][t]["kaynak"]["kalici_kapali_cikarilan"] for t in IS_TURLERI}
    L.append("**Kalıcı kapalı süzgeci:** bu Overture sürümünde (" + m["overture_surum"] + ") `permanently_closed` süzgecinin pozitif kümelerden düşürdüğü kayıt sayısı: "
             + ", ".join(f"{ISIM[t].lower()} {bin_(kap[t])}" for t in IS_TURLERI) + " (Overture'daki kategorili kayıtlar üzerinden sayıldı; "
             "geçici kapalı kayıtlar pozitifte kalır: " + ", ".join(f"{ISIM[t].lower()} {bin_(ham['tur'][t]['gecici_kapali'])}" for t in IS_TURLERI) + ").\n")
    L.append("| İş türü | Pozitif kategori kümesi (taxonomy.primary) | Kategori başına pozitif POI |")
    L.append("|---|---|---|")
    for t in IS_TURLERI:
        v = ham["tur"][t]
        kp = ", ".join(f"{k}: {bin_(n)}" for k, n in sorted(v["kategori_poi"].items(), key=lambda x: -x[1]))
        L.append(f"| {ISIM[t]} | {', '.join(v['kategoriler'])} | {kp} |")
    L.append("")
    v = ham["tur"]["market"]["kaynak"]
    L.append(f"Market kaynağı: Overture'da market kategorili kayıt {bin_(v['places_kategorili_kayit'])}; marketler dosyası {bin_(v['marketler_dosyasi'])} "
             f"(kapalı ve mağaza dışı ad süzgeciyle), bunlardan mağaza {bin_(v['magaza'])}, toptan {bin_(v['toptan_disarida'])} (rakip sayımına girmez, pozitife de alınmadı). "
             "`supermarket` kategorisinde bu sürümde kayıt yoktur; süpermarket formatı `superstore` ile beslenir. Format kırılımı Bölüm 3'tedir.\n")
    L.append("**Pozitife alınmayan, veride görülen yakın kategoriler** (yalnızca bilgi; kümeye eklenmedi; ekleme kararı kullanıcıdadır; eklenirse profildeki kümeleşme/sızıntı eşlemesi de değişir):\n")
    L.append("| İş türü | Alınmayan yakın kategori: Overture'daki kayıt sayısı |")
    L.append("|---|---|")
    for t in IS_TURLERI:
        L.append(f"| {ISIM[t]} | " + ", ".join(f"{k}: {bin_(n)}" for k, n in sorted(ham['tur'][t]['alinmayan_yakin_kategoriler'].items(), key=lambda x: -x[1])) + " |")
    L.append("")
    L.append("Kafe-restoran için kümenin dışında kalan çok sayıda restoran alt türü (ör. kebap, pizza, deniz ürünleri, kahvaltı) ve pastane/fırın vardır; küme profildeki beş kategoriyle sınırlı tutuldu. "
             "Bu, pozitifleri eksik sayar (etiketsiz hücreler arasında gerçekte kafe-restoran olanlar vardır); etkisi ölçülmedi.\n")
    # --- 2 etiket kuralı
    L.append("## 2. Etiket kuralı\n")
    L.append("Aday hücre (karar 24: il içi ve nüfus > 0 veya POI > 0) içinde en az bir pozitif POI varsa pozitiftir; diğer aday hücreler etiketsizdir. "
             "Pozitif POI'nin hücresi H3 çözünürlük 9 ile atanır; hücre tablosundaki `poi_toplam` ile tüm POI sayımı bire bir uyuştu "
             f"(uyumsuz hücre {m['poi_toplam_capraz_kontrol']['uyumsuz_hucre']}). Aday olmayan hücrelerdeki (il dışı veya ilçesiz) pozitif POI'ler etiket üretmez.\n")
    # --- 3 sayılar
    L.append("## 3. Pozitif POI, pozitif hücre ve etiketli oran (pi_lab), tanım 1\n")
    L.append(f"Aday hücre sayısı {bin_(m['aday'])}; bunların {bin_(m['aday_kismi_ilce'])}'i ({yuzde(m['aday_kismi_ilce'] / m['aday'])}) kısmi kapsamlı ilçelerdedir.\n")
    L.append("| İş türü | Pozitif POI | Aday hücredeki pozitif POI | Aday dışı pozitif POI | Pozitif hücre | Etiketsiz aday hücre | pi_lab | Pozitif hücrelerin kısmi kapsamlı ilçe payı | Pozitif hücrede POI ortanca / p90 / maks | Tek POI'li pozitif hücre |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for t in IS_TURLERI:
        v = ham["tur"][t]
        k = v["kismi"]
        L.append(f"| {ISIM[t]} | {bin_(v['poi_pozitif'])} | {bin_(v['poi_aday_hucrede'])} | {bin_(v['poi_aday_disi'])} | {bin_(v['pozitif_hucre'])} | {bin_(v['etiketsiz_hucre'])} | "
                 f"{yuzde(v['pi_lab'])} | {yuzde(k['pozitif_pay'])} ({bin_(k['pozitif_hucre_kismi'])}/{bin_(k['pozitif_hucre'])}) | "
                 f"{tr(v['pozitif_hucre_poi_ortanca'], 0)} / {tr(v['pozitif_hucre_poi_p90'], 0)} / {bin_(v['pozitif_hucre_poi_maks'])} | {bin_(v['tek_poili_hucre'])} ({yuzde(v['tek_poili_hucre'] / v['pozitif_hucre'])}) |")
    L.append("")
    L.append(f"Karşılaştırma için: tüm aday hücrelerin kısmi kapsamlı ilçe payı {yuzde(m['aday_kismi_ilce'] / m['aday'])}. "
             "Pozitif hücrelerin payı bu paydan düşüktür; kısmi kapsamlı ilçelerde (analiz dikdörtgeninin kenarı) pozitifler görece az görünür: "
             "bu ilçelerde etiketsiz hücreler arasında kapsam dışı kalan veya Overture'da eksik işletmeler olabilir; nedeni incelenmedi.\n")
    mf = ham["tur"]["market"]["format"]
    L.append("**Market format kırılımı** (formatlar birleşik pozitiftir; kırılım yalnızca raporlanır):\n")
    L.append("| Format | Pozitif POI | Aday hücredeki pozitif POI | Pozitif hücre |")
    L.append("|---|---|---|---|")
    for f in ("mahalle market", "süpermarket", "indirim"):
        L.append(f"| {f} | {bin_(mf[f]['poi'])} | {bin_(mf[f]['poi_aday'])} | {bin_(mf[f]['pozitif_hucre'])} |")
    L.append("")
    L.append("**Güven (Overture `confidence`) dağılımı** (bilgi amaçlı, süzgeç uygulanmadı). 'Aday hücrelerdeki' sütunlar yalnızca aday hücrelerdeki pozitif POI'lerle, 'tüm pozitif' sütunu bölgedeki tüm pozitif POI'lerle sayılmıştır:\n")
    L.append("| İş türü | Güven ortanca (aday hücrelerdeki pozitif POI) | Güven 0,5 altı oranı (aday hücrelerdeki) | Güven ≥ 0,5 pozitif POI (aday hücrelerdeki) | Güven ≥ 0,5 pozitif POI (tüm pozitif) | Yalnızca güven ≥ 0,5 POI'lerle pozitif aday hücre (pi_lab) |")
    L.append("|---|---|---|---|---|---|")
    for t in IS_TURLERI:
        v = ham["tur"][t]
        g = v["guven_050_ustu"]
        L.append(f"| {ISIM[t]} | {tr(v['guven_ortanca'], 2)} | {yuzde(v['guven_050_alti_oran'])} | {bin_(g['poi'])} | {bin_(v['guven_050_ustu_tum']['poi'])} | {bin_(g['pozitif_hucre'])} ({yuzde(g['pozitif_hucre'] / v['aday'])}) |")
    L.append("")
    # --- 4 örnek yöntemi
    L.append("## 4. 50 örnek kalite kontrolü: yöntem (tanım 1)\n")
    L.append(f"Her iş türünün aday hücrelerdeki pozitif POI'lerinden (kimlik sırasına dizilip) seed {yp.SEED_ORNEK} ile {yp.ORNEK_N} kayıt seçildi (yerine koymasız). "
             "Ajan her kaydı yalnızca ad, Overture kategorisi ve güven değerine bakarak, aşağıdaki iş türü başına yazılı **kural tablosuna** göre etiketledi; "
             "kural tablosu bir veri dosyasındadır (`models/yerlesim_pozitif_kural_istanbul.json`) ve etiket dosyası (`models/yerlesim_pozitif_etiket_istanbul.csv`) bu kural tablosunun koddan uygulanmasıyla üretilir; "
             "böylece aynı kalıba aynı etiket verilir. "
             "Kalite eşiği sonuçlardan önce sabitlendi: en az " + ESIK + " 'uygun' ise iş türü devam eder, altındaysa ertelenir ve kullanıcıya sorulur. "
             "Eşik ve seed'ler düzeltmede değişmedi; amaç tutarlılıktır.\n")
    if kurallar is not None:
        L.append("### 4.1 Etiketleme kural tablosu\n")
        L.append(kurallar["aciklama"] + "\n")
        for x in kurallar["genel_notlar"]:
            L.append(f"- {x}")
        L.append("")
        for t in IS_TURLERI:
            gnolar, _ = gosterilen_nolar(birlesik[t])
            L.append(f"**{ISIM[t]}** (varsayılan: {kurallar[t]['varsayilan']['etiket']})\n")
            L += kural_tablosu_satirlari(kurallar, t, birlesik[t], gnolar)
            L.append("")
    # --- 5 sonuç
    L.append(f"## 5. 50 örnek sonucu (tanım 1, ajan etiketi)\n")
    L.append("Bu bölümdeki sayılar tanım 1 örneğinin AJAN etiketidir (kontrol kararlarından önce). Kontrol kararlarından sonraki son durum Bölüm 10'da (market, kafe-restoran), "
             "ticari ofis ve yazılım ofisi için daraltılmış tanımın (tanım 2) sonucu Bölüm 11'dedir.\n")
    L.append(f"| İş türü | Uygun | Şüpheli | Uygun değil | Eşik (≥ {yp.ESIK_UYGUN} uygun) | Ajan etiketine göre öneri (kesinleşmemiş) | Uygun + şüpheli | Not |")
    L.append("|---|---|---|---|---|---|---|---|")
    for t in IS_TURLERI:
        s = yp.etiket_sayimi(list(birlesik[t]["etiket"]))
        if t == "market":
            nt = f"son etiket sonucu Bölüm 10; {MARKET_NOTU}"
        elif t == "kafe_restoran":
            nt = f"Bölüm 10: {KAFE_KARARI}"
        else:
            nt = "tanım 1 (iz için); tanım 2 sonucu Bölüm 11"
        L.append(f"| {ISIM[t]} | {s['uygun']} | {s['şüpheli']} | {s['uygun değil']} | {'altında' if karar[t] == 'ertele' else 'ulaştı'} | **{karar[t]}** | {s['uygun'] + s['şüpheli']} | {nt} |")
    L.append("")
    n_marka = int(birlesik["market"]["marka_kaniti"].sum())
    su = yp.etiket_sayimi(list(birlesik["market"]["etiket"]))
    mg = ham["tur"]["market"]["marka_adda_gecmeyen"]
    L.append("Okuma notları (yorum değil, ölçü ve kısıtlar):\n")
    L.append(f"- 'Şüpheli' çoğunlukla 'ad işletme türünü göstermiyor' demektir; açık yanlış etiket sayısı 'uygun değil' sütunudur (market {su['uygun değil']}, "
             + ", ".join(f"{ISIM[t].lower()} {yp.etiket_sayimi(list(birlesik[t]['etiket']))['uygun değil']}" for t in IS_TURLERI[1:]) + f"). {yp.ORNEK_N} kayıtlık örnek küçüktür; oranlar en kötü durumda yaklaşık ±%14 (%95 aralık) belirsizdir.")
    L.append(f"- Market: şüpheli satırların {n_marka} tanesi kural M4'e bağlıdır (marka alanı dolu ama adda geçmeyen marka). Bu kalıp (marka alanı dolu ama adda geçmeyen) "
             f"pozitif marketlerde {bin_(mg['poi'])} kayıtta ({yuzde(mg['oran'])} pozitif POI) görülüyor; markalar: " + ", ".join(f"{k} {bin_(n)}" for k, n in mg['markalar'].items()) + ". "
             f"Marka alanı kanıtına dayanan kontrol kararıyla (Bölüm 10; {KONTROL_KARARI_KAYNAGI}) bu satırlar 'uygun' sayıldı ve market son etiket 'uygun' sayısı {ks['market']['son']['uygun']} oldu "
             f"({'eşik altında' if ks['market']['karar'] == 'ertele' else 'eşiğe ulaştı'}); bu ajanın etiketi değildir. Market: {MARKET_NOTU}.")
    cw = birlesik["ticari_ofis"][birlesik["ticari_ofis"]["kategori"] == "coworking_space"]
    L.append(f"- Ticari ofis (tanım 1): 'coworking_space' kategorili {len(cw)} örnek kaydın {int((cw['etiket'] != 'uygun').sum())} tanesi 'uygun' etiketi almadı (şüpheli veya uygun değil); "
             "kategori tek başına etiketi değiştirmez, ad kuralları uygulanır ve gerekçeye kategori uyumsuzluğu notu düşülür (kategori hatası olabilir, doğrulanmadı).")
    L.append(f"- Yazılım ofisi (tanım 1): aday hücrelerdeki pozitif POI'lerin güven ortancası {tr(ham['tur']['yazilim_ofisi']['guven_ortanca'], 2)}, 0,5 altı oranı {yuzde(ham['tur']['yazilim_ofisi']['guven_050_alti_oran'])} (Bölüm 3); "
             "güven etiketi değiştirmez, yalnızca gerekçeye not düşülür.")
    L.append("- Eşik kararı değiştirilmedi; öneri eşiğin sabit uygulanmasıdır. Seçenekler (ajan uygulamadı; kullanıcı seçer): (a) pozitif tanımı daraltmak (ör. güven eşiği veya market için ad/marka koşulu), "
             "(b) kümeye kategori eklemek/çıkarmak, (c) kontrol tablosundaki kullanıcı etiketleriyle eşiği yeniden değerlendirmek, (d) iş türünü ertelemek. "
             "Sonraki adımlar: kullanıcı kararlarıyla market kontrol kararı (Bölüm 10) ve ticari ofis/yazılım ofisi tanım 2 (Bölüm 11) uygulandı.\n")
    L.append(f"Kullanıcı kontrol tablosu (tanım 1): `reports/yerlesim-pozitif-kontrol-{sehir}.md` (git dışı, yalnızca okunur; şüpheli ve uygun değil satırların hepsi + {yp.UYGUN_GOSTER_N} uygun satır, boş Kullanıcı sütunuyla, kural özetiyle). "
             f"Örneklerin tamamı git dışı `reports/yerlesim-pozitif-ornek-{sehir}.md` dosyasındadır; bu rapor yalnızca sayıları ve satır numaralarını içerir.\n")
    L += _sizinti_bolumu(ham)
    # --- 7 bilinmeyenler
    L.append("## 7. Bilinmeyenler ve riskler\n")
    for x in [
        f"Etiketler ajanın yazılı kural tablosuyla verdiği değerlendirmedir ve yalnızca ad, kategori, güvene dayanır; işletmenin gerçekte ne olduğu doğrulanmadı. Kural tablosu ilk tur etiketleri ve değerlendirici bulguları görüldükten sonra yazıldı (bilinen satırlardan bağımsız değil); kalıp seçimleri (ör. 'Technology' ve 'inşaat' için şüpheli, pastane/fırın için şüpheli) bir yargıdır ve kullanıcı kontrolüyle değişebilir. Kullanıcı kontrolü yapılana kadar kalite kararı kesin değildir. Örnek {yp.ORNEK_N} kayıttır; oranların belirsizliği büyüktür.",
        "Pozitif etiket yalnızca Overture'da kayıtlı işletmeleri görür; kapsam eksikliği (özellikle Sakarya ve kısmi kapsamlı ilçelerde) ve kategori hataları etiketsiz hücreleri 'gerçekte pozitif' bırakabilir. Etiketsiz hücre negatif değildir.",
        "Pozitif kategori kümeleri profildeki kümelerle sınırlı; dışarıda kalan yakın kategoriler (Bölüm 1) pozitifleri eksik sayar. Kümeye ekleme sızıntı listesini de değiştirir.",
        "Hücre içinde en az bir pozitif POI kuralı tek POI'li hücreleri de pozitif yapar (tek POI'li pozitif hücre oranı Bölüm 3 tablosundadır); tek bir yanlış kayıt hücreyi pozitif yapar.",
        "Zaman sızıntısı: Overture tek sürüm (2026-11-18); pozitifler ve özellikler aynı anın görüntüsüdür, 'önce özellik, sonra açılış' ayrımı yoktur. Zamansal test için OSM dışı bir geçmiş kaynağı seçilmedi (karar 1).",
        "Döngüsellik: kendi kategorisinden türeyen özelliklerin çıkarılması ve `poi` düzeltmesi (Bölüm 6) döngüselliği azaltır, kaldırmaz; ortak yoğunluk bileşenleri pozitiflerle ilişkili kalır. Dolaylı ipuçları ölçülmedi.",
        "Sızıntı listesi ön listedir: ortak/özgü ayrımı yalnızca ham sütun değeri eşitliğine dayanır; özdeş olmayan ama yüksek ilişkili sütunlar özgü sayılır (5.3d sınırlılığı). Düzeltilmiş `poi` bu nedenle biçimsel olarak özgüdür.",
        "Kısmi kapsamlı ilçelerde (analiz dikdörtgeni kenarı) pozitif oranı farklı olabilir; ilçe başına etiket yoğunluğu incelenmedi.",
        "Market: marka alanı ile ad uyumsuzluğu (Bölüm 5) pozitiflerin kalite ölçümünü ada bağlı kılar; Sakarya'da BİM yalnızca 3 kayıt (karar 23), bu Sakarya için ayrıca sınırlılıktır (bu adım yalnızca İstanbul).",
        f"Market sonucu {MARKET_NOTU}: market son etiket 'uygun' sayısı ({ks['market']['son']['uygun']}) eşikle ({yp.ESIK_UYGUN}) {'eşit' if ks['market']['son']['uygun'] == yp.ESIK_UYGUN else 'farklı'}; "
        "tek bir satırın etiketi değişirse sonuç değişir. M4 kontrol kararı Overture marka alanının doğru olduğunu varsayar; marka alanı doğrulanmadı.",
        "Bu rapordaki satır numaraları git dışı dosyalara (kontrol tablosu ve 50 örnek listesi) atıf yapar; işletme adları depoda olmadığı için rapor tek başına yeniden doğrulanamaz.",
        "Depoya ad girmediğini denetleyen tools/ad_taramasi.py 4 karakterden kısa adları taramaz, yalnızca birebir yazımı yakalar ve ikili dosyaları taramaz.",
        f"Kontrol kararları {KONTROL_KARARI_KAYNAGI}dır; bağımsız insan doğrulaması değildir.",
    ] + _tanim2_riskleri(ham, birlesik2):
        L.append(f"- {x}")
    L.append("")
    L.append("## 8. Testler ve dosyalar\n")
    L.append(f"- Test: `pytest -q` {test_sayisi}.\n" if test_sayisi else "- Test: `pytest -q` sonucu çalıştırma sonrası eklenir.\n")
    L.append("- Depoya girecek: `tools/yerlesim_pozitif.py`, `tools/yerlesim_pozitif_calistir.py`, `tools/yerlesim_pozitif_rapor.py`, `tests/test_yerlesim_pozitif.py`, "
             f"`models/yerlesim_pozitif_{sehir}.json`, `models/yerlesim_pozitif_ham_{sehir}.json`, `models/yerlesim_pozitif_kural_{sehir}.json`, "
             f"`models/yerlesim_pozitif_kontrol_karari_{sehir}.json` (kontrol kararı katmanı), `reports/model-faz5-yerlesim-pozitif.md`.")
    L.append("- Git dışı (işletme adı içerir): "
             f"`models/yerlesim_pozitif_ornek_{sehir}.csv`, `models/yerlesim_pozitif_etiket_{sehir}.csv` (sütunlar: ... `kontrol_karari`, `son_etiket`), `models/yerlesim_pozitif_etiket_tur1_{sehir}.csv`, "
             f"`models/yerlesim_pozitif_ornek_tanim2_{sehir}.csv`, `models/yerlesim_pozitif_etiket_tanim2_{sehir}.csv` (ek sütun `ajan_notu`), "
             f"`reports/yerlesim-pozitif-ornek-{sehir}.md` (eski Ek A), `reports/yerlesim-pozitif-kontrol-{sehir}.md` (yalnızca okunur) ve yedeği, `reports/yerlesim-pozitif-kontrol-tanim2-{sehir}.md`.")
    L.append("- Değişmeyenler: endeks dosyaları, profiller, ağırlıklar, kural tablosu, tanım 1 kontrol tablosu ve yedeği. Bu adım git commit yapmaz; model kurmaz.\n")
    L.append("Çalıştırma: `python tools/yerlesim_pozitif_calistir.py hazirla --sehir istanbul`, `... etiketle --sehir istanbul` (kural tablosu + kontrol kararı katmanı), "
             "`... hazirla-tanim2 --sehir istanbul`, `... etiketle-tanim2 --sehir istanbul` (kural tablosunu değiştirmeden), `... rapor --sehir istanbul`.\n")
    # --- 9 düzeltme 1
    if eski_etiket is not None:
        d = degisen_satirlar(birlesik, eski_etiket)
        L.append("## 9. Düzeltme 1\n")
        L.append("Dayanak: `reports/degerlendirme-faz5-yerlesim-pozitif.md` (RED, tur 1) ve `tasks/faz5-yerlesim-a-duzeltme1.md`. Yapılanlar:\n")
        L.append("1. İş türü başına etiketleme kural tablosu yazıldı (Bölüm 4.1) ve 200 satıra koddan aynı biçimde uygulandı. Değerlendiricinin bulduğu kalıplar açıkça kurala bağlandı: "
                 "'Technology/Teknoloji' (ticari ofiste O7, yazılımda Y4), tatlıcı/muhallebici/baklavacı/pastane/fırın (kafede K2), kasap/kuruyemiş/peynirci (markette M5), inşaat ve sektör/esnaf adları (ticari ofiste O8, yazılımda Y2), coworking kategorisi (ticari ofiste kategori tek başına etiketi değiştirmez; gerekçeye not düşülür).")
        L.append("2. Güven tablosu: 'Güven ≥ 0,5' sütunu aday hücrelerdeki pozitiflerle sayıldı (market " + bin_(ham["tur"]["market"]["guven_050_ustu"]["poi"]) + "); tüm pozitiflerle sayım ayrı sütunda.")
        L.append("3. Sonuç özeti ve eşik ifadesi karar sözlüğünden ve eşik sabitinden üretilir; testle sabitlendi.")
        L.append("4. Bölüm 1'e kalıcı kapalı süzgecinin düşürdüğü kayıt sayısı (kodla) eklendi.")
        L.append("5. Sızıntı listesinde `poi_10dk` için karar verilmiş değişiklik (`poi_10dk` eksi iş türünün kendi kategorisi) yazıldı; ortak/özgü ayrımı mevcut ve düzeltilmiş sütunlarla verildi (Bölüm 6).")
        L.append("6. Ticari ofis 11'in gerekçesindeki güven değeri artık koddan gelir (tablodaki değerle aynı biçimde). Gerekçe metinleri kural tablosundan üretildiği için tüm satırların gerekçe sözcükleri yenilendi; "
                 "aşağıdaki tablo yalnızca **etiketi değişen** satırları gösterir.\n")
        s0 = {t: yp.etiket_sayimi(list(eski_etiket[eski_etiket["tur"] == t]["etiket"])) for t in IS_TURLERI}
        L.append(f"**Etiketi değişen satırlar: {len(d)}** (değişikliğin yönü fark etmez; eşik {ESIK}, değişmedi).\n")
        L.append("| İş türü | no | Önce | Sonra | Uygulanan kural | Yeni gerekçe |")
        L.append("|---|---|---|---|---|---|")
        for r in d:
            L.append(f"| {ISIM[r['tur']]} | {r['no']} | {r['eski']} | {r['yeni']} | {r['kural']} | {_h(r['gerekce'])} |")
        L.append("")
        mk_yeni = birlesik["market"]
        mk_old = eski_etiket[eski_etiket["tur"] == "market"][["id", "marka_kaniti"]].rename(columns={"marka_kaniti": "eski_marka"})
        mm = mk_yeni.merge(mk_old, on="id", validate="1:1")
        eklenen = mm[(mm["marka_kaniti"].astype(bool)) & (~mm["eski_marka"].astype(bool))]
        L.append(f"Etiketi değişmediği hâlde kuralı/gerekçesi değişen satır: kural M4'e (marka alanı adda geçmeyen marka) bağlı market satırı {int(mm['eski_marka'].astype(bool).sum())} idi, "
                 f"şimdi {int(mm['marka_kaniti'].astype(bool).sum())}; eklenen satır: " + (", ".join(f"{int(r['no'])} (etiket {r['etiket']}, ilk tur etiketi aynı)" for _, r in eklenen.iterrows()) or "yok")
                 + ". Bu satırın ilk turdaki gerekçesi ad temelliydi; marka alanı bilgisi kural M4 uygulanırken işlendi.\n")
        L.append("| İş türü | İlk tur: uygun / şüpheli / uygun değil | Düzeltme 1: uygun / şüpheli / uygun değil | Öneri (ajan etiketi) | Not |")
        L.append("|---|---|---|---|---|")
        for t in IS_TURLERI:
            s1 = yp.etiket_sayimi(list(birlesik[t]["etiket"]))
            a, b = s0[t], s1
            L.append(f"| {ISIM[t]} | {a['uygun']} / {a['şüpheli']} / {a['uygun değil']} | {b['uygun']} / {b['şüpheli']} / {b['uygun değil']} | {karar[t]} | {tur_notu(t) or '-'} |")
        L.append("")
        L.append("Düzeltme 1'de tanım 1 kontrol tablosu yeniden üretildi; seed " + str(yp.SEED_UYGUN) + " ile seçilen 'uygun' satırlar 'uygun' kümesi değiştiği için bazı iş türlerinde farklıdır (her iş türünün bölümünde yazılı). "
             "Kesinleştirme turunda (Bölüm 10) bu tablo ve yedeği yeniden üretilmedi.\n")
    # --- 10 kesinleştirme, 11 tanım 2
    L += _kesinlestirme_bolumu(sehir, birlesik, ks, kontrol_kararlari)
    if birlesik2 is not None and "tanim2" in ham:
        L += _tanim2_bolumu(sehir, ham, birlesik, birlesik2, kurallar, karar2)
    # --- Ek A taşındı
    L.append("## Ek A. 50 örneğin adlı listesi\n")
    L.append(f"İşletme adları depoya girmez (CLAUDE.md kural 14). Tanım 1'in {len(IS_TURLERI) * yp.ORNEK_N} örneği ve tanım 2'nin {len(TANIM2_TURLER) * yp.ORNEK_N} örneği, "
             f"kodla üretilen git dışı `reports/yerlesim-pozitif-ornek-{sehir}.md` dosyasındadır; bu raporda yalnızca sayılar ve satır numaraları vardır.\n")
    return "\n".join(L), karar_son


def rapor_yaz(sehir, kok=None, yapilandirma=None, test_sayisi=None):
    """Model raporunu, özet JSON'u, git dışı adlı örnek listesini ve (tanım 2 dosyaları varsa) tanım 2 kontrol tablosunu yazar.
    Tanım 1 kontrol tablosunu ve yedeğini YAZMAZ (yalnızca okunur)."""
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    mdl, rpr = kok / "models", kok / "reports"
    ham = json.loads((mdl / f"yerlesim_pozitif_ham_{sehir}.json").read_text(encoding="utf-8"))
    ornek = pd.read_csv(mdl / f"yerlesim_pozitif_ornek_{sehir}.csv")
    etiket = pd.read_csv(mdl / f"yerlesim_pozitif_etiket_{sehir}.csv")
    birlesik = etiketleri_birlestir(ornek, etiket)
    kyol = mdl / f"yerlesim_pozitif_kural_{sehir}.json"
    kurallar = yp.kural_yukle(kyol) if kyol.exists() else None
    eyol = mdl / f"yerlesim_pozitif_etiket_tur1_{sehir}.csv"
    eski = pd.read_csv(eyol) if eyol.exists() else None
    kkyol = mdl / f"yerlesim_pozitif_kontrol_karari_{sehir}.json"
    kk = yp.kontrol_karari_yukle(kkyol) if kkyol.exists() else {}
    # tutarlılık: etiket dosyasındaki son_etiket, kontrol kararı katmanının çıktısıyla aynı olmalı
    if "son_etiket" in etiket.columns:
        yeniden = yp.kontrol_katmani_uygula(etiket[["tur", "no", "etiket", "kural"]], kk)
        if list(yeniden["son_etiket"]) != list(etiket["son_etiket"]):
            raise yp.PozitifHatasi("etiket dosyasındaki son_etiket kontrol kararı katmanıyla uyuşmuyor (etiketle aşamasını yeniden çalıştırın)")
    birlesik2 = None
    o2, e2 = mdl / f"yerlesim_pozitif_ornek_tanim2_{sehir}.csv", mdl / f"yerlesim_pozitif_etiket_tanim2_{sehir}.csv"
    if o2.exists() and e2.exists() and "tanim2" in ham:
        birlesik2 = etiketleri_birlestir(pd.read_csv(o2), pd.read_csv(e2), TANIM2_TURLER)
    metin, karar = model_raporu(sehir, ham, birlesik, test_sayisi, kurallar, eski, birlesik2, kk)
    yaz(rpr / "model-faz5-yerlesim-pozitif.md", metin)
    yaz(rpr / f"yerlesim-pozitif-ornek-{sehir}.md", ornek_listesi(sehir, birlesik, birlesik2))
    if birlesik2 is not None:
        yaz(rpr / f"yerlesim-pozitif-kontrol-tanim2-{sehir}.md", kontrol_tablosu_tanim2(sehir, birlesik2, kurallar))
    karar_ajan, ks, karar2, karar_son = kararlar_hesapla(birlesik, birlesik2)
    ozet = {"meta": ham["meta"], "tur": {}, "sizinti": ham["sizinti"], "poi_duzeltme": ham.get("poi_duzeltme"),
            "uyari": "Vekil etiket; ciro, satış veya talep tahmini değildir. Öneriler kullanıcı kontrolünden sonra kesinleşir."}
    for t in IS_TURLERI:
        v = ham["tur"][t]
        ozet["tur"][t] = {"tanim": 1, "kategoriler": v["kategoriler"], "poi_pozitif": v["poi_pozitif"], "pozitif_hucre": v["pozitif_hucre"],
                          "aday": v["aday"], "pi_lab": v["pi_lab"], "kismi_pay_pozitif": v["kismi"]["pozitif_pay"],
                          "ornek_etiket": ks[t]["ajan"], "esik_uygun": yp.ESIK_UYGUN, "oneri": karar_ajan[t],
                          "not": "tanım 1, ajan etiketi; son durum 'kesinlestirme' ve 'tanim2' anahtarlarında",
                          "kesin_karar": "kullanıcı kontrolünden sonra"}
    ozet["kesinlestirme"] = {t: {"ajan_etiketi": ks[t]["ajan"], "kontrol_karari_verilen_satir": ks[t]["kontrol_verilen"],
                                 "degisen_satir": [{"no": no, "kural": kural, "once": e0, "sonra": e1} for no, kural, e0, e1 in ks[t]["degisen"]],
                                 "son_etiket": ks[t]["son"], "oneri": ks[t]["karar"], "esik_uygun": yp.ESIK_UYGUN,
                                 "kontrol_kararinin_kaynagi": KONTROL_KARARI_KAYNAGI,
                                 "kullanici_karari": tur_notu(t) or None,
                                 "kesin_karar": "kullanıcıda"} for t in ("market", "kafe_restoran")}
    if birlesik2 is not None:
        t2 = ham["tanim2"]
        ozet["tanim2"] = {"meta": t2["meta"], "ortusme": t2["ortusme"], "sizinti": t2["sizinti"], "poi_duzeltme": t2["poi_duzeltme"],
                          "kendi_pay": t2["kendi_pay"], "tur": {}}
        for t in TANIM2_TURLER:
            v = t2["tur"][t]
            ozet["tanim2"]["tur"][t] = {"kategoriler": v["kategoriler"], "poi_pozitif": v["poi_pozitif"], "pozitif_hucre": v["pozitif_hucre"],
                                        "aday": v["aday"], "pi_lab": v["pi_lab"], "kismi_pay_pozitif": v["kismi"]["pozitif_pay"],
                                        "ornek_etiket": yp.etiket_sayimi(list(birlesik2[t]["etiket"])), "esik_uygun": yp.ESIK_UYGUN,
                                        "oneri": karar2[t], "kesin_karar": "kullanıcı kontrolünden sonra"}
    yaz(mdl / f"yerlesim_pozitif_{sehir}.json", json.dumps(ozet, ensure_ascii=False, indent=1, default=float))
    return karar
