import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from izokron import yurume_esigi_m, yaricap_toplami
from mesafe import haversine_m


def test_esik_formulu():
    assert yurume_esigi_m(5) == pytest.approx(5 * 80 / 1.3)
    assert yurume_esigi_m(10) == pytest.approx(10 * 80 / 1.3)
    assert yurume_esigi_m(5, hiz_m_dk=60, dolasim=1.0) == pytest.approx(300.0)


def test_esik_gecersiz():
    with pytest.raises(ValueError):
        yurume_esigi_m(5, dolasim=0.9)
    with pytest.raises(ValueError):
        yurume_esigi_m(-1)


def _noktalar():
    # 0.001 derece enlem ~ 111.2 m; kaynaklar kuzeye doğru 0, 111, 222, 333, 444 m
    lat = 41.0 + 0.001 * np.arange(5)
    lng = np.full(5, 29.0)
    return lat, lng, np.array([1.0, 2.0, 4.0, 8.0, 16.0])


def test_elle_ornek_ve_sinir():
    lat, lng, v = _noktalar()
    # hedef = ilk nokta, r = 250 m -> ilk 3 nokta (0, 111, 222)
    r = yaricap_toplami(np.array([41.0]), np.array([29.0]), lat, lng, v, 250.0)
    assert r[0] == 7.0
    # tam sınırdaki nokta içeride sayılır
    d2 = float(haversine_m(41.0, 29.0, lat[2], 29.0))
    assert yaricap_toplami(np.array([41.0]), np.array([29.0]), lat, lng, v, d2 + 1e-6)[0] == 7.0
    assert yaricap_toplami(np.array([41.0]), np.array([29.0]), lat, lng, v, d2 - 1.0)[0] == 3.0


def test_cok_buyuk_r_toplam_korunur():
    lat, lng, v = _noktalar()
    r = yaricap_toplami(lat, lng, lat, lng, v, 1e7)
    assert np.allclose(r, v.sum())


def test_monotonluk():
    rng = np.random.default_rng(0)
    lat = 41.0 + rng.random(200) * 0.05
    lng = 29.0 + rng.random(200) * 0.05
    v = rng.random(200)
    a = yaricap_toplami(lat, lng, lat, lng, v, 300.0)
    b = yaricap_toplami(lat, lng, lat, lng, v, 600.0)
    assert (b >= a - 1e-12).all() and (a >= v - 1e-12).all()


def test_balltree_ile_saf_numpy_ayni():
    rng = np.random.default_rng(1)
    lat = 41.0 + rng.random(300) * 0.05
    lng = 29.0 + rng.random(300) * 0.05
    v = rng.random(300)
    a = yaricap_toplami(lat, lng, lat, lng, v, 500.0)
    d = haversine_m(lat[:, None], lng[:, None], lat[None, :], lng[None, :])
    b = ((d <= 500.0) * v[None, :]).sum(axis=1)
    assert np.allclose(a, b)


def test_raster_noktalari_nodata_haric_ve_toplam(tmp_path):
    import rasterio
    from rasterio.transform import from_origin
    from izokron import raster_noktalari
    veri = np.arange(1, 13, dtype="float32").reshape(3, 4)
    veri[0, 0] = -9999.0  # nodata
    yol = tmp_path / "r.tif"
    with rasterio.open(yol, "w", driver="GTiff", height=3, width=4, count=1, dtype="float32",
                       crs="EPSG:4326", transform=from_origin(29.0, 41.0, 0.001, 0.001),
                       nodata=-9999.0) as d:
        d.write(veri, 1)
    lat, lng, deger = raster_noktalari(yol)
    assert len(lat) == len(lng) == len(deger) == 11
    assert deger.sum() == pytest.approx(78.0 - 1.0)  # 1..12 toplamı 78, nodata (1) hariç
    # ikinci satır ilk sütun: değer 5, merkez (41 - 1.5*0.001, 29 + 0.5*0.001)
    i = int(np.where(deger == 5.0)[0][0])
    assert lat[i] == pytest.approx(41.0 - 0.0015) and lng[i] == pytest.approx(29.0005)
    # yaricap_toplami ile entegrasyon: çok büyük r toplamı korur
    t = yaricap_toplami(np.array([41.0]), np.array([29.0]), lat, lng, deger, 1e7)
    assert t[0] == pytest.approx(deger.sum())
