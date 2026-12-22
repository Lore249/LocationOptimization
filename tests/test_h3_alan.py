"""h3_indirge poligon evren süzgeci (ilce_birlesimi) ve dikdortgen davranışının değişmediği (Faz 6.3). Uydurma veri."""
import sys
import pathlib

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point, box

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from h3_indirge import evren, poligon_icinde, tablo_olustur

BBOX = (29.000, 41.000, 29.010, 41.010)  # batı güney doğu kuzey
YARI = box(29.000, 41.000, 29.005, 41.010)  # batı yarısı


def _nufus(yol):
    veri = np.ones((10, 10), dtype="float32")
    tr = from_origin(BBOX[0], BBOX[3], 0.001, 0.001)
    with rasterio.open(yol, "w", driver="GTiff", height=10, width=10, count=1, dtype="float32",
                       crs="EPSG:4326", transform=tr, nodata=-9999.0) as d:
        d.write(veri, 1)


def _pq(yol, noktalar, **sutunlar):
    gpd.GeoDataFrame(sutunlar, geometry=[Point(x, y) for x, y in noktalar], crs="EPSG:4326").to_parquet(yol)


@pytest.fixture
def girdi(tmp_path):
    nuf = tmp_path / "n.tif"
    _nufus(nuf)
    poi = tmp_path / "p.parquet"
    _pq(poi, [(29.001, 41.001), (29.009, 41.009)], ad=["a", "b"])
    mar = tmp_path / "m.parquet"
    _pq(mar, [(29.001, 41.001), (29.009, 41.009)], zincir=["ŞOK", "bilinmiyor"], format=["mahalle market"] * 2)
    return nuf, poi, mar


def test_poligon_icinde_merkez_ve_sinir():
    ic = h3.latlng_to_cell(41.005, 29.002, 9)
    dis = h3.latlng_to_cell(41.005, 29.009, 9)
    assert poligon_icinde([ic, dis], YARI).tolist() == [True, False]
    assert poligon_icinde([], YARI).shape == (0,)


def test_evren_poligonsuz_davranis_ayni():
    a = evren(BBOX, 9)
    assert a == sorted(set(a))
    ek = h3.latlng_to_cell(41.3, 29.2, 9)  # bbox dışı veri hücresi
    assert ek in evren(BBOX, 9, [ek])
    assert evren(BBOX, 9, [ek]) == evren(BBOX, 9, [ek], poligon=None)


def test_evren_poligonla_suzulur():
    tum = evren(BBOX, 9)
    suz = evren(BBOX, 9, poligon=YARI)
    assert 0 < len(suz) < len(tum)
    assert set(suz) <= set(tum)
    assert poligon_icinde(suz, YARI).all()
    # bbox dışı veri hücresi poligon dışındaysa evrene giremez
    ek = h3.latlng_to_cell(41.3, 29.2, 9)
    assert ek not in evren(BBOX, 9, [ek], poligon=YARI)


def test_tablo_poligonsuz_ozet_anahtarlari_degismez(girdi):
    nuf, poi, mar = girdi
    _, ozet = tablo_olustur(BBOX, nuf, poi, mar)
    assert "alan_suzgeci" not in ozet and "nufus_poligon_disi" not in ozet


def test_tablo_poligonlu_toplamlar_ve_poligon_disi(girdi):
    nuf, poi, mar = girdi
    tam, _ = tablo_olustur(BBOX, nuf, poi, mar)
    df, ozet = tablo_olustur(BBOX, nuf, poi, mar, poligon=YARI)
    assert len(df) < len(tam)
    assert poligon_icinde(df["h3"], YARI).all()
    assert df["h3"].is_unique
    # tablo + poligon dışı = kaynak
    assert df["nufus"].sum() + ozet["nufus_poligon_disi"] == pytest.approx(ozet["kaynak_nufus_toplam"])
    assert df["poi_toplam"].sum() + ozet["poi_poligon_disi"] == ozet["kaynak_poi_toplam"] == 2
    assert df["market_toplam"].sum() + ozet["market_poligon_disi"] == ozet["kaynak_market_toplam"] == 2
    assert ozet["poi_poligon_disi"] == 1 and ozet["market_poligon_disi"] == 1
    assert ozet["alan_suzgeci"] == "hucre_merkezi_poligon_icinde"
    assert (df["nufus"] >= 0).all()


def test_poligonlu_tablo_poligonsuzun_alt_kumesi_ayni_degerler(girdi):
    nuf, poi, mar = girdi
    tam, _ = tablo_olustur(BBOX, nuf, poi, mar)
    df, _ = tablo_olustur(BBOX, nuf, poi, mar, poligon=YARI)
    ortak = tam.set_index("h3").loc[df["h3"]].reset_index()
    pd.testing.assert_frame_equal(ortak[df.columns], df.reset_index(drop=True))
