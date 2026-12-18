"""tools/yerlesim.py, yerlesim_calistir.py, yerlesim_rapor.py testleri. Uydurma iş türü adları ve uydurma veri kullanılır
(gerçek veri, işletme adı yok); iş türü adına göre sabit dallanma olmadığı başka bir iş türü adıyla sınanır."""
import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import dogrulama as dg
import yerlesim as ym
import yerlesim_calistir as yc
import yerlesim_rapor as yr


# ---------------- uydurma girdi ----------------
def _b(ad, aile, tanim, isaret="+", durum="mevcut", agirlik=0.2):
    return {"ad": ad, "aile": aile, "tanim": tanim, "veri_durumu": durum, "isaret": isaret, "agirlik": agirlik}


KAT = "taxonomy.primary ∈ ['kat_a', 'kat_b'] sayısı"
KAT_Z = "taxonomy.primary ∈ ['kat_z'] sayısı"


def profiller():
    return {
        "ornek_hizmet": {"is_turu": "ornek_hizmet", "rakip_kumelesme": {"kategoriler": ["kat_a", "kat_b"]}, "bilesenler": [
            _b("sayi_a", "talep", "nufus_10dk"), _b("sayi_b", "refah", "isik (VIIRS)"), _b("sayi_c", "hareketlilik", "poi_10dk"),
            _b("sayi_d", "kumelesme_ailesi", KAT, isaret="kumelesme", durum="uretilecek")]},
        "diger_tur": {"is_turu": "diger_tur", "rakip_kumelesme": {"kategoriler": ["kat_z"]}, "bilesenler": [
            _b("e", "ulasim", KAT_Z, durum="uretilecek"), _b("f", "talep", "nufus_10dk"), _b("g", "hareketlilik", "poi_10dk", isaret="+"),
            _b("h", "kumelesme_ailesi", "taxonomy.primary ∈ ['kat_y'] sayısı", isaret="kumelesme", durum="uretilecek")]},
    }


def izgara_h3(n_yan=45, adim=0.012):
    import h3
    lat0, lng0 = 40.8, 28.6
    return np.array([h3.latlng_to_cell(lat0 + i * adim, lng0 + j * adim, 9) for i in range(n_yan) for j in range(n_yan)], dtype=object)


def uydurma_girdi(tur="ornek_hizmet", sid=3, n_yan=45, ters_isaret_h=False):
    h3 = izgara_h3(n_yan)
    h3 = np.array(sorted(set(h3.tolist())), dtype=object)
    n = len(h3)
    rng = np.random.default_rng(sid)
    nufus = np.round(rng.lognormal(6, 1.2, n))
    isik = rng.lognormal(3, 0.6, n)
    poi_toplam = np.round(rng.lognormal(3, 1.1, n))
    kendi = np.minimum(poi_toplam, rng.poisson(np.log1p(poi_toplam) / 2))
    poi_duz = poi_toplam - kendi
    z = -4.0 + 0.9 * np.log1p(nufus) / 3 + 0.8 * np.log1p(poi_duz) / 2
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    p = profiller()
    if tur != "ornek_hizmet":
        p = {tur: {**p["ornek_hizmet"], "is_turu": tur}, "diger_tur": p["diger_tur"]}
    d1 = pd.DataFrame({"sayi_a": nufus, "sayi_b": isik, "sayi_c": poi_toplam, "sayi_d": rng.poisson(1, n).astype(float)})
    d2 = pd.DataFrame({"e": rng.poisson(2, n).astype(float), "f": nufus, "g": poi_toplam, "h": rng.poisson(1, n).astype(float)})
    kay = {tur: ym.kayit_yukle_formatsiz([(None, d1)], tur, list(d1.columns), onek=""),
           "diger_tur": ym.kayit_yukle_formatsiz([(None, d2)], "diger_tur", list(d2.columns), onek="")}
    end = {"form_x": {"endeks": rng.random(n) * 100, "ham_skor": rng.random(n)}, "form_y": {"endeks": rng.random(n) * 100, "ham_skor": rng.random(n)}}
    return {"is_turu": tur, "sehir": "uydurma", "h3": h3, "y": y, "profiller": p, "pozitif_kume": ("kat_a", "kat_b"), "kayitlar": kay,
            "poi_duz": poi_duz, "poi_kendi_haric": np.maximum(poi_duz - rng.poisson(1, n), 0), "nufus10": nufus, "poi10": poi_toplam,
            "endeksler": end, "bloklar": {6: dg.blok_ata(h3, 6), 5: dg.blok_ata(h3, 5)},
            "ortak": ["sayi_a", "sayi_b"], "ozgu": ["sayi_c"],
            "sizinti_5_4a": {"cikacak_tam": ["sayi_d"], "degistirilecek": ["sayi_c"], "kalacak_ozgu_duz": ["sayi_c"], "kalacak_ortak_duz": ["sayi_a", "sayi_b"],
                             "kalacak_ozgu": []},
            "tutarlilik": {"pozitif_hucre": int(y.sum()), "pozitif_hucre_5_4a": int(y.sum()), "pozitif_poi": int(y.sum()), "pozitif_poi_5_4a": int(y.sum()),
                           "duzeltilmis_poi_toplam": float(poi_duz.sum()), "kendi_poi_toplam": float(kendi.sum())},
            "kalite_notu": "uydurma kalite notu", "kendi_pay": 0.02, "overture_surum": "uydurma"}


@pytest.fixture
def hafif(monkeypatch):
    """Küçük ızgara ve az ağaç: testleri hızlandırır (kodun mantığı aynı)."""
    monkeypatch.setattr(ym, "LOJ_C", (0.1, 1.0))
    monkeypatch.setattr(ym, "AGAC_OGRENME", (0.1,))
    monkeypatch.setattr(ym, "AGAC_YAPRAK", (7, 15))
    monkeypatch.setattr(ym, "AGAC_MIN_ORNEK", (20,))
    monkeypatch.setattr(ym, "AGAC_ISLEM_SAYISI", 20)


# ---------------- özellik kümesi ----------------
def test_isaret_monoton():
    assert [ym.isaret_monoton(x) for x in ("+", "-", "−", "kumelesme", "kisitsiz")] == [1, -1, -1, 0, 0]
    with pytest.raises(ym.YerlesimHatasi):
        ym.isaret_monoton("?")


def test_hedef_ozellikleri_sizinti_ve_poi_degisimi():
    g = uydurma_girdi()
    ozel, cikan = ym.hedef_ozellikleri("ornek_hizmet", g["profiller"], g["kayitlar"], g["pozitif_kume"], g["poi_duz"])
    assert [o["ad"] for o in ozel] == ["sayi_a", "sayi_b", "sayi_c"]
    assert [c["bilesen"] for c in cikan] == ["sayi_d"]              # kendi kategorisinden türeyen çıkar
    c = next(o for o in ozel if o["ad"] == "sayi_c")
    assert c["poi_duzeltilmis"] and np.array_equal(c["degerler"], g["poi_duz"])
    assert not next(o for o in ozel if o["ad"] == "sayi_a")["poi_duzeltilmis"]
    assert [o["mono"] for o in ozel] == [1, 1, 1]


def test_genisletilmis_ozellikler_kural_dedupe_isaret():
    g = uydurma_girdi()
    ozel, cikan = ym.genisletilmis_ozellikler("ornek_hizmet", g["profiller"], g["kayitlar"], g["pozitif_kume"], g["poi_duz"])
    adlar = [o["ad"] for o in ozel]
    assert adlar == ["ornek_hizmet.sayi_a", "ornek_hizmet.sayi_b", "ornek_hizmet.sayi_c", "diger_tur.e", "diger_tur.h"]
    assert [c["bilesen"] for c in cikan] == ["sayi_d"]
    a = ozel[0]
    assert a["kaynaklar"] == ["ornek_hizmet.sayi_a", "diger_tur.f"]      # birebir aynı sütun bir kez
    assert ozel[2]["kaynaklar"] == ["ornek_hizmet.sayi_c", "diger_tur.g"] and ozel[2]["poi_duzeltilmis"]
    assert next(o for o in ozel if o["ad"] == "diger_tur.h")["mono"] == 0     # kümeleşme -> monoton kısıt yok


def test_genisletilmis_cakisan_isaret_kisitsiz():
    g = uydurma_girdi()
    g["profiller"]["diger_tur"]["bilesenler"][1] = _b("f", "talep", "nufus_10dk", isaret="-")
    ozel, _ = ym.genisletilmis_ozellikler("ornek_hizmet", g["profiller"], g["kayitlar"], g["pozitif_kume"], g["poi_duz"])
    a = ozel[0]
    assert a["isaret"] == "kisitsiz" and a["mono"] == 0


def test_ozellik_matrisi_hatalari():
    with pytest.raises(ym.YerlesimHatasi):
        ym.ozellik_matrisi([])
    with pytest.raises(ym.YerlesimHatasi):
        ym.ozellik_matrisi([{"degerler": np.array([1.0, -1.0])}])
    with pytest.raises(ym.YerlesimHatasi):
        ym.ozellik_matrisi([{"degerler": np.array([1.0, np.nan])}])


def test_alt_kume_ve_hata():
    g = uydurma_girdi()
    ozel, _ = ym.hedef_ozellikleri("ornek_hizmet", g["profiller"], g["kayitlar"], g["pozitif_kume"], g["poi_duz"])
    assert [o["ad"] for o in ym.alt_kume(ozel, ["sayi_c", "sayi_a"])] == ["sayi_a", "sayi_c"]
    with pytest.raises(ym.YerlesimHatasi):
        ym.alt_kume(ozel, ["yok"])


def test_kayit_yukle_formatsiz_format_bagimli_bilesen():
    a = pd.DataFrame({"ham_x": [1.0, 2.0], "ham_y": [1.0, 2.0]})
    b = pd.DataFrame({"ham_x": [1.0, 2.0], "ham_y": [5.0, 6.0]})
    k = ym.kayit_yukle_formatsiz([("f1", a), ("f2", b)], "p", ["x", "y"])
    assert [(r["bilesen"], r["format"]) for r in k] == [("x", None), ("y", "f1"), ("y", "f2")]


# ---------------- model kurulumu ----------------
def test_agac_motoru_yedek():
    assert ym.agac_motoru("hist_gradient_boosting") == "hist_gradient_boosting"
    assert ym.agac_motoru("lightgbm") == "lightgbm"
    assert ym.agac_motoru() in ("lightgbm", "hist_gradient_boosting")


@pytest.mark.parametrize("motor", ["lightgbm", "hist_gradient_boosting"])
def test_agac_monoton_kisit_her_iki_motor(motor, hafif):
    if motor == "lightgbm":
        pytest.importorskip("lightgbm")
    rng = np.random.default_rng(0)
    X = np.column_stack([rng.random(3000) * 10, rng.random(3000) * 10])
    y = (rng.random(3000) < 1 / (1 + np.exp(-(0.5 * X[:, 0] - 3 * X[:, 1] / 3)))).astype(int)
    m = ym.model_kur(ym.TUR_AGAC, ym.VARSAYILAN_AGAC, [1, -1], motor).fit(X, y)
    izgara = np.linspace(0, 10, 50)
    p0 = m.predict_proba(np.column_stack([izgara, np.full(50, 5.0)]))[:, 1]
    p1 = m.predict_proba(np.column_stack([np.full(50, 5.0), izgara]))[:, 1]
    assert (np.diff(p0) >= -1e-12).all()      # birinci özellikte artan
    assert (np.diff(p1) <= 1e-12).all()       # ikinci özellikte azalan


def test_lojistik_on_islem_yalniz_egitimden_ogrenir():
    rng = np.random.default_rng(1)
    X = np.abs(rng.normal(5, 2, (200, 2)))
    y = (rng.random(200) < 0.4).astype(int)
    m = ym.model_kur(ym.TUR_LOJ, {"C": 1.0}, [1, 1], "lightgbm").fit(X[:150], y[:150])
    sc = m.named_steps["std"]
    z = np.log1p(X[:150])
    assert np.allclose(sc.mean_, z.mean(axis=0)) and np.allclose(sc.scale_, z.std(axis=0))


def test_model_kur_bilinmeyen_tur():
    with pytest.raises(ym.YerlesimHatasi):
        ym.model_kur("x", {}, [1], "lightgbm")


def test_izgaralar_sabit():
    loj, agac = ym.ayar_izgaralari()
    assert [a["C"] for a in loj] == [0.01, 0.1, 1.0, 10.0]
    assert len(agac) == 8 and {(a["ogrenme_hizi"], a["yaprak"], a["min_ornek"]) for a in agac} == {
        (lr, y, m) for lr in (0.05, 0.1) for y in (15, 31) for m in (20, 100)}


# ---------------- iç içe CV ----------------
def _ozel(g, tur="ornek_hizmet"):
    return ym.hedef_ozellikleri(tur, g["profiller"], g["kayitlar"], g["pozitif_kume"], g["poi_duz"])[0]


def test_ic_sec_az_pozitif_varsayilan(hafif):
    g = uydurma_girdi()
    X = ym.ozellik_matrisi(_ozel(g))
    y = np.zeros(len(X), dtype=int)
    y[:10] = 1                                   # çok az pozitif
    s = ym.ic_sec(X, y, g["bloklar"][6], [1, 1, 1], "hist_gradient_boosting")
    assert s["az_pozitif"] and s["tur"] == "lojistik" and s["loj_ayar"] == {"C": 1.0}
    assert s["agac_ayar"] == {"ogrenme_hizi": 0.1, "yaprak": 31, "min_ornek": 20} and s["ic_pr_auc"] is None


def test_ic_sec_normal(hafif):
    g = uydurma_girdi()
    X = ym.ozellik_matrisi(_ozel(g))
    s = ym.ic_sec(X, g["y"], g["bloklar"][6], [1, 1, 1], "hist_gradient_boosting")
    assert not s["az_pozitif"] and len(s["ic_pr_auc"]["lojistik"]) == 2 and len(s["ic_pr_auc"]["agac"]) == 2
    assert s["loj_ayar"]["C"] in (0.1, 1.0) and s["tur"] in ("lojistik", "agac")


def test_cv_dis_test_etiketleri_secime_ve_modele_girmez(hafif):
    """Dış katlama 0'ın test hücrelerinin etiketleri değiştirilirse, o katlamanın iç seçimi ve bölme dışı skorları DEĞİŞMEMELİ."""
    g = uydurma_girdi()
    ozel = _ozel(g)
    y1 = g["y"].copy()
    kat = dg.katlama_ata(g["bloklar"][6], ym.DIS_KAT, ym.SEED_DIS)
    y2 = y1.copy()
    y2[kat == 0] = 1 - y2[kat == 0]
    s1, d1 = ym.cv_calistir(ozel, y1, g["bloklar"][6], "hist_gradient_boosting", perm=False)
    s2, d2 = ym.cv_calistir(ozel, y2, g["bloklar"][6], "hist_gradient_boosting", perm=False)
    assert s1["katlamalar"][0]["secim"] == s2["katlamalar"][0]["secim"]
    assert np.allclose(d1["oof_lojistik"][kat == 0], d2["oof_lojistik"][kat == 0])
    assert np.allclose(d1["oof_agac"][kat == 0], d2["oof_agac"][kat == 0])
    assert not np.allclose(d1["oof_lojistik"][kat != 0], d2["oof_lojistik"][kat != 0])   # diğer katlamalar etiketi gördü


def test_cv_yapi_ve_blok_butunlugu(hafif):
    g = uydurma_girdi()
    ozel = _ozel(g)
    s, d = ym.cv_calistir(ozel, g["y"], g["bloklar"][6], "hist_gradient_boosting", perm=True)
    assert not np.isnan(d["oof_secilen"]).any() and not np.isnan(d["katki"]).any()
    assert sum(s["kat_sayilari"]) == len(g["y"]) and len(s["katlamalar"]) == 5
    # aynı blok tek katlamada
    for b in set(g["bloklar"][6].tolist()):
        assert len(set(d["kat"][g["bloklar"][6] == b].tolist())) == 1
    for f in s["katlamalar"]:
        assert len(f["perm_importance"]["ortalama"]) == 3 and len(f["isaret"]) == 3
    assert s["final_tur"] in ("lojistik", "agac") and sum(s["tur_sayimi"].values()) == 5
    s2, d2 = ym.cv_calistir(ozel, g["y"], g["bloklar"][6], "hist_gradient_boosting", perm=False)
    assert np.array_equal(d["oof_secilen"], d2["oof_secilen"])           # sabit seed: tekrarlanabilir


def test_isaret_kontrol_ihlal():
    ozel = [{"ad": "a", "isaret": "+", "mono": 1}, {"ad": "b", "isaret": "-", "mono": -1}, {"ad": "c", "isaret": "kumelesme", "mono": 0}]
    r = ym.isaret_kontrol([-0.5, -0.5, -0.5], ozel)
    assert [x["ihlal"] for x in r] == [True, False, None]


# ---------------- ölçüt kümesi, eşik, ifade kuralı ----------------
def test_olcut_seti_alanlari_ve_pi_tanimsiz():
    rng = np.random.default_rng(0)
    y = (rng.random(400) < 0.6).astype(int)
    s = y + rng.normal(0, 1, 400)
    o = ym.olcut_seti(y, s, float(y.mean()), np.arange(400) % 5)
    assert set(o["pi_duzeltme"]) == {"0.5", "0.75", "1"}
    assert "tanimsiz" in o["pi_duzeltme"]["0.5"] and "auc" in o["pi_duzeltme"]["1"]       # pi_lab 0,6 -> c=0,5'te pi >= 1
    assert len(o["katlama_isabet"]) == 5 and o["lift"] == pytest.approx(o["ilk10_isabet"] / 0.1)


def test_esik_tablosu_kararlari():
    e = ym.esik_tablosu(0.21, 0.15, 0.20)
    assert [x["karar"] for x in e] == ["geçti", "yapılamadı", "geçti"]
    e = ym.esik_tablosu(0.20, 0.10, 0.10)
    assert e[0]["karar"] == "geçti"                                    # tam 2 x beklenti
    assert ym.esik_tablosu(0.1999, 0.1, 0.1)[0]["karar"] == "geçmedi"
    e = ym.esik_tablosu(0.30, 0.30, 0.10)
    assert e[2]["karar"] == "geçmedi" and e[2]["nufus_gecti"] is False and e[2]["merkezilik_gecti"] is True   # eşitlik geçmek değildir
    assert ym.esik_tablosu(0.3, 0.1, 0.1)[1]["karar"] == "yapılamadı"


def test_esik_ifadesi_kurali():
    """Ana model değeri aşmazken duyarlılık modeli aşarsa 'eşik geçildi' YAZILMAZ; 'duyarlılık analizinde fark var' yazılır."""
    t = ym.esik_ifadesi(False, True)
    assert "duyarlılık analizinde fark var" in t and "eşik geçildi" not in t.lower() and "geçti" not in t.lower()
    assert "duyarlılık analizinde fark var" in ym.esik_ifadesi(True, False)
    assert "fark var" not in ym.esik_ifadesi(True, True) and "fark var" not in ym.esik_ifadesi(False, False)
    for a in (True, False):
        for b in (True, False):
            for k in ym.YASAK_IFADELER:
                assert k not in ym.esik_ifadesi(a, b).lower()


def test_duyarlilik_metni_denetle():
    ym.duyarlilik_metni_denetle("duyarlılık analizinde fark var", False)
    ym.duyarlilik_metni_denetle("eşik geçildi", True)           # ana model geçtiyse sorun değil
    with pytest.raises(ym.YerlesimHatasi):
        ym.duyarlilik_metni_denetle("Genişletilmiş model eşik geçildi.", False)
    with pytest.raises(ym.YerlesimHatasi):
        ym.duyarlilik_metni_denetle("Eşiği geçti", False)


def test_histogram_ve_katki_sayimi():
    h = ym.histogram_tablosu(np.array([0.0, 0.1, 0.5, 1.0]), np.array([1, 0, 1, 0]), 4)
    assert sum(h["pozitif"]) == 2 and sum(h["etiketsiz"]) == 2 and len(h["kenar"]) == 5
    K = np.array([[3.0, 1.0, 2.0], [0.0, 1.0, 0.5], [2.0, 5.0, 1.0]])
    assert ym.ilk3_katki(K, ["a", "b", "c"], [0, 1, 2]) == {"a": 1, "b": 2, "c": 0}


# ---------------- uçtan uca (başka bir iş türü adıyla) ve rapor ----------------
def _tam_sonuc(tur="ornek_hizmet"):
    g = uydurma_girdi(tur)
    sonuc, diz = ym.hesapla(g, {"boot_n": 30, "rastgele_n": 30, "perm": True, "motor": "hist_gradient_boosting"})
    yc.meta_tamamla(sonuc, g)
    return json.loads(json.dumps(yc.json_hazirla(sonuc), ensure_ascii=False)), g, diz


@pytest.fixture(scope="module")
def uydurma_sonuc():
    mp = pytest.MonkeyPatch()
    mp.setattr(ym, "LOJ_C", (0.1, 1.0))
    mp.setattr(ym, "AGAC_OGRENME", (0.1,))
    mp.setattr(ym, "AGAC_YAPRAK", (7, 15))
    mp.setattr(ym, "AGAC_MIN_ORNEK", (20,))
    mp.setattr(ym, "AGAC_ISLEM_SAYISI", 20)
    try:
        yield _tam_sonuc("baska_is_turu")
    finally:
        mp.undo()


def test_hesapla_baska_is_turu_adiyla_calisir(uydurma_sonuc):
    s, g, diz = uydurma_sonuc
    assert s["meta"]["is_turu"] == "baska_is_turu"
    assert [o["ad"] for o in s["ozellikler"]["ana"]] == ["sayi_a", "sayi_b", "sayi_c"]
    assert [c["bilesen"] for c in s["ozellikler"]["cikan"]] == ["sayi_d"]
    assert len(s["esik_tablosu"]) == 3 and s["esik_tablosu"][1]["karar"] == "yapılamadı"
    assert set(s["duyarlilik"]) == {"genis", "kendi_haric", "res5"}
    aileler = [r["ad"] for r in s["ablasyon"]["aile"]]
    assert aileler == ["tam", "aile çıkarıldı: talep", "aile çıkarıldı: refah", "aile çıkarıldı: hareketlilik"]
    assert s["ablasyon"]["ozgu"]["ortak"]["ozellikler"] == ["sayi_a", "sayi_b"] and s["ablasyon"]["ozgu"]["kalan_ozgu"]["ozellikler"] == ["sayi_c"]
    assert set(s["endeks_uyum"]["ana"]) == {"form_x", "form_y"}
    assert len(diz["oof_secilen"]) == len(g["y"]) and not np.isnan(diz["oof_genis"]).any()
    assert s["bootstrap"]["n"] == 30


def test_hesapla_ozgu_yoksa_yapilamadi(monkeypatch, hafif):
    g = uydurma_girdi()
    g["ozgu"] = []
    s, _ = ym.hesapla(g, {"boot_n": 5, "rastgele_n": 5, "perm": False, "motor": "hist_gradient_boosting"})
    assert "yapilamadi" in s["ablasyon"]["ozgu"]["kalan_ozgu"]
    assert str(s["ablasyon"]["ozgu"]["ortak_ozgu_fark"]).startswith("ölçülemedi")


def test_rapor_uydurma_sonuc(uydurma_sonuc):
    s, _, _ = uydurma_sonuc
    s = json.loads(json.dumps(s))
    s["dis_kontrol"] = {"test_sayisi": "N geçti", "git_notu": "uydurma"}
    r = yr.rapor_uret(s)
    assert "Sonuçlar yalnızca baska_is_turu içindir; diğer iş türlerine genellenemez." in r
    assert "İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı." in r
    assert "Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması yoktur" in r
    assert "yapılamadı — tek iş türü modellendi" in r
    assert "## 8. Duyarlılık analizi" in r and "Permutation importance".lower() in r.lower()
    assert r.count("Not (baska_is_turu): uydurma kalite notu.") >= 5
    _rapor_yasaklari(r)


def _rapor_yasaklari(r):
    assert "başarılı" not in r.lower()
    assert not re.search(r"[A-Za-z]:[\\/]", r) and "/Users/" not in r and "/c/" not in r
    for k in ("etkisi", "etkiler", "neden olur", "artırır", "azaltır", "sebep", "sayesinde", "yüzünden"):
        assert k not in r.lower(), k
    assert "tahmini ciro" not in r.lower() and "tahmini satış" not in r.lower()


def test_rapor_duyarlilik_bolumu_yasak_ifade_icermez(uydurma_sonuc):
    s, _, _ = uydurma_sonuc
    r = yr.rapor_uret(json.loads(json.dumps(s)))
    bolum = r[r.index("## 8. Duyarlılık analizi"):r.index("## 9. Alınan teknik kararlar")]
    for k in ym.YASAK_IFADELER:
        assert k not in bolum.lower()


def test_rapor_ana_model_gecmezse_duyarlilik_fark_var(uydurma_sonuc):
    """Ana model değeri aşmazken genişletilmiş model aşarsa rapor 'duyarlılık analizinde fark var' yazar, 'eşik geçildi' yazmaz."""
    s, _, _ = uydurma_sonuc
    s = json.loads(json.dumps(s))
    s["esik_tablosu"][0]["karar"] = "geçmedi"
    s["esik_tablosu"][2]["karar"] = "geçmedi"
    ifade = ym.esik_ifadesi(False, True)
    s["duyarlilik"]["genis"]["ifade_1"] = ifade
    s["duyarlilik"]["genis"]["ifade_3"] = ifade
    r = yr.rapor_uret(s)
    bolum = r[r.index("## 8. Duyarlılık analizi"):r.index("## 9. Alınan teknik kararlar")]
    assert "duyarlılık analizinde fark var" in bolum
    for k in ym.YASAK_IFADELER:
        assert k not in bolum.lower()


# ---------------- kod hijyeni ----------------
def test_kodda_is_turu_adi_dallanmasi_yok():
    for f in ("yerlesim.py", "yerlesim_calistir.py"):
        kod = (KOK / "tools" / f).read_text(encoding="utf-8")
        govde = re.sub(r'"""[\s\S]*?"""', "", kod)
        govde = re.sub(r"#.*", "", govde)
        for ad in ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"):
            assert not re.search(rf"[\"']{ad}[\"']", govde), (f, ad)


def test_yerlesim_calistir_endeks_dosyalari(tmp_path):
    (tmp_path / "features").mkdir()
    for n in ("endeks_s_tek.parquet", "endeks_s_cok_a.parquet", "endeks_s_cok_b.parquet"):
        (tmp_path / "features" / n).write_bytes(b"x")
    assert [f for f, _ in yc.endeks_dosyalari(tmp_path, "s", "tek")] == [None]
    assert [f for f, _ in yc.endeks_dosyalari(tmp_path, "s", "cok")] == ["a", "b"]
    with pytest.raises(ym.YerlesimHatasi):
        yc.endeks_dosyalari(tmp_path, "s", "yok")


def test_kesin_kume_tanim2_oncelikli():
    pj = {"tur": {"x": {"kategoriler": ["a", "b"], "pozitif_hucre": 1, "poi_pozitif": 1}},
          "tanim2": {"tur": {"x": {"kategoriler": ["a"], "pozitif_hucre": 1, "poi_pozitif": 1}}}}
    assert yc.kesin_kume(pj, "x")[0] == ("a",)
    assert yc.kesin_kume({"tur": pj["tur"]}, "x")[0] == ("a", "b")
    with pytest.raises(ym.YerlesimHatasi):
        yc.kesin_kume(pj, "yok")


def test_is_turu_dogrula():
    assert ym.is_turu_dogrula("abc_1") == "abc_1"
    for k in ("A", "a-b", "", None, "a b"):
        with pytest.raises(ym.YerlesimHatasi):
            ym.is_turu_dogrula(k)


def _ek_cikar(metin):
    """Karar 50 ek bloğunu (`<!-- EK: karar 50 -->` ... `<!-- /EK -->` ve ardındaki boş satır) çıkarır; metne başka hiçbir şey yapmaz."""
    return re.sub(r"<!-- EK: karar 50 -->.*?<!-- /EK -->\n\n", "", metin, flags=re.S)


# ---------------- diskteki rapor = kod çıktısı ----------------
def test_diskteki_rapor_kod_ciktisi():
    j = KOK / "models" / "yerlesim_istanbul_market.json"
    r = KOK / "reports" / "model-faz5-yerlesim.md"
    if not (j.exists() and r.exists()):
        pytest.skip("5.4b çıktıları henüz üretilmedi")
    s = json.loads(j.read_text(encoding="utf-8"))
    disk = _ek_cikar(r.read_text(encoding="utf-8"))   # karar 50 ek bloğu çıkarılır; alttaki metin koddan üretilenle aynı olmalı
    assert yr.rapor_uret(s) == disk
    _rapor_yasaklari(disk)
    for ifade in ("Sonuçlar yalnızca market içindir; diğer iş türlerine genellenemez.",
                  "Market pozitif tanımı kalite eşiğindedir (40/50) ve M4 marka alanı kanıtına dayanır.",
                  "İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı.",
                  "5.4a kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması yoktur.",
                  "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı",
                  "yalnızca endeks, yerleşim modeli yok", "yapılamadı — tek iş türü modellendi", "Modele en çok katkı veren özellikler (permutation importance)"):
        assert ifade in disk, ifade
    for baslik in ("Vekil etiket", "Aday kuralı döngüselliği", "Zaman", "Kapsam", "SCAR varsayımı", "c aralığı", "Özgü katkı", "Açıklama"):
        assert f"**{baslik}" in disk, baslik
    bolum = disk[disk.index("## 8. Duyarlılık analizi"):disk.index("## 9. Alınan teknik kararlar")]
    for k in ym.YASAK_IFADELER:
        assert k not in bolum.lower()
    # market sonucunun geçtiği her ana bölümde not var
    assert disk.count("Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.") >= 6


# ---------------- düzeltme 1 ----------------
def test_cli_git_notu_rapor_cagrisina_aktarilir(monkeypatch):
    yakalanan = {}
    monkeypatch.setattr(yc, "rapor", lambda sehir, tur, kok, dis: yakalanan.update(sehir=sehir, tur=tur, dis=dis))
    yc.cli(["--sehir", "istanbul", "--is-turu", "market", "--asama", "rapor", "--git-notu", "GIT NOTU", "--test-sayisi", "T",
            "--ad-taramasi", "A", "--sha-sonucu", "S", "--kurulum-notu", "K"])
    assert yakalanan["dis"] == {"test_sayisi": "T", "ad_taramasi": "A", "sha_sonucu": "S", "kurulum_notu": "K", "git_notu": "GIT NOTU"}


def test_rapor_git_notu_metne_girer(uydurma_sonuc):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    s["dis_kontrol"] = {"git_notu": "2fbe531 ve 7ac7d2e; dc4b18f ve 38b633a; commit sonrası"}
    r = yr.rapor_uret(s)
    assert "**Eşik dosyası ve görev sırası:** 2fbe531 ve 7ac7d2e; dc4b18f ve 38b633a; commit sonrası" in r


def test_karma_skor_bilgisi():
    kat = np.array([0, 0, 1, 1, 1, 2])
    skor = np.array([0.9, 0.1, 0.8, 0.2, 0.3, 0.4])
    kl = [{"kat": 0, "secilen_tur": "lojistik"}, {"kat": 1, "secilen_tur": "agac"}, {"kat": 2, "secilen_tur": "lojistik"}]
    b = ym.karma_skor_bilgisi(kl, kat, skor, "lojistik")           # ilk %10 = ceil(0,6) = 1 hücre: 0,9 (kat 0)
    assert b["ilk10_toplam"] == 1 and b["uyumsuz_kat_sayisi"] == 1 and b["uyumsuz_hucre"] == 3 and b["uyumsuz_ilk10_hucre"] == 0
    assert [r["ilk10_hucre"] for r in b["katlar"]] == [1, 0, 0]
    skor2 = np.array([0.1, 0.1, 0.8, 0.2, 0.3, 0.4])
    assert ym.karma_skor_bilgisi(kl, kat, skor2, "lojistik")["uyumsuz_ilk10_hucre"] == 1


def test_rapor_ozet_okuma_bulgulari_ve_karma_skor(uydurma_sonuc):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    r = yr.rapor_uret(s)
    ozet = r[r.index("## 1. Özet"):r.index("## 2. Kapsam")]
    for k in ("Eşik tablosunun okunması", "ayırt edilemiyor", "**PR-AUC:**", "**Katlama içi isabet:**",
              "iş türüne özgü katkıyı kanıtlamaz", "biçimseldir", "tam − ortak farkı isabette"):
        assert k in ozet.replace("Model ile yalnızca-nüfus ayırt edilemiyor", "ayırt edilemiyor"), k
    assert ozet.index("| 3 |") < ozet.index("Eşik tablosunun okunması") < ozet.index("Karar nokta değerle verilir")
    assert "**Karma skor.**" in r and "Model (karma: her dış katta iç döngünün seçtiği tür)" in r
    assert "yalnızca-merkezilik temel çizgisine göre" in r and "yalnızca-merkezilik göre" not in r
    assert "| Fark | Nokta fark | Aralık [%95] |" in r
    _rapor_yasaklari(r)


def test_rapor_bolum_notlari_her_sonuc_bolumunde(uydurma_sonuc):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    r = yr.rapor_uret(s)
    NOT = "Not (baska_is_turu): uydurma kalite notu."
    for bas, bit in (("### 5.3", "### 5.4"), ("### 5.4", "### 5.5"), ("### 5.5", "### 5.6"), ("### 5.6", "### 5.7"), ("### 5.7", "### 5.8"),
                     ("### 5.8", "### 5.9"), ("### 5.9", "## 6."), ("### 8.1", "### 8.2"), ("### 8.2", "### 8.3")):
        assert NOT in r[r.index(bas):r.index(bit)], bas


def test_rapor_baska_is_turu_market_metni_uretmez(uydurma_sonuc):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    s["meta"]["diger_is_turleri"] = [{"is_turu": "ornek_a", "durum": "ertelendi"}, {"is_turu": "ornek_b", "durum": "modellendi"}]
    r = yr.rapor_uret(s)
    r_ = r.replace("`features/poi_market_haric_*.parquet`", "")      # Faz 3 dosya adı (emsal); iş türü metni değil
    assert "market" not in r_.lower()
    assert "Bu çalıştırma yalnızca baska_is_turu içindir" in r
    b2 = r[r.index("## 2. Kapsam"):r.index("## 3. Etiket")]
    assert b2.count("baska_is_turu") == 2 or b2.count("Baska is turu") + b2.count("baska_is_turu") >= 1
    assert "| Ornek a | yalnızca endeks, yerleşim modeli yok" in b2 and "| Ornek b | modellendi (ayrı çalıştırma ve rapor)" in b2
    assert "yapılamadı — tek iş türü" not in b2          # başka iş türü de modellenmişse bu cümle yazılmaz
    assert "Ornek a: yerleşim modeli kurulmadı" in r and "Ornek b: yerleşim" not in r


def test_diger_is_turleri_ve_rapor_yolu(tmp_path):
    (tmp_path / "models").mkdir()
    (tmp_path / "reports").mkdir()
    (tmp_path / "models" / "yerlesim_pozitif_s.json").write_text(json.dumps({"tur": {"x": {}, "y": {}, "z": {}}}), encoding="utf-8")
    (tmp_path / "models" / "yerlesim_s_y.json").write_text("{}", encoding="utf-8")
    assert yc.diger_is_turleri(tmp_path, "s", "x") == [{"is_turu": "y", "durum": "modellendi"}, {"is_turu": "z", "durum": "ertelendi"}]
    v = tmp_path / "reports" / "model-faz5-yerlesim.md"
    assert yc.rapor_yolu(tmp_path, "s", "x", "# baslik x") == v                     # dosya yok
    v.write_text("# baslik x\nicerik", encoding="utf-8")
    assert yc.rapor_yolu(tmp_path, "s", "x", "# baslik x") == v                     # aynı iş türü ve şehir: yeniden üretilir
    assert yc.rapor_yolu(tmp_path, "s", "y", "# baslik y") == tmp_path / "reports" / "model-faz5-yerlesim-s-y.md"   # başka iş türünün raporu ezilmez


def test_rapor_asamasi_uctan_uca_karma_skor_parquetten(uydurma_sonuc, tmp_path):
    s, g, diz = uydurma_sonuc
    s = json.loads(json.dumps(s))
    beklenen = s["aciklama"].pop("karma_skor")
    (tmp_path / "models").mkdir()
    (tmp_path / "reports").mkdir()
    (tmp_path / "features").mkdir()
    (tmp_path / "models" / "yerlesim_pozitif_uydurma.json").write_text(json.dumps({"tur": {"baska_is_turu": {}, "ornek_a": {}}}), encoding="utf-8")
    (tmp_path / "models" / "yerlesim_uydurma_baska_is_turu.json").write_text(json.dumps(s), encoding="utf-8")
    pd.DataFrame({"kat_res6": diz["kat"], "skor_ana": diz["oof_secilen"]}).to_parquet(tmp_path / "features" / "yerlesim_uydurma_baska_is_turu.parquet")
    (tmp_path / "reports" / "model-faz5-yerlesim.md").write_text("# baska bir is turunun raporu\n", encoding="utf-8")
    metin = yc.rapor("uydurma", "baska_is_turu", tmp_path, {"git_notu": "GN"})
    j = json.loads((tmp_path / "models" / "yerlesim_uydurma_baska_is_turu.json").read_text(encoding="utf-8"))
    assert j["aciklama"]["karma_skor"] == json.loads(json.dumps(beklenen))
    assert j["meta"]["diger_is_turleri"] == [{"is_turu": "ornek_a", "durum": "ertelendi"}]
    assert (tmp_path / "reports" / "model-faz5-yerlesim.md").read_text(encoding="utf-8") == "# baska bir is turunun raporu\n"   # ezilmedi
    assert (tmp_path / "reports" / "model-faz5-yerlesim-uydurma-baska_is_turu.md").read_text(encoding="utf-8") == metin
    assert "GN" in metin
