"""Spor salonu bölge katmanı ve kalite sonucu testleri (Faz 6.2b 3. adım, karar 55). Veri uydurmadır; gerçek dosya varsa ek sınama yapılır."""
import hashlib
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
import spor_salonu_endeks as se

YASAK = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")
ILCE = {"TUR000001": {"ad": "Aaa", "ad_ascii": "Aaa", "kapsama_orani": 1.0, "durum": "tam"}}
ILCE_TABLO = [{"pcode": "TUR000001", "ad": "Aaa", "ad_ascii": "Aaa", "kapsama_orani": 1.0, "durum": "tam"}]
ADLAR = ["nufus", "ofis_yogunlugu", "ulasim", "isik", "rakip"]
ISARET = ["+", "+", "+", "+", "-"]
W0 = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
# 4 eski iş türünün katman dosyalarının SHA-256 değeri ve sabit sorguların kanonik JSON SHA-256 değeri (karar 55 öncesi == sonrası)
ESKI_KATMAN_SHA = {
    "market": "a8b00624230008e802b12d145b4d85ace7e9d37e1a03678f4de273850a2192cc",
    "kafe_restoran": "b072c5b71f45675ba74014582df2503cfb4910a573c97a6a393d079dfbc846dd",
    "ticari_ofis": "3f2e95d6d2234369dc34eed66edc5cafdadb0e814be01c9b8c6cf04ab939c25d",
    "yazilim_ofisi": "e1c17f330364216cdde1b01fc209b97ed3625582976338c9376a8468f5797c84"}
ESKI_SORGU_SHA = {
    "market": "87deb4298c6e049f1ba173986684933eec4ff68c259a2d62f54a03079db72352",
    "kafe_restoran": "93691edf4afd2cebf452dbe71edf254e489da661f3f935e9c728c227776f5e72",
    "ticari_ofis": "aa418c1908a9868e9fa87fd6db65105019a881b4376ca981925e8346faa13b45",
    "yazilim_ofisi": "da0645fc8c3eb3450ebc3641e3266222a961f0584b2728237ac8dc6b54fda559"}


def _fake(tohum=3):
    rng = np.random.default_rng(tohum)
    sat = []
    for no, n in enumerate([7, 7, 5, 4, 6, 7]):
        ust = h3.latlng_to_cell(41.0 + 0.03 * no, 29.0, 8)
        for c in sorted(h3.cell_to_children(ust, 9))[:n]:
            sat.append({"h3": c, "ilce_pcode": "TUR000001", "ham_rakip": float(rng.integers(0, 5))})
    d = pd.DataFrame(sat)
    return d, rng.uniform(0, 1, size=(len(d), 5))


def test_is_turu_sabitleri():
    assert bb.IS_TURLERI == ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")     # varsayılan çalıştırma değişmedi
    assert bb.EK_IS_TURLERI == ("spor_salonu",) and bb.TUM_IS_TURLERI == bb.IS_TURLERI + ("spor_salonu",)
    assert bb.profil_yolu("spor_salonu", KOK) == KOK / "models/profiller_v2/spor_salonu.json"
    assert bb.profil_yolu("market", KOK) == KOK / "models/profiller_v2/market.json"
    assert bb.profil_yolu("kafe_restoran", KOK) == KOK / "models/profiller/kafe_restoran.json"
    assert bb.endeks_yolu("istanbul", "spor_salonu", KOK) == KOK / "features/endeks_istanbul_spor_salonu.parquet"
    with pytest.raises(bb.BolgeHatasi):
        bb.hesapla_is_turu("istanbul", "uydurma_tur", KOK)


def test_rakip_metni_market_aynen_ve_spor_salonu():
    assert bb.rakip_metni(0.0, True) == "veri kaynağında kayıtlı rakip yok (0, çevrede market olmadığı anlamına gelmez)"
    assert bb.rakip_metni(3.0, True) == "veri kaynağında kayıtlı market mağazası: 3 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)"
    s0, s3 = bb.rakip_metni(0.0, True, "spor salonu"), bb.rakip_metni(3.0, True, "spor salonu")
    assert "veri kaynağında kayıtlı rakip yok" in s0 and "çevrede spor salonu olmadığı anlamına gelmez" in s0
    assert s3.startswith("veri kaynağında kayıtlı spor salonu: 3")
    for m in (s0, s3, bb.rakip_metni(1.5, True, "spor salonu")):
        assert "market" not in m.lower() and "mağaza" not in m.lower()
    assert bb.rakip_metni(None, False, "spor salonu") == "uygulanmaz"


def test_etken_adi_is_turune_ozgu():
    assert bb.etken_adi("rakip") == "çevredeki market mağazası sayısı"
    assert bb.etken_adi("rakip", "market") == "çevredeki market mağazası sayısı"
    assert bb.etken_adi("rakip", "spor_salonu") == "çevredeki spor salonu sayısı"
    p = en.profil_oku(bb.profil_yolu("spor_salonu", KOK))
    for b in p["bilesenler"]:
        ad = bb.etken_adi(b["ad"], "spor_salonu")
        assert "market" not in ad and "mağaza" not in ad
        assert b["isaret"] in bb.YON_AD


def test_birlestir_spor_salonu_katman_ve_sorgu():
    d, B = _fake()
    kw = dict(n_deneme=30, seed=5, aralik=(0.8, 1.2), rakip_var=True)
    ss = bb.birlestir(d, B, W0, ADLAR, ISARET, ILCE, is_turu="spor_salonu", **kw)
    mm = bb.birlestir(d, B, W0, ADLAR, ISARET, ILCE, **kw)
    assert "rakip_birimi" in ss["katman"].columns and "rakip_birimi" not in mm["katman"].columns   # eski katmanlar değişmez
    assert ss["katman"]["rakip_birimi"].eq("spor salonu").all()
    ortak = [c for c in mm["katman"].columns if c not in ("etkenler_json",)]
    pd.testing.assert_frame_equal(ss["katman"][ortak], mm["katman"][ortak])     # skor, sıra, aralık aynı
    assert np.array_equal(ss["deneme"], mm["deneme"])
    q = bb.sorgu(ss["katman"], ss["deneme"], ILCE_TABLO, True, rakip_toleransi="orta")
    q0 = bb.sorgu(mm["katman"], mm["deneme"], ILCE_TABLO, True, rakip_toleransi="orta")
    assert len(q["bolgeler"]) == 3 and [b["sira"] for b in q["bolgeler"]] == [1, 2, 3]
    assert all("spor salonu" in b["rakip_metni"] and "market" not in b["rakip_metni"] for b in q["bolgeler"])
    assert all("market" in b["rakip_metni"] for b in q0["bolgeler"])
    assert [b["sira"] for b in q["bolgeler"]] == [b["sira"] for b in q0["bolgeler"]] and q["elenen_bolge_sayisi"] == q0["elenen_bolge_sayisi"]
    metin = json.dumps(q, ensure_ascii=False, default=str).lower()
    assert not any(x in metin for x in YASAK)
    for b in q["bolgeler"]:
        for e in b["etkenler"]:
            assert "market" not in e["ad"] and "mağaza" not in e["ad"]


def test_yalniz_ek_is_turu_ozeti_ekler_digerlerine_dokunmaz(tmp_path, monkeypatch):
    """calistir: yalnızca spor_salonu istenirse özet dosyasına bölüm eklenir; mevcut bölümler birebir kalır; var olan bölüm ezilmez."""
    oz = tmp_path / "models" / "bolge_ozet_x.json"
    oz.parent.mkdir()
    ilk = {"meta": {"sehir": "x"}, "is_turleri": {"market": {"bolge_sayisi": 5}, "kafe_restoran": {"bolge_sayisi": 6}}}
    oz.write_text(json.dumps(ilk, ensure_ascii=False, indent=1), encoding="utf-8")
    sahte = {"katman": pd.DataFrame({"aday_hucre": [4], "ilce_coklu": [False], "siralandi": [True]}), "deneme": np.zeros((2, 1)), "sir": None, "meta": {},
             "sag": {}, "sagl_ek": {}}
    monkeypatch.setattr(bb, "hesapla_is_turu", lambda sehir, t, kok=None: sahte)
    monkeypatch.setattr(bb, "ozet_bolumu", lambda r: {"bolge_sayisi": 7})
    bb.calistir("x", ("spor_salonu",), tmp_path)
    yeni = json.loads(oz.read_text(encoding="utf-8"))
    assert yeni["is_turleri"]["market"] == {"bolge_sayisi": 5} and yeni["is_turleri"]["kafe_restoran"] == {"bolge_sayisi": 6}
    assert yeni["is_turleri"]["spor_salonu"] == {"bolge_sayisi": 7} and yeni["meta"] == {"sehir": "x"}
    assert (tmp_path / "data/uygulama/x/bolge_spor_salonu.parquet").is_file()   # yalnızca kendi katmanı yazıldı
    assert not (tmp_path / "data/uygulama/x/bolge_market.parquet").exists()
    with pytest.raises(bb.BolgeHatasi):                         # bölüm var: yeniden=False iken ezilmez
        bb.calistir("x", ("spor_salonu",), tmp_path)
    bb.calistir("x", ("spor_salonu",), tmp_path, yeniden=True)  # yeniden: yalnızca kendi bölümü
    assert json.loads(oz.read_text(encoding="utf-8"))["is_turleri"]["market"] == {"bolge_sayisi": 5}


# ---------------------------------------------------------------- kalite sonuç dosyası
KALITE = KOK / "models/kalite_kontrol_spor_salonu_istanbul.json"


def test_kalite_sonuc_dosyasi_alanlari():
    if not KALITE.exists():
        pytest.skip("sonuç dosyası yok")
    k = json.loads(KALITE.read_text(encoding="utf-8"))
    assert (k["ornek"], k["esik"], k["uygun_en_cok"], k["uygun_degil"], k["etiketlenmeyen"]) == (50, 40, 37, 13, 37)
    assert k["uygun"] is None and k["gecti"] is False                     # uygun sayısı uydurulmaz
    assert k["etiket_kaynagi"] == "kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı"
    assert k["vekil_etiketli_satirlar"] == [1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49]
    assert (k["seed_ornek"], k["seed_uygun"]) == (20261221, 20261222) and k["ornek_kimlik_sha256"] == se.ORNEK_KIMLIK_SHA256
    assert k["is_turu_etiketi"] == "yalnızca endeks" and k["kalite_etiketi"] == "Zayıf" and "karar 55" in k["karar"]
    assert "Spearman 0,939" in k["kart_notu"] and "makullük testi" in k["sinirlilik"] and "kanıt değildir" in k["sinirlilik"]
    metin = KALITE.read_text(encoding="utf-8").lower()
    assert not any(x in metin for x in YASAK)
    assert '"ad"' not in metin and '"id"' not in metin and "h3" not in metin       # ad ve kayıt kimliği yok


def test_kalite_sonuc_yaz_ustune_yazmaz(tmp_path):
    y = se.yollar("istanbul", tmp_path)
    y["kalite"].parent.mkdir(parents=True)
    y["kalite"].write_text("{}", encoding="utf-8")
    with pytest.raises(se.SporSalonuHatasi):
        se.kalite_sonuc_yaz("istanbul", tmp_path)


# ---------------------------------------------------------------- gerçek katmanlar (yoksa atlanır)
def _sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


@pytest.mark.skipif(not all(bb.cikti_yollari("istanbul", t, KOK)["katman"].is_file() for t in bb.IS_TURLERI), reason="bölge katmanları yok")
@pytest.mark.parametrize("t", bb.IS_TURLERI)
def test_eski_dort_is_turu_katmani_ve_sorgusu_ayni(t):
    assert _sha(bb.cikti_yollari("istanbul", t, KOK)["katman"]) == ESKI_KATMAN_SHA[t]
    kat, den, meta = bb.katman_oku("istanbul", t, KOK)
    assert "rakip_birimi" not in kat.columns
    il = [r["pcode"] for r in meta["ilceler"] if r["durum"] != "yok"]
    out = [bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=i, rakip_toleransi=tol)
           for i, tol in ((None, "yuksek"), ([il[0]], "orta"), (il[:3], "dusuk"))]
    assert hashlib.sha256(json.dumps(out, ensure_ascii=False, default=str, sort_keys=True).encode()).hexdigest() == ESKI_SORGU_SHA[t]


SPOR = bb.cikti_yollari("istanbul", "spor_salonu", KOK)


@pytest.mark.skipif(not all(p.is_file() for p in SPOR.values()), reason="spor salonu katmanı yok")
def test_gercek_spor_salonu_katmani():
    kat, den, meta = bb.katman_oku("istanbul", "spor_salonu", KOK)
    sir = kat[kat["siralandi"]]
    assert sorted(sir["sira"].astype(int)) == list(range(1, len(sir) + 1)) and den.shape == (meta["deneme"], len(sir))
    assert meta["sagl_tuttu"] and meta["rakip_bileseni_var"] and meta["rakip_notu"] is None     # BİM notu yok
    assert meta["rakip_birimi"] == "spor salonu" and "yaya akışı testine girmedi" in meta["sinirlilik_notu_is_turu"]
    assert meta["sinirlilik_notu"] == bb.SINIRLILIK_NOTU
    assert (meta["deneme"], meta["seed"], meta["agirlik_araligi"]) == (1000, 20261208, [0.8, 1.2])
    assert meta["profil_durumu"] == "onayli" and meta["endeks_dosyasi"] == "features/endeks_istanbul_spor_salonu.parquet"
    assert (kat["ilce_kapsam_durumu"].dropna() != "yok").all()
    for tol in ("yuksek", "orta", "dusuk"):
        q = bb.sorgu(kat, den, meta["ilceler"], True, rakip_toleransi=tol)
        assert len(q["bolgeler"]) == 3
        for b in q["bolgeler"]:
            assert "spor salonu" in b["rakip_metni"] and "market" not in b["rakip_metni"] and "mağaza" not in b["rakip_metni"]
            assert any("spor salonu" in e["ad"] for e in b["etkenler"]) or all("market" not in e["ad"] for e in b["etkenler"])
    oz = json.loads((KOK / "models/bolge_ozet_istanbul.json").read_text(encoding="utf-8"))
    assert list(oz["is_turleri"]) == list(bb.TUM_IS_TURLERI)
    assert oz["is_turleri"]["spor_salonu"]["saglama"]["tuttu"] and oz["is_turleri"]["spor_salonu"]["rakip_notu_sayilari"] is None
    assert '"h3"' not in json.dumps(oz) and "TUR0" not in json.dumps(oz["is_turleri"]["spor_salonu"])
