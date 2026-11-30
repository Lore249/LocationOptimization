import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from dogrulama import (
    auc, ilk_k_isabet, spearman_skor, blok_ata, katlama_ata, katlama_maskeleri,
    permutasyon_temel, ablasyon_agirliklari, birlesik_skor, ozet,
)


def test_auc_mukemmel_ters_rastgele():
    y = np.array([1] * 50 + [0] * 150)
    s = np.concatenate([np.full(50, 2.0), np.zeros(150)])
    assert auc(y, s) == pytest.approx(1.0)
    assert auc(y, -s) == pytest.approx(0.0)
    rng = np.random.default_rng(1)
    vals = [auc(y, rng.random(200)) for _ in range(200)]
    assert np.mean(vals) == pytest.approx(0.5, abs=0.02)


def test_auc_baglar_yarim():
    y = np.array([1, 1, 0, 0])
    assert auc(y, np.ones(4)) == pytest.approx(0.5)


def test_auc_tek_sinif_nan():
    assert np.isnan(auc(np.zeros(5), np.arange(5)))


def test_ilk_k_dogru():
    y = np.array([1, 0, 1, 0, 0, 0, 0, 0, 0, 1])
    s = np.array([9, 8, 7, 6, 5, 4, 3, 2, 1, 0], dtype=float)
    r = ilk_k_isabet(y, s, 3)
    assert r["oran"] == pytest.approx(2 / 3)
    assert r["taban"] == pytest.approx(0.3)
    assert r["lift"] == pytest.approx((2 / 3) / 0.3)


def test_ilk_k_gecersiz():
    with pytest.raises(ValueError):
        ilk_k_isabet(np.array([1, 0]), np.array([1.0, 2.0]), 5)


def test_spearman_skor_tam_ve_ters():
    c = np.arange(10, dtype=float)
    assert spearman_skor(c, c) == pytest.approx(1.0)
    assert spearman_skor(c, -c) == pytest.approx(-1.0)


def test_blok_atama_ayni_blok_ayni_katlama():
    blok = np.array(list("aabbccddeeff") * 5)
    k = katlama_ata(blok, 3, seed=7)
    for b in set(blok):
        assert len(set(k[blok == b])) == 1
    assert set(k) == {0, 1, 2}


def test_katlama_tekrarlanabilir_ve_seed_duyarli():
    blok = np.array([f"b{i}" for i in range(40)] * 3)
    assert np.array_equal(katlama_ata(blok, 5, 1), katlama_ata(blok, 5, 1))
    assert not np.array_equal(katlama_ata(blok, 5, 1), katlama_ata(blok, 5, 2))


def test_katlama_dengeli_blok_sayisi():
    blok = np.array([f"b{i}" for i in range(23)])
    k = katlama_ata(blok, 5, 3)
    sayim = np.bincount(k, minlength=5)
    assert sayim.max() - sayim.min() <= 1


def test_katlama_maskeleri_ayrik_ve_tam():
    k = np.array([0, 1, 2, 0, 1, 2])
    m = katlama_maskeleri(k, 3)
    assert len(m) == 3
    assert np.sum(m, axis=0).tolist() == [1] * 6


def test_blok_ata_h3_ust_hucre():
    import h3
    h = h3.latlng_to_cell(41.0, 29.0, 9)
    h2 = h3.latlng_to_cell(41.0001, 29.0001, 9)
    uzak = h3.latlng_to_cell(40.0, 27.0, 9)
    b = blok_ata([h, h2, uzak], 6)
    assert b[0] == b[1] != b[2]
    assert b[0] == h3.cell_to_parent(h, 6)


def test_permutasyon_tekrarlanabilir_ve_merkez():
    y = np.array([1] * 30 + [0] * 170)
    a = permutasyon_temel(y, 200, seed=5, ks=(10, 50))
    b = permutasyon_temel(y, 200, seed=5, ks=(10, 50))
    assert a == b
    assert a["auc"]["ortalama"] == pytest.approx(0.5, abs=0.02)
    assert a["auc"]["p2_5"] < 0.5 < a["auc"]["p97_5"]
    assert "ilk_10_oran" in a and "spearman" in a


def test_ablasyon_agirliklari_normalize():
    w = {"nufus": 0.35, "isik": 0.15, "poi": 0.10}
    cik = ablasyon_agirliklari(w, cikar="isik")
    assert cik["isik"] == 0 and sum(cik.values()) == pytest.approx(1.0)
    assert cik["nufus"] == pytest.approx(0.35 / 0.45)
    tek = ablasyon_agirliklari(w, tek="poi")
    assert tek == {"nufus": 0.0, "isik": 0.0, "poi": 1.0}
    with pytest.raises(ValueError):
        ablasyon_agirliklari(w, cikar="isik", tek="poi")
    with pytest.raises(KeyError):
        ablasyon_agirliklari(w, cikar="yok")


def test_birlesik_skor_yuzdelik():
    bil = {"nufus": np.array([1.0, 2, 3, 4]), "isik": np.array([4.0, 3, 2, 1])}
    s = birlesik_skor(bil, {"nufus": 1.0, "isik": 0.0})
    assert np.allclose(s, [0, 1 / 3, 2 / 3, 1])


def test_ozet_alanlari():
    o = ozet([1.0, 2.0, 3.0])
    assert o["ortalama"] == pytest.approx(2.0)
    assert o["min"] == 1.0 and o["maks"] == 3.0
    assert o["std"] == pytest.approx(np.std([1, 2, 3], ddof=1))


def test_rapor_modulu_iceri_aktarilinca_rapor_yazmaz():
    import importlib
    import time
    rapor = pathlib.Path(__file__).resolve().parents[1] / "reports" / "model-dogrulama.md"
    onceki = rapor.stat().st_mtime_ns
    time.sleep(0.05)
    sys.modules.pop("dogrulama_rapor", None)
    importlib.import_module("dogrulama_rapor")
    assert rapor.stat().st_mtime_ns == onceki
