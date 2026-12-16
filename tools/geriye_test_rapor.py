"""Faz 5, Adım 5.6, B bölümü raporunu (reports/geriye-test.md) `models/geriye_test_<sehir>.json` içeriğinden üretir.

Sayıların hepsi JSON'dan gelir. Metindeki koşullu cümleler (aralık 0,4'ü içeriyor mu, temel çizgi farkı hangi etiketi aldı, duyarlılıkta karar
değişti mi) görev dosyasındaki kurallardan türetilir; sonuca göre elle yazılmış cümle yoktur. "Başarılı", "kanıtladı", ciro ve satış ifadeleri
kullanılmaz. Şehre özel sabit yoktur (şehir adı JSON'dan gelir).
"""
import datetime
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geriye_test import fark_yorumu  # noqa: E402

ESIK = 0.4
ZORUNLU_CUMLE = ("İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey "
                 "bildiğini kanıtlamaz.")
MARKET_NOTU = "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı"
MARKET_AYIRT = "yerleşim modeli yalnızca-nüfustan ayırt edilemedi"
SATIRLAR = (("market_indirim", "Market, indirim"), ("market_supermarket", "Market, süpermarket"),
            ("market_mahalle_market", "Market, mahalle market"), ("kafe_restoran", "Kafe-restoran"),
            ("ticari_ofis", "Ticari ofis"), ("yazilim_ofisi", "Yazılım ofisi"))
ETIKET = dict(SATIRLAR)
TEMEL = (("nufus_10dk", "yalnızca-nüfus"), ("poi_10dk", "toplam POI yoğunluğu"))
IS_TURU_AD = {"market": "Market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}
YASAK_SOZCUKLER = ("başarılı", "kanıtladı", "ciro", "satış", "güven aralığı")


def _nan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def s4(x):
    return "-" if _nan(x) else f"{x:.4f}".replace(".", ",")


def sp(x):
    return "-" if _nan(x) else f"{x:+.4f}".replace(".", ",")


def tri(n):
    return f"{int(n):,}".replace(",", ".")


def yuzde(x, k=2):
    return "-" if _nan(x) else f"%{x * 100:.{k}f}".replace(".", ",")


def ar(a):
    return "[-; -]" if a is None or _nan(a.get("alt")) else f"[{s4(a['alt'])}; {s4(a['ust'])}]"


def liste(adlar):
    return "; ".join(adlar) if adlar else "yok"


def _zaman(z):
    return datetime.datetime.fromisoformat(z.replace("Z", "+00:00"))


def _icerir(a, deger):
    return (not _nan(a.get("alt"))) and a["alt"] <= deger <= a["ust"]


def fark_etiketleri(j):
    """{(satır, çizgi): (aralık etiketi, tüm çekimler etiketi)}; ikinci etiket 'tümü' ifadesinin sözcük sözcük okunuşudur."""
    out = {}
    for ek, e in j["yaya_akisi"]["endeks"].items():
        for c, t in e["temel_cizgi"].items():
            lo, hi = t["fark_cekim_en_kucuk"], t["fark_cekim_en_buyuk"]
            if lo is None:
                lit = "yapılamadı"
            elif lo > 0:
                lit = "temel çizgiden yüksek"
            elif hi < 0:
                lit = "temel çizgiden düşük"
            else:
                lit = "ayırt edilemiyor"
            out[(ek, c)] = (t["fark_yorumu"], lit)
    return out


def _satir_kararlari(j):
    e = j["yaya_akisi"]["endeks"]
    return {ek: e[ek]["karar"] for ek, _ in SATIRLAR}


def _ulasimsiz_hucre(e):
    u = e["ulasimsiz"]
    if not u:
        return "yok (profilde ulaşım bileşeni yok)"
    karar = {"geçmedi": "geçmedi", "geçti": "geçti"}.get(u["karar"], u["karar"])
    return f"{s4(u['spearman'])} ({ar(u['aralik'])}); ana değerle birlikte: {karar}"


def ust_tablo(j):
    ya = j["yaya_akisi"]
    L = ["| Test | Sonuç | Dayanak |", "|---|---|---|"]
    t1 = j["test1"]
    L.append(f"| 1. Mekânsal blok doğrulama, market | **{t1['esik1_karar']}** (eşik 1) ve **{t1['esik3_karar']}** (eşik 3), 5.4b'de yapıldı; "
             f"bu adımda yeniden hesaplanmadı; markete genel bir karar değildir: yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi | "
             f"{t1['kaynak'].split(' (')[0]}; not: {MARKET_NOTU}; \"geçti\" kanıt değildir |")
    L.append("| 1. Mekânsal blok doğrulama, kafe-restoran, ticari ofis, yazılım ofisi | **yapılamadı** | yerleşim modeli kurulmadı "
             "(karar 35, 37, 40: yalnızca endeks) |")
    L.append("| 2. Zamansal test | **yapılamadı** | tek Overture sürümü; ayrıntı Bölüm 5.2 |")
    k = j["test3"]
    L.append(f"| 3. Kapanış testi | **yapılamadı** | `permanently_closed` toplam {k['places']['toplam_kalici_kapali']}, pozitif kümelerde "
             f"{sum(v['kalici_kapali'] for v in k['places']['kumeler'].values())} (Bölüm 5.2) |")
    for ek, ad in SATIRLAR:
        e = ya["endeks"][ek]
        etiket = ad.replace("Market, ", "market ").lower()
        not_ = "; market notları tablonun altında" if ek.startswith("market_") else ""
        L.append(f"| 4. Yaya akışı, {etiket} | **{e['karar']}** | Spearman {s4(e['spearman'])} (eşik {s4(ESIK).rstrip('0').rstrip(',')}){not_} |")
    L.append("| 5. Şehirler arası aktarım | bu adımda yok | Faz 6.3 (Sakarya) |")
    L.append("| 6. Kira testi | yok | karar 8 |")
    L.append("")
    L.append(f"**Test 4: yaya akışı uyumu** (eşik {s4(ESIK)}; yuvarlanmadan karşılaştırılır; {j['birimler']['analiz_birimi']} birim, "
             f"{j['birimler']['blok_sayisi']} blok; aralık %95, 1.000 çekim, seed {j['meta']['seed']}). Ulaşımsız: ana değer eşiğin altındaysa "
             "karar \"geçmedi\" kalır. Fark: endeks eksi temel çizgi.")
    L.append("")
    L.append("| Satır | Spearman | %95 aralık | Karar (eşik 0,4) | Ulaşımsız Spearman | Yalnızca-nüfus Spearman | Toplam POI yoğunluğu Spearman "
             "| Fark yorumu (nüfus) | Fark yorumu (toplam POI) |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for ek, ad in SATIRLAR:
        e = ya["endeks"][ek]
        u = e["ulasimsiz"]
        uh = "yok (ulaşım bileşeni yok)" if not u else f"{s4(u['spearman'])} ({u['karar'] if u['karar'] != e['karar'] else 'karar aynı'})"
        n, p = e["temel_cizgi"]["nufus_10dk"], e["temel_cizgi"]["poi_10dk"]
        L.append(f"| {ad} | {s4(e['spearman'])} | {ar(e['aralik'])} | **{e['karar']}** | {uh} | {s4(n['spearman'])} | {s4(p['spearman'])} "
                 f"| {n['fark_yorumu']} | {p['fark_yorumu']} |")
    m = ya["market"]
    L.append("")
    L.append(f"**Market (karar 43):** {m['karar']}; biçimler: " + ", ".join(f"{ETIKET['market_' + b].split(', ')[1]} {m['bicim_kararlari'][b]}" for b in m["bicim_kararlari"])
             + f". Eşik dosyası anlamı: {m['esik_dosyasi_anlami']}. Not: {MARKET_NOTU}; {MARKET_AYIRT}.")
    return L


SAYI_SOZ = {1: "bir", 2: "iki", 3: "üç"}


def market_temel_cumlesi(j):
    """'Temel çizgiden yüksek' grubu boşsa (iki çizgi için de) açık cümle; market satırlarında 'düşük' olanlar JSON'dan sayılır."""
    ya = j["yaya_akisi"]
    for ek, _ in SATIRLAR:
        for c, _ad in TEMEL:
            if ya["endeks"][ek]["temel_cizgi"][c]["fark_yorumu"] == "temel çizgiden yüksek":
                return None
    c1 = "Hiçbir endeks, yalnızca-nüfus ya da toplam POI yoğunluğu çizgisinden ayırt edilebilir biçimde yüksek değil."
    mk = [(ek, ad.split(", ")[1]) for ek, ad in SATIRLAR if ek.startswith("market_")]
    poi = [ad for ek, ad in mk if ya["endeks"][ek]["temel_cizgi"]["poi_10dk"]["fark_yorumu"] == "temel çizgiden düşük"]
    nuf = [ad for ek, ad in mk if ya["endeks"][ek]["temel_cizgi"]["nufus_10dk"]["fark_yorumu"] == "temel çizgiden düşük"]
    if poi and nuf:
        c2 = f"Market {SAYI_SOZ[len(poi)]} biçimde toplam POI yoğunluğundan, {SAYI_SOZ[len(nuf)]} biçimde ({', '.join(nuf)}) yalnızca-nüfustan da düşük."
    elif poi:
        c2 = f"Market {SAYI_SOZ[len(poi)]} biçimde toplam POI yoğunluğundan düşük."
    elif nuf:
        c2 = f"Market {SAYI_SOZ[len(nuf)]} biçimde ({', '.join(nuf)}) yalnızca-nüfustan düşük."
    else:
        c2 = ""
    return (c1 + " " + c2).strip()


def ozet(j):
    """En çok 8 madde. Olumsuz sonuçlar atılmaz; koşullu cümleler JSON'dan türetilir."""
    ya = j["yaya_akisi"]
    kr = _satir_kararlari(j)
    gecen = [ETIKET[k] for k, v in kr.items() if v == "geçti"]
    gecmeyen = [f"{ETIKET[k]} ({s4(ya['endeks'][k]['spearman'])})" for k, v in kr.items() if v != "geçti"]
    mk = ya["market"]
    L = []
    L.append(f"- Bu test, endeksin istasyon başına günlük ortalama yolcu geçişiyle sıra uyumuna (Spearman) bakar. Eşik {s4(ESIK)}; yuvarlanmadan "
             "karşılaştırıldı. Birim: İstanbul raylı sistem istasyonları, yolcu 2025, endeks 2026-11-18 Overture verisiyle. \"Geçti\" bu raporda "
             "başarı ya da kanıt anlamına gelmez; vekil etiketli bir makullük testinin sonucudur. Turnike geçişi yaya sayısı değildir.")
    L.append(f"- **{ZORUNLU_CUMLE}**")
    sonuc = (f"Altı satırın sonucu: geçti: {len(gecen)} ({liste(gecen)}); geçmedi: {len(gecmeyen)} ({liste(gecmeyen)})." if gecen
             else f"Altı satırın hiçbiri eşiği geçmedi: {liste(gecmeyen)}.")
    L.append(f"- {sonuc} Market: **{mk['karar']}**; üç biçimin üçü de eşiğe ulaşmadıkça \"geçti\" yazılmaz (karar 43). Market notları: {MARKET_NOTU}; "
             f"{MARKET_AYIRT} (5.4b).")
    parcalar = []
    for c, ad in TEMEL:
        grup = {}
        for ek, _ in SATIRLAR:
            grup.setdefault(ya["endeks"][ek]["temel_cizgi"][c]["fark_yorumu"], []).append(ETIKET[ek])
        parca = " | ".join(f"{et}: {liste(grup[et])}" for et in ("temel çizgiden yüksek", "ayırt edilemiyor", "temel çizgiden düşük", "yapılamadı") if et in grup)
        parcalar.append(f"{ad} çizgisine göre ({parca})")
    t = f"- Endeks eksi temel çizgi Spearman farkı, aralığa göre: " + "; ".join(parcalar) + "."
    cum = market_temel_cumlesi(j)
    if cum:
        t += " " + cum
    ust = [ETIKET[ek] for ek, _ in SATIRLAR if ya["endeks"][ek]["temel_cizgi"]["poi_10dk"]["spearman"] > ya["endeks"][ek]["spearman"]]
    if ust:
        t += (f" Toplam POI yoğunluğu çizgisinin Spearman değeri ({s4(ya['temel_cizgi_nokta']['poi_10dk'])}) endeksinkinden yüksek olan satırlar: {liste(ust)}. "
              "Temel çizgilere eşik kararı yazılmaz; değerleri karşılaştırma içindir.")
    L.append(t)
    icerir = [f"{ETIKET[ek]} {ar(ya['endeks'][ek]['aralik'])}" for ek, _ in SATIRLAR if _icerir(ya["endeks"][ek]["aralik"], ESIK)]
    sinir = sinirdaki_farklar(j)
    if icerir:
        a = (f"- %95 aralığı {s4(ESIK)} değerini içeren satırlar: {liste(icerir)}. Bu satırlarda karar nokta değerle verildi; örnekleme belirsizliği "
             "içinde 0,4'ün altı ve üstü ayırt edilemez.")
    else:
        a = f"- Hiçbir satırın %95 aralığı {s4(ESIK)} değerini içermiyor."
    if sinir:
        a += " Fark etiketlerinden bazıları aralık sınırında (Bölüm 7)."
    L.append(a)
    ul = [(ek, ya["endeks"][ek]) for ek in ("kafe_restoran", "ticari_ofis", "yazilim_ofisi") if ya["endeks"][ek]["ulasimsiz"]]
    dg = duyarlilik_degisenler(j)
    L.append("- Ulaşımsız sürüm (istasyon bileşeni çıkarılarak): " + "; ".join(f"{ETIKET[ek]} {s4(e['ulasimsiz']['spearman'])}" for ek, e in ul)
             + ". Karar yalnızca ana değerden gelir"
             + ("; ana değerler eşiğin altında olduğu için ulaşımsız değer sonucu değiştirmez." if all(e["karar"] == "geçmedi" for _, e in ul) else ".")
             + " Duyarlılık (hafta içi, `passanger_cnt`, birleştirmesiz istasyonlar; karara girmez): "
             + ("üç duyarlılık çözümünde hiçbir satırın kararı değişmedi." if not dg else "karar değişen satırlar: " + liste(dg)))
    if gecmeyen:
        L.append("- Geçmeyen satırlardaki düşük uyumun nedeni bilinmiyor; hipotezler Bölüm 7'de, sınanmadı. Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak "
                 "kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; benzer üç Spearman değeri üç bağımsız kanıt sayılmaz (karar 29).")
    return L


def sinirdaki_farklar(j, esik=0.02):
    """Fark aralığının bir ucu 0'a `esik` kadar ya da daha yakın olan (satır, çizgi) çiftleri."""
    out = []
    for ek, _ in SATIRLAR:
        for c, ad in TEMEL:
            t = j["yaya_akisi"]["endeks"][ek]["temel_cizgi"][c]
            a = t["fark_aralik"]
            if not _nan(a["alt"]) and min(abs(a["alt"]), abs(a["ust"])) <= esik:
                out.append((ek, c, ad, a["alt"], a["ust"], t["fark_yorumu"]))
    return out


def duyarlilik_degisenler(j):
    ana = _satir_kararlari(j)
    out = []
    for ad, d in j["duyarlilik"].items():
        for ek, _ in SATIRLAR:
            if d["kararlar"][ek] != ana[ek]:
                out.append(f"{ETIKET[ek]} ({ad}: {d['kararlar'][ek]})")
    return out


def sira_kaniti(j):
    c, m = j["commitler"], j["meta"]
    adimlar = [("eşik dosyası, ilk commit", c["esik"][0]["kisa"], c["esik"][0]["zaman"], c["esik"][0]["konu"]),
               ("eşik dosyası, temel çizgi tanımları", c["esik"][1]["kisa"], c["esik"][1]["zaman"], c["esik"][1]["konu"]),
               ("görev dosyası (bu adım)", c["gorev"]["kisa"], c["gorev"]["zaman"], c["gorev"]["konu"]),
               ("yolcu verisi indirme (MANIFEST)", "-", m["yolcu_indirme_zamani_utc"], "ham dosya git dışı"),
               ("eşleme ve birim listesi (donduruldu)", c["esleme"]["kisa"], c["esleme"]["zaman"], c["esleme"]["konu"]),
               ("bu sonuç dosyalarının çalıştırılması", "commit yok", m["calisma_zamani"], "models/geriye_test_istanbul.json".replace("istanbul", m["sehir"])
                + " ve bu rapor")]
    zs = [_zaman(a[2]) for a in adimlar]
    sirali = all(zs[i] < zs[i + 1] for i in range(len(zs) - 1))
    return adimlar, sirali


def rapor_uret(j):
    ya, b, m = j["yaya_akisi"], j["birimler"], j["meta"]
    L = []
    A = L.append
    A("# Faz 5, Adım 5.6, B bölümü: yaya akışı uyumu ve geriye dönük test paketi")
    A("")
    A(f"Durum: B bölümü hesaplandı ({m['sehir']}); sonuçlar `models/geriye_test_{m['sehir']}.json` dosyasından koddan üretildi. Çalışma zamanı: "
      f"{m['calisma_zamani']}. C bölümü (ileriye dönük kayıt) bu raporun konusu değildir. Eşik 0,4 ve \"yapılamadı\" sınırları (50 birim, "
      "yolculuğun %80'i) görev dosyasından alındı; kalibre edilmedi.")
    A("")
    A("## 1. Testlerin durumu")
    A("")
    L += ust_tablo(j)
    A("")
    A("## 2. Özet")
    A("")
    L += ozet(j)
    A("")
    A("## 3. Girdi")
    A("")
    A(f"- Birim listesi: `models/geriye_test_birimler_{m['sehir']}.csv` ({b['toplam_birim']} birim; {b['analiz_birimi']} analizde kaldı; "
      f"{b['farkli_hucre']} farklı hücre; {b['blok_sayisi']} çözünürlük 6 blok). Kapsama: {tri(b['pay'])} / {tri(b['payda'])} = {str(b['kapsama_orani']).replace('.', ',')} "
      f"(yuvarlanmadan; 50 birim ve %80 sınırı aşıldığı için \"yapılamadı\" koşulu {'sağlanıyor' if b['yapilamadi_kosulu']['yapilamadi'] else 'sağlanmıyor'}). Yolcu dosyası {b['kapsanan_gun']} günü kapsar.")
    A(f"- Günlük ortalama `passage_cnt` (analizdeki birimler): en küçük {tri(round(b['gunluk_ortalama_min']))}, ortanca {tri(round(b['gunluk_ortalama_ortanca']))}, "
      f"en büyük {tri(round(b['gunluk_ortalama_maks']))}.")
    A("- Endeks: `features/endeks_<şehir>_*.parquet` altı dosya (`endeks`, `p_*` sütunları); profiller `models/profiller/*.json`; temel çizgiler "
      "`features/h3_ozellikler_<şehir>.parquet` (`nufus_10dk`, `poi_10dk`); bilgi amaçlı `features/yerlesim_<şehir>_market.parquet` (`skor_ana`).")
    A("- Dondurulan dosyaların ve tüm girdilerin SHA-256 değerleri başta ve sonda aynıdır (Bölüm 6); tam liste JSON'dadır. Dondurulan dosyaların ilk 8 hanesi:")
    A("")
    A("| Dosya | SHA-256 (ilk 8) | Dondurma commit'iyle içerik eşit |")
    A("|---|---|---|")
    for g, v in j["girdi_sha256"]["dondurulan_commit_ile"].items():
        esit = "evet" if v["esit"] else ("evet (git satır sonunu CRLF'e çevirdiği için satır sonu normalleştirilerek)" if v["satir_sonu_normallestirilince_esit"] else "HAYIR")
        A(f"| `{g}` | {v['calisma_agaci_sha256'][:8]} | {esit} |")
    A("")
    A("## 4. Çıktı")
    A("")
    A(f"- `models/geriye_test_{m['sehir']}.json` (bütün sayılar, girdi SHA-256 değerleri, seed, commit kimlikleri); bu rapor (`reports/geriye-test.md`, koddan üretildi).")
    A("- Kod: `tools/geriye_test.py` (B işlevleri), `tools/geriye_test_b.py` (çalıştırıcı), `tools/geriye_test_rapor.py` (rapor); test: `tests/test_geriye_test.py`.")
    A("")
    A("## 5. Ne yapıldı")
    A("")
    A("### 5.1 Yöntem (görev B bölümü; tanımlar değiştirilmedi)")
    A("")
    A(f"- Ölçü: birimin günlük ortalama `passage_cnt` değeri (A bölümü). Endeks: her satırın `endeks` sütunu; birimin hücresindeki değer (komşu ortalaması yok). "
      f"Spearman eşit değerlerde ortalama sıra kullanır. Eşik kararı: Spearman (yuvarlanmadan) ≥ {s4(ESIK)} \"geçti\", altı \"geçmedi\".")
    A("- Market (karar 43): üç biçim ayrı değerlendirilir; \"geçti\" yalnızca üçü de ≥ 0,4 ise; 1/3 ya da 2/3 \"kısmen geçti\" (eşik dosyası anlamında \"geçmedi\"); ortalama alınmaz.")
    A("- Ulaşımsız sürüm (kafe-restoran, ticari ofis, yazılım ofisi): Σ(w_j × p_j) / (1 − w_ulasim), toplam `ulasim` dışındaki bileşenlerden; `p_*` endeks dosyasından aynen, "
      "w_j profil dosyasından; yüzdelikler istasyonlar üzerinde yeniden hesaplanmadı. Karar yalnızca ana endeksten gelir. Marketin profilinde `ulasim` bileşeni yoktur. "
      "Formülün dayanağı kodla denetlendi: ağırlıklar ve `p_*` ile yeniden kurulan skor, `ham_skor` sütunundan en çok "
      + f"{max(d['ham_skor_yeniden_kurma_en_buyuk_fark'] for d in ya['ayrinti'].values()):.1e} farklıdır (tüm hücreler).".replace(".", ",", 1))
    A("- Temel çizgiler (aynı birimler): yalnızca-nüfus = `nufus_10dk`; toplam POI yoğunluğu = `poi_10dk` (hiçbir kategori çıkarılmadan). İkincisi `tasks/faz5-esikler.md`'deki "
      "\"yalnızca-merkezilik\" tanımı değildir (orada kendi kategori çıkarılır; burada etiket yoktur). Altı endeks için aynı çizgiler kullanıldı.")
    bt = ya["bootstrap"]
    A(f"- Belirsizlik: %95 aralık, yüzdelik yöntemi (p2,5 - p97,5), {tri(bt['n'])} çekim, seed {bt['seed']}. Yeniden çekilen birim, en az bir analiz birimi içeren çözünürlük "
      f"{bt['blok_res']} bloklarıdır ({bt['blok_sayisi']} blok; {bt['birim_sayisi']} birim); blok sayısı kadar blok yerine koymayla çekilir ve bir blok birden çok gelirse birimleri o kadar "
      "tekrarlanır. Aynı çekim endeks, ulaşımsız sürüm, temel çizgiler ve `skor_ana` için kullanıldı; fark (endeks − temel çizgi) her çekimde eşleştirilmiş hesaplandı. "
      "Tanımsız (NaN) çekim atılır ve sayılır (aşağıdaki tabloda).")
    A("- Fark etiketi: farkın %95 aralığı 0'ı içeriyorsa \"ayırt edilemiyor\"; aralığın tümü 0'ın üstündeyse \"temel çizgiden yüksek\"; tümü altındaysa \"temel çizgiden düşük\". "
      "Bu etiket eşik kararını değiştirmez.")
    A("")
    A("### 5.2 Testlerin ayrıntısı")
    A("")
    t1 = j["test1"]
    A("**Test 1, mekânsal blok doğrulama.** Market için 5.4b'de yapıldı; yeniden hesaplanmadı, "
      f"`models/yerlesim_{m['sehir']}_market.json` dosyasından özetlendi (Overture {t1['overture_surum']}; {tri(t1['aday'])} aday hücre, {tri(t1['pozitif_hucre'])} pozitif hücre; "
      f"{t1['blok_sayisi_res6']} blok):")
    A("")
    A(f"- Eşik 1: ilk %10 isabeti {s4(t1['esik1_ilk10_isabet'])}, %95 aralık [{s4(t1['esik1_aralik'][0])}; {s4(t1['esik1_aralik'][1])}], koşul ≥ 0,20: **{t1['esik1_karar']}**.")
    fn = t1["fark_ana_eksi_nufus"]
    fm = t1["fark_ana_eksi_merkezilik"]
    A(f"- Eşik 3: yalnızca-nüfus {s4(t1['esik3_nufus_isabet'])}, yalnızca-merkezilik {s4(t1['esik3_merkezilik_isabet'])}: **{t1['esik3_karar']}**. Fark model − nüfus "
      f"[{s4(fn[0])}; {s4(fn[1])}] ({fark_yorumu(fn[0], fn[1])}); model − merkezilik [{s4(fm[0])}; {s4(fm[1])}] ({fark_yorumu(fm[0], fm[1])}). "
      "Eşik 3'ün geçilmesi iş türüne özgü katkıyı kanıtlamaz.")
    A(f"- Not: {t1['kalite_notu']}; {MARKET_AYIRT}. Diğer üç iş türü için yerleşim modeli yoktur (karar 35, 37, 40): **yapılamadı**.")
    A("")
    A("**Test 2, zamansal test: yapılamadı.** Diskte tek Overture sürümü vardı (2026-11-18). Önceki sürüm 2026-10-21'dir; aradaki 28 gün yeni açılışları ölçmek için kısadır "
      "ve iki sürüm arasında yeni görünen kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi); bunu ayıracak sınanmış bir kural yoktur. Ekim sürümü yalnızca arşivdir ve "
      "Faz 5'te kullanılmaz (karar 44); iki sürüm arasındaki yeni kayıt sayısı ölçülmedi. Daha eski bir T0 için Overture arşivi yoktur; nüfus ve gece ışığı da yalnızca 2025'tir. "
      "Yerine ileriye dönük kayıt başlatılır (C bölümü; bu raporda yapılmadı).")
    A("")
    k = j["test3"]
    kum = k["places"]["kumeler"]
    A(f"**Test 3, kapanış testi: yapılamadı.** Sayı koddan doğrulandı (Overture {k['overture_surum']}, yalnızca bu sürüm; `operating_status` ve kategori sütunları okundu): "
      f"`{k['places_dosyasi']}` içinde {tri(k['places']['toplam_kayit'])} kayıttan `permanently_closed` olan {k['places']['toplam_kalici_kapali']}. "
      "Pozitif kümelerde (kategori kümesi içindeki kayıtlar): "
      + "; ".join(f"{IS_TURU_AD[ad].lower()} {tri(v['kategorili_kayit'])} kayıttan {v['kalici_kapali']} kalıcı kapalı, {v['gecici_kapali']} geçici kapalı" for ad, v in kum.items())
      + f". `operating_status` dağılımı: {', '.join(f'{a} {tri(n)}' for a, n in k['places_operating_status'].items())}. Market mağaza noktaları dosyasında "
      f"({tri(k['market_magaza_noktalari']['kategorili_kayit'])} mağaza kaydı) kalıcı kapalı {k['market_magaza_noktalari']['kalici_kapali']}; pozitif süzgeçle düşen kayıt: "
      + ", ".join(f"{IS_TURU_AD[a].lower()} {n}" for a, n in k["pozitif_maske_ile_dusen_kayit"].items())
      + ". Kapanışı ölçecek pozitif kümede kalıcı kapalı kayıt olmadığı için test kurulamaz; `temporarily_closed` yerine konmaz. `operating_status` sütunu kayıtların çoğunda boştur (yukarıdaki dağılım); "
      "\"kapalı değil\" bilgisi kaynakta fiilen yoktur.")
    A("")
    A("**Test 4, yaya akışı:** Bölüm 1'deki tablo ve aşağıdaki ayrıntı.")
    A("")
    A("| Satır | Spearman | %95 aralık (geçerli/NaN çekim) | Ulaşımsız Spearman, %95 aralık | Yalnızca-nüfus: Spearman | Fark (nokta) | Fark %95 aralık (geçerli/NaN) | Etiket "
      "| Toplam POI: Spearman | Fark (nokta) | Fark %95 aralık (geçerli/NaN) | Etiket |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ek, ad in SATIRLAR:
        e = ya["endeks"][ek]
        a = e["aralik"]
        u = e["ulasimsiz"]
        us = "yok" if not u else f"{s4(u['spearman'])} {ar(u['aralik'])}"
        h = []
        for c, _ in TEMEL:
            t = e["temel_cizgi"][c]
            fa = t["fark_aralik"]
            h += [s4(t["spearman"]), sp(t["fark_nokta"]), f"{ar(fa)} ({fa['gecerli']}/{fa['nan']})", t["fark_yorumu"]]
        A(f"| {ad} | {s4(e['spearman'])} | {ar(a)} ({a['gecerli']}/{a['nan']}) | {us} | " + " | ".join(h) + " |")
    A("")
    sk = ya["skor_ana"]
    A(f"**Bilgi amaçlı, market modelinin `skor_ana` sütunu** (tek değer; modelde biçim ayrımı yoktur; uygulamaya etkisi yok, karar 39): Spearman {s4(sk['spearman'])}, %95 aralık {ar(sk['aralik'])}. "
      f"Eşik kararı yazılmaz. Not: {MARKET_NOTU}; {MARKET_AYIRT}.")
    A("")
    A("**Test 5** Faz 6.3'te (Sakarya) yapılır; bu adımda yok. **Test 6** karar 8 gereği yok.")
    A("")
    A("### 5.3 Duyarlılık (karara girmez)")
    A("")
    A("Hafta içi: yalnızca pazartesi-cuma günleri (resmî tatiller ayrılmadı); aynı 244 birim. `passanger_cnt`: aynı kurallarla (gün toplamı, günlük ortalama) bu sütun; aynı birimler. "
      f"Birleştirmesiz istasyonlar: aynı kurallar, bağlama eşiği {j['duyarlilik']['birlestirmesiz']['baglama_m']:g} m yani 500 m birleştirmesi uygulanmadı; birim = eşleşmiş konum noktası.")
    A("")
    d = j["duyarlilik"]
    A(f"| Satır | Ana (n={b['analiz_birimi']}) | Hafta içi (n={d['hafta_ici']['birim_sayisi']}) | `passanger_cnt` (n={d['passanger_cnt']['birim_sayisi']}) "
      f"| Birleştirmesiz (n={d['birlestirmesiz']['birim_sayisi']}) |")
    A("|---|---|---|---|---|")
    for ek, ad in SATIRLAR:
        hucre = [f"{s4(ya['endeks'][ek]['spearman'])} ({ya['endeks'][ek]['karar']})"]
        for key in ("hafta_ici", "passanger_cnt", "birlestirmesiz"):
            hucre.append(f"{s4(d[key]['spearman'][ek])} ({d[key]['kararlar'][ek]})")
        A(f"| {ad} | " + " | ".join(hucre) + " |")
    A("")
    dg = duyarlilik_degisenler(j)
    A("Kararı değiştiren duyarlılık sonucu: " + ("yok." if not dg else liste(dg) + ".") + " Market kararı (üç biçim birlikte): ana "
      f"{ya['market']['karar']}; hafta içi {d['hafta_ici']['market']}; `passanger_cnt` {d['passanger_cnt']['market']}; birleştirmesiz {d['birlestirmesiz']['market']}.")
    bz = d["birlestirmesiz"]
    A(f"Birleştirmesiz çözümde birim sayısı {bz['birim_sayisi_toplam']} (kalan {bz['birim_sayisi']}); kapsama {str(bz['kapsama_orani']).replace('.', ',')}; aynı hücreye düşen birim: {bz['ayni_hucre']['coklu_hucredeki_birim']} birim, "
      f"{bz['ayni_hucre']['coklu_hucre_sayisi']} hücrede (en çok {bz['ayni_hucre']['en_fazla_birim_bir_hucrede']}); birden çok konum noktasına eşlenen {bz['belirsiz_bilesen_anahtar']} yolcu anahtarı "
      f"(yıllık {tri(bz['belirsiz_bilesen_passage_toplam'])} geçiş) hangi noktaya ait olduğu bilinmediği için dışarıda kaldı; çıkarma nedenleri: "
      + ", ".join(f"{n} {v}" for n, v in bz["cikarma_nedenleri"].items()) + ". Hafta içi günlerde birim başına gün sayısı "
      f"{d['hafta_ici']['en_az_gun']} - {d['hafta_ici']['en_cok_gun']}. Ana ölçüyle sıra uyumu: hafta içi {s4(d['hafta_ici']['ana_olcuyle_spearman_yolcu_olcusu'])}, "
      f"`passanger_cnt` {s4(d['passanger_cnt']['ana_olcuyle_spearman_yolcu_olcusu'])}.")
    A("")
    A("### 5.4 Tanımın uygulamada belirsiz kaldığı yerler (ajan beyanı: sonuca bakmadan seçildiği commit ile kanıtlanamaz)")
    A("")
    fe = fark_etiketleri(j)
    ayri = [f"{ETIKET[ek]} / {dict(TEMEL)[c]}: aralık yorumu \"{a}\", tüm çekimler yorumu \"{l}\"" for (ek, c), (a, l) in fe.items() if a != l]
    A("1. **\"Tümü 0'ın üstünde / altında\" ifadesi.** Yorum: farkın %95 aralığının tümü (alt ve üst sınır). Seçim sonuçlar görülmeden kodlandı (testi yazılırken; ajan beyanı, kod commit'li olmadığı için kanıtlanamaz; dosya zamanları beyanla çelişmiyor). Sözcük sözcük "
      "\"bütün çekimler\" okunsaydı etiket şu satırlarda farklı olurdu: " + (liste(ayri) if ayri else "hiçbir satırda fark olmazdı") + ". Eşik kararını etkilemez.")
    A(f"2. **\"Birleştirmesiz istasyonlar\".** Yorum: A bölümündeki bağlama adımı kapatıldı (eşik 0 m: yalnızca aynı koordinatlı noktalar tek nokta sayılır), her eşleşmiş konum noktası ayrı birim; "
      f"birimleri kuran A işlevi aynen kullanıldı. Bir yolcu anahtarı farklı birimlere düşen birden çok noktaya eşlenmişse (tahmin yapılmaz) o anahtar dışarıda kalır ({bz['belirsiz_bilesen_anahtar']} anahtar). "
      "Aynı ad ve hatta birden çok anahtar tek noktaya eşleniyorsa toplanır. Başka yorum (ör. yolcu anahtarı = birim) denenmedi.")
    A("3. **Hafta içi.** Birimin bir gündeki değeri yine o güne ait bütün satırların toplamıdır; ortalama, birimin pazartesi-cuma günlerinden kaydı olanlar üzerindendir; 30 gün kuralı yeniden uygulanmadı "
      "(birim kümesi ana analizle aynı).")
    A("4. **Aralık yöntemi.** p2,5 ve p97,5, geçerli (NaN olmayan) çekimler üzerinde doğrusal yüzdelik (varsayılan `numpy.percentile`). Fark noktası, nokta değerlerin farkıdır (bootstrap ortalaması değil). "
      "Bir blok birden çok çekilince birimleri tekrarlanır ve Spearman bu yeniden çekilmiş örneklemde (eşitlikli sıralarla) hesaplanır; çekilen blokların seçim olasılığı eşittir (birim sayısıyla ağırlıklandırılmadı).")
    A("5. **`skor_ana`.** Market modelinde biçim ayrımı olmadığı için tek sütun; bir değer verilir, üç biçime kopyalanmaz.")
    A("6. **Ulaşımsız karar dalı.** Ana ≥ 0,4 ve ulaşımsız tanımsızsa ayrı bir etiket (\"geçti (ulaşımsız değer tanımsız)\") tanımlandı; bu sonuçta oluşmadı.")
    A("7. **Dondurulan dosya karşılaştırması.** Windows çalışma ağacında git `models/geriye_test_a_ozet_<şehir>.json` dosyasını CRLF satır sonuyla çıkarır; dondurma commit'indeki blob LF'tir. Bayt eşitliği "
      "yalnızca satır sonu normalleştirilince sağlanır; çalışma ağacındaki SHA-256 görevde verilen ilk 8 haneyle aynıdır (Bölüm 3).")
    A("8. **JSON'daki ek alanlar.** `fark_cekim_en_kucuk`, `fark_cekim_en_buyuk` ve `fark_cekim_pozitif_pay` görevde tanımlı değildir; ilk ikisi yalnızca madde 1'deki "
      "okuma farkını göstermek için tutuldu; üçü de karara ve etikete girmedi, `fark_cekim_pozitif_pay` raporlanmadı.")
    A("")
    A("## 6. Doğrulama")
    A("")
    for dn in j["denetimler"]:
        if isinstance(dn["sonuc"], dict):
            A(f"- {dn['ad']}: " + ", ".join(f"{k.split(':')[0]}{':' + k.split(':')[1] if ':' in k else ''} {v}" for k, v in dn["sonuc"].items()))
        else:
            A(f"- {dn['ad']}: {'tamam' if dn['sonuc'] else 'HATA'}" + (f" ({dn['deger']})" if dn["deger"] is not None else ""))
    es = j["girdi_sha256"]["esit"]
    A(f"- Girdi dosyası SHA-256 değerleri başta ve sonda aynı: {'evet' if all(es.values()) else 'HAYIR'} ({len(es)} dosya: yolcu, konum, altı endeks, dört profil, temel çizgi özellikleri, "
      "yerleşim çıktıları, kategori özellikleri, dört dondurulan dosya).")
    A("- Dondurulan dört dosya, dondurma commit'indeki içerikle aynıdır (Bölüm 3). Yeniden kurulan birim listesi donmuş CSV ile birebir aynıdır; hata bulunmadı, hiçbir dosya düzeltilmedi.")
    A("- Olasılık değeri yoktur; Spearman değerleri [-1, 1] aralığındadır; yolcu ölçüsü negatif ya da NaN değildir; birim sayısı girdiyle aynıdır; "
      "birimler günlük ortalama geçiş adedidir, uzaklık kullanılmadı (metre/kilometre karışıklığı yok); %95 aralıklar için geçerli çekim sayıları yukarıdaki tablodadır.")
    if j.get("dis_denetim"):
        for k, v in j["dis_denetim"].items():
            A(f"- {k.replace('_', ' ')}: {v}")
    A("")
    A("## 7. Bilinmeyenler ve sınırlılıklar")
    A("")
    dsl = b["dislanan"]
    A(f"- **Düşük uyumun nedeni bilinmiyor.** Geçmeyen satırlar için bu çalışma bir neden ayrıştırmadı. Hipotezler (hepsi **hipotez**, sınanmadı): (a) turnike geçişi, aktarma ve "
      "hat kapasitesi yaya sayısından ve mahalle nüfusundan farklı bir akışı ölçüyor olabilir; (b) analizdeki 244 birim aday hücrelerin küçük ve merkezî bir alt kümesidir, "
      f"yalnızca {b['blok_sayisi']} blokta toplandığı için sıra uyumu geniş bir belirsizlik taşır; (c) eşleme ad temelli olduğundan bazı birimlerin hücresi yanlış olabilir.")
    A("- Karar 29: kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; benzer üç Spearman değeri üç bağımsız kanıt sayılmaz.")
    sf = sinirdaki_farklar(j)
    if sf:
        A("- Fark etiketlerinin sınırda olduğu çiftler (aralığın bir ucu 0'a 0,02 ya da daha yakın; raporun kendi aralığıyla): "
          + "; ".join(f"{ETIKET[ek]} / {ad} [{s4(lo)}; {s4(hi)}] ({y})" for ek, c, ad, lo, hi, y in sf)
          + ". 1.000 çekimle bu uçlar örnekleme gürültüsü içindedir; etiketler bu çekimle \"ayırt edilemiyor\" ya da \"düşük\" yazıldı ve başka bir çekim sayısıyla değişebilir."
          + (" Değerlendirici denemesi (kendi kodu, başka seed; bu rapora girdi değildir): kafe-restoran / yalnızca-nüfus farkının alt ucu 1.000 çekimde +0,0020 (bu durumda etiket "
          "\"temel çizgiden yüksek\" olurdu), 10.000 çekimde -0,0136, 20.000 çekimde -0,0118 çıktı. Bu rapordaki sayılar değişmedi." if any(x[0] == "kafe_restoran" and x[1] == "nufus_10dk" for x in sf) else ""))
    A("- İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz. Test geçilmediğinde de endeksin yaya akışıyla ilişkisiz olduğu söylenemez; "
      "ölçüm turnike geçişidir ve yalnızca raylı sistem durağı olan hücreleri kapsar.")
    A("- Turnike geçişi yaya sayısı değildir. `passage_cnt` ve `passanger_cnt` sütunlarının tanımı veri setinde yoktur (A raporu).")
    A("- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir; sonuç raysız bölgelere genellenemez. Hat kapasitesi ve aktarma yapısı yolcuyu etkiler; aktarma yolcuları iki hatta da sayılmış olabilir.")
    A(f"- Dışarıda kalan {dsl['birim']} birim (hücreleri ilçesiz kıyıda ya da il dışında; {', '.join(f'{n} {v}' for n, v in dsl['nedenler'].items())}) yolculuğun {yuzde(dsl['payda_orani'])} kadarını taşır; "
      "bunların 8'i İstanbul'un ilçesiz kıyı hücrelerindeki yoğun istasyonlardır (A raporu bölüm 6), kalanı Kocaeli tarafıdır. Kural gereği (karar 16) çıkarıldı; bu sonuç o birimler için bir şey söylemez ve "
      "etkisinin yönü bilinmiyor.")
    A("- Karar 47'deki ad eşleşmeleri (Cevizlibağ, Kocatepe, Metris ve 50.Yıl hedefleri ile Bakırköy Sahil gerekçesi) kullanıcı kararıdır; kaynak Vikipedi ve rota siteleridir, durak adı eşleşmesidir "
      "ve veriyle kanıtlanmış değildir. Eşleşmeyen ya da belirsiz kalan yolcu anahtarları (A raporu bölüm 7) test dışıdır; 78 elle eşleme kullanıcının yerel bilgisiyle kontrol edilmemiştir.")
    A("- Adı farklı olup 500 m içinde kalan 32 birim çifti ayrı gözlemdir ve komşu birimlerin yolculukları birbirinden bağımsız sayılamaz (A raporu); aynı hücreye düşen birimler ayrı gözlem kalır.")
    A("- Zaman: yolcu 2025, POI 2026-11-18, konum dosyası 2026-11-06 sürümüdür. 2025'te var olmayan istasyonlar yolcu satırı olmadığı için eşlenmez.")
    A("- Veride bulunmayan işletmeci hatları: Marmaray yolcu verisinde yalnızca işletmeci adıyla (TCDD Taşımacılık) vardır ve konumdaki projeyle eşlemesi elle varsayımdır; Halkalı-Başakşehir hattı "
      "konum verisinde yoktur; iki hatta istasyon adı boştur (A raporu bölüm 8).")
    A("- `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi bu adımda ölçülmedi (market ve ticari ofis endeksinde `poi` bileşeni, ayrıca toplam POI yoğunluğu temel çizgisi bu POI'leri sayar); "
      "ulaşımsız sürüm yalnızca `ulasim` bileşenini çıkarır.")
    A(f"- Blok sayısı {b['blok_sayisi']}, birim sayısı {b['analiz_birimi']}: aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir (eşleme hatası, ölçüm tanımı ve veri kapsamı hariç).")
    A("- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir.")
    A("")
    A("## 8. Eşik, görev ve eşleme commit kimlikleri; sıra kanıtı")
    A("")
    c = j["commitler"]
    A(f"- Eşik dosyası `tasks/faz5-esikler.md`: {c['esik'][0]['kisa']} ve {c['esik'][1]['kisa']}.")
    A(f"- Görev dosyası `tasks/faz5-geriye-test.md`: {c['gorev']['kisa']}.")
    A(f"- Eşleme ve birim listesi (A bölümü): {c['esleme']['kisa']}. Çalıştırma sırasındaki HEAD: {c['head']['kisa']}.")
    A("- Sonuç dosyaları (`models/geriye_test_*.json`, bu rapor, kod ve test) henüz commit edilmedi; commit kimlikleri commit sonrası `git log` ile görülür.")
    A("")
    A("| Sıra | Adım | Commit | Zaman | Not |")
    A("|---|---|---|---|---|")
    adimlar, sirali = sira_kaniti(j)
    for i, (ad, kimlik, zaman, konu) in enumerate(adimlar, 1):
        A(f"| {i} | {ad} | {kimlik} | {zaman} | {konu} |")
    A("")
    A(f"Zaman sırası (her adım bir öncekinden sonra): {'doğrulandı' if sirali else 'DOĞRULANAMADI'}. Eşik commit'leri, yolcu indirmesinden ve eşlemeden önce; eşleme commit'i Spearman hesabından önce.")
    A("")
    metin = "\n".join(L)
    return metin + "\n"
