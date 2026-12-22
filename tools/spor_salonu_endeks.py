"""Faz 6.2b (2. adım): spor salonu sütunları, endeks, ölçümler ve kalite kontrolü örneği. Göreli endeks; ciro, satış veya yaya sayısı DEĞİLDİR.
Yöntem mevcut endeks yoludur (tools/endeks_calistir.calistir_profil); yeni yöntem yok. Profil onaylıdır (karar 54), ağırlıklar değişmez.

Kullanım (hepsi var olan çıktının üzerine YAZMAZ):
  python tools/spor_salonu_endeks.py --sehir istanbul --hesapla       # sütunlar + endeks + ölçümler + özet JSON
  python tools/spor_salonu_endeks.py --sehir istanbul --ornek         # 50 örnek (seed 20261221) -> gecici/spor_salonu/ornek_<şehir>.csv (adlı, git dışı)
  python tools/spor_salonu_endeks.py --sehir istanbul --kontrol-tablosu   # ajan ön etiketleriyle adlı kontrol tablosu (git dışı)
  python tools/spor_salonu_endeks.py --sehir istanbul --dogrula       # sütunları ve endeksi bağımsız yeniden hesapla (dosya yazmaz)

Okur: features/h3_ozellikler_<şehir>.parquet, features/kategori_10dk_<şehir>.parquet, data/ham/overture/places_<şehir>_bbox_<sürüm>.parquet,
models/profiller_v2/spor_salonu.json, mevcut endeks dosyaları (yalnızca karşılaştırma).
Yazar (yalnızca yeni dosyalar): features/spor_salonu_ozellik_<şehir>.parquet, features/endeks_<şehir>_spor_salonu.parquet (git dışı),
models/endeks_ozet_spor_salonu_<şehir>.json (hücre kimliği yok), reports/endeks_hist_<şehir>_spor_salonu.png.
Ad sütunu yalnızca --ornek adımında ve yalnızca örnek kayıtları için okunur; adlar yalnızca git dışı dosyalara yazılır (kural 14)."""
import argparse
import hashlib
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import endeks_calistir as ec
import sehir as sh
import yerlesim_pozitif as yp
from izokron import yurume_esigi_m
from kategori_ozellik import kategori_say, kume_ayikla
from siralama import ilk_k_ortusme, spearman

PROFIL = "models/profiller_v2/spor_salonu.json"
IS_TURU = "spor_salonu"
SEED_ORNEK = 20261221   # tasks/faz6-spor-salonu-kalite-kurali.md (örnekten önce kayıtlı)
SEED_UYGUN = 20261222
ORNEK_N, UYGUN_N = 50, 10
HEDEF = "gym"
KAPALI = "permanently_closed"
OZELLIK_AD = ("ofis_yogunlugu", "ulasim", "rakip")
ESKI_EKS = {"ofis_yogunlugu": "kat10_ticari_ofis_ofis_yogunlugu", "ulasim": "kat10_ticari_ofis_ulasim"}
DIGER = {"market_tek": "endeks_market_tek_{s}", "kafe_restoran": "endeks_{s}_kafe_restoran",
         "ticari_ofis": "endeks_{s}_ticari_ofis", "yazilim_ofisi": "endeks_{s}_yazilim_ofisi"}
GECICI = "gecici/spor_salonu"
KONTROL = "reports/spor-salonu-kontrol-{s}.md"


class SporSalonuHatasi(RuntimeError):
    """Sağlama tutmadı ya da çıktı çakışması."""


def yollar(sehir, kok=None):
    k = pathlib.Path(kok) if kok else sh.KOK
    return {"kok": k, "profil": k / PROFIL,
            "ozellik": k / "features" / f"spor_salonu_ozellik_{sehir}.parquet",
            "endeks": k / "features" / f"endeks_{sehir}_spor_salonu.parquet",
            "ozet": k / "models" / f"endeks_ozet_spor_salonu_{sehir}.json",
            "kalite": k / "models" / f"kalite_kontrol_spor_salonu_{sehir}.json",
            "ek": k / "models" / f"endeks_ek_olcum_spor_salonu_{sehir}.json",
            "hist": k / "reports" / f"endeks_hist_{sehir}_spor_salonu.png",
            "sayim": k / "models" / f"spor_salonu_sayim_{sehir}.json",
            "ornek": k / GECICI / f"ornek_{sehir}.csv", "etiket": k / GECICI / f"on_etiket_{sehir}.json",
            "kontrol": k / KONTROL.format(s=sehir)}


# ---------------------------------------------------------------- sütunlar
def kume_sutunlari(profil):
    """Profil bileşenlerinden {ad: kategori demeti} (yalnızca 'uretilecek' bileşenler; mevcut kume_ayikla ile)."""
    return {b["ad"]: kume_ayikla(b["tanim"]) for b in profil["bilesenler"] if b["veri_durumu"] == "uretilecek"}


def sutun_adi(ad):
    return f"kat10_{IS_TURU}_{ad}"


def sayim_uret(lat, lng, poi_lat, poi_lng, kategori, durum, kumeler, r_m):
    """Her küme için hedef başına r_m içi sayım. Rakip kümesinde (gym) kalıcı kapalı kayıtlar sayılmaz (bu sürümde 0 kayıt)."""
    kategori = np.asarray(kategori, dtype=object)
    durum = np.asarray(durum, dtype=object)
    sonuc = {}
    for ad, kume in kumeler.items():
        if ad == "rakip":
            m = ~(durum == KAPALI)
            s = kategori_say(lat, lng, np.asarray(poi_lat)[m], np.asarray(poi_lng)[m], kategori[m], {ad: kume}, r_m)
        else:
            s = kategori_say(lat, lng, poi_lat, poi_lng, kategori, {ad: kume}, r_m)
        sonuc[ad] = s[ad]
    return sonuc


def ozellik_hesapla(sehir, kok, profil, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM):
    """features/kategori_10dk (hücre merkezleri) + Overture places -> DataFrame(h3, üç sütun), mevcut ticari ofis sütunlarıyla eşitlik denetimi."""
    import geopandas as gpd
    pl_yol = sh.places_parquet(sehir, overture_surum, kok)
    kat_yol = sh.ozellik("kategori_10dk", sehir, kok)
    sh.girdi_denetle(pl_yol, kat_yol)
    pl = gpd.read_parquet(pl_yol, columns=["geometry", "taxonomy", "operating_status"])
    kt = pd.read_parquet(kat_yol)
    kategori = np.array([x.get("primary") if isinstance(x, dict) else None for x in pl["taxonomy"]], dtype=object)
    durum = pl["operating_status"].to_numpy(dtype=object)
    kumeler = kume_sutunlari(profil)
    if set(kumeler) != set(OZELLIK_AD) or kumeler["rakip"] != (HEDEF,):
        raise SporSalonuHatasi(f"profil kümeleri beklenenden farklı: {kumeler}")
    s = sayim_uret(kt["lat"].to_numpy(), kt["lng"].to_numpy(), pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy(), kategori, durum,
                   kumeler, yurume_esigi_m(10))
    out = pd.DataFrame({"h3": kt["h3"].to_numpy()})
    for ad in OZELLIK_AD:
        out[sutun_adi(ad)] = s[ad].astype("int64")
    esit = {}
    for ad, eski in ESKI_EKS.items():
        esit[sutun_adi(ad)] = {"eski_sutun": eski, "tam_esit": bool(np.array_equal(out[sutun_adi(ad)].to_numpy(), kt[eski].to_numpy()))}
        if not esit[sutun_adi(ad)]["tam_esit"]:
            raise SporSalonuHatasi(f"{sutun_adi(ad)} ile {eski} eşit değil")
    return out, kt, esit


# ---------------------------------------------------------------- ölçümler
def _ilk(sira, k):
    return np.argsort(sira, kind="stable")[:k]


def benzerlik(ham_yeni, ham_diger, k_listesi):
    """Spearman (ham skor) ve ilk-k ortaklığı (adet)."""
    r = {"spearman": spearman(ham_yeni, ham_diger)}
    for ad, k in k_listesi.items():
        r[f"ilk_{ad}"] = int(round(ilk_k_ortusme(ham_yeni, ham_diger, k) * k))
    return r


def olcumler(out, aday, ctx_ilce, kok, sehir):
    """Histogram dışındaki ölçümler: diğer dört endeksle benzerlik, ilk 10 ilçe dağılımı, dağılım karşılaştırması."""
    n = len(out)
    ky = int(np.floor(n * 0.10 + 1e-9))
    kl = {"10": 10, "20": 20, "yuzde10": ky}
    ham = out["ham_skor"].to_numpy()
    sonuc = {"ilk_yuzde10_hucre": ky, "diger_endeksler": {}}
    for ad, kalip in DIGER.items():
        yol = kok / "features" / (kalip.format(s=sehir) + ".parquet")
        d = pd.read_parquet(yol, columns=["h3", "ham_skor", "sira"]).set_index("h3").loc[out["h3"]]
        if len(d) != n:
            raise SporSalonuHatasi(f"{ad}: hücre kümesi farklı")
        b = benzerlik(ham, d["ham_skor"].to_numpy(), kl)
        b["ham_skor_p5_p50_p95"] = [float(np.percentile(d["ham_skor"], q)) for q in (5, 50, 95)]
        sonuc["diger_endeksler"][ad] = b
    nuf = aday["nufus_10dk"].to_numpy(dtype=float)
    sonuc["yalniz_nufus_10dk"] = benzerlik(ham, nuf, kl)
    sira = out["sira"].to_numpy()
    i10 = _ilk(sira, 10)
    sonuc["ilk10_ilce"] = ec.ilce_dagilimi(out["adm2_pcode"].to_numpy()[i10], ctx_ilce)
    sonuc["ilk10_rakip_sayilari"] = [int(x) for x in out["ham_rakip"].to_numpy()[i10]]
    sonuc["ilk10_sira_p5_p50_p95"] = [[float(out[c].to_numpy()[i]) for c in ("sira_p5", "sira_p50", "sira_p95")] for i in i10]
    sonuc["ilk10_ilk10_orani"] = [float(x) for x in out["p_ilk10"].to_numpy()[i10]]
    sonuc["ilk10_sira"] = [int(x) for x in sira[i10]]
    # aday hücrelerde rakip sıfır payı ve ilk %10 / ilk 10 içindeki payı (bilgi)
    r = out["ham_rakip"].to_numpy()
    iy = _ilk(sira, ky)
    sonuc["rakip_sifir"] = {"aday": float((r == 0).mean()), "ilk_yuzde10": float((r[iy] == 0).mean()), "ilk10": float((r[i10] == 0).mean())}
    # ilçe yoğunlaşması: ilk %10'un ilk 5 ilçesi
    sonuc["ilk_yuzde10_ilce_ilk5"] = dict(list(ec.ilce_dagilimi(out["adm2_pcode"].to_numpy()[iy], ctx_ilce).items())[:5])
    return sonuc


def ozet_temizle(oz):
    """Hücre kimliği ve konum çıkarılır (özet yalnızca sayı ve ilçe)."""
    oz = json.loads(json.dumps(oz, default=float))
    for r in oz["ilk20"]:
        for a in ("h3", "lat", "lng"):
            r.pop(a, None)
    return oz


# ---------------------------------------------------------------- hesapla
def hesapla(sehir, kok=None, yapilandirma=None):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    y = yollar(sehir, kok)
    kok = y["kok"]
    for a in ("ozellik", "endeks", "ozet", "hist"):
        if y[a].exists():
            raise SporSalonuHatasi(f"çıktı var, üzerine yazılmaz: {y[a].relative_to(kok).as_posix()}")
    profil = en.profil_oku(y["profil"])  # yalnızca onaylı profil
    oz_df, kt, esit = ozellik_hesapla(sehir, kok, profil)
    ctx = ec._baglam(sehir, kok)
    aday = ctx["aday"].copy()
    ix = oz_df.set_index("h3")
    for ad in OZELLIK_AD:
        c = sutun_adi(ad)
        aday[c] = ix[c].loc[aday["h3"]].to_numpy()
    ctx["aday"] = aday
    ctx["kat_mevcut"] = set(ctx["kat_mevcut"]) | {sutun_adi(a) for a in OZELLIK_AD}
    ad, out, oz, (skor, endeks_) = ec.calistir_profil(profil, None, {"faz2_yol": None}, ctx)
    # sayım dosyasıyla tutarlılık
    sy = json.loads(y["sayim"].read_text(encoding="utf-8"))
    r = out["ham_rakip"].to_numpy()
    tutarlilik = {"aday": bool(len(out) == sy["aday_hucre"]), "sifir": bool(int((r == 0).sum()) == sy["aday_10dk_sifir"]),
                  "ortalama": bool(abs(float(r.mean()) - sy["aday_10dk_ortalama"]) < 1e-9), "maks": bool(int(r.max()) == sy["aday_10dk_maks"]),
                  "kayit_aday_hucrede": sy["kayit_aday_hucrede"]}
    if not all(v for k, v in tutarlilik.items() if k != "kayit_aday_hucrede"):
        raise SporSalonuHatasi(f"sayım dosyasıyla tutarsız: {tutarlilik}")
    olc = olcumler(out, aday, ctx["ilce"], kok, sehir)
    oz_df.to_parquet(y["ozellik"], index=False)
    out.to_parquet(y["endeks"], index=False)
    ec.histogram(y["hist"], skor, endeks_, f"{sehir} spor salonu")
    dosya_sha = hashlib.sha256(y["endeks"].read_bytes()).hexdigest()
    ozet = {"meta": {"sehir": sehir, "is_turu": IS_TURU, "profil": PROFIL, "profil_durum": profil["durum"], "onay_tarihi": profil["onay_tarihi"],
                     "seed": ec.SEED, "deneme": ec.N_DENEME, "aralik_ana": list(ec.ARALIK_ANA), "aralik_genis": list(ec.ARALIK_GENIS),
                     "rakip_tanimi": "yalnızca Overture taxonomy.primary = gym (kalıcı kapalı sayılmaz)",
                     "uyari": ("Göreli endeks; ciro, satış veya yaya sayısı değildir. Yaya akışı testine girmedi; göreli, doğrulanmamış bir "
                               "ön eleme göstergesidir. Ağırlıklar varsayılan ve kaynaksızdır (karar 54)."),
                     "ozellik_esitligi": esit, "sayim_tutarliligi": tutarlilik, "endeks_dosyasi_sha256": dosya_sha},
             "endeks": ozet_temizle(oz), "olcumler": olc}
    y["ozet"].write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


def ek_olcum(sehir, kok=None):
    """Ek ölçümler (yeni dosya; özet JSON'a dokunmaz): ilk 100 ve ilk 500 ortaklığı (diğer dört endeks ve yalnızca nufus_10dk),
    ham skorun eşit genişlikli 10 dilimdeki hücre sayısı (dar aralıkta toplanma kontrolü), rakip sayısı sınıflarına göre sıra ortancası."""
    y = yollar(sehir, kok)
    kok = y["kok"]
    if y["ek"].exists():
        raise SporSalonuHatasi(f"çıktı var, üzerine yazılmaz: {y['ek'].name}")
    e = pd.read_parquet(y["endeks"])
    h = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok), columns=["h3", "nufus_10dk"]).set_index("h3").loc[e["h3"]]
    ham = e["ham_skor"].to_numpy()
    n = len(e)
    kl = {"100": 100, "500": 500}
    sonuc = {"aday": n, "diger_endeksler": {}}
    for ad, kalip in DIGER.items():
        d = pd.read_parquet(kok / "features" / (kalip.format(s=sehir) + ".parquet"), columns=["h3", "ham_skor"]).set_index("h3").loc[e["h3"]]
        sonuc["diger_endeksler"][ad] = {f"ilk_{a}": int(round(ilk_k_ortusme(ham, d["ham_skor"].to_numpy(), k) * k)) for a, k in kl.items()}
    sonuc["yalniz_nufus_10dk"] = {f"ilk_{a}": int(round(ilk_k_ortusme(ham, h["nufus_10dk"].to_numpy(dtype=float), k) * k)) for a, k in kl.items()}
    sayi, kenar = np.histogram(ham, bins=10)
    sonuc["ham_skor_10_dilim"] = {"kenarlar": [float(x) for x in kenar], "hucre": [int(x) for x in sayi],
                                  "en_kalabalik_dilim_payi": float(sayi.max() / n)}
    r = e["ham_rakip"].to_numpy()
    sira = e["sira"].to_numpy()
    sinif = {"0": r == 0, "1-2": (r >= 1) & (r <= 2), "3-7": (r >= 3) & (r <= 7), "8+": r >= 8}
    sonuc["rakip_sinifina_gore_sira"] = {k: {"hucre": int(m.sum()), "sira_ortanca": float(np.median(sira[m])),
                                              "ilk_yuzde10_payi": float((sira[m] <= int(np.floor(n * 0.10 + 1e-9))).mean())} for k, m in sinif.items()}
    y["ek"].write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    return sonuc


# ---------------------------------------------------------------- bağımsız doğrulama (dosya yazmaz)
def dogrula(sehir, kok=None):
    """Sütunları BallTree ile, nokta endeksini 5 hücrede elle (yüzdelik + ağırlıklı toplam) yeniden hesaplar; sayım dosyasıyla karşılaştırır."""
    from sklearn.neighbors import BallTree
    import geopandas as gpd
    from mesafe import YARICAP_M
    y = yollar(sehir, kok)
    kok = y["kok"]
    profil = en.profil_oku(y["profil"])
    oz = pd.read_parquet(y["ozellik"])
    e = pd.read_parquet(y["endeks"])
    pl = gpd.read_parquet(sh.places_parquet(sehir, sh.VARSAYILAN_OVERTURE_SURUM, kok), columns=["geometry", "taxonomy", "operating_status"])
    kt = pd.read_parquet(sh.ozellik("kategori_10dk", sehir, kok), columns=["h3", "lat", "lng"])
    kategori = np.array([x.get("primary") if isinstance(x, dict) else None for x in pl["taxonomy"]], dtype=object)
    r10 = yurume_esigi_m(10)
    kumeler = kume_sutunlari(profil)
    rng = np.random.default_rng(20261223)
    idx = np.sort(rng.choice(len(kt), 300, replace=False))
    hedef = np.radians(kt[["lat", "lng"]].to_numpy()[idx])
    fark = {}
    for ad, kume in kumeler.items():
        m = np.isin(kategori, list(kume))
        agac = BallTree(np.radians(np.column_stack([pl.geometry.y.to_numpy()[m], pl.geometry.x.to_numpy()[m]])), metric="haversine")
        b = agac.query_radius(hedef, r10 / YARICAP_M, count_only=True)
        fark[ad] = int((b != oz[sutun_adi(ad)].to_numpy()[idx]).sum())
    # nokta endeksi: bileşen yüzdeliklerini ham sütunlardan numpy ile yeniden kur
    w = np.array([b["agirlik"] for b in profil["bilesenler"]])
    isaret = [b["isaret"] for b in profil["bilesenler"]]
    ham = np.column_stack([e[f"ham_{b['ad']}"].to_numpy(dtype=float) for b in profil["bilesenler"]])
    n = len(e)
    P = np.empty_like(ham)
    for j in range(ham.shape[1]):
        # yüzdelik: (altındaki + 0,5 x eşit) / n; siralama.yuzdelik_sira ile aynı tanım denetlenir aşağıda
        x = ham[:, j]
        s = np.sort(x)
        alt = np.searchsorted(s, x, side="left")
        ust = np.searchsorted(s, x, side="right")
        P[:, j] = (alt + ust - 1) / 2.0 / (n - 1)
    P = np.where(np.array(isaret) == "-", 1.0 - P, P)
    ham_skor = P @ w
    sapma = float(np.abs(ham_skor - e["ham_skor"].to_numpy()).max())
    ornek_h = rng.choice(n, 5, replace=False)
    return {"sutun_uyumsuz_hucre": fark, "ornek_hucre": 300, "nokta_endeks_en_buyuk_fark": sapma,
            "nokta_endeks_hucre": [int(i) for i in ornek_h],
            "nokta_endeks_ornek": [{"sira": int(e["sira"].iloc[i]), "elle": float(ham_skor[i]), "dosya": float(e["ham_skor"].iloc[i])} for i in ornek_h],
            "tuttu": bool(all(v == 0 for v in fark.values()) and sapma < 1e-9)}


# ---------------------------------------------------------------- kalite kontrolü örneği
def evren(kategori, durum):
    """Evren maskesi: taxonomy.primary = gym ve kalıcı kapalı değil."""
    return (np.asarray(kategori, dtype=object) == HEDEF) & ~(np.asarray(durum, dtype=object) == KAPALI)


def ornek_cek(sehir, kok=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM):
    """Kural dosyasındaki evren ve seed ile 50 kayıt; adlı CSV gecici/spor_salonu/ (git dışı)."""
    y = yollar(sehir, kok)
    if y["ornek"].exists():
        raise SporSalonuHatasi(f"çıktı var, üzerine yazılmaz: {y['ornek'].name}")
    pl = pd.read_parquet(sh.places_parquet(sehir, overture_surum, y["kok"]),
                         columns=["id", "taxonomy", "operating_status", "confidence", "names"])
    kategori = np.array([x.get("primary") if isinstance(x, dict) else None for x in pl["taxonomy"]], dtype=object)
    m = evren(kategori, pl["operating_status"].to_numpy(dtype=object))
    ev = pl[m].reset_index(drop=True)
    sec = yp.ornek_sec(ev["id"], ORNEK_N, SEED_ORNEK)
    e = ev.set_index("id").loc[sec]
    ad = [((n or {}).get("primary") if isinstance(n, dict) else None) or "(adsız)" for n in e["names"]]
    alt = ["|".join((t or {}).get("alternates") or []) if isinstance(t, dict) else "" for t in e["taxonomy"]]
    df = pd.DataFrame({"no": range(1, len(sec) + 1), "id": sec, "ad": ad, "kategori": [t.get("primary") for t in e["taxonomy"]],
                       "confidence": e["confidence"].to_numpy(), "alternates": alt})
    y["ornek"].parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(y["ornek"], index=False, encoding="utf-8")
    return {"evren": int(len(ev)), "ornek": int(len(df)), "kimlik_sha256": hashlib.sha256("\n".join(sec).encode()).hexdigest()}


def _md_kacis(s):
    return str(s).replace("|", "/").replace("\n", " ")


def kontrol_tablosu(sehir, kok=None):
    """Adlı kontrol tablosu (git dışı): no, id, ad, kategori, confidence, ajan ön etiketi, gerekçe, boş kullanıcı etiketi sütunu."""
    y = yollar(sehir, kok)
    d = pd.read_csv(y["ornek"])
    et = json.loads(y["etiket"].read_text(encoding="utf-8"))
    if sorted(int(k) for k in et) != list(d["no"]):
        raise SporSalonuHatasi("ön etiketler 1..50 ile eşleşmiyor")
    etiket = [et[str(no)][0] for no in d["no"]]
    gerekce = [et[str(no)][1] for no in d["no"]]
    if any(e not in yp.ETIKETLER for e in etiket):
        raise SporSalonuHatasi("geçersiz etiket")
    alt = yp.uygun_ornek(list(d["no"]), etiket, UYGUN_N, SEED_UYGUN)
    sayim = yp.etiket_sayimi(etiket)
    satir = ["| no | gösterim | id | ad | kategori | confidence | alternates | ajan ön etiketi | gerekçe | kullanıcı etiketi |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in d.iterrows():
        satir.append(f"| {r['no']} | {'x' if r['no'] in alt else ''} | {r['id']} | {_md_kacis(r['ad'])} | {r['kategori']} | {r['confidence']:.2f} | "
                     f"{_md_kacis(r['alternates']) if isinstance(r['alternates'], str) else ''} | {etiket[i]} | {_md_kacis(gerekce[i])} |  |")
    metin = ("# Spor salonu kalite kontrolü, İstanbul: kullanıcı kontrol tablosu\n\n"
             "**Bu dosya işletme adı içerir ve git dışıdır (kural 14); depoya girmez.** Kural: `tasks/faz6-spor-salonu-kalite-kurali.md` "
             f"(seed {SEED_ORNEK}, 50 kayıt, eşik 40/50). Ajan etiketi ön etikettir; kullanıcı etiketi farklıysa kullanıcınınki geçerlidir. "
             "**40/50 kararı verilmedi; kullanıcı kontrolü bekliyor.** Bu bir makullük testidir, kanıt değildir.\n\n"
             "Etiketler: uygun = ad ve kategoriden aletli çalışma sunan spor salonu; şüpheli = anlaşılmıyor, ad boş ya da yalnızca kişi/semt adı, çift kayıt, "
             "yalnızca kişisel antrenör; uygun değil = açıkça başka iş (pilates, yoga, dövüş, yüzme, dans, mağaza vb.).\n\n"
             f"Ajan ön etiket sayıları: uygun {sayim.get('uygun', 0)}, şüpheli {sayim.get('şüpheli', 0)}, uygun değil {sayim.get('uygun değil', 0)}.\n"
             f"'gösterim' sütunu: uygun satırlardan 10 satırlık alt örnek (seed {SEED_UYGUN}): no {', '.join(str(a) for a in alt)}.\n\n"
             "Kullanıcı etiketi sütununa uygun / şüpheli / uygun değil yazın.\n\n" + "\n".join(satir) + "\n")
    y["kontrol"].write_text(metin, encoding="utf-8")
    return {"sayim": sayim, "alt_ornek": alt}


# ---------------------------------------------------------------- kalite sonucu (karar 55)
VEKIL_SATIRLAR = (1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49)   # kullanıcı adına vekil etiketi: hepsi "uygun değil"
ETIKET_KAYNAGI = "kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı"
ORNEK_KIMLIK_SHA256 = "09fe901b319a198ff59bf14cab4cd0218035f594ac63c1da178127e4434d59b0"


def kalite_sonuc_yaz(sehir, kok=None, tarih="2026-12-21"):
    """models/kalite_kontrol_spor_salonu_<şehir>.json (ad ve kayıt kimliği yok; var olan dosyanın üzerine yazmaz).
    `uygun` bilinmiyor (37 satır etiketlenmedi): null; yalnızca üst sınır (50 - uygun değil) yazılır."""
    y = yollar(sehir, kok)
    if y["kalite"].exists():
        raise SporSalonuHatasi(f"çıktı var, üzerine yazılmaz: {y['kalite'].name}")
    d = pd.read_csv(y["ornek"])
    kimlik = hashlib.sha256("\n".join(sorted(d["id"].astype(str))).encode()).hexdigest()
    if kimlik != ORNEK_KIMLIK_SHA256 or len(d) != ORNEK_N:
        raise SporSalonuHatasi("örnek kimlik SHA-256 değeri kayıttakiyle aynı değil")
    ozet = json.loads(y["ozet"].read_text(encoding="utf-8"))
    sp = float(ozet["olcumler"]["yalniz_nufus_10dk"]["spearman"])
    vekil = len(VEKIL_SATIRLAR)
    sonuc = {"is_turu": IS_TURU, "sehir": sehir, "tarih": tarih, "karar": "karar 55 (tasks/kararlar-faz5.md)",
             "ornek": ORNEK_N, "esik": yp.ESIK_UYGUN, "uygun": None, "uygun_en_cok": ORNEK_N - vekil, "uygun_degil": vekil,
             "etiketlenmeyen": ORNEK_N - vekil, "gecti": False,
             "etiket_kaynagi": ETIKET_KAYNAGI,
             "etiket_aciklamasi": ("13 satırı kullanıcı adına Claude (sohbet asistanı) etiketledi; yalnızca ad, kategori ve confidence alanlarına baktı, "
                                   "web araması yapılmadı. İnsan elle kontrolü yapılmadı; insan kontrolü gibi sunulmaz."),
             "vekil_etiketli_satirlar": list(VEKIL_SATIRLAR), "vekil_etiket": "uygun değil",
             "uygun_aciklamasi": "uygun sayısı bilinmiyor: 37 satır etiketlenmedi; yalnızca üst sınır (en çok 37) bilinir.",
             "kural_dosyasi": "tasks/faz6-spor-salonu-kalite-kurali.md", "seed_ornek": SEED_ORNEK, "seed_uygun": SEED_UYGUN,
             "ornek_kimlik_sha256": kimlik,
             "is_turu_etiketi": "yalnızca endeks", "kalite_etiketi": "Zayıf",
             "kalite_metni": ("Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde 40/50 eşiğini geçemedi "
                              "(en çok 37/50; etiketler kullanıcı adına vekil etiketi, insan elle kontrolü yapılmadı)."),
             "nufus_10dk_spearman": sp,
             "kart_notu": f"Bu endeks nüfus sıralamasına çok yakın (Spearman {str(round(sp, 3)).replace('.', ',')}).",
             "sinirlilik": ("Kalite kontrolü bir makullük testidir, kanıt değildir; sonuç ileride insan kontrolüyle değişebilir. "
                            "Ön etiketleri de bir yapay zekâ ajanı verdi; vekil etiketi bağımsız bir insan görüşü değildir.")}
    y["kalite"].write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    return sonuc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(ap)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--hesapla", action="store_true")
    g.add_argument("--ek-olcum", action="store_true")
    g.add_argument("--kalite-sonuc", action="store_true", help="karar 55 sonuç dosyası (models/kalite_kontrol_spor_salonu_<şehir>.json)")
    g.add_argument("--ornek", action="store_true")
    g.add_argument("--kontrol-tablosu", action="store_true")
    g.add_argument("--dogrula", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.hesapla:
            o = hesapla(a.sehir, a.kok, a.yapilandirma)
            print("tamam", o["meta"]["sayim_tutarliligi"])
        elif a.kalite_sonuc:
            print(json.dumps(kalite_sonuc_yaz(a.sehir, a.kok), ensure_ascii=False, indent=1))
        elif a.ek_olcum:
            print(json.dumps(ek_olcum(a.sehir, a.kok), ensure_ascii=False, indent=1))
        elif a.ornek:
            print(json.dumps(ornek_cek(a.sehir, a.kok), ensure_ascii=False))
        elif a.kontrol_tablosu:
            print(json.dumps(kontrol_tablosu(a.sehir, a.kok), ensure_ascii=False))
        else:
            r = dogrula(a.sehir, a.kok)
            print(json.dumps(r, ensure_ascii=False, indent=1))
            sys.exit(0 if r["tuttu"] else 1)
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi, SporSalonuHatasi) as hata:
        sh.hata_cik(hata)


if __name__ == "__main__":
    main()
