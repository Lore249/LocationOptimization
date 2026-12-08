import json
import pathlib
import sys
import warnings

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from kategori_ozellik import (ProfilHatasi, aday_f5_isaretle, kategori_say, kume_ayikla, profil_kumeleri,
                              tekil_kumeler)

M = 1 / 111195.0  # 1 m ~ derece enlem


def _profil(dizin, is_turu, bilesenler):
    (dizin / f"{is_turu}.json").write_text(json.dumps({"is_turu": is_turu, "bilesenler": bilesenler}), encoding="utf-8")


def _b(ad, durum, tanim):
    return {"ad": ad, "veri_durumu": durum, "tanim": tanim}


def test_kume_ayikla_liste_ve_tekil():
    assert kume_ayikla("10 dk eşiğinde taxonomy.primary ∈ ['bus_station', 'train_station'] sayısı; form tarifi") \
        == ("bus_station", "train_station")
    assert kume_ayikla("10 dk eşiğinde taxonomy.primary = college_university sayısı") == ("college_university",)


def test_kume_ayikla_taxonomy_yoksa_hata():
    with pytest.raises(ProfilHatasi):
        kume_ayikla("nufus_10dk")


def test_profil_yalniz_uretilecek_ve_adlandirma(tmp_path):
    _profil(tmp_path, "a_tur", [_b("x", "uretilecek", "taxonomy.primary ∈ ['p', 'q']"),
                                _b("nufus", "mevcut", "nufus_10dk")])
    _profil(tmp_path, "b_tur", [_b("y", "uretilecek", "taxonomy.primary = r")])
    k = profil_kumeleri(tmp_path)
    assert [r["sutun"] for r in k] == ["kat10_a_tur_x", "kat10_b_tur_y"]
    assert k[0]["kume"] == ("p", "q") and k[1]["kume"] == ("r",)


def test_ayni_kume_bir_kez_ve_sira_onemsiz(tmp_path):
    _profil(tmp_path, "a", [_b("x", "uretilecek", "taxonomy.primary ∈ ['p', 'q']")])
    _profil(tmp_path, "b", [_b("y", "uretilecek", "taxonomy.primary ∈ ['q', 'p']")])
    t = tekil_kumeler(profil_kumeleri(tmp_path))
    assert len(t) == 1
    assert sorted(next(iter(t.values()))) == ["kat10_a_x", "kat10_b_y"]


def test_ayni_sutun_adi_cakismasi(tmp_path):
    _profil(tmp_path, "a", [_b("x", "uretilecek", "taxonomy.primary = p"), _b("x", "uretilecek", "taxonomy.primary = q")])
    with pytest.raises(ProfilHatasi):
        profil_kumeleri(tmp_path)


def test_gercek_profiller_tum_uretilecek_bilesenler():
    kok = pathlib.Path(__file__).resolve().parents[1] / "models" / "profiller"
    k = profil_kumeleri(kok)
    n = 0
    for f in kok.glob("*.json"):
        n += sum(b["veri_durumu"] == "uretilecek" for b in json.loads(f.read_text(encoding="utf-8"))["bilesenler"])
    assert len(k) == n and n > 0


def test_kategori_say_yaricap_ve_kategori():
    # hücre 0 m; POI: 100 m (a), 300 m (b), 700 m (a), 100 m (c)
    hl = np.array([41.0]); hg = np.array([29.0])
    pl = 41.0 + np.array([100, 300, 700, 100]) * M
    pg = np.full(4, 29.0)
    kat = np.array(["a", "b", "a", "c"])
    o = kategori_say(hl, hg, pl, pg, kat, {"ab": ("a", "b"), "a": ("a",)}, 500.0)
    assert o["ab"].tolist() == [2] and o["a"].tolist() == [1]
    assert o["ab"].dtype == np.int64


def test_kategori_say_sinir_dahil():
    hl = np.array([41.0]); hg = np.array([29.0])
    pl = np.array([41.0 + 500 * M]); pg = np.array([29.0])
    o = kategori_say(hl, hg, pl, pg, np.array(["a"]), {"a": ("a",)}, 500.5)
    assert o["a"].tolist() == [1]


def test_kategori_say_bilinmeyen_kategori_uyarisi():
    hl = np.array([41.0]); hg = np.array([29.0])
    with pytest.warns(UserWarning, match="yok_kategori"):
        o = kategori_say(hl, hg, np.array([41.0]), np.array([29.0]), np.array(["a"]),
                         {"k": ("a", "yok_kategori")}, 100.0)
    assert o["k"].tolist() == [1]


def test_kategori_say_hic_poi_yok_sifir():
    hl = np.array([41.0, 41.1]); hg = np.array([29.0, 29.0])
    with pytest.warns(UserWarning):
        o = kategori_say(hl, hg, np.array([41.0]), np.array([29.0]), np.array(["a"]), {"k": ("z",)}, 100.0)
    assert o["k"].tolist() == [0, 0]


def test_aday_f5_kurali():
    d = pd.DataFrame({"ilcesiz": [False, False, False, True, True],
                      "nufus": [5.0, 0.0, 0.0, 9.0, 0.0],
                      "poi_toplam": [0, 3, 0, 4, 0]})
    assert aday_f5_isaretle(d["ilcesiz"], d["nufus"], d["poi_toplam"]).tolist() == [True, True, False, False, False]


def test_aday_f5_nan_nufus_sifir_sayilir():
    d = pd.DataFrame({"ilcesiz": [False], "nufus": [np.nan], "poi_toplam": [2]})
    assert aday_f5_isaretle(d["ilcesiz"], d["nufus"], d["poi_toplam"]).tolist() == [True]
