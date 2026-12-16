"""Kapı 5 görsel paketi: her iş türünde ilk 10 hücre ve iki skorun (endeks, yerleşim modeli) ayrıştığı hücreler.

Yeni skor ya da model hesabı YOKTUR; yalnızca hazır dosyalar okunur:
  features/endeks_<şehir>_*.parquet, features/yerlesim_<şehir>_market.parquet,
  data/islenmis/hucre_ilce_<şehir>.parquet (okunur, yalnızca varlık denetimi), data/islenmis/ilce_kapsam_<şehir>.csv.
Çıktılar: reports/kapi5-ilk10-<şehir>.md, reports/kapi5-ilk10-<şehir>.png, reports/kapi5-ayrisma-<şehir>.png.

Seçim kuralları (sonuca bakmadan sabit):
  * İlk 10: sıra (sira) artan; eşitlikte h3 metni artan.
  * Ayrışma: aday hücrelerde endeks ve skor_ana ortalama-sıra yüzdeliği (0-100, yüksek = iyi) hesaplanır; fark = endeks yüzdeliği
    - skor yüzdeliği. Adaylar: iki yüzdelikten en az biri 90'dan büyük olan hücreler. A grubu: fark en büyük 10 (endeks yüksek,
    model düşük); B grubu: fark en küçük (en negatif) 10 (model yüksek, endeks düşük). Eşitlikte h3 metni artan.
Harita zemini: tools/harita.py'deki gri tonlu hücre zemini yaklaşımı; OSM karosu ya da OSM verisi kullanılmaz. İlçe sınırı, aday
hücrelerin ilçe atamasında komşu hücreler arasındaki ilçe değişimlerinden türetilir.

Şehir parametrelidir; şehre özel sabit yoktur.
Kullanım: python tools/kapi5_gorsel.py --sehir istanbul
"""
import argparse
import math
import pathlib
import sys
import textwrap

import h3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.path import Path
from matplotlib.transforms import Bbox

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import harita  # noqa: E402

KOK = pathlib.Path(__file__).resolve().parents[1]
N = 10
UST_ESIK = 90.0   # yüzdelik > 90 = ilk %10
AYRISMA_ENDEKS = "market_mahalle_market"
TUR_ADLARI = {
    "market_indirim": "Market, indirim",
    "market_supermarket": "Market, süpermarket",
    "market_mahalle_market": "Market, mahalle market",
    "kafe_restoran": "Kafe-restoran",
    "ticari_ofis": "Ticari ofis",
    "yazilim_ofisi": "Yazılım ofisi",
}
SIRA_TURLER = list(TUR_ADLARI)
RENK_A = "#56B4E9"   # Okabe-Ito açık mavi
RENK_B = "#E69F00"   # Okabe-Ito turuncu
RENK_ILK = "#E69F00"


# ---------- Saf seçim mantığı (testli) ----------

def ilk_n(df, n=N):
    """Sıra (sira) artan; eşitlikte h3 metni artan. İlk n satırı döndürür."""
    return df.sort_values(["sira", "h3"], kind="mergesort").head(n).reset_index(drop=True)


def yuzdelik(seri):
    """Ortalama-sıra yüzdeliği (0-100]; yüksek değer = yüksek yüzdelik."""
    return seri.rank(method="average", pct=True) * 100.0


def ayrisma_sec(endeks_df, skor_df, skor_sutun="skor_ana", n=N, ust_esik=UST_ESIK):
    """(A, B, n_aday, n_ikisi) döner. A: endeks yüksek-model düşük; B: model yüksek-endeks düşük.
    endeks_df: h3, endeks (+ istenen diğer sütunlar). skor_df: h3, skor_sutun. Aynı h3 kümesi şarttır."""
    if set(endeks_df["h3"]) != set(skor_df["h3"]) or endeks_df["h3"].duplicated().any() or skor_df["h3"].duplicated().any():
        raise ValueError("endeks ve skor tablolarının h3 kümeleri aynı ve tekil olmalı")
    m = endeks_df.merge(skor_df[["h3", skor_sutun]], on="h3", how="inner")
    m["y_endeks"] = yuzdelik(m["endeks"])
    m["y_skor"] = yuzdelik(m[skor_sutun])
    m["fark"] = m["y_endeks"] - m["y_skor"]
    ust_e = m["y_endeks"] > ust_esik
    ust_s = m["y_skor"] > ust_esik
    aday = m[ust_e | ust_s]
    a = aday[aday["fark"] > 0].sort_values(["fark", "h3"], ascending=[False, True], kind="mergesort").head(n)
    b = aday[aday["fark"] < 0].sort_values(["fark", "h3"], ascending=[True, True], kind="mergesort").head(n)
    return a.reset_index(drop=True), b.reset_index(drop=True), int(len(aday)), int((ust_e & ust_s).sum())


def en_etkili_bilesenler(satir, k=3):
    """katki_* sütunlarından en büyük k: [(ad, değer)] (büyükten küçüğe; eşitlikte ad artan)."""
    kat = [(c[len("katki_"):], float(satir[c])) for c in satir.index if c.startswith("katki_") and pd.notna(satir[c])]
    kat.sort(key=lambda t: (-t[1], t[0]))
    return kat[:k]


def google_baglanti(lat, lng, zoom=16):
    return (f"https://www.google.com/maps/@?api=1&map_action=map&center={lat:.4f},{lng:.4f}"
            f"&zoom={zoom}&basemap=satellite")


def sehir_basligi(sehir):
    """Başlıkta şehir adı: 'istanbul' -> 'İstanbul' (Türkçe büyük İ), diğerleri capitalize."""
    return "İ" + sehir[1:] if sehir[:1] == "i" else sehir.capitalize()


def tr_sayi(x, nd=0):
    """Türkçe sayı biçimi: binlik nokta, ondalık virgül."""
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def pencere_hesapla(lat, lng, min_yaricap_m=3000.0, pay=1.4, ek_m=1000.0):
    """Noktaların sınır kutusunu kapsayan kare pencere (batı, güney, doğu, kuzey)."""
    lat = np.asarray(lat, dtype=float)
    lng = np.asarray(lng, dtype=float)
    mla, mln = (lat.min() + lat.max()) / 2, (lng.min() + lng.max()) / 2
    h_m = (lat.max() - lat.min()) * harita.M_DERECE
    w_m = (lng.max() - lng.min()) * harita.M_DERECE * math.cos(math.radians(mla))
    yaricap = max(min_yaricap_m, max(h_m, w_m) / 2 * pay + ek_m)
    return harita.pencere_m(mla, mln, yaricap)


def etiket_yerleri(xy, esik, tur=200):
    """Yakın etiketleri birbirinden uzaklaştırır (normalleştirilmiş koordinat; belirlenimci).
    xy: (n,2) dizisi; esik: istenen en küçük uzaklık. Döner: yeni konumlar."""
    p = np.array(xy, dtype=float)
    n = len(p)
    for _ in range(tur):
        kayma = np.zeros_like(p)
        degisti = False
        for i in range(n):
            for j in range(i + 1, n):
                d = p[j] - p[i]
                u = math.hypot(*d)
                if u < esik:
                    degisti = True
                    if u < 1e-12:
                        ang = 2 * math.pi * (i * n + j) / (n * n + 1)
                        yon = np.array([math.cos(ang), math.sin(ang)])
                    else:
                        yon = d / u
                    it = (esik - u) / 2 + 1e-4
                    kayma[i] -= yon * it
                    kayma[j] += yon * it
        p += kayma
        np.clip(p, 0.04, 0.96, out=p)
        if not degisti:
            break
    return p


# ---------- Veri okuma ----------

def tur_anahtarlari(sehir, kok=KOK):
    yollar = sorted((kok / "features").glob(f"endeks_{sehir}_*.parquet"))
    anahtar = {y.name[len(f"endeks_{sehir}_"):-len(".parquet")]: y for y in yollar}
    sirali = [k for k in SIRA_TURLER if k in anahtar] + sorted(k for k in anahtar if k not in SIRA_TURLER)
    return [(k, anahtar[k]) for k in sirali]


def ilce_tablosu(sehir, kok=KOK):
    """({pcode: (ad, durum, kapsama oranı)}, tr_mi). Ad: Türkçe yazım (tools/endeks_calistir.ilce_adlari: sınır dosyasının
    adm2_name1 alanı); okunamazsa kapsam csv'sindeki aksansız ad ve tr_mi=False."""
    yol = kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv"
    k = pd.read_csv(yol)
    ad = {r.adm2_pcode: r.adm2_name for r in k.itertuples()}
    tr_mi = False
    try:
        import endeks_calistir as ec
        tr = ec.ilce_adlari(kok, yol)
        ad = {p: v[0] for p, v in tr.items()}
        tr_mi = any(ad[p] != a for p, a in zip(k["adm2_pcode"], k["adm2_name"]))
    except Exception:   # sınır dosyası ya da geopandas yoksa aksansız ad kalır
        pass
    return {r.adm2_pcode: (ad[r.adm2_pcode], r.durum, float(r.kapsama_orani)) for r in k.itertuples()}, tr_mi


def rakip_sutunu(sehir, kok=KOK):
    """features/h3_ozellikler_<şehir>.parquet içindeki rakip_10dk_<biçim> sütunları: DataFrame (h3 indeksli)."""
    d = pd.read_parquet(kok / "features" / f"h3_ozellikler_{sehir}.parquet")
    kol = [c for c in d.columns if c.startswith("rakip_10dk_")]
    return d.set_index("h3")[kol]


def rakip_metni(rakip, h3_kodu, tur):
    """Market biçimi için (tur 'market_<biçim>') 10 dk yürüme çevresindeki rakip sayısı; market olmayan tür için '-'."""
    if not tur.startswith("market_"):
        return "-"
    kol = "rakip_10dk_" + tur[len("market_"):]
    if rakip is None or kol not in rakip.columns or h3_kodu not in rakip.index or pd.isna(rakip.at[h3_kodu, kol]):
        return "bilinmiyor"
    v = float(rakip.at[h3_kodu, kol])
    return tr_sayi(v, 0) if v == int(v) else tr_sayi(v, 2)


def kapsam_uyarisi(pcode, ilceler):
    ad, durum, oran = ilceler.get(pcode, ("bilinmiyor", "bilinmiyor", float("nan")))
    if durum == "kismi":
        return f"kısmi kapsam (%{tr_sayi(oran * 100, 0)})"
    if durum == "yok":
        return "kapsam yok"
    if durum == "tam":
        return "-"
    return "bilinmiyor"


def ilce_sinir_segmentleri(h3_listesi, ilce_listesi):
    """Komşu aday hücreler arasında ilçesi farklı olan ortak kenarlar: [((x1,y1),(x2,y2)), ...] (boylam, enlem)."""
    ilce = dict(zip(h3_listesi, ilce_listesi))
    kose = {}
    seg = []
    for h in h3_listesi:
        for g in h3.grid_ring(h, 1):
            if g in ilce and h < g and ilce[g] != ilce[h]:
                for c in (h, g):
                    if c not in kose:
                        kose[c] = {(round(la, 6), round(ln, 6)) for la, ln in h3.cell_to_boundary(c)}
                ortak = sorted(kose[h] & kose[g])
                if len(ortak) == 2:
                    seg.append(((ortak[0][1], ortak[0][0]), (ortak[1][1], ortak[1][0])))
    return seg


# ---------- Çizim ----------

KUME_ESIK_M = 2500.0   # bu uzaklıktan yakın hedefler (tek bağlantılı) bir kümedir; küme için yakın plan paneli çizilir
YAKIN_MIN_YARICAP_M = 900.0


def mesafe_m(lat1, lng1, lat2, lng2):
    dy = (lat2 - lat1) * harita.M_DERECE
    dx = (lng2 - lng1) * harita.M_DERECE * math.cos(math.radians((lat1 + lat2) / 2))
    return math.hypot(dx, dy)


def kumele(lat, lng, esik_m=KUME_ESIK_M):
    """Tek bağlantılı kümeleme: aralarında <= esik_m olan noktalar aynı kümede. Döner: indeks listeleri
    (her küme artan indeksli; kümeler ilk indekse göre sıralı; tek hücreler de bir küme)."""
    lat = np.asarray(lat, dtype=float)
    lng = np.asarray(lng, dtype=float)
    n = len(lat)
    ata = list(range(n))

    def bul(i):
        while ata[i] != i:
            ata[i] = ata[ata[i]]
            i = ata[i]
        return i

    for i in range(n):
        for j in range(i + 1, n):
            if mesafe_m(lat[i], lng[i], lat[j], lng[j]) <= esik_m:
                a, b = bul(i), bul(j)
                if a != b:
                    ata[max(a, b)] = min(a, b)
    gr = {}
    for i in range(n):
        gr.setdefault(bul(i), []).append(i)
    return sorted(gr.values(), key=lambda g: g[0])


def kutu_hucre_cakismasi(kutu, poligonlar):
    """kutu: (x0, y0, x1, y1); poligonlar: {id: (N,2) köşe dizisi} (aynı koordinat sisteminde).
    Döner: kutuyla kesişen (içeren ya da içinde kalan dahil) çokgenlerin id listesi."""
    bb = Bbox([[kutu[0], kutu[1]], [kutu[2], kutu[3]]])
    out = []
    for k, p in poligonlar.items():
        p = np.asarray(p, dtype=float)
        yol = Path(np.vstack([p, p[:1]]), closed=True)
        if yol.intersects_bbox(bb, filled=True):
            out.append(k)
    return out


def kutular_cakisiyor(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def cakisma_denetimi(poligonlar, kutular):
    """Etiket kutularının hiçbir hedef hücreyle (kendi hücresi dahil) ve birbiriyle çakışmadığını denetler.
    kutular: {etiket: (x0, y0, x1, y1)}. Döner: {"etiket_hucre": [(etiket, id)], "etiket_etiket": [(e1, e2)]} (boşsa sorun yok)."""
    eh = [(e, h) for e, k in kutular.items() for h in kutu_hucre_cakismasi(k, poligonlar)]
    anah = list(kutular)
    ee = [(anah[i], anah[j]) for i in range(len(anah)) for j in range(i + 1, len(anah))
          if kutular_cakisiyor(kutular[anah[i]], kutular[anah[j]])]
    return {"etiket_hucre": eh, "etiket_etiket": ee}


_ACILAR = [45, 135, -45, -135, 0, 90, 180, -90, 22, 68, 112, 158, -22, -68, -112, -158]


def kutu_yerlestir(istekler, poligonlar, engeller, sinir, adim=3.0, maks=1500.0):
    """Etiket kutularını hedef hücrelere değmeden, birbirine ve engellere değmeden yerleştirir (belirlenimci).
    istekler: [(etiket, (ax, ay), (genislik, yukseklik))] piksel; poligonlar: {id: (N,2)}; engeller: [kutu];
    sinir: kutu (etiket tamamen içinde kalmalı). Döner: {etiket: (cx, cy)}. Yer bulunamazsa RuntimeError."""
    yerlesen = {}
    kutular = []
    for et, (ax_, ay_), (w, h) in istekler:
        r = 0.0
        bulundu = None
        while r <= maks and bulundu is None:
            for aci in _ACILAR if r > 0 else [0]:
                cx = ax_ + r * math.cos(math.radians(aci))
                cy = ay_ + r * math.sin(math.radians(aci))
                k = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
                if k[0] < sinir[0] or k[1] < sinir[1] or k[2] > sinir[2] or k[3] > sinir[3]:
                    continue
                if kutu_hucre_cakismasi(k, poligonlar):
                    continue
                if any(kutular_cakisiyor(k, o) for o in kutular + list(engeller)):
                    continue
                bulundu = (cx, cy, k)
                break
            r += adim
        if bulundu is None:
            raise RuntimeError(f"etiket için çakışmasız yer bulunamadı: {et}")
        yerlesen[et] = bulundu[:2]
        kutular.append(bulundu[2])
    return yerlesen


def _olcek_cubugu(ax, kap):
    bati, guney, dogu, kuzey = kap
    genislik_km = (dogu - bati) * 111.32 * math.cos(math.radians((guney + kuzey) / 2))
    uz = max([u for u in (0.2, 0.5, 1, 2, 5, 10, 20) if u <= genislik_km * 0.3] or [0.2])
    dlng = uz / (111.32 * math.cos(math.radians((guney + kuzey) / 2)))
    x0 = bati + (dogu - bati) * 0.04
    y0 = guney + (kuzey - guney) * 0.04
    cizgi, = ax.plot([x0, x0 + dlng], [y0, y0], color="k", lw=3, solid_capstyle="butt", zorder=6)
    yazi = ax.text(x0 + dlng / 2, y0 + (kuzey - guney) * 0.015, f"{uz:g} km", ha="center", va="bottom", fontsize=8,
                   zorder=6, bbox=dict(boxstyle="round,pad=0.1", fc="white", alpha=0.8, lw=0))
    return [cizgi, yazi]


def _zemin_ciz(ax, zemin, kap, baslik):
    bati, guney, dogu, kuzey = kap
    idx = np.nonzero(harita._pencerede(zemin["merkez"], kap))[0]
    ax.add_collection(PolyCollection([zemin["poli"][i] for i in idx], facecolors=[zemin["renk"][i] for i in idx],
                                     edgecolors="none", linewidths=0, zorder=1))
    segler = [s for s in zemin["seg"] if bati <= s[0][0] <= dogu and guney <= s[0][1] <= kuzey]
    if segler:
        ax.add_collection(LineCollection(segler, colors="#1b1b1b", linewidths=0.9, zorder=2))
    harita._pencere_ayarla(ax, kap)
    ax.set_title(baslik, fontsize=9)
    ax.set_xticks([])
    ax.set_yticks([])
    return _olcek_cubugu(ax, kap)


def _hex_ciz(ax, h3s, renk):
    ax.add_collection(PolyCollection(harita._poligonlar(list(h3s)), facecolors=renk, edgecolors="k",
                                     linewidths=0.9, zorder=3))


def _poli_sozlugu(h3s):
    return {h: np.array([(ln, la) for la, ln in h3.cell_to_boundary(h)]) for h in h3s}


def _etiketle(fig, rec, renk, yazi_rengi, fontsize=9):
    """rec: ax, hex (h3 listesi), etiketler [(anahtar, (lng, lat), metin)], olcek (sanat nesneleri)."""
    ax = rec["ax"]
    r = fig.canvas.get_renderer()
    ax.apply_aspect()
    T = ax.transData
    poli_px = {h: T.transform(p) for h, p in _poli_sozlugu(rec["hex"]).items()}
    sinir = tuple(ax.get_window_extent(r).extents)
    engel = [tuple(o.get_window_extent(r).extents) for o in rec["olcek"]]
    pad = 0.18 * fontsize * fig.dpi / 72.0 + 2.0   # kutu dolgusu + çerçeve payı (piksel)
    metinler, istek = {}, []
    for anahtar, (ln, la), metin in rec["etiketler"]:
        t = ax.text(ln, la, metin, ha="center", va="center", fontsize=fontsize, fontweight="bold", color=yazi_rengi,
                    zorder=5, bbox=dict(boxstyle="round,pad=0.18", fc=renk, ec="k", lw=0.8))
        e = t.get_window_extent(r)
        metinler[anahtar] = t
        istek.append((anahtar, tuple(T.transform((ln, la))), (e.width + 2 * pad, e.height + 2 * pad)))
    yer = kutu_yerlestir(istek, poli_px, engel, sinir)
    ters = T.inverted()
    for anahtar, (ln, la), _ in rec["etiketler"]:
        cx, cy = ters.transform(yer[anahtar])
        metinler[anahtar].set_position((cx, cy))
        ax.plot([ln, cx], [la, cy], color="k", lw=0.8, zorder=4)
    rec["metinler"] = metinler


def _son_denetim(fig, kayitlar):
    """Çizilmiş etiket çerçevelerini (render sonrası gerçek ölçüler) hedef hücrelerle karşılaştırır."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    sorunlar = []
    for rec in kayitlar:
        T = rec["ax"].transData
        poli_px = {h: T.transform(p) for h, p in _poli_sozlugu(rec["hex"]).items()}
        kutular = {a: tuple(t.get_bbox_patch().get_window_extent(r).extents) for a, t in rec["metinler"].items()}
        d = cakisma_denetimi(poli_px, kutular)
        if d["etiket_hucre"] or d["etiket_etiket"]:
            sorunlar.append((rec["ad"], d))
    return sorunlar


def zemin_hazirla(df):
    """df: h3, lat, lng, adm2_pcode, ham_nufus. Gri zemin (log1p nüfus bileşeni), ilçe sınırı segmentleri."""
    h3s = list(df["h3"])
    deger = np.log1p(df["ham_nufus"].to_numpy(dtype=float))
    return {
        "merkez": harita._merkezler(h3s),
        "poli": harita._poligonlar(h3s),
        "renk": harita._arka_renkler(deger),
        "deger": deger,
        "seg": ilce_sinir_segmentleri(h3s, list(df["adm2_pcode"])),
    }


def satirlari_ciz(zemin, paneller, cikti_png, baslik, dipnot, hucre_boyu_in=3.9):
    """Her panel bir satır: soldaki genel görünüm + her küme (>=2 hücre, KUME_ESIK_M) için bir yakın plan.
    paneller: [(başlık, DataFrame(h3, lat, lng, etiket), dolgu rengi)]. Etiketler hiçbir hedef hücreyi örtmez
    (yerleştirme ve çizim sonrası bağımsız denetim; ihlalde RuntimeError). Döner: özet sözlük."""
    kume = [[g for g in kumele(h["lat"], h["lng"]) if len(g) >= 2] for _, h, _ in paneller]
    sut = 1 + max(len(k) for k in kume)
    sat = len(paneller)
    fig = plt.figure(figsize=(hucre_boyu_in * sut + 0.9, hucre_boyu_in * sat + 0.8), dpi=110)
    gs = fig.add_gridspec(sat, sut, left=0.01, right=1 - 0.9 / (hucre_boyu_in * sut + 0.9), top=1 - 0.7 / (hucre_boyu_in * sat + 0.8),
                          bottom=0.55 / (hucre_boyu_in * sat + 0.8), wspace=0.04, hspace=0.2)
    kayitlar, ozet = [], []
    for i, ((ad, h, renk), kumeler) in enumerate(zip(paneller, kume)):
        h = h.reset_index(drop=True)
        ax = fig.add_subplot(gs[i, 0])
        kap = pencere_hesapla(h["lat"], h["lng"])
        olcek = _zemin_ciz(ax, zemin, kap, ad)
        _hex_ciz(ax, h["h3"], renk)
        uyeler = {j for g in kumeler for j in g}
        etk = []
        for j in range(len(h)):
            if j not in uyeler:
                etk.append((h["etiket"][j], (h["lng"][j], h["lat"][j]), str(h["etiket"][j])))
        for ki, g in enumerate(kumeler, 1):
            kk = pencere_hesapla(h["lat"][g], h["lng"][g], min_yaricap_m=YAKIN_MIN_YARICAP_M, pay=1.5, ek_m=400.0)
            bati, guney, dogu, kuzey = kk
            ax.plot([bati, dogu, dogu, bati, bati], [guney, guney, kuzey, kuzey, guney], color="#1b1b1b", lw=1.2,
                    ls="--", zorder=3.5)
            etk.append((f"K{ki}", (h["lng"][g].mean(), h["lat"][g].mean()), f"K{ki}"))
        kayitlar.append({"ax": ax, "ad": f"{ad} / genel", "hex": list(h["h3"]), "etiketler": etk, "olcek": olcek})
        for ki, g in enumerate(kumeler, 1):
            kk = pencere_hesapla(h["lat"][g], h["lng"][g], min_yaricap_m=YAKIN_MIN_YARICAP_M, pay=1.5, ek_m=400.0)
            ax2 = fig.add_subplot(gs[i, ki])
            ic = harita._icinde(harita._merkezler(list(h["h3"])), kk)
            sec = [j for j in range(len(h)) if ic[j]]
            olcek2 = _zemin_ciz(ax2, zemin, kk, textwrap.fill(f"K{ki} (yakın plan), hücreler: {', '.join(str(h['etiket'][j]) for j in g)}", 34))
            _hex_ciz(ax2, [h["h3"][j] for j in sec], renk)
            kayitlar.append({"ax": ax2, "ad": f"{ad} / K{ki}", "hex": [h["h3"][j] for j in sec], "olcek": olcek2,
                             "etiketler": [(h["etiket"][j], (h["lng"][j], h["lat"][j]), str(h["etiket"][j])) for j in sec]})
        for k in range(1 + len(kumeler), sut):
            fig.add_subplot(gs[i, k]).axis("off")
        ozet.append({"panel": ad, "kume": [[str(h["etiket"][j]) for j in g] for g in kumeler]})
    cax = fig.add_axes([1 - 0.55 / (hucre_boyu_in * sut + 0.9), 0.3, 0.012, 0.4])
    fig.colorbar(plt.cm.ScalarMappable(norm=harita._arka_norm(zemin["deger"]), cmap=harita._gri_cmap()), cax=cax,
                 label="ham nüfus bileşeni (log ölçek; koyu = yüksek)")
    fig.suptitle(baslik, fontsize=12, y=0.995)
    fig.text(0.01, 0.004, dipnot, fontsize=8, ha="left", va="bottom")
    fig.canvas.draw()
    renk_of = {ad: (renk) for ad, _, renk in paneller}
    for rec in kayitlar:
        _etiketle(fig, rec, renk_of[rec["ad"].split(" / ")[0]], "black")
    sorun = _son_denetim(fig, kayitlar)
    if sorun:
        plt.close(fig)
        raise RuntimeError(f"etiket çakışması: {sorun}")
    harita._kaydet(fig, cikti_png)
    return {"ozet": ozet, "ax_sayisi": len(kayitlar), "etiket_sayisi": sum(len(r["etiketler"]) for r in kayitlar)}


def ilk10_haritasi(zemin, paneller, cikti_png, baslik):
    return satirlari_ciz(zemin, [(b, h, RENK_ILK) for b, h in paneller], cikti_png, baslik,
                         "Numara = o endeksteki sıra. K1, K2 = yakın plan paneli olan küme (kesikli çerçeve); kümedeki hücrelerin numaraları yakın planda. "
                         "Zemin: aday hücreler; beyaz = aday dışı. Koyu çizgi = ilçe sınırı (hücre atamasından türetildi). Her panelin ölçeği ayrı (ölçek çubuğu). Zemin görüntüsü yok.")


def ayrisma_haritasi(zemin, a, b, cikti_png, baslik):
    return satirlari_ciz(zemin, [("A: endeks yüksek, model düşük", a, RENK_A), ("B: model yüksek, endeks düşük", b, RENK_B)],
                         cikti_png, baslik,
                         "A1-A10 ve B1-B10 = tabloda aynı etiket. Mavi = A, turuncu = B. K1, K2 = yakın plan paneli olan küme (kesikli çerçeve). "
                         "Koyu çizgi = ilçe sınırı; beyaz = aday dışı. Her panelin ölçeği ayrı. Zemin görüntüsü yok.")


# ---------- Rapor ----------

def _satir_ilk10(i, r, ilceler, rakip=None, tur=""):
    ad = ilceler.get(r["adm2_pcode"], ("bilinmiyor",))[0]
    bil = ", ".join(f"{a} ({tr_sayi(v, 3)})" for a, v in en_etkili_bilesenler(r))
    aralik = f"{tr_sayi(r['sira_p5'], 0)}-{tr_sayi(r['sira_p95'], 0)}"
    rk = f" {rakip_metni(rakip, r['h3'], tur)} |" if tur.startswith("market_") else ""
    return (f"| {i} | {ad} | {r['lat']:.4f} / {r['lng']:.4f} | {aralik} | {bil} |{rk} {kapsam_uyarisi(r['adm2_pcode'], ilceler)} | "
            f"[uydu]({google_baglanti(r['lat'], r['lng'])}) |  |")


def rapor_yaz(sehir, ilk10, ayr, ilceler, n_aday, n_ikisi, n_hucre, png_ilk, png_ayr, kok=KOK, rakip=None, ilce_tr=False):
    """ilk10: {tür: DataFrame}; ayr: (A, B)."""
    L = []
    a = L.append
    a(f"# Kapı 5 görsel paketi: ilk 10 hücre ve iki skorun ayrıştığı hücreler ({sehir_basligi(sehir)})")
    a("")
    a("Durum: üretildi (bu dosya `tools/kapi5_gorsel.py` ile koddan üretilir; yeni skor ya da model hesabı yoktur, yalnızca hazır dosyalar okunmuştur).")
    a("")
    a("## Neye bakılacak")
    a("")
    a("Bu paket Kapı 5'teki \"ilk 10 hücrenin harita üzerinde mantığı\" ve \"iki skorun ayrıştığı hücreler\" maddeleri içindir. "
      "Her satırdaki uydu bağlantısını açıp hücre merkezine bakın. Gözle sorulacak sorular:")
    a("")
    a("- Orada gerçekten insan ve işyeri yoğunluğu var mı (konut, çarşı, ofis, cadde, istasyon çevresi)?")
    a("- Hücre deniz, mezarlık, orman, boş arazi, askeri alan, sanayi ya da depo alanı, havalimanı, hastane ya da üniversite kampüsü mü?")
    a("- Yanında bir istasyon, okul, hastane, iş merkezi ya da büyük bir cadde var mı? Hücrenin hemen yanında insan yoğunluğu var mı, ama hücrenin kendisi boş mu?")
    a("- Aynı bölge birden çok iş türünün ilk 10'unda görünüyor mu (aşağıdaki \"Ortak hücreler\" bölümü)?")
    a("")
    a("\"Kullanıcı notu\" sütunu boştur; kendi notunuzu yazın. Bu dosya hücrelerin doğru ya da yanlış olduğunu söylemez; yalnızca bakılacak yerleri verir.")
    a("")
    a("## Notlar (her okumada geçerli)")
    a("")
    a("- Endeks **göreli** bir \"ilgili insan yoğunluğu\" göstergesidir; ciro, satış ya da gerçek yaya sayısı değildir. Sıra aralığı (p5-p95) ağırlık oynatmaya göre sıranın hangi aralıkta kaldığını gösterir.")
    a("- Market için: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı. Market yerleşim modeli yalnızca-nüfustan ayırt edilemedi; market sıralaması endeksten gelir (karar 39).")
    a("- Yaya akışı testinde (`reports/geriye-test.md`) altı endeksin hiçbiri 0,4 eşiğini geçmedi.")
    a("- Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın (karar 29). Bu üç tür için yerleşim modeli kurulmadı (karar 35, 37, 40); iş türüne özgü ayrışma Faz 5'te sınanamadı.")
    a("- Kısmi kapsamlı ilçelerde (karar 17) tabloda \"kısmi kapsam\" uyarısı ilçenin kapsama oranıyla birlikte yazılır.")
    a(f"- Aday hücre sayısı {tr_sayi(n_hucre)}; yalnızca ilin ilçelerine düşen hücreler (karar 16).")
    a("- Bileşen sütunu: `katki_*` değerlerinin en büyük üçü (bileşen adı ve `katki_*` değeri; ham dosyadaki adlarla, aksansız).")
    a("")
    a("## Haritalar")
    a("")
    a(f"- İlk 10 hücre, altı satır (her satır bir endeks): `{png_ilk}`")
    a(f"- İki skorun ayrıştığı hücreler, A ve B satırı: `{png_ayr}`")
    a("- Her satırın solundaki genel görünümde yakın duran hücreler (aralarında en çok 2,5 km, zincirleme) kesikli çerçeveli bir küme olarak K1, K2... diye işaretlenir; kümedeki her hücre sağdaki yakın plan panelinde numarasıyla görünür. Tek kalan hücreler genel görünümde numarasıyla gösterilir. Etiket kutuları hiçbir hedef hücreyi örtmez; kod bunu hem yerleştirirken hem çizimden sonra denetler.")
    a("- Zemin: aday hücrelerde ham nüfus bileşeninin gri tonu (log ölçek); OSM karosu ya da OSM verisi kullanılmadı (karar 9). Ölçek her panelde ayrıdır.")
    a("")
    a("## Özet: ilçe dağılımı")
    a("")
    a("| Endeks | İlk 10'un ilçe dağılımı |")
    a("|---|---|")
    for k, df in ilk10.items():
        sayim = df["adm2_pcode"].map(lambda p: ilceler.get(p, ("bilinmiyor",))[0]).value_counts()
        sayim = sayim.sort_values(ascending=False, kind="mergesort")
        a(f"| {TUR_ADLARI.get(k, k)} | " + ", ".join(f"{ad} {v}" for ad, v in sorted(sayim.items(), key=lambda t: (-t[1], t[0]))) + " |")
    a("")
    a("## Ortak hücreler (aynı hücrenin kaç endekste ilk 10'a girdiği)")
    a("")
    tum = pd.concat([df.assign(tur=k) for k, df in ilk10.items()])
    g = tum.groupby("h3").agg(n=("tur", "size"), tur=("tur", lambda s: ", ".join(TUR_ADLARI.get(x, x) for x in s)),
                              lat=("lat", "first"), lng=("lng", "first"), adm2_pcode=("adm2_pcode", "first")).reset_index()
    dag = g["n"].value_counts().sort_index()
    a(f"Altı listede toplam {tr_sayi(len(tum))} giriş, {tr_sayi(len(g))} ayrı hücre. Hücre başına giriş sayısı: " +
      ", ".join(f"{int(k)} endekste: {int(v)} hücre" for k, v in dag.items()) + ".")
    a("")
    cok = g[g["n"] >= 2].sort_values(["n", "h3"], ascending=[False, True], kind="mergesort")
    if len(cok):
        a("| Hücre merkezi (enlem / boylam) | İlçe | Kaç endekste | Hangi endekslerde |")
        a("|---|---|---|---|")
        for r in cok.itertuples():
            a(f"| {r.lat:.4f} / {r.lng:.4f} | {ilceler.get(r.adm2_pcode, ('bilinmiyor',))[0]} | {r.n} | {r.tur} |")
        a("")
    baslik_tablo = ("| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |\n"
                    "|---|---|---|---|---|---|---|---|")
    a("## Her endeks için ilk 10")
    a("")
    baslik_market = baslik_tablo.replace("| Kısmi kapsam uyarısı |", "| Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı |").replace("|---|---|---|---|---|---|---|---|", "|---|---|---|---|---|---|---|---|---|")
    for k, df in ilk10.items():
        a(f"### {TUR_ADLARI.get(k, k)}")
        a("")
        a(baslik_market if k.startswith("market_") else baslik_tablo)
        for i, (_, r) in enumerate(df.iterrows(), 1):
            a(_satir_ilk10(i, r, ilceler, rakip, k))
        a("")
        if k.startswith("market_"):
            a("Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_" + k[len("market_"):] + "` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.")
            a("")
    A, B = ayr
    a("## İki skorun ayrıştığı hücreler (yalnızca market)")
    a("")
    a("Yalnızca market için yerleşim modeli vardır; diğer üç iş türü için bu bölüm yoktur (karar 35, 37, 40). "
      "Endeks olarak her üç market biçimi ayrı alınmadı; **mahalle market** endeksi dosyası kullanıldı. "
      "Karşılaştırılan iki skor: endeks (mahalle market) ve yerleşim modelinin ana skoru (`skor_ana`).")
    a("")
    a("Seçim kuralı (sonuca bakmadan sabit): "
      f"{tr_sayi(n_hucre)} aday hücrede endeks ve `skor_ana` için ortalama-sıra yüzdeliği (0-100, yüksek = iyi) hesaplanır; "
      "fark = endeks yüzdeliği - skor yüzdeliği. Yalnızca iki yüzdelikten en az biri 90'dan büyük olan hücreler (ilk %10) "
      f"arasından seçilir (bu hücre sayısı: {tr_sayi(n_aday)}; ikisinde de ilk %10'da olan: {tr_sayi(n_ikisi)}). "
      "A grubu: fark en büyük 10 hücre (endeks yüksek, model düşük). B grubu: fark en küçük (en negatif) 10 hücre (model yüksek, endeks düşük). Eşitlikte h3 metni artan sıra.")
    a("")
    a("Not: yerleşim modeli yalnızca-nüfustan ayırt edilemedi; sıralama endeksten gelir (karar 39). "
      "Ayrışan hücrelere bakmak, iki skorun neyi farklı gördüğünü anlamak içindir; hangisinin doğru olduğunu göstermez. "
      "Endeks göreli bir göstergedir; ciro değildir. Kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.")
    a("")
    bt = ("| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, mahalle market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |\n"
          "|---|---|---|---|---|---|---|---|---|---|---|---|")
    for ad, df, ek in (("A", A, "Endeks yüksek, model düşük"), ("B", B, "Model yüksek, endeks düşük")):
        a(f"### {ad}: {ek}")
        a("")
        a(bt)
        for i, (_, r) in enumerate(df.iterrows(), 1):
            il = ilceler.get(r["adm2_pcode"], ("bilinmiyor",))[0]
            bil = ", ".join(f"{x} ({tr_sayi(v, 3)})" for x, v in en_etkili_bilesenler(r))
            a(f"| {ad}{i} | {il} | {r['lat']:.4f} / {r['lng']:.4f} | {tr_sayi(r['y_endeks'], 1)} | {tr_sayi(r['y_skor'], 1)} | "
              f"{tr_sayi(r['fark'], 1)} | {tr_sayi(r['sira'])} ({tr_sayi(r['sira_p5'])}-{tr_sayi(r['sira_p95'])}) | {bil} | "
              f"{rakip_metni(rakip, r['h3'], AYRISMA_ENDEKS)} | "
              f"{kapsam_uyarisi(r['adm2_pcode'], ilceler)} | [uydu]({google_baglanti(r['lat'], r['lng'])}) |  |")
        a("")
    a("Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_mahalle_market` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.")
    a("")
    a("## Üretim")
    a("")
    a(f"`python tools/kapi5_gorsel.py --sehir {sehir}`. Girdi: `features/endeks_{sehir}_*.parquet`, `features/yerlesim_{sehir}_market.parquet` (`skor_ana`), "
      f"`data/islenmis/ilce_kapsam_{sehir}.csv` (kapsam durumu ve oranı). Hücre-ilçe eşlemesi için endeks dosyalarındaki `adm2_pcode` kullanıldı. "
      f"Rakip sayısı: `features/h3_ozellikler_{sehir}.parquet`. "
      + ("İlçe adları: Türkçe yazım, `tools/endeks_calistir.py` `ilce_adlari` işlevinin okuduğu sınır dosyasından (`adm2_name1`)."
         if ilce_tr else "İlçe adları: sınır dosyası okunamadığı için aksansız yazımla (`ilce_kapsam` csv)."))
    a("")
    yol = kok / "reports" / f"kapi5-ilk10-{sehir}.md"
    yol.write_text("\n".join(L), encoding="utf-8")
    return yol


def calistir(sehir, kok=KOK):
    turler = tur_anahtarlari(sehir, kok)
    if not turler:
        raise SystemExit(f"endeks dosyası yok: {sehir}")
    ilceler, ilce_tr = ilce_tablosu(sehir, kok)
    rakip = rakip_sutunu(sehir, kok)
    ilk10, tum = {}, {}
    for k, yol in turler:
        df = pd.read_parquet(yol)
        if df["h3"].duplicated().any():
            raise ValueError(f"{k}: h3 tekil değil")
        tum[k] = df
        ilk10[k] = ilk_n(df)
    mahalle = AYRISMA_ENDEKS if AYRISMA_ENDEKS in tum else next(iter(tum))
    taban = tum[mahalle]
    # varlık denetimi: hücre-ilçe dosyası okunabilir olmalı (zemin kaynağı endeks dosyalarıdır)
    pd.read_parquet(kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet", columns=["h3"])
    zemin = zemin_hazirla(taban)
    paneller = []
    for k, df in ilk10.items():
        h = df[["h3", "lat", "lng"]].copy()
        h["etiket"] = [str(i) for i in range(1, len(h) + 1)]
        paneller.append((TUR_ADLARI.get(k, k), h))
    cikti = kok / "reports"
    png_ilk = cikti / f"kapi5-ilk10-{sehir}.png"
    png_ayr = cikti / f"kapi5-ayrisma-{sehir}.png"
    ozet_ilk = ilk10_haritasi(zemin, paneller, png_ilk, f"Her endeksin ilk 10 hücresi ({sehir_basligi(sehir)}); göreli endeks, ciro değil")
    sk = pd.read_parquet(kok / "features" / f"yerlesim_{sehir}_market.parquet", columns=["h3", "skor_ana"])
    A, B, n_aday, n_ikisi = ayrisma_sec(taban, sk)
    for df, p in ((A, "A"), (B, "B")):
        df["etiket"] = [f"{p}{i}" for i in range(1, len(df) + 1)]
    ozet_ayr = ayrisma_haritasi(zemin, A, B, png_ayr, f"İki skorun ayrıştığı hücreler: endeks (mahalle market) ve yerleşim modeli ({sehir_basligi(sehir)})")
    rapor = rapor_yaz(sehir, ilk10, (A, B), ilceler, n_aday, n_ikisi, len(taban),
                      f"reports/{png_ilk.name}", f"reports/{png_ayr.name}", kok, rakip=rakip, ilce_tr=ilce_tr)
    return {"rapor": rapor, "ilk10": ilk10, "A": A, "B": B, "n_aday": n_aday, "n_ikisi": n_ikisi,
            "png": [png_ilk, png_ayr], "ilceler": ilceler, "harita_ozet": (ozet_ilk, ozet_ayr)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sehir", required=True)
    s = ap.parse_args()
    r = calistir(s.sehir)
    print("rapor:", r["rapor"].name, "| png:", ", ".join(p.name for p in r["png"]))
    print("aday (ilk %10 en az birinde):", r["n_aday"], "| ikisinde de:", r["n_ikisi"])
    for o in r["harita_ozet"]:
        print("panel/küme:", [(x["panel"], x["kume"]) for x in o["ozet"]], "| eksen:", o["ax_sayisi"], "| etiket:", o["etiket_sayisi"])


if __name__ == "__main__":
    main()
