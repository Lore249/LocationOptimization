"""Fırsat skoru: saf hesap fonksiyonları (göreli sıralama; ciro/satış değildir)."""
import numpy as np
import pandas as pd

from siralama import yuzdelik_sira


def bilesen_normalize(values, yon):
    """Yüzdelik sıra; yon=-1 ise 1 - yüzdelik."""
    p = yuzdelik_sira(values)
    return p if yon > 0 else 1.0 - p


def agirlikli_toplam(B, w):
    return np.asarray(B, dtype=float) @ np.asarray(w, dtype=float)


def agirlik_oynat(w, n, seed, alt=0.5, ust=1.5):
    """n deneme: her ağırlık U(alt,ust) ile çarpılır, satır toplamı 1'e normalize. (n, k)."""
    w = np.asarray(w, dtype=float)
    rng = np.random.default_rng(seed)
    W = w[None, :] * rng.uniform(alt, ust, size=(n, len(w)))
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
    return B[:, idx] @ w[idx] / w[idx].sum()
