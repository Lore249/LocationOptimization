"""Faz 5, Adım 5.6, B bölümüne ek: "yalnızca-merkezilik" temel çizgisi (görev: tasks/faz5-merkezilik-temel-cizgi.md).

Yaya akışı testinde (tasks/faz5-geriye-test.md B.3) yalnızca-nüfus ve toplam POI çizgileri kullanıldı; `tasks/faz5-esikler.md`'deki
yalnızca-merkezilik tanımı (615,4 m içindeki toplam Overture POI sayısı, değerlendirilen iş türünün kendi pozitif kategorileri çıkarılarak) hesaplanmadı.
Bu araç onu dört iş türü için hesaplar. Bilgi amaçlı bir ektir: eşik kararını değiştirmez; yeni eşik ya da karar kuralı yoktur.

Yöntem `tasks/faz5-geriye-test.md` B bölümündekinin aynısıdır: dondurulan birim listesi (244 analiz birimi), günlük ortalama `passage_cnt`, Spearman,
blok bootstrap (1.000 çekim, seed 20261220, çözünürlük 6 blok, yüzdelik %95 aralık), eşleştirilmiş fark. Merkezilik, 5.4'teki `poi_duz` ile aynı koddur:
`poi_10dk` eksi iş türünün (5.4a'da kesinleşen) pozitif POI sayısı, aynı 615,4 m yarıçap (`tools/yerlesim_calistir.py::girdi_yukle`).
Sağlama: nüfus, toplam POI çizgileri ve dört endeksin değerleri `models/geriye_test_market_tek_<şehir>.json` ile BİREBİR aynı olmalı; tutmazsa çalışma durur
ve hiçbir dosya yazılmaz.

Kullanım:
  python tools/merkezilik_temel_cizgi.py --sehir istanbul                 # hesapla; models/ ve reports/ altına yaz (var olanı ezmez)
  python tools/merkezilik_temel_cizgi.py --sehir istanbul --sadece-rapor [--dis ad=metin ...]   # raporu JSON'dan yeniden yaz (hesap yok)
Çıktı: models/merkezilik_temel_cizgi_<şehir>.json ve reports/merkezilik-temel-cizgi.md. Şehre özel sabit yoktur. Eski dosyalara yazılmaz.
Gelir, talep ya da yaya sayısı tahmini yapılmaz."""
import argparse
import datetime
import hashlib
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import geriye_test as gt  # noqa: E402
import geriye_test_b as gb  # noqa: E402
import geriye_test_rapor as rp  # noqa: E402
import izokron as iz  # noqa: E402
import sehir as sh  # noqa: E402
import yerlesim_pozitif as yp  # noqa: E402

TURLER = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
ENDEKS_ANAHTARI = {"market": "market_tek", "kafe_restoran": "kafe_restoran", "ticari_ofis": "ticari_ofis", "yazilim_ofisi": "yazilim_ofisi"}
ETIKET = {"market": "Market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}
YURUME_DK = 10
YARICAP_M = iz.yurume_esigi_m(YURUME_DK)          # 615,4 m; hız ve dolaşım katsayısı kalibre edilmedi
YASAK_SOZCUKLER = rp.YASAK_SOZCUKLER
ZORUNLU_CUMLE = rp.ZORUNLU_CUMLE
SONRADAN_CUMLE = "Bu tablo sonradan eklenen bilgi amaçlı karşılaştırmadır; yaya akışı sonuçları bilindikten sonra hesaplandı."
RAPOR_YOLU = "reports/merkezilik-temel-cizgi.md"
SERI_NUFUS, SERI_POI = gb.TEMEL_CIZGILER
s4, sp, ar, tri, liste = rp.s4, rp.sp, rp.ar, rp.tri, rp.liste


class MerkezilikHatasi(ValueError):
    """Merkezilik hesabı, kategori kümesi ya da sağlama tutarsız."""


# ------------------------------------------------------------------ kategori kümeleri
def kesin_kume(pozitif_json, tur):
    """5.4a'da kesinleşen pozitif kategori kümesi: tanım 2 varsa (ticari ofis, yazılım ofisi) onun kümesi, yoksa tanım 1 (market, kafe-restoran).
    Döner (sıralı demet, 'tanim2' | 'tanim1'). `tools/yerlesim_calistir.py::kesin_kume` ile aynı kural."""
    t2 = ((pozitif_json.get("tanim2") or {}).get("tur") or {}).get(tur)
    t1 = (pozitif_json.get("tur") or {}).get(tur)
    k, ad = (t2, "tanim2") if t2 else (t1, "tanim1")
    if not k or not k.get("kategoriler"):
        raise MerkezilikHatasi(f"{tur}: pozitif küme bulunamadı (models/yerlesim_pozitif_*.json)")
    return tuple(sorted(k["kategoriler"])), ad


def profil_ile_karsilastir(pozitif_json, profil_kumeleri):
    """Profildeki rakip_kumelesme.kategoriler ile kesin küme farklıysa [(tur, kesin, profil)] döner (bilgi; ticari ofis ve yazılım ofisinde fark beklenir:
    karar 34 tanım 2 profil kümesini daraltır)."""
    out = []
    for tur, pk in profil_kumeleri.items():
        kk, _ = kesin_kume(pozitif_json, tur)
        if tuple(sorted(pk)) != kk:
            out.append((tur, kk, tuple(sorted(pk))))
    return out


# ------------------------------------------------------------------ sayım ve merkezilik
def kendi_sayim(hedef_lat, hedef_lng, poi_lat, poi_lng, r_m=None):
    """Her hedef için r_m (varsayılan 615,4 m; dahil) içindeki POI sayısı (kuş uçuşu, haversine); int64."""
    r_m = YARICAP_M if r_m is None else r_m
    poi_lat = np.asarray(poi_lat, dtype=float)
    poi_lng = np.asarray(poi_lng, dtype=float)
    if len(poi_lat) == 0:
        return np.zeros(len(np.asarray(hedef_lat)), dtype="int64")
    return np.rint(iz.yaricap_toplami(hedef_lat, hedef_lng, poi_lat, poi_lng, np.ones(len(poi_lat)), r_m)).astype("int64")


def merkezilik_skoru(poi_10dk, kendi):
    """Merkezilik = toplam POI (615,4 m) eksi iş türünün kendi pozitif POI sayısı; negatif sonuç tutarsızlıktır (5.4'teki `poi_duz` ile aynı)."""
    try:
        return yp.poi_duzeltilmis(poi_10dk, kendi)
    except yp.PozitifHatasi as e:
        raise MerkezilikHatasi(str(e)) from e


# ------------------------------------------------------------------ analiz çekirdeği (bellekte; saf)
def analiz(hucreler, y, ozel, endeks, merkez):
    """endeks, merkez: {tur: dizi} (hücre sırasıyla; 244 birimin hücre değerleri). ozel: h3 indeksli tablo (nufus_10dk, poi_10dk).
    Aynı çekim bütün seriler için kullanılır (çekim yalnızca blok yapısına bağlıdır; seri eklemek diğer serilerin sonucunu değiştirmez)."""
    n = len(hucreler)
    y = np.asarray(y, dtype=float)
    if len(y) != n:
        raise MerkezilikHatasi("y ile hücre sayısı farklı")
    skorlar = {c: gb._hucre_degerleri(ozel, hucreler, c) for c in gb.TEMEL_CIZGILER}
    farklar = []
    for tur in TURLER:
        ek = ENDEKS_ANAHTARI[tur]
        e = np.asarray(endeks[tur], dtype=float)
        m = np.asarray(merkez[tur], dtype=float)
        if len(e) != n or len(m) != n:
            raise MerkezilikHatasi(f"{tur}: dizi uzunluğu hücre sayısıyla aynı değil")
        if np.isnan(e).any() or np.isnan(m).any():
            raise MerkezilikHatasi(f"{tur}: NaN değer")
        if (m < 0).any():
            raise MerkezilikHatasi(f"{tur}: negatif merkezilik")
        skorlar[f"{ek}:endeks"] = e
        skorlar[f"merkezilik:{tur}"] = m
        farklar += [(f"{ek}:endeks", c) for c in gb.TEMEL_CIZGILER] + [(f"{ek}:endeks", f"merkezilik:{tur}")]
    bl = gt.blok_ata(hucreler)
    bs = gt.blok_bootstrap_spearman(y, skorlar, bl, farklar=farklar, n=gt.BOOT_N, seed=gt.BOOT_SEED)
    nokta = {ad: gt.spearman(s, y) for ad, s in skorlar.items()}
    aralik = {ad: gt.aralik_yuzdelik(bs["spearman"][ad]) for ad in skorlar}
    sonuc = {"nokta": nokta, "aralik": aralik,
             "bootstrap": {"n": gt.BOOT_N, "seed": gt.BOOT_SEED, "blok_res": gt.BLOK_RES, "blok_sayisi": int(len(set(bl))), "birim_sayisi": int(n)},
             "endeks": {}}
    for tur in TURLER:
        ek = ENDEKS_ANAHTARI[tur]
        o = {"is_turu": tur, "spearman": nokta[f"{ek}:endeks"], "aralik": aralik[f"{ek}:endeks"], "karar": gt.spearman_karari(nokta[f"{ek}:endeks"]),
             "temel_cizgi": {}}
        for c, seri in ((SERI_NUFUS, SERI_NUFUS), (SERI_POI, SERI_POI), ("merkezilik", f"merkezilik:{tur}")):
            fark = bs["fark"][(f"{ek}:endeks", seri)]
            fa = gt.aralik_yuzdelik(fark)
            lit = fark[~np.isnan(fark)]
            o["temel_cizgi"][c] = {"spearman": nokta[seri], "aralik": aralik[seri], "fark_nokta": nokta[f"{ek}:endeks"] - nokta[seri], "fark_aralik": fa,
                                   "fark_yorumu": gt.fark_yorumu(fa["alt"], fa["ust"]),
                                   "fark_cekim_en_kucuk": float(lit.min()) if len(lit) else None,
                                   "fark_cekim_en_buyuk": float(lit.max()) if len(lit) else None,
                                   "fark_cekim_pozitif_pay": float((lit > 0).mean()) if len(lit) else None}
        sonuc["endeks"][ek] = o
    return sonuc


def _yaprak_farklar(yol, a, b, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append((f"{yol}/{k}", a.get(k, "<yok>"), b.get(k, "<yok>")))
            else:
                _yaprak_farklar(f"{yol}/{k}", a[k], b[k], out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, z) in enumerate(zip(a, b)):
            _yaprak_farklar(f"{yol}[{i}]", x, z, out)
    elif a != b:
        out.append((yol, a, b))


def eski_ile_karsilastir(yeni, eski):
    """Sağlama: `eski` (`geriye_test_market_tek_<şehir>.json` içindeki yaya_akisi; karşılaştırılacak endeksler, nokta ve aralık alanlarıyla kısıtlanmış) ile
    yeni sonuç BİREBİR eşit olmalı (yuvarlama yok). eski['endeks'][ek] içinde yalnızca spearman, aralik, karar ve temel_cizgi[nufus_10dk, poi_10dk] karşılaştırılır.
    Döner [(yol, yeni, eski)]; boşsa tutuyor."""
    a, b = gb._temiz(yeni), gb._temiz(eski)
    out = []
    for ek, bo in b.get("endeks", {}).items():
        ao = a["endeks"].get(ek)
        if ao is None:
            out.append((f"endeks/{ek}", "<yok>", "<var>"))
            continue
        for alan in ("spearman", "aralik", "karar"):
            if alan in bo:
                _yaprak_farklar(f"endeks/{ek}/{alan}", ao.get(alan, "<yok>"), bo[alan], out)
        for c, bt in (bo.get("temel_cizgi") or {}).items():
            _yaprak_farklar(f"endeks/{ek}/temel_cizgi/{c}", ao["temel_cizgi"].get(c, "<yok>"), bt, out)
    for alan in ("nokta", "aralik"):
        for k, v in b.get(alan, {}).items():
            _yaprak_farklar(f"{alan}/{k}", a[alan].get(k, "<yok>"), v, out)
    return out


# ------------------------------------------------------------------ çalıştırıcı
def _sha_bayt(b):
    return hashlib.sha256(b).hexdigest()


def _girdi_yollari(sehir, kok):
    k = pathlib.Path(kok)
    y = {"birimler": k / "models" / f"geriye_test_birimler_{sehir}.csv",
         "onceki_sonuc": k / "models" / f"geriye_test_market_tek_{sehir}.json",
         "ozellik": k / "features" / f"h3_ozellikler_{sehir}.parquet",
         "pozitif_json": k / "models" / f"yerlesim_pozitif_{sehir}.json",
         "endeks:market": k / "features" / f"endeks_market_tek_{sehir}.parquet"}
    for tur in TURLER[1:]:
        y[f"endeks:{tur}"] = k / "features" / f"endeks_{sehir}_{tur}.parquet"
    for tur in TURLER:
        y[f"profil:{tur}"] = k / "models" / "profiller" / f"{tur}.json"
    return y


def calistir(sehir, kok=KOK, surum=sh.VARSAYILAN_OVERTURE_SURUM):
    import yerlesim_calistir as yc
    import yerlesim_pozitif_calistir as ypc
    kok = pathlib.Path(kok)
    cikis = kok / "models" / f"merkezilik_temel_cizgi_{sehir}.json"
    if cikis.exists():
        raise MerkezilikHatasi(f"{cikis.name} var; ezilmez")
    yollar = _girdi_yollari(sehir, kok)
    ham = {"places": sh.places_parquet(sehir, surum, kok), "marketler": sh.marketler_parquet(sehir, surum, kok), "h3_tablo": sh.h3_tablo(sehir, kok)}
    sha_basta = gb.sha_tablosu({**yollar, **{f"ham:{k}": v for k, v in ham.items()}}, kok)
    onceki = json.loads(yollar["onceki_sonuc"].read_text(encoding="utf-8"))
    dondurma_commit = onceki["meta"]["dondurma_commit"]
    # 1) dondurulan birim listesi dondurma commit'iyle aynı mı
    g = f"models/geriye_test_birimler_{sehir}.csv"
    c = gb.git_icerik_sha(kok, dondurma_commit, g)
    w = sha_basta["birimler"]["sha256"]
    wn = _sha_bayt((kok / g).read_bytes().replace(b"\r\n", b"\n"))
    if not (w == c or wn == c):
        raise MerkezilikHatasi(f"birim listesi dondurma commit'i ({dondurma_commit}) ile farklı")
    csv_b = gb._birim_tablosu(kok, sehir)
    kalan = sorted([b for b in csv_b.to_dict("records") if not b["cikarma_nedeni"]], key=lambda b: b["birim"])
    hucreler = [b["hucre"] for b in kalan]
    yolcu = np.array([float(b["gunluk_ortalama"]) for b in kalan], dtype=float)
    if len(kalan) != onceki["birimler"]["analiz_birimi"] or len({b["birim"] for b in kalan}) != len(kalan):
        raise MerkezilikHatasi("analiz birimi sayısı önceki sonuçla aynı değil ya da birim adları tekil değil")
    # 2) endeks tabloları (h3, lat, lng, endeks); hücre sırası ve küme
    tablolar = {}
    for tur in TURLER:
        t = pd.read_parquet(yollar[f"endeks:{'market' if tur == 'market' else tur}"], columns=["h3", "lat", "lng", "endeks"])
        if not t["h3"].is_unique:
            raise MerkezilikHatasi(f"{tur}: endeks dosyasında h3 tekil değil")
        tablolar[tur] = t
    h3_sira = tablolar["kafe_restoran"]["h3"].to_numpy()
    for tur in TURLER:
        if len(tablolar[tur]) != len(h3_sira) or set(tablolar[tur]["h3"]) != set(h3_sira):
            raise MerkezilikHatasi(f"{tur}: endeks hücre kümesi diğerleriyle aynı değil")
    ref = tablolar["kafe_restoran"].set_index("h3")
    for tur in TURLER:
        t = tablolar[tur].set_index("h3").reindex(ref.index)
        if not (np.allclose(t["lat"], ref["lat"], atol=0, rtol=0) and np.allclose(t["lng"], ref["lng"], atol=0, rtol=0)):
            raise MerkezilikHatasi(f"{tur}: hücre merkezi koordinatları diğerleriyle farklı")
    lat, lng = ref["lat"].to_numpy(dtype=float), ref["lng"].to_numpy(dtype=float)
    ozel_tum = pd.read_parquet(yollar["ozellik"], columns=["h3", SERI_NUFUS, SERI_POI]).set_index("h3")
    ho = ozel_tum.reindex(ref.index)
    if ho.isna().any().any():
        raise MerkezilikHatasi("h3_ozellikler tablosunda eşleşmeyen hücre var")
    poi10 = ho[SERI_POI].to_numpy(dtype=float)
    eksik = [h for h in hucreler if h not in ref.index]
    if eksik:
        raise MerkezilikHatasi(f"birim hücresi endeks dosyasında yok ({len(eksik)} adet)")
    # 3) POI ve pozitif kümeler (5.4a koduyla aynı tanım)
    pj = json.loads(yollar["pozitif_json"].read_text(encoding="utf-8"))
    kumeler, kume_kaynak = {}, {}
    for tur in TURLER:
        kumeler[tur], kume_kaynak[tur] = kesin_kume(pj, tur)
        if kumeler[tur] != yc.kesin_kume(pj, tur)[0]:
            raise MerkezilikHatasi(f"{tur}: kesin küme yerlesim_calistir.kesin_kume ile farklı")
    profil_kume = yp.pozitif_kumeler(kok / "models" / "profiller")
    profil_fark = profil_ile_karsilastir(pj, profil_kume)
    t_h3, pl, mk = ypc.yukle(kok, sehir, surum)
    if set(ref.index.tolist()) != set(t_h3.loc[t_h3["aday_f5"], "h3"].tolist()):
        raise MerkezilikHatasi("endeks hücreleri aday_f5 kümesiyle aynı değil")
    tablo = ypc.pozitif_tablolari(pl, mk, kumeler)
    # 4) bağımsız toplam POI sağlaması: aynı kodla, bütün Overture POI'leri (places) -> poi_10dk
    toplam = kendi_sayim(lat, lng, pl["lat"].to_numpy(), pl["lng"].to_numpy())
    toplam_uyumsuz = int((toplam.astype(float) != poi10).sum())
    if toplam_uyumsuz:
        raise MerkezilikHatasi(f"yeniden sayılan toplam POI, h3_ozellikler.poi_10dk ile {toplam_uyumsuz} hücrede farklı")
    # 5) merkezilik (tüm aday hücreler; 5.4a sağlaması için) ve birim hücreleri
    pos = pd.Series(np.arange(len(ref)), index=ref.index)
    ix = pos.loc[hucreler].to_numpy()
    merkez_tum, kendi_tum, kat_bilgi, saglama_54 = {}, {}, {}, {}
    dz_tum = {**(pj.get("poi_duzeltme") or {}), **((pj.get("tanim2") or {}).get("poi_duzeltme") or {})}
    for tur in TURLER:
        tb = tablo[tur]
        kendi = kendi_sayim(lat, lng, tb["lat"].to_numpy(), tb["lng"].to_numpy())
        m = merkezilik_skoru(poi10, kendi)
        kendi_tum[tur], merkez_tum[tur] = kendi, m
        k54 = (pj.get("tanim2") or {}).get("tur", {}).get(tur) or pj["tur"][tur]
        s = {"pozitif_poi": int(len(tb)), "pozitif_poi_5_4a": int(k54["poi_pozitif"]), "kendi_toplam": float(kendi.sum()), "duzeltilmis_toplam": float(m.sum())}
        if int(len(tb)) != int(k54["poi_pozitif"]):
            raise MerkezilikHatasi(f"{tur}: pozitif POI sayısı 5.4a ile farklı ({len(tb)} / {k54['poi_pozitif']})")
        dz = dz_tum.get(tur)
        if dz:
            s.update({"kendi_toplam_5_4a": float(dz["kendi_toplam"]), "duzeltilmis_toplam_5_4a": float(dz["duzeltilmis_toplam"])})
            if s["kendi_toplam"] != s["kendi_toplam_5_4a"] or s["duzeltilmis_toplam"] != s["duzeltilmis_toplam_5_4a"]:
                raise MerkezilikHatasi(f"{tur}: kendi sayım ya da düzeltilmiş toplam 5.4a ile farklı: {s}")
        else:
            s["not"] = "5.4a poi_duzeltme kaydında bu iş türü yok; yalnızca pozitif POI sayısı karşılaştırıldı"
        saglama_54[tur] = s
        kat_bilgi[tur] = {"kume": list(kumeler[tur]), "kaynak": kume_kaynak[tur], "pozitif_poi": int(len(tb)),
                          "birim_kendi_ortanca": float(np.median(kendi[ix])), "birim_merkezilik_ortanca": float(np.median(m[ix])),
                          "birim_merkezilik_en_kucuk": float(m[ix].min()), "birim_merkezilik_en_buyuk": float(m[ix].max()),
                          "birim_kendi_sifirdan_buyuk": int((kendi[ix] > 0).sum()),
                          "kaynak_dosya": ("marketler parquet (nokta_turu == 'magaza'; tax_primary, operating_status)" if tur == "market"
                                           else "places parquet (taxonomy.primary, operating_status)")}
    if not (poi10[ix] >= 0).all():
        raise MerkezilikHatasi("poi_10dk negatif")
    # 6) analiz
    endeks_b = {tur: tablolar[tur].set_index("h3").loc[hucreler, "endeks"].to_numpy(dtype=float) for tur in TURLER}
    merkez_b = {tur: merkez_tum[tur][ix].astype(float) for tur in TURLER}
    ana = analiz(hucreler, yolcu, ho, endeks_b, merkez_b)
    # 7) sağlama: önceki sonuçla birebir
    eski_ya = onceki["yaya_akisi"]
    eski_k = {"endeks": {ek: {k: eski_ya["endeks"][ek][k] for k in ("spearman", "aralik", "karar")} for ek in ENDEKS_ANAHTARI.values()},
              "nokta": {k: eski_ya["nokta"][k] for k in (SERI_NUFUS, SERI_POI, *[f"{ek}:endeks" for ek in ENDEKS_ANAHTARI.values()])},
              "aralik": {k: eski_ya["aralik"][k] for k in (SERI_NUFUS, SERI_POI, *[f"{ek}:endeks" for ek in ENDEKS_ANAHTARI.values()])}}
    for ek in ENDEKS_ANAHTARI.values():
        eski_k["endeks"][ek]["temel_cizgi"] = {c: eski_ya["endeks"][ek]["temel_cizgi"][c] for c in gb.TEMEL_CIZGILER}
    farklar = eski_ile_karsilastir(ana, eski_k)
    if farklar:
        raise MerkezilikHatasi(f"sağlama tutmadı: {len(farklar)} fark, ilk: {farklar[:3]!r}")
    sha_sonda = gb.sha_tablosu({**yollar, **{f"ham:{k}": v for k, v in ham.items()}}, kok)
    esit_sha = {k: sha_basta[k]["sha256"] == sha_sonda[k]["sha256"] for k in sha_basta}
    if not all(esit_sha.values()):
        raise MerkezilikHatasi(f"girdi dosyası çalışma sırasında değişti: {[k for k, v in esit_sha.items() if not v]}")
    n = len(hucreler)
    denetim = [
        ("kalan birim sayısı = önceki sonuçtaki analiz birimi sayısı (244)", n == onceki["birimler"]["analiz_birimi"], n),
        ("birim adları tekil; birim hücreleri dört endeks dosyasında var", True, n),
        ("merkezilik negatif değil (bütün aday hücreler, dört tür)", all(bool((m >= 0).all()) for m in merkez_tum.values()), int(len(ref))),
        ("merkezilik NaN değil (birimler)", all(not np.isnan(m).any() for m in merkez_b.values()), n),
        ("yolcu ölçüsü negatif/NaN değil", bool((yolcu >= 0).all() and not np.isnan(yolcu).any()), float(yolcu.min())),
        ("endeks 0-100 aralığında (birimler, dört dosya)", all(bool(((e >= 0) & (e <= 100)).all()) for e in endeks_b.values()), None),
        ("yeniden sayılan toplam POI = h3_ozellikler.poi_10dk (bütün aday hücreler; uyumsuz hücre sayısı)", toplam_uyumsuz == 0, toplam_uyumsuz),
        ("pozitif POI sayıları 5.4a ile aynı (dört tür)", True, {t: s["pozitif_poi"] for t, s in saglama_54.items()}),
        ("Spearman değerleri [-1, 1] aralığında", all(-1 <= v <= 1 for v in ana["nokta"].values() if not math.isnan(v)), None),
        ("bootstrap: her seri için geçerli çekim sayısı", {k: v["gecerli"] for k, v in ana["aralik"].items()}, None),
    ]
    simdi = datetime.datetime.now().astimezone()
    sonuc = {
        "meta": {"sehir": sehir, "calisma_zamani": simdi.isoformat(timespec="seconds"), "gorev_dosyasi": "tasks/faz5-merkezilik-temel-cizgi.md",
                 "yontem": "tasks/faz5-geriye-test.md B; tanım tasks/faz5-esikler.md (yalnızca-merkezilik)", "esik": gt.SPEARMAN_ESIGI, "seed": gt.BOOT_SEED,
                 "boot_n": gt.BOOT_N, "blok_res": gt.BLOK_RES, "aralik": "yüzde 95, yüzdelik (p2,5 - p97,5)", "yaricap_m": YARICAP_M, "yurume_dk": YURUME_DK,
                 "hiz_m_dk": 80.0, "dolasim": 1.3, "kalibre_edilmedi": True, "overture_surum": surum, "dondurma_commit": dondurma_commit,
                 "bilgi_amacli": "Sonradan eklenen bilgi amaçlı karşılaştırma; yaya akışı sonuçları bilindikten sonra hesaplandı; eşik kararını değiştirmez; yeni eşik ya da karar kuralı yoktur"},
        "birimler": {k: onceki["birimler"][k] for k in ("analiz_birimi", "farkli_hucre", "blok_sayisi", "toplam_birim", "kapsama_orani")},
        "girdiler": {"sha256_basta": sha_basta, "sha256_sonda": sha_sonda, "esit": esit_sha,
                     "birim_listesi_dondurma_commit_ile_ayni": True, "aday_hucre_sayisi": int(len(ref))},
        "kategoriler": kat_bilgi, "profil_kume_farki": [{"tur": t, "kesin": list(k), "profil": list(p)} for t, k, p in profil_fark],
        "yaya_akisi": ana,
        "saglama": {"karsilastirilan": f"models/geriye_test_market_tek_{sehir}.json", "karsilastirilan_seri": sorted(eski_k["nokta"]), "fark_sayisi": len(farklar),
                    "birebir": True, "saglama_5_4a": saglama_54, "toplam_poi_uyumsuz_hucre": toplam_uyumsuz},
        "denetimler": [{"ad": a, "sonuc": s, "deger": v} for a, s, v in denetim],
    }
    return gb._temiz(sonuc)


# ------------------------------------------------------------------ rapor
def _fark_hucre(t):
    return f"{sp(t['fark_nokta'])} {ar(t['fark_aralik'])}; {t['fark_yorumu']}"


def _spa(o):
    return f"{s4(o['spearman'])} {ar(o['aralik'])}"


def ilk_tablo(j):
    ya = j["yaya_akisi"]
    L = ["| İş türü | Endeks Spearman (%95 aralık) | Yalnızca nüfus | Yalnızca merkezilik | Toplam POI | Endeks − nüfus | Endeks − merkezilik | Endeks − toplam POI |",
         "|---|---|---|---|---|---|---|---|"]
    for tur in TURLER:
        e = ya["endeks"][ENDEKS_ANAHTARI[tur]]
        tc = e["temel_cizgi"]
        L.append(f"| {ETIKET[tur]} | {_spa(e)} | {_spa(tc[SERI_NUFUS])} | {_spa(tc['merkezilik'])} | {_spa(tc[SERI_POI])} | "
                 f"{_fark_hucre(tc[SERI_NUFUS])} | {_fark_hucre(tc['merkezilik'])} | {_fark_hucre(tc[SERI_POI])} |")
    return L


def _yorum_cumleleri(j):
    ya = j["yaya_akisi"]
    out = []
    for tur in TURLER:
        e = ya["endeks"][ENDEKS_ANAHTARI[tur]]
        tc = e["temel_cizgi"]
        out.append(f"- **{ETIKET[tur]}:** endeks {s4(e['spearman'])} ({e['karar']}); yalnızca merkezilik {s4(tc['merkezilik']['spearman'])}, yalnızca nüfus {s4(tc[SERI_NUFUS]['spearman'])}. "
                   f"Endeks − merkezilik farkı {sp(tc['merkezilik']['fark_nokta'])} {ar(tc['merkezilik']['fark_aralik'])}: {tc['merkezilik']['fark_yorumu']}. "
                   f"Endeks − nüfus farkı {sp(tc[SERI_NUFUS]['fark_nokta'])} {ar(tc[SERI_NUFUS]['fark_aralik'])}: {tc[SERI_NUFUS]['fark_yorumu']}.")
    mc = [(ETIKET[t], ya["endeks"][ENDEKS_ANAHTARI[t]]["temel_cizgi"]["merkezilik"]) for t in TURLER]
    ust = [ad for ad, o in mc if o["spearman"] >= rp.ESIK]
    ic = [ad for ad, o in mc if rp._icerir(o["aralik"], rp.ESIK)]
    out.append(f"- **Çizginin kendisi eşik 0,4 ile karşılaştırıldığında:** yalnızca merkezilik çizgisi 0,4 ve üstünde olan iş türleri: {liste(ust)}; aralığı 0,4'ü içerenler: {liste(ic)}. "
               "Bu bir karar kuralı değildir (temel çizgiye eşik uygulanmaz); yalnızca çizginin kendi düzeyini gösterir; endeksle karşılaştırma fark sütunlarındadır. "
               "Dört merkezilik çizgisi toplam POI çizgisine çok yakın olduğundan endeks − merkezilik ve endeks − toplam POI farkları iki bağımsız kanıt sayılmamalıdır.")
    return out


def rapor_uret(j):
    ya, b, m, kat = j["yaya_akisi"], j["birimler"], j["meta"], j["kategoriler"]
    bt = ya["bootstrap"]
    L = []
    A = L.append
    A("# Faz 5, Adım 5.6, B bölümüne ek: yalnızca-merkezilik temel çizgisi (dört iş türü)")
    A("")
    A("## Durum")
    A("")
    A(f"Hesaplandı ({m['sehir']}); sayılar `models/merkezilik_temel_cizgi_{m['sehir']}.json` dosyasından koddan üretildi. Çalışma zamanı: {m['calisma_zamani']}. "
      "**Sonradan eklenen bilgi amaçlı karşılaştırma:** bu hesap yaya akışı sonuçları bilindikten sonra istendi; eşik kararını değiştirmez (karar 51: dört iş türünün hiçbiri 0,4'ü geçmedi) ve "
      "yeni bir eşik ya da karar kuralı getirmez. Eşik, birim listesi, seed ve yöntem değişmedi; kalibre edilmedi. Yaya sayısı, gelir ya da talep tahmini içermez. Kapıyı yalnızca kullanıcı geçirir.")
    A("")
    A(f"Test 4, yaya akışı uyumu: {b['analiz_birimi']} analiz birimi (istasyon), {b['blok_sayisi']} çözünürlük 6 blok; aralık %95 yüzdelik, {tri(bt['n'])} çekim, seed {bt['seed']}. "
      "Fark = endeks Spearman'ı eksi temel çizgi Spearman'ı, her çekimde eşleştirilmiş; aralığı 0'ı içeriyorsa \"ayırt edilemiyor\", tümü 0'ın üstündeyse \"temel çizgiden yüksek\", "
      "tümü altındaysa \"temel çizgiden düşük\". Market satırı yeni tek Market endeksidir (karar 50).")
    A("")
    A(SONRADAN_CUMLE)
    A("")
    L += ilk_tablo(j)
    A("")
    A("**Fark yorumu (ölçülen sayılardan):**")
    A("")
    L += _yorum_cumleleri(j)
    A("")
    A(f"**{ZORUNLU_CUMLE}** Turnike geçişi yaya sayısı değildir. Spearman'ın temel çizgiden yüksek olması da bir başarı ya da kanıt anlamına gelmez; "
      "düşük olması endeksin yaya akışıyla ilgisiz olduğunu göstermez.")
    A("")
    A("## Girdi")
    A("")
    A(f"- Birim listesi (dondurulmuş, değişmedi): `models/geriye_test_birimler_{m['sehir']}.csv`; {b['toplam_birim']} birim, {b['analiz_birimi']} analizde, {b['farkli_hucre']} farklı hücre, "
      f"{b['blok_sayisi']} çözünürlük 6 blok. Yolcu ölçüsü: günlük ortalama `passage_cnt` (aynı sütun).")
    A(f"- Endeksler: `features/endeks_market_tek_{m['sehir']}.parquet` (Market), `features/endeks_{m['sehir']}_<tür>.parquet` (kafe-restoran, ticari ofis, yazılım ofisi); sütunlar `h3`, `lat`, `lng`, `endeks`.")
    A(f"- Nüfus ve toplam POI çizgileri: `features/h3_ozellikler_{m['sehir']}.parquet`, sütunlar `nufus_10dk` ve `poi_10dk` (önceki çalıştırmayla aynı sütunlar).")
    A(f"- Merkezilik için POI sayımı: Overture {m['overture_surum']}, `places` parquet (`taxonomy.primary`, `operating_status`, koordinat; toplam POI ve kafe-restoran, ticari ofis, yazılım ofisi pozitifleri) "
      f"ve `marketler` parquet (`nokta_turu == magaza`, `tax_primary`, `operating_status`, koordinat; Market pozitifleri). Hücre aday kümesi `data/islenmis/h3_{m['sehir']}.parquet`, "
      "`hucre_ilce_*`, `ilce_kapsam_*`, `kategori_10dk_*` ile (`aday_f5`), 5.4a ile aynı kodla (`tools/yerlesim_pozitif_calistir.py`) kuruldu. İşletme adı okunmadı ya da yazılmadı.")
    A("- Pozitif kategori listeleri `models/yerlesim_pozitif_" + m["sehir"] + ".json` dosyasından (5.4a kesinleşen tanım; ticari ofis ve yazılım ofisi için `tanim2`, karar 34) alındı; "
      "profil kümeleri `models/profiller/*.json` içindeki `rakip_kumelesme.kategoriler` ile karşılaştırıldı (aşağıda). Kategori listeleri:")
    A("")
    A("| İş türü | Kaynak | Pozitif kategoriler (`taxonomy.primary`) | Pozitif POI (şehir) | Birimlerde ortanca kendi sayım | Birimlerde ortanca merkezilik |")
    A("|---|---|---|---|---|---|")
    for tur in TURLER:
        k = kat[tur]
        A(f"| {ETIKET[tur]} | {k['kaynak']}; {k['kaynak_dosya']} | " + ", ".join(f"`{x}`" for x in k["kume"]) + f" | {tri(k['pozitif_poi'])} | {str(k['birim_kendi_ortanca']).replace('.', ',')} | {str(k['birim_merkezilik_ortanca']).replace('.', ',')} |")
    A("")
    if j["profil_kume_farki"]:
        A("Profil kümesinden farklı kesin kümeler: " + "; ".join(f"{ETIKET[f['tur']]} (kesin: " + ", ".join(f['kesin']) + "; profil: " + ", ".join(f['profil']) + ")" for f in j["profil_kume_farki"])
          + ". Fark beklenir: karar 34 tanım 2 ticari ofis ve yazılım ofisi kümelerini daraltır; kafe-restoran ve market kümeleri profille aynıdır.")
    else:
        A("Kesin kümeler profil kümeleriyle aynıdır.")
    A("")
    A("## Çıktı")
    A("")
    A(f"- `models/merkezilik_temel_cizgi_{m['sehir']}.json` (bütün sayılar, girdi SHA-256 değerleri, seed, kategori listeleri); bu rapor (`{RAPOR_YOLU}`, koddan üretildi).")
    A("- Kod: `tools/merkezilik_temel_cizgi.py`; test: `tests/test_merkezilik_temel_cizgi.py` (uydurma veri). Eski sonuç dosyaları ve raporlar değişmedi.")
    A("")
    A("## Ne yapıldı")
    A("")
    A(f"- **Merkezilik tanımı** (`tasks/faz5-esikler.md`): birimin hücresinde, hücre merkezinden {str(round(m['yaricap_m'], 1)).replace('.', ',')} m "
      f"({m['yurume_dk']} dk × {m['hiz_m_dk']:g} m/dk / {str(m['dolasim']).replace('.', ',')}; kuş uçuşu, haversine; hız ve dolaşım katsayısı kalibre edilmedi) içindeki toplam Overture POI sayısı (`poi_10dk`) "
      "eksi aynı yarıçaptaki iş türünün kendi pozitif POI sayısı. Pozitif POI = kümede kategorili ve kalıcı kapalı olmayan kayıt. Bu, 5.4 yerleşim modelindeki `poi_duz` ile aynı koddur.")
    A("- **Bu temel çizgi endeksteki `poi` bileşeninin kendi kategorisi çıkarılmış hâlidir.** Kafe-restoran ve yazılım ofisi profillerinde `poi` bileşeni yoktur; yine de çizgi dört iş türü için hesaplandı.")
    A(f"- **Yöntem** (`tasks/faz5-geriye-test.md` B bölümü, `tools/geriye_test.py` işlevleri): Spearman eşit değerlerde ortalama sırayla; blok bootstrap {tri(bt['n'])} çekim, seed {bt['seed']}, çözünürlük {bt['blok_res']} "
      f"({bt['blok_sayisi']} blok, {bt['birim_sayisi']} birim); aynı çekim bütün seriler için kullanıldı, fark eşleştirilmiş hesaplandı. Tanımsız çekim atılırdı ve sayılırdı (bu çalışmada geçerli/NaN çekim aşağıda).")
    A("")
    A("| İş türü | Endeks (geçerli/NaN çekim) | Nüfus | Merkezilik | Toplam POI |")
    A("|---|---|---|---|---|")
    for tur in TURLER:
        e = ya["endeks"][ENDEKS_ANAHTARI[tur]]
        tc = e["temel_cizgi"]
        def gn(o):
            return f"{o['aralik']['gecerli']}/{o['aralik']['nan']}"
        A(f"| {ETIKET[tur]} | {gn(e)} | {gn(tc[SERI_NUFUS])} | {gn(tc['merkezilik'])} | {gn(tc[SERI_POI])} |")
    sf = []
    for tur in TURLER:
        for c, ad in (("merkezilik", "yalnızca merkezilik"), (SERI_NUFUS, "yalnızca nüfus"), (SERI_POI, "toplam POI")):
            a = ya["endeks"][ENDEKS_ANAHTARI[tur]]["temel_cizgi"][c]["fark_aralik"]
            if not rp._nan(a["alt"]) and min(abs(a["alt"]), abs(a["ust"])) <= 0.02:
                sf.append(f"{ETIKET[tur]} / {ad} [{s4(a['alt'])}; {s4(a['ust'])}]")
    A("")
    A("Fark aralığının bir ucu 0'a 0,02 ya da daha yakın olan çiftler: " + liste(sf) + ". Bu uçlar 1.000 çekimde örnekleme gürültüsü içindedir; etiket başka bir çekim sayısıyla değişebilir.")
    A("")
    A("## Doğrulama")
    A("")
    sg = j["saglama"]
    A(f"- **Sağlama (birebir):** aynı kodla yeniden üretilen yalnızca-nüfus ve toplam POI çizgileri ile dört endeksin (Market, kafe-restoran, ticari ofis, yazılım ofisi) Spearman, %95 aralık, karar ve "
      f"fark/etiket değerleri `{sg['karsilastirilan']}` ile yuvarlama olmadan tam eşit: fark sayısı **{sg['fark_sayisi']}**. Karşılaştırılan seriler: " + ", ".join(f"`{x}`" for x in sg["karsilastirilan_seri"]) + ". Tutmasaydı çalışma durur, dosya yazılmazdı.")
    A(f"- **Toplam POI bağımsız sayımı:** `places` parquet'ten aynı yarıçapla yeniden sayılan toplam POI, `poi_10dk` ile {tri(j['girdiler']['aday_hucre_sayisi'])} aday hücrenin hepsinde aynı (uyumsuz hücre: {sg['toplam_poi_uyumsuz_hucre']}).")
    A("- **5.4a ile tutarlılık:** pozitif POI sayısı dört tür için 5.4a kaydıyla aynı. Kendi sayım toplamı ve düzeltilmiş toplam, 5.4a `poi_duzeltme` kaydındaki iş türleri için aynı:")
    for tur in TURLER:
        s = sg["saglama_5_4a"][tur]
        if "kendi_toplam_5_4a" in s:
            A(f"  - {ETIKET[tur]}: pozitif POI {tri(s['pozitif_poi'])}; kendi sayım toplamı {tri(s['kendi_toplam'])} (5.4a: {tri(s['kendi_toplam_5_4a'])}); düzeltilmiş toplam {tri(s['duzeltilmis_toplam'])} (5.4a: {tri(s['duzeltilmis_toplam_5_4a'])}).")
        else:
            A(f"  - {ETIKET[tur]}: pozitif POI {tri(s['pozitif_poi'])} (5.4a ile aynı); kendi sayım toplamı {tri(s['kendi_toplam'])}. 5.4a `poi_duzeltme` kaydında bu tür yok, toplamlar karşılaştırılamadı.")
    for dn in j["denetimler"]:
        if isinstance(dn["sonuc"], dict):
            A(f"- {dn['ad']}: " + ", ".join(f"{k.split(':')[0]}{':' + k.split(':')[1] if ':' in k else ''} {v}" for k, v in dn["sonuc"].items()))
        else:
            A(f"- {dn['ad']}: {'tamam' if dn['sonuc'] else 'HATA'}" + (f" ({dn['deger']})" if dn["deger"] is not None else ""))
    es = j["girdiler"]["esit"]
    A(f"- Girdi dosyalarının SHA-256 değerleri başta ve sonda aynı: {'evet' if all(es.values()) else 'HAYIR'} ({len(es)} dosya); birim listesi dondurma commit'indeki içerikle aynı: evet.")
    A("- Olasılık değeri yoktur (toplamı 1 denetimi uygulanmaz); Spearman değerleri [-1, 1] aralığında; merkezilik, yolcu ölçüsü ve endeks negatif ya da NaN değil; "
      "uzaklıklar yalnızca metre cinsindendir (615,4 m; BallTree yarıçapı radyana, Dünya yarıçapıyla bölünerek çevrilir), kilometre karışıklığı yok; hücre ve birim sayıları girdiyle aynıdır.")
    if j.get("dis_denetim"):
        for k, v in j["dis_denetim"].items():
            A(f"- {k}: {v}")
    A("")
    A("## Bilinmeyenler")
    A("")
    A("- **Tanım sınırlılığı:** bu çizgi \"genel kentsel yoğunluk\" eksenini temsil eder; iş türünün kendi kategorisi çıkarılmıştır, ama diğer iş türlerinin POI'leri (ör. kafe-restoran çizgisinde market, ofis) ve istasyon POI'leri sayıma dahildir. "
      "İstasyon POI'lerinin etkisi ölçülmedi.")
    A("- **Düşük ya da yüksek uyumun nedeni bilinmiyor.** Bu çalışma neden ayrıştırmadı. Turnike geçişi yaya sayısı değildir; hat kapasitesi ve aktarma yapısı yolcuyu etkiler.")
    A(f"- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir ({b['analiz_birimi']} birim, {b['blok_sayisi']} blok); sonuç raysız bölgelere genellenemez; aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir "
      "(eşleme hatası, ölçüm tanımı ve veri kapsamı hariç). Blok sayısı az olduğundan aralıklar gerçekte olduğundan dar çıkmış olabilir.")
    A("- **Önceden bilinenler:** " + SONRADAN_CUMLE + " Bu hesap, yaya akışı sonuçları (endeks ve iki temel çizgi) bilindikten sonra istendi; tanım ise sonuçlardan önce `tasks/faz5-esikler.md` içinde yazılmıştı. "
      "Sonuç, bağımsız ve önceden belirlenmiş bir test gibi okunmamalıdır; karar 51'i değiştirmez.")
    A("- Market sonucunun geçtiği her yerde taşınan notlar (" + rp.MARKET_NOTU + "; " + rp.MARKET_AYIRT + ") bu çalışmada geçerlidir; Market endeksi hiçbir çizgiyi geçmedi.")
    A("- Zaman: yolcu 2025, POI " + m["overture_surum"] + ". Çift kayıtlar ayıklanmadı; sayımlar yüksek tarafa sapmış olabilir. Hız ve dolaşım katsayısı kalibre edilmedi.")
    A("- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir; Kapı 5 kararı kullanıcınındır.")
    A("")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sehir", required=True)
    ap.add_argument("--rapor-yolu", default=RAPOR_YOLU)
    ap.add_argument("--sadece-rapor", action="store_true", help="JSON'u yeniden hesaplamadan okuyup raporu yeniden yazar")
    ap.add_argument("--dis", action="append", default=[], help="Doğrulama bölümüne eklenecek 'ad=metin' (yalnızca rapor)")
    a = ap.parse_args(argv)
    yol = KOK / "models" / f"merkezilik_temel_cizgi_{a.sehir}.json"
    cikis_rapor = KOK / a.rapor_yolu
    if not a.sadece_rapor:                 # ezme denetimi, hiçbir şey yazılmadan ve hesap başlamadan ÖNCE: biri varsa hiçbiri yazılmaz
        var = [x.relative_to(KOK).as_posix() for x in (yol, cikis_rapor) if x.exists()]
        if var:
            raise MerkezilikHatasi(f"{', '.join(var)} var; ezilmez (hiçbir dosya yazılmadı)")
    if a.sadece_rapor:
        cikti = json.loads(yol.read_text(encoding="utf-8"))
    else:
        cikti = calistir(a.sehir)
        yol.write_text(json.dumps(cikti, ensure_ascii=False, indent=2), encoding="utf-8")
    dis = {}
    for kv in a.dis:
        k, _, v = kv.partition("=")
        dis[k.strip()] = v.strip()
    if dis:
        cikti = dict(cikti)
        cikti["dis_denetim"] = dis
    cikis_rapor.write_text(rapor_uret(cikti), encoding="utf-8")
    ya = cikti["yaya_akisi"]
    print(f"birim {cikti['birimler']['analiz_birimi']}; sağlama fark sayısı {cikti['saglama']['fark_sayisi']}; json {yol.name}")
    for tur in TURLER:
        e = ya["endeks"][ENDEKS_ANAHTARI[tur]]
        tc = e["temel_cizgi"]
        print(f"  {tur}: endeks {e['spearman']:.4f}; nüfus {tc[SERI_NUFUS]['spearman']:.4f}; merkezilik {tc['merkezilik']['spearman']:.4f} "
              f"[{tc['merkezilik']['aralik']['alt']:.4f}; {tc['merkezilik']['aralik']['ust']:.4f}]; toplam POI {tc[SERI_POI]['spearman']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
