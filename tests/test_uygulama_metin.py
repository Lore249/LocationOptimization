"""app/uygulama.py ekran testleri (Streamlit test aracı AppTest; başsız; görev tasks/faz6-sade-arayuz.md). Gerçek katmanlar yoksa atlanır
(data/uygulama/ git dışıdır). Kullanım kaydı testlerde taklit edilir: gerçek data/uygulama/kullanim/ klasörüne yazılmaz.

Bu testler yalnızca ekrandaki METİNLERİ ve ELEMENT yapısını sınar: görsel düzen, renk ayrımı (yalnızca kutu türü: hata, uyarı, başarı, bilgi), harita
karoları, tarayıcıya özgü davranış ve indirilen dosyanın Excel'de açılışı sınanmaz."""
import pathlib
import re
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app import sorgu  # noqa: E402

GERCEK = (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file() and (KOK / "models/geriye_test_market_tek_istanbul.json").is_file()
pytestmark = pytest.mark.skipif(not GERCEK, reason="gerçek bölge katmanları yok (git dışı)")
YASAK = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")
# Varsayılan ekranda (genişleticiler dışında) bulunmaması gereken kökler; küçük harfe Türkçe İ/ı dikkate alınarak çevrilir
JARGON = ("endeks", "spearman", "bootstrap", "h3", "hücre", "temel çizgi", "ağırlık", "özgü", "bileşen", "istasyon", "veri sürümü", "huff", "tohum",
          "sha-256", "ortanca", "yüzdelik", "katsayı", "çözünürlük", "poi", "skor", "kalibre", "kümelen")
SPOR_VAR = (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file() and (KOK / "models/kalite_kontrol_spor_salonu_istanbul.json").is_file()
TURLER = ["Market", "Kafe/Restoran", "Ofis", "Yazılım ofisi"] + (["Spor salonu"] if SPOR_VAR else [])
SPOR_EK = "Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir."
KOD = {"Market": "market", "Kafe/Restoran": "kafe_restoran", "Ofis": "ticari_ofis", "Yazılım ofisi": "yazilim_ofisi", "Spor salonu": "spor_salonu"}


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


def _yaprak(c):
    parcalar = []
    for ad in ("value", "label", "placeholder", "help"):
        v = getattr(c, ad, None)
        if isinstance(v, str) and v:
            parcalar.append(v)
    o = getattr(c, "options", None)
    if o:
        parcalar += [str(x) for x in o]
    return parcalar


def _gez(blok, out, genisletici):
    from streamlit.testing.v1.element_tree import Block
    for c in blok.children.values():
        if type(c).__name__ == "Expander":
            out.append(str(c.label))
            if genisletici:
                _gez(c, out, True)
        elif isinstance(c, Block):
            _gez(c, out, genisletici)
        else:
            out += _yaprak(c)


def _metin(at, genisletici=False):
    """Ana alan ve kenar çubuğundaki bütün metinler (başlık, kutu, düğme etiketi, seçenek). genisletici=False: kapalı bölümlerin içi dahil değil."""
    out = []
    _gez(at.main, out, genisletici)
    _gez(at.sidebar, out, genisletici)
    return "\n".join(out)


def _bolum(at, ad):
    out = []
    for c in at.main.children.values():
        if type(c).__name__ == "Expander" and c.label == ad:
            _gez(c, out, True)
            return "\n".join(out)
    raise AssertionError(f"{ad!r} bölümü yok")


def _kutu(at, tur):
    return "\n".join(e.value for e in getattr(at, tur))


ARALIK_RE = re.compile(r"Varsayımlar değişirse|Varsayımlar değişse de")


def _aralik_say(m):
    return len(ARALIK_RE.findall(m))


def _kucuk(m):
    return sorgu.tr_kucuk(m)


def _sec(at, tur=None, ilceler=None, rakip=None):
    if tur is not None:
        at.radio(key="soru_is_turu").set_value(tur).run()
    if ilceler:
        at.multiselect(key="soru_ilce").set_value(ilceler).run()
    if rakip:
        at.radio(key="soru_rakip").set_value(rakip).run()
    assert not at.exception
    return at


def _karar_metni(no_baslangic):
    t = (KOK / "tasks/kararlar-faz5.md").read_text(encoding="utf-8")
    return t[t.index(no_baslangic):]


def _karar56():
    """Karar 56 görünen metni, ikinci cümlesi karar 58'deki sınama ifadesiyle değiştirilmiş hâlde (karar 58, sade notun ikinci cümlesini değiştirir)
    ve spor salonu ek satırı. Her iki metin de karar dosyasından okunur."""
    bolum56 = _karar_metni("56. **Sade arayüz ve sınırlılık notunun görünen metni")
    satir = next(s for s in bolum56.splitlines() if "**Görünen metin**" in s)
    alintilar = re.findall(r'"([^"]+)"', satir)
    assert len(alintilar) == 2
    bolum58 = _karar_metni("58. **Görünür kaynak satırı")
    yeni = re.search(r'"(Raylı sistem \([^"]+\) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı)"', bolum58).group(1)
    eski = "Gerçek yaya yoğunluğuyla yaptığımız sınamada yeterli uyum çıkmadı"
    assert eski in alintilar[0] and "Marmaray" in yeni
    return alintilar[0].replace(eski, yeni), alintilar[1]


# ---------------------------------------------------------------- açılış ve üç soru
def test_acilista_sonuc_yok_yonlendirme_ve_uc_soru(kayitlar):
    at = _uygulama().run()
    assert not at.exception
    m = _metin(at)
    assert sorgu.YONLENDIRME in _kutu(at, "info")
    assert [r.label for r in at.radio] == ["Ne açmak istiyorsunuz?", "Nerede?", "Çevrede ne kadar rakip olabilir?"]
    assert at.radio(key="soru_is_turu").value is None                             # başlangıçta seçili değil
    assert at.radio(key="soru_sehir").value == "İstanbul"                          # tek şehir seçili gelir
    assert list(at.radio(key="soru_is_turu").options) == TURLER                    # sade adlar; yeni katman kod değişmeden listeye girer
    assert at.radio(key="soru_rakip").value == "Fark etmez"
    assert list(at.radio(key="soru_rakip").options) == ["Fark etmez", "Orta düzeyde olabilir", "Az olsun"]
    assert at.multiselect(key="soru_ilce").label == "İsterseniz ilçe seçin (seçmezseniz bütün İstanbul)"
    assert any("Verisi olmadığı için seçilemeyen ilçe: Silivri." == c.value for c in at.caption)
    assert "Silivri" not in at.multiselect(key="soru_ilce").options
    assert any("Şile (verisi eksik)" == o for o in at.multiselect(key="soru_ilce").options)       # kısmi kapsamlı ilçe işaretli
    assert len(at.header) == 0 and len(at.get("download_button")) == 0 and kayitlar == []        # sonuç yok, kayıt yok
    assert "Sıra" not in m and "Varsayımlar değişirse" not in m


def test_uc_tik_en_fazla_uc_secimle_sonuc_ve_ek_dugme_yok(kayitlar):
    at = _uygulama().run()
    at.radio(key="soru_is_turu").set_value("Market").run()                          # tık 1: yalnızca iş türü yeter
    assert not at.exception and at.header[0].value == "İstanbul'da Market için sıralamada ilk 3 bölge"
    assert kayitlar == ["market"] and len(at.button) == 0                           # "Göster" düğmesi yok
    ilk = _metin(at)
    at.multiselect(key="soru_ilce").set_value(["Şile"]).run()                       # tık 2: ilçe
    assert not at.exception and "Yalnızca şu ilçelere bakıldı: Şile." in _metin(at) and _metin(at) != ilk
    at.radio(key="soru_rakip").set_value("Az olsun").run()                          # tık 3: rakip
    assert not at.exception and len(at.button) == 0
    assert at.header[0].value == "İstanbul'da Market için sıralamada ilk 3 bölge"
    assert _aralik_say(_metin(at)) == 3


# ---------------------------------------------------------------- jargon yok
def _jargon_bul(m):
    k = _kucuk(m)
    return [x for x in JARGON if x in k]


SENARYOLAR = [("ilcesiz", None, None), ("sile", ["Şile"], None), ("esenyurt_pendik_az", ["Esenyurt", "Pendik"], "Az olsun")]


@pytest.mark.parametrize("tur", TURLER)
@pytest.mark.parametrize("ad,ilceler,rakip", SENARYOLAR, ids=[s[0] for s in SENARYOLAR])
def test_varsayilan_ekranda_jargon_yok(kayitlar, tur, ad, ilceler, rakip):
    at = _uygulama().run()
    _sec(at, tur)
    if ilceler:
        _sec(at, ilceler=ilceler)
    if rakip and any(r.key == "soru_rakip" for r in at.radio):                        # rakip sorusu yalnızca rakip bileşeni olan iş türünde var
        _sec(at, rakip=rakip)
    m = _metin(at)
    assert _aralik_say(m) == 3                                                      # sonuç gerçekten çizildi
    assert _jargon_bul(m) == [], (tur, ad, _jargon_bul(m))
    assert [x for x in YASAK if x in _kucuk(_metin(at, True))] == []                 # yasak ifade: genişleticiler dahil ekranın tamamı


def test_jargon_yok_daha_fazla_bolge_ve_diger_bolgeler_acikken(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market")
    at.radio(key="soru_adet").set_value("20 bölge").run()
    at.checkbox(key="harita_diger").set_value(True).run()
    assert not at.exception and _jargon_bul(_metin(at)) == []


def test_jargon_yok_bos_sonuc(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market", ["Şişli"], "Az olsun")                                       # rakip süzgeci bütün bölgeleri eler: boş sonuç
    m = _metin(at)
    assert sorgu.HATA_BOS in _kutu(at, "warning") and "Ne yapabilirsiniz:" in sorgu.HATA_BOS
    assert "Sonuçların sağlamlığı: Zayıf" in _kutu(at, "error") and sorgu.SADE_NOT in _kutu(at, "warning")      # boşta da kalite kutusu ve sade not
    assert len(at.get("download_button")) == 0 and "Haritada" not in m
    assert kayitlar == ["market", "market"]                                          # yalnızca önceki iki sonuçlu seçim; boş sonuç kaydedilmez
    assert _jargon_bul(m) == []
    assert "Rakip toleransı seçilen bütün bölgeleri eledi" in _bolum(at, "Teknik ayrıntılar")


def test_hata_kalite_dosyasi_okunamiyor_sonuc_yok_duz_mesaj(kayitlar, monkeypatch):
    monkeypatch.setattr(sorgu, "kalite_etiketi", lambda *a, **k: (_ for _ in ()).throw(sorgu.KaliteHatasi("sonuç dosyası yok (deneme)")))
    at = _uygulama().run()
    _sec(at, "Market")
    assert _kutu(at, "error") == sorgu.HATA_DOSYA and "Ne yapabilirsiniz:" in sorgu.HATA_DOSYA
    assert _jargon_bul(_metin(at)) == [] and "Haritada" not in _metin(at) and len(at.get("download_button")) == 0 and kayitlar == []
    assert "sonuç dosyası yok (deneme)" in _bolum(at, "Teknik ayrıntılar") and "sonuç dosyası yok (deneme)" not in _metin(at)


def test_hata_uc_maddeden_biri_eksik_sonuc_gosterilmez(kayitlar, monkeypatch):
    monkeypatch.setattr(sorgu, "ucmadde_denetle", lambda e: (_ for _ in ()).throw(sorgu.EksikMaddeHatasi("kapsam bilgisi eksik")))
    at = _uygulama().run()
    _sec(at, "Ofis")
    assert _kutu(at, "error") == sorgu.HATA_DOSYA and "Varsayımlar değişirse" not in _metin(at) and len(at.get("download_button")) == 0


def test_hata_katman_yok_veriler_hazir_degil(kayitlar, monkeypatch):
    gercek_katman = sorgu.katman_yukle

    def katman_yok(sehir, is_turu, kok=None):
        if is_turu == "kafe_restoran":
            raise sorgu.VeriYokHatasi("Kafe/Restoran katmanı okunamadı: deneme")
        return gercek_katman(sehir, is_turu, kok)
    monkeypatch.setattr(sorgu, "katman_yukle", katman_yok)
    at = _uygulama().run()
    _sec(at, "Kafe/Restoran")
    assert _kutu(at, "error") == sorgu.HATA_VERI_YOK and "Ne yapabilirsiniz: başka bir iş türü seçin;" in sorgu.HATA_VERI_YOK
    assert _jargon_bul(_metin(at)) == [] and len(at.get("download_button")) == 0


def test_yerel_olmayan_calistirmada_duz_mesaj_ve_sonuc_yok(monkeypatch):
    import streamlit
    gercek_get = streamlit.get_option
    monkeypatch.setattr(streamlit, "get_option", lambda k: None if k == "server.address" else (True if k == "browser.gatherUsageStats" else gercek_get(k)))
    monkeypatch.setattr(sorgu, "kullanim_kaydet", lambda *a, **k: pytest.fail("yazılmamalı"))
    at = _uygulama().run()
    assert not at.exception
    hata = _kutu(at, "error")
    assert hata == sorgu.HATA_KLASOR and sorgu.BASLATMA_KOMUTU in hata and "Ne yapabilirsiniz:" in hata
    teknik = _bolum(at, "Teknik ayrıntılar")
    assert "localhost" in teknik and "istatistiği" in teknik                         # teknik metin kapalı bölümde
    m = _metin(at)
    assert "localhost" not in m and "Sıra" not in m and len(at.get("download_button")) == 0 and len(at.radio) == 0
    assert _jargon_bul(m.replace(sorgu.BASLATMA_KOMUTU, "")) == []                    # istisna: yalnızca başlatma komutunun yolu


# ---------------------------------------------------------------- üç madde ve kalite etiketi
@pytest.mark.parametrize("tur", TURLER)
@pytest.mark.parametrize("ad,ilceler,rakip", SENARYOLAR[:2], ids=[s[0] for s in SENARYOLAR[:2]])
def test_uc_madde_her_sonuc_ekraninda_gorunur(kayitlar, tur, ad, ilceler, rakip):
    at = _uygulama().run()
    _sec(at, tur)
    if ilceler:
        _sec(at, ilceler=ilceler)
    m = _metin(at)                                                                    # genişleticiler dışında
    assert _aralik_say(m) == 3                                                        # 1) sıra aralığı: her kartta
    assert ("verisi tam." in m) or ("verisi eksik: yaklaşık %" in m)                  # 2) kapsam satırı ya da uyarısı
    duzey = "Zayıf" if tur in ("Market", "Spor salonu") else "Sınırlı"
    assert f"Sonuçların sağlamlığı: {duzey}" in m                                     # 3) kalite etiketi ve düzey adı
    if ilceler == ["Şile"]:
        assert "Bu ilçenin verisi eksik: yaklaşık %" in m and "kapsanıyor. Buradaki sıralama eksik veriye dayanır." in m
        assert "Şile ilçesinin verisi eksik" in _kutu(at, "warning")                  # ekran düzeyinde uyarı
    else:
        assert "Gösterilen bölgelerin verisi tam." in _kutu(at, "info")


def test_kalite_kutusu_turu_ve_aciklamalari_gercek_dosyalarla(kayitlar):
    at = _uygulama().run()
    for tur in TURLER:
        _sec(at, tur)
        if tur in ("Market", "Spor salonu"):
            assert "Sonuçların sağlamlığı: Zayıf" in _kutu(at, "error") and "temkinli" in _kutu(at, "error")        # kırmızı kutu
            assert "Sonuçların sağlamlığı" not in _kutu(at, "warning")
        else:
            assert "Sonuçların sağlamlığı: Sınırlı" in _kutu(at, "warning") and "Kaba bir ön eleme olarak kullanın." in _kutu(at, "warning")
            assert "yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı" in _kutu(at, "warning")
            assert "Sonuçların sağlamlığı" not in _kutu(at, "error")                   # Zayıf'tan görsel olarak ayrı (hata değil uyarı kutusu)
    _sec(at, "Market")
    assert "yalnızca nüfusa bakmak ya da yalnızca iş yeri sayısına bakmak kadar bile iyi sonuç vermedi" in _kutu(at, "error")
    if SPOR_VAR:
        _sec(at, "Spor salonu")
        assert ("Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın en az 13'ü spor salonu değil gibi görünüyor. "
                "Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir.") in _kutu(at, "error")


# ---------------------------------------------------------------- sınırlılık notları
def test_sade_not_karar56_ile_ayni_tam_metin_yalnizca_ayrintilarda(kayitlar):
    sade, spor_ek = _karar56()
    assert sade == sorgu.SADE_NOT and spor_ek == sorgu.SADE_NOT_NUFUS
    at = _uygulama().run()
    for tur in TURLER:
        _sec(at, tur)
        assert sade in _kutu(at, "warning")                                           # her sonuçta görünür
        gorunen, ayrinti = _metin(at), _bolum(at, "Ayrıntılar ve sınırlılıklar")
        assert sorgu.SINIRLILIK_NOTU not in gorunen and sorgu.SINIRLILIK_NOTU in ayrinti      # karar 51 tam metni yalnızca kapalı bölümde, aynen
        assert sorgu.KARAR39_NOTU in ayrinti and "Kira ve bütçe bilgisi içermez" in ayrinti and sorgu.ARALIK_NOTU in ayrinti
        assert "WP00839" in ayrinti and "Overture Maps Foundation" in ayrinti and "© OpenStreetMap contributors" in gorunen   # OSM atfı görünür kalır
        spor = tur == "Spor salonu"
        assert (spor_ek in gorunen) == spor and (SPOR_EK in gorunen) == spor
        assert (f"{tur} bu teste girmedi." in ayrinti) == spor
        assert ("75 kayıt var" in ayrinti) == (tur == "Market")                         # karar 50 market rakip notu yalnızca markette, kapalı bölümde
        assert "75 kayıt var" not in gorunen
    assert SPOR_EK not in sade


def test_teknik_ayrintilar_icerigi_kapali_bolumde(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market")
    t = _bolum(at, "Teknik ayrıntılar")
    for parca in ("Aday hücre:", "Spearman katsayısı:", "Huff yöntemi:", "Tohum:", "Temel çizgi:", "Varsayılan ağırlıklar (kalibre edilmedi)",
                  "0,0797", "Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi.", "Veri sürümü", "Bölge endeksi:",
                  "Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.", "Neden önerildi",
                  "Genel olarak yüksek olması skoru artırır."):
        assert parca in t, parca
    assert t.count("Yüzde ya da başarı puanı değildir") == 3                            # üç kart için
    # kapalı bölümler genişletici olarak var ve varsayılan ekranda yalnızca etiketleri görünür
    assert [e.label for e in at.expander] == ["Ayrıntılar ve sınırlılıklar", "Teknik ayrıntılar"]
    assert all(not e.proto.expanded for e in at.expander)


@pytest.mark.parametrize("tur", [t for t in TURLER])
def test_agirlik_satirlari_yonu_profildeki_isaretle_ayni(kayitlar, tur):
    """Teknik ayrıntılardaki ağırlık satırlarının yönü, profildeki işaretin tools/bolge_birlestir.py YON_AD karşılığıdır
    (kümelenme yüksek olması skoru artırır; rakip sayısı düşük olması artırır)."""
    import json
    bb = sorgu.bb
    kod = KOD[tur]
    meta = json.loads((KOK / f"data/uygulama/istanbul/bolge_{kod}_meta.json").read_text(encoding="utf-8"))
    at = _uygulama().run()
    _sec(at, tur)
    satirlar = [s for s in _bolum(at, "Teknik ayrıntılar").splitlines() if re.match(r"^- .*: \d,\d\d \(", s)]
    assert len(satirlar) == len(meta["bilesenler"])
    for b, s in zip(meta["bilesenler"], satirlar):
        assert s.startswith(f"- {sorgu.gosterim_adi(b['ad'], b['sade_ad'], kod)}: "), s
        assert s.endswith(f"({bb.YON_AD[b['isaret']]} olması skoru artırır)"), (b["ad"], b["isaret"], s)
    if kod not in ("market", "spor_salonu"):
        assert any(b["isaret"] == "kumelesme" for b in meta["bilesenler"]) and not any("düşük olması skoru artırır" in s for s in satirlar)


# ---------------------------------------------------------------- kartlar, daha fazla bölge, yasak ifade
def test_uc_kart_ekran_verisiyle_ayni_ve_ayni_ilce_kartlari_ayirt_edilir(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market")
    m = _metin(at)
    e = sorgu.sorgula("istanbul", "market")
    assert len(e["kartlar"]) == 3 and len([x for x in at.markdown if x.value.startswith("### ")]) == 3
    for k in e["kartlar"]:
        assert f"### {k['baslik']}" in m and k["harita_cumlesi"] in m and k["gerekce"] in m and k["rakip_cumlesi"] in m
        assert all(s in m for s in k["sira_cumleleri"])
        assert re.fullmatch(r"Genel sıralamada \d+\. (Varsayımlar değişirse \d+\.-\d+\. arasında oynar|Varsayımlar değişse de sırası değişmiyor)\.", k["sira_cumleleri"][0])
    basliklar = [k["baslik"] for k in e["kartlar"]]
    assert basliklar[0].startswith("1. ") and basliklar[1].startswith("2. ")           # aynı ilçe iki kartta olsa da numara ve harita satırı ayırır
    assert [k["harita_cumlesi"] for k in e["kartlar"]] == ["Haritada 1 numaralı alan.", "Haritada 2 numaralı alan.", "Haritada 3 numaralı alan."]
    assert m.count("Öne çıkanlar:") == 3
    assert "Genel sıralamada 1." in m and "Bütün İstanbul'da" not in m                  # süzgeçsiz: şehir sırası satırı yok


def test_suzgecli_sira_cumleleri_ve_rakip_sifir_cumlesi(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market", ["Şile"])
    m = _metin(at)
    e = sorgu.sorgula("istanbul", "market", ilce_adlari=["Şile"])
    k0 = e["kartlar"][0]
    assert "Seçtiğiniz ilçedeki 99 bölge arasında 1. Varsayımlar değişse de sırası değişmiyor." in m
    assert (f"Bütün İstanbul'da 1.731. sırada (2.600 bölge arasında); varsayımlar değişirse {sorgu.tr_sayi(k0['sehir_sira_alt'])}.-"
            f"{sorgu.tr_sayi(k0['sehir_sira_ust'])}. arasında oynar.") in m                        # şehir sırası aralığıyla (düzeltme 2)
    assert "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez)." in m
    assert re.search(r"Bu ilçenin verisi eksik: yaklaşık %\d+'(u|i|ı|ü|si|sı|sü) kapsanıyor", m)
    at.radio(key="soru_rakip").set_value("Az olsun").run()
    assert "Seçimlerinize uyan" in _metin(at) and "Bütün İstanbul'da" in _metin(at)


def test_daha_fazla_bolge_10_ve_20_ve_her_satirda_aralik(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market")
    assert list(at.radio(key="soru_adet").options) == ["3 bölge", "10 bölge", "20 bölge"]
    for adet, secenek in ((10, "10 bölge"), (20, "20 bölge")):
        at.radio(key="soru_adet").set_value(secenek).run()
        assert not at.exception
        m = _metin(at)
        e = sorgu.sorgula("istanbul", "market", ilk=adet)
        assert at.header[0].value == f"İstanbul'da Market için sıralamada ilk {adet} bölge"
        assert len([x for x in at.markdown if x.value.startswith("### ")]) == 3                       # ilk üçü kart
        assert len(re.findall(r"Haritada \d+ numaralı alan\.", m)) == adet                            # numaralı bölge sayısı
        assert _aralik_say(m) == adet                                                                 # her satırda oynama aralığı
        assert all(k["baslik"] in m for k in e["kartlar"])
    assert kayitlar == ["market"]                                                      # bölge sayısını değiştirmek yeni kayıt açmaz


def test_daha_fazla_bolge_secenegi_az_bolge_varken_cikmaz(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market", ["Adalar"])                                                    # Adalar: 9 sıralanan bölge
    assert at.header[0].value == "İstanbul'da Market için sıralamada ilk 3 bölge"
    at.radio(key="soru_adet").set_value("20 bölge").run()
    assert at.header[0].value == "İstanbul'da Market için sıralamada ilk 9 bölge"


def test_yasak_ifade_ekranin_tamaminda_bes_is_turu(kayitlar):
    at = _uygulama().run()
    for tur in TURLER:
        _sec(at, tur)
        k = _kucuk(_metin(at, True))
        assert [x for x in YASAK if x in k] == [], (tur, [x for x in YASAK if x in k])
        assert "doğrulanmamış" in k                                                    # izinli ifade bulunur (karar 51 tam metni)
        assert "ciro" not in k.replace(_kucuk(sorgu.SADE_NOT), "") and "siyasi" not in k
    assert "ciro bilgisi içermez" in _kucuk(sorgu.SADE_NOT)


def test_indirme_dugmeleri_uc_tane_ve_secim_degisince_de_var(kayitlar):
    at = _uygulama().run()
    _sec(at, "Kafe/Restoran")
    assert len(at.get("download_button")) == 3
    etiketler = [d.proto.label for d in at.get("download_button")]
    assert etiketler == ["Özet (sade CSV)", "Ayrıntılı CSV", "KML (Google Earth için)"]
    assert "(2.600 bölge)" in _metin(at)
    _sec(at, ilceler=["Adalar"])
    assert len(at.get("download_button")) == 3 and "(9 bölge)" in _metin(at)


# ---------------------------------------------------------------- kullanım kaydı ve kenar çubuğu
def test_kenar_cubugu_yalniz_kayit_cumlesi_ve_dugme(kayitlar):
    at = _uygulama().run()
    assert [c.value for c in at.sidebar.caption] == ["Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz."]
    assert len(at.sidebar.toggle) == 1 and at.sidebar.toggle[0].label == "Aramaları kaydet" and at.sidebar.toggle[0].value is True
    assert len(at.sidebar.radio) == 0 and len(at.sidebar.selectbox) == 0 and len(at.sidebar.multiselect) == 0


def test_kullanim_kaydi_varsayilan_acik_tekrar_cizimde_cogalmaz_ve_kapatilir(kayitlar):
    at = _uygulama().run()
    assert kayitlar == []                                                              # iş türü seçilmeden sonuç da kayıt da yok
    _sec(at, "Market")
    assert kayitlar == ["market"]
    at.radio(key="soru_rakip").set_value("Orta düzeyde olabilir").run()                # yeni sorgu
    assert kayitlar == ["market", "market"]
    at.run()                                                                           # aynı sorgu yeniden çizildi
    assert kayitlar == ["market", "market"]
    at.toggle(key="kayit_ac").set_value(False)
    at.radio(key="soru_is_turu").set_value("Ofis").run()
    assert kayitlar == ["market", "market"]                                            # kapalıyken yazılmaz
    assert len(at.get("download_button")) == 3


@pytest.mark.skipif(not SPOR_VAR, reason="gerçek spor salonu katmanı yok")
def test_spor_salonu_ekrani_zayif_notlar_ve_rakip_metni(kayitlar):
    at = _uygulama().run()
    _sec(at, "Spor salonu")
    m = _metin(at)
    assert "Sonuçların sağlamlığı: Zayıf" in _kutu(at, "error") and "en az 13'ü spor salonu değil gibi görünüyor" in _kutu(at, "error")           # kırmızı kutu (Market ile aynı düzey)
    assert sorgu.SADE_NOT_NUFUS in m and SPOR_EK in m
    assert re.search(r"Çevrede \(10 dakika yürüme\) veri kaynağında kayıtlı (yaklaşık )?\d+ spor salonu var\.|Çevrede \(10 dakika yürüme\) veri kaynağında kayıtlı rakip yok", m)
    assert "market mağazası" not in _kucuk(m) and "BİM" not in m
    assert "Çevrede ne kadar rakip olabilir?" in m and len(at.radio(key="soru_rakip").options) == 3             # rakip sorusu spor salonunda var
    t = _bolum(at, "Teknik ayrıntılar")
    assert "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı." in t and "makullük testidir" in t and "Yaya akışı testi: henüz sınanmadı." in t
    assert t.count("Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).") == 3
    assert "(düşük olması skoru artırır)" in t and "çevredeki spor salonu sayısı" in t


def test_rakip_sorusu_olmayan_is_turunde_tek_cumle(kayitlar):
    at = _uygulama().run()
    _sec(at, "Kafe/Restoran")
    assert [r.label for r in at.radio if r.key == "soru_rakip"] == []                  # soru gösterilmez
    assert sorgu.RAKIP_SORUSU_YOK in _metin(at) and "Rakip sayısı bu iş türünde hesaba katılmıyor." in _metin(at)
    assert _metin(at).count("Rakip sayısı bu iş türünde hesaba katılmıyor.") == 3


# ---------------------------------------------------------------- düzeltme turu 1 (değerlendirici RED) ve karar 58
SEHIR_SIRA_RE = re.compile(r"Bütün İstanbul'da [\d.]+\. sırada \([\d.]+ bölge arasında\); varsayımlar "
                           r"(değişirse [\d.]+\.-[\d.]+\. arasında oynar|değişse de sırası değişmiyor)\.")


@pytest.mark.parametrize("tur,ilceler,eksik", [("Market", ["Esenyurt", "Pendik"], "Pendik"), ("Kafe/Restoran", ["Şile", "Kadıköy"], "Şile")])
def test_kapsam_satiri_secilen_kismi_ilceyi_uyarir_ve_tam_demez(kayitlar, tur, ilceler, eksik):
    at = _uygulama().run()
    _sec(at, tur, ilceler)
    m = _metin(at)
    assert f"{eksik} ilçesinin verisi eksik: yaklaşık %" in _kutu(at, "warning")           # uyarı kutusu
    assert "Seçilen yerin verisi tam." not in m and "Gösterilen bölgelerin verisi tam." not in m
    assert _aralik_say(m) == 3
    _sec(at, ilceler=["Adalar"])                                                         # gerçekten tam olan seçimde tam cümlesi yazılır
    assert "Seçilen yerin verisi tam." in _kutu(at, "info") and "ilçesinin verisi eksik" not in _kutu(at, "warning")


def test_sehir_sirasi_kartta_ve_kisa_listede_araligiyla(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market", ["Şile"])
    m = _metin(at)
    assert len(re.findall(r"Bütün İstanbul'da", m)) == 3 and len(SEHIR_SIRA_RE.findall(m)) == 3        # 3 kart
    at.radio(key="soru_adet").set_value("20 bölge").run()
    m = _metin(at)
    assert len(re.findall(r"Bütün İstanbul'da", m)) == 20 and len(SEHIR_SIRA_RE.findall(m)) == 20      # kısa liste dahil, hiçbiri aralıksız değil
    assert "Seçtiğiniz ilçedeki 99 bölge arasında" in m
    at.radio(key="soru_rakip").set_value("Az olsun").run()
    m = _metin(at)
    assert "Seçimlerinize uyan" in m and len(re.findall(r"Bütün İstanbul'da", m)) == len(SEHIR_SIRA_RE.findall(m))


def test_okunabilirlik_ekran_metinleri(kayitlar):
    at = _uygulama().run()
    _sec(at, "Market")
    m = _metin(at)
    assert sorgu.bolge_alan_cumlesi() in m and "çevredeki market başına düşen nüfus fazla" in m and "uydudan bakıldığında geceleri çok ışıklı" in m
    assert "buraya gelme payı" not in m
    _sec(at, "Kafe/Restoran")
    k = _metin(at)
    assert "kafe ve restoranların toplandığı bir yer" in k
    assert "Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan" in k


def _atif_bolum_adlari():
    """ATTRIBUTION.md'deki dört veri kaynağı bölümünün (Nüfus, Mekânlar, Gece ışığı, Raylı sistem) ilk sözcükleri."""
    out = []
    for satir in (KOK / "ATTRIBUTION.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## \d+\. (.+?) [—-] ", satir)
        if m and not m.group(1).startswith("Yazılım"):
            out.append(m.group(1))
    return out


@pytest.mark.parametrize("tur", TURLER)
def test_kaynak_satiri_gorunur_genisletici_disinda_ve_atiflarla_uyumlu(kayitlar, tur):
    adlar = _atif_bolum_adlari()
    assert len(adlar) == 4, adlar
    at = _uygulama().run()
    _sec(at, tur)
    gorunen = _metin(at)                                                                  # genişletici dışı
    satir = sorgu.KAYNAK_SATIRI
    assert satir in [c.value for c in at.caption]                                         # tek satır, caption
    assert gorunen.count("Veri kaynakları:") == 1
    kucuk = _kucuk(satir)
    for ad in adlar:                                                                      # Nüfus, Mekânlar (POI), Gece ışığı, Raylı sistem
        assert _kucuk(" ".join(ad.split(" (")[0].split()[:2])) in kucuk, (ad, satir)
    for kaynak in ("Overture Maps Foundation", "WorldPop", "CC BY 4.0", "NOAA/EOG VIIRS", "İBB Açık Veri", "© OpenStreetMap contributors"):
        assert kaynak in satir
    atif = (KOK / "ATTRIBUTION.md").read_text(encoding="utf-8")
    for kaynak in ("Overture Maps Foundation", "WorldPop", "CC BY 4.0", "Earth Observation Group", "İstanbul Büyükşehir Belediyesi", "NOAA/VIIRS"):
        assert kaynak in atif
    assert _jargon_bul(satir) == [] and [x for x in YASAK if x in _kucuk(satir)] == []
    assert "Overture Maps Foundation" in _bolum(at, "Ayrıntılar ve sınırlılıklar")         # tam atıflar ayrıntıda kalır
    # sade notun altında, indirmeden önce
    assert gorunen.index(sorgu.KAYNAK_SATIRI) > gorunen.index(sorgu.SADE_NOT)


def test_gorunen_metinlerde_gercek_yaya_yogunlugu_gecmez(kayitlar):
    """Karar 58: sınama ifadesi veriye uygun (raylı sistem yolcu sayıları); 'gerçek yaya yoğunluğu' hiçbir görünen metinde kalmaz. Karar 51 tam metni
    ayrıntıda aynen kalır."""
    sade, _ = _karar56()
    assert "Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı" in sade
    assert not re.search(r"(?<![a-zıöüçşğ])tren(?![a-zıöüçşğ])", _kucuk(sade))                    # "tren" tek başına yok; Marmaray adıyla
    at = _uygulama().run()
    for tur in TURLER:
        _sec(at, tur)
        assert "gerçek yaya yoğunluğu" not in _kucuk(_metin(at)), tur                                # ekran (genişletici dışı)
        assert sorgu.SINIRLILIK_NOTU in _bolum(at, "Ayrıntılar ve sınırlılıklar")                   # karar 51 aynen
        assert "gerçek yaya yoğunluğu" not in _kucuk(sorgu.sade_csv_olustur(sorgu.sorgula("istanbul", KOD[tur])))   # sade CSV
    ornek = (KOK / "reports/uygulama-ornekleri.md").read_text(encoding="utf-8")
    varsayilan = re.sub(r"### Kapalı bölümlerde ne var\n.*?(?=\n## |\Z)", "", ornek, flags=re.S)
    assert "gerçek yaya yoğunluğu" not in _kucuk(varsayilan) and "Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar)" in varsayilan
    assert "Veri kaynakları: Overture Maps Foundation" in varsayilan
