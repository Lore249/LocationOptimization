"""İlgili-insan endeksi (Faz 5, Adım 5.3b): saf fonksiyonlar. Çıktı göreli endekstir (0-100, aday içi yüzdelik);
ciro, satış veya gerçek yaya sayısı DEĞİLDİR. Ağırlıklar profilden okunur (onaylı/geçici onaylı), burada değiştirilmez.
Şehir/dosya yolları çalıştırıcıdadır (tools/endeks_calistir.py)."""
import json
import pathlib
import re

import numpy as np

from siralama import ilk_k_ortusme, spearman, yuzdelik_sira
from skor import agirlik_oynat, agirlikli_toplam, ayirt_edilemez_bayrak, sira_min

KABUL_DURUM = ("onayli", "gecici_onay")
ISARETLER = ("+", "-", "kumelesme")
YUZDELIKLER = (50, 75, 90, 95)
_ILK_AD = re.compile(r"^\s*([A-Za-z0-9_<>]+)")
_FORMATLAR = re.compile(r"formatlar\s+([a-z0-9_,\s]+)")


class EndeksHatasi(ValueError):
    """Profil durumu/ağırlığı/işareti geçersiz veya sütun çözülemedi."""


# ---------------- profil ----------------
def profil_oku(yol):
    """Profili okur; durum onayli/gecici_onay değilse, ağırlık toplamı 1 değilse veya işaret geçersizse hata."""
    p = json.loads(pathlib.Path(yol).read_text(encoding="utf-8"))
    if p.get("durum") not in KABUL_DURUM:
        raise EndeksHatasi(f"{p.get('is_turu')}: profil durum {p.get('durum')!r}; yalnızca {KABUL_DURUM} kabul edilir")
    agirlik_denetle([b["agirlik"] for b in p["bilesenler"]], p.get("is_turu"))
    for b in p["bilesenler"]:
        if b.get("isaret") not in ISARETLER:
            raise EndeksHatasi(f"{p.get('is_turu')}/{b.get('ad')}: işaret {b.get('isaret')!r} geçersiz {ISARETLER}")
    return p


def agirlik_denetle(w, ad=""):
    w = np.asarray(w, dtype=float)
    if (w < 0).any() or not np.isclose(w.sum(), 1.0, atol=1e-9):
        raise EndeksHatasi(f"{ad}: ağırlık toplamı 1 olmalı (negatif olmamalı), gelen {w.sum():.12g}")
    return w


def profil_formatlari(profil):
    """Profildeki <format> bileşeninin tanımındaki 'formatlar a, b, c' listesi; yoksa [None]."""
    for b in profil["bilesenler"]:
        if "<format>" in b["tanim"]:
            m = _FORMATLAR.search(b["tanim"])
            if not m:
                raise EndeksHatasi(f"{profil['is_turu']}/{b['ad']}: <format> var ama 'formatlar ...' listesi yok")
            f = [x.strip() for x in m.group(1).split(",") if x.strip()]
            if not f:
                raise EndeksHatasi(f"{profil['is_turu']}/{b['ad']}: format listesi boş")
            return f
    return [None]


def sutun_coz(bilesen, is_turu, mevcut, fmt=None, kat_mevcut=None):
    """Bileşen -> (sütun, tür). mevcut: tanımın ilk simgesi (ör. nufus_10dk, rakip_10dk_<format>) h3_ozellikler'de;
    uretilecek: kat10_<is_turu>_<ad> kategori tablosunda. Sütun yoksa hata."""
    vd = bilesen["veri_durumu"]
    if vd == "mevcut":
        m = _ILK_AD.match(bilesen["tanim"])
        if not m:
            raise EndeksHatasi(f"{is_turu}/{bilesen['ad']}: tanımdan sütun adı okunamadı: {bilesen['tanim']!r}")
        s = m.group(1)
        if "<format>" in s:
            if fmt is None:
                raise EndeksHatasi(f"{is_turu}/{bilesen['ad']}: format gerekli (sütun {s})")
            s = s.replace("<format>", fmt)
        if s not in mevcut:
            raise EndeksHatasi(f"{is_turu}/{bilesen['ad']}: sütun yok: {s}")
        return s, "mevcut"
    if vd == "uretilecek":
        s = f"kat10_{is_turu}_{bilesen['ad']}"
        if kat_mevcut is None or s not in kat_mevcut:
            raise EndeksHatasi(f"{is_turu}/{bilesen['ad']}: kategori sütunu yok: {s}")
        return s, "uretilecek"
    raise EndeksHatasi(f"{is_turu}/{bilesen['ad']}: veri_durumu {vd!r} tanımsız")


# ---------------- bileşen normalizasyonu ----------------
def kumelesme_donusum(x, T):
    """Eşikte tepe yapan doğrusal dönüşüm: g(x) = x (x <= T), 2T - x (x > T)."""
    x = np.asarray(x, dtype=float)
    return np.where(x <= T, x, 2.0 * T - x)


def t_adaylari(x, yuzdelikler=YUZDELIKLER):
    """Aday hücrelerdeki sayımın verilen yüzdeliklerinden eşik adayları {yüzdelik: değer} (doğrusal aradeğer)."""
    x = np.asarray(x, dtype=float)
    return {int(q): float(np.percentile(x, q)) for q in yuzdelikler}


def bilesen_normalize_isaretli(x, isaret, T=None):
    """+ yüzdelik; - 1 - yüzdelik; kumelesme: g(x;T) sonra yüzdelik. Yüzdelik tools/siralama.yuzdelik_sira."""
    if isaret == "+":
        return yuzdelik_sira(x)
    if isaret == "-":
        return 1.0 - yuzdelik_sira(x)
    if isaret == "kumelesme":
        if T is None:
            raise EndeksHatasi("kumelesme için eşik T gerekli")
        return yuzdelik_sira(kumelesme_donusum(x, T))
    raise EndeksHatasi(f"işaret geçersiz: {isaret!r}")


def bilesen_matrisi(ham, isaretler, T=None):
    """ham: (n, k) ham sütunlar; isaretler: k işaret; T: kumelesme bileşenleri için eşik (tek eşik)."""
    ham = np.asarray(ham, dtype=float)
    return np.column_stack([bilesen_normalize_isaretli(ham[:, j], s, T) for j, s in enumerate(isaretler)])


# ---------------- kümeleşme formu: profilden okunur (karar 28) ----------------
# Profil değeri -> form kodu (kumelesme_form fonksiyonu). A_tepe yalnızca karşılaştırma/eski davranış içindir (karar 28 A'yı seçmedi).
PROFIL_FORMLARI = {"A_tepe": "A", "C_plato": "C", "D_log1p": "D"}
PROFIL_TUR = {"A_tepe": "kumelesme_tepe", "C_plato": "kumelesme_plato", "D_log1p": "kumelesme_log1p"}  # rakip_kumelesme.tur
_ESIK_POZITIF = re.compile(r"^\s*sayımı\s*>\s*0\s+olan\s+aday\s+hücrelerde\s+(\d{1,2})\.\s*yüzdelik\s*$")
_ESIK_ADAY = re.compile(r"^\s*aday\s+hücrelerde\s+(\d{1,2})\.\s*yüzdelik\s*$")


def kumelesme_ayari(profil):
    """Profildeki kümeleşme bileşeninin formu: (bileşen indeksi, ayar sözlüğü) veya kümeleşme bileşeni yoksa (None, None).
    Ayar: {'form': profil adı, 'kod': A/C/D, 'T_kaynagi': 'pozitif'|'aday'|None, 'yuzdelik': q|None, 'esik_tanimi': metin|None}.
    kumelesme_form alanı yoksa, bilinmiyorsa veya esik_tanimi formla uyumsuzsa EndeksHatasi (varsayılan form ATANMAZ)."""
    ad = profil.get("is_turu")
    idx = [j for j, b in enumerate(profil["bilesenler"]) if b.get("isaret") == "kumelesme"]
    if not idx:
        return None, None
    if len(idx) > 1:
        raise EndeksHatasi(f"{ad}: birden çok kümeleşme bileşeni; form ve eşik tek bileşen için tanımlıdır")
    j = idx[0]
    b = profil["bilesenler"][j]
    form = b.get("kumelesme_form")
    if form is None:
        raise EndeksHatasi(f"{ad}/{b['ad']}: kümeleşme bileşeninde 'kumelesme_form' alanı yok (karar 28); varsayılan form atanmaz")
    if form not in PROFIL_FORMLARI:
        raise EndeksHatasi(f"{ad}/{b['ad']}: kumelesme_form {form!r} bilinmiyor {tuple(PROFIL_FORMLARI)}")
    rk = profil.get("rakip_kumelesme") or {}
    if "kumelesme_form" in rk and rk["kumelesme_form"] != form:
        raise EndeksHatasi(f"{ad}: bileşen formu {form!r} ile rakip_kumelesme formu {rk['kumelesme_form']!r} çelişiyor")
    if "tur" in rk and rk["tur"] != PROFIL_TUR[form]:
        raise EndeksHatasi(f"{ad}: rakip_kumelesme.tur {rk['tur']!r} {form!r} formuyla uyumsuz (beklenen {PROFIL_TUR[form]!r})")
    tanim = b.get("esik_tanimi")
    kod = PROFIL_FORMLARI[form]
    if kod == "D":
        if tanim is not None:
            raise EndeksHatasi(f"{ad}/{b['ad']}: {form} formu eşik kullanmaz; esik_tanimi null olmalı, gelen {tanim!r}")
        return j, {"form": form, "kod": kod, "T_kaynagi": None, "yuzdelik": None, "esik_tanimi": None}
    if not tanim:
        raise EndeksHatasi(f"{ad}/{b['ad']}: {form} formu için 'esik_tanimi' gerekli")
    for desen, kaynak in ((_ESIK_POZITIF, "pozitif"), (_ESIK_ADAY, "aday")):
        m = desen.match(tanim)
        if m:
            if kod == "C" and kaynak != "pozitif":
                raise EndeksHatasi(f"{ad}/{b['ad']}: C_plato eşiği 'sayımı > 0 olan aday hücrelerde q. yüzdelik' olmalı, gelen {tanim!r}")
            return j, {"form": form, "kod": kod, "T_kaynagi": kaynak, "yuzdelik": int(m.group(1)), "esik_tanimi": tanim}
    raise EndeksHatasi(f"{ad}/{b['ad']}: esik_tanimi çözülemedi: {tanim!r}")


def kumelesme_esik(x, ayar, yuzdelik=None):
    """Ayara göre T (D formunda None). yuzdelik verilirse profildeki yüzdelik yerine o kullanılır (yalnızca duyarlılık için)."""
    if ayar["T_kaynagi"] is None:
        return None
    q = ayar["yuzdelik"] if yuzdelik is None else yuzdelik
    x = np.asarray(x, dtype=float)
    if ayar["T_kaynagi"] == "pozitif":
        return t_pozitif(x, q)
    return float(np.percentile(x, q))


def bilesen_matrisi_formlu(ham, isaretler, kj=None, ayar=None, T=None):
    """bilesen_matrisi ile aynı; kümeleşme sütunu (kj) profil formuyla dönüştürülür: yüzdelik(kumelesme_form(x, kod, T))."""
    ham = np.asarray(ham, dtype=float)
    cols = []
    for j, s in enumerate(isaretler):
        if s == "kumelesme":
            if j != kj or ayar is None:
                raise EndeksHatasi("kümeleşme bileşeni için form ayarı gerekli")
            cols.append(yuzdelik_sira(kumelesme_form(ham[:, j], ayar["kod"], T)))
        else:
            cols.append(bilesen_normalize_isaretli(ham[:, j], s))
    return np.column_stack(cols)


# ---------------- endeks ----------------
def endeks_hesapla(B, w):
    """(ham ağırlıklı toplam, endeks 0-100, sıra). endeks = 100 x yuzdelik(ham); sıra 1 = en yüksek."""
    B = np.asarray(B, dtype=float)
    w = np.asarray(w, dtype=float)
    if B.shape[1] != len(w):
        raise EndeksHatasi(f"boyut uyumsuz: B {B.shape}, w {len(w)}")
    agirlik_denetle(w, "endeks_hesapla")
    ham = agirlikli_toplam(B, w)
    return ham, 100.0 * yuzdelik_sira(ham), sira_min(ham)


def sira_araligi(B, w, n, seed, alt, ust, k=20):
    """Ağırlık oynatma (agirlik_oynat): her hücre için sıra p5/p50/p95, p_ilk10, p_ilk20, ayırt edilemez bayrağı."""
    B = np.asarray(B, dtype=float)
    ham = agirlikli_toplam(B, w)
    sira = sira_min(ham)
    W = agirlik_oynat(w, n, seed, alt, ust)
    R = np.empty((B.shape[0], n), dtype=np.int32)
    for t in range(n):
        R[:, t] = sira_min(agirlikli_toplam(B, W[t]))
    p5, p50, p95 = (np.percentile(R, q, axis=1) for q in (5, 50, 95))
    return {"sira": sira, "p5": p5, "p50": p50, "p95": p95,
            "p_ilk10": (R <= 10).mean(axis=1), "p_ilk20": (R <= 20).mean(axis=1),
            "ayirt_edilemez": ayirt_edilemez_bayrak(sira, p5, p95, k)}


def duyarlilik_genis(B, w, ham, n, seed, alt, ust, k=20):
    """Geniş ağırlık oynatma: her denemede ana ham skorla Spearman ve ilk-k örtüşmesi."""
    W = agirlik_oynat(w, n, seed, alt, ust)
    sp = np.empty(n)
    ot = np.empty(n)
    for t in range(n):
        s = agirlikli_toplam(B, W[t])
        sp[t] = spearman(ham, s)
        ot[t] = ilk_k_ortusme(ham, s, k)
    return {"spearman": sp, "ortusme": ot}


def bilesen_cikar(B, w, ham, k=20):
    """Her bileşen tek tek çıkarılıp kalan ağırlıklar 1'e normalize; ana ham skorla Spearman ve ilk-k örtüşmesi."""
    w = np.asarray(w, dtype=float)
    sonuc = []
    for j in range(len(w)):
        if w[j] >= 1.0:
            raise EndeksHatasi("tek bileşenli profilde bileşen çıkarılamaz")
        w2 = w.copy()
        w2[j] = 0.0
        w2 /= w2.sum()
        s = agirlikli_toplam(B, w2)
        sonuc.append({"indeks": j, "kalan_agirlik_toplami": float(w2.sum()),
                      "spearman": spearman(ham, s), "ortusme": ilk_k_ortusme(ham, s, k)})
    return sonuc


def spearman_matrisi(X):
    """Sütunlar arası Spearman matrisi (sabit sütunda NaN)."""
    X = np.asarray(X, dtype=float)
    k = X.shape[1]
    M = np.eye(k)
    for i in range(k):
        for j in range(i + 1, k):
            M[i, j] = M[j, i] = spearman(X[:, i], X[:, j])
    return M


def yuksek_ciftler(M, adlar, esik=0.9):
    """|Spearman| > esik olan çiftler."""
    out = []
    for i in range(len(adlar)):
        for j in range(i + 1, len(adlar)):
            if np.isfinite(M[i, j]) and abs(M[i, j]) > esik:
                out.append({"a": adlar[i], "b": adlar[j], "spearman": float(M[i, j])})
    return out


def en_buyuk_katkilar(katki, adlar, n=3, ondalik=2):
    """Her satır için en büyük n katkı: 'ad değer; ad değer'."""
    katki = np.asarray(katki, dtype=float)
    out = []
    for satir in katki:
        idx = np.argsort(-satir, kind="stable")[:n]
        out.append("; ".join(f"{adlar[i]} {satir[i]:.{ondalik}f}" for i in idx))
    return out


def yogunlasma(ham, k=20):
    """Ham ağırlıklı toplamın dağılım ölçüsü (yorumsuz): p5/p50/p95, p95-p5, ilk-k aralığı, k. ve 10k. sıra farkı."""
    ham = np.asarray(ham, dtype=float)
    s = np.sort(ham)[::-1]
    p5, p50, p95 = (float(np.percentile(ham, q)) for q in (5, 50, 95))
    return {"min": float(s[-1]), "p5": p5, "p50": p50, "p95": p95, "maks": float(s[0]),
            "p95_p5_aralik": p95 - p5, "ilk_k_aralik": float(s[0] - s[k - 1]),
            "sira_k_ile_10k_fark": float(s[k - 1] - s[min(10 * k, len(s)) - 1]),
            "ilk_k_aralik_orani": float((s[0] - s[k - 1]) / (p95 - p5)) if p95 > p5 else float("nan")}


# ---------------- kümeleşme tanısı ve alternatif formlar (yalnızca karşılaştırma; seçim kullanıcıya aittir) ----------------
FORMLAR = ("A", "B", "C", "D")


def t_pozitif(x, q=75):
    """T adayı: yalnızca sayımı > 0 olan hücrelerde q. yüzdelik (hiç pozitif yoksa hata)."""
    x = np.asarray(x, dtype=float)
    poz = x[x > 0]
    if len(poz) == 0:
        raise EndeksHatasi("pozitif sayımlı hücre yok; T tanımlanamaz")
    return float(np.percentile(poz, q))


def kumelesme_form(x, form, T=None):
    """Form dönüşümü (yüzdelikten önce). A ve B: eşikte tepe (A: T aday p75; B: T pozitif sayımlarda p75; fark yalnızca T'dedir);
    C: plato min(x, T); D: log(1 + x) (T kullanılmaz)."""
    x = np.asarray(x, dtype=float)
    if form in ("A", "B"):
        if T is None:
            raise EndeksHatasi("A/B formu için T gerekli")
        return kumelesme_donusum(x, T)
    if form == "C":
        if T is None:
            raise EndeksHatasi("C formu için T gerekli")
        return np.minimum(x, T)
    if form == "D":
        return np.log1p(x)
    raise EndeksHatasi(f"form geçersiz: {form!r} {FORMLAR}")


def en_yogun_yuzde_siralari(x, sira, oran=0.01):
    """Sayımı en yüksek ceil(oran x n) hücre (bağlarda indeks sırası): (sıra ortancası, en iyi sıra, hücre sayısı)."""
    x = np.asarray(x, dtype=float)
    sira = np.asarray(sira)
    m = int(np.ceil(oran * len(x)))
    idx = np.argsort(-x, kind="stable")[:m]
    return float(np.median(sira[idx])), int(sira[idx].min()), m


def sayim_normalize_tablosu(x, b, sayimlar):
    """Sayım değeri -> (hücre sayısı, normalize bileşen değeri). Aynı sayımda normalize değer tek olmalı (monoton dönüşüm);
    olmayan sayım için hücre sayısı 0 ve değer None."""
    x = np.asarray(x, dtype=float)
    b = np.asarray(b, dtype=float)
    out = []
    for v in sayimlar:
        m = x == v
        n = int(m.sum())
        out.append({"sayim": float(v), "hucre": n, "normalize": float(b[m][0]) if n else None})
    return out
