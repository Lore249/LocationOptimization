import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import endeks as e

KOK = pathlib.Path(__file__).resolve().parents[1]


def _profil(durum="gecici_onay", w=(0.5, 0.3, 0.2), isaret=("+", "-", "kumelesme"),
            veri_durumu=("mevcut", "mevcut", "uretilecek"), tanim=None):
    tanim = tanim or ["nufus_10dk (10 dk nüfus)", "rakip_10dk_<format>; formatlar a, b_c", "10 dk eşiğinde x sayısı"]
    return {"is_turu": "deneme", "durum": durum,
            "bilesenler": [{"ad": ad, "tanim": t, "veri_durumu": vd, "isaret": i, "agirlik": a}
                           for ad, t, vd, i, a in zip(["nufus", "rakip", "kume"], tanim, veri_durumu, isaret, w)]}


def _yaz(tmp_path, p):
    y = tmp_path / "p.json"
    y.write_text(json.dumps(p), encoding="utf-8")
    return y


# ---- profil denetimi
def test_profil_gecerli(tmp_path):
    p = e.profil_oku(_yaz(tmp_path, _profil()))
    assert p["durum"] == "gecici_onay"


def test_profil_durum_oneri_hata(tmp_path):
    with pytest.raises(e.EndeksHatasi, match="durum"):
        e.profil_oku(_yaz(tmp_path, _profil(durum="oneri")))


def test_profil_agirlik_toplami_hata(tmp_path):
    with pytest.raises(e.EndeksHatasi, match="toplam"):
        e.profil_oku(_yaz(tmp_path, _profil(w=(0.5, 0.3, 0.3))))


def test_profil_gecersiz_isaret(tmp_path):
    with pytest.raises(e.EndeksHatasi, match="işaret"):
        e.profil_oku(_yaz(tmp_path, _profil(isaret=("+", "*", "kumelesme"))))


# ---- sütun çözümü
def test_sutun_coz_mevcut_ve_format():
    mevcut = {"nufus_10dk", "rakip_10dk_a", "rakip_10dk_b_c"}
    b = _profil()["bilesenler"]
    assert e.sutun_coz(b[0], "deneme", mevcut) == ("nufus_10dk", "mevcut")
    assert e.sutun_coz(b[1], "deneme", mevcut, fmt="b_c") == ("rakip_10dk_b_c", "mevcut")


def test_sutun_coz_uretilecek():
    b = _profil()["bilesenler"][2]
    assert e.sutun_coz(b, "deneme", set(), kat_mevcut={"kat10_deneme_kume"}) == ("kat10_deneme_kume", "uretilecek")


def test_sutun_coz_eksik_sutun_hata():
    b = _profil()["bilesenler"][0]
    with pytest.raises(e.EndeksHatasi, match="yok"):
        e.sutun_coz(b, "deneme", {"baska"})
    with pytest.raises(e.EndeksHatasi, match="yok"):
        e.sutun_coz(_profil()["bilesenler"][2], "deneme", set(), kat_mevcut=set())


def test_sutun_coz_format_gerekli():
    b = _profil()["bilesenler"][1]
    with pytest.raises(e.EndeksHatasi, match="format"):
        e.sutun_coz(b, "deneme", {"rakip_10dk_a"})


def test_formatlar_tanimdan():
    assert e.profil_formatlari(_profil()) == ["a", "b_c"]
    p = _profil(tanim=["nufus_10dk", "poi_10dk", "x"])
    assert e.profil_formatlari(p) == [None]


def test_gercek_profiller_sutunlar_cozulur():
    mevcut = set(pd.read_parquet(KOK / "features/h3_ozellikler_istanbul.parquet").columns)
    kat = set(pd.read_parquet(KOK / "features/kategori_10dk_istanbul.parquet").columns)
    for yol in sorted((KOK / "models/profiller").glob("*.json")):
        p = e.profil_oku(yol)
        for fmt in e.profil_formatlari(p):
            for b in p["bilesenler"]:
                s, tur = e.sutun_coz(b, p["is_turu"], mevcut, fmt=fmt, kat_mevcut=kat)
                assert s in (mevcut | kat)


# ---- kümeleşme dönüşümü
def test_kumelesme_tepe_ve_form():
    x = np.array([0, 2, 4, 5, 6, 8, 10])
    g = e.kumelesme_donusum(x, 5)
    assert list(g) == [0, 2, 4, 5, 4, 2, 0]
    assert g.argmax() == 3  # tepe T'de
    assert g.max() == 5


def test_kumelesme_esik_ustu_azalir():
    g = e.kumelesme_donusum(np.array([5.0, 6.0, 7.0, 100.0]), 5.0)
    assert np.all(np.diff(g) < 0)


def test_kumelesme_normalize_simetrik_baglar():
    # T=5: 4 ve 6 aynı g değerine gider; yüzdelikte bağ ortalama sıra
    B = e.bilesen_normalize_isaretli(np.array([4.0, 6.0, 0.0, 5.0]), "kumelesme", T=5.0)
    assert B[0] == pytest.approx(B[1])
    assert B[3] == pytest.approx(1.0)
    assert B[2] == pytest.approx(0.0)


def test_kumelesme_T_gerekli():
    with pytest.raises(e.EndeksHatasi, match="T"):
        e.bilesen_normalize_isaretli(np.array([1.0, 2.0]), "kumelesme")


def test_eksi_isaret():
    B = e.bilesen_normalize_isaretli(np.array([1.0, 2.0, 3.0]), "-")
    assert B == pytest.approx([1.0, 0.5, 0.0])
    assert e.bilesen_normalize_isaretli(np.array([1.0, 2.0, 3.0]), "+") == pytest.approx([0.0, 0.5, 1.0])


def test_t_adaylari():
    x = np.arange(101)  # 0..100
    t = e.t_adaylari(x)
    assert t == {50: 50.0, 75: 75.0, 90: 90.0, 95: 95.0}


# ---- endeks
def test_endeks_0_100_ve_sira():
    rng = np.random.default_rng(0)
    B = rng.random((50, 3))
    w = np.array([0.5, 0.3, 0.2])
    ham, ind, sira = e.endeks_hesapla(B, w)
    assert ind.min() == pytest.approx(0.0) and ind.max() == pytest.approx(100.0)
    assert sira[np.argmax(ham)] == 1 and sira.min() == 1
    assert (np.argsort(-ham) == np.argsort(-ind)).all()


def test_endeks_agirlik_hatasi():
    with pytest.raises(e.EndeksHatasi, match="toplam"):
        e.endeks_hesapla(np.zeros((3, 2)), np.array([0.5, 0.6]))
    with pytest.raises(e.EndeksHatasi, match="boyut"):
        e.endeks_hesapla(np.zeros((3, 2)), np.array([1.0]))


# ---- sıra aralığı ve tekrar üretilebilirlik
def test_sira_araligi_seed_tekrar_ve_alanlar():
    rng = np.random.default_rng(3)
    B = rng.random((200, 4))
    w = np.array([0.4, 0.3, 0.2, 0.1])
    a = e.sira_araligi(B, w, n=50, seed=7, alt=0.8, ust=1.2, k=20)
    b = e.sira_araligi(B, w, n=50, seed=7, alt=0.8, ust=1.2, k=20)
    c = e.sira_araligi(B, w, n=50, seed=8, alt=0.8, ust=1.2, k=20)
    for k_ in ("p5", "p50", "p95", "p_ilk10", "p_ilk20", "ayirt_edilemez"):
        assert np.array_equal(a[k_], b[k_])
    assert not np.array_equal(a["p50"], c["p50"])
    assert (a["p5"] <= a["p50"]).all() and (a["p50"] <= a["p95"]).all()
    assert ((a["p_ilk10"] >= 0) & (a["p_ilk10"] <= 1)).all()
    assert (a["p_ilk10"] <= a["p_ilk20"] + 1e-12).all()
    # her denemede tam 20 hücre ilk 20'de (bağsız veri): toplam olasılık 20
    assert a["p_ilk20"].sum() == pytest.approx(20.0)


def test_duyarlilik_genis_ve_cikar():
    rng = np.random.default_rng(1)
    B = rng.random((300, 3))
    w = np.array([0.5, 0.3, 0.2])
    ham = B @ w
    g = e.duyarlilik_genis(B, w, ham, n=30, seed=5, alt=0.5, ust=1.5, k=20)
    assert len(g["spearman"]) == 30 and len(g["ortusme"]) == 30
    assert ((g["spearman"] > 0) & (g["spearman"] <= 1)).all()
    c = e.bilesen_cikar(B, w, ham, k=20)
    assert len(c) == 3
    # bileşen çıkarınca kalan ağırlıklar toplamı 1
    assert all(abs(x["kalan_agirlik_toplami"] - 1.0) < 1e-12 for x in c)
    assert all(-1 <= x["spearman"] <= 1 for x in c)


def test_spearman_matrisi_ve_cift():
    a = np.arange(100.0)
    X = np.column_stack([a, a * 2 + 1, np.random.default_rng(0).random(100)])
    M = e.spearman_matrisi(X)
    assert M.shape == (3, 3) and M[0, 1] == pytest.approx(1.0)
    ciftler = e.yuksek_ciftler(M, ["a", "b", "c"], esik=0.9)
    assert [(x["a"], x["b"]) for x in ciftler] == [("a", "b")]


def test_en_buyuk_katkilar():
    katki = np.array([[0.1, 0.5, 0.2], [0.3, 0.0, 0.4]])
    assert e.en_buyuk_katkilar(katki, ["x", "y", "z"], 2) == ["y 0.50; z 0.20", "z 0.40; x 0.30"]


def test_yogunlasma():
    ham = np.linspace(0, 1, 1001)
    y = e.yogunlasma(ham, k=20)
    assert y["ilk_k_aralik"] == pytest.approx(0.019, abs=1e-9)
    assert y["p95_p5_aralik"] == pytest.approx(0.9)


def test_kaynak_ad_duzelt():
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_calistir as c
    assert c.kaynak_ad_duzelt("Fati\u0307h") == "Fatih"
    assert c.kaynak_ad_duzelt("Avcilar") == "Avc\u0131lar"
    assert c.kaynak_ad_duzelt("Ka\u011fithane") == "Ka\u011f\u0131thane"
    assert c.kaynak_ad_duzelt("Si\u0307li\u0307vri\u0307") == "Silivri"
    assert c.kaynak_ad_duzelt("\u015ei\u0307\u015fli\u0307") == "\u015ei\u015fli"


# ---- kümeleşme tanısı ve formlar
def test_t_pozitif():
    x = np.array([0] * 10 + [1, 2, 3, 4])
    assert e.t_pozitif(x, 75) == pytest.approx(3.25)
    with pytest.raises(e.EndeksHatasi):
        e.t_pozitif(np.zeros(5))


def test_kumelesme_form_a_b_c_d():
    x = np.array([0.0, 1.0, 2.0, 5.0, 10.0])
    assert list(e.kumelesme_form(x, "A", 2.0)) == [0, 1, 2, -1, -6]
    assert list(e.kumelesme_form(x, "B", 2.0)) == [0, 1, 2, -1, -6]
    assert list(e.kumelesme_form(x, "C", 2.0)) == [0, 1, 2, 2, 2]  # plato, düşmez
    d = e.kumelesme_form(x, "D")
    assert np.all(np.diff(d) > 0) and d[0] == 0.0  # monoton
    with pytest.raises(e.EndeksHatasi):
        e.kumelesme_form(x, "C")
    with pytest.raises(e.EndeksHatasi):
        e.kumelesme_form(x, "Z", 1.0)


def test_a_formunda_g0_g2T_esit():
    # T=1: 0 ve 2 sayımlı hücre aynı dönüşümlü değeri alır, 3 ve üstü daha düşük (teşhis bulgusu)
    g = e.kumelesme_form(np.array([0.0, 1.0, 2.0, 3.0]), "A", 1.0)
    assert g[0] == g[2] and g[3] < g[0]


def test_en_yogun_yuzde_siralari():
    x = np.arange(200.0)
    sira = np.arange(200)[::-1] + 1  # en büyük x -> sıra 1
    med, en_iyi, m = e.en_yogun_yuzde_siralari(x, sira, 0.01)
    assert m == 2 and en_iyi == 1 and med == 1.5


def test_sayim_normalize_tablosu():
    x = np.array([0, 0, 1, 2, 2])
    b = np.array([0.1, 0.1, 0.9, 0.5, 0.5])
    t = e.sayim_normalize_tablosu(x, b, [0, 2, 7])
    assert t[0] == {"sayim": 0.0, "hucre": 2, "normalize": 0.1}
    assert t[1]["hucre"] == 2 and t[2] == {"sayim": 7.0, "hucre": 0, "normalize": None}


def test_form_karsilastir_sentetik(tmp_path):
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_calistir as c
    rng = np.random.default_rng(0)
    n = 400
    h3 = [f"h{i}" for i in range(n)]
    (tmp_path / "features").mkdir()
    (tmp_path / "models/profiller").mkdir(parents=True)
    (tmp_path / "data/islenmis").mkdir(parents=True)
    pd.DataFrame({"h3": h3, "nufus_10dk": rng.random(n) * 100}).to_parquet(tmp_path / "features/h3_ozellikler_istanbul.parquet")
    pd.DataFrame({"h3": h3, "adm2_pcode": ["P1", "P2"] * (n // 2), "aday_f5": True,
                  "kat10_deneme_kume": rng.poisson(2.0, n)}).to_parquet(tmp_path / "features/kategori_10dk_istanbul.parquet")
    pd.DataFrame({"adm2_pcode": ["P1", "P2"], "adm2_name": ["Bir", "Iki"], "durum": ["tam", "tam"]}).to_csv(
        tmp_path / "data/islenmis/ilce_kapsam_istanbul.csv", index=False)
    pr = _profil(w=(0.6, 0.0, 0.4), isaret=("+", "+", "kumelesme"), tanim=["nufus_10dk", "nufus_10dk", "10 dk x"])
    pr["bilesenler"][1]["agirlik"] = 0.0
    (tmp_path / "models/profiller/deneme.json").write_text(json.dumps(pr), encoding="utf-8")
    once = {p.name: p.read_bytes() for p in (tmp_path / "features").iterdir()}
    r = c.form_karsilastir("istanbul", kok=tmp_path)
    assert (tmp_path / "models/endeks_form_karsilastirma_istanbul.json").exists()
    assert {p.name: p.read_bytes() for p in (tmp_path / "features").iterdir()} == once  # girdi/çıktı özellik dosyaları değişmez
    t = r["tani"]["deneme"]
    assert [x["yuzdelik"] for x in t["T"]] == [50, 75, 90, 95]
    assert set(r["form"]["deneme"]) == {"A", "B", "C", "D"}
    assert r["form"]["deneme"]["A"]["spearman_ana"] == pytest.approx(1.0)
    assert r["form"]["deneme"]["A"]["ilk20_ortusme_ana"] == 1.0
    assert r["form"]["deneme"]["D"]["T"] is None


# ---- kümeleşme formu profilden okunur (karar 28)
def _kprofil(form="C_plato", esik="sayımı > 0 olan aday hücrelerde 75. yüzdelik", rk_form=None, alan=True):
    p = _profil(isaret=("+", "+", "kumelesme"), w=(0.5, 0.2, 0.3))
    k = p["bilesenler"][2]
    k["ad"] = "kume"
    for x in p["bilesenler"]:
        x["agirlik_durumu"] = "varsayilan"
    if alan:
        k["kumelesme_form"] = form
        k["esik_tanimi"] = esik
    if rk_form:
        p["rakip_kumelesme"] = {"kumelesme_form": rk_form}
    return p


def test_kumelesme_ayari_c_plato_profilden():
    j, a = e.kumelesme_ayari(_kprofil())
    assert j == 2
    assert a == {"form": "C_plato", "kod": "C", "T_kaynagi": "pozitif", "yuzdelik": 75,
                 "esik_tanimi": "sayımı > 0 olan aday hücrelerde 75. yüzdelik"}


def test_kumelesme_ayari_d_log1p_esik_yok():
    j, a = e.kumelesme_ayari(_kprofil(form="D_log1p", esik=None))
    assert a["kod"] == "D" and a["T_kaynagi"] is None and a["yuzdelik"] is None
    assert e.kumelesme_esik(np.array([0.0, 3.0]), a) is None


def test_kumelesme_ayari_a_tepe_yalniz_karsilastirma_ama_okunur():
    _, a = e.kumelesme_ayari(_kprofil(form="A_tepe", esik="aday hücrelerde 75. yüzdelik"))
    assert a["kod"] == "A" and a["T_kaynagi"] == "aday"
    x = np.array([0.0] * 6 + [1.0, 2.0, 3.0, 4.0])
    assert e.kumelesme_esik(x, a) == pytest.approx(float(np.percentile(x, 75)))


def test_kumelesme_ayari_form_alani_yok_acik_hata():
    with pytest.raises(e.EndeksHatasi, match="kumelesme_form"):
        e.kumelesme_ayari(_kprofil(alan=False))


def test_kumelesme_ayari_bilinmeyen_form_hata():
    with pytest.raises(e.EndeksHatasi, match="bilinmiyor"):
        e.kumelesme_ayari(_kprofil(form="B_tepe_poz"))
    with pytest.raises(e.EndeksHatasi, match="bilinmiyor"):
        e.kumelesme_ayari(_kprofil(form="c_plato"))


def test_kumelesme_ayari_tutarsizliklar_hata():
    with pytest.raises(e.EndeksHatasi, match="eşik kullanmaz"):
        e.kumelesme_ayari(_kprofil(form="D_log1p", esik="aday hücrelerde 75. yüzdelik"))
    with pytest.raises(e.EndeksHatasi, match="esik_tanimi"):
        e.kumelesme_ayari(_kprofil(form="C_plato", esik=None))
    with pytest.raises(e.EndeksHatasi, match="çözülemedi"):
        e.kumelesme_ayari(_kprofil(form="C_plato", esik="75. yüzdelik"))
    with pytest.raises(e.EndeksHatasi, match="C_plato eşiği"):
        e.kumelesme_ayari(_kprofil(form="C_plato", esik="aday hücrelerde 75. yüzdelik"))
    with pytest.raises(e.EndeksHatasi, match="çelişiyor"):
        e.kumelesme_ayari(_kprofil(rk_form="D_log1p"))


def test_kumelesme_ayari_kumelesmesiz_profil():
    p = _profil(isaret=("+", "-", "+"))
    assert e.kumelesme_ayari(p) == (None, None)


def test_kumelesme_esik_pozitiflerde_yuzdelik_ve_override():
    x = np.array([0] * 10 + [1, 2, 3, 4], dtype=float)
    _, a = e.kumelesme_ayari(_kprofil())
    assert e.kumelesme_esik(x, a) == pytest.approx(3.25)        # profildeki 75
    assert e.kumelesme_esik(x, a, 60) == pytest.approx(float(np.percentile([1, 2, 3, 4], 60)))
    assert e.kumelesme_esik(x, a, 90) > e.kumelesme_esik(x, a, 60)


def test_bilesen_matrisi_formlu_c_plato_ve_d():
    x = np.array([0.0, 1.0, 2.0, 5.0, 10.0])
    ham = np.column_stack([np.arange(5.0), x])
    _, ac = e.kumelesme_ayari(_kprofil())
    B = e.bilesen_matrisi_formlu(ham, ("+", "kumelesme"), 1, ac, T=2.0)
    assert B[2, 1] == pytest.approx(B[3, 1]) == pytest.approx(B[4, 1])   # T ve üstü bağ grubu, düşmez
    assert B[0, 1] < B[1, 1] < B[2, 1]
    _, ad = e.kumelesme_ayari(_kprofil(form="D_log1p", esik=None))
    Bd = e.bilesen_matrisi_formlu(ham, ("+", "kumelesme"), 1, ad)
    assert np.all(np.diff(Bd[:, 1]) > 0)                                # monoton, bağ yok
    with pytest.raises(e.EndeksHatasi, match="form ayarı"):
        e.bilesen_matrisi_formlu(ham, ("+", "kumelesme"), 1, None)


def test_gercek_profillerde_form_alanlari_ve_agirlik_toplami():
    beklenen = {"kafe_restoran": ("C_plato", "sayımı > 0 olan aday hücrelerde 75. yüzdelik"),
                "ticari_ofis": ("D_log1p", None), "yazilim_ofisi": ("D_log1p", None)}
    for ad, (form, esik) in beklenen.items():
        p = e.profil_oku(KOK / f"models/profiller/{ad}.json")
        j, a = e.kumelesme_ayari(p)
        b = p["bilesenler"][j]
        assert b["kumelesme_form"] == form and b["esik_tanimi"] == esik
        assert p["rakip_kumelesme"]["kumelesme_form"] == form
        assert "karar 28" in b["tanim"] and "doğrusal eksi" not in b["tanim"]
        assert sum(x["agirlik"] for x in p["bilesenler"]) == pytest.approx(1.0)
    kafe = e.profil_oku(KOK / "models/profiller/kafe_restoran.json")
    assert kafe["bilesenler"][5]["esik_durumu"] == "varsayilan"
    assert e.kumelesme_ayari(e.profil_oku(KOK / "models/profiller/market.json")) == (None, None)


def _sentetik_kok(tmp_path, profil):
    rng = np.random.default_rng(0)
    n = 400
    h3 = [f"h{i}" for i in range(n)]
    (tmp_path / "features").mkdir()
    (tmp_path / "models/profiller").mkdir(parents=True)
    (tmp_path / "data/islenmis").mkdir(parents=True)
    pd.DataFrame({"h3": h3, "lat": 41.0 + rng.random(n), "lng": 29.0 + rng.random(n),
                  "nufus_10dk": rng.random(n) * 100}).to_parquet(tmp_path / "features/h3_ozellikler_istanbul.parquet")
    pd.DataFrame({"h3": h3, "adm2_pcode": ["P1", "P2"] * (n // 2), "aday_f5": True,
                  "kat10_deneme_kume": rng.poisson(2.0, n)}).to_parquet(tmp_path / "features/kategori_10dk_istanbul.parquet")
    pd.DataFrame({"adm2_pcode": ["P1", "P2"], "adm2_name": ["Bir", "Iki"], "durum": ["tam", "tam"]}).to_csv(
        tmp_path / "data/islenmis/ilce_kapsam_istanbul.csv", index=False)
    (tmp_path / "models/profiller/deneme.json").write_text(json.dumps(profil), encoding="utf-8")


def test_main_formu_profilden_okur_ve_yazar(tmp_path):
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_calistir as c
    pr = _kprofil(form="C_plato")
    pr["bilesenler"] = pr["bilesenler"][:1] + pr["bilesenler"][2:]  # nufus + kume
    pr["bilesenler"][0]["agirlik"], pr["bilesenler"][1]["agirlik"] = 0.6, 0.4
    pr["bilesenler"][0]["isaret"] = "+"
    _sentetik_kok(tmp_path, pr)
    oz = c.main("istanbul", kok=tmp_path, histogram_yaz=False)["deneme"]
    assert oz["kumelesme"]["form"] == "C_plato" and oz["kumelesme"]["T"] is not None
    assert [x["yuzdelik"] for x in oz["T_adaylari"]] == [60, 75, 90]
    assert [x["yuzdelik"] for x in oz["T_adaylari"] if x["ana"]] == [75]
    assert all(x["T_ustu_bag_grubu_x_ge_T"] > 0 for x in oz["T_adaylari"])
    # D formu: eşik yok, T tablosu yok
    pr["bilesenler"][1]["kumelesme_form"], pr["bilesenler"][1]["esik_tanimi"] = "D_log1p", None
    (tmp_path / "models/profiller/deneme.json").write_text(json.dumps(pr), encoding="utf-8")
    oz = c.main("istanbul", kok=tmp_path, histogram_yaz=False)["deneme"]
    assert oz["kumelesme"]["form"] == "D_log1p" and oz["kumelesme"]["T"] is None
    assert oz["T_adaylari"] == [] and oz["ana_T"] is None


def test_main_form_alani_yoksa_hata(tmp_path):
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_calistir as c
    pr = _kprofil(alan=False)
    pr["bilesenler"] = pr["bilesenler"][:1] + pr["bilesenler"][2:]
    pr["bilesenler"][0]["agirlik"], pr["bilesenler"][1]["agirlik"] = 0.6, 0.4
    pr["bilesenler"][0]["isaret"] = "+"
    _sentetik_kok(tmp_path, pr)
    with pytest.raises(e.EndeksHatasi, match="kumelesme_form"):
        c.main("istanbul", kok=tmp_path, histogram_yaz=False)


# ---- inceleme raporları (tools/endeks_rapor.py)
def test_rapor_yardimcilari():
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_rapor as r
    assert r.tr(0.9996, 4) == "0,9996" and r.bin_(18071) == "18.071"
    assert r.tr_ad(36.0) == "36" and r.tr_ad(22.5) == "22,50"
    assert r.aralik_metni(2.95, 11.15) == "2–12"   # p5 aşağı, p95 yukarı yuvarlanır
    ilk = [{"ilce": "Fatih", "ilce_kapsam": "tam"}, {"ilce": "Pendik", "ilce_kapsam": "kismi"},
           {"ilce": "Fatih", "ilce_kapsam": "tam"}]
    assert r.ilce_ozeti(ilk) == "Fatih 2, Pendik (kısmi) 1"
    assert r.ilce_etiket(ilk[1]) == "Pendik (kısmi)"


def test_rapor_kafe_esik_gercek_dosyalar():
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_rapor as r
    ozet_yol = KOK / "models/endeks_ozet_istanbul.json"
    parquet = KOK / "features/endeks_istanbul_kafe_restoran.parquet"
    if not (ozet_yol.exists() and parquet.exists()):
        pytest.skip("endeks çıktıları yok")
    ozet = json.loads(ozet_yol.read_text(encoding="utf-8"))
    olc, ayar, n, npoz = r.esik_olcutleri(KOK, "istanbul", "kafe_restoran", ozet["profiller"]["kafe_restoran"],
                                          e.profil_oku(KOK / "models/profiller/kafe_restoran.json"))
    assert ayar["form"] == "C_plato" and [x["q"] for x in olc] == [60, 75, 90]
    ana = [x for x in olc if x["ana"]][0]
    assert ana["q"] == 75 and ana["ortusme20"] == 1.0 and ana["spearman"] == pytest.approx(1.0)
    assert olc[0]["bag_grubu"] > olc[1]["bag_grubu"] > olc[2]["bag_grubu"]   # T büyüdükçe bağ grubu küçülür
    md = r.kafe_esik_rapor(KOK, "istanbul", ozet, "İstanbul")
    assert "varsayılan eşik" in md and "ciro" in md and "Users" not in md


# ---- profil metin temizliği (karar 30) ve rakip_kumelesme.tur
def test_kumelesme_ayari_tur_uyumu():
    p = _kprofil(form="C_plato")
    p["rakip_kumelesme"] = {"tur": "kumelesme_plato"}
    assert e.kumelesme_ayari(p)[1]["kod"] == "C"
    p["rakip_kumelesme"] = {"tur": "kumelesme_esikli"}
    with pytest.raises(e.EndeksHatasi, match="rakip_kumelesme.tur"):
        e.kumelesme_ayari(p)
    d = _kprofil(form="D_log1p", esik=None)
    d["rakip_kumelesme"] = {"tur": "kumelesme_plato"}
    with pytest.raises(e.EndeksHatasi, match="rakip_kumelesme.tur"):
        e.kumelesme_ayari(d)


def test_gercek_profillerde_eski_form_anlatimi_yok():
    tur = {"kafe_restoran": "kumelesme_plato", "ticari_ofis": "kumelesme_log1p", "yazilim_ofisi": "kumelesme_log1p"}
    eski = ["kumelesme_esikli", "eşikten sonra eksi", "eşiğe kadar doğrusal", "sayı uydurulmadı", "aday eşiklerle", "eşik sonrası eksi", "doygunlukta olumsuz"]
    for ad, t in tur.items():
        yol = KOK / f"models/profiller/{ad}.json"
        p = e.profil_oku(yol)
        assert p["rakip_kumelesme"]["tur"] == t
        e.kumelesme_ayari(p)  # tür-form uyumu denetimi
        metin = yol.read_text(encoding="utf-8")
        for s in eski:
            assert s not in metin, (ad, s)
    assert e.profil_oku(KOK / "models/profiller/yazilim_ofisi.json")["rakip_kumelesme"]["esik_durumu"] == "esik_yok"
    assert e.profil_oku(KOK / "models/profiller/kafe_restoran.json")["rakip_kumelesme"]["esik_durumu"] == "varsayilan"


# ---- iş türüne özgü fark (tools/endeks_ozgu.py)
def _ozgu():
    sys.path.insert(0, str(KOK / "tools"))
    import endeks_ozgu
    return endeks_ozgu


def test_ortak_ozgu_ayrimi_deger_esitligi():
    o = _ozgu()
    x = np.array([0.0, 1.0, 2.0, 5.0])
    ham = {"a": {"nufus": x, "ozel": np.array([1.0, 1.0, 0.0, 0.0])},
           "b": {"kisi": x.copy(), "baska": np.array([3.0, 1.0, 0.0, 0.0])},   # farklı ad, aynı değer
           "c": {"yalniz": np.array([9.0, 8.0, 7.0, 6.0])}}
    r = o.ortak_ozgu_ayrimi(ham)
    assert r["a"]["nufus"] == [("b", "kisi")] and r["b"]["kisi"] == [("a", "nufus")]
    assert r["a"]["ozel"] == [] and r["b"]["baska"] == [] and r["c"]["yalniz"] == []


def test_ozgu_alt_skor_normalize_agirlik_ve_hata():
    o = _ozgu()
    # değerler ikili kesirdir: 0. ve 2. satırın skoru tam olarak 7/16 (yuvarlama yok, her toplama sırasında eşit)
    P = np.array([[0.25, 1.0, 0.5], [0.875, 0.5, 0.5], [0.5, 0.25, 0.5], [1.0, 1.0, 0.5]])
    w = np.array([0.375, 0.125, 0.5])
    ws, ham, skor, sira = o.ozgu_alt_skor(P, w, [0, 1])
    assert ws.tolist() == [0.75, 0.25]
    assert ham.tolist() == [0.4375, 0.78125, 0.4375, 1.0]
    assert skor == pytest.approx([100 / 6, 200 / 3, 100 / 6, 100.0])   # bağlı iki satır ortalama yüzdelik alır
    assert sira.tolist() == [3, 2, 3, 1]                               # bağda en küçük sıra
    with pytest.raises(e.EndeksHatasi, match="özgü bileşen yok"):
        o.ozgu_alt_skor(P, w, [])


def test_goreli_fark_ve_ortusme():
    o = _ozgu()
    E = np.array([[10.0, 20.0, 30.0], [20.0, 20.0, 20.0], [0.0, 10.0, 50.0]])
    assert o.goreli_fark(E, 0) == pytest.approx([10 - 10, 20 - 15, 30 - 35])
    assert o.goreli_fark(E, 2) == pytest.approx([0 - 15, 10 - 20, 50 - 25])
    assert o.ortusme([1, 2, 3], [3, 4]) == 1
    assert list(o.ilk_k(np.array([1.0, 5.0, 3.0]), 2)) == [1, 2]


def test_ozgu_gercek_dosyalar_ve_rapor():
    o = _ozgu()
    ozet_yol = KOK / "models/endeks_ozet_istanbul.json"
    if not all((KOK / f"features/endeks_istanbul_{a}.parquet").exists() for a in o.UC):
        pytest.skip("endeks çıktıları yok")
    onceki = {a: (KOK / f"features/endeks_istanbul_{a}.parquet").read_bytes() for a in o.UC}
    s = o.hesapla(KOK, "istanbul", n=20)
    assert {a: (KOK / f"features/endeks_istanbul_{a}.parquet").read_bytes() for a in o.UC} == onceki  # endeks dosyaları değişmez
    siniflar = {a: {b["bilesen"]: b["sinif"] for b in s["ayrim"][a]} for a in o.UC}
    assert siniflar["ticari_ofis"]["ofis_yogunlugu"] == "ortak" and siniflar["yazilim_ofisi"]["diger_ofisler"] == "ortak"
    assert siniflar["kafe_restoran"]["nufus"] == "ortak" and siniflar["kafe_restoran"]["kumelesme"] == "ozgu"
    for a in o.UC:
        norm = [b["ozgu_alt_kume_agirligi"] for b in s["ayrim"][a] if b["sinif"] == "ozgu"]
        assert sum(norm) == pytest.approx(1.0)
        assert len(s["ozgu"][a]["ilk20"]) == 20 and len(s["fark"][a]["ilk20"]) == 20
    md = o.rapor(s, "İstanbul")
    assert o.KARAR29_CUMLE in md and "yerine geçmez" in md and "Users" not in md
    if ozet_yol.exists():
        sys.path.insert(0, str(KOK / "tools"))
        import endeks_rapor as r
        ilk = r.ilk20_rapor(json.loads(ozet_yol.read_text(encoding="utf-8")), "istanbul", "İstanbul")
        assert o.KARAR29_CUMLE in ilk


def test_tek_poi_sicramasi_sentetik():
    o = _ozgu()
    # 100 hücre: bileşen sayımı 0 (60 hücre), 1 (30 hücre), 2 (10 hücre); normalize değer yüzdelik (tek değer / sayım)
    sayim = np.array([0.0] * 60 + [1.0] * 30 + [2.0] * 10)
    from siralama import yuzdelik_sira
    p = yuzdelik_sira(sayim)
    diger = np.linspace(0.0, 1.0, 100)[np.random.RandomState(1).permutation(100)]
    w = 0.25
    ham = w * p + 0.75 * diger
    r = o.tek_poi_sicramasi(ham, p, sayim, w, 20)
    d = w * (p[sayim == 1][0] - p[sayim == 0][0])
    assert r["ham_artis"] == pytest.approx(d) and d > 0
    assert r["once"] == pytest.approx(20.0, abs=1.0)
    assert r["sonra"] > r["once"]
    # el ile: referans hücre eklenmiş dağılımda sıra
    v = np.percentile(ham, 20)
    elle = 100.0 * (np.sum(ham < v + d)) / 100.0   # n=100, eklenen hücre 101. eleman: (rank-1)/(n_toplam-1)
    assert r["sonra"] == pytest.approx(elle, abs=1.0)
    assert 0.0 <= r["gercek_hucre_once"] <= 100.0 and r["gercek_hucre_sonra"] > r["gercek_hucre_once"]
    assert o.yuvarla_tam(52.18) == 52 and o.yuvarla_tam(96.5) == 97 and o.yuvarla_tam(19.49) == 19
    with pytest.raises(e.EndeksHatasi, match="sayımı 0 ve 1"):
        o.tek_poi_sicramasi(ham, p, np.zeros(100), w, 20)
    with pytest.raises(e.EndeksHatasi, match="yüzdelik"):
        o.tek_poi_sicramasi(ham, p, sayim, w, 120)
    with pytest.raises(e.EndeksHatasi, match="monoton"):
        o.tek_poi_sicramasi(ham, np.linspace(0, 1, 100), sayim, w, 20)


def test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok():
    o = _ozgu()
    ornek = {"agirlik": 0.25, "yuzdelikler": {
        "20": {"once": 20.0, "sonra": 52.18, "ham_artis": 0.1, "gercek_hucre_once": 20.0, "gercek_hucre_sonra": 52.2},
        "90": {"once": 90.0, "sonra": 97.44, "ham_artis": 0.1, "gercek_hucre_once": 88.75, "gercek_hucre_sonra": 96.49}}}
    c = o.tek_poi_cumle(ornek)
    assert "tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler" in c and "(örnek: 20 \u2192 52)" in c
    assert "90. yüzdeliğinde 90 \u2192 97" in c and "sayımı 0 \u2192 1" in c and " içerir (" in c and "tablo yer önerisi değildir" in c and "89 → 96" in c
    assert "yer önerisi değildir" in o.tek_poi_cumle(None) and "\u2192" not in o.tek_poi_cumle(None)


def test_ozgu_rapor_gercek_dosyalarla_fark_hucre_tablosu_kaldirildi():
    o = _ozgu()
    if not all((KOK / f"features/endeks_istanbul_{a}.parquet").exists() for a in o.UC):
        pytest.skip("endeks çıktıları yok")
    s = o.hesapla(KOK, "istanbul", n=5)
    t = s["tek_poi_ornek"]["yuzdelikler"]
    assert o.yuvarla_tam(t["20"]["once"]) == 20 and o.yuvarla_tam(t["20"]["sonra"]) == 52
    assert o.yuvarla_tam(t["90"]["once"]) == 90 and o.yuvarla_tam(t["90"]["sonra"]) == 97
    md = o.rapor(s, "İstanbul")
    assert "Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20" not in md
    assert "### 3.2" not in md and "### 4.2" not in md and "### 5.2" not in md
    assert "### 3.1" in md and "### 4.1" in md and "### 5.1" in md and "## 2. Özet" in md
    assert "(örnek: 20 \u2192 52)" in md and "90 \u2192 97" in md and "sayımı 0 \u2192 1" in md
    assert " içerir (" in md and "içerebilir" not in md and "'den" not in md.split("## 2. Özet")[1].split("**Sıra aralığı yöntemi:**")[0]
    assert "Fark ilk 20 ilçe özeti" not in md and "Özgü ilk 20 ilçe özeti" in md
    ozet = [l for l in md.split("## 2. Özet")[1].splitlines() if l.startswith("|")][:5]
    assert len({l.count("|") for l in ozet}) == 1 and ozet[0].count("|") == 10   # başlık, ayraç, 3 profil satırı: 9 sütun
    assert o.KARAR29_CUMLE in md and "Users" not in md


def test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni():
    """Diskteki rapor ve JSON, güncel üretici kodun (varsayılan parametreler) çıktısıyla birebir aynı olmalı."""
    o = _ozgu()
    rapor_yol = KOK / "reports/endeks-ozgu-fark-istanbul.md"
    json_yol = KOK / "models/endeks_ozgu_fark_istanbul.json"
    eksik = [a for a in o.UC if not (KOK / f"features/endeks_istanbul_{a}.parquet").exists()]
    if eksik or not rapor_yol.exists() or not json_yol.exists():
        pytest.skip("atlandı: endeks parquet dosyaları (features/, git dışı) veya diskteki özgü fark raporu/JSON'u bu makinede yok; "
                    "karşılaştırılacak girdi olmadan rapor-kod eşleşmesi denetlenemez")
    s = o.hesapla(KOK, "istanbul")
    assert rapor_yol.read_text(encoding="utf-8") == o.rapor(s, "İstanbul"), "disk raporu güncel koddan farklı; yeniden üretin"
    assert json.loads(json_yol.read_text(encoding="utf-8")) == json.loads(json.dumps(s, ensure_ascii=False))
