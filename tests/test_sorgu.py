"""app/sorgu.py ve app/harita.py testleri (Faz 6.2). Uydurma veri ve uydurma ad kullanır; gerçek katmanlara bağlı testler katman yoksa
atlanır (data/uygulama/ git dışıdır). pytest'in kendi tmp_path klasörü yalnızca uydurma veri içindir."""
import csv
import io
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

import h3
import numpy as np
import pandas as pd
import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
from app import harita, sorgu  # noqa: E402

bb = sorgu.bb

GERCEK = (KOK / "data/uygulama/istanbul/bolge_market_meta.json").is_file() and (KOK / "models/geriye_test_market_tek_istanbul.json").is_file()
gercek = pytest.mark.skipif(not GERCEK, reason="gerçek bölge katmanları yok (git dışı)")
DORT = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
YASAK_KOKLER = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")

ADLAR = ["a", "b", "rakip"]
ISARET = ["+", "+", "-"]
W0 = np.array([0.5, 0.3, 0.2])
ILCE = {"TUR000001": {"ad": "Aaa", "ad_ascii": "Aaa", "kapsama_orani": 1.0, "durum": "tam"},
        "TUR000002": {"ad": "Bbb", "ad_ascii": "Bbb", "kapsama_orani": 0.4, "durum": "kismi"},
        "TUR000003": {"ad": "Ccc", "ad_ascii": "Ccc", "kapsama_orani": 0.0, "durum": "yok"},
        "TUR000004": {"ad": "Ddd", "ad_ascii": "Ddd", "kapsama_orani": 0.8, "durum": "kismi"}}
# bölge no, hücre sayısı, ilçe (Ddd'nin bölgeleri 4 hücreden az: sıralanan bölgesi yok)
PLAN = [(i, n, "TUR000001" if i < 6 else "TUR000002") for i, n in enumerate([7, 7, 5, 4, 7, 6, 4, 7, 6, 5])] + [(10, 3, "TUR000004"), (11, 2, "TUR000004")]


@pytest.fixture(autouse=True)
def _etken_sozlugu(monkeypatch):
    monkeypatch.setitem(bb.ETKEN_AD, "a", "birinci uydurma etken")
    monkeypatch.setitem(bb.ETKEN_AD, "b", "ikinci uydurma etken")
    sorgu._yukle.cache_clear()


# ---------------------------------------------------------------- uydurma kök
def _gy(girdiler, esik=0.4):
    """girdiler: {anahtar: (spearman, {çizgi: fark_yorumu})} -> geriye test sonuç dosyası (yalnızca kullanılan alanlar)."""
    endeks = {}
    for anahtar, (sp, cizgiler) in girdiler.items():
        endeks[anahtar] = {"spearman": sp, "aralik": {"alt": sp - 0.1, "ust": sp + 0.1}, "karar": "geçti" if sp >= esik else "geçmedi",
                           "temel_cizgi": {c: {"fark_yorumu": y} for c, y in cizgiler.items()}}
    return {"meta": {"esik": esik}, "yaya_akisi": {"endeks": endeks}}


def _yaz_json(yol, d):
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def _uydurma_kok(tmp_path, turler=("market", "kafe_restoran"), gy=None, sehir="deneme", rakip_sifir=False):
    rng = np.random.default_rng(3)
    sat = []
    for no, n, ilce in PLAN:
        ust = h3.latlng_to_cell(41.0 + 0.03 * no, 29.0, 8)
        for c in sorted(h3.cell_to_children(ust, 9))[:n]:
            sat.append({"h3": c, "ilce_pcode": ilce, "ham_rakip": 0.0 if rakip_sifir else float(rng.integers(0, 12))})
    hucre = pd.DataFrame(sat)
    B = rng.uniform(0, 1, size=(len(hucre), 3))
    ilce_tablo = []
    for t in turler:
        rakip = t in ("market", "spor_salonu")
        s = bb.birlestir(hucre if rakip else hucre.drop(columns="ham_rakip"), B, W0, ADLAR, ISARET, ILCE, n_deneme=40, seed=7,
                         aralik=(0.8, 1.2), rakip_var=rakip)
        kat = s["katman"]
        d = tmp_path / "data/uygulama" / sehir
        d.mkdir(parents=True, exist_ok=True)
        kat.to_parquet(d / f"bolge_{t}.parquet", index=False)
        np.save(d / f"bolge_{t}_deneme.npy", s["deneme"])
        ilce_tablo = [{"pcode": p, "ad": b["ad"], "ad_ascii": b["ad_ascii"], "kapsama_orani": b["kapsama_orani"], "durum": b["durum"],
                       "bolge_sayisi": int((kat["ilce_pcode"] == p).sum()), "siralanan_bolge_sayisi": int(((kat["ilce_pcode"] == p) & kat["siralandi"]).sum())}
                      for p, b in ILCE.items()]
        meta = {"sehir": sehir, "is_turu": t, "deneme": 40, "seed": 7, "agirlik_araligi": [0.8, 1.2], "endeks_sha256": "ab" * 32,
                "bilesenler": [{"ad": a, "isaret": i, "agirlik": float(w), "sade_ad": bb.ETKEN_AD.get(a, a)} for a, i, w in zip(ADLAR, ISARET, W0)],
                "rakip_bileseni_var": rakip, "rakip_esikleri": bb.rakip_esikleri(kat) if rakip else None, "ilceler": ilce_tablo,
                "rakip_notu": ({"veri_surumu": "uydurma-1", "metin": "Uydurma rakip notu: 0, çevrede market olmadığı anlamına gelmez."}
                               if t == "market" else None)}
        _yaz_json(d / f"bolge_{t}_meta.json", meta)
    if gy is None:
        gy = _gy({"market_tek": (0.1, {"nufus_10dk": "temel çizgiden düşük", "poi_10dk": "temel çizgiden düşük"}),
                  "kafe_restoran": (0.3, {"nufus_10dk": "ayırt edilemiyor", "poi_10dk": "ayırt edilemiyor"})})
    _yaz_json(tmp_path / f"models/geriye_test_market_tek_{sehir}.json", gy)
    return tmp_path


# ---------------------------------------------------------------- kalite etiketi
@gercek
def test_kalite_gercek_dosyalarla_market_zayif_digerleri_sinirli():
    k = {t: sorgu.kalite_etiketi(t) for t in DORT}
    assert k["market"]["duzey"] == "Zayıf"
    assert all(k[t]["duzey"] == "Sınırlı" for t in DORT[1:])
    assert k["market"]["renk"] != k["kafe_restoran"]["renk"]
    assert "yalnızca nüfus ve yalnızca toplam mekân (POI) sayısı" in k["market"]["metin"] and "altında kaldı" in k["market"]["metin"]
    assert "ayırt edilemedi" in k["kafe_restoran"]["metin"]
    # Spearman değeri ve aralığı bütün iş türlerinde etiketin yanında (karar 48)
    for t in DORT:
        assert any("Spearman" in s for s in k[t]["ek_satirlar"]), t
    assert any("0,0797" in s for s in k["market"]["ek_satirlar"])
    assert k["market"]["metin"].startswith("Yalnızca endeks.")
    # merkezilik çizgisi yalnızca bilgi ve "sonradan eklenen bilgi amaçlı karşılaştırma"
    assert any("sonradan eklenen bilgi amaçlı karşılaştırma" in s and "yaya sonuçları bilindikten sonra hesaplandı" in s
               for s in k["market"]["ek_satirlar"])
    # Market ek satırı ve yalnızca Market'te
    assert any("Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi." in s for s in k["market"]["ek_satirlar"])
    assert not any("Yerleşim modeli" in s for t in DORT[1:] for s in k[t]["ek_satirlar"])


@gercek
def test_kalite_market_eski_bicim_anahtarlari_okunmaz():
    assert sorgu.kalite_anahtari("market") == "market_tek"
    g = json.loads((KOK / "models/geriye_test_market_tek_istanbul.json").read_text(encoding="utf-8"))
    assert "market_indirim" in g["yaya_akisi"]["endeks"]          # eski anahtarlar dosyada var ama kullanılmıyor
    assert sorgu.kalite_etiketi("market")["anahtar"] == "market_tek"


def test_kalite_dort_duzey_uydurma_dosya(tmp_path):
    D, Y, A = "temel çizgiden düşük", "temel çizgiden yüksek", "ayırt edilemiyor"
    gy = _gy({"market_tek": (0.1, {"nufus_10dk": D, "poi_10dk": A}),
              "kafe_restoran": (0.3, {"nufus_10dk": A, "poi_10dk": Y}),
              "ticari_ofis": (0.5, {"nufus_10dk": Y, "poi_10dk": Y}),
              "yazilim_ofisi": (0.3, {"nufus_10dk": Y, "poi_10dk": Y})})
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", gy)
    k = {t: sorgu.kalite_etiketi(t, "x", tmp_path) for t in DORT + ("spor_salonu",)}
    assert k["market"]["duzey"] == "Zayıf" and "yalnızca nüfus." in k["market"]["metin"] and "POI" not in k["market"]["metin"]
    assert k["kafe_restoran"]["duzey"] == "Sınırlı" and "yalnızca nüfus." in k["kafe_restoran"]["metin"] and "POI" not in k["kafe_restoran"]["metin"]
    assert k["ticari_ofis"]["duzey"] == "Orta" and "0,4 eşiğini geçmedi" not in k["ticari_ofis"]["metin"]      # Spearman 0,5 >= 0,4
    assert k["yazilim_ofisi"]["duzey"] == "Orta" and "0,4 eşiğini geçmedi" in k["yazilim_ofisi"]["metin"]      # Spearman 0,3 < 0,4: ek zorunlu
    assert k["spor_salonu"]["duzey"] == "Henüz sınanmadı" and "testine girmedi" in k["spor_salonu"]["metin"]
    assert {k[t]["renk"] for t in k} == {"kirmizi", "turuncu", "yesil", "gri"}


def test_kalite_dosya_degisince_etiket_degisir(tmp_path):
    yol = tmp_path / "models/geriye_test_market_tek_x.json"
    _yaz_json(yol, _gy({"kafe_restoran": (0.3, {"nufus_10dk": "ayırt edilemiyor"})}))
    assert sorgu.kalite_etiketi("kafe_restoran", "x", tmp_path)["duzey"] == "Sınırlı"
    _yaz_json(yol, _gy({"kafe_restoran": (0.3, {"nufus_10dk": "temel çizgiden düşük"})}))
    assert sorgu.kalite_etiketi("kafe_restoran", "x", tmp_path)["duzey"] == "Zayıf"


def test_kalite_taninmayan_deger_ve_eksik_dosya_acik_hata(tmp_path):
    with pytest.raises(sorgu.KaliteHatasi):
        sorgu.kalite_etiketi("market", "x", tmp_path)                    # sonuç dosyası yok
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"market_tek": (0.1, {"nufus_10dk": "yapılamadı"})}))
    with pytest.raises(sorgu.KaliteHatasi, match="tanınmayan"):
        sorgu.kalite_etiketi("market", "x", tmp_path)
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"market_tek": (0.1, {})}))
    with pytest.raises(sorgu.KaliteHatasi):
        sorgu.kalite_etiketi("market", "x", tmp_path)
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", {"meta": {}, "yaya_akisi": {}})
    with pytest.raises(sorgu.KaliteHatasi):
        sorgu.kalite_etiketi("market", "x", tmp_path)


def test_kalite_kontrolu_zayif_ve_gecen(tmp_path):
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"market_tek": (0.1, {"nufus_10dk": "ayırt edilemiyor"})}))
    _yaz_json(tmp_path / "models/kalite_kontrol_spor_salonu_x.json", {"uygun": 37, "ornek": 50, "esik": 40})
    k = sorgu.kalite_etiketi("spor_salonu", "x", tmp_path)
    assert k["duzey"] == "Zayıf" and "40/50 eşiğini geçmedi (37/50)" in k["metin"]
    _yaz_json(tmp_path / "models/kalite_kontrol_spor_salonu_x.json", {"uygun": 44, "ornek": 50, "esik": 40})
    k = sorgu.kalite_etiketi("spor_salonu", "x", tmp_path)
    assert k["duzey"] == "Henüz sınanmadı" and any("44/50" in s for s in k["ek_satirlar"])
    _yaz_json(tmp_path / "models/kalite_kontrol_spor_salonu_x.json", {"uygun": "?"})
    with pytest.raises(sorgu.KaliteHatasi):
        sorgu.kalite_etiketi("spor_salonu", "x", tmp_path)


def test_market_yerlesim_ek_satiri_dosyadan(tmp_path):
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"market_tek": (0.1, {"nufus_10dk": "ayırt edilemiyor"})}))
    yol = tmp_path / "models/yerlesim_x_market.json"
    _yaz_json(yol, {"bootstrap": {"fark": {"ana_eksi_nufus": {"p2_5": -0.01, "p97_5": 0.02}}}})
    assert any("ayırt edilemedi" in s for s in sorgu.kalite_etiketi("market", "x", tmp_path)["ek_satirlar"])
    _yaz_json(yol, {"bootstrap": {"fark": {"ana_eksi_nufus": {"p2_5": 0.01, "p97_5": 0.02}}}})
    ek = sorgu.kalite_etiketi("market", "x", tmp_path)["ek_satirlar"]
    assert any("daha yüksek uyum" in s for s in ek) and not any("ayırt edilemedi" in s for s in ek)
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"kafe_restoran": (0.1, {"nufus_10dk": "ayırt edilemiyor"})}))
    assert not any("Yerleşim modeli" in s for s in sorgu.kalite_etiketi("kafe_restoran", "x", tmp_path)["ek_satirlar"])


# ---------------------------------------------------------------- gerçek katmanlar: üç madde, süzgeçli sıra, kapsam
@gercek
@pytest.mark.parametrize("t", DORT)
def test_ucmadde_her_sonucta(t):
    e = sorgu.sorgula("istanbul", t)
    assert len(e["kartlar"]) == 3 and not e["bos"]
    sorgu.ucmadde_denetle(e)
    for k in e["kartlar"]:
        assert re.fullmatch(r"Sıra \d+ \(ağırlıklar değişince \d+-\d+\)", k["sira_metni"]), k["sira_metni"]    # süzgeçsiz biçim
        assert k["aralik_notu"] == "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."
        assert k["kapsam"] and k["etkenler"] and len(k["etkenler"]) == 3
        assert k["sehir_sira_metni"] is None
    assert e["kalite"]["duzey"] in sorgu.DUZEYLER and e["agirlik_etiketi"].startswith("Varsayılan ağırlıklar")


@gercek
def test_ucmadde_biri_eksikse_sonuc_gosterilmez():
    import copy
    e = sorgu.sorgula("istanbul", "market")
    a = copy.deepcopy(e)
    a["kalite"] = {}
    with pytest.raises(sorgu.EksikMaddeHatasi, match="kalite"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["kartlar"][1]["sira_metni"] = "Sıra 2"
    with pytest.raises(sorgu.EksikMaddeHatasi, match="aralığı"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["kartlar"][0]["kapsam"] = []
    with pytest.raises(sorgu.EksikMaddeHatasi, match="kapsam"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["kapsam"] = []
    with pytest.raises(sorgu.EksikMaddeHatasi, match="kapsam"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["notlar"]["sinirlilik"] = a["notlar"]["sinirlilik"].replace("0,4", "0,5")
    with pytest.raises(sorgu.EksikMaddeHatasi, match="sınırlılık"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["kartlar"][0]["kapsam_uyarisi"] = True
    a["kartlar"][0]["kapsam"] = ["Şile: kısmi kapsam"]
    with pytest.raises(sorgu.EksikMaddeHatasi, match="oranını"):
        sorgu.ucmadde_denetle(a)


@gercek
def test_sile_suzgecli_sira_ve_sehir_sirasi_birlikte():
    e = sorgu.sorgula("istanbul", "market", ilce_adlari=["Şile"])
    k = e["kartlar"][0]
    assert k["sira_metni"] == "Sıra 1 (99 bölge içinde; ağırlıklar değişince 1-1)"
    assert k["sehir_sira_metni"].startswith("Şehir genelinde sıra 1.731 (2.600 bölge içinde;")
    assert e["filtre_var"] and e["kume_bolge_sayisi"] == 99


@gercek
def test_suzgecsiz_ve_suzgecli_metin_farki_ve_tolerans():
    e = sorgu.sorgula("istanbul", "market", rakip_toleransi="dusuk")        # yalnızca rakip süzgeci de süzgeçtir
    assert e["filtre_var"] and e["elenen_bolge_sayisi"] > 0
    assert all("bölge içinde" in k["sira_metni"] and k["sehir_sira_metni"] for k in e["kartlar"])
    assert str(e["elenen_bolge_sayisi"]).replace(".", "") in e["filtre_ozeti"].replace(".", "")
    e2 = sorgu.sorgula("istanbul", "market", rakip_toleransi="yuksek")
    assert not e2["filtre_var"] and e2["elenen_bolge_sayisi"] == 0
    e3 = sorgu.sorgula("istanbul", "kafe_restoran", rakip_toleransi="dusuk")  # rakip bileşeni yok: süzgeç uygulanmaz
    assert not e3["filtre_var"] and "uygulanmaz" in e3["filtre_ozeti"]
    e4 = sorgu.sorgula("istanbul", "market", rakip_toleransi="dusuk")
    assert "ortanca market mağazası sayısı" in e4["filtre_ozeti"]


@gercek
def test_kapsam_uyarisi_kismi_ve_tam():
    e = sorgu.sorgula("istanbul", "ticari_ofis", ilce_adlari=["Şile"])
    k = e["kartlar"][0]
    assert k["kapsam_uyarisi"] and "kısmi kapsam" in k["kapsam"][0] and "%29,5" in k["kapsam"][0]
    assert any("kısmi kapsam" in s for s in e["kapsam"])
    e = sorgu.sorgula("istanbul", "ticari_ofis", ilce_adlari=["Adalar"])
    assert not any(k["kapsam_uyarisi"] for k in e["kartlar"]) and "tam kapsanıyor" in e["kartlar"][0]["kapsam"][0]


@gercek
def test_hatali_girdi_kapsanmayan_ve_bilinmeyen_ilce():
    with pytest.raises(sorgu.UygulamaHatasi, match="seçilemez"):
        sorgu.sorgula("istanbul", "market", ilce_adlari=["Silivri"])
    with pytest.raises(sorgu.UygulamaHatasi, match="Bilinmeyen"):
        sorgu.sorgula("istanbul", "market", ilce_adlari=["Yokilce"])
    with pytest.raises(sorgu.UygulamaHatasi, match="seçilemez"):
        sorgu.sorgula("istanbul", "market", ilce_adlari=["Adalar", "Silivri"])
    with pytest.raises(bb.BolgeHatasi):
        sorgu.sorgula("istanbul", "market", rakip_toleransi="bilinmeyen")
    with pytest.raises(sorgu.UygulamaHatasi):
        sorgu.sorgula("istanbul", "olmayan_tur")                           # katmanı yok
    for t in DORT:
        _, _, meta = sorgu.katman_yukle("istanbul", t)
        sec, yok = sorgu.ilce_secenekleri(meta)
        assert "Silivri" in yok and "Silivri" not in [r["ad"] for r in sec]


@gercek
@pytest.mark.parametrize("t", DORT)
@pytest.mark.parametrize("ilceler,tol", [(None, "yuksek"), (["Şile"], "yuksek"), (["Esenyurt", "Pendik"], "orta"), (None, "dusuk")])
def test_en_iyi_uc_bolge_birlestir_sorgusuyla_birebir(t, ilceler, tol):
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol)
    kat, den, meta = bb.katman_oku("istanbul", t)
    pc = [bb.ilce_coz(meta["ilceler"], a) for a in ilceler] if ilceler else None
    s = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pc, rakip_toleransi=tol)
    assert [k["bolge"] for k in e["kartlar"]] == [b["bolge"] for b in s["bolgeler"]]
    assert [(k["sira"], k["sira_alt"], k["sira_ust"], k["skor"]) for k in e["kartlar"]] == [(b["sira"], b["sira_alt"], b["sira_ust"], b["skor"]) for b in s["bolgeler"]]
    if ilceler is None and tol == "yuksek":
        # bağımsız: hazır katmanın şehir sırasındaki ilk üç
        ilk3 = kat[kat["siralandi"]].sort_values("sira").head(3)["bolge"].tolist()
        assert [k["bolge"] for k in e["kartlar"]] == ilk3


@gercek
def test_rakip_market_sayisi_ve_diger_is_turleri_uygulanmaz():
    e = sorgu.sorgula("istanbul", "market", rakip_toleransi="dusuk")
    _, _, meta = sorgu.katman_yukle("istanbul", "market")
    assert e["rakip_notu"] == meta["rakip_notu"]["metin"] and "75 kayıt" in e["rakip_notu"] and "3.593" in e["rakip_notu"]
    assert all(k["rakip_metni"].startswith("Rakip: veri kaynağında kayıtlı") for k in e["kartlar"])
    for t in DORT[1:]:
        e = sorgu.sorgula("istanbul", t)
        assert e["rakip_notu"] is None
        assert all(k["rakip_metni"] == "Rakip: uygulanmaz" for k in e["kartlar"])


@gercek
def test_sehir_ve_is_turu_listesi_katmanlardan():
    assert sorgu.sehir_listesi() == [("istanbul", "İstanbul")]
    # ilk dördü sabit sırada; spor salonu katmanı (6.2b) eklenirse kod değişmeden beşinci olarak girer
    assert sorgu.is_turu_listesi("istanbul")[:4] == [("market", "Market"), ("kafe_restoran", "Kafe-restoran"), ("ticari_ofis", "Ticari ofis"),
                                                      ("yazilim_ofisi", "Yazılım ofisi")]


# ---------------------------------------------------------------- uydurma kökle uçtan uca
def test_uydurma_kok_sorgu_kapsam_bos_sonuc_ve_rakip_sifir(tmp_path):
    kok = _uydurma_kok(tmp_path, rakip_sifir=True)
    assert sorgu.sehir_listesi(kok) == [("deneme", "Deneme")]
    e = sorgu.sorgula("deneme", "market", kok=kok)
    assert not e["bos"] and len(e["kartlar"]) == 3
    assert all("veri kaynağında kayıtlı rakip yok" in k["rakip_metni"] for k in e["kartlar"])
    assert e["kalite"]["duzey"] == "Zayıf" and sorgu.sorgula("deneme", "kafe_restoran", kok=kok)["kalite"]["duzey"] == "Sınırlı"
    # kısmi kapsamlı ilçe: oranla uyarı; sıralanan bölgesi olmayan kısmi ilçe: boş sonuç ve açık mesaj
    b = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Bbb"], kok=kok)
    assert any(k["kapsam_uyarisi"] and "%40,0" in k["kapsam"][0] for k in b["kartlar"])
    bos = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Ddd"], kok=kok)
    assert bos["bos"] and bos["mesaj"] == "Seçilen ilçede sıralanan bölge yok." and bos["kartlar"] == []
    sorgu.ucmadde_denetle(bos)          # boş sonuçta da kalite etiketi ve zorunlu notlar bulunur
    assert bos["kalite"]["duzey"] == "Sınırlı"
    with pytest.raises(sorgu.UygulamaHatasi, match="seçilemez"):
        sorgu.sorgula("deneme", "market", ilce_adlari=["Ccc"], kok=kok)
    # uydurma rakip eşiği: tolerans süzgeci boş sonuç verebilir (hata değil)
    kat, den, meta = sorgu.katman_yukle("deneme", "market", kok)
    assert meta["rakip_esikleri"]["dusuk"] == 0.0
    assert sorgu.sorgula("deneme", "market", rakip_toleransi="dusuk", kok=kok)["elenen_bolge_sayisi"] == 0


def test_yeni_katman_kod_degismeden_listeye_girer(tmp_path):
    kok = _uydurma_kok(tmp_path, turler=("market", "kafe_restoran", "spor_salonu"))
    assert [t for t, _ in sorgu.is_turu_listesi("deneme", kok)] == ["market", "kafe_restoran", "spor_salonu"]
    assert dict(sorgu.is_turu_listesi("deneme", kok))["spor_salonu"] == "Spor salonu"
    e = sorgu.sorgula("deneme", "spor_salonu", kok=kok)                # sonuç dosyasında anahtarı yok
    assert e["kalite"]["duzey"] == "Henüz sınanmadı" and len(e["kartlar"]) == 3
    # eksik dosyası olan katman listeye girmez
    (kok / "data/uygulama/deneme/bolge_spor_salonu_deneme.npy").unlink()
    assert "spor_salonu" not in dict(sorgu.is_turu_listesi("deneme", kok))


# ---------------------------------------------------------------- yasak ifadeler, CSV, KML
def test_yasak_bul_turkce_buyuk_kucuk_ve_dogrulanmamis_izinli():
    assert sorgu.yasak_bul("DOĞRULANDI") == ["doğrulandı"]
    assert sorgu.yasak_bul("Güvenilir") == ["güven"] and sorgu.yasak_bul("GÜVEN aralığı") == ["güven"]
    assert sorgu.yasak_bul("Olasılık") == ["olasılı"] and sorgu.yasak_bul("OLASILIK") == ["olasılı"]
    assert sorgu.yasak_bul("Doğruluk Yüzdesi") == ["doğruluk yüzdesi"] and sorgu.yasak_bul("Model Destekli") == ["model destekli"]
    assert sorgu.yasak_bul("doğrulanmamış bir ön eleme göstergesidir") == []
    assert sorgu.yasak_bul(sorgu.SINIRLILIK_NOTU) == []


def test_sinirlilik_notu_karar51_aynen():
    kararlar = (KOK / "tasks/kararlar-faz5.md").read_text(encoding="utf-8")
    bolum = kararlar[kararlar.index("51. **Sınırlılık notu güncellendi ve proje dışı yazma yasağı"):]
    satir = next(s for s in bolum.splitlines() if s.strip().startswith("> Kafe, ofis ve yazılım endeksleri"))
    assert sorgu.SINIRLILIK_NOTU == satir.strip()[2:]
    assert "doğrulanmamış" in sorgu.SINIRLILIK_NOTU
    assert sorgu.KARAR39_NOTU == ('Endeks göreli bir "ilgili insan yoğunluğu" göstergesidir; market yerleşim modeli yalnızca nüfusa göre '
                                  'sıralamadan ayırt edilememiştir.')                                  # karar 39
    assert "Kira ve bütçe bilgisi içermez" in sorgu.KIRA_BUTCE_NOTU


@gercek
@pytest.mark.parametrize("t", DORT)
@pytest.mark.parametrize("ilceler,tol", [(None, "yuksek"), (["Şile"], "yuksek"), (["Adalar", "Pendik"], "dusuk")])
def test_yasak_ifade_ekran_csv_kml_yok_ve_notlar_var(t, ilceler, tol):
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol)
    metin_ekran = sorgu.tum_metin(e)
    c, k = sorgu.csv_olustur(e), sorgu.kml_olustur(e)
    for ad, m in (("ekran", metin_ekran), ("csv", c), ("kml", k)):
        kucuk = m.replace("İ", "i").replace("I", "ı").lower()
        assert not [x for x in YASAK_KOKLER if x in kucuk], (ad, [x for x in YASAK_KOKLER if x in kucuk])
        assert not re.search(r"\bciro\b|siyasi|\bparti\b", kucuk), ad
        assert sorgu.SINIRLILIK_NOTU in m or ad == "kml"
        assert "Kira ve bütçe bilgisi içermez" in m
        assert "Varsayılan ağırlıklar" in m
        assert e["kalite"]["metin"] in m or ad == "ekran"
    # KML belge açıklaması da aynı notları taşır
    belge = ET.fromstring(k).find("{http://www.opengis.net/kml/2.2}Document").find("{http://www.opengis.net/kml/2.2}description").text
    assert sorgu.SINIRLILIK_NOTU in belge and e["kalite"]["metin"] in belge and sorgu.ARALIK_NOTU in belge and "Veri sürümü" in belge
    assert "OpenStreetMap" in metin_ekran and "© OpenStreetMap contributors" in belge


@gercek
def test_csv_ve_kml_yapisi():
    e = sorgu.sorgula("istanbul", "market", ilce_adlari=["Şile"])
    c = sorgu.csv_olustur(e)
    ust = [s for s in c.splitlines() if s.startswith("# ")]
    assert any("İş türü kalite etiketi: Zayıf" in s for s in ust) and any(sorgu.SINIRLILIK_NOTU in s for s in ust)
    assert any("Veri sürümü" in s and "2026-11-18.0" in s for s in ust) and any("WP00839" in s for s in ust)
    df = pd.read_csv(io.StringIO(c), comment="#")
    assert len(df) == 3 and df["suzgec_ici_sira"].tolist() == [1, 2, 3]
    assert {"suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi", "sehir_sira", "sehir_sira_alt",
            "sehir_sira_ust", "sehir_bolge_sayisi", "ilce", "kapsam"} <= set(df.columns)
    assert df.loc[0, ["suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi"]].tolist() == [1, 1, 1, 99]
    assert df.loc[0, "sehir_sira"] == 1731 and df.loc[0, "sehir_bolge_sayisi"] == 2600 and df.loc[0, "sehir_sira_alt"] < 1731 < df.loc[0, "sehir_sira_ust"]
    assert any("Yüzde ya da başarı puanı değildir" in s for s in ust)
    # süzgeçsiz sorguda da şehir sütunları dolu
    d0 = pd.read_csv(io.StringIO(sorgu.csv_olustur(sorgu.sorgula("istanbul", "market"))), comment="#")
    assert d0[["sehir_sira", "sehir_sira_alt", "sehir_sira_ust", "sehir_bolge_sayisi", "suzgec_ici_bolge_sayisi"]].notna().all().all()
    assert (d0["sehir_sira"] == d0["suzgec_ici_sira"]).all() and (d0["sehir_bolge_sayisi"] == 2600).all()
    assert "ad" not in df.columns and "isletme" not in "".join(df.columns)
    kml = ET.fromstring(sorgu.kml_olustur(e))
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    pm = kml.findall(".//k:Placemark", ns)
    assert len(pm) == 3
    for p in pm:
        koord = p.find(".//k:coordinates", ns).text.split()
        assert len(koord) == 7 and koord[0] == koord[-1]                                   # kapalı altıgen halka
        assert "ağırlıklar değişince" in p.find("k:description", ns).text
    # CSV'yi csv modülü de okur (tırnaklama sağlam)
    satirlar = list(csv.reader(io.StringIO("\n".join(s for s in c.splitlines() if not s.startswith("# ")))))
    assert len(satirlar) == 4 and len(set(len(s) for s in satirlar)) == 1


def test_harita_osm_atfi_ve_uc_altigen(tmp_path):
    kok = _uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", kok=kok)
    m = harita.harita_olustur(e["kartlar"])
    html = m.get_root().render()
    assert harita.OSM_ATFI == "© OpenStreetMap contributors" and "\\u00a9 OpenStreetMap contributors" in html   # JSON kaçışlı atıf
    assert html.count("L.polygon(") == 3
    with pytest.raises(ValueError):
        harita.harita_olustur([])


# ---------------------------------------------------------------- kullanım kaydı
def test_kullanim_kaydi_yalnizca_yerel_ve_kisisel_bilgisiz(tmp_path):
    import datetime
    kok = _uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", ilce_adlari=["Aaa"], kok=kok)
    yol = sorgu.kullanim_kaydet(e, kok, simdi=datetime.datetime(2026, 12, 19, 10, 0, 5))
    assert yol.parent == kok / "data/uygulama/kullanim" and yol.name == "kullanim_2026-12.jsonl"
    sorgu.kullanim_kaydet(e, kok, simdi=datetime.datetime(2026, 12, 20, 9, 0, 0))
    satirlar = [json.loads(s) for s in yol.read_text(encoding="utf-8").splitlines()]
    assert len(satirlar) == 2
    r = satirlar[0]
    assert set(r) == {"tarih", "sehir", "is_turu", "ilce_suzgeci", "rakip_toleransi", "donen_bolgeler"}
    assert r["tarih"] == "2026-12-19 10:00:05" and r["is_turu"] == "market" and r["ilce_suzgeci"] == ["Aaa"]
    assert [b["sira"] for b in r["donen_bolgeler"]] == [1, 2, 3] and [b["bolge"] for b in r["donen_bolgeler"]] == [k["bolge"] for k in e["kartlar"]]
    # git dışı: data/uygulama/ .gitignore'da
    gi = (KOK / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "data/uygulama/" in [s.strip() for s in gi]


def test_uygulama_dosyalari_hesap_yapmaz_ve_egitim_yok():
    """Uygulama katmanı yalnızca okur: eğitim, ağ ve veri indirme kütüphaneleri içe aktarılmaz; firma ve ham veri klasörlerine dokunulmaz."""
    for ad in ("sorgu.py", "harita.py", "uygulama.py"):
        kaynak = (KOK / "app" / ad).read_text(encoding="utf-8")
        assert not re.search(r"^\s*(import|from)\s+(sklearn|lightgbm|requests|urllib|overturemaps|ee|rasterio|scipy)\b", kaynak, re.M), ad
        for yasak in ("data/firma", "data/ham", "data/islenmis"):
            assert yasak not in kaynak, (ad, yasak)


def test_ornek_rapor_yasak_ifade_ve_kimlik_yok():
    yol = KOK / "reports/uygulama-ornekleri.md"
    if not yol.is_file():
        pytest.skip("örnek raporu yok")
    m = yol.read_text(encoding="utf-8")
    assert sorgu.yasak_bul(m) == [] and sorgu.SINIRLILIK_NOTU in m
    assert not re.search(r"\b8[0-9a-f]{14}\b", m)                 # H3 bölge kimliği yok
    assert not re.search(r"\bciro\b|siyasi", m.lower())
    assert m.count("### ") == 12 and "İş türü kalite etiketi: Zayıf" in m and "İş türü kalite etiketi: Sınırlı" in m
    assert "Örnek 4: Spor salonu" in m and sorgu.BASLATMA_KOMUTU in m and "Spearman 0,939" in m


# ---------------------------------------------------------------- yön (işaret), sade metin, atıflar, çalıştırma denetimi
def test_yon_adi_sozlukten_ve_taninmayan_isaret_hata():
    assert [sorgu.yon_adi(x) for x in ("+", "-", "kumelesme")] == ["yüksek", "düşük", "yüksek"]
    assert sorgu.yon_adi("kumelesme") == bb.YON_AD["kumelesme"]
    for kotu in ("?", "", None, "++"):
        with pytest.raises(sorgu.UygulamaHatasi, match="tanınmayan profil işareti"):
            sorgu.yon_adi(kotu)


@gercek
@pytest.mark.parametrize("t", DORT)
def test_agirlik_ve_etken_yonu_profildeki_isaretle_ayni(t):
    e = sorgu.sorgula("istanbul", t)
    _, _, meta = sorgu.katman_yukle("istanbul", t)
    isaret = {b["ad"]: b["isaret"] for b in meta["bilesenler"]}
    assert [a["bilesen"] for a in e["agirliklar"]] == [b["ad"] for b in meta["bilesenler"]]
    for a in e["agirliklar"]:
        assert a["yon_metni"] == f"{bb.YON_AD[isaret[a['bilesen']]]} olması skoru artırır"
    for k in e["kartlar"]:
        for satir, ay in zip(k["etkenler"], k["etken_ayrinti"]):
            assert satir.endswith(f"Genel olarak {bb.YON_AD[isaret[ay['bilesen']]]} olması skoru artırır.")
            assert f"bu bölgede düzeyi {ay['seviye']}." in satir and "(yüksek olması" not in satir      # düzey ve yön ayrı cümleler
    if t != "market":
        assert any(b["isaret"] == "kumelesme" for b in meta["bilesenler"])
        assert all(a["yon"] == "yüksek" for a in e["agirliklar"] if isaret[a["bilesen"]] == "kumelesme")


def test_taninmayan_isaret_ekranda_acik_hata(tmp_path):
    kok = _uydurma_kok(tmp_path)
    yol = kok / "data/uygulama/deneme/bolge_kafe_restoran_meta.json"
    m = json.loads(yol.read_text(encoding="utf-8"))
    m["bilesenler"][0]["isaret"] = "?"
    yol.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
    sorgu._yukle.cache_clear()
    with pytest.raises(sorgu.UygulamaHatasi, match="tanınmayan profil işareti"):
        sorgu.sorgula("deneme", "kafe_restoran", kok=kok)


@gercek
def test_skor_notu_terimler_ve_veri_kaynaklari_ekranda_csv_kml():
    e = sorgu.sorgula("istanbul", "kafe_restoran")
    for k in e["kartlar"]:
        assert k["skor_metni"].endswith("Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.")
    kml = sorgu.kml_olustur(e)
    assert kml.count("Yüzde ya da başarı puanı değildir") >= 4                    # üç bölge açıklaması + belge notu
    terimler = "\n".join(e["terimler"])
    for sozcuk in ("Aday hücre:", "Spearman katsayısı:", "Huff yöntemi:", "Tohum:", "Temel çizgi:", "Düzey"):
        assert sozcuk in terimler
    m = sorgu.csv_olustur(e)
    assert "Aday hücre:" in m and "Tohum:" in m
    assert " seed " not in sorgu.tum_metin(e)
    n = e["notlar"]
    assert "VIIRS gece ışığı Annual VNL V2.2 (2025)" in n["veri_surumu"] and "HDX COD-AB v01 (2022-01-01)" in n["veri_surumu"]
    atif = "\n".join(n["atif"])
    assert "HDX" in atif and "COD-AB" in atif and "OCHA" in atif and "Harita Genel Komutanlığı" in atif and "belirsiz" in atif and "Other" in atif
    kunye = (KOK / "data/KUNYE.md").read_text(encoding="utf-8")
    for parca in ("ANNUAL_V22", "V2.2 (2023, 2025)", "COD-AB", "Harita Genel Komutanlığı", "OCHA", "valid_on 2022-01-01", "Lisans belirsiz", "Other"):
        assert parca in kunye, parca
    assert "VIIRS ANNUAL_V22 2025" in kunye                                   # endekste kullanılan gece ışığı yılı
    assert sorgu.yasak_bul(m + kml + sorgu.tum_metin(e)) == []


def test_huff_sade_ad_ve_terimler():
    assert "Huff" in sorgu.GOSTERIM_AD["cekim"] and "yöntemi" in sorgu.GOSTERIM_AD["cekim"]
    assert "Spearman" in "\n".join(sorgu.TERIMLER) and "Aday hücre" in sorgu.TERIMLER[0]


def test_sunucu_uyarilari():
    assert sorgu.sunucu_uyarilari("localhost", False) == []
    assert sorgu.sunucu_uyarilari("127.0.0.1", False) == []
    u = sorgu.sunucu_uyarilari(None, True)
    assert len(u) == 2 and "proje klasöründen" in u[0] and sorgu.BASLATMA_KOMUTU in u[0] and "istatistiği" in u[1]
    assert len(sorgu.sunucu_uyarilari("0.0.0.0", False)) == 1


def test_streamlit_ayari_yalnizca_proje_kokunden_okunur(tmp_path):
    """Kanıt: .streamlit/config.toml çalışma klasörüne bağlı. Proje kökünde adres localhost; başka klasörde değil."""
    import subprocess
    kod = "import streamlit as st; print(st.get_option('server.address'), st.get_option('browser.gatherUsageStats'))"
    kok = subprocess.run([sys.executable, "-I", "-c", kod], cwd=KOK, capture_output=True, text=True, timeout=120).stdout.split()
    assert kok == ["localhost", "False"]
    baska = subprocess.run([sys.executable, "-I", "-c", kod], cwd=tmp_path, capture_output=True, text=True, timeout=120).stdout.split()
    assert baska[0] != "localhost"


# ---------------------------------------------------------------- spor salonu (karar 53-55): vekil etiketli kalite kontrolü, notlar, rakip metni
SPOR_KONTROL = {"is_turu": "spor_salonu", "sehir": "deneme", "ornek": 50, "esik": 40, "uygun": None, "uygun_en_cok": 37, "uygun_degil": 13,
                "etiketlenmeyen": 37, "gecti": False, "etiket_kaynagi": "kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı"}


def _spor_kok(tmp_path, kontrol=None, yakinlik=0.9388305814685874):
    kok = _uydurma_kok(tmp_path, turler=("market", "spor_salonu"))
    if kontrol is not False:
        _yaz_json(kok / "models/kalite_kontrol_spor_salonu_deneme.json", kontrol or SPOR_KONTROL)
    if yakinlik is not None:
        _yaz_json(kok / "models/endeks_ozet_spor_salonu_deneme.json", {"olcumler": {"yalniz_nufus_10dk": {"spearman": yakinlik}}})
    return kok


def test_kalite_kontrolu_uygun_null_ust_sinir_ve_vekil_kaynak(tmp_path):
    kok = _spor_kok(tmp_path)
    k = sorgu.kalite_etiketi("spor_salonu", "deneme", kok)
    assert k["duzey"] == "Zayıf" and k["renk"] == "kirmizi"
    assert k["metin"] == "Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde 40/50 eşiğini geçmedi (en çok 37/50)."
    assert "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı." in k["ek_satirlar"]
    assert "Bu kontrol bir makullük testidir; sonuç ileride insan kontrolüyle değişebilir." in k["ek_satirlar"]
    assert "Yaya akışı testi: henüz sınanmadı." in k["ek_satirlar"] and k["spearman"] is None
    # etiket kaynağı dosyadan okunur: değişirse metin değişir; yoksa satır çıkmaz
    d = dict(SPOR_KONTROL, etiket_kaynagi="başka bir kaynak")
    _yaz_json(kok / "models/kalite_kontrol_spor_salonu_deneme.json", d)
    assert "Başka bir kaynak." in sorgu.kalite_etiketi("spor_salonu", "deneme", kok)["ek_satirlar"]
    d.pop("etiket_kaynagi")
    _yaz_json(kok / "models/kalite_kontrol_spor_salonu_deneme.json", d)
    assert not any("vekil" in x for x in sorgu.kalite_etiketi("spor_salonu", "deneme", kok)["ek_satirlar"])


def test_kalite_kontrolu_belirsiz_sonuc_acik_hata(tmp_path):
    kok = _spor_kok(tmp_path)
    yol = kok / "models/kalite_kontrol_spor_salonu_deneme.json"
    for kotu in (dict(SPOR_KONTROL, uygun_en_cok=40), dict(SPOR_KONTROL, uygun_en_cok=45), dict(SPOR_KONTROL, gecti=True),
                 {k: v for k, v in SPOR_KONTROL.items() if k != "uygun_en_cok"}, dict(SPOR_KONTROL, esik="x")):
        _yaz_json(yol, kotu)
        with pytest.raises(sorgu.KaliteHatasi):
            sorgu.kalite_etiketi("spor_salonu", "deneme", kok)
    _yaz_json(yol, dict(SPOR_KONTROL, uygun_en_cok=39))                      # eşiğin altındaki üst sınır: geçmedi kesin
    assert sorgu.kalite_etiketi("spor_salonu", "deneme", kok)["metin"].endswith("(en çok 39/50).")
    _yaz_json(yol, dict(SPOR_KONTROL, uygun=44, uygun_en_cok=None, gecti=True))   # tam sonuç eşiği geçer: etiket "Henüz sınanmadı"
    assert sorgu.kalite_etiketi("spor_salonu", "deneme", kok)["duzey"] == "Henüz sınanmadı"
    _yaz_json(yol, dict(SPOR_KONTROL, uygun=37, uygun_en_cok=None))
    assert sorgu.kalite_etiketi("spor_salonu", "deneme", kok)["metin"].endswith("(37/50).")


def test_spor_salonu_ekrani_notlar_rakip_metni_ve_disa_aktarim(tmp_path):
    kok = _spor_kok(tmp_path)
    e = sorgu.sorgula("deneme", "spor_salonu", kok=kok)
    assert e["kalite"]["duzey"] == "Zayıf" and len(e["kartlar"]) == 3
    # kart notu: değer dosyadan, Spearman tek sade cümleyle açıklanır
    assert e["ozel_notlar"][0] == "Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939)."
    assert "1'e yakınsa iki sıralama neredeyse aynıdır" in e["ozel_notlar"][1]
    assert all(k["ozel_notlar"] == e["ozel_notlar"] for k in e["kartlar"])
    # karar 51 notu aynen; yanında ek cümle
    assert e["notlar"]["sinirlilik"] == sorgu.SINIRLILIK_NOTU and e["notlar"]["sinirlilik_ek"] == "Spor salonu bu teste girmedi."
    # rakip: "spor salonu" der; market ve BİM notu çıkmaz
    assert e["rakip_notu"] is None
    kart_metni = "\n".join(sum(([k["rakip_metni"], *k["etkenler"]] for k in e["kartlar"]), []) + [a["ad"] for a in e["agirliklar"]] + [e["filtre_ozeti"]])
    assert "market" not in kart_metni.lower() and "mağaza" not in kart_metni.lower() and "BİM" not in kart_metni
    assert all(k["rakip_metni"].startswith("Rakip: veri kaynağında kayıtlı") and "spor salonu" in k["rakip_metni"] or "rakip yok" in k["rakip_metni"]
               for k in e["kartlar"])
    assert "çevredeki spor salonu sayısı" in [a["ad"] for a in e["agirliklar"]]
    d = sorgu.sorgula("deneme", "spor_salonu", rakip_toleransi="dusuk", kok=kok)       # rakip toleransı spor salonunda uygulanır
    assert d["rakip_bileseni_var"] and "ortanca spor salonu sayısı" in d["filtre_ozeti"] or d["elenen_bolge_sayisi"] == 0
    # CSV ve KML aynı notları taşır
    c, k = sorgu.csv_olustur(e), sorgu.kml_olustur(e)
    for m in (c, k):
        for parca in ("Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).", "Spor salonu bu teste girmedi.", "Yaya akışı testi: henüz sınanmadı.",
                      "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı.", "makullük testidir", "(en çok 37/50)", sorgu.SINIRLILIK_NOTU):
            assert parca in m, parca
        assert sorgu.yasak_bul(m) == []
    assert sorgu.yasak_bul(sorgu.tum_metin(e)) == []
    # değer elle yazılmaz: dosya değişince not değişir; dosya yoksa not çıkmaz; 0,9'un altında "çok yakın" denmez
    _yaz_json(kok / "models/endeks_ozet_spor_salonu_deneme.json", {"olcumler": {"yalniz_nufus_10dk": {"spearman": 0.5123}}})
    assert sorgu.sorgula("deneme", "spor_salonu", kok=kok)["ozel_notlar"][0] == "Bu endeksin yalnızca nüfusa göre sıralamayla benzerliği: Spearman 0,512."
    (kok / "models/endeks_ozet_spor_salonu_deneme.json").unlink()
    _yaz_json(kok / "models/endeks_ek_olcum_spor_salonu_deneme.json", {"yalniz_nufus_10dk": {"spearman": 0.95}})
    assert "(Spearman 0,950)" in sorgu.sorgula("deneme", "spor_salonu", kok=kok)["ozel_notlar"][0]
    (kok / "models/endeks_ek_olcum_spor_salonu_deneme.json").unlink()
    assert sorgu.sorgula("deneme", "spor_salonu", kok=kok)["ozel_notlar"] == []


def test_market_ekraninda_spor_salonu_notlari_ve_ek_cumle_cikmaz(tmp_path):
    kok = _spor_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", kok=kok)
    assert e["ozel_notlar"] == [] and e["notlar"]["sinirlilik_ek"] is None
    assert e["rakip_notu"] and "Uydurma rakip notu" in e["rakip_notu"]            # market notu yalnızca markette
    assert any("market mağazası" in k["rakip_metni"] or "rakip yok" in k["rakip_metni"] for k in e["kartlar"])


def test_testi_olmayan_is_turunde_ek_cumle_zorunlu(tmp_path):
    import copy
    kok = _spor_kok(tmp_path)
    e = sorgu.sorgula("deneme", "spor_salonu", kok=kok)
    a = copy.deepcopy(e)
    a["notlar"]["sinirlilik_ek"] = None
    with pytest.raises(sorgu.EksikMaddeHatasi, match="bu teste girmedi"):
        sorgu.ucmadde_denetle(a)


SPOR_VAR = (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file() and (KOK / "models/kalite_kontrol_spor_salonu_istanbul.json").is_file()


@pytest.mark.skipif(not (GERCEK and SPOR_VAR), reason="gerçek spor salonu katmanı yok")
@pytest.mark.parametrize("ilceler,tol", [(None, "yuksek"), (["Şile"], "yuksek"), (None, "dusuk")])
def test_gercek_spor_salonu_zayif_notlar_ve_bolge_birlestir_ayni(ilceler, tol):
    e = sorgu.sorgula("istanbul", "spor_salonu", ilce_adlari=ilceler, rakip_toleransi=tol)
    assert e["kalite"]["duzey"] == "Zayıf" and e["kalite"]["metin"].endswith("(en çok 37/50).")
    assert e["ozel_notlar"][0] == "Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939)."
    assert e["notlar"]["sinirlilik_ek"] == "Spor salonu bu teste girmedi." and e["notlar"]["sinirlilik"] == sorgu.SINIRLILIK_NOTU
    assert e["rakip_notu"] is None and all("spor salonu" in k["rakip_metni"] or "rakip yok" in k["rakip_metni"] for k in e["kartlar"])
    kat, den, meta = bb.katman_oku("istanbul", "spor_salonu")
    pc = [bb.ilce_coz(meta["ilceler"], a) for a in ilceler] if ilceler else None
    s = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pc, rakip_toleransi=tol)
    assert [k["bolge"] for k in e["kartlar"]] == [b["bolge"] for b in s["bolgeler"]]
    isaret = {b["ad"]: b["isaret"] for b in meta["bilesenler"]}
    assert all(a["yon_metni"] == f"{bb.YON_AD[isaret[a['bilesen']]]} olması skoru artırır" for a in e["agirliklar"])
    metin = sorgu.tum_metin(e) + sorgu.csv_olustur(e) + sorgu.kml_olustur(e)
    assert sorgu.yasak_bul(metin) == [] and "BİM" not in metin.replace(sorgu.SINIRLILIK_NOTU, "")
