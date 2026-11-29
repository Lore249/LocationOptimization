import sys
import pathlib

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from viirs_cek import koleksiyon_sec


@pytest.mark.parametrize("yil", [2013, 2019, 2021])
def test_v21(yil):
    assert koleksiyon_sec(yil) == "NOAA/VIIRS/DNB/ANNUAL_V21"


@pytest.mark.parametrize("yil", [2022, 2023, 2025])
def test_v22(yil):
    assert koleksiyon_sec(yil) == "NOAA/VIIRS/DNB/ANNUAL_V22"


def test_2013_oncesi_hata():
    with pytest.raises(ValueError):
        koleksiyon_sec(2012)


RES = 1 / 240  # 15 yay saniyesi


def test_hizali_pencere_istanbul_bbox():
    from viirs_cek import hizali_pencere
    tr, w, h = hizali_pencere([28.5, 40.8, 29.5, 41.3], -180.0, 90.0, RES)
    assert (w, h) == (240, 120)
    assert tr[0] == RES and tr[4] == -RES and tr[1] == 0 and tr[3] == 0
    assert tr[2] == pytest.approx(28.5) and tr[5] == pytest.approx(41.3)


def test_hizali_pencere_kapsar_ve_hizali():
    from viirs_cek import hizali_pencere
    x0, y0 = -180.0, 90.0
    bbox = [28.503, 40.803, 29.497, 41.297]  # ızgara dışı köşeler
    tr, w, h = hizali_pencere(bbox, x0, y0, RES)
    bati, ust = tr[2], tr[5]
    dogu, alt = bati + w * RES, ust - h * RES
    assert bati <= bbox[0] and dogu >= bbox[2]
    assert alt <= bbox[1] and ust >= bbox[3]
    # köşeler ızgaraya hizalı (tam sayı piksel kayması)
    for v, o in ((bati, x0), (dogu, x0), (ust, y0), (alt, y0)):
        k = (v - o) / RES
        assert k == pytest.approx(round(k), abs=1e-6)
    # en fazla 1 piksel fazlalık
    assert bati > bbox[0] - RES and dogu < bbox[2] + RES
    assert alt > bbox[1] - RES and ust < bbox[3] + RES
    assert (w, h) == (240, 120)


def test_tif_parametreleri_dogal_izgara():
    from viirs_cek import tif_parametreleri
    p = tif_parametreleri([28.5, 40.8, 29.5, 41.3], -180.0, 90.0, RES)
    assert p["crs"] == "EPSG:4326"
    assert p["format"] == "GEO_TIFF"
    assert p["dimensions"] == "240x120"
    assert p["crs_transform"][0] == RES
    assert "scale" not in p and "region" not in p


def test_hizali_pencere_gercek_baslangic_241x121():
    from viirs_cek import hizali_pencere
    x0, y0, res = -180.00208333335, 75.00208333335, 0.0041666667
    bbox = [28.5, 40.8, 29.5, 41.3]
    tr, w, h = hizali_pencere(bbox, x0, y0, res)
    assert (w, h) == (241, 121)
    bati, ust = tr[2], tr[5]
    dogu, alt = bati + w * res, ust - h * res
    assert bati <= bbox[0] and dogu >= bbox[2] and alt <= bbox[1] and ust >= bbox[3]
    for v, o in ((bati, x0), (dogu, x0), (ust, y0), (alt, y0)):
        k = (v - o) / res
        assert k == pytest.approx(round(k), abs=1e-6)
