"""Şehir parametresi: veri hattı araçlarının --sehir sözleşmesi (ağ yok; sahte küçük veri)."""
import json
import pathlib
import sys

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import h3_indirge
import huff_calistir
import izokron_piksel_calistir
import nufus_cek
import ozellik_calistir
import poi_cek
import poi_market_haric_calistir
import sehir as sh
import viirs_cek

SURUM = "2026-11-18"
YIL = 2025
BBOX = [29.000, 41.000, 29.020, 41.020]


@pytest.fixture
def yapi(tmp_path):
    y = {"deneme": {"ad": "Deneme", "adm1_pcode": "TUR999", "alan_turu": "dikdortgen",
                    "bbox": BBOX, "bbox_kaynagi": "test"},
         "bos": {"ad": "Boş", "adm1_pcode": "TUR998", "alan_turu": "ilce_birlesimi",
                 "bbox": None, "bbox_kaynagi": "test"}}
    yol = tmp_path / "sehirler.json"
    yol.write_text(json.dumps(y, ensure_ascii=False), encoding="utf-8")
    return str(yol)


# ---------------------------------------------------------------- CLI sözleşmesi (kod 2)
def _kod(fn, argv):
    with pytest.raises(SystemExit) as e:
        fn(argv)
    return e.value.code


ARACLAR_BBOX = {
    "nufus_cek": (nufus_cek.cli, []),
    "poi_cek": (poi_cek.cli, []),
    "viirs_cek": (viirs_cek.cli, ["--yil", "2025", "--cikti", "x.png"]),
    "h3_indirge": (h3_indirge.cli, ["--nufus", "a", "--poi", "b", "--market", "c", "--cikti", "d"]),
}
ARACLAR_CALISTIRICI = {
    "izokron_piksel": (izokron_piksel_calistir.cli, ["--ozet", "o.json"]),
    "huff": (huff_calistir.cli, ["--ozet", "o.json"]),
    "ozellik": (ozellik_calistir.cli, ["--ozet", "o.json"]),
    "poi_market_haric": (poi_market_haric_calistir.cli, []),
}


@pytest.mark.parametrize("ad", list(ARACLAR_BBOX) + list(ARACLAR_CALISTIRICI))
def test_sehir_zorunlu(ad):
    fn, ek = {**ARACLAR_BBOX, **ARACLAR_CALISTIRICI}[ad]
    assert _kod(fn, ek) == 2


@pytest.mark.parametrize("ad", list(ARACLAR_BBOX) + list(ARACLAR_CALISTIRICI))
def test_bilinmeyen_sehir_kod_2(ad, yapi):
    fn, ek = {**ARACLAR_BBOX, **ARACLAR_CALISTIRICI}[ad]
    assert _kod(fn, ["--sehir", "yok", "--yapilandirma", yapi] + ek) == 2


@pytest.mark.parametrize("ad", list(ARACLAR_BBOX))
def test_bbox_null_kod_2_ag_cagrisi_yok(ad, yapi, capsys):
    fn, ek = ARACLAR_BBOX[ad]
    assert _kod(fn, ["--sehir", "bos", "--yapilandirma", yapi] + ek) == 2
    assert "bbox" in capsys.readouterr().err


# ---------------------------------------------------------------- ad/yol üretimi (ağ yok)
def test_nufus_hedef_yolu():
    assert nufus_cek.hedef_yolu("istanbul", 2025, "data/ham/worldpop") == \
        pathlib.Path("data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif")
    assert nufus_cek.hedef_yolu("sakarya", 2024, "x").name == "tur_pop_2024_100m_sakarya_bbox.tif"


def test_poi_cikti_yollari():
    ham, mkt = poi_cek.cikti_yollari("istanbul", "2026-11-18.0", "data/ham/overture")
    assert ham == pathlib.Path("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet")
    assert mkt == pathlib.Path("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
    assert poi_cek.cikti_yollari("sakarya", "2027-01-01.0", "d")[0].name == "places_sakarya_bbox_2027-01-01.parquet"


def test_viirs_varsayilan_tif_yolu():
    assert viirs_cek.tif_yolu("istanbul", 2025).name == "viirs_2025_istanbul_bbox.tif"


def test_h3_indirge_sabit_bbox_yok():
    kaynak = (KOK / "tools/h3_indirge.py").read_text(encoding="utf-8")
    assert "28.5, 40.8" not in kaynak.split("if __name__")[1]


# ---------------------------------------------------------------- h3_indirge uçtan uca
def test_h3_indirge_cli_yapilandirmadan_bbox(tmp_path, yapi):
    b = BBOX
    tr = from_origin(b[0], b[3], 0.001, 0.001)
    nuf = tmp_path / "n.tif"
    with rasterio.open(nuf, "w", driver="GTiff", height=20, width=20, count=1, dtype="float32",
                       crs="EPSG:4326", transform=tr, nodata=-9999.0) as d:
        d.write(np.ones((20, 20), dtype="float32"), 1)
    gdf = gpd.GeoDataFrame({"zincir": ["x"], "format": ["y"]}, geometry=[Point(29.005, 41.005)], crs="EPSG:4326")
    poi = tmp_path / "p.parquet"
    gpd.GeoDataFrame(geometry=[Point(29.005, 41.005), Point(29.006, 41.006)], crs="EPSG:4326").to_parquet(poi)
    mar = tmp_path / "m.parquet"
    gdf.to_parquet(mar)
    cikti = tmp_path / "h3_deneme_gecici.parquet"
    h3_indirge.cli(["--sehir", "deneme", "--yapilandirma", yapi, "--nufus", str(nuf), "--poi", str(poi),
                    "--market", str(mar), "--cikti", str(cikti)])
    df = pd.read_parquet(cikti)
    assert len(df) > 20 and df["nufus"].sum() == pytest.approx(400.0)
    assert int(df["poi_toplam"].sum()) == 2


def test_h3_indirge_varsayilan_cikti_mevcut_dosyayi_ezmez(tmp_path, yapi, capsys):
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    mevcut = kok / "data/islenmis/h3_deneme.parquet"
    mevcut.write_bytes(b"dokunma")
    # girdiler açıkça verildi, --cikti verilmedi: varsayılan yol mevcut -> kod 2, dosya aynı kalır
    kod = _kod(h3_indirge.cli, ["--sehir", "deneme", "--yapilandirma", yapi, "--kok", str(kok),
                                "--nufus", "a", "--poi", "b", "--market", "c"])
    assert kod == 2 and mevcut.read_bytes() == b"dokunma"
    assert "ustune-yaz" in capsys.readouterr().err


# ---------------------------------------------------------------- sahte veriyle hat
def _hazirla(kok, sehir="deneme"):
    """h3 tablosu + nüfus tif + places + market parquet; döner h3 tablosu."""
    merkez = h3.latlng_to_cell(41.01, 29.01, 9)
    hucre = sorted(h3.grid_disk(merkez, 3))      # 37 hücre
    rng = np.random.default_rng(1)
    lat = [h3.cell_to_latlng(c)[0] for c in hucre]
    lng = [h3.cell_to_latlng(c)[1] for c in hucre]
    nufus = rng.integers(0, 500, len(hucre)).astype(float)
    nufus[:3] = 0.0
    h = pd.DataFrame({"h3": hucre, "lat": lat, "lng": lng, "nufus": nufus,
                      "isik": rng.random(len(hucre)).astype("float32")})
    (kok / "data/islenmis").mkdir(parents=True, exist_ok=True)
    h.to_parquet(kok / f"data/islenmis/h3_{sehir}.parquet", index=False)

    wp = kok / "data/ham/worldpop"
    wp.mkdir(parents=True, exist_ok=True)
    tr = from_origin(29.0, 41.02, 0.001, 0.001)
    with rasterio.open(wp / f"tur_pop_{YIL}_100m_{sehir}_bbox.tif", "w", driver="GTiff", height=20, width=20,
                       count=1, dtype="float32", crs="EPSG:4326", transform=tr, nodata=-99999.0) as d:
        d.write(rng.random((20, 20)).astype("float32") * 10, 1)

    ov = kok / "data/ham/overture"
    ov.mkdir(parents=True, exist_ok=True)
    n = 12
    mlat = 41.0 + rng.random(n) * 0.02
    mlon = 29.0 + rng.random(n) * 0.02
    fm = ["indirim", "süpermarket", "mahalle market"] * 4
    mk = gpd.GeoDataFrame({"id": [f"m{i}" for i in range(n)], "format": fm, "nokta_turu": ["magaza"] * n,
                           "lat": mlat, "lon": mlon}, geometry=[Point(x, y) for x, y in zip(mlon, mlat)],
                          crs="EPSG:4326")
    mk.to_parquet(ov / f"marketler_{sehir}_bbox_{SURUM}.parquet")
    p = 40
    plat = 41.0 + rng.random(p) * 0.02
    plon = 29.0 + rng.random(p) * 0.02
    ids = [f"m{i}" for i in range(n)] + [f"p{i}" for i in range(p - n)]
    tax = [{"primary": "grocery_store"}] * n + [{"primary": "cafe"}] * (p - n - 3) + [{"primary": "butcher_shop"}] * 3
    pl = gpd.GeoDataFrame({"id": ids, "taxonomy": tax}, geometry=[Point(x, y) for x, y in zip(plon, plat)],
                          crs="EPSG:4326")
    pl.to_parquet(ov / f"places_{sehir}_bbox_{SURUM}.parquet")
    return h


def test_hat_uctan_uca_sehirli_adlar(tmp_path, yapi):
    kok = tmp_path / "kok"
    h = _hazirla(kok)
    # şehirsiz eski adlar kökte yok; hat bunları ne okur ne yazar
    ortak = dict(sehir="deneme", kok=kok, yapilandirma=yapi)
    ov = dict(ortak, overture_surum=SURUM)

    huff_calistir.main(str(tmp_path / "huff.json"), **ov)
    f = kok / "features"
    assert (f / "huff_deneme.parquet").exists() and (f / "izokron_nufus_deneme.parquet").exists()
    hf = pd.read_parquet(f / "huff_deneme.parquet")
    assert len(hf) == len(h) and list(hf["h3"]) == list(h["h3"])
    pay = [c for c in hf.columns if c.startswith("pay_")]
    assert len(pay) == 9 and (hf[pay] >= 0).all().all() and (hf[pay] <= 1 + 1e-12).all().all()

    izokron_piksel_calistir.main(str(tmp_path / "iz.json"), worldpop_yil=YIL, **ortak)
    iz = pd.read_parquet(f / "izokron_nufus_deneme.parquet")
    assert list(iz.columns) == ["h3", "lat", "lng", "nufus_5dk", "nufus_10dk", "nufus_5dk_hucre", "nufus_10dk_hucre"]
    assert (iz["nufus_10dk"] >= iz["nufus_5dk"] - 1e-9).all()

    ozellik_calistir.main(str(tmp_path / "oz.json"), **ov)
    oz = pd.read_parquet(f / "h3_ozellikler_deneme.parquet")
    assert len(oz) == len(h) and oz["h3"].is_unique and int(oz["aday"].sum()) == int((h["nufus"] > 0).sum())

    poi_market_haric_calistir.main(**ov)
    pm = pd.read_parquet(f / "poi_market_haric_deneme.parquet")
    assert len(pm) == len(h)
    assert (pm["poi_10dk_market_haric"] <= pm["poi_10dk"]).all()
    assert (pm["poi_10dk_gida_haric"] <= pm["poi_10dk_market_haric"]).all()

    # yalnızca şehirli adlar yazıldı
    assert sorted(p.name for p in f.iterdir()) == sorted([
        "huff_deneme.parquet", "izokron_nufus_deneme.parquet", "h3_ozellikler_deneme.parquet",
        "poi_market_haric_deneme.parquet"])


def test_huff_eksik_girdi_sehirli_adi_soyler(tmp_path, yapi):
    kok = tmp_path / "kok"
    kok.mkdir()
    with pytest.raises(FileNotFoundError, match="h3_deneme"):
        huff_calistir.main(str(tmp_path / "o.json"), sehir="deneme", overture_surum=SURUM,
                           kok=kok, yapilandirma=yapi)


def test_surum_ve_yil_arguman_olarak(tmp_path, yapi):
    """Başka sürüm/yıl verilirse dosya adı ona göre aranır (sabit 2026-11-18 / 2025 yok)."""
    kok = tmp_path / "kok"
    _hazirla(kok)
    with pytest.raises(FileNotFoundError, match="2030-01-01"):
        ozellik_calistir.main(str(tmp_path / "o.json"), sehir="deneme", overture_surum="2030-01-01",
                              kok=kok, yapilandirma=yapi)
    with pytest.raises(FileNotFoundError, match="2031"):
        izokron_piksel_calistir.main(str(tmp_path / "o.json"), sehir="deneme", worldpop_yil=2031,
                                     kok=kok, yapilandirma=yapi)


def test_varsayilanlar_sehir_modulunde():
    assert sh.VARSAYILAN_OVERTURE_SURUM == "2026-11-18.0"
    assert sh.VARSAYILAN_WORLDPOP_YIL == 2025
