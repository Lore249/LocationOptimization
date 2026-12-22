"""sehir.py: ham ve kırpılmış POI yolları (Faz 6.3, karar 33 A)."""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import sehir as s

KOK = s.KOK
CFG = {"a": {"ad": "A", "adm1_pcode": "TUR1", "alan_turu": "dikdortgen", "bbox": [0, 0, 1, 1]},
       "b": {"ad": "B", "adm1_pcode": "TUR2", "alan_turu": "ilce_birlesimi", "bbox": [0, 0, 1, 1]}}


def test_istanbul_dort_islev_bugunku_yolu_birebir_dondurur():
    for surum in ("2026-11-18.0", "2026-11-18"):
        assert s.places_parquet("istanbul", surum) == KOK / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"
        assert s.places_ham_parquet("istanbul", surum) == KOK / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"
        assert s.marketler_parquet("istanbul", surum) == KOK / "data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"
        assert s.marketler_ham_parquet("istanbul", surum) == KOK / "data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"
    assert not s.kirpik_poi_mi("istanbul")


def test_sakarya_standart_yol_kirpik_ham_yol_bbox():
    assert s.kirpik_poi_mi("sakarya")
    assert s.places_parquet("sakarya", "2026-11-18.0") == KOK / "data/islenmis/overture/places_sakarya_2026-11-18.parquet"
    assert s.marketler_parquet("sakarya", "2026-11-18.0") == KOK / "data/islenmis/overture/marketler_sakarya_2026-11-18.parquet"
    assert s.places_ham_parquet("sakarya", "2026-11-18.0") == KOK / "data/ham/overture/places_sakarya_bbox_2026-11-18.parquet"
    assert s.marketler_ham_parquet("sakarya", "2026-11-18") == KOK / "data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet"
    assert s.places_parquet("sakarya", "2026-11-18.0") != s.places_ham_parquet("sakarya", "2026-11-18.0")


def test_ozel_yapilandirma_ve_kok(tmp_path):
    assert s.places_parquet("a", "2026-11-18.0", tmp_path, yapilandirma=CFG) == tmp_path / "data/ham/overture/places_a_bbox_2026-11-18.parquet"
    assert s.places_parquet("b", "2026-11-18.0", tmp_path, yapilandirma=CFG) == tmp_path / "data/islenmis/overture/places_b_2026-11-18.parquet"
    assert s.marketler_parquet("b", "2026-11-18.0", tmp_path, yapilandirma=CFG) == tmp_path / "data/islenmis/overture/marketler_b_2026-11-18.parquet"


def test_yapilandirmada_olmayan_sehir_eski_ham_yol():
    assert not s.kirpik_poi_mi("yok_sehir")
    assert s.places_parquet("yok_sehir", "2026-11-18.0") == KOK / "data/ham/overture/places_yok_sehir_bbox_2026-11-18.parquet"


def test_yapilandirma_dosyasi_yok_veya_bozuksa_acik_hata(tmp_path):
    import pytest
    yok = tmp_path / "yok.json"
    with pytest.raises(s.SehirHatasi, match="yok"):
        s.kirpik_poi_mi("sakarya", yol=yok)
    with pytest.raises(s.SehirHatasi):
        s.places_parquet("sakarya", "2026-11-18.0", tmp_path, yol=yok)
    with pytest.raises(s.SehirHatasi):
        s.marketler_parquet("sakarya", "2026-11-18.0", tmp_path, yol=yok)
    bozuk = tmp_path / "bozuk.json"
    bozuk.write_text("{ bu json degil", encoding="utf-8")
    with pytest.raises(s.SehirHatasi, match="okunamadı"):
        s.kirpik_poi_mi("sakarya", yol=bozuk)


def test_gecersiz_sehir_kaydi_acik_hata_olmayan_sehir_false(tmp_path):
    import json
    import pytest
    yol = tmp_path / "c.json"
    yol.write_text(json.dumps({"x": {"ad": "X", "alan_turu": "baska"}}), encoding="utf-8")
    with pytest.raises(s.SehirHatasi, match="alan_turu"):
        s.kirpik_poi_mi("x", yol=yol)
    assert s.kirpik_poi_mi("olmayan", yol=yol) is False
    assert s.places_parquet("olmayan", "2026-11-18.0", tmp_path, yol=yol) == tmp_path / "data/ham/overture/places_olmayan_bbox_2026-11-18.parquet"
