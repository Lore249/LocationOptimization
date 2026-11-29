import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from skor import (bilesen_normalize, agirlikli_toplam, agirlik_oynat, sira_min,
                  ayirt_edilemez_bayrak, bag_ozeti, katkilar, alt_skor)


def test_negatif_yon():
    v = [1, 2, 3]
    assert bilesen_normalize(v, +1) == pytest.approx([0, 0.5, 1])
    assert bilesen_normalize(v, -1) == pytest.approx([1, 0.5, 0])


def test_agirlikli_toplam():
    B = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]])
    assert agirlikli_toplam(B, [0.75, 0.25]) == pytest.approx([0.75, 0.25, 0.5])


def test_agirlik_oynat_normalize_aralik_tekrar():
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    W = agirlik_oynat(w, 200, seed=1, alt=0.5, ust=1.5)
    assert W.shape == (200, 5)
    assert W.sum(axis=1) == pytest.approx(np.ones(200))
    # normalize öncesi çarpan 0,5-1,5: normalize sonrası oran w'ye göre en çok 3x sapar
    oran = W / w
    assert (oran.max(axis=1) / oran.min(axis=1)).max() <= 3.0 + 1e-9
    assert np.array_equal(W, agirlik_oynat(w, 200, seed=1))
    assert not np.array_equal(W, agirlik_oynat(w, 200, seed=2))


def test_sira_min_bag():
    assert list(sira_min(np.array([5.0, 9.0, 9.0, 1.0]))) == [3, 1, 1, 4]


def test_ayirt_edilemez():
    sira = np.array([19, 20, 21, 22, 5])
    p5 = np.array([10, 15, 18, 25, 1])
    p95 = np.array([22, 20, 30, 30, 8])
    # 0: ilk-20 ve p95>20 -> True; 1: ilk-20, p95=20 -> False; 2: dışı, p5<=20 -> True;
    # 3: dışı, p5>20 -> False; 4: kesin içeride -> False
    assert list(ayirt_edilemez_bayrak(sira, p5, p95, 20)) == [True, False, True, False, False]


def test_bag_ozeti():
    n_ben, en_buyuk = bag_ozeti([0, 0, 0, 1, 2, 2])
    assert (n_ben, en_buyuk) == (3, 3)


def test_agirlik_oynat_pm20():
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    W = agirlik_oynat(w, 300, seed=20261129, alt=0.8, ust=1.2)
    assert W.sum(axis=1) == pytest.approx(np.ones(300))
    oran = W / w
    assert (oran.max(axis=1) / oran.min(axis=1)).max() <= 1.2 / 0.8 + 1e-9
    W50 = agirlik_oynat(w, 300, seed=20261129, alt=0.5, ust=1.5)
    assert (W - w).std() < (W50 - w).std()


def test_katki_toplami_skor_ve_alt_skor():
    B = np.array([[1.0, 0.2, 0.4, 0.9, 0.5], [0.0, 0.0, 0.0, 0.0, 1.0]])
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    K = katkilar(B, w)
    assert K.sum(axis=1) == pytest.approx(agirlikli_toplam(B, w))
    assert K[0, 3] == pytest.approx(0.15 * 0.9)
    assert alt_skor(B, w, [0, 1, 2]) == pytest.approx([(0.35 + 0.03 + 0.04) / 0.6, 0.0])
