import pathlib
import sys

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from nufus_cek import kirp, url_olustur


@pytest.fixture
def sentetik(tmp_path):
    # 10x10 hücre, hücre 1 derece, sol üst (0, 10). Değer = 1; (0,0) nodata, (5,5) = 5.
    veri = np.ones((10, 10), dtype="float32")
    veri[0, 0] = -99999
    veri[5, 5] = 5.0
    yol = tmp_path / "s.tif"
    with rasterio.open(yol, "w", driver="GTiff", height=10, width=10, count=1, dtype="float32",
                       crs="EPSG:4326", transform=from_origin(0, 10, 1, 1), nodata=-99999) as d:
        d.write(veri, 1)
    return yol


def test_url_kalibi():
    assert url_olustur(2025) == ("https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/TUR/v1/"
                                 "100m/constrained/tur_pop_2025_CN_100m_R2025A_v1.tif")
    assert "/2024/" in url_olustur(2024) and "tur_pop_2024_CN" in url_olustur(2024)


def test_tam_kirpma_nodata_haric(sentetik, tmp_path):
    s = kirp(sentetik, tmp_path / "o.tif", (0, 0, 10, 10))
    assert s["hucre_toplam"] == 100
    assert s["nodata_disi_hucre"] == 99
    assert s["toplam_nufus"] == pytest.approx(98 + 5)
    assert s["negatif_hucre"] == 0


def test_bbox_disi_atilir(sentetik, tmp_path):
    # x 2..5, y 2..5 -> 3x3 hücre; 5 değerli hücre (x 5..6, y 4..5) bbox dışında kalır.
    hedef = tmp_path / "o.tif"
    s = kirp(sentetik, hedef, (2, 2, 5, 5))
    assert s["boyut_satir_sutun"] == [3, 3]
    assert s["toplam_nufus"] == pytest.approx(9.0)
    with rasterio.open(hedef) as d:
        assert d.bounds.left == pytest.approx(2) and d.bounds.top == pytest.approx(5)


def test_nodata_hucre_toplamdan_haric(sentetik, tmp_path):
    # x 0..2, y 8..10 -> 4 hücre, biri nodata.
    s = kirp(sentetik, tmp_path / "o.tif", (0, 8, 2, 10))
    assert s["nodata_disi_hucre"] == 3
    assert s["toplam_nufus"] == pytest.approx(3.0)
