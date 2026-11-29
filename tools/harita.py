"""H3 hücre haritaları (PNG). matplotlib, Agg (ekransız); dış servis/karo yok.
Gerçek harita üretimi veri-ajani'nin işidir."""
import math
import pathlib
import warnings

import h3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import PolyCollection

M_DERECE = 111320.0   # 1 derece enlem ~ metre (küre yaklaşımı)
KENAR_ESIK = 2000     # bu sayıdan fazla hücrede varsayılan kenar kalınlığı 0


def kenar_secimi(n_hucre, kenar_kalinligi=None):
    """None ise n > 2000 iken 0, değilse 0.2 (eski davranış); açık değer aynen korunur."""
    if kenar_kalinligi is not None:
        return kenar_kalinligi
    return 0 if n_hucre > KENAR_ESIK else 0.2


def pencere_m(lat, lng, yaricap_m):
    """Merkez çevresinde yaricap_m yarıçaplı kare pencere: (batı, güney, doğu, kuzey) derece."""
    dlat = yaricap_m / M_DERECE
    dlng = yaricap_m / (M_DERECE * math.cos(math.radians(lat)))
    return lng - dlng, lat - dlat, lng + dlng, lat + dlat


def _poligonlar(h3_listesi):
    return [[(ln, la) for la, ln in h3.cell_to_boundary(h)] for h in h3_listesi]


def _merkezler(h3_listesi):
    return np.array([h3.cell_to_latlng(h) for h in h3_listesi]).reshape(-1, 2)


def _pencere_ayarla(ax, kapsam):
    bati, guney, dogu, kuzey = kapsam
    ax.set_xlim(bati, dogu)
    ax.set_ylim(guney, kuzey)
    ax.set_aspect(1 / math.cos(math.radians((guney + kuzey) / 2)))


def _pencerede(merkez, kapsam, pay=0.003):
    """Merkezi pencere (+pay derece) içinde olan hücrelerin maskesi."""
    bati, guney, dogu, kuzey = kapsam
    return ((merkez[:, 1] >= bati - pay) & (merkez[:, 1] <= dogu + pay) &
            (merkez[:, 0] >= guney - pay) & (merkez[:, 0] <= kuzey + pay))


def _icinde(merkez, kapsam):
    """Merkezi pencerenin KESİN içinde olan hücrelerin maskesi (pay yok)."""
    return _pencerede(merkez, kapsam, pay=0.0)


def _kaydet(fig, cikti_png):
    yol = pathlib.Path(cikti_png)
    yol.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(yol, bbox_inches="tight")
    plt.close(fig)


def hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False,
                   kenar_kalinligi=None, kapsam=None, eksen_gizle=False):
    """H3 poligonlarını değerle renklendirip PNG yazar. Döner: {"kenar": kullanılan kalınlık, "disarida_kalan": [pencere dışı kalıp etiketlenmeyen hücrelerin etiketleri]}.
    degerler: sayısal (NaN gri) ya da kategorik=True ile kategori. etiketler: hücre başına metin.
    kenar_kalinligi: None -> 2.000'den fazla hücrede 0, değilse 0.2. kapsam: (batı, güney, doğu, kuzey)
    verilirse çizim bu pencereyle sınırlanır. eksen_gizle: eksen etiketlerini gizler."""
    h3_listesi = list(h3_listesi)
    degerler = list(degerler) if kategorik else np.asarray(degerler)
    n = len(h3_listesi)
    if len(degerler) != n or (etiketler is not None and len(etiketler) != n):
        raise ValueError("h3_listesi, degerler ve etiketler aynı uzunlukta olmalı")
    kenar = kenar_secimi(n, kenar_kalinligi)
    merkez = _merkezler(h3_listesi)
    sec = _pencerede(merkez, kapsam) if kapsam is not None else np.ones(n, dtype=bool)
    idx = np.nonzero(sec)[0]
    poli = _poligonlar([h3_listesi[i] for i in idx])
    ec = "k" if kenar > 0 else "none"
    fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
    if kategorik:
        tum = sorted({str(v) for v in degerler})
        harita = plt.get_cmap("tab20")
        renk = {k: harita(i % 20) for i, k in enumerate(tum)}
        ax.add_collection(PolyCollection(poli, facecolors=[renk[str(degerler[i])] for i in idx],
                                         edgecolors=ec, linewidths=kenar))
        ax.legend(handles=[plt.Line2D([], [], marker="s", ls="", color=renk[k], label=k) for k in tum],
                  loc="lower left", fontsize=7)
    else:
        v = np.asarray(degerler, dtype=float)
        gecerli = np.isfinite(v)
        cm = plt.get_cmap("viridis")
        if gecerli.any():
            norm = plt.Normalize(v[gecerli].min(), v[gecerli].max())
            fc = [cm(norm(v[i])) if gecerli[i] else (0.8, 0.8, 0.8, 1) for i in idx]
            fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cm), ax=ax, shrink=0.7)
        else:
            fc = [(0.8, 0.8, 0.8, 1)] * len(idx)
        ax.add_collection(PolyCollection(poli, facecolors=fc, edgecolors=ec, linewidths=kenar))
    disarida = []
    if etiketler is not None:
        ic = _icinde(merkez, kapsam) if kapsam is not None else np.ones(n, dtype=bool)
        disarida = [str(etiketler[i]) for i in np.nonzero(~ic)[0]]
        for i in np.nonzero(ic)[0]:
            la, ln = merkez[i]
            ax.text(ln, la, str(etiketler[i]), ha="center", va="center", fontsize=7, color="white",
                    clip_on=True,
                    bbox=dict(boxstyle="round,pad=0.1", fc="black", alpha=0.6, lw=0))
    if kapsam is not None:
        _pencere_ayarla(ax, kapsam)
    else:
        xs = [p[0] for pl in poli for p in pl]
        ys = [p[1] for pl in poli for p in pl]
        ax.set_xlim(min(xs), max(xs))
        ax.set_ylim(min(ys), max(ys))
        ax.set_aspect(1 / math.cos(math.radians(float(np.mean(ys)))))
    ax.set_title(baslik)
    if eksen_gizle:
        ax.set_xticks([])
        ax.set_yticks([])
    else:
        ax.set_xlabel("boylam")
        ax.set_ylabel("enlem")
    _kaydet(fig, cikti_png)
    return {"kenar": kenar, "disarida_kalan": disarida}


def _gri_cmap():
    from matplotlib.colors import ListedColormap
    return ListedColormap(plt.get_cmap("Greys")(np.linspace(0.08, 0.63, 256)))


def _arka_norm(arka_deger):
    v = np.asarray(arka_deger, dtype=float)
    g = np.isfinite(v)
    return plt.Normalize(v[g].min(), v[g].max()) if g.any() else None


def _arka_renkler(arka_deger):
    v = np.asarray(arka_deger, dtype=float)
    cm, norm = _gri_cmap(), _arka_norm(arka_deger)
    return [cm(norm(x)) if (norm is not None and np.isfinite(x)) else (0.93, 0.93, 0.93, 1) for x in v]


VURGU_RENK = "#e8590c"


def _etiketli_vurgu(ax, vurgu_h3, vurgu_etiket, fontsize=9):
    for h, e in zip(vurgu_h3, vurgu_etiket):
        ax.add_collection(PolyCollection(_poligonlar([h]), facecolors=VURGU_RENK, edgecolors="k",
                                         linewidths=0.8, zorder=3))
        la, ln = h3.cell_to_latlng(h)
        ax.text(ln, la, str(e), ha="center", va="center", fontsize=fontsize, fontweight="bold",
                color="white", zorder=4, clip_on=True,
                bbox=dict(boxstyle="round,pad=0.15", fc="black", alpha=0.7, lw=0))


def _vurgu_kontrol(vurgu_h3, vurgu_etiket):
    if len(vurgu_h3) != len(vurgu_etiket):
        raise ValueError("vurgu_h3 ve vurgu_etiket aynı uzunlukta olmalı")


VARSAYILAN_ARKA_ETIKET = "nüfus (10 dk yürüme)"


def _gri_renk_cubugu(fig, eksenler, arka_deger, arka_etiket):
    norm = _arka_norm(arka_deger)
    if norm is None:
        return
    sm = plt.cm.ScalarMappable(norm=norm, cmap=_gri_cmap())
    fig.colorbar(sm, ax=eksenler, shrink=0.7, label=arka_etiket)


def vurgulu_harita(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, baslik, kapsam=None,
                   arka_etiket=VARSAYILAN_ARKA_ETIKET):
    """Gri tonlu arka plan (örn. nüfus; renk çubuğu `arka_etiket` ile) + belirgin renkli, harf/sayı
    etiketli vurgu hücreleri. kapsam verilirse pencere DIŞINDAKİ vurgular çizilmez; bunlar uyarıyla
    (warnings.warn) ve dönüş değeriyle bildirilir.
    Döner: {"disarida_kalan": [etiketler], "cizilen": [etiketler]}."""
    arka_h3, vurgu_h3, vurgu_etiket = list(arka_h3), list(vurgu_h3), list(vurgu_etiket)
    _vurgu_kontrol(vurgu_h3, vurgu_etiket)
    if len(arka_deger) != len(arka_h3):
        raise ValueError("arka_h3 ve arka_deger aynı uzunlukta olmalı")
    renk = _arka_renkler(arka_deger)
    merkez = _merkezler(arka_h3)
    sec = _pencerede(merkez, kapsam) if kapsam is not None else np.ones(len(arka_h3), dtype=bool)
    idx = np.nonzero(sec)[0]
    if kapsam is not None and vurgu_h3:
        ic = _icinde(_merkezler(vurgu_h3), kapsam)
    else:
        ic = np.ones(len(vurgu_h3), dtype=bool)
    cizilen = [e for e, k in zip(vurgu_etiket, ic) if k]
    disarida = [str(e) for e, k in zip(vurgu_etiket, ic) if not k]
    if disarida:
        warnings.warn("kapsam dışında kalan vurgu hücreleri çizilmedi: " + ", ".join(disarida),
                      stacklevel=2)
    fig, ax = plt.subplots(figsize=(8, 8), dpi=150)
    ax.add_collection(PolyCollection(_poligonlar([arka_h3[i] for i in idx]),
                                     facecolors=[renk[i] for i in idx], edgecolors="none", linewidths=0))
    _etiketli_vurgu(ax, [h for h, k in zip(vurgu_h3, ic) if k], cizilen)
    if kapsam is not None:
        _pencere_ayarla(ax, kapsam)
    else:
        m = _merkezler(arka_h3 + vurgu_h3)
        ax.set_xlim(m[:, 1].min() - 0.003, m[:, 1].max() + 0.003)
        ax.set_ylim(m[:, 0].min() - 0.003, m[:, 0].max() + 0.003)
        ax.set_aspect(1 / math.cos(math.radians(float(m[:, 0].mean()))))
    ax.set_title(baslik)
    ax.set_xticks([])
    ax.set_yticks([])
    _gri_renk_cubugu(fig, ax, arka_deger, arka_etiket)
    _kaydet(fig, cikti_png)
    return {"disarida_kalan": disarida, "cizilen": [str(e) for e in cizilen]}


def cok_panel_yakin(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, yaricap_m=2000, sutun=5,
                    arka_etiket=VARSAYILAN_ARKA_ETIKET):
    """Her vurgu hücresi için merkezi çevresinde yaricap_m pencereli ayrı panel; başlık yalnızca etiket.
    Panelde yalnızca o panelin hücresi vurgulanır; diğer vurgu hücreleri pencereye girerse gri kalır.
    Tüm panellerde ortak gri skala ve ortak renk çubuğu (`arka_etiket`). Döner: {"panel": sayı}."""
    arka_h3, vurgu_h3, vurgu_etiket = list(arka_h3), list(vurgu_h3), list(vurgu_etiket)
    _vurgu_kontrol(vurgu_h3, vurgu_etiket)
    if not vurgu_h3:
        raise ValueError("en az bir vurgu hücresi gerekli")
    if len(arka_deger) != len(arka_h3):
        raise ValueError("arka_h3 ve arka_deger aynı uzunlukta olmalı")
    renk = _arka_renkler(arka_deger)           # tüm panellerde ortak gri skala
    merkez = _merkezler(arka_h3)
    poli = _poligonlar(arka_h3)
    n = len(vurgu_h3)
    sut = max(1, min(sutun, n))
    satir = math.ceil(n / sut)
    fig, eksenler = plt.subplots(satir, sut, figsize=(3.2 * sut + 1.0, 3.2 * satir), dpi=130,
                                 squeeze=False, layout="constrained")
    for k, ax in enumerate(eksenler.ravel()):
        if k >= n:
            ax.axis("off")
            continue
        la, ln = h3.cell_to_latlng(vurgu_h3[k])
        kap = pencere_m(la, ln, yaricap_m)
        idx = np.nonzero(_pencerede(merkez, kap))[0]
        ax.add_collection(PolyCollection([poli[i] for i in idx], facecolors=[renk[i] for i in idx],
                                         edgecolors="none", linewidths=0))
        _etiketli_vurgu(ax, [vurgu_h3[k]], [vurgu_etiket[k]], fontsize=8)
        _pencere_ayarla(ax, kap)
        ax.set_title(str(vurgu_etiket[k]), fontsize=11)
        ax.set_xticks([])
        ax.set_yticks([])
    _gri_renk_cubugu(fig, eksenler.ravel().tolist(), arka_deger, arka_etiket)
    _kaydet(fig, cikti_png)
    return {"panel": n}
