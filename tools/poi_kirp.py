"""POI kırpma (Faz 6.3): ham bbox POI dosyalarını şehrin alan poligonuyla (ilçe birleşimi) kırpar.
Ham dosyalar DEĞİŞMEZ: çıktı girdiyle aynı yola veya var olan bir dosyaya yazılmaz (ad çakışması hatası).
Kontrol değerleri (--beklenen-places, --beklenen-market) tutmazsa hiçbir dosya yazılmaz (çıkış kodu 2).
Nokta poligonun sınırında da olsa içeride sayılır (intersects).
Kullanım:
  python tools/poi_kirp.py --sehir sakarya --cikti-dizin gecici/sakarya-veri/kirpik \
      --beklenen-places 29078 --beklenen-market 931 [--overture-surum 2026-11-18.0] [--alan alan.gpkg]
Ham girdi sehir.places_ham_parquet / marketler_ham_parquet ile okunur. --cikti-dizin verilmezse çıktı sehir.py'nin
standart (kırpılmış) yoluna yazılır: ilce_birlesimi şehirde data/islenmis/overture/. dikdortgen şehirde standart yol ham
dosyanın kendisidir; araç ad çakışmasıyla durur.
"""
import argparse
import json
import pathlib

import geopandas as gpd
import shapely

import sehir as sh


class KirpmaHatasi(ValueError):
    """Ad çakışması, kontrol değeri uyuşmazlığı veya geçersiz poligon."""


def poligon_oku(yol):
    """gpkg içindeki tüm geometrilerin birleşimi (tek shapely geometrisi, EPSG:4326)."""
    g = gpd.read_file(yol)
    if len(g) == 0:
        raise KirpmaHatasi(f"poligon dosyası boş: {yol}")
    if g.crs is None or g.crs.to_epsg() != 4326:
        raise KirpmaHatasi(f"poligon EPSG:4326 olmalı, gelen {g.crs}")
    u = g.geometry.union_all()
    if u.is_empty or not u.is_valid:
        raise KirpmaHatasi("poligon boş veya geçersiz")
    return u


def icinde_maske(gdf, poligon):
    """Her nokta için poligonla kesişiyor mu (sınır dahil). Boş geometri False."""
    return shapely.intersects(gdf.geometry.to_numpy(), poligon)


def cikti_denetle(girdi, cikti):
    """Çıktı, girdiyle aynı dosya veya var olan bir dosya ise KirpmaHatasi."""
    g, c = pathlib.Path(girdi).resolve(), pathlib.Path(cikti).resolve()
    if g == c:
        raise KirpmaHatasi(f"ad çakışması: çıktı yolu ham girdinin kendisi ({cikti}); ham dosya değiştirilmez")
    if c.exists():
        raise KirpmaHatasi(f"çıktı zaten var, üzerine yazılmaz: {cikti}")


def kirp(girdi, cikti, poligon, beklenen=None):
    """Girdiyi poligonla kırpıp çıktıya yazar. beklenen verilmişse ve tutmazsa dosya YAZILMAZ.
    Döner: özet sözlük (girdi_satir, cikti_satir, dis_satir)."""
    cikti_denetle(girdi, cikti)
    gdf = gpd.read_parquet(girdi)
    m = icinde_maske(gdf, poligon)
    ic = gdf[m]
    ozet = {"girdi": str(girdi), "girdi_satir": int(len(gdf)), "cikti_satir": int(len(ic)),
            "dis_satir": int((~m).sum()), "bos_geometri": int(gdf.geometry.isna().sum())}
    if beklenen is not None and len(ic) != beklenen:
        raise KirpmaHatasi(f"kontrol değeri tutmadı: {girdi} için {len(ic)} satır çıktı, beklenen {beklenen}; yazılmadı")
    pathlib.Path(cikti).parent.mkdir(parents=True, exist_ok=True)
    ic.to_parquet(cikti, index=False)
    ozet["cikti"] = str(cikti)
    return ozet


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    p.add_argument("--alan", default=None, help="poligon dosyası (varsayılan data/islenmis/alan_<sehir>.gpkg)")
    p.add_argument("--cikti-dizin", default=None, help="verilmezse sehir.py standart yolu (ham dosyayla çakışır)")
    p.add_argument("--beklenen-places", type=int, default=None)
    p.add_argument("--beklenen-market", type=int, default=None)
    a = p.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
        gp = sh.places_ham_parquet(a.sehir, a.overture_surum, a.kok)
        gm = sh.marketler_ham_parquet(a.sehir, a.overture_surum, a.kok)
        alan = pathlib.Path(a.alan) if a.alan else sh.alan_gpkg(a.sehir, a.kok)
        sh.girdi_denetle(gp, gm, alan)
        if a.cikti_dizin:
            cp = pathlib.Path(a.cikti_dizin) / gp.name
            cm = pathlib.Path(a.cikti_dizin) / gm.name
        else:
            cp = sh.places_parquet(a.sehir, a.overture_surum, a.kok, yol=a.yapilandirma)
            cm = sh.marketler_parquet(a.sehir, a.overture_surum, a.kok, yol=a.yapilandirma)
        cikti_denetle(gp, cp)
        cikti_denetle(gm, cm)
        poligon = poligon_oku(alan)
        # iki kontrol de yazmadan önce: önce yalnızca sayım, sonra yazım
        for yol, bek in ((gp, a.beklenen_places), (gm, a.beklenen_market)):
            if bek is not None:
                n = int(icinde_maske(gpd.read_parquet(yol), poligon).sum())
                if n != bek:
                    raise KirpmaHatasi(f"kontrol değeri tutmadı: {yol.name} için {n} satır, beklenen {bek}; hiçbir dosya yazılmadı")
        ozet = {"places": kirp(gp, cp, poligon, a.beklenen_places),
                "market": kirp(gm, cm, poligon, a.beklenen_market)}
    except (sh.SehirHatasi, KirpmaHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)
    print(json.dumps(ozet, ensure_ascii=False, indent=1))
    return ozet


if __name__ == "__main__":
    cli()
