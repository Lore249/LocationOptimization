"""Faz 6.4-C: Sakarya ekranı ve şehir başına uygulama kaydı testleri. Gerçek Sakarya katmanları yoksa (git dışı) atlanır; uydurma testler
yalnızca uydurma ad ve veri kullanır. Kullanım kaydı taklit edilir ya da yönlendirilir (karar 57): gerçek data/uygulama/kullanim/ klasörüne yazılmaz.

Kapsam: sorgu düzeyinde etiket, not, CSV ve KML metinleri; AppTest ile başsız ekran metinleri. Kapsam DIŞI: görsel düzen, harita karoları,
tarayıcı ve Excel davranışı."""
import csv
import io
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
sys.path.insert(0, str(KOK / "tools"))
from app import sorgu  # noqa: E402
import sehir as sh  # noqa: E402
from test_sorgu import csv_metni  # noqa: E402
from test_sakarya_gizleme import GIZLI_METIN, gizli_ekran_denetle  # noqa: E402

bb = sorgu.bb
SAKARYA = (KOK / "data/uygulama/sakarya/bolge_market_meta.json").is_file() and (KOK / "models/poi_kapsam_sakarya.json").is_file()
gercek = pytest.mark.skipif(not SAKARYA, reason="gerçek Sakarya bölge katmanı yok (git dışı)")
TURLER = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi", "spor_salonu")
DORT = TURLER[:4]
YASAK_KELIME = ("raylı sistem", "metro", "marmaray", "istasyon", "gerçek yaya yoğunluğu")
IST_SPEARMAN = ("0,939", "0,0797", "0,3926", "0,3642", "0,3524")        # İstanbul sınama sayıları (karar 51); Sakarya metninde geçmez
JARGON = ("endeks", "spearman", "bootstrap", "h3", "hücre", "temel çizgi", "ağırlık", "özgü", "bileşen", "istasyon", "veri sürümü", "huff", "tohum",
          "sha-256", "ortanca", "yüzdelik", "katsayı", "çözünürlük", "poi", "skor", "kalibre", "kümelen")


def _karar_satiri(no, parca):
    t = (KOK / "tasks/kararlar-faz5.md").read_text(encoding="utf-8")
    bolum = t[t.index(f"\n{no}. **"):]
    satir = next(s for s in bolum.splitlines() if parca in s)
    return re.search(r'"([^"]*' + re.escape(parca) + r'[^"]*)"', satir).group(1)


KARAR59 = "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik."
KARAR60 = ("Sakarya'da ne yaya akışı sınaması (saha sayımı yapılmadı) ne de İstanbul modelinin Sakarya'ya aktarım sınaması "
           "(sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı) yapıldı.")


def _kucuk(m):
    return sorgu.tr_kucuk(m)


# ---------------------------------------------------------------- şehir kaydı (config/sehirler.json uygulama bloğu)
def test_karar_dosyasindaki_metinler_kayittakiyle_ayni():
    assert _karar_satiri(59, "Sakarya sonuçları sahada") == KARAR59
    assert _karar_satiri(60, "Sakarya'da ne yaya akışı sınaması") == KARAR60
    k = sh.uygulama_kaydi("sakarya")
    assert k["gorunur_not"] == KARAR59 and k["tek_cumle"] == KARAR60


def test_gercek_kayitlar_acik_durum_yazar():
    ist = sh.uygulama_kaydi("istanbul")
    sak = sh.uygulama_kaydi("sakarya")
    assert ist["yaya_testi"] == "yapildi" and ist["yaya_testi_dosyasi"] == "models/geriye_test_market_tek_istanbul.json"
    assert sak["yaya_testi"] == "yapilamadi" and sak["aktarim_testi"] == "yapilamadi" and sak["referans_sehir"] == "istanbul"
    assert sak["kalite_kontrolu"] == {"spor_salonu": "models/kalite_kontrol_spor_salonu_istanbul.json"}
    assert "ibb" in ist["kaynaklar"] and "ibb" not in sak["kaynaklar"]
    for ad in ("yaya_testi_gerekcesi", "aktarim_testi_gerekcesi", "gorunur_not", "tek_cumle", "poi_kapsam_dosyasi"):
        assert sak[ad]
    assert not any(x in _kucuk(json.dumps(sak, ensure_ascii=False)) for x in ("metro", "marmaray", "raylı", "istasyon"))


def _yapi(tmp_path, uygulama):
    yapi = {"deneme": {"ad": "Deneme", "adm1_pcode": "TUR999", "alan_turu": "dikdortgen", "bbox": [30.0, 40.0, 30.1, 40.1], "bbox_kaynagi": "uydurma"}}
    if uygulama is not None:
        yapi["deneme"]["uygulama"] = uygulama
    yol = tmp_path / "sehirler.json"
    yol.write_text(json.dumps(yapi, ensure_ascii=False), encoding="utf-8")
    return yol


def test_kayit_yok_gecersiz_ya_da_eksikse_acik_hata(tmp_path):
    with pytest.raises(sh.SehirHatasi, match="uygulama"):
        sh.uygulama_kaydi("deneme", yol=_yapi(tmp_path, None))                                  # kayıt yok: sessiz varsayılan yok
    with pytest.raises(sh.SehirHatasi, match="geçersiz"):
        sh.uygulama_kaydi("deneme", yol=_yapi(tmp_path, {"yaya_testi": "belki"}))
    with pytest.raises(sh.SehirHatasi, match="eksik alan"):
        sh.uygulama_kaydi("deneme", yol=_yapi(tmp_path, {"yaya_testi": "yapilamadi"}))
    tam = {"yaya_testi": "yapilamadi", **{a: "x" for a in sh.YAYA_TESTI_YOK_ALANLARI if a != "kaynaklar"}, "kaynaklar": ["overture"]}
    assert sh.uygulama_kaydi("deneme", yol=_yapi(tmp_path, tam))["yaya_testi"] == "yapilamadi"


def test_sorgu_kaydi_yoksa_kalite_hatasi_yapilandirma_dosyasi_yoksa_eski_yol(tmp_path):
    kok = tmp_path / "kok"
    (kok / "config").mkdir(parents=True)
    (kok / "config" / "sehirler.json").write_text(_yapi(tmp_path, None).read_text(encoding="utf-8"), encoding="utf-8")
    with pytest.raises(sorgu.KaliteHatasi, match="şehir kaydı okunamadı"):
        sorgu.sehir_kaydi("deneme", kok)
    assert sorgu.hata_sade(sorgu.KaliteHatasi("x")) == sorgu.HATA_DOSYA                         # ekranda düz hata, sonuç yok
    assert sorgu.sehir_kaydi("deneme", tmp_path / "bos") is None                                # yapılandırma hiç yok: yalnızca uydurma test kökleri


# ---------------------------------------------------------------- kaynak satırı şehir başına
def test_kaynak_satiri_sehre_gore_ibb_yalniz_istanbulda():
    ist = sorgu.kaynak_satiri(sh.uygulama_kaydi("istanbul")["kaynaklar"])
    sak = sorgu.kaynak_satiri(sh.uygulama_kaydi("sakarya")["kaynaklar"])
    assert ist == sorgu.KAYNAK_SATIRI and "İBB" in ist and "İBB" not in sak
    for ad in ("Overture Maps Foundation", "WorldPop", "CC BY 4.0", "VIIRS", "OpenStreetMap contributors"):
        assert ad in sak
    atif = (KOK / "ATTRIBUTION.md").read_text(encoding="utf-8")
    for kaynak in ("Overture Maps Foundation", "WorldPop", "CC BY 4.0", "Earth Observation Group", "İstanbul Büyükşehir Belediyesi"):
        assert kaynak in atif                                                                   # satırdaki adlar ATTRIBUTION.md'de de yazılı
    assert "OpenStreetMap" in atif
    assert not any("İBB" in x or "İstanbul Büyükşehir" in x for x in sorgu.atif_satirlari(sh.uygulama_kaydi("sakarya")["kaynaklar"]))
    assert any("İBB" in x or "İstanbul Büyükşehir" in x for x in sorgu.atif_satirlari(sh.uygulama_kaydi("istanbul")["kaynaklar"]))


# ---------------------------------------------------------------- etiketler
@gercek
@pytest.mark.parametrize("t", TURLER)
def test_sakarya_bes_is_turunun_etiketi(t, gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", t, ilk=3)
    k = e["kalite"]
    if t == "spor_salonu":
        assert k["duzey"] == "Zayıf" and k["baslik"] == "Sonuçların sağlamlığı: Zayıf"
        assert "kontrol İstanbul örneğinde yapıldı" in sorgu.tum_metin(k) or "İstanbul örneğinde yapıldı" in sorgu.tum_metin(k)
        assert "kalite_kontrol_spor_salonu_istanbul" in json.dumps(sh.uygulama_kaydi("sakarya")["kalite_kontrolu"])      # kontrol dosyası kayıtta açık
    else:
        assert k["duzey"] == "Henüz sınanmadı" and k["renk"] == "gri" and k["spearman"] is None
    assert e["yaya_testi_yok"] and e["sehir_adi"] == "Sakarya"
    assert "Spearman" not in sorgu.tum_metin(k).replace("Spearman 0", "") or t == "spor_salonu"       # İstanbul Spearman değeri taşınmaz


@gercek
def test_istanbul_etiketleri_degismedi():
    if not (KOK / "models/geriye_test_market_tek_istanbul.json").is_file():
        pytest.skip("İstanbul sonuç dosyası yok")
    e = sorgu.sorgula("istanbul", "market", ilk=3)
    assert not e["yaya_testi_yok"] and e["kalite"]["duzey"] != "Henüz sınanmadı" and e["notlar"]["sade"] == sorgu.SADE_NOT
    assert e["notlar"]["sinirlilik"] == sorgu.SINIRLILIK_NOTU and "kapsam_eksikligi" not in e["notlar"]


# ---------------------------------------------------------------- karar 59 notu: ekran, CSV, KML; karar 60 tek cümle
@gercek
@pytest.mark.parametrize("t", TURLER)
def test_karar59_notu_ekranda_ve_uc_dosyada(t, gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", t, ilk=10)
    n = e["notlar"]
    assert n["gorunur_not"] == KARAR59 == n["sinirlilik"] and n["tek_cumle"] == KARAR60 == n["sinirlilik_ek"]
    assert n["sade"] == f"{sorgu.SADE_ILK} {KARAR59} {sorgu.SADE_SON}"
    assert n["sade"].startswith("Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Sakarya sonuçları sahada")
    assert n["sade"].endswith("Son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.")
    sade = sorgu.sade_csv_olustur(e)
    ayrinti = csv_metni(sorgu.csv_olustur(e))
    kml = sorgu.kml_olustur(e)
    assert KARAR59 in sade and KARAR59 in ayrinti
    assert KARAR59.replace("'", "&apos;") in kml or KARAR59 in kml
    assert KARAR60 in ayrinti                                                                   # ayrıntılı CSV tek cümleyi de taşır
    assert sorgu.SADE_NOT not in sade and sorgu.SINIRLILIK_NOTU not in ayrinti and sorgu.SINIRLILIK_NOTU not in kml     # İstanbul notu Sakarya çıktısında yok


@gercek
@pytest.mark.parametrize("t", TURLER)
def test_sakarya_gorunen_metin_csv_kml_yasak_kelimesiz(t, gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", t, ilk=20)
    # İstanbul sınama bloğu yalnızca Ayrıntılar bölümünde gösterilir; ekran verisinden çıkarılıp ayrı denetlenir
    sade_ekran = {k: v for k, v in e.items() if k != "notlar"}
    n = {k: v for k, v in e["notlar"].items() if k != "istanbul_sinama"}
    metinler = {"ekran": sorgu.tum_metin(sade_ekran) + "\n" + sorgu.tum_metin(n), "sade_csv": sorgu.sade_csv_olustur(e), "csv": csv_metni(sorgu.csv_olustur(e)),
                "kml": sorgu.kml_olustur(e)}
    for ad, m in metinler.items():
        k = _kucuk(m)
        assert [x for x in YASAK_KELIME if x in k] == [], (t, ad, [x for x in YASAK_KELIME if x in k])
        assert [x for x in IST_SPEARMAN if x in m] == [], (t, ad)
        assert sorgu.yasak_bul(m) == [], (t, ad, sorgu.yasak_bul(m))
        assert "ciro" not in k.replace("ciro bilgisi içermez", "").replace("ciro bilgisi", "") or "ciro bilgisi" in k, (t, ad)
    assert e["notlar"]["istanbul_sinama"]["baslik"] == "İstanbul'da yapılan sınama; Sakarya için geçerli değildir"
    assert e["notlar"]["istanbul_sinama"]["metin"] == sorgu.SINIRLILIK_NOTU


@gercek
def test_kml_gecerli_xml_ve_sade_csv_bolge_sayisi(gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", "market", ilk=3)
    ET.fromstring(sorgu.kml_olustur(e).encode("utf-8"))
    satirlar = list(csv.reader(io.StringIO(sorgu.sade_csv_olustur(e)), delimiter=";"))
    veri = [s for s in satirlar if len(s) == len(sorgu.SADE_CSV_SUTUNLARI) and s[0].isdigit()]
    assert len(veri) == len(e["tum_kartlar"]) and len(veri) > 20


@gercek
def test_sakarya_ilk_3_10_20_bolge_araciyla_ayni(gizlemeyi_kapat):
    """Ekrandaki ilk 3, 10 ve 20 bölge (sıra ve aralık dahil) doğrudan bölge aracının (bolge_birlestir.sorgu) sonucuyla aynıdır."""
    gizlemeyi_kapat()
    for t in ("market", "spor_salonu"):
        kat, den, meta = sorgu.katman_yukle("sakarya", t)
        for n in (3, 10, 20):
            ref = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilk=n)["bolgeler"]
            e = sorgu.sorgula("sakarya", t, ilk=n)
            assert len(e["kartlar"]) == n == len(ref)
            assert [k["bolge"] for k in e["kartlar"]] == [b["bolge"] for b in ref]
            assert [(k["sira"], k["sira_alt"], k["sira_ust"]) for k in e["kartlar"]] == [(b["sira"], b["sira_alt"], b["sira_ust"]) for b in ref]
            assert [k["no"] for k in e["kartlar"]] == list(range(1, n + 1))


@gercek
@pytest.mark.parametrize("t", TURLER)
def test_sakarya_sade_alanlarda_jargon_ve_yasak_ifade_yok(t, gizlemeyi_kapat):
    gizlemeyi_kapat()
    for ilceler in (None, ["Hendek"], ["Adapazarı", "Serdivan"]):
        e = sorgu.sorgula("sakarya", t, ilce_adlari=ilceler, ilk=20)
        metin = [e["baslik"], *e["filtre_sade"], e["kalite"]["baslik"], e["kalite"]["aciklama"], *e["kapsam_sade"], e["notlar"]["sade"],
                 *e["notlar"]["sade_ek"], *e["notlar"]["kapsam_eksikligi"]]
        for k in e["kartlar"]:
            metin += [k["baslik"], k["harita_cumlesi"], k["gerekce"], *k["sira_cumleleri"], k["rakip_cumlesi"], *k["kapsam_uyarilari"]]
        m = "\n".join(metin)
        bulunan = [x for x in JARGON if x in _kucuk(m)]
        # kapsam eksikliği dayanak satırları "hücre" sayısını verir (karar 58 notu: sayılar veri dosyasından); yalnızca o kelimeye izin var
        assert [x for x in bulunan if x != "hücre"] == [], (t, bulunan)
        assert sorgu.yasak_bul(m) == []
        assert all(k["gerekce"].count(".") == 1 for k in e["kartlar"])


@gercek
def test_kapsam_eksikligi_sayilari_dosyadan_okunur_ve_istanbuldan_buyuk(gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", "market", ilk=3)
    satirlar = e["notlar"]["kapsam_eksikligi"]
    d = json.loads((KOK / "models/poi_kapsam_sakarya.json").read_text(encoding="utf-8"))
    assert satirlar[0] == "Bu şehirde kayıtlı mekân verisi İstanbul'dan daha eksik; sonuçlar daha az bilgiye dayanıyor."
    g = d["sakarya"]["genel"]["poi_toplam"]["50"]
    r = d["istanbul"]["genel"]["poi_toplam"]["50"]                                              # beklenen sayılar dosyadan, ayrı hesapla
    bek_s = f"{round(g['kayitsiz_nufuslu_hucre_payi'] * g['nufuslu_hucre']):,}".replace(",", ".")
    bek_n = f"{g['nufuslu_hucre']:,}".replace(",", ".")
    assert f"({bek_s} / {bek_n} hücre)" in satirlar[1]
    assert f"Sakarya %{100 * g['kayitsiz_nufuslu_hucre_payi']:.1f}".replace(".", ",") in satirlar[1]
    assert f"İstanbul %{100 * r['kayitsiz_nufuslu_hucre_payi']:.1f}".replace(".", ",") in satirlar[1]
    assert g["kayitsiz_nufuslu_hucre_payi"] > r["kayitsiz_nufuslu_hucre_payi"]
    assert sh.uygulama_kaydi("sakarya")["poi_kapsam_dosyasi"] == "models/poi_kapsam_sakarya.json"      # sayı kaynağı kayıtta


@gercek
def test_sakarya_rakip_notu_sakarya_sayilariyla_ve_istanbul_metni_degismedi(gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", "market", ilk=3)
    assert e["rakip_notu"] and "Sakarya" in e["rakip_notu"] and "İstanbul" not in e["rakip_notu"]


@gercek
def test_sakarya_kullanim_kaydi_gercek_klasore_yazmaz(tmp_path, gizlemeyi_kapat):
    gizlemeyi_kapat()
    import datetime
    sys.path.insert(0, str(KOK / "tests"))
    import conftest
    once = conftest.kayit_durumu()
    e = sorgu.sorgula("sakarya", "market", ilk=3)
    yol = sorgu.kullanim_kaydet(e, simdi=datetime.datetime(2026, 12, 22, 12, 0, 0))             # kök verilmedi: conftest yönlendirir
    assert conftest.GERCEK_KAYIT not in yol.parents and yol.parent != conftest.GERCEK_KAYIT
    assert conftest.kayit_durumu() == once


# ---------------------------------------------------------------- AppTest (başsız ekran)
@pytest.fixture
def kayitlar(monkeypatch):
    import streamlit
    gercek_get = streamlit.get_option
    monkeypatch.setattr(streamlit, "get_option", lambda k: {"server.address": "localhost", "browser.gatherUsageStats": False}[k]
                        if k in ("server.address", "browser.gatherUsageStats") else gercek_get(k))
    cagrilar = []
    monkeypatch.setattr(sorgu, "kullanim_kaydet", lambda ekran, *a, **k: cagrilar.append((ekran["sehir"], ekran["is_turu"])))
    return cagrilar


def _uygulama():
    from streamlit.testing.v1 import AppTest
    return AppTest.from_file(str(KOK / "app/uygulama.py"), default_timeout=120)


def _yaprak(c):
    p = []
    for ad in ("value", "label", "placeholder", "help"):
        v = getattr(c, ad, None)
        if isinstance(v, str) and v:
            p.append(v)
    o = getattr(c, "options", None)
    if o:
        p += [str(x) for x in o]
    return p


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


def _sakarya(at, tur=None):
    at.radio(key="soru_sehir").set_value("Sakarya").run()
    if tur:
        at.radio(key="soru_is_turu").set_value(tur).run()
    assert not at.exception
    return at


AD = {"market": "Market", "kafe_restoran": "Kafe/Restoran", "ticari_ofis": "Ofis", "yazilim_ofisi": "Yazılım ofisi", "spor_salonu": "Spor salonu"}


@gercek
def test_nerede_listesinde_sakarya_ve_ilce_listesi_sehre_baglı(kayitlar):
    at = _uygulama().run()
    assert list(at.radio(key="soru_sehir").options) == ["İstanbul", "Sakarya"] and at.radio(key="soru_sehir").value == "İstanbul"
    ist_ilceler = list(at.multiselect(key="soru_ilce").options)
    _sakarya(at)
    sak_ilceler = list(at.multiselect(key="soru_ilce").options)
    assert sak_ilceler != ist_ilceler and any("Hendek" in x for x in sak_ilceler) and not any("Kadıköy" in x for x in sak_ilceler)
    assert at.multiselect(key="soru_ilce").label == "İsterseniz ilçe seçin (seçmezseniz bütün Sakarya)"
    assert list(at.radio(key="soru_is_turu").options) == list(AD.values())
    assert kayitlar == []


@gercek
@pytest.mark.parametrize("t", TURLER)
def test_ekranda_etiket_not_ve_kaynak_satiri(kayitlar, t, gizlemeyi_kapat):
    at = _sakarya(_uygulama().run(), AD[t])
    if t in GIZLI_METIN:                                                       # karar 64, 65: ekranda gizleme metni; alttakiler kural kapalıyken
        gizli_ekran_denetle(at, t)
        assert kayitlar == []
        gizlemeyi_kapat()
        at.run()
    assert at.header[0].value == f"Sakarya'da {AD[t]} için sıralamada ilk 3 bölge"
    m = _metin(at)
    if t == "spor_salonu":
        assert "Sonuçların sağlamlığı: Zayıf" in "\n".join(e.value for e in at.error)
        assert "kontrol İstanbul örneğinde yapıldı" in m or "İstanbul örneğinde yapıldı" in m
    else:
        assert "Sonuçların sağlamlığı: Henüz sınanmadı" in "\n".join(e.value for e in at.info)
    assert KARAR59 in m                                                                         # görünür (kapalı bölüm dışında)
    assert sorgu.SADE_ILK in m and sorgu.SADE_SON in m
    k = _kucuk(m)
    assert [x for x in YASAK_KELIME if x in k] == [] and [x for x in IST_SPEARMAN if x in m] == []
    assert [x for x in sorgu.YASAK_KOKLER if x in k] == []
    kaynak = sorgu.kaynak_satiri(sh.uygulama_kaydi("sakarya")["kaynaklar"])
    assert kaynak in m and "İBB" not in m
    assert kayitlar == [("sakarya", t)]                                                          # gerçek klasöre yazılmadı: taklit çağrıldı
    # üç öğe: sıra aralığı, kapsam, kalite etiketi
    assert m.count("Varsayımlar değişirse") + m.count("Varsayımlar değişse de") == 3
    assert any("verisi" in x.value for x in at.info) or any("verisi" in x.value for x in at.warning)
    assert len(at.get("download_button")) == 3


@gercek
def test_uc_tik_en_fazla_uc_secim_sakaryada(kayitlar, gizlemeyi_kapat):
    at = _sakarya(_uygulama().run())                                  # tık 1: şehir (isteğe bağlı)
    at.radio(key="soru_is_turu").set_value("Market").run()            # tık 2
    gizli_ekran_denetle(at)                                           # karar 64
    assert len(at.button) == 0
    gizlemeyi_kapat()
    at.run()
    assert not at.exception and len(at.button) == 0 and at.header[0].value.startswith("Sakarya'da Market")
    at.multiselect(key="soru_ilce").set_value(["Hendek"]).run()
    assert not at.exception and "Yalnızca şu ilçelere bakıldı: Hendek." in _metin(at) and len(at.button) == 0


@gercek
@pytest.mark.parametrize("t", TURLER)
def test_ayrintilar_karar60_tek_cumle_ve_istanbul_sinamasi_basligi_altinda(kayitlar, t, gizlemeyi_kapat):
    at = _sakarya(_uygulama().run(), AD[t])
    if t in GIZLI_METIN:                                                       # karar 64, 65: bölümler gösterilmez; metinleri kural kapalıyken
        gizli_ekran_denetle(at, t)
        gizlemeyi_kapat()
        at.run()
    ay = _bolum(at, "Ayrıntılar ve sınırlılıklar")
    assert KARAR60 in ay and KARAR59 in ay
    assert "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" in ay
    bas = ay.index("İstanbul'da yapılan sınama; Sakarya için geçerli değildir")
    assert sorgu.SINIRLILIK_NOTU in ay[bas:] and sorgu.SINIRLILIK_NOTU not in ay[:bas]          # karar 51 yalnızca başlığın altında
    assert KARAR60 not in _metin(at)                                                             # tek cümle yalnızca Ayrıntılar'da
    assert "İBB" not in ay and not any(x in _kucuk(ay[:bas]) for x in YASAK_KELIME)
    teknik = _bolum(at, "Teknik ayrıntılar")
    assert [x for x in IST_SPEARMAN if x in teknik] == [] or t == "spor_salonu"                   # spor salonu Sakarya'nın kendi Spearman değerini yazabilir
    assert not any(x in _kucuk(teknik) for x in ("metro", "marmaray", "raylı", "istasyon"))
    assert "Sakarya'da ne yaya" not in _metin(at)


@gercek
def test_yasak_ifade_tum_ekranda_sakarya(kayitlar, gizlemeyi_kapat):
    at = _uygulama().run()
    for t in [*AD.values(), None, *AD.values()]:                      # ilk tur gerçek ekran (market, spor: gizleme metni), None'dan sonra kural kapalı
        if t is None:
            gizlemeyi_kapat()
            continue
        _sakarya(at, t)
        k = _kucuk(_metin(at, True))
        assert [x for x in sorgu.YASAK_KOKLER if x in k] == [], (t, [x for x in sorgu.YASAK_KOKLER if x in k])
        assert "siyasi" not in k and "gerçek yaya yoğunluğu" not in k


@gercek
def test_istanbul_ekrani_sakarya_eklenince_degismedi(kayitlar):
    if not (KOK / "models/geriye_test_market_tek_istanbul.json").is_file():
        pytest.skip("İstanbul sonuç dosyası yok")
    at = _uygulama().run()
    at.radio(key="soru_is_turu").set_value("Market").run()
    m = _metin(at)
    assert not at.exception and sorgu.KAYNAK_SATIRI in m and sorgu.SADE_NOT in m and KARAR59 not in m and "Henüz sınanmadı" not in m
    assert "İBB" in m


@gercek
@pytest.mark.parametrize("t,ad", [("market", "market mağazası"), ("spor_salonu", "spor salonu")])
def test_rakip_esigi_sifirsa_cok_denmez_orta_ve_az_ayni_sonuc(t, ad, gizlemeyi_kapat):
    """Sakarya'da bölgelerin çoğunda kayıtlı rakip yok: yüzdelik eşik 0 olur; 'Orta' ve 'Az olsun' aynı bölgeleri eler ve ekran bunu açık yazar."""
    gizlemeyi_kapat()
    orta = sorgu.sorgula("sakarya", t, rakip_toleransi="orta")
    az = sorgu.sorgula("sakarya", t, rakip_toleransi="dusuk")
    assert orta["elenen_bolge_sayisi"] == az["elenen_bolge_sayisi"] > 0 and [k["bolge"] for k in orta["kartlar"]] == [k["bolge"] for k in az["kartlar"]]
    m = " ".join(orta["filtre_sade"])
    assert f"Çevresinde kayıtlı {ad} bulunan" in m and "aynı sonucu verir" in m and "Çevresinde çok" not in m
    assert sorgu.yasak_bul(m) == []


@pytest.mark.skipif(not (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file(), reason="gerçek İstanbul katmanı yok (git dışı)")
def test_istanbulda_rakip_suzgeci_metni_degismedi():
    e = sorgu.sorgula("istanbul", "market", rakip_toleransi="orta")
    assert e["elenen_bolge_sayisi"] > 0 and e["filtre_sade"] == [f"Çevresinde çok market mağazası bulunan {sorgu.tr_sayi(e['elenen_bolge_sayisi'])} bölge listelenmedi."]


# ---------------------------------------------------------------- "verisi tam" cümlesi şehre göre (düzeltme turu)
MEKAN_EKSIK_SUZGECSIZ = "Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)."


@gercek
@pytest.mark.parametrize("t", TURLER)
def test_sakarya_kapsam_cumlesi_daraltildi_ekranda_ve_dosyada(t, gizlemeyi_kapat):
    gizlemeyi_kapat()
    e = sorgu.sorgula("sakarya", t, ilk=3)
    assert e["kapsam_sade"] == [MEKAN_EKSIK_SUZGECSIZ] and not e["kapsam_eksik"]
    assert sorgu.KAPSAM_TAM_SUZGECSIZ not in sorgu.tum_metin(e["kapsam_sade"])
    secili = sorgu.sorgula("sakarya", t, ilce_adlari=["Hendek"], ilk=3)
    assert secili["kapsam_sade"] == ["Seçilen yerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)."]
    dosya = "Dosyadaki bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (dosyadaki sınırlılık notuna bakın)."
    assert sorgu.dosya_kapsam_notu(e) == dosya and dosya in sorgu.sade_csv_olustur(e)
    assert "Dosyadaki bölgelerin verisi tam." not in sorgu.sade_csv_olustur(e)
    m = _kucuk(MEKAN_EKSIK_SUZGECSIZ + dosya)
    assert sorgu.yasak_bul(MEKAN_EKSIK_SUZGECSIZ + dosya) == [] and "güven" not in m


@pytest.mark.skipif(not (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file(), reason="gerçek İstanbul katmanı yok (git dışı)")
def test_istanbul_kapsam_cumlesi_degismedi():
    e = sorgu.sorgula("istanbul", "market", ilk=3)
    assert e["kapsam_sade"] == ["Gösterilen bölgelerin verisi tam."] == [sorgu.KAPSAM_TAM_SUZGECSIZ]
    assert sorgu.sorgula("istanbul", "market", ilce_adlari=["Adalar"], ilk=3)["kapsam_sade"] == ["Seçilen yerin verisi tam."]
    assert sorgu.dosya_kapsam_notu(sorgu.sorgula("istanbul", "market", ilce_adlari=["Adalar"], ilk=3)) == "Dosyadaki bölgelerin verisi tam."


@gercek
def test_ekranda_sakarya_kapsam_kutusu_daraltilmis(kayitlar, gizlemeyi_kapat):
    at = _sakarya(_uygulama().run(), "Market")
    gizli_ekran_denetle(at)                                                     # karar 64
    gizlemeyi_kapat()
    at.run()
    assert MEKAN_EKSIK_SUZGECSIZ in "\n".join(x.value for x in at.info) and "Gösterilen bölgelerin verisi tam." not in _metin(at)
