"""Fırsat skoru: saf hesap fonksiyonları (göreli sıralama; ciro/satış değildir)."""
import math
from itertools import repeat

import numpy as np
import pandas as pd

from siralama import yuzdelik_sira


def bilesen_normalize(values, yon):
    """Yüzdelik sıra; yon=-1 ise 1 - yüzdelik."""
    p = yuzdelik_sira(values)
    return p if yon > 0 else 1.0 - p


def _fma(x, a, y):
    """Eleman bazında x * a + y, tek yuvarlamayla (IEEE 754 fusedMultiplyAdd; math.fma)."""
    return np.fromiter(map(math.fma, x.tolist(), repeat(float(a)), y.tolist()), float, len(x))


def agirlikli_toplam(B, w):
    """Satır başına ağırlıklı toplam. BLAS (`@`) KULLANMAZ: toplama sırası ve yuvarlama aşağıda tanımlıdır, sonuç işletim sistemine,
    işlemciye, iş parçacığı sayısına ve B'nin bellek düzenine bağlı değildir. x = satır, "yuvarla" = IEEE çift duyarlık:
    k < 4: soldan sağa, her çarpım ve her toplama ayrı yuvarlanır.
    k >= 4: ilk 4*(k//4) bileşen dört şeride dağıtılır (şerit j: j, j+4, ...; ilk çarpım yuvarlanır, sonrakiler FMA ile eklenir),
    s = (ş0 + ş2) + (ş1 + ş3). Kalan r = k % 4 bileşen (a, b, c): r=1: fma(a, s); r=2: t = fma(a, yuvarla(b)); s + t;
    r=3: t = fma(c, fma(a, yuvarla(b))); s + t. Bu sıra, Windows'ta üretilmiş kayıtlı ham_skor sütunlarını (k = 5, 6, 7) ve
    özgü alt skorları (k = 2, 3) bit düzeyinde verir; k = 4 ve k >= 8 için kayıtlı çıktı yoktur. Sıra değiştirilirse eşit skorlu
    satırların sırası değişir."""
    B = np.asarray(B, dtype=float)
    w = np.asarray(w, dtype=float)
    if B.ndim != 2 or w.ndim != 1 or B.shape[1] != len(w):
        raise ValueError(f"boyut uyumsuz: B {B.shape}, w {w.shape}")
    n, k = B.shape
    if k < 4:
        y = np.zeros(n)
        for j in range(k):
            y = y + B[:, j] * w[j]
        return y
    blok = k - k % 4
    serit = [B[:, j] * w[j] for j in range(4)]
    for i in range(4, blok, 4):
        serit = [_fma(B[:, i + j], w[i + j], serit[j]) for j in range(4)]
    s = (serit[0] + serit[2]) + (serit[1] + serit[3])
    kalan = k - blok
    if kalan == 0:
        return s
    if kalan == 1:
        return _fma(B[:, blok], w[blok], s)
    t = _fma(B[:, blok], w[blok], B[:, blok + 1] * w[blok + 1])
    if kalan == 3:
        t = _fma(B[:, blok + 2], w[blok + 2], t)
    return s + t


def agirlik_oynat(w, n, seed, alt=0.5, ust=1.5):
    """n deneme: her ağırlık U(alt,ust) ile çarpılır, satır toplamı 1'e normalize. (n, k).
    `rng.uniform` KULLANILMAZ: alt + (ust - alt) x r adımı numpy derlemesine göre tek (FMA) ya da iki yuvarlamayla yapılır ve son bit
    değişir. Burada çarpma ve toplama ayrı numpy işlemidir (ayrı yuvarlama); r = rng.random her sistemde aynıdır."""
    w = np.asarray(w, dtype=float)
    rng = np.random.default_rng(seed)
    olcekli = (ust - alt) * rng.random(size=(n, len(w)))
    W = w[None, :] * (alt + olcekli)
    return W / W.sum(axis=1, keepdims=True)


def sira_min(skor):
    """Azalan skora göre sıra (1 = en yüksek); bağlarda en küçük sıra."""
    s = np.asarray(skor, dtype=float)
    order = np.argsort(-s, kind="stable")
    ss = s[order]
    yeni = np.ones(len(s), dtype=bool)
    yeni[1:] = ss[1:] != ss[:-1]
    bas = np.where(yeni, np.arange(len(s)), 0)
    bas = np.maximum.accumulate(bas)
    r = np.empty(len(s), dtype=np.int64)
    r[order] = bas + 1
    return r


def ayirt_edilemez_bayrak(sira, p5, p95, k=20):
    sira, p5, p95 = map(np.asarray, (sira, p5, p95))
    return ((sira <= k) & (p95 > k)) | ((sira > k) & (p5 <= k))


def bag_ozeti(values):
    """(benzersiz değer sayısı, en büyük bağ grubunun büyüklüğü)."""
    vc = pd.Series(np.asarray(values)).value_counts()
    return int(len(vc)), int(vc.iloc[0])


def katkilar(B, w):
    """Hücre başına bileşen katkıları (ağırlık x normalize bileşen); satır toplamı = skor."""
    return np.asarray(B, dtype=float) * np.asarray(w, dtype=float)[None, :]


def alt_skor(B, w, idx):
    """idx sütunlarının ağırlıklı toplamı, kendi ağırlık toplamına bölünerek (0-1)."""
    B = np.asarray(B, dtype=float)
    w = np.asarray(w, dtype=float)
    return agirlikli_toplam(B[:, idx], w[idx]) / w[idx].sum()
