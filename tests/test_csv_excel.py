"""Karar 63: ayrıntılı CSV Türkçe Excel biçimi (';' ayraç, virgüllü ondalık, tek hücreli not satırları). Gerçek katmanlar yoksa atlanır; uydurma veri
testi her zaman çalışır. Gerçek Excel'de açılış sınanmaz."""
import csv
import io

import pytest

import test_sorgu as ts
from test_sorgu import _etken_sozlugu, csv_oku  # noqa: F401
from app import sorgu

bb = sorgu.bb
KOK = ts.KOK
SEHIRLER = ("istanbul", "sakarya")
TURLER = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi", "spor_salonu")
gercek = pytest.mark.skipif(not all((KOK / f"data/uygulama/{s}/bolge_{t}_meta.json").is_file() for s in SEHIRLER for t in TURLER),
                            reason="gerçek bölge katmanları yok (git dışı)")
ONDALIK = ("bolge_endeksi_0_100", "enlem", "boylam")


def _sayi(h):
    assert "." not in h and h.count(",") == 1, h
    return float(h.replace(",", "."))


def _bicim_denetle(e):
    """Ayraç, tek hücreli notlar, sütun sayısı, formül gibi başlayan hücre, BOM. Dönüş: (ham metin, başlık, veri)."""
    c = sorgu.csv_olustur(e)
    notlar, satirlar = csv_oku(c)                                     # her not tek hücre ve dosyanın başında
    assert notlar == sorgu.dis_aktarim_notlari(e)                     # not metinleri aynen
    assert all("\n" not in n and "\r" not in n for n in notlar) and "\r" not in c
    baslik, veri = satirlar[0], satirlar[1:]
    assert c.split("\n")[len(notlar)] == ";".join(baslik)             # ayraç ';'
    assert baslik[-2:] == ["gerekce", "uydu_baglantisi"] and {len(s) for s in veri} == {len(baslik)}
    assert len(c.rstrip("\n").split("\n")) == len(notlar) + 1 + len(veri)                  # hücre içinde satır sonu yok
    assert not c.lower().startswith("sep=")
    assert not [h for s in csv.reader(io.StringIO(c), delimiter=";") for h in s if h.startswith(("=", "+", "-", "@"))]
    b = c.encode("utf-8-sig")
    assert b.startswith(b"\xef\xbb\xbf") and b.decode("utf-8-sig") == c
    return c, baslik, veri


@gercek
@pytest.mark.parametrize("tur", TURLER)
@pytest.mark.parametrize("sehir", SEHIRLER)
def test_bicim_ve_degerler_katmanla_ayni(sehir, tur, gizlemeyi_kapat):
    gizlemeyi_kapat()                                                # karar 64: gizli seçimin dosya biçimi de denetlenmeye devam eder
    e = sorgu.sorgula(sehir, tur)
    _, baslik, veri = _bicim_denetle(e)
    kat = bb.katman_oku(sehir, tur)[0].set_index("bolge")
    ix = {a: baslik.index(a) for a in (*ONDALIK, "bolge_kodu_h3", "uydu_baglantisi")}
    assert len(veri) == len(e["tum_kartlar"]) > 0
    for s in veri:
        r = kat.loc[s[ix["bolge_kodu_h3"]]]
        assert _sayi(s[ix["bolge_endeksi_0_100"]]) == round(float(r["skor"]), 2)
        lat, lng = _sayi(s[ix["enlem"]]), _sayi(s[ix["boylam"]])
        assert (lat, lng) == (round(float(r["lat"]), 6), round(float(r["lng"]), 6))
        assert f"&center={r['lat']:.6f},{r['lng']:.6f}&" in s[ix["uydu_baglantisi"]]


def test_uydurma_veride_noktali_virgullu_ve_tirnakli_not_tek_hucre(tmp_path):
    kok = ts._uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", kok=kok)
    e["ozel_notlar"] = ['uydurma; noktalı virgül', 'uydurma "tırnaklı" not', "uydurma, virgüllü not"]
    c, baslik, veri = _bicim_denetle(e)
    assert '"# uydurma; noktalı virgül"' in c.split("\n") and '"# uydurma ""tırnaklı"" not"' in c.split("\n")
    assert "# uydurma, virgüllü not" in c.split("\n")
    for a in ONDALIK:
        assert all(_sayi(s[baslik.index(a)]) is not None for s in veri)


def test_virgullu_sayi_basamak_ve_tam_deger():
    assert sorgu._virgullu_sayi(100, 2) == "100,0" and sorgu._virgullu_sayi(99.885, 2) == str(round(99.885, 2)).replace(".", ",")
    assert sorgu._virgullu_sayi(40.71989512, 6) == "40,719895"


def test_uygulama_indirmesi_bomlu():
    assert 'sorgu.csv_olustur(ekran).encode("utf-8-sig")' in (KOK / "app/uygulama.py").read_text(encoding="utf-8")
