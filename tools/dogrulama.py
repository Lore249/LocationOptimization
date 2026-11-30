"""Vekil doğrulama için saf fonksiyonlar (makullük testi; ağırlık öğrenme/kalibrasyon YOK).

Pozitif = zinciri bilinen market olan hücre; diğerleri ETİKETSİZ (negatif değil).
"""
import numpy as np
import pandas as pd

from siralama import spearman, yuzdelik_sira


def auc(y, skor):
    """AUC (pozitif vs etiketsiz). sklearn varsa roc_auc_score, yoksa Mann-Whitney (bağlarda ortalama sıra).
    Tek sınıf varsa NaN."""
    y = np.asarray(y).astype(int)
    s = np.asarray(skor, dtype=float)
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    try:
        from sklearn.metrics import roc_auc_score
        return float(roc_auc_score(y, s))
    except ImportError:
        r = pd.Series(s).rank(method="average").to_numpy()
        return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def ilk_k_isabet(y, skor, k):
    """En yüksek k skorlu hücrede pozitif oranı, taban oran ve lift. Bağlarda indeks sırası (kararlı)."""
    y = np.asarray(y).astype(int)
    s = np.asarray(skor, dtype=float)
    if not 0 < k <= len(y):
        raise ValueError("0 < k <= n olmalı")
    idx = np.argsort(-s, kind="stable")[:k]
    oran = float(y[idx].mean())
    taban = float(y.mean())
    lift = oran / taban if taban > 0 else float("nan")
    return {"k": int(k), "oran": oran, "taban": taban, "lift": float(lift)}


def spearman_skor(skor, sayim):
    """Skor ile hücredeki bilinen zincir market sayısı arasında Spearman."""
    return spearman(skor, sayim)


def blok_ata(h3_idler, cozunurluk):
    """Her H3 hücresinin üst hücresi (blok kimliği)."""
    import h3
    return np.array([h3.cell_to_parent(h, cozunurluk) for h in h3_idler], dtype=object)


def katlama_ata(bloklar, n_katlama, seed):
    """BLOK bazlı katlama ataması: aynı bloktaki hücreler aynı katlamada. Bloklar seed ile
    karıştırılıp sırayla dağıtılır (katlamalar arası blok sayısı farkı <= 1). Hücre bazlı rastgele CV DEĞİL."""
    bloklar = np.asarray(bloklar)
    benzersiz = np.array(sorted(set(bloklar.tolist())), dtype=object)
    rng = np.random.default_rng(seed)
    sira = rng.permutation(len(benzersiz))
    esle = {benzersiz[j]: i % n_katlama for i, j in enumerate(sira)}
    return np.array([esle[b] for b in bloklar.tolist()], dtype=int)


def katlama_maskeleri(katlama, n_katlama):
    """Katlama başına boolean maske listesi (alt örnek)."""
    katlama = np.asarray(katlama)
    return [katlama == i for i in range(n_katlama)]


def _kayit(dizi):
    d = np.asarray(dizi, dtype=float)
    return {"ortalama": float(np.nanmean(d)), "p2_5": float(np.nanpercentile(d, 2.5)),
            "p97_5": float(np.nanpercentile(d, 97.5))}


def permutasyon_temel(y, n_deneme, seed, ks=(100, 500, 1000), sayim=None):
    """Rastgele sıralama temel çizgisi: skorlar permütasyonla; AUC, ilk-k oranı, Spearman dağılımı
    (ortalama, p2,5, p97,5). sayim verilmezse Spearman y ile hesaplanır."""
    y = np.asarray(y).astype(int)
    sayim = y if sayim is None else np.asarray(sayim, dtype=float)
    n = len(y)
    rng = np.random.default_rng(seed)
    a, sp = [], []
    ik = {k: [] for k in ks}
    for _ in range(n_deneme):
        s = rng.permutation(n).astype(float)
        a.append(auc(y, s))
        sp.append(spearman(s, sayim))
        for k in ks:
            ik[k].append(ilk_k_isabet(y, s, k)["oran"])
    out = {"n_deneme": int(n_deneme), "seed": int(seed), "auc": _kayit(a), "spearman": _kayit(sp)}
    for k in ks:
        out[f"ilk_{k}_oran"] = _kayit(ik[k])
    return out


def ablasyon_agirliklari(agirliklar, cikar=None, tek=None):
    """Aile çıkar (kalanlar yeniden normalize) veya tek aile (ağırlık 1). Hiçbiri verilmezse tam, normalize."""
    if cikar is not None and tek is not None:
        raise ValueError("cikar ve tek birlikte verilemez")
    for a in (cikar, tek):
        if a is not None and a not in agirliklar:
            raise KeyError(a)
    if tek is not None:
        return {k: (1.0 if k == tek else 0.0) for k in agirliklar}
    w = {k: (0.0 if k == cikar else float(v)) for k, v in agirliklar.items()}
    t = sum(w.values())
    if t <= 0:
        raise ValueError("ağırlık toplamı 0")
    return {k: v / t for k, v in w.items()}


def birlesik_skor(bilesenler, agirliklar):
    """Bileşenlerin yüzdelik sırası (evren içi) ağırlıklı toplamı. Ağırlığı 0 olan bileşen atlanır."""
    toplam = None
    for ad, w in agirliklar.items():
        if w == 0:
            continue
        p = yuzdelik_sira(bilesenler[ad]) * w
        toplam = p if toplam is None else toplam + p
    if toplam is None:
        raise ValueError("tüm ağırlıklar 0")
    return toplam


def ozet(degerler):
    """Katlama değerleri için ortalama, std (ddof=1), min, maks."""
    d = np.asarray(degerler, dtype=float)
    return {"ortalama": float(np.nanmean(d)), "std": float(np.nanstd(d, ddof=1)) if len(d) > 1 else float("nan"),
            "min": float(np.nanmin(d)), "maks": float(np.nanmax(d))}
