import math
import sys
import pathlib
from fractions import Fraction

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from skor import (bilesen_normalize, agirlikli_toplam, agirlik_oynat, sira_min,
                  ayirt_edilemez_bayrak, bag_ozeti, katkilar, alt_skor)


def test_negatif_yon():
    v = [1, 2, 3]
    assert bilesen_normalize(v, +1) == pytest.approx([0, 0.5, 1])
    assert bilesen_normalize(v, -1) == pytest.approx([1, 0.5, 0])


def test_agirlikli_toplam():
    B = np.array([[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]])
    assert agirlikli_toplam(B, [0.75, 0.25]) == pytest.approx([0.75, 0.25, 0.5])


def test_agirlik_oynat_normalize_aralik_tekrar():
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    W = agirlik_oynat(w, 200, seed=1, alt=0.5, ust=1.5)
    assert W.shape == (200, 5)
    assert W.sum(axis=1) == pytest.approx(np.ones(200))
    # normalize öncesi çarpan 0,5-1,5: normalize sonrası oran w'ye göre en çok 3x sapar
    oran = W / w
    assert (oran.max(axis=1) / oran.min(axis=1)).max() <= 3.0 + 1e-9
    assert np.array_equal(W, agirlik_oynat(w, 200, seed=1))
    assert not np.array_equal(W, agirlik_oynat(w, 200, seed=2))


def test_sira_min_bag():
    assert list(sira_min(np.array([5.0, 9.0, 9.0, 1.0]))) == [3, 1, 1, 4]


def test_ayirt_edilemez():
    sira = np.array([19, 20, 21, 22, 5])
    p5 = np.array([10, 15, 18, 25, 1])
    p95 = np.array([22, 20, 30, 30, 8])
    # 0: ilk-20 ve p95>20 -> True; 1: ilk-20, p95=20 -> False; 2: dışı, p5<=20 -> True;
    # 3: dışı, p5>20 -> False; 4: kesin içeride -> False
    assert list(ayirt_edilemez_bayrak(sira, p5, p95, 20)) == [True, False, True, False, False]


def test_bag_ozeti():
    n_ben, en_buyuk = bag_ozeti([0, 0, 0, 1, 2, 2])
    assert (n_ben, en_buyuk) == (3, 3)


def test_agirlik_oynat_pm20():
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    W = agirlik_oynat(w, 300, seed=20261129, alt=0.8, ust=1.2)
    assert W.sum(axis=1) == pytest.approx(np.ones(300))
    oran = W / w
    assert (oran.max(axis=1) / oran.min(axis=1)).max() <= 1.2 / 0.8 + 1e-9
    W50 = agirlik_oynat(w, 300, seed=20261129, alt=0.5, ust=1.5)
    assert (W - w).std() < (W50 - w).std()


def test_katki_toplami_skor_ve_alt_skor():
    B = np.array([[1.0, 0.2, 0.4, 0.9, 0.5], [0.0, 0.0, 0.0, 0.0, 1.0]])
    w = np.array([0.35, 0.15, 0.10, 0.15, 0.25])
    K = katkilar(B, w)
    assert K.sum(axis=1) == pytest.approx(agirlikli_toplam(B, w))
    assert K[0, 3] == pytest.approx(0.15 * 0.9)
    assert alt_skor(B, w, [0, 1, 2]) == pytest.approx([(0.35 + 0.03 + 0.04) / 0.6, 0.0])


# ---- platformdan bağımsız toplam: beklenen bitler sabit (BLAS `@` sonucu makineye göre değişir)
def _girdi(k, n=200):
    rng = np.random.default_rng(100 + k)
    w = rng.integers(100, 1000, k).astype(float)   # tam sayıdan bölme: her sistemde aynı bit (rng.uniform değildir)
    return rng.integers(0, 1000, size=(n, k)) / 999.0, w / w.sum()


def _referans(satir, w):
    """agirlikli_toplam tanımının kesirli aritmetikle bağımsız yazımı (float(Fraction) en yakın çifte yuvarlar)."""
    y = lambda x: float(Fraction(x))
    carp = lambda a, b: y(Fraction(a) * Fraction(b))
    topla = lambda a, b: y(Fraction(a) + Fraction(b))
    fma = lambda a, b, c: y(Fraction(a) * Fraction(b) + Fraction(c))
    k = len(w)
    if k < 4:
        s = 0.0
        for a, b in zip(satir, w):
            s = topla(s, carp(a, b))
        return s
    blok = k - k % 4
    serit = [carp(satir[j], w[j]) for j in range(4)]
    for i in range(4, blok):
        serit[i % 4] = fma(satir[i], w[i], serit[i % 4])
    s = topla(topla(serit[0], serit[2]), topla(serit[1], serit[3]))
    x, a = satir[blok:], w[blok:]
    if len(x) == 0:
        return s
    if len(x) == 1:
        return fma(x[0], a[0], s)
    t = fma(x[0], a[0], carp(x[1], a[1]))
    if len(x) == 3:
        t = fma(x[2], a[2], t)
    return topla(s, t)


B3 = ["0x1.87a3dae689662p-2", "0x1.4a58b5251e9d8p-1", "0x1.236a129918a9ep-1", "0x1.de2d46883d622p-3"]
B5 = ["0x1.db0c09df3d84fp-2", "0x1.034335caa7385p-1", "0x1.bd28db6bcf549p-2", "0x1.336b9c40a1132p-1"]
B6 = ["0x1.dc028029a6c3cp-2", "0x1.2f4f7ebeba2b1p-2", "0x1.adc4efeccce39p-2", "0x1.ff74879c6d095p-2"]
B7 = ["0x1.657d85506d7e9p-2", "0x1.4a92ef9f8e155p-1", "0x1.5304ba57d5c13p-2", "0x1.f704874e29430p-2"]
TOPLAM = {3: "0x1.8eb4df0d8eb3ep+6", 5: "0x1.8dd94712604d3p+6", 6: "0x1.903787a86ffefp+6", 7: "0x1.9d676a4e5a9fcp+6"}


@pytest.mark.parametrize("k", [1, 2, 3, 4, 5, 6, 7, 8, 9, 11])
def test_agirlikli_toplam_tanimli_sira_ve_bellek_duzeni(k):
    B, w = _girdi(k)
    beklenen = [_referans(s, w.tolist()) for s in B.tolist()]
    assert agirlikli_toplam(np.ascontiguousarray(B), w).tolist() == beklenen
    assert agirlikli_toplam(np.asfortranarray(B), w).tolist() == beklenen
    genis = np.repeat(B, 2, axis=1)                      # bitişik olmayan görünüm
    assert agirlikli_toplam(genis[:, ::2], w).tolist() == beklenen


@pytest.mark.parametrize("k, bitler", [(3, B3), (5, B5), (6, B6), (7, B7)])
def test_agirlikli_toplam_sabit_bitler(k, bitler):
    B, w = _girdi(k)
    y = agirlikli_toplam(B, w)
    assert [float(v).hex() for v in y[:4]] == bitler
    assert math.fsum(y.tolist()).hex() == TOPLAM[k]


def test_agirlikli_toplam_boyut_hatasi():
    with pytest.raises(ValueError):
        agirlikli_toplam(np.zeros((3, 2)), [1.0])
    with pytest.raises(ValueError):
        agirlikli_toplam(np.zeros(3), [1.0, 0.0, 0.0])


OYNAT_ILK = ["0x1.98ef8f695156dp-2", "0x1.2702508c05309p-3", "0x1.713a39725aeb7p-4", "0x1.41e70ea8a15a1p-3", "0x1.ac9a653f89522p-3"]
OYNAT_TOPLAM = "0x1.f400000000000p+9"


def test_agirlik_oynat_ayri_yuvarlama_ve_sabit_bitler():
    """rng.uniform kullanılırsa bitler sisteme göre değişir; beklenen değerler kesirli aritmetikle de yazılır."""
    w, alt, ust = [0.35, 0.15, 0.10, 0.15, 0.25], 0.8, 1.2
    W = agirlik_oynat(w, 1000, 20261208, alt, ust)
    y = lambda x: float(Fraction(x))
    r = np.random.default_rng(20261208).random(size=(1000, len(w))).tolist()
    genislik = y(Fraction(ust) - Fraction(alt))
    beklenen = []
    for satir in r:
        v = [y(Fraction(a) * Fraction(y(Fraction(alt) + Fraction(y(Fraction(genislik) * Fraction(u)))))) for a, u in zip(w, satir)]
        toplam = 0.0
        for x in v:
            toplam = y(Fraction(toplam) + Fraction(x))
        beklenen.append([y(Fraction(x) / Fraction(toplam)) for x in v])
    assert W.tolist() == beklenen
    assert [float(v).hex() for v in W[0]] == OYNAT_ILK
    assert math.fsum(W.ravel().tolist()).hex() == OYNAT_TOPLAM
