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
