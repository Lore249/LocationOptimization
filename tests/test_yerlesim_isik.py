"""tools/yerlesim_isik.py ve rapor Bölüm 13 testleri (gece ışığı katsayısı ek incelemesi; keşifsel, sonuçtan sonra). Uydurma veri kullanılır."""
import json
import pathlib
import re
import sys

import numpy as np
import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
sys.path.insert(0, str(KOK / "tests"))
import dogrulama as dg
import yerlesim as ym
import yerlesim_calistir as yc
import yerlesim_isik as yi
import yerlesim_rapor as yr
from test_yerlesim import _ek_cikar, _rapor_yasaklari, hafif, uydurma_girdi, uydurma_sonuc  # noqa: F401  (fixture)


def uydurma_deger(n=3000, seed=11, simpson=True):
    """isik, nufus ile çok ilişkili; etiket nufus'a (+) ve isik'e (kontrolde -) bağlı: tek değişkenli işaret +, kontrollü işaret -."""
    rng = np.random.default_rng(seed)
    u = rng.normal(size=n)
    nufus = 1000 * np.exp(u)
    isik = 1000 * np.exp(0.9 * u + 0.436 * rng.normal(size=n))
    poi = 1000 * np.exp(0.85 * u + 0.5 * rng.normal(size=n))
    zn, zi = (np.log(nufus) - np.log(nufus).mean()) / np.log(nufus).std(), (np.log(isik) - np.log(isik).mean()) / np.log(isik).std()
    z = -1.0 + 1.5 * zn - (1.0 if simpson else 0.0) * zi
    y = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    bloklar = np.array([f"b{i}" for i in rng.integers(0, 30, size=n)], dtype=object)
    kat = dg.katlama_ata(bloklar, 5, 7)
    return {"isik": isik, "nufus": nufus, "poi": poi}, y, bloklar, kat


@pytest.fixture(scope="module")
def uydurma_isik():
    d, y, bl, kat = uydurma_deger()
    return yi.isik_incelemesi(d, y, bl, kat, boot_n=60, seed=5)


def test_katsayi_uydur_5_4b_boru_hatti_ile_ayni():
    d, y, _, _ = uydurma_deger(n=800)
    X = yi._matris(d, ("isik", "nufus"), ())
    ref = ym.model_kur(ym.TUR_LOJ, {"C": 1.0}, [1, 1], "lightgbm").fit(np.column_stack([d["isik"], d["nufus"]]), y)
    assert np.allclose(yi.katsayi_uydur(X, y), ref.named_steps["lr"].coef_[0], atol=1e-6)


def test_logsuz_matris_yalniz_isik_icin():
    d, y, _, _ = uydurma_deger(n=500)
    X = yi._matris(d, ("isik", "nufus"), ("isik",))
    assert np.allclose(X[:, 0], d["isik"]) and np.allclose(X[:, 1], np.log1p(d["nufus"]))
    with pytest.raises(ym.YerlesimHatasi):
        yi._matris({"isik": -np.ones(3), "nufus": np.ones(3)}, ("isik",), ())


def test_modeller_sabit_liste():
    assert [k for k, *_ in yi.MODELLER] == ["1_tek", "2_nufus", "3_poi", "4_tam", "5a_tek_logsuz", "5b_nufus_logsuz"]
    assert yi.GRUP_SAYISI == 10 and yi.C_DEGERI == 1.0


def test_isaret_desen_tek_degiskenli_ile_kontrollu_farkli(uydurma_isik):
    d = {k: yi.isaret_deseni(m) for k, m in uydurma_isik["modeller"].items()}
    assert d["1_tek"]["pozitif_kat"] == 5 and d["1_tek"]["tum"] > 0
    assert d["4_tam"]["negatif_kat"] == 5 and d["4_tam"]["tum"] < 0
    assert d["1_tek"]["kat_sayisi"] == 5
    # özellik sırası: her modelde isik ilk sütun
    assert all(m["ozellikler"][0] == "isik" for m in uydurma_isik["modeller"].values())
    assert uydurma_isik["modeller"]["5a_tek_logsuz"]["log_uygulanmayan"] == ["isik"]


def test_bootstrap_belirleyici_ve_aralik_nokta_tahmini_kapsar(uydurma_isik):
    d, y, bl, kat = uydurma_deger()
    r2 = yi.isik_incelemesi(d, y, bl, kat, boot_n=60, seed=5)
    assert r2["modeller"]["1_tek"]["bootstrap"] == uydurma_isik["modeller"]["1_tek"]["bootstrap"]
    m = uydurma_isik["modeller"]["1_tek"]
    b = m["bootstrap"][0]
    assert b["n"] == 60 and b["p2_5"] <= m["tum_katsayi"][0] <= b["p97_5"]
    assert uydurma_isik["ayar"]["boot_gecerli"] == 60 and uydurma_isik["ayar"]["n_hucre"] == 3000


def test_dis_katlama_egitim_verisinden_katsayi():
    d, y, bl, kat = uydurma_deger(n=1500)
    r = yi.isik_incelemesi(d, y, bl, kat, boot_n=3, seed=1)
    X = yi._matris(d, ("isik",), ())
    for f in range(5):
        assert np.isclose(r["modeller"]["1_tek"]["kat_katsayi"][f][0], yi.katsayi_uydur(X[kat != f], y[kat != f])[0])


def test_grup_ayir_esit_buyukluk_ve_sira():
    rng = np.random.default_rng(3)
    nufus = np.round(rng.lognormal(3, 1, 1003))
    g = yi.grup_ayir(nufus)
    boy = np.bincount(g)
    assert len(boy) == 10 and boy.max() - boy.min() <= 1 and boy.sum() == 1003
    for a in range(9):
        assert nufus[g == a].max() <= nufus[g == a + 1].min()
    assert (yi.grup_ayir(nufus) == g).all()          # belirleyici


def test_grup_tablosu_ters_yon_ve_sayilar():
    rng = np.random.default_rng(4)
    n = 2000
    nufus = rng.permutation(n).astype(float)
    isik = rng.random(n)
    y = (rng.random(n) < 0.3).astype(int)
    # ilk grupta isik pozitiflerde DÜŞÜK: AUC < 0,5
    g = yi.grup_ayir(nufus)
    isik = np.where((g == 0) & (y == 1), isik * 0.1, isik)
    tb = yi.grup_tablosu(y, isik, nufus)
    assert tb[0]["ters_yon"] is True and tb[0]["auc_isik"] < 0.5
    assert sum(r["n_hucre"] for r in tb) == n and sum(r["n_pozitif"] for r in tb) == int(y.sum())
    assert all(abs(r["pozitif_orani"] - r["n_pozitif"] / r["n_hucre"]) < 1e-12 for r in tb)
    oz = yi.grup_ozeti(tb)
    assert oz["ters_yon_grup"] >= 1 and oz["auc_hesaplanan"] == 10 and oz["en_kucuk"] <= oz["ortanca"] <= oz["en_buyuk"]


def test_grup_tablosu_tek_sinifli_grup_auc_yok():
    n = 100
    tb = yi.grup_tablosu(np.zeros(n, int), np.arange(n, dtype=float), np.arange(n, dtype=float))
    assert all(r["auc_isik"] is None and r["ters_yon"] is None for r in tb)
    assert yi.grup_ozeti(tb)["auc_hesaplanan"] == 0


def test_spearman_uclu_scipy_ile_ayni():
    from scipy.stats import spearmanr
    d, _, _, _ = uydurma_deger(n=700)
    sp = yi.spearman_uclu(d["isik"], d["nufus"], d["poi"])
    assert np.isclose(sp["isik_nufus"], spearmanr(d["isik"], d["nufus"])[0])
    assert np.isclose(sp["nufus_poi"], spearmanr(d["nufus"], d["poi"])[0])
    assert np.isclose(sp["isik_poi"], spearmanr(d["isik"], d["poi"])[0])


def test_ozellik_eksikse_hata():
    d, y, bl, kat = uydurma_deger(n=300)
    d.pop("poi")
    with pytest.raises(ym.YerlesimHatasi):
        yi.isik_incelemesi(d, y, bl, kat, boot_n=2)


def test_isik_modulu_is_turu_adi_icermez():
    for f in ("yerlesim_isik.py", "yerlesim_calistir.py", "yerlesim.py"):
        kod = (KOK / "tools" / f).read_text(encoding="utf-8")
        govde = re.sub(r"#.*", "", re.sub(r'"""[\s\S]*?"""', "", kod))
        for ad in ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"):
            assert not re.search(rf"[\"']{ad}[\"']", govde), (f, ad)


def test_cli_isik_asamasi_cagrilir(monkeypatch):
    yakalanan = {}
    monkeypatch.setattr(yc, "isik", lambda sehir, tur, kok, surum, yapilandirma: yakalanan.update(sehir=sehir, tur=tur))
    monkeypatch.setattr(yc, "rapor", lambda *a, **k: yakalanan.update(rapor=True))
    monkeypatch.setattr(yc, "hesapla", lambda *a, **k: yakalanan.update(hesapla=True))
    yc.cli(["--sehir", "istanbul", "--is-turu", "market", "--asama", "isik"])
    assert yakalanan == {"sehir": "istanbul", "tur": "market"}       # yalnızca isik aşaması; hesapla ve rapor çalışmaz


# ---------------- rapor ----------------
def _isik_ile(uydurma_sonuc, isk):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    s["isik_inceleme"] = json.loads(json.dumps(yc.json_hazirla(isk)))
    return s


def test_rapor_bolum_13_ve_ozet(uydurma_sonuc, uydurma_isik):
    s = _isik_ile(uydurma_sonuc, uydurma_isik)
    r = yr.rapor_uret(s)
    assert "## 13. Ek inceleme" in r and "keşifsel" in r.lower() and "sonuçtan sonra" in r
    b13 = r[r.index("## 13."):]
    for ifade in ("**Neden: bilinmiyor.**", "**Hipotez (sınanmadı):**", "### 13.1", "### 13.2", "### 13.3", "### 13.4",
                  "Ana model, skorlar, eşik kararları, endeks, ağırlıklar ve profil işaretleri değişmedi",
                  "Not (baska_is_turu): uydurma kalite notu."):
        assert ifade in b13, ifade
    assert b13.count("| 1.") >= 1 and "5a." in b13 and "5b." in b13
    # her Hipotez satırı bu etiketle başlar
    for satir in b13.splitlines():
        if "Hipotez" in satir and satir.startswith("**"):
            assert satir.startswith("**Hipotez (sınanmadı):**")
    # özette en çok iki cümle (Ek inceleme paragrafı) ve Bölüm 13 atfı
    b1 = r[r.index("## 1. Özet"):r.index("## 2. Kapsam")]
    par = [p for p in b1.split("\n\n") if p.startswith("Ek inceleme (keşifsel, sonuçtan sonra; Bölüm 13)")]
    assert len(par) == 1 and len(re.findall(r"\.(?:\s|$)", par[0].replace("5.6", ""))) <= 2
    _rapor_yasaklari(r)
    for k in ("çünkü", "yol açar", "dolayı", "nedeniyle"):
        assert k not in b13.lower(), k


def test_rapor_isik_yoksa_bolum_13_yok(uydurma_sonuc):
    s = json.loads(json.dumps(uydurma_sonuc[0]))
    r = yr.rapor_uret(s)
    assert "## 13." not in r and "Ek inceleme" not in r and "Karar 39" not in r      # başka iş türünde ne market notu ne ek inceleme
    assert "isik_inceleme" not in r


def test_rapor_baska_is_turu_market_metni_uretmez_isik_ile(uydurma_sonuc, uydurma_isik):
    r = yr.rapor_uret(_isik_ile(uydurma_sonuc, uydurma_isik))
    assert "market" not in r.replace("`features/poi_market_haric_*.parquet`", "").lower()
    assert "Karar 39" not in r


def test_rapor_market_karar_39_notu(uydurma_sonuc, uydurma_isik):
    s = _isik_ile(uydurma_sonuc, uydurma_isik)
    s["meta"]["is_turu"] = "market"
    r = yr.rapor_uret(s)
    assert "**Karar 39 (kullanıcı, 2026-12-15):** Yerleşim modeli yalnızca bu raporda kalır; uygulamadaki market sıralaması endeksten gelir." in r
    assert r.index("**Karar 39") < r.index("## 2. Kapsam")


def test_rapor_desen_degisirse_hipotez_yazilmaz(uydurma_sonuc):
    d, y, bl, kat = uydurma_deger(simpson=False)
    isk = yi.isik_incelemesi(d, y, bl, kat, boot_n=20, seed=2)
    r = yr.rapor_uret(_isik_ile(uydurma_sonuc, isk))
    b13 = r[r.index("## 13."):]
    assert "**Neden: bilinmiyor.**" in b13
    if yi.isaret_deseni(isk["modeller"]["4_tam"])["negatif_kat"] != 5:
        assert "hipotez yazılmadı" in b13 and "**Hipotez (sınanmadı):**" not in b13


def test_iyelik_eki_sayi_okunusuna_gore():
    for n, ek in ((656, "sı"), (1808, "i"), (3875, "i"), (20, "si"), (30, "u"), (40, "ı"), (100, "ü"), (1000, "i"), (3, "ü"), (9, "u"), (7, "si"), (2, "si"),
                  (10, "u"), (60, "ı"), (90, "ı"), (6, "sı"), (46, "sı"), (1_000_000, "u")):
        assert yr.iyelik_eki(n) == ek, n
    assert yr.sayi_iyelik(656) == "656'sı" and yr.sayi_iyelik(1808) == "1.808'i"


def test_rapor_git_notu_sonuna_nokta(uydurma_sonuc):
    for gn, beklenen in (("a; b; commit sonrası", "a; b; commit sonrası."), ("a; b.", "a; b.")):
        s = json.loads(json.dumps(uydurma_sonuc[0]))
        s["dis_kontrol"] = {"git_notu": gn}
        r = yr.rapor_uret(s)
        assert f"**Eşik dosyası ve görev sırası:** {beklenen}\n" in r and ".." not in beklenen


def test_diskteki_rapor_ve_json_isik_alani():
    j = KOK / "models" / "yerlesim_istanbul_market.json"
    r = KOK / "reports" / "model-faz5-yerlesim.md"
    if not (j.exists() and r.exists()):
        pytest.skip("5.4b çıktıları yok")
    s = json.loads(j.read_text(encoding="utf-8"))
    assert "isik_inceleme" in s, "models/yerlesim_istanbul_market.json içinde isik_inceleme yok: ek inceleme silinmiş ya da çalıştırılmamış (`--asama isik`)"
    disk = _ek_cikar(r.read_text(encoding="utf-8"))   # karar 50 ek bloğu çıkarılır; alttaki metin koddan üretilenle aynı olmalı
    assert yr.rapor_uret(s) == disk
    assert "## 13. Ek inceleme" in disk and "Karşılaştırma: 5.6 ana model" in disk and "656'sı" in disk and "656'i" not in disk
    assert "10'inde" not in disk and "--asama isik" in disk and "commit 015354c" in disk and "4c97882" in disk
    assert "sonradan eklendi" in disk and "Çözücü toleransı" in disk and "Aralığı 0,5'i içeren grup sayısı" in disk
    gnot = [sat for sat in disk.splitlines() if sat.startswith("**Eşik dosyası ve görev sırası:**")][0]
    assert "4c97882" in gnot and "015354c" in gnot and "commit edilmemişti" not in gnot
    assert disk.count("Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.") >= 7
    gn = [sat for sat in disk.splitlines() if sat.startswith("**Eşik dosyası ve görev sırası:**")]
    assert len(gn) == 1 and gn[0].endswith(".")
    assert s["isik_inceleme"]["ayar"]["n_hucre"] == s["meta"]["aday"]


# ---------------- düzeltme 1 ----------------
def test_grup_auc_bootstrap_araligi(uydurma_isik):
    gt = uydurma_isik["grup"]["tablo"]
    for r in gt:
        a = r["auc_aralik"]
        assert a["n"] > 0 and 0 <= a["p2_5"] <= a["p97_5"] <= 1
        assert r["aralik_0_5_icinde"] == bool(a["p2_5"] <= 0.5 <= a["p97_5"])
    oz = uydurma_isik["grup"]["ozet"]
    assert oz["aralik_hesaplanan_grup"] == 10 and oz["aralik_0_5_iceren_grup"] == sum(1 for r in gt if r["aralik_0_5_icinde"])
    assert oz["en_buyuk_grup"] == max(gt, key=lambda r: r["auc_isik"])["grup"]
    assert "sonradan eklendi" in uydurma_isik["grup"]["aralik_notu"]


def test_grup_aralik_modellerin_bootstrap_sayilarini_degistirmez():
    """Grup AUC hesabı rastgele sayı akışına dokunmaz: modeller için bootstrap sonuçları, aynı seed'le grupsuz referans çekimle aynıdır."""
    d, y, bl, kat = uydurma_deger(n=1200)
    r = yi.isik_incelemesi(d, y, bl, kat, boot_n=15, seed=9)
    benz, ters = np.unique(bl.astype(str), return_inverse=True)
    idx = [np.flatnonzero(ters == i) for i in range(len(benz))]
    rng = np.random.default_rng(9)
    X = yi._matris(d, ("isik",), ())
    ref = []
    for _ in range(15):
        ii = np.concatenate([idx[j] for j in rng.integers(0, len(benz), size=len(benz))])
        ref.append(yi.katsayi_uydur(X[ii], y[ii])[0])
    b = r["modeller"]["1_tek"]["bootstrap"][0]
    assert np.isclose(b["ortalama"], np.mean(ref)) and np.isclose(b["p2_5"], np.percentile(ref, 2.5))


def test_siki_tolerans_katsayilari_ve_parmak_izi(uydurma_isik):
    for m in uydurma_isik["modeller"].values():
        assert len(m["tum_katsayi_siki_tol"]) == len(m["tum_katsayi"])
        assert np.allclose(m["tum_katsayi"], m["tum_katsayi_siki_tol"], atol=0.05)
    d, y, bl, kat = uydurma_deger()
    pi = yi.parmak_izi(d, y, bl, kat)
    assert pi == uydurma_isik["ayar"]["parmak_izi"] and len(pi) == 64
    d2 = {k: v.copy() for k, v in d.items()}
    d2["isik"][0] += 1
    assert yi.parmak_izi(d2, y, bl, kat) != pi
    y2 = y.copy()
    y2[0] = 1 - y2[0]
    assert yi.parmak_izi(d, y2, bl, kat) != pi
    kat2 = kat.copy()
    kat2[0] = (kat2[0] + 1) % 5
    assert yi.parmak_izi(d, y, bl, kat2) != pi


def test_yerlik_eki_sayi_okunusuna_gore():
    for n, beklenen in ((10, "10'unda"), (8, "8'inde"), (3, "3'ünde"), (6, "6'sında"), (2, "2'sinde"), (5, "5'inde"), (9, "9'unda"), (1000, "1.000'inde")):
        assert yr.sayi_yerlik(n) == beklenen, n


def test_rapor_duzeltme_1_metinleri(uydurma_sonuc, uydurma_isik):
    s = _isik_ile(uydurma_sonuc, uydurma_isik)
    r = yr.rapor_uret(s)
    b13 = r[r.index("## 13."):]
    for ifade in ("commit 015354c", "4c97882", "--asama isik", "SİLMEZ", "commit kimliği dosyanın içinde yer alamaz", "**değerlendirici isteğiyle sonradan eklendi**",
                  "**Çözücü toleransı:**", "Aralığı 0,5'i içeren grup sayısı", "AUC bootstrap aralığı (sonradan eklendi)", "bu gruplarda AUC'nin 0,5'ten ayrıldığı söylenemez",
                  "pozitifli gruptan (grup"):
        assert ifade in b13, ifade
    assert "aralık hesaplanmadı" not in b13 and "'inde 0,5" not in b13
    gd = uydurma_isik["grup"]["ozet"]
    assert f"{gd['aralik_0_5_iceren_grup']}/{gd['aralik_hesaplanan_grup']}" in b13
    assert "Komut (yalnızca ek inceleme" in b13
    _rapor_yasaklari(r)


# ---------------- hesapla(): ek inceleme alanını korur (uydurma veri, geçici klasör; gerçek model eğitilmez) ----------------
ADLAR = {"isik": "sayi_b", "nufus": "sayi_a", "poi": "sayi_c"}
AYAR = {"boot_n": 5, "rastgele_n": 5, "perm": False, "motor": "hist_gradient_boosting"}


def _kok(tmp_path):
    for d in ("features", "models", "reports"):
        (tmp_path / d).mkdir()
    return tmp_path


def _json(kok):
    return json.loads((kok / "models" / "yerlesim_uydurma_ornek_hizmet.json").read_text(encoding="utf-8"))


def test_hesapla_isik_incelemesini_korur_ve_gecersizse_yeniden_hesaplar(tmp_path, monkeypatch, hafif, capsys):
    kok = _kok(tmp_path)
    g = uydurma_girdi("ornek_hizmet", n_yan=30)
    monkeypatch.setattr(yc, "girdi_yukle", lambda sehir, tur, k, surum, yap: g)
    cagri = dict(kok=kok, ayar=AYAR, onbellek_kullan=False, isik_adlari=ADLAR, isik_boot_n=5)

    yc.hesapla("uydurma", "ornek_hizmet", **cagri)                       # 1) ek inceleme henüz yok: alan eklenmez
    assert "isik_inceleme" not in _json(kok)

    yc.isik("uydurma", "ornek_hizmet", kok=kok, boot_n=5, adlar=ADLAR)  # 2) ek inceleme aşaması
    j2 = _json(kok)
    assert "isik_inceleme" in j2 and j2["isik_inceleme"]["ayar"]["parmak_izi"]
    assert "ana" in j2 and j2["ana"]["cv"]["katlamalar"]                 # model alanları duruyor (aşama yalnızca alan ekledi)
    capsys.readouterr()

    yc.hesapla("uydurma", "ornek_hizmet", **cagri)                       # 3) `--asama` verilmeden çalışan komut: alan korunur
    j3 = _json(kok)
    assert j3["isik_inceleme"] == j2["isik_inceleme"]
    assert "korundu" in capsys.readouterr().out

    g2 = dict(g)                                                         # 4) girdi (etiket) değişti: eski inceleme geçerliymiş gibi taşınmaz
    y2 = np.array(g["y"]).copy()
    y2[:60] = 1 - y2[:60]
    g2["y"] = y2
    monkeypatch.setattr(yc, "girdi_yukle", lambda sehir, tur, k, surum, yap: g2)
    yc.hesapla("uydurma", "ornek_hizmet", **cagri)
    j4 = _json(kok)
    cikti = capsys.readouterr().out
    assert "UYARI" in cikti and "yeniden hesaplan" in cikti
    assert j4["isik_inceleme"]["ayar"]["parmak_izi"] != j2["isik_inceleme"]["ayar"]["parmak_izi"]
    assert j4["isik_inceleme"]["ayar"]["n_pozitif"] == int(y2.sum()) != j2["isik_inceleme"]["ayar"]["n_pozitif"]

    js = _json(kok)                                                      # 5) parmak izi olmayan (eski biçim) alan geçerli sayılmaz
    js["isik_inceleme"]["ayar"].pop("parmak_izi")
    (kok / "models" / "yerlesim_uydurma_ornek_hizmet.json").write_text(json.dumps(js, ensure_ascii=False), encoding="utf-8")
    yc.hesapla("uydurma", "ornek_hizmet", **cagri)
    assert _json(kok)["isik_inceleme"]["ayar"]["parmak_izi"] == j4["isik_inceleme"]["ayar"]["parmak_izi"]
    assert "UYARI" in capsys.readouterr().out


def test_isik_asamasi_parquet_uyumsuzsa_hata(tmp_path, monkeypatch, hafif):
    kok = _kok(tmp_path)
    g = uydurma_girdi("ornek_hizmet", n_yan=30)
    monkeypatch.setattr(yc, "girdi_yukle", lambda sehir, tur, k, surum, yap: g)
    yc.hesapla("uydurma", "ornek_hizmet", kok=kok, ayar=AYAR, onbellek_kullan=False)
    g2 = dict(g)
    y2 = np.array(g["y"]).copy()
    y2[0] = 1 - y2[0]
    g2["y"] = y2
    monkeypatch.setattr(yc, "girdi_yukle", lambda sehir, tur, k, surum, yap: g2)
    with pytest.raises(ym.YerlesimHatasi):
        yc.isik("uydurma", "ornek_hizmet", kok=kok, boot_n=3, adlar=ADLAR)
