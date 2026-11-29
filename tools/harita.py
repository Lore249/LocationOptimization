"""H3 hücre haritası (PNG). matplotlib, Agg (ekransız). Gerçek harita üretimi veri-ajani'nin işidir."""
import pathlib

import h3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection


def hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False):
    """H3 poligonlarını değerle renklendirip PNG yazar.
    degerler: sayısal (renk skalası; NaN gri) ya da kategorik=True ile metin/kategori.
    etiketler: hücre başına metin (sıra numarası ya da A-O harfi) veya None."""
    h3_listesi = list(h3_listesi)
    n = len(h3_listesi)
    if len(degerler) != n or (etiketler is not None and len(etiketler) != n):
        raise ValueError("h3_listesi, degerler ve etiketler aynı uzunlukta olmalı")
    poli = [[(ln, la) for la, ln in h3.cell_to_boundary(h)] for h in h3_listesi]
    fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
    if kategorik:
        kat = sorted({str(v) for v in degerler})
        harita = plt.get_cmap("tab20")
        renk = {k: harita(i % 20) for i, k in enumerate(kat)}
        pc = PolyCollection(poli, facecolors=[renk[str(v)] for v in degerler],
                            edgecolors="k", linewidths=0.2)
        ax.add_collection(pc)
        ax.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=renk[k], label=k) for k in kat],
                  loc="lower left", fontsize=7)
    else:
        v = np.asarray(degerler, dtype=float)
        gecerli = np.isfinite(v)
        pc = PolyCollection(poli, array=np.where(gecerli, v, 0.0), cmap="viridis",
                            edgecolors="k", linewidths=0.2)
        if (~gecerli).any():
            pc.set_facecolors([(0.8, 0.8, 0.8, 1) if not g else c
                               for g, c in zip(gecerli, plt.get_cmap("viridis")(
                                   plt.Normalize(v[gecerli].min() if gecerli.any() else 0,
                                                 v[gecerli].max() if gecerli.any() else 1)(np.where(gecerli, v, 0.0))))])
            pc.set_array(None)
        ax.add_collection(pc)
        if gecerli.any():
            sm = plt.cm.ScalarMappable(norm=plt.Normalize(v[gecerli].min(), v[gecerli].max()), cmap="viridis")
            fig.colorbar(sm, ax=ax, shrink=0.7)
    if etiketler is not None:
        for h, e in zip(h3_listesi, etiketler):
            la, ln = h3.cell_to_latlng(h)
            ax.text(ln, la, str(e), ha="center", va="center", fontsize=7, color="white",
                    bbox=dict(boxstyle="round,pad=0.1", fc="black", alpha=0.6, lw=0))
    xs = [p[0] for pl in poli for p in pl]
    ys = [p[1] for pl in poli for p in pl]
    ax.set_xlim(min(xs), max(xs)); ax.set_ylim(min(ys), max(ys))
    ax.set_aspect(1 / np.cos(np.radians(np.mean(ys))))
    ax.set_title(baslik); ax.set_xlabel("boylam"); ax.set_ylabel("enlem")
    yol = pathlib.Path(cikti_png)
    yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, bbox_inches="tight")
    plt.close(fig)
