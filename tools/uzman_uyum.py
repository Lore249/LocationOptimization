"""YZ uzman paneli uyum ölçüleri (yalnızca toplu ölçüler üretir; harf->h3 / sistem sırası çıktıya yazılmaz)."""
import re
import sys
import pathlib

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from siralama import spearman


def yz_oku(metin):
    """YZ çıktısından ({harf: sıra}, [tanımıyorum harfleri])."""
    sira, tan, bolum = {}, [], "tablo"
    for s in metin.splitlines():
        if s.startswith("## "):
            bolum = "tan" if "Tanımıyorum" in s else "diger"
            continue
        if bolum == "tablo":
            m = re.match(r"\|\s*(\d+)\s*\|\s*([A-Z])\s*\|", s)
            if m:
                sira[m.group(2)] = int(m.group(1))
        elif bolum == "tan":
            m = re.match(r"-\s*([A-Z])\s*:", s)
            if m:
                tan.append(m.group(1))
    return sira, tan


def anahtar_oku(metin, bolum):
    """Anahtar dosyasından ilgili '## bolum' tablosu -> {harf: {h3, katman, sira}}."""
    out, ic, bulundu = {}, False, False
    for s in metin.splitlines():
        if s.startswith("## "):
            ic = s[3:].strip() == bolum
            bulundu = bulundu or ic
            continue
        if ic and s.startswith("|"):
            h = [c.strip() for c in s.strip().strip("|").split("|")]
            if re.fullmatch(r"[A-Z]", h[0]):
                out[h[0]] = {"h3": h[1], "katman": h[4], "sira": int(h[6])}
    if not bulundu:
        raise KeyError(bolum)
    return out


def spearman_ci_p(x, y, n_boot=10000, seed=0):
    """(rho, %95 bootstrap AA alt, üst, iki yönlü permütasyon p). Sabit tohum."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    rng = np.random.default_rng(seed)
    n = len(x)
    r = spearman(x, y)
    bs = []
    for _ in range(n_boot):
        i = rng.integers(0, n, n)
        v = spearman(x[i], y[i])
        if not np.isnan(v):
            bs.append(v)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    ge = 0
    for _ in range(n_boot):
        if abs(spearman(x, rng.permutation(y))) >= abs(r) - 1e-12:
            ge += 1
    p = (ge + 1) / (n_boot + 1)
    return r, float(lo), float(hi), float(p)
