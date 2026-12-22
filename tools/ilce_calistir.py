"""İlçe eşleme ve analiz alanı (Faz 5, Adım 5.2b). --sehir zorunlu; şehrin alan_turu config/sehirler.json'dan gelir.
- alan_turu dikdortgen: H3 hücre merkezlerini adm2_pcode ile eşler, ilçe kapsama oranını hesaplar.
    Okur: data/islenmis/h3_<sehir>.parquet (h3, lat, lng, nufus) ve yapılandırmadaki bbox.
    Yazar: data/islenmis/hucre_ilce_<sehir>.parquet, data/islenmis/ilce_kapsam_<sehir>.csv.
- alan_turu ilce_birlesimi: ilçelerin birleşiminin bbox'ını yapılandırmaya (yalnızca o şehrin bbox ve bbox_kaynagi)
    yazar; birleşim poligonunu data/islenmis/alan_<sehir>.gpkg olarak kaydeder.
- alan_turu ilce_birlesimi + --hucre-esle (Faz 6.4): yalnızca hücre-ilçe eşlemesi ve ilçe kapsamı. data/islenmis/hucre_ilce_<sehir>.parquet ve
    ilce_kapsam_<sehir>.csv yazar (İstanbul ile aynı sütunlar); alan_<sehir>.gpkg ve yapılandırmaya DOKUNMAZ; var olan çıktının üzerine yazmaz.
    h3 tablosu birleşim poligonuyla süzüldüğü için ilçesiz hücre beklenmez; çıkarsa durur. Kapsama oranı yapılandırmadaki (birleşim) bbox'a göredir,
    yani her ilçe için 1 ("tam") beklenir.
Kullanım: python tools/ilce_calistir.py --sehir istanbul --beklenen-ilce 39 [--sinir-zip data/ham/sinir/tur_admin_boundaries.shp.zip]
          python tools/ilce_calistir.py --sehir sakarya --beklenen-ilce 16 --hucre-esle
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


def birlesim_hucre_esle(ilceler, sehir, kok, yapilandirma_yol, beklenen_ilce):
    """alan_turu ilce_birlesimi şehirde hücre-ilçe eşlemesi ve ilçe kapsamı (gpkg ve yapılandırmaya dokunmaz).
    Çıktılar var ise FileExistsError (üzerine yazılmaz). İlçesiz hücre çıkarsa IlceHatasi (hiçbir dosya yazılmaz)."""
    kayit = sh.sehir_bilgi(sehir, yol=yapilandirma_yol)
    if kayit["alan_turu"] != "ilce_birlesimi":
        raise sh.SehirHatasi(f"{sehir}: --hucre-esle yalnızca alan_turu ilce_birlesimi şehirler içindir "
                             f"(bu şehir {kayit['alan_turu']}; varsayılan akış zaten eşleme yapar)")
    bbox = sh.bbox_coz(sehir, yol=yapilandirma_yol)
    sec = il.il_sec(ilceler, kayit["adm1_pcode"], beklenen_ilce)
    d = pathlib.Path(kok) / "data/islenmis"
    yol_hucre, yol_kapsam = d / f"hucre_ilce_{sehir}.parquet", d / f"ilce_kapsam_{sehir}.csv"
    var = [str(y.name) for y in (yol_hucre, yol_kapsam) if y.exists()]
    if var:
        raise FileExistsError("çıktı zaten var, üzerine yazılmaz: " + ", ".join(var))
    h3_yol = sh.h3_tablo(sehir, kok)
    sh.girdi_denetle(h3_yol)
    h = pd.read_parquet(h3_yol, columns=["h3", "lat", "lng", "nufus"])
    es = il.hucre_ilce_esle(h["lat"], h["lng"], sec)
    if int(es["ilcesiz"].sum()):
        raise il.IlceHatasi(f"{sehir}: {int(es['ilcesiz'].sum())} hücre hiçbir ilçeye düşmüyor (ilçesiz); "
                            "h3 tablosu birleşim poligonuyla süzülmüş olmalıydı")
    hucre = pd.concat([h[["h3"]].reset_index(drop=True), es[["adm2_pcode", "adm2_name", "ilcesiz"]]], axis=1)
    kap = il.kapsama(sec, bbox)
    sayi = hucre.groupby("adm2_pcode").size()
    kap["hucre_sayisi"] = kap["adm2_pcode"].map(sayi).fillna(0).astype(int)
    hucre.to_parquet(yol_hucre, index=False)
    kap.to_csv(yol_kapsam, index=False)
    return {"sehir": sehir, "ilce_sayisi": int(len(sec)), "bbox": bbox, "hucre_toplam": int(len(h)),
            "ilcesiz_hucre": 0, "cok_eslesme_hucre": int(es["cok_eslesme"].sum()),
            "durum_sayilari": kap["durum"].value_counts().to_dict(),
            "hucresiz_ilceler": kap.loc[kap["hucre_sayisi"] == 0, "adm2_pcode"].tolist(),
            "hucre_sayisi_toplam_ilce": int(kap["hucre_sayisi"].sum()),
            "min_kapsama_orani": float(kap["kapsama_orani"].min())}


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--beklenen-ilce", type=int, required=True, help="il için beklenen ilçe sayısı (tutmazsa durur)")
    ap.add_argument("--sinir-zip", default=None, help=f"varsayılan <kok>/{VARSAYILAN_ZIP}")
    ap.add_argument("--hucre-esle", action="store_true",
                    help="yalnızca ilce_birlesimi şehir: hücre-ilçe eşlemesi ve kapsam (gpkg/yapılandırma yazmaz)")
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
        if a.hucre_esle:
            ozet = birlesim_hucre_esle(ilceler, a.sehir, kok, a.yapilandirma, a.beklenen_ilce)
        elif kayit["alan_turu"] == "dikdortgen":
            ozet = dikdortgen_sehir(ilceler, a.sehir, kok, a.yapilandirma, a.beklenen_ilce)
        else:
            ozet = birlesim_sehir(ilceler, a.sehir, kok, a.yapilandirma, a.beklenen_ilce)
    except (sh.SehirHatasi, il.IlceHatasi, FileExistsError) as e:
        sh.hata_cik(e)
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=float))
    return ozet


if __name__ == "__main__":
    cli()
