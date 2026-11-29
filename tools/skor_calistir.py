"""Skor çalıştırıcısı: models/ çıktıları. Kullanım: python tools/skor_calistir.py"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from skor import (bilesen_normalize, agirlikli_toplam, agirlik_oynat, sira_min,
                  ayirt_edilemez_bayrak, bag_ozeti, katkilar, alt_skor)
from siralama import spearman, ilk_k_ortusme

KOK = pathlib.Path(__file__).resolve().parents[1]
FORMATLAR = ["indirim", "supermarket", "mahalle_market"]
SEED, N_DENEME, K = 20261129, 1000, 20
KAYNAK = "yönetici önerisi, kullanıcı onayı 2026-11-29 (tasks/faz2-kararlar.md); uzman görüşü değildir"
BIL = ["nufus", "isik", "poi", "rakip", "cekim"]
W0 = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
YON = [1, 1, 1, -1, 1]
GEREKCE = {
    "nufus": "Yürüme erişimindeki nüfus talebin temel ölçüsüdür; en büyük ağırlık. Hane verisi yok, nüfus vekil.",
    "isik": "Gece ışığı (VIIRS) refah/ekonomik faaliyet vekilidir; doğrulanmadı, yardımcı ağırlık.",
    "poi": "10 dk içindeki POI sayısı hareketlilik vekilidir; çok çarpık ve rakip ile aynı kaynak (Overture), bu yüzden en düşük ağırlık.",
    "rakip": "Aynı formattaki rakip sayısı arz baskısıdır (negatif yön); seyrek bir sayımdır.",
    "cekim": "Huff beklenen çekim (nüfus birimi, alfa 1,8; kalibre edilmedi) arzı mesafe azalımıyla birlikte dikkate alır; yürüme nüfusuyla kısmen örtüşür.",
}


def sutunlar(fmt, alfa="a18", nuf="nufus_10dk"):
    return [nuf, "isik", "poi_10dk", f"rakip_10dk_{fmt}", f"cekim_{fmt}_{alfa}"]


def matris(d, fmt, **kw):
    return np.column_stack([bilesen_normalize(d[c].to_numpy(), y)
                            for c, y in zip(sutunlar(fmt, **kw), YON)])


def main():
    d = pd.read_parquet(KOK / "features" / "h3_ozellikler.parquet")
    d = d[d["aday"]].reset_index(drop=True)
    (KOK / "models").mkdir(exist_ok=True)
    agirlik = {
        "kaynak": KAYNAK,
        "uyari": "Ağırlıklar uzman görüşü değildir, kalibre edilmedi. Huff alfa (1,8) kalibre edilmedi.",
        "normalizasyon": "aday evren (aday == True) içinde yüzdelik sıra (0-1, bağlar ortalama sıra); negatif yön için 1 - yüzdelik",
        "skor": "sum(agirlik x normalize bilesen); sira 1 = en yuksek skor",
        "bilesenler": {b: {"sutun": {"nufus": "nufus_10dk", "isik": "isik", "poi": "poi_10dk",
                                      "rakip": "rakip_10dk_<format>", "cekim": "cekim_<format>_a18"}[b],
                           "yon": "+" if y > 0 else "-", "agirlik": float(w), "gerekce": GEREKCE[b]}
                       for b, y, w in zip(BIL, YON, W0)},
        "formatlar": FORMATLAR,
        "aralik": {"deneme": N_DENEME, "seed": SEED, "carpan": "U(0,8; 1,2) (±%20, temel), sonra toplam 1'e normalize", "ilk_k": K,
                   "eski_duyarlilik": "U(0,5; 1,5) (±%50), yalnızca duyarlılık"},
        "esit_agirlik": "KULLANILMADI; K9 ağırlıkları",
    }
    (KOK / "models" / "agirliklar.json").write_text(json.dumps(agirlik, ensure_ascii=False, indent=2), encoding="utf-8")

    huff = pd.read_parquet(KOK / "features" / "huff.parquet").set_index("h3")
    duy, bag, uzun = {}, {}, []
    for fmt in FORMATLAR:
        B = matris(d, fmt)
        skor = agirlikli_toplam(B, W0)
        sira = sira_min(skor)
        n = len(d)
        sonuc = {}
        for ad, (lo, hi) in {"pm20": (0.8, 1.2), "pm50": (0.5, 1.5)}.items():
            W = agirlik_oynat(W0, N_DENEME, SEED, lo, hi)
            R = np.empty((n, N_DENEME), dtype=np.int32)
            sp_den, ort_den = [], []
            for t in range(N_DENEME):
                st = agirlikli_toplam(B, W[t])
                R[:, t] = sira_min(st)
                sp_den.append(spearman(skor, st))
                ort_den.append(ilk_k_ortusme(skor, st, K))
            sonuc[ad] = (R, np.array(sp_den), np.array(ort_den))
        R, sp, ot = sonuc["pm20"]
        p5, p50, p95 = (np.percentile(R, q, axis=1) for q in (5, 50, 95))
        out = d[["h3", "lat", "lng"]].copy()
        for b, c in zip(BIL, sutunlar(fmt)):
            out[f"p_{b}"] = B[:, BIL.index(b)]
        out["skor"], out["sira"] = skor, sira
        out["sira_p5"], out["sira_p50"], out["sira_p95"] = p5, p50, p95
        out["p_ilk10"] = (R <= 10).mean(axis=1)
        out["p_ilk20"] = (R <= 20).mean(axis=1)
        out["ayirt_edilemez"] = ayirt_edilemez_bayrak(sira, p5, p95, K)
        out["talep_skoru"] = alt_skor(B, W0, [0, 1, 2])
        # arz: rakip yüksek (1 - bileşen) ve çekim düşük (1 - bileşen); 0-1
        arzB = 1.0 - B
        out["arz_skoru"] = alt_skor(arzB, W0, [3, 4])
        Kt = katkilar(B, W0)
        for j, b in enumerate(BIL):
            out[f"katki_{b}"] = Kt[:, j]
        assert np.allclose(Kt.sum(axis=1), skor)
        out.to_parquet(KOK / "models" / f"skor_{fmt}.parquet", index=False)
        u = out.copy(); u.insert(1, "format", fmt)
        uzun.append(u)

        def kiyas(skor2):
            return {"spearman": spearman(skor, skor2), "ilk20_ortusme": ilk_k_ortusme(skor, skor2, K)}
        s = {"nufus_5dk": kiyas(agirlikli_toplam(matris(d, fmt, nuf="nufus_5dk"), W0)),
             "alfa_1.5": kiyas(agirlikli_toplam(matris(d, fmt, alfa="a15"), W0)),
             "alfa_2.0": kiyas(agirlikli_toplam(matris(d, fmt, alfa="a20"), W0))}
        Bp = B.copy()
        pay = huff.loc[d["h3"], f"pay_{fmt}_a18"].to_numpy()
        Bp[:, 4] = bilesen_normalize(pay, 1)
        s["pay_yerine_cekim"] = kiyas(agirlikli_toplam(Bp, W0))
        s["pay_yerine_cekim"]["pay_benzersiz"] = int(len(np.unique(pay)))
        s["pay_yerine_cekim"]["pay_en_buyuk_bag"] = int(pd.Series(pay).value_counts().iloc[0])
        for j, b in enumerate(BIL):
            w = W0.copy(); w[j] = 0; w /= w.sum()
            s[f"cikar_{b}"] = kiyas(agirlikli_toplam(B, w))

        def dagilim(x):
            return {"min": float(x.min()), "p5": float(np.percentile(x, 5)),
                    "ortanca": float(np.median(x)), "ortalama": float(x.mean())}
        s["denemeler_spearman"] = dagilim(sp)
        s["denemeler_ilk20_ortusme"] = dagilim(ot)
        s["ilk20_korunan_hucre"] = dagilim(ot * K)
        s["ayirt_edilemez_sayisi"] = int(out["ayirt_edilemez"].sum())
        s["ilk20_icinde_p_ilk20_ge_0.5"] = int(((out["sira"] <= K) & (out["p_ilk20"] >= 0.5)).sum())
        R5, sp5, ot5 = sonuc["pm50"]
        q5, q95 = np.percentile(R5, 5, axis=1), np.percentile(R5, 95, axis=1)
        s["eski_duyarlilik_pm50"] = {
            "denemeler_spearman": dagilim(sp5), "ilk20_korunan_hucre": dagilim(ot5 * K),
            "ayirt_edilemez_sayisi": int(ayirt_edilemez_bayrak(sira, q5, q95, K).sum())}
        duy[fmt] = s
        bag[fmt] = {}
        for b, c in zip(BIL, sutunlar(fmt)):
            nb, eb = bag_ozeti(d[c].to_numpy())
            bag[fmt][b] = {"sutun": c, "benzersiz": nb, "en_buyuk_bag": eb, "en_buyuk_bag_orani": eb / n,
                           "sifir_orani": float((d[c] == 0).mean())}
        print(fmt, "ok", s["ayirt_edilemez_sayisi"], s["eski_duyarlilik_pm50"]["ayirt_edilemez_sayisi"])
    U = pd.concat(uzun, ignore_index=True)
    U.to_parquet(KOK / "features" / "firsat_skoru.parquet", index=False)
    csv = U.sort_values(["format", "sira"])[["format", "sira", "h3", "lat", "lng", "sira_p5", "sira_p50", "sira_p95",
                                              "p_ilk10", "p_ilk20", "ayirt_edilemez", "talep_skoru", "arz_skoru"]
                                             + [f"katki_{b}" for b in BIL]]
    csv.to_csv(KOK / "reports" / "siralama_h3.csv", index=False, float_format="%.6g")
    (KOK / "models" / "duyarlilik.json").write_text(
        json.dumps({"seed": SEED, "deneme": N_DENEME, "temel_aralik": "x U(0,8; 1,2)", "duyarlilik": duy, "bag_analizi": bag},
                   ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
