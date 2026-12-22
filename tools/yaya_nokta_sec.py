"""UYGULANMADI (kullanıcı kararı, 2026-12-22, karar 59): Sakarya yaya sayımı yapılmayacak; bu araç yalnızca kayıt için saklanır, denetlenmemiştir ve gerçek veriyle hiç çalıştırılmadı.

Yaya sayımı nokta seçimi (Faz 6.3b). Kural belgesi: reports/sakarya-yaya-sayim-kurali.md.

Bu araç ENDEKSE BAKMAZ. Yalnızca şu girdileri okur:
  - H3 tablosunun dört sütunu (h3, nufus, lat, lng),
  - kırpılmış places dosyasının üç sütunu (id, geometry, taxonomy; ad için names),
  - ilçe sınırı (tools/ilce.py).
Özellik, skor, endeks, model ve uygulama katmanı dosyalarına dokunmaz (testle sınanır).

Kural özeti (sabit parametreler config/yaya_sayim_kural.json içindedir):
  1. Evren: nufus > eşik (varsayılan 50) olan res 9 hücreler.
  2. Ön koşul: hücrede ya da komşu halkasında (k) seçili kategoride (varsayılan bus_station, train_station) en az bir durak kaydı.
  3. Katman: ilçe x hücre nüfusu dilimi. Dilimler aday evren içindeki nüfusun üçte birlik dilimleridir (sakin, orta, yogun).
  4. İlçe payı: "tam" (her ilçeye en az 1, kalan nüfusa orantılı) ya da "merkez" (merkez ilçelere payın bir kısmı, kalan çevre ilçelere 1'er).
  5. Dilim atama: ilçe içinde dilimler döngüyle, ilçeler arasında en az kullanılan dilim önce (dengeli).
  6. Seçim: katman içinde sabit tohumlu rastgele sıra; seçilen noktalar arasında en az mesafe; her kullanılan katman için 1 yedek.
     Katman kotasını dolduramayan nokta aynı ilçenin başka diliminden alınır (kaydirma_mi = 1); o da olmazsa "karşılanamadı" diye bildirilir.
  7. Nokta konumu: seçilen hücredeki durak (yoksa komşu halkadaki durak), hücre merkezine en yakın olan.
Aynı tohum ve aynı girdi aynı listeyi verir. Çıktı yolları proje içinde olmak zorundadır; var olan dosyanın üzerine yazılmaz.
"""
import argparse
import json
import math
import pathlib
import sys

import h3
import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I kipinde tools/ yolda degildir
import sehir as sh  # noqa: E402

KOK = sh.KOK
KURAL_YOLU = KOK / "config" / "yaya_sayim_kural.json"
DILIM_TERCIH = ("yogun", "orta", "sakin")  # eşitlikte dilim önceliği
SECENEKLER = ("tam", "merkez")
H3_SUTUNLARI = ["h3", "nufus", "lat", "lng"]
PLACES_SUTUNLARI = ["id", "geometry", "taxonomy"]


class NoktaSecimHatasi(ValueError):
    """Geçersiz girdi ya da kural."""


# ---------------------------------------------------------------- kural
def kural_yukle(sehir, yol=None):
    yol = pathlib.Path(yol) if yol else KURAL_YOLU
    if not yol.exists():
        raise NoktaSecimHatasi(f"kural dosyası yok: {yol}")
    y = json.loads(yol.read_text(encoding="utf-8"))
    if sehir not in y:
        raise NoktaSecimHatasi(f"kural dosyasında şehir yok: {sehir!r}")
    k = y[sehir]
    for ad in ("onek", "tohum", "nufus_esik", "durak_kategorileri", "komsu_halka_k", "en_az_mesafe_m", "dilim_adlari",
               "varsayilan_n", "varsayilan_secenek", "merkez_ilceler", "merkez_payi", "merkez_taban"):
        if ad not in k:
            raise NoktaSecimHatasi(f"kural eksik anahtar: {ad}")
    if set(k["dilim_adlari"]) != set(DILIM_TERCIH) or len(k["dilim_adlari"]) != 3:
        raise NoktaSecimHatasi("dilim_adlari sakin, orta, yogun olmalı (artan nüfus sırasıyla)")
    return k


# ---------------------------------------------------------------- yardımcılar
def haversine_m(lat1, lng1, lat2, lng2):
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


def _birincil(t):
    if isinstance(t, dict):
        return t.get("primary")
    return None


def durak_tablosu(places, kategoriler, cozunurluk=9):
    """places: GeoDataFrame (id, geometry, taxonomy {'primary': ...}; isteğe bağlı names {'primary': ...}).
    Döner: durak_id, kategori, ad (varsa), lat, lng, h3. Yalnızca verilen taxonomy.primary kategorileri."""
    kat = set(kategoriler)
    prim = places["taxonomy"].map(_birincil)
    sec = places[prim.isin(kat)].copy()
    prim = prim[sec.index]
    if len(sec):
        gt = sec.geometry
        if not (gt.geom_type == "Point").all():
            gt = gt.centroid
        lat, lng = gt.y.to_numpy(), gt.x.to_numpy()
    else:
        lat = lng = np.array([], dtype=float)
    ad = sec["names"].map(_birincil) if "names" in sec else pd.Series([None] * len(sec), index=sec.index)
    out = pd.DataFrame({"durak_id": sec["id"].astype(str).to_numpy(), "kategori": prim.to_numpy(), "ad": ad.to_numpy(),
                        "lat": lat, "lng": lng})
    out["h3"] = [h3.latlng_to_cell(a, b, cozunurluk) for a, b in zip(out["lat"], out["lng"])]
    return out.sort_values("durak_id").reset_index(drop=True)


def aday_evren(h3_df, durak, nufus_esik, k, cozunurluk=9):
    """Aday hücreler: nufus > nufus_esik ve hücrede ya da k halkasında durak. Sütunlar: h3, nufus, lat, lng, durak_hucrede."""
    t = h3_df[H3_SUTUNLARI].copy()
    t = t[t["nufus"] > nufus_esik]
    durak_h = set(durak["h3"])
    komsu = set()
    for c in durak_h:
        komsu.update(h3.grid_disk(c, k))
    t = t[t["h3"].isin(komsu)].copy()
    t["durak_hucrede"] = t["h3"].isin(durak_h)
    return t.sort_values("h3").reset_index(drop=True)


def yogunluk_dilimi(nufus, dilim_adlari=("sakin", "orta", "yogun")):
    """Aday evren içinde nüfusun üçte birlik dilimleri: <= q(1/3) sakin, <= q(2/3) orta, kalanı yogun."""
    v = np.asarray(nufus, dtype=float)
    if len(v) == 0:
        return np.array([], dtype=object), (None, None)
    q1, q2 = np.quantile(v, [1 / 3, 2 / 3])
    s, o, y = dilim_adlari
    etiket = np.where(v <= q1, s, np.where(v <= q2, o, y))
    return etiket.astype(object), (float(q1), float(q2))


def ilce_ata(df, ilceler):
    """df (lat, lng) -> ilce_kodu, ilce (tools/ilce.py ile). İlçesiz hücreler çıkarılır."""
    import ilce as il
    es = il.hucre_ilce_esle(df["lat"], df["lng"], ilceler)
    t = df.reset_index(drop=True).copy()
    t["ilce_kodu"] = es["adm2_pcode"].to_numpy()
    t["ilce"] = es["adm2_name"].to_numpy()
    return t[~es["ilcesiz"].to_numpy()].reset_index(drop=True)


# ---------------------------------------------------------------- ilçe payı
def _hamilton(pop, b):
    """Büyük kalan yöntemi: b birimi nüfusa orantılı dağıtır. Eşitlikte nüfus büyük, sonra kod küçük önce."""
    out = {i: 0 for i in pop}
    tot = float(sum(pop.values()))
    if b <= 0 or tot <= 0 or not pop:
        return out
    kota = {i: b * pop[i] / tot for i in pop}
    for i in pop:
        out[i] = int(math.floor(kota[i]))
    kalan = b - sum(out.values())
    sira = sorted(pop, key=lambda i: (-(kota[i] - out[i]), -pop[i], str(i)))
    for i in sira[:kalan]:
        out[i] += 1
    return out


def _grup_paylastir(pop, b, taban):
    """Grup içinde b noktayı dağıtır. b >= taban*ilçe sayısı ise her ilçeye taban, kalan nüfusa orantılı.
    Değilse (önce taban 1 denenir) en büyük nüfuslu b ilçeye 1'er nokta."""
    k = len(pop)
    if k == 0 or b <= 0:
        return {i: 0 for i in pop}
    if b >= taban * k:
        tb = taban
    elif b >= k:
        tb = 1
    else:
        tb = 0
    if tb == 0:
        sira = sorted(pop, key=lambda i: (-pop[i], str(i)))
        sec = set(sira[:b])
        return {i: (1 if i in sec else 0) for i in pop}
    ek = _hamilton(pop, b - tb * k)
    return {i: tb + ek[i] for i in pop}


def ilce_payi(pop, n, secenek, merkez_ilceler=(), merkez_payi=0.6, merkez_taban=2):
    """pop: {ilce_kodu: nufus} (yalnızca adayı olan ilçeler). Döner {ilce_kodu: nokta sayısı}, toplam n.
    'tam': her ilçeye en az 1 (n >= ilçe sayısı ise), kalan nüfusa orantılı.
    'merkez': n_m = yuvarla(merkez_payi * n) nokta merkez ilçelere (her birine en az merkez_taban, kalan nüfusa orantılı);
    kalan nokta çevre ilçelere, nüfusu en büyük ilçeden başlayarak 1'er (çevre ilçe sayısını aşarsa kalan nüfusa orantılı)."""
    if secenek not in SECENEKLER:
        raise NoktaSecimHatasi(f"secenek {SECENEKLER} içinden olmalı, gelen {secenek!r}")
    if n < 0 or int(n) != n:
        raise NoktaSecimHatasi("n negatif olmayan tam sayı olmalı")
    if not pop:
        return {}
    if secenek == "tam":
        return _grup_paylastir(dict(pop), int(n), 1)
    merkez = {i: pop[i] for i in pop if i in set(merkez_ilceler)}
    cevre = {i: pop[i] for i in pop if i not in merkez}
    if not merkez:
        nm = 0
    elif not cevre:
        nm = int(n)
    else:
        nm = int(math.floor(merkez_payi * n + 0.5))
    out = _grup_paylastir(merkez, nm, merkez_taban)
    out.update(_grup_paylastir(cevre, int(n) - nm, 1))
    return out


def dilim_ata(kota, uygun, pop, dilim_tercih=DILIM_TERCIH):
    """Her ilçe için kota kadar dilim seçer. İlçe içinde dilimler döngüyle (önce hiç kullanılmamış), eşitlikte tüm şehirde
    en az kullanılan dilim, sonra tercih sırası (yogun, orta, sakin). İlçeler: kota büyükten küçüğe, nüfus büyükten küçüğe, kod.
    uygun: {ilce_kodu: set(dilim)} (aday hücresi olan dilimler). Döner {(ilce_kodu, dilim): nokta sayısı}."""
    genel = {d: 0 for d in dilim_tercih}
    out = {}
    sira = sorted((i for i in kota if kota[i] > 0), key=lambda i: (-kota[i], -pop.get(i, 0), str(i)))
    for i in sira:
        yerel = {d: 0 for d in dilim_tercih}
        adaylar = [d for d in dilim_tercih if d in uygun.get(i, ())]
        if not adaylar:
            raise NoktaSecimHatasi(f"{i}: uygun dilim yok")
        for _ in range(kota[i]):
            d = min(adaylar, key=lambda x: (yerel[x], genel[x], dilim_tercih.index(x)))
            yerel[d] += 1
            genel[d] += 1
            out[(i, d)] = out.get((i, d), 0) + 1
    return out


# ---------------------------------------------------------------- nokta konumu
def hucre_duragi(hucre, durak_hucre_indeksi, durak, k):
    """Hücredeki durak (yoksa k halkadaki). Hücre merkezine en yakın; eşitlikte küçük durak_id. Döner (durak satırı, 'hucre_ici'|'komsu_halka')."""
    clat, clng = h3.cell_to_latlng(hucre)
    ici = durak_hucre_indeksi.get(hucre, [])
    kaynak = "hucre_ici"
    adaylar = list(ici)
    if not adaylar:
        kaynak = "komsu_halka"
        for c in h3.grid_disk(hucre, k):
            adaylar.extend(durak_hucre_indeksi.get(c, []))
    if not adaylar:
        raise NoktaSecimHatasi(f"{hucre}: durak yok (ön koşul ihlali)")
    en = min(adaylar, key=lambda ix: (haversine_m(clat, clng, durak.at[ix, "lat"], durak.at[ix, "lng"]), durak.at[ix, "durak_id"]))
    return durak.loc[en], kaynak


# ---------------------------------------------------------------- seçim
def sec(aday, durak, kota_katman, tohum, en_az_mesafe_m, komsu_k, onek="SK", cozunurluk=9):
    """aday: ilce_kodu, ilce, dilim, h3, nufus sütunlu tablo. kota_katman: {(ilce_kodu, dilim): ana nokta sayısı}.
    Döner (DataFrame, özet). Her kullanılan katman için en çok 1 yedek. Katmanlar (ilce_kodu, dilim sırası) ile sıralı işlenir."""
    rng = np.random.default_rng(int(tohum))
    sira_d = {d: i for i, d in enumerate(("sakin", "orta", "yogun"))}
    katmanlar = sorted((k for k, r in kota_katman.items() if r > 0), key=lambda k: (str(k[0]), sira_d[k[1]]))
    tum = sorted({(a, b) for a, b in zip(aday["ilce_kodu"], aday["dilim"])}, key=lambda k: (str(k[0]), sira_d[k[1]]))
    durak_ix = {}
    for ix, c in durak["h3"].items():
        durak_ix.setdefault(c, []).append(ix)
    sira, imlec = {}, {}
    for kat in tum:  # rastgele sıra TÜM katmanlar için, sabit sırayla çekilir (plan değişse de tohum akışı aynı kalır)
        g = aday[(aday["ilce_kodu"] == kat[0]) & (aday["dilim"] == kat[1])].sort_values("h3")
        hucreler = g["h3"].to_numpy()
        sira[kat] = hucreler[rng.permutation(len(hucreler))]
        imlec[kat] = 0
    aday_i = aday.set_index("h3")
    secilen = []  # sözlükler

    def uygun_mu(lat, lng):
        return all(haversine_m(lat, lng, s["enlem"], s["boylam"]) >= en_az_mesafe_m for s in secilen)

    def kayit(kat, hucre, yedek):
        d, kaynak = hucre_duragi(hucre, durak_ix, durak, komsu_k)
        return {"ilce_kodu": kat[0], "ilce": aday_i.at[hucre, "ilce"], "katman": kat[1], "h3_secilen": hucre,
                "h3_nokta": h3.latlng_to_cell(d["lat"], d["lng"], cozunurluk), "enlem": float(d["lat"]),
                "boylam": float(d["lng"]), "yedek_mi": int(yedek), "kaydirma_mi": 0, "durak_kategorisi": d["kategori"],
                "konum_kaynagi": kaynak, "hucre_nufus": float(aday_i.at[hucre, "nufus"]), "durak_id": d["durak_id"],
                "durak_ad": d["ad"]}

    def sonraki(kat):
        """Katmanın sıradaki hücresini döndürür; mesafe koşulunu sağlayanı bulana kadar ilerler."""
        while imlec.get(kat, 0) < len(sira.get(kat, ())):
            h = sira[kat][imlec[kat]]
            imlec[kat] += 1
            r = kayit(kat, h, False)
            if uygun_mu(r["enlem"], r["boylam"]):
                return r
        return None

    eksik = []
    for kat in katmanlar:
        for _ in range(kota_katman[kat]):
            r = sonraki(kat)
            if r is None:
                eksik.append(kat)
                continue
            secilen.append(r)
    # Dilim kaydırma: katmanı dolduramayan nokta, aynı ilçenin başka diliminden (şehirde en az kullanılan dilim önce) alınır.
    karsilanmadi = {}
    for kat in eksik:
        diger = sorted((d for d in DILIM_TERCIH if d != kat[1] and (kat[0], d) in sira),
                       key=lambda d: (sum(1 for s in secilen if s["katman"] == d), DILIM_TERCIH.index(d)))
        bulundu = False
        for d in diger:
            r = sonraki((kat[0], d))
            if r is not None:
                r["kaydirma_mi"] = 1
                secilen.append(r)
                bulundu = True
                break
        if not bulundu:
            karsilanmadi[kat] = karsilanmadi.get(kat, 0) + 1
    yedek_yok = []
    kullanilan = sorted({(s["ilce_kodu"], s["katman"]) for s in secilen}, key=lambda k: (str(k[0]), sira_d[k[1]]))
    for kat in kullanilan:
        r = sonraki(kat)
        if r is None:
            yedek_yok.append(kat)
            continue
        r["yedek_mi"] = 1
        secilen.append(r)
    ana = [s for s in secilen if not s["yedek_mi"]]
    yed = [s for s in secilen if s["yedek_mi"]]
    for i, s in enumerate(ana, 1):
        s["nokta_id"] = f"{onek}{i:02d}"
    kimlik = {(s["ilce_kodu"], s["katman"]): [] for s in ana}
    for s in ana:
        kimlik[(s["ilce_kodu"], s["katman"])].append(s["nokta_id"])
    for i, s in enumerate(yed, 1):
        s["nokta_id"] = f"{onek}Y{i:02d}"
        s["yedek_icin"] = ";".join(kimlik[(s["ilce_kodu"], s["katman"])])
    for s in ana:
        s["yedek_icin"] = ""
    sutun = ["nokta_id", "ilce_kodu", "ilce", "katman", "enlem", "boylam", "yedek_mi", "yedek_icin", "durak_kategorisi",
             "konum_kaynagi", "kaydirma_mi", "h3_secilen", "h3_nokta", "hucre_nufus", "durak_id", "durak_ad"]
    df = pd.DataFrame(ana + yed, columns=sutun)
    ozet = {"ana_nokta": len(ana), "yedek_nokta": len(yed),
            "karsilanmadi": [{"ilce_kodu": k[0], "katman": k[1], "eksik": v} for k, v in sorted(karsilanmadi.items())],
            "yedek_yok": [{"ilce_kodu": k[0], "katman": k[1]} for k in yedek_yok]}
    return df, ozet


def liste_uret(h3_df, places, ilceler, kural, n=None, secenek=None, cozunurluk=9):
    """Uçtan uca (tabloları parametre alır; dosya okumaz). Döner (liste DataFrame, özet sözlüğü)."""
    n = int(kural["varsayilan_n"] if n is None else n)
    secenek = kural["varsayilan_secenek"] if secenek is None else secenek
    durak = durak_tablosu(places, kural["durak_kategorileri"], cozunurluk)
    aday = aday_evren(h3_df, durak, kural["nufus_esik"], kural["komsu_halka_k"], cozunurluk)
    aday = ilce_ata(aday, ilceler)
    etiket, kesim = yogunluk_dilimi(aday["nufus"], kural["dilim_adlari"])
    aday["dilim"] = etiket
    pop_hucre = aday.groupby("ilce_kodu")["nufus"].sum().to_dict()
    aday_say = aday.groupby(["ilce_kodu", "dilim"]).size().to_dict()
    uygun = {}
    for (i, d) in aday_say:
        uygun.setdefault(i, set()).add(d)
    adaysiz = sorted(set(ilceler["adm2_pcode"]) - set(uygun))
    kota = ilce_payi(pop_hucre, n, secenek, kural["merkez_ilceler"], kural["merkez_payi"], kural["merkez_taban"])
    katman_kota = dilim_ata(kota, uygun, pop_hucre)
    liste, ozet = sec(aday, durak, katman_kota, kural["tohum"], kural["en_az_mesafe_m"], kural["komsu_halka_k"],
                      kural["onek"], cozunurluk)
    ozet.update({"n_istenen": n, "secenek": secenek, "tohum": kural["tohum"], "durak_kaydi": int(len(durak)),
                 "aday_hucre": int(len(aday)), "yogunluk_kesimleri": {"q_1_3": kesim[0], "q_2_3": kesim[1]},
                 "adaysiz_ilceler": adaysiz, "ilce_kotasi": {k: int(v) for k, v in sorted(kota.items())},
                 "katman_kotasi": {f"{k[0]}|{k[1]}": int(v) for k, v in sorted(katman_kota.items())},
                 "aday_katman_sayisi": {f"{k[0]}|{k[1]}": int(v) for k, v in sorted(aday_say.items())}})
    return liste, ozet


# ---------------------------------------------------------------- çıktı
CSV_SUTUNLARI = ["nokta_id", "ilce", "katman", "enlem", "boylam", "yedek_mi", "yedek_icin", "durak_kategorisi",
                 "konum_kaynagi", "kaydirma_mi", "h3_nokta", "hucre_nufus", "ilce_kodu"]


def csv_yaz(liste, yol):
    """Ad içermez (durak_ad yazılmaz). Koordinat 6 basamak."""
    t = liste[CSV_SUTUNLARI].copy()
    t["enlem"] = t["enlem"].round(6)
    t["boylam"] = t["boylam"].round(6)
    t["hucre_nufus"] = t["hucre_nufus"].round(1)
    t.to_csv(yol, index=False, encoding="utf-8", lineterminator="\n")


def md_yaz(liste, ozet, yol):
    """Kullanıcı onay listesi. Durak adı içerebilir; dosya git dışıdır (.gitignore)."""
    s = ["# Sakarya yaya sayımı nokta listesi (onay için)", "",
         f"Tohum {ozet['tohum']}; ilçe dağılımı seçeneği: {ozet['secenek']}; istenen ana nokta {ozet['n_istenen']}; "
         f"üretilen ana nokta {ozet['ana_nokta']}, yedek {ozet['yedek_nokta']}.", "",
         "Bu dosya durak adı içerebilir ve git dışıdır. Koordinat durağın koordinatıdır.", "",
         "| nokta_id | ilçe | katman | enlem | boylam | yedek mi | yedek için | kaydırma | durak kategorisi | durak adı |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for _, r in liste.iterrows():
        s.append(f"| {r['nokta_id']} | {r['ilce']} | {r['katman']} | {r['enlem']:.6f} | {r['boylam']:.6f} | "
                 f"{'evet' if r['yedek_mi'] else 'hayır'} | {r['yedek_icin']} | {'evet' if r['kaydirma_mi'] else 'hayır'} | {r['durak_kategorisi']} | {r['durak_ad'] or ''} |")
    if ozet["karsilanmadi"] or ozet["yedek_yok"]:
        s += ["", f"Karşılanamayan katman kotası: {ozet['karsilanmadi']}; yedeği bulunamayan katman: {ozet['yedek_yok']}."]
    pathlib.Path(yol).write_text("\n".join(s) + "\n", encoding="utf-8")


def _proje_ici(yol, kok):
    p = pathlib.Path(yol)
    p = (pathlib.Path(kok) / p) if not p.is_absolute() else p
    p = p.resolve()
    try:
        p.relative_to(pathlib.Path(kok).resolve())
    except ValueError:
        raise NoktaSecimHatasi(f"çıktı yolu proje klasörünün dışında: {yol}")
    return p


def calistir(sehir, kok=None, n=None, secenek=None, kural=None, ilceler=None, csv_yolu=None, md_yolu=None,
             ozet_yolu=None, sinir_zip=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, yapilandirma=None):
    """Dosya okuyup yazan sarmalayıcı. Okunan dosyalar: h3 tablosu (4 sütun), places (id, geometry, taxonomy, names), ilçe sınırı."""
    import geopandas as gpd
    kok = pathlib.Path(kok) if kok else KOK
    k = kural if kural is not None else kural_yukle(sehir)
    csv_yolu = _proje_ici(csv_yolu or f"data/ham/yaya/{sehir}_yaya_noktalar.csv", kok)
    md_yolu = _proje_ici(md_yolu or f"reports/{sehir}-yaya-noktalar.md", kok)
    ozet_yolu = _proje_ici(ozet_yolu, kok) if ozet_yolu else None
    for y in (csv_yolu, md_yolu, ozet_yolu):
        if y is not None and y.exists():
            raise NoktaSecimHatasi(f"çıktı dosyası zaten var, üzerine yazılmaz: {y.name}")
    h3_yol = sh.h3_tablo(sehir, kok)
    pl_yol = sh.places_parquet(sehir, overture_surum, kok, yol=yapilandirma)
    sh.girdi_denetle(h3_yol, pl_yol)
    h = pd.read_parquet(h3_yol, columns=H3_SUTUNLARI)
    pl = gpd.read_parquet(pl_yol, columns=PLACES_SUTUNLARI + ["names"])
    if ilceler is None:
        import ilce as il
        zip_yol = pathlib.Path(sinir_zip) if sinir_zip else kok / "data/ham/sinir/tur_admin_boundaries.shp.zip"
        sh.girdi_denetle(zip_yol)
        ilceler = il.il_sec(il.oku_ilce(zip_yol), sh.sehir_bilgi(sehir, yol=yapilandirma)["adm1_pcode"])
    liste, ozet = liste_uret(h, pl, ilceler, k, n, secenek)
    for y in (csv_yolu, md_yolu, ozet_yolu):
        if y is not None:
            y.parent.mkdir(parents=True, exist_ok=True)
    csv_yaz(liste, csv_yolu)
    md_yaz(liste, ozet, md_yolu)
    if ozet_yolu:
        ozet_yolu.write_text(json.dumps(ozet, ensure_ascii=False, indent=2), encoding="utf-8")
    return liste, ozet


def cli(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(p)
    p.add_argument("--n", type=int, default=None, help="ana nokta sayısı (varsayılan kuraldan)")
    p.add_argument("--secenek", choices=SECENEKLER, default=None, help="ilçe dağılımı: tam | merkez")
    p.add_argument("--kural", default=None, help="kural dosyası (varsayılan config/yaya_sayim_kural.json)")
    p.add_argument("--cikti-csv", default=None)
    p.add_argument("--cikti-md", default=None)
    p.add_argument("--ozet-json", default=None)
    p.add_argument("--sinir-zip", default=None)
    a = p.parse_args(argv)
    try:
        kok = pathlib.Path(a.kok) if a.kok else KOK
        k = kural_yukle(a.sehir, a.kural)
        liste, ozet = calistir(a.sehir, kok, a.n, a.secenek, k, None, a.cikti_csv, a.cikti_md, a.ozet_json, a.sinir_zip,
                               yapilandirma=a.yapilandirma)
    except (NoktaSecimHatasi, sh.SehirHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)
    print(json.dumps({"ana_nokta": ozet["ana_nokta"], "yedek_nokta": ozet["yedek_nokta"], "tohum": ozet["tohum"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(cli())
