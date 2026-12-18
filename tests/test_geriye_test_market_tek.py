"""tools/geriye_test_market_tek.py testleri (Faz 5, Adım 5.6 B, ikinci çalıştırma, karar 50). Veriler UYDURMADIR; ağ yok.
Diskteki sonuç ve rapor testleri, dosyalar yoksa atlanır."""
import copy
import json
import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest

_KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_KOK / "tools"))
import geriye_test as gt  # noqa: E402
import geriye_test_market_tek as gm  # noqa: E402

_JSON = _KOK / "models" / "geriye_test_market_tek_istanbul.json"
_ESKI = _KOK / "models" / "geriye_test_istanbul.json"
_RAPOR = _KOK / "reports" / "geriye-test-market-tek.md"
YANILTICI = "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)"


# ------------------------------------------------------------------ uydurma veri
def _hucreler(n=60):
    """Çözünürlük 9 hücreler; birkaç farklı çözünürlük 6 ebeveyne yayılır (uydurma konumlar)."""
    out = []
    for i in range(n):
        lat = 41.0 + 0.05 * (i % 6) + 0.0007 * i
        lng = 29.0 + 0.05 * (i // 6 % 6) + 0.0009 * i
        out.append(h3.latlng_to_cell(lat, lng, 9))
    assert len(set(out)) == n
    return out


def _veri(n=60, seed=7):
    rng = np.random.default_rng(seed)
    hucre = _hucreler(n)
    y = rng.random(n) * 1000 + np.arange(n)
    ozel = pd.DataFrame({"nufus_10dk": rng.random(n), "poi_10dk": rng.random(n)}, index=pd.Index(hucre, name="h3"))
    yer = pd.DataFrame({"skor_ana": rng.random(n)}, index=ozel.index)

    def tablo(sd, agirlik, ayni_y=False):
        r = np.random.default_rng(sd)
        p = {a: r.random(n) * 100 for a in agirlik}
        if ayni_y:
            p = {a: np.argsort(np.argsort(y)).astype(float) for a in agirlik}
        d = pd.DataFrame({"p_" + a: v for a, v in p.items()}, index=ozel.index)
        d["ham_skor"] = sum(w * d["p_" + a] for a, w in agirlik.items())
        d["endeks"] = d["ham_skor"]
        return d

    ag_eski = {"nufus": 0.5, "isik": 0.5}
    ag_uc = {"nufus": 0.4, "ulasim": 0.2, "poi": 0.4}
    eski = []
    for i, (ek, _, _) in enumerate(gm.gb.ENDEKSLER):
        ag = ag_uc if ek in ("kafe_restoran", "ticari_ofis", "yazilim_ofisi") else ag_eski
        eski.append({"anahtar": ek, "agirlik": ag, "tablo": tablo(100 + i, ag), "tur": "x", "bicim": None})
    return hucre, y, ozel, yer, eski, tablo, ag_eski


def _yeni(tablo, ag, ayni_y):
    return {"anahtar": gm.YENI_ANAHTAR, "agirlik": ag, "tablo": tablo(999, ag, ayni_y=ayni_y), "tur": "market", "bicim": None}


# ------------------------------------------------------------------ çekirdek
def test_yedi_satir_sirasi_yeni_once_sonra_eski_alti():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    s = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, False)] + eski)
    assert list(s["endeks"]) == [gm.YENI_ANAHTAR] + [k for k, _, _ in gm.gb.ENDEKSLER]
    assert len(s["endeks"]) == 7
    assert s["bootstrap"]["n"] == 1000 and s["bootstrap"]["seed"] == 20261220


def test_yeni_satir_eski_alti_sonucu_degistirmez_ayni_cekim():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    alti = gm.yaya_akisi_yedi(hucre, y, ozel, yer, eski)
    yedi = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, False)] + eski)
    assert gm.eski_ile_karsilastir(yedi, alti) == []
    assert yedi["market"] == alti["market"]
    assert yedi["skor_ana"] == alti["skor_ana"]


def test_yeni_satir_karar_43_degil_tek_esikle_ve_esik_yuvarlanmadan():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    s = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, True)] + eski)
    yeni = s["endeks"][gm.YENI_ANAHTAR]
    assert yeni["spearman"] == pytest.approx(1.0) and yeni["karar"] == "geçti"
    assert yeni["ulasimsiz"] is None
    # eski üç biçimin karar 43 sonucu yeni satırdan etkilenmez
    assert s["market"]["karar"] == gt.market_karari({b: s["endeks"][f"market_{b}"]["spearman"] for b in gt.MARKET_BICIMLERI})["karar"]
    assert gm.satir_karari(0.4) == "geçti" and gm.satir_karari(0.3999999999) == "geçmedi"


def test_yeni_satirda_ulasimsiz_yok_eski_ulasim_profilleri_ulasimsiz_alir():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    s = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, False)] + eski)
    assert s["endeks"]["kafe_restoran"]["ulasimsiz"] is not None
    assert s["endeks"]["market_indirim"]["ulasimsiz"] is None
    assert s["endeks"][gm.YENI_ANAHTAR]["ulasimsiz"] is None


def test_ayni_cekim_tum_seriler_icin_tekrarlanabilir():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    a = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, False)] + eski)
    b = gm.yaya_akisi_yedi(hucre, y, ozel, yer, [_yeni(tablo, ag, False)] + eski)
    assert json.dumps(gm.gb._temiz(a), sort_keys=True) == json.dumps(gm.gb._temiz(b), sort_keys=True)


def test_hucre_eksikse_hata():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    yeni = _yeni(tablo, ag, False)
    yeni["tablo"] = yeni["tablo"].iloc[:-1]
    with pytest.raises(gt.GeriyeTestHatasi):
        gm.yaya_akisi_yedi(hucre, y, ozel, yer, [yeni] + eski)


# ------------------------------------------------------------------ B.3 sağlaması
def test_eski_ile_karsilastir_fark_yakalar():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    s = gm.yaya_akisi_yedi(hucre, y, ozel, yer, eski)
    t = copy.deepcopy(s)
    assert gm.eski_ile_karsilastir(s, t) == []
    t["endeks"]["ticari_ofis"]["aralik"]["ust"] += 1e-12
    f = gm.eski_ile_karsilastir(s, t)
    assert len(f) == 1 and "ticari_ofis" in f[0][0]
    t2 = copy.deepcopy(s)
    t2["endeks"]["market_indirim"]["temel_cizgi"]["poi_10dk"]["fark_yorumu"] = "başka"
    t2["skor_ana"]["spearman"] += 0.1
    assert len(gm.eski_ile_karsilastir(s, t2)) == 2


def test_eski_ile_karsilastir_eksik_anahtar_fark_sayilir():
    hucre, y, ozel, yer, eski, tablo, ag = _veri()
    s = gm.yaya_akisi_yedi(hucre, y, ozel, yer, eski)
    t = copy.deepcopy(s)
    del t["endeks"]["yazilim_ofisi"]
    assert gm.eski_ile_karsilastir(t, s)   # yeni sonuçta eski bir endeks yoksa fark sayılır


# ------------------------------------------------------------------ diskteki sonuç ve rapor
def _j():
    if not (_JSON.exists() and _ESKI.exists()):
        pytest.skip("ikinci çalıştırma çıktısı henüz yok")
    return json.loads(_JSON.read_text(encoding="utf-8"))


def test_disk_eski_alti_endeks_donmus_sonucla_birebir():
    j = _j()
    eski = json.loads(_ESKI.read_text(encoding="utf-8"))
    assert gm.eski_ile_karsilastir(j["yaya_akisi"], eski["yaya_akisi"]) == []
    assert j["saglama_b3"]["fark_sayisi"] == 0
    assert j["birimler"]["analiz_birimi"] == eski["birimler"]["analiz_birimi"] == 244
    assert j["meta"]["seed"] == 20261220 and j["meta"]["esik"] == 0.4


def test_disk_karar_esikle_tutarli_yuvarlanmadan_ve_yeni_satir_tek():
    j = _j()
    for ek, e in j["yaya_akisi"]["endeks"].items():
        assert e["karar"] == ("geçti" if e["spearman"] >= 0.4 else "geçmedi")
    assert list(j["yaya_akisi"]["endeks"])[0] == "market_tek"
    assert -1 <= j["yaya_akisi"]["endeks"]["market_tek"]["spearman"] <= 1


def _ic(m):
    on = ("- pytest:", "- ad taramasi:", "- ileriye_kayit --dogrula:", "- market_tek --dogrula:", "- korunan dosyalar sha256:", "- korunan dosyalar:")
    return [s for s in m.splitlines() if not s.startswith(on)]


def test_disk_rapor_kod_ciktisi_ve_zorunlu_icerik():
    j = _j()
    if not _RAPOR.exists():
        pytest.skip("rapor yok")
    metin = gm.rapor_uret(j)
    assert _ic(_RAPOR.read_text(encoding="utf-8")) == _ic(metin)
    assert gm.ZORUNLU_CUMLE in metin
    assert gm.ZORUNLU_CUMLE == ("İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey "
                                "bildiğini kanıtlamaz.")
    dusuk = metin.lower()
    for s in gm.YASAK_SOZCUKLER:
        assert s not in dusuk
    assert "ikinci çalıştırma" in metin and "Önceden bilinenler" in metin and "karar 50" in metin


def test_disk_ilk_tablo_yedi_satir_yanilticilik_notu_yalniz_eski_uc_satirda():
    j = _j()
    metin = gm.rapor_uret(j)
    ust = metin.split("## 2.")[0]
    satirlar = [s for s in ust.splitlines() if s.startswith("| Market") or s.startswith("| Kafe") or s.startswith("| Ticari") or s.startswith("| Yazılım")]
    assert len(satirlar) == 7
    assert sum(YANILTICI in s for s in satirlar) == 3
    for s in satirlar:
        eski_market = s.startswith(("| Market, indirim", "| Market, süpermarket", "| Market, mahalle market"))
        assert (YANILTICI in s) == eski_market
    assert satirlar[0].startswith("| Market |") and YANILTICI not in satirlar[0]
    # Spearman değerleri JSON'dan
    for ek, e in j["yaya_akisi"]["endeks"].items():
        assert gm.s4(e["spearman"]) in ust


def test_disk_rapor_degerler_degisirse_satir_degisir():
    j = _j()
    k = copy.deepcopy(j)
    k["yaya_akisi"]["endeks"]["market_tek"]["spearman"] = 0.5
    k["yaya_akisi"]["endeks"]["market_tek"]["karar"] = "geçti"
    assert gm.rapor_uret(k) != gm.rapor_uret(j)
    assert "| Market | 0,5000" in gm.rapor_uret(k)


def test_ek_blogu_olmayan_metin_ayni_kalir_ve_blok_cikarilir():
    ek = "<!-- EK: karar 50 -->\n> ek metin\n<!-- /EK -->\n\n"
    m = "# Başlık\n\n" + ek + "Gövde\n"
    assert gm.ek_blogunu_cikar(m) == "# Başlık\n\nGövde\n"
    assert gm.ek_blogunu_cikar("# Başlık\n\nGövde\n") == "# Başlık\n\nGövde\n"
