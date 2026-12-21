import json
import pathlib
import sys

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import endeks as en
import spor_salonu_sayim as ss
from kategori_ozellik import kume_ayikla

KOK = pathlib.Path(__file__).resolve().parents[1]
PROFIL = KOK / "models/profiller_v2/spor_salonu.json"
M = 1 / 111195.0  # 1 m ~ derece enlem


def _profil():
    return json.loads(PROFIL.read_text(encoding="utf-8"))


# ---------------- profil taslağı ----------------
def test_onayli_durum():
    """Karar 54 (2026-12-19): ağırlıklar kullanıcı tarafından onaylandı; ağırlık durumu 'varsayilan' kalır."""
    p = _profil()
    assert p["is_turu"] == "spor_salonu"
    assert p["durum"] == "onayli"
    assert p["onay_tarihi"] == "2026-12-19" and p["onaylayan"] == "kullanıcı"
    w = {b["ad"]: b["agirlik"] for b in p["bilesenler"]}
    assert w == {"nufus": 0.35, "ofis_yogunlugu": 0.15, "ulasim": 0.10, "isik": 0.15, "rakip": 0.25}


def test_agirlik_toplami_isaret_ve_durum():
    p = _profil()
    w = en.agirlik_denetle([b["agirlik"] for b in p["bilesenler"]], "spor_salonu")
    assert np.isclose(w.sum(), 1.0) and np.isclose(p["agirlik_toplami"], 1.0)
    assert all(b["isaret"] in en.ISARETLER for b in p["bilesenler"])
    assert all(b["agirlik_durumu"] == "varsayilan" for b in p["bilesenler"])
    isaret = {b["ad"]: b["isaret"] for b in p["bilesenler"]}
    assert isaret["rakip"] == "-" and sum(v == "-" for v in isaret.values()) == 1
    for b in p["bilesenler"]:  # her ağırlığın gerekçesi: tek cümle + karar 54 notu
        assert b["gerekce"].endswith(" Varsayılan, kaynaksız; ev yakınlığı varsayımı (karar 54).")
        assert b["gerekce"].count(". ") == 1


def test_profil_oku_onayli_profili_okur_taslagi_reddeder(tmp_path):
    """Mevcut okuyucu onaylı profili olduğu gibi okur (okuyucu değişmedi); onaysız durumu hâlâ reddeder."""
    p = en.profil_oku(PROFIL)
    assert p["durum"] in en.KABUL_DURUM
    taslak = _profil()
    taslak["durum"] = "taslak, kullanıcı onayı bekliyor"
    y = tmp_path / "taslak.json"
    y.write_text(json.dumps(taslak, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(en.EndeksHatasi):
        en.profil_oku(y)


def test_sutun_cozumu_mevcut_okuyucuyla():
    p = _profil()
    mevcut = {"nufus_10dk", "isik"}
    kat = {"kat10_spor_salonu_ofis_yogunlugu", "kat10_spor_salonu_ulasim", "kat10_spor_salonu_rakip"}
    s = {b["ad"]: en.sutun_coz(b, "spor_salonu", mevcut, kat_mevcut=kat) for b in p["bilesenler"]}
    assert s["nufus"] == ("nufus_10dk", "mevcut") and s["isik"] == ("isik", "mevcut")
    assert s["rakip"] == ("kat10_spor_salonu_rakip", "uretilecek")


def test_rakip_kumesi_yalnizca_gym():
    p = _profil()
    b = {x["ad"]: x for x in p["bilesenler"]}
    assert kume_ayikla(b["rakip"]["tanim"]) == ("gym",)
    assert p["rakip_kumelesme"]["kategoriler"] == ["gym"]
    # ofis ve ulaşım kümeleri ticari ofis profiliyle aynı (yeniden kullanım iddiası)
    t = json.loads((KOK / "models/profiller/ticari_ofis.json").read_text(encoding="utf-8"))
    tb = {x["ad"]: x for x in t["bilesenler"]}
    assert kume_ayikla(b["ofis_yogunlugu"]["tanim"]) == kume_ayikla(tb["ofis_yogunlugu"]["tanim"])
    assert kume_ayikla(b["ulasim"]["tanim"]) == kume_ayikla(tb["ulasim"]["tanim"])


def test_yasak_ifade_yok():
    metin = (PROFIL.read_text(encoding="utf-8") + (KOK / "tasks/faz6-spor-salonu-kalite-kurali.md").read_text(encoding="utf-8")).lower()
    for kok in ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli"):
        assert kok not in metin


# ---------------- sayım ----------------
def test_sayim_ozeti_uydurma_veri():
    # hedef hücreler: A (0,0), B (0,1 km), C (0,5 km); gym: A'da 2, B'de 1; pilates: C'ye çok yakın
    lat = np.array([0.0, 1000 * M, 5000 * M])
    lng = np.zeros(3)
    kat = np.array(["gym", "gym", "gym", "pilates_studio", "yoga_studio", None], dtype=object)
    durum = np.array([None, "open", "permanently_closed", None, None, None], dtype=object)
    plat = np.array([0.0, 10 * M, 1000 * M, 5000 * M, 5000 * M, 0.0])
    plng = np.zeros(6)
    ozet, sayi = ss.sayim_ozeti(kat, durum, lat, lng, plat, plng, np.array([True, True, False]), 100.0,
                                yakin=("pilates_studio", "yoga_studio", "fitness_center"))
    assert ozet["kayit"] == 3
    assert ozet["operating_status"] == {"bos": 1, "open": 1, "permanently_closed": 1}
    assert ozet["yakin_kategori_kayit"] == {"pilates_studio": 1, "yoga_studio": 1, "fitness_center": 0}
    assert list(sayi) == [2, 1, 0]
    assert ozet["aday_hucre"] == 2 and ozet["aday_10dk_sifir"] == 0 and ozet["aday_10dk_maks"] == 2


def test_sayim_ozeti_bos_aday():
    ozet, _ = ss.sayim_ozeti(np.array(["gym"], dtype=object), np.array([None], dtype=object), np.array([0.0]), np.array([0.0]),
                             np.array([0.0]), np.array([0.0]), np.array([False]), 100.0, yakin=())
    assert ozet["aday_hucre"] == 0 and ozet["aday_10dk_ortalama"] is None


def test_primary_dizi_ve_hucre_sayimi():
    p = ss.primary_dizi([{"primary": "gym"}, None, {"primary": None}])
    assert list(p) == ["gym", None, None]
    assert ss.hucre_sayimi(None, np.array(["a", "a", "b"])) == (2, 2)
    assert ss.hucre_sayimi(None, np.array([])) == (0, 0)


def test_gercek_sayim_dosyasi_ad_icermez():
    o = json.loads((KOK / "models/spor_salonu_sayim_istanbul.json").read_text(encoding="utf-8"))
    assert o["ad_sutunu_okundu"] is False and o["kayit"] == 4426 and o["hedef_kategori"] == "gym"
    assert all(isinstance(v, int) for v in o["yakin_kategori_kayit"].values())
