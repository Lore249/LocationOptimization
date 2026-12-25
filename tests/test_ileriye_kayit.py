"""tools/ileriye_kayit.py testleri (Faz 5, Adım 5.6, C1). Veri tamamen uydurmadır; gerçek dosya ve ağ yok."""
import hashlib
import json
import pathlib
import subprocess
import sys
from fractions import Fraction

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import ileriye_kayit as ik  # noqa: E402

SEHIR = "ornekkent"
KUNYE = """# Künye
| Kaynak | Sürüm | Çekim tarihi | Kapsam | Lisans notu |
|---|---|---|---|---|
| WorldPop Global2 nüfus, Türkiye, constrained | R2025A v1, yıl 2025 | 2026-11-28 | 100 m | CC-BY |
| Overture Maps Places (şema v2.0.0) | 2026-11-18.0 | 2026-11-28 | nokta | CDLA |
| NOAA/EOG VIIRS DNB Annual VNL (Earth Engine) | V2.1 (2019); V2.2 (2023, 2025) | 2026-11-28 | 15 arc-sn | açık |
| Overture Maps Places (şema v2.0.0), Ornekkent; dosyalar x | 2026-11-18.0 (aynı sürüm) | 2026-12-08 | nokta | CDLA |
| Overture Maps Places (şema v2.0.0), Ornekkent, arşiv; dosyalar y | 2026-10-21.0 | 2026-12-15 | nokta | CDLA |
"""
ENDEKSLER = ["endeks_ornekkent_a", "endeks_ornekkent_b", "endeks_ornekkent_c",
             "endeks_ornekkent_d", "endeks_ornekkent_e", "endeks_ornekkent_f"]


def _kur(kok, n=25, seed=3):
    """Uydurma proje kökü: 6 endeks, yerleşim, özellik dosyası, 2 profil, KUNYE."""
    rng = np.random.default_rng(seed)
    h3 = [f"hucre{i:03d}" for i in range(n)]
    (kok / "features").mkdir(parents=True)
    (kok / "models" / "profiller").mkdir(parents=True)
    (kok / "data").mkdir()
    for ad in ENDEKSLER:
        pd.DataFrame({"h3": h3, "endeks": rng.permutation(n).astype(float)}).to_parquet(kok / "features" / f"{ad}.parquet")
    pd.DataFrame({"h3": h3, "skor_ana": rng.random(n)}).to_parquet(kok / "features" / f"yerlesim_{SEHIR}_market.parquet")
    # özellik dosyası aday olmayan fazladan hücre de içerir
    pd.DataFrame({"h3": h3 + ["dis1", "dis2"], "nufus_10dk": list(rng.random(n)) + [9.0, 9.0]}).to_parquet(
        kok / "features" / f"h3_ozellikler_{SEHIR}.parquet")
    (kok / "models" / "profiller" / "market.json").write_text('{"w": 1}', encoding="utf-8")
    (kok / "models" / "profiller" / "kafe.json").write_text('{"w": 2}', encoding="utf-8")
    (kok / "data" / "KUNYE.md").write_text(KUNYE, encoding="utf-8")
    ham = kok / "data" / "ham" / "overture"
    ham.mkdir(parents=True)
    pd.DataFrame({"id": [f"p{i}" for i in range(7)]}).to_parquet(ham / f"places_{SEHIR}_bbox_2026-11-18.parquet")
    pd.DataFrame({"id": ["p1", "p2", "p3"]}).to_parquet(ham / f"marketler_{SEHIR}_bbox_2026-11-18.parquet")
    (kok / "tools").mkdir()
    (kok / "tools" / "poi_cek.py").write_text("FORMAT_ESLEME = {}\n", encoding="utf-8")
    return h3


@pytest.fixture
def kok(tmp_path):
    _kur(tmp_path)
    return tmp_path


def _kayit(kok, **kw):
    return ik.kaydet(SEHIR, "2026-12", kok=kok, commit="abc123", kayit_tarihi="2026-12-16", **kw)


# ----------------------------------------------------------------- sha256 ve kopya
def test_sha256_bilinen_deger(tmp_path):
    d = tmp_path / "x.bin"
    d.write_bytes(b"merhaba")
    assert ik.sha256_dosya(d) == hashlib.sha256(b"merhaba").hexdigest()


def test_kopyala_yeni_dosya_ve_ozet(tmp_path):
    k = tmp_path / "k.txt"
    k.write_bytes(b"abc")
    h = tmp_path / "a" / "b" / "k.txt"
    s = ik.guvenli_kopyala(k, h)
    assert s == "kopyalandi" and h.read_bytes() == b"abc"


def test_kopyala_ayni_icerik_gecer(tmp_path):
    k = tmp_path / "k.txt"
    k.write_bytes(b"abc")
    h = tmp_path / "h.txt"
    ik.guvenli_kopyala(k, h)
    assert ik.guvenli_kopyala(k, h) == "zaten_ayni"


def test_kopyala_farkli_icerik_hata_ve_uzerine_yazmaz(tmp_path):
    k = tmp_path / "k.txt"
    k.write_bytes(b"abc")
    h = tmp_path / "h.txt"
    h.write_bytes(b"eski")
    with pytest.raises(ik.ArsivCakismasi):
        ik.guvenli_kopyala(k, h)
    assert h.read_bytes() == b"eski"


def test_kopyala_dogrulama_basarisiz_olursa_hedef_birakilmaz(tmp_path, monkeypatch):
    k = tmp_path / "k.txt"
    k.write_bytes(b"abc")
    h = tmp_path / "h.txt"
    gercek = ik.sha256_dosya
    cagri = {"n": 0}

    def sahte(yol):
        cagri["n"] += 1
        return gercek(yol) if cagri["n"] == 1 else "0" * 64   # kopyanın özeti bozuk görünür

    monkeypatch.setattr(ik, "sha256_dosya", sahte)
    with pytest.raises(ik.ArsivHatasi):
        ik.guvenli_kopyala(k, h)
    assert not h.exists()


# ----------------------------------------------------------------- ilk %10 özeti
def test_ilk_yuzde_bagsiz():
    s = np.arange(100, dtype=float)       # 0..99
    o = ik.ilk_yuzde_ozet(s)
    assert o["n"] == 100 and o["ilk10_hucre_sayisi"] == 10
    assert o["kesin_ustte"] == 9 and o["sinir_skoru"] == 90.0 and o["sinir_grup_boyu"] == 1
    assert o["sinir_kesri"] == "1/1" and o["ilk10_kesirli"] == 10.0


def test_ilk_yuzde_kesirli_n_ve_baglar():
    # n=25 -> n_ust = 2,5 ; 3. en büyük skor 7 ve üçlü bağ var
    s = np.array([9, 8, 7, 7, 7] + [1] * 20, dtype=float)
    o = ik.ilk_yuzde_ozet(s)
    assert o["n"] == 25 and o["ilk10_kesirli"] == 2.5 and o["ilk10_hucre_sayisi"] == 3
    assert o["sinir_skoru"] == 7.0 and o["kesin_ustte"] == 2 and o["sinir_grup_boyu"] == 3
    assert Fraction(o["sinir_kesri"]) == Fraction(1, 6)      # (2,5 - 2) / 3
    assert o["sinir_kesri_ondalik"] == pytest.approx(1 / 6)


def test_ilk_yuzde_tum_esit():
    o = ik.ilk_yuzde_ozet(np.ones(20))
    assert o["kesin_ustte"] == 0 and o["sinir_grup_boyu"] == 20 and Fraction(o["sinir_kesri"]) == Fraction(1, 10)


def test_ilk_yuzde_dogrulama_modulu_ile_ayni_sinir():
    pytest.importorskip("sklearn")
    import dogrulama
    rng = np.random.default_rng(1)
    s = rng.integers(0, 40, 333).astype(float)
    y = (rng.random(333) < 0.2).astype(int)
    o = ik.ilk_yuzde_ozet(s)
    ust = s > o["sinir_skoru"]
    bag = s == o["sinir_skoru"]
    beklenen = (y[ust].sum() + y[bag].sum() * float(Fraction(o["sinir_kesri"]))) / y.sum()
    assert dogrulama.ilk_yuzde_isabet(y, s) == pytest.approx(beklenen)


def test_ilk_yuzde_nan_hata():
    with pytest.raises(ValueError):
        ik.ilk_yuzde_ozet(np.array([1.0, np.nan, 2.0]))


# ----------------------------------------------------------------- KUNYE
def test_kunye_surumleri_sehre_ozel_satir():
    v = ik.kunye_surumleri(KUNYE, SEHIR)
    assert v["overture"].startswith("2026-11-18.0")
    assert v["worldpop"].startswith("R2025A v1")
    assert v["viirs"].startswith("V2.1")


def test_kunye_surumleri_eksik_satir_hata():
    with pytest.raises(ik.ArsivHatasi):
        ik.kunye_surumleri("| a | b |\n", SEHIR)


# ----------------------------------------------------------------- kaydet
def test_kaydet_dosya_sayisi_ve_kopyalar(kok):
    k = _kayit(kok)
    yollar = [d["yol"] for d in k["dosyalar"]]
    assert len(yollar) == 6 + 1 + 1 + 2 + 2
    for d in k["dosyalar"]:
        arsiv = kok / "data" / "arsiv" / "2026-12" / d["yol"]
        assert arsiv.is_file()
        assert ik.sha256_dosya(arsiv) == d["sha256"] == ik.sha256_dosya(kok / d["yol"])


def test_kaydet_satir_sayilari_ve_aday(kok):
    k = _kayit(kok)
    assert k["aday_hucre_sayisi"] == 25
    by = {d["yol"]: d for d in k["dosyalar"]}
    assert by["features/endeks_ornekkent_a.parquet"]["satir_sayisi"] == 25
    assert by[f"features/h3_ozellikler_{SEHIR}.parquet"]["satir_sayisi"] == 27
    assert by["models/profiller/market.json"]["satir_sayisi"] is None


def test_kaydet_skorlar_ve_temel_cizgi(kok):
    k = _kayit(kok)
    assert len(k["skorlar"]) == 7
    ana = [s for s in k["skorlar"] if s["rol"] == "ana"]
    assert len(ana) == 6 and all(s["skor_sutunu"] == "endeks" for s in ana)
    bilgi = [s for s in k["skorlar"] if s["rol"] == "bilgi"]
    assert len(bilgi) == 1 and bilgi[0]["skor_sutunu"] == "skor_ana"
    tc = k["temel_cizgi"]
    assert tc["ad"] == "nufus_10dk" and tc["ilk10"]["n"] == 25      # yalnızca aday hücreler
    # hücre listesi yazılmaz
    assert "hucre000" not in json.dumps(k)


def test_kaydet_meta(kok):
    k = _kayit(kok)
    assert k["commit"] == "abc123" and k["kayit_tarihi"] == "2026-12-16" and k["sehir"] == SEHIR
    assert k["en_erken_test_tarihi"] == "2027-06"
    assert "faz5-overture-arsivi" in k["test_kurali"]["dayanak"] and "karar 42" in k["test_kurali"]["dayanak"]
    assert k["test_kurali"]["esik"] == 0.20
    assert k["veri_surumleri"]["overture"].startswith("2026-11-18.0")
    assert (kok / "models" / f"ileriye_kayit_{SEHIR}.json").is_file()


def test_kaydet_farkli_adaylar_hata(kok):
    pd.DataFrame({"h3": ["baska1", "baska2"], "endeks": [1.0, 2.0]}).to_parquet(kok / "features" / "endeks_ornekkent_a.parquet")
    with pytest.raises(ik.ArsivHatasi):
        _kayit(kok)


def test_kaydet_ozellikte_aday_eksikse_hata(kok):
    pd.DataFrame({"h3": ["hucre000"], "nufus_10dk": [1.0]}).to_parquet(kok / "features" / f"h3_ozellikler_{SEHIR}.parquet")
    with pytest.raises(ik.ArsivHatasi):
        _kayit(kok)


def test_kaydet_ikinci_kez_kayit_dosyasini_ezmez(kok):
    _kayit(kok)
    with pytest.raises(ik.ArsivCakismasi):
        _kayit(kok)


def test_kaydet_arsivde_farkli_dosya_varsa_hata_ve_kayit_yazilmaz(kok):
    ark = kok / "data" / "arsiv" / "2026-12" / "models" / "profiller"
    ark.mkdir(parents=True)
    (ark / "market.json").write_text("baska", encoding="utf-8")
    with pytest.raises(ik.ArsivCakismasi):
        _kayit(kok)
    assert not (kok / "models" / f"ileriye_kayit_{SEHIR}.json").exists()
    assert (ark / "market.json").read_text(encoding="utf-8") == "baska"


def test_kaydet_eksik_kaynak_hata(kok):
    (kok / "models" / "profiller" / "market.json").unlink()
    (kok / "models" / "profiller" / "kafe.json").unlink()
    with pytest.raises(ik.ArsivHatasi):
        _kayit(kok)


# ----------------------------------------------------------------- doğrula
def test_dogrula_temiz(kok):
    _kayit(kok)
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is True and r["sorunlar"] == [] and r["kontrol_edilen_dosya"] == 12


def test_dogrula_arsiv_dosyasi_degisirse_yakalar(kok):
    k = _kayit(kok)
    hedef = kok / "data" / "arsiv" / "2026-12" / "models" / "profiller" / "market.json"
    hedef.write_text('{"w": 99}', encoding="utf-8")
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is False and any("market.json" in s for s in r["sorunlar"])


def test_dogrula_arsiv_dosyasi_silinirse_yakalar(kok):
    _kayit(kok)
    (kok / "data" / "arsiv" / "2026-12" / "features" / "endeks_ornekkent_b.parquet").unlink()
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is False and any("yok" in s for s in r["sorunlar"])


def test_dogrula_kayit_sayilari_oynanirsa_yakalar(kok):
    _kayit(kok)
    yol = kok / "models" / f"ileriye_kayit_{SEHIR}.json"
    j = json.loads(yol.read_text(encoding="utf-8"))
    j["skorlar"][0]["ilk10"]["sinir_skoru"] += 1
    yol.write_text(json.dumps(j), encoding="utf-8")
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is False and any("ilk10" in s for s in r["sorunlar"])


def test_dogrula_kaynak_degisirse_uyari_ama_arsiv_gecerli(kok):
    _kayit(kok)
    (kok / "models" / "profiller" / "market.json").write_text('{"w": 5}', encoding="utf-8")
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is True and any("market.json" in u for u in r["kaynak_uyarilari"])


def test_dogrula_kayit_yoksa_hata(kok):
    with pytest.raises(ik.ArsivHatasi):
        ik.dogrula(SEHIR, kok=kok)


# ----------------------------------------------------------------- komut satırı
def test_cli_kaydet_ve_dogrula(kok, monkeypatch, capsys):
    monkeypatch.setattr(ik, "_git_head", lambda kok: "deadbeef")
    monkeypatch.setattr(ik, "_git_kaynak_durumu", lambda kok, yollar: None)
    monkeypatch.setattr(ik, "_git_kod_durumu", lambda kok, yol: (True, "b" * 64))
    assert ik.main(["--sehir", SEHIR, "--donem", "2026-12", "--kok", str(kok)]) == 0
    assert ik.main(["--dogrula", "--sehir", SEHIR, "--kok", str(kok)]) == 0
    (kok / "data" / "arsiv" / "2026-12" / "models" / "profiller" / "kafe.json").write_text("x", encoding="utf-8")
    assert ik.main(["--dogrula", "--sehir", SEHIR, "--kok", str(kok)]) == 1


def test_git_head_gercek_depo(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x"], cwd=tmp_path, check=True)
    h = ik._git_head(tmp_path)
    assert len(h) == 40


def test_git_kaynak_durumu_izlenen_degismis_ve_git_disi(tmp_path):
    g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *a], cwd=tmp_path, check=True,
                                  capture_output=True)
    g("init", "-q")
    (tmp_path / "a.json").write_text("1", encoding="utf-8")
    (tmp_path / "b.json").write_text("1", encoding="utf-8")
    (tmp_path / "c.parquet").write_text("1", encoding="utf-8")
    g("add", "a.json", "b.json")
    g("commit", "-q", "-m", "x")
    (tmp_path / "b.json").write_text("2", encoding="utf-8")
    d = ik._git_kaynak_durumu(tmp_path, ["a.json", "b.json", "c.parquet"])
    assert d == {"izlenen_degismemis": 1, "izlenen_degismis": ["b.json"], "git_disi": ["c.parquet"]}


# ----------------------------------------------------------------- 2026-11-18 POI dosyaları ve pozitif üretim kodu
POI_P = f"data/ham/overture/places_{SEHIR}_bbox_2026-11-18.parquet"
POI_M = f"data/ham/overture/marketler_{SEHIR}_bbox_2026-11-18.parquet"


def test_poi_dosyalari_kayitta_satir_sayisi_ve_arsivde(kok):
    k = _kayit(kok)
    by = {d["yol"]: d for d in k["dosyalar"]}
    assert by[POI_P]["satir_sayisi"] == 7 and by[POI_M]["satir_sayisi"] == 3
    assert by[POI_P]["rol"] == by[POI_M]["rol"] == "overture_poi"
    for y in (POI_P, POI_M):
        assert ik.sha256_dosya(kok / "data" / "arsiv" / "2026-12" / y) == by[y]["sha256"]


def test_poi_dosya_adi_surumden_gelir(kok):
    # KUNYE sürümü değişirse beklenen dosya adı da değişir; eski adlı dosya artık aranmaz
    (kok / "data" / "KUNYE.md").write_text(KUNYE.replace("| 2026-11-18.0 | 2026-11-28 | nokta | CDLA |",
                                                        "| 2027-01-20.0 | 2026-11-28 | nokta | CDLA |").replace(
        "| 2026-11-18.0 (aynı sürüm)", "| 2027-01-20.0 (aynı sürüm)"), encoding="utf-8")
    with pytest.raises(ik.ArsivHatasi, match="2027-01-20"):
        _kayit(kok)


def test_poi_dosyasi_eksikse_kayit_hata(kok):
    (kok / POI_M).unlink()
    with pytest.raises(ik.ArsivHatasi, match="marketler"):
        _kayit(kok)
    assert not (kok / "models" / f"ileriye_kayit_{SEHIR}.json").exists()


def test_poi_cek_kodu_eksikse_kayit_hata(kok):
    (kok / "tools" / "poi_cek.py").unlink()
    with pytest.raises(ik.ArsivHatasi, match="poi_cek"):
        _kayit(kok)


def test_dogrula_poi_arsivi_silinirse_cikis_1(kok, monkeypatch):
    monkeypatch.setattr(ik, "_git_head", lambda kok: "x")
    monkeypatch.setattr(ik, "_git_kaynak_durumu", lambda kok, yollar: None)
    monkeypatch.setattr(ik, "_git_kod_durumu", lambda kok, yol: (True, "b" * 64))
    assert ik.main(["--sehir", SEHIR, "--donem", "2026-12", "--kok", str(kok)]) == 0
    (kok / "data" / "arsiv" / "2026-12" / POI_P).unlink()
    assert ik.main(["--dogrula", "--sehir", SEHIR, "--kok", str(kok)]) == 1


def test_dogrula_poi_arsivi_bozulursa_yakalar(kok):
    _kayit(kok)
    a = kok / "data" / "arsiv" / "2026-12" / POI_M
    b = bytearray(a.read_bytes())
    b[len(b) // 2] ^= 0x01
    a.write_bytes(bytes(b))
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is False and any("marketler" in s for s in r["sorunlar"])


def test_dogrula_poi_arsivi_var_kaynak_yok_yine_tamam(kok):
    """Ham dizin silinse de arşiv kopyası hakemdir: doğrulama geçer, kaynak için uyarı verir."""
    _kayit(kok)
    (kok / POI_P).unlink()
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is True and any("places" in u for u in r["kaynak_uyarilari"])


def test_kayit_pozitif_yeniden_uretim_atfi(kok):
    k = _kayit(kok)
    p = k["pozitif_yeniden_uretim"]
    assert p["kod"] == "tools/poi_cek.py" and p["kod_commit"] == "abc123"
    assert p["semboller"] == ["FORMAT_ESLEME", "market_sureci"]
    assert p["kod_sha256"] == ik.sha256_dosya(kok / "tools" / "poi_cek.py")
    assert p["overture_poi_dosyalari"] == [POI_P, POI_M]
    assert len(k["acik_konular"]) == 3 and "tanım 1 mi tanım 2 mi" in k["acik_konular"][0]


def test_dogrula_poi_cek_degisirse_uyari(kok):
    _kayit(kok)
    (kok / "tools" / "poi_cek.py").write_text("degisti\n", encoding="utf-8")
    r = ik.dogrula(SEHIR, kok=kok)
    assert r["tamam"] is True and any("poi_cek" in u for u in r["kaynak_uyarilari"])


def test_git_kod_durumu_crlf_ve_degisiklik(tmp_path):
    g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.autocrlf=true", *a],
                                  cwd=tmp_path, check=True, capture_output=True)
    g("init", "-q")
    g("config", "core.autocrlf", "true")   # denetlenen işlev git'i -c olmadan çağırır: ayar testin kendi geçici deposunda durmalı
    (tmp_path / "k.py").write_bytes(b"a = 1\r\n")        # çalışma kopyası CRLF; blob LF'ye normalize edilir
    g("add", "k.py")
    g("commit", "-q", "-m", "x")
    ayni, blob = ik._git_kod_durumu(tmp_path, "k.py")
    assert ayni is True and blob == hashlib.sha256(b"a = 1\n").hexdigest()
    (tmp_path / "k.py").write_bytes(b"a = 2\r\n")
    assert ik._git_kod_durumu(tmp_path, "k.py")[0] is False
    assert ik._git_kod_durumu(tmp_path, "yok.py") == (None, None)
