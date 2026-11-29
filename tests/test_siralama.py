import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from siralama import spearman, ilk_k_ortusme


def test_spearman_mukemmel_ve_ters():
    x = np.array([1.0, 2.0, 3.0, 4.0])
    assert spearman(x, x * 10) == pytest.approx(1.0)
    assert spearman(x, -x) == pytest.approx(-1.0)


def test_spearman_bagli_degerler():
    # bilinen: scipy.stats.spearmanr([1,2,2,3],[1,3,2,4]) = 0.948683...
    assert spearman([1, 2, 2, 3], [1, 3, 2, 4]) == pytest.approx(0.9486833, abs=1e-6)


def test_spearman_sabit_dizi_nan():
    assert np.isnan(spearman([1, 1, 1], [1, 2, 3]))


def test_ilk_k_ortusme():
    a = np.array([10, 9, 8, 1, 0])
    b = np.array([10, 1, 8, 9, 0])
    assert ilk_k_ortusme(a, b, 2) == 0.5   # {0,1} ile {0,2}
    assert ilk_k_ortusme(a, a, 3) == 1.0
    with pytest.raises(ValueError):
        ilk_k_ortusme(a, b, 9)


def test_yuzdelik_sira_basit_ve_bag():
    from siralama import yuzdelik_sira
    # sıra (1..4) -> (r-1)/(n-1)
    assert yuzdelik_sira([10, 20, 30, 40]) == pytest.approx([0, 1 / 3, 2 / 3, 1])
    # bağlar ortalama sıra: [1, 2.5, 2.5, 4] -> [0, .5, .5, 1] * ... (r-1)/3
    assert yuzdelik_sira([1, 5, 5, 9]) == pytest.approx([0, 0.5, 0.5, 1])
    # sabit dizi -> hepsi 0,5 ; tek eleman -> 0,5
    assert yuzdelik_sira([3, 3, 3]) == pytest.approx([0.5, 0.5, 0.5])
    assert yuzdelik_sira([7]) == pytest.approx([0.5])
