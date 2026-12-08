"""Gerçek veri: izokron nüfusu ve format x alfa Huff beklenen payı -> features/*.parquet.
Kullanım: python tools/huff_calistir.py --sehir istanbul --ozet ozet.json [--overture-surum 2026-11-18.0]
Okur: data/islenmis/h3_<sehir>.parquet, data/ham/overture/marketler_<sehir>_bbox_<surum>.parquet.
Yazar: features/izokron_nufus_<sehir>.parquet (hücre tabanlı), features/huff_<sehir>.parquet.
Çıktı tabloları ve sağlama değerleri özet JSON'una yazılır; rapor bu özetten üretilir."""
import argparse
import json
import pathlib
import time

import numpy as np
import pandas as pd

import sehir as sh
from huff_aday import aday_huff
from izokron import yaricap_toplami, yurume_esigi_m
from siralama import ilk_k_ortusme, spearman

FORMATLAR = {"indirim": "indirim", "supermarket": "süpermarket", "mahalle_market": "mahalle market"}
ALFALAR = {"a15": 1.5, "a18": 1.8, "a20": 2.0}
D_MAX, D_MIN, CEKICILIK, K = 1500.0, 50.0, 1.0, 20


def main(ozet_yol, sehir, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    h3_yol = sh.h3_tablo(sehir, kok)
    mk_yol = sh.marketler_parquet(sehir, overture_surum, kok)
    sh.girdi_denetle(h3_yol, mk_yol)
    h = pd.read_parquet(h3_yol, columns=["h3", "lat", "lng", "nufus"])
    m = pd.read_parquet(mk_yol, columns=["format", "nokta_turu", "lat", "lon"])
    (kok / "features").mkdir(exist_ok=True)
    ozet = {"hucre_sayisi": int(len(h)), "nufus_toplam": float(h["nufus"].sum())}

    # 1) izokron
    iz = h[["h3", "lat", "lng"]].copy()
    esik = {}
    for dk in (5, 10):
        r = yurume_esigi_m(dk)
        esik[dk] = r
        iz[f"nufus_{dk}dk"] = yaricap_toplami(h["lat"], h["lng"], h["lat"], h["lng"], h["nufus"], r)
    iz.to_parquet(sh.ozellik("izokron_nufus", sehir, kok), index=False)
    ozet["esik_m"] = {str(k): v for k, v in esik.items()}
    n5, n10 = iz["nufus_5dk"].to_numpy(), iz["nufus_10dk"].to_numpy()
    ozet["izokron"] = {
        "hucre": int(len(iz)), "monoton_ihlal": int((n10 < n5 - 1e-9).sum()),
        "nufus_5dk_ge_hucre_nufusu_ihlal": int((n5 < h["nufus"].to_numpy() - 1e-9).sum()),
        "negatif": int((iz[["nufus_5dk", "nufus_10dk"]] < 0).sum().sum()),
        "nan": int(iz[["nufus_5dk", "nufus_10dk"]].isna().sum().sum()),
        "dagilim": {c: iz[c].describe(percentiles=[.5, .9]).round(1).to_dict() for c in ("nufus_5dk", "nufus_10dk")},
        "spearman_5_10": spearman(n5, n10), "ilk20_ortusme_5_10": ilk_k_ortusme(n5, n10, K),
        "ort_nufus_oran_10_5": float(n10.sum() / n5.sum()),
    }

    # 2) Huff
    talep = h[h["nufus"] > 0]
    ozet["talep_hucre"] = int(len(talep))
    ozet["rakip"] = {}
    out = h[["h3", "lat", "lng"]].copy()
    maks_sapma = 0.0
    sure = {}
    for fk, fad in FORMATLAR.items():
        mk = m[(m["nokta_turu"] == "magaza") & (m["format"] == fad)]
        ozet["rakip"][fk] = int(len(mk))
        for ak, alfa in ALFALAR.items():
            t0 = time.time()
            o = aday_huff(talep["lat"], talep["lng"], talep["nufus"], h["lat"], h["lng"],
                          mk["lat"], mk["lon"], alfa=alfa, d_max=D_MAX, d_min=D_MIN, cekicilik=CEKICILIK)
            out[f"cekim_{fk}_{ak}"] = o["beklenen_cekim"]
            out[f"pay_{fk}_{ak}"] = o["beklenen_pay"]
            maks_sapma = max(maks_sapma, o["maks_satir_sapma"])
            sure[f"{fk}_{ak}"] = round(time.time() - t0, 1)
        out[f"rakip_{fk}"] = o["rakip_sayisi"]
    out.to_parquet(sh.ozellik("huff", sehir, kok), index=False)
    ozet["maks_satir_sapma"] = maks_sapma
    ozet["sure_sn"] = sure
    pay_cols = [c for c in out.columns if c.startswith(("pay_", "cekim_"))]
    ozet["huff_dogrulama"] = {
        "hucre": int(len(out)), "negatif": int((out[pay_cols] < 0).sum().sum()),
        "nan": int(out[pay_cols].isna().sum().sum()),
        "pay_1_ustu": int((out[[c for c in pay_cols if c.startswith("pay_")]] > 1 + 1e-12).sum().sum()),
    }
    # 3) duyarlılık
    duy = {}
    for fk in FORMATLAR:
        d = {"rakip_sayisi_dagilim": out[f"rakip_{fk}"].describe().round(2).to_dict(), "alfa": {}}
        base = out[f"pay_{fk}_a18"].to_numpy()
        d["pay_tam_1_hucre_a18"] = int((base >= 1 - 1e-12).sum())   # d_max içinde rakip yok (bağlı değerler)
        d["pay_0_hucre_a18"] = int((base == 0).sum())               # d_max içinde nüfuslu talep hücresi yok
        d["pay_ara_deger_hucre_a18"] = int(((base > 0) & (base < 1 - 1e-12)).sum())
        for ak, alfa in ALFALAR.items():
            p = out[f"pay_{fk}_{ak}"].to_numpy()
            d["alfa"][ak] = {"min": float(p.min()), "ort": float(p.mean()), "maks": float(p.max()),
                             "spearman_a18": spearman(p, base), "ilk20_a18": ilk_k_ortusme(p, base, K),
                             "ilk20_cekim_a18": ilk_k_ortusme(out[f"cekim_{fk}_{ak}"], out[f"cekim_{fk}_a18"], K),
                             "spearman_cekim_a18": spearman(out[f"cekim_{fk}_{ak}"], out[f"cekim_{fk}_a18"])}
        duy[fk] = d
    ozet["duyarlilik"] = duy
    pathlib.Path(ozet_yol).write_text(json.dumps(ozet, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("bitti", json.dumps({"maks_satir_sapma": maks_sapma, "sure": sure}))


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--ozet", required=True)
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    main(a.ozet, a.sehir, a.overture_surum, a.kok, a.yapilandirma)


if __name__ == "__main__":
    cli()
