"""POI kapsam karşılaştırması (Faz 6.3, karar 23): iki şehrin H3 tablosunda nüfuslu hücrelerde 1.000 kişi başına POI ve
market, zinciri bilinmeyen market oranı ve BİM kayıt sayısı. Yalnızca ölçer; yorum ve neden yazmaz.
Tanımlar:
- Nüfuslu hücre: nufus > eşik (varsayılan 0). Eşik 0 iken en küçük nüfuslu hücreler çok gürültülüdür; bu yüzden eşik 50
  için de ayrı satır üretilir.
- toplu_oran = (nüfuslu hücrelerdeki sayı toplamı) / (nüfuslu hücrelerdeki nüfus toplamı) * 1000. Nüfussuz
  hücrelerdeki POI ve market bu orana girmez.
- Sütun adları: `nufuslu_hucre_sayi_toplami` yalnızca nüfuslu hücrelerin sayı toplamı, `nufussuz_sayi` nüfussuz hücrelerin
  sayı toplamı, `tum_hucre_sayi_toplami` ikisinin toplamı (ilçenin/şehrin bütün hücreleri; H3 tablosunun toplamıyla aynı).
- kayitsiz_nufuslu_hucre_payi: nüfuslu hücreler içinde sayısı 0 olanların payı (0-1).
- hucre_orani: her nüfuslu hücrenin sayı / nufus * 1000 değeri; ortanca ve dilimler (p10, p25, p50, p75, p90) bunlardandır.
- İstanbul'da yalnızca ilçesi olan hücreler (il içi) alınır; ilçe eşlemesi tools/ilce.py'nin hucre_ilce_esle işleviyle
  aynı sınır dosyasından yapılır.
Kullanım:
  python tools/poi_kapsam.py --sehir sakarya --karsilastir istanbul --cikti-dizin gecici/sakarya-veri/kapsam \
      [--h3-a yol --market-a yol] [--tablo-adi sakarya_istanbul]
"""
import argparse
import json
import pathlib

import geopandas as gpd
import numpy as np
import pandas as pd

import ilce as il
import sehir as sh
from h3_indirge import slug

DILIMLER = (0.10, 0.25, 0.50, 0.75, 0.90)
ESIKLER = (0, 50)
SAYIM_SUTUNLARI = ("poi_toplam", "market_toplam")


def oran_ozeti(df, sutun, min_nufus=0.0):
    """df: nufus + sutun içeren tablo. Nüfuslu (nufus > min_nufus) hücrelerde 1.000 kişi başına sayı özeti."""
    n = df["nufus"].to_numpy(dtype=float)
    x = df[sutun].to_numpy(dtype=float)
    m = n > min_nufus
    ozet = {"nufuslu_hucre": int(m.sum()), "nufus_toplam": float(n[m].sum()),
            "nufuslu_hucre_sayi_toplami": float(x[m].sum()), "nufussuz_sayi": float(x[~m].sum()),
            "tum_hucre_sayi_toplami": float(x.sum()),
            "kayitsiz_nufuslu_hucre_payi": (float((x[m] == 0).mean()) if m.sum() else None)}
    if m.sum() == 0 or n[m].sum() <= 0:
        ozet.update({"toplu_oran": None, "ortanca": None, **{f"p{int(q * 100)}": None for q in DILIMLER}})
        return ozet
    r = x[m] / n[m] * 1000.0
    ozet["toplu_oran"] = float(x[m].sum() / n[m].sum() * 1000.0)
    for q in DILIMLER:
        ozet[f"p{int(q * 100)}"] = float(np.quantile(r, q))
    ozet["ortanca"] = ozet["p50"]
    return ozet


def hucre_ilce(h3_df, ilceler):
    """H3 tablosu (lat, lng) -> adm2_pcode, adm2_name, ilcesiz (tools/ilce.py ile)."""
    es = il.hucre_ilce_esle(h3_df["lat"], h3_df["lng"], ilceler)
    out = h3_df[["h3"]].reset_index(drop=True).copy()
    for c in ("adm2_pcode", "adm2_name", "ilcesiz"):
        out[c] = es[c].to_numpy()
    return out


def sehir_ozeti(h3_df, ilceler, esik_listesi=ESIKLER):
    """Şehir geneli ve ilçe bazında oran özetleri. Yalnızca ilçeli hücreler (il içi).
    Döner: {'genel': {sutun: {esik: özet}}, 'ilce': DataFrame(uzun biçim), 'hucre_ilceli': n, 'hucre_ilcesiz': n}."""
    eslesme = hucre_ilce(h3_df, ilceler)
    t = h3_df.reset_index(drop=True).copy()
    t["adm2_pcode"] = eslesme["adm2_pcode"].to_numpy()
    t["adm2_name"] = eslesme["adm2_name"].to_numpy()
    t["ilcesiz"] = eslesme["ilcesiz"].to_numpy()
    ic = t[~t["ilcesiz"]]
    genel = {s: {str(e): oran_ozeti(ic, s, e) for e in esik_listesi} for s in SAYIM_SUTUNLARI}
    satir = []
    for (kod, ad), g in ic.groupby(["adm2_pcode", "adm2_name"]):
        for s in SAYIM_SUTUNLARI:
            for e in esik_listesi:
                o = oran_ozeti(g, s, e)
                satir.append({"adm2_pcode": kod, "adm2_name": ad, "sutun": s, "min_nufus": e,
                              "hucre_sayisi": int(len(g)), **o})
    mt = int(ic["market_toplam"].sum()) if "market_toplam" in ic else 0
    bil = int(ic["market_zincir_bilinmiyor"].sum()) if "market_zincir_bilinmiyor" in ic else None
    bim = int(ic["market_zincir_bim"].sum()) if "market_zincir_bim" in ic else 0
    il_ici_market = {"market_kayit": mt, "zincir_bilinmiyor": bil,
                     "zincir_bilinmiyor_oran": (bil / mt if (mt and bil is not None) else None), "bim_kayit": bim}
    return {"genel": genel, "ilce": pd.DataFrame(satir), "il_ici_market": il_ici_market, "hucre_ilceli": int(len(ic)),
            "hucre_ilcesiz": int(t["ilcesiz"].sum()), "ilcesiz_nufus": float(t.loc[t["ilcesiz"], "nufus"].sum()),
            "ilcesiz_poi": int(t.loc[t["ilcesiz"], "poi_toplam"].sum()),
            "ilcesiz_market": int(t.loc[t["ilcesiz"], "market_toplam"].sum())}


def market_ozeti(yol, zincir_sutun="zincir"):
    """Market dosyasında kayıt sayısı, zinciri bilinmeyen sayı/oran ve BİM kayıt sayısı (ad slug 'bim')."""
    g = gpd.read_parquet(yol, columns=[zincir_sutun, "geometry"])
    ad = g[zincir_sutun].map(slug)
    n = int(len(g))
    bil = int((ad == "bilinmiyor").sum())
    return {"market_kayit": n, "zincir_bilinmiyor": bil, "zincir_bilinmiyor_oran": (bil / n if n else None),
            "bim_kayit": int((ad == "bim").sum())}


def ilce_ozeti(ilce_df, sutun, esik=0):
    """İlçe tablosundan (uzun biçim) bir sütun ve eşik için ilçeler arası ortanca/min/maks (toplu_oran)."""
    s = ilce_df[(ilce_df["sutun"] == sutun) & (ilce_df["min_nufus"] == esik)]["toplu_oran"].dropna()
    if len(s) == 0:
        return {"ilce_sayisi": 0, "min": None, "ortanca": None, "maks": None}
    return {"ilce_sayisi": int(len(s)), "min": float(s.min()), "ortanca": float(s.median()), "maks": float(s.max())}


def _ilceler(sehir, kok, yapilandirma, zip_yol):
    kayit = sh.sehir_bilgi(sehir, yol=yapilandirma)
    tum = il.oku_ilce(zip_yol)
    return il.il_sec(tum, kayit["adm1_pcode"])


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--karsilastir", required=True, help="referans şehir anahtarı (örn. istanbul)")
    p.add_argument("--cikti-dizin", required=True)
    p.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    p.add_argument("--h3-a", default=None, help="--sehir için H3 tablosu (varsayılan standart yol)")
    p.add_argument("--market-a", default=None, help="--sehir için market dosyası (varsayılan standart yol)")
    p.add_argument("--market-a-ham", default=None, help="isteğe bağlı: --sehir için kırpılmamış market dosyası (ek satır)")
    p.add_argument("--sinir-zip", default=None)
    a = p.parse_args(argv)
    kok = pathlib.Path(a.kok) if a.kok else sh.KOK
    try:
        zip_yol = pathlib.Path(a.sinir_zip) if a.sinir_zip else kok / "data/ham/sinir/tur_admin_boundaries.shp.zip"
        girdiler = {a.sehir: (pathlib.Path(a.h3_a) if a.h3_a else sh.h3_tablo(a.sehir, kok),
                              pathlib.Path(a.market_a) if a.market_a else sh.marketler_parquet(a.sehir, a.overture_surum, kok)),
                    a.karsilastir: (sh.h3_tablo(a.karsilastir, kok),
                                    sh.marketler_parquet(a.karsilastir, a.overture_surum, kok))}
        sh.girdi_denetle(zip_yol, *[y for ik in girdiler.values() for y in ik])
        sonuc, ilce_csv = {}, []
        for ad, (h3y, mar) in girdiler.items():
            h = pd.read_parquet(h3y)
            ilceler = _ilceler(ad, kok, a.yapilandirma, zip_yol)
            o = sehir_ozeti(h, ilceler)
            tab = o.pop("ilce")
            tab.insert(0, "sehir", ad)
            ilce_csv.append(tab)
            o["ilce_toplu_oran_ozeti"] = {s: {str(e): ilce_ozeti(tab, s, e) for e in ESIKLER} for s in SAYIM_SUTUNLARI}
            o["market_dosyasi"] = market_ozeti(mar)
            o["h3_hucre"] = int(len(h))
            sonuc[ad] = o
        if a.market_a_ham:
            sh.girdi_denetle(a.market_a_ham)
            sonuc[a.sehir]["market_dosyasi_ham"] = market_ozeti(a.market_a_ham)
    except (sh.SehirHatasi, il.IlceHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)
    d = pathlib.Path(a.cikti_dizin)
    d.mkdir(parents=True, exist_ok=True)
    pd.concat(ilce_csv, ignore_index=True).to_csv(d / f"kapsam_ilce_{a.sehir}_{a.karsilastir}.csv", index=False)
    (d / f"kapsam_{a.sehir}_{a.karsilastir}.json").write_text(
        json.dumps(sonuc, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    print(json.dumps({k: {"h3_hucre": v["h3_hucre"], "hucre_ilceli": v["hucre_ilceli"],
                          "market": v["market_dosyasi"],
                          "il_ici_market": v["il_ici_market"]} for k, v in sonuc.items()}, ensure_ascii=False, indent=1))
    return sonuc


if __name__ == "__main__":
    cli()
