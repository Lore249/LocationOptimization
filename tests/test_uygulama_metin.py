"""app/uygulama.py ekran testleri (Streamlit test aracı AppTest; başsız). Gerçek katmanlar yoksa atlanır (data/uygulama/ git dışıdır).
Kullanım kaydı testlerde taklit edilir: gerçek data/uygulama/kullanim/ klasörüne yazılmaz."""
import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app import sorgu  # noqa: E402

GERCEK = (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file() and (KOK / "models/geriye_test_market_tek_istanbul.json").is_file()
pytestmark = pytest.mark.skipif(not GERCEK, reason="gerçek bölge katmanları yok (git dışı)")
YASAK = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")
ARALIK = "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."


@pytest.fixture
def kayitlar(monkeypatch):
    """Kullanım kaydı taklit edilir; sunucu ayarı proje kökünden çalıştırılmış gibi sabitlenir (adres localhost, istatistik kapalı)."""
    import streamlit
    gercek_get = streamlit.get_option
    monkeypatch.setattr(streamlit, "get_option", lambda k: {"server.address": "localhost", "browser.gatherUsageStats": False}[k]
                        if k in ("server.address", "browser.gatherUsageStats") else gercek_get(k))
    cagrilar = []
    monkeypatch.setattr(sorgu, "kullanim_kaydet", lambda ekran, *a, **k: cagrilar.append(ekran["is_turu"]))
    return cagrilar


def _uygulama():
    from streamlit.testing.v1 import AppTest
    return AppTest.from_file(str(KOK / "app/uygulama.py"), default_timeout=90)


def _metinler(at):
    out = []
    for grup in (at.markdown, at.caption, at.error, at.warning, at.info, at.success, at.title, at.subheader, at.header, at.text):
        out += [e.value for e in grup]
    out += [e.label for e in at.expander] + [e.label for e in at.selectbox] + [e.label for e in at.multiselect] + [e.label for e in at.radio]
    return "\n".join(out)


def _agirlik_satirlari(at):
    return [m.value for m in next(e for e in at.expander if e.label == "Ağırlıklar").markdown]


def _kutu(at, tur):
    return "\n".join(e.value for e in getattr(at, tur))


def test_acilir_ve_uc_madde_market_zayif(kayitlar):
    at = _uygulama().run()
    assert not at.exception
    m = _metinler(at)
    # 1) sıra aralığı kartı, 2) kapsam bilgisi, 3) kalite etiketi
    assert m.count(ARALIK) == 4 and m.count("Neden önerildi") == 3
    assert "Sıra 1 (ağırlıklar değişince" in m
    assert "Kapsam" in "\n".join(e.value for e in at.info) + "\n".join(e.value for e in at.warning)
    assert "İş türü kalite etiketi: Zayıf" in _kutu(at, "error")          # Market: Zayıf, kırmızı kutu
    assert "yalnızca nüfus ve yalnızca toplam mekân (POI) sayısı" in _kutu(at, "error")
    assert "Spearman" in m and "0,0797" in m and "Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi." in m
    # notlar
    assert sorgu.SINIRLILIK_NOTU in _kutu(at, "warning")
    assert sorgu.KARAR39_NOTU in m and "Kira ve bütçe bilgisi içermez" in m and "Veri sürümü" in m and "WP00839" in m
    assert "© OpenStreetMap contributors" in m and "Varsayılan ağırlıklar" in m
    assert "75 kayıt var" in _kutu(at, "info")                              # market rakip notu (karar 50)
    assert len(at.sidebar.selectbox) == 2 and at.sidebar.toggle[0].value is True
    secenekler = list(at.sidebar.selectbox[1].options)       # ilk dördü sabit sırada; spor salonu katmanı varsa beşinci olarak girer
    assert secenekler[:4] == ["Market", "Kafe-restoran", "Ticari ofis", "Yazılım ofisi"] and secenekler[4:] in ([], ["Spor salonu"])


@pytest.mark.parametrize("tur", ["Kafe-restoran", "Ticari ofis", "Yazılım ofisi"])
def test_diger_uc_is_turu_sinirli(kayitlar, tur):
    at = _uygulama().run()
    at.sidebar.selectbox[1].set_value(tur).run()
    assert not at.exception
    assert "İş türü kalite etiketi: Sınırlı" in _kutu(at, "warning")
    assert "İş türü kalite etiketi" not in _kutu(at, "error")                 # Zayıf'tan görsel olarak ayrı (error değil warning)
    assert "ayırt edilemedi" in _kutu(at, "warning")
    assert sorgu.SINIRLILIK_NOTU in _kutu(at, "warning")
    m = _metinler(at)
    assert "Rakip: uygulanmaz" in m and "Rakip toleransı bu iş türünde uygulanmaz" in m
    assert at.sidebar.radio == [] or len(at.sidebar.radio) == 0               # rakip toleransı seçeneği yok


def test_ilce_suzgeci_sile_ve_kismi_kapsam_uyarisi(kayitlar):
    at = _uygulama().run()
    at.sidebar.multiselect[0].set_value(["Şile"]).run()
    assert not at.exception
    m = _metinler(at)
    assert "Sıra 1 (99 bölge içinde; ağırlıklar değişince 1-1)" in m
    assert "Şehir genelinde sıra 1.731 (2.600 bölge içinde" in m
    uy = _kutu(at, "warning")
    assert "kısmi kapsam (kapsama oranı %29,5" in uy and "Kapsam uyarısı" in uy
    assert "Silivri" not in at.sidebar.multiselect[0].options                  # hiç kapsanmayan ilçe seçilemez
    assert any("Silivri" in c.value for c in at.sidebar.caption)


def test_rakip_toleransi_dusuk_eleneni_yazar(kayitlar):
    at = _uygulama().run()
    at.sidebar.radio[0].set_value("dusuk").run()
    assert not at.exception
    m = _metinler(at)
    assert "630 bölge listelenmedi" in m and "bölge içinde" in m and "Şehir genelinde sıra" in m


def test_yasak_ifade_ekranda_yok_dort_is_turu(kayitlar):
    for tur in ["Market", "Kafe-restoran", "Ticari ofis", "Yazılım ofisi"]:
        at = _uygulama().run()
        at.sidebar.selectbox[1].set_value(tur).run()
        assert not at.exception
        k = _metinler(at).replace("İ", "i").replace("I", "ı").lower()
        assert not [x for x in YASAK if x in k], (tur, [x for x in YASAK if x in k])
        assert "doğrulanmamış" in k                                         # izinli ifade bulunur
        assert "ciro" not in k and "siyasi" not in k


def test_kalite_bozuksa_sonuc_gosterilmez(kayitlar, monkeypatch):
    def hata(*a, **k):
        raise sorgu.KaliteHatasi("sonuç dosyası yok (deneme)")
    monkeypatch.setattr(sorgu, "kalite_etiketi", hata)
    at = _uygulama().run()
    assert not at.exception
    assert "Sonuç gösterilemiyor" in _kutu(at, "error")
    assert "Sıra 1" not in _metinler(at) and len(at.get("download_button")) == 0


def test_kullanim_kaydi_varsayilan_acik_tekrar_cizimde_cogalmaz_ve_kapatilir(kayitlar):
    at = _uygulama().run()
    assert kayitlar == ["market"]
    at.sidebar.radio[0].set_value("orta").run()                                # yeni sorgu
    assert kayitlar == ["market", "market"]
    at.run()                                                                   # aynı sorgu yeniden çizildi
    assert kayitlar == ["market", "market"]
    at.sidebar.toggle[0].set_value(False)
    at.sidebar.selectbox[1].set_value("Ticari ofis").run()
    assert kayitlar == ["market", "market"]                                    # kapalıyken yazılmaz
    assert len(at.get("download_button")) == 2                                 # CSV ve KML


@pytest.mark.parametrize("tur,kod", [("Market", "market"), ("Kafe-restoran", "kafe_restoran"), ("Ticari ofis", "ticari_ofis"),
                                      ("Yazılım ofisi", "yazilim_ofisi")])
def test_agirlik_satirlari_yonu_profildeki_isaretle_ayni(kayitlar, tur, kod):
    """Ekrandaki 'Ağırlıklar' bölümünün her satırının yönü, profildeki işaretin tools/bolge_birlestir.py YON_AD karşılığıdır
    (kümelenme yüksek olması skoru artırır; rakip sayısı düşük olması artırır)."""
    import json
    bb = sorgu.bb
    meta = json.loads((KOK / f"data/uygulama/istanbul/bolge_{kod}_meta.json").read_text(encoding="utf-8"))
    at = _uygulama().run()
    at.sidebar.selectbox[1].set_value(tur).run()
    assert not at.exception
    satirlar = _agirlik_satirlari(at)
    assert len(satirlar) == len(meta["bilesenler"])
    for b, s in zip(meta["bilesenler"], satirlar):
        beklenen_yon = bb.YON_AD[b["isaret"]]
        assert s.startswith(f"- {sorgu.gosterim_adi(b['ad'], b['sade_ad'])}: "), s
        assert s.endswith(f"({beklenen_yon} olması skoru artırır)"), (b["ad"], b["isaret"], s)
    if kod != "market":                                                       # kümelenme bileşeni: yüksek olması artırır
        assert any(b["isaret"] == "kumelesme" for b in meta["bilesenler"])
        assert not any("düşük olması skoru artırır" in s for s in satirlar)


def test_sade_metin_skor_notu_terimler_ve_etken_cumleleri(kayitlar):
    at = _uygulama().run()
    at.sidebar.selectbox[1].set_value("Kafe-restoran").run()
    m = _metinler(at)
    assert m.count("Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.") == 3
    assert "Terimler" in [e.label for e in at.expander] and "Spearman katsayısı: iki sıralamanın benzerliği" in m
    assert "Genel olarak yüksek olması skoru artırır." in m and "(yüksek olması skoru artırır)" in m   # ikincisi Ağırlıklar bölümünde
    assert "düşük düzeyde (yüksek olması" not in m and "orta düzeyde (yüksek olması" not in m
    assert " seed " not in m and "Huff beklenen çekim" not in m


def test_yerel_olmayan_calistirmada_uyari_ve_sonuc_yok(monkeypatch):
    import streamlit
    gercek_get = streamlit.get_option
    monkeypatch.setattr(streamlit, "get_option", lambda k: None if k == "server.address" else (True if k == "browser.gatherUsageStats" else gercek_get(k)))
    monkeypatch.setattr(sorgu, "kullanim_kaydet", lambda *a, **k: pytest.fail("yazılmamalı"))
    at = _uygulama().run()
    assert not at.exception
    hata = _kutu(at, "error")
    assert "localhost" in hata and sorgu.BASLATMA_KOMUTU in hata and "istatistiği" in hata
    assert "Sıra 1" not in _metinler(at) and len(at.get("download_button")) == 0 and len(at.sidebar.selectbox) == 0


SPOR_VAR = (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file() and (KOK / "models/kalite_kontrol_spor_salonu_istanbul.json").is_file()


@pytest.mark.skipif(not SPOR_VAR, reason="gerçek spor salonu katmanı yok")
def test_spor_salonu_ekrani_zayif_notlar_ve_rakip_metni(kayitlar):
    at = _uygulama().run()
    at.sidebar.selectbox[1].set_value("Spor salonu").run()
    assert not at.exception
    m = _metinler(at)
    assert "İş türü kalite etiketi: Zayıf" in _kutu(at, "error")                          # kırmızı kutu (Market ile aynı düzey)
    assert "(en çok 37/50)" in _kutu(at, "error")
    assert "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı." in m and "makullük testidir" in m
    assert "Yaya akışı testi: henüz sınanmadı." in m
    assert m.count("Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).") == 3
    assert "1'e yakınsa iki sıralama neredeyse aynıdır" in m
    assert "Spor salonu bu teste girmedi." in _kutu(at, "warning") and sorgu.SINIRLILIK_NOTU in _kutu(at, "warning")
    assert "Rakip: veri kaynağında kayıtlı spor salonu" in m or "Rakip: veri kaynağında kayıtlı rakip yok" in m
    assert "çevredeki spor salonu sayısı" in "\n".join(_agirlik_satirlari(at)) and "(düşük olması skoru artırır)" in "\n".join(_agirlik_satirlari(at))
    assert "BİM" not in _kutu(at, "info") and "market mağazası" not in m
    assert len(at.sidebar.radio) == 1                                                       # rakip toleransı spor salonunda uygulanır
    k = m.replace("İ", "i").replace("I", "ı").lower()
    assert not [x for x in YASAK if x in k] and "ciro" not in k
