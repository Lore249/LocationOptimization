"""İlçe eşleme ve analiz alanı (Faz 5, Adım 5.2b). --sehir zorunlu; şehrin alan_turu config/sehirler.json'dan gelir.
- alan_turu dikdortgen: H3 hücre merkezlerini adm2_pcode ile eşler, ilçe kapsama oranını hesaplar.
    Okur: data/islenmis/h3_<sehir>.parquet (h3, lat, lng, nufus) ve yapılandırmadaki bbox.
    Yazar: data/islenmis/hucre_ilce_<sehir>.parquet, data/islenmis/ilce_kapsam_<sehir>.csv.
- alan_turu ilce_birlesimi: ilçelerin birleşiminin bbox'ını yapılandırmaya (yalnızca o şehrin bbox ve bbox_kaynagi)
    yazar; birleşim poligonunu data/islenmis/alan_<sehir>.gpkg olarak kaydeder.
Kullanım: python tools/ilce_calistir.py --sehir istanbul --beklenen-ilce 39 [--sinir-zip data/ham/sinir/tur_admin_boundaries.shp.zip]
Sınır zip'i çıkarılmaz (/vsizip/). Mevcut h3 tablosu ve features/* değiştirilmez."""
import argparse
import datetime
import json
import pathlib
import re

import numpy as np
import pandas as pd

import ilce as il
import sehir as sh

VARSAYILAN_ZIP = "data/ham/sinir/tur_admin_boundaries.shp.zip"


def _kompakt(metin):
    """Sayı listelerini tek satıra topla (indent=2 çıktısında bbox okunaklı kalsın)."""
    return re.sub(r"\[\s*(-?[\d.eE+\-]+(?:,\s*-?[\d.eE+\-]+)+)\s*\]",
                  lambda m: "[" + ", ".join(x.strip() for x in m.group(1).split(",")) + "]", metin)


def yapilandirma_yaz(yol, y):
    pathlib.Path(yol).write_text(_kompakt(json.dumps(y, ensure_ascii=False, indent=2)) + "\n", encoding="utf-8")


def yapilandirma_bbox_yaz(yol, sehir, bbox, kaynak):
    """Yapılandırmada YALNIZCA verilen şehrin bbox ve bbox_kaynagi alanlarını günceller."""
    y = sh.yukle(yol)
    sh.sehir_bilgi(sehir, yapilandirma=y)
    y[sehir]["bbox"] = [float(x) for x in bbox]
    y[sehir]["bbox_kaynagi"] = kaynak
    yapilandirma_yaz(yol, y)


def dikdortgen_sehir(ilceler, sehir, kok, yapilandirma_yol, beklenen_ilce):
    kayit = sh.sehir_bilgi(sehir, yol=yapilandirma_yol)
    bbox = sh.bbox_coz(sehir, yol=yapilandirma_yol)
    sec = il.il_sec(ilceler, kayit["adm1_pcode"], beklenen_ilce)
    h3_yol = sh.h3_tablo(sehir, kok)
    sh.girdi_denetle(h3_yol)
    h = pd.read_parquet(h3_yol, columns=["h3", "lat", "lng", "nufus"])
    es = il.hucre_ilce_esle(h["lat"], h["lng"], sec)
    hucre = pd.concat([h[["h3"]].reset_index(drop=True), es[["adm2_pcode", "adm2_name", "ilcesiz"]]], axis=1)
    d = pathlib.Path(kok) / "data/islenmis"
    d.mkdir(parents=True, exist_ok=True)
    hucre.to_parquet(d / f"hucre_ilce_{sehir}.parquet", index=False)

    kap = il.kapsama(sec, bbox)
    sayi = hucre.dropna(subset=["adm2_pcode"]).groupby("adm2_pcode").size()
    kap["hucre_sayisi"] = kap["adm2_pcode"].map(sayi).fillna(0).astype(int)
    kap.to_csv(d / f"ilce_kapsam_{sehir}.csv", index=False)

    nuf = h["nufus"].to_numpy()
    ilcesiz = es["ilcesiz"].to_numpy()
    ozet = {
        "sehir": sehir, "ilce_sayisi": int(len(sec)), "bbox": bbox,
        "hucre_toplam": int(len(h)), "ilceli_hucre": int((~ilcesiz).sum()), "ilcesiz_hucre": int(ilcesiz.sum()),
        "cok_eslesme_hucre": int(es["cok_eslesme"].sum()),
        "ilcesiz_nufuslu_hucre": int((ilcesiz & (nuf > 0)).sum()),
        "ilcesiz_nufus": float(nuf[ilcesiz & (nuf > 0)].sum()),
        "toplam_nufus": float(nuf.sum()),
        "durum_sayilari": kap["durum"].value_counts().to_dict(),
        "hucresiz_ilceler": kap.loc[kap["hucre_sayisi"] == 0, "adm2_pcode"].tolist(),
        "hucre_sayisi_toplam_ilce": int(kap["hucre_sayisi"].sum()),
    }
    return ozet


def birlesim_sehir(ilceler, sehir, kok, yapilandirma_yol, beklenen_ilce, tarih=None):
    kayit = sh.sehir_bilgi(sehir, yol=yapilandirma_yol)
    sec = il.il_sec(ilceler, kayit["adm1_pcode"], beklenen_ilce)     # sayı tutmazsa burada durur
    bbox = il.bbox_birlesim(sec)
    u = il.birlesim(sec)
    d = pathlib.Path(kok) / "data/islenmis"
    d.mkdir(parents=True, exist_ok=True)
    gpkg = d / f"alan_{sehir}.gpkg"
    u.to_file(gpkg, driver="GPKG", layer=f"alan_{sehir}")
    tarih = tarih or datetime.date.today().isoformat()
    kaynak = (f"HDX COD-AB tur_admin2, {kayit['adm1_pcode']} ilçe birleşiminin sınırları "
              f"({len(sec)} ilçe, yuvarlama yok), Adım 5.2b, {tarih}")
    yapilandirma_bbox_yaz(yapilandirma_yol or sh.YAPILANDIRMA_YOLU, sehir, bbox, kaynak)
    return {"sehir": sehir, "ilce_sayisi": int(len(sec)), "bbox": bbox, "gpkg": str(gpkg),
            "birlesim_alan_km2": float(u.to_crs(il.ESIT_ALAN_CRS).geometry.area.iloc[0] / 1e6),
            "gecerli_geometri": bool(u.geometry.is_valid.all())}


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--beklenen-ilce", type=int, required=True, help="il için beklenen ilçe sayısı (tutmazsa durur)")
    ap.add_argument("--sinir-zip", default=None, help=f"varsayılan <kok>/{VARSAYILAN_ZIP}")
    a = ap.parse_args(argv)
    kok = pathlib.Path(a.kok) if a.kok else sh.KOK
    try:
        kayit = sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    zip_yol = pathlib.Path(a.sinir_zip) if a.sinir_zip else kok / VARSAYILAN_ZIP
    sh.girdi_denetle(zip_yol)
    ilceler = il.oku_ilce(zip_yol)
    try:
        if kayit["alan_turu"] == "dikdortgen":
            ozet = dikdortgen_sehir(ilceler, a.sehir, kok, a.yapilandirma, a.beklenen_ilce)
        else:
            ozet = birlesim_sehir(ilceler, a.sehir, kok, a.yapilandirma, a.beklenen_ilce)
    except (sh.SehirHatasi, il.IlceHatasi) as e:
        sh.hata_cik(e)
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=float))
    return ozet


if __name__ == "__main__":
    cli()
