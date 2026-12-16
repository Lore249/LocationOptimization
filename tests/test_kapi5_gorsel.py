import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from kapi5_gorsel import (ilk_n, ayrisma_sec, yuzdelik, google_baglanti, en_etkili_bilesenler, tr_sayi,
                          pencere_hesapla, etiket_yerleri, ilce_sinir_segmentleri, kapsam_uyarisi)


def _df(n=100):
    hs = [f"h{i:03d}" for i in range(n)]
    return pd.DataFrame({"h3": hs, "endeks": np.arange(n, dtype=float), "sira": np.arange(n, 0, -1)})


def test_ilk_n_sira_artan():
    d = _df().sample(frac=1, random_state=1)
    r = ilk_n(d, 10)
    assert list(r["sira"]) == list(range(1, 11))


def test_ilk_n_esitlikte_h3_artan_ve_belirlenimci():
    d = pd.DataFrame({"h3": ["c", "a", "b", "d"], "sira": [2, 2, 1, 2]})
    r1 = ilk_n(d, 3)
    r2 = ilk_n(d.iloc[::-1].reset_index(drop=True), 3)
    assert list(r1["h3"]) == ["b", "a", "c"]
    assert list(r1["h3"]) == list(r2["h3"])


def test_yuzdelik_ortalama_sira():
    s = pd.Series([1.0, 2.0, 2.0, 4.0])
    y = yuzdelik(s)
    assert y.iloc[3] == 100.0 and y.iloc[1] == y.iloc[2]


def test_ayrisma_secimi():
    n = 100
    e = _df(n)
    # skor: endeksin tersi (ayrışma büyük); h3 aynı kümede
    sk = pd.DataFrame({"h3": e["h3"], "skor_ana": np.arange(n, 0, -1, dtype=float)})
    a, b, n_aday, n_ikisi = ayrisma_sec(e, sk, n=5)
    # aday: en az biri ilk %10 (yüzdelik > 90): endeksin üst 10 + skorun üst 10
    assert n_aday == 20 and n_ikisi == 0
    assert len(a) == 5 and len(b) == 5
    assert (a["fark"] > 0).all() and (b["fark"] < 0).all()
    assert set(a["h3"]).isdisjoint(set(b["h3"]))
    # A: endeksi çok yüksek, skoru düşük -> endeksin en üst hücreleri
    assert set(a["h3"]) <= set(e["h3"].iloc[-10:])
    assert set(b["h3"]) <= set(e["h3"].iloc[:10])
    assert a["fark"].is_monotonic_decreasing and b["fark"].is_monotonic_increasing


def test_ayrisma_aday_disi_secilmez():
    n = 100
    e = _df(n)
    sk = e[["h3"]].copy()
    sk["skor_ana"] = e["endeks"].to_numpy()
    # ortadaki iki hücrenin skorunu uç değere çek: yüzdelik farkı büyük ama ikisi de ilk %10'da değil -> aday dışı
    sk.loc[40, "skor_ana"] = -5.0   # endeks yüzdeliği ~41, skor yüzdeliği 1
    a, b, n_aday, _ = ayrisma_sec(e, sk, n=3)
    assert "h040" not in set(a["h3"]) | set(b["h3"])


def test_ayrisma_esitlikte_h3_sirasi():
    h = ["z", "y", "x", "w"] + [f"k{i:02d}" for i in range(36)]
    e = pd.DataFrame({"h3": h, "endeks": [100.0, 100.0, 100.0, 100.0] + list(np.arange(36, dtype=float))})
    sk = pd.DataFrame({"h3": h, "skor_ana": [0.0] * 4 + list(np.arange(36, dtype=float) + 1)})
    a, _, _, _ = ayrisma_sec(e, sk, n=4)
    assert list(a["h3"][:4]) == ["w", "x", "y", "z"]   # fark eşit -> h3 artan
    a2, _, _, _ = ayrisma_sec(e.iloc[::-1].reset_index(drop=True), sk.iloc[::-1].reset_index(drop=True), n=4)
    assert list(a["h3"]) == list(a2["h3"])


def test_ayrisma_kume_uyusmazligi_hata():
    e = _df(10)
    sk = pd.DataFrame({"h3": e["h3"].iloc[:9], "skor_ana": np.arange(9.0)})
    with pytest.raises(ValueError):
        ayrisma_sec(e, sk)


def test_google_baglanti_bicimi():
    u = google_baglanti(41.01234, 28.98766)
    assert u == ("https://www.google.com/maps/@?api=1&map_action=map&center=41.0123,28.9877&zoom=16&basemap=satellite")


def test_en_etkili_bilesenler():
    s = pd.Series({"endeks": 1.0, "katki_a": 0.1, "katki_b": 0.5, "katki_c": 0.3, "katki_d": 0.5, "katki_e": np.nan})
    assert en_etkili_bilesenler(s) == [("b", 0.5), ("d", 0.5), ("c", 0.3)]


def test_tr_sayi():
    assert tr_sayi(14896) == "14.896"
    assert tr_sayi(97.34, 1) == "97,3"


def test_pencere_noktalari_kapsar():
    lat = np.array([41.0, 41.02]); lng = np.array([28.9, 28.95])
    b, g, d, k = pencere_hesapla(lat, lng)
    assert b < 28.9 and d > 28.95 and g < 41.0 and k > 41.02


def test_etiket_yerleri_uzaklastirir():
    xy = np.array([[0.5, 0.5], [0.5, 0.5], [0.51, 0.5]])
    y = etiket_yerleri(xy, 0.08)
    for i in range(3):
        for j in range(i + 1, 3):
            assert np.linalg.norm(y[i] - y[j]) >= 0.08 - 1e-3
    assert np.allclose(etiket_yerleri(xy, 0.08), y)   # belirlenimci


def test_ilce_sinir_segmentleri():
    c = h3.latlng_to_cell(41.0, 29.0, 8)
    ring = sorted(h3.grid_ring(c, 1))
    hs = [c] + ring
    ilce = ["A"] + ["A"] * 3 + ["B"] * 3
    seg = ilce_sinir_segmentleri(hs, ilce)
    assert len(seg) > 0 and all(len(s) == 2 for s in seg)
    assert ilce_sinir_segmentleri(hs, ["A"] * len(hs)) == []


def test_kapsam_uyarisi():
    il = {"P1": ("X", "kismi", 0.83), "P2": ("Y", "tam", 1.0)}
    assert kapsam_uyarisi("P1", il) == "kısmi kapsam (%83)"
    assert kapsam_uyarisi("P2", il) == "-"
    assert kapsam_uyarisi("P9", il) == "bilinmiyor"


def test_sehir_basligi_ve_etiket_sinirda():
    from kapi5_gorsel import sehir_basligi
    assert sehir_basligi("istanbul") == "İstanbul" and sehir_basligi("sakarya") == "Sakarya"
    y = etiket_yerleri(np.array([[0.02, 0.5], [0.02, 0.5]]), 0.1)
    assert (y >= 0.04 - 1e-9).all() and (y <= 0.96 + 1e-9).all()


def test_kumele_tek_baglantili():
    from kapi5_gorsel import kumele
    lat = [41.000, 41.005, 41.010, 41.100]
    lng = [29.0, 29.0, 29.0, 29.0]    # 0,1,2 birbirinden ~556 m arayla zincir; 3 uzakta
    assert kumele(lat, lng, 700.0) == [[0, 1, 2], [3]]
    assert kumele(lat, lng, 100.0) == [[0], [1], [2], [3]]


def test_kutu_hucre_cakismasi_ve_denetim():
    from kapi5_gorsel import kutu_hucre_cakismasi, cakisma_denetimi
    kare = np.array([[0, 0], [10, 0], [10, 10], [0, 10]], dtype=float)
    pol = {"h": kare}
    assert kutu_hucre_cakismasi((4, 4, 6, 6), pol) == ["h"]      # hücre içinde kalan kutu da çakışmadır
    assert kutu_hucre_cakismasi((-5, -5, 15, 15), pol) == ["h"]   # hücreyi saran kutu
    assert kutu_hucre_cakismasi((8, 8, 14, 14), pol) == ["h"]     # kısmi
    assert kutu_hucre_cakismasi((11, 0, 15, 5), pol) == []
    d = cakisma_denetimi(pol, {"a": (11, 0, 15, 5), "b": (14, 0, 18, 5), "c": (1, 1, 2, 2)})
    assert d["etiket_hucre"] == [("c", "h")] and d["etiket_etiket"] == [("a", "b")]
    assert cakisma_denetimi(pol, {"a": (11, 0, 15, 5), "b": (16, 0, 18, 5)}) == {"etiket_hucre": [], "etiket_etiket": []}


def test_kutu_yerlestir_cakismasiz_ve_belirlenimci():
    from kapi5_gorsel import kutu_yerlestir, cakisma_denetimi
    p1 = np.array([[0, 0], [20, 0], [20, 20], [0, 20]], dtype=float)
    p2 = p1 + [20, 0]
    pol = {"1": p1, "2": p2}
    istek = [("1", (10, 10), (12, 8)), ("2", (30, 10), (12, 8))]
    sinir = (-60, -60, 100, 80)
    yer = kutu_yerlestir(istek, pol, [], sinir)
    kut = {e: (yer[e][0] - 6, yer[e][1] - 4, yer[e][0] + 6, yer[e][1] + 4) for e in yer}
    assert cakisma_denetimi(pol, kut) == {"etiket_hucre": [], "etiket_etiket": []}
    assert yer == kutu_yerlestir(istek, pol, [], sinir)
    with pytest.raises(RuntimeError):
        kutu_yerlestir(istek, pol, [], (0, 0, 40, 20))     # etiket sığacak boşluk yok


def test_satirlari_ciz_etiket_hucre_ortmez(tmp_path):
    from kapi5_gorsel import satirlari_ciz, zemin_hazirla
    c = h3.latlng_to_cell(41.0, 29.0, 8)
    hs = sorted(h3.grid_disk(c, 12))
    la_ln = [h3.cell_to_latlng(h) for h in hs]
    df = pd.DataFrame({"h3": hs, "lat": [x[0] for x in la_ln], "lng": [x[1] for x in la_ln],
                       "adm2_pcode": ["A"] * len(hs), "ham_nufus": np.arange(len(hs), dtype=float)})
    yakin = sorted(h3.grid_disk(c, 1))[:6]
    uzak = sorted(h3.grid_ring(c, 11))[:2]
    sec = yakin + uzak
    ll = [h3.cell_to_latlng(h) for h in sec]
    hedef = pd.DataFrame({"h3": sec, "lat": [x[0] for x in ll], "lng": [x[1] for x in ll],
                          "etiket": [str(i) for i in range(1, len(sec) + 1)]})
    yol = tmp_path / "t.png"
    o = satirlari_ciz(zemin_hazirla(df), [("deneme", hedef, "#E69F00")], yol, "baslik", "dipnot", hucre_boyu_in=3.0)
    assert yol.exists() and yol.stat().st_size > 2000
    assert o["ozet"][0]["kume"] and len(o["ozet"][0]["kume"][0]) == 6   # yakın altı hücre tek küme
    assert o["etiket_sayisi"] >= 8


def test_rakip_metni():
    from kapi5_gorsel import rakip_metni
    r = pd.DataFrame({"rakip_10dk_indirim": [3, 0], "rakip_10dk_mahalle_market": [np.nan, 2.5]}, index=["a", "b"])
    assert rakip_metni(r, "a", "market_indirim") == "3"
    assert rakip_metni(r, "b", "market_indirim") == "0"
    assert rakip_metni(r, "a", "market_mahalle_market") == "bilinmiyor"
    assert rakip_metni(r, "b", "market_mahalle_market") == "2,50"
    assert rakip_metni(r, "zz", "market_indirim") == "bilinmiyor"
    assert rakip_metni(r, "a", "kafe_restoran") == "-"
