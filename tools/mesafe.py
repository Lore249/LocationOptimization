"""Haversine mesafesi (metre). Kuş uçuşu; yol ağı yok."""
import numpy as np

YARICAP_M = 6371008.8  # ortalama Dünya yarıçapı (IUGG), metre


def haversine_m(lat1, lng1, lat2, lng2):
    """Derece cinsinden koordinatlar (skaler/dizi, broadcast); döner: metre."""
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = p2 - p1
    dl = np.radians(lng2) - np.radians(lng1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * YARICAP_M * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
