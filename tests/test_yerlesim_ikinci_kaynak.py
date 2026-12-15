"""tools/yerlesim_ikinci_kaynak.py testleri. Tüm işletme adları, marka adları ve web adresleri UYDURMADIR (example.invalid vb.)."""
import copy
import json
import pathlib
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import yerlesim_ikinci_kaynak as ik
import yerlesim_pozitif as yp

KOK = pathlib.Path(__file__).resolve().parents[1]
KURAL_YOL = KOK / "models" / "yerlesim_ikinci_kaynak_kural.json"
BIRINCI_YOL = KOK / "models" / "yerlesim_pozitif_kural_istanbul.json"
GIT_VAR = shutil.which("git") is not None


@pytest.fixture(scope="module")
def kural():
    return ik.kural_yukle(KURAL_YOL)


@pytest.fixture(scope="module")
def birinci():
    return yp.kural_yukle(BIRINCI_YOL)


# ---------------------------------------------------------------- kural dosyası
def test_gercek_kural_dosyasi_yuklenir_ve_protokolle_uyumlu(kural):
    p = kural["protokol"]
    assert p["esik_uygun"] == 40 and p["ornek_n"] == 50 and p["uygun_goster_n"] == 10
    assert p["seed_ornek"] == {"kafe_restoran": 20261214, "ticari_ofis": 20261216, "yazilim_ofisi": 20261218}
    assert p["seed_uygun"] == {"kafe_restoran": 20261215, "ticari_ofis": 20261217, "yazilim_ofisi": 20261219}
    assert p["pozitif_kume"]["ticari_ofis"] == ["corporate_or_business_office"]
    assert "OpenStreetMap" in kural["kaynaklar"]["dislanan"] and "OpenStreetMap" not in kural["kaynaklar"]["bagimsiz_veri_setleri"]
    assert "Overture" not in kural["kaynaklar"]["bagimsiz_veri_setleri"]


def test_gercek_kural_kisa_terim_alt_sinirlari(kural):
    for tur in ik.TURLER:
        for ks in ("kanit", "karsi_kanit"):
            k = kural["web"]["is_turu"][tur][ks]
            assert all(len(w.replace(" ", "")) >= 5 for w in k["icerir"])
            assert all(len(w) >= 4 for w in k["kenar"])
            assert all(" " not in w for w in k["tam"] + k["kenar"])


def _kopya(kural):
    return copy.deepcopy(kural)


def _yaz_yukle(tmp_path, k):
    y = tmp_path / "k.json"
    y.write_text(json.dumps(k, ensure_ascii=False), encoding="utf-8")
    return ik.kural_yukle(y)


def test_kisa_terim_icerir_listesine_konursa_hata(kural, tmp_path):
    k = _kopya(kural)
    k["web"]["is_turu"]["yazilim_ofisi"]["kanit"]["icerir"].append("dev")
    with pytest.raises(ik.IkinciKaynakHatasi, match="çok kısa"):
        _yaz_yukle(tmp_path, k)


def test_dort_harfli_terim_kenar_listesine_girebilir_uc_harfli_giremez(kural, tmp_path):
    k = _kopya(kural)
    k["web"]["is_turu"]["yazilim_ofisi"]["kanit"]["kenar"].append("kod")
    with pytest.raises(ik.IkinciKaynakHatasi, match="çok kısa"):
        _yaz_yukle(tmp_path, k)


def test_bosluklu_terim_yalniz_icerir(kural, tmp_path):
    k = _kopya(kural)
    k["web"]["is_turu"]["kafe_restoran"]["kanit"]["kenar"].append("cay evi")
    with pytest.raises(ik.IkinciKaynakHatasi, match="boşluklu"):
        _yaz_yukle(tmp_path, k)


def test_katlanmamis_terim_hata(kural, tmp_path):
    k = _kopya(kural)
    k["web"]["is_turu"]["kafe_restoran"]["kanit"]["icerir"].append("Kahvaltı")
    with pytest.raises(ik.IkinciKaynakHatasi, match="katlanmış"):
        _yaz_yukle(tmp_path, k)


def test_kanit_ve_karsi_kanit_ayni_terim_hata(kural, tmp_path):
    k = _kopya(kural)
    k["web"]["is_turu"]["ticari_ofis"]["karsi_kanit"]["icerir"].append("proje")
    with pytest.raises(ik.IkinciKaynakHatasi):
        _yaz_yukle(tmp_path, k)


def test_marka_girisi_iki_grupta_hata(kural, tmp_path):
    k = _kopya(kural)
    k["marka"]["gruplar"]["market"].append(k["marka"]["gruplar"]["kafe_restoran"][0])
    with pytest.raises(ik.IkinciKaynakHatasi, match="iki grupta"):
        _yaz_yukle(tmp_path, k)


def test_alternatif_siniflanmamis_bilinen_deger_hata(kural, tmp_path):
    k = _kopya(kural)
    k["alternatif_kategoriler"]["bilinen_degerler"].append("uydurma_kategori")
    with pytest.raises(ik.IkinciKaynakHatasi, match="sınıflı değil"):
        _yaz_yukle(tmp_path, k)


def test_alternatif_ayni_deger_iki_listede_hata(kural, tmp_path):
    k = _kopya(kural)
    k["alternatif_kategoriler"]["is_turu"]["kafe_restoran"]["notr"].append("cafe")
    with pytest.raises(ik.IkinciKaynakHatasi):
        _yaz_yukle(tmp_path, k)


def test_protokol_esigi_degisirse_hata(kural, tmp_path):
    k = _kopya(kural)
    k["protokol"]["esik_uygun"] = 35
    with pytest.raises(ik.IkinciKaynakHatasi, match="sabitleriyle"):
        _yaz_yukle(tmp_path, k)


@pytest.mark.skipif(not (KOK / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet").exists(), reason="ham veri yok")
def test_veride_gorulen_tum_alternatif_degerler_siniflidir(kural):
    t = pd.read_parquet(KOK / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["taxonomy"])["taxonomy"]
    degerler = {v for x in t if isinstance(x, dict) and x.get("alternates") is not None for v in x["alternates"]}
    assert degerler <= set(kural["alternatif_kategoriler"]["bilinen_degerler"])


# ---------------------------------------------------------------- eşleşme türleri
@pytest.mark.parametrize("tokenlar,w,mod,beklenen", [
    (["dev", "lab"], "dev", "tam", True),
    (["deve", "devrim", "adev"], "dev", "tam", False),
    (["xyzsoft"], "soft", "kenar", True), (["softcand"], "soft", "kenar", True), (["microsoftware"], "soft", "kenar", False),
    (["bambicafe"], "cafe", "kenar", True), (["xcafey"], "cafe", "kenar", False),   # kısa terim başka sözcüğün ORTASINDA eşleşmez
    (["profisher"], "ofis", "kenar", False), (["ofisim"], "ofis", "kenar", True),
    (["abtx"], "bt", "tam", False), (["bt"], "bt", "tam", True),
    (["apple"], "app", "tam", False), (["app"], "app", "tam", True),
    (["xkahvex"], "kahve", "icerir", True),
    (["cay", "ocagi"], "cay ocagi", "icerir", True), (["cayocagi"], "cay ocagi", "icerir", True),
    (["cay"], "cay ocagi", "icerir", False), (["ocagi", "cay"], "cay ocagi", "icerir", False),
])
def test_eslesme_turleri(tokenlar, w, mod, beklenen):
    assert ik.sozcukler_eslesir(tokenlar, w, mod) is beklenen


# ---------------------------------------------------------------- web sitesi
def _w(url, tur, kural):
    return ik.web_degerlendir(url if isinstance(url, list) else [url], tur, kural)


def test_web_kanit_alan_adi_ve_yol(kural):
    assert _w("https://uydurma-yazilim.example.invalid", "yazilim_ofisi", kural)["durum"] == "kanit"
    assert _w("https://example.invalid/restoran-menu", "kafe_restoran", kural)["durum"] == "kanit"      # yol
    assert _w("uydurmakafe.example.invalid", "kafe_restoran", kural)["durum"] == "kanit"                  # şemasız adres


def test_web_karsi_kanit_ve_ikisi(kural):
    assert _w("https://uydurma-insaat.example.invalid", "kafe_restoran", kural)["durum"] == "karsi"
    r = _w("https://uydurma-kafe-insaat.example.invalid", "kafe_restoran", kural)
    assert r["durum"] == "ikisi" and r["kanit"] and r["karsi"]


def test_web_turkce_katlama_ve_buyuk_harf(kural):
    assert _w("https://UYDURMA-DANIŞMANLIK.example.invalid", "ticari_ofis", kural)["durum"] == "kanit"


def test_web_kisa_sozcuk_baska_sozcuk_icinde_eslesmez(kural):
    assert _w("https://devrim.example.invalid", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://deve.example.invalid", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://mail.example.invalid", "yazilim_ofisi", kural)["durum"] == "yok"          # 'ai' yalnızca tam sözcük
    assert _w("https://dev.example.invalid", "yazilim_ofisi", kural)["durum"] == "kanit"
    assert _w("https://uydurma-ai.example.invalid", "yazilim_ofisi", kural)["durum"] == "kanit"
    assert _w("https://xcafey.example.invalid", "kafe_restoran", kural)["durum"] == "yok"
    assert _w("https://uydurmacafe.example.invalid", "kafe_restoran", kural)["durum"] == "kanit"
    assert _w("https://profisher.example.invalid", "ticari_ofis", kural)["durum"] == "yok"


def test_web_alan_adi_uzantisi_kanit_degildir(kural):
    assert _w("https://uydurma.dev", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://uydurma.app", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://uydurma.ai", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://uydurma.digital", "yazilim_ofisi", kural)["durum"] == "yok"


@pytest.mark.parametrize("url", [
    "https://www.instagram.com/uydurmakafe", "instagram.com/uydurmakafe", "https://maps.app.goo.gl/uydurma", "https://wa.me/900000000000",
    "https://uydurma-restoran.eatbu.com", "https://sites.google.com/view/uydurma-restoran", "https://linktr.ee/uydurmacafe",
    "https://l.facebook.com/restoran", "https://uydurma-yazilim.wixsite.com/site",
])
def test_web_genel_barindirici_bilgi_yok(url, kural):
    r = _w(url, "kafe_restoran", kural)
    assert r["dolu"] and not r["kullanilabilir"] and r["durum"] == "yok" and not r["kanit"]


def test_web_genel_barindiriciya_benzeyen_baska_alan_adi_genel_degil(kural):
    r = _w("https://notinstagram.com/restoran", "kafe_restoran", kural)
    assert r["kullanilabilir"] and r["durum"] == "kanit"
    assert _w("https://instagram.com.example.invalid/restoran", "kafe_restoran", kural)["kullanilabilir"]


@pytest.mark.parametrize("deger", [None, [], np.array([], dtype=object), [""], ["   "], float("nan"), [None], 5])
def test_web_bos_alan_bilgi_yok(deger, kural):
    r = ik.web_degerlendir(deger, "kafe_restoran", kural)
    assert r == {"dolu": False, "kullanilabilir": False, "kanit": [], "karsi": [], "durum": "yok"}


def test_web_bozuk_adres_bilgi_yok(kural):
    r = _w(["http://[::1", "http://", "//"], "kafe_restoran", kural)
    assert r["dolu"] and not r["kullanilabilir"] and r["durum"] == "yok"


def test_web_numpy_dizi_ve_birden_cok_adres(kural):
    r = ik.web_degerlendir(np.array(["https://www.instagram.com/x", "https://uydurma-lokanta.example.invalid"], dtype=object),
                           "kafe_restoran", kural)
    assert r["kullanilabilir"] and r["durum"] == "kanit"
    r = ik.web_degerlendir(["https://uydurma-kafe.example.invalid", "https://uydurma-insaat.example.invalid"], "kafe_restoran", kural)
    assert r["durum"] == "ikisi"


def test_web_sozcukler_tur_basina_ayridir(kural):
    # 'bilisim': kafe için karşı kanıt, ofis ve yazılım için kanıt
    assert _w("https://uydurma-bilisim.example.invalid", "kafe_restoran", kural)["durum"] == "karsi"
    assert _w("https://uydurma-bilisim.example.invalid", "ticari_ofis", kural)["durum"] == "kanit"
    assert _w("https://uydurma-bilisim.example.invalid", "yazilim_ofisi", kural)["durum"] == "kanit"
    # 5.4a'da şüpheli veren 'teknoloji' ofis ve yazılım için nötr
    assert _w("https://uydurma-teknoloji.example.invalid", "yazilim_ofisi", kural)["durum"] == "yok"
    assert _w("https://uydurma-teknoloji.example.invalid", "ticari_ofis", kural)["durum"] == "yok"


# ---------------------------------------------------------------- marka
def _marka_kural(kural):
    k = _kopya(kural)
    k["marka"]["gruplar"] = {"kafe_restoran": ["uydurma lokma"], "market": ["uydurma bakkal"], "banka": ["uydurma banka"], "akaryakit": [],
                             "kargo": [], "coworking": ["uydurma ortak alan"], "denetim_danismanlik": [], "yazilim": ["uydurma kod"]}
    return k


def test_marka_kanit_karsi_ve_bilgi_yok(kural):
    k = _marka_kural(kural)
    b = lambda ad: {"wikidata": None, "names": {"primary": ad}}
    assert ik.marka_degerlendir(b("Uydurma Lokma"), "kafe_restoran", k)["durum"] == "kanit"
    assert ik.marka_degerlendir(b("Uydurma Lokma Beylikdüzü"), "kafe_restoran", k)["durum"] == "kanit"       # şube eki
    assert ik.marka_degerlendir(b("Uydurma Bakkal"), "kafe_restoran", k)["durum"] == "karsi"
    assert ik.marka_degerlendir(b("Uydurma Lokma"), "ticari_ofis", k)["durum"] == "karsi"
    assert ik.marka_degerlendir(b("Uydurma Ortak Alan"), "ticari_ofis", k)["durum"] == "kanit"
    assert ik.marka_degerlendir(b("Uydurma Kod"), "yazilim_ofisi", k)["durum"] == "kanit"
    assert ik.marka_degerlendir(b("Uydurma Banka"), "ticari_ofis", k)["durum"] == "yok"                     # nötr grup
    assert ik.marka_degerlendir(b("Bambaşka Ad"), "kafe_restoran", k) == {"dolu": True, "grup": None, "durum": "yok"}


def test_marka_sozcuk_ortasi_eslesmez(kural):
    k = _marka_kural(kural)
    b = lambda ad: {"names": {"primary": ad}}
    assert ik.marka_degerlendir(b("Uydurma Lokmalar"), "kafe_restoran", k)["durum"] == "yok"
    assert ik.marka_degerlendir(b("Yeni Uydurma Lokma"), "kafe_restoran", k)["durum"] == "yok"


@pytest.mark.parametrize("brand", [None, {}, {"names": None}, {"names": {"primary": None}}, {"names": {"primary": "  "}}, float("nan"), "metin"])
def test_marka_bos_bilgi_yok(brand, kural):
    r = ik.marka_degerlendir(brand, "kafe_restoran", kural)
    assert r["dolu"] is False and r["durum"] == "yok"


# ---------------------------------------------------------------- alternatif kategoriler
def test_alternatif_kanit_karsi_ikisi_notr_bilinmeyen(kural):
    f = lambda v, tur="kafe_restoran": ik.alternatif_degerlendir(v, tur, kural)
    assert f(["cafe"])["durum"] == "kanit"
    assert f(["mobile_phone_repair"])["durum"] == "karsi"
    assert f(["cafe", "mobile_phone_repair"])["durum"] == "ikisi"
    assert f(["coffee_roastery"])["durum"] == "yok" and f(["coffee_roastery"])["dolu"]                      # nötr
    r = f(["uydurma_kategori"])
    assert r["durum"] == "yok" and r["siniflanmamis"] == ["uydurma_kategori"]
    assert f(["cafe"], "yazilim_ofisi")["durum"] == "karsi"                                                  # tür başına ayrı
    assert f(np.array(["cafe", "coffee_roastery"], dtype=object))["durum"] == "kanit"


@pytest.mark.parametrize("v", [None, [], np.array([], dtype=object), float("nan")])
def test_alternatif_bos(v, kural):
    assert ik.alternatif_degerlendir(v, "kafe_restoran", kural) == {"dolu": False, "kanit": [], "karsi": [], "siniflanmamis": [], "durum": "yok"}


# ---------------------------------------------------------------- kaynaklar
def test_kaynak_varlik_dogrulandi(kural):
    S = lambda *ds: [{"dataset": d, "property": ""} for d in ds]
    assert ik.kaynak_degerlendir(S("meta", "Overture"), kural)["varlik_dogrulandi"] is False          # Overture bağımsız değil
    assert ik.kaynak_degerlendir(S("meta", "Foursquare", "Overture"), kural)["varlik_dogrulandi"] is True
    assert ik.kaynak_degerlendir(S("meta", "meta"), kural)["varlik_dogrulandi"] is False                 # aynı veri seti iki kez
    assert ik.kaynak_degerlendir(S("meta", "OpenStreetMap"), kural)["varlik_dogrulandi"] is False        # OSM bağımsız sayılmaz
    r = ik.kaynak_degerlendir(None, kural)
    assert r["dolu"] is False and r["varlik_dogrulandi"] is False


def test_kaynak_etiketi_degistirmez(kural, birinci):
    ham = {"websites": None, "brand": None, "alternates": None, "sources": [{"dataset": "meta"}, {"dataset": "Foursquare"}]}
    s = ik.satir_degerlendir("kafe_restoran", "Uydurma Ad", "cafe", 0.9, ham, birinci, kural)
    assert s["kaynak"]["varlik_dogrulandi"] is True
    assert s["son_etiket"] == s["birinci_etiket"] and s["belirleyen"] == "birinci_asama"


# ---------------------------------------------------------------- birleştirme kuralı (bütün kollar)
Y = {"web": "yok", "marka": "yok", "alternatif": "yok"}


@pytest.mark.parametrize("birinci", list(yp.ETIKETLER))
def test_birlestir_bilgi_yok_birinci_asamayi_korur(birinci):
    assert ik.birlestir(dict(Y), birinci) == (birinci, "birinci_asama", False)
    assert ik.birlestir({}, birinci) == (birinci, "birinci_asama", False)


@pytest.mark.parametrize("birinci", list(yp.ETIKETLER))
@pytest.mark.parametrize("kaynak", ik.KAYNAKLAR)
def test_birlestir_tek_kaynak_kanit_ve_karsi(birinci, kaynak):
    assert ik.birlestir({**Y, kaynak: "kanit"}, birinci) == ("uygun", kaynak, False)
    assert ik.birlestir({**Y, kaynak: "karsi"}, birinci) == ("uygun değil", kaynak, False)
    assert ik.birlestir({**Y, kaynak: "ikisi"}, birinci) == ("şüpheli", kaynak, True)


@pytest.mark.parametrize("birinci", list(yp.ETIKETLER))
def test_birlestir_kaynaklar_arasi_cakisma_suphelidir(birinci):
    assert ik.birlestir({"web": "kanit", "marka": "karsi", "alternatif": "yok"}, birinci) == ("şüpheli", "web+marka", True)
    assert ik.birlestir({"web": "yok", "marka": "kanit", "alternatif": "karsi"}, birinci) == ("şüpheli", "marka+alternatif", True)
    assert ik.birlestir({"web": "kanit", "marka": "kanit", "alternatif": "karsi"}, birinci) == ("şüpheli", "web+marka+alternatif", True)


@pytest.mark.parametrize("birinci", list(yp.ETIKETLER))
def test_birlestir_ayni_yonde_kaynaklar(birinci):
    assert ik.birlestir({"web": "kanit", "marka": "kanit", "alternatif": "yok"}, birinci) == ("uygun", "web+marka", False)
    assert ik.birlestir({"web": "karsi", "marka": "yok", "alternatif": "karsi"}, birinci) == ("uygun değil", "web+alternatif", False)


def test_birlestir_kanit_birinci_asama_uygun_degilse_de_uygun_yapar_ve_karsi_uygunu_dusurur():
    assert ik.birlestir({**Y, "web": "kanit"}, "uygun değil")[0] == "uygun"
    assert ik.birlestir({**Y, "marka": "karsi"}, "uygun")[0] == "uygun değil"


def test_birlestir_gecersiz_girdi_hata():
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.birlestir(dict(Y), "belki")
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.birlestir({**Y, "web": "olabilir"}, "uygun")
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.birlestir({"kaynak": "kanit"}, "uygun")           # 'kaynaklar' tür kanıtı veremez


def test_satir_degerlendir_uctan_uca(kural, birinci):
    ham = {"websites": ["https://uydurma-restoran.example.invalid"], "brand": None, "alternates": ["cafe"], "sources": [{"dataset": "meta"}]}
    s = ik.satir_degerlendir("kafe_restoran", "Uydurma Ad", "restaurant", 0.8, ham, birinci, kural)
    assert s["son_etiket"] == "uygun" and s["belirleyen"] == "web+alternatif" and s["cakisma"] is False
    assert s["tek_kaynak"] == {"web": "uygun", "marka": s["birinci_etiket"], "alternatif": "uygun"}
    assert s["web_marka"] == "uygun"                        # alternatif olmadan da (bilgi amaçlı sayı)
    ham["alternates"] = ["mobile_phone_repair"]
    s = ik.satir_degerlendir("kafe_restoran", "Uydurma Ad", "restaurant", 0.8, ham, birinci, kural)
    assert s["son_etiket"] == "şüpheli" and s["cakisma"] is True and s["web_marka"] == "uygun"


# ---------------------------------------------------------------- sayımlar
def test_tek_kaynak_etkisi_iki_yonde():
    b = ["uygun", "uygun", "şüpheli", "şüpheli", "uygun değil", "uygun"]
    t = ["uygun değil", "uygun", "uygun", "şüpheli", "uygun", "şüpheli"]
    e = ik.tek_kaynak_etkisi(b, t)
    assert e["degisen"] == 4 and e["uygun_artis"] == 2 and e["uygun_azalis"] == 2
    assert e["gecisler"]["uygun -> uygun değil"] == 1 and e["gecisler"]["şüpheli -> uygun"] == 1


def _rows(birinci, son, belirleyen):
    n = len(birinci)
    return pd.DataFrame({"birinci_etiket": birinci, "son_etiket": son, "belirleyen": belirleyen, "web_marka_etiket": son,
                         "tek_web": birinci, "tek_marka": birinci, "tek_alternatif": birinci, "cakisma": [False] * n,
                         "varlik_dogrulandi": [False] * n})


def test_tur_ozeti_en_yuksek_uygun_ve_karar():
    # son: 35 uygun; bilgi yok 10 satır (5 şüpheli, 3 uygun değil, 2 uygun); 5 satır başka kaynakla uygun değil
    birinci = ["uygun"] * 2 + ["şüpheli"] * 5 + ["uygun değil"] * 3 + ["uygun"] * 33 + ["şüpheli"] * 7
    son = ["uygun"] * 2 + ["şüpheli"] * 5 + ["uygun değil"] * 3 + ["uygun"] * 33 + ["uygun değil"] * 7
    bel = ["birinci_asama"] * 10 + ["web"] * 40
    t = ik.tur_ozeti(_rows(birinci, son, bel))
    assert t["birinci_asama"]["uygun"] == 35 and t["ikinci_kaynak_sonrasi"]["uygun"] == 35
    assert t["bilgi_yok"] == {"satir": 10, "birinci_uygun": 2, "birinci_suphe": 5, "birinci_uygun_degil": 3}
    assert t["elle_kontrol"]["en_yuksek_uygun"] == 35 + 5 + 3 and t["elle_kontrol"]["degistirebilir"] is True
    assert t["karar"] == "ertele"


def test_tur_ozeti_elle_kontrol_degistiremez_ve_esik_ustu():
    bir = ["şüpheli"] * 50
    son = ["uygun"] * 20 + ["şüpheli"] * 25 + ["şüpheli"] * 5
    bel = ["web"] * 20 + ["web+marka"] * 25 + ["birinci_asama"] * 5
    t = ik.tur_ozeti(_rows(bir, son, bel))
    assert t["elle_kontrol"]["en_yuksek_uygun"] == 25 and t["elle_kontrol"]["degistirebilir"] is False and t["karar"] == "ertele"
    t = ik.tur_ozeti(_rows(bir, ["uygun"] * 40 + ["şüpheli"] * 10, ["web"] * 40 + ["birinci_asama"] * 10))
    assert t["karar"] == "devam" and "ÖNERİLİR" in ik.karar_metni(t["karar"])
    assert "yalnızca endeks" in ik.karar_metni("ertele")
    t = ik.tur_ozeti(_rows(bir, ["uygun"] * 39 + ["şüpheli"] * 11, ["web"] * 39 + ["birinci_asama"] * 11))
    assert t["karar"] == "ertele"                           # 39/50 eşiğin altında


def test_doluluk_sayilari(kural, birinci):
    hamlar = [{"websites": ["https://uydurma-kafe.example.invalid"], "brand": {"names": {"primary": "X"}}, "alternates": ["cafe"],
               "sources": [{"dataset": "meta"}, {"dataset": "Foursquare"}]},
              {"websites": ["https://instagram.com/x"], "brand": None, "alternates": None, "sources": [{"dataset": "meta"}]},
              {"websites": None, "brand": None, "alternates": None, "sources": None}]
    rows = [ik.satir_degerlendir("kafe_restoran", "Uydurma", "cafe", 0.9, h, birinci, kural) for h in hamlar]
    d = ik.doluluk(rows)
    assert (d["n"], d["web_dolu"], d["web_kullanilabilir"], d["marka_dolu"], d["alternatif_dolu"], d["kaynak_dolu"], d["kaynak_bagimsiz_2"]) == (3, 2, 1, 1, 1, 2, 1)
    assert d["web_dolu_oran"] == pytest.approx(2 / 3)


# ---------------------------------------------------------------- commit denetimi (Aşama 2 kapısı)
def _git(kok, *a):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false", *a],
                          cwd=str(kok), capture_output=True, text=True, check=True)


def _depo(tmp_path, sehir="istanbul", commit=True):
    kok = tmp_path / "depo"
    (kok / "models").mkdir(parents=True)
    shutil.copy(KURAL_YOL, kok / "models" / KURAL_YOL.name)
    shutil.copy(BIRINCI_YOL, kok / "models" / BIRINCI_YOL.name)
    _git(kok, "init", "-q")
    if commit:
        _git(kok, "add", "models")
        _git(kok, "commit", "-q", "-m", "kural")
    return kok


pytestmark_git = pytest.mark.skipif(not GIT_VAR, reason="git yok")


@pytestmark_git
def test_commit_denetle_temiz_depo_gecer(tmp_path):
    kok = _depo(tmp_path)
    r = ik.commit_denetle(kok, ik._kural_yollari("istanbul"))
    assert set(r) == set(ik._kural_yollari("istanbul"))
    assert all(len(v["sha256"]) == 64 and v["commit"] for v in r.values())


@pytestmark_git
def test_commit_denetle_degismis_kural_dosyasinda_durur(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    with pytest.raises(ik.IkinciKaynakHatasi, match="commit edilmemiş"):
        ik.commit_denetle(kok, ik._kural_yollari("istanbul"))


@pytestmark_git
def test_commit_denetle_indekse_eklenmis_ama_commitsiz_dosyada_durur(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    _git(kok, "add", "models")
    with pytest.raises(ik.IkinciKaynakHatasi, match="commit edilmemiş"):
        ik.commit_denetle(kok, ik._kural_yollari("istanbul"))


@pytestmark_git
def test_commit_denetle_izlenmeyen_dosyada_durur(tmp_path):
    kok = _depo(tmp_path, commit=False)
    with pytest.raises(ik.IkinciKaynakHatasi, match="izlenmiyor"):
        ik.commit_denetle(kok, ik._kural_yollari("istanbul"))


@pytestmark_git
def test_commit_denetle_birinci_asama_tablosu_degismisse_durur(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / BIRINCI_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(ik.IkinciKaynakHatasi, match="commit edilmemiş"):
        ik.commit_denetle(kok, ik._kural_yollari("istanbul"))


def test_commit_denetle_git_deposu_degilse_durur(tmp_path):
    kok = tmp_path / "bos"
    (kok / "models").mkdir(parents=True)
    shutil.copy(KURAL_YOL, kok / "models" / KURAL_YOL.name)
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.commit_denetle(kok, [str(ik.KURAL_GORELI)])


@pytestmark_git
def test_ornek_etiket_commitsiz_kuralda_evreni_yuklemeden_durur(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8").replace('"esik_uygun": 40', '"esik_uygun": 40 '), encoding="utf-8")
    cagrildi = []
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.ornek_etiket("istanbul", "hepsi", kok, evren_fn=lambda: cagrildi.append(1))
    assert not cagrildi
    assert not list((kok / "models").glob("yerlesim_ikinci_kaynak_ornek*")) and not list((kok / "models").glob("yerlesim_ikinci_kaynak_etiket*"))
    assert not (kok / "models" / "yerlesim_ikinci_kaynak_istanbul.json").exists()


@pytestmark_git
def test_rapor_commitsiz_kuralda_durur(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(ik.IkinciKaynakHatasi):
        ik.rapor("istanbul", "hepsi", kok, evren_fn=lambda: {})


@pytestmark_git
def test_cli_commitsiz_kuralda_cikis_kodu_2(tmp_path):
    kok = _depo(tmp_path)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + " ", encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        ik.cli(["ornek-etiket", "--sehir", "istanbul", "--kok", str(kok)])
    assert e.value.code == 2


# ---------------------------------------------------------------- uçtan uca (uydurma evren, geçici git deposu)
def _evren(n=120):
    """Üç iş türü için uydurma evren: adlar 'Uydurma ...', web adresleri example.invalid."""
    out = {}
    for tur, kat in (("kafe_restoran", "cafe"), ("ticari_ofis", "corporate_or_business_office"), ("yazilim_ofisi", "software_development")):
        satir = []
        for i in range(n):
            web = {0: None, 1: ["https://uydurma-kafe-x%d.example.invalid" % i], 2: ["https://www.instagram.com/u%d" % i],
                   3: ["https://uydurma-yazilim-%d.example.invalid" % i], 4: ["https://uydurma-insaat-%d.example.invalid" % i]}[i % 5]
            satir.append({"id": f"{tur[:3]}-{i:04d}", "ad": f"Uydurma Ad {i}", "kategori": kat, "guven": 0.6 + (i % 4) / 10,
                          "websites": web, "brand": None, "alternates": (["cafe"] if i % 7 == 0 else None),
                          "sources": [{"dataset": "meta"}, {"dataset": "Overture"}]})
        out[tur] = pd.DataFrame(satir)
    return out


@pytestmark_git
def test_uctan_uca_ornek_etiket_ve_rapor(tmp_path, kural):
    kok = _depo(tmp_path)
    ev = _evren()
    # önceki örnek (yalnızca kimlikler) örtüşme sayımı için
    pd.DataFrame({"tur": ["kafe_restoran"] * 3, "id": ["kaf-0000", "kaf-0001", "kaf-9999"]}).to_csv(
        kok / "models" / "yerlesim_pozitif_ornek_istanbul.csv", index=False)
    et = ik.ornek_etiket("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    assert len(et) == 150 and set(et["tur"]) == set(ik.TURLER) and (et.groupby("tur").size() == 50).all()
    for tur in ik.TURLER:                                   # protokol seed'leri ve örnekleme işlevi
        beklenen = yp.ornek_sec(ev[tur]["id"], 50, kural["protokol"]["seed_ornek"][tur])
        assert list(et[et["tur"] == tur]["id"]) == beklenen
    assert set(et["son_etiket"]) <= set(yp.ETIKETLER)
    assert (et["varlik_dogrulandi"] == False).all()         # tek bağımsız veri seti (meta); Overture sayılmaz
    # kaynak etiketi her satırda yazılı; kanıt/karşı kanıt yoksa birinci aşama
    bi = et[et["belirleyen"] == "birinci_asama"]
    assert len(bi) > 0 and (bi["son_etiket"] == bi["birinci_etiket"]).all()
    assert (et["belirleyen"] != "birinci_asama").any()
    ham = json.loads((kok / "models" / "yerlesim_ikinci_kaynak_istanbul.json").read_text(encoding="utf-8"))
    assert set(ham["meta"]["sha256_once"]) == set(ik._kural_yollari("istanbul"))

    cikti = ik.rapor("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    assert cikti["meta"]["kural_degismedi"] is True and cikti["meta"]["sha256_sonra"] == cikti["meta"]["sha256_once"]
    for tur in ik.TURLER:
        t = cikti["tur"][tur]
        assert sum(t["birinci_asama"].values()) == 50 and sum(t["ikinci_kaynak_sonrasi"].values()) == 50
        assert t["alan_doluluk_evren"]["n"] == 120 and t["alan_doluluk_ornek"]["n"] == 50
        assert t["bilgi_yok"]["satir"] == t["belirleyen_sayim"].get("birinci_asama", 0)
        assert t["karar"] in ("devam", "ertele") and t["karar_metni"]
    assert cikti["tur"]["kafe_restoran"]["ortusme"]["onceki_ornek"] == 3
    assert cikti["tur"]["kafe_restoran"]["ortusme"]["ortusen"] == sum(1 for i in et[et["tur"] == "kafe_restoran"]["id"] if i in ("kaf-0000", "kaf-0001"))
    assert cikti["tur"]["ticari_ofis"]["ortusme"]["onceki_ornek"] is None            # önceki örnek dosyası yok

    md = (kok / ik.RAPOR_MD).read_text(encoding="utf-8")
    assert "Uydurma" not in md and "example.invalid" not in md and "instagram" not in md    # adsız, web adresi yok
    assert "ciro" in md.lower() and "bağımsız kanıt değildir" in md
    ctrl = (kok / "reports" / "yerlesim-ikinci-kaynak-kontrol-istanbul.md").read_text(encoding="utf-8")
    assert "Uydurma Ad" in ctrl and "example.invalid" in ctrl                               # git dışı kontrol tablosu adlı
    # rapor diskten üretilir: aynı girdiyle yeniden üretim aynı metni verir
    ik.rapor("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    assert (kok / ik.RAPOR_MD).read_text(encoding="utf-8") == md


@pytestmark_git
def test_tek_is_turu_digerlerini_korur(tmp_path):
    kok = _depo(tmp_path)
    ev = _evren()
    ik.ornek_etiket("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    onceki = pd.read_csv(kok / "models" / "yerlesim_ikinci_kaynak_etiket_istanbul.csv")
    ik.ornek_etiket("istanbul", "ticari_ofis", kok, evren_fn=lambda: ev)
    sonra = pd.read_csv(kok / "models" / "yerlesim_ikinci_kaynak_etiket_istanbul.csv")
    assert len(sonra) == 150
    pd.testing.assert_frame_equal(onceki, sonra)
    with pytest.raises(ik.IkinciKaynakHatasi, match="bilinmeyen iş türü"):
        ik.ornek_etiket("istanbul", "market", kok, evren_fn=lambda: ev)


@pytestmark_git
def test_rapor_kural_commit_sonrasi_degismisse_durur(tmp_path):
    kok = _depo(tmp_path)
    ev = _evren()
    ik.ornek_etiket("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    y = kok / "models" / KURAL_YOL.name
    y.write_text(y.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    _git(kok, "add", "models")
    _git(kok, "commit", "-q", "-m", "kural değişti")                                    # commit'li ama farklı SHA-256
    with pytest.raises(ik.IkinciKaynakHatasi, match="DEĞİŞMİŞ"):
        ik.rapor("istanbul", "hepsi", kok, evren_fn=lambda: ev)
    with pytest.raises(ik.IkinciKaynakHatasi, match="farklı"):
        ik.ornek_etiket("istanbul", "hepsi", kok, evren_fn=lambda: ev)


@pytestmark_git
def test_rapor_ornek_etiket_calismadan_durur(tmp_path):
    kok = _depo(tmp_path)
    with pytest.raises(ik.IkinciKaynakHatasi, match="sha256_once"):
        ik.rapor("istanbul", "hepsi", kok, evren_fn=lambda: _evren())


def test_evren_ozeti_kural_sonucu_icermez(kural, birinci):
    ev = _evren(10)
    o = ik.evren_ozeti(ev, kural, birinci)
    assert set(o["kafe_restoran"]) >= {"n", "web_dolu", "marka_dolu", "alternatif_dolu", "alternatif_deger_sayimi", "alternatif_siniflanmamis"}
    assert not any(k in o["kafe_restoran"] for k in ("uygun", "karsi", "kanit", "son_etiket", "degisen"))
    assert o["kafe_restoran"]["alternatif_deger_sayimi"] == {"cafe": 2}


def test_yonetici_incelemesi_marketing_ve_mantik_yanlis_eslesmez():
    import json as _json
    import pathlib as _pl
    import yerlesim_ikinci_kaynak as _m
    kural = _json.loads((_pl.Path(__file__).resolve().parents[1] / "models/yerlesim_ikinci_kaynak_kural.json").read_text(encoding="utf-8"))
    w = kural["web"]["is_turu"]
    karsi = w["ticari_ofis"]["karsi_kanit"]
    assert not _m.sozcuk_bul(["uydurmamarketing"], karsi) and not _m.sozcuk_bul(["marketing"], karsi)
    assert _m.sozcuk_bul(["uydurma", "market"], karsi) and _m.sozcuk_bul(["uydurmasupermarket"], karsi)
    kanit = w["kafe_restoran"]["kanit"]
    assert not _m.sozcuk_bul(["mantik"], kanit) and not _m.sozcuk_bul(["romantik"], kanit)
    assert _m.sozcuk_bul(["uydurma", "manti"], kanit)
