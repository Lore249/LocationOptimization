"""tools/yaya_sayim_plan.py: belirsizlik benzetimi ve saha süresi tahmini (Faz 6.3b). Yalnızca uydurma veri."""
import math
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest
from scipy.stats import spearmanr

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import yaya_nokta_sec as yn  # noqa: E402
import yaya_sayim_plan as yp  # noqa: E402

AYAR = {"sayim_dk": 15, "pencere_baslangic_dk": {"sabah": 120, "ogle": 120, "aksam": 75}, "hiz_kmsa": 30.0, "dolambac": 1.4,
        "bekleme_dk": 10.0, "ilce_ici_katsayi": 0.5, "ilce_ici_en_az_km": 1.5, "ilce_ici_en_cok_km": 5.0, "ilce_arasi_en_az_km": 2.0}


# ---------------------------------------------------------------- benzetim
def test_spearman_satir_scipy_ile_ayni():
    rng = np.random.default_rng(0)
    x, y = rng.standard_normal((5, 12)), rng.standard_normal((5, 12))
    y[0] = x[0] + 0.1 * y[0]
    beklenen = [spearmanr(x[i], y[i])[0] for i in range(5)]
    assert yp.spearman_satir(x, y) == pytest.approx(beklenen)
    # eşitlikli (bootstrap benzeri) satır
    xe = np.array([[1.0, 1.0, 2.0, 3.0, 3.0]])
    ye = np.array([[5.0, 1.0, 2.0, 2.0, 9.0]])
    assert yp.spearman_satir(xe, ye)[0] == pytest.approx(spearmanr(xe[0], ye[0])[0])
    # sabit satır: tanımsız
    assert math.isnan(yp.spearman_satir(np.ones((1, 4)), np.arange(4.0)[None, :])[0])


def test_pearson_r_donusumu():
    assert yp.pearson_r(1.0) == pytest.approx(1.0) and yp.pearson_r(-1.0) == pytest.approx(-1.0) and yp.pearson_r(0.0) == 0.0
    assert yp.pearson_r(0.4) == pytest.approx(2 * math.sin(0.4 * math.pi / 6))


def test_benzetim_tam_uyum_ve_ters():
    b = yp.benzetim(20, 1.0, 200, 1)
    assert b["ortalama"] == pytest.approx(1.0) and b["genislik"] == pytest.approx(0.0, abs=1e-12) and b["esik_ustu_pay"] == 1.0
    t = yp.benzetim(20, -1.0, 200, 1)
    assert t["ortalama"] == pytest.approx(-1.0) and t["esik_ustu_pay"] == 0.0


def test_benzetim_bilinen_durum_uyumsuz_ve_tekrar():
    # Gerçek uyum 0 iken, eşitliksiz sıra korelasyonunun varyansı tam olarak 1/(n-1)'dir.
    b = yp.benzetim(20, 0.0, 20000, 7)
    assert b["sd"] == pytest.approx(1 / math.sqrt(19), rel=0.03)
    assert b["ortalama"] == pytest.approx(0.0, abs=0.01)
    assert b["p2_5"] < 0 < b["p97_5"] and b["genislik"] == pytest.approx(b["p97_5"] - b["p2_5"])
    assert yp.benzetim(20, 0.0, 500, 7) == yp.benzetim(20, 0.0, 500, 7)  # aynı tohum aynı sonuç
    assert yp.benzetim(20, 0.0, 500, 7) != yp.benzetim(20, 0.0, 500, 8)


def test_benzetim_n_buyudukce_daralir_ve_ortalama_gercege_yakin():
    k20 = yp.benzetim(20, 0.4, 4000, 3)
    k30 = yp.benzetim(30, 0.4, 4000, 3)
    k500 = yp.benzetim(500, 0.4, 500, 3)
    assert k20["genislik"] > k30["genislik"] > k500["genislik"]
    assert k500["ortalama"] == pytest.approx(0.4, abs=0.02)
    with pytest.raises(ValueError):
        yp.benzetim(2, 0.4, 10, 1)


def test_bootstrap_genislik():
    tam = yp.bootstrap_genislik(20, 1.0, 5, 50, 1)
    assert tam["bootstrap_genislik_ortalama"] == pytest.approx(0.0, abs=1e-12) and tam["bootstrap_esigi_iceren_pay"] == 0.0
    a = yp.bootstrap_genislik(20, 0.4, 40, 200, 2)
    b = yp.bootstrap_genislik(60, 0.4, 40, 200, 2)
    assert a["bootstrap_genislik_ortalama"] > b["bootstrap_genislik_ortalama"] > 0
    assert a == yp.bootstrap_genislik(20, 0.4, 40, 200, 2)


# ---------------------------------------------------------------- süre
def test_bacak_ve_yol():
    assert yp.bacak_dk(30, 30.0, 1.0, 10.0) == pytest.approx(70.0)
    assert yp.bacak_dk(0, 30.0, 1.4, 10.0) == 10.0
    D = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    bacak = yp.bacak_dk(1, 30.0, 1.4, 10.0)
    assert yp.yol_dk([0], D, AYAR) == 0
    assert yp.yol_dk([0, 1, 2], D, AYAR) == pytest.approx(2 * 15 + 2 * bacak)


def test_gruplama_kapasite_ve_kume():
    # dört nokta birbirine 1 km: üçü sığar (2*15+2*12,8 = 55,6 <= 75), dördüncüsü sığmaz (3*15+3*12,8 = 83,4 > 75)
    D = np.ones((4, 4)) - np.eye(4)
    g = yp.gruplama(D, np.array([5.0, 4.0, 3.0, 2.0]), AYAR)
    assert sorted(len(x) for x in g) == [1, 3] and sorted(i for x in g for i in x) == [0, 1, 2, 3]
    # iki uzak küme: kümeler birbirine karışmaz
    D2 = np.full((4, 4), 60.0)
    D2[0, 1] = D2[1, 0] = D2[2, 3] = D2[3, 2] = 1.0
    np.fill_diagonal(D2, 0)
    g2 = yp.gruplama(D2, np.array([30.0, 30.0, 31.0, 31.0]), AYAR)
    assert sorted(sorted(x) for x in g2) == [[0, 1], [2, 3]]


def test_gun_ve_toplam_sure_bilinen_deger():
    # tek nokta, tabana 0 km: sayım 3 x 15 = 45 dk, yolculuk = iki bacak x bekleme = 20 dk
    g = yp.gun_suresi([0], np.zeros((1, 1)), np.array([0.0]), AYAR)
    assert g == {"nokta": 1, "sayim_dk": 45.0, "yolculuk_dk": 20.0}
    # iki nokta 30 km arayla, tabana 0: yolculuk = 10 + 3 x 70 + 10 (bacak = 10 + 60 x 1,4 x 30 / 30 = 94)
    D = np.array([[0.0, 30.0], [30.0, 0.0]])
    g2 = yp.gun_suresi([0, 1], D, np.array([0.0, 0.0]), AYAR)
    bacak = 10 + 60 * 1.4 * 30 / 30
    assert g2["yolculuk_dk"] == pytest.approx(10 + 3 * bacak + 10) and g2["sayim_dk"] == 90.0
    t = yp.sure_tahmini(D, np.array([0.0, 0.0]), AYAR)  # 30 km: iki nokta tek güne sığmaz (84+15 > 75): iki gün
    assert t["gun"] == 2 and t["nokta"] == 2 and t["sayim_saat"] == pytest.approx(1.5)
    assert t["toplam_saat"] == pytest.approx(t["sayim_saat"] + t["yolculuk_saat"])


def test_ilce_ici_km_sinirlari():
    assert yp.ilce_ici_km(0.01, AYAR) == 1.5 and yp.ilce_ici_km(1e6, AYAR) == 5.0
    assert yp.ilce_ici_km(36.0, AYAR) == pytest.approx(3.0)


def test_vekil_mesafe_ve_koordinat_mesafe():
    t = pd.DataFrame({"kod": ["X", "Y"], "lat": [40.0, 40.0], "lng": [30.0, 30.3], "alan_km2": [36.0, 100.0]})
    D, d0, nok = yp.vekil_mesafe(t, {"X": 2, "Y": 1}, "X", AYAR)
    assert nok == ["X", "X", "Y"] and D[0, 1] == D[1, 0] == pytest.approx(3.0)
    uzak = yn.haversine_m(40.0, 30.0, 40.0, 30.3) / 1000
    assert D[0, 2] == D[2, 0] == pytest.approx(uzak) and d0[0] == pytest.approx(3.0) and d0[2] == pytest.approx(uzak)
    Dk, d0k = yp.koordinat_mesafe([40.0, 40.0], [30.0, 30.3], 40.0, 30.0)
    assert Dk[0, 1] == pytest.approx(uzak) and d0k[0] == 0.0 and d0k[1] == pytest.approx(uzak)


def test_senaryo_tablosu_sayim_suresi_ve_pay_toplami():
    kural = yn.kural_yukle("sakarya")
    kod = [f"TUR0540{i:02d}" for i in range(1, 17)]
    t = pd.DataFrame({"kod": kod, "lat": 40.4 + np.arange(16) * 0.04, "lng": 30.1 + (np.arange(16) % 4) * 0.2,
                      "alan_km2": np.full(16, 200.0)})
    nufus = {k: 1000.0 * (i + 1) for i, k in enumerate(kod)}
    s = yp.senaryo_tablosu(t, nufus, kural)
    assert len(s) == 6 and {x["n"] for x in s} == {20, 25, 30} and {x["secenek"] for x in s} == {"tam", "merkez"}
    for x in s:
        assert sum(x["ilce_kotasi"].values()) == x["n"]
        assert x["varsayilan"]["sayim_saat"] == pytest.approx(x["n"] * 3 * 15 / 60)
        assert x["iyimser"]["yolculuk_saat"] < x["varsayilan"]["yolculuk_saat"] < x["kotumser"]["yolculuk_saat"]
        assert sum(x["varsayilan"]["grup_boyutlari"]) == x["n"]


def test_belirsizlik_ayari_kuraldan():
    k = yn.kural_yukle("sakarya")
    assert k["belirsizlik"]["esik"] == 0.4 and 0.4 in k["belirsizlik"]["gercek_rho"] and set(k["belirsizlik"]["n"]) == {20, 25, 30}
