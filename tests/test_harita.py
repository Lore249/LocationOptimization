import sys
import pathlib

import h3
import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from harita import hucre_haritasi


def _hucreler(n=7):
    c = h3.latlng_to_cell(41.0, 29.0, 9)
    return list(h3.grid_disk(c, 1))[:n]


def test_dosya_olusur_ve_bos_degil(tmp_path):
    hs = _hucreler()
    yol = tmp_path / "a.png"
    hucre_haritasi(hs, np.arange(len(hs), dtype=float), yol, "deneme")
    assert yol.exists() and yol.stat().st_size > 1000
    assert yol.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_etiketli_ve_kategorik(tmp_path):
    hs = _hucreler()
    yol = tmp_path / "b.png"
    hucre_haritasi(hs, ["a", "b", "a", "c", "b", "a", "c"], yol, "kat",
                   etiketler=list("ABCDEFG"), kategorik=True)
    assert yol.stat().st_size > 1000


def test_nan_deger_cizilir(tmp_path):
    hs = _hucreler()
    v = np.arange(len(hs), dtype=float)
    v[0] = np.nan
    yol = tmp_path / "c.png"
    hucre_haritasi(hs, v, yol, "nan")
    assert yol.stat().st_size > 1000


def test_uzunluk_uyumsuz_hata(tmp_path):
    with pytest.raises(ValueError):
        hucre_haritasi(_hucreler(), [1.0, 2.0], tmp_path / "d.png", "x")
    with pytest.raises(ValueError):
        hucre_haritasi(_hucreler(), np.arange(7.0), tmp_path / "e.png", "x", etiketler=["A"])
