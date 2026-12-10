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
