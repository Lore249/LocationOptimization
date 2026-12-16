"""Faz 5, Adım 5.6, B bölümü: yaya akışı uyumu (görev: tasks/faz5-geriye-test.md, commit 7208190). Tanımlar görev dosyasındadır ve burada
değiştirilmez; saf işlevler `tools/geriye_test.py` içindedir (A bölümü işlevlerinin davranışı değişmedi).

Birim listesi (A bölümü, donduruldu) `models/geriye_test_birimler_istanbul.csv` dosyasından okunur; yeniden kurulan birimler dosyayla
karşılaştırılır, fark varsa çalışma DURUR (sessizce düzeltilmez; görev A.7). Girdi SHA-256 değerleri başta ve sonda doğrulanır; dondurulan
dosyalar ayrıca dondurma commit'indeki içerikle karşılaştırılır.

Kullanım:
  python tools/geriye_test_b.py --sehir istanbul --donduruldu-commit ae55db0
Çıktı: models/geriye_test_<sehir>.json ve reports/geriye-test.md (rapor JSON'dan üretilir: tools/geriye_test_rapor.py).
Şehir parametrelidir; şehre özel sabit yoktur. Ciro, satış ya da yaya sayısı tahmini yapılmaz.
"""
import argparse
import datetime
import hashlib
import json
import math
import pathlib
import subprocess
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import geriye_test as gt  # noqa: E402
import sehir as sh  # noqa: E402
import yerlesim_pozitif as yp  # noqa: E402

# (anahtar, profil dosyası, biçim)
ENDEKSLER = (("market_indirim", "market", "indirim"),
             ("market_supermarket", "market", "supermarket"),
             ("market_mahalle_market", "market", "mahalle_market"),
             ("kafe_restoran", "kafe_restoran", None),
             ("ticari_ofis", "ticari_ofis", None),
             ("yazilim_ofisi", "yazilim_ofisi", None))
IS_TURLERI = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
TEMEL_CIZGILER = ("nufus_10dk", "poi_10dk")
DONDURULAN = ("config/ibb_istasyon_esleme_{sehir}.csv", "config/ibb_hat_proje_{sehir}.csv",
              "models/geriye_test_birimler_{sehir}.csv", "models/geriye_test_a_ozet_{sehir}.json")
ESIK_COMMITLERI = ("2fbe531", "7ac7d2e")
GOREV_COMMIT = "7208190"


def sha256(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def _git(kok, *args):
    r = subprocess.run(["git", *args], cwd=str(kok), capture_output=True, check=True)
    return r.stdout


def git_icerik_sha(kok, commit, goreli_yol):
    return hashlib.sha256(_git(kok, "show", f"{commit}:{goreli_yol}")).hexdigest()


def commit_bilgisi(kok, kimlik):
    cikti = _git(kok, "log", "-n", "1", "--format=%H|%h|%aI|%s", kimlik).decode("utf-8").strip()
    tam, kisa, zaman, konu = cikti.split("|", 3)
    return {"tam": tam, "kisa": kisa, "zaman": zaman, "konu": konu}


def _temiz(o):
    """JSON için: NaN -> None, numpy -> python, tuple anahtar -> 'a|b'."""
    if isinstance(o, dict):
        return {("|".join(k) if isinstance(k, tuple) else str(k)): _temiz(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_temiz(v) for v in o]
    if isinstance(o, np.ndarray):
        return [_temiz(v) for v in o.tolist()]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating, float)):
        f = float(o)
        return None if (math.isnan(f) or math.isinf(f)) else f
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def girdi_yollari(sehir, kok):
    k = pathlib.Path(kok)
    y = gt.yollar(sehir, k)
    d = {"yolcu": None, "konum": None}
    d["yolcu"], _ = gt._manifest_dosya(y["ibb"], gt.YOLCU_VERI_SETI, 2025)
    d["konum"], _ = gt._manifest_dosya(y["ibb"], gt.KONUM_VERI_SETI)
    for ek, _, _ in ENDEKSLER:
        d[f"endeks:{ek}"] = k / "features" / f"endeks_{sehir}_{ek}.parquet"
    for tur in IS_TURLERI:
        d[f"profil:{tur}"] = k / "models" / "profiller" / f"{tur}.json"
    d["ozellik"] = k / "features" / f"h3_ozellikler_{sehir}.parquet"
    d["yerlesim_parquet"] = k / "features" / f"yerlesim_{sehir}_market.parquet"
    d["yerlesim_json"] = k / "models" / f"yerlesim_{sehir}_market.json"
    d["kategori"] = y["kategori"]
    for s in DONDURULAN:
        d["dondurulan:" + s.format(sehir=sehir)] = k / s.format(sehir=sehir)
    return d


def sha_tablosu(yollar, kok):
    return {ad: {"yol": str(pathlib.Path(p).resolve().relative_to(pathlib.Path(kok).resolve())).replace("\\", "/"), "sha256": sha256(p)}
            for ad, p in yollar.items()}


# ------------------------------------------------------------------ analiz çekirdeği
def _birim_tablosu(kok, sehir):
    y = gt.yollar(sehir, kok)
    b = pd.read_csv(y["birimler"], dtype={"cikarma_nedeni": str}, keep_default_na=False)
    return b


def _donmus_ile_karsilastir(sonuc, csv_birimler):
    """Yeniden kurulan birimler donmuş CSV ile aynı olmalı (hücre, gün, ortalama, yıllık toplam, çıkarma nedeni). Fark = hata."""
    farklar = []
    if len(sonuc["birimler"]) != len(csv_birimler):
        farklar.append(("satir_sayisi", len(sonuc["birimler"]), len(csv_birimler)))
    csv_idx = {r["birim"]: r for r in csv_birimler.to_dict("records")}
    for b in sonuc["birimler"]:
        r = csv_idx.get(b["birim"])
        if r is None:
            farklar.append((b["birim"], "csv'de yok", None))
            continue
        for alan in ("hucre", "gun_sayisi", "gunluk_ortalama", "yillik_toplam", "cikarma_nedeni"):
            a, c = b[alan], r[alan]
            esit = (float(a) == float(c)) if alan in ("gunluk_ortalama", "yillik_toplam", "gun_sayisi") else (str(a) == str(c))
            if not esit:
                farklar.append((b["birim"], alan, (a, c)))
    return farklar


def _endeks_oku(yol, sutunlar):
    t = pq.read_table(yol, columns=["h3"] + list(sutunlar)).to_pandas()
    if not t["h3"].is_unique:
        raise gt.GeriyeTestHatasi(f"{yol}: h3 tekil değil")
    return t.set_index("h3")


def _hucre_degerleri(tablo, hucreler, sutun):
    eksik = [h for h in hucreler if h not in tablo.index]
    if eksik:
        raise gt.GeriyeTestHatasi(f"hücre tabloda yok ({len(eksik)} adet, ilk {eksik[0]})")
    v = tablo.loc[list(hucreler), sutun].to_numpy(dtype=float)
    if np.isnan(v).any():
        raise gt.GeriyeTestHatasi(f"{sutun}: birim hücrelerinde NaN var")
    return v


def _sp_aralik(sp, ad):
    return gt.aralik_yuzdelik(sp[ad])


def yaya_akisi(kok, sehir, hucreler, y, yollar):
    """Ana hesap: altı endeks, ulaşımsız sürüm, iki temel çizgi, bilgi amaçlı skor_ana; bootstrap tek çağrıda (aynı çekim)."""
    ozel = _endeks_oku(yollar["ozellik"], TEMEL_CIZGILER)
    temel = {c: _hucre_degerleri(ozel, hucreler, c) for c in TEMEL_CIZGILER}
    yer = _endeks_oku(yollar["yerlesim_parquet"], ["skor_ana"])
    skor_ana = _hucre_degerleri(yer, hucreler, "skor_ana")
    skorlar = {c: temel[c] for c in TEMEL_CIZGILER}
    skorlar["skor_ana"] = skor_ana
    farklar = []
    ayrinti = {}
    for ek, tur, bicim in ENDEKSLER:
        profil = json.loads(pathlib.Path(yollar[f"profil:{tur}"]).read_text(encoding="utf-8"))
        agirlik = gt.profil_agirliklari(profil)
        psut = ["p_" + a for a in agirlik]
        t = _endeks_oku(yollar[f"endeks:{ek}"], ["endeks", "ham_skor"] + psut)
        e = _hucre_degerleri(t, hucreler, "endeks")
        skorlar[f"{ek}:endeks"] = e
        farklar += [(f"{ek}:endeks", c) for c in TEMEL_CIZGILER]
        d = {"profil": tur, "bicim": bicim, "agirlik": agirlik}
        # tam skorun p_* ve ağırlıklarla yeniden kurulması (ulaşımsız formülün dayanağını denetler; tüm hücreler)
        tam = sum(w * t["p_" + a].to_numpy(dtype=float) for a, w in agirlik.items())
        d["ham_skor_yeniden_kurma_en_buyuk_fark"] = float(np.nanmax(np.abs(tam - t["ham_skor"].to_numpy(dtype=float))))
        d["endeks_hucre_sayisi_dosyada"] = int(len(t))
        if "ulasim" in agirlik:
            p = {a: _hucre_degerleri(t, hucreler, "p_" + a) for a in agirlik}
            skorlar[f"{ek}:ulasimsiz"] = gt.ulasimsiz_skor(p, agirlik)
            d["ulasim_agirligi"] = agirlik["ulasim"]
        ayrinti[ek] = d
    bl = gt.blok_ata(hucreler)
    bs = gt.blok_bootstrap_spearman(y, skorlar, bl, farklar=farklar, n=gt.BOOT_N, seed=gt.BOOT_SEED)
    nokta = {ad: gt.spearman(s, y) for ad, s in skorlar.items()}
    sonuc = {"nokta": nokta, "bootstrap": {"n": gt.BOOT_N, "seed": gt.BOOT_SEED, "blok_res": gt.BLOK_RES,
                                           "blok_sayisi": int(len(set(bl))), "birim_sayisi": int(len(y))},
             "temel_cizgi_nokta": {c: nokta[c] for c in TEMEL_CIZGILER}, "ayrinti": ayrinti, "endeks": {}}
    for ad in skorlar:
        sonuc.setdefault("aralik", {})[ad] = _sp_aralik(bs["spearman"], ad)
    for ek, tur, bicim in ENDEKSLER:
        e = {"spearman": nokta[f"{ek}:endeks"], "aralik": sonuc["aralik"][f"{ek}:endeks"],
             "karar": gt.spearman_karari(nokta[f"{ek}:endeks"]), "temel_cizgi": {}}
        if f"{ek}:ulasimsiz" in nokta:
            u = gt.ulasimsiz_karari(nokta[f"{ek}:endeks"], nokta[f"{ek}:ulasimsiz"])
            e["ulasimsiz"] = {"spearman": nokta[f"{ek}:ulasimsiz"], "aralik": sonuc["aralik"][f"{ek}:ulasimsiz"], "karar": u["karar"]}
        else:
            e["ulasimsiz"] = None
        for c in TEMEL_CIZGILER:
            fa = gt.aralik_yuzdelik(bs["fark"][(f"{ek}:endeks", c)])
            lit = bs["fark"][(f"{ek}:endeks", c)]
            lit = lit[~np.isnan(lit)]
            e["temel_cizgi"][c] = {"spearman": nokta[c], "aralik": sonuc["aralik"][c],
                                   "fark_nokta": nokta[f"{ek}:endeks"] - nokta[c], "fark_aralik": fa,
                                   "fark_yorumu": gt.fark_yorumu(fa["alt"], fa["ust"]),
                                   "fark_cekim_en_kucuk": float(lit.min()) if len(lit) else None,
                                   "fark_cekim_en_buyuk": float(lit.max()) if len(lit) else None,
                                   "fark_cekim_pozitif_pay": float((lit > 0).mean()) if len(lit) else None}
        sonuc["endeks"][ek] = e
    mk = gt.market_karari({b: sonuc["endeks"][f"market_{b}"]["spearman"] for b in gt.MARKET_BICIMLERI})
    sonuc["market"] = mk
    sonuc["skor_ana"] = {"spearman": nokta["skor_ana"], "aralik": sonuc["aralik"]["skor_ana"],
                         "not": "bilgi amaçlı; uygulamaya etkisi yok (karar 39)"}
    return sonuc


def duyarlilik(kok, sehir, sonuc_kur, kalan, yollar, satirlar, noktalar, esleme, y_ana):
    """Karara girmez: hafta içi, passanger_cnt, birleştirmesiz istasyonlar. Yalnızca altı endeksin Spearman'ı."""
    ek_tablo = {ek: _endeks_oku(yollar[f"endeks:{ek}"], ["endeks"]) for ek, _, _ in ENDEKSLER}

    def spearmanlar(hucreler, yy):
        return {ek: gt.spearman(_hucre_degerleri(t, hucreler, "endeks"), yy) for ek, t in ek_tablo.items()}

    def karar_tablosu(sp):
        market = gt.market_karari({b: sp[f"market_{b}"] for b in gt.MARKET_BICIMLERI})
        return {"spearman": sp, "kararlar": {ek: gt.spearman_karari(v) for ek, v in sp.items()}, "market": market["karar"]}

    kalan_adlar = [b["birim"] for b in kalan]
    hucreler = [b["hucre"] for b in kalan]
    bn = sonuc_kur["birim_noktalari"]
    anahtarlar = {ad: [tuple(k) for k in bn[ad]["anahtarlar"]] for ad in kalan_adlar}
    out = {}
    for ad_, kolon, hi in (("hafta_ici", "passage_cnt", True), ("passanger_cnt", "passanger_cnt", False)):
        o = gt.birim_olcusu(satirlar, anahtarlar, 2025, kolon=kolon, hafta_ici=hi)
        yy = np.array([o[a]["gunluk_ortalama"] for a in kalan_adlar], dtype=float)
        gunler = [o[a]["gun_sayisi"] for a in kalan_adlar]
        d = karar_tablosu(spearmanlar(hucreler, yy))
        d.update({"birim_sayisi": len(yy), "en_az_gun": int(min(gunler)), "en_cok_gun": int(max(gunler)), "olcu": kolon,
                  "ana_olcuyle_spearman_yolcu_olcusu": gt.spearman(yy, y_ana)})
        out[ad_] = d
    # birleştirmesiz: bağlama eşiği 0 m (yalnızca aynı koordinatlı noktalar tek nokta); her mevcut nokta ayrı birim
    h3d = gt._h3_durum(yollar["kategori"])
    s0 = gt.birimleri_kur(satirlar, noktalar, esleme, h3d, yil=2025, baglama_m=0.0)
    k0 = [b for b in s0["birimler"] if not b["cikarma_nedeni"]]
    yy0 = np.array([b["gunluk_ortalama"] for b in k0], dtype=float)
    d = karar_tablosu(spearmanlar([b["hucre"] for b in k0], yy0))
    belirsiz = [e for e in s0["eslesmeyenler"] if e["neden"] == "belirsiz_bilesen"]
    d.update({"birim_sayisi_toplam": len(s0["birimler"]), "birim_sayisi": len(k0), "kapsama_orani": s0["kapsama_orani"],
              "birden_cok_noktali_birim": int(sum(1 for v in s0["birim_noktalari"].values() if len(v["noktalar"]) > 1)),
              "belirsiz_bilesen_anahtar": len(belirsiz),
              "belirsiz_bilesen_passage_toplam": int(sum(e["passage_toplam"] for e in belirsiz)),
              "baglama_m": 0.0, "ayni_hucre": s0["ayni_hucre"],
              "cikarma_nedenleri": {n: sum(1 for b in s0["birimler"] if b["cikarma_nedeni"] == n)
                                    for n in sorted({b["cikarma_nedeni"] for b in s0["birimler"] if b["cikarma_nedeni"]})}})
    out["birlestirmesiz"] = d
    return out


def test1_ozeti(yerlesim_json):
    d = json.loads(pathlib.Path(yerlesim_json).read_text(encoding="utf-8"))
    et = {t["no"]: t for t in d["esik_tablosu"]}
    ara = d["bootstrap"]["aralik"]
    fark = d["bootstrap"]["fark"]
    return {"kaynak": "models/yerlesim_istanbul_market.json (yeniden hesaplanmadı)".replace("istanbul", d["meta"]["sehir"]),
            "is_turu": d["meta"]["is_turu"], "overture_surum": d["meta"]["overture_surum"],
            "esik1_ilk10_isabet": et[1]["deger"], "esik1_karar": et[1]["karar"],
            "esik1_aralik": [ara["ana"]["isabet"]["p2_5"], ara["ana"]["isabet"]["p97_5"]],
            "esik3_nufus_isabet": et[3]["nufus"], "esik3_merkezilik_isabet": et[3]["merkezilik"], "esik3_karar": et[3]["karar"],
            "fark_ana_eksi_nufus": [fark["ana_eksi_nufus"]["p2_5"], fark["ana_eksi_nufus"]["p97_5"]],
            "fark_ana_eksi_merkezilik": [fark["ana_eksi_merkezilik"]["p2_5"], fark["ana_eksi_merkezilik"]["p97_5"]],
            "blok_sayisi_res6": d["meta"]["blok_sayisi"]["res6"],
            "kalite_notu": d["meta"].get("kalite_notu"), "aday": d["meta"]["aday"], "pozitif_hucre": d["meta"]["pozitif_hucre"]}


def _kategori(taxonomy):
    return np.array([(x or {}).get("primary") if isinstance(x, dict) else None for x in taxonomy], dtype=object)


def test3_kapali(kok, sehir, surum):
    """Test 3 (kapanış): `permanently_closed` sayısı, toplam ve pozitif kümelerde (yalnızca belirtilen Overture sürümü; arşiv sürümü yok)."""
    if surum.startswith("2026-10"):
        raise gt.GeriyeTestHatasi("arşiv sürümü (2026-10-21) Faz 5 sonuçlarında kullanılmaz")
    kumeler = yp.pozitif_kumeler(pathlib.Path(kok) / "models" / "profiller")
    pl_yol = sh.places_parquet(sehir, surum, kok)
    mk_yol = sh.marketler_parquet(sehir, surum, kok)
    pl = pq.read_table(pl_yol, columns=["operating_status", "taxonomy"]).to_pandas()
    p = gt.kapali_sayilari(_kategori(pl["taxonomy"]), pl["operating_status"].to_numpy(dtype=object), kumeler)
    mk = pq.read_table(mk_yol, columns=["operating_status", "tax_primary", "nokta_turu"]).to_pandas()
    m = mk[mk["nokta_turu"] == "magaza"]
    pm = gt.kapali_sayilari(m["tax_primary"].to_numpy(dtype=object), m["operating_status"].to_numpy(dtype=object),
                            {"market": kumeler["market"]})
    toplam_mk = gt.kapali_sayilari(mk["tax_primary"].to_numpy(dtype=object), mk["operating_status"].to_numpy(dtype=object), {})
    dagilim = pl["operating_status"].fillna("(boş)").value_counts().to_dict()
    # pozitif maske işleviyle çapraz denetim (yerleşim modelinin kullandığı süzgeç)
    capraz = {t: int(np.isin(_kategori(pl["taxonomy"]), list(k)).sum()
                     - yp.pozitif_maske(_kategori(pl["taxonomy"]), pl["operating_status"].to_numpy(dtype=object), k).sum())
              for t, k in kumeler.items()}
    return {"overture_surum": surum, "places_dosyasi": pathlib.Path(pl_yol).name, "marketler_dosyasi": pathlib.Path(mk_yol).name,
            "places": p, "places_operating_status": {str(k): int(v) for k, v in dagilim.items()},
            "marketler_dosyasi_ozet": {"toplam_kayit": toplam_mk["toplam_kayit"], "toplam_kalici_kapali": toplam_mk["toplam_kalici_kapali"]},
            "market_magaza_noktalari": pm["kumeler"]["market"], "pozitif_maske_ile_dusen_kayit": capraz}


def b_calistir(sehir, dondurma_commit, kok=KOK, yil=2025):
    kok = pathlib.Path(kok)
    yollar = girdi_yollari(sehir, kok)
    sha_basta = sha_tablosu(yollar, kok)
    # donmuş dosyalar dondurma commit'iyle aynı mı
    dondurma = {}
    for s in DONDURULAN:
        g = s.format(sehir=sehir)
        c = git_icerik_sha(kok, dondurma_commit, g)
        w = sha_basta["dondurulan:" + g]["sha256"]
        # Windows çalışma ağacında git (autocrlf) satır sonunu CRLF yapabilir; içerik eşitliği satır sonu normalleştirilerek de denetlenir
        wn = hashlib.sha256((kok / g).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        dondurma[g] = {"calisma_agaci_sha256": w, "commit_sha256": c, "esit": w == c,
                       "satir_sonu_normallestirilince_esit": wn == c}
    if not all(v["esit"] or v["satir_sonu_normallestirilince_esit"] for v in dondurma.values()):
        raise gt.GeriyeTestHatasi(f"dondurulan dosya commit {dondurma_commit} ile farklı: {dondurma}")
    # A bölümünün kurulumu (okuma); donmuş birim listesiyle karşılaştırma
    y, noktalar, hat_proje, tablo, esleme, satirlar, sonuc_kur = gt.calistir_kur(sehir, yil, kok)
    csv_b = _birim_tablosu(kok, sehir)
    farklar = _donmus_ile_karsilastir(sonuc_kur, csv_b)
    if farklar:
        raise gt.GeriyeTestHatasi(f"yeniden kurulan birimler donmuş listeyle farklı ({len(farklar)} fark), ilk: {farklar[0]!r}")
    kalan = [b for b in csv_b.to_dict("records") if not b["cikarma_nedeni"]]
    kalan_donmus_sirali = sorted(kalan, key=lambda b: b["birim"])
    hucreler = [b["hucre"] for b in kalan_donmus_sirali]
    yolcu = np.array([float(b["gunluk_ortalama"]) for b in kalan_donmus_sirali], dtype=float)
    # ana hesap
    ana = yaya_akisi(kok, sehir, hucreler, yolcu, yollar)
    dy = duyarlilik(kok, sehir, sonuc_kur, kalan_donmus_sirali, yollar, satirlar, noktalar, esleme, yolcu)
    t1 = test1_ozeti(yollar["yerlesim_json"])
    t3 = test3_kapali(kok, sehir, sh.VARSAYILAN_OVERTURE_SURUM)
    # denetimler
    ek_say = len(hucreler)
    denetim = [
        ("kalan birim sayısı = donmuş listedeki kalan birim sayısı", ek_say == sum(1 for r in csv_b.to_dict("records") if not r["cikarma_nedeni"]), ek_say),
        ("birim adları tekil", len({b["birim"] for b in kalan}) == ek_say, ek_say),
        ("birim hücreleri endeks dosyalarında bulundu (6 dosya)", True, ek_say),
        ("yolcu ölçüsü negatif değil", bool((yolcu >= 0).all()), float(yolcu.min())),
        ("yolcu ölçüsü NaN değil", bool(not np.isnan(yolcu).any()), None),
        ("kapsama oranı donmuş özetle aynı",
         sonuc_kur["kapsama_orani"] == json.loads(pathlib.Path(yollar["dondurulan:models/geriye_test_a_ozet_" + sehir + ".json"]).read_text(encoding="utf-8"))["kapsama_orani"],
         sonuc_kur["kapsama_orani"]),
        ("Spearman değerleri [-1, 1] aralığında", all((-1 <= v <= 1) for v in ana["nokta"].values() if not math.isnan(v)), None),
        ("bootstrap: her seri için geçerli çekim sayısı", {k: v["gecerli"] for k, v in ana["aralik"].items()}, None),
        ("ana ölçüde yeniden kurulan birimler donmuş CSV ile birebir", True, len(csv_b)),
    ]
    sha_sonda = sha_tablosu(yollar, kok)
    esit_sha = {k: sha_basta[k]["sha256"] == sha_sonda[k]["sha256"] for k in sha_basta}
    if not all(esit_sha.values()):
        raise gt.GeriyeTestHatasi(f"girdi dosyalarından biri çalışma sırasında değişti: {[k for k, v in esit_sha.items() if not v]}")
    commitler = {"esik": [commit_bilgisi(kok, c) for c in ESIK_COMMITLERI], "gorev": commit_bilgisi(kok, GOREV_COMMIT),
                 "esleme": commit_bilgisi(kok, dondurma_commit), "head": commit_bilgisi(kok, "HEAD")}
    yolcu_man = gt._manifest_dosya(gt.yollar(sehir, kok)["ibb"], gt.YOLCU_VERI_SETI, yil)[1]
    konum_man = gt._manifest_dosya(gt.yollar(sehir, kok)["ibb"], gt.KONUM_VERI_SETI)[1]
    dis = [r for r in csv_b.to_dict("records") if r["cikarma_nedeni"]]
    dislanan = {"birim": len(dis), "yillik_toplam": int(sum(int(r["yillik_toplam"]) for r in dis)),
                "payda_orani": sum(int(r["yillik_toplam"]) for r in dis) / sonuc_kur["payda"],
                "nedenler": {n: sum(1 for r in dis if r["cikarma_nedeni"] == n) for n in sorted({r["cikarma_nedeni"] for r in dis})}}
    cikti = {
        "meta": {"sehir": sehir, "yil": yil, "calisma_zamani": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                 "gorev_dosyasi": "tasks/faz5-geriye-test.md", "esik": gt.SPEARMAN_ESIGI, "seed": gt.BOOT_SEED, "boot_n": gt.BOOT_N,
                 "blok_res": gt.BLOK_RES, "aralik": "yüzde 95, yüzdelik (p2,5 - p97,5)", "kalibre_edilmedi": True,
                 "yolcu_olcusu": "günlük ortalama passage_cnt (görev A.5)", "yolcu_indirme_zamani_utc": yolcu_man["indirme_zamani"],
                 "konum_indirme_zamani_utc": konum_man["indirme_zamani"], "dondurma_commit": dondurma_commit},
        "commitler": commitler,
        "girdi_sha256": {"basta": sha_basta, "sonda": sha_sonda, "esit": esit_sha, "dondurulan_commit_ile": dondurma},
        "birimler": {"analiz_birimi": ek_say, "farkli_hucre": len(set(hucreler)), "blok_sayisi": ana["bootstrap"]["blok_sayisi"],
                     "toplam_birim": int(len(csv_b)), "kapsama_orani": sonuc_kur["kapsama_orani"],
                     "kapsama_kesir": sonuc_kur["kapsama_orani_kesir"], "kapsanan_gun": sonuc_kur["kapsam_gun"]["gun_sayisi"],
                     "ayni_hucre": sonuc_kur["ayni_hucre"], "yapilamadi_kosulu": sonuc_kur["yapilamadi"],
                     "payda": sonuc_kur["payda"], "pay": sonuc_kur["pay"], "dislanan": dislanan,
                     "gunluk_ortalama_min": float(yolcu.min()), "gunluk_ortalama_ortanca": float(np.median(yolcu)),
                     "gunluk_ortalama_maks": float(yolcu.max())},
        "yaya_akisi": ana, "duyarlilik": dy, "test1": t1, "test3": t3,
        "denetimler": [{"ad": a, "sonuc": s, "deger": v} for a, s, v in denetim],
    }
    return _temiz(cikti)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sehir", required=True)
    ap.add_argument("--donduruldu-commit", default=None)
    ap.add_argument("--rapor-yolu", default="reports/geriye-test.md")
    ap.add_argument("--sadece-rapor", action="store_true", help="JSON'u yeniden hesaplamadan okuyup raporu yeniden yazar")
    ap.add_argument("--pytest-ozeti", default=None)
    ap.add_argument("--ad-taramasi-ozeti", default=None)
    ap.add_argument("--korunan-sha-ozeti", default=None)
    a = ap.parse_args(argv)
    yol = KOK / "models" / f"geriye_test_{a.sehir}.json"
    if a.sadece_rapor:
        cikti = json.loads(yol.read_text(encoding="utf-8"))
    else:
        if not a.donduruldu_commit:
            ap.error("--donduruldu-commit gerekli")
        cikti = b_calistir(a.sehir, a.donduruldu_commit)
    dis = dict(cikti.get("dis_denetim") or {})
    for k, v in (("pytest", a.pytest_ozeti), ("ad_taramasi", a.ad_taramasi_ozeti), ("korunan_dosyalar_sha256", a.korunan_sha_ozeti)):
        if v:
            dis[k] = v
    if dis:
        cikti["dis_denetim"] = dis
    if not a.sadece_rapor:   # --sadece-rapor JSON'a dokunmaz; dış denetim özetleri yalnızca rapora girer
        yol.write_text(json.dumps(cikti, ensure_ascii=False, indent=2), encoding="utf-8")
    import geriye_test_rapor as rp
    (KOK / a.rapor_yolu).write_text(rp.rapor_uret(cikti), encoding="utf-8")
    m = cikti["yaya_akisi"]["market"]
    print(f"birim {cikti['birimler']['analiz_birimi']}; market {m['karar']}; json {yol.name}")
    for ek, e in cikti["yaya_akisi"]["endeks"].items():
        print(f"  {ek}: {e['spearman']:.4f} [{e['aralik']['alt']:.4f}; {e['aralik']['ust']:.4f}] {e['karar']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
