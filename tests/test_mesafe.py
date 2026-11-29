import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from mesafe import haversine_m


def test_sifir():
    assert haversine_m(41.0, 29.0, 41.0, 29.0) == 0.0


def test_bir_derece_enlem():
    # 1 derece enlem ~ 111.195 km (R = 6371008.8 m)
    assert haversine_m(41.0, 29.0, 42.0, 29.0) == pytest.approx(111195.1, rel=1e-4)


def test_boylam_enleme_gore_kisalir():
    d = haversine_m(41.0, 29.0, 41.0, 30.0)
    assert d == pytest.approx(111195.1 * np.cos(np.radians(41.0)), rel=2e-3)


def test_simetri_ve_dizi():
    la1, ln1 = np.array([41.0, 40.9]), np.array([29.0, 28.9])
    la2, ln2 = np.array([41.1, 41.2]), np.array([29.1, 29.3])
    a = haversine_m(la1, ln1, la2, ln2)
    b = haversine_m(la2, ln2, la1, ln1)
    assert a.shape == (2,) and np.allclose(a, b) and (a > 0).all()


def test_yayin_broadcast():
    d = haversine_m(np.array([41.0, 41.1])[:, None], np.array([29.0, 29.1])[:, None],
                    np.array([41.0, 41.05, 41.2])[None, :], np.array([29.0, 29.0, 29.0])[None, :])
    assert d.shape == (2, 3)
    assert d[0, 0] == 0.0
