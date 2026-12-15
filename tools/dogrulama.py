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


# ---------------------------------------------------------------------------------------------
# Faz 5 Adım 5.4b: yerleşim modeli ölçütleri (vekil etiketli makullük testi; kanıt değildir).
# Etiket: pozitif = mevcut işletme hücresi; diğerleri ETİKETSİZ (PU). Tanımlar: tasks/faz5-esikler.md.
# ---------------------------------------------------------------------------------------------
def ilk_yuzde_isabet(y, skor, oran=0.10):
    """İlk %oran isabeti (tasks/faz5-esikler.md): hücreler skora göre azalan sıralanır; ilk oran*n hücredeki etiketli
    pozitif sayısının tüm etiketli pozitiflere oranı. Sınırdaki eşit skorlu hücreler kesirli dağıtılır: n_üst = oran*n
    kesirli olabilir; sınır skorundaki grubun pozitifleri (n_üst - kesin üstteki hücre sayısı)/grup boyu kesriyle sayılır.
    Rastgele beklenti = oran. Pozitif yoksa NaN."""
    y = np.asarray(y).astype(int)
    s = np.asarray(skor, dtype=float)
    n = len(y)
    if n == 0 or not 0 < oran <= 1:
        raise ValueError("n > 0 ve 0 < oran <= 1 olmalı")
    if np.isnan(s).any():
        raise ValueError("skorda NaN var")
    n1 = int(y.sum())
    if n1 == 0:
        return float("nan")
    n_ust = oran * n
    kcut = max(1, int(np.ceil(n_ust - 1e-9)))
    esik = np.partition(-s, kcut - 1)[kcut - 1] * -1.0   # kcut'inci en büyük skor
    ust = s > esik
    bag = s == esik
    n_kesin = int(ust.sum())
    n_bag = int(bag.sum())
    kalan = n_ust - n_kesin
    kalan = min(max(kalan, 0.0), float(n_bag))
    isabet = int(y[ust].sum()) + int(y[bag].sum()) * (kalan / n_bag)
    return float(isabet / n1)


def lift_ilk_yuzde(isabet, oran=0.10):
    """lift = isabet / oran (rastgele beklenti oran)."""
    return float(isabet) / float(oran)


def pr_auc(y, skor):
    """PR-AUC (average precision; pozitif vs etiketsiz). Tek sınıf veya pozitif yoksa NaN."""
    y = np.asarray(y).astype(int)
    if y.sum() == 0 or y.sum() == len(y):
        return float("nan")
    from sklearn.metrics import average_precision_score
    return float(average_precision_score(y, np.asarray(skor, dtype=float)))


def pi_alfa(pi_lab, c):
    """Etiket sıklığı c = P(etiketli | gerçek pozitif) için gerçek pozitif oranı pi = pi_lab / c ve etiketsizler içindeki
    gerçek pozitif payı alfa = (pi - pi_lab) / (1 - pi_lab). SCAR varsayımı (etiketlenme olasılığı hücre özelliklerinden bağımsız).
    pi > 1 ya da c dışı değerlerde hata."""
    if not 0 < c <= 1:
        raise ValueError("c (0, 1] aralığında olmalı")
    if not 0 < pi_lab < 1:
        raise ValueError("pi_lab (0, 1) aralığında olmalı")
    pi = pi_lab / c
    if pi >= 1:
        raise ValueError("pi >= 1: c bu pi_lab ile uyumsuz")
    return {"c": float(c), "pi": float(pi), "alfa": float((pi - pi_lab) / (1 - pi_lab))}


def pi_duzeltmeli_auc(auc_gozlenen, pi_lab, c):
    """SCAR altında gerçek AUC: gözlenen AUC (etiketli vs etiketsiz) = (1-alfa) * AUC_gercek + alfa * 0,5 (etiketsizlerdeki gerçek
    pozitifler etiketli pozitiflerle aynı skor dağılımına sahiptir). AUC_gercek = (AUC_gozlenen - 0,5 alfa) / (1 - alfa).
    c = 1 için düzeltme yoktur. Bu bir düzeltme varsayımıdır, ölçüm değildir."""
    a = pi_alfa(pi_lab, c)["alfa"]
    return float((auc_gozlenen - 0.5 * a) / (1.0 - a))


def pi_duzeltmeli_pr_auc(y, skor, c):
    """SCAR altında düzeltilmiş PR-AUC: gözlenen kesinlik = c * gerçek kesinlik, geri çağırma aynı kalır; bu nedenle
    gerçek kesinlik = min(1, gözlenen kesinlik / c) aynı geri çağırma noktalarında ve average precision aynı toplamla alınır."""
    y = np.asarray(y).astype(int)
    if not 0 < c <= 1:
        raise ValueError("c (0, 1] aralığında olmalı")
    if y.sum() == 0 or y.sum() == len(y):
        return float("nan")
    from sklearn.metrics import precision_recall_curve
    p, r, _ = precision_recall_curve(y, np.asarray(skor, dtype=float))
    p = np.minimum(1.0, p / c)
    return float(-np.sum(np.diff(r) * p[:-1]))


def blok_bootstrap(y, skorlar, bloklar, metrikler, n, seed):
    """Blok bootstrap: bloklar yerine koymayla yeniden çekilir (aynı çekim tüm skorlar için; eşleştirilmiş). skorlar: {ad: dizi};
    metrikler: {ad: f(y, skor)}. Döner {(skor_ad, metrik_ad): n uzunluklu dizi}. Çekimde pozitif kalmazsa NaN."""
    y = np.asarray(y).astype(int)
    bl = np.asarray(bloklar)
    benz, ters = np.unique(bl.astype(str), return_inverse=True)
    idx = [np.flatnonzero(ters == i) for i in range(len(benz))]
    rng = np.random.default_rng(seed)
    sk = {k: np.asarray(v, dtype=float) for k, v in skorlar.items()}
    out = {(a, m): np.full(n, np.nan) for a in sk for m in metrikler}
    for t in range(n):
        sec = rng.integers(0, len(benz), size=len(benz))
        ii = np.concatenate([idx[j] for j in sec])
        yy = y[ii]
        if yy.sum() == 0 or yy.sum() == len(yy):
            continue
        for a, s in sk.items():
            ss = s[ii]
            for m, f in metrikler.items():
                out[(a, m)][t] = f(yy, ss)
    return out


def aralik_ozeti(dizi):
    """NaN'ları atarak ortalama, p2,5 ve p97,5 (yüzde 95 bootstrap aralığı) ve geçerli çekim sayısı."""
    d = np.asarray(dizi, dtype=float)
    d = d[~np.isnan(d)]
    if len(d) == 0:
        return {"ortalama": float("nan"), "p2_5": float("nan"), "p97_5": float("nan"), "n": 0}
    return {"ortalama": float(d.mean()), "p2_5": float(np.percentile(d, 2.5)), "p97_5": float(np.percentile(d, 97.5)),
            "n": int(len(d))}


def permutasyon_ilk_yuzde(y, n_deneme, seed, oran=0.10):
    """Rastgele sıralama: ilk %oran isabeti dağılımı (ortalama, p2,5, p97,5). Beklenti = oran."""
    y = np.asarray(y).astype(int)
    rng = np.random.default_rng(seed)
    v = [ilk_yuzde_isabet(y, rng.permutation(len(y)).astype(float), oran) for _ in range(n_deneme)]
    return {"n_deneme": int(n_deneme), "seed": int(seed), **_kayit(v)}


def ilk_yuzde_kumesi(skor, oran=0.10):
    """İlk %oran hücrelerinin indeks kümesi: k = ceil(oran*n); bağlarda indeks sırası (kararlı). Jaccard için."""
    s = np.asarray(skor, dtype=float)
    k = int(np.ceil(oran * len(s) - 1e-9))
    return set(np.argsort(-s, kind="stable")[:k].tolist())


def jaccard(a, b):
    """Kesişim / birleşim; ikisi de boşsa NaN."""
    a, b = set(a), set(b)
    u = len(a | b)
    return float(len(a & b) / u) if u else float("nan")
