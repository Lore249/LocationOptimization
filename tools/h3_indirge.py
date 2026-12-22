"""H3 indirgeme: nüfus (toplam), POI (sayım, market zincir/format kırılımı), gece ışığı (merkez örnekleme).
Piksel merkezi hücreye atanır; nüfus toplanır (toplam korunur); ışık için hücre merkezinin düştüğü pikselin değeri alınır (sütun `isik`).
Kullanım:
  python tools/h3_indirge.py --sehir istanbul [--nufus NUFUS.tif] [--poi POI.parquet] [--market MARKET.parquet] \
      [--cikti CIKTI.parquet] [--isik ISIK.tif] [--bbox 28.5 40.8 29.5 41.3] [--res 9] \
      [--worldpop-yil 2025] [--overture-surum 2026-11-18.0]
--sehir zorunlu; --bbox verilmezse config/sehirler.json'daki bbox okunur (null ise çıkış kodu 2).
alan_turu: dikdortgen (İstanbul) -> evren bbox hücreleri + veri hücreleri (davranış değişmez);
  ilce_birlesimi (Sakarya) -> aynı evren, ek olarak YALNIZCA merkezi ilçe birleşimi poligonunda (sınır dahil) kalan
  hücreler tutulur (data/islenmis/alan_<sehir>.gpkg; --alan ile değiştirilir). Poligon dışı hücrelerin nüfus, POI ve
  market toplamı özette ayrıca yazılır; tabloya girmez.
Verilmeyen --nufus/--poi/--market yolları sehir.py'nin standart şehirli adlarından gelir (--worldpop-yil, --overture-surum);
ilce_birlesimi şehirde --poi/--market varsayılanı ilçe birleşimiyle kırpılmış dosyadır (tools/poi_kirp.py üretir).
--cikti verilmezse data/islenmis/h3_<sehir>.parquet; bu dosya zaten varsa --ustune-yaz olmadan durur (çıkış kodu 2).
bbox sırası: batı güney doğu kuzey (derece). Sütun adları argümandır.
"""
import argparse
import json
import pathlib
import re
import unicodedata

import geopandas as gpd
import h3
import numpy as np
import pandas as pd
import rasterio
import shapely

import sehir as sh

_TR = str.maketrans({"ı": "i", "İ": "i", "I": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                     "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"})


def slug(metin):
    """Küçük harf, ASCII, boşluk/noktalama -> '_'. Boş/None -> 'bilinmiyor'."""
    if metin is None or (isinstance(metin, float) and np.isnan(metin)):
        return "bilinmiyor"
    s = unicodedata.normalize("NFKD", str(metin).translate(_TR).lower())
    s = s.encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "bilinmiyor"


def _raster_hucre(yol, res):
    """Geçerli (nodata/NaN hariç) piksellerin merkezini hücreye atar. Döner: DataFrame(h3, deger)."""
    with rasterio.open(yol) as d:
        a = d.read(1, masked=True)
        gecerli = ~np.ma.getmaskarray(a) & np.isfinite(a.filled(0))
        satir, sutun = np.nonzero(gecerli)
        x, y = rasterio.transform.xy(d.transform, satir, sutun, offset="center")
        deger = np.asarray(a.data)[satir, sutun].astype("float64")
    hucre = [h3.latlng_to_cell(la, ln, res) for la, ln in zip(y, x)]
    return pd.DataFrame({"h3": hucre, "deger": deger})


def nufus_hucre(yol, res=9):
    """Hücre başına piksel toplamı. Döner: (Series, kaynak_toplam)."""
    df = _raster_hucre(yol, res)
    return df.groupby("h3")["deger"].sum(), float(df["deger"].sum())


def isik_hucre(yol, hucreler):
    """Hücre merkezinin düştüğü raster pikselinin değeri (en yakın komşu örnekleme).
    Raster dışı, nodata ve NaN merkezler NaN. Döner: Series (index=hucreler)."""
    hucreler = list(hucreler)
    with rasterio.open(yol) as d:
        a = d.read(1, masked=True)
        veri = np.ma.filled(a.astype("float64"), np.nan)
        merkez = [h3.cell_to_latlng(h) for h in hucreler]
        lat = np.array([m[0] for m in merkez])
        lng = np.array([m[1] for m in merkez])
        sat, kol = rasterio.transform.rowcol(d.transform, lng, lat)
        sat, kol = np.asarray(sat), np.asarray(kol)
    icinde = (sat >= 0) & (sat < veri.shape[0]) & (kol >= 0) & (kol < veri.shape[1])
    deger = np.full(len(hucreler), np.nan)
    deger[icinde] = veri[sat[icinde], kol[icinde]]
    return pd.Series(deger, index=hucreler, name="isik")


def _noktalar(yol, geom):
    gdf = gpd.read_parquet(yol)
    g = gdf[geom]
    return gdf, g.x.to_numpy(), g.y.to_numpy()


def _hucreler(gdf, x, y, res):
    return pd.Series([h3.latlng_to_cell(la, ln, res) for la, ln in zip(y, x)],
                     index=gdf.index, name="h3")


def poi_say(yol, res=9, geom="geometry"):
    gdf, x, y = _noktalar(yol, geom)
    return _hucreler(gdf, x, y, res).value_counts(), len(gdf)


def market_kirilim(yol, res=9, geom="geometry", zincir="zincir", format_="format"):
    """Döner: (geniş DataFrame [market_toplam, market_zincir_*, market_format_*], n)."""
    gdf, x, y = _noktalar(yol, geom)
    hc = _hucreler(gdf, x, y, res)
    parcalar = [hc.value_counts().rename("market_toplam")]
    for sutun, onek in ((zincir, "market_zincir_"), (format_, "market_format_")):
        ad = gdf[sutun].map(slug)
        gen = pd.crosstab(hc, ad)
        gen.columns = [onek + c for c in gen.columns]
        parcalar.append(gen)
    return pd.concat(parcalar, axis=1), len(gdf)


def poligon_icinde(hucreler, poligon):
    """Hücre merkezi poligonla kesişiyor mu (sınır dahil). Döner: bool dizisi (girdi sırası)."""
    hucreler = list(hucreler)
    if not hucreler:
        return np.zeros(0, dtype=bool)
    merkez = [h3.cell_to_latlng(h) for h in hucreler]
    lat = np.array([m[0] for m in merkez])
    lng = np.array([m[1] for m in merkez])
    return np.asarray(shapely.intersects_xy(poligon, lng, lat), dtype=bool)


def evren(bbox, res, *hucre_kumeleri, poligon=None):
    """Hücre evreni: bbox hücreleri + veri hücreleri. poligon verilirse (ilce_birlesimi) merkezi poligon dışında
    kalan hücreler çıkarılır; poligon None ise davranış önceki gibidir."""
    b, g, d, k = bbox
    poly = h3.LatLngPoly([(g, b), (g, d), (k, d), (k, b)])
    kume = set(h3.geo_to_cells(poly, res))
    for h in hucre_kumeleri:
        kume |= set(h)
    kume = sorted(kume)
    if poligon is not None:
        ic = poligon_icinde(kume, poligon)
        kume = [h for h, i in zip(kume, ic) if i]
    return kume


def tablo_olustur(bbox, nufus_tif, poi_pq, market_pq, isik_tif=None, res=9,
                  poi_geom="geometry", market_geom="geometry",
                  zincir="zincir", format_="format", poligon=None):
    nufus, kaynak_nufus = nufus_hucre(nufus_tif, res)
    poi, n_poi = poi_say(poi_pq, res, poi_geom)
    mar, n_mar = market_kirilim(market_pq, res, market_geom, zincir, format_)

    kumeler = [nufus.index, poi.index, mar.index]
    idx = evren(bbox, res, *kumeler, poligon=poligon)
    df = pd.DataFrame(index=pd.Index(idx, name="h3"))
    df["nufus"] = nufus.reindex(idx).fillna(0.0)
    df["poi_toplam"] = poi.reindex(idx).fillna(0).astype("int64")
    mar = mar.reindex(idx).fillna(0).astype("int64")
    df = df.join(mar)
    if isik_tif:
        df["isik"] = isik_hucre(isik_tif, idx).to_numpy()  # hücre merkezi örneklemesi; değersiz NaN
    merkez = [h3.cell_to_latlng(h) for h in idx]
    df["lat"] = [m[0] for m in merkez]
    df["lng"] = [m[1] for m in merkez]
    df = df.reset_index()

    ozet = {
        "hucre_sayisi": int(len(df)), "h3_cozunurluk": res,
        "kaynak_nufus_toplam": kaynak_nufus,
        "tablo_nufus_toplam": float(df["nufus"].sum()),
        "nufus_goreli_fark_yuzde": (float((df["nufus"].sum() - kaynak_nufus) / kaynak_nufus * 100)
                                    if kaynak_nufus else None),
        "kaynak_poi_toplam": int(n_poi), "tablo_poi_toplam": int(df["poi_toplam"].sum()),
        "kaynak_market_toplam": int(n_mar), "tablo_market_toplam": int(df["market_toplam"].sum()),
        "isik_var": bool(isik_tif),
    }
    if isik_tif:
        n_nan = int(df["isik"].isna().sum())
        ozet.update({"isik_nan_hucre": n_nan, "isik_nan_oran": n_nan / len(df),
                     "isik_min": float(df["isik"].min()), "isik_ort": float(df["isik"].mean()),
                     "isik_maks": float(df["isik"].max())})
    if poligon is not None:
        # poligon dışında kalan (tabloya girmeyen) veri: kaynak toplam - tablo toplam
        ozet.update({"alan_suzgeci": "hucre_merkezi_poligon_icinde",
                     "nufus_poligon_disi": ozet["kaynak_nufus_toplam"] - ozet["tablo_nufus_toplam"],
                     "poi_poligon_disi": ozet["kaynak_poi_toplam"] - ozet["tablo_poi_toplam"],
                     "market_poligon_disi": ozet["kaynak_market_toplam"] - ozet["tablo_market_toplam"]})
    return df, ozet


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--nufus", default=None)
    p.add_argument("--poi", default=None)
    p.add_argument("--market", default=None)
    p.add_argument("--isik", default=None)
    p.add_argument("--cikti", default=None)
    p.add_argument("--ustune-yaz", action="store_true", help="varsayılan çıktı yolu varsa üzerine yazmaya izin ver")
    p.add_argument("--worldpop-yil", type=int, default=sh.VARSAYILAN_WORLDPOP_YIL)
    p.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    p.add_argument("--bbox", nargs=4, type=float, default=None, help="verilmezse şehir yapılandırmasından")
    p.add_argument("--alan", default=None, help="ilce_birlesimi şehirleri için poligon (varsayılan data/islenmis/alan_<sehir>.gpkg)")
    p.add_argument("--res", type=int, default=9)
    p.add_argument("--poi-geom-sutun", default="geometry")
    p.add_argument("--market-geom-sutun", default="geometry")
    p.add_argument("--zincir-sutun", default="zincir")
    p.add_argument("--format-sutun", default="format")
    a = p.parse_args(argv)
    try:
        bbox = sh.bbox_coz(a.sehir, a.bbox, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    poligon = None
    if sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)["alan_turu"] == "ilce_birlesimi":
        import poi_kirp
        alan = pathlib.Path(a.alan) if a.alan else sh.alan_gpkg(a.sehir, a.kok)
        try:
            sh.girdi_denetle(alan)
            poligon = poi_kirp.poligon_oku(alan)
        except (FileNotFoundError, poi_kirp.KirpmaHatasi) as e:
            sh.hata_cik(e)
    nufus = a.nufus or sh.nufus_tif(a.sehir, a.worldpop_yil, a.kok)
    poi = a.poi or sh.places_parquet(a.sehir, a.overture_surum, a.kok, yol=a.yapilandirma)
    market = a.market or sh.marketler_parquet(a.sehir, a.overture_surum, a.kok, yol=a.yapilandirma)
    if a.cikti:
        yol = pathlib.Path(a.cikti)
    else:
        yol = sh.h3_tablo(a.sehir, a.kok)
        if yol.exists() and not a.ustune_yaz:
            sh.hata_cik(f"{yol} zaten var; üzerine yazmak için --ustune-yaz verin veya --cikti ile başka yol seçin")
    df, ozet = tablo_olustur(bbox, nufus, poi, market, a.isik, a.res,
                             a.poi_geom_sutun, a.market_geom_sutun, a.zincir_sutun, a.format_sutun, poligon)
    yol.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(yol, index=False)
    ozet["cikti"] = str(yol)
    print(json.dumps(ozet, ensure_ascii=False))
    return ozet


if __name__ == "__main__":
    cli()
