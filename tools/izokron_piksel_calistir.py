"""Piksel tabanlı yürüme nüfusu: 100 m nüfus piksellerini hücre merkezi yarıçapında topla.
Kullanım: python tools/izokron_piksel_calistir.py --sehir istanbul --ozet ozet.json [--worldpop-yil 2025]
Okur: features/izokron_nufus_<sehir>.parquet (huff_calistir çıktısı, hücre tabanlı) ve data/islenmis/h3_<sehir>.parquet.
Yazar: features/izokron_nufus_<sehir>.parquet (h3, lat, lng, nufus_5dk, nufus_10dk [piksel], *_hucre [eski])."""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd
import rasterio

from izokron import raster_noktalari, yaricap_toplami, yurume_esigi_m
import sehir as sh
from mesafe import haversine_m
from siralama import ilk_k_ortusme, spearman


def main(ozet_yol, sehir, worldpop_yil=sh.VARSAYILAN_WORLDPOP_YIL, kok=None, yapilandirma=None):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    tif = sh.nufus_tif(sehir, worldpop_yil, kok)
    yol = sh.ozellik("izokron_nufus", sehir, kok)
    h3_yol = sh.h3_tablo(sehir, kok)
    sh.girdi_denetle(tif, yol, h3_yol)
    h = pd.read_parquet(h3_yol, columns=["h3", "lat", "lng", "nufus"])
    eski = pd.read_parquet(yol)
    if "nufus_5dk_hucre" in eski.columns:   # yeniden çalıştırma: eskiyi koru
        eski = eski.rename(columns={})
        e5, e10 = eski["nufus_5dk_hucre"].to_numpy(), eski["nufus_10dk_hucre"].to_numpy()
    else:
        assert (eski["h3"].to_numpy() == h["h3"].to_numpy()).all()
        e5, e10 = eski["nufus_5dk"].to_numpy(), eski["nufus_10dk"].to_numpy()
    lat, lng, deger = raster_noktalari(tif)
    with rasterio.open(tif) as d:
        sol, alt, sag, ust = d.bounds
    r5, r10 = yurume_esigi_m(5), yurume_esigi_m(10)
    out = h[["h3", "lat", "lng"]].copy()
    for ad, r in (("5dk", r5), ("10dk", r10)):
        out[f"nufus_{ad}"] = yaricap_toplami(h["lat"], h["lng"], lat, lng, deger, r)
    out["nufus_5dk_hucre"], out["nufus_10dk_hucre"] = e5, e10
    out.to_parquet(yol, index=False)

    n5, n10 = out["nufus_5dk"].to_numpy(), out["nufus_10dk"].to_numpy()
    sayi5 = yaricap_toplami(h["lat"], h["lng"], lat, lng, np.ones(len(lat)), r5)
    sayi10 = yaricap_toplami(h["lat"], h["lng"], lat, lng, np.ones(len(lat)), r10)
    buyuk = yaricap_toplami(h["lat"].iloc[:3], h["lng"].iloc[:3], lat, lng, deger, 1e7)
    # daire raster sınırından taşıyor mu: merkezin dört kenara (en yakın kenar noktası) uzaklığı < r
    d_bati = haversine_m(h["lat"], h["lng"], h["lat"], sol)
    d_dogu = haversine_m(h["lat"], h["lng"], h["lat"], sag)
    d_gun = haversine_m(h["lat"], h["lng"], alt, h["lng"])
    d_kuz = haversine_m(h["lat"], h["lng"], ust, h["lng"])
    kenar = np.minimum.reduce([d_bati, d_dogu, d_gun, d_kuz])
    q = lambda a: {k: float(v) for k, v in pd.Series(a).describe(percentiles=[.05, .5, .95]).items()}
    oran = n10[n5 > 0] / n5[n5 > 0]
    ozet = {
        "esik_m": {"5": r5, "10": r10}, "hucre": int(len(out)), "piksel_sayisi": int(len(deger)),
        "raster_toplam": float(deger.sum()), "buyuk_r_toplam": [float(x) for x in buyuk],
        "negatif": int((out[["nufus_5dk", "nufus_10dk"]] < 0).sum().sum()),
        "nan": int(out.isna().sum().sum()),
        "ihlal_10_lt_5": int((n10 < n5 - 1e-9).sum()),
        "piksel_sayisi_5dk": q(sayi5), "piksel_sayisi_10dk": q(sayi10),
        "tasan_5dk": int((kenar < r5).sum()), "tasan_10dk": int((kenar < r10).sum()),
        "nufus_dagilim": {"5dk": q(n5), "10dk": q(n10), "5dk_hucre": q(e5), "10dk_hucre": q(e10)},
        "piksel_5_vs_10": {"spearman": spearman(n5, n10), "ilk20": ilk_k_ortusme(n5, n10, 20)},
        "piksel_10_vs_eski10": {"spearman": spearman(n10, e10), "ilk20": ilk_k_ortusme(n10, e10, 20)},
        "piksel_5_vs_eski5": {"spearman": spearman(n5, e5), "ilk20": ilk_k_ortusme(n5, e5, 20)},
        "oran_10_5": q(oran), "toplam_oran_10_5": float(n10.sum() / n5.sum()),
        "hucre_nufus_toplam": float(h["nufus"].sum()),
        "sifir_5dk_piksel": int((n5 == 0).sum()), "sifir_5dk_hucre_eski": int((e5 == 0).sum()),
    }
    pathlib.Path(ozet_yol).write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    print("bitti")


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--ozet", required=True)
    ap.add_argument("--worldpop-yil", type=int, default=sh.VARSAYILAN_WORLDPOP_YIL)
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    main(a.ozet, a.sehir, a.worldpop_yil, a.kok, a.yapilandirma)


if __name__ == "__main__":
    cli()
