"""Yaş katmanı ölçümü (20-34 payı), şehir parametreli. Görev: tasks/faz6-yas-katmani.md (ölçüt veriden önce sabitlendi).

Ne yapar:
- WorldPop R2025A yaş-cinsiyet rasterlarından (constrained, 100 m) 20-24, 25-29, 30-34 grupları (kadın + erkek)
  ve toplam (T_F + T_M) rasterlarını şehir bbox'ına kırpar, mevcut tools/h3_indirge.py piksel-hücre kuralıyla
  H3 çözünürlük 9 hücresine toplar (piksel merkezi hücreye atanır).
- Aday hücrelerde (features/endeks_market_tek_<sehir>.parquet) hücre payı = 20-34 nüfusu / toplam nüfus (yüzde).
- İlçe başına p10, p90 (numpy doğrusal aradeğerleme) ve genişlik = p90 - p10 (yüzde puanı).
- Genişliği ESIK_PUAN'dan (kesin) dar ilçe "dar" sayılır. Sayılan ilçelerin en az yarısı dar ise karar "değişmiyor".
  2 yüzde puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur (karar 53).
- Toplam nüfusu 0 olan hücre dışarıda kalır; en az MIN_HUCRE aday hücreli ilçeler sayılır.

Kullanım:
  python tools/yas_katmani.py --sehir istanbul [--ustune-yaz]
Çıktılar: data/islenmis/yas_2034_<sehir>.parquet (git dışı), models/yas_katmani_<sehir>.json (özet; hücre kimliği yok).
"""
import argparse
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sehir as sh  # noqa: E402

ESIK_PUAN = 2.0          # yüzde puanı; kesin küçüktür (< 2,0) dar sayılır
MIN_HUCRE = 10           # bir ilçenin sayılması için en az aday hücre
YUZDELIK = (10, 90)
DUYARLILIK_MIN_TOPLAM = 50.0   # bilgi amaçlı: toplam nüfusu bundan az hücreler çıkarılır
NUFUS_FARK_ESIGI_YUZDE = 2.0
YIL = 2025
YAS_KODLARI = ("f_20", "f_25", "f_30", "m_20", "m_25", "m_30")
TOPLAM_KODLARI = ("T_F", "T_M")
KARAR_DEGISMIYOR = "değişmiyor"
KARAR_DEGISIYOR = "değişiyor"
KEYFILIK_CUMLESI = "2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur."


class YasHatasi(ValueError):
    """Eksik girdi, tutarsız veri ya da sayılacak ilçe yok."""


def ham_dosya_adi(kod, yil=YIL):
    return f"tur_{kod}_{yil}_CN_100m_R2025A_v1.tif"


def kirpik_dosya_adi(kod, sehir, yil=YIL):
    return f"tur_{kod}_{yil}_CN_100m_R2025A_v1_{sehir}_bbox.tif"


def ham_dizin(kok=None):
    return sh._k(kok) / "data/ham/worldpop_yas"


# ---- saf ölçüm (uydurma veriyle test edilir) ----
def olc(tablo, esik_puan=ESIK_PUAN, min_hucre=MIN_HUCRE, yuzdelik=YUZDELIK, min_toplam=0.0):
    """tablo sütunları: adm2_pcode, yas_2034, toplam (aday hücreler; her satır bir hücre).
    Toplamı <= 0 olan hücre dışarıda kalır (pay tanımsız); min_toplam > 0 ise toplamı bundan az olanlar da
    (yalnızca duyarlılık için). Pay yüzde puanı olarak hesaplanır.
    Döner: sözlük (ilceler, sayilan, dar, sayilmayan, karar, dislanan_sifir_toplam)."""
    t = tablo
    sifir = int((~(t["toplam"] > 0)).sum())
    t = t[t["toplam"] > 0]
    if min_toplam > 0:
        t = t[t["toplam"] >= min_toplam]
    pay = 100.0 * t["yas_2034"].to_numpy(dtype="float64") / t["toplam"].to_numpy(dtype="float64")
    d = pd.DataFrame({"adm2_pcode": t["adm2_pcode"].to_numpy(), "pay": pay})
    ilceler, sayilmayan = [], []
    for kod, g in d.groupby("adm2_pcode", sort=True):
        n = int(len(g))
        if n < min_hucre:
            sayilmayan.append({"adm2_pcode": kod, "hucre": n})
            continue
        lo, hi = np.percentile(g["pay"].to_numpy(), list(yuzdelik))
        gen = float(hi - lo)
        ilceler.append({"adm2_pcode": kod, "hucre": n, "p10": float(lo), "p90": float(hi),
                        "genislik_puan": gen, "dar": bool(gen < esik_puan)})
    sayilan = len(ilceler)
    if sayilan == 0:
        raise YasHatasi("sayılacak ilçe yok (hiçbir ilçede yeterli aday hücre yok)")
    dar = sum(1 for r in ilceler if r["dar"])
    karar = KARAR_DEGISMIYOR if dar * 2 >= sayilan else KARAR_DEGISIYOR  # eşitlik: en az yarısı dar -> değişmiyor
    return {"ilceler": ilceler, "sayilan": sayilan, "dar": dar, "sayilmayan": sayilmayan, "karar": karar,
            "dislanan_sifir_toplam": sifir, "kullanilan_hucre": int(len(d))}


def pay_ozeti(tablo, min_toplam=0.0):
    """Aday hücre paylarının genel (ilçesiz) özeti; bilgi amaçlı."""
    t = tablo[tablo["toplam"] > 0]
    if min_toplam > 0:
        t = t[t["toplam"] >= min_toplam]
    p = 100.0 * t["yas_2034"] / t["toplam"]
    return {"hucre": int(len(p)), "min": float(p.min()), "p10": float(np.percentile(p, 10)),
            "medyan": float(np.median(p)), "p90": float(np.percentile(p, 90)), "maks": float(p.max())}


# ---- raster ----
def hucre_topla(yollar, res=9):
    """Her raster için mevcut h3_indirge.nufus_hucre ile hücre toplamı; sonra rasterlar arası toplanır.
    Döner: (Series h3 -> toplam, [raster kaynak toplamı, ...])."""
    import h3_indirge as hi

    toplam, kaynak = None, []
    for y in yollar:
        s, k = hi.nufus_hucre(y, res)
        kaynak.append(float(k))
        toplam = s if toplam is None else toplam.add(s, fill_value=0.0)
    return toplam, kaynak


def kirp_hepsi(sehir, bbox, kok=None, yil=YIL):
    """Ham rasterları şehir bbox'ına kırpar (tools/nufus_cek.kirp); varsa yeniden üretmez.
    Döner: {kod: (kirpik_yol, ozet)}"""
    import nufus_cek as nc

    d = ham_dizin(kok)
    cikti = {}
    for kod in YAS_KODLARI + TOPLAM_KODLARI:
        ham = d / ham_dosya_adi(kod, yil)
        sh.girdi_denetle(ham)
        kp = d / f"kirpik_{sehir}" / kirpik_dosya_adi(kod, sehir, yil)
        if not kp.exists():
            ozet = nc.kirp(ham, kp, bbox)
        else:
            import rasterio
            with rasterio.open(kp) as r:
                ozet = nc.ozet(r.read(1), r.nodata)
        cikti[kod] = (kp, ozet)
    return cikti


# ---- akış ----
def calistir(sehir, kok=None, yapilandirma=None, ustune_yaz=False, res=9, yil=YIL):
    kok_yol = sh._k(kok)
    try:
        bbox = sh.bbox_coz(sehir, yapilandirma=None, yol=yapilandirma)
    except sh.SehirHatasi as e:
        raise YasHatasi(str(e))
    endeks_yol = sh.ozellik("endeks_market_tek", sehir, kok)  # features/endeks_market_tek_<sehir>.parquet
    h3_yol = sh.h3_tablo(sehir, kok)
    sh.girdi_denetle(endeks_yol, h3_yol)
    cik_pq = kok_yol / "data/islenmis" / f"yas_2034_{sehir}.parquet"
    cik_js = kok_yol / "models" / f"yas_katmani_{sehir}.json"
    if not ustune_yaz:
        var = [str(p.relative_to(kok_yol)) for p in (cik_pq, cik_js) if p.exists()]
        if var:
            raise YasHatasi("çıktı zaten var, üzerine yazmak için --ustune-yaz: " + ", ".join(var))

    kirpik = kirp_hepsi(sehir, bbox, kok, yil)
    yas_say, yas_kaynak = hucre_topla([kirpik[k][0] for k in YAS_KODLARI], res)
    top_say, top_kaynak = hucre_topla([kirpik[k][0] for k in TOPLAM_KODLARI], res)

    h3t = pd.read_parquet(h3_yol, columns=["h3", "nufus"])
    aday = pd.read_parquet(endeks_yol, columns=["h3", "adm2_pcode"])
    if aday["h3"].duplicated().any():
        raise YasHatasi("aday kümesinde yinelenen hücre var")
    ad_yol = kok_yol / "data/islenmis" / f"hucre_ilce_{sehir}.parquet"
    ilce_ad = {}
    if ad_yol.exists():
        a = pd.read_parquet(ad_yol, columns=["adm2_pcode", "adm2_name"]).dropna().drop_duplicates("adm2_pcode")
        ilce_ad = dict(zip(a["adm2_pcode"], a["adm2_name"]))

    tum = h3t.rename(columns={"nufus": "nufus_mevcut"}).copy()
    tum["yas_2034"] = yas_say.reindex(tum["h3"]).fillna(0.0).to_numpy()
    tum["toplam"] = top_say.reindex(tum["h3"]).fillna(0.0).to_numpy()
    kapsam_disi_yas = int((~yas_say.index.isin(tum["h3"])).sum() + (~top_say.index.isin(tum["h3"])).sum())
    tum = tum.merge(aday, on="h3", how="left")
    tum["aday"] = tum["adm2_pcode"].notna()
    if int(tum["aday"].sum()) != len(aday):
        raise YasHatasi(f"aday hücrelerin {len(aday) - int(tum['aday'].sum())} tanesi h3 tablosunda yok")
    tum["pay_yuzde"] = np.where(tum["toplam"] > 0, 100.0 * tum["yas_2034"] / tum["toplam"].where(tum["toplam"] > 0, 1.0),
                                np.nan)

    ad = tum[tum["aday"]]
    sonuc = olc(ad)
    duy = olc(ad, min_toplam=DUYARLILIK_MIN_TOPLAM)

    nuf_ad = float(ad["nufus_mevcut"].sum())
    top_ad = float(ad["toplam"].sum())
    fark = (top_ad - nuf_ad) / nuf_ad * 100.0 if nuf_ad else None
    pay_max = float(np.nanmax(tum["pay_yuzde"])) if tum["pay_yuzde"].notna().any() else None
    karsilastirma = {
        "bbox_nufus_mevcut_toplam": float(tum["nufus_mevcut"].sum()),
        "bbox_yas_dosyalari_toplam_T_F_T_M": float(tum["toplam"].sum()),
        "bbox_20_34_toplam": float(tum["yas_2034"].sum()),
        "aday_nufus_mevcut_toplam": nuf_ad,
        "aday_yas_dosyalari_toplam": top_ad,
        "aday_goreli_fark_yuzde": fark,
        "fark_esigi_yuzde": NUFUS_FARK_ESIGI_YUZDE,
        "fark_esigi_asildi": bool(fark is not None and abs(fark) > NUFUS_FARK_ESIGI_YUZDE),
        "aday_20_34_toplam": float(ad["yas_2034"].sum()),
        "aday_toplam_sifir_hucre": int((~(ad["toplam"] > 0)).sum()),
        "aday_mevcut_nufus_sifir_hucre": int((ad["nufus_mevcut"] == 0).sum()),
        "aday_toplam_ve_mevcut_nufus_ikisi_sifir": int(((ad["toplam"] <= 0) & (ad["nufus_mevcut"] == 0)).sum()),
        "aday_hucre_basi_korelasyon_mevcut_nufus_ve_yas_toplam": float(np.corrcoef(ad["nufus_mevcut"], ad["toplam"])[0, 1]),
        "aday_hucre_basi_mutlak_fark_maks": float((ad["toplam"] - ad["nufus_mevcut"]).abs().max()),
        "pay_yuzde_maks_tum_hucre": pay_max,
        "yas_rasteri_kaynak_toplamlari_kirpik": {k: float(v) for k, v in zip(YAS_KODLARI, yas_kaynak)},
        "toplam_rasteri_kaynak_toplamlari_kirpik": {k: float(v) for k, v in zip(TOPLAM_KODLARI, top_kaynak)},
        "h3_tablosu_disina_dusen_hucre": kapsam_disi_yas,
    }

    def ilce_satir(r):
        r = dict(r)
        r["ilce"] = ilce_ad.get(r["adm2_pcode"])
        return r

    ozet = {
        "sehir": sehir, "bbox": bbox, "h3_cozunurluk": res, "yil": yil,
        "kaynak": "WorldPop R2025A v1 yaş-cinsiyet, constrained (CN), 100 m; DOI 10.5258/SOTON/WP00841; CC BY 4.0",
        "yas_gruplari": "20-24, 25-29, 30-34 (kadın + erkek); toplam = T_F + T_M",
        "olcut": {"esik_puan": ESIK_PUAN, "esik_kosulu": "genislik < esik (kesin)", "yuzdelik": list(YUZDELIK),
                  "min_hucre": MIN_HUCRE, "karar_kurali": "dar ilçe sayısı x 2 >= sayılan ilçe -> değişmiyor",
                  "yuzdelik_yontemi": "numpy.percentile doğrusal aradeğerleme", "not": KEYFILIK_CUMLESI},
        "aday_hucre_sayisi": int(len(aday)),
        "dislanan_toplam_sifir_hucre": sonuc["dislanan_sifir_toplam"],
        "kullanilan_hucre": sonuc["kullanilan_hucre"],
        "sayilan_ilce": sonuc["sayilan"], "dar_ilce": sonuc["dar"], "karar": sonuc["karar"],
        "ilceler": [ilce_satir(r) for r in sonuc["ilceler"]],
        "sayilmayan_ilceler": [ilce_satir(r) for r in sonuc["sayilmayan"]],
        "genel_pay_ozeti_yuzde": pay_ozeti(ad),
        "duyarlilik_toplam_50_alti_cikarildi": {
            "esik_toplam": DUYARLILIK_MIN_TOPLAM, "not": "yalnızca bilgi; karar değişmez",
            "kullanilan_hucre": duy["kullanilan_hucre"], "sayilan_ilce": duy["sayilan"], "dar_ilce": duy["dar"],
            "karar": duy["karar"], "sayilmayan_ilceler": [ilce_satir(r) for r in duy["sayilmayan"]],
            "ilceler": [ilce_satir(r) for r in duy["ilceler"]],
        },
        "nufus_karsilastirma": karsilastirma,
    }
    cik_pq.parent.mkdir(parents=True, exist_ok=True)
    cik_js.parent.mkdir(parents=True, exist_ok=True)
    tum[["h3", "aday", "adm2_pcode", "yas_2034", "toplam", "pay_yuzde", "nufus_mevcut"]].rename(
        columns={"toplam": "toplam_yas_dosyalari"}).to_parquet(cik_pq, index=False)
    cik_js.write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--ustune-yaz", action="store_true")
    a = p.parse_args(argv)
    try:
        o = calistir(a.sehir, a.kok, a.yapilandirma, a.ustune_yaz)
    except (YasHatasi, sh.SehirHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)
    print(json.dumps({k: o[k] for k in ("sehir", "aday_hucre_sayisi", "dislanan_toplam_sifir_hucre", "sayilan_ilce",
                                         "dar_ilce", "karar")}, ensure_ascii=False))
    return o


if __name__ == "__main__":
    cli()
