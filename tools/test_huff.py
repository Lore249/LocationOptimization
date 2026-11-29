import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from huff import huff_olasiliklari


def test_satirlar_toplami_bir():
    p = huff_olasiliklari([1, 2, 3], [[1, 2, 3], [2, 1, 4]], alfa=1.8)
    assert np.allclose(p.sum(axis=1), 1.0)


def test_esit_cekicilik_ve_mesafe_esit_olasilik():
    p = huff_olasiliklari([5, 5], [[2, 2]])
    assert np.allclose(p, [[0.5, 0.5]])


def test_yakin_magaza_daha_cekici():
    p = huff_olasiliklari([1, 1], [[1, 3]])
    assert p[0, 0] > p[0, 1]


def test_gecersiz_girdi_hata_verir():
    with pytest.raises(ValueError):
        huff_olasiliklari([1, -1], [[1, 2]])