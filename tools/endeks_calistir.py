"""Faz 5 Adım 5.3b: ilgili-insan endeksi (göreli; ciro/satış/yaya sayısı değildir).
Kullanım: python tools/endeks_calistir.py --sehir istanbul [--is-turu market] [--ozet models/endeks_ozet_istanbul.json]
Okur: features/h3_ozellikler_<sehir>.parquet, features/kategori_10dk_<sehir>.parquet, models/profiller/*.json,
data/islenmis/ilce_kapsam_<sehir>.csv, (isteğe bağlı) data/ham/sinir/*.zip ilçe Türkçe adları, models/skor_<format>.parquet (Faz 2 sağlaması).
Yazar: features/endeks_<sehir>_<is_turu>[_<format>].parquet, models/endeks_ozet_<sehir>.json,
reports/endeks_hist_<sehir>_<is_turu>[_<format>].png (aynı adlı önceki endeks çıktılarının üzerine yazar; korumalı Faz 2 dosyalarına yazmaz).
Kümeleşme formu profilden okunur (kumelesme_form, karar 28; alan yoksa hata). Ağırlık ve eşik KESİNLEŞTİRMEZ.
Eşikli formlarda (kafe: C_plato) T duyarlılığı (pozitif sayımlarda p60/p75/p90) özet JSON'da profiller.<ad>.T_adaylari altındadır."""
import argparse
import json
import pathlib
import sys
import unicodedata
from collections import Counter

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import sehir as sh
from siralama import ilk_k_ortusme, spearman
from skor import bag_ozeti, katkilar

SEED, N_DENEME, K = 20261208, 1000, 20
ARALIK_ANA = (0.8, 1.2)
ARALIK_GENIS = (0.5, 1.5)
ANA_YUZDELIK = 75  # yalnızca eski A formu karşılaştırması (form_karsilastir) için; ana çalıştırma formu ve yüzdeliği profilden okur
ESIK_YUZDELIKLERI = (60, 75, 90)  # eşikli forma (C_plato) sahip profillerin duyarlılık tablosu: pozitif sayımlarda
KORUMALI_DESEN = ("skor_", "firsat_skoru", "h3_ozellikler", "kategori_10dk", "huff", "izokron")


def _dagilim(x):
    x = np.asarray(x, dtype=float)
    return {"min": float(x.min()), "p5": float(np.percentile(x, 5)), "ortanca": float(np.median(x)),
            "ortalama": float(x.mean()), "p95": float(np.percentile(x, 95)), "maks": float(x.max())}


def kimliksiz_yap(o):
    """Özet sözlüğünden hücre kimliği ve konum (h3, lat, lng) çıkarılır; sayılar ve ilçe adları kalır (git'e girecek özet dosyaları; Faz 6.4)."""
    if isinstance(o, dict):
        return {k: kimliksiz_yap(v) for k, v in o.items() if k not in ("h3", "lat", "lng")}
    if isinstance(o, (list, tuple)):
        return [kimliksiz_yap(v) for v in o]
    return o


def kaynak_ad_duzelt(ad):
    """HDX COD-AB adm2_name1 kodlama duzeltmesi: kaynakta noktali i, "i" + birlesik nokta (U+0307) olarak, noktasiz
    (U+0131) ise duz "i" olarak yazilmis (ornek: Fati+U+0307+h = Fatih, Avcilar = Avc(U+0131)lar).
    39 Istanbul ilce adinin tamami elle denetlendi."""
    gecici = "\ue000"
    s = unicodedata.normalize("NFC", str(ad)).replace("i\u0307", gecici).replace("i", "ı")
    return s.replace(gecici, "i")


def ilce_adlari(kok, kapsam_yol):
    """pcode -> (Türkçe ad | ASCII ad, ASCII ad, kapsama durumu). Türkçe ad HDX COD-AB adm2_name1 alanından."""
    kap = pd.read_csv(kapsam_yol)
    ascii_ad = dict(zip(kap["adm2_pcode"], kap["adm2_name"]))
    durum = dict(zip(kap["adm2_pcode"], kap["durum"]))
    tr = {}
    zips = sorted((kok / "data/ham/sinir").glob("*.zip"))
    if zips:
        import geopandas as gpd
        g = gpd.read_file(f"zip://{zips[0].as_posix()}!tur_admin2.shp", ignore_geometry=True,
                          columns=["adm2_pcode", "adm2_name1"])
        tr = {p: kaynak_ad_duzelt(a) for p, a in zip(g["adm2_pcode"], g["adm2_name1"])}
    return {p: (tr.get(p) or ascii_ad[p], ascii_ad[p], durum[p]) for p in ascii_ad}


def ilce_dagilimi(pcodes, adlar):
    c = Counter(adlar[p][0] if isinstance(p, str) and p in adlar else "?" for p in pcodes)
    return dict(sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def histogram(yol, ham, endeks_, baslik, k=K):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].hist(ham, bins=60, color="#4c78a8")
    ax[0].axvline(np.sort(ham)[::-1][k - 1], color="#e45756", lw=1, label=f"{k}. sıra")
    ax[0].set_xlabel("ham ağırlıklı toplam (0-1)")
    ax[0].set_ylabel("hücre sayısı")
    ax[0].set_title("Ham ağırlıklı toplam")
    ax[0].legend(frameon=False)
    ax[1].hist(endeks_, bins=50, color="#72b7b2")
    ax[1].set_xlabel("endeks (0-100, aday içi yüzdelik)")
    ax[1].set_title("Endeks (yüzdelik olduğu için düzdür)")
    fig.suptitle(f"{baslik}: göreli endeks; ciro veya yaya sayısı değildir", fontsize=10)
    fig.tight_layout()
    fig.savefig(yol, dpi=110)
    plt.close(fig)


def calistir_profil(profil, fmt, ozel, ctx):
    """Tek (iş türü, format) için tüm hesap; (parquet tablosu, özet sözlüğü) döner."""
    is_turu = profil["is_turu"]
    ad = is_turu if fmt is None else f"{is_turu}_{fmt}"
    bil = profil["bilesenler"]
    w0 = np.array([b["agirlik"] for b in bil], dtype=float)
    adlar = [b["ad"] for b in bil]
    isaret = [b["isaret"] for b in bil]
    esleme = []
    for b in bil:
        s, tur = en.sutun_coz(b, is_turu, ctx["mevcut"], fmt=fmt, kat_mevcut=ctx["kat_mevcut"])
        esleme.append({"bilesen": b["ad"], "sutun": s, "tur": tur, "isaret": b["isaret"], "agirlik": b["agirlik"]})
    d = ctx["aday"]
    ham = np.column_stack([d[e["sutun"]].to_numpy(dtype=float) for e in esleme])
    n = len(d)
    jk, ayar = en.kumelesme_ayari(profil)  # form profilden; alan yoksa/bilinmiyorsa EndeksHatasi
    kj = [] if jk is None else [jk]

    # --- eşik ve ana çalıştırma (T yalnızca eşikli formlarda; D_log1p'te yok)
    T_ana = en.kumelesme_esik(ham[:, jk], ayar) if kj else None
    B = en.bilesen_matrisi_formlu(ham, isaret, jk, ayar, T_ana)
    skor, endeks_, sira = en.endeks_hesapla(B, w0)
    ar = en.sira_araligi(B, w0, N_DENEME, SEED, *ARALIK_ANA, k=K)
    assert np.array_equal(ar["sira"], sira)
    Kt = katkilar(B, w0)
    assert np.allclose(Kt.sum(axis=1), skor)

    out = d[["h3", "lat", "lng", "adm2_pcode"]].copy()
    for j, a in enumerate(adlar):
        out[f"ham_{a}"] = ham[:, j]
    for j, a in enumerate(adlar):
        out[f"p_{a}"] = B[:, j]
    out["ham_skor"], out["endeks"], out["sira"] = skor, endeks_, sira
    out["sira_p5"], out["sira_p50"], out["sira_p95"] = ar["p5"], ar["p50"], ar["p95"]
    out["p_ilk10"], out["p_ilk20"], out["ayirt_edilemez"] = ar["p_ilk10"], ar["p_ilk20"], ar["ayirt_edilemez"]
    for j, a in enumerate(adlar):
        out[f"katki_{a}"] = Kt[:, j]

    ilk = np.argsort(sira, kind="stable")[:K]  # sira_min bağlarında stabil sıra
    ilk = ilk[np.argsort(sira[ilk], kind="stable")]
    top3 = en.en_buyuk_katkilar(Kt[ilk], adlar, 3, 3)
    ilk20 = []
    for r, i in enumerate(ilk):
        p = out.iloc[i]
        ad_tr, ad_ascii, kap = ctx["ilce"].get(p["adm2_pcode"], ("?", "?", "?"))
        ilk20.append({"sira": int(p["sira"]), "h3": p["h3"], "endeks": float(p["endeks"]),
                      "sira_p5": float(p["sira_p5"]), "sira_p50": float(p["sira_p50"]), "sira_p95": float(p["sira_p95"]),
                      "p_ilk20": float(p["p_ilk20"]), "ayirt_edilemez": bool(p["ayirt_edilemez"]),
                      "ilce": ad_tr, "ilce_ascii": ad_ascii, "ilce_kapsam": kap,
                      "lat": float(p["lat"]), "lng": float(p["lng"]), "ust3_katki": top3[r],
                      "ham": {a: float(ham[i, j]) for j, a in enumerate(adlar)}})

    # --- T duyarlılığı (yalnızca eşikli formlar; ana = profildeki yüzdelik)
    t_tablo = []
    if kj and ayar["T_kaynagi"] is not None:
        ilk_ana = set(np.argsort(-skor, kind="stable")[:K].tolist())
        xk = ham[:, jk]
        for q in sorted(set(ESIK_YUZDELIKLERI) | {ayar["yuzdelik"]}):
            T = en.kumelesme_esik(xk, ayar, q)
            Bq = en.bilesen_matrisi_formlu(ham, isaret, jk, ayar, T)
            hq, _, sq = en.endeks_hesapla(Bq, w0)
            iq = np.argsort(-hq, kind="stable")[:K]
            t_tablo.append({"yuzdelik": q, "T": T, "ana": q == ayar["yuzdelik"],
                            "T_sifir": bool(T == 0.0),
                            "aday_orani_x_le_T": float((xk <= T).mean()),
                            "T_ustu_bag_grubu_x_ge_T": int((xk >= T).sum()),
                            "ilk20_ortusme": len(ilk_ana & set(iq.tolist())) / K,
                            "spearman": spearman(skor, hq),
                            "ilk20_ilce": ilce_dagilimi(out["adm2_pcode"].to_numpy()[iq], ctx["ilce"]),
                            "ilk20_ham_kume_sayilari": [int(x) for x in ham[iq, kj[0]]]})

    # --- duyarlılık
    g = en.duyarlilik_genis(B, w0, skor, N_DENEME, SEED, *ARALIK_GENIS, k=K)
    c = en.bilesen_cikar(B, w0, skor, K)
    for x in c:
        x["bilesen"] = adlar[x.pop("indeks")]
    # --- bileşenler arası bilgi tekrarı (ham sütunlar)
    M = en.spearman_matrisi(ham)
    yuksek = en.yuksek_ciftler(M, adlar, 0.9)
    for y in yuksek:
        y["sutun_a"] = esleme[adlar.index(y["a"])]["sutun"]
        y["sutun_b"] = esleme[adlar.index(y["b"])]["sutun"]

    # --- Faz 2 sağlaması (yalnızca market)
    faz2 = None
    if ozel.get("faz2_yol") is not None and pathlib.Path(ozel["faz2_yol"]).exists():
        f2 = pd.read_parquet(ozel["faz2_yol"], columns=["h3", "skor", "sira"])
        ortak = out[["h3", "ham_skor", "endeks", "sira"]].merge(f2, on="h3", suffixes=("", "_f2"))
        top_yeni = set(out.loc[out["sira"] <= K, "h3"])
        top_f2 = set(f2.loc[f2["sira"] <= K, "h3"])
        faz2 = {"faz2_hucre": int(len(f2)), "ortak_hucre": int(len(ortak)), "yeni_hucre": n,
                "spearman_ham_skor_vs_faz2_skor": spearman(ortak["ham_skor"], ortak["skor"]),
                "spearman_sira_ortak": spearman(-ortak["sira"], -ortak["sira_f2"]),
                "ilk20_ortusme_h3": len(top_yeni & top_f2) / K,
                "yeni_ilk20_faz2_adayinda": int(len(top_yeni & set(f2["h3"]))),
                "faz2_ilk20_yeni_adayda": int(len(top_f2 & set(out["h3"])))}

    # --- yoğunlaşma ve dağılım
    nb, eb = bag_ozeti(skor)
    ozet = {"is_turu": is_turu, "format": fmt, "durum": profil["durum"], "aday": n,
            "agirliklar": {a: float(w) for a, w in zip(adlar, w0)},
            "agirlik_durumu": {b["ad"]: b["agirlik_durumu"] for b in bil},
            "esleme": esleme,
            "kumelesme": None if not kj else {
                "bilesen": adlar[jk], "form": ayar["form"], "esik_tanimi": ayar["esik_tanimi"],
                "esik_durumu": bil[jk].get("esik_durumu"), "T": T_ana},
            "ana_T": None if (not kj or ayar["T_kaynagi"] is None) else {
                "yuzdelik": ayar["yuzdelik"], "T": T_ana, "T_kaynagi": ayar["T_kaynagi"],
                "durum": bil[jk].get("esik_durumu")},
            "T_adaylari": t_tablo,
            "endeks_dagilim": _dagilim(endeks_), "ham_skor_dagilim": _dagilim(skor),
            "ham_skor_benzersiz": nb, "ham_skor_en_buyuk_bag": eb,
            "yogunlasma": en.yogunlasma(skor, K),
            "ayirt_edilemez_sayisi": int(ar["ayirt_edilemez"].sum()),
            "ilk20_p_ilk20_ge_0.5": int(((sira <= K) & (ar["p_ilk20"] >= 0.5)).sum()),
            "ilk20_p5_p95_genislik": _dagilim(np.array([r["sira_p95"] - r["sira_p5"] for r in ilk20])),
            "ilk20_ilce": ilce_dagilimi(out["adm2_pcode"].to_numpy()[ilk], ctx["ilce"]),
            "ilk20": ilk20,
            "duyarlilik_genis": {"aralik": list(ARALIK_GENIS), "deneme": N_DENEME,
                                 "spearman": _dagilim(g["spearman"]), "ilk20_ortusme": _dagilim(g["ortusme"]),
                                 "ilk20_korunan_hucre": _dagilim(g["ortusme"] * K)},
            "bilesen_cikar": c,
            "bilesen_spearman": {"adlar": adlar, "sutunlar": [e["sutun"] for e in esleme], "matris": M.tolist()},
            "yuksek_ciftler_0.9": yuksek,
            "faz2_saglama": faz2}
    return ad, out, ozet, (skor, endeks_)


def main(sehir, is_turu=None, ozet_yol=None, kok=None, yapilandirma=None, histogram_yaz=True, kimliksiz=False):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    h_yol = sh.ozellik("h3_ozellikler", sehir, kok)
    k_yol = sh.ozellik("kategori_10dk", sehir, kok)
    kap_yol = kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv"
    profil_dizin = kok / "models/profiller"
    sh.girdi_denetle(h_yol, k_yol, kap_yol, profil_dizin)
    h = pd.read_parquet(h_yol)
    kt = pd.read_parquet(k_yol)
    if not (h["h3"].to_numpy() == kt["h3"].to_numpy()).all():
        raise en.EndeksHatasi("h3_ozellikler ve kategori_10dk hücre sırası farklı")
    kat_cols = [c for c in kt.columns if c.startswith("kat10_")]
    d = pd.concat([h, kt[["adm2_pcode", "aday_f5"] + kat_cols]], axis=1)
    aday = d[d["aday_f5"]].reset_index(drop=True)
    ctx = {"aday": aday, "mevcut": set(h.columns), "kat_mevcut": set(kat_cols), "ilce": ilce_adlari(kok, kap_yol)}

    ozet_yol = pathlib.Path(ozet_yol) if ozet_yol else kok / "models" / f"endeks_ozet_{sehir}.json"
    ozet = {}
    if ozet_yol.exists():
        ozet = json.loads(ozet_yol.read_text(encoding="utf-8")).get("profiller", {})
    (kok / "reports").mkdir(exist_ok=True)
    for yol in sorted(profil_dizin.glob("*.json")):
        profil = en.profil_oku(yol)
        if is_turu and profil["is_turu"] != is_turu:
            continue
        for fmt in en.profil_formatlari(profil):
            ozel = {"faz2_yol": (kok / "models" / f"skor_{fmt}.parquet") if (profil["is_turu"] == "market" and fmt) else None}
            ad, out, oz, (skor, endeks_) = calistir_profil(profil, fmt, ozel, ctx)
            hedef = kok / "features" / f"endeks_{sehir}_{ad}.parquet"
            if any(x in hedef.name for x in KORUMALI_DESEN):
                raise en.EndeksHatasi(f"korumalı dosya adı: {hedef.name}")
            out.to_parquet(hedef, index=False)
            if histogram_yaz:
                histogram(kok / "reports" / f"endeks_hist_{sehir}_{ad}.png", skor, endeks_, f"{sehir} {ad}")
            ozet[ad] = kimliksiz_yap(oz) if kimliksiz else oz       # kimliksiz: özet dosyasında hücre kimliği ve konum yok
            f = oz["faz2_saglama"]
            print(ad, "aday", oz["aday"], "ayirt", oz["ayirt_edilemez_sayisi"],
                  "genis_sp_ort", round(oz["duyarlilik_genis"]["spearman"]["ortanca"], 3),
                  "faz2_sp", None if not f else round(f["spearman_ham_skor_vs_faz2_skor"], 3), flush=True)
    meta = {"sehir": sehir, "seed": SEED, "deneme": N_DENEME, "k": K, "aralik_ana": list(ARALIK_ANA),
            "aralik_genis": list(ARALIK_GENIS), "esik_duyarlilik_yuzdelikleri": list(ESIK_YUZDELIKLERI),
            "kumelesme_formu": "profilden okunur (kumelesme_form; karar 28)", "aday_kurali": "aday_f5 (karar 24)",
            "uyari": "Göreli endeks; ciro/satış/yaya sayısı değildir. Ağırlıklar kalibre edilmedi; üç profil geçici onaylı. Kümeleşme formu kullanıcı kararıdır (karar 28); kafe eşiği T 'varsayilan' durumundadır."}
    ozet_yol.write_text(json.dumps({"meta": meta, "profiller": ozet}, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


def _baglam(sehir, kok):
    """main ile aynı girdi bağlamı (aday tablosu, sütun kümeleri, ilçe adları); yalnızca okur."""
    h = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok))
    kt = pd.read_parquet(sh.ozellik("kategori_10dk", sehir, kok))
    if not (h["h3"].to_numpy() == kt["h3"].to_numpy()).all():
        raise en.EndeksHatasi("h3_ozellikler ve kategori_10dk hücre sırası farklı")
    kat_cols = [c for c in kt.columns if c.startswith("kat10_")]
    d = pd.concat([h, kt[["adm2_pcode", "aday_f5"] + kat_cols]], axis=1)
    aday = d[d["aday_f5"]].reset_index(drop=True)
    return {"aday": aday, "mevcut": set(h.columns), "kat_mevcut": set(kat_cols),
            "ilce": ilce_adlari(kok, kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv")}


def _form_sonuc(ham, isaret, w0, kj, form, T, ana_skor, ana_sira, x, ctx, adm2):
    """Tek form için: ana çalıştırmaya göre Spearman/ilk 20 örtüşmesi, en yoğun %1 sıra ortancası, ilk 20 ilçe dağılımı."""
    cols = []
    for j, s in enumerate(isaret):
        if j == kj:
            cols.append(en.yuzdelik_sira(en.kumelesme_form(ham[:, j], form, T)))
        else:
            cols.append(en.bilesen_normalize_isaretli(ham[:, j], s))
    B = np.column_stack(cols)
    skor, _, sira = en.endeks_hesapla(B, w0)
    ilk = np.argsort(-skor, kind="stable")[:K]
    ilk_ana = set(np.argsort(-ana_skor, kind="stable")[:K].tolist())
    med, iyi, m = en.en_yogun_yuzde_siralari(x, sira, 0.01)
    return B[:, kj], skor, sira, {
        "T": None if T is None else float(T),
        "spearman_ana": spearman(ana_skor, skor), "ilk20_ortusme_ana": len(ilk_ana & set(ilk.tolist())) / K,
        "yogun_yuzde1": {"hucre": m, "sira_ortanca": med, "en_iyi_sira": iyi},
        "ilk20_sayim": [int(v) for v in x[ilk]], "ilk20_ilce": ilce_dagilimi(adm2[ilk], ctx["ilce"])}


def form_karsilastir(sehir, ozet_yol=None, kok=None):
    """Kümeleşme tanı tablosu (her aday T için) ve A/B/C/D form karşılaştırması. Yalnızca
    models/endeks_form_karsilastirma_<sehir>.json yazar; ana endeks dosyalarına ve profillere dokunmaz.
    Form ve T SEÇİLMEZ."""
    sh.sehir_bilgi(sehir)
    kok = pathlib.Path(kok) if kok else sh.KOK
    ctx = _baglam(sehir, kok)
    aday = ctx["aday"]
    adm2 = aday["adm2_pcode"].to_numpy()
    sonuc = {"meta": {"sehir": sehir, "seed": SEED, "k": K, "aday": int(len(aday)),
                      "formlar": {
                          "A": "mevcut: eşikte tepe, g(x)=x (x<=T), 2T-x (x>T); T = aday hücrelerde p75",
                          "B": "tepe (A ile aynı form); T = yalnızca sayımı > 0 olan aday hücrelerde p75",
                          "C": "plato: g(x)=min(x, T); T = sayımı > 0 olanlarda p75; doygunluktan sonra artış durur, düşmez",
                          "D": "monoton yumuşak: g(x)=log(1+x); doygunluk yok, T kullanılmaz"},
                      "uyari": "Karşılaştırmadır; form ve T seçilmedi (kullanıcı kararı). Ağırlıklar profildedir, değiştirilmedi.",
                      "yogun_yuzde1_tanimi": "sayımı en yüksek ceil(0,01 x aday) hücre (bağlarda hücre sırası); sıra = ilgili formun sırası"},
              "tani": {}, "form": {}}
    for yol in sorted((kok / "models/profiller").glob("*.json")):
        profil = en.profil_oku(yol)
        if not any(b["isaret"] == "kumelesme" for b in profil["bilesenler"]):
            continue
        is_turu = profil["is_turu"]
        bil = profil["bilesenler"]
        w0 = np.array([b["agirlik"] for b in bil], dtype=float)
        adlar = [b["ad"] for b in bil]
        isaret = [b["isaret"] for b in bil]
        esl = [en.sutun_coz(b, is_turu, ctx["mevcut"], fmt=None, kat_mevcut=ctx["kat_mevcut"])[0] for b in bil]
        ham = np.column_stack([aday[s].to_numpy(dtype=float) for s in esl])
        kj = isaret.index("kumelesme")
        x = ham[:, kj]
        n = len(x)
        # --- ana (mevcut form, p75 başlangıç) referansı
        tad = en.t_adaylari(x)
        T_ana = tad[ANA_YUZDELIK]
        Bana = en.bilesen_matrisi(ham, isaret, T=T_ana)
        ana_skor, _, ana_sira = en.endeks_hesapla(Bana, w0)
        farkli = sorted(np.unique(x).tolist())
        poz = x[x > 0]
        dagilim = {"sifir_hucre": int((x == 0).sum()), "sifir_payi": float((x == 0).mean()),
                   "pay_x": {str(int(v)): float((x == v).mean()) for v in farkli[:10]},
                   "yuzdelik": {f"p{q}": float(np.percentile(x, q)) for q in (50, 75, 90, 95, 99)},
                   "maks": float(x.max()), "pozitif_hucre": int(len(poz)),
                   "pozitif_p75": en.t_pozitif(x, 75)}
        tani_T = []
        for q, T in tad.items():
            Bq = en.bilesen_matrisi(ham, isaret, T=T)
            skor_q, _, sira_q = en.endeks_hesapla(Bq, w0)
            bq = Bq[:, kj]
            sira_sirali = np.argsort(sira_q, kind="stable")
            e20, e100, e500 = (sira_sirali[:m] for m in (20, 100, 500))
            med, iyi, m1 = en.en_yogun_yuzde_siralari(x, sira_q, 0.01)
            sayimlar = list(farkli[:10]) + [v for v in (2 * T, float(np.percentile(x, 99)), x.max()) if v not in farkli[:10]]
            g0 = float(bq[x == 0][0]) if (x == 0).any() else None
            x2t = x == 2 * T
            ust2t = x > 2 * T
            top10 = np.argsort(-x, kind="stable")[:10]
            tani_T.append({
                "yuzdelik": q, "T": T, "ana": q == ANA_YUZDELIK, "T_tam_sayi": bool(float(T).is_integer()),
                "sayim_normalize": en.sayim_normalize_tablosu(x, bq, sorted(set(sayimlar))),
                "x_eq_T_hucre": int((x == T).sum()), "x_eq_T_payi": float((x == T).mean()),
                "ilk20_x_eq_T": int((x[e20] == T).sum()), "ilk100_x_eq_T": int((x[e100] == T).sum()),
                "ilk500_x_eq_T": int((x[e500] == T).sum()),
                "yogun_yuzde1": {"hucre": m1, "sira_ortanca": med, "en_iyi_sira": iyi,
                                 "sira_ortanca_oran": med / n},
                "en_yuksek10_sayim": [int(v) for v in x[top10]], "en_yuksek10_sira": [int(v) for v in sira_q[top10]],
                "g0_normalize": g0,
                "x_eq_2T_hucre": int(x2t.sum()), "x_eq_2T_normalize": float(bq[x2t][0]) if x2t.any() else None,
                "x_gt_2T_hucre": int(ust2t.sum()),
                "x_gt_2T_normalize_maks": float(bq[ust2t].max()) if ust2t.any() else None,
                "x_gt_2T_sira_ortanca": float(np.median(sira_q[ust2t])) if ust2t.any() else None,
                "x_le_T_pozitif_sira_ortanca": float(np.median(sira_q[(x > 0) & (x <= T)])) if ((x > 0) & (x <= T)).any() else None,
            })
        sonuc["tani"][is_turu] = {"sutun": esl[kj], "aday": n, "sayim_dagilimi": dagilim, "T": tani_T}
        # --- form karşılaştırması
        Tpoz = en.t_pozitif(x, 75)
        formT = {"A": T_ana, "B": Tpoz, "C": Tpoz, "D": None}
        fs = {}
        for f in en.FORMLAR:
            bk, skor_f, sira_f, r = _form_sonuc(ham, isaret, w0, kj, f, formT[f], ana_skor, ana_sira, x, ctx, adm2)
            sayimlar = sorted(set(list(farkli[:10]) + [float(np.percentile(x, 99)), float(x.max())]))
            r["sayim_normalize"] = en.sayim_normalize_tablosu(x, bk, sayimlar)
            fs[f] = r
        sonuc["form"][is_turu] = fs
        print(is_turu, "tani+form tamam", flush=True)
    yol = pathlib.Path(ozet_yol) if ozet_yol else kok / "models" / f"endeks_form_karsilastirma_{sehir}.json"
    yol.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    return sonuc


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    sh.arg_ekle(ap)
    ap.add_argument("--is-turu", default=None, help="yalnızca bu iş türü (varsayılan hepsi)")
    ap.add_argument("--ozet", default=None, help="özet JSON yolu (varsayılan models/endeks_ozet_<sehir>.json)")
    ap.add_argument("--kimliksiz", action="store_true", help="özet JSON'a hücre kimliği ve konum yazma (git'e girecek özet; hücre düzeyi çıktı features/ altında kalır)")
    ap.add_argument("--form-karsilastir", action="store_true",
                    help="yalnızca kümeleşme tanısı ve A/B/C/D form karşılaştırması (models/endeks_form_karsilastirma_<sehir>.json); ana çıktılara yazmaz")
    a = ap.parse_args()
    try:
        if a.form_karsilastir:
            form_karsilastir(a.sehir, kok=a.kok)
        else:
            main(a.sehir, a.is_turu, a.ozet, a.kok, a.yapilandirma, kimliksiz=a.kimliksiz)
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi) as hata:
        sh.hata_cik(hata)
