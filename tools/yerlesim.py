"""Faz 5 Adım 5.4b: vekil etiketli yerleşim modeli (makullük testi; kanıt değildir; ciro, satış veya talep tahmini DEĞİLDİR).

Bu modül SAF hesap içerir (dosya/şehir yolları yerlesim_calistir.py'dedir). İş türü adına göre sabit dallanma YOKTUR:
iş türüne özgü her şey (pozitif küme, profil bileşenleri, işaretler, sızıntı sınıfı, ortak/özgü sınıfı) girdi sözlüğünden gelir.

Tasarım (görev: tasks/faz5-yerlesim.md 5.4b, tasks/faz5-yerlesim-b.md; eşikler: tasks/faz5-esikler.md; hepsi sonuçlardan önce sabit)
- Etiket: aday hücrede en az bir pozitif POI -> pozitif; diğerleri ETİKETSİZ (PU), negatif değil.
- Özellikler: profil bileşenlerinden, türediği kategori kümesi pozitif kümeyle kesişenler ÇIKARILIR (sızıntı); `poi_10dk` bileşeni
  "poi_10dk eksi iş türünün kendi pozitif POI sayımı" ile DEĞİŞTİRİLİR. İlçe kimliği özellik değildir.
- Doğrulama: iç içe mekânsal blok CV. Dış: blok_ata + katlama_ata (5 kat, seed 20261208). İç: eğitim blokları, 3 kat, seed 20261209.
  Ayar ve model türü seçimi YALNIZCA iç katlamaların ortalama PR-AUC'si ile; dış test bloğu seçimde kullanılmaz. Ön işlemler
  (standartlaştırma) yalnızca eğitim katlamasında öğrenilir (Pipeline).
- Raporlanan ölçütler dış döngünün bölme dışı (OOF) skorlarındandır.
- Duyarlılık analizi (genişletilmiş model, kendi hücresi çıkarılmış model, res 5): eşik kararına ve final model seçimine GİRMEZ."""
import hashlib
import json
import re

import numpy as np
import pandas as pd

import dogrulama as dg
import yerlesim_pozitif as yp
from siralama import spearman

# ---------------- sonuçlardan önce sabit değerler ----------------
ORAN = 0.10                          # ilk %10
ESIK_KAT = 2.0                       # eşik 1: ilk %10 isabeti >= 2 x rastgele beklenti (0,10) = 0,20
BLOK_RES = 6
BLOK_RES_DUYARLILIK = 5
DIS_KAT, SEED_DIS = 5, 20261208
IC_KAT, SEED_IC = 3, 20261209
AZ_POZITIF = 30                      # iç katlamalardan birinde pozitif < 30 -> iç seçim yapılmaz
LOJ_C = (0.01, 0.1, 1.0, 10.0)
AGAC_OGRENME = (0.05, 0.1)
AGAC_YAPRAK = (15, 31)
AGAC_MIN_ORNEK = (20, 100)
VARSAYILAN_LOJ = {"C": 1.0}
VARSAYILAN_AGAC = {"ogrenme_hizi": 0.1, "yaprak": 31, "min_ornek": 20}
AGAC_ISLEM_SAYISI = 100              # sabit (LightGBM n_estimators ve HistGradientBoosting max_iter varsayılanı; erken durdurma yok)
C_DEGERLERI = (0.5, 0.75, 1.0)       # etiket sıklığı c: aralığın iki ucu ve ortası (varsayım, ölçüm değil)
BOOT_N = 1000
PERM_TEKRAR = 10
RASTGELE_N = 1000
SEED_MODEL = 20261218
SEED_BOOT = 20261215
SEED_PERM = 20261216
SEED_RASTGELE = 20261217
SAYIM_ESIK_MIN = 30
TUR_LOJ, TUR_AGAC = "lojistik", "agac"


class YerlesimHatasi(ValueError):
    """Girdi, özellik tanımı veya model kurulumu tutarsız."""


# ---------------- işaret, özellik kümesi ----------------
def isaret_monoton(isaret):
    """Profil işareti -> monoton kısıt: '+' -> 1, '-' -> -1, kümeleşme (ve çakışan işaretler) -> 0."""
    if isaret == "+":
        return 1
    if isaret in ("-", "−"):
        return -1
    if isaret in ("kumelesme", "kisitsiz"):
        return 0
    raise YerlesimHatasi(f"bilinmeyen işaret: {isaret!r}")


def _esit(a, b):
    return np.array_equal(np.asarray(a, dtype=float), np.asarray(b, dtype=float))


def sizinti_sinifi_bilesen(profil, pozitif):
    """{bilesen: 'yok' | 'tam' | 'kismi_kategori' | 'kismi_tum_poi'} (5.4a kuralı: yp.sizinti_sinifi)."""
    kume = yp.bilesen_kumeleri(profil)
    return {b["ad"]: yp.sizinti_sinifi(kume[b["ad"]], pozitif) for b in profil["bilesenler"]}


def kayit_bul(kayitlar, profil, bilesen):
    """kayitlar[profil] içinde bilesen için kayıtlar (format varyantları dahil)."""
    return [k for k in kayitlar[profil] if k["bilesen"] == bilesen]


def hedef_ozellikleri(hedef, profiller, kayitlar, pozitif, poi_duz):
    """ANA model: hedef iş türü profilinin bileşenlerinden sızıntısı olmayanlar; kısmi sızıntılı `poi_10dk` bileşeni
    düzeltilmiş poi ile DEĞİŞTİRİLİR; tam/kısmi kategori sızıntılı bileşenler ÇIKARILIR. Format-bağımlı (formata göre değişen) bir
    bileşen sızıntısız çıkarsa hata verir (bu sürümde desteklenmez).
    Döner (özellikler, çıkanlar). Özellik: {ad, bilesen, aile, isaret, mono, poi_duzeltilmis, kaynaklar, degerler}."""
    p = profiller[hedef]
    sin = sizinti_sinifi_bilesen(p, pozitif)
    ozel, cikan = [], []
    for b in p["bilesenler"]:
        s = sin[b["ad"]]
        if s in ("tam", "kismi_kategori"):
            cikan.append({"bilesen": b["ad"], "aile": b["aile"], "agirlik": float(b["agirlik"]), "sizinti": s})
            continue
        kay = kayit_bul(kayitlar, hedef, b["ad"])
        if s == "kismi_tum_poi":
            deger, duz = np.asarray(poi_duz, dtype=float), True
        else:
            if len(kay) != 1 or kay[0].get("format") is not None:
                raise YerlesimHatasi(f"{hedef}.{b['ad']}: sızıntısız bileşen formata bağlı; bu sürümde desteklenmez")
            deger, duz = np.asarray(kay[0]["deger"], dtype=float), False
        ozel.append({"ad": b["ad"], "bilesen": b["ad"], "aile": b["aile"], "isaret": b["isaret"], "mono": isaret_monoton(b["isaret"]),
                     "poi_duzeltilmis": duz, "kaynaklar": [f"{hedef}.{b['ad']}"], "degerler": deger, "agirlik": float(b["agirlik"])})
    return ozel, cikan


def genisletilmis_ozellikler(hedef, profiller, kayitlar, pozitif, poi_duz):
    """DUYARLILIK analizi (genişletilmiş model; görev kuralı, model kurulmadan önce kodla üretilir): tüm profillerin
    bileşenlerinden, türediği kategori kümesi pozitif kümeyle KESİŞMEYEN (sızıntı sınıfı 'yok') sütunların birleşimi; `poi_10dk`
    bileşenleri düzeltilmiş poi ile değiştirilir; değerleri birebir aynı sütunlar BİR kez alınır. Format-bağımlı bileşen
    varyantları ayrı sütundur ('<profil>.<bilesen>[<format>]'). Çakışan işaretler ('+' ile kümeleşme gibi) kısıtsız (0) alınır.
    Profil sırası: hedef önce, sonra ad sırası. Döner (özellikler, çıkanlar)."""
    sira = [hedef] + sorted(p for p in profiller if p != hedef)
    ozel, cikan = [], []
    for pr in sira:
        p = profiller[pr]
        sin = sizinti_sinifi_bilesen(p, pozitif)
        for b in p["bilesenler"]:
            s = sin[b["ad"]]
            if s in ("tam", "kismi_kategori"):
                cikan.append({"profil": pr, "bilesen": b["ad"], "aile": b["aile"], "sizinti": s})
                continue
            for k in kayit_bul(kayitlar, pr, b["ad"]):
                fmt = k.get("format")
                ad = f"{pr}.{b['ad']}" + (f"[{fmt}]" if fmt else "")
                if s == "kismi_tum_poi":
                    deger, duz = np.asarray(poi_duz, dtype=float), True
                else:
                    deger, duz = np.asarray(k["deger"], dtype=float), False
                var = next((o for o in ozel if _esit(o["degerler"], deger)), None)
                if var is not None:
                    var["kaynaklar"].append(ad)
                    if b["isaret"] not in var["isaret_listesi"]:
                        var["isaret_listesi"].append(b["isaret"])
                    continue
                ozel.append({"ad": ad, "bilesen": b["ad"], "aile": b["aile"], "isaret_listesi": [b["isaret"]], "poi_duzeltilmis": duz,
                             "kaynaklar": [ad], "degerler": deger})
    for o in ozel:
        liste = o.pop("isaret_listesi")
        o["isaret"] = liste[0] if len(liste) == 1 else "kisitsiz"
        o["mono"] = isaret_monoton(o["isaret"])
    return ozel, cikan


def ozellik_matrisi(ozellikler):
    """(n, p) matris. Negatif değer hata (log1p ve sayım/yoğunluk özellikleri negatif olamaz); NaN hata."""
    if not ozellikler:
        raise YerlesimHatasi("özellik listesi boş")
    X = np.column_stack([np.asarray(o["degerler"], dtype=float) for o in ozellikler])
    if np.isnan(X).any():
        raise YerlesimHatasi("özellik matrisinde NaN var")
    if (X < 0).any():
        raise YerlesimHatasi("özellik matrisinde negatif değer var (log1p dönüşümü uygulanamaz)")
    return X


def alt_kume(ozellikler, adlar):
    """Adlarla seçilmiş özellik alt listesi (sıra korunur)."""
    adlar = list(adlar)
    eksik = [a for a in adlar if a not in [o["ad"] for o in ozellikler]]
    if eksik:
        raise YerlesimHatasi(f"özellik yok: {eksik}")
    return [o for o in ozellikler if o["ad"] in adlar]


# ---------------- model kurulumu ----------------
def agac_motoru(zorla=None):
    """'lightgbm' (kuruluysa ve içe aktarılabiliyorsa) yoksa 'hist_gradient_boosting' (scikit-learn)."""
    if zorla in ("lightgbm", "hist_gradient_boosting"):
        return zorla
    try:
        import lightgbm  # noqa: F401
        return "lightgbm"
    except Exception:
        return "hist_gradient_boosting"


def model_kur(tur, ayar, mono, motor, seed=SEED_MODEL):
    """Lojistik: Pipeline(log1p, StandardScaler, LogisticRegression L2). Ağaç: LightGBM (ya da HistGradientBoosting), monoton kısıtlı,
    100 ağaç, erken durdurma yok, tek iş parçacığı (deterministik). Ön işlemler fit sırasında yalnızca eğitim verisinden öğrenilir."""
    if tur == TUR_LOJ:
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import FunctionTransformer, StandardScaler
        return Pipeline([("log", FunctionTransformer(np.log1p, feature_names_out="one-to-one")), ("std", StandardScaler()),
                         ("lr", LogisticRegression(C=float(ayar["C"]), max_iter=2000, random_state=seed))])
    if tur != TUR_AGAC:
        raise YerlesimHatasi(f"bilinmeyen model türü: {tur!r}")
    mono = [int(m) for m in mono]
    if motor == "lightgbm":
        import lightgbm as lgb
        return lgb.LGBMClassifier(n_estimators=AGAC_ISLEM_SAYISI, learning_rate=float(ayar["ogrenme_hizi"]),
                                  num_leaves=int(ayar["yaprak"]), min_child_samples=int(ayar["min_ornek"]),
                                  monotone_constraints=mono, random_state=seed, n_jobs=1, verbose=-1, deterministic=True,
                                  force_row_wise=True)
    from sklearn.ensemble import HistGradientBoostingClassifier
    return HistGradientBoostingClassifier(max_iter=AGAC_ISLEM_SAYISI, learning_rate=float(ayar["ogrenme_hizi"]),
                                          max_leaf_nodes=int(ayar["yaprak"]), min_samples_leaf=int(ayar["min_ornek"]),
                                          monotonic_cst=mono, early_stopping=False, random_state=seed)


def ayar_izgaralari():
    """Sabit aday ızgaraları: ([lojistik ayarları], [ağaç ayarları])."""
    loj = [{"C": c} for c in LOJ_C]
    agac = [{"ogrenme_hizi": a, "yaprak": b, "min_ornek": c} for a in AGAC_OGRENME for b in AGAC_YAPRAK for c in AGAC_MIN_ORNEK]
    return loj, agac


def _ic_pr_auc(X, y, ic_kat, tur, ayar, mono, motor):
    d = []
    for i in range(IC_KAT):
        tr, te = ic_kat != i, ic_kat == i
        m = model_kur(tur, ayar, mono, motor).fit(X[tr], y[tr])
        d.append(dg.pr_auc(y[te], m.predict_proba(X[te])[:, 1]))
    return d


def ic_sec(X, y, bloklar, mono, motor):
    """Dış eğitim verisi üzerinde iç döngü: bloklar 3 iç katlamaya bölünür (seed 20261209); ayarlar ve model türü yalnızca iç
    katlamaların ortalama PR-AUC'siyle seçilir. Az pozitif kuralı: iç katlamalardan birinde pozitif < 30 ise seçim yapılmaz, varsayılanlar
    (lojistik, C=1; ağaç 0,1/31/20) kullanılır. Eşitlikte ızgara sırasındaki ilk ayar; türler eşitse lojistik seçilir."""
    ic = dg.katlama_ata(bloklar, IC_KAT, SEED_IC)
    poz = [int(y[ic == i].sum()) for i in range(IC_KAT)]
    if min(poz) < AZ_POZITIF:
        return {"az_pozitif": True, "ic_pozitif": poz, "tur": TUR_LOJ, "loj_ayar": dict(VARSAYILAN_LOJ),
                "agac_ayar": dict(VARSAYILAN_AGAC), "ic_pr_auc": None}
    loj, agac = ayar_izgaralari()
    sk_l = [float(np.mean(_ic_pr_auc(X, y, ic, TUR_LOJ, a, mono, motor))) for a in loj]
    sk_a = [float(np.mean(_ic_pr_auc(X, y, ic, TUR_AGAC, a, mono, motor))) for a in agac]
    il, ia = int(np.argmax(sk_l)), int(np.argmax(sk_a))
    tur = TUR_AGAC if sk_a[ia] > sk_l[il] else TUR_LOJ
    return {"az_pozitif": False, "ic_pozitif": poz, "tur": tur, "loj_ayar": loj[il], "agac_ayar": agac[ia],
            "ic_pr_auc": {"lojistik": sk_l, "agac": sk_a, "en_iyi_lojistik": sk_l[il], "en_iyi_agac": sk_a[ia]}}


def isaret_kontrol(katsayi, ozellikler):
    """Lojistik katsayı işareti ile profil işareti: [{ad, isaret, katsayi, ihlal}]. Kümeleşme/kısıtsız için ihlal tanımsız (None)."""
    out = []
    for c, o in zip(katsayi, ozellikler):
        m = o["mono"]
        ihlal = None if m == 0 else bool(np.sign(c) == -m and c != 0)
        out.append({"ad": o["ad"], "isaret": o["isaret"], "katsayi": float(c), "ihlal": ihlal})
    return out


def cv_calistir(ozellikler, y, bloklar, motor, res_adi="res6", seed_perm=SEED_PERM, perm=True, ilerleme=None):
    """Tam iç içe mekânsal blok CV. Döner (sonuç sözlüğü, diziler). Her dış katlamada: iç seçim (yalnızca eğitim blokları), iki model türünün
    seçilen ayarla eğitimi, bölme dışı tahminler, lojistik katsayı işareti denetimi, permutation importance (bölme dışı veride)."""
    X = ozellik_matrisi(ozellikler)
    y = np.asarray(y).astype(int)
    n, p = X.shape
    mono = [o["mono"] for o in ozellikler]
    kat = dg.katlama_ata(bloklar, DIS_KAT, SEED_DIS)
    oof_l, oof_a, oof_s = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    katki = np.full((n, p), np.nan)
    katlamalar = []
    for k in range(DIS_KAT):
        tr, te = kat != k, kat == k
        sec = ic_sec(X[tr], y[tr], np.asarray(bloklar)[tr], mono, motor)
        ml = model_kur(TUR_LOJ, sec["loj_ayar"], mono, motor).fit(X[tr], y[tr])
        ma = model_kur(TUR_AGAC, sec["agac_ayar"], mono, motor).fit(X[tr], y[tr])
        oof_l[te] = ml.predict_proba(X[te])[:, 1]
        oof_a[te] = ma.predict_proba(X[te])[:, 1]
        oof_s[te] = oof_l[te] if sec["tur"] == TUR_LOJ else oof_a[te]
        coef = ml.named_steps["lr"].coef_[0]
        Z = ml[:-1].transform(X[te])
        katki[te] = Z * coef[None, :]
        secili = ml if sec["tur"] == TUR_LOJ else ma
        pim = None
        if perm:
            from sklearn.inspection import permutation_importance
            r = permutation_importance(secili, X[te], y[te], scoring="average_precision", n_repeats=PERM_TEKRAR,
                                       random_state=seed_perm + k, n_jobs=1)
            pim = {"ortalama": [float(v) for v in r.importances_mean], "std": [float(v) for v in r.importances_std]}
        katlamalar.append({"kat": k, "n_test": int(te.sum()), "poz_test": int(y[te].sum()), "n_egitim": int(tr.sum()),
                           "poz_egitim": int(y[tr].sum()), "secim": sec, "secilen_tur": sec["tur"],
                           "isaret": isaret_kontrol(coef, ozellikler), "perm_importance": pim})
        if ilerleme:
            ilerleme(res_adi, k, sec["tur"])
    sayim = {TUR_LOJ: sum(1 for f in katlamalar if f["secilen_tur"] == TUR_LOJ),
             TUR_AGAC: sum(1 for f in katlamalar if f["secilen_tur"] == TUR_AGAC)}
    ort = {t: float(np.mean([f["secim"]["ic_pr_auc"]["en_iyi_lojistik" if t == TUR_LOJ else "en_iyi_agac"]
                             for f in katlamalar if f["secim"]["ic_pr_auc"]] or [np.nan])) for t in (TUR_LOJ, TUR_AGAC)}
    if sayim[TUR_AGAC] > sayim[TUR_LOJ]:
        final = TUR_AGAC
    elif sayim[TUR_LOJ] > sayim[TUR_AGAC]:
        final = TUR_LOJ
    else:                                       # eşitlik (çift kat sayısında): iç ortalama PR-AUC, yoksa lojistik
        final = TUR_AGAC if (not np.isnan(ort[TUR_AGAC]) and ort[TUR_AGAC] > ort[TUR_LOJ]) else TUR_LOJ
    sonuc = {"res": res_adi, "ozellikler": [o["ad"] for o in ozellikler], "kat_sayilari": [int((kat == k).sum()) for k in range(DIS_KAT)],
             "katlamalar": katlamalar, "tur_sayimi": sayim, "ic_ortalama_pr_auc": ort, "final_tur": final}
    return sonuc, {"kat": kat, "oof_lojistik": oof_l, "oof_agac": oof_a, "oof_secilen": oof_s, "katki": katki}


# ---------------- ölçütler ----------------
def olcut_seti(y, skor, pi_lab, kat=None):
    """İlk %10 isabeti, lift, PR-AUC (ve PR-AUC / pi_lab), AUC; c ∈ {0,5; 0,75; 1,0} için pi düzeltmeli AUC ve PR-AUC (SCAR varsayımıyla).
    kat verilirse katlama başına ilk %10 isabeti (aynı katlamanın kendi hücreleri içinde)."""
    y = np.asarray(y).astype(int)
    s = np.asarray(skor, dtype=float)
    isabet = dg.ilk_yuzde_isabet(y, s, ORAN)
    a, pr = dg.auc(y, s), dg.pr_auc(y, s)
    out = {"ilk10_isabet": isabet, "lift": dg.lift_ilk_yuzde(isabet, ORAN), "pr_auc": pr, "pr_auc_pi_lab_orani": pr / pi_lab, "auc": a,
           "pi_duzeltme": {}}
    for c in C_DEGERLERI:
        if pi_lab / c >= 1:
            out["pi_duzeltme"][f"{c:g}"] = {"c": c, "tanimsiz": "pi >= 1 (bu pi_lab ile c uyumsuz)"}
            continue
        al = dg.pi_alfa(pi_lab, c)
        out["pi_duzeltme"][f"{c:g}"] = {"c": c, "pi": al["pi"], "alfa": al["alfa"],
                                         "auc": dg.pi_duzeltmeli_auc(a, pi_lab, c),
                                         "pr_auc": dg.pi_duzeltmeli_pr_auc(y, s, c),
                                         "pr_auc_pi_orani": dg.pi_duzeltmeli_pr_auc(y, s, c) / al["pi"]}
    if kat is not None:
        kat = np.asarray(kat)
        out["katlama_isabet"] = [dg.ilk_yuzde_isabet(y[kat == k], s[kat == k], ORAN) for k in sorted(set(kat.tolist()))]
    return out


def esik_gecti(deger, sinir):
    """Nokta değer >= sınır (kayan nokta toleransıyla)."""
    return bool(deger >= sinir - 1e-12)


def esik_tablosu(isabet, isabet_nufus, isabet_merkez, oran=ORAN):
    """Üç eşik (tasks/faz5-esikler.md; nokta değerle karar): 1) ilk %10 isabeti >= 2 x rastgele beklenti (0,20); 2) yaya akışı uyumu
    (Adım 5.6'ya aittir; bu adımda ölçülemez: 'yapılamadı'); 3) isabet hem yalnızca-nüfus hem yalnızca-merkezilik temel çizgisinden KESİN büyük.
    'geçti' başarı ya da kanıt anlamına gelmez; vekil etiketli makullük testinin sonucudur."""
    e1 = esik_gecti(isabet, ESIK_KAT * oran)
    e3n, e3m = bool(isabet > isabet_nufus), bool(isabet > isabet_merkez)
    return [{"no": 1, "ad": "Mekânsal blok doğrulama: ilk %10 isabeti >= 2 x rastgele beklenti", "esik": ESIK_KAT * oran, "deger": isabet,
             "karar": "geçti" if e1 else "geçmedi"},
            {"no": 2, "ad": "Yaya akışı uyumu (Spearman >= 0,4; Adım 5.6)", "esik": 0.4, "deger": None, "karar": "yapılamadı",
             "neden": "Bu eşik Adım 5.6'ya aittir; 5.4b'de ölçülmedi"},
            {"no": 3, "ad": "Temel çizgileri geçme: ilk %10 isabeti yalnızca-nüfus ve yalnızca-merkezilikten büyük", "esik": None,
             "deger": isabet, "nufus": isabet_nufus, "merkezilik": isabet_merkez,
             "nufus_gecti": e3n, "merkezilik_gecti": e3m, "karar": "geçti" if (e3n and e3m) else "geçmedi"}]


def esik_ifadesi(ana_gecti, genis_gecti):
    """DUYARLILIK analizi ifade kuralı (kodla sabit; testlidir): ana model eşiği/değeri aşmazken genişletilmiş (ya da başka duyarlılık)
    model aşarsa 'eşik geçildi' YAZILMAZ; 'duyarlılık analizinde fark var' yazılır. Duyarlılık sonuçları eşik kararı değildir."""
    if ana_gecti and genis_gecti:
        return "ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir"
    if (not ana_gecti) and genis_gecti:
        return "duyarlılık analizinde fark var (ana model değeri aşmadı, bu model aştı); eşik kararı değişmez"
    if ana_gecti and (not genis_gecti):
        return "duyarlılık analizinde fark var (ana model değeri aştı, bu model aşmadı); eşik kararı değişmez"
    return "ana modelle aynı yönde (değer aşılmadı); eşik kararı yalnızca ana modelden gelir"


YASAK_IFADELER = ("eşik geçildi", "eşiği geçti", "eşik geçti")


def duyarlilik_metni_denetle(metin, ana_gecti_hepsi):
    """Duyarlılık bölümü metni: ana model bir eşiği geçmemişse bölümde 'eşik geçildi' benzeri ifade OLMAMALI. Varsa YerlesimHatasi."""
    if not ana_gecti_hepsi:
        for k in YASAK_IFADELER:
            if k in metin.lower():
                raise YerlesimHatasi(f"duyarlılık metninde yasak ifade: {k!r}")
    return True


def ablasyon_satiri(ad, adlar, y, skor, ref_skor, pi_lab, kat):
    """Ablasyon tablosu satırı: ölçütler + referans (tam model) skoruyla Spearman ve ilk %10 Jaccard."""
    o = olcut_seti(y, skor, pi_lab, kat)
    return {"ad": ad, "ozellikler": list(adlar), "ilk10_isabet": o["ilk10_isabet"], "lift": o["lift"], "pr_auc": o["pr_auc"],
            "auc": o["auc"], "spearman_tam": float(spearman(skor, ref_skor)),
            "jaccard_tam": dg.jaccard(dg.ilk_yuzde_kumesi(skor, ORAN), dg.ilk_yuzde_kumesi(ref_skor, ORAN))}


def endeks_uyumu(skor, endeksler):
    """Model skoru ile her endeks formunun (endeks puanı) Spearman'ı ve ilk %10 kümeleri arasında Jaccard.
    endeksler: {form: {'endeks': dizi, 'ham_skor': dizi}}; ilk %10 kümesi ham_skor üzerinden (sürekli; bağ yok denecek kadar az)."""
    out = {}
    kume = dg.ilk_yuzde_kumesi(skor, ORAN)
    for f, d in endeksler.items():
        out[f] = {"spearman": float(spearman(skor, d["endeks"])), "jaccard_ilk10": dg.jaccard(kume, dg.ilk_yuzde_kumesi(d["ham_skor"], ORAN)),
                  "ilk10_kume_boyu": len(kume)}
    return out


def histogram_tablosu(skor, y, bin_sayisi=20):
    """Bölme dışı skor histogramı: [0, maks] aralığı eşit genişlikte bin_sayisi bin; pozitif ve etiketsiz hücre sayıları."""
    s = np.asarray(skor, dtype=float)
    y = np.asarray(y).astype(int)
    kenar = np.linspace(0.0, float(s.max()), bin_sayisi + 1)
    poz, _ = np.histogram(s[y == 1], bins=kenar)
    etk, _ = np.histogram(s[y == 0], bins=kenar)
    return {"kenar": [float(v) for v in kenar], "pozitif": [int(v) for v in poz], "etiketsiz": [int(v) for v in etk]}


def ilk3_katki(katki, adlar, dizin):
    """Lojistik katkı matrisinde (katsayı x standart değer) seçili hücrelerde (dizin: örn. ilk %10) her özelliğin EN BÜYÜK katkı veren
    özellik olduğu hücre sayısı. Hücre başına tam sıralama (en çok katkı veren ilk üç) parquet'teki katki_* sütunlarındadır."""
    K = np.asarray(katki, dtype=float)[np.asarray(list(dizin), dtype=int)]
    sayim = {a: 0 for a in adlar}
    if len(K) == 0:
        return sayim
    ilk = np.argmax(K, axis=1)
    for j in ilk:
        sayim[adlar[int(j)]] += 1
    return sayim


def anahtar(*parcalar):
    """Ara dosya önbelleği için kısa özet anahtarı (özellik adları, seed'ler, ızgara bilgisi)."""
    return hashlib.sha256(json.dumps(parcalar, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:16]


# ---------------- ana akış (saf; girdi bellekte) ----------------
def _bootstrap_seti(y, bloklar, skorlar, n, seed):
    metrikler = {"isabet": lambda yy, ss: dg.ilk_yuzde_isabet(yy, ss, ORAN), "pr_auc": dg.pr_auc, "auc": dg.auc}
    ham = dg.blok_bootstrap(y, skorlar, bloklar, metrikler, n, seed)
    out = {"n": n, "seed": seed, "aralik": {}, "fark": {}}
    for (a, m), v in ham.items():
        out["aralik"].setdefault(a, {})[m] = dg.aralik_ozeti(v)
    return out, ham


def hesapla(girdi, ayar=None, onbellek=None, ilerleme=None):
    """Girdi sözlüğünden tüm modelleri (ana, ablasyon, res 5, genişletilmiş, kendi hücresi çıkarılmış) çalıştırır ve sonuç + dizileri döner.
    girdi anahtarları: is_turu, sehir, h3, bloklar {res: dizi}, y, profiller, pozitif_kume, kayitlar, poi_duz, poi_kendi_haric, nufus10, poi10,
    endeksler {form: {endeks, ham_skor}}, ortak, ozgu (düzeltilmiş sütunlarla ortak/özgü bileşen adları, kalan bileşenler için).
    ayar: boot_n, perm, rastgele_n, motor. onbellek: (anahtar, hesap_fonksiyonu) çağıran sözlük benzeri; dosyaya yazma çağıranındır."""
    ayar = dict(ayar or {})
    boot_n = int(ayar.get("boot_n", BOOT_N))
    rastgele_n = int(ayar.get("rastgele_n", RASTGELE_N))
    perm = bool(ayar.get("perm", True))
    motor = agac_motoru(ayar.get("motor"))
    tur = girdi["is_turu"]
    y = np.asarray(girdi["y"]).astype(int)
    n = len(y)
    pozitif = tuple(girdi["pozitif_kume"])
    pi_lab = float(y.mean())
    bl6 = np.asarray(girdi["bloklar"][BLOK_RES])
    bl5 = np.asarray(girdi["bloklar"][BLOK_RES_DUYARLILIK])

    ana, cikan = hedef_ozellikleri(tur, girdi["profiller"], girdi["kayitlar"], pozitif, girdi["poi_duz"])
    genis, genis_cikan = genisletilmis_ozellikler(tur, girdi["profiller"], girdi["kayitlar"], pozitif, girdi["poi_duz"])
    kendi = [dict(o, degerler=np.asarray(girdi["poi_kendi_haric"], dtype=float)) if o["poi_duzeltilmis"] else o for o in ana]
    var_kendi = any(o["poi_duzeltilmis"] for o in ana)

    def calis(ad, ozel, bloklar, res_adi, perm_ac=True):
        k = anahtar(tur, ad, [o["ad"] for o in ozel], res_adi, motor, int(n), float(np.sum([np.sum(o["degerler"]) for o in ozel])), perm_ac)
        if onbellek is not None and k in onbellek:
            return onbellek[k]
        r = cv_calistir(ozel, y, bloklar, motor, res_adi, perm=perm_ac and perm, ilerleme=ilerleme)
        if onbellek is not None:
            onbellek[k] = r
        return r

    s_ana, d_ana = calis("ana", ana, bl6, "res6")
    skor = d_ana["oof_secilen"]
    kat6 = d_ana["kat"]
    # --- temel çizgiler (aynı etiket, aynı pooled sıralama; hesaplanan skor yok, değişken doğrudan skor)
    nufus_skor = np.asarray(girdi["nufus10"], dtype=float)
    merkez_skor = np.asarray(girdi["poi_duz"], dtype=float)
    tc = {"nufus": olcut_seti(y, nufus_skor, pi_lab, kat6), "merkezilik": olcut_seti(y, merkez_skor, pi_lab, kat6)}
    ras = dg.permutasyon_temel(y, min(rastgele_n, 1000), SEED_RASTGELE, ks=(int(round(ORAN * n)),))
    ras_isabet = dg.permutasyon_ilk_yuzde(y, rastgele_n, SEED_RASTGELE + 1, ORAN)
    # --- ana model ölçütleri (üç gösterim: seçilen, lojistik, ağaç)
    olc = {"secilen": olcut_seti(y, skor, pi_lab, kat6), TUR_LOJ: olcut_seti(y, d_ana["oof_lojistik"], pi_lab, kat6),
           TUR_AGAC: olcut_seti(y, d_ana["oof_agac"], pi_lab, kat6)}
    # --- duyarlılık: genişletilmiş, kendi hücresi çıkarılmış, res 5
    s_gen, d_gen = calis("genis", genis, bl6, "res6")
    s_k, d_k = (calis("kendi_haric", kendi, bl6, "res6") if var_kendi else (None, None))
    s_r5, d_r5 = calis("ana_res5", ana, bl5, "res5")
    # --- ablasyon: her aile çıkarılır; ortak / kalan özgü
    aileler = []
    for o in ana:
        if o["aile"] not in aileler:
            aileler.append(o["aile"])
    abl = [ablasyon_satiri("tam", [o["ad"] for o in ana], y, skor, skor, pi_lab, kat6)]
    abl[0]["final_tur"] = s_ana["final_tur"]
    abl_ham = {}
    for a in aileler:
        kalan = [o for o in ana if o["aile"] != a]
        if not kalan:
            abl.append({"ad": f"aile çıkarıldı: {a}", "yapilamadi": "tek aile; çıkarılınca özellik kalmaz"})
            continue
        s_a, d_a = calis(f"aile_{a}", kalan, bl6, "res6", perm_ac=False)
        satir = ablasyon_satiri(f"aile çıkarıldı: {a}", [o["ad"] for o in kalan], y, d_a["oof_secilen"], skor, pi_lab, kat6)
        satir["final_tur"] = s_a["final_tur"]
        abl.append(satir)
        abl_ham[a] = d_a["oof_secilen"]
    ortak = [o for o in ana if o["bilesen"] in girdi["ortak"]]
    ozgu = [o for o in ana if o["bilesen"] in girdi["ozgu"]]
    ozgu_abl = {"tam": abl[0]}
    for ad, alt, ne in (("ortak", ortak, "yalnızca ortak bileşenler"), ("kalan_ozgu", ozgu, "yalnızca modelde kalan özgü bileşenler")):
        if not alt:
            ozgu_abl[ad] = {"yapilamadi": f"{ne} yok (sızıntı kuralından sonra bu sınıfta bileşen kalmadı)"}
        else:
            s_o, d_o = calis(f"ozgu_{ad}", alt, bl6, "res6", perm_ac=False)
            satir = ablasyon_satiri(ne, [o["ad"] for o in alt], y, d_o["oof_secilen"], skor, pi_lab, kat6)
            satir["final_tur"] = s_o["final_tur"]
            ozgu_abl[ad] = satir
    if "yapilamadi" in ozgu_abl["ortak"] or "yapilamadi" in ozgu_abl["kalan_ozgu"]:
        ozgu_abl["ortak_ozgu_fark"] = "ölçülemedi: ortak ya da özgü model kurulamadı"
    else:
        ozgu_abl["ortak_ozgu_fark"] = {"isabet_tam_eksi_ortak": ozgu_abl["tam"]["ilk10_isabet"] - ozgu_abl["ortak"]["ilk10_isabet"],
                                       "pr_auc_tam_eksi_ortak": ozgu_abl["tam"]["pr_auc"] - ozgu_abl["ortak"]["pr_auc"]}
    # --- blok bootstrap (eşleştirilmiş çekimler)
    skorlar = {"ana": skor, "nufus": nufus_skor, "merkezilik": merkez_skor, "lojistik": d_ana["oof_lojistik"], "agac": d_ana["oof_agac"],
               "genis": d_gen["oof_secilen"]}
    if d_k is not None:
        skorlar["kendi_haric"] = d_k["oof_secilen"]
    boot, ham_b = _bootstrap_seti(y, bl6, skorlar, boot_n, SEED_BOOT)
    for ref in ("nufus", "merkezilik"):
        for a in [k for k in skorlar if k not in ("nufus", "merkezilik")]:
            boot["fark"][f"{a}_eksi_{ref}"] = dg.aralik_ozeti(ham_b[(a, "isabet")] - ham_b[(ref, "isabet")])
    # --- eşik tablosu (yalnızca ana model) ve duyarlılık
    esik = esik_tablosu(olc["secilen"]["ilk10_isabet"], tc["nufus"]["ilk10_isabet"], tc["merkezilik"]["ilk10_isabet"])
    ana_e1 = esik[0]["karar"] == "geçti"
    ana_e3 = esik[2]["karar"] == "geçti"

    def duy(ad, ozel_sonuc, d, ozel_liste):
        o = olcut_seti(y, d["oof_secilen"], pi_lab, d["kat"])
        e1 = esik_gecti(o["ilk10_isabet"], ESIK_KAT * ORAN)
        e3 = bool(o["ilk10_isabet"] > tc["nufus"]["ilk10_isabet"] and o["ilk10_isabet"] > tc["merkezilik"]["ilk10_isabet"])
        return {"ad": ad, "ozellikler": [x["ad"] for x in ozel_liste], "olcutler": o, "final_tur": ozel_sonuc["final_tur"],
                "katlamalar": ozel_sonuc["katlamalar"], "tur_sayimi": ozel_sonuc["tur_sayimi"],
                "deger_asildi_1": e1, "deger_asildi_3": e3,
                "ifade_1": esik_ifadesi(ana_e1, e1), "ifade_3": esik_ifadesi(ana_e3, e3),
                "spearman_ana": float(spearman(d["oof_secilen"], skor)),
                "jaccard_ana": dg.jaccard(dg.ilk_yuzde_kumesi(d["oof_secilen"], ORAN), dg.ilk_yuzde_kumesi(skor, ORAN))}

    dyr = {"genis": duy("genişletilmiş model", s_gen, d_gen, genis)}
    if d_k is not None:
        dyr["kendi_haric"] = duy("kendi hücresi çıkarılmış model", s_k, d_k, kendi)
    ro = olcut_seti(y, d_r5["oof_secilen"], pi_lab, d_r5["kat"])
    dyr["res5"] = {"ad": "blok çözünürlüğü 5", "olcutler": ro, "final_tur": s_r5["final_tur"], "katlamalar": s_r5["katlamalar"],
                   "tur_sayimi": s_r5["tur_sayimi"], "kat_sayilari": s_r5["kat_sayilari"],
                   "deger_asildi_1": esik_gecti(ro["ilk10_isabet"], ESIK_KAT * ORAN),
                   "deger_asildi_3": bool(ro["ilk10_isabet"] > tc["nufus"]["ilk10_isabet"] and ro["ilk10_isabet"] > tc["merkezilik"]["ilk10_isabet"])}
    dyr["res5"]["ifade_1"] = esik_ifadesi(ana_e1, dyr["res5"]["deger_asildi_1"])
    dyr["res5"]["ifade_3"] = esik_ifadesi(ana_e3, dyr["res5"]["deger_asildi_3"])
    dyr["res5"]["spearman_ana"] = float(spearman(d_r5["oof_secilen"], skor))
    dyr["res5"]["jaccard_ana"] = dg.jaccard(dg.ilk_yuzde_kumesi(d_r5["oof_secilen"], ORAN), dg.ilk_yuzde_kumesi(skor, ORAN))
    # --- endeks uyumu, histogram, açıklama
    uyum = endeks_uyumu(skor, girdi["endeksler"])
    uyum_genis = endeks_uyumu(d_gen["oof_secilen"], girdi["endeksler"])
    hist = histogram_tablosu(skor, y)
    ilk10 = sorted(dg.ilk_yuzde_kumesi(skor, ORAN))
    aciklama = None
    if s_ana["final_tur"] == TUR_LOJ:
        aciklama = {"verildi": True, "ilk10_en_buyuk_katki_sayimi": ilk3_katki(d_ana["katki"], [o["ad"] for o in ana], ilk10)}
    else:
        aciklama = {"verildi": False, "neden": "Final model ağaç; hücre başına açıklama verilmez (sınırlılık)"}
    aciklama["karma_skor"] = karma_skor_bilgisi(s_ana["katlamalar"], kat6, skor, s_ana["final_tur"])
    sonuc = {
        "meta": {"is_turu": tur, "sehir": girdi["sehir"], "aday": int(n), "pozitif_hucre": int(y.sum()), "etiketsiz_hucre": int(n - y.sum()),
                 "pi_lab": pi_lab, "pozitif_kume": list(pozitif), "agac_motoru": motor, "dis_kat": DIS_KAT, "ic_kat": IC_KAT,
                 "seed": {"dis": SEED_DIS, "ic": SEED_IC, "model": SEED_MODEL, "bootstrap": SEED_BOOT, "permutation": SEED_PERM,
                          "rastgele": SEED_RASTGELE},
                 "izgara": {"lojistik_C": list(LOJ_C), "agac_ogrenme_hizi": list(AGAC_OGRENME), "agac_yaprak": list(AGAC_YAPRAK),
                            "agac_min_ornek": list(AGAC_MIN_ORNEK), "agac_islem_sayisi": AGAC_ISLEM_SAYISI},
                 "blok_res": BLOK_RES, "blok_res_duyarlilik": BLOK_RES_DUYARLILIK,
                 "blok_sayisi": {"res6": int(len(set(bl6.tolist()))), "res5": int(len(set(bl5.tolist())))},
                 "az_pozitif_esik": AZ_POZITIF, "c_degerleri": list(C_DEGERLERI), "boot_n": boot_n, "perm_tekrar": PERM_TEKRAR,
                 "rastgele_n": rastgele_n},
        "ozellikler": {"ana": [{k: v for k, v in o.items() if k != "degerler"} for o in ana],
                       "cikan": cikan,
                       "genis": [{k: v for k, v in o.items() if k != "degerler"} for o in genis],
                       "genis_cikan": genis_cikan},
        "ana": {"cv": s_ana, "olcutler": olc, "final_tur": s_ana["final_tur"]},
        "temel_cizgiler": {"rastgele": {"beklenti": ORAN, "ilk10_isabet": ras_isabet, "permutasyon_temel": ras}, **tc},
        "bootstrap": boot,
        "esik_tablosu": esik,
        "ablasyon": {"aile": abl, "ozgu": ozgu_abl},
        "endeks_uyum": {"ana": uyum, "genis": uyum_genis},
        "duyarlilik": dyr,
        "histogram": hist,
        "aciklama": aciklama,
    }
    diziler = {"kat": kat6, "kat_res5": d_r5["kat"], "oof_secilen": skor, "oof_lojistik": d_ana["oof_lojistik"], "oof_agac": d_ana["oof_agac"],
               "oof_genis": d_gen["oof_secilen"], "oof_res5": d_r5["oof_secilen"], "katki": d_ana["katki"],
               "oof_kendi_haric": (d_k["oof_secilen"] if d_k is not None else None), "ozellik_adlari": [o["ad"] for o in ana]}
    return sonuc, diziler


def karma_skor_bilgisi(katlamalar, kat, skor, final_tur):
    """Karma skor (her dış katta iç döngünün seçtiği türün skoru) ile hücre başına lojistik katkının uyumu: final tür lojistikken, seçilen türü
    lojistik OLMAYAN dış katlamalarda `katki_*` sütunları skor_ana değerini değil lojistik skoru açıklar. Katlama başına hücre sayısı ve ilk %10
    kümesindeki hücre sayısı (ilk %10 kümesi `ilk_yuzde_kumesi` ile skor_ana üzerinden)."""
    kat = np.asarray(kat)
    ilk = np.zeros(len(kat), dtype=bool)
    ilk[sorted(dg.ilk_yuzde_kumesi(skor, ORAN))] = True
    satirlar = [{"kat": int(f["kat"]), "tur": f["secilen_tur"], "n_hucre": int((kat == f["kat"]).sum()),
                 "ilk10_hucre": int((ilk & (kat == f["kat"])).sum())} for f in katlamalar]
    uyumsuz = [r for r in satirlar if r["tur"] != TUR_LOJ]
    return {"final_tur": final_tur, "katlar": satirlar, "ilk10_toplam": int(ilk.sum()),
            "uyumsuz_kat_sayisi": len(uyumsuz), "uyumsuz_hucre": int(sum(r["n_hucre"] for r in uyumsuz)),
            "uyumsuz_ilk10_hucre": int(sum(r["ilk10_hucre"] for r in uyumsuz))}


def kayit_yukle_formatsiz(df_listesi, profil, bilesenler, onek="ham_"):
    """Bir profilin endeks dosyalarından (format başına bir tane olabilir) ham sütun kayıtları. df_listesi: [(format_adi|None, DataFrame)].
    Bir bileşenin sütunu tüm dosyalarda birebir aynıysa tek kayıt (format None), değilse format başına ayrı kayıt döner."""
    out = []
    for b in bilesenler:
        col = f"{onek}{b}"
        dizi = [(f, np.asarray(d[col], dtype=float)) for f, d in df_listesi]
        if all(_esit(dizi[0][1], x[1]) for x in dizi[1:]):
            out.append({"profil": profil, "bilesen": b, "format": None, "deger": dizi[0][1]})
        else:
            for f, x in dizi:
                out.append({"profil": profil, "bilesen": b, "format": f, "deger": x})
    return out


_AD_RE = re.compile(r"^[a-z0-9_]+$")


def is_turu_dogrula(is_turu):
    """İş türü adı yalnızca küçük harf ASCII, rakam ve '_' (dosya adlarına girer)."""
    if not isinstance(is_turu, str) or not _AD_RE.match(is_turu):
        raise YerlesimHatasi(f"geçersiz iş türü adı: {is_turu!r}")
    return is_turu
