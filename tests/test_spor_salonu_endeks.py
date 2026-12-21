import json
import pathlib
import re
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import endeks as en
import spor_salonu_endeks as se
import yerlesim_pozitif as yp

KOK = pathlib.Path(__file__).resolve().parents[1]
PROFIL = KOK / "models/profiller_v2/spor_salonu.json"
M = 1 / 111195.0
YASAK = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")


def test_seed_ve_esik_kural_dosyasiyla_ayni():
    k = (KOK / "tasks/faz6-spor-salonu-kalite-kurali.md").read_text(encoding="utf-8")
    assert f"SEED_ORNEK = {se.SEED_ORNEK}" in k and f"SEED_UYGUN = {se.SEED_UYGUN}" in k
    assert (se.SEED_ORNEK, se.SEED_UYGUN, se.ORNEK_N, se.UYGUN_N) == (20261221, 20261222, 50, 10)
    assert yp.ESIK_UYGUN == 40


def test_kumeler_profilden():
    p = en.profil_oku(PROFIL)
    k = se.kume_sutunlari(p)
    assert set(k) == {"ofis_yogunlugu", "ulasim", "rakip"}
    assert k["rakip"] == ("gym",)
    assert k["ofis_yogunlugu"] == ("corporate_or_business_office", "coworking_space")
    assert k["ulasim"] == ("bus_station", "metro_station", "train_station")
    assert se.sutun_adi("rakip") == "kat10_spor_salonu_rakip"


def test_sayim_uret_rakip_kapali_sayilmaz_ve_kume_ayrimi():
    lat, lng = np.array([0.0, 5000 * M]), np.zeros(2)
    kat = np.array(["gym", "gym", "pilates_studio", "coworking_space", "bus_station", "gym"], dtype=object)
    durum = np.array([None, "permanently_closed", None, None, None, None], dtype=object)
    plat = np.array([10 * M, 20 * M, 30 * M, 40 * M, 50 * M, 5000 * M])
    plng = np.zeros(6)
    kumeler = {"ofis_yogunlugu": ("coworking_space", "corporate_or_business_office"), "ulasim": ("bus_station",), "rakip": ("gym",)}
    s = se.sayim_uret(lat, lng, plat, plng, kat, durum, kumeler, 100.0)
    assert list(s["rakip"]) == [1, 1]          # kapalı kayıt sayılmaz; pilates sayılmaz
    assert list(s["ofis_yogunlugu"]) == [1, 0] and list(s["ulasim"]) == [1, 0]


def test_evren_maskesi():
    m = se.evren(["gym", "gym", "pilates_studio", None], [None, "permanently_closed", None, None])
    assert list(m) == [True, False, False, False]


def test_rakip_negatif_yonlu():
    """Aynı diğer bileşenlerde rakip sayısı arttıkça endeks düşer (işaret '-')."""
    ham = np.array([[1, 1, 1, 1, 0], [1, 1, 1, 1, 5], [1, 1, 1, 1, 9], [2, 2, 2, 2, 9]], dtype=float)
    B = en.bilesen_matrisi(ham, ["+", "+", "+", "+", "-"])
    skor, _, sira = en.endeks_hesapla(B, np.array([0.35, 0.15, 0.10, 0.15, 0.25]))
    assert skor[0] > skor[1] > skor[2] and sira[0] < sira[1] < sira[2]


def test_ozet_temizle_hucre_kimligi_yok():
    oz = {"ilk20": [{"sira": 1, "h3": "89abc", "lat": 1.0, "lng": 2.0, "ilce": "X"}]}
    t = se.ozet_temizle(oz)
    assert t["ilk20"] == [{"sira": 1, "ilce": "X"}]


def test_hesapla_var_olan_ciktinin_ustune_yazmaz(tmp_path):
    (tmp_path / "features").mkdir()
    (tmp_path / "features" / "endeks_istanbul_spor_salonu.parquet").write_bytes(b"x")
    with pytest.raises(se.SporSalonuHatasi):
        se.hesapla("istanbul", kok=tmp_path)


def _kontrol_kok(tmp_path, etiket_no=50):
    g = tmp_path / "gecici" / "spor_salonu"
    g.mkdir(parents=True)
    (tmp_path / "reports").mkdir()
    ids = [f"id-{i:03d}" for i in range(1, 51)]
    pd.DataFrame({"no": range(1, 51), "id": ids, "ad": [f"Uydurma Salon {i}" for i in range(1, 51)], "kategori": "gym",
                  "confidence": 0.8, "alternates": np.nan}).to_csv(g / "ornek_istanbul.csv", index=False)
    et = {str(i): [("uygun" if i <= 30 else "şüpheli" if i <= 40 else "uygun değil"), "Uydurma gerekçe."] for i in range(1, etiket_no + 1)}
    (g / "on_etiket_istanbul.json").write_text(json.dumps(et, ensure_ascii=False), encoding="utf-8")
    return tmp_path


def test_kontrol_tablosu_bicim_ve_karar_yok(tmp_path):
    k = _kontrol_kok(tmp_path)
    r = se.kontrol_tablosu("istanbul", kok=k)
    assert r["sayim"] == {"uygun": 30, "şüpheli": 10, "uygun değil": 10} and len(r["alt_ornek"]) == 10
    assert set(r["alt_ornek"]) <= set(range(1, 31))   # alt örnek yalnızca uygun satırlardan
    assert r["alt_ornek"] == yp.uygun_ornek(list(range(1, 51)), ["uygun"] * 30 + ["şüpheli"] * 10 + ["uygun değil"] * 10, 10, se.SEED_UYGUN)
    t = (k / "reports/spor-salonu-kontrol-istanbul.md").read_text(encoding="utf-8")
    assert "kullanıcı kontrolü bekliyor" in t and "kullanıcı etiketi" in t and "ajan ön etiketi" in t
    satirlar = [l for l in t.splitlines() if re.match(r"\| \d+ \|", l)]
    assert len(satirlar) == 50 and all(l.rstrip().endswith("|  |") for l in satirlar)   # son sütun (kullanıcı etiketi) boş
    assert "geçti" not in t.lower() and "başarısız" not in t.lower()


def test_kontrol_tablosu_eksik_etiket_hata(tmp_path):
    k = _kontrol_kok(tmp_path, etiket_no=49)
    with pytest.raises(se.SporSalonuHatasi):
        se.kontrol_tablosu("istanbul", kok=k)


def test_kontrol_tablosu_yolu_gitignore_icinde():
    gi = (KOK / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert se.KONTROL.format(s="istanbul") in gi and "gecici/" in gi and "features/*.parquet" in gi


def test_ornek_sec_deterministik_ve_sirasiz():
    ids = [f"u-{i}" for i in range(500)]
    a = yp.ornek_sec(ids, 50, se.SEED_ORNEK)
    b = yp.ornek_sec(list(reversed(ids)), 50, se.SEED_ORNEK)
    assert a == b and len(set(a)) == 50


def test_ozetlerde_yasak_ifade_ve_hucre_kimligi_yok():
    for ad in ("models/endeks_ozet_spor_salonu_istanbul.json", "models/endeks_ek_olcum_spor_salonu_istanbul.json"):
        y = KOK / ad
        if not y.exists():
            pytest.skip("özet yok")
        t = y.read_text(encoding="utf-8")
        assert not any(x in t.lower() for x in YASAK)
        assert '"h3"' not in t and '"lat"' not in t
    ozet = json.loads((KOK / "models/endeks_ozet_spor_salonu_istanbul.json").read_text(encoding="utf-8"))
    assert ozet["meta"]["profil_durum"] == "onayli" and ozet["meta"]["seed"] == 20261208 and ozet["meta"]["deneme"] == 1000
    assert "doğrulanmamış" in ozet["meta"]["uyari"]


def test_arac_dosyasinda_yasak_ifade_yok():
    t = (KOK / "tools/spor_salonu_endeks.py").read_text(encoding="utf-8").lower()
    assert not any(x in t for x in YASAK)


# ---------------- gerçek veri (yoksa atlanır) ----------------
GERCEK = KOK / "features/endeks_istanbul_spor_salonu.parquet"


@pytest.mark.skipif(not GERCEK.exists(), reason="endeks dosyası yok")
def test_gercek_endeks_uc_hucrede_elle_yeniden_hesap():
    e = pd.read_parquet(GERCEK)
    p = en.profil_oku(PROFIL)
    ad = [b["ad"] for b in p["bilesenler"]]
    w = np.array([b["agirlik"] for b in p["bilesenler"]])
    n = len(e)
    assert n == 18071
    for i in (0, n // 2, n - 1):
        v = 0.0
        for a, wi in zip(ad, w):
            x = e[f"ham_{a}"].to_numpy(dtype=float)
            alt, esit = (x < x[i]).sum(), (x == x[i]).sum()
            yz = (alt + (esit - 1) / 2.0) / (n - 1)       # ortalama sıra yüzdeliği
            v += wi * ((1.0 - yz) if a == "rakip" else yz)
        assert abs(v - e["ham_skor"].iloc[i]) < 1e-9


@pytest.mark.skipif(not GERCEK.exists(), reason="endeks dosyası yok")
def test_gercek_rakip_sayimi_sayim_dosyasiyla_tutarli():
    e = pd.read_parquet(GERCEK)
    sy = json.loads((KOK / "models/spor_salonu_sayim_istanbul.json").read_text(encoding="utf-8"))
    r = e["ham_rakip"].to_numpy()
    assert int((r == 0).sum()) == sy["aday_10dk_sifir"] and int(r.max()) == sy["aday_10dk_maks"]
    assert abs(float(r.mean()) - sy["aday_10dk_ortalama"]) < 1e-9
    assert (e["p_ilk10"].between(0, 1)).all() and (e["sira_p5"] <= e["sira_p95"]).all()


PLACES = KOK / "data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"
ORNEK_SHA = "09fe901b319a198ff59bf14cab4cd0218035f594ac63c1da178127e4434d59b0"  # sıralı kayıt kimliklerinin SHA-256'sı (kimlikler git dışı CSV'de)


@pytest.mark.skipif(not PLACES.exists(), reason="Overture dosyası yok")
def test_gercek_ornek_seed_den_yeniden_uretilir():
    import hashlib
    pl = pd.read_parquet(PLACES, columns=["id", "taxonomy", "operating_status"])
    kat = np.array([x.get("primary") if isinstance(x, dict) else None for x in pl["taxonomy"]], dtype=object)
    m = se.evren(kat, pl["operating_status"].to_numpy(dtype=object))
    assert int(m.sum()) == 4426
    sec = yp.ornek_sec(pl["id"][m], se.ORNEK_N, se.SEED_ORNEK)
    assert len(sec) == 50 and hashlib.sha256("\n".join(sec).encode()).hexdigest() == ORNEK_SHA
