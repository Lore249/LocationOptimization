"""Faz 5 Adım 5.3a: features/kategori_10dk_<sehir>.parquet üretimi + sağlamalar (özet JSON).
Kullanım: python tools/kategori_ozellik_calistir.py --sehir istanbul --ozet ozet.json [--overture-surum 2026-11-18.0]
Okur: h3_<sehir>.parquet, hucre_ilce_<sehir>.parquet, places_<sehir>_bbox_<surum>.parquet, models/profiller/*.json.
Tüm hücreler (il dışı ve ilçesiz dahil) ve tüm POI'ler sayılır (karar 21). Endeks/skor hesaplanmaz."""
import argparse
import json
import pathlib

import geopandas as gpd
import numpy as np
import pandas as pd
from sklearn.neighbors import BallTree

import sehir as sh
from izokron import yurume_esigi_m
from kategori_ozellik import aday_f5_isaretle, kategori_say, profil_kumeleri, tekil_kumeler
from mesafe import YARICAP_M, haversine_m


def main(ozet_yol, sehir, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None, tohum=20261208,
         ornek_n=100):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    h3_yol = sh.h3_tablo(sehir, kok)
    ilce_yol = kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet"
    pl_yol = sh.places_parquet(sehir, overture_surum, kok)
    profil_dizin = kok / "models" / "profiller"
    sh.girdi_denetle(h3_yol, ilce_yol, pl_yol, profil_dizin)

    h = pd.read_parquet(h3_yol, columns=["h3", "lat", "lng", "nufus", "poi_toplam"])
    il = pd.read_parquet(ilce_yol, columns=["h3", "adm2_pcode", "ilcesiz"])
    t = h.merge(il, on="h3", how="left", validate="1:1")
    if t["ilcesiz"].isna().any():
        raise ValueError("ilçe tablosunda eşleşmeyen hücre var")
    pl = gpd.read_parquet(pl_yol, columns=["geometry", "taxonomy"])
    kategori = np.array([(x or {}).get("primary") if isinstance(x, dict) else None for x in pl["taxonomy"]], dtype=object)
    pla, plo = pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy()

    r10 = yurume_esigi_m(10)
    kayitlar = profil_kumeleri(profil_dizin)
    tekil = tekil_kumeler(kayitlar)
    anahtar = {k: "|".join(k) for k in tekil}
    sayim = kategori_say(t["lat"], t["lng"], pla, plo, kategori, {anahtar[k]: k for k in tekil}, r10)

    cikti = t[["h3", "lat", "lng", "adm2_pcode"]].copy()
    cikti["aday_f5"] = aday_f5_isaretle(t["ilcesiz"], t["nufus"], t["poi_toplam"])
    for k, sutunlar in tekil.items():
        for s in sorted(sutunlar):
            cikti[s] = sayim[anahtar[k]]
    cikti.to_parquet(sh.ozellik("kategori_10dk", sehir, kok), index=False)

    # --- sağlamalar
    kat_sutun = [r["sutun"] for r in kayitlar]
    aday2 = (t["nufus"] > 0).to_numpy()
    f5 = cikti["aday_f5"].to_numpy()
    ozet = {"satir": int(len(cikti)), "h3_benzersiz": bool(cikti["h3"].is_unique), "esik_m": r10,
            "poi_kaynak": int(len(pl)), "poi_taxonomy_bos": int(sum(k is None for k in kategori)),
            "sutunlar": list(cikti.columns),
            "nan": {c: int(v) for c, v in cikti.isna().sum().items() if v},
            "negatif": {c: int(v) for c, v in (cikti[kat_sutun] < 0).sum().items() if v},
            "adm2_bos_ilcesiz": int(cikti["adm2_pcode"].isna().sum()),
            "ilcesiz_sayisi": int(t["ilcesiz"].sum()),
            "kumeler": [{"sutun": r["sutun"], "is_turu": r["is_turu"], "bilesen": r["bilesen"],
                         "kume": list(r["kume"])} for r in kayitlar],
            "aday_f5": int(f5.sum()), "aday_faz2": int(aday2.sum()),
            "capraz": {"f5_ve_faz2": int((f5 & aday2).sum()), "yalniz_f5": int((f5 & ~aday2).sum()),
                       "yalniz_faz2": int((~f5 & aday2).sum()), "ikisi_de_degil": int((~f5 & ~aday2).sum())}}
    # yalnız_f5 (POI var, nüfus 0, il içi) ve yalnız_faz2 (nüfuslu ama ilçesiz) ilçe dağılımı
    yf5 = t[f5 & ~aday2].groupby("adm2_pcode").size().sort_values(ascending=False)
    ozet["yalniz_f5_ilce"] = {str(k): int(v) for k, v in yf5.items()}
    yf2 = t[~f5 & aday2]
    ozet["yalniz_faz2_ilcesiz"] = int(yf2["ilcesiz"].sum())
    ozet["yalniz_faz2_nufus_toplam"] = float(yf2["nufus"].sum())
    ozet["yalniz_f5_poi_toplam"] = int(t.loc[f5 & ~aday2, "poi_toplam"].sum())
    ozet["yalniz_f5_poi_ortalama"] = float(t.loc[f5 & ~aday2, "poi_toplam"].mean()) if (f5 & ~aday2).any() else 0.0

    ist = {}
    for r in kayitlar:
        s = cikti[r["sutun"]]
        poi_n = int(np.isin(kategori, list(r["kume"])).sum())
        ist[r["sutun"]] = {"toplam": int(s.sum()), "sifir_orani": float((s == 0).mean()), "min": int(s.min()),
                           "ortalama": float(s.mean()), "maks": int(s.max()), "kaynak_poi": poi_n,
                           "toplam_bolu_poi": float(s.sum() / poi_n) if poi_n else None}
    ozet["istatistik"] = ist
    # kategori başına POI sayısı (kümelerde geçen)
    ozet["kategori_poi"] = {k: int((kategori == k).sum()) for k in sorted({c for r in kayitlar for c in r["kume"]})}
    # ortalama eşik dairesindeki hücre sayısı (gözlem): ~ pi r^2 / hücre alanı (res 9 ~ 0.105 km2)
    ozet["hucre_alani_km2_res9_yaklasik"] = 0.1053
    ozet["beklenen_katsayi_gozlem"] = float(np.pi * (r10 / 1000) ** 2 / 0.1053)

    # --- bağımsız yeniden sayım (BallTree count_only; ayrıca kaba kuvvet haversine) ----
    rng = np.random.default_rng(tohum)
    idx = rng.choice(len(cikti), ornek_n, replace=False)
    hedef = np.radians(cikti[["lat", "lng"]].to_numpy()[idx])
    uyumsuz, ayrinti = 0, {}
    kaba_uyumsuz = 0
    for k, sutunlar in tekil.items():
        m = np.isin(kategori, list(k))
        kaynak = np.radians(np.column_stack([pla[m], plo[m]]))
        agac = BallTree(kaynak, metric="haversine")
        bagimsiz = agac.query_radius(hedef, r10 / YARICAP_M, count_only=True)
        for s in sutunlar:
            fark = int((bagimsiz != cikti[s].to_numpy()[idx]).sum())
            uyumsuz += fark
            ayrinti[s] = fark
        # ikinci yöntem: tam kaba kuvvet haversine (ilk 20 hücre)
        for j in range(20):
            la, ln = cikti["lat"].to_numpy()[idx[j]], cikti["lng"].to_numpy()[idx[j]]
            kb = int((haversine_m(la, ln, pla[m], plo[m]) <= r10).sum())
            kaba_uyumsuz += int(kb != cikti[sutunlar[0]].to_numpy()[idx[j]])
    ozet["bagimsiz_sayim"] = {"yontem": "BallTree(haversine) query_radius count_only + 20 hücrede kaba kuvvet haversine",
                              "tohum": tohum, "ornek": int(ornek_n), "uyumsuz_hucre_sutun": uyumsuz,
                              "sutun_basina": ayrinti, "kaba_kuvvet_uyumsuz": kaba_uyumsuz,
                              "ornek_sifirdan_buyuk_hucre": {s: int((cikti[s].to_numpy()[idx] > 0).sum()) for s in kat_sutun}}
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
