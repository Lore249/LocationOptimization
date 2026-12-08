import json
import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import sehir as s

YAPI = {
    "ornek": {"ad": "Örnek", "adm1_pcode": "TUR001", "alan_turu": "dikdortgen",
              "bbox": [10.0, 20.0, 11.0, 21.0], "bbox_kaynagi": "test"},
    "bossehir": {"ad": "Boş", "adm1_pcode": "TUR002", "alan_turu": "ilce_birlesimi",
                 "bbox": None, "bbox_kaynagi": "test"},
}


def _yaz(tmp_path, yapi=YAPI):
    yol = tmp_path / "sehirler.json"
    yol.write_text(json.dumps(yapi, ensure_ascii=False), encoding="utf-8")
    return yol


def test_gercek_yapilandirma_istanbul_ve_sakarya():
    y = s.yukle()
    assert y["istanbul"]["bbox"] == [28.5, 40.8, 29.5, 41.3]
    assert y["istanbul"]["adm1_pcode"] == "TUR034"
    assert y["istanbul"]["alan_turu"] == "dikdortgen"
    assert y["sakarya"]["adm1_pcode"] == "TUR054"
    assert y["sakarya"]["alan_turu"] == "ilce_birlesimi"


def test_yukle_dosyadan(tmp_path):
    assert s.yukle(_yaz(tmp_path))["ornek"]["adm1_pcode"] == "TUR001"


def test_bilinmeyen_sehir_hata(tmp_path):
    with pytest.raises(s.SehirHatasi, match="bilinmeyen"):
        s.sehir_bilgi("yok", yol=_yaz(tmp_path))


def test_gecersiz_sehir_adi_hata(tmp_path):
    for kotu in ("../x", "A B", "", "İstanbul"):
        with pytest.raises(s.SehirHatasi):
            s.sehir_bilgi(kotu, yol=_yaz(tmp_path))


def test_bbox_yapilandirmadan(tmp_path):
    assert s.bbox_coz("ornek", yol=_yaz(tmp_path)) == [10.0, 20.0, 11.0, 21.0]


def test_bbox_null_hata(tmp_path):
    with pytest.raises(s.SehirHatasi, match="bbox"):
        s.bbox_coz("bossehir", yol=_yaz(tmp_path))


def test_bbox_arguman_yapilandirmayi_ezer(tmp_path):
    assert s.bbox_coz("bossehir", [1, 2, 3, 4], yol=_yaz(tmp_path)) == [1.0, 2.0, 3.0, 4.0]


def test_bbox_gecersiz_sira_hata(tmp_path):
    with pytest.raises(s.SehirHatasi):
        s.bbox_coz("ornek", [11, 20, 10, 21], yol=_yaz(tmp_path))   # batı > doğu
    with pytest.raises(s.SehirHatasi):
        s.bbox_coz("ornek", [10, 21, 11, 20], yol=_yaz(tmp_path))   # güney > kuzey
    with pytest.raises(s.SehirHatasi):
        s.bbox_coz("ornek", [10, 20, 11], yol=_yaz(tmp_path))       # eksik


def test_yol_uretimi_istanbul_mevcut_adlarla_ayni():
    k = KOK
    assert s.nufus_tif("istanbul", 2025) == k / "data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif"
    assert s.places_parquet("istanbul", "2026-11-18.0") == k / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"
    assert s.places_parquet("istanbul", "2026-11-18") == k / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"
    assert s.marketler_parquet("istanbul", "2026-11-18.0") == k / "data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"
    assert s.viirs_tif("istanbul", 2025) == k / "data/ham/viirs/viirs_2025_istanbul_bbox.tif"
    assert s.h3_tablo("istanbul") == k / "data/islenmis/h3_istanbul.parquet"
    # mevcut dosyalar gerçekten bu adlarda duruyor (varsa)
    for yol in (s.nufus_tif("istanbul", 2025), s.h3_tablo("istanbul")):
        assert yol.exists()


def test_ozellik_yolu_sehirli():
    assert s.ozellik("huff", "istanbul") == KOK / "features/huff_istanbul.parquet"
    assert s.ozellik("izokron_nufus", "sakarya") == KOK / "features/izokron_nufus_sakarya.parquet"


def test_ozellik_sehirsiz_eski_yola_esit_olamaz():
    assert s.ozellik("huff", "istanbul") != KOK / "features/huff.parquet"


def test_yol_kok_parametresi(tmp_path):
    assert s.h3_tablo("ornek", kok=tmp_path) == tmp_path / "data/islenmis/h3_ornek.parquet"


def test_surum_tarih():
    assert s.surum_tarih("2026-11-18.0") == "2026-11-18"
    assert s.surum_tarih("2026-11-18") == "2026-11-18"


def test_arg_ekle_sehir_zorunlu():
    import argparse
    p = argparse.ArgumentParser()
    s.arg_ekle(p)
    with pytest.raises(SystemExit) as e:
        p.parse_args([])
    assert e.value.code == 2
    a = p.parse_args(["--sehir", "istanbul"])
    assert a.sehir == "istanbul" and a.yapilandirma is None


def test_hata_cik_kodu_2(capsys):
    with pytest.raises(SystemExit) as e:
        s.hata_cik(s.SehirHatasi("deneme hatası"))
    assert e.value.code == 2
    assert "deneme hatası" in capsys.readouterr().err
