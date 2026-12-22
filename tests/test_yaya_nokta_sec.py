"""tools/yaya_nokta_sec.py: katmanlama, en az mesafe, tohumla tekrar üretim, endeks dosyası okunmaması (Faz 6.3b).
Yalnızca uydurma veri; gerçek Sakarya verisiyle çalıştırılmaz."""
import ast
import json
import pathlib
import sys

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import pytest
from shapely.geometry import Point, box

TOOLS = pathlib.Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
import yaya_nokta_sec as yn  # noqa: E402

MERKEZ = (40.78, 30.40)


def _kural(**ek):
    k = {"onek": "TS", "tohum": 12345, "nufus_esik": 50, "durak_kategorileri": ["bus_station", "train_station"],
         "komsu_halka_k": 1, "en_az_mesafe_m": 500, "dilim_adlari": ["sakin", "orta", "yogun"], "varsayilan_n": 6,
         "varsayilan_secenek": "tam", "merkez_ilceler": ["A"], "merkez_payi": 0.5, "merkez_taban": 2}
    k.update(ek)
    return k


def _veri(seed=1, ek_sutun=False):
    """Üç uydurma ilçe: A (batı), B (doğu, güney), C (doğu, kuzey; durak yok)."""
    rng = np.random.default_rng(seed)
    hucre = sorted(h3.grid_disk(h3.latlng_to_cell(*MERKEZ, 9), 28))
    ll = [h3.cell_to_latlng(c) for c in hucre]
    h = pd.DataFrame({"h3": hucre, "nufus": rng.uniform(0, 300, len(hucre)), "lat": [a for a, _ in ll],
                      "lng": [b for _, b in ll]})
    if ek_sutun:
        h["isik"] = rng.uniform(0, 10, len(h))
        h["endeks_uydurma"] = rng.uniform(0, 1, len(h))
    lat_bol = MERKEZ[0] + 0.05
    stop = h[(h["lat"] < lat_bol - 0.01)].sample(120, random_state=seed)
    satir = []
    for i, (_, r) in enumerate(stop.iterrows()):
        satir.append({"id": f"d{i:03d}", "taxonomy": {"primary": "bus_station" if i % 2 else "train_station", "hierarchy": [], "alternates": []},
                      "names": {"primary": f"Uydurma Durak {i}"}, "geometry": Point(r["lng"] + 0.0003, r["lat"] + 0.0002)})
    for i in range(40):  # durak olmayan kayıtlar
        r = h.iloc[i * 7]
        satir.append({"id": f"c{i:03d}", "taxonomy": {"primary": "cafe", "hierarchy": [], "alternates": []},
                      "names": {"primary": f"Uydurma Kafe {i}"}, "geometry": Point(r["lng"], r["lat"])})
    places = gpd.GeoDataFrame(satir, geometry="geometry", crs="EPSG:4326")
    w, s, e, n = h["lng"].min() - 0.01, h["lat"].min() - 0.01, h["lng"].max() + 0.01, h["lat"].max() + 0.01
    mid = MERKEZ[1]
    ilceler = gpd.GeoDataFrame({"adm2_pcode": ["A", "B", "C"], "adm2_name": ["Alfa", "Beta", "Ceta"],
                                "geometry": [box(w, s, mid, n), box(mid, s, e, lat_bol), box(mid, lat_bol, e, n)]}, crs="EPSG:4326")
    return h, places, ilceler


# ---------------------------------------------------------------- parçalar
def test_durak_tablosu_yalniz_kategori():
    _, p, _ = _veri()
    d = yn.durak_tablosu(p, ["bus_station", "train_station"])
    assert len(d) == 120 and set(d["kategori"]) == {"bus_station", "train_station"}
    assert yn.durak_tablosu(p, ["bus_station"])["kategori"].eq("bus_station").all()
    assert len(yn.durak_tablosu(p, ["olmayan_kategori"])) == 0


def test_aday_evren_esik_ve_komsu_halka():
    h = pd.DataFrame({"h3": [], "nufus": [], "lat": [], "lng": []})
    merkez = h3.latlng_to_cell(*MERKEZ, 9)
    komsu = [c for c in h3.grid_ring(merkez, 1)]
    uzak = [c for c in h3.grid_ring(merkez, 3)][:1]
    hucreler = [merkez, komsu[0], komsu[1], uzak[0]]
    ll = [h3.cell_to_latlng(c) for c in hucreler]
    h = pd.DataFrame({"h3": hucreler, "nufus": [100.0, 50.0, 51.0, 500.0], "lat": [a for a, _ in ll], "lng": [b for _, b in ll]})
    durak = pd.DataFrame({"durak_id": ["d1"], "h3": [merkez]})
    a = yn.aday_evren(h, durak, 50, 1)
    # merkez (durak hücresi, nufus 100) ve komsu[1] (halka, 51) girer; komsu[0] nufus tam 50 (kesin büyük değil), uzak halka dışı
    assert set(a["h3"]) == {merkez, komsu[1]}
    assert bool(a.set_index("h3").at[merkez, "durak_hucrede"]) and not bool(a.set_index("h3").at[komsu[1], "durak_hucrede"])


def test_yogunluk_dilimi_bilinen_deger():
    et, (q1, q2) = yn.yogunluk_dilimi(np.arange(1, 10, dtype=float))
    assert (q1, q2) == (pytest.approx(1 + 8 / 3), pytest.approx(1 + 16 / 3))
    assert list(et) == ["sakin"] * 3 + ["orta"] * 3 + ["yogun"] * 3


def test_hamilton_ve_ilce_payi_bilinen_durum():
    assert yn._hamilton({"a": 100.0, "b": 50.0, "c": 50.0}, 4) == {"a": 2, "b": 1, "c": 1}
    assert yn.ilce_payi({"a": 100.0, "b": 50.0, "c": 50.0}, 4, "tam") == {"a": 2, "b": 1, "c": 1}
    # n ilçe sayısından küçük: en büyük nüfuslu n ilçeye 1
    assert yn.ilce_payi({"a": 5.0, "b": 3.0, "c": 1.0}, 2, "tam") == {"a": 1, "b": 1, "c": 0}
    # merkez: yarısı merkeze (en az 2), kalan çevre ilçelere 1'er
    assert yn.ilce_payi({"a": 100.0, "b": 50.0, "c": 50.0}, 4, "merkez", ["a"], 0.5, 2) == {"a": 2, "b": 1, "c": 1}
    # çevre ilçe sayısından az pay: en büyük nüfuslu çevre ilçeler
    assert yn.ilce_payi({"a": 100.0, "b": 50.0, "c": 40.0, "d": 30.0}, 4, "merkez", ["a"], 0.5, 2) == {"a": 2, "b": 1, "c": 1, "d": 0}
    with pytest.raises(yn.NoktaSecimHatasi):
        yn.ilce_payi({"a": 1.0}, 3, "bilinmeyen")


@pytest.mark.parametrize("secenek", ["tam", "merkez"])
@pytest.mark.parametrize("n", [1, 5, 16, 20, 25, 30])
def test_ilce_payi_toplam_n(secenek, n):
    pop = {f"I{i:02d}": float(1000 * (i + 1) ** 2) for i in range(16)}
    kota = yn.ilce_payi(pop, n, secenek, ["I15", "I14", "I13", "I12"], 0.6, 2)
    assert sum(kota.values()) == n and all(v >= 0 for v in kota.values())
    if secenek == "tam" and n >= 16:
        assert min(kota.values()) >= 1


def test_ilce_payi_merkez_yok_ya_da_cevre_yok():
    assert yn.ilce_payi({"a": 3.0, "b": 1.0}, 4, "merkez", ["x"], 0.5, 2) == {"a": 3, "b": 1}  # merkez ilçe yok: tamamı çevre kuralıyla
    assert sum(yn.ilce_payi({"a": 3.0, "b": 1.0}, 5, "merkez", ["a", "b"], 0.5, 2).values()) == 5  # çevre yok: hepsi merkeze


def test_dilim_ata_dengeli():
    pop = {"A": 5.0, "B": 4.0, "C": 3.0, "D": 2.0, "E": 1.0}
    kota = {"A": 3, "B": 1, "C": 1, "D": 1, "E": 1}
    uygun = {i: {"sakin", "orta", "yogun"} for i in kota}
    out = yn.dilim_ata(kota, uygun, pop)
    assert sum(out.values()) == 7
    assert {d for (i, d) in out if i == "A"} == {"sakin", "orta", "yogun"}  # kota 3: üç dilim de
    toplam = {d: sum(v for (_, dd), v in out.items() if dd == d) for d in ("sakin", "orta", "yogun")}
    assert max(toplam.values()) - min(toplam.values()) <= 1
    # yalnızca bir dilimi olan ilçe o dilime düşer
    out2 = yn.dilim_ata({"A": 2}, {"A": {"orta"}}, {"A": 1.0})
    assert out2 == {("A", "orta"): 2}


# ---------------------------------------------------------------- uçtan uca
def test_liste_uret_kurallar_ve_tohum():
    h, p, il = _veri()
    k = _kural()
    liste, oz = yn.liste_uret(h, p, il, k, n=6, secenek="tam")
    ana = liste[liste["yedek_mi"] == 0]
    yed = liste[liste["yedek_mi"] == 1]
    assert len(ana) == 6 and oz["ana_nokta"] == 6
    assert oz["adaysiz_ilceler"] == ["C"] and "C" not in set(liste["ilce_kodu"])  # durak yok: aday yok, pay yok
    assert set(ana["ilce_kodu"]) <= {"A", "B"}
    assert ana["nokta_id"].tolist() == [f"TS{i:02d}" for i in range(1, 7)]
    # katman = yoğunluk dilimi; hücre nüfusu eşiğin üstünde
    assert set(liste["katman"]) <= {"sakin", "orta", "yogun"}
    assert (liste["hucre_nufus"] > 50).all()
    # en az mesafe (ana ve yedek, hepsi birbirine)
    for i in range(len(liste)):
        for j in range(i + 1, len(liste)):
            d = yn.haversine_m(liste.at[i, "enlem"], liste.at[i, "boylam"], liste.at[j, "enlem"], liste.at[j, "boylam"])
            assert d >= 500, (liste.at[i, "nokta_id"], liste.at[j, "nokta_id"], d)
    # aynı hücre iki kez seçilmez
    assert liste["h3_secilen"].is_unique and liste["h3_nokta"].is_unique
    # yedek: her kullanılan katmanda en çok 1, aynı ilçe ve katman, yedek_icin ana noktalara işaret eder
    assert yed.groupby(["ilce_kodu", "katman"]).size().max() == 1
    ana_i = ana.set_index("nokta_id")
    for _, r in yed.iterrows():
        assert r["nokta_id"].startswith("TSY")
        for kid in r["yedek_icin"].split(";"):
            assert ana_i.at[kid, "ilce_kodu"] == r["ilce_kodu"] and ana_i.at[kid, "katman"] == r["katman"]
    # nokta koordinatı durak kaydının koordinatıdır
    pt = p.set_index("id")
    for _, r in liste.iterrows():
        g = pt.at[r["durak_id"], "geometry"]
        assert (r["enlem"], r["boylam"]) == (pytest.approx(g.y), pytest.approx(g.x))
        assert r["durak_kategorisi"] in ("bus_station", "train_station") and r["konum_kaynagi"] in ("hucre_ici", "komsu_halka")
    # aynı tohum aynı liste; farklı tohum farklı
    liste2, _ = yn.liste_uret(h, p, il, k, n=6, secenek="tam")
    pd.testing.assert_frame_equal(liste, liste2)
    liste3, _ = yn.liste_uret(h, p, il, _kural(tohum=999), n=6, secenek="tam")
    assert liste3["h3_secilen"].tolist() != liste["h3_secilen"].tolist()


def test_liste_uret_girdi_sirasindan_bagimsiz():
    h, p, il = _veri()
    a, _ = yn.liste_uret(h, p, il, _kural(), n=5, secenek="tam")
    b, _ = yn.liste_uret(h.sample(frac=1, random_state=3).reset_index(drop=True), p.sample(frac=1, random_state=4).reset_index(drop=True),
                         il, _kural(), n=5, secenek="tam")
    pd.testing.assert_frame_equal(a, b)


def test_liste_uret_merkez_secenegi_ve_katman_dagilimi():
    h, p, il = _veri()
    liste, oz = yn.liste_uret(h, p, il, _kural(), n=8, secenek="merkez")
    ana = liste[liste["yedek_mi"] == 0]
    assert oz["ilce_kotasi"] == {"A": 4, "B": 4}  # merkez A: 4 (yarı pay), çevre B: kalan 4 (çevre ilçesi tek: nüfusa göre tümü)
    assert (ana.groupby("ilce_kodu").size() == pd.Series({"A": 4, "B": 4})).all()
    assert set(ana["katman"]) == {"sakin", "orta", "yogun"}  # üç dilim de kullanıldı


def test_en_az_mesafe_kotayi_karsilamayabilir():
    h, p, il = _veri()
    liste, oz = yn.liste_uret(h, p, il, _kural(en_az_mesafe_m=1e7), n=4, secenek="tam")  # 10.000 km: yalnızca 1 nokta sığar
    assert oz["ana_nokta"] == 1 and sum(x["eksik"] for x in oz["karsilanmadi"]) == 3


def _el_yapimi(hucreler_dilim):
    """hucreler_dilim: [(h3, dilim)]; her hücrenin merkezinde bir durak. Hepsi tek ilçe (A)."""
    ll = {c: h3.cell_to_latlng(c) for c, _ in hucreler_dilim}
    aday = pd.DataFrame({"ilce_kodu": "A", "ilce": "Alfa", "dilim": [d for _, d in hucreler_dilim], "h3": [c for c, _ in hucreler_dilim],
                         "nufus": 100.0})
    durak = pd.DataFrame({"durak_id": [f"d{i}" for i in range(len(ll))], "kategori": "bus_station", "ad": None,
                          "lat": [ll[c][0] for c, _ in hucreler_dilim], "lng": [ll[c][1] for c, _ in hucreler_dilim],
                          "h3": [c for c, _ in hucreler_dilim]})
    return aday, durak


def test_dilim_kaydirma_ve_karsilanmayan():
    orta = h3.latlng_to_cell(*MERKEZ, 9)
    uzak = [c for c in h3.grid_ring(orta, 6)][::6][:4]  # birbirinden yaklaşık 1 km'den uzak hücreler
    assert min(yn.haversine_m(*h3.cell_to_latlng(a), *h3.cell_to_latlng(b)) for a in uzak for b in uzak if a != b) > 500
    aday, durak = _el_yapimi([(uzak[0], "sakin"), (uzak[1], "orta"), (uzak[2], "orta"), (uzak[3], "yogun")])
    # sakin katmanında yalnızca 1 hücre var, kota 2: ikinci nokta aynı ilçenin başka diliminden (kaydırma) gelir
    liste, oz = yn.sec(aday, durak, {("A", "sakin"): 2}, 1, 500, 1, "T")
    ana = liste[liste["yedek_mi"] == 0]
    assert len(ana) == 2 and oz["karsilanmadi"] == []
    assert sorted(ana["kaydirma_mi"]) == [0, 1] and ana[ana["kaydirma_mi"] == 0]["katman"].iloc[0] == "sakin"
    assert ana[ana["kaydirma_mi"] == 1]["katman"].iloc[0] in ("orta", "yogun")
    # kota, ilçenin bütün adaylarından fazlaysa eksik bildirilir
    liste2, oz2 = yn.sec(aday, durak, {("A", "sakin"): 6}, 1, 500, 1, "T")
    assert len(liste2[liste2["yedek_mi"] == 0]) == 4 and oz2["karsilanmadi"] == [{"ilce_kodu": "A", "katman": "sakin", "eksik": 2}]


# ---------------------------------------------------------------- endeks dosyası okunmaz
def _gecici_kok(tmp_path, ek_sutun):
    h, p, il = _veri(ek_sutun=ek_sutun)
    kok = tmp_path / "kok"
    (kok / "data/islenmis").mkdir(parents=True)
    (kok / "data/ham/overture").mkdir(parents=True)
    h.to_parquet(kok / "data/islenmis/h3_deneme.parquet")
    p.to_parquet(kok / "data/ham/overture/places_deneme_bbox_2026-11-18.parquet")
    (kok / "sehirler.json").write_text(json.dumps({"deneme": {"ad": "Deneme", "adm1_pcode": "TUR000", "alan_turu": "dikdortgen",
                                                              "bbox": [30.0, 40.0, 31.0, 41.0]}}), encoding="utf-8")
    # yanına endeks ve özellik dosyaları koy: okunmamalı
    (kok / "features").mkdir()
    (kok / "features/endeks_deneme.parquet").write_bytes(b"bozuk: okunursa hata verir")
    (kok / "data/uygulama").mkdir()
    (kok / "data/uygulama/deneme.parquet").write_bytes(b"bozuk")
    return kok, il


def test_calistir_yalniz_izinli_dosyalari_okur(tmp_path, monkeypatch):
    okunan = []
    gercek_pd, gercek_gpd = pd.read_parquet, gpd.read_parquet

    def pd_oku(yol, *a, **kw):
        okunan.append((pathlib.Path(yol).as_posix(), kw.get("columns")))
        return gercek_pd(yol, *a, **kw)

    def gpd_oku(yol, *a, **kw):
        okunan.append((pathlib.Path(yol).as_posix(), kw.get("columns")))
        return gercek_gpd(yol, *a, **kw)

    monkeypatch.setattr(pd, "read_parquet", pd_oku)
    monkeypatch.setattr(gpd, "read_parquet", gpd_oku)
    kok, il = _gecici_kok(tmp_path, ek_sutun=True)  # H3 tablosunda isik ve endeks_uydurma sütunları var
    okunan.clear()
    liste, oz = yn.calistir("deneme", kok, n=5, secenek="tam", kural=_kural(), ilceler=il, yapilandirma=kok / "sehirler.json")
    yollar = [y for y, _ in okunan]
    assert sorted(y.split("/kok/")[1] for y in yollar) == ["data/ham/overture/places_deneme_bbox_2026-11-18.parquet", "data/islenmis/h3_deneme.parquet"]
    assert not any(("features" in y) or ("uygulama" in y) or ("models" in y) for y in yollar)
    kolon = {y.split("/kok/")[1]: c for y, c in okunan}
    assert kolon["data/islenmis/h3_deneme.parquet"] == ["h3", "nufus", "lat", "lng"]  # isik ve diğer sütunlar okunmadı
    assert set(kolon["data/ham/overture/places_deneme_bbox_2026-11-18.parquet"]) == {"id", "geometry", "taxonomy", "names"}
    # çıktılar proje içinde; csv adsız, md adlı
    csv = (kok / "data/ham/yaya/deneme_yaya_noktalar.csv").read_text(encoding="utf-8")
    assert "Uydurma" not in csv and csv.splitlines()[0].startswith("nokta_id,ilce,katman,enlem,boylam,yedek_mi")
    md = (kok / "reports/deneme-yaya-noktalar.md").read_text(encoding="utf-8")
    assert "Uydurma Durak" in md


def test_ek_sutunlar_sonucu_degistirmez(tmp_path):
    k1, il = _gecici_kok(tmp_path / "a", ek_sutun=False)
    k2, _ = _gecici_kok(tmp_path / "b", ek_sutun=True)
    a, _ = yn.calistir("deneme", k1, n=5, secenek="tam", kural=_kural(), ilceler=il, yapilandirma=k1 / "sehirler.json")
    b, _ = yn.calistir("deneme", k2, n=5, secenek="tam", kural=_kural(), ilceler=il, yapilandirma=k2 / "sehirler.json")
    pd.testing.assert_frame_equal(a, b)


def test_ust_uste_yazmaz_ve_proje_disina_yazmaz(tmp_path):
    kok, il = _gecici_kok(tmp_path, ek_sutun=False)
    yn.calistir("deneme", kok, n=4, kural=_kural(), ilceler=il, yapilandirma=kok / "sehirler.json")
    with pytest.raises(yn.NoktaSecimHatasi, match="üzerine yazılmaz"):
        yn.calistir("deneme", kok, n=4, kural=_kural(), ilceler=il, yapilandirma=kok / "sehirler.json")
    with pytest.raises(yn.NoktaSecimHatasi, match="dışında"):
        yn.calistir("deneme", kok, n=4, kural=_kural(), ilceler=il, yapilandirma=kok / "sehirler.json",
                    csv_yolu=tmp_path / "disarida.csv")
    assert not (tmp_path / "disarida.csv").exists()


def test_kaynakta_endeks_ozellik_yolu_yok():
    """Kod (docstring dışı) metinlerinde endeks, özellik, model ve uygulama katmanı yolu geçmez."""
    yasak = ("features", "uygulama", "models", "endeks", "skor", "profiller")
    for ad in ("yaya_nokta_sec.py", "yaya_sayim_plan.py"):
        ag = ast.parse((TOOLS / ad).read_text(encoding="utf-8"))
        doc = set()
        for dugum in ast.walk(ag):
            if isinstance(dugum, (ast.Module, ast.FunctionDef, ast.ClassDef)) and ast.get_docstring(dugum, clean=False) is not None:
                doc.add(id(dugum.body[0].value))
        for dugum in ast.walk(ag):
            if isinstance(dugum, ast.Constant) and isinstance(dugum.value, str) and id(dugum) not in doc:
                assert not any(y in dugum.value.lower() for y in yasak), (ad, dugum.value)


def test_kural_dosyasi_gecerli():
    k = yn.kural_yukle("sakarya")
    assert k["tohum"] == 20261223 and k["en_az_mesafe_m"] == 500 and k["durak_kategorileri"] == ["bus_station", "train_station"]
    assert len(k["merkez_ilceler"]) == 4 and k["varsayilan_n"] == 20
    with pytest.raises(yn.NoktaSecimHatasi):
        yn.kural_yukle("yok_sehir")
