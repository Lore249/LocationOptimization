"""features/poi_market_haric_<sehir>.parquet üretimi + sağlamalar.
Kullanım: python tools/poi_market_haric_calistir.py --sehir istanbul [--overture-surum 2026-11-18.0]
Okur: h3_<sehir>.parquet, features/h3_ozellikler_<sehir>.parquet, places/marketler_<sehir>_bbox_<surum>.parquet."""
import argparse
import pathlib

import geopandas as gpd
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

import sehir as sh
from izokron import yaricap_toplami, yurume_esigi_m
from mesafe import haversine_m
from poi_market_haric import cikarma_maskeleri, GIDA_KATEGORILERI
from poi_cek import MARKET_KATEGORILERI


def main(sehir, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    yollar = [sh.h3_tablo(sehir, kok), sh.ozellik("h3_ozellikler", sehir, kok),
              sh.places_parquet(sehir, overture_surum, kok), sh.marketler_parquet(sehir, overture_surum, kok)]
    sh.girdi_denetle(*yollar)
    h = pd.read_parquet(yollar[0], columns=["h3", "lat", "lng"])
    oz = pd.read_parquet(yollar[1], columns=["h3", "poi_10dk"])
    pl = gpd.read_parquet(yollar[2], columns=["id", "geometry", "taxonomy"])
    mid = pd.read_parquet(yollar[3], columns=["id"])["id"]
    tax = pl["taxonomy"].map(lambda t: t.get("primary") if isinstance(t, dict) else None)
    print("market kategorileri:", MARKET_KATEGORILERI)
    print("places:", len(pl), "| market dosyası id:", len(mid), "benzersiz:", mid.is_unique)
    print("market idlerinden places'te bulunan:", int(pl["id"].isin(set(mid)).sum()))
    a, b, g = cikarma_maskeleri(pl["id"], tax, mid, MARKET_KATEGORILERI)
    gk = (g & ~a & ~b)
    print(f"(a) market dosyası: {a.sum()} | (b) market kategorili ama dosyada yok: {b.sum()} | "
          f"gıda kategorileri ek: {gk.sum()} | toplam gıda_haric çıkarılan: {g.sum()}")
    print("(b) kategori dağılımı:", tax[b].value_counts().to_dict())
    print("gıda ek kategori dağılımı:", tax[gk].value_counts().to_dict())
    print("gıda kategorileri (aranan) places'te:", {k: int((tax == k).sum()) for k in GIDA_KATEGORILERI})
    r = yurume_esigi_m(10)
    print("r (m):", r)
    pla, plo = pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy()
    cikar_m = a | b
    t = h.merge(oz, on="h3", how="left", validate="1:1")
    sat = lambda mask: yaricap_toplami(h["lat"], h["lng"], pla[mask], plo[mask], np.ones(int(mask.sum())), r).astype("int64")
    t["poi_10dk_market_haric"] = sat(~cikar_m)
    t["poi_10dk_gida_haric"] = sat(~g)
    t["poi_10dk"] = t["poi_10dk"].astype("int64")
    t = t[["h3", "lat", "lng", "poi_10dk", "poi_10dk_market_haric", "poi_10dk_gida_haric"]]
    t.to_parquet(sh.ozellik("poi_market_haric", sehir, kok), index=False)

    print("--- SAĞLAMA")
    print("satır:", len(t), "| girdi hücre:", len(h), "| h3 benzersiz:", t["h3"].is_unique, "| sıra aynı:", bool((t["h3"] == h["h3"]).all()))
    print("NaN:", int(t.isna().sum().sum()), "| negatif:", int((t[["poi_10dk", "poi_10dk_market_haric", "poi_10dk_gida_haric"]] < 0).sum().sum()))
    print("market_haric <= poi_10dk ihlal:", int((t["poi_10dk_market_haric"] > t["poi_10dk"]).sum()),
          "| gida_haric <= market_haric ihlal:", int((t["poi_10dk_gida_haric"] > t["poi_10dk_market_haric"]).sum()))
    print("poi_10dk yeniden hesap farkı (tüm POI, kopya kontrolü):", int((sat(np.ones(len(pl), bool)) != t["poi_10dk"]).sum()))
    ilk = h.iloc[:3]
    for ad, mask, beklenen in (("market_haric", ~cikar_m, len(pl) - int(cikar_m.sum())), ("gida_haric", ~g, len(pl) - int(g.sum()))):
        v = yaricap_toplami(ilk["lat"], ilk["lng"], pla[mask], plo[mask], np.ones(int(mask.sum())), 1e7)
        print(f"büyük r (1e7 m) {ad}: {[int(x) for x in v]} beklenen {beklenen}")
    rng = np.random.default_rng(20261129)
    ornek = rng.choice(len(t), 20, replace=False)
    fark = {"poi_10dk_market_haric": 0, "poi_10dk_gida_haric": 0}
    for i in ornek:
        d = haversine_m(t["lat"].iat[i], t["lng"].iat[i], pla, plo) <= r
        fark["poi_10dk_market_haric"] += int(int((d & ~cikar_m).sum()) != t["poi_10dk_market_haric"].iat[i])
        fark["poi_10dk_gida_haric"] += int(int((d & ~g).sum()) != t["poi_10dk_gida_haric"].iat[i])
    print("kaba kuvvet 20 hücre uyuşmazlık:", fark)
    for c in ("poi_10dk_market_haric", "poi_10dk_gida_haric"):
        print(f"Spearman(poi_10dk, {c}) = {spearmanr(t['poi_10dk'], t[c])[0]:.4f}")
    print("özet:", t[["poi_10dk", "poi_10dk_market_haric", "poi_10dk_gida_haric"]].describe().round(2).to_dict())
    print("toplam azalma %:", {c: round(100 * (1 - t[c].sum() / t["poi_10dk"].sum()), 2) for c in ("poi_10dk_market_haric", "poi_10dk_gida_haric")})


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    main(a.sehir, a.overture_surum, a.kok, a.yapilandirma)


if __name__ == "__main__":
    cli()
