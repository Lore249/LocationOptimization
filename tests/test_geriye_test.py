"""tools/geriye_test.py testleri (Faz 5, Adım 5.6, A bölümü). Ad ve sayılar UYDURMADIR; ağ ve gerçek veri yok."""
import datetime
import math
import pathlib
import sys
from fractions import Fraction

import h3
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import geriye_test as gt  # noqa: E402
from mesafe import haversine_m  # noqa: E402

M_PER_DERECE = 111195.0797  # ekvatorda 1 derece (R = 6371008.8 m)
GUN0 = datetime.date(2025, 1, 1)


def _gun(i):
    return GUN0 + datetime.timedelta(days=i)


def _satir(i, hat, ad, deger, yil=2025):
    g = _gun(i)
    return {"transaction_year": str(yil), "transaction_month": str(g.month), "transaction_day": str(g.day),
            "line": hat, "station_name": ad, "passage_cnt": str(deger)}


def _nokta(ad, lon_m, proje="P1", lat=0.0):
    """Ekvatorda doğuya lon_m metre kaydırılmış uydurma nokta."""
    return {"ad": ad, "proje": proje, "lat": lat, "lon": lon_m / M_PER_DERECE}


# ------------------------------------------------------------------ ad normalizasyonu
def test_ad_normalize_turkce_karakter_ve_buyuk_kucuk():
    assert gt.ad_normalize("Çağlayan") == "caglayan"
    assert gt.ad_normalize("ŞİŞLİ") == "sisli"
    assert gt.ad_normalize("IĞDIR") == "igdir"
    assert gt.ad_normalize("Öğüt Üçyüz") == "ogut ucyuz"


def test_ad_normalize_yon_ve_giris_ekleri_sondan_kirpilir():
    assert gt.ad_normalize("Alfa Güney") == "alfa"
    assert gt.ad_normalize("ALFA DOĞU") == "alfa"
    assert gt.ad_normalize("Alfa (Batı)") == "alfa"
    assert gt.ad_normalize("Alfa Kuzey Giriş") == "alfa"
    assert gt.ad_normalize("Alfa Giriş 2") == "alfa"


def test_ad_normalize_sondaki_rakamlar_kirpilir_basta_olanlar_kalir():
    assert gt.ad_normalize("Alfa-1") == "alfa"
    assert gt.ad_normalize("Alfa 2 Batı") == "alfa"
    assert gt.ad_normalize("Alfa Batı 3") == "alfa"
    assert gt.ad_normalize("4 Alfa 2 Güney") == "4 alfa"
    assert gt.ad_normalize("15.Alfa") == "15 alfa"


def test_ad_normalize_basta_yon_sozcugu_kalir():
    assert gt.ad_normalize("Doğu Sanayi") == "dogu sanayi"
    assert gt.ad_normalize("Batı Sanayi Kuzey") == "bati sanayi"


def test_ad_normalize_noktalama_ve_bosluk():
    assert gt.ad_normalize("  Alfa   Beta.  ") == "alfa beta"
    assert gt.ad_normalize("Alfa - Beta") == "alfa beta"
    assert gt.ad_normalize("Taşoluk   GUNEY") == "tasoluk"


def test_ad_normalize_hepsi_yon_ise_bos_birakilmaz_ve_bos_girdi():
    assert gt.ad_normalize("Batı") == "bati"
    assert gt.ad_normalize("") == ""
    assert gt.ad_normalize(None) == ""
    assert gt.ad_normalize("   ") == ""


# ------------------------------------------------------------------ bağlama ve bileşenler
def test_baglanti_500_m_sinirinda_dahil_ustunde_degil():
    a, b = _nokta("alfa", 0), _nokta("alfa", 500)
    d = float(haversine_m(a["lat"], a["lon"], b["lat"], b["lon"]))
    assert gt.baglanti_bilesenleri([a, b], d) == [[0, 1]]            # tam sınır: <= dahil
    assert gt.baglanti_bilesenleri([a, b], d - 1e-6) == [[0], [1]]   # sınırın hemen altı: bağlanmaz


def test_varsayilan_baglama_esigi_500_m_sabit():
    # parametre verilmeden: 499 m bağlanır, 501 m bağlanmaz (görev dosyası A.4: 500 m varsayım)
    assert gt.BAGLAMA_M == 500.0
    yakin = [_nokta("alfa", 0), _nokta("alfa", 499)]
    uzak = [_nokta("alfa", 0), _nokta("alfa", 501)]
    assert gt.baglanti_bilesenleri(yakin) == [[0, 1]]
    assert gt.baglanti_bilesenleri(uzak) == [[0], [1]]


def test_zincirleme_baglanti_tek_bilesen():
    # 0-400-800 m: uçlar 800 m (bağlı değil) ama araya giren nokta zincirler
    n = [_nokta("alfa", 0), _nokta("alfa", 400), _nokta("alfa", 800)]
    assert gt.baglanti_bilesenleri(n, 500.0) == [[0, 1, 2]]


def test_zincir_kopunca_ayri_bilesen():
    n = [_nokta("alfa", 0), _nokta("alfa", 400), _nokta("alfa", 1000)]
    assert gt.baglanti_bilesenleri(n, 500.0) == [[0, 1], [2]]


def test_adi_ayni_ama_uzak_noktalar_ayri_birim():
    n = [_nokta("alfa", 0), _nokta("alfa", 20000)]
    assert gt.baglanti_bilesenleri(n, 500.0) == [[0], [1]]


def test_adi_farkli_yakin_noktalar_baglanmaz():
    n = [_nokta("alfa", 0), _nokta("beta", 10)]
    assert gt.baglanti_bilesenleri(n, 500.0) == [[0], [1]]


def test_bilesen_sirasi_deterministik_ve_bos_girdi():
    n = [_nokta("beta", 0), _nokta("alfa", 5), _nokta("beta", 5)]
    assert gt.baglanti_bilesenleri(n, 500.0) == [[0, 2], [1]]
    assert gt.baglanti_bilesenleri([], 500.0) == []


# ------------------------------------------------------------------ birim hücresi
def test_birim_hucresi_nokta_ortalamasi():
    p, q = (41.0, 29.0), (41.0, 29.0 + 400 / (M_PER_DERECE * math.cos(math.radians(41.0))))
    beklenen = h3.latlng_to_cell((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 9)
    assert gt.birim_hucresi([p, q]) == beklenen


def test_birim_hucresi_ayni_koordinat_bir_kez_sayilir():
    p, q = (41.0, 29.0), (41.0, 29.0 + 800 / (M_PER_DERECE * math.cos(math.radians(41.0))))
    ortak = gt.birim_hucresi([p, q])
    assert gt.birim_hucresi([p, p, p, q]) == ortak          # ağırlıklı ortalama olsaydı p'ye kayardı
    assert gt.birim_hucresi([p]) == h3.latlng_to_cell(p[0], p[1], 9)


def test_birim_hucresi_cozunurluk_9_ve_bos_hata():
    assert h3.get_resolution(gt.birim_hucresi([(41.0, 29.0)])) == 9
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.birim_hucresi([])


# ------------------------------------------------------------------ satır ayıklama
def test_satir_coz_gecerli_ve_sifir_degerli():
    g, v, neden = gt.satir_coz(_satir(0, "H", "A", 12), 2025)
    assert (g, v, neden) == (GUN0, 12, None)
    g, v, neden = gt.satir_coz(_satir(3, "H", "A", 0), 2025)
    assert (g, v, neden) == (_gun(3), 0, None)          # 0 geçerli kayıttır


@pytest.mark.parametrize("deger,neden", [("-1", "negatif"), ("-0.5", "negatif"), ("abc", "sayiya_cevrilemedi"),
                                         ("", "sayiya_cevrilemedi"), ("nan", "sayiya_cevrilemedi"),
                                         ("inf", "sayiya_cevrilemedi"), (None, "sayiya_cevrilemedi")])
def test_satir_coz_bozuk_ve_negatif(deger, neden):
    s = _satir(0, "H", "A", 1)
    s["passage_cnt"] = deger
    g, v, n = gt.satir_coz(s, 2025)
    assert v is None and n == neden


def test_satir_coz_eksi_sifir_sifirdir():
    s = _satir(0, "H", "A", 1)
    s["passage_cnt"] = "-0"
    assert gt.satir_coz(s, 2025)[1:] == (0, None)


def test_satir_coz_tarih_bozuk_ve_yil_disi():
    s = _satir(0, "H", "A", 5)
    s["transaction_month"], s["transaction_day"] = "2", "30"
    assert gt.satir_coz(s, 2025)[2] == "tarih_bozuk"
    s = _satir(0, "H", "A", 5)
    s["transaction_day"] = "x"
    assert gt.satir_coz(s, 2025)[2] == "tarih_bozuk"
    assert gt.satir_coz(_satir(0, "H", "A", 5, yil=2024), 2025)[2] == "yil_disi"


# ------------------------------------------------------------------ gün toplamı, ortalama, 30 gün
def test_gun_toplami_ve_ortalama_sifir_gun_sayilir():
    kayit = [(_gun(0), 10), (_gun(0), 5), (_gun(1), 0), (_gun(2), 25)]
    top = gt.gun_toplamlari(kayit)
    assert top == {_gun(0): 15, _gun(1): 0, _gun(2): 25}
    oz = gt.birim_ozeti(top)
    assert oz["gun_sayisi"] == 3                          # 0 değerli gün de sayılır
    assert oz["yillik_toplam"] == 40
    assert oz["gunluk_ortalama"] == pytest.approx(40 / 3)


def test_birim_ozeti_bos_hata():
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.birim_ozeti({})


def test_otuz_gun_kurali_sinir():
    assert gt.gun_kurali_gecer(30) is True
    assert gt.gun_kurali_gecer(29) is False


# ------------------------------------------------------------------ kapsama ve "yapılamadı"
def test_kapsama_orani_tam_kesir():
    assert gt.kapsama_orani(80, 100) == Fraction(4, 5)
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.kapsama_orani(1, 0)


def test_yapilamadi_birim_siniri_50():
    assert gt.yapilamadi_kosulu(49, 90, 100)["yapilamadi"] is True
    assert gt.yapilamadi_kosulu(50, 90, 100)["yapilamadi"] is False
    assert gt.yapilamadi_kosulu(51, 90, 100)["yapilamadi"] is False


def test_yapilamadi_kapsama_siniri_080():
    assert gt.yapilamadi_kosulu(60, 80, 100)["yapilamadi"] is False       # tam 0,80: yapılamadı değil
    assert gt.yapilamadi_kosulu(60, 79, 100)["yapilamadi"] is True
    # yuvarlanmadan: 0,7999999 -> yapılamadı
    assert gt.yapilamadi_kosulu(60, 7999999, 10000000)["yapilamadi"] is True
    assert gt.yapilamadi_kosulu(60, 8000001, 10000000)["yapilamadi"] is False


def test_yapilamadi_ikisi_birden_ve_nedenler():
    s = gt.yapilamadi_kosulu(10, 1, 100)
    assert s["yapilamadi"] is True and len(s["nedenler"]) == 2
    s = gt.yapilamadi_kosulu(60, 90, 100)
    assert s["yapilamadi"] is False and s["nedenler"] == []
    assert s["kapsama_orani"] == pytest.approx(0.9)


# ------------------------------------------------------------------ otomatik eşleme
HAT_PROJE = {"HAT-A": ["PA"], "HAT-B": ["PB1", "PB2"]}
NOKTALAR = [
    {"ad": "Alfa", "proje": "PA", "lat": 0.0, "lon": 0.0},
    {"ad": "Beta", "proje": "PA", "lat": 0.0, "lon": 0.001},
    {"ad": "Gama", "proje": "PB1", "lat": 0.0, "lon": 0.1},
    {"ad": "Gama", "proje": "PB2", "lat": 0.0, "lon": 0.1001},
    {"ad": "Alfa", "proje": "PX", "lat": 0.0, "lon": 0.5},
]


def test_esle_otomatik_ad_ve_hat():
    s = gt.esle_otomatik([("HAT-A", "ALFA Güney"), ("HAT-A", "Zeta"), ("HAT-X", "Alfa"), ("HAT-A", "")],
                         NOKTALAR, HAT_PROJE)
    assert s[("HAT-A", "ALFA Güney")]["durum"] == "eşleşti"
    assert s[("HAT-A", "ALFA Güney")]["hedefler"] == [("Alfa", "PA")]       # PX'teki Alfa hat dışı
    assert s[("HAT-A", "Zeta")]["durum"] == "eşleşmedi"
    assert s[("HAT-X", "Alfa")]["durum"] == "eşleşmedi"                      # hat konum verisinde tanımsız
    assert s[("HAT-A", "")]["durum"] == "eşleşmedi"                          # boş ad eşleşmez


def test_esle_otomatik_birden_cok_proje_ayni_ad_hepsi_hedef():
    s = gt.esle_otomatik([("HAT-B", "Gama 1")], NOKTALAR, HAT_PROJE)
    assert s[("HAT-B", "Gama 1")]["hedefler"] == [("Gama", "PB1"), ("Gama", "PB2")]


# ------------------------------------------------------------------ eşleme tablosu
def _tablo(*satirlar):
    return [dict(zip(("yolcu_hat", "yolcu_istasyon", "konum_ad", "konum_proje", "yontem", "durum", "gerekce"), s))
            for s in satirlar]


def test_esleme_coz_hedef_noktalar_ve_hatalar():
    t = _tablo(("HAT-A", "Alfa", "Alfa", "PA", "otomatik", "eşleşti", ""),
               ("HAT-A", "Zeta", "", "", "elle", "eşleşmedi", "konumda yok"),
               ("HAT-A", "Eta", "", "", "elle", "belirsiz", "iki aday"))
    c = gt.esleme_coz(t, NOKTALAR)
    assert c[("HAT-A", "Alfa")]["durum"] == "eşleşti"
    assert c[("HAT-A", "Alfa")]["nokta_idx"] == [0]
    assert c[("HAT-A", "Zeta")]["nokta_idx"] == []
    assert c[("HAT-A", "Eta")]["durum"] == "belirsiz"
    bozuk = _tablo(("HAT-A", "Alfa", "Yok", "PA", "elle", "eşleşti", "x"))
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.esleme_coz(bozuk, NOKTALAR)               # konumda olmayan hedef
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.esleme_coz(_tablo(("HAT-A", "Alfa", "Alfa", "PA", "elle", "eşleşti", "")), NOKTALAR)   # elle ama gerekçesiz
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.esleme_coz(_tablo(("HAT-A", "Alfa", "", "", "otomatik", "eşleşti", "")), NOKTALAR)     # eşleşti ama hedef yok
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.esleme_coz(_tablo(("HAT-A", "Alfa", "Alfa", "PA", "otomatik", "belki", "")), NOKTALAR)  # bilinmeyen durum


# ------------------------------------------------------------------ uçtan uca (uydurma)
def _kur(satirlar, noktalar, tablo, h3_durum=None, **kw):
    return gt.birimleri_kur(satirlar, noktalar, gt.esleme_coz(tablo, noktalar), h3_durum or {}, yil=2025, **kw)


def _tum_hucreler(noktalar_idx, noktalar, aday=True):
    """Her noktanın tek-nokta hücresini aday yapan h3_durum."""
    return {h3.latlng_to_cell(noktalar[i]["lat"], noktalar[i]["lon"], 9): ("X1", aday) for i in noktalar_idx}


def test_birimleri_kur_temel_akis_ve_sayilar():
    nk = [{"ad": "Alfa", "proje": "PA", "lat": 41.0, "lon": 29.0},
          {"ad": "Beta", "proje": "PA", "lat": 41.05, "lon": 29.05}]
    tablo = _tablo(("HAT-A", "Alfa 1", "Alfa", "PA", "elle", "eşleşti", "ek"),
                   ("HAT-A", "Beta", "Beta", "PA", "otomatik", "eşleşti", ""),
                   ("HAT-A", "Zeta", "", "", "elle", "eşleşmedi", "konumda yok"))
    satirlar = []
    for i in range(40):                                   # Alfa: 40 gün, her gün 10
        satirlar.append(_satir(i, "HAT-A", "Alfa 1", 10))
    for i in range(20):                                   # Beta: yalnız 20 gün -> 30 gün kuralı
        satirlar.append(_satir(i, "HAT-A", "Beta", 7))
    satirlar.append(_satir(0, "HAT-A", "Zeta", 100))      # eşleşmeyen: paydada
    satirlar.append(_satir(1, "HAT-A", "Alfa 1", -5))     # negatif: çıkar
    satirlar.append(_satir(2, "HAT-A", "Alfa 1", "abc"))  # bozuk: çıkar
    hd = _tum_hucreler([0, 1], nk)
    s = _kur(satirlar, nk, tablo, hd)
    assert s["satir_sayilari"] == {"toplam": 63, "gecerli": 61, "negatif": 1, "sayiya_cevrilemedi": 1,
                                   "tarih_bozuk": 0, "yil_disi": 0}
    assert s["payda"] == 40 * 10 + 20 * 7 + 100
    birimler = {b["birim"]: b for b in s["birimler"]}
    assert set(birimler) == {"Alfa", "Beta"}
    a, b = birimler["Alfa"], birimler["Beta"]
    assert (a["gun_sayisi"], a["gunluk_ortalama"], a["yillik_toplam"], a["cikarma_nedeni"]) == (40, 10, 400, "")
    assert (b["gun_sayisi"], b["yillik_toplam"]) == (20, 140)
    assert "30" in b["cikarma_nedeni"]
    assert s["kalan_birim"] == 1
    assert s["pay"] == 400
    assert s["kapsama_orani"] == pytest.approx(400 / 640)
    assert s["yapilamadi"]["yapilamadi"] is True          # 1 birim < 50
    esl = s["eslesmeyenler"]
    assert [(e["hat"], e["istasyon"], e["passage_toplam"]) for e in esl] == [("HAT-A", "Zeta", 100)]
    assert esl[0]["pay_orani"] == pytest.approx(100 / 640)


def test_otuz_gun_kurali_birlestirmeden_sonra():
    # iki giriş (iki yolcu adı) aynı noktaya eşlenir: her biri 20 gün, 10 gün ortak -> birleşik 30 gün
    nk = [{"ad": "Alfa", "proje": "PA", "lat": 41.0, "lon": 29.0}]
    tablo = _tablo(("HAT-A", "Alfa 1", "Alfa", "PA", "otomatik", "eşleşti", ""),
                   ("HAT-A", "Alfa 2", "Alfa", "PA", "otomatik", "eşleşti", ""))
    satirlar = [_satir(i, "HAT-A", "Alfa 1", 1) for i in range(0, 20)]
    satirlar += [_satir(i, "HAT-A", "Alfa 2", 2) for i in range(10, 30)]
    s = _kur(satirlar, nk, tablo, _tum_hucreler([0], nk))
    (b,) = s["birimler"]
    assert b["gun_sayisi"] == 30 and b["cikarma_nedeni"] == ""
    assert b["yillik_toplam"] == 20 * 1 + 20 * 2
    # günlük toplam ortak günlerde 1+2=3; ortalama = (10*1 + 10*3 + 10*2)/30
    assert b["gunluk_ortalama"] == pytest.approx((10 * 1 + 10 * 3 + 10 * 2) / 30)
    # birleşik tam 29 gün: dışarıda
    sat29 = [_satir(i, "HAT-A", "Alfa 1", 1) for i in range(0, 20)] + [_satir(i, "HAT-A", "Alfa 2", 2) for i in range(10, 29)]
    s2 = _kur(sat29, nk, tablo, _tum_hucreler([0], nk))
    assert s2["birimler"][0]["gun_sayisi"] == 29 and "30" in s2["birimler"][0]["cikarma_nedeni"]
    assert s2["kalan_birim"] == 0


def test_zincirleme_aktarma_tek_birim_hatlar_birlesir():
    # Aynı normalize ad, iki hat, 300 m arayla; bir de aynı adlı 20 km uzakta
    nk = [_nokta("Merkez", 0, "PA", 41.0), _nokta("Merkez Kuzey", 300, "PB", 41.0), _nokta("Merkez", 20000, "PC", 41.0)]
    for n in nk:
        n["lon"] += 29.0
    tablo = _tablo(("HAT-A", "Merkez", "Merkez", "PA", "otomatik", "eşleşti", ""),
                   ("HAT-B", "Merkez", "Merkez Kuzey", "PB", "elle", "eşleşti", "ek adı"))
    # uzak Merkez'e ayrı yolcu adı
    tablo += _tablo(("HAT-A", "Merkez Uzak", "Merkez", "PC", "elle", "eşleşti", "uzak"))
    satirlar = [_satir(i, "HAT-A", "Merkez", 5) for i in range(31)]
    satirlar += [_satir(i, "HAT-B", "Merkez", 3) for i in range(31)]
    satirlar += [_satir(i, "HAT-A", "Merkez Uzak", 1) for i in range(31)]
    s = _kur(satirlar, nk, tablo, _tum_hucreler([0, 1, 2], nk))
    ad = {b["birim"]: b for b in s["birimler"]}
    assert len(s["birimler"]) == 2
    assert s["birim_noktalari"]                           # birleşim tablosu için
    birlesik = [b for b in s["birimler"] if "|" in b["hatlar"]]
    assert len(birlesik) == 1 and birlesik[0]["hatlar"] == "HAT-A|HAT-B"
    assert birlesik[0]["yillik_toplam"] == 31 * 8
    assert ad  # ayrı iki birim


def test_adli_ayni_uzak_noktalar_ayri_birim_ayri_yolcu():
    # tek yolcu adı, adı aynı iki uzak noktaya eşlenirse bileşen belirsiz -> eşleşmeyen (belirsiz_bilesen)
    nk = [_nokta("Merkez", 0, "PA", 41.0), _nokta("Merkez", 20000, "PA", 41.0)]
    for n in nk:
        n["lon"] += 29.0
    tablo = _tablo(("HAT-A", "Merkez", "Merkez", "PA", "otomatik", "eşleşti", ""))
    satirlar = [_satir(i, "HAT-A", "Merkez", 5) for i in range(31)]
    s = _kur(satirlar, nk, tablo, _tum_hucreler([0, 1], nk))
    assert s["birimler"] == []
    assert s["eslesmeyenler"][0]["neden"] == "belirsiz_bilesen"


def test_aday_ve_il_ici_kontrolu_ve_ayni_hucre_sayisi():
    nk = [{"ad": "Alfa", "proje": "PA", "lat": 41.0, "lon": 29.0},
          {"ad": "Beta", "proje": "PA", "lat": 41.0, "lon": 29.00002},    # aynı hücre
          {"ad": "Gama", "proje": "PA", "lat": 41.1, "lon": 29.1},        # aday değil
          {"ad": "Delta", "proje": "PA", "lat": 41.2, "lon": 29.2},       # il dışı (adm2 yok)
          {"ad": "Eta", "proje": "PA", "lat": 41.3, "lon": 29.3}]         # ızgarada yok
    tablo = _tablo(*[("H", n["ad"], n["ad"], "PA", "otomatik", "eşleşti", "") for n in nk])
    satirlar = [_satir(i, "H", n["ad"], 4) for n in nk for i in range(31)]
    c = lambda n: h3.latlng_to_cell(n["lat"], n["lon"], 9)  # noqa: E731
    hd = {c(nk[0]): ("X1", True), c(nk[2]): ("X1", False), c(nk[3]): (None, False)}
    s = _kur(satirlar, nk, tablo, hd)
    nedenler = {b["birim"]: b["cikarma_nedeni"] for b in s["birimler"]}
    assert nedenler["Alfa"] == "" and nedenler["Beta"] == ""
    assert "aday" in nedenler["Gama"]
    assert "il_disi" in nedenler["Delta"]
    assert "izgara" in nedenler["Eta"]
    assert s["kalan_birim"] == 2
    assert s["ayni_hucre"]["coklu_hucre_sayisi"] == 1 and s["ayni_hucre"]["coklu_hucredeki_birim"] == 2
    assert s["pay"] == 2 * 31 * 4 and s["payda"] == 5 * 31 * 4
    assert s["kapsama_orani"] == pytest.approx(0.4)


def test_hat_sutunu_ve_negatif_kontrolu_ve_olasilik_yok():
    nk = [{"ad": "Alfa", "proje": "PA", "lat": 41.0, "lon": 29.0}]
    tablo = _tablo(("H", "Alfa", "Alfa", "PA", "otomatik", "eşleşti", ""))
    satirlar = [_satir(i, "H", "Alfa", i % 3) for i in range(60)]           # 0 değerli günler dahil
    s = _kur(satirlar, nk, tablo, _tum_hucreler([0], nk))
    (b,) = s["birimler"]
    assert b["gun_sayisi"] == 60 and b["yillik_toplam"] == sum(i % 3 for i in range(60))
    assert b["gunluk_ortalama"] >= 0 and b["yillik_toplam"] >= 0


def test_tabloda_olmayan_yolcu_anahtari_hata():
    nk = [{"ad": "Alfa", "proje": "PA", "lat": 41.0, "lon": 29.0}]
    tablo = _tablo(("H", "Alfa", "Alfa", "PA", "otomatik", "eşleşti", ""))
    with pytest.raises(gt.GeriyeTestHatasi):
        _kur([_satir(0, "H", "Yok", 1)], nk, tablo, {})


def test_esleme_tablosu_tekrar_anahtar_yalniz_ayni_durumla():
    # aynı yolcu anahtarı için birden çok hedef satırı serbest (Esenler tipi); çelişen durum hata
    nk = NOKTALAR
    ok = _tablo(("HAT-B", "Gama", "Gama", "PB1", "otomatik", "eşleşti", ""),
                ("HAT-B", "Gama", "Gama", "PB2", "otomatik", "eşleşti", ""))
    assert gt.esleme_coz(ok, nk)[("HAT-B", "Gama")]["nokta_idx"] == [2, 3]
    cel = _tablo(("HAT-B", "Gama", "Gama", "PB1", "otomatik", "eşleşti", ""),
                 ("HAT-B", "Gama", "", "", "elle", "eşleşmedi", "x"))
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.esleme_coz(cel, nk)


def test_konum_noktalari_yalniz_mevcut_hat():
    gj = {"features": [
        {"geometry": {"type": "Point", "coordinates": [29.0, 41.0]},
         "properties": {"ISTASYON": "Alfa", "PROJE_ADI": "P1", "PROJE_ASAMA": "Mevcut Hattaki İstasyon"}},
        {"geometry": {"type": "Point", "coordinates": [29.1, 41.1]},
         "properties": {"ISTASYON": "Beta", "PROJE_ADI": "P2", "PROJE_ASAMA": "İnşaat Aşamasında"}}]}
    n = gt.konum_noktalari(gj)
    assert n == [{"ad": "Alfa", "proje": "P1", "lat": 41.0, "lon": 29.0}]


# =============================================================== B bölümü (yaya akışı uyumu)
import numpy as np  # noqa: E402


def test_spearman_esit_siralarla_ortalama_sira():
    # x'te iki eşit değer: sıralar [1; 2,5; 2,5; 4]; el hesabı 4,5 / sqrt(22,5) = 0,948683...
    r = gt.spearman([1, 2, 2, 3], [1, 2, 3, 4])
    assert r == pytest.approx(4.5 / math.sqrt(22.5), abs=1e-12)


def test_spearman_tam_sira_ters_sira_ve_monoton_donusum():
    assert gt.spearman([1, 2, 3, 4, 5], [10, 20, 30, 40, 50]) == pytest.approx(1.0)
    assert gt.spearman([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == pytest.approx(-1.0)
    assert gt.spearman([1, 2, 3, 4], [1, 8, 27, 1000]) == pytest.approx(1.0)  # doğrusal olmayan ama monoton


def test_spearman_sabit_dizi_ve_kisa_dizi_nan_uzunluk_hatasi():
    assert math.isnan(gt.spearman([1, 1, 1], [1, 2, 3]))
    assert math.isnan(gt.spearman([1], [1]))
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.spearman([1, 2, 3], [1, 2])
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.spearman([1, float("nan"), 3], [1, 2, 3])


def test_spearman_tum_esit_sirada_ikili_esit():
    # iki dizi aynı eşit yapıda -> 1
    assert gt.spearman([5, 5, 7, 7], [1, 1, 2, 2]) == pytest.approx(1.0)


def test_karar_tam_esik_gecti_ve_yuvarlanmadan():
    assert gt.spearman_karari(0.4) == "geçti"
    assert gt.spearman_karari(0.40000000001) == "geçti"
    assert gt.spearman_karari(0.3999) == "geçmedi"
    assert gt.spearman_karari(0.39999999999) == "geçmedi"
    # üç ondalığa yuvarlanınca 0,400 olacak değer yine "geçmedi"
    assert round(0.39996, 3) == 0.4
    assert gt.spearman_karari(0.39996) == "geçmedi"
    assert gt.spearman_karari(float("nan")) == "yapılamadı"
    assert gt.SPEARMAN_ESIGI == 0.4


def test_market_karari_uc_biçimin_ucu_iki_bir_sifir():
    m3 = gt.market_karari({"indirim": 0.5, "supermarket": 0.4, "mahalle_market": 0.9})
    assert m3["karar"] == "geçti" and m3["sayi"] == 3 and m3["esik_dosyasi_anlami"] == "geçti"
    m2 = gt.market_karari({"indirim": 0.5, "supermarket": 0.39, "mahalle_market": 0.9})
    assert m2["karar"] == "kısmen geçti (2/3)" and m2["gecen"] == ["indirim", "mahalle_market"]
    assert m2["esik_dosyasi_anlami"] == "geçmedi"
    m1 = gt.market_karari({"indirim": 0.1, "supermarket": 0.39, "mahalle_market": 0.41})
    assert m1["karar"] == "kısmen geçti (1/3)" and m1["gecen"] == ["mahalle_market"]
    assert m1["esik_dosyasi_anlami"] == "geçmedi"
    m0 = gt.market_karari({"indirim": 0.1, "supermarket": 0.39, "mahalle_market": -0.2})
    assert m0["karar"] == "geçmedi" and m0["sayi"] == 0 and m0["gecen"] == []
    # her biçimin kararı ayrıca var, ortalama yok
    assert m2["bicim_kararlari"] == {"indirim": "geçti", "supermarket": "geçmedi", "mahalle_market": "geçti"}
    assert "ortalama" not in m2


def test_market_karari_yuvarlanmadan_ve_eksik_bicim_hata():
    m = gt.market_karari({"indirim": 0.39996, "supermarket": 0.4, "mahalle_market": 0.4})
    assert m["karar"] == "kısmen geçti (2/3)"
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.market_karari({"indirim": 0.5, "supermarket": 0.5})


def test_market_karari_nan_biçim_yapilamadi_sayilir_gecmis_degil():
    m = gt.market_karari({"indirim": float("nan"), "supermarket": 0.5, "mahalle_market": 0.5})
    assert m["bicim_kararlari"]["indirim"] == "yapılamadı"
    assert m["sayi"] == 2 and m["karar"] == "kısmen geçti (2/3)"


def test_ulasimsiz_skor_formul_ve_profil_agirliklari():
    p = {"a": np.array([0.2, 0.8]), "b": np.array([0.4, 0.6]), "ulasim": np.array([1.0, 0.0])}
    w = {"a": 0.5, "b": 0.3, "ulasim": 0.2}
    s = gt.ulasimsiz_skor(p, w)
    beklenen = np.array([(0.5 * 0.2 + 0.3 * 0.4) / 0.8, (0.5 * 0.8 + 0.3 * 0.6) / 0.8])
    assert np.allclose(s, beklenen, atol=1e-15)
    # ulaşım değeri sonucu değiştirmez
    p2 = dict(p, ulasim=np.array([0.0, 1.0]))
    assert np.allclose(gt.ulasimsiz_skor(p2, w), s)
    profil = {"bilesenler": [{"ad": "a", "agirlik": 0.5}, {"ad": "b", "agirlik": 0.3}, {"ad": "ulasim", "agirlik": 0.2}]}
    assert gt.profil_agirliklari(profil) == w


def test_ulasimsiz_skor_hatalar():
    p = {"a": np.array([0.2, 0.8]), "b": np.array([0.4, 0.6])}
    with pytest.raises(gt.GeriyeTestHatasi):  # ulaşım bileşeni yok (market)
        gt.ulasimsiz_skor(p, {"a": 0.6, "b": 0.4})
    with pytest.raises(gt.GeriyeTestHatasi):  # ağırlık toplamı 1 değil
        gt.ulasimsiz_skor(dict(p, ulasim=np.array([0.1, 0.2])), {"a": 0.5, "b": 0.3, "ulasim": 0.3})
    with pytest.raises(gt.GeriyeTestHatasi):  # p sütunu eksik
        gt.ulasimsiz_skor(dict(p), {"a": 0.5, "b": 0.3, "ulasim": 0.2})
    with pytest.raises(gt.GeriyeTestHatasi):  # ulaşım ağırlığı 1
        gt.ulasimsiz_skor({"ulasim": np.array([1.0])}, {"ulasim": 1.0})


def test_ulasimsiz_karari_dallar():
    assert gt.ulasimsiz_karari(0.5, 0.45)["karar"] == "geçti"
    d = gt.ulasimsiz_karari(0.5, 0.39)
    assert d["karar"] == "geçti, ama ulaşım bileşenine bağlı"
    assert gt.ulasimsiz_karari(0.4, 0.4)["karar"] == "geçti"                       # tam sınır
    assert gt.ulasimsiz_karari(0.4, 0.3999)["karar"] == "geçti, ama ulaşım bileşenine bağlı"
    # ana < 0,4 ise ulaşımsız ne olursa olsun geçmedi
    g = gt.ulasimsiz_karari(0.39, 0.9)
    assert g["karar"] == "geçmedi"
    assert gt.ulasimsiz_karari(0.2, float("nan"))["karar"] == "geçmedi"
    # ana geçti, ulaşımsız tanımsız: sessizce "geçti" yazılmaz
    t = gt.ulasimsiz_karari(0.5, float("nan"))
    assert t["karar"] == "geçti (ulaşımsız değer tanımsız)"
    # iki değer her durumda yan yana
    assert d["ana"] == 0.5 and d["ulasimsiz"] == 0.39


def test_fark_yorumu_etiketleri():
    assert gt.fark_yorumu(-0.1, 0.2) == "ayırt edilemiyor"
    assert gt.fark_yorumu(0.0, 0.2) == "ayırt edilemiyor"     # alt sınır tam 0: aralık 0'ı içerir
    assert gt.fark_yorumu(-0.2, 0.0) == "ayırt edilemiyor"
    assert gt.fark_yorumu(0.01, 0.2) == "temel çizgiden yüksek"
    assert gt.fark_yorumu(-0.2, -0.01) == "temel çizgiden düşük"
    assert gt.fark_yorumu(float("nan"), float("nan")) == "yapılamadı"


def test_aralik_yuzdelik_p2_5_p97_5_ve_nan_sayimi():
    d = np.arange(0, 1001, dtype=float)
    d_nan = np.concatenate([d, [np.nan, np.nan, np.nan]])
    a = gt.aralik_yuzdelik(d_nan)
    assert a["alt"] == pytest.approx(25.0) and a["ust"] == pytest.approx(975.0)
    assert a["gecerli"] == 1001 and a["nan"] == 3 and a["cekim"] == 1004
    bos = gt.aralik_yuzdelik(np.array([np.nan, np.nan]))
    assert math.isnan(bos["alt"]) and bos["gecerli"] == 0 and bos["nan"] == 2


def _cekim_tekrari(n_blok, n, seed):
    rng = np.random.default_rng(seed)
    return [rng.integers(0, n_blok, size=n_blok) for _ in range(n)]


def _bootstrap_veri():
    # 6 blok, her blokta 3 birim; y ve iki skor (biri y ile ilişkili)
    rng = np.random.default_rng(1)
    bloklar = np.repeat(["b0", "b1", "b2", "b3", "b4", "b5"], 3)
    y = rng.normal(size=18)
    x = y + rng.normal(scale=0.5, size=18)
    z = rng.normal(size=18)
    return y, {"x": x, "z": z}, bloklar


def test_bootstrap_tekrarlanabilir_ve_seed_degisince_degisir():
    y, sk, bl = _bootstrap_veri()
    a = gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "z")], n=60, seed=20261220)
    b = gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "z")], n=60, seed=20261220)
    c = gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "z")], n=60, seed=20261221)
    assert np.array_equal(a["spearman"]["x"], b["spearman"]["x"], equal_nan=True)
    assert np.array_equal(a["fark"][("x", "z")], b["fark"][("x", "z")], equal_nan=True)
    assert not np.array_equal(a["spearman"]["x"], c["spearman"]["x"], equal_nan=True)
    assert gt.BOOT_SEED == 20261220 and gt.BOOT_N == 1000 and gt.BLOK_RES == 6


def test_bootstrap_ayni_cekim_tum_skorlar_icin_ve_fark_eslestirilmis():
    y, sk, bl = _bootstrap_veri()
    n, seed = 40, 7
    out = gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "z")], n=n, seed=seed)
    # bağımsız yeniden kurulum: bloklar sıralı benzersiz; her çekimde blok sayısı kadar yerine koymayla
    benz = np.unique(bl)
    idx = [np.flatnonzero(bl == b) for b in benz]
    cek = _cekim_tekrari(len(benz), n, seed)
    for t in range(n):
        ii = np.concatenate([idx[j] for j in cek[t]])
        assert out["spearman"]["x"][t] == pytest.approx(gt.spearman(sk["x"][ii], y[ii]), abs=1e-12)
        assert out["spearman"]["z"][t] == pytest.approx(gt.spearman(sk["z"][ii], y[ii]), abs=1e-12)
    ark = out["spearman"]["x"] - out["spearman"]["z"]
    assert np.allclose(out["fark"][("x", "z")], ark, atol=1e-15, equal_nan=True)


def test_bootstrap_nan_cekim_sayimi_ve_fark_nan_tasir():
    # iki blok; her blokta y sabit -> AA ve BB çekimlerinde y sabit -> tanımsız
    bl = np.array(["A", "A", "B", "B"])
    y = np.array([5.0, 5.0, 7.0, 7.0])
    sk = {"x": np.array([1.0, 2.0, 3.0, 4.0]), "z": np.array([4.0, 3.0, 2.0, 1.0])}
    n, seed = 200, 3
    out = gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "z")], n=n, seed=seed)
    cek = _cekim_tekrari(2, n, seed)
    beklenen_nan = sum(1 for c in cek if c[0] == c[1])
    assert 0 < beklenen_nan < n
    assert int(np.isnan(out["spearman"]["x"]).sum()) == beklenen_nan
    assert int(np.isnan(out["fark"][("x", "z")]).sum()) == beklenen_nan
    a = gt.aralik_yuzdelik(out["spearman"]["x"])
    assert a["nan"] == beklenen_nan and a["gecerli"] == n - beklenen_nan and a["cekim"] == n


def test_bootstrap_hatalar_ve_birim_sayisi_uyumu():
    y, sk, bl = _bootstrap_veri()
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.blok_bootstrap_spearman(y[:-1], sk, bl, n=5, seed=1)
    with pytest.raises(gt.GeriyeTestHatasi):
        gt.blok_bootstrap_spearman(y, sk, bl, farklar=[("x", "yok")], n=5, seed=1)


def test_blok_atama_ust_hucre_cozunurluk_6():
    hucre = h3.latlng_to_cell(41.0, 29.0, 9)
    assert gt.blok_ata([hucre]) == [h3.cell_to_parent(hucre, 6)]
    iki = h3.latlng_to_cell(41.0001, 29.0001, 9)
    assert gt.blok_ata([hucre, iki])[0] == gt.blok_ata([hucre, iki])[1]  # çok yakın hücreler aynı blokta


# ---- alternatif yolcu ölçüleri (duyarlılık)
def _satir_kolon(i, hat, ad, passage, passanger):
    s = _satir(i, hat, ad, passage)
    s["passanger_cnt"] = str(passanger)
    return s


def test_satir_coz_kolon_ve_varsayilan_ayni():
    s = _satir_kolon(0, "H", "A", 100, 80)
    assert gt.satir_coz_kolon(s, 2025, "passage_cnt")[:2] == gt.satir_coz(s, 2025)[:2]
    assert gt.satir_coz_kolon(s, 2025, "passanger_cnt")[1] == 80
    bozuk = dict(s, passanger_cnt="x")
    assert gt.satir_coz_kolon(bozuk, 2025, "passanger_cnt")[2] == "sayiya_cevrilemedi"
    assert gt.satir_coz_kolon(dict(s, passanger_cnt="-1"), 2025, "passanger_cnt")[2] == "negatif"


def test_birim_olcusu_tum_gunler_hafta_ici_ve_passanger():
    # 2025-01-01 Çarşamba; 14 gün (iki tam hafta): hafta içi 10 gün, hafta sonu 4 gün
    satirlar = []
    for i in range(14):
        g = _gun(i)
        satirlar.append(_satir_kolon(i, "H", "A", 100 if g.weekday() < 5 else 10, 50))
        satirlar.append(_satir_kolon(i, "H", "A", 1, 1))       # aynı gün ikinci satır toplanır
    b = {"X": [("H", "A")]}
    tum = gt.birim_olcusu(satirlar, b, 2025)["X"]
    assert tum["gun_sayisi"] == 14
    assert tum["gunluk_ortalama"] == pytest.approx((10 * 101 + 4 * 11) / 14)
    hi = gt.birim_olcusu(satirlar, b, 2025, hafta_ici=True)["X"]
    assert hi["gun_sayisi"] == 10 and hi["gunluk_ortalama"] == pytest.approx(101.0)
    ps = gt.birim_olcusu(satirlar, b, 2025, kolon="passanger_cnt")["X"]
    assert ps["gunluk_ortalama"] == pytest.approx(51.0)
    # varsayılan ölçü, A'nın birim_ozeti sonucuyla aynı
    oz = gt.birim_ozeti(gt.gun_toplamlari([(gt.satir_coz(s, 2025)[0], gt.satir_coz(s, 2025)[1]) for s in satirlar]))
    assert tum["gunluk_ortalama"] == oz["gunluk_ortalama"] and tum["yillik_toplam"] == oz["yillik_toplam"]


def test_birim_olcusu_birden_cok_anahtar_ayni_gun_toplanir_ve_bozuk_satir_cikar():
    satirlar = [_satir_kolon(0, "H1", "A", 10, 5), _satir_kolon(0, "H2", "A", 20, 6), _satir_kolon(1, "H1", "A", 30, 7),
                _satir_kolon(2, "H1", "A", -4, 7), _satir_kolon(2, "H3", "Z", 999, 9)]
    o = gt.birim_olcusu(satirlar, {"U": [("H1", "A"), ("H2", "A")]}, 2025)["U"]
    assert o["gun_sayisi"] == 2 and o["yillik_toplam"] == 60 and o["gunluk_ortalama"] == 30.0


def test_kapali_sayilari_toplam_ve_kumeler():
    kat = np.array(["a", "a", "b", "c", None, "a"], dtype=object)
    dur = np.array(["permanently_closed", None, "permanently_closed", "temporarily_closed", "permanently_closed", "open"], dtype=object)
    s = gt.kapali_sayilari(kat, dur, {"t1": ("a",), "t2": ("a", "b"), "t3": ("c",)})
    assert s["toplam_kayit"] == 6 and s["toplam_kalici_kapali"] == 3
    assert s["kumeler"]["t1"] == {"kategorili_kayit": 3, "kalici_kapali": 1, "gecici_kapali": 0}
    assert s["kumeler"]["t2"]["kalici_kapali"] == 2
    assert s["kumeler"]["t3"] == {"kategorili_kayit": 1, "kalici_kapali": 0, "gecici_kapali": 1}


# ---- rapor üretici (tools/geriye_test_rapor.py): koşullu cümleler ve diskteki rapor = kod çıktısı
import copy  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402

import geriye_test_rapor as rp  # noqa: E402

_KOK = pathlib.Path(__file__).resolve().parents[1]
_JSON = _KOK / "models" / "geriye_test_istanbul.json"
_RAPOR = _KOK / "reports" / "geriye-test.md"


def _j():
    return json.loads(_JSON.read_text(encoding="utf-8"))


def test_diskteki_rapor_kod_ciktisi_ve_zorunlu_icerik():
    j = _j()
    metin = rp.rapor_uret(j)
    # dış denetim satırları (pytest, ad taraması, korunan SHA) rapora komut satırından girer, JSON'a girmez; karşılaştırmada atlanır
    def _ic(m):
        return [s for s in m.splitlines() if not s.startswith(("- pytest:", "- ad taramasi:", "- korunan dosyalar sha256:"))]
    disk = re.sub(r"<!-- EK: karar 50 -->.*?<!-- /EK -->\n\n", "", _RAPOR.read_text(encoding="utf-8"), flags=re.S)   # karar 50 ek bloğu çıkarılır
    assert _ic(disk) == _ic(metin)
    assert rp.ZORUNLU_CUMLE in metin
    assert rp.ZORUNLU_CUMLE == ("İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey "
                                "bildiğini kanıtlamaz.")
    dusuk = metin.lower()
    for s in rp.YASAK_SOZCUKLER:
        assert s not in dusuk
    # en üstteki tabloda market üç satır; tek bir "market" satırı yok
    ust = metin.split("## 2. Özet")[0]
    assert ust.count("| Market, ") == 3
    assert "| Market |" not in ust
    # her satırın değeri JSON'dan gelir: Spearman nokta değerleri tabloda
    for ek, ad in rp.SATIRLAR:
        assert rp.s4(j["yaya_akisi"]["endeks"][ek]["spearman"]) in ust
    assert j["meta"]["seed"] == 20261220 and j["meta"]["esik"] == 0.4


def test_json_kararlari_esikle_tutarli_ve_yuvarlanmadan():
    j = _j()
    for ek, e in j["yaya_akisi"]["endeks"].items():
        assert e["karar"] == ("geçti" if e["spearman"] >= 0.4 else "geçmedi")
        for c, t in e["temel_cizgi"].items():
            assert t["fark_yorumu"] == gt.fark_yorumu(t["fark_aralik"]["alt"], t["fark_aralik"]["ust"])
    m = j["yaya_akisi"]["market"]
    gecen = [b for b in gt.MARKET_BICIMLERI if j["yaya_akisi"]["endeks"]["market_" + b]["spearman"] >= 0.4]
    assert m["gecen"] == gecen
    assert j["birimler"]["analiz_birimi"] == 244


def test_rapor_kosullu_cumleler_karar_degisince_degisir():
    j = _j()
    k = copy.deepcopy(j)
    for b in gt.MARKET_BICIMLERI:
        e = k["yaya_akisi"]["endeks"]["market_" + b]
        e["spearman"], e["karar"] = 0.45, "geçti"
    k["yaya_akisi"]["market"] = gt.market_karari({b: 0.45 for b in gt.MARKET_BICIMLERI})
    metin = rp.rapor_uret(k)
    assert "Market: **geçti**" in metin
    k2 = copy.deepcopy(j)
    e = k2["yaya_akisi"]["endeks"]["market_indirim"]
    e["spearman"], e["karar"] = 0.45, "geçti"
    k2["yaya_akisi"]["market"] = gt.market_karari({"indirim": 0.45, "supermarket": 0.1, "mahalle_market": 0.1})
    t2 = rp.rapor_uret(k2)
    assert "**kısmen geçti (1/3)**" in t2 and "Market, indirim" in t2.split("## 2. Özet")[1].split("geçmedi: ")[0]
    # duyarlılıkta karar değişirse özet bunu söyler
    k3 = copy.deepcopy(j)
    k3["duyarlilik"]["hafta_ici"]["kararlar"]["kafe_restoran"] = "geçti"
    assert "karar değişen satırlar" in rp.rapor_uret(k3)
    assert "hiçbir satırın kararı değişmedi" in rp.rapor_uret(j) or rp.duyarlilik_degisenler(j)
    # aralık 0,4'ü içermiyorsa söylenir
    k4 = copy.deepcopy(j)
    for ek, _ in rp.SATIRLAR:
        k4["yaya_akisi"]["endeks"][ek]["aralik"] = {"alt": 0.0, "ust": 0.3, "gecerli": 1000, "nan": 0, "cekim": 1000}
    assert "Hiçbir satırın %95 aralığı" in rp.rapor_uret(k4)


def test_ust_tablo_sira_kaniti_ve_aralik_yardimcilari():
    j = _j()
    adimlar, sirali = rp.sira_kaniti(j)
    assert sirali and adimlar[0][1] == "2fbe531" and adimlar[2][1] == "7208190" and adimlar[4][1] == "ae55db0"
    assert rp._icerir({"alt": 0.2, "ust": 0.4}, 0.4) and not rp._icerir({"alt": 0.2, "ust": 0.39}, 0.4)
    assert rp.s4(0.39996) == "0,4000"  # gösterim 4 ondalık; karar yine yuvarlanmadan verilir
    assert gt.spearman_karari(0.39996) == "geçmedi"


def _ilk_tablo(metin):
    """'## 1. Testlerin durumu' altındaki ilk tablo (yalnızca ilk tablo)."""
    govde = metin.split("## 1. Testlerin durumu")[1].split("\n\n")
    tablo = [b for b in govde if b.lstrip().startswith("| Test |")][0]
    return tablo.splitlines()


def test_ilk_tablo_test4_alti_satir_json_degerleriyle_ve_test1_markete_genel_karar_degil():
    j = _j()
    satirlar = _ilk_tablo(rp.rapor_uret(j))
    t4 = [s for s in satirlar if s.startswith("| 4. Yaya akışı")]
    assert len(t4) == 6
    assert sum(1 for s in t4 if "market" in s.split("|")[1]) == 3
    assert not any(s.startswith("| 4. Yaya akışı, market |") or s.startswith("| 4. Yaya akışı (market") for s in satirlar)
    assert not any("aşağıdaki tablo" in s for s in satirlar)
    for (ek, ad), s in zip(rp.SATIRLAR, t4):
        e = j["yaya_akisi"]["endeks"][ek]
        assert f"**{e['karar']}**" in s and rp.s4(e["spearman"]) in s and "eşik 0,4" in s
    assert all("geçmedi" in s for s in t4)
    t1 = [s for s in satirlar if s.startswith("| 1. Mekânsal blok doğrulama, market")][0]
    assert "nüfusa göre sıralamadan ayırt edilemedi" in t1 and "markete genel bir karar değildir" in t1
    assert "Bölüm 5.2" in [s for s in satirlar if s.startswith("| 3. Kapanış")][0]
    assert "Bölüm 5.3" not in "\n".join(satirlar)


def test_ilk_tablo_degerleri_degisirse_satir_degisir():
    j = copy.deepcopy(_j())
    e = j["yaya_akisi"]["endeks"]["kafe_restoran"]
    e["spearman"], e["karar"] = 0.4123, "geçti"
    t4 = [s for s in _ilk_tablo(rp.rapor_uret(j)) if s.startswith("| 4. Yaya akışı, kafe")][0]
    assert "**geçti**" in t4 and "0,4123" in t4


def test_ozet_yuksek_grup_bossa_cumle_cikar_doluysa_cikmaz_ve_en_cok_8_madde():
    j = _j()
    ozet = "\n".join(rp.ozet(j))
    assert ("Hiçbir endeks, yalnızca-nüfus ya da toplam POI yoğunluğu çizgisinden ayırt edilebilir biçimde yüksek değil. "
            "Market üç biçimde toplam POI yoğunluğundan, iki biçimde (süpermarket, mahalle market) yalnızca-nüfustan da düşük.") in ozet
    assert len(rp.ozet(j)) <= 8
    assert rp.ZORUNLU_CUMLE in ozet
    k = copy.deepcopy(j)
    k["yaya_akisi"]["endeks"]["kafe_restoran"]["temel_cizgi"]["nufus_10dk"]["fark_yorumu"] = "temel çizgiden yüksek"
    ozet2 = "\n".join(rp.ozet(k))
    assert "Hiçbir endeks, yalnızca-nüfus" not in ozet2 and rp.market_temel_cumlesi(k) is None
    assert "temel çizgiden yüksek: Kafe-restoran" in ozet2
    # market düşük sayısı JSON'dan gelir
    m = copy.deepcopy(j)
    for ek in ("market_indirim", "market_supermarket", "market_mahalle_market"):
        m["yaya_akisi"]["endeks"][ek]["temel_cizgi"]["nufus_10dk"]["fark_yorumu"] = "ayırt edilemiyor"
    m["yaya_akisi"]["endeks"]["market_mahalle_market"]["temel_cizgi"]["poi_10dk"]["fark_yorumu"] = "ayırt edilemiyor"
    assert "Market iki biçimde toplam POI yoğunluğundan düşük." in rp.market_temel_cumlesi(m)


def test_rapor_kucuk_duzeltmeler_ayrac_ve_ek_alan_notu():
    metin = rp.rapor_uret(_j())
    assert "%4,31'sini" not in metin and "kadarını taşır" in metin
    assert "Market, indirim (0,1652); Market, süpermarket" in metin
    assert "fark_cekim_pozitif_pay" in metin and "raporlanmadı" in metin
    assert "ajan beyanı" in metin and "Karar 29" in metin
    assert "Değerlendirici denemesi" in metin
