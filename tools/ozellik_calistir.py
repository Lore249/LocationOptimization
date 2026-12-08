"""features/h3_ozellikler_<sehir>.parquet üretimi + sağlamalar (özet JSON).
Kullanım: python tools/ozellik_calistir.py --sehir istanbul --ozet ozet.json [--overture-surum 2026-11-18.0]
Okur: h3_<sehir>.parquet, features/izokron_nufus_<sehir>.parquet, features/huff_<sehir>.parquet, places/marketler_<sehir>_bbox_<surum>.parquet."""
import argparse
import json
import pathlib

import geopandas as gpd
import numpy as np
import pandas as pd

import sehir as sh
from izokron import yaricap_toplami, yurume_esigi_m
from mesafe import haversine_m

FORMATLAR = {"indirim": "indirim", "supermarket": "süpermarket", "mahalle_market": "mahalle market"}


def main(ozet_yol, sehir, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None, tohum=0):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    yollar = [sh.h3_tablo(sehir, kok), sh.ozellik("izokron_nufus", sehir, kok), sh.ozellik("huff", sehir, kok),
              sh.places_parquet(sehir, overture_surum, kok), sh.marketler_parquet(sehir, overture_surum, kok)]
    sh.girdi_denetle(*yollar)
    h = pd.read_parquet(yollar[0], columns=["h3", "lat", "lng", "nufus", "isik"])
    iz = pd.read_parquet(yollar[1], columns=["h3", "nufus_5dk", "nufus_10dk"])
    hf_cols = ["h3"] + [f"cekim_{f}_{a}" for f in FORMATLAR for a in ("a18", "a15", "a20")]
    hf = pd.read_parquet(yollar[2], columns=hf_cols)
    pl = gpd.read_parquet(yollar[3], columns=["geometry"])
    m = pd.read_parquet(yollar[4], columns=["format", "nokta_turu", "lat", "lon"])
    r10 = yurume_esigi_m(10)
    pla, plo = pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy()

    t = h[["h3", "lat", "lng"]].copy()
    t["aday"] = (h["nufus"] > 0).to_numpy()
    t = t.merge(iz, on="h3", how="left", validate="1:1")
    t["isik"] = h["isik"].to_numpy()
    t["poi_10dk"] = yaricap_toplami(h["lat"], h["lng"], pla, plo, np.ones(len(pla)), r10).astype("int64")
    mag = {}
    for fk, fad in FORMATLAR.items():
        mk = m[(m["nokta_turu"] == "magaza") & (m["format"] == fad)]
        mag[fk] = mk
        t[f"rakip_10dk_{fk}"] = yaricap_toplami(h["lat"], h["lng"], mk["lat"], mk["lon"],
                                                  np.ones(len(mk)), r10).astype("int64")
    sira = [f"cekim_{f}_a18" for f in FORMATLAR] + [f"cekim_{f}_a15" for f in FORMATLAR] + [f"cekim_{f}_a20" for f in FORMATLAR]
    t = t.merge(hf[["h3"] + sira], on="h3", how="left", validate="1:1")
    t.to_parquet(sh.ozellik("h3_ozellikler", sehir, kok), index=False)

    # --- sağlamalar
    sayisal = t.drop(columns=["h3", "aday"])
    ozet = {"satir": int(len(t)), "h3_benzersiz": bool(t["h3"].is_unique), "sutunlar": list(t.columns),
            "nan": {c: int(v) for c, v in t.isna().sum().items() if v},
            "negatif": {c: int(v) for c, v in (sayisal < 0).sum().items() if v},
            "aday_sayisi": int(t["aday"].sum()), "esik_m": r10,
            "poi_kaynak": int(len(pl)), "rakip_kaynak": {k: int(len(v)) for k, v in mag.items()}}
    ilk3 = h.iloc[:3]
    ozet["buyuk_r_poi"] = [int(x) for x in yaricap_toplami(ilk3["lat"], ilk3["lng"], pla, plo, np.ones(len(pla)), 1e7)]
    ozet["buyuk_r_rakip"] = {k: [int(x) for x in yaricap_toplami(ilk3["lat"], ilk3["lng"], v["lat"], v["lon"], np.ones(len(v)), 1e7)]
                             for k, v in mag.items()}
    rng = np.random.default_rng(tohum)
    ornek = rng.choice(len(t), 20, replace=False)
    uyum = {"poi_10dk": 0, "rakip": 0, "kaynak_sutun": 0}
    for i in ornek:
        la, ln = t["lat"].iat[i], t["lng"].iat[i]
        uyum["poi_10dk"] += int(int((haversine_m(la, ln, pla, plo) <= r10).sum()) != t["poi_10dk"].iat[i])
        for k, v in mag.items():
            uyum["rakip"] += int(int((haversine_m(la, ln, v["lat"].to_numpy(), v["lon"].to_numpy()) <= r10).sum())
                                 != t[f"rakip_10dk_{k}"].iat[i])
        hh = t["h3"].iat[i]
        kay = {"nufus_5dk": iz.set_index("h3").loc[hh, "nufus_5dk"], "nufus_10dk": iz.set_index("h3").loc[hh, "nufus_10dk"],
               "isik": h.set_index("h3").loc[hh, "isik"]}
        for c in sira:
            kay[c] = hf.set_index("h3").loc[hh, c]
        for c, v in kay.items():
            uyum["kaynak_sutun"] += int(not np.isclose(t[c].iat[i], v, rtol=0, atol=0, equal_nan=True))
    ozet["ornek_20_uyumsuzluk"] = uyum
    ozet["ornek_h3_ilk3"] = [str(x) for x in t["h3"].iloc[ornek[:3]]]
    ozet["aday_nufus_tutarli"] = bool(((h["nufus"] > 0).to_numpy() == t["aday"].to_numpy()).all())
    d = {c: t[c].describe(percentiles=[.5, .95]).round(2).to_dict() for c in
         ["nufus_5dk", "nufus_10dk", "isik", "poi_10dk"] + [f"rakip_10dk_{k}" for k in FORMATLAR]}
    ozet["dagilim"] = d
    pathlib.Path(ozet_yol).write_text(json.dumps(ozet, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print("bitti")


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
