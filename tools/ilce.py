"""İlçe eşleme, kapsama oranı ve ilçe birleşimi (saf fonksiyonlar; şehir adı yok).
Kaynak sınır: HDX COD-AB tur_admin2 (EPSG:4326); eşleme AD ile değil `adm2_pcode` ile yapılır (karar 7).
Alanlar eşit alanlı EPSG:6933 (World Cylindrical Equal Area) ile km² hesaplanır."""
import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import box

ESIT_ALAN_CRS = "EPSG:6933"
SUTUNLAR = ["adm2_pcode", "adm2_name", "adm1_pcode"]


class IlceHatasi(ValueError):
    """Beklenmeyen ilçe sayısı, eksik il kodu vb."""


def oku_ilce(zip_yol, katman="tur_admin2"):
    """Zip'i çıkarmadan (/vsizip/) ilçe katmanını okur; yalnızca gerekli sütunlar."""
    import pathlib

    import pyogrio

    yol = "/vsizip/" + str(pathlib.Path(zip_yol).resolve()).replace("\\", "/") + f"/{katman}.shp"
    g = pyogrio.read_dataframe(yol, columns=SUTUNLAR)
    if g.crs is None or g.crs.to_epsg() != 4326:
        raise IlceHatasi(f"{katman}: EPSG:4326 bekleniyordu, gelen {g.crs}")
    return g


def il_sec(ilceler, adm1_pcode, beklenen_sayi=None):
    """Bir ilin ilçeleri. beklenen_sayi verilmişse tutmazsa IlceHatasi."""
    sec = ilceler[ilceler["adm1_pcode"] == adm1_pcode].copy()
    if len(sec) == 0:
        raise IlceHatasi(f"{adm1_pcode}: ilçe bulunamadı")
    if sec["adm2_pcode"].duplicated().any():
        raise IlceHatasi(f"{adm1_pcode}: adm2_pcode benzersiz değil")
    if beklenen_sayi is not None and len(sec) != beklenen_sayi:
        raise IlceHatasi(f"{adm1_pcode}: {len(sec)} ilçe bulundu, beklenen {beklenen_sayi}")
    return sec.reset_index(drop=True)


def hucre_ilce_esle(lat, lng, ilceler):
    """Nokta-poligon eşleme (sınır dahil: intersects). Girdi sırası korunur.
    Birden çok ilçeye düşen noktada EN KÜÇÜK adm2_pcode seçilir (cok_eslesme=True).
    Döner: adm2_pcode, adm2_name (ilçesizse boş), ilcesiz, cok_eslesme."""
    lat = np.asarray(lat, dtype=float)
    lng = np.asarray(lng, dtype=float)
    n = len(lat)
    nokta = gpd.GeoDataFrame({"_i": np.arange(n)}, geometry=gpd.points_from_xy(lng, lat), crs="EPSG:4326")
    il = ilceler[["adm2_pcode", "adm2_name", "geometry"]].to_crs("EPSG:4326")
    j = gpd.sjoin(nokta, il, how="inner", predicate="intersects")
    j = j.sort_values(["_i", "adm2_pcode"])
    sayi = j.groupby("_i").size()
    ilk = j.groupby("_i").first()
    out = pd.DataFrame({"adm2_pcode": pd.Series([None] * n, dtype=object),
                        "adm2_name": pd.Series([None] * n, dtype=object)})
    out.loc[ilk.index, "adm2_pcode"] = ilk["adm2_pcode"].to_numpy()
    out.loc[ilk.index, "adm2_name"] = ilk["adm2_name"].to_numpy()
    out["ilcesiz"] = out["adm2_pcode"].isna()
    out["cok_eslesme"] = False
    out.loc[sayi.index[sayi > 1], "cok_eslesme"] = True
    return out


def kapsama(ilceler, bbox, crs=ESIT_ALAN_CRS):
    """Her ilçe için alan(ilçe ∩ dikdörtgen) / alan(ilçe). bbox: batı güney doğu kuzey (derece).
    durum: yok (kesişim alanı 0), tam (ilçe dikdörtgenin içinde; derece düzleminde `within`), kismi."""
    b, g, d, k = bbox
    dik = box(b, g, d, k)
    il = ilceler.to_crs("EPSG:4326")
    il_m = il.to_crs(crs)
    dik_m = gpd.GeoSeries([dik], crs="EPSG:4326").to_crs(crs).iloc[0]
    satir = []
    for (_, r), geom_m in zip(il.iterrows(), il_m.geometry):
        alan = geom_m.area / 1e6
        kes = geom_m.intersection(dik_m).area / 1e6
        if kes <= 0:
            durum, oran, kes = "yok", 0.0, 0.0
        elif r.geometry.within(dik):
            durum, oran = "tam", min(kes / alan, 1.0)
        else:
            durum, oran = "kismi", min(kes / alan, 1.0)
        satir.append({"adm2_pcode": r["adm2_pcode"], "adm2_name": r["adm2_name"],
                      "ilce_alan_km2": alan, "kesisim_alan_km2": kes, "kapsama_orani": oran, "durum": durum})
    return pd.DataFrame(satir)


def birlesim(ilceler):
    """İlçelerin birleşimi: tek satırlı GeoDataFrame (EPSG:4326)."""
    il = ilceler.to_crs("EPSG:4326")
    u = il.geometry.union_all()
    return gpd.GeoDataFrame({"ilce_sayisi": [len(il)]}, geometry=[u], crs="EPSG:4326")


def bbox_birlesim(ilceler):
    """Birleşimin sınırları [batı, güney, doğu, kuzey]; yuvarlama yok."""
    b, g, d, k = ilceler.to_crs("EPSG:4326").total_bounds
    return [float(b), float(g), float(d), float(k)]
