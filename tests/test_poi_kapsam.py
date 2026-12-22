"""tools/poi_kapsam.py: 1.000 kişi başına oranlar, dilimler, market özeti (Faz 6.3). Uydurma veri."""
import sys
import pathlib

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from poi_kapsam import ilce_ozeti, market_ozeti, oran_ozeti


def _df():
    return pd.DataFrame({"nufus": [100.0, 200.0, 0.0, 10.0], "poi_toplam": [10, 10, 5, 0],
                         "market_toplam": [1, 0, 2, 1]})


def test_oran_ozeti_toplu_ve_dilim():
    o = oran_ozeti(_df(), "poi_toplam")
    assert o["nufuslu_hucre"] == 3
    assert o["nufus_toplam"] == 310 and o["nufuslu_hucre_sayi_toplami"] == 20 and o["nufussuz_sayi"] == 5
    assert o["tum_hucre_sayi_toplami"] == 25 == o["nufuslu_hucre_sayi_toplami"] + o["nufussuz_sayi"]
    assert o["kayitsiz_nufuslu_hucre_payi"] == pytest.approx(1 / 3)  # nufus>0 olan 3 hücreden birinde POI yok
    assert o["toplu_oran"] == pytest.approx(20 / 310 * 1000)
    # hücre oranları: 100, 50, 0 -> ortanca 50
    assert o["ortanca"] == pytest.approx(50.0) and o["p50"] == o["ortanca"]
    assert o["p10"] == pytest.approx(0 + 0.2 * 50)  # 0 ile 50 arası, doğrusal


def test_oran_ozeti_esik_ve_bos():
    o = oran_ozeti(_df(), "poi_toplam", min_nufus=50)
    assert o["nufuslu_hucre"] == 2 and o["toplu_oran"] == pytest.approx(20 / 300 * 1000)
    bos = oran_ozeti(_df(), "poi_toplam", min_nufus=1e9)
    assert bos["nufuslu_hucre"] == 0 and bos["toplu_oran"] is None and bos["ortanca"] is None


def test_market_ozeti_bilinmiyor_ve_bim(tmp_path):
    yol = tmp_path / "m.parquet"
    gpd.GeoDataFrame({"zincir": ["BİM", "bilinmiyor", "ŞOK", "bilinmiyor", "BİM"]},
                     geometry=[Point(0, i) for i in range(5)], crs="EPSG:4326").to_parquet(yol)
    o = market_ozeti(yol)
    assert o == {"market_kayit": 5, "zincir_bilinmiyor": 2, "zincir_bilinmiyor_oran": 0.4, "bim_kayit": 2}


def test_ilce_ozeti():
    t = pd.DataFrame({"sutun": ["poi_toplam"] * 3, "min_nufus": [0] * 3, "toplu_oran": [1.0, 3.0, None]})
    o = ilce_ozeti(t, "poi_toplam", 0)
    assert o == {"ilce_sayisi": 2, "min": 1.0, "ortanca": 2.0, "maks": 3.0}
    assert ilce_ozeti(t, "market_toplam", 0)["ilce_sayisi"] == 0


def test_sehir_ozeti_il_ici_market(monkeypatch):
    import poi_kapsam
    h = pd.DataFrame({"h3": ["a", "b", "c"], "lat": [0.0, 0.0, 0.0], "lng": [0.0, 0.0, 0.0],
                      "nufus": [10.0, 20.0, 30.0], "poi_toplam": [1, 2, 3], "market_toplam": [2, 1, 4],
                      "market_zincir_bilinmiyor": [1, 0, 2], "market_zincir_bim": [0, 1, 1]})

    class _Es:
        pass
    es = pd.DataFrame({"adm2_pcode": ["x", "x", None], "adm2_name": ["X", "X", None], "ilcesiz": [False, False, True]})
    monkeypatch.setattr(poi_kapsam.il, "hucre_ilce_esle", lambda lat, lng, ilceler: es)
    o = poi_kapsam.sehir_ozeti(h, None)
    assert o["il_ici_market"] == {"market_kayit": 3, "zincir_bilinmiyor": 1, "zincir_bilinmiyor_oran": 1 / 3,
                                  "bim_kayit": 1}
    assert o["hucre_ilceli"] == 2 and o["hucre_ilcesiz"] == 1 and o["ilcesiz_poi"] == 3
    assert set(o["ilce"]["adm2_pcode"]) == {"x"}
    assert o["genel"]["poi_toplam"]["0"]["toplu_oran"] == pytest.approx(3 / 30 * 1000)


def test_kayitsiz_nufuslu_hucre_payi_ve_tum_hucre_toplami():
    df = pd.DataFrame({"nufus": [100.0, 200.0, 0.0, 10.0, 60.0], "poi_toplam": [0, 4, 7, 0, 0],
                       "market_toplam": [0, 0, 0, 0, 0]})
    o = oran_ozeti(df, "poi_toplam")
    assert o["kayitsiz_nufuslu_hucre_payi"] == pytest.approx(3 / 4)
    assert o["tum_hucre_sayi_toplami"] == 11 and o["nufussuz_sayi"] == 7
    o50 = oran_ozeti(df, "poi_toplam", min_nufus=50)
    assert o50["nufuslu_hucre"] == 3 and o50["kayitsiz_nufuslu_hucre_payi"] == pytest.approx(2 / 3)
    assert o50["tum_hucre_sayi_toplami"] == 11
    assert oran_ozeti(df, "poi_toplam", min_nufus=1e9)["kayitsiz_nufuslu_hucre_payi"] is None
