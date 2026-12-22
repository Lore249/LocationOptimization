"""İlçe eşleme, kapsama oranı, bbox üretimi: küçük sahte poligonlarla (ağ ve gerçek sınır dosyası yok)."""
import json
import pathlib
import sys

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Point, box

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import ilce
import ilce_calistir
import sehir as sh


def _ilceler():
    # A: [0,1]x[0,1]; B: [1,2]x[0,1] (A ile ortak kenar x=1); C: [5,6]x[5,6]; hepsi il TUR001
    return gpd.GeoDataFrame({
        "adm2_pcode": ["TUR001002", "TUR001001", "TUR001003"],
        "adm2_name": ["B", "A", "C"],
        "adm1_pcode": ["TUR001"] * 3,
    }, geometry=[box(1, 0, 2, 1), box(0, 0, 1, 1), box(5, 5, 6, 6)], crs="EPSG:4326")


def test_esleme_icerideki_nokta():
    s = ilce.hucre_ilce_esle([0.5], [0.5], _ilceler())   # lat, lng
    assert s["adm2_pcode"].tolist() == ["TUR001001"]
    assert s["adm2_name"].tolist() == ["A"]
    assert s["ilcesiz"].tolist() == [False]
    assert s["cok_eslesme"].tolist() == [False]


def test_esleme_lat_lng_sirasi():
    # lat=0.5, lng=5.5 -> ilçelerde x=lng, y=lat: C [5,6]x[5,6] için lat=5.5, lng=5.5
    s = ilce.hucre_ilce_esle([5.5, 0.5], [5.5, 5.5], _ilceler())
    assert s["adm2_pcode"].iloc[0] == "TUR001003" and pd.isna(s["adm2_pcode"].iloc[1])
    assert s["ilcesiz"].tolist() == [False, True]


def test_sinir_uzerindeki_nokta_dahil_ve_en_kucuk_kod():
    # (lat=0.5, lng=1.0) A ile B'nin ortak kenarında: iki ilçeye düşer, en küçük kod seçilir
    s = ilce.hucre_ilce_esle([0.5], [1.0], _ilceler())
    assert s["adm2_pcode"].tolist() == ["TUR001001"]
    assert s["cok_eslesme"].tolist() == [True]
    # dış sınırdaki nokta da dahil
    s2 = ilce.hucre_ilce_esle([0.0], [2.0], _ilceler())
    assert s2["adm2_pcode"].tolist() == ["TUR001002"]
    assert s2["cok_eslesme"].tolist() == [False]


def test_ilcesiz_nokta():
    s = ilce.hucre_ilce_esle([3.0], [3.0], _ilceler())
    assert s["ilcesiz"].tolist() == [True]
    assert pd.isna(s["adm2_pcode"].iloc[0]) and pd.isna(s["adm2_name"].iloc[0])


def test_esleme_sira_ve_uzunluk_korunur():
    lat = np.array([0.5, 3.0, 5.5, 0.5, 0.2])
    lng = np.array([1.5, 3.0, 5.5, 0.5, 1.0])
    s = ilce.hucre_ilce_esle(lat, lng, _ilceler())
    assert len(s) == len(lat)
    assert s["adm2_pcode"].tolist()[0] == "TUR001002"
    assert s["adm2_pcode"].tolist()[3] == "TUR001001"
    assert s["adm2_pcode"].tolist()[4] == "TUR001001"      # sınırda, en küçük kod
    assert s["ilcesiz"].sum() == 1


def test_esleme_ad_degil_kod_ile():
    il = _ilceler()
    il["adm2_name"] = "AYNI AD"          # adlar aynı olsa da kodlar ayırır
    s = ilce.hucre_ilce_esle([0.5, 0.5], [0.5, 1.5], il)
    assert s["adm2_pcode"].tolist() == ["TUR001001", "TUR001002"]


def test_kapsama_tam_kismi_yok():
    il = _ilceler()
    k = ilce.kapsama(il, [0.0, 0.0, 1.5, 1.0])   # A tam içinde, B yarı içinde, C dışında
    k = k.set_index("adm2_pcode")
    assert k.loc["TUR001001", "durum"] == "tam"
    assert k.loc["TUR001002", "durum"] == "kismi"
    assert k.loc["TUR001003", "durum"] == "yok"
    assert k.loc["TUR001001", "kapsama_orani"] == pytest.approx(1.0, abs=1e-9)
    assert k.loc["TUR001002", "kapsama_orani"] == pytest.approx(0.5, rel=1e-3)
    assert k.loc["TUR001003", "kapsama_orani"] == 0.0
    assert k.loc["TUR001003", "kesisim_alan_km2"] == 0.0
    assert (k["ilce_alan_km2"] > 0).all()
    assert (k["kapsama_orani"].between(0, 1)).all()


def test_kapsama_km2_birimi():
    # 1x1 derece kutu ekvator yakınında ~12.300 km2 (EPSG:6933 eşit alan)
    il = gpd.GeoDataFrame({"adm2_pcode": ["X"], "adm2_name": ["x"], "adm1_pcode": ["T"]},
                          geometry=[box(0, 0, 1, 1)], crs="EPSG:4326")
    k = ilce.kapsama(il, [-1, -1, 2, 2])
    assert 12000 < k["ilce_alan_km2"].iloc[0] < 12600
    assert k["durum"].iloc[0] == "tam"


def test_kapsama_sinirda_degen_kesisim_yok_sayilir():
    # dikdörtgen yalnızca bir kenarda temas ediyor: alan 0 -> yok
    il = _ilceler()
    k = ilce.kapsama(il, [-1.0, 0.0, 0.0, 1.0]).set_index("adm2_pcode")
    assert k.loc["TUR001001", "durum"] == "yok"       # yalnızca kenar teması: alan 0
    assert k.loc["TUR001001", "kesisim_alan_km2"] == 0.0
    assert k.loc["TUR001002", "durum"] == "yok"


def test_bbox_ve_birlesim():
    il = _ilceler()
    il = il[il["adm2_pcode"] != "TUR001003"]
    assert ilce.bbox_birlesim(il) == [0.0, 0.0, 2.0, 1.0]
    u = ilce.birlesim(il)
    assert u.crs.to_epsg() == 4326 and len(u) == 1
    assert u.geometry.iloc[0].area == pytest.approx(2.0)


def test_il_sec_sayi_denetimi():
    il = _ilceler()
    sec = ilce.il_sec(il, "TUR001", beklenen_sayi=3)
    assert len(sec) == 3
    with pytest.raises(ilce.IlceHatasi, match="16"):
        ilce.il_sec(il, "TUR001", beklenen_sayi=16)
    with pytest.raises(ilce.IlceHatasi):
        ilce.il_sec(il, "TUR999")


def test_bbox_yuvarlama_yok():
    il = gpd.GeoDataFrame({"adm2_pcode": ["X"], "adm2_name": ["x"], "adm1_pcode": ["T"]},
                          geometry=[box(29.99212345, 40.29212345, 31.01123456, 41.18412345)], crs="EPSG:4326")
    assert ilce.bbox_birlesim(il) == [29.99212345, 40.29212345, 31.01123456, 41.18412345]


# ---- çalıştırıcı
def test_yapilandirma_guncelle_yalniz_sakarya_bbox(tmp_path):
    y = {"istanbul": {"ad": "İstanbul", "adm1_pcode": "TUR034", "alan_turu": "dikdortgen",
                      "bbox": [28.5, 40.8, 29.5, 41.3], "bbox_kaynagi": "Faz 1"},
         "sakarya": {"ad": "Sakarya", "adm1_pcode": "TUR054", "alan_turu": "ilce_birlesimi",
                     "bbox": None, "bbox_kaynagi": "x"}}
    yol = tmp_path / "s.json"
    yol.write_text(json.dumps(y, ensure_ascii=False, indent=2), encoding="utf-8")
    ilce_calistir.yapilandirma_bbox_yaz(yol, "sakarya", [1.5, 2.5, 3.5, 4.5], "kaynak notu")
    yeni = json.loads(yol.read_text(encoding="utf-8"))
    assert yeni["sakarya"]["bbox"] == [1.5, 2.5, 3.5, 4.5]
    assert yeni["sakarya"]["bbox_kaynagi"] == "kaynak notu"
    assert yeni["istanbul"] == y["istanbul"]
    assert {k: v for k, v in yeni["sakarya"].items() if k not in ("bbox", "bbox_kaynagi")} == \
        {k: v for k, v in y["sakarya"].items() if k not in ("bbox", "bbox_kaynagi")}


def test_cli_sehir_zorunlu_ve_bilinmeyen():
    with pytest.raises(SystemExit) as e:
        ilce_calistir.cli([])
    assert e.value.code == 2
    with pytest.raises(SystemExit) as e:
        ilce_calistir.cli(["--sehir", "yok"])
    assert e.value.code == 2


def test_uctan_uca_dikdortgen_sehir(tmp_path):
    """Sahte il: sınır zip'i yerine doğrudan GeoDataFrame ile çalıştır; çıktı dosyaları ve toplamlar."""
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    h = pd.DataFrame({"h3": ["a", "b", "c", "d"], "lat": [0.5, 0.5, 3.0, 5.5], "lng": [0.5, 1.5, 3.0, 5.5],
                      "nufus": [10.0, 20.0, 5.0, 0.0]})
    h.to_parquet(kok / "data/islenmis/h3_deneme.parquet", index=False)
    y = {"deneme": {"ad": "D", "adm1_pcode": "TUR001", "alan_turu": "dikdortgen",
                    "bbox": [0.0, 0.0, 1.5, 1.0], "bbox_kaynagi": "t"}}
    yp = tmp_path / "s.json"
    yp.write_text(json.dumps(y), encoding="utf-8")
    ozet = ilce_calistir.dikdortgen_sehir(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)
    ph = pd.read_parquet(kok / "data/islenmis/hucre_ilce_deneme.parquet")
    assert list(ph.columns) == ["h3", "adm2_pcode", "adm2_name", "ilcesiz"]
    assert len(ph) == 4 and ph["ilcesiz"].sum() == 1
    ks = pd.read_csv(kok / "data/islenmis/ilce_kapsam_deneme.csv")
    assert len(ks) == 3
    assert ks["hucre_sayisi"].sum() == 3          # 4 hücre - 1 ilçesiz
    assert ozet["hucre_toplam"] == 4 and ozet["ilcesiz_hucre"] == 1
    assert ozet["ilcesiz_nufuslu_hucre"] == 1 and ozet["ilcesiz_nufus"] == 5.0


def test_birlesim_sehir_bbox_gpkg_ve_yapilandirma(tmp_path):
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    y = {"deneme": {"ad": "D", "adm1_pcode": "TUR001", "alan_turu": "ilce_birlesimi",
                    "bbox": None, "bbox_kaynagi": "x"},
         "diger": {"ad": "O", "adm1_pcode": "TUR002", "alan_turu": "dikdortgen",
                   "bbox": [1.0, 2.0, 3.0, 4.0], "bbox_kaynagi": "y"}}
    yp = tmp_path / "s.json"
    yp.write_text(json.dumps(y), encoding="utf-8")
    il = _ilceler()
    ozet = ilce_calistir.birlesim_sehir(il, "deneme", kok, yp, beklenen_ilce=3, tarih="2026-12-08")
    assert ozet["bbox"] == [0.0, 0.0, 6.0, 6.0]
    yeni = json.loads(yp.read_text(encoding="utf-8"))
    assert yeni["deneme"]["bbox"] == [0.0, 0.0, 6.0, 6.0]
    assert "2026-12-08" in yeni["deneme"]["bbox_kaynagi"] and "TUR001" in yeni["deneme"]["bbox_kaynagi"]
    assert yeni["diger"] == y["diger"]
    g = gpd.read_file(kok / "data/islenmis/alan_deneme.gpkg")
    assert g.crs.to_epsg() == 4326 and len(g) == 1
    assert g.geometry.iloc[0].area == pytest.approx(3.0)       # 1 + 1 + 1


def test_birlesim_sehir_ilce_sayisi_tutmazsa_durur(tmp_path):
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    y = {"deneme": {"ad": "D", "adm1_pcode": "TUR001", "alan_turu": "ilce_birlesimi",
                    "bbox": None, "bbox_kaynagi": "x"}}
    yp = tmp_path / "s.json"
    yp.write_text(json.dumps(y), encoding="utf-8")
    with pytest.raises(ilce.IlceHatasi):
        ilce_calistir.birlesim_sehir(_ilceler(), "deneme", kok, yp, beklenen_ilce=16, tarih="2026-12-08")
    assert json.loads(yp.read_text(encoding="utf-8"))["deneme"]["bbox"] is None


# ---- ilce_birlesimi şehir için yalnızca hücre-ilçe eşlemesi (Faz 6.4 A; gpkg ve yapılandırmaya dokunmaz)
def _birlesim_kurulum(tmp_path, h3_satirlar, bbox=(0.0, 0.0, 6.0, 6.0), alan_turu="ilce_birlesimi"):
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    pd.DataFrame(h3_satirlar).to_parquet(kok / "data/islenmis/h3_deneme.parquet", index=False)
    y = {"deneme": {"ad": "D", "adm1_pcode": "TUR001", "alan_turu": alan_turu,
                    "bbox": list(bbox) if bbox else None, "bbox_kaynagi": "t"}}
    yp = tmp_path / "s.json"
    yp.write_text(json.dumps(y), encoding="utf-8")
    return kok, yp


H3_ICERDE = {"h3": ["a", "b", "c"], "lat": [0.5, 0.5, 5.5], "lng": [0.5, 1.5, 5.5], "nufus": [10.0, 20.0, 0.0]}


def test_birlesim_hucre_esle_dosyalar_ve_sayilar(tmp_path):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE)
    onceki_yapilandirma = yp.read_text(encoding="utf-8")
    ozet = ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)
    ph = pd.read_parquet(kok / "data/islenmis/hucre_ilce_deneme.parquet")
    assert list(ph.columns) == ["h3", "adm2_pcode", "adm2_name", "ilcesiz"]
    assert ph["h3"].tolist() == ["a", "b", "c"] and ph["ilcesiz"].sum() == 0
    ks = pd.read_csv(kok / "data/islenmis/ilce_kapsam_deneme.csv")
    assert list(ks.columns) == ["adm2_pcode", "adm2_name", "ilce_alan_km2", "kesisim_alan_km2", "kapsama_orani", "durum", "hucre_sayisi"]
    assert len(ks) == 3 and ks["hucre_sayisi"].sum() == 3
    assert (ks["durum"] == "tam").all() and (ks["kapsama_orani"] > 0.999999).all()
    assert ozet["ilce_sayisi"] == 3 and ozet["hucre_toplam"] == 3 and ozet["ilcesiz_hucre"] == 0
    # gpkg yazılmadı, yapılandırma değişmedi
    assert not (kok / "data/islenmis/alan_deneme.gpkg").exists()
    assert yp.read_text(encoding="utf-8") == onceki_yapilandirma


def test_birlesim_hucre_esle_ilcesiz_hucre_varsa_durur(tmp_path):
    h = {"h3": ["a", "x"], "lat": [0.5, 3.0], "lng": [0.5, 3.0], "nufus": [1.0, 1.0]}     # x hiçbir ilçede değil
    kok, yp = _birlesim_kurulum(tmp_path, h)
    with pytest.raises(ilce.IlceHatasi, match="ilçesiz"):
        ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)
    assert not (kok / "data/islenmis/hucre_ilce_deneme.parquet").exists()      # yarım çıktı yok


def test_birlesim_hucre_esle_var_olanin_ustune_yazmaz(tmp_path):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE)
    ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)
    ph = kok / "data/islenmis/hucre_ilce_deneme.parquet"
    once = ph.read_bytes()
    with pytest.raises(FileExistsError):
        ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)
    assert ph.read_bytes() == once


def test_birlesim_hucre_esle_ilce_sayisi_ve_alan_turu_denetimi(tmp_path):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE)
    with pytest.raises(ilce.IlceHatasi):
        ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=16)
    kok2, yp2 = _birlesim_kurulum(tmp_path / "d", H3_ICERDE, alan_turu="dikdortgen")
    with pytest.raises(sh.SehirHatasi, match="ilce_birlesimi"):
        ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok2, yp2, beklenen_ilce=3)


def test_birlesim_hucre_esle_bbox_yoksa_acik_hata(tmp_path):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE, bbox=None)
    with pytest.raises(sh.SehirHatasi, match="bbox"):
        ilce_calistir.birlesim_hucre_esle(_ilceler(), "deneme", kok, yp, beklenen_ilce=3)


def test_cli_hucre_esle_bayragi(tmp_path, monkeypatch):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE)
    zip_yol = tmp_path / "sahte.zip"
    zip_yol.write_bytes(b"")
    monkeypatch.setattr(ilce, "oku_ilce", lambda yol: _ilceler())
    ozet = ilce_calistir.cli(["--sehir", "deneme", "--yapilandirma", str(yp), "--kok", str(kok), "--beklenen-ilce", "3",
                              "--sinir-zip", str(zip_yol), "--hucre-esle"])
    assert ozet["hucre_toplam"] == 3
    assert (kok / "data/islenmis/hucre_ilce_deneme.parquet").exists()
    assert not (kok / "data/islenmis/alan_deneme.gpkg").exists()


def test_cli_hucre_esle_dikdortgen_sehirde_reddedilir(tmp_path, monkeypatch, capsys):
    kok, yp = _birlesim_kurulum(tmp_path, H3_ICERDE, alan_turu="dikdortgen")
    zip_yol = tmp_path / "sahte.zip"
    zip_yol.write_bytes(b"")
    monkeypatch.setattr(ilce, "oku_ilce", lambda yol: _ilceler())
    with pytest.raises(SystemExit) as e:
        ilce_calistir.cli(["--sehir", "deneme", "--yapilandirma", str(yp), "--kok", str(kok), "--beklenen-ilce", "3",
                           "--sinir-zip", str(zip_yol), "--hucre-esle"])
    assert e.value.code == 2
    assert "ilce_birlesimi" in capsys.readouterr().err
