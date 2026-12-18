"""Faz 5, Adım 5.6, B bölümü, ikinci çalıştırma: yaya akışı uyumu, tek "Market" endeksi (karar 50; görev: tasks/faz5-market-tek.md, B).

Yöntem `tasks/faz5-geriye-test.md` B bölümünün aynısıdır: dondurulan birim listesi (`models/geriye_test_birimler_<şehir>.csv`), günlük ortalama
`passage_cnt`, Spearman >= 0,4 (yuvarlanmadan), 50 birim / %80 sınırı, blok bootstrap (1.000 çekim, seed 20261220, çözünürlük 6 blok), iki temel çizgi
(`nufus_10dk`, `poi_10dk`), aynı duyarlılıklar. İSTİSNA: o bölümün market kuralı (karar 43, 3/3) yeni endekse uygulanmaz; yeni "Market" satırı tek eşikle
karara bağlanır (karar 50). Yeni endekste `ulasim` bileşeni yoktur; ulaşımsız sürüm yoktur. Eski altı endeksin değerleri aynı kodla yeniden üretilir ve
`models/geriye_test_<şehir>.json` ile birebir karşılaştırılır (B.3); tutmazsa çalışma durur ve hiçbir dosya yazılmaz.

Eski dosyalara yazılmaz. `tools/geriye_test_b.py` içindeki işlevler yalnızca içe aktarılır; `geriye_test_b.main` çalıştırılmaz.

Kullanım:
  python tools/geriye_test_market_tek.py --sehir istanbul --donduruldu-commit ae55db0       # hesapla; yeni dosyaları yaz (var olanı ezmez)
  python tools/geriye_test_market_tek.py --sehir istanbul --sadece-rapor [--pytest-ozeti ...] # raporu JSON'dan yeniden yaz (hesap yok)
Çıktı: models/geriye_test_market_tek_<şehir>.json ve reports/geriye-test-market-tek.md. Şehre özel sabit yoktur. Ciro, satış ya da yaya sayısı tahmini yapılmaz.
"""
import argparse
import datetime
import hashlib
import json
import math
import pathlib
import re
import sys

import numpy as np
import pandas as pd

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import geriye_test as gt  # noqa: E402
import geriye_test_b as gb  # noqa: E402
import geriye_test_rapor as rp  # noqa: E402
import market_tek as mt  # noqa: E402

YENI_ANAHTAR = "market_tek"
YENI_PROFIL = "models/profiller_v2/market.json"
ESKI_ANAHTARLAR = tuple(k for k, _, _ in gb.ENDEKSLER)
SIRA = (YENI_ANAHTAR,) + ESKI_ANAHTARLAR
ESKI_MARKET = ("market_indirim", "market_supermarket", "market_mahalle_market")
YANILTICI = mt.ESKI_YANILTICI_NOT
ZORUNLU_CUMLE = rp.ZORUNLU_CUMLE
YASAK_SOZCUKLER = rp.YASAK_SOZCUKLER
KARAR50_COMMIT = "c47808b"
YENI_ENDEKS_COMMIT = "3531c0b"
RAPOR_YOLU = "reports/geriye-test-market-tek.md"
ETIKET = {YENI_ANAHTAR: "Market", "market_indirim": "Market, indirim", "market_supermarket": "Market, süpermarket",
          "market_mahalle_market": "Market, mahalle market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis",
          "yazilim_ofisi": "Yazılım ofisi"}
s4, sp, ar, tri, yuzde, liste = rp.s4, rp.sp, rp.ar, rp.tri, rp.yuzde, rp.liste
EK_DESENI = re.compile(r"<!-- EK: karar 50 -->.*?<!-- /EK -->\n\n", re.S)


def ek_blogunu_cikar(metin):
    """`<!-- EK: karar 50 -->` ... `<!-- /EK -->` bloğunu (ve ardındaki boş satırı) çıkarır; başka hiçbir şeye dokunmaz."""
    return EK_DESENI.sub("", metin)


def satir_karari(deger):
    """Yeni tek Market satırı: tek eşik, yuvarlanmadan (karar 50; karar 43'ün 3/3 kuralı uygulanmaz)."""
    return gt.spearman_karari(deger)


# ------------------------------------------------------------------ analiz çekirdeği (bellekte; saf)
def yaya_akisi_yedi(hucreler, y, ozel, yer, endeksler):
    """`geriye_test_b.yaya_akisi` ile aynı hesap, bellekteki tablolarla. endeksler: [{anahtar, agirlik, tablo}] (tablo: h3 indeksli; endeks, ham_skor,
    p_* sütunları). Aynı çekim bütün seriler için kullanılır (çekim yalnızca blok yapısına bağlıdır; seri eklemek eski serilerin sonucunu değiştirmez)."""
    temel = {c: gb._hucre_degerleri(ozel, hucreler, c) for c in gb.TEMEL_CIZGILER}
    skorlar = {c: temel[c] for c in gb.TEMEL_CIZGILER}
    skorlar["skor_ana"] = gb._hucre_degerleri(yer, hucreler, "skor_ana")
    farklar, ayrinti = [], {}
    for e in endeksler:
        ek, agirlik, t = e["anahtar"], e["agirlik"], e["tablo"]
        skorlar[f"{ek}:endeks"] = gb._hucre_degerleri(t, hucreler, "endeks")
        farklar += [(f"{ek}:endeks", c) for c in gb.TEMEL_CIZGILER]
        tam = sum(w * t["p_" + a].to_numpy(dtype=float) for a, w in agirlik.items())
        d = {"agirlik": agirlik, "ham_skor_yeniden_kurma_en_buyuk_fark": float(np.nanmax(np.abs(tam - t["ham_skor"].to_numpy(dtype=float)))),
             "endeks_hucre_sayisi_dosyada": int(len(t))}
        if "ulasim" in agirlik:
            p = {a: gb._hucre_degerleri(t, hucreler, "p_" + a) for a in agirlik}
            skorlar[f"{ek}:ulasimsiz"] = gt.ulasimsiz_skor(p, agirlik)
            d["ulasim_agirligi"] = agirlik["ulasim"]
        ayrinti[ek] = d
    bl = gt.blok_ata(hucreler)
    bs = gt.blok_bootstrap_spearman(y, skorlar, bl, farklar=farklar, n=gt.BOOT_N, seed=gt.BOOT_SEED)
    nokta = {ad: gt.spearman(s, y) for ad, s in skorlar.items()}
    aralik = {ad: gt.aralik_yuzdelik(bs["spearman"][ad]) for ad in skorlar}
    sonuc = {"nokta": nokta, "bootstrap": {"n": gt.BOOT_N, "seed": gt.BOOT_SEED, "blok_res": gt.BLOK_RES, "blok_sayisi": int(len(set(bl))),
                                           "birim_sayisi": int(len(y))},
             "temel_cizgi_nokta": {c: nokta[c] for c in gb.TEMEL_CIZGILER}, "ayrinti": ayrinti, "endeks": {}, "aralik": aralik}
    for e in endeksler:
        ek = e["anahtar"]
        o = {"spearman": nokta[f"{ek}:endeks"], "aralik": aralik[f"{ek}:endeks"], "karar": satir_karari(nokta[f"{ek}:endeks"]), "temel_cizgi": {}}
        if f"{ek}:ulasimsiz" in nokta:
            u = gt.ulasimsiz_karari(nokta[f"{ek}:endeks"], nokta[f"{ek}:ulasimsiz"])
            o["ulasimsiz"] = {"spearman": nokta[f"{ek}:ulasimsiz"], "aralik": aralik[f"{ek}:ulasimsiz"], "karar": u["karar"]}
        else:
            o["ulasimsiz"] = None
        for c in gb.TEMEL_CIZGILER:
            fark = bs["fark"][(f"{ek}:endeks", c)]
            fa = gt.aralik_yuzdelik(fark)
            lit = fark[~np.isnan(fark)]
            o["temel_cizgi"][c] = {"spearman": nokta[c], "aralik": aralik[c], "fark_nokta": nokta[f"{ek}:endeks"] - nokta[c], "fark_aralik": fa,
                                   "fark_yorumu": gt.fark_yorumu(fa["alt"], fa["ust"]),
                                   "fark_cekim_en_kucuk": float(lit.min()) if len(lit) else None,
                                   "fark_cekim_en_buyuk": float(lit.max()) if len(lit) else None,
                                   "fark_cekim_pozitif_pay": float((lit > 0).mean()) if len(lit) else None}
        sonuc["endeks"][ek] = o
    if all(k in sonuc["endeks"] for k in ESKI_MARKET):
        sonuc["market"] = gt.market_karari({b: sonuc["endeks"][f"market_{b}"]["spearman"] for b in gt.MARKET_BICIMLERI})
    sonuc["skor_ana"] = {"spearman": nokta["skor_ana"], "aralik": aralik["skor_ana"], "not": "bilgi amaçlı; uygulamaya etkisi yok (karar 39)"}
    return sonuc


def _yaprak_farklar(yol, a, b, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append((f"{yol}/{k}", a.get(k, "<yok>"), b.get(k, "<yok>")))
            else:
                _yaprak_farklar(f"{yol}/{k}", a[k], b[k], out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, z) in enumerate(zip(a, b)):
            _yaprak_farklar(f"{yol}[{i}]", x, z, out)
    elif a != b:
        out.append((yol, a, b))


def eski_ile_karsilastir(yeni, eski):
    """B.3: `eski` (donmuş `geriye_test_<şehir>.json` içindeki `yaya_akisi`) içindeki her eski endeks için yeni sonuçla BİREBİR eşitlik (Spearman, aralık,
    karar, ulaşımsız, temel çizgi alanları, karar 43 market sonucu, skor_ana, temel çizgi noktaları, bootstrap künyesi). Döner: [(yol, yeni, eski)]; boşsa tutuyor."""
    a, b = gb._temiz(yeni), gb._temiz(eski)
    out = []
    for ek in b["endeks"]:
        if ek not in a["endeks"]:
            out.append((f"endeks/{ek}", "<yok>", "<var>"))
            continue
        _yaprak_farklar(f"endeks/{ek}", a["endeks"][ek], b["endeks"][ek], out)
        for alan in ("agirlik", "ham_skor_yeniden_kurma_en_buyuk_fark", "endeks_hucre_sayisi_dosyada", "ulasim_agirligi"):
            if alan in b.get("ayrinti", {}).get(ek, {}):
                _yaprak_farklar(f"ayrinti/{ek}/{alan}", a.get("ayrinti", {}).get(ek, {}).get(alan, "<yok>"), b["ayrinti"][ek][alan], out)
    for k in ("market", "skor_ana", "temel_cizgi_nokta", "bootstrap"):
        if k in b:
            _yaprak_farklar(k, a.get(k, "<yok>"), b[k], out)
    return out


def duyarlilik_yedi(sonuc_kur, kalan, ek_tablolari, kategori_yolu, satirlar, noktalar, esleme, y_ana):
    """`geriye_test_b.duyarlilik` ile aynı üç duyarlılık, yedi endeks için (karara girmez). ek_tablolari: {anahtar: DataFrame(h3 indeksli, endeks)}."""
    def spearmanlar(hucreler, yy):
        return {ek: gt.spearman(gb._hucre_degerleri(t, hucreler, "endeks"), yy) for ek, t in ek_tablolari.items()}

    def karar_tablosu(s):
        out = {"spearman": s, "kararlar": {ek: satir_karari(v) for ek, v in s.items()}}
        if all(k in s for k in ESKI_MARKET):
            out["market_43"] = gt.market_karari({b: s[f"market_{b}"] for b in gt.MARKET_BICIMLERI})["karar"]
        return out

    adlar = [b["birim"] for b in kalan]
    hucreler = [b["hucre"] for b in kalan]
    bn = sonuc_kur["birim_noktalari"]
    anahtarlar = {ad: [tuple(k) for k in bn[ad]["anahtarlar"]] for ad in adlar}
    out = {}
    for ad_, kolon, hi in (("hafta_ici", "passage_cnt", True), ("passanger_cnt", "passanger_cnt", False)):
        o = gt.birim_olcusu(satirlar, anahtarlar, 2025, kolon=kolon, hafta_ici=hi)
        yy = np.array([o[a]["gunluk_ortalama"] for a in adlar], dtype=float)
        gunler = [o[a]["gun_sayisi"] for a in adlar]
        d = karar_tablosu(spearmanlar(hucreler, yy))
        d.update({"birim_sayisi": len(yy), "en_az_gun": int(min(gunler)), "en_cok_gun": int(max(gunler)), "olcu": kolon,
                  "ana_olcuyle_spearman_yolcu_olcusu": gt.spearman(yy, y_ana)})
        out[ad_] = d
    h3d = gt._h3_durum(kategori_yolu)
    s0 = gt.birimleri_kur(satirlar, noktalar, esleme, h3d, yil=2025, baglama_m=0.0)
    k0 = [b for b in s0["birimler"] if not b["cikarma_nedeni"]]
    yy0 = np.array([b["gunluk_ortalama"] for b in k0], dtype=float)
    d = karar_tablosu(spearmanlar([b["hucre"] for b in k0], yy0))
    d.update({"birim_sayisi_toplam": len(s0["birimler"]), "birim_sayisi": len(k0), "kapsama_orani": s0["kapsama_orani"], "baglama_m": 0.0})
    out["birlestirmesiz"] = d
    return out


# ------------------------------------------------------------------ çalıştırıcı
def _yeni_yollar(sehir, kok):
    k = pathlib.Path(kok)
    return {"endeks:market_tek": k / "features" / f"endeks_market_tek_{sehir}.parquet",
            "profil:market_tek": k / YENI_PROFIL,
            "ozellik:market_tek": k / "features" / f"market_tek_ozellik_{sehir}.parquet",
            "kayit:ileriye_market_tek": k / "models" / f"ileriye_kayit_market_tek_{sehir}.json",
            "sonuc:eski": k / "models" / f"geriye_test_{sehir}.json"}


def calistir(sehir, dondurma_commit, kok=KOK, yil=2025):
    kok = pathlib.Path(kok)
    yollar = gb.girdi_yollari(sehir, kok)
    yeni_y = _yeni_yollar(sehir, kok)
    yollar.update(yeni_y)
    cikis = kok / "models" / f"geriye_test_market_tek_{sehir}.json"
    if cikis.exists():
        raise gt.GeriyeTestHatasi(f"{cikis.name} var; ezilmez")
    sha_basta = gb.sha_tablosu(yollar, kok)
    eski = json.loads(yeni_y["sonuc:eski"].read_text(encoding="utf-8"))
    # 1) girdiler ilk çalıştırmadakiyle aynı mı
    ayni_girdi = {k: sha_basta[k]["sha256"] == eski["girdi_sha256"]["basta"][k]["sha256"] for k in eski["girdi_sha256"]["basta"]}
    if not all(ayni_girdi.values()):
        raise gt.GeriyeTestHatasi(f"girdi dosyası ilk çalıştırmadan farklı: {[k for k, v in ayni_girdi.items() if not v]}")
    # 2) yeni endeks dosyası ikinci kayıttaki SHA-256 ile aynı mı
    kayit = json.loads(yeni_y["kayit:ileriye_market_tek"].read_text(encoding="utf-8"))
    kayit_sha = {d["yol"]: d["sha256"] for d in kayit["dosyalar"]}
    yeni_sha = {"endeks:market_tek": "features/endeks_market_tek_%s.parquet" % sehir, "ozellik:market_tek": "features/market_tek_ozellik_%s.parquet" % sehir,
                "profil:market_tek": YENI_PROFIL}
    kayitla = {}
    for ad, yol in yeni_sha.items():
        kayitla[yol] = {"calisma_agaci": sha_basta[ad]["sha256"], "kayit": kayit_sha[yol], "esit": sha_basta[ad]["sha256"] == kayit_sha[yol]}
    if not all(v["esit"] for v in kayitla.values()):
        raise gt.GeriyeTestHatasi(f"yeni dosya ikinci kayıttakinden farklı: {kayitla}")
    # 3) dondurulan dosyalar dondurma commit'iyle aynı mı
    dondurma = {}
    for s in gb.DONDURULAN:
        g = s.format(sehir=sehir)
        c = gb.git_icerik_sha(kok, dondurma_commit, g)
        w = sha_basta["dondurulan:" + g]["sha256"]
        wn = hashlib.sha256((kok / g).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        dondurma[g] = {"calisma_agaci_sha256": w, "commit_sha256": c, "esit": w == c, "satir_sonu_normallestirilince_esit": wn == c}
    if not all(v["esit"] or v["satir_sonu_normallestirilince_esit"] for v in dondurma.values()):
        raise gt.GeriyeTestHatasi(f"dondurulan dosya commit {dondurma_commit} ile farklı: {dondurma}")
    # 4) birim kurulumu ve donmuş listeyle karşılaştırma
    y_, noktalar, hat_proje, tablo, esleme, satirlar, sonuc_kur = gt.calistir_kur(sehir, yil, kok)
    csv_b = gb._birim_tablosu(kok, sehir)
    farklar = gb._donmus_ile_karsilastir(sonuc_kur, csv_b)
    if farklar:
        raise gt.GeriyeTestHatasi(f"yeniden kurulan birimler donmuş listeyle farklı ({len(farklar)} fark), ilk: {farklar[0]!r}")
    kalan = sorted([b for b in csv_b.to_dict("records") if not b["cikarma_nedeni"]], key=lambda b: b["birim"])
    hucreler = [b["hucre"] for b in kalan]
    yolcu = np.array([float(b["gunluk_ortalama"]) for b in kalan], dtype=float)
    # 5) tablolar
    ozel = gb._endeks_oku(yollar["ozellik"], gb.TEMEL_CIZGILER)
    yer = gb._endeks_oku(yollar["yerlesim_parquet"], ["skor_ana"])
    endeksler, ek_tablolari = [], {}
    yeni_profil = json.loads(pathlib.Path(yeni_y["profil:market_tek"]).read_text(encoding="utf-8"))
    ag_yeni = gt.profil_agirliklari(yeni_profil)
    sirali = [(YENI_ANAHTAR, ag_yeni, yeni_y["endeks:market_tek"])]
    for ek, tur, _ in gb.ENDEKSLER:
        profil = json.loads(pathlib.Path(yollar[f"profil:{tur}"]).read_text(encoding="utf-8"))
        sirali.append((ek, gt.profil_agirliklari(profil), yollar[f"endeks:{ek}"]))
    for ek, ag, yol in sirali:
        t = gb._endeks_oku(yol, ["endeks", "ham_skor"] + ["p_" + a for a in ag])
        endeksler.append({"anahtar": ek, "agirlik": ag, "tablo": t})
        ek_tablolari[ek] = t[["endeks"]]
    ana = yaya_akisi_yedi(hucreler, yolcu, ozel, yer, endeksler)
    dy = duyarlilik_yedi(sonuc_kur, kalan, ek_tablolari, yollar["kategori"], satirlar, noktalar, esleme, yolcu)
    # 6) B.3 sağlaması
    f_ana = eski_ile_karsilastir(ana, eski["yaya_akisi"])
    f_dy = []
    for v, d in eski["duyarlilik"].items():
        for ek in ESKI_ANAHTARLAR:
            if dy[v]["spearman"][ek] != d["spearman"][ek]:
                f_dy.append((f"{v}/{ek}", dy[v]["spearman"][ek], d["spearman"][ek]))
            if dy[v]["kararlar"][ek] != d["kararlar"][ek]:
                f_dy.append((f"{v}/{ek}/karar", dy[v]["kararlar"][ek], d["kararlar"][ek]))
        if "market_43" in dy[v] and dy[v]["market_43"] != d["market"]:
            f_dy.append((f"{v}/market", dy[v]["market_43"], d["market"]))
    if f_ana or f_dy:
        raise gt.GeriyeTestHatasi(f"B.3 sağlaması tutmadı: ana {len(f_ana)} fark (ilk: {f_ana[:3]!r}); duyarlılık {len(f_dy)} fark (ilk: {f_dy[:3]!r})")
    sha_sonda = gb.sha_tablosu(yollar, kok)
    esit_sha = {k: sha_basta[k]["sha256"] == sha_sonda[k]["sha256"] for k in sha_basta}
    if not all(esit_sha.values()):
        raise gt.GeriyeTestHatasi(f"girdi dosyalarından biri çalışma sırasında değişti: {[k for k, v in esit_sha.items() if not v]}")
    ek_say = len(hucreler)
    yeni_t = endeksler[0]["tablo"]
    ham_fark = ana["ayrinti"][YENI_ANAHTAR]["ham_skor_yeniden_kurma_en_buyuk_fark"]
    denetim = [
        ("kalan birim sayısı = donmuş listedeki kalan birim sayısı", ek_say == len(kalan) == eski["birimler"]["analiz_birimi"], ek_say),
        ("birim adları tekil", len({b["birim"] for b in kalan}) == ek_say, ek_say),
        ("birim hücreleri yedi endeks dosyasında bulundu", all(set(hucreler) <= set(e["tablo"].index) for e in endeksler), ek_say),
        ("yeni endeks dosyasında hücre sayısı = ikinci kayıttaki satır sayısı", len(yeni_t) == [d for d in kayit["dosyalar"] if d["rol"] == "endeks"][0]["satir_sayisi"], len(yeni_t)),
        ("yeni endeks: h3 tekil, endeks 0-100 aralığında, NaN yok", bool(yeni_t.index.is_unique and yeni_t["endeks"].between(0, 100).all() and not yeni_t["endeks"].isna().any()),
         [float(yeni_t["endeks"].min()), float(yeni_t["endeks"].max())]),
        ("yeni endeks: ham_skor, ağırlıklar ve p_* ile yeniden kurulunca en büyük fark <= 1e-9", ham_fark <= 1e-9, ham_fark),
        ("yolcu ölçüsü negatif değil", bool((yolcu >= 0).all()), float(yolcu.min())),
        ("yolcu ölçüsü NaN değil", bool(not np.isnan(yolcu).any()), None),
        ("kapsama oranı donmuş özetle aynı", sonuc_kur["kapsama_orani"] == eski["birimler"]["kapsama_orani"], sonuc_kur["kapsama_orani"]),
        ("Spearman değerleri [-1, 1] aralığında", all((-1 <= v <= 1) for v in ana["nokta"].values() if not math.isnan(v)), None),
        ("bootstrap: her seri için geçerli çekim sayısı", {k: v["gecerli"] for k, v in ana["aralik"].items()}, None),
        ("yeni profil ağırlık toplamı 1", abs(sum(ag_yeni.values()) - 1.0) < 1e-9, sum(ag_yeni.values())),
    ]
    c = {"esik": [gb.commit_bilgisi(kok, x) for x in gb.ESIK_COMMITLERI], "gorev": gb.commit_bilgisi(kok, gb.GOREV_COMMIT),
         "esleme": gb.commit_bilgisi(kok, dondurma_commit), "karar50": gb.commit_bilgisi(kok, KARAR50_COMMIT),
         "yeni_endeks": gb.commit_bilgisi(kok, YENI_ENDEKS_COMMIT), "head": gb.commit_bilgisi(kok, "HEAD")}
    calisma = datetime.datetime.now().astimezone()
    yolcu_man = gt._manifest_dosya(gt.yollar(sehir, kok)["ibb"], gt.YOLCU_VERI_SETI, yil)[1]
    cikti = {
        "meta": {"sehir": sehir, "yil": yil, "calisma_zamani": calisma.isoformat(timespec="seconds"), "gorev_dosyasi": "tasks/faz5-market-tek.md (B); yöntem tasks/faz5-geriye-test.md B",
                 "calistirma": "ikinci çalıştırma (karar 50)", "esik": gt.SPEARMAN_ESIGI, "seed": gt.BOOT_SEED, "boot_n": gt.BOOT_N, "blok_res": gt.BLOK_RES,
                 "aralik": "yüzde 95, yüzdelik (p2,5 - p97,5)", "kalibre_edilmedi": True, "yolcu_olcusu": "günlük ortalama passage_cnt (görev A.5)",
                 "yolcu_indirme_zamani_utc": yolcu_man["indirme_zamani"], "dondurma_commit": dondurma_commit},
        "commitler": c,
        "girdi_sha256": {"basta": sha_basta, "sonda": sha_sonda, "esit": esit_sha, "dondurulan_commit_ile": dondurma, "ilk_calistirmayla_ayni": ayni_girdi,
                         "ikinci_kayitla": kayitla},
        "birimler": {k: eski["birimler"][k] for k in ("analiz_birimi", "farkli_hucre", "blok_sayisi", "toplam_birim", "kapsama_orani", "kapsama_kesir", "kapsanan_gun",
                                                      "ayni_hucre", "payda", "pay", "dislanan", "gunluk_ortalama_min", "gunluk_ortalama_ortanca", "gunluk_ortalama_maks")},
        "yaya_akisi": ana, "duyarlilik": dy,
        "saglama_b3": {"karsilastirilan": "models/geriye_test_%s.json" % sehir, "fark_sayisi": len(f_ana) + len(f_dy),
                       "karsilastirilan_endeks": list(ESKI_ANAHTARLAR), "duyarlilik_karsilastirmasi": sorted(eski["duyarlilik"]), "birebir": True},
        "denetimler": [{"ad": a, "sonuc": s, "deger": v} for a, s, v in denetim],
    }
    return gb._temiz(cikti)


# ------------------------------------------------------------------ rapor
def _fark_hucre(t):
    a = t["fark_aralik"]
    return f"{sp(t['fark_nokta'])} {ar(a)}; {t['fark_yorumu']}"


def _not(ek):
    return YANILTICI if ek in ESKI_MARKET else ""


def ilk_tablo(j):
    ya = j["yaya_akisi"]
    L = ["| Satır | Spearman | %95 aralık | Karar (eşik 0,4) | Yalnızca-nüfus çizgisine göre fark; yorum | Toplam POI çizgisine göre fark; yorum | Not |",
         "|---|---|---|---|---|---|---|"]
    for ek in SIRA:
        e = ya["endeks"][ek]
        tc = e["temel_cizgi"]
        L.append(f"| {ETIKET[ek]} | {s4(e['spearman'])} | {ar(e['aralik'])} | **{e['karar']}** | {_fark_hucre(tc['nufus_10dk'])} | {_fark_hucre(tc['poi_10dk'])} | {_not(ek)} |")
    return L


def sade_ozet(j):
    ya = j["yaya_akisi"]
    e = ya["endeks"][YENI_ANAHTAR]
    eski = [(ek, ya["endeks"][ek]) for ek in ESKI_MARKET]
    mk = ya["market"]
    ic = rp._icerir(e["aralik"], rp.ESIK)
    tc = e["temel_cizgi"]
    L = []
    L.append("- **Ne sorduk?** İstasyon yolcu sayısı çok olan yerlerde endeks de yüksek mi? Aynı 244 istasyon, aynı eşik (Spearman 0,4), aynı yöntemle bu kez yeni tek \"Market\" endeksine baktık. "
             "Spearman, iki sıralamanın ne kadar benzediğini -1 ile +1 arasında gösterir (0: benzerlik yok). Bu bir makullük testidir; yaya sayısını ya da kazancı tahmin etmez.")
    L.append(f"- **Sonuç:** Market için Spearman {s4(e['spearman'])} (%95 aralık {ar(e['aralik'])}); eşik 0,4'ün " + ("altında" if e["spearman"] < rp.ESIK else "üstünde veya eşit")
             + f": karar **{e['karar']}**. Aralık 0,4 değerini " + ("içeriyor" if ic else "içermiyor") + ".")
    L.append("- **Eski üç biçim yanında:** " + "; ".join(f"{ETIKET[k].split(', ')[1]} {s4(v['spearman'])} ({v['karar']})" for k, v in eski)
             + f". Yeni değer eski üç değerin " + ("hepsinden düşük" if e["spearman"] < min(v["spearman"] for _, v in eski) else "hepsinden yüksek" if e["spearman"] > max(v["spearman"] for _, v in eski) else "arasında")
             + f". Bu üç satır {YANILTICI}; silinmedi, yalnızca yanıltıcı olduğu belirtilerek gösteriliyor. Yeni sonuç eskisinin yerine geçmiş gibi sunulmuyor; ikisi birlikte okunmalı. "
             + f"Eski üç biçim için karar 43 sonucu: {mk['karar']}.")
    L.append(f"- **Temel çizgilerle karşılaştırma:** yalnızca-nüfus çizgisi {s4(tc['nufus_10dk']['spearman'])}, toplam POI yoğunluğu çizgisi {s4(tc['poi_10dk']['spearman'])}. "
             f"Market eksi nüfus farkı {sp(tc['nufus_10dk']['fark_nokta'])} ({tc['nufus_10dk']['fark_yorumu']}); Market eksi toplam POI farkı {sp(tc['poi_10dk']['fark_nokta'])} ({tc['poi_10dk']['fark_yorumu']}).")
    L.append(f"- **Bu ikinci çalıştırmadır.** İlk çalıştırmada üç biçimli market endeksleri sınandı ve hiçbiri eşiği geçmedi. Yeni tanım (karar 50) rakip = 0 incelemesi ve biçim tanımı hatası nedeniyle yazıldı; "
             "ama eski üç sonuç tanım yazılırken biliniyordu (bkz. Bölüm 2). Commit sırası kuralın sonuçtan önce yazıldığını gösterir; sonucun tahmin edilemez olduğunu göstermez. Eşik, birim listesi ve seed değişmedi.")
    L.append(f"- **{ZORUNLU_CUMLE}**")
    L.append("- \"Geçti\" bu raporda başarı ya da kanıt anlamına gelmez; \"geçmedi\" de endeksin yaya akışıyla ilgisiz olduğu anlamına gelmez. Turnike geçişi yaya sayısı değildir; "
             "istasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir.")
    return L


def sira_kaniti(j):
    c, m = j["commitler"], j["meta"]
    adimlar = [("eşik dosyası, ilk commit", c["esik"][0]["kisa"], c["esik"][0]["zaman"], c["esik"][0]["konu"]),
               ("eşik dosyası, temel çizgi tanımları", c["esik"][1]["kisa"], c["esik"][1]["zaman"], c["esik"][1]["konu"]),
               ("yaya akışı görevi (ilk çalıştırma)", c["gorev"]["kisa"], c["gorev"]["zaman"], c["gorev"]["konu"]),
               ("yolcu verisi indirme (MANIFEST)", "-", m["yolcu_indirme_zamani_utc"], "ham dosya git dışı"),
               ("eşleme ve birim listesi (donduruldu)", c["esleme"]["kisa"], c["esleme"]["zaman"], c["esleme"]["konu"]),
               ("karar 50, yeni market tanımı ve görev dosyası", c["karar50"]["kisa"], c["karar50"]["zaman"], c["karar50"]["konu"]),
               ("yeni endeks ve ikinci ileriye dönük kayıt", c["yeni_endeks"]["kisa"], c["yeni_endeks"]["zaman"], c["yeni_endeks"]["konu"]),
               ("bu sonuç dosyalarının çalıştırılması", "commit yok", m["calisma_zamani"], f"models/geriye_test_market_tek_{m['sehir']}.json ve bu rapor")]
    zs = [rp._zaman(a[2]) for a in adimlar]
    return adimlar, all(zs[i] < zs[i + 1] for i in range(len(zs) - 1))


def rapor_uret(j):
    ya, b, m, d = j["yaya_akisi"], j["birimler"], j["meta"], j["duyarlilik"]
    e = ya["endeks"][YENI_ANAHTAR]
    L = []
    A = L.append
    A("# Faz 5, Adım 5.6, B bölümü, ikinci çalıştırma: yaya akışı uyumu, tek \"Market\" endeksi (karar 50)")
    A("")
    A(f"Durum: ikinci çalıştırma hesaplandı ({m['sehir']}); sonuçlar `models/geriye_test_market_tek_{m['sehir']}.json` dosyasından koddan üretildi. Çalışma zamanı: {m['calisma_zamani']}. "
      "Bu rapor ilk çalıştırmanın (`reports/geriye-test.md`) yerine geçmez; yanına eklenir. Eşik 0,4, \"yapılamadı\" sınırları (50 birim, yolculuğun %80'i), birim listesi ve seed "
      "değişmedi; kalibre edilmedi. Yaya sayısı, kazanç ya da talep tahmini içermez. Kapıyı yalnızca kullanıcı geçirir.")
    A("")
    A("## Sade özet")
    A("")
    L += sade_ozet(j)
    A("")
    A("## 1. Sonuç tablosu (yedi satır)")
    A("")
    A(f"Test 4, yaya akışı uyumu: eşik {s4(rp.ESIK)}, yuvarlanmadan; {b['analiz_birimi']} birim, {b['blok_sayisi']} blok; aralık %95, 1.000 çekim, seed {m['seed']}. "
      "İlk satır yeni tek Market endeksidir (karar 50: tek eşik). Sonraki altı satır ilk çalıştırmanın sonucudur, aynı kodla yeniden üretildi ve donmuş sonuçla birebir aynıdır (Bölüm 6). "
      "Fark: endeks eksi temel çizgi (nokta, %95 aralık; yorum aralığa göre).")
    A("")
    L += ilk_tablo(j)
    A("")
    mk = ya["market"]
    A(f"Eski üç biçim için karar 43 (yalnızca bu üç biçim için geçerli): **{mk['karar']}**; biçimler: " + ", ".join(f"{ETIKET['market_' + k].split(', ')[1]} {v}" for k, v in mk["bicim_kararlari"].items())
      + f". {YANILTICI}. Yeni Market satırına 3/3 kuralı uygulanmaz.")
    A("")
    A("Ulaşımsız sürüm: yeni Market profilinde `ulasim` bileşeni yoktur, bu yüzden yoktur. Kafe-restoran, ticari ofis ve yazılım ofisi için ulaşımsız değerler ilk çalıştırmayla aynıdır: "
      + "; ".join(f"{ETIKET[k]} {s4(ya['endeks'][k]['ulasimsiz']['spearman'])}" for k in ("kafe_restoran", "ticari_ofis", "yazilim_ofisi")) + ". Ana değerler eşiğin altındadır; karar yalnızca ana değerden gelir.")
    A("")
    A("## 2. İkinci çalıştırma, önceden bilinenler ve zorunlu cümle")
    A("")
    A("- **Bu ikinci çalıştırmadır.** Aynı birimler, aynı eşik ve aynı yöntemle bir kez daha sınama yapıldı; sebep, market tanımının değişmesidir (karar 50: indirim, süpermarket ve mahalle market ayrımı kaldırıldı, dört kategorideki bütün mağazalar rakip sayıldı). "
      "İki sonuç birlikte gösterilir; yalnızca uygun olanı seçilmedi. Eşik, birim listesi ve seed hesaplardan önce sabitti ve değişmedi.")
    A("- **Önceden bilinenler (karar 50):** tanım yazılırken yeni tanım inceleme sırasında bellekte hesaplanmıştı. İlk 10 ilçeleri, rakip sayıları, rakip = 0 oranları (adaylarda %49,6, ilk %10'da %6,2), eski üç biçimle sıra uyumu "
      "(0,957 / 0,956 / 0,9997) ve ilk 10, ilk 20, ilk %10 ortaklıkları biliniyordu. Üç eski biçimin yaya akışı sonuçları da biliniyordu "
      + " / ".join(s4(ya['endeks'][k]['spearman']) for k in ESKI_MARKET)
      + ". Yeni tanımın yaya akışı sonucu hesaplanmamıştı; ancak eski mahalle market sonucu bilindiği için yeni değerin ona yakın çıkması beklenirdi. "
        "Commit sırası kuralın sonuçtan önce yazıldığını gösterir, sonucun tahmin edilemez olduğunu göstermez. Karar 50 yaya akışı sonucuna dayanmaz.")
    A(f"- **{ZORUNLU_CUMLE}**")
    A("- Karar 48 metnindeki \"altı endeksin hiçbiri\" ifadesi ilk çalıştırmanın altı endeksini anlatır. Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir (bu rapor). "
      "Güncel metin önerisi yöneticiye ve kullanıcıya bırakıldı.")
    A("")
    A("## 3. Girdi")
    A("")
    A(f"- Birim listesi (dondurulmuş, değişmedi): `models/geriye_test_birimler_{m['sehir']}.csv`; {b['toplam_birim']} birim, {b['analiz_birimi']} analizde, {b['farkli_hucre']} farklı hücre, {b['blok_sayisi']} çözünürlük 6 blok; "
      f"kapsama {tri(b['pay'])} / {tri(b['payda'])} = {str(b['kapsama_orani']).replace('.', ',')}; yolcu dosyası {b['kapsanan_gun']} günü kapsar.")
    A(f"- Günlük ortalama `passage_cnt`: en küçük {tri(round(b['gunluk_ortalama_min']))}, ortanca {tri(round(b['gunluk_ortalama_ortanca']))}, en büyük {tri(round(b['gunluk_ortalama_maks']))}.")
    A(f"- Yeni endeks: `features/endeks_market_tek_{m['sehir']}.parquet` (git dışı; SHA-256 ikinci kayıttakiyle aynı); profil `models/profiller_v2/market.json`; ikinci kayıt `models/ileriye_kayit_market_tek_{m['sehir']}.json`. "
      f"Eski altı endeks dosyası, dört profil, temel çizgi özellikleri (`nufus_10dk`, `poi_10dk`), bilgi amaçlı `skor_ana` ve dondurulan dört dosya ilk çalıştırmadakiyle aynı SHA-256 değerindedir (Bölüm 6).")
    A("")
    A("## 4. Çıktı")
    A("")
    A(f"- `models/geriye_test_market_tek_{m['sehir']}.json` (bütün sayılar, girdi SHA-256 değerleri, seed, commit kimlikleri); bu rapor (`{RAPOR_YOLU}`, koddan üretildi).")
    A("- Kod: `tools/geriye_test_market_tek.py`; test: `tests/test_geriye_test_market_tek.py`. Eski dosyalar (`models/geriye_test_istanbul.json`, `reports/geriye-test.md` gövdesi) değişmedi; "
      "`reports/geriye-test.md` başına yalnızca bu rapora bağlantı veren kısa bir ek blok eklendi.")
    A("")
    A("## 5. Ne yapıldı")
    A("")
    bt = ya["bootstrap"]
    A(f"- **Yöntem** (`tasks/faz5-geriye-test.md` B bölümü, değişmedi; `tools/geriye_test.py` işlevleri): ölçü birimin günlük ortalama `passage_cnt` değeri; endeks birimin hücresindeki `endeks` değeri (komşu ortalaması yok); "
      f"Spearman eşit değerlerde ortalama sıra; karar ≥ {s4(rp.ESIK)} \"geçti\", altı \"geçmedi\". Aralık %95 yüzdelik (p2,5 - p97,5), {tri(bt['n'])} çekim, seed {bt['seed']}; yeniden çekilen birim çözünürlük "
      f"{bt['blok_res']} blokları ({bt['blok_sayisi']} blok, {bt['birim_sayisi']} birim); aynı çekim yedi endeks, ulaşımsız sürümler, temel çizgiler ve `skor_ana` için kullanıldı; fark eşleştirilmiş hesaplandı. "
      "Bir seri eklemek çekimi değiştirmez; bu yüzden eski altı seri birebir yeniden çıkar (B.3).")
    A("- **Yeni satır için tek istisna:** karar 43'ün 3/3 kuralı yeni endekse uygulanmadı (karar 50); tek satır, tek eşik. Eski üç biçim için karar 43 aynen kaldı.")
    A("- **Temel çizgiler:** yalnızca-nüfus (`nufus_10dk`) ve toplam POI yoğunluğu (`poi_10dk`, kategori çıkarılmadan); yedi satır için aynı çizgiler. Fark etiketi: aralık 0'ı içeriyorsa \"ayırt edilemiyor\"; "
      "tümü 0'ın üstündeyse \"temel çizgiden yüksek\"; tümü altındaysa \"temel çizgiden düşük\". Etiket eşik kararını değiştirmez.")
    A("")
    A("| Satır | Spearman (geçerli/NaN çekim) | Yalnızca-nüfus Spearman | Fark (nokta) | Fark %95 aralık | Etiket | Toplam POI Spearman | Fark (nokta) | Fark %95 aralık | Etiket |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for ek in SIRA:
        o = ya["endeks"][ek]
        n_, p_ = o["temel_cizgi"]["nufus_10dk"], o["temel_cizgi"]["poi_10dk"]
        a = o["aralik"]
        A(f"| {ETIKET[ek]} | {s4(o['spearman'])} {ar(a)} ({a['gecerli']}/{a['nan']}) | {s4(n_['spearman'])} | {sp(n_['fark_nokta'])} | {ar(n_['fark_aralik'])} | {n_['fark_yorumu']} "
          f"| {s4(p_['spearman'])} | {sp(p_['fark_nokta'])} | {ar(p_['fark_aralik'])} | {p_['fark_yorumu']} |")
    sf = []
    for ek in SIRA:
        for c, ad in rp.TEMEL:
            a = ya["endeks"][ek]["temel_cizgi"][c]["fark_aralik"]
            if not rp._nan(a["alt"]) and min(abs(a["alt"]), abs(a["ust"])) <= 0.02:
                sf.append(f"{ETIKET[ek]} / {ad} [{s4(a['alt'])}; {s4(a['ust'])}]")
    A("")
    A("Fark aralığının bir ucu 0'a 0,02 ya da daha yakın olan çiftler: " + liste(sf) + ". Bu uçlar 1.000 çekimde örnekleme gürültüsü içindedir; etiket başka bir çekim sayısıyla değişebilir.")
    A("")
    A("**Duyarlılık (karara girmez).** Hafta içi (pazartesi-cuma; tatiller ayrılmadı), `passanger_cnt` ve birleştirmesiz istasyonlar (bağlama eşiği 0 m). Aynı kurallar, yedi endeks:")
    A("")
    A(f"| Satır | Ana (n={b['analiz_birimi']}) | Hafta içi (n={d['hafta_ici']['birim_sayisi']}) | `passanger_cnt` (n={d['passanger_cnt']['birim_sayisi']}) | Birleştirmesiz (n={d['birlestirmesiz']['birim_sayisi']}) |")
    A("|---|---|---|---|---|")
    for ek in SIRA:
        h = [f"{s4(ya['endeks'][ek]['spearman'])} ({ya['endeks'][ek]['karar']})"]
        for key in ("hafta_ici", "passanger_cnt", "birlestirmesiz"):
            h.append(f"{s4(d[key]['spearman'][ek])} ({d[key]['kararlar'][ek]})")
        A(f"| {ETIKET[ek]}{' (' + YANILTICI + ')' if ek in ESKI_MARKET else ''} | " + " | ".join(h) + " |")
    degisen = [f"{ETIKET[ek]} ({v}: {d[v]['kararlar'][ek]})" for v in ("hafta_ici", "passanger_cnt", "birlestirmesiz") for ek in SIRA if d[v]["kararlar"][ek] != ya["endeks"][ek]["karar"]]
    A("")
    A("Kararı değiştiren duyarlılık sonucu: " + ("yok." if not degisen else liste(degisen) + ".") + " Eski üç biçim için karar 43 (üç biçim birlikte): ana " + ya["market"]["karar"]
      + f"; hafta içi {d['hafta_ici']['market_43']}; `passanger_cnt` {d['passanger_cnt']['market_43']}; birleştirmesiz {d['birlestirmesiz']['market_43']}.")
    A("")
    A("## 6. Doğrulama")
    A("")
    sb = j["saglama_b3"]
    A(f"- **Sağlama B.3:** aynı kod, eski altı endeksin Spearman, %95 aralık, karar, ulaşımsız, temel çizgi (Spearman, fark, fark aralığı, etiket), karar 43 market sonucu, `skor_ana` ve bootstrap künyesi değerlerini "
      f"`{sb['karsilastirilan']}` ile birebir üretti (yuvarlama yok, tam eşitlik): fark sayısı **{sb['fark_sayisi']}**. Üç duyarlılık çözümünde de eski altı endeksin Spearman ve kararları birebir aynı. Tutmasaydı çalışma durur, dosya yazılmazdı.")
    for dn in j["denetimler"]:
        if isinstance(dn["sonuc"], dict):
            A(f"- {dn['ad']}: " + ", ".join(f"{k.split(':')[0]}{':' + k.split(':')[1] if ':' in k else ''} {v}" for k, v in dn["sonuc"].items()))
        else:
            A(f"- {dn['ad']}: {'tamam' if dn['sonuc'] else 'HATA'}" + (f" ({dn['deger']})" if dn["deger"] is not None else ""))
    es = j["girdi_sha256"]["esit"]
    ay = j["girdi_sha256"]["ilk_calistirmayla_ayni"]
    A(f"- Girdi dosyası SHA-256 değerleri başta ve sonda aynı: {'evet' if all(es.values()) else 'HAYIR'} ({len(es)} dosya); eski girdilerin ({len(ay)} dosya) ilk çalıştırmadakiyle aynı olması: {'evet' if all(ay.values()) else 'HAYIR'}; "
      f"yeni endeks, yeni özellik ve yeni profil dosyalarının ikinci kayıttaki SHA-256 ile aynı olması: {'evet' if all(v['esit'] for v in j['girdi_sha256']['ikinci_kayitla'].values()) else 'HAYIR'}.")
    A("- Dondurulan dört dosya, dondurma commit'indeki içerikle aynıdır; yeniden kurulan birim listesi donmuş CSV ile birebir aynıdır; hiçbir dosya düzeltilmedi.")
    A("- Olasılık değeri yoktur; Spearman değerleri [-1, 1] aralığındadır; yolcu ölçüsü negatif ya da NaN değildir; hücre ve birim sayıları girdiyle aynıdır; birimler günlük ortalama geçiş adedidir, uzaklık kullanılmadı "
      "(metre/kilometre karışıklığı yok).")
    if j.get("dis_denetim"):
        for k, v in j["dis_denetim"].items():
            A(f"- {k}: {v}")
    A("")
    A("## 7. Bilinmeyenler ve sınırlılıklar")
    A("")
    A("- **Düşük ya da yüksek uyumun nedeni bilinmiyor.** Bu çalışma neden ayrıştırmadı. Turnike geçişi yaya sayısı değildir; hat kapasitesi ve aktarma yapısı yolcuyu etkiler; aktarma yolcuları iki hatta da sayılmış olabilir.")
    A(f"- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir ({b['analiz_birimi']} birim, {b['blok_sayisi']} blok); sonuç raysız bölgelere genellenemez; aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir "
      "(eşleme hatası, ölçüm tanımı ve veri kapsamı hariç). Aralık 0,4'ü içeriyorsa karar nokta değerle verilmiştir ve 0,4'ün altı ile üstü ayırt edilemez.")
    A("- **Rakip sayımı sınırlılığı (karar 50):** " + mt.RAKIP_NOTU + " Çift kayıtlar ayıklanmadı; rakip sayısı yüksek tarafa sapmış olabilir.")
    A("- **İkinci çalıştırma:** aynı eşik iki tanım için sınandı; tanım, ilk sonuçlar bilinirken yazıldı (Bölüm 2). Bu yüzden yeni sonuç, bağımsız ve önceden belirlenmiş bir test gibi okunmamalı; iki sonuç birlikte okunur.")
    A("- Market sonucunun geçtiği her yerde (ilk çalıştırmadaki gibi): " + rp.MARKET_NOTU + "; " + rp.MARKET_AYIRT + " (5.4b). Bu raporda yeni Market satırı için yerleşim modeli yeniden kurulmadı; model dört kategoriyi zaten tek pozitif küme olarak kullanır.")
    A("- `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi ölçülmedi (yeni Market endeksinde `poi` bileşeni ve toplam POI yoğunluğu temel çizgisi bu POI'leri sayar). Yeni endekste `ulasim` bileşeni olmadığı için ulaşımsız sürüm yoktur.")
    A("- Zaman: yolcu 2025, POI 2026-11-18. 2025'te var olmayan istasyonlar yolcu satırı olmadığı için eşlenmez. Dondurulan eşlemenin sınırlılıkları (ad temelli eşleme, 500 m birleştirme, dışarıda kalan birimler) ilk çalıştırma raporundakiyle (`reports/geriye-test.md`, Bölüm 7) aynıdır.")
    A("- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir; Kapı 5 kararı kullanıcınındır.")
    A("")
    A("## 8. Commit kimlikleri ve sıra kanıtı")
    A("")
    c = j["commitler"]
    A(f"- Eşik dosyası: {c['esik'][0]['kisa']} ve {c['esik'][1]['kisa']}; ilk çalıştırma görevi: {c['gorev']['kisa']}; eşleme ve birim listesi: {c['esleme']['kisa']}; "
      f"karar 50, yeni tanım ve görev dosyası: {c['karar50']['kisa']}; yeni endeks ve ikinci kayıt: {c['yeni_endeks']['kisa']}. Çalıştırma sırasındaki HEAD: {c['head']['kisa']}.")
    A("- Sonuç dosyaları (`models/geriye_test_market_tek_*.json`, bu rapor, kod ve test) henüz commit edilmedi; commit kimlikleri commit sonrası `git log` ile görülür.")
    A("")
    A("| Sıra | Adım | Commit | Zaman | Not |")
    A("|---|---|---|---|---|")
    adimlar, sirali = sira_kaniti(j)
    for i, (ad, kimlik, zaman, konu) in enumerate(adimlar, 1):
        A(f"| {i} | {ad} | {kimlik} | {zaman} | {konu} |")
    A("")
    A(f"Zaman sırası (her adım bir öncekinden sonra): {'doğrulandı' if sirali else 'DOĞRULANAMADI'}. Karar 50 ve yeni endeks commit'leri, Spearman hesabından önce.")
    A("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sehir", required=True)
    ap.add_argument("--donduruldu-commit", default=None)
    ap.add_argument("--rapor-yolu", default=RAPOR_YOLU)
    ap.add_argument("--sadece-rapor", action="store_true", help="JSON'u yeniden hesaplamadan okuyup raporu yeniden yazar")
    ap.add_argument("--pytest-ozeti", default=None)
    ap.add_argument("--ad-taramasi-ozeti", default=None)
    ap.add_argument("--ileriye-kayit-dogrula-ozeti", default=None)
    ap.add_argument("--market-tek-dogrula-ozeti", default=None)
    ap.add_argument("--korunan-sha-ozeti", default=None)
    a = ap.parse_args(argv)
    yol = KOK / "models" / f"geriye_test_market_tek_{a.sehir}.json"
    if a.sadece_rapor:
        cikti = json.loads(yol.read_text(encoding="utf-8"))
    else:
        if not a.donduruldu_commit:
            ap.error("--donduruldu-commit gerekli")
        cikti = calistir(a.sehir, a.donduruldu_commit)
        yol.write_text(json.dumps(cikti, ensure_ascii=False, indent=2), encoding="utf-8")
    dis = {}
    for k, v in (("pytest", a.pytest_ozeti), ("ad taramasi", a.ad_taramasi_ozeti), ("ileriye_kayit --dogrula", a.ileriye_kayit_dogrula_ozeti),
                 ("market_tek --dogrula", a.market_tek_dogrula_ozeti), ("korunan dosyalar sha256", a.korunan_sha_ozeti)):
        if v:
            dis[k] = v
    if dis:
        cikti = dict(cikti)
        cikti["dis_denetim"] = dis
    cikis_rapor = KOK / a.rapor_yolu
    if cikis_rapor.exists() and not a.sadece_rapor:
        raise gt.GeriyeTestHatasi(f"{a.rapor_yolu} var; ezilmez")
    cikis_rapor.write_text(rapor_uret(cikti), encoding="utf-8")
    ya = cikti["yaya_akisi"]
    print(f"birim {cikti['birimler']['analiz_birimi']}; B.3 fark sayısı {cikti['saglama_b3']['fark_sayisi']}; json {yol.name}")
    for ek in SIRA:
        e = ya["endeks"][ek]
        print(f"  {ek}: {e['spearman']:.4f} [{e['aralik']['alt']:.4f}; {e['aralik']['ust']:.4f}] {e['karar']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
