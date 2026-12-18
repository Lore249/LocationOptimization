"""Kapı 5 görsel paketi, ikinci sürüm (karar 50; görev: tasks/faz5-market-tek.md, C bölümü).

Dört iş türü: Market (yeni tek endeks), Kafe-restoran, Ticari ofis, Yazılım ofisi. Yeni skor ya da model hesabı YOKTUR; yalnızca hazır
dosyalar okunur. Çizim ve seçim işlevleri tools/kapi5_gorsel.py'den içe aktarılır; o dosyanın calistir/main yolu (eski çıktıları
yazan) çalıştırılmaz.
Okur: features/endeks_market_tek_<şehir>.parquet, features/endeks_<şehir>_<tür>.parquet (kafe_restoran, ticari_ofis, yazilim_ofisi),
  features/market_tek_ozellik_<şehir>.parquet (rakip_10dk_market), features/yerlesim_<şehir>_market.parquet (skor_ana),
  features/endeks_<şehir>_market_*.parquet (yalnızca eski üç biçimin ilk 10 ilçe dağılımı, bilgi için),
  data/islenmis/hucre_ilce_<şehir>.parquet (varlık denetimi), data/islenmis/ilce_kapsam_<şehir>.csv.
Yazar: reports/kapi5-ilk10-<şehir>-2.md, reports/kapi5-ilk10-<şehir>-2.png, reports/kapi5-ayrisma-<şehir>-2.png ve
  reports/kapi5-ilk10-<şehir>.md dosyasının başındaki `<!-- EK: karar 50 -->` bloğu (alttaki metne dokunulmaz; blok yinelenmez).
Eski kapi5 dosyaları ve PNG'leri yazılmaz. Seçim kuralları kapi5_gorsel.py ile aynıdır (ilk 10: sıra artan, eşitlikte h3 artan;
ayrışma: iki yüzdelikten en az biri 90'dan büyük adaylar, fark en büyük/en küçük 10).
Şehir parametrelidir. Kullanım: python tools/kapi5_gorsel_2.py --sehir istanbul
"""
import argparse
import pathlib
import re
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import kapi5_gorsel as kg  # noqa: E402
from endeks_ozgu import KARAR29_CUMLE as KARAR_51  # noqa: E402  (karar 51 sınırlılık metni; tek kaynak)

MARKET_SATIRI_CUMLESI = "Market satırı yeni tek Market endeksinin sonucudur (reports/geriye-test-market-tek.md)."

KOK = kg.KOK
EK_BASLA = "<!-- EK: karar 50 -->"
EK_BITIR = "<!-- /EK -->"
MARKET_TEK = "market_tek"
TUR_ADLARI_2 = {
    MARKET_TEK: "Market",
    "kafe_restoran": "Kafe-restoran",
    "ticari_ofis": "Ticari ofis",
    "yazilim_ofisi": "Yazılım ofisi",
}
ESKI_MARKET = ("market_indirim", "market_supermarket", "market_mahalle_market")
RAKIP_YOK = "veri kaynağında kayıtlı rakip yok"
RAKIP_SUTUN = "rakip_10dk_market"


def _metinler():
    """Karar 48 / 50 metinleri (dondurulan kayıtla gelen tools/market_tek.py; yalnızca EK bloğu ve rakip notu için). Sınırlılık notu karar 51 metnidir (KARAR_51)."""
    import market_tek as mt
    return mt.KARAR_48, mt.KARAR_48_EK, mt.RAKIP_NOTU, mt.ESKI_YANILTICI_NOT


def rakip_notu(sehir):
    """Karar 50 rakip notu. İstanbul için kararın metni; başka şehirde sayılar o şehrin verisinden yazılır (burada yazılmadı, açıkça belirtilir)."""
    _, _, not_ist, _ = _metinler()
    if sehir == "istanbul":
        return not_ist
    ilk = not_ist.split(". ")[0] + "."
    return ilk + f" {kg.sehir_basligi(sehir)} için BİM kayıt sayısı ve zinciri bilinmeyen mağaza sayısı bu belgede yazılmadı."


# ---------- Veri okuma ----------

def tur_yollari_2(sehir, kok=KOK):
    """[(tür anahtarı, yol)] (Market, Kafe-restoran, Ticari ofis, Yazılım ofisi sırasıyla). Eksik dosyada SystemExit."""
    out = []
    for k in TUR_ADLARI_2:
        y = kok / "features" / (f"endeks_market_tek_{sehir}.parquet" if k == MARKET_TEK else f"endeks_{sehir}_{k}.parquet")
        if not y.exists():
            raise SystemExit(f"endeks dosyası yok: {y.name}")
        out.append((k, y))
    return out


def rakip_tek(sehir, kok=KOK):
    """features/market_tek_ozellik_<şehir>.parquet içindeki rakip_10dk_market (h3 indeksli DataFrame)."""
    d = pd.read_parquet(kok / "features" / f"market_tek_ozellik_{sehir}.parquet", columns=["h3", RAKIP_SUTUN])
    return d.set_index("h3")


def rakip_metni_2(rakip, h3_kodu, tur):
    """Yeni Market türü için 10 dk yürüme çevresindeki rakip sayısı (rakip_10dk_market); 0 ise 'veri kaynağında kayıtlı rakip yok'.
    Diğer türlerin endeksinde rakip sayısı bileşeni yoktur: '-'."""
    if tur != MARKET_TEK:
        return "-"
    if rakip is None or RAKIP_SUTUN not in rakip.columns or h3_kodu not in rakip.index or pd.isna(rakip.at[h3_kodu, RAKIP_SUTUN]):
        return "bilinmiyor"
    v = float(rakip.at[h3_kodu, RAKIP_SUTUN])
    if v == 0:
        return RAKIP_YOK
    return kg.tr_sayi(v, 0) if v == int(v) else kg.tr_sayi(v, 2)


def ilce_dagilimi(df, ilceler):
    """İlk 10 tablosu için 'İlçe n, ...' metni (sayı azalan, eşitlikte ad artan)."""
    sayim = df["adm2_pcode"].map(lambda p: ilceler.get(p, ("bilinmiyor",))[0]).value_counts()
    return ", ".join(f"{ad} {v}" for ad, v in sorted(sayim.items(), key=lambda t: (-t[1], t[0])))


def eski_market_ilk10(sehir, kok=KOK):
    """Eski üç market biçiminin ilk 10 tablosu (yalnızca okunur): {tür: DataFrame}. Dosya yoksa o tür atlanır."""
    out = {}
    for k in ESKI_MARKET:
        y = kok / "features" / f"endeks_{sehir}_{k}.parquet"
        if y.exists():
            out[k] = kg.ilk_n(pd.read_parquet(y, columns=["h3", "adm2_pcode", "sira"]))
    return out


# ---------- EK bloğu (eski kapi5-ilk10 dosyasının başı) ----------

def ek_blok_metni(sehir, yeni_dosya):
    """Eski kapi5-ilk10-<şehir>.md başına konan karar 50 ek bloğu (işaretler dahil)."""
    _, ek, _, yaniltici = _metinler()
    return "\n".join([
        EK_BASLA,
        f"> **Karar 50 eki:** bu dosyadaki üç market biçimi (indirim, süpermarket, mahalle market) bölümleri, ilçe dağılımı ve ayrışma haritasındaki "
        f"mahalle market endeksi {yaniltici}. Yeni tek Market endeksiyle ve dört iş türüyle hazırlanan ikinci sürüm: "
        f"[{yeni_dosya}]({yeni_dosya}). {ek} Bu dosyanın alttaki metni değişmedi; ilk sürümün kaydı olarak kalır.",
        EK_BITIR,
    ])


def ek_blogunu_cikar(metin):
    """EK işaretleri arasındaki bloğu (işaretler ve ardındaki tek boş satır dahil) çıkarır; blok yoksa metin aynen döner."""
    i = metin.find(EK_BASLA)
    if i < 0:
        return metin
    j = metin.find(EK_BITIR, i)
    if j < 0:
        raise ValueError("EK bloğu kapanmamış")
    son = j + len(EK_BITIR)
    m = re.compile(r"(?:\r?\n){2}").match(metin, son) or re.compile(r"\r?\n").match(metin, son)
    if m:
        son = m.end()
    return metin[:i] + metin[son:]


def ek_blogunu_uygula(metin, blok):
    """Varsa eski bloğu çıkarıp yenisini en başa koyar (yinelenmez). Alttaki metin bayt bayt aynı kalır."""
    return blok + "\n\n" + ek_blogunu_cikar(metin)


def ek_blogu_yaz(sehir, yeni_dosya, kok=KOK):
    yol = kok / "reports" / f"kapi5-ilk10-{sehir}.md"
    if not yol.exists():
        return None
    eski = yol.read_bytes().decode("utf-8")
    yeni = ek_blogunu_uygula(eski, ek_blok_metni(sehir, yeni_dosya))
    if yeni != eski:
        yol.write_bytes(yeni.encode("utf-8"))
    return yol


# ---------- Rapor ----------

def _satir(i, r, ilceler, rakip, tur):
    ad = ilceler.get(r["adm2_pcode"], ("bilinmiyor",))[0]
    bil = ", ".join(f"{a} ({kg.tr_sayi(v, 3)})" for a, v in kg.en_etkili_bilesenler(r))
    aralik = f"{kg.tr_sayi(r['sira_p5'], 0)}-{kg.tr_sayi(r['sira_p95'], 0)}"
    return (f"| {i} | {ad} | {r['lat']:.4f} / {r['lng']:.4f} | {aralik} | {bil} | {rakip_metni_2(rakip, r['h3'], tur)} | "
            f"{kg.kapsam_uyarisi(r['adm2_pcode'], ilceler)} | [uydu]({kg.google_baglanti(r['lat'], r['lng'])}) |  |")


def rapor_yaz(sehir, ilk10, ayr, ilceler, n_aday, n_ikisi, n_hucre, png_ilk, png_ayr, eski, kok=KOK, rakip=None, ilce_tr=False):
    """ilk10: {tür: DataFrame}; ayr: (A, B); eski: {eski market türü: ilk 10 DataFrame}. Rapor yolunu döner."""
    _, _, _, yaniltici = _metinler()
    L = []
    a = L.append
    a(f"# Kapı 5 görsel paketi, ikinci sürüm: ilk 10 hücre ve iki skorun ayrıştığı hücreler ({kg.sehir_basligi(sehir)})")
    a("")
    a(f"Durum: üretildi (bu dosya `tools/kapi5_gorsel_2.py` ile koddan üretilir; yeni skor ya da model hesabı yoktur, yalnızca hazır dosyalar okunmuştur). "
      f"Bu sürüm karar 50 sonrası yeni tek Market endeksini kullanır; ilk sürüm [kapi5-ilk10-{sehir}.md](kapi5-ilk10-{sehir}.md) dosyasında silinmeden kalır.")
    a("")
    a("## Neye bakılacak")
    a("")
    a("Bu paket Kapı 5'teki \"ilk 10 hücrenin harita üzerinde mantığı\" ve \"iki skorun ayrıştığı hücreler\" maddeleri içindir. "
      "Her satırdaki uydu bağlantısını açıp hücre merkezine bakın. Gözle sorulacak sorular:")
    a("")
    a("- Orada gerçekten insan ve işyeri yoğunluğu var mı (konut, çarşı, ofis, cadde, istasyon çevresi)?")
    a("- Hücre deniz, mezarlık, orman, boş arazi, askeri alan, sanayi ya da depo alanı, havalimanı, hastane ya da üniversite kampüsü mü?")
    a("- Yanında bir istasyon, okul, hastane, iş merkezi ya da büyük bir cadde var mı? Hücrenin hemen yanında insan yoğunluğu var mı, ama hücrenin kendisi boş mu?")
    a("- Aynı bölge birden çok iş türünün ilk 10'unda görünüyor mu (aşağıdaki \"Ortak hücreler\" bölümü)?")
    a("")
    a("\"Kullanıcı notu\" sütunu boştur; kendi notunuzu yazın. Bu dosya hücrelerin doğru ya da yanlış olduğunu söylemez; yalnızca bakılacak yerleri verir.")
    a("")
    a("## Notlar (her okumada geçerli)")
    a("")
    a("- Endeks **göreli** bir \"ilgili insan yoğunluğu\" göstergesidir; ciro, satış ya da gerçek yaya sayısı değildir. Sıra aralığı (p5-p95) ağırlık oynatmaya göre sıranın hangi aralıkta kaldığını gösterir.")
    a(f"- **Sınırlılık notu (karar 51):** {KARAR_51} {MARKET_SATIRI_CUMLESI}")
    a("- Yaya akışı testinin yeni Market endeksi için sonucu bu belgede yoktur; ayrı raporda verilir.")
    a(f"- **Rakip notu (karar 50):** {rakip_notu(sehir)}")
    a("- Market (karar 50): dört market kategorisinin bütün mağazaları tek rakip kümesidir; indirim, süpermarket ve mahalle market ayrımı yoktur. "
      "Rakip sayısı sütunu `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı) değeridir. Kafe-restoran, ticari ofis ve yazılım ofisi endekslerinde rakip sayısı bileşeni yoktur; sütunda \"-\" yazar.")
    a("- Market yerleşim modeli yalnızca-nüfustan ayırt edilemedi (karar 39); yerleşim modeli yalnızca market için kurulmuştur, kafe, ofis ve yazılım için kurulmadı (karar 35, 37, 40).")
    a("- Kısmi kapsamlı ilçelerde (karar 17) tabloda \"kısmi kapsam\" uyarısı ilçenin kapsama oranıyla birlikte yazılır.")
    a(f"- Aday hücre sayısı {kg.tr_sayi(n_hucre)}; yalnızca ilin ilçelerine düşen hücreler (karar 16).")
    a("- Bileşen sütunu: `katki_*` değerlerinin en büyük üçü (bileşen adı ve `katki_*` değeri; ham dosyadaki adlarla, aksansız).")
    a("")
    a("## Haritalar")
    a("")
    a(f"- İlk 10 hücre, dört satır (her satır bir iş türü): `{png_ilk}`")
    a(f"- İki skorun ayrıştığı hücreler (endeks tarafı yeni Market endeksi, model tarafı yerleşim modelinin `skor_ana` değeri), A ve B satırı: `{png_ayr}`")
    a("- Her satırın solundaki genel görünümde yakın duran hücreler (aralarında en çok 2,5 km, zincirleme) kesikli çerçeveli bir küme olarak K1, K2... diye işaretlenir; kümedeki her hücre sağdaki yakın plan panelinde numarasıyla görünür. Tek kalan hücreler genel görünümde numarasıyla gösterilir. Etiket kutuları hiçbir hedef hücreyi örtmez; kod bunu hem yerleştirirken hem çizimden sonra denetler.")
    a("- Zemin: aday hücrelerde ham nüfus bileşeninin gri tonu (log ölçek); OSM karosu ya da OSM verisi kullanılmadı (karar 9). Ölçek her panelde ayrıdır.")
    a("")
    a("## Özet: ilçe dağılımı")
    a("")
    a("| İş türü | İlk 10'un ilçe dağılımı |")
    a("|---|---|")
    for k, df in ilk10.items():
        a(f"| {TUR_ADLARI_2.get(k, k)} | {ilce_dagilimi(df, ilceler)} |")
    a("")
    if eski:
        a("### Eski üç market biçiminin ilk 10 ilçe dağılımı")
        a("")
        a(f"Bu üç biçim {yaniltici}. İlk sürümdeki sonuçlar silinmedi ve bilgi için aşağıda verilir; ayrıntı ve haritalar: [kapi5-ilk10-{sehir}.md](kapi5-ilk10-{sehir}.md). "
          f"Bu üç satır yeni Market satırının yerine geçmez.")
        a("")
        a("| Eski market biçimi | İlk 10'un ilçe dağılımı | Not |")
        a("|---|---|---|")
        for k, df in eski.items():
            a(f"| {kg.TUR_ADLARI.get(k, k)} | {ilce_dagilimi(df, ilceler)} | {yaniltici} |")
        a("")
    a("## Ortak hücreler (aynı hücrenin kaç iş türünde ilk 10'a girdiği)")
    a("")
    tum = pd.concat([df.assign(tur=k) for k, df in ilk10.items()])
    g = tum.groupby("h3").agg(n=("tur", "size"), tur=("tur", lambda s: ", ".join(TUR_ADLARI_2.get(x, x) for x in s)),
                              lat=("lat", "first"), lng=("lng", "first"), adm2_pcode=("adm2_pcode", "first")).reset_index()
    dag = g["n"].value_counts().sort_index()
    sayi_sozu = {1: "Tek", 2: "İki", 3: "Üç", 4: "Dört"}.get(len(ilk10), kg.tr_sayi(len(ilk10)))
    a(f"{sayi_sozu} listede toplam {kg.tr_sayi(len(tum))} giriş, {kg.tr_sayi(len(g))} ayrı hücre. Hücre başına giriş sayısı: " +
      ", ".join(f"{int(k)} iş türünde: {int(v)} hücre" for k, v in dag.items()) + ".")
    a("")
    cok = g[g["n"] >= 2].sort_values(["n", "h3"], ascending=[False, True], kind="mergesort")
    if len(cok):
        a("| Hücre merkezi (enlem / boylam) | İlçe | Kaç iş türünde | Hangi iş türlerinde |")
        a("|---|---|---|---|")
        for r in cok.itertuples():
            a(f"| {r.lat:.4f} / {r.lng:.4f} | {ilceler.get(r.adm2_pcode, ('bilinmiyor',))[0]} | {r.n} | {r.tur} |")
    else:
        a("Birden çok iş türünün ilk 10'unda yer alan hücre yok.")
    a("")
    baslik = ("| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |\n"
              "|---|---|---|---|---|---|---|---|---|")
    a("## Her iş türü için ilk 10")
    a("")
    for k, df in ilk10.items():
        a(f"### {TUR_ADLARI_2.get(k, k)}")
        a("")
        a(baslik)
        for i, (_, r) in enumerate(df.iterrows(), 1):
            a(_satir(i, r, ilceler, rakip, k))
        a("")
        if k == MARKET_TEK:
            a(f"Rakip sayısı: `features/market_tek_ozellik_{sehir}.parquet` içindeki `{RAKIP_SUTUN}` değeri. Rakip sayısı 0 olan hücrede \"{RAKIP_YOK}\" yazar; "
              "bu, çevrede market olmadığı anlamına gelmez (karar 50 rakip notu yukarıda).")
            a("")
    A, B = ayr
    a("## İki skorun ayrıştığı hücreler (yalnızca market)")
    a("")
    a("Yalnızca market için yerleşim modeli vardır; diğer üç iş türü için bu bölüm yoktur (karar 35, 37, 40). "
      "Karşılaştırılan iki skor: yeni tek Market endeksi (`endeks`) ve yerleşim modelinin ana skoru (`skor_ana`). "
      f"İlk sürümdeki (mahalle market endeksi tarafıyla yapılmış, {yaniltici}) ayrışma haritası [kapi5-ilk10-{sehir}.md](kapi5-ilk10-{sehir}.md) dosyasında kalır.")
    a("")
    a("Seçim kuralı (sonuca bakmadan sabit, ilk sürümle aynı): "
      f"{kg.tr_sayi(n_hucre)} aday hücrede endeks ve `skor_ana` için ortalama-sıra yüzdeliği (0-100, yüksek = iyi) hesaplanır; "
      "fark = endeks yüzdeliği - skor yüzdeliği. Yalnızca iki yüzdelikten en az biri 90'dan büyük olan hücreler (ilk %10) "
      f"arasından seçilir (bu hücre sayısı: {kg.tr_sayi(n_aday)}; ikisinde de ilk %10'da olan: {kg.tr_sayi(n_ikisi)}). "
      "A grubu: fark en büyük 10 hücre (endeks yüksek, model düşük). B grubu: fark en küçük (en negatif) 10 hücre (model yüksek, endeks düşük). Eşitlikte h3 metni artan sıra.")
    a("")
    a("Not: yerleşim modeli yalnızca-nüfustan ayırt edilemedi (karar 39). Ayrışan hücrelere bakmak, iki skorun neyi farklı gördüğünü anlamak içindir; "
      "hangisinin doğru olduğunu göstermez. Endeks göreli bir göstergedir; ciro değildir.")
    a("")
    bt = ("| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, Market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ad, df, ek in (("A", A, "Endeks yüksek, model düşük"), ("B", B, "Model yüksek, endeks düşük")):
        a(f"### {ad}: {ek}")
        a("")
        a(bt)
        for i, (_, r) in enumerate(df.iterrows(), 1):
            il = ilceler.get(r["adm2_pcode"], ("bilinmiyor",))[0]
            bil = ", ".join(f"{x} ({kg.tr_sayi(v, 3)})" for x, v in kg.en_etkili_bilesenler(r))
            a(f"| {ad}{i} | {il} | {r['lat']:.4f} / {r['lng']:.4f} | {kg.tr_sayi(r['y_endeks'], 1)} | {kg.tr_sayi(r['y_skor'], 1)} | "
              f"{kg.tr_sayi(r['fark'], 1)} | {kg.tr_sayi(r['sira'])} ({kg.tr_sayi(r['sira_p5'])}-{kg.tr_sayi(r['sira_p95'])}) | {bil} | "
              f"{rakip_metni_2(rakip, r['h3'], MARKET_TEK)} | {kg.kapsam_uyarisi(r['adm2_pcode'], ilceler)} | "
              f"[uydu]({kg.google_baglanti(r['lat'], r['lng'])}) |  |")
        a("")
    a("## Üretim")
    a("")
    a(f"`python tools/kapi5_gorsel_2.py --sehir {sehir}`. Girdi: `features/endeks_market_tek_{sehir}.parquet`, `features/endeks_{sehir}_<kafe_restoran|ticari_ofis|yazilim_ofisi>.parquet`, "
      f"`features/market_tek_ozellik_{sehir}.parquet`, `features/yerlesim_{sehir}_market.parquet` (`skor_ana`), `data/islenmis/ilce_kapsam_{sehir}.csv` (kapsam durumu ve oranı). "
      f"Eski üç market biçiminin ilk 10 ilçe dağılımı `features/endeks_{sehir}_market_*.parquet` dosyalarından yalnızca okunarak yazıldı. "
      + ("İlçe adları: Türkçe yazım, `tools/endeks_calistir.py` `ilce_adlari` işlevinin okuduğu sınır dosyasından (`adm2_name1`)."
         if ilce_tr else "İlçe adları: sınır dosyası okunamadığı için aksansız yazımla (`ilce_kapsam` csv)."))
    a("")
    yol = kok / "reports" / f"kapi5-ilk10-{sehir}-2.md"
    yol.write_text("\n".join(L), encoding="utf-8")
    return yol


def calistir(sehir, kok=KOK, yeniden=False):
    turler = tur_yollari_2(sehir, kok)
    ilceler, ilce_tr = kg.ilce_tablosu(sehir, kok)
    rakip = rakip_tek(sehir, kok)
    ilk10, tum = {}, {}
    for k, yol in turler:
        df = pd.read_parquet(yol)
        if df["h3"].duplicated().any():
            raise ValueError(f"{k}: h3 tekil değil")
        tum[k] = df
        ilk10[k] = kg.ilk_n(df)
    taban = tum[MARKET_TEK]
    pd.read_parquet(kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet", columns=["h3"])   # varlık denetimi
    zemin = kg.zemin_hazirla(taban)
    paneller = []
    for k, df in ilk10.items():
        h = df[["h3", "lat", "lng"]].copy()
        h["etiket"] = [str(i) for i in range(1, len(h) + 1)]
        paneller.append((TUR_ADLARI_2[k], h))
    cikti = kok / "reports"
    png_ilk = cikti / f"kapi5-ilk10-{sehir}-2.png"
    png_ayr = cikti / f"kapi5-ayrisma-{sehir}-2.png"
    for p in (png_ilk, png_ayr, cikti / f"kapi5-ilk10-{sehir}-2.md"):
        if p.exists() and not yeniden:
            raise SystemExit(f"çıktı var, üzerine yazılmaz: {p.name}")
    ozet_ilk = kg.ilk10_haritasi(zemin, paneller, png_ilk,
                                 f"Her iş türünün ilk 10 hücresi ({kg.sehir_basligi(sehir)}); göreli endeks, ciro değil")
    sk = pd.read_parquet(kok / "features" / f"yerlesim_{sehir}_market.parquet", columns=["h3", "skor_ana"])
    A, B, n_aday, n_ikisi = kg.ayrisma_sec(taban, sk)
    for df, p in ((A, "A"), (B, "B")):
        df["etiket"] = [f"{p}{i}" for i in range(1, len(df) + 1)]
    ozet_ayr = kg.ayrisma_haritasi(zemin, A, B, png_ayr,
                                   f"İki skorun ayrıştığı hücreler: Market endeksi (tek endeks) ve yerleşim modeli ({kg.sehir_basligi(sehir)})")
    eski = eski_market_ilk10(sehir, kok)
    rapor = rapor_yaz(sehir, ilk10, (A, B), ilceler, n_aday, n_ikisi, len(taban),
                      f"reports/{png_ilk.name}", f"reports/{png_ayr.name}", eski, kok, rakip=rakip, ilce_tr=ilce_tr)
    ek = ek_blogu_yaz(sehir, rapor.name, kok)
    return {"rapor": rapor, "ek_dosya": ek, "ilk10": ilk10, "A": A, "B": B, "n_aday": n_aday, "n_ikisi": n_ikisi,
            "png": [png_ilk, png_ayr], "ilceler": ilceler, "eski": eski, "harita_ozet": (ozet_ilk, ozet_ayr)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sehir", required=True)
    ap.add_argument("--yeniden", action="store_true", help="yalnızca bu aracın kendi -2 çıktılarının üzerine yazmaya izin verir")
    s = ap.parse_args()
    r = calistir(s.sehir, yeniden=s.yeniden)
    print("rapor:", r["rapor"].name, "| png:", ", ".join(p.name for p in r["png"]), "| ek blok:", r["ek_dosya"].name if r["ek_dosya"] else "yok")
    print("aday (ilk %10 en az birinde):", r["n_aday"], "| ikisinde de:", r["n_ikisi"])
    for k, df in r["ilk10"].items():
        print("ilk 10 ilçe:", TUR_ADLARI_2[k], "|", ilce_dagilimi(df, r["ilceler"]))
    for k, df in r["eski"].items():
        print("eski ilk 10 ilçe:", kg.TUR_ADLARI[k], "|", ilce_dagilimi(df, r["ilceler"]))
    for o in r["harita_ozet"]:
        print("panel/küme:", [(x["panel"], x["kume"]) for x in o["ozet"]], "| eksen:", o["ax_sayisi"], "| etiket:", o["etiket_sayisi"])


if __name__ == "__main__":
    main()
