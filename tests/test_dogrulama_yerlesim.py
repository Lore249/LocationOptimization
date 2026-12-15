"""tools/dogrulama.py 5.4b eklemeleri: ilk %10 isabeti, lift, PR-AUC, pi düzeltmesi, blok bootstrap, Jaccard."""
import pathlib
import sys

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import dogrulama as dg


# ---- ilk %10 isabeti
def test_ilk_yuzde_mukemmel_ve_ters():
    y = np.array([1] * 10 + [0] * 90)
    s = np.concatenate([np.full(10, 2.0) + np.arange(10), np.zeros(90)])
    assert dg.ilk_yuzde_isabet(y, s, 0.10) == pytest.approx(1.0)
    assert dg.ilk_yuzde_isabet(y, -s, 0.10) == pytest.approx(0.0)


def test_ilk_yuzde_hepsi_esit_skor_beklenti_orani():
    """Tüm skorlar eşitse kesirli dağıtım tam olarak oranı verir (rastgele beklenti 0,10)."""
    y = np.array([1] * 20 + [0] * 80)
    assert dg.ilk_yuzde_isabet(y, np.ones(100), 0.10) == pytest.approx(0.10)
    y2 = np.array([1] * 7 + [0] * 28)   # n = 35, oran 0,10 -> 3,5 hücre: kesirli
    assert dg.ilk_yuzde_isabet(y2, np.zeros(35), 0.10) == pytest.approx(0.10)


def test_ilk_yuzde_kesirli_sinir_bagsiz():
    """n = 15 -> ilk %10 = 1,5 hücre: ilk hücre tam, ikinci hücrenin yarısı sayılır (bağsız skorlarda da kesirli k)."""
    y = np.array([1, 1] + [0] * 13)
    s = np.arange(15, 0, -1, dtype=float)
    assert dg.ilk_yuzde_isabet(y, s, 0.10) == pytest.approx((1 + 0.5) / 2)


def test_ilk_yuzde_sinirdaki_bag_kesirli_dagitilir():
    """n = 10, oran 0,3 -> 3 hücre. Skorlar [5, 3, 3, 3, ...]: üstte 1 hücre kesin, sınır grubu 3 hücre (1 pozitif) -> 2/3 pay."""
    y = np.array([0, 0, 0, 1, 1, 0, 0, 0, 0, 0])
    s = np.array([5, 3, 3, 3, 1, 1, 1, 1, 1, 1], dtype=float)
    # kesin üst: hücre 0 (pozitif değil); sınır grubu {1,2,3} içinde pozitif hücre 3 (1 tane), kalan = 3 - 1 = 2 -> 2/3
    assert dg.ilk_yuzde_isabet(y, s, 0.3) == pytest.approx((1 * 2 / 3) / 2)


def test_ilk_yuzde_girdi_sirasindan_bagimsiz():
    rng = np.random.default_rng(3)
    y = (rng.random(300) < 0.2).astype(int)
    s = np.round(rng.random(300), 1)           # çok bağ
    i = rng.permutation(300)
    assert dg.ilk_yuzde_isabet(y, s) == pytest.approx(dg.ilk_yuzde_isabet(y[i], s[i]))


def test_ilk_yuzde_hatalar_ve_nan():
    assert np.isnan(dg.ilk_yuzde_isabet(np.zeros(10), np.arange(10)))
    with pytest.raises(ValueError):
        dg.ilk_yuzde_isabet(np.array([1, 0]), np.array([np.nan, 1.0]))
    with pytest.raises(ValueError):
        dg.ilk_yuzde_isabet(np.array([1, 0]), np.array([1.0, 0.0]), 0.0)


def test_lift():
    assert dg.lift_ilk_yuzde(0.37, 0.10) == pytest.approx(3.7)


def test_permutasyon_ilk_yuzde_beklenti():
    y = (np.random.default_rng(0).random(500) < 0.25).astype(int)
    r = dg.permutasyon_ilk_yuzde(y, 300, 1, 0.10)
    assert r["ortalama"] == pytest.approx(0.10, abs=0.01)
    assert r["p2_5"] < 0.10 < r["p97_5"]
    assert dg.permutasyon_ilk_yuzde(y, 20, 5) == dg.permutasyon_ilk_yuzde(y, 20, 5)


# ---- PR-AUC
def test_pr_auc_mukemmel_ve_taban():
    y = np.array([1] * 30 + [0] * 70)
    assert dg.pr_auc(y, y.astype(float)) == pytest.approx(1.0)
    rng = np.random.default_rng(2)
    v = np.mean([dg.pr_auc(y, rng.random(100)) for _ in range(200)])
    assert v == pytest.approx(0.30, abs=0.04)
    assert np.isnan(dg.pr_auc(np.zeros(5), np.arange(5)))


# ---- pi düzeltmesi
def test_pi_alfa_degerleri_ve_hata():
    a = dg.pi_alfa(0.2, 0.5)
    assert a["pi"] == pytest.approx(0.4) and a["alfa"] == pytest.approx((0.4 - 0.2) / 0.8)
    assert dg.pi_alfa(0.2, 1.0)["alfa"] == pytest.approx(0.0)
    with pytest.raises(ValueError):
        dg.pi_alfa(0.2, 0.0)
    with pytest.raises(ValueError):
        dg.pi_alfa(0.6, 0.5)            # pi >= 1
    with pytest.raises(ValueError):
        dg.pi_alfa(0.0, 0.5)


def _scar(c, n=60000, seed=0):
    rng = np.random.default_rng(seed)
    gercek = rng.random(n) < 0.3
    skor = np.where(gercek, rng.normal(1.0, 1.0, n), rng.normal(0.0, 1.0, n))
    etiketli = gercek & (rng.random(n) < c)
    return gercek.astype(int), etiketli.astype(int), skor


@pytest.mark.parametrize("c", [0.5, 0.75])
def test_pi_duzeltmeli_auc_scar_simulasyon(c):
    gercek, etiketli, skor = _scar(c)
    auc_gercek = dg.auc(gercek, skor)
    auc_gozlenen = dg.auc(etiketli, skor)
    assert auc_gozlenen < auc_gercek - 0.01          # düzeltmesiz AUC aşağı çekilir
    pi_lab = etiketli.mean()
    assert dg.pi_duzeltmeli_auc(auc_gozlenen, pi_lab, c) == pytest.approx(auc_gercek, abs=0.01)


def test_pi_duzeltmeli_auc_c1_degismez():
    assert dg.pi_duzeltmeli_auc(0.83, 0.2, 1.0) == pytest.approx(0.83)


@pytest.mark.parametrize("c", [0.5, 0.75])
def test_pi_duzeltmeli_pr_auc_scar_simulasyon(c):
    gercek, etiketli, skor = _scar(c)
    pr_gercek = dg.pr_auc(gercek, skor)
    assert dg.pr_auc(etiketli, skor) < pr_gercek - 0.05
    assert dg.pi_duzeltmeli_pr_auc(etiketli, skor, c) == pytest.approx(pr_gercek, abs=0.03)
    assert dg.pi_duzeltmeli_pr_auc(etiketli, skor, 1.0) == pytest.approx(dg.pr_auc(etiketli, skor), abs=1e-9)


def test_pi_duzeltmeli_pr_auc_hata():
    with pytest.raises(ValueError):
        dg.pi_duzeltmeli_pr_auc(np.array([1, 0, 1]), np.array([0.1, 0.2, 0.3]), 1.5)


# ---- blok bootstrap
def test_blok_bootstrap_eslestirilmis_ve_tekrarlanabilir():
    rng = np.random.default_rng(0)
    n = 400
    bl = np.array([f"b{i // 20}" for i in range(n)])
    y = (rng.random(n) < 0.3).astype(int)
    s1 = y + rng.normal(0, 0.8, n)
    s2 = rng.random(n)
    met = {"isabet": lambda yy, ss: dg.ilk_yuzde_isabet(yy, ss, 0.1), "auc": dg.auc}
    a = dg.blok_bootstrap(y, {"m": s1, "r": s2}, bl, met, 60, 7)
    b = dg.blok_bootstrap(y, {"m": s1, "r": s2}, bl, met, 60, 7)
    assert all(np.array_equal(a[k], b[k], equal_nan=True) for k in a)
    assert set(a) == {("m", "isabet"), ("m", "auc"), ("r", "isabet"), ("r", "auc")}
    assert np.nanmean(a[("m", "auc")]) > np.nanmean(a[("r", "auc")]) + 0.1
    o = dg.aralik_ozeti(a[("m", "auc")])
    assert o["p2_5"] <= o["ortalama"] <= o["p97_5"] and o["n"] == 60


def test_blok_bootstrap_ayni_blok_birlikte_cekilir():
    """Bir blok çekilince içindeki tüm hücreler birlikte gelir: iki blok (7 ve 3 hücre) yerine koymayla çekilirse n yalnızca 14, 10 ya da 6 olur."""
    bl = np.array(["a"] * 7 + ["b"] * 3)
    y = np.array([1, 0] * 5)
    r = dg.blok_bootstrap(y, {"s": np.arange(10, dtype=float)}, bl, {"n": lambda yy, ss: float(len(yy))}, 60, 1)[("s", "n")]
    assert set(np.unique(r)) <= {6.0, 10.0, 14.0}
    assert len(np.unique(r)) >= 2


def test_aralik_ozeti_nan_atlanir():
    assert dg.aralik_ozeti([np.nan, np.nan])["n"] == 0
    assert dg.aralik_ozeti([1.0, np.nan, 3.0])["ortalama"] == pytest.approx(2.0)


# ---- Jaccard
def test_ilk_yuzde_kumesi_ve_jaccard():
    s = np.arange(100, dtype=float)
    k = dg.ilk_yuzde_kumesi(s, 0.10)
    assert k == set(range(90, 100))
    assert dg.jaccard(k, k) == pytest.approx(1.0)
    assert dg.jaccard({1, 2}, {3}) == pytest.approx(0.0)
    assert dg.jaccard({1, 2, 3}, {2, 3, 4}) == pytest.approx(0.5)
    assert np.isnan(dg.jaccard(set(), set()))
    assert len(dg.ilk_yuzde_kumesi(np.arange(101, dtype=float), 0.10)) == 11     # ceil(10,1)
