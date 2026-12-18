"""tools/market_tek.py testleri (Faz 5, tek market endeksi). Veri tamamen sentetiktir; ad uydurmadır; gerçek dosya ve ağ yok."""
import hashlib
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
import ileriye_kayit as ik
import market_bicim_inceleme as mb
import market_tek as mt
import test_market_bicim_inceleme as tmb

KUNYE = """# Künye
| Kaynak | Sürüm | Çekim tarihi | Kapsam | Lisans notu |
|---|---|---|---|---|
| WorldPop Global2 nüfus, Türkiye, constrained | R2025A v1, yıl 2025 | 2026-11-28 | 100 m | CC-BY |
| Overture Maps Places (şema v2.0.0) | 2026-11-18.0 | 2026-11-28 | nokta | CDLA |
| NOAA/EOG VIIRS DNB Annual VNL (Earth Engine) | V2.1 (2019); V2.2 (2023, 2025) | 2026-11-28 | 15 arc-sn | açık |
"""
CFG = "config/sehirler.json"


def _sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _m():
    sat = [("A101", "mahalle market", "magaza", "grocery_store", 41.000, 29.000),
           ("Zincirx", "indirim", "magaza", "discount_store", 41.001, 29.000),
           ("bilinmiyor", "süpermarket", "magaza", "superstore", 41.002, 29.000),
           ("bilinmiyor", "mahalle market", "magaza", "convenience_store", 41.003, 29.000),
           ("Zinciry", "süpermarket", "toptan", "superstore", 41.004, 29.000)]
    return pd.DataFrame(sat, columns=["zincir", "format", "nokta_turu", "tax_primary", "lat", "lon"])


# ---------------------------------------------------------------- saf fonksiyonlar
def test_rakip_kumesi_butun_magazalar_toptan_haric():
    mk = mt.rakip_kumesi(_m())
    assert len(mk) == 4 and (mk["nokta_turu"] == "magaza").all()
    assert set(mk["format"]) == {"mahalle market", "indirim", "süpermarket"}      # biçim ayrımı yok: hepsi birlikte


def test_ozellik_hesapla_sutunlar_ve_sayim():
    hucre = pd.DataFrame({"h3": ["a", "b", "c"], "lat": [41.0015, 41.0015, 41.10], "lng": [29.0, 29.0, 29.0], "nufus": [100.0, 0.0, 50.0]})
    o, sapma = mt.ozellik_hesapla(hucre, mt.rakip_kumesi(_m()))
    assert list(o.columns) == ["h3", "rakip_10dk_market", "cekim_market_a18"]
    assert o["h3"].tolist() == ["a", "b", "c"]
    assert o["rakip_10dk_market"].tolist() == [4, 4, 0]        # dört mağaza 615 m içinde; toptan sayılmaz
    assert sapma < 1e-9
    assert (o["cekim_market_a18"] >= 0).all()


def test_baglam_genislet_kopya_ve_sutun_kumesi():
    aday = pd.DataFrame({"h3": ["b", "a"], "lat": [0.0, 0.0]})
    ozel = pd.DataFrame({"h3": ["a", "b", "c"], "rakip_10dk_market": [1, 2, 3], "cekim_market_a18": [0.1, 0.2, 0.3]})
    ctx = {"aday": aday, "mevcut": {"nufus_10dk"}, "kat_mevcut": set(), "ilce": {}}
    c2 = mt.baglam_genislet(ctx, ozel)
    assert c2["aday"]["rakip_10dk_market"].tolist() == [2, 1]          # h3 eşlemesi, sıra aday sırası
    assert c2["aday"]["cekim_market_a18"].tolist() == [0.2, 0.1]
    assert {"rakip_10dk_market", "cekim_market_a18", "nufus_10dk"} <= c2["mevcut"]
    assert "rakip_10dk_market" not in ctx["aday"].columns and ctx["mevcut"] == {"nufus_10dk"}   # girdi değişmedi


def test_esit_yardimcisi():
    assert mt._esit({"a": [1, 2.0], "b": {"c": 1}}, {"a": [1, 2.0 + 1e-14], "b": {"c": 1}})
    assert not mt._esit({"a": [1, 2]}, {"a": [1, 3]})
    assert not mt._esit({"a": 1}, {"a": 1, "b": 2})
    assert not mt._esit(0.5, 0.6)


def test_bicim_yardimcilari_ve_notlar():
    assert mt._o(0.496) == "%49,6" and mt._f(0.5, 2) == "0,50" and mt._n(18071) == "18.071"
    assert "0, çevrede market olmadığı anlamına gelmez" in mt.RAKIP_NOTU and "75 kayıt" in mt.RAKIP_NOTU and "3.593" in mt.RAKIP_NOTU
    assert mt.KARAR_48.startswith("Kafe, ofis ve yazılım endeksleri") and "altı endeksin hiçbiri" in mt.KARAR_48
    assert "eski üç market biçimini kapsar" in mt.KARAR_48_EK


def test_yollar_sehir_parametreli_ve_eski_desene_uymaz():
    y = mt.yollar("deneme", "/x")
    assert y["endeks"].name == "endeks_market_tek_deneme.parquet"
    assert not y["endeks"].name.startswith("endeks_deneme_")      # ileriye_kayit.kaydet'in endeks_<şehir>_* deseni yakalamaz
    assert y["kayit"].name == "ileriye_kayit_market_tek_deneme.json"


# ---------------------------------------------------------------- sentetik şehirle uçtan uca
def _kur(tmp_path):
    kok = tmb._kur(tmp_path)           # sentetik şehir "deneme": 3 eski biçim endeksi dahil
    (kok / "models" / "profiller_v2").mkdir(exist_ok=True)
    shutil.copy(KOK / "models/profiller_v2/market.json", kok / "models" / "profiller_v2" / "market.json")
    kt = pd.read_parquet(kok / "features/kategori_10dk_deneme.parquet")
    aday_h3 = kt.loc[kt["aday_f5"], "h3"].to_numpy()
    rng = np.random.default_rng(5)
    pd.DataFrame({"h3": aday_h3, "skor_ana": rng.random(len(aday_h3))}).to_parquet(kok / "features/yerlesim_deneme_market.parquet", index=False)
    mb.main("deneme", kok=kok, yapilandirma=str(kok / CFG))
    return kok


@pytest.fixture
def kok(tmp_path):
    return _kur(tmp_path)


def _calistir(kok, **kw):
    return mt.calistir("deneme", kok=kok, yapilandirma=str(kok / CFG), histogram_yaz=False, **kw)


def test_calistir_yalnizca_yeni_dosyalar_ve_sutun_duzeni(kok):
    onceki = {p.relative_to(kok).as_posix(): _sha(p) for p in kok.rglob("*") if p.is_file()}
    s = _calistir(kok)
    sonraki = {p.relative_to(kok).as_posix(): _sha(p) for p in kok.rglob("*") if p.is_file()}
    assert set(sonraki) - set(onceki) == {"features/market_tek_ozellik_deneme.parquet", "features/endeks_market_tek_deneme.parquet",
                                         "models/endeks_ozet_market_tek_deneme.json", "reports/model-faz5-market-tek.md"}
    assert all(sonraki[a] == onceki[a] for a in onceki)             # var olan hiçbir dosya değişmedi
    assert s["ozet"]["saglama"]["tuttu"] is True and s["ozet"]["saglama"]["bellek_s2_en_buyuk_mutlak_fark"] <= 1e-9
    e = pd.read_parquet(kok / "features/endeks_market_tek_deneme.parquet")
    eski = pd.read_parquet(kok / "features/endeks_deneme_market_indirim.parquet")
    assert list(e.columns) == list(eski.columns)                    # eski endeks dosyalarıyla aynı sütun düzeni
    assert e["h3"].tolist() == eski["h3"].tolist()
    # S2 ile aynı sıra: üç eski biçimin S2 senaryosundaki ham skoruyla birebir
    inc = json.loads((kok / "models/market_bicim_inceleme_deneme.json").read_text(encoding="utf-8"))
    assert inc["s2_uc_bicim_ayni_endeks"] is True
    assert e["sira"].min() == 1 and ((e["endeks"] >= 0) & (e["endeks"] <= 100)).all()
    j = json.loads((kok / "models/endeks_ozet_market_tek_deneme.json").read_text(encoding="utf-8"))
    assert set(j) >= {"meta", "profiller", "saglama", "karsilastirma", "rakip_sifir", "ilk20_tablo", "ilk10_ilce"}
    assert [x["sira"] for x in j["ilk20_tablo"]] == sorted(x["sira"] for x in j["ilk20_tablo"])
    r = (kok / "reports/model-faz5-market-tek.md").read_text(encoding="utf-8")
    for baslik in ("## Sade özet", "## 1.", "## 2.", "## 5. Rakip = 0", "## 6. Eski üç biçimle", "## 9. Sınırlılıklar", "## 10. Önceden bilinenler", "## 11. Bilinmeyenler"):
        assert baslik in r
    assert mt.ESKI_YANILTICI_NOT in r and mt.RAKIP_NOTU in r and mt.KARAR_48 in r and mt.KARAR_48_EK in r
    assert "ciro" in r.lower() and "daha iyi" not in r.lower()


def test_calistir_ikinci_kez_ezmez(kok):
    _calistir(kok)
    with pytest.raises(mt.MarketTekHatasi):
        _calistir(kok)


def test_saglama_kayitli_s2_farkliysa_durur_ve_dosya_yazmaz(kok):
    yol = kok / "models/market_bicim_inceleme_deneme.json"
    j = json.loads(yol.read_text(encoding="utf-8"))
    j["senaryolar"]["S2"]["indirim"]["rakip_sifir_aday"]["sayi"] += 1       # bozulmuş kayıt
    yol.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(mt.MarketTekHatasi):
        _calistir(kok)
    assert not (kok / "features/endeks_market_tek_deneme.parquet").exists()
    assert not (kok / "models/endeks_ozet_market_tek_deneme.json").exists()
    assert not (kok / "reports/model-faz5-market-tek.md").exists()


def test_saglama_eski_profil_farkliysa_durur(kok):
    """Eski profilin ağırlığı oynanırsa bellek S2 hesabı üretilenle uyuşmaz: sağlama tutmaz, dosya yazılmaz."""
    yol = kok / "models/profiller/market.json"
    p = json.loads(yol.read_text(encoding="utf-8"))
    p["bilesenler"][0]["agirlik"] += 0.05
    p["bilesenler"][1]["agirlik"] -= 0.05
    yol.write_text(json.dumps(p, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(mt.MarketTekHatasi):
        _calistir(kok)
    assert not (kok / "features/market_tek_ozellik_deneme.parquet").exists()


def test_karsilastirma_ve_rakip_sifir_tutarli(kok):
    s = _calistir(kok)["ozet"]
    k = s["karsilastirma"]
    n = s["girdi"]["aday_hucre"]
    assert set(k["biciler"]) == {"indirim", "supermarket", "mahalle_market"}
    for x in k["biciler"].values():
        assert -1.0 <= x["spearman"] <= 1.0 and 0 <= x["ilk10"] <= 10 and 0 <= x["ilk20"] <= 20
        assert 0 <= x["ilk_yuzde10"] <= k["ilk_yuzde10_hucre"]
    assert k["ilk_yuzde10_hucre"] == mb.ilk_yuzde_adet(n)
    sf = s["rakip_sifir"]
    g = sf["gruplar"]["aday"]
    assert g["taban"] == n and g["rakip_sifir"] == sum(c["rakip_sifir"] for c in sf["ceyrek_oranlari"])
    assert sum(c["hucre"] for c in sf["ceyrek_oranlari"]) == n
    if g["rakip_sifir"]:
        assert sum(g["ceyrek_dagilimi"]) == g["rakip_sifir"]
        assert g["yirmi_dk_icinde_en_az_bir_magaza"] + g["yirmi_dk_icinde_magaza_yok"] == g["rakip_sifir"]
    # rakip sayıları üretilen endeksteki ham_rakip ile aynı
    e = pd.read_parquet(kok / "features/endeks_market_tek_deneme.parquet")
    assert g["rakip_sifir"] == int((e["ham_rakip"] == 0).sum())


# ---------------------------------------------------------------- ikinci ileriye dönük kayıt
def _ilk_kayit(kok):
    (kok / "data" / "KUNYE.md").write_text(KUNYE, encoding="utf-8")
    pd.DataFrame({"id": ["p1", "p2"]}).to_parquet(kok / "data/ham/overture/places_deneme_bbox_2026-11-18.parquet")
    (kok / "tools").mkdir(exist_ok=True)
    (kok / "tools" / "poi_cek.py").write_text("FORMAT_ESLEME = {}\n", encoding="utf-8")
    return ik.kaydet("deneme", "2026-12", kok=kok, commit="abc123", kayit_tarihi="2026-12-16")


@pytest.fixture
def kayitli(kok):
    _calistir(kok)
    ilk = _ilk_kayit(kok)
    shutil.copy(KOK / "tools" / "market_tek.py", kok / "tools" / "market_tek.py")        # kayıt kodun SHA-256 değerini kök altındaki yoldan denetler
    k = mt.kaydet("deneme", kok=kok, commit="def456", kayit_tarihi="2026-12-17")
    return kok, ilk, k


def test_kaydet_icerik(kayitli):
    kok, ilk, k = kayitli
    assert k["arsiv_dizini"] == "data/arsiv/2026-12-market-tek"
    assert [d["rol"] for d in k["dosyalar"]] == ["endeks", "ozellik", "profil"]
    for d in k["dosyalar"]:
        assert (kok / k["arsiv_dizini"] / d["yol"]).is_file()
        assert d["sha256"] == _sha(kok / d["yol"])
    assert "market için esas sıralama (karar 50)" in k["esas_siralama_notu"]
    assert k["ilk_kayit_atif"]["kayit_sha256"] == _sha(kok / "models/ileriye_kayit_deneme.json")
    th = next(d for d in ilk["dosyalar"] if d["rol"] == "temel_cizgi_girdisi")
    assert k["temel_cizgi"]["sha256"] == th["sha256"] and k["temel_cizgi"]["yol"] == th["yol"]       # temel çizgi ilk kayıttakiyle aynı (atıf)
    assert k["temel_cizgi"]["ilk10"] == ilk["temel_cizgi"]["ilk10"]
    assert k["overture_poi_atif"] == [{"yol": d["yol"], "sha256": d["sha256"], "satir_sayisi": d["satir_sayisi"]}
                                      for d in ilk["dosyalar"] if d["rol"] == "overture_poi"]
    assert k["aday_hucre_sayisi"] == ilk["aday_hucre_sayisi"]
    o = k["skorlar"][0]["ilk10"]
    e = pd.read_parquet(kok / "features/endeks_market_tek_deneme.parquet")
    assert o == ik.ilk_yuzde_ozet(e["endeks"].to_numpy())                       # ilk kayıttaki kesirli kural
    assert k["en_erken_test_tarihi"] == ik.EN_ERKEN_TEST and "ciro" not in k["uyari"].lower().replace("ciro veya", "")
    assert len(k["eski_uc_bicim_bilgi"]["skorlar"]) == 3


def test_ilk_kayit_degismez_ve_ik_dogrula_temiz(kayitli):
    kok, ilk, _ = kayitli
    onceki = _sha(kok / "models/ileriye_kayit_deneme.json")
    assert ik.dogrula("deneme", kok=kok)["tamam"] is True
    assert _sha(kok / "models/ileriye_kayit_deneme.json") == onceki
    # ilk kaydın arşivinde yeni market endeksi yoktur (ayrı arşiv)
    assert not (kok / "data/arsiv/2026-12/features/endeks_market_tek_deneme.parquet").exists()


def test_dogrula_temiz(kayitli):
    kok, _, _ = kayitli
    r = mt.dogrula("deneme", kok=kok)
    assert r["tamam"] is True and r["sorunlar"] == [] and r["kontrol_edilen_dosya"] == 3
    assert r["kaynak_uyarilari"] == []


def test_kaydet_ikinci_kez_ezmez(kayitli):
    kok, _, _ = kayitli
    onceki = _sha(kok / "models/ileriye_kayit_market_tek_deneme.json")
    with pytest.raises(ik.ArsivCakismasi):
        mt.kaydet("deneme", kok=kok, commit="x")
    assert _sha(kok / "models/ileriye_kayit_market_tek_deneme.json") == onceki


def test_kaydet_ilk_kayit_yoksa_hata(kok):
    _calistir(kok)
    with pytest.raises(ik.ArsivHatasi):
        mt.kaydet("deneme", kok=kok, commit="x")
    assert not (kok / "models/ileriye_kayit_market_tek_deneme.json").exists()


def test_kaydet_arsivde_farkli_dosya_varsa_hata_ve_kayit_yazilmaz(kok):
    _calistir(kok)
    _ilk_kayit(kok)
    hedef = kok / "data/arsiv/2026-12-market-tek/features/endeks_market_tek_deneme.parquet"
    hedef.parent.mkdir(parents=True)
    hedef.write_bytes(b"baska")
    with pytest.raises(ik.ArsivCakismasi):
        mt.kaydet("deneme", kok=kok, commit="x")
    assert hedef.read_bytes() == b"baska"
    assert not (kok / "models/ileriye_kayit_market_tek_deneme.json").exists()


def test_dogrula_arsiv_bozulursa_yakalar(kayitli):
    kok, _, k = kayitli
    (kok / k["arsiv_dizini"] / k["dosyalar"][0]["yol"]).write_bytes(b"bozuk")
    r = mt.dogrula("deneme", kok=kok)
    assert r["tamam"] is False and any("SHA-256" in s for s in r["sorunlar"])


def test_dogrula_ilk10_ozeti_oynanirsa_yakalar(kayitli):
    kok, _, _ = kayitli
    yol = kok / "models/ileriye_kayit_market_tek_deneme.json"
    j = json.loads(yol.read_text(encoding="utf-8"))
    j["skorlar"][0]["ilk10"]["sinir_skoru"] += 1.0
    yol.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    r = mt.dogrula("deneme", kok=kok)
    assert r["tamam"] is False and any("ilk10 özeti" in s for s in r["sorunlar"])


def test_dogrula_ilk_kayit_degisirse_yakalar(kayitli):
    kok, _, _ = kayitli
    yol = kok / "models/ileriye_kayit_deneme.json"
    yol.write_text(yol.read_text(encoding="utf-8") + " ", encoding="utf-8")
    r = mt.dogrula("deneme", kok=kok)
    assert r["tamam"] is False and any("ilk kayıt dosyası değişmiş" in s for s in r["sorunlar"])


def test_dogrula_kaynak_degisirse_uyari_ama_arsiv_gecerli(kayitli):
    kok, _, k = kayitli
    (kok / k["dosyalar"][1]["yol"]).write_bytes(b"x")
    r = mt.dogrula("deneme", kok=kok)
    assert r["tamam"] is True and any("kaynak dosya kayıttan sonra değişmiş" in u for u in r["kaynak_uyarilari"])


def test_dogrula_kayit_yoksa_hata(kok):
    with pytest.raises(ik.ArsivHatasi):
        mt.dogrula("deneme", kok=kok)


def test_cli_dogrula_ve_rapor_yeniden(kayitli, capsys):
    kok, _, _ = kayitli
    assert mt.cli(["--sehir", "deneme", "--kok", str(kok), "--yapilandirma", str(kok / CFG), "--dogrula"]) == 0
    assert "DOĞRULAMA: TAMAM" in capsys.readouterr().out
    dis = kok / "dis.json"
    dis.write_text(json.dumps({"pytest": "ORNEK-PYTEST", "sha": "ORNEK-SHA"}), encoding="utf-8")
    assert mt.cli(["--sehir", "deneme", "--kok", str(kok), "--yapilandirma", str(kok / CFG), "--rapor-yeniden", "--dis", str(dis)]) == 0
    r = (kok / "reports/model-faz5-market-tek.md").read_text(encoding="utf-8")
    assert "ORNEK-PYTEST" in r and "ORNEK-SHA" in r
