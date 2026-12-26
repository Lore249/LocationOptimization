"""Karar 62: görünür sanayi alanı notu, kartlarda 'Uydu görünümünde bak' bağlantısı ve ayrıntılı CSV sütunu. Gerçek katmanlar yoksa atlanır.
Uygulama dış bağlantıya istek yapmaz (ağ bağlantısı kapatılarak sınanır)."""
import socket

import pytest

from test_uygulama_metin import KOK, _bolum, _gez, _karar_metni, _metin, _sec, _uygulama, kayitlar  # noqa: F401
from test_sorgu import csv_oku
from test_sakarya_gizleme import GIZLI_METIN, gizli_ekran_denetle
from app import sorgu

SEHIRLER = {"istanbul": "İstanbul", "sakarya": "Sakarya"}
TUR = {"market": "Market", "kafe_restoran": "Kafe/Restoran", "ticari_ofis": "Ofis", "yazilim_ofisi": "Yazılım ofisi", "spor_salonu": "Spor salonu"}
KOMBO = [(s, t) for s in SEHIRLER for t in TUR]
gercek = pytest.mark.skipif(not all((KOK / f"data/uygulama/{s}/bolge_{t}_meta.json").is_file() for s, t in KOMBO),
                            reason="gerçek bölge katmanları yok (git dışı)")
EK = {"market": "Kayıtlı market görünmemesi", "spor_salonu": "Kayıtlı spor salonu görünmemesi"}


def _beklenen_baglanti(lat, lng):
    return f"https://www.google.com/maps/@?api=1&map_action=map&center={lat:.6f},{lng:.6f}&zoom=16&basemap=satellite"


def test_metinler_karar62_ile_aynen():
    karar = _karar_metni("62. **Sanayi alanı sınırlılığı")
    for x in (sorgu.SANAYI_NOTU, *sorgu.SANAYI_EK.values(), sorgu.UYDU_METNI):
        assert f'"{x}"' in karar
    assert sorted(sorgu.SANAYI_EK) == ["market", "spor_salonu"]
    for t in TUR:
        n = sorgu.sanayi_notu(t)
        assert n == (f"{sorgu.SANAYI_NOTU} {sorgu.SANAYI_EK[t]}" if t in EK else sorgu.SANAYI_NOTU)
        assert sorgu.yasak_bul(n) == []


def test_baglanti_bicimi_alti_ondalik_nokta():
    assert sorgu.uydu_baglantisi(40.7, 30.1234567) == ("https://www.google.com/maps/@?api=1&map_action=map&center=40.700000,30.123457"
                                                        "&zoom=16&basemap=satellite")


def _dis_ag_kapat(monkeypatch):
    denemeler = []
    gercek_baglan = socket.socket.connect

    def baglan(self, adres):
        if isinstance(adres, tuple) and adres[0] not in ("127.0.0.1", "::1", "localhost"):
            denemeler.append(adres)
            raise OSError("test: dış ağ kapalı")
        return gercek_baglan(self, adres)
    monkeypatch.setattr(socket.socket, "connect", baglan)
    return denemeler


def _baglantilar(at):
    out = []
    _gez(at.main, out, False)
    return [x for x in out if x.startswith(f"[{sorgu.UYDU_METNI}](")]


@gercek
@pytest.mark.parametrize("sehir,tur", KOMBO)
def test_ekranda_not_gorunur_ve_kart_basina_bir_dogru_baglanti(kayitlar, monkeypatch, gizlemeyi_kapat, sehir, tur):
    denemeler = _dis_ag_kapat(monkeypatch)
    at = _uygulama().run()
    at.radio(key="soru_sehir").set_value(SEHIRLER[sehir]).run()
    _sec(at, TUR[tur])
    if sehir == "sakarya" and tur in GIZLI_METIN:                              # karar 64, 65: ekranda not ve bağlantı yok; altı kural kapalıyken
        gizli_ekran_denetle(at, tur)
        assert _baglantilar(at) == []
        gizlemeyi_kapat()
        at.run()
    e = sorgu.sorgula(sehir, tur, ilk=10)
    not_ = sorgu.sanayi_notu(tur)
    assert [w.value for w in at.warning].count(not_) == 1
    gorunen = _metin(at)                                                       # kapalı bölümler dahil değil
    assert gorunen.count(sorgu.SANAYI_NOTU) == 1
    assert all((x in gorunen) == (t == tur) for t, x in EK.items())
    assert gorunen.index(not_) < gorunen.index(e["kartlar"][0]["gerekce"])     # kartlardan önce
    for ad in ("Ayrıntılar ve sınırlılıklar", "Teknik ayrıntılar"):
        assert sorgu.SANAYI_NOTU not in _bolum(at, ad)
    assert _baglantilar(at) == [f"[{sorgu.UYDU_METNI}]({_beklenen_baglanti(k['lat'], k['lng'])})" for k in e["kartlar"][:3]]
    at.radio(key="soru_adet").set_value("10 bölge").run()                      # kısa kartlar da
    assert not at.exception
    assert _baglantilar(at) == [f"[{sorgu.UYDU_METNI}]({_beklenen_baglanti(k['lat'], k['lng'])})" for k in e["kartlar"][:10]]
    assert denemeler == []


@gercek
@pytest.mark.parametrize("sehir,tur", KOMBO)
def test_ayrintili_csv_son_sutun_baglanti_digerleri_degismez(sehir, tur, gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula(sehir, tur)
    c = sorgu.csv_olustur(e).encode("utf-8-sig").decode("utf-8-sig")
    satirlar = csv_oku(c)[1]
    baslik, veri = satirlar[0], satirlar[1:]
    assert baslik[-2:] == ["gerekce", "uydu_baglantisi"] and len(veri) == len(e["tum_kartlar"])
    assert {len(s) for s in veri} == {len(baslik)}
    merkez = {k["bolge"]: (k["lat"], k["lng"]) for k in e["tum_kartlar"]}
    i = baslik.index("bolge_kodu_h3")
    assert all(s[-1] == _beklenen_baglanti(*merkez[s[i]]) for s in veri)
    assert sorgu.UYDU_METNI not in sorgu.sade_csv_olustur(e) and "google.com" not in sorgu.sade_csv_olustur(e) + sorgu.kml_olustur(e)


@gercek
def test_bos_sonucta_not_ve_baglanti_yok(kayitlar):
    assert sorgu.sorgula("istanbul", "market", ilce_adlari=["Şişli"], rakip_toleransi="dusuk")["sanayi_notu"] is None
    at = _uygulama().run()
    _sec(at, "Market", ["Şişli"], "Az olsun")
    assert sorgu.SANAYI_NOTU not in _metin(at, True) and _baglantilar(at) == []
