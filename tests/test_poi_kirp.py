"""tools/poi_kirp.py: poligonla kırpma, kontrol değeri, ad çakışması (Faz 6.3). Uydurma veri."""
import sys
import pathlib

import geopandas as gpd
import pytest
from shapely.geometry import Point, box

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import poi_kirp
from poi_kirp import KirpmaHatasi, cikti_denetle, icinde_maske, kirp, poligon_oku

POLIGON = box(0, 0, 1, 1)


def _yaz(yol, noktalar):
    gpd.GeoDataFrame({"id": list(range(len(noktalar)))}, geometry=[Point(*p) for p in noktalar],
                     crs="EPSG:4326").to_parquet(yol)


def test_maske_sinir_dahil_ve_dis():
    g = gpd.GeoDataFrame(geometry=[Point(0.5, 0.5), Point(1, 1), Point(0, 0.5), Point(2, 2)], crs="EPSG:4326")
    assert icinde_maske(g, POLIGON).tolist() == [True, True, True, False]


def test_kirp_yazar_ve_girdi_degismez(tmp_path):
    g, c = tmp_path / "a.parquet", tmp_path / "k" / "a.parquet"
    _yaz(g, [(0.5, 0.5), (3, 3), (0.2, 0.9)])
    once = g.read_bytes()
    o = kirp(g, c, POLIGON, beklenen=2)
    assert (o["girdi_satir"], o["cikti_satir"], o["dis_satir"]) == (3, 2, 1)
    assert len(gpd.read_parquet(c)) == 2
    assert g.read_bytes() == once


def test_kontrol_degeri_tutmazsa_yazilmaz(tmp_path):
    g, c = tmp_path / "a.parquet", tmp_path / "k.parquet"
    _yaz(g, [(0.5, 0.5), (3, 3)])
    with pytest.raises(KirpmaHatasi, match="kontrol değeri"):
        kirp(g, c, POLIGON, beklenen=2)
    assert not c.exists()


def test_ad_cakismasi_ayni_yol_ve_var_olan(tmp_path):
    g = tmp_path / "a.parquet"
    _yaz(g, [(0.5, 0.5)])
    once = g.read_bytes()
    with pytest.raises(KirpmaHatasi, match="ad çakışması"):
        kirp(g, g, POLIGON)
    assert g.read_bytes() == once
    var = tmp_path / "b.parquet"
    var.write_bytes(b"x")
    with pytest.raises(KirpmaHatasi, match="zaten var"):
        cikti_denetle(g, var)
    assert var.read_bytes() == b"x"


def test_poligon_oku_birlesim_ve_hatalar(tmp_path):
    p = tmp_path / "alan.gpkg"
    gpd.GeoDataFrame({"n": [1, 2]}, geometry=[box(0, 0, 1, 1), box(1, 0, 2, 1)], crs="EPSG:4326").to_file(p, driver="GPKG")
    u = poligon_oku(p)
    assert u.area == pytest.approx(2.0)
    q = tmp_path / "metre.gpkg"
    gpd.GeoDataFrame({"n": [1]}, geometry=[box(0, 0, 1, 1)], crs="EPSG:3857").to_file(q, driver="GPKG")
    with pytest.raises(KirpmaHatasi, match="4326"):
        poligon_oku(q)


def _kok(tmp_path, alan_turu):
    import json
    import sehir as sh
    kok = tmp_path
    (kok / "data/ham/overture").mkdir(parents=True)
    (kok / "data/islenmis").mkdir(parents=True)
    cfg = {"sk": {"ad": "S", "adm1_pcode": "TUR1", "alan_turu": alan_turu, "bbox": [0, 0, 1, 1]}}
    (kok / "c.json").write_text(json.dumps(cfg), encoding="utf-8")
    pp = sh.places_ham_parquet("sk", "2026-11-18.0", kok)
    mp = sh.marketler_ham_parquet("sk", "2026-11-18.0", kok)
    _yaz(pp, [(0.5, 0.5), (5, 5)])
    _yaz(mp, [(0.5, 0.5)])
    gpd.GeoDataFrame({"n": [1]}, geometry=[POLIGON], crs="EPSG:4326").to_file(sh.alan_gpkg("sk", kok), driver="GPKG")
    return kok, pp, mp


def _arg(kok, *ek):
    return ["--sehir", "sk", "--kok", str(kok), "--yapilandirma", str(kok / "c.json"), *ek]


def test_cli_ilce_birlesimi_standart_kirpik_yola_yazar_ham_degismez(tmp_path):
    import sehir as sh
    kok, pp, mp = _kok(tmp_path, "ilce_birlesimi")
    once = pp.read_bytes()
    o = poi_kirp.cli(_arg(kok, "--beklenen-places", "1", "--beklenen-market", "1"))
    assert o["places"]["cikti_satir"] == 1 and o["market"]["cikti_satir"] == 1
    kp = sh.places_parquet("sk", "2026-11-18.0", kok, yol=kok / "c.json")
    assert kp == kok / "data/islenmis/overture/places_sk_2026-11-18.parquet" and kp.exists()
    assert len(gpd.read_parquet(kp)) == 1
    assert pp.read_bytes() == once and kp != pp
    # ikinci çalıştırma: çıktı var, üzerine yazılmaz
    with pytest.raises(SystemExit):
        poi_kirp.cli(_arg(kok))


def test_cli_dikdortgen_standart_yol_ham_ile_cakisir_ve_durur(tmp_path):
    kok, pp, mp = _kok(tmp_path, "dikdortgen")
    once = pp.read_bytes()
    with pytest.raises(SystemExit) as e:
        poi_kirp.cli(_arg(kok))
    assert e.value.code == 2
    assert pp.read_bytes() == once


def test_cli_yanlis_kontrol_degeri_dosya_yazmaz(tmp_path):
    kok, pp, mp = _kok(tmp_path, "ilce_birlesimi")
    with pytest.raises(SystemExit):
        poi_kirp.cli(_arg(kok, "--beklenen-places", "9"))
    assert not (kok / "data/islenmis/overture").exists()
