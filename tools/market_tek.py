"""Faz 5, tek "market" endeksi (karar 50; görev: tasks/faz5-market-tek.md, A bölümü). Göreli endeks; ciro, satış veya yaya sayısı değildir.

Rakip kümesi: marketler_<şehir>_bbox_<sürüm>.parquet içindeki nokta_turu == "magaza" kayıtlarının hepsi (dört kategori, toptan hariç; zincir ve
biçim kullanılmaz; çift kayıt ayıklanmaz). Özellik hesabı tools/market_bicim_inceleme.py'nin S2 ile aynı işlevleriyle yapılır
(ozellik_uret: rakip_10dk_market ve cekim_market_a18; alfa 1,8, d_max 1.500 m, d_min 50 m). Endeks hesabı tools/endeks_calistir.calistir_profil.

Kullanım:
  python tools/market_tek.py --sehir istanbul                       # hesapla, sağla ve yaz (var olan çıktının üzerine yazmaz)
  python tools/market_tek.py --sehir istanbul --rapor-yeniden ...   # raporu özet JSON'dan yeniden yaz (hesap yok)
  python tools/market_tek.py --sehir istanbul --kaydet              # ikinci ileriye dönük kayıt (arşiv + models/ileriye_kayit_market_tek_<şehir>.json)
  python tools/market_tek.py --sehir istanbul --dogrula             # ikinci kaydı diske karşı denetle (dosya yazmaz)

Okur: data/islenmis/h3_<şehir>.parquet, data/ham/overture/marketler_<şehir>_bbox_<sürüm>.parquet, features/h3_ozellikler_<şehir>.parquet,
features/kategori_10dk_<şehir>.parquet, models/profiller_v2/market.json, (yalnızca karşılaştırma için) features/endeks_<şehir>_market_<biçim>.parquet,
features/yerlesim_<şehir>_market.parquet, models/market_bicim_inceleme_<şehir>.json, models/profiller/market.json.
Yazar (yalnızca yeni dosyalar): features/market_tek_ozellik_<şehir>.parquet, features/endeks_market_tek_<şehir>.parquet (ad, eski araçların
endeks_<şehir>_* desenine bilerek uymaz), models/endeks_ozet_market_tek_<şehir>.json, reports/endeks_hist_market_tek_<şehir>.png, rapor.
Sağlama tutmazsa MarketTekHatasi atılır ve hiçbir dosya yazılmaz."""
import argparse
import datetime
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import endeks_calistir as ec
import ileriye_kayit as ik
import market_bicim_inceleme as mb
import sehir as sh
from huff_calistir import FORMATLAR
from izokron import yaricap_toplami, yurume_esigi_m
from siralama import ilk_k_ortusme, spearman

PROFIL = "models/profiller_v2/market.json"
ESKI_PROFIL = "models/profiller/market.json"
VARSAYILAN_RAPOR = "reports/model-faz5-market-tek.md"
ARSIV_DONEM = "2026-12-market-tek"
OZELLIK_SUTUNLARI = ("rakip_10dk_market", "cekim_market_a18")
TOLERANS = 1e-9
K10, K20 = 10, 20
ESKI_YANILTICI_NOT = "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)"
KARAR_48 = ("Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde "
            "sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); "
            "göreli, doğrulanmamış bir ön eleme göstergesidir.")
KARAR_48_EK = "Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir."
RAKIP_NOTU = ("Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. "
              "İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.")


class MarketTekHatasi(RuntimeError):
    """Sağlama tutmadı ya da çıktı çakışması; hiçbir dosya yazılmadı."""


def yollar(sehir, kok=None, rapor=None):
    k = pathlib.Path(kok) if kok else sh.KOK
    return {"kok": k,
            "ozellik": k / "features" / f"market_tek_ozellik_{sehir}.parquet",
            "endeks": k / "features" / f"endeks_market_tek_{sehir}.parquet",
            "ozet": k / "models" / f"endeks_ozet_market_tek_{sehir}.json",
            "hist": k / "reports" / f"endeks_hist_market_tek_{sehir}.png",
            "rapor": k / (rapor or VARSAYILAN_RAPOR),
            "kayit": k / "models" / f"ileriye_kayit_market_tek_{sehir}.json",
            "profil": k / PROFIL}


# ---------------------------------------------------------------- hesap parçaları
def rakip_kumesi(m):
    """Bütün mağaza kayıtları (dört kategori; toptan hariç). Zincir ve biçim kullanılmaz."""
    return m[m["nokta_turu"] == "magaza"]


def ozellik_hesapla(hucre, mk):
    """h3, rakip_10dk_market, cekim_market_a18 (bütün hücreler). Döner (DataFrame, en büyük Huff satır sapması)."""
    o, sapma = mb.ozellik_uret(hucre, {"market": mk})
    o.insert(0, "h3", hucre["h3"].to_numpy())
    return o, sapma


def baglam_genislet(ctx, ozel):
    """Aday tablosuna ve ctx['mevcut'] kümesine yeni sütunlar eklenir (ctx değişmez; kopya döner)."""
    aday = ctx["aday"].copy()
    ix = ozel.set_index("h3")
    for c in OZELLIK_SUTUNLARI:
        aday[c] = ix[c].loc[aday["h3"]].to_numpy()
    c2 = dict(ctx)
    c2["aday"] = aday
    c2["mevcut"] = set(ctx["mevcut"]) | set(OZELLIK_SUTUNLARI)
    return c2


def _esit(a, b, tol=1e-12):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(_esit(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(_esit(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(float(a) - float(b)) <= tol
    return a == b


def saglama(hucre, m, aday, pos, adm2, ilce_ad, out, ozel, eski_profil, inceleme, eski_endeks):
    """A.2: (1) üretilen ham skor, bileşenler, endeks ve sıra; S2 bellek hesabıyla (senaryo_kumeleri, ozellik_uret, endeks_bellek, eski profil)
    birebir (<= TOLERANS). (2) models/market_bicim_inceleme_<şehir>.json içindeki kayıtlı S2 değerleriyle (rakip = 0 sayıları, Spearman,
    ortaklıklar, ilk 10 ilçe dağılımı ve rakip sayıları) aynı. Döner sözlük; 'tuttu' False ise çağıran durur."""
    k2 = mb.senaryo_kumeleri(m, "S2")
    ozs, _ = mb.ozellik_uret(hucre, {"indirim": k2["indirim"]})
    s2 = mb.endeks_bellek(aday, eski_profil, "indirim", ozs["rakip_10dk_indirim"].to_numpy()[pos], ozs["cekim_indirim_a18"].to_numpy()[pos])
    hesap, dosya = {}, {}
    hesap["rakip_10dk_market"], dosya["rakip_10dk_market"] = ozel["rakip_10dk_market"].to_numpy(), ozs["rakip_10dk_indirim"].to_numpy()
    hesap["cekim_market_a18"], dosya["cekim_market_a18"] = ozel["cekim_market_a18"].to_numpy(), ozs["cekim_indirim_a18"].to_numpy()
    for c in ("ham_skor", "endeks", "sira"):
        hesap[c], dosya[c] = out[c].to_numpy(), s2[c]
    for a in s2["adlar"]:
        for onek in ("ham_", "p_"):
            hesap[f"{onek}{a}"], dosya[f"{onek}{a}"] = out[f"{onek}{a}"].to_numpy(), s2[f"{onek}{a}"]
    fark = mb.s0_fark(hesap, dosya)
    en_buyuk = max(fark.values())
    kume_ayni = bool(len(k2["indirim"]) == len(rakip_kumesi(m)) and all(len(v) == len(k2["indirim"]) for v in k2.values()))
    # kayıtlı S2 değerleri (üç biçim için ayrı kayıt; hepsi karşılaştırılır)
    kayit_sonuc = {}
    prod = {"ham_skor": out["ham_skor"].to_numpy(), "sira": out["sira"].to_numpy()}
    rakip_aday = out["ham_rakip"].to_numpy()
    for fk in FORMATLAR:
        e = eski_endeks[fk]
        s0 = {"ham_skor": e["ham_skor"].to_numpy(), "sira": e["sira"].to_numpy()}
        hesap_ol = mb.senaryo_olc(s0, prod, rakip_aday, adm2, ilce_ad, len(rakip_kumesi(m)), len(aday))
        kayitli = inceleme["senaryolar"]["S2"][fk]
        farkli = [k for k in kayitli if not _esit(kayitli[k], hesap_ol[k])]
        kayit_sonuc[fk] = {"farkli_anahtar": farkli, "ozet": {k: hesap_ol[k] for k in (
            "rakip_sifir_aday", "rakip_sifir_yeni_ilk_yuzde10", "rakip_sifir_yeni_ilk10", "spearman", "ortaklik_ilk10",
            "ortaklik_ilk20", "ortaklik_ilk_yuzde10", "yeni_ilk10_ilce", "yeni_ilk10_rakip_sayilari")}}
    kayit_tuttu = all(not v["farkli_anahtar"] for v in kayit_sonuc.values())
    tuttu = bool(en_buyuk <= TOLERANS and kume_ayni and kayit_tuttu)
    return {"tuttu": tuttu, "bellek_s2_en_buyuk_mutlak_fark": float(en_buyuk), "tolerans": TOLERANS,
            "karsilastirilan_dizi_sayisi": len(fark), "kume_buyuklugu_ayni": kume_ayni,
            "kayitli_s2_ayni": bool(kayit_tuttu), "kayitli_s2_karsilastirma": kayit_sonuc,
            "kayit_dosyasi": "models/market_bicim_inceleme_<şehir>.json (senaryolar.S2)",
            "hucre_karsilastirilan": int(len(hucre)), "aday_karsilastirilan": int(len(aday)),
            "en_buyuk_farklar": {k: v for k, v in sorted(fark.items(), key=lambda kv: -kv[1])[:6]}}


def _ilk_sira(endeks_tablosu, k):
    """Endeks dosyasındaki `sira` sütununa göre ilk k satır (önceki raporlardaki ilk 10 ile aynı kural)."""
    return np.argsort(endeks_tablosu["sira"].to_numpy(), kind="stable")[:k]


def karsilastir(out, aday, eski_endeks, yerlesim, ilce_ad):
    """Yeni market endeksinin (ham skor) eski üç biçimle, nufus_10dk ile ve 5.4b skor_ana ile karşılaştırması."""
    n = len(out)
    ky = mb.ilk_yuzde_adet(n)
    yeni = out["ham_skor"].to_numpy()
    sonuc = {"ilk_yuzde10_hucre": int(ky), "biciler": {}}
    for fk, fad in FORMATLAR.items():
        eski = eski_endeks[fk]["ham_skor"].to_numpy()
        sonuc["biciler"][fk] = {"bicim": fad, "spearman": spearman(yeni, eski),
                                "ilk10": int(round(ilk_k_ortusme(yeni, eski, K10) * K10)),
                                "ilk20": int(round(ilk_k_ortusme(yeni, eski, K20) * K20)),
                                "ilk_yuzde10": int(round(ilk_k_ortusme(yeni, eski, ky) * ky)),
                                "ilk_yuzde10_oran": float(ilk_k_ortusme(yeni, eski, ky)),
                                "eski_ilk10_ilce": ec.ilce_dagilimi(aday["adm2_pcode"].to_numpy()[_ilk_sira(eski_endeks[fk], K10)], ilce_ad),
                                "eski_ilk10_rakip": [int(x) for x in eski_endeks[fk]["ham_rakip"].to_numpy()[_ilk_sira(eski_endeks[fk], K10)]]}
    nuf = aday["nufus_10dk"].to_numpy(dtype=float)
    sonuc["nufus_10dk"] = {"spearman": spearman(yeni, nuf),
                           "ilk10": int(round(ilk_k_ortusme(yeni, nuf, K10) * K10)),
                           "ilk20": int(round(ilk_k_ortusme(yeni, nuf, K20) * K20)),
                           "ilk_yuzde10": int(round(ilk_k_ortusme(yeni, nuf, ky) * ky))}
    y = yerlesim.set_index("h3")["skor_ana"].loc[aday["h3"]].to_numpy(dtype=float)
    sonuc["skor_ana_5_4b"] = {"spearman": spearman(yeni, y), "bilgi": "5.4b yerleşim modeli ana skoru; yalnızca bilgi, geçme ölçütü değildir",
                              "ilk10": int(round(ilk_k_ortusme(yeni, y, K10) * K10)),
                              "ilk20": int(round(ilk_k_ortusme(yeni, y, K20) * K20)),
                              "ilk_yuzde10": int(round(ilk_k_ortusme(yeni, y, ky) * ky))}
    return sonuc


def _nufus_ceyrek(x):
    """Çeyrek sınırları (aday hücrelerde nufus_10dk): (p25, p50, p75)."""
    return tuple(float(np.percentile(x, q)) for q in (25, 50, 75))


def rakip_sifir_ayristir(out, aday, mk, ilce_ad):
    """Rakip = 0 hücrelerini ayrıştırır; NEDENİ ayırt etmez (gerçek market yokluğu ile kaynakta kayıt eksikliği ayırt edilemez).
    Gruplar: aday hücreler, ilk %10 (ham skora göre, bağlarda hücre sırası), ilk 10."""
    n = len(out)
    rk = out["ham_rakip"].to_numpy()
    nuf = aday["nufus_10dk"].to_numpy(dtype=float)
    poi = aday["poi_10dk"].to_numpy(dtype=float)
    r20 = yurume_esigi_m(20)
    m20 = np.asarray(yaricap_toplami(aday["lat"].to_numpy(), aday["lng"].to_numpy(), mk["lat"].to_numpy(), mk["lon"].to_numpy(),
                                      np.ones(len(mk)), r20)).astype(int)
    q = _nufus_ceyrek(nuf)
    ceyrek = np.digitize(nuf, q, right=True)  # 0: <=p25 ... 3: >p75
    ky = mb.ilk_yuzde_adet(n)
    grup_idx = {"aday": np.arange(n), "ilk_yuzde10": mb.ilk_k_indeks(out["ham_skor"].to_numpy(), ky),
                "ilk10": mb.ilk_k_indeks(out["ham_skor"].to_numpy(), K10)}
    sonuc = {"yaricap_10dk_m": float(yurume_esigi_m(10)), "yaricap_20dk_m": float(r20),
             "nufus_10dk_ceyrek_siniri": {"p25": q[0], "p50": q[1], "p75": q[2]}, "gruplar": {}}
    for ad, idx in grup_idx.items():
        sifir = idx[rk[idx] == 0]
        g = {"taban": int(len(idx)), "rakip_sifir": int(len(sifir)), "oran": float(len(sifir) / len(idx)) if len(idx) else None}
        if len(sifir):
            g["nufus_10dk_sifir"] = int((nuf[sifir] == 0).sum())
            g["poi_10dk_sifir"] = int((poi[sifir] == 0).sum())
            g["yirmi_dk_icinde_en_az_bir_magaza"] = int((m20[sifir] >= 1).sum())
            g["yirmi_dk_icinde_magaza_yok"] = int((m20[sifir] == 0).sum())
            g["ceyrek_dagilimi"] = [int((ceyrek[sifir] == c).sum()) for c in range(4)]
        sonuc["gruplar"][ad] = g
    # aday hücrelerde nüfus çeyreğine göre rakip = 0 oranı
    sonuc["ceyrek_oranlari"] = [{"ceyrek": c + 1, "hucre": int((ceyrek == c).sum()), "rakip_sifir": int(((ceyrek == c) & (rk == 0)).sum()),
                                 "oran": float(((ceyrek == c) & (rk == 0)).sum() / max(1, (ceyrek == c).sum()))} for c in range(4)]
    # ilçeye göre (aday içinde rakip = 0 sayısı en yüksek 5 ilçe)
    adm2 = aday["adm2_pcode"].to_numpy()
    bos = {}
    for p in np.unique(adm2):
        s = adm2 == p
        bos[p] = (int((s & (rk == 0)).sum()), int(s.sum()))
    ilk5 = sorted(bos.items(), key=lambda kv: (-kv[1][0], kv[0]))[:5]
    sonuc["ilce_ilk5"] = [{"ilce": ilce_ad.get(p, ("?",))[0], "rakip_sifir": a, "hucre": t, "oran": a / t} for p, (a, t) in ilk5]
    return sonuc


def ilk_tablo(out, aday, ilce_ad, k=K20):
    """İlk k hücre (sıraya göre): sıra, h3, ilçe, endeks, sıra aralığı (p5-p95), ilk-10 ve ilk-20'de kalma olasılığı, rakip sayısı."""
    ilk = np.argsort(out["sira"].to_numpy(), kind="stable")[:k]
    satir = []
    for i in ilk:
        p = out.iloc[i]
        satir.append({"sira": int(p["sira"]), "h3": p["h3"], "ilce": ilce_ad.get(p["adm2_pcode"], ("?",))[0],
                      "endeks": float(p["endeks"]), "sira_p5": float(p["sira_p5"]), "sira_p50": float(p["sira_p50"]), "sira_p95": float(p["sira_p95"]),
                      "p_ilk10": float(p["p_ilk10"]), "p_ilk20": float(p["p_ilk20"]), "ayirt_edilemez": bool(p["ayirt_edilemez"]),
                      "rakip_10dk_market": int(p["ham_rakip"]), "nufus_10dk": float(p["ham_nufus"]), "lat": float(p["lat"]), "lng": float(p["lng"])})
    return satir


# ---------------------------------------------------------------- ana hesap (dosya yazmaz)
def hesapla(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    y = yollar(sehir, kok)
    kok = y["kok"]
    h_yol, mk_yol = sh.h3_tablo(sehir, kok), sh.marketler_parquet(sehir, overture_surum, kok)
    eyol = {fk: kok / "features" / f"endeks_{sehir}_market_{fk}.parquet" for fk in FORMATLAR}
    yer_yol = kok / "features" / f"yerlesim_{sehir}_market.parquet"
    inc_yol = kok / "models" / f"market_bicim_inceleme_{sehir}.json"
    sh.girdi_denetle(h_yol, mk_yol, sh.ozellik("h3_ozellikler", sehir, kok), sh.ozellik("kategori_10dk", sehir, kok),
                     y["profil"], kok / ESKI_PROFIL, inc_yol, yer_yol, *eyol.values())
    m = pd.read_parquet(mk_yol, columns=["format", "nokta_turu", "zincir", "tax_primary", "lat", "lon"])
    hucre = pd.read_parquet(h_yol, columns=["h3", "lat", "lng", "nufus"])
    ctx0 = ec._baglam(sehir, kok)
    ozel_dosya = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok), columns=["h3"])
    if not (ozel_dosya["h3"].to_numpy() == hucre["h3"].to_numpy()).all():
        raise MarketTekHatasi("h3_ozellikler ve h3 tablosu hücre sırası farklı")
    mk = rakip_kumesi(m)
    ozel, sapma = ozellik_hesapla(hucre, mk)
    ctx = baglam_genislet(ctx0, ozel)
    aday = ctx["aday"]
    pos = pd.Series(np.arange(len(hucre)), index=hucre["h3"]).loc[aday["h3"]].to_numpy()
    profil = en.profil_oku(y["profil"])
    ad, out, oz, (skor, endeks_) = ec.calistir_profil(profil, None, {}, ctx)
    adm2 = aday["adm2_pcode"].to_numpy()
    eski_endeks = {}
    for fk, p in eyol.items():
        e = pd.read_parquet(p)
        if not (e["h3"].to_numpy() == aday["h3"].to_numpy()).all():
            raise MarketTekHatasi(f"{fk}: eski endeks dosyası ve aday hücre sırası farklı")
        eski_endeks[fk] = e
    inceleme = json.loads(inc_yol.read_text(encoding="utf-8"))
    sag = saglama(hucre, m, aday, pos, adm2, ctx["ilce"], out, ozel, en.profil_oku(kok / ESKI_PROFIL), inceleme, eski_endeks)
    if not sag["tuttu"]:
        raise MarketTekHatasi("A.2 sağlaması tutmadı; hiçbir dosya yazılmadı: " + json.dumps(
            {k: sag[k] for k in ("bellek_s2_en_buyuk_mutlak_fark", "kume_buyuklugu_ayni", "kayitli_s2_ayni", "en_buyuk_farklar")}, ensure_ascii=False))
    yer = pd.read_parquet(yer_yol, columns=["h3", "skor_ana"])
    kars = karsilastir(out, aday, eski_endeks, yer, ctx["ilce"])
    sifir = rakip_sifir_ayristir(out, aday, mk, ctx["ilce"])
    ilk = ilk_tablo(out, aday, ctx["ilce"])
    ilce10 = ec.ilce_dagilimi(adm2[np.argsort(out["sira"].to_numpy(), kind="stable")[:K10]], ctx["ilce"])
    oz_json = {
        "meta": {"sehir": sehir, "overture_surum": overture_surum, "tanim": "karar 50: dört market kategorisindeki bütün mağazalar (toptan hariç) rakip",
                 "profil": PROFIL, "profil_sha256": ik.sha256_dosya(y["profil"]), "seed": ec.SEED, "deneme": ec.N_DENEME, "k": ec.K,
                 "aralik_ana": list(ec.ARALIK_ANA), "aralik_genis": list(ec.ARALIK_GENIS),
                 "alfa": mb.ALFA, "yaricap_m": float(yurume_esigi_m(10)),
                 "uyari": "Göreli endeks; ciro, satış veya yaya sayısı değildir. Ağırlıklar ve alfa kalibre edilmedi. " + RAKIP_NOTU},
        "girdi": {"hucre": int(len(hucre)), "aday_hucre": int(len(aday)), "market_noktasi": int(len(m)), "magaza": int(len(mk)),
                  "toptan": int((m["nokta_turu"] == "toptan").sum()), "huff_en_buyuk_satir_sapmasi": float(sapma)},
        "profiller": {ad: oz}, "saglama": sag, "karsilastirma": kars, "rakip_sifir": sifir, "ilk20_tablo": ilk,
        "eski_rakip_sifir": {fk: {"bicim": fad, "aday": inceleme["a2"][fk]["aday"], "ilk_yuzde10": {k: inceleme["a2"][fk]["ilk_yuzde10"][k] for k in ("sayi", "taban", "oran")},
                                  "ilk10": {k: inceleme["a2"][fk]["ilk10"][k] for k in ("sayi", "taban", "oran")}} for fk, fad in FORMATLAR.items()},
        "ilk10_ilce": ilce10, "ilk20_ilce": oz["ilk20_ilce"],
    }
    return {"out": out, "ozel": ozel, "ozet": oz_json, "skor": skor, "endeks": endeks_}


def _json_hazirla(o):
    if isinstance(o, dict):
        return {str(k): _json_hazirla(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_json_hazirla(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def calistir(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, rapor=None, dis=None, histogram_yaz=True, yeniden=False):
    """Hesaplar, sağlar; sağlama tutarsa YENİ dosyaları yazar. Var olan çıktının üzerine yazmaz (MarketTekHatasi); yalnızca yeniden=True ise
    bu aracın kendi beş çıktısı (özellik, endeks, özet, histogram, rapor) yeniden üretilebilir. Kayıt ve arşiv hiçbir koşulda ezilmez."""
    y = yollar(sehir, kok, rapor)
    if y["kayit"].exists() and yeniden:
        raise MarketTekHatasi("ikinci kayıt yazıldıktan sonra çıktılar yeniden üretilemez (kayıt SHA-256 değerleri bozulur)")
    var = [p.name for k, p in y.items() if k in ("ozellik", "endeks", "ozet", "hist", "rapor") and p.exists()]
    if var and not yeniden:
        raise MarketTekHatasi("çıktı zaten var; ezilmez: " + ", ".join(var))
    s = hesapla(sehir, kok, yapilandirma, overture_surum)
    s["ozet"]["meta"]["dosyalar"] = {"ozellik": y["ozellik"].relative_to(y["kok"]).as_posix(), "endeks": y["endeks"].relative_to(y["kok"]).as_posix(),
                                     "ozet": y["ozet"].relative_to(y["kok"]).as_posix(), "histogram": y["hist"].relative_to(y["kok"]).as_posix(),
                                     "rapor": y["rapor"].relative_to(y["kok"]).as_posix()}
    rapor_metni = rapor_yaz(_json_hazirla(s["ozet"]), dis or {})          # önce üretilir: hata olursa hiçbir dosya yazılmaz
    for k in ("ozellik", "endeks", "ozet", "hist", "rapor"):
        y[k].parent.mkdir(parents=True, exist_ok=True)
    s["ozel"].to_parquet(y["ozellik"], index=False)
    s["out"].to_parquet(y["endeks"], index=False)
    if histogram_yaz:
        ec.histogram(y["hist"], s["skor"], s["endeks"], f"{sehir} market (tek endeks)")
    y["ozet"].write_text(json.dumps(_json_hazirla(s["ozet"]), ensure_ascii=False, indent=1), encoding="utf-8")
    y["rapor"].write_text(rapor_metni, encoding="utf-8")
    return s


# ---------------------------------------------------------------- rapor
def _n(x):
    return f"{int(x):,}".replace(",", ".")


def _o(x, d=1):
    return "%" + f"{100 * x:.{d}f}".replace(".", ",")


def _f(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def _tablo(basl, satirlar):
    t = ["| " + " | ".join(basl) + " |", "|" + "|".join("---" for _ in basl) + "|"]
    t += ["| " + " | ".join(str(c) for c in s) + " |" for s in satirlar]
    return "\n".join(t)


def _fark(x):
    return "0 (birebir aynı)" if x == 0 else f"{x:.1e}".replace(".", ",")


def _ilce_metni(d):
    return "; ".join(f"{k} {v}" for k, v in d.items())


def rapor_yaz(s, dis=None):
    dis = dis or {}
    oz = s["profiller"]["market"]
    sag, kars, sf, g = s["saglama"], s["karsilastirma"], s["rakip_sifir"], s["girdi"]
    ilk = s["ilk20_tablo"]
    n_aday = g["aday_hucre"]
    ky = kars["ilk_yuzde10_hucre"]
    sg = sf["gruplar"]
    A = []
    w = A.append
    w("# Model raporu: faz5-market-tek (tek \"market\" endeksi)\n")
    w("## Sade özet\n")
    ilce10 = s["ilk10_ilce"]
    ilce10_ilk = next(iter(ilce10.items()))
    b = kars["biciler"]
    p5min, p95max = min(r["sira_p5"] for r in ilk[:K10]), max(r["sira_p95"] for r in ilk[:K10])
    w(f"Market için tek bir göreli sıralama kuruldu: veri kaynağındaki {_n(g['magaza'])} market mağazasının hepsi (dört market kategorisi; toptan noktalar hariç) rakip sayıldı; biçim ya da zincir ayrımı yapılmadı. "
      "Sonuç, aday hücreleri birbirine göre dizen bir sıralamadır; ciro ya da yaya sayısı tahmini değildir. Eski üç biçimli sıralamalar silinmedi, yan yana duruyor (\"" + ESKI_YANILTICI_NOT + "\").\n")
    w(f"- **Sıralamanın en üstü:** {_n(n_aday)} aday hücre arasında ilk 10 hücrenin ilçeleri: {_ilce_metni(ilce10)}. Ağırlıklar biraz oynatılınca (0,8-1,2 katı) bu 10 hücrenin sırası {_n(p5min)} ile {_n(p95max)} arasında değişiyor; hücrelerin ilk 10'da kalma olasılığı {_f(min(r['p_ilk10'] for r in ilk[:K10]), 2)} ile {_f(max(r['p_ilk10'] for r in ilk[:K10]), 2)} arasında. İlk 10 kesin bir liste olarak okunmamalıdır (tablo bölüm 2).")
    w(f"- **Rakipsiz görünen hücreler:** aday hücrelerin {_o(sg['aday']['oran'])}'inde, ilk %10'un {_o(sg['ilk_yuzde10']['oran'])}'unda ve ilk 10'un {sg['ilk10']['rakip_sifir']}/10'unda 10 dk yürüme çevresinde kaynakta hiç market kaydı yok. Bu, orada market olmadığı anlamına gelmez; nedeni bu veriyle ayırt edilemiyor (bölüm 5).")
    w(f"- **Eski üç biçimle ilişki:** sıra uyumu (Spearman) {_f(b['indirim']['spearman'], 4)} indirim, {_f(b['supermarket']['spearman'], 4)} süpermarket, {_f(b['mahalle_market']['spearman'], 4)} mahalle market. İlk 10 hücrenin ortak sayısı {b['indirim']['ilk10']}/10, {b['supermarket']['ilk10']}/10 ve {b['mahalle_market']['ilk10']}/10.")
    w(f"- **Sağlama:** üretilen sonuç, daha önce bellekte hesaplanmış S2 sonucuyla ve incelemede kayıtlı değerlerle birebir aynı çıktı: **{'TUTTU' if sag['tuttu'] else 'TUTMADI'}** (en büyük mutlak fark {_fark(sag['bellek_s2_en_buyuk_mutlak_fark'])}).")
    w("- Yaya akışı testi bu raporda hesaplanmadı (ayrı görev). Bu raporda başarı ya da kalite hükmü verilmez; değerlendirmeyi değerlendirici ve kullanıcı yapar.")
    w(f"- **Rakip notu (karar 50):** {RAKIP_NOTU}\n")
    w("## Durum\n")
    w(f"Hesap tamamlandı; değerlendirici denetimi bekliyor. Tanım (rakip kümesi, ağırlıklar, normalizasyon, aday hücreler, sıra aralığı: {_n(ec.N_DENEME)} deneme, seed {ec.SEED}, {_f(ec.ARALIK_ANA[0], 1)}-{_f(ec.ARALIK_ANA[1], 1)}) `tasks/faz5-market-tek.md` ve `models/profiller_v2/market.json` içinde, hesaptan önce commit edilerek sabitlendi; sonuç ne olursa olsun tanım değişmedi.\n")
    w("## Girdi ve çıktı\n")
    w(f"- Girdi: Overture {s['meta']['overture_surum']} market noktaları ({_n(g['market_noktasi'])} nokta: {_n(g['magaza'])} mağaza, {_n(g['toptan'])} toptan; yalnızca zincir, biçim, nokta türü, kategori ve konum sütunları okundu; ad sütunu okunmadı), {_n(g['hucre'])} H3 hücresi (çözünürlük 9), {_n(n_aday)} aday hücre (aday_f5), `models/profiller_v2/market.json`.")
    d = s["meta"]["dosyalar"]
    w(f"- Çıktı: `{d['ozellik']}`, `{d['endeks']}`, `{d['ozet']}`, `{d['histogram']}`, bu rapor, `models/ileriye_kayit_market_tek_{s['meta']['sehir']}.json` ve `data/arsiv/{ARSIV_DONEM}/`.")
    w("- Kod: `tools/market_tek.py` (inceleme aracının `ozellik_uret`, `endeks_bellek`, `senaryo_kumeleri` ve `endeks_calistir.calistir_profil` işlevleri içe aktarıldı; yeniden yazılmadı), `tests/test_market_tek.py`.\n")
    w("## 1. Tanım ve sağlama (A.2)\n")
    w("- **Rakip kümesi:** nokta türü mağaza olan bütün kayıtlar; zincir ve biçim kullanılmaz. Çift kayıt ayıklanmadı.")
    w("- **Sütunlar:** `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı), `cekim_market_a18` (Huff beklenen çekim, alfa 1,8, d_max 1.500 m, d_min 50 m). Bu iki sütun aday tablosuna ve sütun kümesine eklendi.")
    w(f"- **Sağlama 1 (bellek S2):** inceleme aracının `senaryo_kumeleri(S2)`, `ozellik_uret` ve `endeks_bellek` (eski profil) işlevleriyle bellekte yeniden kurulan sonuç ile üretilen sonuç {_n(sag['karsilastirilan_dizi_sayisi'])} dizide karşılaştırıldı (rakip, çekim, bileşen ham ve yüzdelik değerleri, ham skor, endeks, sıra): en büyük mutlak fark **{_fark(sag['bellek_s2_en_buyuk_mutlak_fark'])}** (tolerans {sag['tolerans']:g}); küme büyüklüğü aynı: {'evet' if sag['kume_buyuklugu_ayni'] else 'HAYIR'}.")
    w("- **Sağlama 2 (kayıtlı S2):** `models/market_bicim_inceleme_<şehir>.json` içindeki S2 kayıtlarıyla (rakip = 0 sayıları, Spearman, ilk 10 / ilk 20 / ilk %10 ortaklıkları, ilk 10 ilçe dağılımı ve rakip sayıları; üç biçim için ayrı kayıt) karşılaştırma: " + ("**aynı**." if sag["kayitli_s2_ayni"] else "**FARKLI**."))
    w("")
    # ---- 2 ilk 10 ve ilk 20
    w("## 2. İlk 10 ve ilk 20 (sıra aralığıyla)\n")
    w(f"Sıra aralığı: ağırlıklar ana aralıkta ({_f(ec.ARALIK_ANA[0], 1)}-{_f(ec.ARALIK_ANA[1], 1)} katı) {_n(ec.N_DENEME)} kez rastgele oynatıldı (seed {ec.SEED}); \"sıra aralığı\" bu denemelerin 5. ve 95. yüzdeliğidir. "
      "p(ilk 10) ve p(ilk 20): hücrenin o denemelerde ilk 10 ya da ilk 20'de kalma oranı. Bağlarda sıra, bağlı grubun en küçük sırasıdır.\n")
    bas = ["sıra", "ilçe", "H3 hücresi", "endeks", "sıra aralığı (p5-p95)", "ortanca sıra", "p(ilk 10)", "p(ilk 20)", "rakip (10 dk)", "nüfus (10 dk)"]
    sat = [[r["sira"], r["ilce"], f"`{r['h3']}`", _f(r["endeks"], 2), f"{_n(r['sira_p5'])}-{_n(r['sira_p95'])}", _n(r["sira_p50"]),
            _f(r["p_ilk10"], 2), _f(r["p_ilk20"], 2), r["rakip_10dk_market"], _n(r["nufus_10dk"])] for r in ilk]
    w(_tablo(bas, sat))
    w("")
    w(f"- İlk 20'de sıra aralığı genişliği (p95 - p5): ortanca {_f(oz['ilk20_p5_p95_genislik']['ortanca'], 1)}, en geniş {_f(oz['ilk20_p5_p95_genislik']['maks'], 1)}; ilk 20'deki hücrelerden p(ilk 20) >= 0,5 olan sayı {oz['ilk20_p_ilk20_ge_0.5']}; sırası ayırt edilemeyen (bağlı) hücre sayısı (tüm aday) {oz['ayirt_edilemez_sayisi']}.")
    w(f"- Yoğunlaşma (ham skor): ilk 20 aralığı {_f(oz['yogunlasma']['ilk_k_aralik'], 4)}; p95-p5 aralığı {_f(oz['yogunlasma']['p95_p5_aralik'], 4)}; ham skorda benzersiz değer sayısı {_n(oz['ham_skor_benzersiz'])}, en büyük bağ grubu {_n(oz['ham_skor_en_buyuk_bag'])}.")
    w("- Rakip sayıları için karar 50 notu: " + RAKIP_NOTU)
    w("")
    w("## 3. İlçe dağılımı\n")
    w(f"- İlk 10: {_ilce_metni(s['ilk10_ilce'])}.")
    w(f"- İlk 20: {_ilce_metni(s['ilk20_ilce'])}.")
    w(f"- Bunlar sıralama bilgisidir; ilk 10'un tek ilçeye ({ilce10_ilk[0]}) toplanması, ağırlıklar ve alfa kalibre edilmediği için ilçenin \"en iyi\" olduğu anlamına gelmez.\n")
    # ---- ağırlık duyarlılığı
    w("## 4. Ağırlık duyarlılığı ve bileşen çıkarma\n")
    dg = oz["duyarlilik_genis"]
    w(f"Geniş oynatma ({_f(dg['aralik'][0], 1)}-{_f(dg['aralik'][1], 1)} katı, {_n(dg['deneme'])} deneme, aynı seed): ana ham skorla Spearman ortanca {_f(dg['spearman']['ortanca'])} (en küçük {_f(dg['spearman']['min'])}); ilk 20'nin korunan hücre sayısı ortanca {_f(dg['ilk20_korunan_hucre']['ortanca'], 1)} / 20 (en az {_f(dg['ilk20_korunan_hucre']['min'], 0)}).\n")
    adlar = list(oz["agirliklar"])
    sat = []
    for c in oz["bilesen_cikar"]:
        sat.append([c["bilesen"], _f(oz["agirliklar"][c["bilesen"]], 2), _f(c["spearman"]), f"{round(c['ortusme'] * ec.K)}/{ec.K}"])
    w("**Bileşen çıkarma** (kalan ağırlıklar 1'e normalize; ana ham skorla karşılaştırma):\n")
    w(_tablo(["çıkarılan bileşen", "ağırlığı", "Spearman", f"ilk {ec.K} ortak"], sat))
    w("")
    M = oz["bilesen_spearman"]
    yk = oz["yuksek_ciftler_0.9"]
    if yk:
        w("Ham sütunlar arasında Spearman >= 0,9 olan çiftler: " + "; ".join(f"{x['a']}-{x['b']} ({_f(x['spearman'])})" if 'spearman' in x else f"{x['a']}-{x['b']}" for x in yk) + ".")
    else:
        w("Ham sütunlar arasında Spearman >= 0,9 olan çift yok.")
    w("")
    w(f"Dağılım: ham skor ve endeks histogramı `{d['histogram']}` (endeks aday içi yüzdelik olduğu için düzdür).\n")
    # ---- rakip = 0
    w("## 5. Rakip = 0 oranı\n")
    w(f"Ölçü: `rakip_10dk_market` = 0 (10 dk = {_f(sf['yaricap_10dk_m'], 1)} m, kuş uçuşu). İlk %10 = ham skora göre ilk {_n(ky)} hücre (incelemedeki kural; bağlarda hücre sırası).\n")
    er = s["eski_rakip_sifir"]
    sat = [["**Market (yeni, tek endeks)**", f"{_n(sg['aday']['rakip_sifir'])} / {_n(sg['aday']['taban'])} ({_o(sg['aday']['oran'])})",
            f"{_n(sg['ilk_yuzde10']['rakip_sifir'])} / {_n(sg['ilk_yuzde10']['taban'])} ({_o(sg['ilk_yuzde10']['oran'])})",
            f"{sg['ilk10']['rakip_sifir']} / {sg['ilk10']['taban']} ({_o(sg['ilk10']['oran'], 0)})"]]
    for fk, x in er.items():
        sat.append([f"{x['bicim']} (eski; yanıltıcı)", f"{_n(x['aday']['sayi'])} / {_n(x['aday']['taban'])} ({_o(x['aday']['oran'])})",
                    f"{_n(x['ilk_yuzde10']['sayi'])} / {_n(x['ilk_yuzde10']['taban'])} ({_o(x['ilk_yuzde10']['oran'])})",
                    f"{x['ilk10']['sayi']} / {x['ilk10']['taban']} ({_o(x['ilk10']['oran'], 0)})"])
    w(_tablo(["endeks", "aday hücrelerde", "kendi ilk %10'unda", "kendi ilk 10'unda"], sat))
    w("")
    w(f"Eski üç satır, `models/market_bicim_inceleme_{s['meta']['sehir']}.json` içindeki kayıtlı S0 değerleridir (okundu, yeniden hesaplanmadı); her biri \"" + ESKI_YANILTICI_NOT + "\". Yeni satır, aynı incelemedeki S2 kaydıyla aynıdır (sağlama 2).\n")
    w("**Ayrıştırma** (nedeni değil, yapıyı gösterir):\n")
    w(f"- Aday hücrelerde nüfus (10 dk) çeyreğine göre rakip = 0 oranı (çeyrek sınırları p25 {_n(sf['nufus_10dk_ceyrek_siniri']['p25'])}, p50 {_n(sf['nufus_10dk_ceyrek_siniri']['p50'])}, p75 {_n(sf['nufus_10dk_ceyrek_siniri']['p75'])}): "
      + "; ".join(f"{c['ceyrek']}. çeyrek {_o(c['oran'])} ({_n(c['rakip_sifir'])}/{_n(c['hucre'])})" for c in sf["ceyrek_oranlari"]) + ".")
    for adg, etiket in (("aday", "aday hücrelerde"), ("ilk_yuzde10", "ilk %10'da"), ("ilk10", "ilk 10'da")):
        x = sg[adg]
        if x["rakip_sifir"]:
            w(f"- Rakip = 0 olan {_n(x['rakip_sifir'])} hücre ({etiket}): nüfus (10 dk) sıfır olan {_n(x['nufus_10dk_sifir'])}; POI (10 dk) sıfır olan {_n(x['poi_10dk_sifir'])}; "
              f"20 dk ({_n(sf['yaricap_20dk_m'])} m) içinde en az bir mağaza olan {_n(x['yirmi_dk_icinde_en_az_bir_magaza'])}, hiç mağaza olmayan {_n(x['yirmi_dk_icinde_magaza_yok'])}; nüfus çeyreklerine dağılım (1. ... 4.) {x['ceyrek_dagilimi']}.")
    w("- Aday içinde rakip = 0 sayısı en yüksek ilçeler: " + "; ".join(f"{x['ilce']} {_n(x['rakip_sifir'])}/{_n(x['hucre'])} ({_o(x['oran'])})" for x in sf["ilce_ilk5"]) + ".")
    a_, y_ = sg["aday"], sg["ilk_yuzde10"]
    w(f"- **Eski biçimlerle sayısal karşılaştırma:** aday hücrelerde rakip = 0 oranı tek endekste {_o(sg['aday']['oran'])}; eski indirim {_o(er['indirim']['aday']['oran'])}, süpermarket {_o(er['supermarket']['aday']['oran'])}, mahalle market {_o(er['mahalle_market']['aday']['oran'])}.")
    if a_["rakip_sifir"]:
        dusuk = a_["ceyrek_dagilimi"][0] + a_["ceyrek_dagilimi"][1]
        okuma = f"- **Okuma:** rakip = 0 hücrelerin {_o(dusuk / a_['rakip_sifir'])}'i nüfusu en düşük iki çeyrekte (seyrek yerleşimli hücreler)."
        if y_["rakip_sifir"]:
            okuma += (f" İlk %10'da rakip = 0 olan {_n(y_['rakip_sifir'])} hücrenin nüfus çeyreği dağılımı {y_['ceyrek_dagilimi']}; "
                      f"bunların {_n(y_['yirmi_dk_icinde_en_az_bir_magaza'])}'inde 20 dk içinde en az bir mağaza kaydı var.")
        w(okuma)
    w("- **Neden:** bilinmiyor. Çevrede gerçekten market olmaması, kaynakta kayıt eksikliği (özellikle zinciri bilinmeyen ve küçük mağazalar) ve yürüme eşiğinin kuş uçuşu olması bu veriyle ayrılamıyor; kaynak dışı bir doğrulama yapılmadı. Oran yüksek kaldığı için rakip bileşeni (ağırlık 0,15) ve Huff çekimi (0,25) bu hücrelerde \"rakipsiz\" yönünde okunmamalıdır.\n")
    w("## 6. Eski üç biçimle ortaklık\n")
    w(f"Eski üç biçimin her biri \"{ESKI_YANILTICI_NOT}\". Eski sonuçlar silinmedi; yan yana bilgi olarak verilir. Karşılaştırma ham skor üzerindendir; ilk %10 = ilk {_n(ky)} hücre.\n")
    sat = []
    for fk, x in kars["biciler"].items():
        sat.append([x["bicim"] + " (eski; yanıltıcı)", _f(x["spearman"]), f"{x['ilk10']}/10", f"{x['ilk20']}/20", f"{_n(x['ilk_yuzde10'])}/{_n(ky)} ({_f(x['ilk_yuzde10_oran'])})"])
    w(_tablo(["eski biçim", "Spearman", "ilk 10 ortak", "ilk 20 ortak", "ilk %10 ortak"], sat))
    w("")
    w("Eski üç biçimin ilk 10 ilçe dağılımı (kendi endekslerinde; yanıltıcı notuyla):\n")
    w(_tablo(["eski biçim", "ilk 10 ilçeleri", "ilk 10 rakip sayıları"],
             [[x["bicim"], _ilce_metni(x["eski_ilk10_ilce"]), ", ".join(str(v) for v in x["eski_ilk10_rakip"])] for x in kars["biciler"].values()]))
    w("")
    n_ = kars["nufus_10dk"]
    b_ = kars["skor_ana_5_4b"]
    w(f"- **nufus_10dk ile (temel çizgi):** Spearman {_f(n_['spearman'])}; ilk 10 ortak {n_['ilk10']}/10, ilk 20 ortak {n_['ilk20']}/20, ilk %10 ortak {_n(n_['ilk_yuzde10'])}/{_n(ky)}.")
    w(f"- **5.4b yerleşim modeli `skor_ana` ile (yalnızca bilgi; geçme ölçütü değildir):** Spearman {_f(b_['spearman'])}; ilk 10 ortak {b_['ilk10']}/10, ilk 20 ortak {b_['ilk20']}/20, ilk %10 ortak {_n(b_['ilk_yuzde10'])}/{_n(ky)}.\n")
    # ---- kayıt
    w("## 7. İkinci ileriye dönük kayıt\n")
    w(dis.get("kayit", "Kayıt bu çalıştırmada bildirilmedi."))
    w("")
    w("## 8. Kontroller\n")
    w(f"- **Tam pytest:** {dis.get('pytest', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **Ad taraması (tools/ad_taramasi.py):** {dis.get('ad_taramasi', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **İlk kayıt (tools/ileriye_kayit.py --sehir {s['meta']['sehir']} --dogrula):** {dis.get('ileriye_kayit', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **İkinci kayıt (tools/market_tek.py --sehir {s['meta']['sehir']} --dogrula):** {dis.get('ikinci_dogrulama', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **Dokunulmayacak dosyaların SHA-256 karşılaştırması (iş öncesi / sonrası):** {dis.get('sha', 'bu çalıştırmada bildirilmedi')}\n")
    w("## 9. Sınırlılıklar\n")
    w("- **Göreli endeks:** aday hücreleri birbirine göre sıralar; ciro, satış, yaya sayısı veya doğruluk ölçüsü değildir. Her sıralama iddiası sıra aralığıyla birlikte okunmalıdır (bölüm 2).")
    w("- Ağırlıklar (nüfus 0,35, ışık 0,15, POI 0,10, rakip 0,15, çekim 0,25) ve Huff alfa (1,8), d_max, d_min, çekicilik ve yürüme eşiği (80 m/dk, dolaşım 1,3) **kalibre edilmedi**; ağırlık oynatma yalnızca duyarlılık gösterir.")
    w(f"- **Karar 50 rakip notu:** {RAKIP_NOTU}")
    w("- **Çift kayıt ayıklanmadı:** aynı mağazanın birden çok kaydı rakip sayısını şişirebilir; ne kadar olduğu bilinmiyor.")
    w("- Rakip = 0 oranı yüksek kaldı (bölüm 5); nedeni bilinmiyor.")
    w("- Kuş uçuşu mesafe köprü, Boğaz, demiryolu ve eğimi dikkate almaz.")
    w(f"- **Karar 48 sınırlılık notu:** {KARAR_48}")
    w(f"  Ek cümle (karar 50): {KARAR_48_EK} Yeni Market endeksi için yaya akışı testi bu raporda hesaplanmadı.\n")
    w("## 10. Önceden bilinenler (karar 50, yönetici)\n")
    w("Bu tanım yazılırken yeni tanım inceleme sırasında bellekte hesaplanmıştı (S2). İlk 10 ilçeleri ve rakip sayıları, rakip = 0 oranları (adaylarda %49,6, ilk %10'da %6,2), eski üç biçimle sıra uyumu (0,957 / 0,956 / 0,9997) "
      "ve ilk 10, ilk 20, ilk %10 ortaklıkları önceden biliniyordu; bu rapordaki sağlama bu değerleri doğrular, yeni bir bulgu üretmez. Üç eski biçimin yaya akışı sonuçları da (0,1652 / 0,1133 / 0,0873) biliniyordu. "
      "Commit sırası kuralın sonuçtan önce yazıldığını gösterir, sonucun tahmin edilemez olduğunu göstermez.\n")
    w("## 11. Bilinmeyenler ve riskler\n")
    w("- **Döngüsellik:** rakip, çekim ve POI bileşenleri aynı kaynaktan (Overture); market kategorisi hem rakip sayımına hem POI sayımına girer. Endeks vekil etiketle doğrulanmadı; bu raporda doğrulama yoktur.")
    w("- **Zaman sızıntısı:** girdilerin tamamı Overture 2026-11-18 ve WorldPop 2025 ile kuruldu; 2026-10-21 arşiv sürümü ve `data/firma/` açılmadı. İleriye dönük kayıt, testin yeni sürümlerle (en erken 2027-06) yapılması için sıralamayı dondurur.")
    w("- Kategori etiketlerinin gerçek mağaza türünü ne kadar yansıttığı ve kaynaktaki kapsam eksikliği bilinmiyor.")
    w("- Nüfus vekili (WorldPop) hane sayısı yerine kullanılıyor; refah vekili (VIIRS) doğrulanmadı.")
    w("- Yaya akışı testi ve Kapı 5 görselleri bu görevin dışındadır; Kapı 5'i yalnızca kullanıcı geçirir.")
    return "\n".join(A)


# ---------------------------------------------------------------- ikinci ileriye dönük kayıt
def _arsiv_plani(sehir, kok):
    return [(f"features/endeks_market_tek_{sehir}.parquet", "endeks", ik.SKOR_SUTUNU_ENDEKS),
            (f"features/market_tek_ozellik_{sehir}.parquet", "ozellik", None),
            (PROFIL, "profil", None)]


def _ilk_kayit_atif(kok, sehir):
    """İlk kaydın (değişmez) kimliği ve temel çizgi ile POI dosyalarının SHA-256 değerleri (atıf; bu kayıtta kopyalanmaz)."""
    yol = ik.kayit_yolu(kok, sehir)
    if not yol.is_file():
        raise ik.ArsivHatasi("ilk ileriye dönük kayıt yok (models/ileriye_kayit_<şehir>.json)")
    k = json.loads(yol.read_text(encoding="utf-8"))
    d = {x["yol"]: x for x in k["dosyalar"]}
    temel = [x for x in k["dosyalar"] if x["rol"] == "temel_cizgi_girdisi"]
    poi = [x for x in k["dosyalar"] if x["rol"] == "overture_poi"]
    if len(temel) != 1 or not poi:
        raise ik.ArsivHatasi("ilk kayıtta temel çizgi ya da POI dosyaları bulunamadı")
    return {"kayit_dosyasi": yol.relative_to(kok).as_posix(), "kayit_sha256": ik.sha256_dosya(yol), "kayit_tarihi": k["kayit_tarihi"],
            "kayit_commit": k["commit"], "arsiv_dizini": k["arsiv_dizini"],
            "temel_cizgi": {"yol": temel[0]["yol"], "sha256": temel[0]["sha256"], "satir_sayisi": temel[0]["satir_sayisi"],
                            "skor_sutunu": k["temel_cizgi"]["skor_sutunu"], "ilk10": k["temel_cizgi"]["ilk10"]},
            "overture_poi": [{"yol": x["yol"], "sha256": x["sha256"], "satir_sayisi": x["satir_sayisi"]} for x in poi],
            "kod_sha256_poi_cek": k["pozitif_yeniden_uretim"]["kod_sha256"], "aday_hucre_sayisi": k["aday_hucre_sayisi"],
            "eski_market_skorlari": [{"ad": x["ad"], "ilk10": x["ilk10"]} for x in k["skorlar"] if x["ad"].startswith("endeks_" + sehir + "_market_")],
            "veri_surumleri": k["veri_surumleri"]}


def kaydet(sehir, donem=ARSIV_DONEM, kok=None, commit=None, kayit_tarihi=None):
    """İkinci ileriye dönük kayıt. Hiçbir skoru yeniden hesaplamaz; dosyaları arşivler, SHA-256 ve ilk %10 sınırını yazar.
    Var olan kayıt ya da farklı içerikli arşiv dosyası ezilmez."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    y = yollar(sehir, kok)
    if y["kayit"].exists():
        raise ik.ArsivCakismasi("ikinci kayıt dosyası zaten var; ezilmez")
    ilk = _ilk_kayit_atif(kok, sehir)
    plan = _arsiv_plani(sehir, kok)
    eksik = [p for p, _, _ in plan if not (kok / p).is_file()]
    if eksik:
        raise ik.ArsivHatasi("kaynak dosya yok: " + ", ".join(eksik))
    ozet = json.loads(y["ozet"].read_text(encoding="utf-8")) if y["ozet"].is_file() else None
    d = pd.read_parquet(kok / plan[0][0], columns=["h3", "endeks", "ham_skor"])
    if d["h3"].duplicated().any():
        raise ik.ArsivHatasi("yinelenen h3: endeks dosyası")
    if len(d) != ilk["aday_hucre_sayisi"]:
        raise ik.ArsivHatasi("aday hücre sayısı ilk kayıtla aynı değil")
    arsiv = kok / "data" / "arsiv" / donem
    ozetler = {}
    for p, _, _ in plan:
        ozetler[p] = ik.sha256_dosya(kok / p)
        h = arsiv / p
        if h.exists() and ik.sha256_dosya(h) != ozetler[p]:
            raise ik.ArsivCakismasi(f"arşivde farklı içerikli dosya var, üzerine yazılmadı: {p}")
    if commit is None:
        git_durumu = ik._git_kaynak_durumu(kok, [p for p, _, _ in plan])
        commit = ik._git_head(kok)
    else:
        git_durumu = None
    for p, _, _ in plan:
        ik.guvenli_kopyala(kok / p, arsiv / p)
    dosyalar = [{"yol": p, "rol": r, "sha256": ozetler[p], "satir_sayisi": ik._satir_sayisi(kok / p)} for p, r, _ in plan]
    kod = pathlib.Path(__file__).resolve()
    kod_yol = "tools/market_tek.py"
    kayit = {
        "surum": 1, "sehir": sehir, "kayit_turu": "ikinci kayıt: tek market endeksi (karar 50)",
        "kayit_tarihi": kayit_tarihi or datetime.date.today().isoformat(),
        "commit": commit, "commit_notu": "kayıt yazılırken HEAD; kaydın kendisi ve yeni dosyalar bu commit'ten sonra eklenir",
        "kaynaklar_git_durumu": git_durumu,
        "esas_siralama_notu": "market için esas sıralama (karar 50): bu kayıttaki yeni market endeksidir; ilk kayıttaki üç biçimli market endeksleri yanında bilgi olarak kalır ve değişmez",
        "ilk_kayit_atif": {k: ilk[k] for k in ("kayit_dosyasi", "kayit_sha256", "kayit_tarihi", "kayit_commit", "arsiv_dizini")},
        "arsiv_dizini": f"data/arsiv/{donem}",
        "en_erken_test_tarihi": ik.EN_ERKEN_TEST,
        "test_kurali": dict(ik.TEST_KURALI, ek="karar 42 aynen geçerli; temel çizgi ve POI dosyaları ilk kayıttaki SHA-256 değerleriyle atıflıdır (bu kayıtta yeniden kopyalanmadı)"),
        "veri_surumleri": ilk["veri_surumleri"],
        "aday_hucre_sayisi": int(len(d)),
        "ilk10_kurali": "ilk kayıttakiyle aynı (kesirli): tasks/faz5-esikler.md: n_ust = 0,10*n; sınır skorundaki eşit gruptan (n_ust - kesin_ustte)/grup_boyu kesri sayılır",
        "dosyalar": dosyalar,
        "skorlar": [{"ad": "endeks_market_tek_" + sehir, "dosya": plan[0][0], "skor_sutunu": ik.SKOR_SUTUNU_ENDEKS, "rol": "ana",
                     "ilk10": ik.ilk_yuzde_ozet(d["endeks"].to_numpy())}],
        "temel_cizgi": ilk["temel_cizgi"],
        "temel_cizgi_notu": "ilk kayıttaki nufus_10dk temel çizgisi (aynı aday kümesi, aynı dosya SHA-256); yeniden hesaplanmadı",
        "overture_poi_atif": ilk["overture_poi"],
        "eski_uc_bicim_bilgi": {"aciklama": "ilk kayıttaki üç biçimli market endekslerinin ilk %10 özetleri (bilgi; " + ESKI_YANILTICI_NOT + ")",
                                "skorlar": ilk["eski_market_skorlari"]},
        "yeni_tanim": {"dosya": PROFIL, "profil_sha256": ozetler[PROFIL],
                       "rakip_kumesi": "nokta_turu == magaza (dört kategori; toptan hariç); zincir ve biçim kullanılmaz; çift kayıt ayıklanmadı",
                       "kod": kod_yol, "kod_sha256": ik.sha256_dosya(kod), "poi_cek_kod_sha256_ilk_kayit": ilk["kod_sha256_poi_cek"],
                       "ozet_dosyasi": y["ozet"].relative_to(kok).as_posix() if ozet else None},
        "acik_konular": [
            "(a) aday hücre dışına düşen yeni kayıtların paydaya girip girmeyeceği: testten önce kullanıcı kararı (ilk kayıt açık konu b)",
            "(b) market için pozitif kümenin ayıklama kuralı testten önce yazılır (karar 42)"],
        "uyari": "Sıralama göreli ilgili-insan endeksidir; ciro veya yaya sayısı değildir. Kayıt endeksin doğru olduğunu göstermez. " + RAKIP_NOTU,
    }
    y["kayit"].write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return kayit


def dogrula(sehir, kok=None):
    """İkinci kaydı diske karşı denetler: arşiv SHA-256, satır sayısı, ilk %10 özetinin arşivden yeniden türetilmesi; ilk kayda atıfların tutarlılığı."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    y = yollar(sehir, kok)
    if not y["kayit"].is_file():
        raise ik.ArsivHatasi("ikinci kayıt dosyası yok")
    k = json.loads(y["kayit"].read_text(encoding="utf-8"))
    arsiv = kok / k["arsiv_dizini"]
    sorunlar, uyarilar = [], []
    for d in k["dosyalar"]:
        a = arsiv / d["yol"]
        if not a.is_file():
            sorunlar.append(f"arşivde dosya yok: {d['yol']}")
        elif ik.sha256_dosya(a) != d["sha256"]:
            sorunlar.append(f"arşiv SHA-256 kayıtla uyuşmuyor: {d['yol']}")
        elif d["satir_sayisi"] is not None and ik._satir_sayisi(a) != d["satir_sayisi"]:
            sorunlar.append(f"arşiv satır sayısı kayıtla uyuşmuyor: {d['yol']}")
        c = kok / d["yol"]
        if not c.is_file():
            uyarilar.append(f"kaynak dosya artık yok: {d['yol']}")
        elif ik.sha256_dosya(c) != d["sha256"]:
            uyarilar.append(f"kaynak dosya kayıttan sonra değişmiş (arşiv kopyası hakem): {d['yol']}")
    yt = k.get("yeni_tanim") or {}
    kod = kok / yt.get("kod", "tools/market_tek.py")
    if not kod.is_file():
        uyarilar.append(f"kod artık yok: {yt.get('kod')}")
    elif ik.sha256_dosya(kod) != yt.get("kod_sha256"):
        uyarilar.append(f"kod kayıttan sonra değişmiş (git'te commit {k['commit'][:7]} sonrası sürümü hakem): {yt.get('kod')}")
    # ilk kayda atıflar
    at = k["ilk_kayit_atif"]
    try:
        ilk = _ilk_kayit_atif(kok, sehir)
    except ik.ArsivHatasi as e:
        sorunlar.append(f"ilk kayıt okunamadı: {e}")
        ilk = None
    if ilk is not None:
        if ilk["kayit_sha256"] != at["kayit_sha256"]:
            sorunlar.append("ilk kayıt dosyası değişmiş (SHA-256 atıfla uyuşmuyor)")
        if ilk["temel_cizgi"] != k["temel_cizgi"]:
            sorunlar.append("temel çizgi atıfı ilk kayıttakiyle uyuşmuyor")
        if ilk["overture_poi"] != k["overture_poi_atif"]:
            sorunlar.append("POI dosyası atıfı ilk kayıttakiyle uyuşmuyor")
        if ilk["aday_hucre_sayisi"] != k["aday_hucre_sayisi"]:
            sorunlar.append("aday hücre sayısı ilk kayıttakiyle uyuşmuyor")
        if ilk["eski_market_skorlari"] != k["eski_uc_bicim_bilgi"]["skorlar"]:
            sorunlar.append("eski üç biçim ilk %10 özetleri ilk kayıttakiyle uyuşmuyor")
        # aday kümesi: ilk kaydın arşivindeki bir endeks dosyasıyla aynı mı
        ik_arsiv = kok / ilk["arsiv_dizini"]
        ref = next((x for x in ilk["eski_market_skorlari"]), None)
        if ref and not sorunlar:
            rp = ik_arsiv / "features" / (ref["ad"] + ".parquet")
            yp = arsiv / k["skorlar"][0]["dosya"]
            if rp.is_file() and yp.is_file():
                if set(ik._kolon(rp, "endeks")["h3"]) != set(ik._kolon(yp, "endeks")["h3"]):
                    sorunlar.append("aday hücre kümesi ilk kaydın endeks dosyasıyla aynı değil")
            else:
                uyarilar.append("aday kümesi karşılaştırması için ilk kayıt arşivindeki dosya bulunamadı")
    if not sorunlar:
        sut = {s["dosya"]: s["skor_sutunu"] for s in k["skorlar"]}
        plan = [(d["yol"], d["rol"], sut.get(d["yol"])) for d in k["dosyalar"]]
        sk = [(p, r, s) for p, r, s in plan if r == "endeks"]
        try:
            n, skorlar = None, []
            for p, r, s in sk:
                dd = ik._kolon(arsiv / p, s)
                if dd["h3"].duplicated().any():
                    raise ik.ArsivHatasi(f"yinelenen h3: {p}")
                n = len(dd)
                skorlar.append({"dosya": p, "ilk10": ik.ilk_yuzde_ozet(dd[s].to_numpy())})
        except ik.ArsivHatasi as e:
            sorunlar.append(f"arşivden yeniden türetme başarısız: {e}")
        else:
            if n != k["aday_hucre_sayisi"]:
                sorunlar.append("aday hücre sayısı kayıtla uyuşmuyor")
            kayitli = {s["dosya"]: s["ilk10"] for s in k["skorlar"]}
            for s in skorlar:
                if kayitli.get(s["dosya"]) != s["ilk10"]:
                    sorunlar.append(f"ilk10 özeti kayıtla uyuşmuyor: {s['dosya']}")
    return {"tamam": not sorunlar, "sorunlar": sorunlar, "kaynak_uyarilari": uyarilar,
            "kontrol_edilen_dosya": len(k["dosyalar"]), "kayit_commit": k["commit"]}


def kayit_metni(k):
    """Rapor bölümü 7 için ikinci kaydın özeti (yalnızca kayıttaki değerler)."""
    o = k["skorlar"][0]["ilk10"]
    sat = [[f"`{d['yol']}`", d["rol"], _n(d["satir_sayisi"]) if d["satir_sayisi"] is not None else "-", f"`{d['sha256'][:16]}...`"] for d in k["dosyalar"]]
    t = [f"- Kayıt: `models/ileriye_kayit_market_tek_{k['sehir']}.json` (kayıt tarihi {k['kayit_tarihi']}); arşiv: `{k['arsiv_dizini']}/` (git dışı). Yeni dosyalar kayıt anındaki HEAD'den (`{k['commit'][:7]}`) sonra eklenir.",
         "- Not (kayıtta yazılı): " + k["esas_siralama_notu"] + ".",
         f"- İlk kayıt değişmedi; atıf: `{k['ilk_kayit_atif']['kayit_dosyasi']}` SHA-256 `{k['ilk_kayit_atif']['kayit_sha256'][:16]}...`, tarih {k['ilk_kayit_atif']['kayit_tarihi']}.",
         f"- Kuralı: ilk %10 ilk kayıttakiyle aynı (kesirli): n = {_n(o['n'])}; ilk %10 kesirli {o['ilk10_kesirli']:.1f}; sınır skoru {o['sinir_skoru']}; sınırda eşit grup {o['sinir_grup_boyu']}; sınır kesri {o['sinir_kesri']}. Test kuralı karar 42 (eşik 0,20; temel çizgi nufus_10dk); temel çizgi ve POI dosyaları için ilk kaydın SHA-256 değerleri atıf olarak yazıldı (yeniden kopyalanmadı).",
         "- Kayıttaki dosyalar:", "", _tablo(["dosya", "rol", "satır", "SHA-256 (ilk 16)"], sat), "",
         "- Eski üç biçimin ilk %10 özetleri kayıtta bilgi olarak, \"" + ESKI_YANILTICI_NOT + "\" notuyla duruyor."]
    return "\n".join(t)


# ---------------------------------------------------------------- CLI
def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(ap)
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    ap.add_argument("--rapor", default=None, help="rapor yolu (proje köküne göre; varsayılan reports/model-faz5-market-tek.md)")
    ap.add_argument("--yeniden", action="store_true", help="bu aracın kendi çıktılarını (kayıt yazılmadan önce) yeniden üret")
    ap.add_argument("--rapor-yeniden", action="store_true", help="hesap yapmadan raporu özet JSON'dan yeniden yaz (yalnızca rapor dosyası)")
    ap.add_argument("--dis", default=None, help="--rapor-yeniden için: kontrol çıktılarını içeren JSON dosyası (pytest, ad_taramasi, ileriye_kayit, ikinci_dogrulama, sha, kayit)")
    ap.add_argument("--kaydet", action="store_true", help="ikinci ileriye dönük kaydı yaz")
    ap.add_argument("--donem", default=ARSIV_DONEM)
    ap.add_argument("--dogrula", action="store_true", help="ikinci kaydı diske karşı denetle (dosya yazmaz)")
    a = ap.parse_args(argv)
    try:
        if a.dogrula:
            r = dogrula(a.sehir, kok=a.kok)
            print(f"kontrol edilen dosya: {r['kontrol_edilen_dosya']}; kayıt commit: {r['kayit_commit']}")
            for u in r["kaynak_uyarilari"]:
                print("UYARI:", u)
            for s in r["sorunlar"]:
                print("SORUN:", s)
            print("DOĞRULAMA:", "TAMAM" if r["tamam"] else "BAŞARISIZ")
            return 0 if r["tamam"] else 1
        if a.kaydet:
            k = kaydet(a.sehir, a.donem, kok=a.kok)
            o = k["skorlar"][0]["ilk10"]
            print(f"kaydedildi: {len(k['dosyalar'])} dosya; aday hücre: {k['aday_hucre_sayisi']}; commit: {k['commit']}; "
                  f"ilk10={o['ilk10_hucre_sayisi']} sınır={o['sinir_skoru']} grup={o['sinir_grup_boyu']} kesir={o['sinir_kesri']}")
            return 0
        if a.rapor_yeniden:
            y = yollar(a.sehir, a.kok, a.rapor)
            s = json.loads(y["ozet"].read_text(encoding="utf-8"))
            dis = json.loads(pathlib.Path(a.dis).read_text(encoding="utf-8")) if a.dis else {}
            if y["kayit"].is_file() and "kayit" not in dis:
                dis["kayit"] = kayit_metni(json.loads(y["kayit"].read_text(encoding="utf-8")))
            y["rapor"].write_text(rapor_yaz(s, dis), encoding="utf-8")
            print("rapor yazıldı:", y["rapor"].name)
            return 0
        s = calistir(a.sehir, a.kok, a.yapilandirma, a.overture_surum, a.rapor, yeniden=a.yeniden)
        print("bitti; sağlama tuttu:", s["ozet"]["saglama"]["tuttu"], "en büyük mutlak fark:", s["ozet"]["saglama"]["bellek_s2_en_buyuk_mutlak_fark"])
        return 0
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi) as hata:
        sh.hata_cik(hata)
        return 2
    except MarketTekHatasi as hata:
        print(f"DUR: {hata}", file=sys.stderr)
        return 3
    except ik.ArsivHatasi as hata:
        print("HATA:", hata, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(cli())
