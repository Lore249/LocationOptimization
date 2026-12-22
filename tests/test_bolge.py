"""tools/bolge_birlestir.py testleri (Faz 6.1). Veri tamamen uydurmadır; ad uydurmadır; gerçek dosya ve ağ yok
(pytest'in kendi tmp_path klasörü yalnızca uydurma veri içindir)."""
import json
import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import bolge_birlestir as bb
import endeks as en
import endeks_calistir as ec
import endeks_ozgu
from skor import agirlik_oynat

ADLAR = ["a", "b", "rakip"]
ISARET = ["+", "+", "-"]
W0 = np.array([0.5, 0.3, 0.2])
ETKEN_YEDEK = {"a": "birinci uydurma etken", "b": "ikinci uydurma etken", "rakip": "çevredeki market mağazası sayısı"}
ILCE = {"TUR000001": {"ad": "Aaa", "ad_ascii": "Aaa", "kapsama_orani": 1.0, "durum": "tam"},
        "TUR000002": {"ad": "Bbb", "ad_ascii": "Bbb", "kapsama_orani": 0.4, "durum": "kismi"},
        "TUR000003": {"ad": "Ccc", "ad_ascii": "Ccc", "kapsama_orani": 0.0, "durum": "yok"}}
ILCE_TABLO = [{"pcode": p, "ad": b["ad"], "ad_ascii": b["ad_ascii"], "kapsama_orani": b["kapsama_orani"], "durum": b["durum"]} for p, b in ILCE.items()]
YASAK = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")


@pytest.fixture(autouse=True)
def _etken_sozlugu(monkeypatch):
    monkeypatch.setitem(bb.ETKEN_AD, "a", ETKEN_YEDEK["a"])
    monkeypatch.setitem(bb.ETKEN_AD, "b", ETKEN_YEDEK["b"])
    monkeypatch.setitem(bb.ETKEN_AD, "c", "üçüncü uydurma etken")


def _hucreler(planlar, tohum=1):
    """planlar: [(bolge_no, hücre sayısı, ilçe pcode ya da pcode listesi)] -> (hucre DataFrame, B). Bölgeler farklı çözünürlük 8 hücreleridir."""
    rng = np.random.default_rng(tohum)
    sat = []
    for no, n, ilce in planlar:
        ust = h3.latlng_to_cell(41.0 + 0.03 * no, 29.0, 8)
        cocuk = sorted(h3.cell_to_children(ust, 9))[:n]
        for i, c in enumerate(cocuk):
            p = ilce[i % len(ilce)] if isinstance(ilce, list) else ilce
            sat.append({"h3": c, "ilce_pcode": p, "ham_rakip": float(rng.integers(0, 12))})
    d = pd.DataFrame(sat)
    return d, rng.uniform(0, 1, size=(len(d), 3))


def _calistir(planlar, tohum=1, n_deneme=40, rakip=True, ilce=None, B=None):
    d, b = _hucreler(planlar, tohum)
    if B is not None:
        b = B
    return bb.birlestir(d if rakip else d.drop(columns="ham_rakip"), b, W0, ADLAR, ISARET, ilce or ILCE, n_deneme=n_deneme, seed=7,
                        aralik=(0.8, 1.2), rakip_var=rakip), d, b


PLAN = [(i, n, "TUR000001" if i < 6 else "TUR000002") for i, n in enumerate([7, 7, 5, 4, 7, 6, 4, 7, 3, 1])]


# ---------------------------------------------------------------- bölge ve sınır kuralı
def test_bos_girdi_hata():
    d, b = _hucreler([(0, 4, "TUR000001")])
    with pytest.raises(bb.BolgeHatasi):
        bb.birlestir(d.iloc[0:0], b[0:0], W0, ADLAR, ISARET, ILCE, n_deneme=3, seed=1, aralik=(0.8, 1.2))


def test_gecersiz_hucre_ve_yinelenen_hata():
    d, b = _hucreler([(0, 4, "TUR000001")])
    kotu = d.copy()
    kotu.loc[0, "h3"] = "gecersiz"
    with pytest.raises(bb.BolgeHatasi):
        bb.birlestir(kotu, b, W0, ADLAR, ISARET, ILCE, n_deneme=3, seed=1, aralik=(0.8, 1.2))
    yin = pd.concat([d, d.iloc[:1]], ignore_index=True)
    with pytest.raises(bb.BolgeHatasi):
        bb.birlestir(yin, np.vstack([b, b[:1]]), W0, ADLAR, ISARET, ILCE, n_deneme=3, seed=1, aralik=(0.8, 1.2))
    d8 = pd.DataFrame({"h3": [h3.latlng_to_cell(41, 29, 8)], "ilce_pcode": ["TUR000001"]})
    with pytest.raises(bb.BolgeHatasi):   # çözünürlük 8 hücre, ebeveyni bölge olamaz
        bb.birlestir(d8, b[:1], W0, ADLAR, ISARET, ILCE, n_deneme=3, seed=1, aralik=(0.8, 1.2))


def test_tek_hucreli_ve_3_4_hucre_siniri():
    s, d, _ = _calistir([(0, 1, "TUR000001"), (1, 3, "TUR000001"), (2, 4, "TUR000001"), (3, 7, "TUR000001")])
    k = s["katman"].set_index("aday_hucre")
    assert not k.loc[1, "siralandi"] and not k.loc[3, "siralandi"]
    assert k.loc[4, "siralandi"] and k.loc[7, "siralandi"]
    assert k.loc[1, "durum"] == "sıralanmadı (aday hücre < 4)" and k.loc[3, "durum"] == "sıralanmadı (aday hücre < 4)"
    kat = s["katman"]
    assert kat["sira"].isna().sum() == 2 and kat.loc[~kat["siralandi"], "sira_p5"].isna().all()
    assert sorted(kat.loc[kat["siralandi"], "sira"].tolist()) == [1, 2]
    assert s["deneme"].shape == (40, 2)
    assert kat["aday_hucre"].sum() == len(d)


def test_bolge_skoru_ortalama_bagimsiz_groupby():
    s, d, b = _calistir(PLAN)
    ham = b @ W0
    endeks = 100 * pd.Series(ham).rank(method="average").sub(1).div(len(ham) - 1).to_numpy()
    beklenen = pd.Series(endeks).groupby([h3.cell_to_parent(x, 8) for x in d["h3"]]).mean()
    kat = s["katman"].set_index("bolge")
    assert np.allclose(kat["skor"], beklenen.reindex(kat.index), atol=1e-12)
    assert s["sagl"]["bolge_skor_groupby_en_buyuk_fark"] < 1e-9


def test_sira_buyuk_skor_bir_ve_tekil():
    s, _, _ = _calistir(PLAN)
    k = s["katman"][s["katman"]["siralandi"]].sort_values("sira")
    assert k["sira"].tolist() == list(range(1, len(k) + 1))
    assert (np.diff(k["skor"].to_numpy()) <= 1e-9).all()


def test_esit_skorlar_h3_sozluk_sirasi():
    R = bb.sirala(np.array([[5.0, 5.0, 7.0, 5.0], [1.0, 2.0, 2.0, 2.0]]))
    assert R.tolist() == [[2, 3, 1, 4], [4, 1, 2, 3]]
    assert bb.sirala(np.array([3.0, 3.0 + 1e-13, 1.0])).tolist() == [1, 2, 3]  # 9 ondalık yuvarlama: gürültü eşitliği bozmaz
    # aynı değerli iki bölge: sıra bölge kimliğine göre
    d, _ = _hucreler([(0, 4, "TUR000001"), (1, 4, "TUR000001")])
    b = np.tile(np.array([[0.3, 0.5, 0.7]]), (len(d), 1))
    s = bb.birlestir(d, b, W0, ADLAR, ISARET, ILCE, n_deneme=10, seed=3, aralik=(0.8, 1.2), rakip_var=True)
    k = s["katman"]
    assert k["bolge"].is_monotonic_increasing and k["sira"].tolist() == [1, 2]
    assert (k["aralik_genisligi"] >= 0).all()


# ---------------------------------------------------------------- sıra aralığı: bölgeler her denemede yeniden sıralanır
def _bagimsiz_aralik(d, b, n_deneme, seed):
    """Bağımsız (farklı kodla) yeniden hesap: deneme başına hücre endeksi -> bölge ortalaması -> bölge sırası -> yüzdelik."""
    par = np.array([h3.cell_to_parent(x, 8) for x in d["h3"]])
    W = agirlik_oynat(W0, n_deneme, seed, 0.8, 1.2)
    ids = sorted(set(par))
    ranked = [i for i in ids if (par == i).sum() >= 4]
    sira = np.zeros((n_deneme, len(ranked)))
    for t in range(n_deneme):
        raw = b @ W[t]
        e = 100 * (pd.Series(raw).rank(method="average").to_numpy() - 1) / (len(raw) - 1)
        sk = [e[par == i].mean() for i in ranked]
        order = sorted(range(len(ranked)), key=lambda j: (-round(sk[j], 9), ranked[j]))
        for r, j in enumerate(order):
            sira[t, j] = r + 1
    return ranked, np.percentile(sira, 5, axis=0), np.percentile(sira, 95, axis=0)


def test_sira_araligi_bolgeler_yeniden_siralanir_bagimsiz():
    s, d, b = _calistir(PLAN, n_deneme=25)
    ids, p5, p95 = _bagimsiz_aralik(d, b, 25, 7)
    k = s["katman"][s["katman"]["siralandi"]]
    assert k["bolge"].tolist() == ids
    assert np.allclose(k["sira_p5"], p5) and np.allclose(k["sira_p95"], p95)
    assert (k["sira_alt"].astype(int) <= k["sira_p5"] + 1e-9).all() and (k["sira_ust"].astype(int) >= k["sira_p95"] - 1e-9).all()


def test_ayni_girdi_ayni_sonuc():
    s1, _, _ = _calistir(PLAN)
    s2, _, _ = _calistir(PLAN)
    pd.testing.assert_frame_equal(s1["katman"], s2["katman"])
    assert np.array_equal(s1["deneme"], s2["deneme"])
    q1 = bb.sorgu(s1["katman"], s1["deneme"], ILCE_TABLO, True, ilceler=["TUR000001"], rakip_toleransi="orta")
    q2 = bb.sorgu(s2["katman"], s2["deneme"], ILCE_TABLO, True, ilceler=["TUR000001"], rakip_toleransi="orta")
    assert json.dumps(q1, sort_keys=True, default=str) == json.dumps(q2, sort_keys=True, default=str)


# ---------------------------------------------------------------- ilçe atama, kapsama
def test_cok_ilceli_bolge_ve_esitlik():
    s, _, _ = _calistir([(0, 7, ["TUR000002", "TUR000002", "TUR000001", "TUR000002", "TUR000001", "TUR000001", "TUR000001"]),   # 4 : 3
                         (1, 4, ["TUR000002", "TUR000001"]),                                                                        # 2 : 2 eşit
                         (2, 4, "TUR000001")])
    k = s["katman"].set_index("aday_hucre", drop=False)
    kat = s["katman"]
    a = kat[kat["aday_hucre"] == 7].iloc[0]
    assert a["ilce_pcode"] == "TUR000001" and a["ilce_coklu"]        # 4 hücre TUR000001 (indeks 2,4,5,6)
    assert [x["hucre"] for x in json.loads(a["ilceler_json"])] == [4, 3]
    es = kat[(kat["aday_hucre"] == 4) & kat["ilce_coklu"]].iloc[0]
    assert es["ilce_pcode"] == "TUR000001"                            # eşitlikte pcode sözlük sırası
    tek = kat[(kat["aday_hucre"] == 4) & ~kat["ilce_coklu"]].iloc[0]
    assert tek["ilce"] == "Aaa" and not tek["ilce_coklu"]
    assert a["kismi_ilce_var"] and not tek["kismi_ilce_var"]


def test_kismi_kapsam_isareti_ve_hic_kapsanmayan_ilce():
    s, _, _ = _calistir(PLAN)
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000002"])
    assert q["bolgeler"] and all(b["kapsam_durumu"] == "kismi" for b in q["bolgeler"])
    assert all("kısmi kapsam" in b["kapsam_uyarisi"] and "%40,0" in b["kapsam_uyarisi"] for b in q["bolgeler"])
    q1 = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000001"])
    assert all(b["kapsam_uyarisi"] is None for b in q1["bolgeler"])
    with pytest.raises(bb.BolgeHatasi):
        bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000003"])
    with pytest.raises(bb.BolgeHatasi):
        bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR999999"])


def test_ilce_coz_ad_ve_pcode():
    t = [{"pcode": "TUR1", "ad": "Çekmeköy", "ad_ascii": "Cekmekoy"}, {"pcode": "TUR2", "ad": "Işık", "ad_ascii": "Isik"}]
    assert bb.ilce_coz(t, "cekmekoy") == "TUR1" and bb.ilce_coz(t, "ÇEKMEKÖY") == "TUR1" and bb.ilce_coz(t, "tur2") == "TUR2"
    assert bb.ilce_coz(t, "IŞIK") == "TUR2"
    with pytest.raises(bb.BolgeHatasi):
        bb.ilce_coz(t, "yok")


# ---------------------------------------------------------------- sorgu: süzgeçli sıra ve aralık
def test_sorgu_suzgecsiz_sehir_siralamasiyla_ayni():
    s, _, _ = _calistir(PLAN)
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True)
    assert q["kume_bolge_sayisi"] == q["sehir_bolge_sayisi"] and q["elenen_bolge_sayisi"] == 0 and q["rakip_toleransi_durumu"] == "süzgeç yok"
    assert [b["sira"] for b in q["bolgeler"]] == [1, 2, 3]
    for b in q["bolgeler"]:
        assert b["sira"] == b["sehir_sira"] and (b["sira_alt"], b["sira_ust"]) == (b["sehir_sira_alt"], b["sehir_sira_ust"])
        assert f"{b['kume_bolge_sayisi']} bölge içinde" in b["sira_metni"] and "Şehir genelinde sıra" in b["sehir_sira_metni"]
        assert 1 <= len(b["etkenler"]) <= 3


def test_sorgu_ilce_suzgeci_secilenler_icinde_yeniden_siralar():
    s, d, b = _calistir(PLAN, n_deneme=30)
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000002"], ilk=10)
    kat = s["katman"]
    sec = kat[kat["siralandi"] & (kat["ilce_pcode"] == "TUR000002")]
    assert q["kume_bolge_sayisi"] == len(sec) and q["ilce_secili_bolge_sayisi"] == len(sec)
    assert sorted(x["sira"] for x in q["bolgeler"]) == list(range(1, len(sec) + 1))
    # bağımsız: seçilenler her denemede yeniden sıralanır (şehir sıralarından sütun seçmek DEĞİL)
    ids_tum, _, _ = _bagimsiz_aralik(d, b, 30, 7)
    par = np.array([h3.cell_to_parent(x, 8) for x in d["h3"]])
    W = agirlik_oynat(W0, 30, 7, 0.8, 1.2)
    sec_ids = sec["bolge"].tolist()
    sira = np.zeros((30, len(sec_ids)))
    for t in range(30):
        raw = b @ W[t]
        e = 100 * (pd.Series(raw).rank(method="average").to_numpy() - 1) / (len(raw) - 1)
        sk = [e[par == i].mean() for i in sec_ids]
        for r, j in enumerate(sorted(range(len(sec_ids)), key=lambda j: (-round(sk[j], 9), sec_ids[j]))):
            sira[t, j] = r + 1
    p5, p95 = np.percentile(sira, 5, axis=0), np.percentile(sira, 95, axis=0)
    for x in q["bolgeler"]:
        j = sec_ids.index(x["bolge"])
        assert np.isclose(x["sira_p5"], p5[j]) and np.isclose(x["sira_p95"], p95[j])
        assert x["sehir_sira"] >= x["sira"]                 # şehir sırası ayrıca döner


def test_sorgu_rakip_toleransi_ve_uygulanmaz():
    s, _, _ = _calistir(PLAN)
    kat = s["katman"]
    esik = bb.rakip_esikleri(kat)
    assert set(esik) == {"orta", "dusuk"} and esik["dusuk"] <= esik["orta"]
    sir = kat[kat["siralandi"]]
    for tol, ad in (("orta", "orta"), ("dusuk", "düşük")):
        q = bb.sorgu(kat, s["deneme"], ILCE_TABLO, True, rakip_toleransi=tol, ilk=50)
        n_ele = int((sir["rakip_degeri"] > esik[tol]).sum())
        assert q["elenen_bolge_sayisi"] == n_ele and q["rakip_toleransi_durumu"] == "uygulandı" and q["rakip_toleransi"] == ad
        assert q["kume_bolge_sayisi"] == len(sir) - n_ele
        assert all(b["rakip_degeri"] <= esik[tol] for b in q["bolgeler"])
    q = bb.sorgu(kat, s["deneme"], ILCE_TABLO, True, rakip_toleransi="düşük")      # Türkçe yazım da kabul
    assert q["rakip_toleransi"] == "düşük"
    with pytest.raises(bb.BolgeHatasi):
        bb.sorgu(kat, s["deneme"], ILCE_TABLO, True, rakip_toleransi="çok")
    # rakip bileşeni olmayan profil: tolerans uygulanmaz ve bu açıkça döner
    s2, _, _ = _calistir(PLAN, rakip=False)
    assert bb.rakip_esikleri(s2["katman"]) is None
    q2 = bb.sorgu(s2["katman"], s2["deneme"], ILCE_TABLO, False, rakip_toleransi="dusuk", ilk=50)
    assert q2["rakip_toleransi_durumu"] == "uygulanmaz" and q2["elenen_bolge_sayisi"] == 0 and q2["kume_bolge_sayisi"] == q2["sehir_bolge_sayisi"]
    assert all(b["rakip_metni"] == "uygulanmaz" and b["rakip_degeri"] is None for b in q2["bolgeler"])


def test_sorgu_bos_sonuc_ve_az_bolge():
    s, _, _ = _calistir([(0, 7, "TUR000001"), (1, 4, "TUR000001"), (2, 2, "TUR000002")])
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000002"])        # yalnızca sıralanmayan bölge
    assert q["bos"] and q["bolgeler"] == [] and "sıralanan bölge yok" in q["mesaj"]
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True)
    assert len(q["bolgeler"]) == 2 and not q["bos"]                                       # 3'ten az sıralanan bölge
    # eşik hepsini eler: boş ve mesaj
    s2, _, _ = _calistir(PLAN)
    q = bb.sorgu(s2["katman"], s2["deneme"], ILCE_TABLO, True, rakip_toleransi="dusuk", rakip_esik={"orta": -1.0, "dusuk": -1.0})
    assert q["bos"] and "eledi" in q["mesaj"] and q["elenen_bolge_sayisi"] == q["sehir_bolge_sayisi"]


def test_sorgu_katman_denetimleri():
    s, _, _ = _calistir(PLAN)
    with pytest.raises(bb.BolgeHatasi):
        bb.sorgu(s["katman"], s["deneme"][:, :-1], ILCE_TABLO, True)
    kar = s["katman"].sample(frac=1, random_state=1)
    with pytest.raises(bb.BolgeHatasi):
        bb.sorgu(kar, s["deneme"], ILCE_TABLO, True)


# ---------------------------------------------------------------- etkenler, rakip metni, yasak ifadeler
def test_en_etkili_uc_ve_ad_sozlugu():
    e = bb.en_etkili_uc([0.05, 0.30, 0.12], [0.1, 0.6, 0.6], ADLAR, ISARET)
    assert [x["bilesen"] for x in e] == ["b", "rakip", "a"]
    assert e[1]["yon"] == "düşük" and e[0]["yon"] == "yüksek" and e[1]["ad"] == "çevredeki market mağazası sayısı"
    assert e[0]["metin"].startswith("İkinci uydurma etken: aday hücreler arasında orta düzeyde (yüksek olması skoru artırır)")
    assert [y["seviye"] for y in e] == ["orta", "orta", "düşük"]                     # rakip: duzey 0.6 -> ham düzey 0.4 (orta); a: 0.1 (düşük)
    assert bb.en_etkili_uc([0.3], [0.9], ["rakip"], ["-"])[0]["seviye"] == "düşük" and bb.en_etkili_uc([0.3], [0.9], ["a"], ["+"])[0]["seviye"] == "yüksek"
    assert "düşük olması skoru artırır" in bb.en_etkili_uc([0.3], [0.9], ["rakip"], ["-"])[0]["metin"]
    assert [bb.seviye_adi(v) for v in (0.0, 0.33, 1 / 3, 0.66, 2 / 3, 1.0)] == ["düşük", "düşük", "orta", "orta", "yüksek", "yüksek"]
    assert bb.en_etkili_uc([0.1, 0.1, 0.1], [0, 0, 0], ADLAR, ISARET)[0]["bilesen"] == "a"      # eşitlikte profil sırası
    with pytest.raises(bb.BolgeHatasi):
        bb.en_etkili_uc([0.1], [0.1], ["tanimsiz_bilesen"], ["+"])
    assert bb.en_etkili_uc([0.1], [0.5], ["kumelesme"], ["kumelesme"])[0]["yon"] == "yüksek"


def test_gercek_profil_bilesenlerinin_hepsi_sozlukte():
    for t in bb.IS_TURLERI:
        p = en.profil_oku(bb.profil_yolu(t, KOK))
        for b in p["bilesenler"]:
            assert b["ad"] in bb.ETKEN_AD, (t, b["ad"])
            assert b["isaret"] in bb.YON_AD


def test_rakip_metni_sifir_ve_pozitif():
    assert "veri kaynağında kayıtlı rakip yok" in bb.rakip_metni(0.0, True)
    assert "çevrede market olmadığı anlamına gelmez" in bb.rakip_metni(0.0, True)
    assert "3" in bb.rakip_metni(3.0, True) and "1,5" in bb.rakip_metni(1.5, True)
    assert bb.rakip_metni(None, False) == "uygulanmaz"


def test_sinirlilik_notu_karar51_aynen_ve_yasak_ifade_yok():
    assert bb.SINIRLILIK_NOTU == endeks_ozgu.KARAR29_CUMLE
    s, _, _ = _calistir(PLAN)
    q = bb.sorgu(s["katman"], s["deneme"], ILCE_TABLO, True, ilceler=["TUR000002"], rakip_toleransi="orta")
    metin = (json.dumps(q, ensure_ascii=False, default=str) + " ".join(s["katman"][["ilce", "durum", "ilceler_json", "etkenler_json"]].astype(str).stack()) +
             bb.UYARI + bb.ARALIK_NOTU).lower().replace("İ", "i")
    for kok in bb.YASAK_KOKLER:
        assert kok not in metin, kok
    assert "doğrulanmamış" in metin            # karar 51'in zorunlu ifadesi yasak köklerle eşleşmez
    assert bb.ARALIK_NOTU in json.dumps(q, ensure_ascii=False)


def test_market_rakip_notu_sayilari_veriden(tmp_path):
    yol = tmp_path / "data/ham/overture"
    yol.mkdir(parents=True)
    pd.DataFrame({"nokta_turu": ["magaza"] * 7 + ["toptan"], "zincir": ["BİM"] * 2 + ["bilinmiyor"] * 3 + ["Zincirq"] * 2 + ["bilinmiyor"]}).to_parquet(
        yol / "marketler_istanbul_bbox_2026-11-18.parquet")
    s = bb.market_rakip_notu_sayilari("istanbul", tmp_path)
    assert s["bim_kayit"] == 2 and s["zinciri_bilinmeyen_magaza"] == 3 and s["magaza"] == 7
    assert "yalnızca 2 kayıt" in bb.rakip_notu_metni(dict(s, zinciri_bilinmeyen_magaza=3593), "İstanbul", "'da") and "3.593 mağazanın" in bb.rakip_notu_metni(dict(s, zinciri_bilinmeyen_magaza=3593), "İstanbul", "'da")
    with pytest.raises(bb.BolgeHatasi):
        bb.market_rakip_notu_sayilari("sakarya", tmp_path)


# ---------------------------------------------------------------- uçtan uca (uydurma proje klasörü)
def _uydurma_kok(tmp_path, is_turu="kafe_restoran", bozuk=False):
    """Uydurma profil, endeks dosyası (gerçek endeks işlevleriyle), hücre-ilçe ve kapsam tablosu."""
    d, b = _hucreler(PLAN)
    bil = [{"ad": a, "isaret": i, "agirlik": float(w)} for a, i, w in zip(ADLAR, ISARET, W0)]
    if is_turu != "market":
        bil = [dict(x, ad=x["ad"] if x["ad"] != "rakip" else "c", isaret=x["isaret"] if x["ad"] != "rakip" else "+") for x in bil]
    adlar = [x["ad"] for x in bil]
    (tmp_path / "models/profiller").mkdir(parents=True)
    (tmp_path / "models/profiller_v2").mkdir(parents=True)
    pr = {"is_turu": is_turu, "durum": "gecici_onay", "bilesenler": bil}
    (tmp_path / ("models/profiller_v2/market.json" if is_turu == "market" else f"models/profiller/{is_turu}.json")).write_text(json.dumps(pr), encoding="utf-8")
    ham, endeks_, sira = en.endeks_hesapla(b, W0)
    ar = en.sira_araligi(b, W0, ec.N_DENEME, ec.SEED, *ec.ARALIK_ANA, k=20)
    e = pd.DataFrame({"h3": d["h3"], "lat": 41.0, "lng": 29.0, "adm2_pcode": d["ilce_pcode"]})
    for j, a in enumerate(adlar):
        e[f"p_{a}"] = b[:, j]
    if is_turu == "market":
        e["ham_rakip"] = d["ham_rakip"]
    e["ham_skor"], e["endeks"], e["sira"] = ham, endeks_, sira
    e["sira_p5"], e["sira_p50"], e["sira_p95"] = ar["p5"], ar["p50"], ar["p95"]
    for j, a in enumerate(adlar):
        e[f"katki_{a}"] = b[:, j] * W0[j]
    if bozuk:
        e.loc[3, "endeks"] += 0.5
    (tmp_path / "features").mkdir()
    e.to_parquet(bb.endeks_yolu("istanbul", is_turu, tmp_path), index=False)
    (tmp_path / "data/islenmis").mkdir(parents=True)
    pd.DataFrame({"h3": d["h3"], "adm2_pcode": d["ilce_pcode"], "adm2_name": "x", "ilcesiz": False}).to_parquet(tmp_path / "data/islenmis/hucre_ilce_istanbul.parquet")
    pd.DataFrame([{"adm2_pcode": p, "adm2_name": v["ad_ascii"], "kapsama_orani": v["kapsama_orani"], "durum": v["durum"]} for p, v in ILCE.items()]).to_csv(
        tmp_path / "data/islenmis/ilce_kapsam_istanbul.csv", index=False)
    return d


def test_uctan_uca_yazar_ezmez_ve_ozet_kimliksiz(tmp_path):
    d = _uydurma_kok(tmp_path)
    s = bb.calistir("istanbul", ("kafe_restoran",), tmp_path)
    y = bb.cikti_yollari("istanbul", "kafe_restoran", tmp_path)
    assert all(p.is_file() for p in y.values()) and bb.ozet_yolu("istanbul", tmp_path).is_file()
    kat, S, meta = bb.katman_oku("istanbul", "kafe_restoran", tmp_path)
    assert meta["sagl_tuttu"] and meta["rakip_toleransi"].startswith("uygulanmaz") and meta["rakip_esikleri"] is None
    assert meta["sayilar"]["bolge"] == len(kat) and S.shape == (ec.N_DENEME, int(kat["siralandi"].sum()))
    ozet = bb.ozet_yolu("istanbul", tmp_path).read_text(encoding="utf-8")
    assert not any(h in ozet for h in d["h3"]) and not any(b in ozet for b in kat["bolge"])      # kimlik listesi yok
    for kok in bb.YASAK_KOKLER:
        assert kok not in ozet.lower()
    with pytest.raises(bb.BolgeHatasi):
        bb.calistir("istanbul", ("kafe_restoran",), tmp_path)                                    # var olan çıktı ezilmez
    bb.calistir("istanbul", ("kafe_restoran",), tmp_path, yeniden=True)
    kat2, S2, _ = bb.katman_oku("istanbul", "kafe_restoran", tmp_path)
    pd.testing.assert_frame_equal(kat, kat2)
    assert np.array_equal(S, S2)
    with pytest.raises(bb.BolgeHatasi):
        bb.katman_oku("istanbul", "market", tmp_path)                                           # yazılmamış katman
    assert s["kafe_restoran"]["sag"]["tuttu"]


def test_uctan_uca_market_rakip_ve_not(tmp_path):
    _uydurma_kok(tmp_path, "market")
    yol = tmp_path / "data/ham/overture"
    yol.mkdir(parents=True)
    pd.DataFrame({"nokta_turu": ["magaza"] * 4, "zincir": ["BİM", "bilinmiyor", "bilinmiyor", "Zincirq"]}).to_parquet(yol / "marketler_istanbul_bbox_2026-11-18.parquet")
    bb.calistir("istanbul", ("market",), tmp_path)
    kat, S, meta = bb.katman_oku("istanbul", "market", tmp_path)
    assert meta["rakip_bileseni_var"] and set(meta["rakip_esikleri"]) == {"orta", "dusuk"}
    assert meta["rakip_notu"]["bim_kayit"] == 1 and meta["rakip_notu"]["zinciri_bilinmeyen_magaza"] == 2
    assert "yalnızca 1 kayıt" in meta["rakip_notu"]["metin"]
    q = bb.sorgu(kat, S, meta["ilceler"], meta["rakip_bileseni_var"], rakip_toleransi="orta")
    assert q["rakip_esigi"] == meta["rakip_esikleri"]["orta"]


def test_saglama_tutmazsa_durur_ve_yazmaz(tmp_path):
    _uydurma_kok(tmp_path, bozuk=True)
    with pytest.raises(bb.BolgeHatasi, match="sağlama tutmadı"):
        bb.calistir("istanbul", ("kafe_restoran",), tmp_path)
    assert not (tmp_path / "data/uygulama").exists() and not bb.ozet_yolu("istanbul", tmp_path).exists()


def test_bilinmeyen_is_turu_ve_sehir(tmp_path):
    with pytest.raises(bb.BolgeHatasi):
        bb.hesapla_is_turu("istanbul", "spor", tmp_path)
    with pytest.raises(Exception):
        bb.hesapla_is_turu("yokşehir", "market", tmp_path)


# ---------------------------------------------------------------- gerçek katman varsa (git dışı; yoksa atlanır)
@pytest.mark.skipif(not all(p.is_file() for t in bb.IS_TURLERI for p in bb.cikti_yollari("istanbul", t, KOK).values()), reason="bölge katmanları üretilmedi")
@pytest.mark.parametrize("t", bb.IS_TURLERI)
def test_gercek_katman_degismezleri(t):
    kat, S, meta = bb.katman_oku("istanbul", t, KOK)
    sir = kat[kat["siralandi"]]
    assert sorted(sir["sira"].astype(int)) == list(range(1, len(sir) + 1))
    assert (kat.loc[~kat["siralandi"], "aday_hucre"] < 4).all() and (sir["aday_hucre"] >= 4).all()
    assert S.shape == (meta["deneme"], len(sir))
    assert (sir["sira_p5"] <= sir["sira_p95"]).all() and (sir["sira_alt"].astype(int) >= 1).all()
    assert meta["sagl_tuttu"] and kat["bolge"].is_monotonic_increasing
    assert meta["sinirlilik_notu"] == endeks_ozgu.KARAR29_CUMLE
    assert (kat["ilce_kapsam_durumu"].dropna() != "yok").all()          # hiç kapsanmayan ilçede bölge yok
    q = bb.sorgu(kat, S, meta["ilceler"], meta["rakip_bileseni_var"])
    assert len(q["bolgeler"]) == 3 and [b["sira"] for b in q["bolgeler"]] == [1, 2, 3]
