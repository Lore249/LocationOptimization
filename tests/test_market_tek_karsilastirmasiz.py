"""Faz 6.4-B: tools/market_tek_sehir.py (karşılaştırmasız şehir modu; market_tek.py dondurulmuştur), --kimliksiz, şehir parametreli rakip notu; bolge_birlestir şehir notu ve etiket adı
geçersiz kılma; endeks_calistir --kimliksiz. Veri tamamen sentetiktir; ad uydurmadır; gerçek dosya yazılmaz (gerçek İstanbul verisi yalnızca okunur)."""
import json
import pathlib
import shutil
import sys

import numpy as np
import pandas as pd
import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
sys.path.insert(0, str(KOK / "tests"))
import bolge_birlestir as bb
import endeks_calistir as ec
import market_tek as mt
import market_tek_sehir as ms
import sehir as sh
import test_market_bicim_inceleme as tmb

CFG = "config/sehirler.json"


def _kur(tmp_path):
    """Sentetik şehir: eski üç biçim endeksi, yerleşim ve biçim inceleme dosyaları HİÇ üretilmez (karşılaştırmasız kip girdisi)."""
    kok = tmb._kur(tmp_path)
    (kok / "models" / "profiller_v2").mkdir(exist_ok=True)
    shutil.copy(KOK / "models/profiller_v2/market.json", kok / "models" / "profiller_v2" / "market.json")
    for p in (kok / "features").glob("endeks_deneme_market_*.parquet"):          # eski biçim endeksleri varsa kaldır (yalnızca bu geçici kökte)
        p.unlink()
    yol = kok / CFG                                                                  # bulunma eki şehir kaydından okunur (uydurma şehir: 'de)
    yapi = json.loads(yol.read_text(encoding="utf-8"))
    yapi["deneme"]["bulunma_eki"] = "'de"
    yol.write_text(json.dumps(yapi, ensure_ascii=False), encoding="utf-8")
    return kok


@pytest.fixture
def kok(tmp_path):
    return _kur(tmp_path)


def _calistir(kok, **kw):
    return ms.calistir("deneme", kok=kok, yapilandirma=str(kok / CFG), histogram_yaz=False, **kw)


def test_karsilastirmasiz_kip_eski_dosyalar_olmadan_calisir_ve_acik_kayit_yazar(kok):
    s = _calistir(kok, kimliksiz=True)
    assert s["ozet"]["saglama"]["tuttu"] is True and s["ozet"]["saglama"]["kayitli_s2_yapildi"] is False
    j = json.loads((kok / "models/endeks_ozet_market_tek_deneme.json").read_text(encoding="utf-8"))
    assert j["karsilastirma"] == {"yapildi": False, "gerekce": ms.KARSILASTIRMA_YOK_GEREKCE} and j["meta"]["karsilastirma"] == "yapılmadı"
    assert j["eski_rakip_sifir"] is None and j["meta"]["sehir_adi"] == "Deneme" and "Deneme" in j["meta"]["rakip_notu_metni"]
    assert "İstanbul" not in j["meta"]["rakip_notu_metni"] and j["meta"]["rakip_notu_metni"] in j["meta"]["uyari"]
    r = (kok / "reports/model-faz6-market-tek-deneme.md").read_text(encoding="utf-8")
    assert not (kok / "reports/model-faz5-market-tek.md").exists()                # İstanbul'un varsayılan raporu yoluna yazılmadı
    assert "Karşılaştırma yapılmadı" in r and "ciro" in r.lower()
    assert not any(x in r.lower() for x in ("olasılık", "güven", "doğrulandı", "doğruluk yüzdesi", "model destekli"))
    assert (kok / "features/endeks_market_tek_deneme.parquet").is_file()


def test_kimliksiz_h3_ve_koordinat_yazmaz(kok):
    _calistir(kok, kimliksiz=True)
    ham = (kok / "models/endeks_ozet_market_tek_deneme.json").read_text(encoding="utf-8")
    j = json.loads(ham)

    def anahtarlar(x):
        if isinstance(x, dict):
            for k, v in x.items():
                yield k
                yield from anahtarlar(v)
        elif isinstance(x, list):
            for v in x:
                yield from anahtarlar(v)
    assert not {"h3", "lat", "lng"} & set(anahtarlar(j)) and "hh0" not in ham
    assert "yazılmadı" in j["meta"]["hucre_kimligi"]


def test_karsilastirma_acik_degilse_eksik_dosya_sessizce_atlanmaz(kok, capsys):
    with pytest.raises(FileNotFoundError):
        mt.calistir("deneme", kok=kok, yapilandirma=str(kok / CFG), histogram_yaz=False)      # dondurulmuş araç: karşılaştırma girdisi eksikse durur
    assert not (kok / "features/endeks_market_tek_deneme.parquet").exists()
    assert ms.cli(["--sehir", "deneme", "--kok", str(kok), "--yapilandirma", str(kok / CFG)]) == 2          # yeni araç: bayrak açık verilmeden çalışmaz
    assert "--karsilastirma-yok" in capsys.readouterr().out and not (kok / "features/endeks_market_tek_deneme.parquet").exists()
    assert ms.cli(["--sehir", "deneme", "--kok", str(kok), "--yapilandirma", str(kok / CFG), "--karsilastirma-yok", "--kimliksiz"]) == 0
    assert (kok / "features/endeks_market_tek_deneme.parquet").is_file()


def test_varsayilan_rapor_yolu_sehirli_ve_istanbul_raporuna_yazmaz():
    assert mt.yollar("deneme", "/x")["rapor"].name == "model-faz5-market-tek.md"
    assert ms.yollar("deneme", "/x")["rapor"].name == "model-faz6-market-tek-deneme.md"
    assert ms.yollar("deneme", "/x", rapor="reports/ozel.md")["rapor"].name == "ozel.md"


def test_market_tek_dosyasi_dondurulmus_bu_aracta_degismedi():
    """tools/market_tek.py yalnızca git HEAD sürümüdür (ikinci kayıt kodun SHA-256 değerini saklar); karşılaştırmasız mod bu dosyada yoktur."""
    kaynak = (KOK / "tools/market_tek.py").read_text(encoding="utf-8")
    assert "karsilastirma_yok" not in kaynak and "kimliksiz" not in kaynak and "bolge_birlestir" not in kaynak


def test_ikinci_calistirma_ezmez_yeniden_yalniz_kendi_ciktilarini(kok):
    _calistir(kok, kimliksiz=True)
    with pytest.raises(mt.MarketTekHatasi, match="ezilmez"):
        _calistir(kok, kimliksiz=True)
    _calistir(kok, kimliksiz=True, yeniden=True)


def test_rakip_notu_sehir_verisinden_uretilir_istanbul_adi_yok(kok):
    m = pd.read_parquet(sh.marketler_parquet("deneme", sh.VARSAYILAN_OVERTURE_SURUM, kok))
    m = m[m["nokta_turu"] == "magaza"]
    bim, bilinmeyen = int((m["zincir"] == "BİM").sum()), int((m["zincir"] == "bilinmiyor").sum())          # bağımsız sayım
    t = ms.rakip_notu("deneme", kok, yapilandirma=str(kok / CFG))
    assert t == ("Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. "
                 + f"Deneme'de BİM için yalnızca {bim} kayıt var; {bilinmeyen:,}".replace(",", ".") + " mağazanın zinciri bilinmiyor.")
    assert "İstanbul" not in t and t != mt.RAKIP_NOTU


@pytest.mark.skipif(not (KOK / "data/ham/overture").is_dir() or not sh.marketler_parquet("istanbul", sh.VARSAYILAN_OVERTURE_SURUM, KOK).is_file(),
                    reason="gerçek İstanbul market dosyası yok (git dışı)")
def test_istanbul_rakip_notu_dondurulmus_metinle_birebir_ayni():
    assert ms.rakip_notu("istanbul") == mt.RAKIP_NOTU                                 # karar 50 metni İstanbul verisinde değişmedi


# ---------------------------------------------------------------- bolge_birlestir: şehir notu, etiket adı geçersiz kılma
def test_sinirlilik_notu_sehir_gorunur_notu_ya_da_karar51():
    assert bb.sinirlilik_notu_sehir("istanbul") == bb.SINIRLILIK_NOTU
    assert bb.sinirlilik_notu_sehir("sakarya") == sh.uygulama_kaydi("sakarya")["gorunur_not"]


def test_etken_adi_gecersiz_kilma_metro_yalniz_istanbul_varsayilaninda():
    varsayilan = bb.etken_adi("ulasim", "market", {})
    assert "metro" in varsayilan.lower()                                               # İstanbul davranışı değişmedi
    sak = bb.etken_adi("ulasim", "market", sh.uygulama_kaydi("sakarya")["etken_adlari"])
    assert "metro" not in sak.lower() and "otobüs" in sak and sak != varsayilan
    assert bb.etken_adi("ulasim", "market", sh.uygulama_kaydi("istanbul")["etken_adlari"]) == varsayilan


# ---------------------------------------------------------------- endeks_calistir --kimliksiz
def test_endeks_calistir_kimliksiz_yap_h3_ve_koordinati_siler():
    o = {"meta": {"h3": "x", "a": 1}, "ilk": [{"h3": "x", "lat": 1.0, "lng": 2.0, "sira": 1}], "ic": {"lat": 3}}
    k = ec.kimliksiz_yap(o)
    assert k == {"meta": {"a": 1}, "ilk": [{"sira": 1}], "ic": {}}
    assert o["ilk"][0]["h3"] == "x"                                                    # girdi değiştirilmez


# ---------------------------------------------------------------- bulunma eki şehir kaydından (sabit "'da" yok)
def test_bulunma_eki_kayittan_okunur_eksik_ya_da_gecersizse_acik_hata(tmp_path):
    assert sh.bulunma_eki("istanbul") == "'da" and sh.bulunma_eki("sakarya") == "'da"
    kayit = {"ad": "Deneme", "adm1_pcode": "TUR999", "alan_turu": "dikdortgen", "bbox": [30.0, 40.0, 30.1, 40.1], "bbox_kaynagi": "uydurma"}
    yol = tmp_path / "sehirler.json"
    yol.write_text(json.dumps({"deneme": kayit}), encoding="utf-8")
    with pytest.raises(sh.SehirHatasi, match="bulunma_eki"):
        sh.bulunma_eki("deneme", yol=yol)                                            # kayıt eksik: sessiz varsayılan yok
    yol.write_text(json.dumps({"deneme": dict(kayit, bulunma_eki="da")}), encoding="utf-8")
    with pytest.raises(sh.SehirHatasi, match="bulunma_eki"):
        sh.bulunma_eki("deneme", yol=yol)
    yol.write_text(json.dumps({"deneme": dict(kayit, bulunma_eki="'te")}), encoding="utf-8")
    assert sh.bulunma_eki("deneme", yol=yol) == "'te"
    s = {"bim_kayit": 2, "zinciri_bilinmeyen_magaza": 1234}
    assert bb.rakip_notu_metni(s, "Deneme", "'te").endswith("Deneme'te BİM için yalnızca 2 kayıt var; 1.234 mağazanın zinciri bilinmiyor.")
    assert bb.rakip_notu_metni(s, "İstanbul", "'da").endswith("İstanbul'da BİM için yalnızca 2 kayıt var; 1.234 mağazanın zinciri bilinmiyor.")
