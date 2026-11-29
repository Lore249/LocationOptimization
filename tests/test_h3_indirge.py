import sys
import pathlib

import geopandas as gpd
import h3
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from h3_indirge import slug, tablo_olustur

BBOX = (29.000, 41.000, 29.010, 41.010)  # batı güney doğu kuzey


def _raster(yol, deger_fn, nodata=-9999.0, boyut=10, piksel=0.001):
    veri = np.fromfunction(deger_fn, (boyut, boyut)).astype("float32")
    tr = from_origin(BBOX[0], BBOX[3], piksel, piksel)
    with rasterio.open(yol, "w", driver="GTiff", height=boyut, width=boyut, count=1,
                       dtype="float32", crs="EPSG:4326", transform=tr, nodata=nodata) as d:
        d.write(veri, 1)
    return veri


def _pq(yol, satirlar, kolonlar):
    gdf = gpd.GeoDataFrame(
        {k: [s[i + 2] for s in satirlar] for i, k in enumerate(kolonlar)},
        geometry=[Point(s[0], s[1]) for s in satirlar], crs="EPSG:4326")
    gdf.to_parquet(yol)


@pytest.fixture
def girdiler(tmp_path):
    nuf = tmp_path / "nufus.tif"
    veri = _raster(nuf, lambda i, j: i * 10 + j + 1)
    # bir pikseli nodata yap
    with rasterio.open(nuf, "r+") as d:
        a = d.read(1)
        a[0, 0] = -9999.0
        d.write(a, 1)
    beklenen = float(veri.sum() - veri[0, 0])

    poi = tmp_path / "poi.parquet"
    _pq(poi, [(29.001, 41.001), (29.001, 41.0011), (29.005, 41.005),
              (29.009, 41.009), (29.2, 41.3)],  # sonuncu bbox dışı
        [])
    mar = tmp_path / "market.parquet"
    _pq(mar, [(29.001, 41.001, "ŞOK", "mahalle market"),
              (29.001, 41.0011, "BİM", "mahalle market"),
              (29.005, 41.005, "bilinmiyor", "bilinmiyor"),
              (29.009, 41.009, "A101", "süpermarket"),
              (29.0091, 41.0091, "ŞOK", "mahalle market")],
        ["zincir", "format"])
    isk = tmp_path / "isik.tif"
    _raster(isk, lambda i, j: (i + j) * 1.0)
    return dict(nuf=nuf, poi=poi, mar=mar, isk=isk, nufus_toplam=beklenen)


def test_slug_turkce():
    assert slug("ŞOK") == "sok"
    assert slug("mahalle market") == "mahalle_market"
    assert slug("BİM") == "bim"
    assert slug("A101") == "a101"
    assert slug("Migros Jet!") == "migros_jet"
    assert slug("Çağrı Ğüç Öı") == "cagri_guc_oi"
    assert slug("") == "bilinmiyor"
    assert slug(None) == "bilinmiyor"


def test_nufus_toplami_korunur(girdiler):
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    assert df["nufus"].sum() == pytest.approx(girdiler["nufus_toplam"], rel=1e-6)
    assert ozet["kaynak_nufus_toplam"] == pytest.approx(girdiler["nufus_toplam"])
    assert abs(ozet["nufus_goreli_fark_yuzde"]) < 1e-6
    assert (df["nufus"] >= 0).all()


def test_poi_ve_market_sayilari(girdiler):
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    assert df["poi_toplam"].sum() == 5   # bbox dışı nokta da kaybolmaz
    assert df["market_toplam"].sum() == 5
    assert ozet["kaynak_poi_toplam"] == ozet["tablo_poi_toplam"] == 5
    assert ozet["kaynak_market_toplam"] == ozet["tablo_market_toplam"] == 5


def test_zincir_format_satir_toplami(girdiler):
    df, _ = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    z = [c for c in df.columns if c.startswith("market_zincir_")]
    f = [c for c in df.columns if c.startswith("market_format_")]
    assert {"market_zincir_sok", "market_zincir_bim", "market_zincir_a101",
            "market_zincir_bilinmiyor"} <= set(z)
    assert {"market_format_mahalle_market", "market_format_bilinmiyor",
            "market_format_supermarket"} <= set(f)
    assert (df[z].sum(axis=1) == df["market_toplam"]).all()
    assert (df[f].sum(axis=1) == df["market_toplam"]).all()
    assert df["market_zincir_sok"].sum() == 2


def test_isik_yoksa_sutun_yok(girdiler):
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    assert "isik" not in df.columns and "isik_ort" not in df.columns
    assert "isik_nan_hucre" not in ozet


def _buyuk_isik(yol, piksel=0.005, nodata=-1.0):
    """Pikseli H3 res-9 hücresinden büyük (0.005 derece) 4x4 ışık rasterı; BBOX'ı örter."""
    tr = from_origin(BBOX[0] - 0.005, BBOX[3] + 0.005, piksel, piksel)
    veri = np.arange(1, 17, dtype="float32").reshape(4, 4)
    veri[1, 1] = nodata  # bir piksel nodata
    with rasterio.open(yol, "w", driver="GTiff", height=4, width=4, count=1, dtype="float32",
                       crs="EPSG:4326", transform=tr, nodata=nodata) as d:
        d.write(veri, 1)
    return veri, tr


def _elle(veri, tr, lat, lng):
    kol = int(np.floor((lng - tr.c) / tr.a))
    sat = int(np.floor((lat - tr.f) / tr.e))
    if not (0 <= sat < veri.shape[0] and 0 <= kol < veri.shape[1]):
        return np.nan
    v = float(veri[sat, kol])
    return np.nan if v == -1.0 else v


def test_isik_hucre_merkezi_ornekleme(girdiler, tmp_path):
    yol = tmp_path / "buyuk.tif"
    veri, tr = _buyuk_isik(yol)
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"], isik_tif=yol)
    assert "isik" in df.columns and "isik_ort" not in df.columns
    for h, v in zip(df["h3"], df["isik"]):
        lat, lng = h3.cell_to_latlng(h)
        beklenen = _elle(veri, tr, lat, lng)
        if np.isnan(beklenen):
            assert np.isnan(v)
        else:
            assert v == pytest.approx(beklenen)
    # bbox hücrelerinin (merkez bbox içinde) hepsi değer almalı, nodata pikseli hariç
    poly = h3.LatLngPoly([(BBOX[1], BBOX[0]), (BBOX[1], BBOX[2]), (BBOX[3], BBOX[2]), (BBOX[3], BBOX[0])])
    bbox_h = set(h3.geo_to_cells(poly, 9))
    alt = df[df["h3"].isin(bbox_h)]
    nodata_hucre = [h for h in alt["h3"] if np.isnan(_elle(veri, tr, *h3.cell_to_latlng(h)))]
    assert alt["isik"].isna().sum() == len(nodata_hucre)
    assert alt["isik"].notna().sum() > 0.5 * len(alt)
    # nodata pikseline düşen merkez NaN: bu rasterde nodata pikseli bbox içinde
    assert len(nodata_hucre) > 0
    # raster dışındaki POI hücresi NaN
    uzak = h3.latlng_to_cell(41.3, 29.2, 9)
    assert np.isnan(df.set_index("h3").loc[uzak, "isik"])


def test_isik_json_ozeti(girdiler, tmp_path):
    yol = tmp_path / "buyuk.tif"
    _buyuk_isik(yol)
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"], isik_tif=yol)
    nan = int(df["isik"].isna().sum())
    assert ozet["isik_nan_hucre"] == nan
    assert ozet["isik_nan_oran"] == pytest.approx(nan / len(df))
    assert ozet["isik_min"] == pytest.approx(df["isik"].min())
    assert ozet["isik_ort"] == pytest.approx(df["isik"].mean())
    assert ozet["isik_maks"] == pytest.approx(df["isik"].max())


def test_hucreler_res9_ve_benzersiz(girdiler):
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    assert all(h3.get_resolution(h) == 9 for h in df["h3"])
    assert df["h3"].is_unique
    assert ozet["hucre_sayisi"] == len(df)
    # bbox dışındaki POI hücresi evrene eklenmiş olmalı
    assert h3.latlng_to_cell(41.3, 29.2, 9) in set(df["h3"])


def test_bos_hucre_sifir(girdiler):
    df, _ = tablo_olustur(BBOX, girdiler["nuf"], girdiler["poi"], girdiler["mar"])
    assert not df.drop(columns=["h3"]).isna().any().any()
    assert (df["poi_toplam"] >= 0).all()
    assert (df["nufus"] == 0).any()  # bbox dışı POI hücresinde nüfus 0


def test_poi_ve_market_farkli_geometri_sutunu(girdiler, tmp_path):
    poi2 = tmp_path / "poi2.parquet"
    gdf = gpd.read_parquet(girdiler["poi"]).rename_geometry("geom_a")
    gdf.to_parquet(poi2)
    mar2 = tmp_path / "market2.parquet"
    gdf = gpd.read_parquet(girdiler["mar"]).rename_geometry("geom_b")
    gdf.to_parquet(mar2)
    df, ozet = tablo_olustur(BBOX, girdiler["nuf"], poi2, mar2,
                             poi_geom="geom_a", market_geom="geom_b")
    assert ozet["tablo_poi_toplam"] == 5
    assert ozet["tablo_market_toplam"] == 5
