"""Huff çekim olasılıkları (test edilmiş hesap fonksiyonu)."""
import numpy as np


def huff_olasiliklari(cekicilik, mesafe, alfa=1.8):
    """cekicilik: (n_magaza,) pozitif; mesafe: (n_musteri, n_magaza) pozitif (aynı birimde).
    Döndürür: (n_musteri, n_magaza) olasılık matrisi; her satırın toplamı 1."""
    w = np.asarray(cekicilik, dtype=float)
    d = np.asarray(mesafe, dtype=float)
    if w.ndim != 1 or d.ndim != 2 or d.shape[1] != w.shape[0]:
        raise ValueError("Şekiller uyumsuz: cekicilik (m,), mesafe (n, m) olmalı")
    if np.any(w < 0) or np.any(d <= 0):
        raise ValueError("cekicilik >= 0 ve mesafe > 0 olmalı")
    cekim = w[None, :] / d ** alfa
    toplam = cekim.sum(axis=1, keepdims=True)
    if np.any(toplam == 0):
        raise ValueError("Bir müşteri bölgesi için tüm mağazaların çekiciliği sıfır")
    return cekim / toplam