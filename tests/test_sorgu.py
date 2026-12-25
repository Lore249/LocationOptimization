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
SPOR_EK = "Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir."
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
    monkeypatch.setitem(sorgu.GEREKCE_IFADE, "a", ("birinci etken az", "birinci etken orta", "birinci etken çok"))
    monkeypatch.setitem(sorgu.GEREKCE_IFADE, "b", ("ikinci etken az", "ikinci etken orta", "ikinci etken çok"))
    sorgu._yukle.cache_clear()


def csv_oku(c):
    """Ayrıntılı CSV (karar 63, ';' ayraçlı): (not metinleri, veri satırları). Notlar dosyanın başında tek hücreli '# ' satırlarıdır."""
    satirlar = list(csv.reader(io.StringIO(c), delimiter=";"))
    notlar = [r for r in satirlar if r and r[0].startswith("# ")]
    assert all(len(r) == 1 for r in notlar) and satirlar[:len(notlar)] == notlar
    return [r[0][2:] for r in notlar], satirlar[len(notlar):]


def csv_metni(c):
    """CSV'nin hücre içerikleri (tırnaklama çözülmüş); metin içerme denetimleri bunun üzerinde yapılır. Üç sayı sütunu noktalı ondalığa çevrilir:
    virgüllü koordinat ya da endeks, aranan metin sayılarıyla (ör. '0,939') rastlantıyla eşleşmesin; diğer bütün hücreler aynen kalır."""
    notlar, veri = csv_oku(c)
    sayi = [veri[0].index(a) for a in ("bolge_endeksi_0_100", "enlem", "boylam")]
    veri = [veri[0]] + [[h.replace(",", ".") if i in sayi else h for i, h in enumerate(r)] for r in veri[1:]]
    return "\n".join(notlar + [h for r in veri for h in r])


def csv_tablo(c):
    return pd.read_csv(io.StringIO(c[c.index("\nsuzgec_ici_sira;") + 1:]), sep=";", decimal=",")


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
    # sade açıklama ve başlık (6.2d); düzey yine dosyadan
    assert k["market"]["baslik"] == "Sonuçların sağlamlığı: Zayıf" and k["kafe_restoran"]["baslik"] == "Sonuçların sağlamlığı: Sınırlı"
    assert k["market"]["aciklama"] == ("Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada yalnızca nüfusa bakmak ya da yalnızca iş yeri "
                                       "sayısına bakmak kadar bile iyi sonuç vermedi. Sonuçlara çok temkinli bakın.")
    assert k["kafe_restoran"]["aciklama"] == "Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. Kaba bir ön eleme olarak kullanın."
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
    # sade açıklamalar: dört düzey ve iki ayrı Zayıf nedeni (temel çizgi / veri tanımı kontrolü) farklı cümle
    assert k["market"]["aciklama"] == ("Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada yalnızca nüfusa bakmak kadar bile iyi sonuç "
                                       "vermedi. Sonuçlara çok temkinli bakın.")
    assert k["kafe_restoran"]["aciklama"] == ("Bu sıralama, sınamada yalnızca nüfusa bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. "
                                              "Kaba bir ön eleme olarak kullanın.")
    assert k["ticari_ofis"]["aciklama"] == "Bu iş türünün sıralaması sınamada basit yöntemlerden daha iyi çıktı, ama kesin değildir."
    assert k["spor_salonu"]["aciklama"] == "Bu iş türü raylı sistem yolcu sayılarıyla henüz sınanmadı; sonuçlar yalnızca kaba bir ön elemedir."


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
    assert k["aciklama"] == "Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın 13'ü spor salonu değil gibi görünüyor. Sonuçlara çok temkinli bakın."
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
    for ilk in (10, 20):                                   # "Daha fazla bölge göster": aynı sorgunun ilk 10 ve 20'si
        e2 = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol, ilk=ilk)
        s2 = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pc, rakip_toleransi=tol, ilk=ilk)
        assert [k["bolge"] for k in e2["kartlar"]] == [b["bolge"] for b in s2["bolgeler"]] and len(e2["kartlar"]) == min(ilk, e2["kume_bolge_sayisi"])
        assert [(k["sira"], k["sira_alt"], k["sira_ust"]) for k in e2["kartlar"]] == [(b["sira"], b["sira_alt"], b["sira_ust"]) for b in s2["bolgeler"]]
    tum = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pc, rakip_toleransi=tol, ilk=len(kat))     # indirme: bütün sıralananlar
    assert [k["bolge"] for k in e["tum_kartlar"]] == [b["bolge"] for b in tum["bolgeler"]] and len(e["tum_kartlar"]) == e["kume_bolge_sayisi"]
    assert all(k["no"] == k["sira"] for k in e["tum_kartlar"])      # kart numarası = süzgeç içi sıra (haritadaki numara)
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
    assert sorgu.sehir_listesi() == [("istanbul", "İstanbul")] + ([("sakarya", "Sakarya")] if (KOK / "data/uygulama/sakarya/bolge_market_meta.json").is_file() else [])
    # ilk dördü sabit sırada; spor salonu katmanı (6.2b) eklenirse kod değişmeden beşinci olarak girer
    assert sorgu.is_turu_listesi("istanbul")[:4] == [("market", "Market"), ("kafe_restoran", "Kafe/Restoran"), ("ticari_ofis", "Ofis"),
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
    c, k, sade = csv_metni(sorgu.csv_olustur(e)), sorgu.kml_olustur(e), sorgu.sade_csv_olustur(e)
    assert sorgu.yasak_bul(sade) == [] and sorgu.SADE_NOT in sade and sorgu.SINIRLILIK_NOTU in sade and e["kalite"]["aciklama"] in sade
    for ad, m in (("ekran", metin_ekran), ("csv", c), ("kml", k)):
        kucuk = m.replace("İ", "i").replace("I", "ı").lower()
        assert not [x for x in YASAK_KOKLER if x in kucuk], (ad, [x for x in YASAK_KOKLER if x in kucuk])
        assert not re.search(r"\bciro\b|siyasi|\bparti\b", kucuk.replace(sorgu.tr_kucuk(sorgu.SADE_NOT), "")), ad     # karar 56 sade notu "ciro bilgisi içermez" der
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
    ust, veri = csv_oku(c)
    assert any("İş türü kalite etiketi: Zayıf" in s for s in ust) and any(sorgu.SINIRLILIK_NOTU in s for s in ust)
    assert any("Veri sürümü" in s and "2026-11-18.0" in s for s in ust) and any("WP00839" in s for s in ust)
    df = csv_tablo(c)
    # ayrıntılı CSV: süzgece uyan BÜTÜN sıralanan bölgeler (yalnızca ilk 3 değil), önceki sütunlar korunur, sona 'gerekce' eklenir
    assert len(df) == 99 == e["kume_bolge_sayisi"] and df["suzgec_ici_sira"].tolist() == list(range(1, 100))
    assert {"suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi", "sehir_sira", "sehir_sira_alt",
            "sehir_sira_ust", "sehir_bolge_sayisi", "ilce", "kapsam"} <= set(df.columns) and df.columns[-1] == "uydu_baglantisi" and df.columns[-2] == "gerekce" and df.columns[-3] == "aralik_notu"
    assert df.loc[0, ["suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi"]].tolist() == [1, 1, 1, 99]
    assert df.loc[0, "sehir_sira"] == 1731 and df.loc[0, "sehir_bolge_sayisi"] == 2600 and df.loc[0, "sehir_sira_alt"] < 1731 < df.loc[0, "sehir_sira_ust"]
    assert df.loc[0, "gerekce"] == e["kartlar"][0]["gerekce"] and df["gerekce"].str.startswith(("Öne çıkanlar:", "Başlıca özellikleri:")).all()
    assert any("Yüzde ya da başarı puanı değildir" in s for s in ust)
    # süzgeçsiz sorguda da şehir sütunları dolu ve bütün şehir
    d0 = csv_tablo(sorgu.csv_olustur(sorgu.sorgula("istanbul", "market")))
    assert len(d0) == 2600 and d0[["sehir_sira", "sehir_sira_alt", "sehir_sira_ust", "sehir_bolge_sayisi", "suzgec_ici_bolge_sayisi"]].notna().all().all()
    assert (d0["sehir_sira"] == d0["suzgec_ici_sira"]).all() and (d0["sehir_bolge_sayisi"] == 2600).all()
    assert "ad" not in df.columns and "isletme" not in "".join(df.columns)
    kml = ET.fromstring(sorgu.kml_olustur(e))
    ns = {"k": "http://www.opengis.net/kml/2.2"}
    pm = kml.findall(".//k:Placemark", ns)
    assert len(pm) == 99
    for p in pm:
        koord = p.find(".//k:coordinates", ns).text.split()
        assert len(koord) == 7 and koord[0] == koord[-1]                                   # kapalı altıgen halka
        d = p.find("k:description", ns).text
        assert "ağırlıklar değişince" in d and ("Varsayımlar değişirse" in d or "Varsayımlar değişse de" in d) and ("Öne çıkanlar:" in d or "Başlıca özellikleri:" in d)
    # CSV'yi csv modülü de okur (tırnaklama sağlam)
    assert len(veri) == 100 and len(set(len(s) for s in veri)) == 1


@gercek
@pytest.mark.parametrize("t,ilceler,tol", [("market", ["Şile"], "yuksek"), ("kafe_restoran", None, "yuksek"), ("market", None, "dusuk")])
def test_sade_csv_yapisi_bes_sutun_noktalivirgul_ve_notlar(t, ilceler, tol):
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol)
    m = sorgu.sade_csv_olustur(e)
    satirlar = list(csv.reader(io.StringIO(m), delimiter=";"))
    baslik = next(i for i, s in enumerate(satirlar) if s == list(sorgu.SADE_CSV_SUTUNLARI))
    assert list(sorgu.SADE_CSV_SUTUNLARI) == ["Sıra", "İlçe", "Gerekçe", "Rakip", "Sıra aralığı"]
    notlar, veri = satirlar[:baslik], satirlar[baslik + 1:]
    assert len(veri) == e["kume_bolge_sayisi"] == len(e["tum_kartlar"]) and all(len(s) == 5 for s in veri)
    assert [int(s[0]) for s in veri] == list(range(1, len(veri) + 1))
    assert all(len(s) <= 1 for s in notlar)                                                   # notlar tek hücreli satırlar
    duz = [s[0] for s in notlar if s]
    assert sorgu.SADE_NOT in duz and sorgu.SINIRLILIK_NOTU in duz and sorgu.ARALIK_NOTU in duz
    assert f"{e['kalite']['baslik']}. {e['kalite']['aciklama']}" in duz
    assert all(s[2].startswith(("Öne çıkanlar:", "Başlıca özellikleri:")) for s in veri)
    assert all(re.fullmatch(r"\d+ \(değişmiyor\)|\d+ ile \d+ arası", s[4]) for s in veri)   # "1-9" Excel'de tarihe dönüşebilir: kelimeyle
    assert veri[0][3] == e["kartlar"][0]["rakip_cumlesi"] and veri[0][1] == e["kartlar"][0]["ilce"]
    assert ("Sıra, seçtiğiniz bölgeler arasındaki sıradır" in " ".join(duz)) == e["filtre_var"]
    assert not re.search(r"\b8[0-9a-f]{14}\b", m)                                           # bölge kimliği yok
    # indirilirken UTF-8 BOM'lu kodlanır ve BOM'suz metin geri okunur
    assert m.encode("utf-8-sig").startswith(b"\xef\xbb\xbf") and "\ufeff" not in m


@gercek
def test_sade_csv_spor_salonu_ek_satirlar_ve_zayif_aciklama():
    if not (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file():
        pytest.skip("spor salonu katmanı yok")
    e = sorgu.sorgula("istanbul", "spor_salonu", ilce_adlari=["Şile"])
    duz = [s[0] for s in csv.reader(io.StringIO(sorgu.sade_csv_olustur(e)), delimiter=";") if len(s) == 1]
    assert sorgu.SADE_NOT_NUFUS in duz and SPOR_EK in duz
    assert any(x.startswith("Sonuçların sağlamlığı: Zayıf. Veri kaynağındaki spor salonu kayıtlarından") for x in duz)


def test_harita_osm_atfi_numarali_uc_altigen_ve_diger_bolgeler(tmp_path):
    kok = _uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", kok=kok)
    m = harita.harita_olustur(e["kartlar"])
    html = m.get_root().render()
    assert harita.OSM_ATFI == "© OpenStreetMap contributors" and "\\u00a9 OpenStreetMap contributors" in html   # JSON kaçışlı atıf
    assert html.count("L.polygon(") == 3 and "L.geoJson" not in html                    # varsayılan: yalnızca gösterilen bölgeler, numaralı
    assert all(f"\\u003e{i}\\u003c/div\\u003e" in html for i in (1, 2, 3))      # işaretçideki numara (JSON kaçışlı)
    # balonlar sade: teknik terim yok, gerekçe ve sade sıra cümlesi var
    assert e["kartlar"][0]["gerekce"] in html and "Genel sıralamada" in html and "Ağırlık" not in html and "endeks" not in html.lower()   # sade balon
    diger = e["tum_kartlar"][3:]
    assert len(e["tum_kartlar"]) == e["kume_bolge_sayisi"] and len(diger) > 0
    html2 = harita.harita_olustur(e["kartlar"], diger).get_root().render()
    assert html2.count("L.polygon(") == 3 and "L.geoJson" in html2                      # diğerleri tek katmanda, numarasız
    assert "\\u003e4\\u003c/div\\u003e" not in html2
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


SAKARYA_ORNEK_BASLIK = "# Sakarya örnekleri (Faz 6.4-C)"


def test_ornek_rapor_yasak_ifade_jargon_ve_kimlik_yok():
    yol = KOK / "reports/uygulama-ornekleri.md"
    if not yol.is_file():
        pytest.skip("örnek raporu yok")
    tam = yol.read_text(encoding="utf-8")
    assert sorgu.yasak_bul(tam) == [] and not re.search(r"\b8[0-9a-f]{14}\b", tam)                 # H3 bölge kimliği yok
    # İstanbul örnekleri (Faz 6.2d); Sakarya bölümü (6.4-C) ayrı başlıkla eklenir ve aşağıda ayrıca sınanır
    m, _, sakarya = tam.partition(SAKARYA_ORNEK_BASLIK)
    assert sorgu.SADE_NOT in m
    assert not re.search(r"\bciro\b|siyasi", m.lower().replace(sorgu.tr_kucuk(sorgu.SADE_NOT), ""))
    assert m.count("## Örnek ") == 4 and m.count("### 1. ") >= 4 and "Sonuçların sağlamlığı: Zayıf" in m and "Sonuçların sağlamlığı: Sınırlı" in m
    assert "Örnek 4: Spor salonu" in m and sorgu.BASLATMA_KOMUTU in m and sorgu.SADE_NOT_NUFUS in m
    # varsayılan ekran metni bölümlerinde teknik kök yok (kapalı bölümleri anlatan kısa bölümler hariç)
    varsayilan = re.sub(r"### Kapalı bölümlerde ne var\n.*?(?=\n## |\Z)", "", m, flags=re.S)
    varsayilan = varsayilan.replace(sorgu.BASLATMA_KOMUTU, "")
    assert _jargon(varsayilan) == [], _jargon(varsayilan)
    if sakarya:
        assert sakarya.count("## Örnek ") == 2 and "Örnek 5: Market, bütün Sakarya" in sakarya and "Örnek 6: Spor salonu" in sakarya
        gorunen = re.sub(r"### Kapalı bölümlerde ne var\n.*?(?=\n## |\Z)", "", sakarya, flags=re.S)
        assert "Sonuçların sağlamlığı: Henüz sınanmadı" in gorunen and "Sonuçların sağlamlığı: Zayıf" in gorunen
        assert "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik." in gorunen
        assert sorgu.SADE_NOT not in sakarya and not re.search(r"raylı sistem \(|marmaray|metro,|istasyon", gorunen.lower().replace("İstanbul'a özgü raylı sistem ya da İBB ifadesi".lower(), ""))
        assert not re.search(r"\bciro\b|siyasi", gorunen.lower().replace("kira, bütçe ve ciro bilgisi içermez", ""))
        assert "İBB Açık Veri" not in gorunen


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
    m = csv_metni(sorgu.csv_olustur(e))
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
    # tam sayı bilinmediğinde "en az"; etiket kaynağı dosyada varsa ikinci cümle (insan yapmadı)
    assert k["aciklama"] == ("Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın en az 13'ü spor salonu değil gibi görünüyor. "
                             "Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir. Sonuçlara çok temkinli bakın.")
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
    c, k = csv_metni(sorgu.csv_olustur(e)), sorgu.kml_olustur(e)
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
    metin = sorgu.tum_metin(e) + csv_metni(sorgu.csv_olustur(e)) + sorgu.kml_olustur(e)
    assert sorgu.yasak_bul(metin) == [] and "BİM" not in metin.replace(sorgu.SINIRLILIK_NOTU, "")


# ---------------------------------------------------------------- 6.2d sade metinler
JARGON = ("endeks", "spearman", "bootstrap", "h3", "hücre", "temel çizgi", "ağırlık", "özgü", "bileşen", "istasyon", "veri sürümü", "huff", "tohum",
          "sha-256", "ortanca", "yüzdelik", "katsayı", "çözünürlük", "poi", "skor", "kalibre", "kümelen")


def _jargon(m):
    k = sorgu.tr_kucuk(m)
    return [x for x in JARGON if x in k]


def test_sayi_iyelik_yuzde_ve_bulunma_eki():
    beklenen = {0: "0'ı", 1: "1'i", 2: "2'si", 3: "3'ü", 4: "4'ü", 5: "5'i", 6: "6'sı", 7: "7'si", 8: "8'i", 9: "9'u", 10: "10'u", 13: "13'ü",
                20: "20'si", 29: "29'u", 30: "30'u", 40: "40'ı", 50: "50'si", 60: "60'ı", 70: "70'i", 80: "80'i", 90: "90'ı", 100: "100'ü"}
    assert {n: sorgu.sayi_iyelik(n) for n in beklenen} == beklenen
    assert sorgu.yuzde_iyelik(30) == "%30'u" and sorgu.yuzde_iyelik(52) == "%52'si"
    assert sorgu.bulunma_eki("İstanbul") == "İstanbul'da" and sorgu.bulunma_eki("Sakarya") == "Sakarya'da"
    assert sorgu.bulunma_eki("Kocaeli") == "Kocaeli'de" and sorgu.bulunma_eki("Bursa") == "Bursa'da" and sorgu.bulunma_eki("Edirne") == "Edirne'de"
    assert sorgu.bulunma_eki("Kütahya") == "Kütahya'da" and sorgu.bulunma_eki("Denizli") == "Denizli'de" and sorgu.bulunma_eki("Ankara") == "Ankara'da"
    assert sorgu.bulunma_eki("Antep") == "Antep'te" and sorgu.bulunma_eki("Mersin") == "Mersin'de"
    assert [sorgu.yuvarla_tam(x) for x in (0.5, 1.5, 2.5, 10.4, 10.5, 3.0)] == [1, 2, 3, 10, 11, 3]          # ,5 yukarı


def _profil_bilesenleri():
    out = {}
    for yol in sorted((KOK / "models").glob("profiller*/*.json")):
        d = json.loads(yol.read_text(encoding="utf-8"))
        for b in d["bilesenler"]:
            out.setdefault(b["ad"], []).append(yol.parent.name + "/" + yol.name)
    return out


def test_gerekce_ifade_tablosu_butun_profillerin_butun_bilesenlerini_uc_duzeyde_kapsar():
    bilesenler = _profil_bilesenleri()
    assert {"nufus", "rakip", "kumelesme", "cekim", "sektor_kumesi"} <= set(bilesenler) and len(bilesenler) >= 14
    for ad, dosyalar in bilesenler.items():
        assert ad in sorgu.GEREKCE_IFADE, (ad, dosyalar)
        assert len(sorgu.GEREKCE_IFADE[ad]) == 3 and len(set(sorgu.GEREKCE_IFADE[ad])) == 3, ad
        for duzey in ("düşük", "orta", "yüksek"):
            for tur in (None, "market", "spor_salonu", "ticari_ofis"):
                ifade = sorgu.etken_ifadesi(ad, duzey, tur)
                assert ifade and "{" not in ifade, (ad, duzey, ifade)
                assert ("," not in ifade) or ad == "cekim_noktalari", (ad, duzey, ifade)           # virgül yok (tek istisna "park, sahil ya da AVM")
                assert " ve " not in ifade or ifade.count(" ve ") == 1, ifade
                assert _jargon(ifade) == [] and sorgu.yasak_bul(ifade) == [], (ad, duzey, ifade)
    # tabloda olmayan bileşen ya da düzey: açık hata (gerekçe uydurulmaz)
    with pytest.raises(sorgu.UygulamaHatasi):
        sorgu.etken_ifadesi("olmayan_bilesen", "yüksek")
    with pytest.raises(sorgu.UygulamaHatasi):
        sorgu.etken_ifadesi("nufus", "çok yüksek")
    # rakip ifadesi iş türünün rakip adını taşır
    assert sorgu.etken_ifadesi("rakip", "düşük", "market") == "çevrede az market var"
    assert sorgu.etken_ifadesi("rakip", "yüksek", "spor_salonu") == "çevrede çok spor salonu var"


def test_gerekce_cumlesi_olumlu_ve_olumsuz_duzeyler():
    def et(b, sev, isaret="+"):
        return {"bilesen": b, "seviye": sev, "isaret": isaret}
    c = sorgu.gerekce_cumlesi([et("nufus", "yüksek"), et("ulasim", "yüksek"), et("rakip", "düşük", "-")], "market")
    assert c == "Öne çıkanlar: çevresinde nüfus yoğun, toplu taşımaya yakın, çevrede az market var."
    c2 = sorgu.gerekce_cumlesi([et("nufus", "orta"), et("ulasim", "yüksek"), et("rakip", "yüksek", "-")], "market")
    assert c2 == "Başlıca özellikleri: çevresinde nüfus orta düzeyde, toplu taşımaya yakın, çevrede çok market var."   # olumsuz düzey 'öne çıkan' diye sunulmaz
    assert c.count(".") == 1 and c2.count(".") == 1                                  # tek cümle


def test_rakip_cumlesi_yuvarlama_sifir_ve_yok():
    r = sorgu.rakip_cumlesi
    assert r(0.0, True, "market") == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez)."
    assert r(0.0, True, "spor_salonu") == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç spor salonu olmadığı anlamına gelmez)."
    assert r(11.0, True, "market") == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 11 market mağazası var."      # tam sayı: 'yaklaşık' yok
    assert r(10.5, True, "market") == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı yaklaşık 11 market mağazası var."
    assert r(0.5, True, "spor_salonu") == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı yaklaşık 1 spor salonu var."
    assert r(1234.5, True, "market").endswith("yaklaşık 1.235 market mağazası var.")
    assert r(3.0, False, "kafe_restoran") == "Rakip sayısı bu iş türünde hesaba katılmıyor."
    assert r(float("nan"), True, "market") == "Çevredeki rakip sayısı bilinmiyor."


def test_sira_cumleleri_susgecsiz_suzgecli_ve_degismeyen():
    b = {"sira": 2, "sira_alt": 1, "sira_ust": 9, "kume_bolge_sayisi": 99, "sehir_sira": 1146, "sehir_sira_alt": 1123, "sehir_sira_ust": 1177,
         "sehir_bolge_sayisi": 2600}
    assert sorgu.sira_cumleleri(b, False, "İstanbul", 2600) == ["Genel sıralamada 2. Varsayımlar değişirse 1.-9. arasında oynar."]
    tek = sorgu.sira_cumleleri(b, True, "İstanbul", 2600, ilce_sayisi=1)
    assert tek == ["Seçtiğiniz ilçedeki 99 bölge arasında 2. Varsayımlar değişirse 1.-9. arasında oynar.",
                   "Bütün İstanbul'da 1.146. sırada (2.600 bölge arasında); varsayımlar değişirse 1.123.-1.177. arasında oynar."]     # şehir sırası da aralığıyla
    assert sorgu.sira_cumleleri(b, True, "İstanbul", 2600, ilce_sayisi=2)[0].startswith("Seçtiğiniz ilçelerdeki 99 bölge arasında 2.")
    assert sorgu.sira_cumleleri(b, True, "İstanbul", 2600, ilce_sayisi=0, rakip_suzgeci=True)[0].startswith("Rakip seçiminize uyan 99 bölge arasında 2.")
    assert sorgu.sira_cumleleri(b, True, "İstanbul", 2600, ilce_sayisi=1, rakip_suzgeci=True)[0].startswith("Seçimlerinize uyan 99 bölge arasında 2.")
    b2 = dict(b, sira=1, sira_alt=1, sira_ust=1, sehir_sira_alt=1146, sehir_sira_ust=1146)
    assert sorgu.sira_cumleleri(b2, False, "İstanbul", 2600) == ["Genel sıralamada 1. Varsayımlar değişse de sırası değişmiyor."]
    s2 = sorgu.sira_cumleleri(b2, True, "İstanbul", 2600, ilce_sayisi=1)
    assert s2[0].endswith("Varsayımlar değişse de sırası değişmiyor.") and s2[1].endswith("(2.600 bölge arasında); varsayımlar değişse de sırası değişmiyor.")
    assert sorgu.sade_baslik(3, {"ilce": "Güngören", "ilceler": [{"ad": "Güngören"}, {"ad": "Bahçelievler"}, {"ad": "Bağcılar"}, {"ad": "Bahçelievler"}]}) \
        == "3. Güngören (Bahçelievler ve Bağcılar sınırında)"
    assert sorgu.sade_baslik(1, {"ilce": "Fatih", "ilceler": [{"ad": "Fatih"}]}) == "1. Fatih"


def test_kalite_sade_aciklama_uydurma_dosyada_dort_duzey_ve_hata(tmp_path):
    D, Y, A = "temel çizgiden düşük", "temel çizgiden yüksek", "ayırt edilemiyor"
    gy = _gy({"market_tek": (0.1, {"nufus_10dk": D, "poi_10dk": A}), "kafe_restoran": (0.3, {"nufus_10dk": A, "poi_10dk": A}),
              "ticari_ofis": (0.5, {"nufus_10dk": Y, "poi_10dk": Y})})
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", gy)
    k = {t: sorgu.kalite_etiketi(t, "x", tmp_path) for t in ("market", "kafe_restoran", "ticari_ofis", "spor_salonu")}
    assert [k[t]["duzey"] for t in k] == ["Zayıf", "Sınırlı", "Orta", "Henüz sınanmadı"]
    assert k["market"]["aciklama"].startswith("Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada yalnızca nüfusa bakmak kadar bile")
    assert "iş yeri" not in k["market"]["aciklama"]                                  # yalnızca düşük çıkan çizgi yazılır
    assert "yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı" in k["kafe_restoran"]["aciklama"]
    assert k["ticari_ofis"]["aciklama"].endswith("ama kesin değildir.") and k["spor_salonu"]["aciklama"].startswith("Bu iş türü raylı sistem yolcu sayılarıyla henüz sınanmadı")
    assert [k[t]["baslik"] for t in k] == [f"Sonuçların sağlamlığı: {k[t]['duzey']}" for t in k]
    for t in k:                                                                       # düz açıklamada teknik kök ve yasak ifade yok
        assert _jargon(k[t]["aciklama"] + k[t]["baslik"]) == [] and sorgu.yasak_bul(k[t]["aciklama"]) == []
    # kalite kontrolü: tam sayı biliniyorsa "en az" yok; etiket kaynağı yoksa "insan yapmadı" cümlesi yok
    _yaz_json(tmp_path / "models/kalite_kontrol_spor_salonu_x.json", {"uygun": 30, "ornek": 50, "esik": 40})
    a = sorgu.kalite_etiketi("spor_salonu", "x", tmp_path)["aciklama"]
    assert a == "Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın 20'si spor salonu değil gibi görünüyor. Sonuçlara çok temkinli bakın."
    # tanınmayan değer: kalite hatası (sonuç gösterilmez)
    _yaz_json(tmp_path / "models/geriye_test_market_tek_x.json", _gy({"market_tek": (0.1, {"nufus_10dk": "yapılamadı"})}))
    with pytest.raises(sorgu.KaliteHatasi):
        sorgu.kalite_etiketi("market", "x", tmp_path)


def test_sade_notlar_ek_satirlar_ve_ucmadde_sade_alanlar(tmp_path):
    kok = _spor_kok(tmp_path)
    e = sorgu.sorgula("deneme", "spor_salonu", kok=kok)
    assert e["notlar"]["sade"] == sorgu.SADE_NOT and e["notlar"]["sade_ek"] == [sorgu.SADE_NOT_NUFUS, SPOR_EK]
    _yaz_json(kok / "models/endeks_ozet_spor_salonu_deneme.json", {"olcumler": {"yalniz_nufus_10dk": {"spearman": 0.5}}})
    e2 = sorgu.sorgula("deneme", "spor_salonu", kok=kok)
    assert e2["notlar"]["sade_ek"] == [SPOR_EK]                # 0,9'un altında "büyük ölçüde yakın" denmez
    m = sorgu.sorgula("deneme", "market", kok=kok)
    assert m["notlar"]["sade_ek"] == [] and m["notlar"]["sade"] == sorgu.SADE_NOT
    import copy
    for alan, deger, desen in (("sade", "başka", "sade"),):
        a = copy.deepcopy(m)
        a["notlar"][alan] = deger
        with pytest.raises(sorgu.EksikMaddeHatasi, match=desen):
            sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(e)
    a["notlar"]["sade_ek"] = [sorgu.SADE_NOT_NUFUS]
    with pytest.raises(sorgu.EksikMaddeHatasi, match="için yapılmadı"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(m)
    a["kapsam_sade"] = []
    with pytest.raises(sorgu.EksikMaddeHatasi, match="kapsam"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(m)
    a["kartlar"][0]["sira_cumleleri"] = ["Genel sıralamada 1."]
    with pytest.raises(sorgu.EksikMaddeHatasi, match="aralığı"):
        sorgu.ucmadde_denetle(a)
    a = copy.deepcopy(m)
    a["kalite"]["aciklama"] = ""
    with pytest.raises(sorgu.EksikMaddeHatasi, match="kalite"):
        sorgu.ucmadde_denetle(a)


def test_uydurma_kokte_kart_alanlari_kapsam_cumlesi_ve_tum_kartlar(tmp_path):
    kok = _uydurma_kok(tmp_path, rakip_sifir=True)
    e = sorgu.sorgula("deneme", "market", kok=kok, ilk=3)
    assert len(e["kartlar"]) == 3 and len(e["tum_kartlar"]) == e["kume_bolge_sayisi"] > 3
    assert e["baslik"] == "Deneme'de Market için sıralamada ilk 3 bölge" and e["kapsam_sade"] == ["Gösterilen bölgelerin verisi tam."]
    assert all(k["rakip_cumlesi"] == "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez)." for k in e["kartlar"])
    assert all(k["gerekce"].startswith(("Öne çıkanlar:", "Başlıca özellikleri:")) for k in e["tum_kartlar"])
    b = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Bbb"], kok=kok)                    # kısmi kapsamlı ilçe (oran 0,4)
    assert b["kapsam_eksik"] and b["kapsam_sade"] == ["Bbb ilçesinin verisi eksik: yaklaşık %40'ı kapsanıyor. Buradaki sıralama eksik veriye dayanır."]
    assert all(k["kapsam_uyarilari"] == ["Bu ilçenin verisi eksik: yaklaşık %40'ı kapsanıyor. Buradaki sıralama eksik veriye dayanır."] for k in b["kartlar"])
    assert b["filtre_sade"] == ["Yalnızca şu ilçelere bakıldı: Bbb."]
    t = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Aaa"], kok=kok)
    assert t["kapsam_sade"] == ["Seçilen yerin verisi tam."] and not t["kapsam_eksik"]
    # az bölge: başlıktaki sayı gerçek sayıdır; boş sonuçta başlık "bulunamadı"
    bos = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Ddd"], kok=kok)
    assert bos["baslik"] == "Deneme'de Kafe/Restoran için uygun bölge bulunamadı" and bos["bos_mesaji"] == sorgu.HATA_BOS and bos["tum_kartlar"] == []
    assert all(len(sorgu.sorgula("deneme", "market", kok=kok, ilk=n)["kartlar"]) == min(n, e["kume_bolge_sayisi"]) for n in (3, 10, 20))


def test_hata_sade_eslemesi_ve_ne_yapabilirsiniz():
    assert sorgu.hata_sade(sorgu.KaliteHatasi("x")) == sorgu.HATA_DOSYA == sorgu.hata_sade(sorgu.EksikMaddeHatasi("x")) == sorgu.hata_sade(sorgu.UygulamaHatasi("x"))
    assert sorgu.hata_sade(sorgu.VeriYokHatasi("x")) == sorgu.HATA_VERI_YOK
    assert sorgu.hata_sade(sorgu.GirdiHatasi("x")) == sorgu.HATA_GIRDI == sorgu.hata_sade(bb.BolgeHatasi("x"))
    for m in (sorgu.HATA_BOS, sorgu.HATA_VERI_YOK, sorgu.HATA_VERI_HIC_YOK, sorgu.HATA_DOSYA, sorgu.HATA_GIRDI, sorgu.HATA_KLASOR):
        assert "Ne yapabilirsiniz:" in m and sorgu.yasak_bul(m) == [], m
        assert _jargon(m.replace(sorgu.BASLATMA_KOMUTU, "")) == [], m


@gercek
@pytest.mark.parametrize("t", DORT + ("spor_salonu",))
def test_gercek_sade_alanlarda_jargon_ve_yasak_ifade_yok(t):
    if t == "spor_salonu" and not (KOK / "data/uygulama/istanbul/bolge_spor_salonu_meta.json").is_file():
        pytest.skip("spor salonu katmanı yok")
    for ilceler, tol in ((None, "yuksek"), (["Şile"], "yuksek"), (["Esenyurt", "Pendik"], "dusuk")):
        e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol, ilk=20)
        metin = [e["baslik"], *e["filtre_sade"], e["kalite"]["baslik"], e["kalite"]["aciklama"], *e["kapsam_sade"], e["notlar"]["sade"], *e["notlar"]["sade_ek"]]
        for k in e["kartlar"]:
            metin += [k["baslik"], k["harita_cumlesi"], k["gerekce"], *k["sira_cumleleri"], k["rakip_cumlesi"], *k["kapsam_uyarilari"]]
        m = "\n".join(metin)
        assert _jargon(m) == [] and sorgu.yasak_bul(m) == [], (t, _jargon(m))
        assert all(k["gerekce"].count(".") == 1 for k in e["kartlar"])               # gerekçe tek cümle


def test_test_takimi_gercek_kullanim_kaydina_yazmaz(tmp_path):
    """Karar 57: kök verilmeden çağrılan kullanim_kaydet de gerçek data/uygulama/kullanim/ klasörüne değil geçici klasöre yazar (tests/conftest.py);
    gerçek klasörün durumu oturum boyunca değişmez (oturum sonu denetimi conftest'te)."""
    import datetime
    sys.path.insert(0, str(KOK / "tests"))
    import conftest
    once = conftest.kayit_durumu()
    kok = _uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "market", kok=kok)
    yol = sorgu.kullanim_kaydet(e, simdi=datetime.datetime(2026, 12, 22, 12, 0, 0))             # kök verilmedi: yönlendirilmiş klasör
    assert yol.exists() and conftest.GERCEK_KAYIT not in yol.parents and yol.parent != conftest.GERCEK_KAYIT
    assert conftest.kayit_durumu() == once


# ---------------------------------------------------------------- 6.2d düzeltme turu 1 (değerlendirici RED)
SEHIR_SIRA_RE = re.compile(r"Bütün İstanbul'da [\d.]+\. sırada \([\d.]+ bölge arasında\); varsayımlar "
                           r"(değişirse [\d.]+\.-[\d.]+\. arasında oynar|değişse de sırası değişmiyor)\.")


def test_kapsam_secili_kismi_ilce_uyariya_girer_gosterilen_bolgeler_tam_olsa_da():
    """Düzeltme 1: kapsam satırı yalnızca gösterilen kartlara değil seçilen ilçelere de bakar; 'tam' yalnızca gerçekten tamsa yazılır."""
    kartlar = [{"ilceler": [{"pcode": "TUR000001", "ad": "Aaa"}]}]              # gösterilen bölge tam kapsamlı ilçede
    satirlar, eksik = sorgu._kapsam_sade_satirlari(kartlar, ILCE, ["TUR000001", "TUR000002"])        # Bbb (kısmi, %40) de seçili
    assert eksik and satirlar == ["Bbb ilçesinin verisi eksik: yaklaşık %40'ı kapsanıyor. Buradaki sıralama eksik veriye dayanır."]
    assert sorgu._kapsam_sade_satirlari(kartlar, ILCE, ["TUR000001"]) == (["Seçilen yerin verisi tam."], False)
    assert sorgu._kapsam_sade_satirlari(kartlar, ILCE, None) == (["Gösterilen bölgelerin verisi tam."], False)
    # seçilmemiş ama gösterilen bölgenin uzandığı kısmi ilçe de girer; tekrar yok
    kartlar2 = kartlar + [{"ilceler": [{"pcode": "TUR000001", "ad": "Aaa"}, {"pcode": "TUR000002", "ad": "Bbb"}]}]
    assert [x[0] for x in sorgu.kismi_ilceler(kartlar2, ILCE, ["TUR000002"])] == ["Bbb"]


@gercek
@pytest.mark.parametrize("t,ilceler,beklenen", [("market", ["Esenyurt", "Pendik"], ["Pendik"]), ("kafe_restoran", ["Şile", "Kadıköy"], ["Şile"]),
                                                 ("ticari_ofis", ["Şile"], ["Şile"])])
def test_gercek_kapsam_satiri_secilen_kismi_ilceyi_yazar(t, ilceler, beklenen):
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler)
    assert e["kapsam_eksik"] and "tam" not in " ".join(e["kapsam_sade"]).replace("kapsanıyor", "")
    assert [x.split(" ilçesinin")[0] for x in e["kapsam_sade"]] == beklenen
    assert all(re.fullmatch(r"\w+ ilçesinin verisi eksik: yaklaşık %\d+'\w+ kapsanıyor\. Buradaki sıralama eksik veriye dayanır\.", x) for x in e["kapsam_sade"])
    tam = sorgu.sorgula("istanbul", t, ilce_adlari=["Adalar"])
    assert not tam["kapsam_eksik"] and tam["kapsam_sade"] == ["Seçilen yerin verisi tam."]


@gercek
@pytest.mark.parametrize("t,ilceler,tol", [("market", None, "yuksek"), ("market", ["Şile", "Kadıköy"], "yuksek"), ("kafe_restoran", ["Esenyurt", "Pendik"], "yuksek"),
                                           ("market", ["Adalar"], "yuksek"), ("market", None, "orta")])
def test_gercek_sade_csv_kapsam_notu_dosyadaki_butun_bolgelerden(t, ilceler, tol):
    """Düzeltme 3: sade CSV'nin kapsam notu, ekrandaki ilk 3 karttan değil dosyadaki bütün bölgelerden (ve seçili ilçelerden) üretilir."""
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol, ilk=3)
    _, _, meta = sorgu.katman_yukle("istanbul", t)
    durum = {r["pcode"]: r for r in meta["ilceler"]}
    dosyadaki = {i["pcode"] for k in e["tum_kartlar"] for i in k["ilceler"]}
    if ilceler:
        dosyadaki |= {bb.ilce_coz(meta["ilceler"], a) for a in ilceler}
    beklenen = sorted(durum[p]["ad"] for p in dosyadaki if durum[p]["durum"] == "kismi")          # bağımsız hesap: katman üst verisinden
    satirlar = list(csv.reader(io.StringIO(sorgu.sade_csv_olustur(e)), delimiter=";"))
    not_satiri = next((s[0] for s in satirlar if len(s) == 1 and s[0].startswith(("Bu dosyadaki", "Dosyadaki bölgelerin"))), None)
    assert not_satiri is not None
    if beklenen:
        assert not_satiri.startswith("Bu dosyadaki şu ilçe")
        yazilan = sorted(re.findall(r"(?:^|: |, )([^,:()]+?) \(yaklaşık %\d+'\w+ kapsanıyor\)", not_satiri))
        assert yazilan == beklenen, (yazilan, beklenen)
        assert "sıralama eksik veriye dayanır." in not_satiri
    else:
        assert not_satiri == "Dosyadaki bölgelerin verisi tam."
    assert "Gösterilen bölgelerin verisi tam." not in "".join(s[0] for s in satirlar if len(s) == 1)
    if t == "market" and not ilceler and tol == "yuksek":              # değerlendiricinin örneği: ekranın ilk 3'ü tam, dosyada 995 satır kısmi ilçede
        assert e["kapsam_sade"] == ["Gösterilen bölgelerin verisi tam."] and "Şile (yaklaşık %29'u kapsanıyor)" in not_satiri


def test_dosya_kapsam_notu_tek_ve_cok_ilce_ve_tam(tmp_path):
    kok = _uydurma_kok(tmp_path)
    e = sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Aaa", "Bbb"], kok=kok)
    assert sorgu.dosya_kapsam_notu(e) == ("Bu dosyadaki şu ilçenin verisi eksik: Bbb (yaklaşık %40'ı kapsanıyor). "
                                          "Bu ilçedeki sıralama eksik veriye dayanır.")
    assert sorgu.dosya_kapsam_notu(sorgu.sorgula("deneme", "kafe_restoran", ilce_adlari=["Aaa"], kok=kok)) == "Dosyadaki bölgelerin verisi tam."
    e2 = sorgu.sorgula("deneme", "kafe_restoran", kok=kok)           # süzgeçsiz: bölgelerin uzandığı kısmi ilçeler (Bbb) de girer
    assert "Bbb (yaklaşık %40'ı kapsanıyor)" in sorgu.dosya_kapsam_notu(e2)


@gercek
@pytest.mark.parametrize("t,ilceler,tol", [("market", ["Şile"], "yuksek"), ("kafe_restoran", ["Esenyurt", "Pendik"], "yuksek"), ("market", None, "dusuk"),
                                           ("market", ["Adalar", "Kadıköy"], "orta")])
def test_gercek_sehir_sirasi_her_yerde_araligiyla(t, ilceler, tol):
    """Düzeltme 2: 'Bütün İstanbul'da N. sırada' cümlesi kartta, kısa listede, KML'de ve CSV'lerde oynama aralığıyla yazılır."""
    e = sorgu.sorgula("istanbul", t, ilce_adlari=ilceler, rakip_toleransi=tol, ilk=20)
    assert e["filtre_var"] and len(e["kartlar"]) == min(20, e["kume_bolge_sayisi"])
    for k in e["tum_kartlar"]:
        assert len(k["sira_cumleleri"]) == 2 and SEHIR_SIRA_RE.fullmatch(k["sira_cumleleri"][1]), k["sira_cumleleri"]
        lo, hi = sorgu.tr_sayi(k["sehir_sira_alt"]), sorgu.tr_sayi(k["sehir_sira_ust"])
        assert (f"{lo}.-{hi}. arasında oynar" in k["sira_cumleleri"][1]) == (k["sehir_sira_alt"] != k["sehir_sira_ust"])
    df = csv_tablo(sorgu.csv_olustur(e))                                                                 # ayrıntılı CSV: aralık sütunları dolu
    assert df[["sehir_sira", "sehir_sira_alt", "sehir_sira_ust"]].notna().all().all() and (df["sehir_sira_alt"] <= df["sehir_sira"]).all()
    kml = sorgu.kml_olustur(e)
    assert len(re.findall(r"Bütün İstanbul&apos;da|Bütün İstanbul'da", kml)) == len(e["tum_kartlar"])
    assert len(SEHIR_SIRA_RE.findall(kml.replace("&apos;", "'"))) == len(e["tum_kartlar"])
    # sade CSV'de şehir sırası iddiası yok (yalnızca süzgeç içi sıra ve notu); varsa aralıksız olamaz
    sade = sorgu.sade_csv_olustur(e)
    assert all(SEHIR_SIRA_RE.search(x) for x in re.findall(r"Bütün İstanbul'da[^\n]*", sade))


def test_okunabilirlik_ifadeleri_huff_isik_kumelesme_cekim_noktalari():
    f = sorgu.etken_ifadesi
    assert f("cekim", "yüksek", "market") == "çevredeki market başına düşen nüfus fazla"
    assert f("cekim", "orta", "market") == "çevredeki market başına düşen nüfus orta düzeyde" and f("cekim", "düşük", "market") == "çevredeki market başına düşen nüfus az"
    assert f("cekim", "yüksek", "spor_salonu") == "çevredeki spor salonu başına düşen nüfus fazla"
    assert [f("isik", d) for d in ("düşük", "orta", "yüksek")] == ["uydudan bakıldığında geceleri az ışıklı", "uydudan bakıldığında geceleri orta düzeyde ışıklı",
                                                                 "uydudan bakıldığında geceleri çok ışıklı"]
    assert f("kumelesme", "yüksek") == "kafe ve restoranların toplandığı bir yer"
    assert f("cekim_noktalari", "yüksek") == "park, sahil ya da AVM'ye yakın"
    # bir gerekçe cümlesinde iki "ve" art arda gelmez: üç ifade yalnızca virgülle birleşir
    et = [{"bilesen": "kumelesme", "seviye": "yüksek", "isaret": "kumelesme"}, {"bilesen": "ofis_okul_yogunlugu", "seviye": "yüksek", "isaret": "+"},
          {"bilesen": "cekim_noktalari", "seviye": "yüksek", "isaret": "+"}]
    c = sorgu.gerekce_cumlesi(et)
    assert c == ("Öne çıkanlar: kafe ve restoranların toplandığı bir yer, çevresinde çok ofis ve eğitim kurumu var, park, sahil ya da AVM'ye yakın.")
    assert " ve " in c and c.count(" ve ") == 2 and not re.search(r"\bve\b[^,]*\bve\b", c.replace("kafe ve restoranların", "kafe_restoran"))


def test_okunabilirlik_baslik_alan_cumlesi_ve_hata_metinleri():
    assert sorgu.bolge_alan_cumlesi() == "Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir."
    assert sorgu.HATA_VERI_YOK == ("Bu seçim için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir iş türü seçin; sorun sürerse bu ekranı proje "
                                   "sorumlusuna gösterin.")
    assert sorgu.HATA_KLASOR.endswith(sorgu.BASLATMA_KOMUTU + " ya da bu ekranı proje sorumlusuna gösterin.")
    assert _jargon(sorgu.bolge_alan_cumlesi()) == [] and sorgu.yasak_bul(sorgu.bolge_alan_cumlesi()) == []
