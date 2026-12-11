"""Faz 5 Adım 5.4a çalıştırıcı (model kurmaz, skor üretmez).
Kullanım:
  python tools/yerlesim_pozitif_calistir.py hazirla --sehir istanbul   # pozitifleri, sayıları, sızıntı listesini ve 50'şer örneği üretir
  python tools/yerlesim_pozitif_calistir.py etiketle --sehir istanbul   # kural tablosu + kontrol kararı katmanı (son_etiket)
  python tools/yerlesim_pozitif_calistir.py hazirla-tanim2 --sehir istanbul   # tanım 2: ticari ofis ve yazılım ofisi, yeni 50 örnek (seed 20261212)
  python tools/yerlesim_pozitif_calistir.py etiketle-tanim2 --sehir istanbul  # kural tablosunu değiştirmeden tanım 2 örneğine uygular
  python tools/yerlesim_pozitif_calistir.py rapor   --sehir istanbul   # model raporu, tanım 2 kontrol tablosu, git dışı ad listesi (yerlesim_pozitif_rapor.py)
Okur: h3_<sehir>.parquet, hucre_ilce_<sehir>.parquet, ilce_kapsam_<sehir>.csv, kategori_10dk_<sehir>.parquet (aday_f5),
places ve marketler parquet, models/profiller/*.json, features/endeks_<sehir>_*.parquet (ortak/özgü ayrımı için).
Yazar: models/yerlesim_pozitif_ornek_<sehir>.csv (50'şer örnek, etiketsiz), models/yerlesim_pozitif_ham_<sehir>.json (sayılar)."""
import argparse
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sehir as sh
import endeks as en
import endeks_ozgu as eo
import yerlesim_pozitif as yp

IS_TURLERI = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
UC = ("kafe_restoran", "ticari_ofis", "yazilim_ofisi")
MARKET_FORMAT_DOSYA = "market_mahalle_market"
# Pozitife ALINMAYAN ama veride görülen yakın kategoriler (yalnızca bilgi; sayılar koddan gelir).
ALINMAYAN = {
    "market": ["organic_grocery_store", "warehouse_club_store", "produce_store", "farmers_market", "health_food_store",
               "specialty_foods_store", "food_and_beverage_store", "liquor_store", "candy_store"],
    "kafe_restoran": ["bakery", "tea_room", "dessert_shop", "bar", "pub", "internet_cafe", "food_court", "smoothie_juice_bar",
                      "bubble_tea_shop", "diner"],
    "ticari_ofis": ["business_consulting", "b2b_business_management_service", "government_office", "bank_or_credit_union",
                    "office_supply_store"],
    "yazilim_ofisi": ["it_service_and_computer_repair", "web_designer", "computer_hardware_company", "it_consultant",
                      "web_hosting_service", "b2b_science_and_technology_service", "computer_store"],
}


def _kategori(taxonomy):
    return np.array([(x or {}).get("primary") if isinstance(x, dict) else None for x in taxonomy], dtype=object)


def _ad(names):
    return [((n or {}).get("primary") if isinstance(n, dict) else None) or "(adsız)" for n in names]


def yukle(kok, sehir, surum):
    import geopandas as gpd
    h = pd.read_parquet(sh.h3_tablo(sehir, kok), columns=["h3", "poi_toplam"])
    il = pd.read_parquet(kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet", columns=["h3", "adm2_pcode", "ilcesiz"])
    k = pd.read_parquet(sh.ozellik("kategori_10dk", sehir, kok), columns=["h3", "aday_f5", "adm2_pcode"])
    kap = pd.read_csv(kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv", usecols=["adm2_pcode", "durum"])
    t = h.merge(k, on="h3", how="left", validate="1:1")
    if t["aday_f5"].isna().any():
        raise ValueError("kategori tablosunda eşleşmeyen hücre var")
    durum = dict(zip(kap["adm2_pcode"], kap["durum"]))
    t["kismi"] = t["adm2_pcode"].map(lambda c: durum.get(c) == "kismi").astype(bool)
    pl = gpd.read_parquet(sh.places_parquet(sehir, surum, kok),
                          columns=["id", "geometry", "confidence", "names", "operating_status", "taxonomy"])
    pl["kategori"] = _kategori(pl["taxonomy"])
    pl["ad"] = _ad(pl["names"])
    pl["lat"], pl["lng"] = pl.geometry.y.to_numpy(), pl.geometry.x.to_numpy()
    mk = pd.read_parquet(sh.marketler_parquet(sehir, surum, kok),
                         columns=["id", "confidence", "operating_status", "tax_primary", "format", "ad", "nokta_turu", "zincir", "lat", "lon"])
    return t, pl[["id", "confidence", "operating_status", "kategori", "ad", "lat", "lng"]], mk


def pozitif_tablolari(pl, mk, pozitif):
    """{is_turu: DataFrame[id, ad, kategori, guven, durum, lat, lng, format]} (pozitif POI'ler, hücre sütunu olmadan)."""
    out = {}
    for tur in IS_TURLERI:
        if tur == "market":
            m = mk[mk["nokta_turu"] == "magaza"]
            msk = yp.pozitif_maske(m["tax_primary"], m["operating_status"], pozitif[tur])
            m = m[msk]
            d = pd.DataFrame({"id": m["id"].to_numpy(), "ad": m["ad"].fillna("(adsız)").to_numpy(), "kategori": m["tax_primary"].to_numpy(),
                              "guven": m["confidence"].to_numpy(), "durum": m["operating_status"].to_numpy(),
                              "lat": m["lat"].to_numpy(), "lng": m["lon"].to_numpy(), "format": m["format"].to_numpy(),
                              "zincir": m["zincir"].to_numpy()})
        else:
            msk = yp.pozitif_maske(pl["kategori"], pl["operating_status"], pozitif[tur])
            m = pl[msk]
            d = pd.DataFrame({"id": m["id"].to_numpy(), "ad": m["ad"].to_numpy(), "kategori": m["kategori"].to_numpy(),
                              "guven": m["confidence"].to_numpy(), "durum": m["operating_status"].to_numpy(),
                              "lat": m["lat"].to_numpy(), "lng": m["lng"].to_numpy(), "format": None, "zincir": None})
        out[tur] = d.reset_index(drop=True)
    return out


def ayrim_hesapla(kok, sehir, profiller, tablo=None):
    """endeks_ozgu.ortak_ozgu_ayrimi: 4 profil (market = mahalle_market dosyası) ve 3 profil (5.3d ile aynı).
    tablo verilirse (pozitif POI tabloları) `poi_10dk` bileşenleri "poi_10dk eksi iş türünün kendi pozitif POI sayımı" ile değiştirilerek
    ayrım ayrıca hesaplanır (karar: sızıntı kuralı). Döner (ayrim4, ayrim3, n, duz) ; duz = None veya {ayrim4, ayrim3, ozet}."""
    D = {}
    ham = {}
    for ad in UC:
        D[ad] = pd.read_parquet(kok / "features" / f"endeks_{sehir}_{ad}.parquet")
        ham[ad] = {b["ad"]: D[ad][f"ham_{b['ad']}"].to_numpy(dtype=float) for b in profiller[ad]["bilesenler"]}
    h3 = D[UC[0]]["h3"].to_numpy()
    for ad in UC:
        if not (D[ad]["h3"].to_numpy() == h3).all():
            raise en.EndeksHatasi("endeks dosyalarında hücre sırası farklı")
    mk = {}
    for f in ("indirim", "mahalle_market", "supermarket"):
        d = pd.read_parquet(kok / "features" / f"endeks_{sehir}_market_{f}.parquet")
        if not (d["h3"].to_numpy() == h3).all():
            raise en.EndeksHatasi("market endeksinde hücre sırası farklı")
        mk[f] = d
    for c in ("nufus", "isik", "poi"):   # biçimler arası ortak bileşenler aynı olmalı
        for f in ("indirim", "supermarket"):
            if not np.array_equal(mk["mahalle_market"][f"ham_{c}"].to_numpy(), mk[f][f"ham_{c}"].to_numpy()):
                raise en.EndeksHatasi(f"market biçimlerinde ham_{c} farklı")
    d = mk["mahalle_market"]
    ham4 = {"market": {b["ad"]: d[f"ham_{b['ad']}"].to_numpy(dtype=float) for b in profiller["market"]["bilesenler"]}, **ham}
    duz = None
    if tablo is not None:
        from izokron import yaricap_toplami, yurume_esigi_m
        lat, lng = D[UC[0]]["lat"].to_numpy(), D[UC[0]]["lng"].to_numpy()
        r10 = yurume_esigi_m(10)
        ham4d = {t: dict(v) for t, v in ham4.items()}
        ozet = {}
        for t in IS_TURLERI:
            for b in profiller[t]["bilesenler"]:
                if str(b["tanim"]).startswith("poi_10dk"):
                    kendi = np.rint(yaricap_toplami(lat, lng, tablo[t]["lat"].to_numpy(), tablo[t]["lng"].to_numpy(),
                                                     np.ones(len(tablo[t])), r10))
                    yeni = yp.poi_duzeltilmis(ham4[t][b["ad"]], kendi)
                    ham4d[t][b["ad"]] = yeni
                    ozet[t] = {"bilesen": b["ad"], "poi_10dk_toplam": float(ham4[t][b["ad"]].sum()), "kendi_toplam": float(kendi.sum()),
                               "duzeltilmis_toplam": float(yeni.sum()), "duzeltilmis_min": float(yeni.min()),
                               "kendi_sifirdan_buyuk_hucre": int((kendi > 0).sum())}
        ham3d = {t: ham4d[t] for t in UC}
        duz = {"ayrim4": eo.ortak_ozgu_ayrimi(ham4d), "ayrim3": eo.ortak_ozgu_ayrimi(ham3d), "ozet": ozet}
    return eo.ortak_ozgu_ayrimi(ham4), eo.ortak_ozgu_ayrimi(ham), int(len(h3)), duz


def tur_ozeti(tur, d, pl, mk, hucreler, aday, kismi, kume):
    """Bir iş türünün pozitif POI tablosundan (d) sayılar. d'ye 'h3' ve 'aday_hucrede' sütunları eklenir.
    kume: pozitif kategori demeti (tanım 1 ya da tanım 2). Döner (özet sözlüğü, aday hücredeki POI tablosu)."""
    t_n = len(hucreler)
    d["h3"] = yp.poi_hucresi(d["lat"], d["lng"])
    sayim = yp.hucre_sayimi(hucreler, d["h3"])
    idx = pd.Series(np.arange(t_n), index=hucreler)
    d["aday_hucrede"] = d["h3"].map(lambda h: bool(aday[idx[h]]) if h in idx.index else False)
    poz = sayim > 0
    r = yp.pi_lab(aday, sayim)
    kp = yp.kismi_payi(poz, aday, kismi)
    a = d[d["aday_hucrede"]]
    pcell = sayim[poz & aday]
    kat_poi = d["kategori"].value_counts().to_dict()
    # kapalı diye çıkarılan (market: marketler dosyası zaten çıkarılmış; sayılmaz)
    msk_kat = np.isin(pl["kategori"].to_numpy(dtype=object), list(kume))
    kapali_places = int((msk_kat & (pl["operating_status"].to_numpy(dtype=object) == yp.KAPALI)).sum())
    if tur == "market":
        kapali = kapali_places
        ham_kat = int(np.isin(pl["kategori"].to_numpy(dtype=object), list(kume)).sum())
        mag = int((mk["nokta_turu"] == "magaza").sum())
        toptan = int((mk["nokta_turu"] == "toptan").sum())
        kaynak = {"places_kategorili_kayit": ham_kat, "marketler_dosyasi": int(len(mk)), "magaza": mag, "toptan_disarida": toptan, "kalici_kapali_cikarilan": kapali_places}
    else:
        kapali = kapali_places
        kaynak = {"places_kategorili_kayit": int(msk_kat.sum()), "kalici_kapali_cikarilan": kapali}
    alinmayan = {k: int((pl["kategori"] == k).sum()) for k in ALINMAYAN[tur]}
    ozet_tur = {
        "kategoriler": list(kume), "kategori_poi": {k: int(v) for k, v in kat_poi.items()},
        "poi_pozitif": int(len(d)), "poi_aday_hucrede": int(len(a)), "poi_aday_disi": int(len(d) - len(a)),
        "gecici_kapali": int((d["durum"] == "temporarily_closed").sum()),
        "kaynak": kaynak, "alinmayan_yakin_kategoriler": alinmayan,
        **r, "pozitif_hucre_poi_ortanca": float(np.median(pcell)) if len(pcell) else 0.0,
        "pozitif_hucre_poi_p90": float(np.percentile(pcell, 90)) if len(pcell) else 0.0,
        "pozitif_hucre_poi_maks": int(pcell.max()) if len(pcell) else 0,
        "tek_poili_hucre": int((pcell == 1).sum()),
        "kismi": kp,
        "guven_ortanca": float(a["guven"].median()), "guven_050_alti_oran": float((a["guven"] < 0.5).mean()),
        "guven_050_ustu_tum": {"poi": int((d["guven"] >= 0.5).sum())},
        "guven_050_ustu": {"poi": int((a["guven"] >= 0.5).sum()),
                           "pozitif_hucre": int(((yp.hucre_sayimi(hucreler, d.loc[d["guven"] >= 0.5, "h3"]) > 0) & aday).sum())},
        "format": ({k: {"poi": int(v), "poi_aday": int((a["format"] == k).sum())} for k, v in d["format"].value_counts().items()}
                   if tur == "market" else None)}
    return ozet_tur, a


def hazirla(sehir, surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None):
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    prof_dizin = kok / "models" / "profiller"
    sh.girdi_denetle(sh.h3_tablo(sehir, kok), sh.places_parquet(sehir, surum, kok), sh.marketler_parquet(sehir, surum, kok),
                     sh.ozellik("kategori_10dk", sehir, kok), prof_dizin)
    t, pl, mk = yukle(kok, sehir, surum)
    pozitif = yp.pozitif_kumeler(prof_dizin)
    profiller = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(prof_dizin.glob("*.json"))}
    tablo = pozitif_tablolari(pl, mk, pozitif)
    hucreler = t["h3"].to_numpy()
    aday = t["aday_f5"].to_numpy(dtype=bool)
    kismi = t["kismi"].to_numpy(dtype=bool)
    ozet = {"meta": {"sehir": sehir, "overture_surum": surum, "res": yp.H3_COZUNURLUK, "seed_ornek": yp.SEED_ORNEK,
                     "seed_uygun": yp.SEED_UYGUN, "ornek_n": yp.ORNEK_N, "esik_uygun": yp.ESIK_UYGUN,
                     "aday": int(aday.sum()), "hucre": int(len(t)),
                     "aday_kismi_ilce": int((aday & kismi).sum()),
                     "poi_places_toplam": int(len(pl)),
                     "uyari": "Vekil etiket; ciro, satış veya talep tahmini değildir. Etiketsiz hücre negatif değildir (PU)."},
            "tur": {}}
    ornek_satirlari = []
    ayri_poi_hucre = yp.poi_hucresi(pl["lat"], pl["lng"])
    # çapraz kontrol: tüm POI'lerin hücre sayımı, h3 tablosundaki poi_toplam ile aynı mı?
    tum = yp.hucre_sayimi(hucreler, ayri_poi_hucre)
    ozet["meta"]["poi_toplam_capraz_kontrol"] = {"uyumsuz_hucre": int((tum != t["poi_toplam"].to_numpy()).sum()),
                                                  "tablo_toplam": int(t["poi_toplam"].sum()), "hesap_toplam": int(tum.sum())}
    for tur in IS_TURLERI:
        d = tablo[tur]
        ozet["tur"][tur], a = tur_ozeti(tur, d, pl, mk, hucreler, aday, kismi, pozitif[tur])
        if tur == "market":
            gec = yp.marka_adda_gecmiyor(d["ad"], d["zincir"])
            ozet["tur"][tur]["marka_adda_gecmeyen"] = {"poi": int(gec.sum()), "oran": float(gec.mean()),
                                                      "zincir_bilinen": int((d["zincir"] != "bilinmiyor").sum()),
                                                      "markalar": {k: int(v) for k, v in d.loc[gec, "zincir"].value_counts().head(5).items()}}
            for f, ad in (("indirim", "indirim"), ("mahalle_market", "mahalle market"), ("supermarket", "süpermarket")):
                dd = d[d["format"] == ad]
                s = yp.hucre_sayimi(hucreler, dd["h3"])
                ozet["tur"][tur]["format"][ad]["pozitif_hucre"] = int(((s > 0) & aday).sum())
        # 50 örnek: aday hücrelerdeki pozitif POI'lerden
        sec = yp.ornek_sec(a["id"], yp.ORNEK_N, yp.SEED_ORNEK)
        ia = a.set_index("id")
        yok = (pd.Series(yp.marka_adda_gecmiyor(d["ad"], d["zincir"]), index=d["id"]) if tur == "market"
               else pd.Series(False, index=d["id"]))
        zin = pd.Series(d["zincir"].to_numpy(), index=d["id"]) if tur == "market" else pd.Series("", index=d["id"])
        for no, i in enumerate(sec, 1):
            row = ia.loc[i]
            ornek_satirlari.append({"tur": tur, "no": no, "id": i, "ad": row["ad"], "kategori": row["kategori"],
                                    "guven": round(float(row["guven"]), 3), "format": row["format"] or "",
                                    "marka_adda_yok": bool(yok.loc[i]),
                                    "marka": (zin.loc[i] if bool(yok.loc[i]) else "")})
    ayrim4, ayrim3, n_endeks, duz = ayrim_hesapla(kok, sehir, profiller, tablo)
    ozet["meta"]["endeks_hucre"] = n_endeks
    ozet["poi_duzeltme"] = duz["ozet"]
    siz = yp.sizinti_listesi({k: profiller[k] for k in IS_TURLERI}, pozitif, ayrim4, ayrim3, duz["ayrim4"])
    for k in IS_TURLERI:   # düzeltilmiş sütunlarla 3 ve 4 profilli ayrım aynı mı?
        siz[k]["duz_3_ile_4_ayni"] = (k == "market") or all(
            bool(duz["ayrim3"][k][b]) == bool(duz["ayrim4"][k][b]) for b in duz["ayrim3"][k])
    ozet["sizinti"] = json.loads(json.dumps(siz, default=list))
    ham_yol = pathlib.Path(kok / "models" / f"yerlesim_pozitif_ham_{sehir}.json")
    if ham_yol.exists():   # tanım 2 sayıları ayrı anahtardır (hazirla-tanim2); tanım 1'i yeniden üretmek onu silmez
        onceki = json.loads(ham_yol.read_text(encoding="utf-8"))
        if "tanim2" in onceki:
            ozet["tanim2"] = onceki["tanim2"]
    ham_yol.write_text(json.dumps(ozet, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    pd.DataFrame(ornek_satirlari).to_csv(kok / "models" / f"yerlesim_pozitif_ornek_{sehir}.csv", index=False, encoding="utf-8")
    return ozet


def _kural_etiketleri(o, kurallar):
    satirlar = []
    for r in o.itertuples():
        kid, et, ge = yp.kural_uygula(r.tur, r.ad, r.kategori, r.guven, kurallar, bool(r.marka_adda_yok), r.marka if isinstance(r.marka, str) else None)
        satirlar.append({"tur": r.tur, "no": r.no, "id": r.id, "etiket": et, "gerekce": ge, "kural": kid,
                         "marka_kaniti": bool(r.marka_adda_yok)})
    return pd.DataFrame(satirlar)


def etiketle(sehir, kok=None):
    """Kural tablosunu (models/yerlesim_pozitif_kural_<sehir>.json) örnek dosyasındaki 200 satıra uygular, sonra kontrol kararı
    katmanını (models/yerlesim_pozitif_kontrol_karari_<sehir>.json; satır > kural > ajan etiketi) ekler ve
    models/yerlesim_pozitif_etiket_<sehir>.csv dosyasını yazar (sütunlar: ... kontrol_karari, son_etiket). Kural kimliği ve gerekçe koddan gelir;
    'etiket' sütunu ajan etiketidir ve kontrol kararıyla değişmez."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    kurallar = yp.kural_yukle(kok / "models" / f"yerlesim_pozitif_kural_{sehir}.json")
    o = pd.read_csv(kok / "models" / f"yerlesim_pozitif_ornek_{sehir}.csv")
    df = _kural_etiketleri(o, kurallar)
    kyol = kok / "models" / f"yerlesim_pozitif_kontrol_karari_{sehir}.json"
    kararlar = yp.kontrol_karari_yukle(kyol) if kyol.exists() else {}
    df = yp.kontrol_katmani_uygula(df, kararlar)
    df.to_csv(kok / "models" / f"yerlesim_pozitif_etiket_{sehir}.csv", index=False, encoding="utf-8")
    return df


TANIM2_TURLER = tuple(yp.TANIM2_KUMELER)


def hazirla_tanim2(sehir, surum=sh.VARSAYILAN_OVERTURE_SURUM, kok=None, yapilandirma=None):
    """Tanım 2 (ticari ofis: yalnızca corporate_or_business_office; yazılım ofisi: yalnızca software_development).
    Yazar: ham JSON'a 'tanim2' anahtarı (sayılar, sızıntı, düzeltilmiş poi, örtüşme) ve
    models/yerlesim_pozitif_ornek_tanim2_<sehir>.csv (iş türü başına 50 örnek, seed 20261212; git dışı, adlı).
    Tanım 1 sayılarına ve etiket dosyalarına dokunmaz."""
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    prof_dizin = kok / "models" / "profiller"
    sh.girdi_denetle(sh.h3_tablo(sehir, kok), sh.places_parquet(sehir, surum, kok), sh.marketler_parquet(sehir, surum, kok),
                     sh.ozellik("kategori_10dk", sehir, kok), prof_dizin)
    ham_yol = kok / "models" / f"yerlesim_pozitif_ham_{sehir}.json"
    ham = json.loads(ham_yol.read_text(encoding="utf-8"))
    t, pl, mk = yukle(kok, sehir, surum)
    pozitif1 = yp.pozitif_kumeler(prof_dizin)
    pozitif2 = yp.tanim2_kumeleri(pozitif1)
    profiller = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted(prof_dizin.glob("*.json"))}
    tablo = pozitif_tablolari(pl, mk, pozitif2)          # market/kafe aynı; ofis ve yazılım tanım 2
    hucreler = t["h3"].to_numpy()
    aday = t["aday_f5"].to_numpy(dtype=bool)
    kismi = t["kismi"].to_numpy(dtype=bool)
    eski = pd.read_csv(kok / "models" / f"yerlesim_pozitif_ornek_{sehir}.csv")
    out = {"meta": {"seed_ornek": yp.SEED_ORNEK_T2, "seed_uygun": yp.SEED_UYGUN_T2, "ornek_n": yp.ORNEK_N, "esik_uygun": yp.ESIK_UYGUN,
                    "kumeler": {k: list(pozitif2[k]) for k in TANIM2_TURLER},
                    "tanim1_kumeler": {k: list(pozitif1[k]) for k in TANIM2_TURLER}},
           "tur": {}, "ortusme": {}}
    ornek_satirlari = []
    for tur in TANIM2_TURLER:
        d = tablo[tur]
        ozet_tur, a = tur_ozeti(tur, d, pl, mk, hucreler, aday, kismi, pozitif2[tur])
        # tanım 1'den çıkan kategorilerin POI sayısı (pozitif kümeden düşen)
        cikan = [k for k in pozitif1[tur] if k not in pozitif2[tur]]
        ozet_tur["tanim1den_cikan_kategori"] = {k: int((pl["kategori"] == k).sum()) for k in cikan}
        out["tur"][tur] = ozet_tur
        sec = yp.ornek_sec(a["id"], yp.ORNEK_N, yp.SEED_ORNEK_T2)
        ia = a.set_index("id")
        for no, i in enumerate(sec, 1):
            row = ia.loc[i]
            ornek_satirlari.append({"tur": tur, "no": no, "id": i, "ad": row["ad"], "kategori": row["kategori"],
                                    "guven": round(float(row["guven"]), 3), "format": "", "marka_adda_yok": False, "marka": ""})
        eski_id = set(eski.loc[eski["tur"] == tur, "id"].astype(str))
        out["ortusme"][tur] = {"yeni": len(sec), "eski": len(eski_id), "ortusen": int(sum(1 for i in sec if i in eski_id))}
    # sızıntı ön listesi (tanım 2): mevcut ve düzeltilmiş sütunlarla; düzeltilmiş poi tanım 2 kendi sayımıyla
    ayrim4, ayrim3, n_endeks, duz = ayrim_hesapla(kok, sehir, profiller, tablo)
    alt = {k: profiller[k] for k in TANIM2_TURLER}
    siz = yp.sizinti_listesi(alt, pozitif2, ayrim4, ayrim3, duz["ayrim4"])
    for k in TANIM2_TURLER:
        siz[k]["duz_3_ile_4_ayni"] = all(bool(duz["ayrim3"][k][b]) == bool(duz["ayrim4"][k][b]) for b in duz["ayrim3"][k])
    out["sizinti"] = json.loads(json.dumps(siz, default=list))
    out["poi_duzeltme"] = duz["ozet"]
    out["kendi_pay"] = kendi_pay(kok, sehir, tablo)
    ham["tanim2"] = out
    ham_yol.write_text(json.dumps(ham, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    pd.DataFrame(ornek_satirlari).to_csv(kok / "models" / f"yerlesim_pozitif_ornek_tanim2_{sehir}.csv", index=False, encoding="utf-8")
    return out


def kendi_pay(kok, sehir, tablo):
    """İş türünün (tanım 2) kendi pozitif POI sayımının `poi_10dk` içindeki payı: aday hücreler üzerinde 10 dk yürüme yarıçapında.
    poi_10dk toplamı endeks dosyasındaki ham_poi sütunundandır (ticari ofis dosyası; tüm iş türlerinde aynı sütun)."""
    from izokron import yaricap_toplami, yurume_esigi_m
    d = pd.read_parquet(kok / "features" / f"endeks_{sehir}_ticari_ofis.parquet")
    lat, lng = d["lat"].to_numpy(), d["lng"].to_numpy()
    r10 = yurume_esigi_m(10)
    tum = float(d["ham_poi"].to_numpy(dtype=float).sum())
    out = {}
    for t in TANIM2_TURLER:
        kendi = np.rint(yaricap_toplami(lat, lng, tablo[t]["lat"].to_numpy(), tablo[t]["lng"].to_numpy(), np.ones(len(tablo[t])), r10))
        out[t] = {"poi_10dk_toplam": tum, "kendi_toplam": float(kendi.sum()), "pay": float(kendi.sum()) / tum,
                  "kendi_sifirdan_buyuk_hucre": int((kendi > 0).sum()), "hucre": int(len(d))}
    return out


def etiketle_tanim2(sehir, kok=None):
    """Mevcut kural tablosunu DEĞİŞTİRMEDEN tanım 2 örneğine uygular; models/yerlesim_pozitif_etiket_tanim2_<sehir>.csv yazar.
    Kontrol kararı katmanı yoktur (tanım 2 henüz kullanıcı kontrolünden geçmedi). 'ajan_notu' sütunu (ajanın etikete katılmadığı satırlar için
    tek cümle; etiketi değiştirmez) varsa korunur: aynı id'li önceki satırdaki not yeni dosyaya taşınır."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    kurallar = yp.kural_yukle(kok / "models" / f"yerlesim_pozitif_kural_{sehir}.json")
    o = pd.read_csv(kok / "models" / f"yerlesim_pozitif_ornek_tanim2_{sehir}.csv")
    df = _kural_etiketleri(o, kurallar)
    yol = kok / "models" / f"yerlesim_pozitif_etiket_tanim2_{sehir}.csv"
    notlar = {}
    if yol.exists():
        eski = pd.read_csv(yol)
        if "ajan_notu" in eski.columns:
            notlar = {r.id: r.ajan_notu for r in eski.itertuples() if isinstance(r.ajan_notu, str) and r.ajan_notu.strip()}
    df["ajan_notu"] = [notlar.get(i, "") for i in df["id"]]
    df.to_csv(yol, index=False, encoding="utf-8")
    return df


def cli(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("asama", choices=["hazirla", "etiketle", "hazirla-tanim2", "etiketle-tanim2", "rapor"])
    sh.arg_ekle(ap)
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    ap.add_argument("--test-sayisi", default=None, help="rapora yazılacak pytest sonucu metni (ör. '333 geçti')")
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    if a.asama == "hazirla":
        hazirla(a.sehir, a.overture_surum, a.kok, a.yapilandirma)
        print("hazirla bitti")
    elif a.asama == "etiketle":
        etiketle(a.sehir, a.kok)
        print("etiketle bitti")
    elif a.asama == "hazirla-tanim2":
        hazirla_tanim2(a.sehir, a.overture_surum, a.kok, a.yapilandirma)
        print("hazirla-tanim2 bitti")
    elif a.asama == "etiketle-tanim2":
        etiketle_tanim2(a.sehir, a.kok)
        print("etiketle-tanim2 bitti")
    else:
        import yerlesim_pozitif_rapor as yr
        yr.rapor_yaz(a.sehir, a.kok, a.yapilandirma, a.test_sayisi)
        print("rapor bitti")


if __name__ == "__main__":
    cli()
