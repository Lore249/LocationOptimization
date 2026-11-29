import sys
import pathlib

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from uzman import katmanli_sec, uygun_mu


def test_uygun_mu():
    assert uygun_mu(41.0, 29.0, [(41.0, 29.0 + 0.01)], 500)      # ~840 m
    assert not uygun_mu(41.0, 29.0, [(41.0, 29.0 + 0.003)], 500)  # ~250 m


def test_katmanli_sec_sentetik():
    # 1000 hücre doğu-batı çizgisi, her biri ~100 m aralıklı (0,0013 derece boylam ~ 109 m)
    n = 1000
    lng = 29.0 + np.arange(n) * 0.0013
    lat = np.full(n, 41.0)
    sira = np.arange(1, n + 1)
    nufus = (np.arange(n) * 37 % 101).astype(float)
    r = katmanli_sec(sira, lat, lng, nufus, np.random.default_rng(1), min_m=500)
    assert [len(r[k]) for k in ("yuksek", "orta", "dusuk")] == [15, 5, 5]
    tum = r["yuksek"] + r["orta"] + r["dusuk"]
    assert len(set(tum)) == 25
    # 500 m şartı: ilk 15 her 5. hücre (>=545 m) olmalı; 4 hücre atlanır her adımda
    assert r["yuksek"][:3] == [0, 5, 10]
    assert r["atlanan"]["yuksek"] > 0
    for i in tum:
        for j in tum:
            if i != j:
                assert abs(lng[i] - lng[j]) * 111320 * np.cos(np.radians(41)) >= 499
    yuz = (sira - 1) / (n - 1)
    assert all(0.45 <= yuz[i] <= 0.55 for i in r["orta"])
    assert all(yuz[i] >= 0.9 and nufus[i] >= np.median(nufus) for i in r["dusuk"])
    r2 = katmanli_sec(sira, lat, lng, nufus, np.random.default_rng(1), min_m=500)
    assert r == r2


def test_dusuk_esik_grup():
    n = 1000
    lng = 29.0 + np.arange(n) * 0.0013
    lat = np.full(n, 41.0)
    sira = np.arange(1, n + 1)
    nufus = np.where(np.arange(n) >= 900, np.arange(n) % 7, 1000 + np.arange(n)).astype(float)
    r_evren = katmanli_sec(sira, lat, lng, nufus, np.random.default_rng(1), dusuk_esik="evren")
    assert len(r_evren["dusuk"]) == 0   # son %10'un hiçbiri evren ortancasını geçmez
    r_grup = katmanli_sec(sira, lat, lng, nufus, np.random.default_rng(1), dusuk_esik="grup")
    assert len(r_grup["dusuk"]) == 5
    assert all(i >= 900 and nufus[i] >= np.median(nufus[900:]) for i in r_grup["dusuk"])


def test_harf_ata_deterministik_ve_esik():
    from uzman_calistir import harf_ata
    sira = np.arange(1, 26) * 7
    p1, k1, r1 = harf_ata(25, sira)
    p2, k2, r2 = harf_ata(25, sira)
    assert (p1 == p2).all() and k1 == k2 and r1 == r2
    assert abs(r1) < 0.10 and sorted(p1.tolist()) == list(range(25))
    # k, eşiği sağlayan İLK k'dır
    for k in range(k1):
        pk = np.random.default_rng(20261129 + k).permutation(25)
        from siralama import spearman
        assert abs(spearman(np.arange(25), sira[pk])) >= 0.10


def test_auc_ve_en_yakin_komsu():
    from uzman import auc, en_yakin_komsu_m
    assert auc([3, 4], [1, 2]) == 1.0
    assert auc([1, 2], [3, 4]) == 0.0
    assert auc([1, 1], [1, 1]) == 0.5
    d = en_yakin_komsu_m([41.0, 41.0, 41.0], [29.0, 29.01, 29.1])
    assert abs(d[0] - d[1]) < 1e-6 and 800 < d[0] < 900 and d[2] > 7000


def test_p_alt_kume_ve_sec_v2():
    from uzman import p_alt_kume, katmanli_sec_v2, en_yakin_komsu_m
    n = 10000
    lng = 29.0 + (np.arange(n) % 100) * 0.0015   # ~126 m
    lat = 41.0 + (np.arange(n) // 100) * 0.0012   # ~133 m
    sira = np.random.default_rng(9).permutation(n) + 1
    nufus = (np.arange(n) * 37 % 101).astype(float)
    P, yuz = p_alt_kume(sira, nufus)
    assert P.sum() == (nufus >= np.median(nufus)).sum()
    assert np.nanmin(yuz) == 0 and np.nanmax(yuz) == 1 and np.isnan(yuz[~P]).all()
    r = katmanli_sec_v2(sira, lat, lng, nufus, np.random.default_rng(3), min_m=2000)
    tum = r["yuksek"] + r["orta"] + r["dusuk"]
    assert [len(r[k]) for k in ("yuksek", "orta", "dusuk")] == [15, 5, 5]
    assert len(set(tum)) == 25
    assert en_yakin_komsu_m(lat[tum], lng[tum]).min() >= 2000
    assert all(P[i] for i in r["orta"] + r["dusuk"])
    assert all(0.45 <= yuz[i] <= 0.55 for i in r["orta"])
    assert all(yuz[i] >= 0.9 for i in r["dusuk"])
    assert sira[r["yuksek"][0]] == 1
    r2 = katmanli_sec_v2(sira, lat, lng, nufus, np.random.default_rng(3), min_m=2000)
    assert r["yuksek"] == r2["yuksek"] and r["orta"] == r2["orta"] and r["dusuk"] == r2["dusuk"]


def _sentetik(n=10000, seed=9):
    lng = 29.0 + (np.arange(n) % 100) * 0.0015
    lat = 41.0 + (np.arange(n) // 100) * 0.0012
    sira = np.random.default_rng(seed).permutation(n) + 1
    nufus = (np.arange(n) * 37 % 101).astype(float) * 10
    return sira, lat, lng, nufus


def test_nufus_bandi_ve_yerlesim():
    from uzman import yuksek_sec, nufus_bandi_sec, en_yakin_komsu_m, yakin_var_mi
    sira, lat, lng, nufus = _sentetik()
    y = yuksek_sec(sira, lat, lng)
    assert len(y) == 15 and en_yakin_komsu_m(lat[y], lng[y]).min() >= 2000
    r = nufus_bandi_sec(sira, lat, lng, nufus, y, np.random.default_rng(1), max_m=8000)
    lo, hi = np.percentile(nufus[y], [10, 90])
    assert r["yeterli"] and r["B_boyut"] > 0
    for i in r["orta"] + r["dusuk"]:
        assert lo <= nufus[i] <= hi and i not in y
    yz = r["b_yuzdelik"]
    assert all(0.45 <= yz[i] <= 0.55 for i in r["orta"]) and all(yz[i] >= 0.9 for i in r["dusuk"])
    tum = y + r["orta"] + r["dusuk"]
    assert en_yakin_komsu_m(lat[tum], lng[tum]).min() >= 2000
    # her orta/düşük, kendinden ÖNCE seçilmişlerden en az birine <= 8 km
    for k, i in enumerate(tum[15:], start=15):
        assert yakin_var_mi(lat[i], lng[i], [(lat[a], lng[a]) for a in tum[:k]], 8000)


def test_uygulanamaz_ve_seed_arama():
    from uzman import yuksek_sec, nufus_bandi_sec, seed_ara
    sira, lat, lng, nufus = _sentetik()
    y = yuksek_sec(sira, lat, lng)
    # 6 km şartı bu kurguda çok sıkı olabilir; yeterli=False dürüstçe dönmeli (kural gevşetilmez)
    r = nufus_bandi_sec(sira, lat, lng, nufus, y, np.random.default_rng(1), min_m=2000, max_m=10)
    assert r["yeterli"] is False and len(r["orta"]) == 0
    j, tablo, tuttu, sec, idx = seed_ara(sira, lat, lng, nufus, n_j=4, max_m=8000, hedef=1.01)
    assert len(tablo) == 4 and j is not None and tuttu is True and len(idx) == 25
    j2, _, _, _, _ = seed_ara(sira, lat, lng, nufus, n_j=4, max_m=8000, hedef=1.01)
    assert j == j2 == 0                                    # hedef 1,01: ilk uygulanabilir j
    jx, tx, tuttu_x, _, _ = seed_ara(sira, lat, lng, nufus, n_j=4, max_m=8000, hedef=0.0)
    assert tuttu_x is False and jx == min((t for t in tx if t["yeterli"]), key=lambda t: t["max_auc"])["j"]


def test_auc_yon_bagimsiz_ve_merdiven():
    from uzman import sizinti_olc, merdiven_ara, yuksek_sec
    sira, lat, lng, nufus = _sentetik()
    y = yuksek_sec(sira, lat, lng)
    # yüksekler uzakta, diğerleri yakın -> tek yönlü AUC düşük olurdu; yön bağımsız > 0,5 olmalı
    idx = y + list(range(100, 110))
    o = sizinti_olc(lat, lng, nufus, idx)
    assert 0.5 <= o["auc_en_yakin_komsu"] <= 1.0 and 0.5 <= o["auc_nufus_yonsuz"] <= 1.0
    m = merdiven_ara(sira, lat, lng, nufus, n_j=2, hedef=1.01,
                     adimlar=[{"adim": 0, "yuzde": (10, 90), "max_m": 8000.0}, {"adim": 1, "yuzde": (5, 95), "max_m": 8000.0}])
    assert len(m["tablo"]) == 4 and m["secilen"]["adim"] == 0 and m["hedef_tuttu"]
    m2 = merdiven_ara(sira, lat, lng, nufus, n_j=2, hedef=0.0,
                      adimlar=[{"adim": 0, "yuzde": (10, 90), "max_m": 8000.0}])
    assert m2["secilen"] is None and not m2["hedef_tuttu"]


def test_adim3_ic_mesafe_1km():
    from uzman import yuksek_sec, nufus_bandi_sec, en_yakin_komsu_m, ADIMLAR
    sira, lat, lng, nufus = _sentetik()
    y = yuksek_sec(sira, lat, lng)
    a3 = ADIMLAR[3]
    assert a3["adim"] == 3 and a3["min_ic_m"] == 1000.0 and a3["max_m"] == 10000.0
    r = nufus_bandi_sec(sira, lat, lng, nufus, y, np.random.default_rng(1), max_m=a3["max_m"], yuzde=a3["yuzde"], min_ic_m=1000.0)
    assert r["yeterli"]
    diger = r["orta"] + r["dusuk"]
    from mesafe import haversine_m
    for i in diger:
        assert min(haversine_m(lat[i], lng[i], lat[k], lng[k]) for k in y) >= 2000
    assert en_yakin_komsu_m(lat[diger], lng[diger]).min() >= 1000


def test_zip_olustur_ve_yasak_ad(tmp_path):
    import zipfile
    from uzman_zip import zip_olustur
    k = tmp_path / "paket"; k.mkdir()
    (k / "a.md").write_text("x", encoding="utf-8"); (k / "b.csv").write_text("y", encoding="utf-8")
    ad = zip_olustur(k, tmp_path / "p.zip", "uzman-paketi-test")
    with zipfile.ZipFile(tmp_path / "p.zip") as z:
        assert sorted(z.namelist()) == ["uzman-paketi-test/a.md", "uzman-paketi-test/b.csv"]
    assert ad == ["a.md", "b.csv"]
    (k / "uzman-anahtar.md").write_text("z", encoding="utf-8")
    import pytest
    with pytest.raises(ValueError):
        zip_olustur(k, tmp_path / "q.zip", "x")
