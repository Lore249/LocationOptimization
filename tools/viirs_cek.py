"""VIIRS yıllık gece ışığı: bbox ortalaması ve PNG önizleme.
ISKELET: Earth Engine hesabıyla ilk kez çalıştırılırken test edin.
Kullanım: python tools/viirs_cek.py --sehir istanbul --yil 2023 --cikti reports/viirs_istanbul_2023.png [--tif yol.tif | --tif-otomatik] [--bbox 28.5 40.8 29.5 41.3]
--sehir zorunlu; --bbox verilmezse config/sehirler.json'daki bbox okunur (null ise çıkış kodu 2).
--tif-otomatik: GeoTIFF yolu data/ham/viirs/viirs_<yil>_<sehir>_bbox.tif (ad sehir.py'de üretilir).
bbox sırası: batı güney doğu kuzey (derece)
"""
import argparse
import json
import math
import os
import pathlib

import ee
import requests

import sehir as sh


def koleksiyon_sec(yil):
    """Yıla göre yıllık VIIRS koleksiyonu: 2013-2021 V21, 2022+ V22 (üst sınır sabitlenmez)."""
    if yil < 2013:
        raise ValueError("VIIRS yıllık koleksiyonları 2013'ten başlar")
    if yil <= 2021:
        return "NOAA/VIIRS/DNB/ANNUAL_V21"
    return "NOAA/VIIRS/DNB/ANNUAL_V22"


def hizali_pencere(bbox, x0, y0, res):
    """bbox'ı kapsayan, doğal ızgaraya (sol üst köşe x0,y0; piksel res derece) hizalı pencere.
    Döner: (crs_transform [res,0,batı,0,-res,kuzey], genişlik, yükseklik)."""
    bati, guney, dogu, kuzey = bbox
    eps = 1e-6  # piksel birimi; kayan nokta hatası için
    i0 = math.floor((bati - x0) / res + eps)
    i1 = math.ceil((dogu - x0) / res - eps)
    j0 = math.floor((y0 - kuzey) / res + eps)   # üst satır
    j1 = math.ceil((y0 - guney) / res - eps)    # alt satır (dışlayan)
    sol, ust = x0 + i0 * res, y0 - j0 * res
    return [res, 0, sol, 0, -res, ust], int(i1 - i0), int(j1 - j0)


def tif_parametreleri(bbox, x0, y0, res, crs="EPSG:4326"):
    """getDownloadURL parametreleri (ağdan bağımsız): doğal ızgara, yeniden örnekleme yok.
    crs ve crs_transform birlikte verilince region yok sayılır; kırpma dimensions ile yapılır."""
    tr, w, h = hizali_pencere(bbox, x0, y0, res)
    return {"crs": crs, "crs_transform": tr, "dimensions": f"{w}x{h}", "format": "GEO_TIFF"}


def tif_yolu(sehir, yil, kok=None):
    """Varsayılan GeoTIFF yolu (ağ yok)."""
    return sh.viirs_tif(sehir, yil, kok)


def calistir(bbox, yil, cikti, tif=None):
    ee.Initialize(project=os.environ["EE_PROJECT"])
    bati, guney, dogu, kuzey = bbox
    bolge = ee.Geometry.Rectangle([bati, guney, dogu, kuzey])

    koleksiyon = ee.ImageCollection(koleksiyon_sec(yil)).filterDate(
        f"{yil}-01-01", f"{yil + 1}-01-01"
    )
    if koleksiyon.size().getInfo() == 0:
        raise SystemExit(f"{yil} için veri yok (katalogdaki yıl aralığına bakın)")

    goruntu = koleksiyon.first().select("average")
    ist = goruntu.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=bolge, scale=500, maxPixels=1_000_000_000
    ).getInfo()

    url = goruntu.visualize(min=0, max=60).getThumbURL(
        {"region": bolge, "dimensions": 1000, "format": "png"}
    )
    yanit = requests.get(url, timeout=180)
    yanit.raise_for_status()
    yol = pathlib.Path(cikti)
    yol.parent.mkdir(parents=True, exist_ok=True)
    yol.write_bytes(yanit.content)

    tif_bayt = None
    if tif:
        pr = goruntu.projection().getInfo()  # doğal projeksiyon: crs + transform
        t = pr["transform"]
        url_tif = goruntu.getDownloadURL(
            tif_parametreleri(bbox, t[2], t[5], abs(t[0]), pr.get("crs", "EPSG:4326")))
        y2 = requests.get(url_tif, timeout=300)
        y2.raise_for_status()
        yt = pathlib.Path(tif)
        yt.parent.mkdir(parents=True, exist_ok=True)
        yt.write_bytes(y2.content)
        tif_bayt = yt.stat().st_size

    ozet = {"yil": yil, "koleksiyon": koleksiyon_sec(yil), "bbox": bbox, "ortalama_isik": ist.get("average"),
            "png": str(yol), "png_bayt": yol.stat().st_size,
            "tif": tif, "tif_bayt": tif_bayt}
    print(json.dumps(ozet, ensure_ascii=False))


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--bbox", nargs=4, type=float, default=None, help="verilmezse şehir yapılandırmasından")
    p.add_argument("--yil", type=int, required=True)
    p.add_argument("--cikti", required=True)
    p.add_argument("--tif", default=None, help="opsiyonel: average bandını GeoTIFF olarak kaydet")
    p.add_argument("--tif-otomatik", action="store_true", help="GeoTIFF'i şehirli standart yola yaz")
    a = p.parse_args(argv)
    try:
        bbox = sh.bbox_coz(a.sehir, a.bbox, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    tif = a.tif if not a.tif_otomatik else str(tif_yolu(a.sehir, a.yil, a.kok))
    return calistir(bbox, a.yil, a.cikti, tif)


if __name__ == "__main__":
    cli()