"""Market biçim incelemesi (Kapı 5 öncesi): saf fonksiyonlar ve küçük sentetik şehir (ağ yok, gerçek veri yok)."""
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
import endeks_calistir
import market_bicim_inceleme as mb
from izokron import yurume_esigi_m


def _m():
    """Uydurma market tablosu (ad sütunu yok; zincir markaları serbest)."""
    sat = [
        # zincir, format, nokta_turu, tax_primary, lat, lon
        ("A101", "mahalle market", "magaza", "grocery_store", 41.000, 29.000),
        ("A101", "süpermarket", "magaza", "superstore", 41.000, 29.001),
        ("ŞOK", "mahalle market", "magaza", "convenience_store", 41.001, 29.000),
        ("BİM", "mahalle market", "magaza", "grocery_store", 41.002, 29.000),
        ("Migros", "mahalle market", "magaza", "grocery_store", 41.003, 29.000),
        ("Migros", "süpermarket", "magaza", "superstore", 41.004, 29.000),
        ("CarrefourSA", "mahalle market", "magaza", "convenience_store", 41.005, 29.000),
        ("Macrocenter", "mahalle market", "magaza", "grocery_store", 41.006, 29.000),
        ("Ekomini", "mahalle market", "magaza", "grocery_store", 41.007, 29.000),
        ("bilinmiyor", "indirim", "magaza", "discount_store", 41.008, 29.000),
        ("bilinmiyor", "indirim", "magaza", "discount_store", 41.009, 29.000),
        ("bilinmiyor", "mahalle market", "magaza", "grocery_store", 41.010, 29.000),
        ("bilinmiyor", "süpermarket", "magaza", "superstore", 41.011, 29.000),
        ("Metro", "süpermarket", "toptan", "superstore", 41.012, 29.000),
        ("bilinmiyor", "indirim", "toptan", "discount_store", 41.013, 29.000),
    ]
    return pd.DataFrame(sat, columns=["zincir", "format", "nokta_turu", "tax_primary", "lat", "lon"])


def test_zincir_grubu():
    assert mb.zincir_grubu("A101") == "A101"
    assert mb.zincir_grubu("CarrefourSA") == "CarrefourSA"
    assert mb.zincir_grubu("Ekomini") == "diğer zincir"
    assert mb.zincir_grubu("Macrocenter") == "diğer zincir"
    assert mb.zincir_grubu("bilinmiyor") == "bilinmiyor"


def test_capraz_tablo_toplamlar_ve_toptan_ayri():
    t = mb.capraz_tablolar(_m())
    z = t["zincir_format_magaza"]
    assert z["A101"] == {"indirim": 0, "süpermarket": 1, "mahalle market": 1}
    assert z["bilinmiyor"]["indirim"] == 2
    assert t["zincir_format_toptan"]["Metro"]["süpermarket"] == 1
    # mağaza tablosundaki toplam = mağaza sayısı; toptan hiçbir mağaza hücresine girmez
    assert sum(sum(v.values()) for v in z.values()) == 13
    assert sum(sum(v.values()) for v in t["zincir_format_toptan"].values()) == 2
    b = t["bicim_toplam"]
    assert b["indirim"]["magaza"] == 2 and b["indirim"]["zinciri_bilinen"] == 0 and b["indirim"]["zinciri_bilinmeyen"] == 2
    assert b["indirim"]["toptan"] == 1
    assert b["mahalle market"]["magaza"] == 8
    assert b["mahalle market"]["zinciri_bilinen"] == 7 and b["mahalle market"]["zinciri_bilinmeyen"] == 1
    for f in b.values():
        assert f["zinciri_bilinen"] + f["zinciri_bilinmeyen"] == f["magaza"]
    tp = t["tax_zincir_magaza"]
    assert tp["discount_store"]["bilinmiyor"] == 2 and tp["superstore"]["A101"] == 1
    assert sum(sum(v.values()) for v in tp.values()) == 13


def test_senaryo_kumeleri_s0_s1_s2():
    m = _m()
    s0 = mb.senaryo_kumeleri(m, "S0")
    assert {k: len(v) for k, v in s0.items()} == {"indirim": 2, "supermarket": 3, "mahalle_market": 8}
    s1 = mb.senaryo_kumeleri(m, "S1")
    # BİM, A101, ŞOK -> indirim (A101 superstore dahil); Migros, Macrocenter, CarrefourSA -> süpermarket; kalan kategoride
    assert len(s1["indirim"]) == 2 + 4        # kategori 2 + A101 x2 + ŞOK + BİM
    assert len(s1["supermarket"]) == 1 + 4    # Migros x2 + Macrocenter + CarrefourSA + kategori (bilinmiyor süpermarket)
    assert len(s1["mahalle_market"]) == 2     # Ekomini + bilinmiyor mahalle
    # toplam mağaza korunur (13), toptan hiçbirinde yok
    assert sum(len(v) for v in s1.values()) == 13
    s2 = mb.senaryo_kumeleri(m, "S2")
    assert all(len(v) == 13 for v in s2.values())
    for v in list(s0.values()) + list(s1.values()) + list(s2.values()):
        assert (v["nokta_turu"] == "magaza").all()
    with pytest.raises(ValueError):
        mb.senaryo_kumeleri(m, "S9")


def test_ilk_yuzde_adet_ve_ilk_k():
    assert mb.ilk_yuzde_adet(18071) == 1807
    assert mb.ilk_yuzde_adet(100) == 10
    # bağlarda hücre sırası (kararlı sıralama): eşit skorlu ilk iki hücre
    assert mb.ilk_k_indeks(np.array([1.0, 3.0, 3.0, 2.0]), 2).tolist() == [1, 2]
    assert mb.ilk_k_indeks(np.array([1.0, 3.0, 3.0, 2.0]), 1).tolist() == [1]


def test_sifir_orani():
    x = np.array([0, 0, 2, 0, 1])
    assert mb.sifir_orani(x) == (3, 5, 0.6)
    assert mb.sifir_orani(x, np.array([0, 2])) == (1, 2, 0.5)
    with pytest.raises(ValueError):
        mb.sifir_orani(x, np.array([], dtype=int))


def test_magaza_dagilimi_gruplar_ve_toptan():
    m = _m()
    r = yurume_esigi_m(10)   # ~615 m
    # 0,001 derece enlem ~ 111 m: 41.000-41.004 civarındaki hücrede ilk 5 mağaza 10 dk içinde
    d = mb.magaza_dagilimi([41.002], [29.000], m, r)[0]
    assert d["toplam"] == sum(d[g] for g in mb.GRUPLAR)
    assert d["toplam"] == d["A101"] + d["ŞOK"] + d["BİM"] + d["Migros"] + d["CarrefourSA"] + d["diğer zincir"] + d["bilinmiyor"]
    assert d["A101"] == 2 and d["ŞOK"] == 1 and d["BİM"] == 1 and d["Migros"] == 2 and d["CarrefourSA"] == 1
    assert d["toptan"] == 0
    # toptan mağaza sayısına girmez, ayrı sayılır
    u = mb.magaza_dagilimi([41.0125], [29.000], m, 300.0)[0]
    assert u["toptan"] == 2 and u["toplam"] == 2   # 41.011 (bilinmiyor süpermarket) ve 41.010 mahalle bilinmiyor; toptan hariç
    assert u["bilinmiyor"] == 2


def test_karar_izi_tara(tmp_path):
    (tmp_path / "tasks").mkdir()
    (tmp_path / "tasks" / "a.md").write_text("ilk\n- format YALNIZCA kategoriden\nson\n", encoding="utf-8")
    sonuc = mb.karar_izi_tara(tmp_path, [
        {"dosya": "tasks/a.md", "desen": "YALNIZCA kategoriden", "not": "x"},
        {"dosya": "tasks/a.md", "desen": "yok böyle bir şey", "not": "y"},
        {"dosya": "tasks/b.md", "desen": "fark etmez", "not": "z"}])
    assert sonuc[0]["bulundu"] is True and sonuc[0]["satir"] == 2 and sonuc[0]["dosya"] == "tasks/a.md"
    assert sonuc[1]["bulundu"] is False and sonuc[1]["satir"] is None
    assert sonuc[2]["bulundu"] is False


def test_s0_fark():
    a = {"x": np.array([1.0, 2.0, 3.0]), "s": np.array([1, 2, 3])}
    b = {"x": np.array([1.0, 2.0, 3.0]), "s": np.array([1, 2, 3])}
    f = mb.s0_fark(a, b)
    assert f["x"] == 0.0 and f["s"] == 0.0
    b["x"] = np.array([1.0, 2.5, 3.0])
    assert mb.s0_fark(a, b)["x"] == pytest.approx(0.5)
    with pytest.raises(ValueError):
        mb.s0_fark({"x": np.zeros(2)}, {"x": np.zeros(3)})


def test_bicem_yardimcilari():
    assert mb._o(0.947) == "%94,7"
    assert mb._o(1.0, 0) == "%100"
    assert mb._n(18071) == "18.071"
    assert mb._f(0.5, 2) == "0,50"


# ---------------------------------------------------------------- sentetik şehirle uçtan uca
def _sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def _kur(tmp_path):
    """Sentetik şehir: 8x8 hücre ızgarası (yaklaşık 330 m aralık), 60 mağaza; üç özellik tablosu ve gerçek endeks hattı."""
    kok = tmp_path / "kok"
    for d in ("data/islenmis", "data/ham/overture", "features", "models/profiller", "reports", "config"):
        (kok / d).mkdir(parents=True)
    rng = np.random.default_rng(3)
    lat, lng = np.meshgrid(41.0 + 0.003 * np.arange(8), 29.0 + 0.004 * np.arange(8), indexing="ij")
    n = lat.size
    h3 = [f"hh{i:03d}" for i in range(n)]
    nufus = rng.integers(0, 400, n).astype(float)
    nufus[:6] = 0.0
    h = pd.DataFrame({"h3": h3, "lat": lat.ravel(), "lng": lng.ravel(), "nufus": nufus})
    h["isik"] = rng.uniform(0, 50, n)
    h.to_parquet(kok / "data/islenmis/h3_deneme.parquet", index=False)
    k = 60
    fm = rng.choice(["indirim", "süpermarket", "mahalle market"], k, p=[0.15, 0.2, 0.65])
    zc = rng.choice(["A101", "ŞOK", "BİM", "Migros", "CarrefourSA", "Ekomini", "bilinmiyor"], k)
    m = pd.DataFrame({"format": fm, "zincir": zc, "nokta_turu": np.where(rng.random(k) < 0.05, "toptan", "magaza"),
                      "tax_primary": "grocery_store",
                      "lat": rng.uniform(41.0, 41.021, k), "lon": rng.uniform(29.0, 29.028, k)})
    m.to_parquet(kok / "data/ham/overture/marketler_deneme_bbox_2026-11-18.parquet", index=False)
    pd.DataFrame({"h3": h3}).assign(adm2_pcode="TUR999001", aday_f5=nufus > 0).to_parquet(
        kok / "features/kategori_10dk_deneme.parquet", index=False)
    pd.DataFrame({"adm2_pcode": ["TUR999001"], "adm2_name": ["Merkez"], "durum": ["tam"]}).to_csv(
        kok / "data/islenmis/ilce_kapsam_deneme.csv", index=False)
    (kok / "config/sehirler.json").write_text(json.dumps(
        {"deneme": {"ad": "Deneme", "adm1_pcode": "TUR999", "alan_turu": "dikdortgen", "bbox": [28.9, 40.9, 29.1, 41.1],
                    "bbox_kaynagi": "test"}}), encoding="utf-8")
    shutil.copy(KOK / "models/profiller/market.json", kok / "models/profiller/market.json")
    # özellik tablosu: aracın kendi (S0) üretimiyle yazılır; endeks hattı gerçek endeks_calistir ile
    ozel, _ = mb.ozellik_uret(h, mb.senaryo_kumeleri(m, "S0"))
    ozel.insert(0, "lng", h["lng"].to_numpy())
    ozel.insert(0, "lat", h["lat"].to_numpy())
    ozel.insert(0, "h3", h3)
    ozel["aday"] = nufus > 0
    ozel["nufus_10dk"] = rng.uniform(0, 3000, n)
    ozel["isik"] = h["isik"].to_numpy()
    ozel["poi_10dk"] = rng.integers(0, 80, n).astype(float)
    ozel.to_parquet(kok / "features/h3_ozellikler_deneme.parquet", index=False)
    endeks_calistir.main("deneme", "market", None, kok, str(kok / "config/sehirler.json"), histogram_yaz=False)
    return kok


def test_uctan_uca_s0_tutar_ve_yalnizca_iki_dosya_yazilir(tmp_path):
    kok = _kur(tmp_path)
    onceki = {p.relative_to(kok).as_posix(): _sha(p) for p in kok.rglob("*") if p.is_file()}
    s = mb.main("deneme", kok=kok, yapilandirma=str(kok / "config/sehirler.json"))
    sonraki = {p.relative_to(kok).as_posix(): _sha(p) for p in kok.rglob("*") if p.is_file()}
    yeni = set(sonraki) - set(onceki)
    assert yeni == {"models/market_bicim_inceleme_deneme.json", "reports/hesaplama-faz5-market-bicim.md"}
    # var olan hiçbir dosya değişmedi
    assert all(sonraki[a] == onceki[a] for a in onceki)
    assert s["s0_saglama"]["tuttu"] is True
    assert s["s0_saglama"]["en_buyuk_mutlak_fark"] <= 1e-9
    j = json.loads((kok / "models/market_bicim_inceleme_deneme.json").read_text(encoding="utf-8"))
    assert set(j["senaryolar"]) == {"S0", "S1", "S2"}
    # S2: üç biçimin endeksi aynı
    assert j["s2_uc_bicim_ayni_endeks"] is True
    # S0 kendisiyle karşılaştırılınca ortaklık 1
    for fk in ("indirim", "supermarket", "mahalle_market"):
        o = j["senaryolar"]["S0"][fk]
        assert o["ortaklik_ilk10"] == 1.0 and o["ortaklik_ilk20"] == 1.0 and o["spearman"] == pytest.approx(1.0)
        assert o["aday_hucre"] == j["girdi"]["aday_hucre"]
    d = j["dogrulama"]
    assert d["hucre_sayisi_girdi_ile_ayni"] is True and d["negatif_deger"] == 0 and d["nan"] == 0
    assert d["huff_satir_toplami_1_maks_sapma"] < 1e-9
    r = (kok / "reports/hesaplama-faz5-market-bicim.md").read_text(encoding="utf-8")
    for baslik in ("## Durum", "## Kısa yanıt", "## Girdi", "## Çıktı", "## Ne yapıldı", "## A1.", "## A2.", "## A3.", "## A4.",
                   "## B.", "## Doğrulama", "## Bilinmeyenler"):
        assert baslik in r
    assert "S0 sağlaması" in r


def test_s0_tutmazsa_durur_ve_dosya_yazmaz(tmp_path):
    kok = _kur(tmp_path)
    yol = kok / "features/endeks_deneme_market_indirim.parquet"
    e = pd.read_parquet(yol)
    e.loc[3, "ham_skor"] = e.loc[3, "ham_skor"] + 0.01      # bozulmuş endeks dosyası
    e.to_parquet(yol, index=False)
    with pytest.raises(mb.S0Hatasi):
        mb.main("deneme", kok=kok, yapilandirma=str(kok / "config/sehirler.json"))
    assert not (kok / "models/market_bicim_inceleme_deneme.json").exists()
    assert not (kok / "reports/hesaplama-faz5-market-bicim.md").exists()
