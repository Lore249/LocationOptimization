import json
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import yerlesim_pozitif as yp
import yerlesim_pozitif_rapor as yr

KOK = pathlib.Path(__file__).resolve().parents[1]


def _profil(dizin, is_turu, kategoriler, bilesenler):
    (dizin / f"{is_turu}.json").write_text(json.dumps(
        {"is_turu": is_turu, "rakip_kumelesme": {"kategoriler": kategoriler}, "bilesenler": bilesenler}), encoding="utf-8")


def _b(ad, tanim, durum="uretilecek", isaret="+", agirlik=0.2):
    return {"ad": ad, "tanim": tanim, "veri_durumu": durum, "isaret": isaret, "agirlik": agirlik}


# ---- pozitif kümeler
def test_pozitif_kumeler_profilden(tmp_path):
    _profil(tmp_path, "a", ["y", "x"], [_b("k", "taxonomy.primary ∈ ['x', 'y'] sayısı", isaret="kumelesme"),
                                        _b("n", "nufus_10dk", "mevcut")])
    assert yp.pozitif_kumeler(tmp_path) == {"a": ("x", "y")}


def test_pozitif_kume_kumelesme_ile_uyusmazsa_hata(tmp_path):
    _profil(tmp_path, "a", ["x"], [_b("k", "taxonomy.primary ∈ ['x', 'y'] sayısı", isaret="kumelesme")])
    with pytest.raises(yp.PozitifHatasi):
        yp.pozitif_kumeler(tmp_path)


def test_pozitif_kume_kategori_yoksa_hata(tmp_path):
    (tmp_path / "a.json").write_text(json.dumps({"is_turu": "a", "bilesenler": []}), encoding="utf-8")
    with pytest.raises(yp.PozitifHatasi):
        yp.pozitif_kumeler(tmp_path)


def test_gercek_profillerde_dort_kume():
    k = yp.pozitif_kumeler(KOK / "models" / "profiller")
    assert set(k) == {"market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"}
    assert k["ticari_ofis"] == ("corporate_or_business_office", "coworking_space")
    assert k["yazilim_ofisi"] == ("information_technology_company", "software_development")
    assert "superstore" in k["market"] and len(k["kafe_restoran"]) == 5


def test_pozitif_maske_kapali_cikar_nan_kalir():
    kat = ["a", "a", "b", "a", None]
    dur = ["open", "permanently_closed", "open", None, "open"]
    assert yp.pozitif_maske(kat, dur, ("a",)).tolist() == [True, False, False, True, False]
    assert yp.pozitif_maske(kat, [np.nan] * 5, ("a",)).tolist() == [True, True, False, True, False]


# ---- hücre etiketi, pi_lab
def test_poi_hucresi_h3_9():
    h = yp.poi_hucresi([41.0, 41.0], [29.0, 29.0])
    assert h[0] == h[1] and len(h[0]) == 15
    import h3
    assert h3.get_resolution(h[0]) == 9


def test_hucre_sayimi_listede_olmayani_yok_sayar():
    s = yp.hucre_sayimi(["a", "b", "c"], ["a", "a", "c", "z"])
    assert s.tolist() == [2, 0, 1]


def test_pi_lab_aday_disi_pozitif_sayilmaz():
    aday = [True, True, False, True]
    sayim = [2, 0, 5, 1]
    r = yp.pi_lab(aday, sayim)
    assert r == {"aday": 3, "pozitif_hucre": 2, "etiketsiz_hucre": 1, "pi_lab": 2 / 3}


def test_pi_lab_bos_aday_nan():
    assert np.isnan(yp.pi_lab([False], [1])["pi_lab"])


def test_kismi_payi():
    r = yp.kismi_payi([True, True, False, True], [True, True, True, False], [True, False, True, True])
    assert r["pozitif_hucre"] == 2 and r["pozitif_hucre_kismi"] == 1 and r["pozitif_pay"] == 0.5
    assert r["aday"] == 3 and r["aday_kismi"] == 2


# ---- örnekleme
def test_ornek_sec_sabit_ve_sirasiz_girdiden_bagimsiz():
    idler = [f"id{i:03d}" for i in range(200)]
    a = yp.ornek_sec(idler, 50, 20261210)
    b = yp.ornek_sec(list(reversed(idler)), 50, 20261210)
    assert a == b and len(a) == 50 and len(set(a)) == 50
    assert a != yp.ornek_sec(idler, 50, 20261211)


def test_ornek_sec_az_kayit_hepsi():
    assert yp.ornek_sec(["b", "a", "a"], 50, 1) == ["a", "b"]


def test_uygun_ornek():
    nolar = list(range(1, 21))
    et = ["uygun" if i % 2 else "şüpheli" for i in nolar]
    a = yp.uygun_ornek(nolar, et, 3, 20261211)
    assert len(a) == 3 and all(x % 2 == 1 for x in a) and a == sorted(a)
    assert a == yp.uygun_ornek(nolar, et, 3, 20261211)
    assert yp.uygun_ornek(nolar, et, 50, 1) == [1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
    with pytest.raises(yp.PozitifHatasi):
        yp.uygun_ornek([1], ["uygun", "uygun"], 1, 1)


# ---- etiket
def test_etiket_sayimi_ve_karar():
    e = ["uygun"] * 40 + ["şüpheli"] * 8 + ["uygun değil"] * 2
    s = yp.etiket_sayimi(e)
    assert s == {"uygun": 40, "şüpheli": 8, "uygun değil": 2}
    assert yp.kalite_karari(s) == "devam"
    assert yp.kalite_karari({"uygun": 39, "şüpheli": 11, "uygun değil": 0}) == "ertele"


def test_etiket_tanimsiz_hata():
    with pytest.raises(yp.PozitifHatasi):
        yp.etiket_sayimi(["uygun", "belki"])


def test_etiket_dogrula_eksik_fazla_yinelenen():
    yp.etiket_dogrula(["a", "b"], ["b", "a"], ["uygun", "şüpheli"])
    with pytest.raises(yp.PozitifHatasi):
        yp.etiket_dogrula(["a", "b"], ["a"], ["uygun"])
    with pytest.raises(yp.PozitifHatasi):
        yp.etiket_dogrula(["a"], ["a", "c"], ["uygun", "uygun"])
    with pytest.raises(yp.PozitifHatasi):
        yp.etiket_dogrula(["a", "b"], ["a", "a"], ["uygun", "uygun"])


# ---- sızıntı
def test_sizinti_sinifi():
    assert yp.sizinti_sinifi(("a", "b"), ("a", "b")) == "tam"
    assert yp.sizinti_sinifi(("a",), ("a", "b")) == "tam"
    assert yp.sizinti_sinifi(("a", "c"), ("a", "b")) == "kismi_kategori"
    assert yp.sizinti_sinifi(("c",), ("a", "b")) == "yok"
    assert yp.sizinti_sinifi((), ("a",)) == "yok"
    assert yp.sizinti_sinifi(yp.TUM_POI, ("a",)) == "kismi_tum_poi"


def test_bilesen_kumeleri_ve_bilinmeyen_hata():
    p = {"is_turu": "m", "rakip_kumelesme": {"kategoriler": ["g", "c"]},
         "bilesenler": [_b("nufus", "nufus_10dk (10 dk)", "mevcut"), _b("isik", "isik (VIIRS)", "mevcut"),
                        _b("poi", "poi_10dk", "mevcut"), _b("rakip", "rakip_10dk_<format>; x", "mevcut"),
                        _b("cekim", "cekim_<format>_a18", "mevcut"), _b("u", "taxonomy.primary = z")]}
    k = yp.bilesen_kumeleri(p)
    assert k == {"nufus": (), "isik": (), "poi": yp.TUM_POI, "rakip": ("c", "g"), "cekim": ("c", "g"), "u": ("z",)}
    p["bilesenler"].append(_b("garip", "bilinmeyen tanim", "mevcut"))
    with pytest.raises(yp.PozitifHatasi):
        yp.bilesen_kumeleri(p)


def _ayrim(profiller, ortak):
    """ortak: {(profil, bileşen): [(diğer, bileşen)]}; yoksa özgü."""
    return {p["is_turu"]: {b["ad"]: ortak.get((p["is_turu"], b["ad"]), []) for b in p["bilesenler"]} for p in profiller.values()}


def test_sizinti_listesi_cikan_kalan_ozgu():
    a = {"is_turu": "a", "rakip_kumelesme": {"kategoriler": ["x"]},
         "bilesenler": [_b("kume", "taxonomy.primary ∈ ['x'] s", agirlik=0.4), _b("diger", "taxonomy.primary ∈ ['y'] s", agirlik=0.3),
                        _b("nufus", "nufus_10dk", "mevcut", agirlik=0.2), _b("poi", "poi_10dk", "mevcut", agirlik=0.1)]}
    b = {"is_turu": "b", "rakip_kumelesme": {"kategoriler": ["y"]},
         "bilesenler": [_b("kume", "taxonomy.primary ∈ ['y'] s", agirlik=0.6), _b("nufus", "nufus_10dk", "mevcut", agirlik=0.4)]}
    pr = {"a": a, "b": b}
    ay = _ayrim(pr, {("a", "nufus"): [("b", "nufus")], ("b", "nufus"): [("a", "nufus")],
                     ("a", "diger"): [("b", "kume")], ("b", "kume"): [("a", "diger")]})
    s = yp.sizinti_listesi(pr, {"a": ("x",), "b": ("y",)}, ay)
    assert s["a"]["cikacak_tam"] == ["kume"] and s["a"]["degistirilecek"] == ["poi"]
    assert s["a"]["kalacak_ozgu"] == [] and s["a"]["kalacak_ortak"] == ["diger", "nufus"] and s["a"]["ozgu_yok"]
    assert s["a"]["cikan_agirlik"] == pytest.approx(0.4) and s["a"]["kismi_agirlik"] == pytest.approx(0.1)
    assert s["a"]["kalan_agirlik"] == pytest.approx(0.5)
    # b: kendi kümesi çıkar, ortak nufus kalır -> özgü yok
    assert s["b"]["cikacak_tam"] == ["kume"] and s["b"]["ozgu_yok"] and s["b"]["kalacak_ortak"] == ["nufus"]


def test_sizinti_listesi_alt_ayrim_ve_eksik_pozitif():
    a = {"is_turu": "a", "rakip_kumelesme": {"kategoriler": ["x"]},
         "bilesenler": [_b("kume", "taxonomy.primary ∈ ['x'] s"), _b("ozel", "taxonomy.primary ∈ ['q'] s")]}
    pr = {"a": a}
    ay = _ayrim(pr, {})
    alt = _ayrim(pr, {("a", "ozel"): [("z", "w")]})
    s = yp.sizinti_listesi(pr, {"a": ("x",)}, ay, alt)
    assert s["a"]["kalacak_ozgu"] == ["ozel"] and s["a"]["kalacak_ozgu_alt"] == []
    with pytest.raises(yp.PozitifHatasi):
        yp.sizinti_listesi(pr, {}, ay)


def test_gercek_profillerde_sizinti_kafe_ofis_yazilim_market(tmp_path):
    pr = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (KOK / "models" / "profiller").glob("*.json")}
    poz = yp.pozitif_kumeler(KOK / "models" / "profiller")
    ay = _ayrim(pr, {})   # her şey özgü sayılsın: yalnızca sızıntı sınıfı sınanır
    s = yp.sizinti_listesi(pr, poz, ay)
    assert s["market"]["cikacak_tam"] == ["rakip", "cekim"] and s["market"]["degistirilecek"] == ["poi"]
    assert s["kafe_restoran"]["cikacak_tam"] == ["kumelesme"]
    assert s["ticari_ofis"]["cikacak_tam"] == ["ofis_yogunlugu"] and s["ticari_ofis"]["degistirilecek"] == ["poi"]
    assert s["yazilim_ofisi"]["cikacak_tam"] == ["sektor_kumesi"]
    # yazılım profilinde diger_ofisler/kafe_ortak_calisma yazılım pozitifiyle kesişmez
    assert "diger_ofisler" in {b["bilesen"] for b in s["yazilim_ofisi"]["bilesenler"] if b["sizinti"] == "yok"}


# ---- ad/marka uyumsuzluğu
def test_marka_adda_gecmiyor():
    m = yp.marka_adda_gecmiyor(["Şok", "Kurguköy Örnekilçe İstanbul", "Bim Market", "X", None],
                               ["ŞOK", "A101", "BİM", "bilinmiyor", "A101"])
    assert m.tolist() == [False, True, False, False, True]
    assert yp.marka_adda_gecmiyor(["a"], [np.nan]).tolist() == [False]


# ---- rapor
def _sahte(tmp_n=50):
    o, e = [], []
    for t in yr.IS_TURLERI:
        for no in range(1, tmp_n + 1):
            i = f"{t}-{no}"
            o.append({"tur": t, "no": no, "id": i, "ad": f"Ad|{no}", "kategori": "k", "guven": 0.5, "format": ""})
            e.append({"tur": t, "no": no, "id": i, "etiket": "uygun" if no <= 45 else ("şüpheli" if no <= 48 else "uygun değil"),
                      "gerekce": "g", "marka_kaniti": False})
    return pd.DataFrame(o), pd.DataFrame(e)


def test_kontrol_tablosu_satir_sayisi_ve_bos_kullanici_sutunu():
    o, e = _sahte()
    b = yr.etiketleri_birlestir(o, e)
    md = yr.kontrol_tablosu("istanbul", b)
    # her iş türünde 5 uygun-olmayan + 10 uygun = 15 satır
    satirlar = [x for x in md.splitlines() if x.startswith("| ") and not x.startswith("| no") and "---" not in x]
    assert len(satirlar) == 15 * 4
    assert all(x.rstrip().endswith("| |") for x in satirlar)          # Kullanıcı sütunu boş
    assert "Ad\\|1" in md                                              # | karakteri kaçırıldı
    assert "C:\\" not in md and "/Users/" not in md


def test_etiketleri_birlestir_uyusmazlikta_hata():
    o, e = _sahte()
    e2 = e.iloc[1:]
    with pytest.raises(yp.PozitifHatasi):
        yr.etiketleri_birlestir(o, e2)
    e3 = e.copy()
    e3.loc[0, "etiket"] = "belki"
    with pytest.raises(yp.PozitifHatasi):
        yr.etiketleri_birlestir(o, e3)


def test_uygun_secim_kontrol_tablosunda_sabit():
    o, e = _sahte()
    b = yr.etiketleri_birlestir(o, e)
    a = yr.kontrol_tablosu("istanbul", b)
    assert a == yr.kontrol_tablosu("istanbul", b)


# ---------------- düzeltme 1: kural tablosu, özet, düzeltilmiş poi ----------------
KURAL = yp.kural_yukle(KOK / "models" / "yerlesim_pozitif_kural_istanbul.json")


def _k(tur, ad, kat="x", guven=0.9, **kw):
    return yp.kural_uygula(tur, ad, kat, guven, KURAL, **kw)


def test_kural_ayni_kalip_ayni_etiket_technology_ofis():
    # ticari ofis: tüzel ek/hizmet sözcüğü yoksa 'Technology/Teknoloji' hep şüpheli, tüzel ek varsa uygun
    for ad in ("Ornek Technology", "Deneme Teknoloji", "Sahte Teknoloji"):
        assert _k("ticari_ofis", ad)[:2] == ("O7", "şüpheli")
    assert _k("ticari_ofis", "Uydurma Teknoloji ve Bilisim San. ve Tic. A.Ş.")[1] == "uygun"
    assert _k("ticari_ofis", "Kurgu Demir A.S.")[1] == "uygun"


def test_kural_ayni_kalip_ayni_etiket_tatli_kafe():
    for ad in ("Ornek Muhallebicisi", "Baklavacı Denemeoğlu", "Sahteoğlu Pastanesi", "Uydurma efendi taş fırın"):
        assert _k("kafe_restoran", ad)[:2] == ("K2", "şüpheli")
    assert _k("kafe_restoran", "Deneme Kafe")[1] == "uygun"
    assert _k("kafe_restoran", "مطعم تجريبي")[1] == "uygun"          # Arapça 'restoran'
    assert _k("kafe_restoran", "Kurgutek Bulut Bilişim")[1] == "uygun değil"


def test_kural_ayni_kalip_ayni_etiket_market_gida_saticisi():
    for ad in ("Örnek Kasap", "Deneme Kuruyemiş", "Uydurma peynircilik"):
        assert _k("market", ad)[:2] == ("M5", "şüpheli")
    assert _k("market", "Kurgu Tepesi Semt Pazarı")[1] == "uygun değil"
    assert _k("market", "Sahte Market Gıda Pazarı")[1] == "uygun"
    assert _k("market", "Kurguköy Örnekilçe İstanbul", marka_adda_yok=True, marka="A101")[:2] == ("M4", "şüpheli")
    assert "A101" in _k("market", "Kurguköy Örnekilçe İstanbul", marka_adda_yok=True, marka="A101")[2]


def test_kural_insaat_ofis_ve_yazilim():
    assert _k("ticari_ofis", "Örnek Yapı Inşaat")[:2] == ("O8", "şüpheli")
    assert _k("ticari_ofis", "SAHTE AHSAP San.Tic.Ltd.Şti.")[1] == "uygun"
    assert _k("yazilim_ofisi", "KURGU Inşaat ve Yatirim A.Ş.")[1] == "uygun değil"
    assert _k("yazilim_ofisi", "Sample Technology")[:2] == ("Y4", "şüpheli")
    assert _k("yazilim_ofisi", "Deneme Bayt Teknoloji")[1] == "uygun"


def test_kural_coworking_kategorisi_etiketi_degistirmez_not_dusulur():
    kid, et, ge = _k("ticari_ofis", "Örnek Yapı Inşaat", "coworking_space")
    assert (kid, et) == ("O8", "şüpheli") and "coworking_space ama ad" in ge
    assert _k("ticari_ofis", "Örnek Yapı Inşaat", "corporate_or_business_office")[1] == "şüpheli"
    assert _k("ticari_ofis", "Kurgu Cowork Hub", "coworking_space")[:2] == ("O0", "uygun")


def test_kural_guven_etiketi_degistirmez_gerekceye_not():
    a = _k("ticari_ofis", "Ornek Gorsel", guven=0.365)
    b = _k("ticari_ofis", "Ornek Gorsel", guven=0.95)
    assert a[1] == b[1] == "şüpheli" and "güven düşük (0,36)" in a[2] and "güven düşük" not in b[2]


def test_kural_varsayilan_ve_bilinmeyen_tur():
    assert _k("yazilim_ofisi", "Kurgumak")[:2] == ("V", "şüpheli")
    with pytest.raises(yp.PozitifHatasi):
        yp.kural_uygula("yok", "a", "b", 0.9, KURAL)


def test_kural_yukle_gecersiz(tmp_path):
    (tmp_path / "k.json").write_text(json.dumps({"x": {"kurallar": [{"id": "A", "etiket": "belki", "kalip": ["a"]}],
                                                     "varsayilan": {"etiket": "şüpheli", "gerekce": "g"}}}), encoding="utf-8")
    with pytest.raises(yp.PozitifHatasi):
        yp.kural_yukle(tmp_path / "k.json")


def test_gercek_etiket_dosyasi_kural_tablosuyla_tutarli():
    """200 satırın her biri kural tablosunun çıktısıyla aynı etiket ve kural kimliğini taşır (tutarlılık)."""
    o = pd.read_csv(KOK / "models" / "yerlesim_pozitif_ornek_istanbul.csv")
    e = pd.read_csv(KOK / "models" / "yerlesim_pozitif_etiket_istanbul.csv")
    assert len(o) == len(e) == 200 and e.groupby("tur").size().eq(50).all()
    m = o.merge(e, on=["tur", "no", "id"], validate="1:1")
    assert len(m) == 200 and m["gerekce"].notna().all()
    for r in m.itertuples():
        marka = r.marka if isinstance(r.marka, str) else None
        kid, et, ge = yp.kural_uygula(r.tur, r.ad, r.kategori, r.guven, KURAL, bool(r.marka_adda_yok), marka)
        assert (kid, et, ge) == (r.kural, r.etiket, r.gerekce), (r.tur, r.no)


def test_sonuc_ozeti_karardan_uretilir():
    isim = {"a": "A", "b": "B"}
    assert "hiçbiri" in yp.sonuc_ozeti({"a": "ertele", "b": "ertele"}, 40, 50, isim) and "'ertele'" in yp.sonuc_ozeti({"a": "ertele", "b": "ertele"}, 40, 50, isim)
    t = yp.sonuc_ozeti({"a": "devam", "b": "devam"}, 40, 50, isim)
    assert "'devam'" in t and "ertele" not in t and "hepsi" in t
    k = yp.sonuc_ozeti({"a": "devam", "b": "ertele"}, 40, 50, isim)
    assert "A" in k and "B" in k and "40/50" in k
    assert "35/50" in yp.sonuc_ozeti({"a": "ertele"}, 35, 50, isim)


def test_ozet_etiketler_esigi_gecince_ertele_demez():
    o, e = _sahte()
    e["etiket"] = "uygun"                       # hepsi uygun: 50/50
    b = yr.etiketleri_birlestir(o, e)
    ham = {"meta": {"overture_surum": "x", "res": 9, "aday": 10, "aday_kismi_ilce": 1,
                    "poi_toplam_capraz_kontrol": {"uyumsuz_hucre": 0}}, "tur": {}, "sizinti": {}}
    karar = {t: yp.kalite_karari(yp.etiket_sayimi(list(b[t]["etiket"]))) for t in yr.IS_TURLERI}
    assert set(karar.values()) == {"devam"}
    assert "ertele" not in yp.sonuc_ozeti(karar, yp.ESIK_UYGUN, yp.ORNEK_N, yr.ISIM)


def test_poi_duzeltilmis():
    assert yp.poi_duzeltilmis([5, 3, 0], [2, 3, 0]).tolist() == [3, 0, 0]
    with pytest.raises(yp.PozitifHatasi):
        yp.poi_duzeltilmis([1], [2])


def test_sizinti_listesi_duzeltilmis_ayrim():
    a = {"is_turu": "a", "rakip_kumelesme": {"kategoriler": ["x"]},
         "bilesenler": [_b("kume", "taxonomy.primary ∈ ['x'] s"), _b("nufus", "nufus_10dk", "mevcut"), _b("poi", "poi_10dk", "mevcut")]}
    pr = {"a": a}
    mevcut = _ayrim(pr, {("a", "nufus"): [("b", "nufus")], ("a", "poi"): [("b", "poi")]})
    duz = _ayrim(pr, {("a", "nufus"): [("b", "nufus")]})          # düzeltilmiş poi artık eşit değil
    s = yp.sizinti_listesi(pr, {"a": ("x",)}, mevcut, None, duz)["a"]
    assert s["kalacak_ozgu"] == [] and s["ozgu_yok"]                     # mevcut sütunlarla özgü yok
    assert s["kalacak_ozgu_duz"] == ["poi"] and not s["ozgu_yok_duz"]    # düzeltilmiş sütunlarla poi özgü
    assert s["kalacak_ortak_duz"] == ["nufus"] and s["degistirilecek"] == ["poi"]


# ---------------- kesinleştirme (kontrol kararı katmanı) ve tanım 2 ----------------
def _et(tur, kurallar, etiketler):
    """kurallar ve etiketler aynı uzunlukta; no 1..n."""
    return pd.DataFrame({"tur": tur, "no": range(1, len(kurallar) + 1), "kural": kurallar, "etiket": etiketler})


def test_kontrol_katmani_oncelik_satir_kural_ajan():
    df = _et("market", ["M3", "M4", "M4", "M5"], ["uygun", "şüpheli", "şüpheli", "şüpheli"])
    kk = {"market": {"kural_kararlari": {"M4": {"karar": "uygun", "satirlar": [2, 3]}}, "satir_kararlari": {"3": "uygun değil"}}}
    r = yp.kontrol_katmani_uygula(df, kk)
    assert r["kontrol_karari"].tolist() == ["", "uygun", "uygun değil", ""]
    assert r["son_etiket"].tolist() == ["uygun", "uygun", "uygun değil", "şüpheli"]
    assert r["etiket"].tolist() == df["etiket"].tolist()          # ajan etiketi değişmez
    assert yp.kontrol_katmani_uygula(df, {})["son_etiket"].tolist() == df["etiket"].tolist()
    assert "son_etiket" not in df.columns                          # girdi değişmez


def test_kontrol_katmani_hatalar():
    df = _et("market", ["M3", "M4"], ["uygun", "şüpheli"])
    with pytest.raises(yp.PozitifHatasi):                           # satır listesi örnekle uyuşmuyor
        yp.kontrol_katmani_uygula(df, {"market": {"kural_kararlari": {"M4": {"karar": "uygun", "satirlar": [1, 2]}}}})
    with pytest.raises(yp.PozitifHatasi):                           # örnekte olmayan satır
        yp.kontrol_katmani_uygula(df, {"market": {"satir_kararlari": {"7": "uygun"}}})
    with pytest.raises(yp.PozitifHatasi):
        yp.kontrol_katmani_uygula(df.drop(columns=["kural"]), {})


def test_kontrol_karari_yukle_gecersiz(tmp_path):
    (tmp_path / "k.json").write_text(json.dumps({"market": {"satir_kararlari": {"1": "belki"}}}), encoding="utf-8")
    with pytest.raises(yp.PozitifHatasi):
        yp.kontrol_karari_yukle(tmp_path / "k.json")
    (tmp_path / "k2.json").write_text(json.dumps({"aciklama": "x", "market": {"kural_kararlari": {"M4": {"karar": "belki"}}}}), encoding="utf-8")
    with pytest.raises(yp.PozitifHatasi):
        yp.kontrol_karari_yukle(tmp_path / "k2.json")


def test_gercek_kontrol_karari_market_kafe_kesin_sayilar():
    """Kullanıcı onaylı kararlar: market M4 satırları (11) ve kafe satır 9 -> uygun. Ajan etiketi değişmez; kural tablosu aynı."""
    e = pd.read_csv(KOK / "models" / "yerlesim_pozitif_etiket_istanbul.csv")
    kk = yp.kontrol_karari_yukle(KOK / "models" / "yerlesim_pozitif_kontrol_karari_istanbul.json")
    assert kk["market"]["kural_kararlari"]["M4"]["satirlar"] == [10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46]
    assert kk["kafe_restoran"]["satir_kararlari"] == {"9": "uygun"}
    r = yp.kontrol_katmani_uygula(e[["tur", "no", "etiket", "kural"]], kk)
    assert r["son_etiket"].tolist() == e["son_etiket"].tolist()    # dosyadaki sütun katmanın çıktısıyla aynı
    sayim = {t: yp.etiket_sayimi(list(r[r["tur"] == t]["son_etiket"])) for t in r["tur"].unique()}
    ajan = {t: yp.etiket_sayimi(list(r[r["tur"] == t]["etiket"])) for t in r["tur"].unique()}
    assert ajan["market"]["uygun"] == 29 and sayim["market"]["uygun"] == 40
    assert ajan["kafe_restoran"]["uygun"] == 35 and sayim["kafe_restoran"]["uygun"] == 36
    assert sayim["ticari_ofis"] == ajan["ticari_ofis"] and sayim["yazilim_ofisi"] == ajan["yazilim_ofisi"]   # tanım 1 satır etiketleri değişmez
    assert yp.kalite_karari(sayim["market"]) == "devam" and yp.kalite_karari(sayim["kafe_restoran"]) == "ertele"


def test_tanim2_kumeleri_gercek_profillerden():
    k1 = yp.pozitif_kumeler(KOK / "models" / "profiller")
    k2 = yp.tanim2_kumeleri(k1)
    assert k2["ticari_ofis"] == ("corporate_or_business_office",) and k2["yazilim_ofisi"] == ("software_development",)
    assert k2["market"] == k1["market"] and k2["kafe_restoran"] == k1["kafe_restoran"]
    assert (yp.SEED_ORNEK_T2, yp.SEED_UYGUN_T2) == (20261212, 20261213)
    with pytest.raises(yp.PozitifHatasi):                           # daraltma öz alt küme olmalı
        yp.tanim2_kumeleri({**k1, "ticari_ofis": ("corporate_or_business_office",)})


def test_esik_metni_karardan_uretilir():
    assert "eşiğe ulaştı" in yp.esik_metni("devam") and "kesin karar kullanıcıda" in yp.esik_metni("devam")
    t = yp.esik_metni("ertele")
    assert "kural gereği ertele önerisi; kesin karar kullanıcıda" in t and "40/50" in t
    assert "35/50" in yp.esik_metni("ertele", 35, 50)
    with pytest.raises(yp.PozitifHatasi):
        yp.esik_metni("belki")


def test_kullanici_kararı_notlari_koddan():
    assert yr.MARKET_NOTU == f"kalite eşiğinde ({yp.ESIK_UYGUN}/{yp.ORNEK_N}), M4 marka alanı kanıtına dayalı"
    assert yr.tur_notu("market") == yr.MARKET_NOTU and yr.tur_notu("kafe_restoran") == yr.KAFE_KARARI
    assert yr.KAFE_KARARI == "ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok"
    assert yr.tur_notu("ticari_ofis") == ""


def test_yaz_tanim1_kontrol_tablosunu_ve_yedegini_reddeder(tmp_path):
    for ad in ("yerlesim-pozitif-kontrol-istanbul.md", "yerlesim-pozitif-kontrol-istanbul-yedek-20261211.md"):
        with pytest.raises(yp.PozitifHatasi):
            yr.yaz(tmp_path / ad, "x")
        assert not (tmp_path / ad).exists()
    yr.yaz(tmp_path / "yerlesim-pozitif-kontrol-tanim2-istanbul.md", "ok")
    assert (tmp_path / "yerlesim-pozitif-kontrol-tanim2-istanbul.md").read_text(encoding="utf-8") == "ok"


def _sahte2(uygun_not_nolari=()):
    o, e = [], []
    for t in yr.TANIM2_TURLER:
        for no in range(1, 51):
            i = f"{t}-t2-{no}"
            o.append({"tur": t, "no": no, "id": i, "ad": f"Uydurma Ad {no}", "kategori": "k", "guven": 0.5, "format": ""})
            e.append({"tur": t, "no": no, "id": i, "etiket": "uygun" if no <= 30 else ("şüpheli" if no <= 48 else "uygun değil"),
                      "gerekce": "g", "kural": "V", "ajan_notu": "Not cümlesi." if (no == 31 or no in uygun_not_nolari) else ""})
    return pd.DataFrame(o), pd.DataFrame(e)


def test_kontrol_tablosu_tanim2_biçim_ve_ajan_notu():
    o, e = _sahte2()
    b = yr.etiketleri_birlestir(o, e, yr.TANIM2_TURLER)
    md = yr.kontrol_tablosu_tanim2("istanbul", b, None)
    assert "| no | İşletme adı | Overture kategorisi | Güven | Ajan etiketi | Kısa gerekçe | Ajan notu | Kullanıcı |" in md
    satirlar = [x for x in md.splitlines() if x.startswith("| ") and not x.startswith("| no") and "---" not in x]
    assert len(satirlar) == (20 + 10) * 2                           # 20 uygun-olmayan + 10 uygun, iki iş türü
    assert all(x.rstrip().endswith("| |") for x in satirlar)        # Kullanıcı sütunu boş
    assert md.count("Not cümlesi.") == 2 and str(yp.SEED_UYGUN_T2) in md and str(yp.SEED_ORNEK_T2) in md
    sec = yp.uygun_ornek(b["ticari_ofis"]["no"], b["ticari_ofis"]["etiket"], 10, yp.SEED_UYGUN_T2)
    assert f"{', '.join(map(str, sec))}" in md
    assert md == yr.kontrol_tablosu_tanim2("istanbul", b, None)


def test_kontrol_tablosu_tanim2_notlu_uygun_satir_seed_disinda_da_gorunur():
    o, e = _sahte2()
    b0 = yr.etiketleri_birlestir(o, e, yr.TANIM2_TURLER)
    sec = set(yp.uygun_ornek(b0["yazilim_ofisi"]["no"], b0["yazilim_ofisi"]["etiket"], yp.UYGUN_GOSTER_N, yp.SEED_UYGUN_T2))
    dis = sorted(set(range(1, 31)) - sec)[0]                        # etiketi uygun, seed'li 10'un dışında
    assert dis not in sec
    o, e = _sahte2(uygun_not_nolari=(dis,))
    b = yr.etiketleri_birlestir(o, e, yr.TANIM2_TURLER)
    md = yr.kontrol_tablosu_tanim2("istanbul", b, None)
    satirlar = [x for x in md.splitlines() if x.startswith("| ") and not x.startswith("| no") and "---" not in x]
    assert any(x.startswith(f"| {dis} | Uydurma Ad {dis} |") and "Not cümlesi." in x for x in satirlar)
    assert yr.notlu_ek_nolar(b["yazilim_ofisi"]) == [dis] and yr.notlu_ek_nolar(b["ticari_ofis"]) == [dis]
    assert len(satirlar) == (20 + 10 + 1) * 2                      # +1: yalnızca notu nedeniyle gösterilen uygun satır
    # ajan notu dolu HER satır tabloda
    notlu = int((b["yazilim_ofisi"]["ajan_notu"] != "").sum())
    assert sum(1 for x in satirlar if "Not cümlesi." in x) == notlu * 2
    assert "ajan notu dolu her satır" in md and "Yalnızca ajan notu nedeniyle gösterilen" in md


def test_etiketle_tanim2_ajan_notu_korunur_ve_kural_tablosu_degismez(tmp_path):
    import shutil
    import yerlesim_pozitif_calistir as yc
    (tmp_path / "models").mkdir()
    for ad in ("yerlesim_pozitif_kural_istanbul.json", "yerlesim_pozitif_ornek_tanim2_istanbul.csv"):
        shutil.copy(KOK / "models" / ad, tmp_path / "models" / ad)
    kural_once = (tmp_path / "models" / "yerlesim_pozitif_kural_istanbul.json").read_bytes()
    d1 = yc.etiketle_tanim2("istanbul", tmp_path)
    assert (d1["ajan_notu"] == "").all() and len(d1) == 100 and set(d1["tur"]) == set(yr.TANIM2_TURLER)
    yol = tmp_path / "models" / "yerlesim_pozitif_etiket_tanim2_istanbul.csv"
    e = pd.read_csv(yol)
    e["ajan_notu"] = e["ajan_notu"].astype(object)
    e.loc[3, "ajan_notu"] = "Deneme notu."
    e.to_csv(yol, index=False, encoding="utf-8")
    d2 = yc.etiketle_tanim2("istanbul", tmp_path)
    assert d2.loc[3, "ajan_notu"] == "Deneme notu." and (d2["ajan_notu"] != "").sum() == 1
    assert d2[["id", "etiket", "kural"]].equals(d1[["id", "etiket", "kural"]])      # not etiketi değiştirmez
    assert (tmp_path / "models" / "yerlesim_pozitif_kural_istanbul.json").read_bytes() == kural_once


def test_gercek_tanim2_etiket_dosyasi_kural_tablosuyla_tutarli_ve_orneklem():
    o = pd.read_csv(KOK / "models" / "yerlesim_pozitif_ornek_tanim2_istanbul.csv")
    e = pd.read_csv(KOK / "models" / "yerlesim_pozitif_etiket_tanim2_istanbul.csv")
    assert len(o) == len(e) == 100 and set(o["tur"]) == set(yr.TANIM2_TURLER) and o.groupby("tur").size().eq(50).all()
    assert set(o[o["tur"] == "ticari_ofis"]["kategori"]) == {"corporate_or_business_office"}
    assert set(o[o["tur"] == "yazilim_ofisi"]["kategori"]) == {"software_development"}
    m = o.merge(e, on=["tur", "no", "id"], validate="1:1")
    for r in m.itertuples():
        kid, et, ge = yp.kural_uygula(r.tur, r.ad, r.kategori, r.guven, KURAL, False, None)
        assert (kid, et, ge) == (r.kural, r.etiket, r.gerekce), (r.tur, r.no)
    # kontrol kararı katmanı tanım 2'de yok: not sütunu etiketi değiştirmez
    assert "son_etiket" not in e.columns


def _kok_kopyasi(tmp_path):
    import shutil
    (tmp_path / "models").mkdir()
    (tmp_path / "reports").mkdir()
    for ad in ("ham", "ornek", "etiket", "etiket_tur1", "kural", "kontrol_karari", "ornek_tanim2", "etiket_tanim2"):
        src = KOK / "models" / (f"yerlesim_pozitif_{ad}_istanbul." + ("json" if ad in ("ham", "kural", "kontrol_karari") else "csv"))
        shutil.copy(src, tmp_path / "models" / src.name)
    kontrol = tmp_path / "reports" / "yerlesim-pozitif-kontrol-istanbul.md"
    kontrol.write_text("BEKCI", encoding="utf-8")
    return kontrol


def test_rapor_yaz_gercek_dosyalarla_gecici_kokte(tmp_path):
    kontrol = _kok_kopyasi(tmp_path)
    karar = yr.rapor_yaz("istanbul", kok=tmp_path, test_sayisi="X geçti")
    assert set(karar) == set(yr.IS_TURLERI)
    assert karar["market"] == "devam" and karar["kafe_restoran"] == "ertele"          # son etiket / tanım 2 (kural gereği; kesin karar kullanıcıda)
    rap = (tmp_path / "reports" / "model-faz5-yerlesim-pozitif.md").read_text(encoding="utf-8")
    kon2 = (tmp_path / "reports" / "yerlesim-pozitif-kontrol-tanim2-istanbul.md").read_text(encoding="utf-8")
    liste = (tmp_path / "reports" / "yerlesim-pozitif-ornek-istanbul.md").read_text(encoding="utf-8")
    assert kontrol.read_text(encoding="utf-8") == "BEKCI"                             # tanım 1 kontrol tablosu yazılmadı
    assert "## 9. Düzeltme 1" in rap and "4.1 Etiketleme kural tablosu" in rap and "Kural özeti" in kon2
    assert "## 10. Kesinleştirme" in rap and "## 11. Tanım 2 (ticari ofis, yazılım ofisi)" in rap
    assert f"en az {yp.ESIK_UYGUN}/{yp.ORNEK_N}" in rap
    assert "kalıcı kapalı" in rap.lower() or "Kalıcı kapalı" in rap
    assert "Claude önerisiyle, kullanıcı onaylı" in rap
    assert yr.MARKET_NOTU in rap and yr.KAFE_KARARI in rap and yr.KAFE_YENIDEN in rap
    assert "Bu rapordaki satır numaraları git dışı dosyalara" in rap and "4 karakterden kısa" in rap
    for metin in (rap, kon2, liste):
        assert "C:\\" not in metin and "/Users/" not in metin and "başarılı" not in metin.lower()
    # model raporu adsızdır; adlar yalnızca git dışı listede ve tanım 2 kontrol tablosunda
    o = pd.concat([pd.read_csv(tmp_path / "models" / "yerlesim_pozitif_ornek_istanbul.csv"),
                   pd.read_csv(tmp_path / "models" / "yerlesim_pozitif_ornek_tanim2_istanbul.csv")])
    import ad_taramasi
    adlar, _, _ = ad_taramasi.ad_listesi_ayikla(list(o["ad"]))
    assert adlar and not [a for a in adlar if a in rap]
    assert any(a in liste for a in adlar[:20])
    # tanım 2 kontrol tablosu: şüpheli + uygun değil hepsi + 10 uygun, Kullanıcı sütunu boş
    e2 = pd.read_csv(tmp_path / "models" / "yerlesim_pozitif_etiket_tanim2_istanbul.csv")
    satir = [x for x in kon2.splitlines() if x.startswith("| ") and x.rstrip().endswith("| |") and "| no |" not in x]
    # şüpheli/uygun değil hepsi + seed'li 10 uygun + yalnızca notu nedeniyle eklenenler
    b2 = yr.etiketleri_birlestir(pd.read_csv(tmp_path / "models" / "yerlesim_pozitif_ornek_tanim2_istanbul.csv"), e2, yr.TANIM2_TURLER)
    toplam = sum(len(yr.gosterilen_nolar(b2[t], yp.SEED_UYGUN_T2, True)[0]) for t in yr.TANIM2_TURLER)
    assert len(satir) == toplam >= int((e2["etiket"] != "uygun").sum()) + 10 * 2
    assert int((e2["ajan_notu"].fillna("") != "").sum()) == sum(1 for x in satir if x.split("|")[7].strip() != "")   # notlu her satır görünür
    assert "ayrıdır ve kullanıcıya sorulmaz" in rap and "ulaşmayan ve ertelenmesi önerilenler: Ticari ofis, Yazılım ofisi;" in rap
    # özet JSON: kesinleştirme ve tanım 2 ayrı anahtar, tanım 1 sayıları silinmedi
    oz = json.loads((tmp_path / "models" / "yerlesim_pozitif_istanbul.json").read_text(encoding="utf-8"))
    assert oz["kesinlestirme"]["market"]["son_etiket"]["uygun"] == 40 and oz["kesinlestirme"]["kafe_restoran"]["son_etiket"]["uygun"] == 36
    assert oz["kesinlestirme"]["kafe_restoran"]["kullanici_karari"] == yr.KAFE_KARARI and oz["kesinlestirme"]["market"]["kullanici_karari"] == yr.MARKET_NOTU
    assert oz["tur"]["ticari_ofis"]["ornek_etiket"]["uygun"] == 19 and set(oz["tanim2"]["tur"]) == set(yr.TANIM2_TURLER)


def test_rapor_diskteki_dosya_kod_ciktisiyla_birebir_ayni(tmp_path):
    disk = KOK / "reports" / "model-faz5-yerlesim-pozitif.md"
    if not disk.exists():
        pytest.skip("diskteki model raporu bu makinede yok")
    import re
    metin = disk.read_text(encoding="utf-8")
    m = re.search(r"- Test: `pytest -q` (.+)\.\n", metin)
    assert m, "rapordaki test satırı bulunamadı"
    _kok_kopyasi(tmp_path)
    # gerçek ham/örnek/etiket dosyaları kopyalandı; rapor kod çıktısıyla aynı olmalı
    yr.rapor_yaz("istanbul", kok=tmp_path, test_sayisi=m.group(1))
    assert (tmp_path / "reports" / "model-faz5-yerlesim-pozitif.md").read_text(encoding="utf-8") == metin
