"""tools/merkezilik_temel_cizgi.py testleri (Faz 5, Adım 5.6 B'ye ek: yalnızca-merkezilik temel çizgisi). Veriler UYDURMADIR; ağ yok.
Diskteki sonuç ve rapor testleri, dosyalar yoksa atlanır."""
import json
import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest

_KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_KOK / "tools"))
import geriye_test as gt  # noqa: E402
import merkezilik_temel_cizgi as mt  # noqa: E402

_JSON = _KOK / "models" / "merkezilik_temel_cizgi_istanbul.json"
_RAPOR = _KOK / "reports" / "merkezilik-temel-cizgi.md"


# ------------------------------------------------------------------ uydurma veri
def _hucreler(n=60):
    out = []
    for i in range(n):
        lat = 41.0 + 0.05 * (i % 6) + 0.0007 * i
        lng = 29.0 + 0.05 * (i // 6 % 6) + 0.0009 * i
        out.append(h3.latlng_to_cell(lat, lng, 9))
    assert len(set(out)) == n
    return out


def _veri(n=60, seed=7, merkez_y_ile=False):
    rng = np.random.default_rng(seed)
    hucre = _hucreler(n)
    y = rng.random(n) * 1000 + np.arange(n)
    ozel = pd.DataFrame({"nufus_10dk": rng.random(n), "poi_10dk": rng.random(n)}, index=pd.Index(hucre, name="h3"))
    endeks = {t: rng.random(n) * 100 for t in mt.TURLER}
    merkez = {t: (y.copy() if merkez_y_ile else rng.random(n) * 50) for t in mt.TURLER}
    return hucre, y, ozel, endeks, merkez


# ------------------------------------------------------------------ kategori kümeleri
def _pozitif_json():
    return {"tur": {"market": {"kategoriler": ["grocery_store", "discount_store"]},
                    "kafe_restoran": {"kategoriler": ["cafe", "restaurant"]},
                    "ticari_ofis": {"kategoriler": ["corporate_or_business_office", "coworking_space"]},
                    "yazilim_ofisi": {"kategoriler": ["information_technology_company", "software_development"]}},
            "tanim2": {"tur": {"ticari_ofis": {"kategoriler": ["corporate_or_business_office"]},
                               "yazilim_ofisi": {"kategoriler": ["software_development"]}}}}


def test_kesin_kume_tanim2_varsa_onu_alir_yoksa_tanim1():
    pj = _pozitif_json()
    assert mt.kesin_kume(pj, "market")[0] == ("discount_store", "grocery_store")
    assert mt.kesin_kume(pj, "kafe_restoran")[0] == ("cafe", "restaurant")
    assert mt.kesin_kume(pj, "ticari_ofis")[0] == ("corporate_or_business_office",)
    assert mt.kesin_kume(pj, "yazilim_ofisi")[0] == ("software_development",)
    assert mt.kesin_kume(pj, "ticari_ofis")[1] == "tanim2" and mt.kesin_kume(pj, "market")[1] == "tanim1"


def test_kesin_kume_yoksa_hata():
    with pytest.raises(mt.MerkezilikHatasi):
        mt.kesin_kume({"tur": {}}, "market")


def test_kume_profilden_farkliysa_uyari_listesi():
    """Kafe-restoran ve market kümeleri profildeki rakip_kumelesme.kategoriler ile aynı olmalı; fark bildirilir."""
    pj = _pozitif_json()
    profil = {"market": ("discount_store", "grocery_store"), "kafe_restoran": ("cafe", "restaurant", "coffee_shop")}
    f = mt.profil_ile_karsilastir(pj, profil)
    assert f == [("kafe_restoran", ("cafe", "restaurant"), ("cafe", "coffee_shop", "restaurant"))]
    assert mt.profil_ile_karsilastir(pj, {"market": ("discount_store", "grocery_store")}) == []


# ------------------------------------------------------------------ sayım ve merkezilik
def test_kendi_sayim_615_metre_icindekini_sayar():
    # 0,005 derece enlem ~ 556 m (içeride), 0,0065 derece ~ 723 m (dışarıda)
    lat0, lng0 = 41.0, 29.0
    poi_lat = np.array([lat0 + 0.005, lat0 - 0.005, lat0 + 0.0065, lat0, lat0 + 0.2])
    poi_lng = np.array([lng0, lng0, lng0, lng0, lng0])
    s = mt.kendi_sayim([lat0], [lng0], poi_lat, poi_lng)
    assert s.tolist() == [3]
    assert s.dtype == np.int64


def test_kendi_sayim_bos_poi_sifir():
    s = mt.kendi_sayim([41.0, 41.1], [29.0, 29.0], np.array([]), np.array([]))
    assert s.tolist() == [0, 0]


def test_yaricap_615_4_metre():
    assert mt.YARICAP_M == pytest.approx(10 * 80.0 / 1.3)


def test_merkezilik_skoru_fark_ve_negatif_hata():
    m = mt.merkezilik_skoru(np.array([10.0, 5.0, 7.0]), np.array([3, 5, 0]))
    assert m.tolist() == [7.0, 0.0, 7.0]
    with pytest.raises(Exception):
        mt.merkezilik_skoru(np.array([2.0]), np.array([3]))


# ------------------------------------------------------------------ analiz çekirdeği
def test_analiz_dort_tur_ve_tek_cekim():
    hucre, y, ozel, endeks, merkez = _veri()
    s = mt.analiz(hucre, y, ozel, endeks, merkez)
    assert list(s["endeks"]) == [mt.ENDEKS_ANAHTARI[t] for t in mt.TURLER]
    assert s["bootstrap"]["n"] == 1000 and s["bootstrap"]["seed"] == 20261220
    assert s["bootstrap"]["birim_sayisi"] == 60 and s["bootstrap"]["blok_sayisi"] >= 2
    for ek, e in s["endeks"].items():
        assert set(e["temel_cizgi"]) == {"nufus_10dk", "poi_10dk", "merkezilik"}
        for c, t in e["temel_cizgi"].items():
            assert t["fark_nokta"] == pytest.approx(e["spearman"] - t["spearman"])
            assert t["fark_yorumu"] in ("ayırt edilemiyor", "temel çizgiden yüksek", "temel çizgiden düşük")


def test_merkezilik_cizgisi_her_turde_kendi_serisini_kullanir():
    hucre, y, ozel, endeks, merkez = _veri()
    merkez["market"] = y.copy()                     # yalnızca market merkezilik serisi yolcuyla aynı sıralı
    s = mt.analiz(hucre, y, ozel, endeks, merkez)
    assert s["endeks"]["market_tek"]["temel_cizgi"]["merkezilik"]["spearman"] == pytest.approx(1.0)
    assert s["endeks"]["kafe_restoran"]["temel_cizgi"]["merkezilik"]["spearman"] == pytest.approx(gt.spearman(merkez["kafe_restoran"], y))


def test_seri_eklemek_eski_serilerin_sonucunu_degistirmez_ayni_cekim():
    hucre, y, ozel, endeks, merkez = _veri()
    a = mt.analiz(hucre, y, ozel, endeks, merkez)
    merkez2 = dict(merkez)
    merkez2["market"] = merkez["market"][::-1].copy()   # yalnızca market merkezilik serisi değişti
    b = mt.analiz(hucre, y, ozel, endeks, merkez2)
    for ek in ("kafe_restoran", "ticari_ofis", "yazilim_ofisi", "market_tek"):
        assert a["endeks"][ek]["spearman"] == b["endeks"][ek]["spearman"]
        assert a["endeks"][ek]["aralik"] == b["endeks"][ek]["aralik"]
        for c in ("nufus_10dk", "poi_10dk"):
            assert a["endeks"][ek]["temel_cizgi"][c] == b["endeks"][ek]["temel_cizgi"][c]
    assert a["endeks"]["kafe_restoran"]["temel_cizgi"]["merkezilik"] == b["endeks"]["kafe_restoran"]["temel_cizgi"]["merkezilik"]


def test_tekrarlanabilir():
    hucre, y, ozel, endeks, merkez = _veri()
    a = mt.analiz(hucre, y, ozel, endeks, merkez)
    b = mt.analiz(hucre, y, ozel, endeks, merkez)
    assert json.dumps(mt.gb._temiz(a), sort_keys=True) == json.dumps(mt.gb._temiz(b), sort_keys=True)


def test_negatif_merkezilik_veya_nan_hata():
    hucre, y, ozel, endeks, merkez = _veri()
    merkez["ticari_ofis"] = merkez["ticari_ofis"].copy()
    merkez["ticari_ofis"][3] = -1.0
    with pytest.raises(Exception):
        mt.analiz(hucre, y, ozel, endeks, merkez)
    hucre, y, ozel, endeks, merkez = _veri()
    endeks["kafe_restoran"] = endeks["kafe_restoran"].copy()
    endeks["kafe_restoran"][0] = np.nan
    with pytest.raises(Exception):
        mt.analiz(hucre, y, ozel, endeks, merkez)


def test_uzunluk_uyusmazligi_hata():
    hucre, y, ozel, endeks, merkez = _veri()
    merkez["market"] = merkez["market"][:-1]
    with pytest.raises(Exception):
        mt.analiz(hucre, y, ozel, endeks, merkez)


# ------------------------------------------------------------------ sağlama (birebir)
def _eski_gibi(s):
    """analiz sonucundan, eski dosyadaki yaya_akisi yapısına benzer (yalnızca karşılaştırılan alanlar) bir sözlük."""
    e = {}
    for ek, o in s["endeks"].items():
        e[ek] = {"spearman": o["spearman"], "aralik": o["aralik"], "karar": o["karar"],
                 "temel_cizgi": {c: o["temel_cizgi"][c] for c in ("nufus_10dk", "poi_10dk")}}
    return {"endeks": e, "nokta": {c: s["nokta"][c] for c in ("nufus_10dk", "poi_10dk")}}


def test_saglama_ayniysa_fark_yok_degisirse_yakalar():
    hucre, y, ozel, endeks, merkez = _veri()
    s = mt.analiz(hucre, y, ozel, endeks, merkez)
    eski = json.loads(json.dumps(mt.gb._temiz(_eski_gibi(s))))
    assert mt.eski_ile_karsilastir(s, eski) == []
    eski["endeks"]["kafe_restoran"]["spearman"] += 1e-12
    f = mt.eski_ile_karsilastir(s, eski)
    assert len(f) == 1 and "kafe_restoran" in f[0][0]
    eski["nokta"]["poi_10dk"] += 1e-12
    assert len(mt.eski_ile_karsilastir(s, eski)) == 2


def test_saglama_eksik_endeks_fark_sayilir():
    hucre, y, ozel, endeks, merkez = _veri()
    s = mt.analiz(hucre, y, ozel, endeks, merkez)
    eski = json.loads(json.dumps(mt.gb._temiz(_eski_gibi(s))))
    eski["endeks"]["olmayan"] = {"spearman": 0.1}
    assert any("olmayan" in f[0] for f in mt.eski_ile_karsilastir(s, eski))


# ------------------------------------------------------------------ rapor ve disk
def _sahte_json():
    hucre, y, ozel, endeks, merkez = _veri()
    s = mt.analiz(hucre, y, ozel, endeks, merkez)
    kat = {t: {"kume": ["a", "b"], "kaynak": "tanim1", "kaynak_dosya": "uydurma", "pozitif_poi": 10, "birim_kendi_ortanca": 1.0,
               "birim_merkezilik_ortanca": 5.0} for t in mt.TURLER}
    s54 = {t: {"pozitif_poi": 10, "kendi_toplam": 3.0, "duzeltilmis_toplam": 7.0, "kendi_toplam_5_4a": 3.0, "duzeltilmis_toplam_5_4a": 7.0} for t in mt.TURLER}
    s54["yazilim_ofisi"] = {"pozitif_poi": 10, "kendi_toplam": 3.0, "duzeltilmis_toplam": 7.0}
    return {"meta": {"sehir": "uydurma", "seed": 20261220, "calisma_zamani": "2026-12-19T00:00:00+03:00", "overture_surum": "uydurma", "yaricap_m": mt.YARICAP_M,
                     "yurume_dk": 10, "hiz_m_dk": 80.0, "dolasim": 1.3},
            "birimler": {"analiz_birimi": 60, "toplam_birim": 65, "blok_sayisi": s["bootstrap"]["blok_sayisi"], "farkli_hucre": 60},
            "yaya_akisi": s, "kategoriler": kat, "profil_kume_farki": [{"tur": "ticari_ofis", "kesin": ["a"], "profil": ["a", "b"]}],
            "denetimler": [{"ad": "uydurma denetim", "sonuc": True, "deger": 1}],
            "saglama": {"fark_sayisi": 0, "karsilastirilan": "uydurma.json", "karsilastirilan_seri": ["nufus_10dk"], "saglama_5_4a": s54,
                        "toplam_poi_uyumsuz_hucre": 0},
            "girdiler": {"esit": {"x": True}, "aday_hucre_sayisi": 100}}


def test_ilk_tablo_dort_satir_ve_basliklar():
    j = _sahte_json()
    L = mt.ilk_tablo(j)
    assert len(L) == 2 + 4
    assert "Yalnızca merkezilik" in L[0] and "Yalnızca nüfus" in L[0] and "Toplam POI" in L[0]
    assert all(satir.startswith("|") for satir in L)
    for ad in ("Market", "Kafe-restoran", "Ticari ofis", "Yazılım ofisi"):
        assert any(satir.startswith(f"| {ad} |") for satir in L[2:])


def test_rapor_bolumleri_ve_yasak_sozcuk_yok():
    j = _sahte_json()
    r = mt.rapor_uret(j)
    for b in ("Durum", "Girdi", "Çıktı", "Ne yapıldı", "Doğrulama", "Bilinmeyenler"):
        assert f"## {b}" in r or any(l.startswith("## ") and b in l for l in r.splitlines())
    assert "eşik kararını değiştirmez" in r.lower()
    for s in mt.YASAK_SOZCUKLER:
        assert s not in r.lower()


def test_rapor_sonradan_eklenen_bilgi_amacli_ifadesini_tasir():
    r = mt.rapor_uret(_sahte_json())
    assert "**Sonradan eklenen bilgi amaçlı karşılaştırma:**" in r
    assert "**Bilgi amaçlı ektir:**" not in r
    cumle = "Bu tablo sonradan eklenen bilgi amaçlı karşılaştırmadır; yaya akışı sonuçları bilindikten sonra hesaplandı."
    assert r.count(cumle) == 2                                  # tablonun hemen üstünde ve Bilinmeyenler > Önceden bilinenler
    satirlar = r.splitlines()
    i = next(k for k, l in enumerate(satirlar) if l.startswith("| İş türü | Endeks Spearman"))
    assert satirlar[i - 2] == cumle and satirlar[i - 1] == ""
    assert any(l.startswith("- **Önceden bilinenler:** " + cumle) for l in satirlar)


def test_rapor_cizgi_cumlesi_duzeltilmis_ve_bagimsiz_kanit_uyarisi_var():
    r = mt.rapor_uret(_sahte_json())
    assert "yalnızca çizginin kendi düzeyini gösterir; endeksle karşılaştırma fark sütunlarındadır." in r
    assert "yaya akışıyla uyumunun endeksinkinden" not in r
    assert "iki bağımsız kanıt sayılmamalıdır." in r


@pytest.mark.parametrize("var", ["json", "rapor", "ikisi"])
def test_main_ezme_denetimi_yazmadan_once_biri_varsa_hicbiri_yazilmaz(tmp_path, monkeypatch, var):
    (tmp_path / "models").mkdir()
    (tmp_path / "reports").mkdir()
    yj, yr = tmp_path / "models" / "merkezilik_temel_cizgi_uydurma.json", tmp_path / "reports" / "merkezilik-temel-cizgi.md"
    if var in ("json", "ikisi"):
        yj.write_text("ESKI-JSON", encoding="utf-8")
    if var in ("rapor", "ikisi"):
        yr.write_text("ESKI-RAPOR", encoding="utf-8")
    cagri = []
    monkeypatch.setattr(mt, "KOK", tmp_path)
    monkeypatch.setattr(mt, "calistir", lambda sehir: cagri.append(sehir) or _sahte_json())
    with pytest.raises(mt.MerkezilikHatasi):
        mt.main(["--sehir", "uydurma"])
    assert cagri == []                                              # hesap bile başlamadı
    assert (yj.read_text(encoding="utf-8") if yj.exists() else None) == ("ESKI-JSON" if var in ("json", "ikisi") else None)
    assert (yr.read_text(encoding="utf-8") if yr.exists() else None) == ("ESKI-RAPOR" if var in ("rapor", "ikisi") else None)


def test_main_hicbiri_yoksa_ikisini_de_yazar(tmp_path, monkeypatch):
    (tmp_path / "models").mkdir()
    (tmp_path / "reports").mkdir()
    monkeypatch.setattr(mt, "KOK", tmp_path)
    monkeypatch.setattr(mt, "calistir", lambda sehir: _sahte_json())
    assert mt.main(["--sehir", "uydurma"]) == 0
    assert (tmp_path / "models" / "merkezilik_temel_cizgi_uydurma.json").exists()
    assert (tmp_path / "reports" / "merkezilik-temel-cizgi.md").exists()


@pytest.mark.skipif(not _JSON.exists(), reason="sonuç dosyası yok")
def test_disk_sonuc_244_birim_dort_tur_ve_saglama_birebir():
    j = json.loads(_JSON.read_text(encoding="utf-8"))
    assert j["birimler"]["analiz_birimi"] == 244
    assert j["saglama"]["fark_sayisi"] == 0
    assert "Sonradan eklenen bilgi amaçlı karşılaştırma" in j["meta"]["bilgi_amacli"]
    assert len(j["yaya_akisi"]["endeks"]) == 4
    for ek, e in j["yaya_akisi"]["endeks"].items():
        mc = e["temel_cizgi"]["merkezilik"]
        assert -1 <= mc["spearman"] <= 1


@pytest.mark.skipif(not _RAPOR.exists(), reason="rapor yok")
def test_disk_rapor_yasak_sozcuk_yok():
    r = _RAPOR.read_text(encoding="utf-8").lower()
    for s in mt.YASAK_SOZCUKLER:
        assert s not in r
