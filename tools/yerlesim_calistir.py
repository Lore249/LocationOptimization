"""Faz 5 Adım 5.4b çalıştırıcı: vekil etiketli yerleşim modeli (makullük testi; ciro/satış/talep tahmini değildir).
Kullanım:
  python tools/yerlesim_calistir.py --sehir istanbul --is-turu market            # hesapla + rapor
  python tools/yerlesim_calistir.py --sehir istanbul --is-turu market --asama hesapla
  python tools/yerlesim_calistir.py --sehir istanbul --is-turu market --asama rapor --test-sayisi "..." --ad-taramasi "..." --sha-sonucu "..." --kurulum-notu "..."
Okur: features/endeks_<sehir>_<is_turu>[_<format>].parquet (ham_ sütunları), features/h3_ozellikler_<sehir>.parquet, models/profiller/*.json,
      models/yerlesim_pozitif_<sehir>.json (kesin pozitif küme, sızıntı sınıfı, ortak/özgü, kalite notu), data/islenmis/h3_<sehir>.parquet,
      data/ham/overture (pozitif POI tablosu; 5.4a koduyla aynı tanım).
Yazar: features/yerlesim_<sehir>_<is_turu>.parquet (git dışı), models/yerlesim_<sehir>_<is_turu>.json, reports/yerlesim_hist_<sehir>_<is_turu>.png,
       reports/model-faz5-yerlesim.md (rapor aşaması). Ara sonuçlar data/islenmis/yerlesim_ara_<sehir>_<is_turu>/ (git dışı) altında önbelleklenir."""
import argparse
import json
import pathlib
import pickle
import sys
import time

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import dogrulama as dg
import sehir as sh
import yerlesim as ym
import yerlesim_isik as yi
import yerlesim_pozitif as yp
import yerlesim_pozitif_calistir as ypc
from izokron import yaricap_toplami, yurume_esigi_m


class DiskOnbellek:
    """Anahtar -> pickle dosyası (git dışı ara dosya). Yarıda kalan çalıştırma kaldığı yerden sürer; anahtar özellik/seed/motor içerir."""

    def __init__(self, dizin):
        self.dizin = pathlib.Path(dizin)
        self.dizin.mkdir(parents=True, exist_ok=True)

    def _yol(self, k):
        return self.dizin / f"{k}.pkl"

    def __contains__(self, k):
        return self._yol(k).exists()

    def __getitem__(self, k):
        with open(self._yol(k), "rb") as f:
            return pickle.load(f)

    def __setitem__(self, k, v):
        with open(self._yol(k), "wb") as f:
            pickle.dump(v, f)


def kesin_kume(pozitif_json, is_turu):
    """Kesin pozitif kategori kümesi: 5.4a tanım 2 varsa (ticari ofis, yazılım ofisi) onun kümesi, yoksa tanım 1 (market, kafe-restoran)."""
    t2 = ((pozitif_json.get("tanim2") or {}).get("tur") or {}).get(is_turu)
    t1 = (pozitif_json.get("tur") or {}).get(is_turu)
    k = t2 or t1
    if not k or not k.get("kategoriler"):
        raise ym.YerlesimHatasi(f"{is_turu}: models/yerlesim_pozitif_*.json içinde kesin pozitif küme yok")
    return tuple(sorted(k["kategoriler"])), k


def sizinti_ozgu(pozitif_json, is_turu):
    """5.4a sızıntı listesinden düzeltilmiş sütunlarla ortak/özgü bileşen adları ve kalan/çıkan listeleri (tanım 2 varsa onun listesi)."""
    s = ((pozitif_json.get("tanim2") or {}).get("sizinti") or {}).get(is_turu) or (pozitif_json.get("sizinti") or {}).get(is_turu)
    if not s:
        raise ym.YerlesimHatasi(f"{is_turu}: sızıntı listesi yok")
    return s


def endeks_dosyalari(kok, sehir, is_turu):
    """[(format|None, yol)]: features/endeks_<sehir>_<is_turu>.parquet varsa tek dosya; yoksa endeks_<sehir>_<is_turu>_<format>.parquet dosyaları."""
    f = pathlib.Path(kok) / "features"
    tek = f / f"endeks_{sehir}_{is_turu}.parquet"
    if tek.exists():
        return [(None, tek)]
    on = f"endeks_{sehir}_{is_turu}_"
    cok = sorted(f.glob(on + "*.parquet"))
    if not cok:
        raise ym.YerlesimHatasi(f"endeks dosyası yok: {sehir}/{is_turu}")
    return [(p.stem[len(on):], p) for p in cok]


def girdi_yukle(sehir, is_turu, kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, yapilandirma=None):
    """Diskten (5.4a çıktıları ve endeks dosyaları) hesapla() girdisini kurar. İş türüne özgü değerler dosyalardan gelir."""
    ym.is_turu_dogrula(is_turu)
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    prof_dizin = kok / "models" / "profiller"
    profiller = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(prof_dizin.glob("*.json"))}
    if is_turu not in profiller:
        raise ym.YerlesimHatasi(f"profil yok: {is_turu}")
    pj = json.loads((kok / "models" / f"yerlesim_pozitif_{sehir}.json").read_text(encoding="utf-8"))
    kume, k5_4a = kesin_kume(pozitif_json=pj, is_turu=is_turu)
    siz = sizinti_ozgu(pj, is_turu)
    # --- endeks dosyaları (profil başına; çok formatlı profilde format başına)
    df_profil, h3 = {}, None
    for ad in profiller:
        try:
            lis = [(f, pd.read_parquet(y)) for f, y in endeks_dosyalari(kok, sehir, ad)]
        except ym.YerlesimHatasi:
            continue
        for f, d in lis:
            if h3 is None:
                h3 = d["h3"].to_numpy()
            if not (d["h3"].to_numpy() == h3).all():
                raise ym.YerlesimHatasi("endeks dosyalarında hücre sırası farklı")
        df_profil[ad] = lis
    profiller = {a: p for a, p in profiller.items() if a in df_profil}
    kayitlar = {a: ym.kayit_yukle_formatsiz(df_profil[a], a, [b["ad"] for b in profiller[a]["bilesenler"]]) for a in profiller}
    d0 = df_profil[is_turu][0][1]
    lat, lng = d0["lat"].to_numpy(), d0["lng"].to_numpy()
    # --- pozitif POI tablosu (5.4a tanımıyla aynı kod) ve etiket
    t, pl, mk = ypc.yukle(kok, sehir, surum)
    pozitif_hepsi = yp.pozitif_kumeler(prof_dizin)
    pozitif_hepsi[is_turu] = kume
    tablo = ypc.pozitif_tablolari(pl, mk, pozitif_hepsi)[is_turu]
    tablo["h3"] = yp.poi_hucresi(tablo["lat"], tablo["lng"])
    sayim_tum = pd.Series(yp.hucre_sayimi(t["h3"].to_numpy(), tablo["h3"]), index=t["h3"].to_numpy())
    aday = pd.Series(t["aday_f5"].to_numpy(dtype=bool), index=t["h3"].to_numpy())
    if set(h3.tolist()) != set(t.loc[t["aday_f5"], "h3"].tolist()):
        raise ym.YerlesimHatasi("endeks hücreleri aday_f5 kümesiyle aynı değil")
    sayim = sayim_tum.reindex(h3).to_numpy()
    y = (sayim > 0).astype(int)
    # --- 10 dk özellikleri ve düzeltilmiş poi
    ho = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok), columns=["h3", "nufus_10dk", "poi_10dk"]).set_index("h3").reindex(h3)
    if ho.isna().any().any():
        raise ym.YerlesimHatasi("h3_ozellikler tablosunda eşleşmeyen hücre var")
    nufus10, poi10 = ho["nufus_10dk"].to_numpy(dtype=float), ho["poi_10dk"].to_numpy(dtype=float)
    kendi = np.rint(yaricap_toplami(lat, lng, tablo["lat"].to_numpy(), tablo["lng"].to_numpy(), np.ones(len(tablo)), yurume_esigi_m(10)))
    poi_duz = yp.poi_duzeltilmis(poi10, kendi)
    poi_toplam = t.set_index("h3")["poi_toplam"].reindex(h3).to_numpy(dtype=float)
    hucre_ici_diger = poi_toplam - sayim.astype(float)
    if (hucre_ici_diger < 0).any():
        raise ym.YerlesimHatasi("hücre içi pozitif POI sayısı hücre POI toplamından büyük")
    poi_kendi_haric = poi_duz - hucre_ici_diger
    if (poi_kendi_haric < 0).any():
        raise ym.YerlesimHatasi("kendi hücresi çıkarılmış poi negatif")
    # --- 5.4a tutarlılık denetimi
    tutarlilik = {"pozitif_hucre": int(y.sum()), "pozitif_hucre_5_4a": int(k5_4a["pozitif_hucre"]),
                  "pozitif_poi": int(len(tablo)), "pozitif_poi_5_4a": int(k5_4a["poi_pozitif"]),
                  "duzeltilmis_poi_toplam": float(poi_duz.sum()),
                  "kendi_poi_toplam": float(kendi.sum())}
    dz = (pj.get("tanim2", {}).get("poi_duzeltme", {}).get(is_turu) or pj.get("poi_duzeltme", {}).get(is_turu))
    if dz:
        tutarlilik["duzeltilmis_poi_toplam_5_4a"] = float(dz["duzeltilmis_toplam"])
        tutarlilik["kendi_poi_toplam_5_4a"] = float(dz["kendi_toplam"])
    if tutarlilik["pozitif_hucre"] != tutarlilik["pozitif_hucre_5_4a"] or tutarlilik["pozitif_poi"] != tutarlilik["pozitif_poi_5_4a"]:
        raise ym.YerlesimHatasi(f"5.4a ile tutarsız pozitif sayıları: {tutarlilik}")
    if dz and (tutarlilik["duzeltilmis_poi_toplam"] != tutarlilik["duzeltilmis_poi_toplam_5_4a"]):
        raise ym.YerlesimHatasi(f"5.4a ile tutarsız düzeltilmiş poi toplamı: {tutarlilik}")
    # --- endeksler (hedef iş türünün formları)
    endeksler = {(f or is_turu): {"endeks": d["endeks"].to_numpy(dtype=float), "ham_skor": d["ham_skor"].to_numpy(dtype=float)}
                 for f, d in df_profil[is_turu]}
    kk = pj.get("kesinlestirme", {}).get(is_turu) or {}
    kalite_notu = kk.get("kullanici_karari") if kk.get("oneri") == "devam" else None
    girdi = {"is_turu": is_turu, "sehir": sehir, "h3": h3, "y": y, "profiller": profiller, "pozitif_kume": kume, "kayitlar": kayitlar,
             "poi_duz": poi_duz, "poi_kendi_haric": poi_kendi_haric, "nufus10": nufus10, "poi10": poi10, "endeksler": endeksler,
             "bloklar": {ym.BLOK_RES: dg.blok_ata(h3, ym.BLOK_RES), ym.BLOK_RES_DUYARLILIK: dg.blok_ata(h3, ym.BLOK_RES_DUYARLILIK)},
             "ortak": list(siz.get("kalacak_ortak_duz") or []), "ozgu": list(siz.get("kalacak_ozgu_duz") or []),
             "sizinti_5_4a": {"cikacak_tam": siz.get("cikacak_tam"), "degistirilecek": siz.get("degistirilecek"),
                              "kalacak_ozgu_duz": siz.get("kalacak_ozgu_duz"), "kalacak_ortak_duz": siz.get("kalacak_ortak_duz"),
                              "kalacak_ozgu": siz.get("kalacak_ozgu")},
             "tutarlilik": tutarlilik, "kalite_notu": kalite_notu, "kendi_pay": float(kendi.sum() / poi10.sum()),
             "overture_surum": surum}
    return girdi


def json_hazirla(x):
    """numpy türlerini ve demetleri JSON'a çevirir; NaN -> null."""
    if isinstance(x, dict):
        return {str(k): json_hazirla(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [json_hazirla(v) for v in x]
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return None if np.isnan(v) else v
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, np.ndarray):
        return json_hazirla(x.tolist())
    return x


def histogram_ciz(sonuc, yol, baslik):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    h = sonuc["histogram"]
    kenar = np.array(h["kenar"])
    orta = (kenar[:-1] + kenar[1:]) / 2
    gen = np.diff(kenar)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    for a, log in zip(ax, (False, True)):
        a.bar(orta, h["etiketsiz"], width=gen * 0.9, alpha=0.6, label="etiketsiz hücre")
        a.bar(orta, h["pozitif"], width=gen * 0.9, alpha=0.6, label="pozitif (etiketli) hücre")
        a.set_xlabel("bölme dışı skor (olasılık; göreli sıralama için)")
        a.set_ylabel("hücre sayısı" + (" (log ölçek)" if log else ""))
        if log:
            a.set_yscale("log")
        a.legend()
    fig.suptitle(baslik)
    fig.tight_layout()
    fig.savefig(yol, dpi=110)
    plt.close(fig)


def parquet_yaz(girdi, sonuc, diz, yol):
    """features/yerlesim_<sehir>_<is_turu>.parquet: h3, etiket, dış katlama, blok, bölme dışı skorlar (ana ve duyarlılık modelleri ayrı sütun)."""
    d = pd.DataFrame({"h3": girdi["h3"], "etiket": girdi["y"], "kat_res6": diz["kat"], "blok_res6": girdi["bloklar"][ym.BLOK_RES],
                      "kat_res5": diz["kat_res5"], "blok_res5": girdi["bloklar"][ym.BLOK_RES_DUYARLILIK],
                      "skor_ana": diz["oof_secilen"], "skor_ana_lojistik": diz["oof_lojistik"], "skor_ana_agac": diz["oof_agac"],
                      "skor_genisletilmis": diz["oof_genis"], "skor_res5": diz["oof_res5"]})
    if diz["oof_kendi_haric"] is not None:
        d["skor_kendi_haric"] = diz["oof_kendi_haric"]
    if sonuc["aciklama"]["verildi"]:
        for j, a in enumerate(diz["ozellik_adlari"]):
            d[f"katki_{a}"] = diz["katki"][:, j]
    d.to_parquet(yol, index=False)


def meta_tamamla(sonuc, girdi):
    """Çalıştırıcıya özgü üst bilgi alanlarını (5.4a tutarlılığı, kalite notu, sızıntı listesi, LightGBM sürümü) sonuca ekler."""
    m = sonuc["meta"]
    m["tutarlilik_5_4a"] = girdi["tutarlilik"]
    m["kalite_notu"] = girdi["kalite_notu"]
    m["kendi_pay"] = girdi["kendi_pay"]
    m["overture_surum"] = girdi["overture_surum"]
    m["sizinti_5_4a"] = girdi["sizinti_5_4a"]
    m["pozitif_poi"] = girdi["tutarlilik"]["pozitif_poi"]
    m["ortak"] = girdi["ortak"]
    m["ozgu"] = girdi["ozgu"]
    m["endeks_formlari"] = list(girdi["endeksler"])
    try:
        import lightgbm
        m["lightgbm_surum"] = lightgbm.__version__
    except Exception:
        m["lightgbm_surum"] = None
    return sonuc


def hesapla(sehir, is_turu, kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, yapilandirma=None, ayar=None, onbellek_kullan=True,
            isik_adlari=None, isik_boot_n=ym.BOOT_N):
    kok = pathlib.Path(kok) if kok else sh.KOK
    t0 = time.time()
    girdi = girdi_yukle(sehir, is_turu, kok, surum, yapilandirma)
    onb = DiskOnbellek(kok / "data" / "islenmis" / f"yerlesim_ara_{sehir}_{is_turu}") if onbellek_kullan else None

    def ilerleme(res, k, tur):
        print(f"  [{time.time() - t0:6.0f}s] {res} dış kat {k} bitti (seçilen tür: {tur})", flush=True)

    sonuc, diz = ym.hesapla(girdi, ayar, onb, ilerleme)
    meta_tamamla(sonuc, girdi)
    f = kok / "features" / f"yerlesim_{sehir}_{is_turu}.parquet"
    parquet_yaz(girdi, sonuc, diz, f)
    yol_json = kok / "models" / f"yerlesim_{sehir}_{is_turu}.json"
    onceki = json.loads(yol_json.read_text(encoding="utf-8")) if yol_json.exists() else {}
    sonuc["dis_kontrol"] = (onceki.get("dis_kontrol") or {})
    eski_isik = onceki.get("isik_inceleme")
    if eski_isik is not None:       # ek inceleme (`--asama isik`) bu komutla SİLİNMEZ; girdi değiştiyse geçerliymiş gibi taşınmaz
        if isik_gecerli_mi(eski_isik, girdi, diz["kat"], isik_adlari):
            sonuc["isik_inceleme"] = eski_isik
            print("ek inceleme (isik_inceleme) korundu: girdisi (özellikler, etiket, bloklar, dış katlama) değişmedi")
        else:
            print("UYARI: önceki ek inceleme (isik_inceleme) bu girdiyle üretilmemiş ya da parmak izi yok; yeniden hesaplanıyor", flush=True)
            sonuc["isik_inceleme"] = isik_hesapla(girdi, diz["kat"], isik_adlari, isik_boot_n)
    yol_json.write_text(json.dumps(json_hazirla(sonuc), ensure_ascii=False, indent=1), encoding="utf-8")
    histogram_ciz(sonuc, kok / "reports" / f"yerlesim_hist_{sehir}_{is_turu}.png",
                  f"{sehir}/{is_turu}: bölme dışı skor histogramı (vekil etiket; göreli sıralama)")
    print(f"hesapla bitti ({time.time() - t0:.0f} s)")
    return sonuc


def isik_girdisi(girdi, kat, adlar=None):
    """Ek inceleme girdisi: ana modeldeki üç özellik değeri (adlar: {isik, nufus, poi} -> profil bileşen adı; varsayılan kendi adları)."""
    ad = {yi.ISIK: yi.ISIK, yi.NUFUS: yi.NUFUS, yi.POI: yi.POI}
    ad.update(adlar or {})
    ana, _ = ym.hedef_ozellikleri(girdi["is_turu"], girdi["profiller"], girdi["kayitlar"], tuple(girdi["pozitif_kume"]), girdi["poi_duz"])
    v = {o["ad"]: o["degerler"] for o in ana}
    eksik = [a for a in ad.values() if a not in v]
    if eksik:
        raise ym.YerlesimHatasi(f"ek inceleme için özellik yok: {eksik}")
    return {k: v[a] for k, a in ad.items()}, girdi["y"], girdi["bloklar"][ym.BLOK_RES], np.asarray(kat)


def isik_hesapla(girdi, kat, adlar=None, boot_n=ym.BOOT_N, ilerleme=None):
    deger, y, bl, kat = isik_girdisi(girdi, kat, adlar)
    return json_hazirla(yi.isik_incelemesi(deger, y, bl, kat, boot_n=boot_n, ilerleme=ilerleme))


def isik_gecerli_mi(eski, girdi, kat, adlar=None):
    """Önceki `isik_inceleme` alanı bu girdiyle (özellikler, etiket, bloklar, dış katlama) üretildiyse True; parmak izi yoksa ya da farklıysa False."""
    if not isinstance(eski, dict) or not (eski.get("ayar") or {}).get("parmak_izi"):
        return False
    deger, y, bl, kat = isik_girdisi(girdi, kat, adlar)
    return eski["ayar"]["parmak_izi"] == yi.parmak_izi(deger, y, bl, kat)


def isik(sehir, is_turu, kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, yapilandirma=None, boot_n=ym.BOOT_N, adlar=None):
    """Ek inceleme (tasks/faz5-yerlesim-b-isik.md; keşifsel, sonuçtan sonra): `isik` katsayısının işareti. Model YENİDEN EĞİTİLMEZ; parquet'e yazılmaz
    (yalnızca okunur: etiket, hücre sırası ve dış katlama atamasının 5.4b ile aynı olduğu denetlenir). JSON'a yalnızca `isik_inceleme` alanı yazılır."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    t0 = time.time()
    girdi = girdi_yukle(sehir, is_turu, kok, surum, yapilandirma)
    d = pd.read_parquet(kok / "features" / f"yerlesim_{sehir}_{is_turu}.parquet", columns=["h3", "etiket", "kat_res6"])
    if not ((d["h3"].to_numpy() == girdi["h3"]).all() and (d["etiket"].to_numpy() == girdi["y"]).all()):
        raise ym.YerlesimHatasi("parquet hücre sırası ya da etiketi girdiyle uyuşmuyor")
    kat = dg.katlama_ata(girdi["bloklar"][ym.BLOK_RES], ym.DIS_KAT, ym.SEED_DIS)
    if not (kat == d["kat_res6"].to_numpy()).all():
        raise ym.YerlesimHatasi("dış katlama ataması parquet'tekiyle aynı değil")
    sonuc = isik_hesapla(girdi, kat, adlar, boot_n, ilerleme=lambda k: print(f"  [{time.time() - t0:6.0f}s] model {k} bitti", flush=True))
    yol_json = kok / "models" / f"yerlesim_{sehir}_{is_turu}.json"
    js = json.loads(yol_json.read_text(encoding="utf-8"))
    js["isik_inceleme"] = sonuc
    yol_json.write_text(json.dumps(js, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"isik bitti ({time.time() - t0:.0f} s)")
    return sonuc


def diger_is_turleri(kok, sehir, is_turu):
    """5.4a pozitif dosyasındaki diğer iş türleri: modellenmiş (models/yerlesim_<sehir>_<tur>.json var) ya da ertelenmiş. Veri dosyalarından okunur."""
    kok = pathlib.Path(kok)
    pj = json.loads((kok / "models" / f"yerlesim_pozitif_{sehir}.json").read_text(encoding="utf-8"))
    out = []
    for t in sorted(pj.get("tur") or {}):
        if t == is_turu:
            continue
        out.append({"is_turu": t, "durum": "modellendi" if (kok / "models" / f"yerlesim_{sehir}_{t}.json").exists() else "ertelendi"})
    return out


def rapor_yolu(kok, sehir, is_turu, ilk_satir):
    """reports/model-faz5-yerlesim.md: dosya yoksa ya da aynı iş türü ve şehrin raporuysa (başlık satırı aynı) orası; başka bir iş türünün
    raporunun üzerine YAZMAZ, o durumda reports/model-faz5-yerlesim-<sehir>-<is_turu>.md kullanılır."""
    kok = pathlib.Path(kok)
    v = kok / "reports" / "model-faz5-yerlesim.md"
    if not v.exists():
        return v
    mevcut = v.read_text(encoding="utf-8").splitlines()[:1]
    return v if mevcut == [ilk_satir] else kok / "reports" / f"model-faz5-yerlesim-{sehir}-{is_turu}.md"


def rapor(sehir, is_turu, kok=None, dis_kontrol=None):
    import yerlesim_rapor as yr
    kok = pathlib.Path(kok) if kok else sh.KOK
    yol_json = kok / "models" / f"yerlesim_{sehir}_{is_turu}.json"
    sonuc = json.loads(yol_json.read_text(encoding="utf-8"))
    if dis_kontrol:
        sonuc["dis_kontrol"] = {**(sonuc.get("dis_kontrol") or {}), **{k: v for k, v in dis_kontrol.items() if v}}
    sonuc["meta"]["diger_is_turleri"] = diger_is_turleri(kok, sehir, is_turu)
    ac = sonuc.get("aciklama") or {}
    if "karma_skor" not in ac:       # düzeltme 1: model yeniden eğitilmeden, parquet'teki bölme dışı skorlardan
        d = pd.read_parquet(kok / "features" / f"yerlesim_{sehir}_{is_turu}.parquet", columns=["kat_res6", "skor_ana"])
        ac["karma_skor"] = json_hazirla(ym.karma_skor_bilgisi(sonuc["ana"]["cv"]["katlamalar"], d["kat_res6"].to_numpy(),
                                                              d["skor_ana"].to_numpy(), sonuc["ana"]["final_tur"]))
        sonuc["aciklama"] = ac
    yol_json.write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding="utf-8")
    metin = yr.rapor_uret(sonuc)
    yol = rapor_yolu(kok, sehir, is_turu, metin.splitlines()[0])
    yol.write_text(metin, encoding="utf-8")
    print("rapor bitti")
    return metin


def cli(argv=None):
    ap = argparse.ArgumentParser()
    sh.arg_ekle(ap)
    ap.add_argument("--is-turu", required=True)
    ap.add_argument("--asama", choices=["hepsi", "hesapla", "isik", "rapor"], default="hepsi")
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    ap.add_argument("--onbellek-yok", action="store_true")
    ap.add_argument("--test-sayisi", default=None)
    ap.add_argument("--ad-taramasi", default=None)
    ap.add_argument("--sha-sonucu", default=None)
    ap.add_argument("--kurulum-notu", default=None)
    ap.add_argument("--git-notu", default=None)
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
        ym.is_turu_dogrula(a.is_turu)
    except (sh.SehirHatasi, ym.YerlesimHatasi) as e:
        sh.hata_cik(e)
    if a.asama in ("hepsi", "hesapla"):
        hesapla(a.sehir, a.is_turu, a.kok, a.overture_surum, a.yapilandirma, onbellek_kullan=not a.onbellek_yok)
    if a.asama == "isik":
        isik(a.sehir, a.is_turu, a.kok, a.overture_surum, a.yapilandirma)
    if a.asama in ("hepsi", "rapor"):
        rapor(a.sehir, a.is_turu, a.kok, {"test_sayisi": a.test_sayisi, "ad_taramasi": a.ad_taramasi,
                                         "sha_sonucu": a.sha_sonucu, "kurulum_notu": a.kurulum_notu, "git_notu": a.git_notu})


if __name__ == "__main__":
    cli()
