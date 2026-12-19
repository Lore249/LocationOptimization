"""Spor salonu (Overture taxonomy.primary = gym) kayıt sayımı (Faz 6.2b, 1. adım). Yalnızca sayı üretir; ad sütunu
okunmaz ve hiçbir çıktıda işletme adı yoktur (CLAUDE.md kural 14). Endeks, sıralama ve harita üretmez.
Okunan sütunlar: geometry, taxonomy, operating_status. Sayım kuş uçuşudur (yol ağı yok); eşik ve hız kalibre edilmedi."""
import argparse
import json
import pathlib

import numpy as np
import pandas as pd

import sehir as sh
from izokron import yurume_esigi_m
from kategori_ozellik import kategori_say

HEDEF = "gym"
# Bilgi için sayılan yakın kategoriler (tanıma EKLENMEZ); bulunmayanlar 0 yazılır.
YAKIN = ("fitness_center", "sports_club", "sport_or_fitness_facility", "pilates_studio", "yoga_studio", "martial_arts_club",
         "boxing_gym", "boxing_class", "fitness_trainer", "health_and_wellness_club", "gymnastics_center", "dance_studio",
         "swimming_pool", "sport_or_recreation_club", "sports_school")


def primary_dizi(taxonomy):
    """taxonomy sütunu (sözlük ya da boş) -> taxonomy.primary nesne dizisi (None = yok)."""
    return np.array([x.get("primary") if isinstance(x, dict) else None for x in taxonomy], dtype=object)


def durum_dagilimi(durum, maske):
    """maske içindeki kayıtların operating_status dağılımı; boş değer 'bos' anahtarıyla."""
    s = pd.Series(np.asarray(durum, dtype=object)[np.asarray(maske, dtype=bool)])
    s = s.where(s.notna(), "bos")
    return {str(k): int(v) for k, v in s.value_counts().sort_index().items()}


def hucre_sayimi(h3_hucre, hedef_h3):
    """Hedef kayıtların kendi H3 hücresi başına sayısı -> (dolu hücre sayısı, hücre başına en çok kayıt)."""
    if len(hedef_h3) == 0:
        return 0, 0
    c = pd.Series(hedef_h3).value_counts()
    return int(len(c)), int(c.max())


def sayim_ozeti(kategori, durum, hedef_lat, hedef_lng, poi_lat, poi_lng, aday, r_m, hedef=HEDEF, yakin=YAKIN):
    """Saf özet: kayıt, durum dağılımı, yakın kategoriler, aday hücrelerde r_m içi sayım dağılımı.
    aday: hücre dizisiyle aynı uzunlukta bool; hedef_lat/lng hücre merkezleri."""
    kategori = np.asarray(kategori, dtype=object)
    m = kategori == hedef
    sayi = kategori_say(hedef_lat, hedef_lng, poi_lat, poi_lng, kategori, {"gym": (hedef,)}, r_m)["gym"]
    aday = np.asarray(aday, dtype=bool)
    sa = sayi[aday]
    ozet = {"hedef_kategori": hedef, "kayit": int(m.sum()), "operating_status": durum_dagilimi(durum, m),
            "yakin_kategori_kayit": {k: int((kategori == k).sum()) for k in yakin},
            "aday_hucre": int(aday.sum()),
            "aday_10dk_sifir": int((sa == 0).sum()), "aday_10dk_sifir_orani": float((sa == 0).mean()) if len(sa) else None,
            "aday_10dk_ortalama": float(sa.mean()) if len(sa) else None,
            "aday_10dk_medyan": float(np.median(sa)) if len(sa) else None,
            "aday_10dk_maks": int(sa.max()) if len(sa) else None,
            "aday_10dk_yuzdelik": {str(q): float(np.percentile(sa, q)) for q in (50, 75, 90, 95)} if len(sa) else None,
            "aday_10dk_pozitif_75_yuzdelik": float(np.percentile(sa[sa > 0], 75)) if (sa > 0).any() else None}
    return ozet, sayi


def main(sehir="istanbul", overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None, cikti=None):
    import geopandas as gpd
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    pl_yol = sh.places_parquet(sehir, overture_surum, kok)
    kat_yol = sh.ozellik("kategori_10dk", sehir, kok)
    sh.girdi_denetle(pl_yol, kat_yol)
    pl = gpd.read_parquet(pl_yol, columns=["geometry", "taxonomy", "operating_status"])
    t = pd.read_parquet(kat_yol, columns=["h3", "lat", "lng", "aday_f5"])
    kategori = primary_dizi(pl["taxonomy"])
    r10 = yurume_esigi_m(10)
    ozet, sayi = sayim_ozeti(kategori, pl["operating_status"].to_numpy(dtype=object), t["lat"].to_numpy(), t["lng"].to_numpy(),
                             pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy(), t["aday_f5"].to_numpy(), r10)
    ozet.update({"sehir": sehir, "overture_surum": overture_surum, "esik_m": r10, "poi_kaynak": int(len(pl)),
                 "hucre": int(len(t)), "ad_sutunu_okundu": False})
    kapali = {"permanently_closed", "temporarily_closed"}
    m = kategori == HEDEF
    d = np.asarray(pl["operating_status"].to_numpy(dtype=object))
    ozet["kapali_olmayan_kayit"] = int((m & ~np.isin(d, list(kapali))).sum())
    import h3
    hedef_h3 = np.array([h3.latlng_to_cell(la, lo, 9) for la, lo in zip(pl.geometry.y.to_numpy()[m], pl.geometry.x.to_numpy()[m])])
    adaylar = set(t.loc[t["aday_f5"], "h3"])
    dolu, en_cok = hucre_sayimi(None, hedef_h3)
    ozet["kayit_h3_tabloda"] = int(np.isin(hedef_h3, t["h3"].to_numpy()).sum())
    ozet["kayit_aday_hucrede"] = int(sum(h in adaylar for h in hedef_h3))
    ozet["kayit_dolu_hucre"], ozet["kayit_hucre_basina_en_cok"] = dolu, en_cok
    if cikti:
        pathlib.Path(cikti).write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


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
    o = main(a.sehir, a.overture_surum, a.kok, a.yapilandirma, a.ozet)
    print("bitti", o["kayit"])


if __name__ == "__main__":
    cli()
