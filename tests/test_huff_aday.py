import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from huff_aday import aday_huff

M = 1 / 111195.0  # 1 m ~ derece enlem


def _dm(m):
    return 41.0 + m * M


def _calistir(talep_m, nufus, aday_m, rakip_m, **kw):
    z = lambda a: np.full(len(a), 29.0)
    t = _dm(np.array(talep_m, float)); a = _dm(np.array(aday_m, float)); r = _dm(np.array(rakip_m, float))
    return aday_huff(t, z(t), np.array(nufus, float), a, z(a), r, z(r), **kw)


def test_rakipsiz_pay_bir():
    o = _calistir([0.0], [100.0], [200.0], [])
    assert o["beklenen_pay"][0] == pytest.approx(1.0)
    assert o["beklenen_cekim"][0] == pytest.approx(100.0)
    assert o["rakip_sayisi"][0] == 0


def test_esit_mesafede_esit_rakip_yarim():
    # talep 0 m; aday +400 m, rakip -400 m
    o = _calistir([0.0], [100.0], [400.0], [-400.0])
    assert o["beklenen_pay"][0] == pytest.approx(0.5)
    assert o["beklenen_cekim"][0] == pytest.approx(50.0)
    assert o["rakip_sayisi"][0] == 1


def test_uzak_rakip_etkisi_azalir():
    yakin = _calistir([0.0], [100.0], [400.0], [-500.0])["beklenen_pay"][0]
    uzak = _calistir([0.0], [100.0], [400.0], [-1200.0])["beklenen_pay"][0]
    assert 0.5 < yakin < uzak < 1.0
    # d_max disindaki rakip yok sayilir
    cok_uzak = _calistir([0.0], [100.0], [400.0], [-1450.0])["beklenen_pay"][0]
    assert uzak < cok_uzak < 1.0
    disinda = _calistir([0.0], [100.0], [400.0], [-1600.0], d_max=1500.0)
    assert disinda["beklenen_pay"][0] == pytest.approx(1.0)


def test_dmax_disindaki_talep_sayilmaz():
    # iki talep hucresi: biri 400 m, biri 2000 m; yalniz yakin olan paya girer
    o = _calistir([0.0, 2400.0], [100.0, 900.0], [400.0], [])
    assert o["beklenen_cekim"][0] == pytest.approx(100.0)
    assert o["beklenen_pay"][0] == pytest.approx(1.0)


def test_dmin_kirpmasi():
    # aday ve rakip talep noktasinin 10 m ve 30 m yaninda: ikisi de 50 m'ye kirpilir -> 0.5
    o = _calistir([0.0], [100.0], [10.0], [-30.0], d_min=50.0)
    assert o["beklenen_pay"][0] == pytest.approx(0.5)
    o2 = _calistir([0.0], [100.0], [10.0], [-30.0], d_min=1.0)
    assert o2["beklenen_pay"][0] > 0.5


def test_alfa_etkisi_ve_satir_toplami():
    a15 = _calistir([0.0, 300.0], [100.0, 50.0], [200.0], [-300.0, 700.0], alfa=1.5)
    a20 = _calistir([0.0, 300.0], [100.0, 50.0], [200.0], [-300.0, 700.0], alfa=2.0)
    assert a15["beklenen_pay"][0] != a20["beklenen_pay"][0]
    assert a15["maks_satir_sapma"] < 1e-12 and a20["maks_satir_sapma"] < 1e-12


def test_cekicilik_ve_negatif_yok():
    o1 = _calistir([0.0], [100.0], [400.0], [-400.0], cekicilik=1.0)
    assert (o1["beklenen_cekim"] >= 0).all()
    assert (o1["beklenen_pay"] >= 0).all() and (o1["beklenen_pay"] <= 1).all()
