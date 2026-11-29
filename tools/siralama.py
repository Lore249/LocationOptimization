"""Sıralama benzerliği ölçütleri (yalnızca duyarlılık için; skor/sıralama önerisi değildir)."""
import numpy as np
import pandas as pd


def spearman(x, y):
    """Spearman sıra korelasyonu (bağlı değerlerde ortalama sıra). Sabit dizide NaN."""
    rx = pd.Series(np.asarray(x, dtype=float)).rank(method="average").to_numpy()
    ry = pd.Series(np.asarray(y, dtype=float)).rank(method="average").to_numpy()
    if rx.std() == 0 or ry.std() == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def ilk_k_ortusme(x, y, k):
    """En büyük k değerin indeks kümelerinin örtüşme oranı (|kesişim| / k). Bağlarda indeks sırası."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if not 0 < k <= len(x):
        raise ValueError("0 < k <= n olmalı")
    ix = set(np.argsort(-x, kind="stable")[:k].tolist())
    iy = set(np.argsort(-y, kind="stable")[:k].tolist())
    return len(ix & iy) / k


def yuzdelik_sira(x):
    """Yüzdelik sıra (0-1): (ortalama sıra - 1) / (n - 1). Bağlar ortalama sıra; sabit dizi/tek eleman 0,5."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2:
        return np.full(n, 0.5)
    r = pd.Series(x).rank(method="average").to_numpy()
    return (r - 1.0) / (n - 1.0)
