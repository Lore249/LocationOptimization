"""Faz 6.4-D: kart gerekçesi ile rakip cümlesi çelişmez. Bölgenin rakip değeri (ortanca) 0 ise gerekçe 'çevrede orta/çok sayıda <rakip> var'
demez (İstanbul ve Sakarya; şehir eşiği şartı yoktur). Düzeyi 'düşük' olmayan böyle kartlarda düzey satırının yanına kısa açıklama eklenir.
Gerçek katmanlar yoksa o testler atlanır; uydurma testler yalnızca uydurma veri kullanır. Kullanım kaydı yazılmaz (conftest.py)."""
import re
import sys

import numpy as np
import pytest

import test_sorgu as ts
from test_sorgu import _uydurma_kok, _etken_sozlugu  # noqa: F401  (autouse fixture da burada çalışsın)
from app import sorgu

KOK = ts.KOK
SAKARYA = (KOK / "data/uygulama/sakarya/bolge_market_meta.json").is_file() and (KOK / "data/uygulama/sakarya/bolge_spor_salonu_meta.json").is_file()
sakarya_gercek = pytest.mark.skipif(not SAKARYA, reason="gerçek Sakarya bölge katmanı yok (git dışı)")
ISTANBUL = (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file() and (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file()
istanbul_gercek = pytest.mark.skipif(not ISTANBUL, reason="gerçek İstanbul bölge katmanı yok (git dışı)")
CELISKI = re.compile(r"çevrede (orta sayıda|çok) (market|spor salonu) var")
SIFIR_CUMLE = "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok"


def _et(b, sev, isaret="+"):
    return {"bilesen": b, "seviye": sev, "isaret": isaret}


def test_rakip_yok_mu_kosullari():
    """Ölçüt kartın rakip satırıyla aynı: bölgenin rakip değeri (ortanca) 0 ise; şehir eşiğine bakılmaz."""
    f = sorgu.rakip_yok_mu
    assert f(0.0) is True and f(0) is True
    assert f(3.0) is False and f(0.5) is False
    assert f(None) is False and f(float("nan")) is False
    # kartın rakip satırıyla tutarlılık: 0 -> 'kayıtlı rakip yok'; 0'dan büyük -> sayı
    assert sorgu.rakip_cumlesi(0.0, True, "market").startswith(SIFIR_CUMLE) and not sorgu.rakip_cumlesi(1.0, True, "market").startswith(SIFIR_CUMLE)


def test_etken_metni_rakip_sifirda_aciklama_ekler_duzey_metni_degismez():
    e = {"bilesen": "rakip", "ad": "çevredeki market mağazası sayısı", "seviye": "orta", "isaret": "-"}
    eski = sorgu.etken_metni(e, "market")
    yeni = sorgu.etken_metni(e, "market", rakip_yok=True)
    assert yeni.startswith(eski) and yeni[len(eski):] == " " + sorgu.RAKIP_DUZEY_ACIKLAMA        # düzey metni aynen durur, yanına açıklama
    assert "düzeyi orta" in yeni
    assert "rakip değeri 0 olsa da düzey orta ya da yüksek çıkabilir" in yeni
    assert sorgu.etken_metni({**e, "seviye": "düşük"}, "market", rakip_yok=True) == sorgu.etken_metni({**e, "seviye": "düşük"}, "market")   # düşükte çelişki yok
    n = {"bilesen": "nufus", "ad": "x", "seviye": "orta", "isaret": "+"}
    assert sorgu.etken_metni(n, "market", rakip_yok=True) == sorgu.etken_metni(n, "market")        # rakip dışı etken etkilenmez


def test_gerekce_cumlesi_rakip_yok_ve_eski_davranis():
    et = [_et("nufus", "yüksek"), _et("ulasim", "yüksek"), _et("rakip", "orta", "-")]
    assert sorgu.gerekce_cumlesi(et, "market") == "Başlıca özellikleri: çevresinde nüfus yoğun, toplu taşımaya yakın, çevrede orta sayıda market var."
    c = sorgu.gerekce_cumlesi(et, "market", rakip_yok=True)
    assert c == "Öne çıkanlar: çevresinde nüfus yoğun, toplu taşımaya yakın, çevrede veri kaynağında kayıtlı market yok."
    assert sorgu.gerekce_cumlesi([_et("nufus", "orta"), _et("rakip", "yüksek", "-")], "spor_salonu", rakip_yok=True) == \
        "Başlıca özellikleri: çevresinde nüfus orta düzeyde, çevrede veri kaynağında kayıtlı spor salonu yok."   # başka etken olumsuzsa giriş değişmez
    assert not CELISKI.search(c) and c.count(".") == 1
    # rakip etkeni olmayan kartta bayrak etkisizdir
    et2 = [_et("nufus", "yüksek"), _et("ulasim", "yüksek"), _et("isik", "orta")]
    assert sorgu.gerekce_cumlesi(et2, "market", rakip_yok=True) == sorgu.gerekce_cumlesi(et2, "market")


def test_uydurma_veride_rakip_sifir_kartta_celiski_yok(tmp_path):
    kok = _uydurma_kok(tmp_path, turler=("market", "spor_salonu"), rakip_sifir=True)
    for tur in ("market", "spor_salonu"):
        for rk in ("yuksek", "orta", "dusuk"):
            e = sorgu.sorgula("deneme", tur, kok=kok, rakip_toleransi=rk, ilk=3)
            assert e["tum_kartlar"], (tur, rk)
            for k in e["tum_kartlar"]:
                assert k["rakip_cumlesi"].startswith(SIFIR_CUMLE)
                assert not CELISKI.search(k["gerekce"]) and "kayıtlı" in k["gerekce"], k["gerekce"]
    e = sorgu.sorgula("deneme", "market", kok=kok, ilk=3)
    assert "kayıtlı market yok" in e["kartlar"][0]["gerekce"]
    assert "kayıtlı market yok" in sorgu.sade_csv_olustur(e)


def _csv_satirlari(e):
    return ts.csv_oku(sorgu.csv_olustur(e))[1]


def _karsilastir(sehir, tur, rk, monkeypatch, kok=None):
    """Bayraksız (eski) ve bayraklı (yeni) çıktıyı karşılaştırır; değişen her şeyin yalnızca rakip değeri 0 olan bölgelerin gerekçe satırı ve
    rakip etkeni açıklaması olduğunu doğrular. Dönüş: değişen kart sayısı."""
    kw = {"kok": kok} if kok else {}
    yeni = sorgu.sorgula(sehir, tur, rakip_toleransi=rk, ilk=10**6, **kw)
    y_csv, y_sade, y_kml = _csv_satirlari(yeni), sorgu.sade_csv_olustur(yeni).splitlines(), sorgu.kml_olustur(yeni).split("<Placemark>")
    with monkeypatch.context() as m:
        m.setattr(sorgu, "rakip_yok_mu", lambda *a, **k: False)
        eski = sorgu.sorgula(sehir, tur, rakip_toleransi=rk, ilk=10**6, **kw)
        e_csv, e_sade, e_kml = _csv_satirlari(eski), sorgu.sade_csv_olustur(eski).splitlines(), sorgu.kml_olustur(eski).split("<Placemark>")
    assert [k["bolge"] for k in eski["tum_kartlar"]] == [k["bolge"] for k in yeni["tum_kartlar"]]
    assert {x: v for x, v in eski.items() if x not in ("kartlar", "tum_kartlar")} == {x: v for x, v in yeni.items() if x not in ("kartlar", "tum_kartlar")}
    sifir = []
    for a, b in zip(eski["tum_kartlar"], yeni["tum_kartlar"]):
        if a == b:
            sifir.append(False)
            continue
        assert b["rakip_cumlesi"].startswith(SIFIR_CUMLE), "rakip değeri 0 olmayan kartın metni değişti"
        assert {x for x in a if a[x] != b[x]} <= {"gerekce", "etkenler"}, {x for x in a if a[x] != b[x]}
        assert not CELISKI.search(b["gerekce"])
        sifir.append(True)
    assert len(y_csv) == len(e_csv) == len(sifir) + 1 and len(y_sade) == len(e_sade) and len(y_kml) == len(e_kml) == len(sifir) + 1
    assert y_csv[0] == e_csv[0]                                                   # başlık satırı aynı
    for i, d in enumerate(sifir):                                                 # satır satır: yalnızca değişen kartlarda fark var
        assert (y_csv[i + 1] != e_csv[i + 1]) == d and (y_kml[i + 1] != e_kml[i + 1]) == d
        if not d:
            continue
        # ayrıntılı CSV: yalnızca etken_1..3 ve gerekce sütunları
        assert [j for j, (x, y) in enumerate(zip(e_csv[i + 1], y_csv[i + 1])) if x != y] and \
            set(j for j, (x, y) in enumerate(zip(e_csv[i + 1], y_csv[i + 1])) if x != y) <= {16, 17, 18, 20}
    assert sum(1 for x, y in zip(e_sade, y_sade) if x != y) == sum(sifir)
    return sum(sifir)


def test_uydurma_veride_yalnizca_rakip_sifir_kartlar_degisir(tmp_path, monkeypatch):
    kok = _uydurma_kok(tmp_path, turler=("market", "spor_salonu"), rakip_sifir=False)
    toplam = 0
    for tur in ("market", "spor_salonu"):
        for rk in ("yuksek", "orta", "dusuk"):
            toplam += _karsilastir("deneme", tur, rk, monkeypatch, kok=kok)
    assert toplam >= 0                                                            # bölge ortancası 0 olan kart yoksa hiçbir şey değişmez
    hep = _uydurma_kok(tmp_path / "sifir", turler=("market", "spor_salonu"), rakip_sifir=True)
    assert all(_karsilastir("deneme", tur, rk, monkeypatch, kok=hep) > 0 for tur in ("market", "spor_salonu") for rk in ("yuksek", "orta", "dusuk"))


@sakarya_gercek
@pytest.mark.parametrize("tur", ["market", "spor_salonu"])
def test_sakarya_gercek_katmanda_rakip_sifir_kartlarda_celiski_yok(tur, gizlemeyi_kapat):
    gizlemeyi_kapat()                                                # karar 64
    e = sorgu.sorgula("sakarya", tur, ilk=10**6)
    sifir = [k for k in e["tum_kartlar"] if k["rakip_cumlesi"].startswith(SIFIR_CUMLE)]
    assert len(sifir) > 1000
    assert not [k["gerekce"] for k in e["tum_kartlar"] if k["rakip_cumlesi"].startswith(SIFIR_CUMLE) and CELISKI.search(k["gerekce"])]
    assert any("kayıtlı" in k["gerekce"] for k in sifir)
    # ilk 3 kart ve ilçe süzgeçli görünüm de aynı
    for ilce in (None, ["Adapazarı"], ["Serdivan"]):
        for rk in ("yuksek", "dusuk"):
            x = sorgu.sorgula("sakarya", tur, ilce_adlari=ilce, rakip_toleransi=rk, ilk=20)
            assert not [k for k in x["kartlar"] if k["rakip_cumlesi"].startswith(SIFIR_CUMLE) and CELISKI.search(k["gerekce"])]


@istanbul_gercek
@pytest.mark.parametrize("tur", ["market", "spor_salonu", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"])
def test_istanbul_gercek_katmanda_yalnizca_rakip_sifir_bolgelerin_gerekcesi_degisir(tur, monkeypatch):
    """İstanbul (yönetici kararı 2026-12-22, 'metinler değişmez' kuralının istisnası): ekran, ayrıntılı CSV, özet CSV ve KML'de değişen her şey,
    rakip değeri 0 olan bölgelerin gerekçe satırı (ve ayrıntılı CSV/KML'deki rakip etkeni açıklaması) olmalı; başka hiçbir metin değişmez.
    Rakip bileşeni olmayan iş türlerinde (kafe/restoran, ofis, yazılım) hiçbir şey değişmez."""
    degisen = [_karsilastir("istanbul", tur, rk, monkeypatch) for rk in ("yuksek", "orta", "dusuk")]
    if tur in ("market", "spor_salonu"):
        assert all(d > 1000 for d in degisen), degisen
    else:
        assert degisen == [0, 0, 0]
