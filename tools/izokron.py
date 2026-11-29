"""Yürüme eşiği ve yarıçap içi toplam (kuş uçuşu; yol ağı, köprü, Boğaz, eğim yok)."""
import numpy as np
import rasterio
from sklearn.neighbors import BallTree

from mesafe import YARICAP_M


def yurume_esigi_m(dakika, hiz_m_dk=80.0, dolasim=1.3):
    """Eşik (m) = dakika x hız / dolaşım katsayısı. Hız ve katsayı kalibre edilmedi."""
    if dakika < 0 or hiz_m_dk <= 0 or dolasim < 1.0:
        raise ValueError("dakika >= 0, hiz > 0, dolasim >= 1 olmalı")
    return dakika * hiz_m_dk / dolasim


def yaricap_toplami(hedef_lat, hedef_lng, kaynak_lat, kaynak_lng, deger, r_m):
    """Her hedef için, r_m metre (dahil) içindeki kaynak noktaların `deger` toplamı."""
    deger = np.asarray(deger, dtype=float)
    agac = BallTree(np.radians(np.column_stack([kaynak_lat, kaynak_lng])), metric="haversine")
    hedef = np.radians(np.column_stack([hedef_lat, hedef_lng]))
    komsu = agac.query_radius(hedef, r_m / YARICAP_M)
    return np.array([deger[i].sum() for i in komsu])


def raster_noktalari(yol):
    """Tek bantlı raster -> (lat, lng, deger); piksel merkezleri, nodata ve NaN hariç."""
    with rasterio.open(yol) as d:
        a = d.read(1, masked=True)
        gecerli = ~np.ma.getmaskarray(a) & np.isfinite(a.filled(0))
        satir, sutun = np.nonzero(gecerli)
        x, y = rasterio.transform.xy(d.transform, satir, sutun, offset="center")
        deger = np.asarray(a.data)[satir, sutun].astype("float64")
    return np.asarray(y, dtype=float), np.asarray(x, dtype=float), deger
