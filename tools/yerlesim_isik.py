"""Faz 5 Adım 5.4b ek incelemesi: gece ışığı (`isik`) katsayısının işareti (görev: tasks/faz5-yerlesim-b-isik.md, karar 39).

KEŞİFSEL, SONUÇTAN SONRA yapılan bir incelemedir; ana model, skorlar, eşik kararları, endeks, ağırlıklar ve profil işaretleri değişmez.
Analizler çalıştırılmadan önce görev dosyasında sabitlenmiştir (7 analiz). Bu modül SAF hesap içerir (dosya yolları yerlesim_calistir.py'dedir).
Her model: lojistik regresyon, C = 1, L2; `log1p` + standartlaştırma (5.4b ile aynı dönüşüm; analiz 5'te yalnızca `isik` için log yok).
Katsayılar standartlaştırılmış özellik başınadır. Bootstrap: aday hücrelerin tamamı üzerinde blok bootstrap (çözünürlük 6 bloklar), %95 aralık.
Bu modüldeki hiçbir sonuç tahmin ya da neden açıklaması değildir; tanımlayıcıdır."""
import hashlib

import numpy as np

import dogrulama as dg
import yerlesim as ym

ISIK, NUFUS, POI = "isik", "nufus", "poi"
C_DEGERI = 1.0
GRUP_SAYISI = 10
TOL_SIKI = 1e-10     # düzeltme 1: katsayıların çözücü toleransına duyarlılığı (tüm veri, sıkı tolerans)
# Sabit analiz listesi (görev dosyası, "Yapılacaklar" 1-5). (anahtar, açıklama, özellikler, log uygulanmayan özellikler)
MODELLER = (
    ("1_tek", "Tek değişkenli: yalnızca `isik`", (ISIK,), ()),
    ("2_nufus", "Nüfus kontrollü: `isik` + `nufus`", (ISIK, NUFUS), ()),
    ("3_poi", "POI kontrollü: `isik` + düzeltilmiş `poi`", (ISIK, POI), ()),
    ("4_tam", "Tam: `isik` + `nufus` + `poi`", (ISIK, NUFUS, POI), ()),
    ("5a_tek_logsuz", "Tek değişkenli, `isik` log dönüşümsüz (yalnızca standartlaştırılmış)", (ISIK,), (ISIK,)),
    ("5b_nufus_logsuz", "Nüfus kontrollü, `isik` log dönüşümsüz (`nufus` log1p'li kalır)", (ISIK, NUFUS), (ISIK,)),
)


def _matris(deger, adlar, logsuz):
    """(n, p) matris: log1p (logsuz listesindekiler hariç). Negatif değer hata."""
    sut = []
    for a in adlar:
        v = np.asarray(deger[a], dtype=float)
        if np.isnan(v).any() or (v < 0).any():
            raise ym.YerlesimHatasi(f"{a}: NaN ya da negatif değer")
        sut.append(v if a in logsuz else np.log1p(v))
    return np.column_stack(sut)


def katsayi_uydur(X, y, C=C_DEGERI, tol=None):
    """Standartlaştırılmış (ortalama 0, ss 1; sklearn StandardScaler ile aynı: ddof=0, sabit sütunda ölçek 1) sütunlarla L2 lojistik regresyon
    katsayıları. Standartlaştırma yalnızca verilen (eğitim) verisinden öğrenilir. tol: çözücü toleransı (None = scikit-learn varsayılanı)."""
    from sklearn.linear_model import LogisticRegression
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd = np.where(sd == 0, 1.0, sd)
    ek = {} if tol is None else {"tol": float(tol)}
    lr = LogisticRegression(C=float(C), max_iter=2000, random_state=ym.SEED_MODEL, **ek).fit((X - mu) / sd, np.asarray(y).astype(int))
    return lr.coef_[0]


def _ozet(dizi):
    """Bootstrap dizisinden ortalama ve %95 aralık (NaN atılır)."""
    a = dg.aralik_ozeti(dizi)
    return {"ortalama": a["ortalama"], "p2_5": a["p2_5"], "p97_5": a["p97_5"], "n": a["n"]}


def grup_ayir(nufus, n_grup=GRUP_SAYISI):
    """Nüfusa göre eşit büyüklükte (en fazla 1 hücre farkla) gruplar: nüfus sırası, eşitlikte hücre dizini sırası. Döner (grup numarası dizisi 0..n_grup-1)."""
    nufus = np.asarray(nufus, dtype=float)
    sira = np.lexsort((np.arange(len(nufus)), nufus))
    grup = np.empty(len(nufus), dtype=int)
    for g, ix in enumerate(np.array_split(sira, n_grup)):
        grup[ix] = g
    return grup


def grup_tablosu(y, isik, nufus, n_grup=GRUP_SAYISI):
    """Analiz 6: nüfus gruplarında grup içi pozitif oranı ve `isik`'in grup içi AUC'si (AUC < 0,5 = ters yön). Grup başına hücre ve pozitif sayısı.
    Sınır nüfus değeri iki gruba bölündüyse (eşit nüfuslu hücreler) `sinir_bolundu` işaretlenir."""
    y = np.asarray(y).astype(int)
    isik = np.asarray(isik, dtype=float)
    nufus = np.asarray(nufus, dtype=float)
    grup = grup_ayir(nufus, n_grup)
    out = []
    for g in range(n_grup):
        m = grup == g
        yg = y[m]
        a = dg.auc(yg, isik[m])
        sonraki = nufus[grup == g + 1].min() if g + 1 < n_grup else None
        out.append({"grup": g + 1, "n_hucre": int(m.sum()), "n_pozitif": int(yg.sum()), "pozitif_orani": float(yg.mean()),
                    "nufus_min": float(nufus[m].min()), "nufus_max": float(nufus[m].max()),
                    "sinir_bolundu": bool(sonraki is not None and sonraki == nufus[m].max()),
                    "auc_isik": None if np.isnan(a) else float(a), "ters_yon": None if np.isnan(a) else bool(a < 0.5)})
    return out


def grup_ozeti(tablo):
    """10 grubun AUC özeti: en küçük/en büyük/ortanca AUC, 0,5'in altında ve üstünde olan grup sayısı; en büyük AUC'nin grubu ve pozitif sayısı;
    (bootstrap aralığı varsa) aralığı 0,5'i içeren grup sayısı."""
    a = [r["auc_isik"] for r in tablo if r["auc_isik"] is not None]
    en_b = max((r for r in tablo if r["auc_isik"] is not None), key=lambda r: r["auc_isik"], default=None)
    ar_ = [r.get("aralik_0_5_icinde") for r in tablo if r.get("aralik_0_5_icinde") is not None]
    return {"grup_sayisi": len(tablo), "auc_hesaplanan": len(a), "en_kucuk": float(min(a)) if a else None,
            "en_buyuk": float(max(a)) if a else None, "ortanca": float(np.median(a)) if a else None,
            "en_buyuk_grup": int(en_b["grup"]) if en_b else None, "en_buyuk_grup_pozitif": int(en_b["n_pozitif"]) if en_b else None,
            "ters_yon_grup": int(sum(1 for v in a if v < 0.5)), "duz_yon_grup": int(sum(1 for v in a if v > 0.5)),
            "esit_grup": int(sum(1 for v in a if v == 0.5)),
            "aralik_hesaplanan_grup": len(ar_), "aralik_0_5_iceren_grup": int(sum(1 for v in ar_ if v))}


def parmak_izi(deger, y, bloklar, kat):
    """Ek incelemenin girdisinin (üç özellik, etiket, bloklar, dış katlama) SHA-256 özeti. Girdi değiştiyse eski incelemenin geçerli sayılmaması için."""
    h = hashlib.sha256()
    for a in (ISIK, NUFUS, POI):
        h.update(np.ascontiguousarray(np.asarray(deger[a], dtype=float)).tobytes())
    h.update(np.ascontiguousarray(np.asarray(y).astype(np.int64)).tobytes())
    h.update(np.ascontiguousarray(np.asarray(kat).astype(np.int64)).tobytes())
    h.update("|".join(str(b) for b in np.asarray(bloklar).tolist()).encode("utf-8"))
    return h.hexdigest()


def spearman_uclu(isik, nufus, poi):
    """Analiz 7: üç özellik arasında Spearman (tüm aday hücreler)."""
    d = {ISIK: np.asarray(isik, float), NUFUS: np.asarray(nufus, float), POI: np.asarray(poi, float)}
    return {"isik_nufus": float(ym.spearman(d[ISIK], d[NUFUS])), "isik_poi": float(ym.spearman(d[ISIK], d[POI])),
            "nufus_poi": float(ym.spearman(d[NUFUS], d[POI]))}


def isik_incelemesi(deger, y, bloklar, kat, boot_n=ym.BOOT_N, seed=ym.SEED_BOOT, ilerleme=None):
    """Analizlerin hepsi. deger: {isik, nufus, poi: dizi} (5.4b ana modelindeki özellik değerleri; poi düzeltilmiş), y: etiket, bloklar: çözünürlük 6 blok,
    kat: 5.4b dış katlama ataması (`kat_res6`). Döner JSON'a yazılabilir sözlük.
    Katsayı: her dış katta eğitim verisinden (kat != k), ayrıca tüm aday hücrelerden (`tum`) ve tüm hücrelerde blok bootstrap aralığı."""
    for a in (ISIK, NUFUS, POI):
        if a not in deger:
            raise ym.YerlesimHatasi(f"özellik yok: {a}")
    y = np.asarray(y).astype(int)
    kat = np.asarray(kat)
    bl = np.asarray(bloklar)
    n_kat = int(kat.max()) + 1
    Xler = {k: _matris(deger, ad, ls) for k, _, ad, ls in MODELLER}
    modeller = {}
    for k, aciklama, adlar, logsuz in MODELLER:
        X = Xler[k]
        katlar = []
        for f in range(n_kat):
            tr = kat != f
            katlar.append([float(v) for v in katsayi_uydur(X[tr], y[tr])])
        tum = katsayi_uydur(X, y)
        siki = katsayi_uydur(X, y, tol=TOL_SIKI)
        modeller[k] = {"aciklama": aciklama, "ozellikler": list(adlar), "log_uygulanmayan": list(logsuz),
                       "kat_katsayi": katlar, "tum_katsayi": [float(v) for v in tum], "tum_katsayi_siki_tol": [float(v) for v in siki]}
        if ilerleme:
            ilerleme(k)
    # --- blok bootstrap (aynı çekim tüm modeller için)
    benz, ters = np.unique(bl.astype(str), return_inverse=True)
    idx = [np.flatnonzero(ters == i) for i in range(len(benz))]
    rng = np.random.default_rng(seed)
    boot = {k: np.full((boot_n, len(ad)), np.nan) for k, _, ad, _ in MODELLER}
    gecerli = 0
    nu0 = np.asarray(deger[NUFUS], dtype=float)
    isik0 = np.asarray(deger[ISIK], dtype=float)
    g0 = grup_ayir(nu0)
    grup_boot = np.full((boot_n, GRUP_SAYISI), np.nan)
    for t in range(boot_n):
        sec = rng.integers(0, len(benz), size=len(benz))
        ii = np.concatenate([idx[j] for j in sec])
        yy = y[ii]
        if yy.sum() == 0 or yy.sum() == len(yy):
            continue
        gecerli += 1
        for k, _, ad, _ in MODELLER:
            boot[k][t] = katsayi_uydur(Xler[k][ii], yy)
        gg, ss = g0[ii], isik0[ii]            # grup içi AUC (düzeltme 1; aynı çekimler, rastgele sayı akışına dokunmaz)
        for gi in range(GRUP_SAYISI):
            m_ = gg == gi
            yg = yy[m_]
            if 0 < yg.sum() < len(yg):
                grup_boot[t, gi] = dg.auc(yg, ss[m_])
    for k, _, ad, _ in MODELLER:
        modeller[k]["bootstrap"] = [_ozet(boot[k][:, j]) for j in range(len(ad))]
    nu = np.asarray(deger[NUFUS], dtype=float)
    gt = grup_tablosu(y, deger[ISIK], nu)
    for gi, r in enumerate(gt):
        a = _ozet(grup_boot[:, gi])
        r["auc_aralik"] = a
        r["aralik_0_5_icinde"] = None if a["n"] == 0 else bool(a["p2_5"] <= 0.5 <= a["p97_5"])
    return {"etiket": "keşifsel, sonuçtan sonra yapılan inceleme (karar 39); ana model ve eşik kararları değişmez",
            "ayar": {"C": C_DEGERI, "dis_kat": n_kat, "boot_n": int(boot_n), "boot_gecerli": int(gecerli), "seed_bootstrap": int(seed),
                     "n_hucre": int(len(y)), "n_pozitif": int(y.sum()), "blok_sayisi": int(len(benz)),
                     "tol_siki": TOL_SIKI, "parmak_izi": parmak_izi(deger, y, bloklar, kat)},
            "modeller": modeller,
            "grup": {"tablo": gt, "ozet": grup_ozeti(gt), "grup_sayisi": GRUP_SAYISI,
                     "aralik_notu": "grup içi AUC için blok bootstrap yüzde 95 aralığı değerlendirici isteğiyle sonradan eklendi (düzeltme 1); aynı çekimler (seed ve blok çekimi) analiz 1-5 ile ortaktır"},
            "spearman": spearman_uclu(deger[ISIK], deger[NUFUS], deger[POI])}


def isaret_deseni(m, j=0):
    """Bir modelde j. özelliğin katsayı deseni (tanımlayıcı): katlardaki negatif/pozitif sayısı, tüm veri işareti, bootstrap aralığının 0'ı içerip içermediği."""
    kk = [r[j] for r in m["kat_katsayi"]]
    b = m["bootstrap"][j]
    return {"negatif_kat": int(sum(1 for v in kk if v < 0)), "pozitif_kat": int(sum(1 for v in kk if v > 0)), "kat_sayisi": len(kk),
            "tum": float(m["tum_katsayi"][j]), "p2_5": b["p2_5"], "p97_5": b["p97_5"],
            "sifir_icinde": bool(b["p2_5"] <= 0 <= b["p97_5"])}
