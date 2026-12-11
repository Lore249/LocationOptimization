"""Faz 5 Adım 5.4a: yerleşim modeli için pozitif (mevcut işletme) tanımı, hücre etiketi, etiketli oran (pi_lab),
örnekleme ve sızıntı ön listesi. Saf fonksiyonlar; dosya/şehir yolları çalıştırıcıdadır (yerlesim_pozitif_calistir.py).
Model KURMAZ, skor ÜRETMEZ. Bu bir vekil etikettir; ciro, satış veya talep tahmini değildir.

Tanımlar
- Pozitif kategori kümesi: profilin rakip_kumelesme.kategoriler listesi (market için endeksin rakip saydığı kategoriler).
- Pozitif POI: kümede kategorili ve kalıcı kapalı olmayan kayıt (market: marketler dosyasındaki mağaza noktaları).
- Aday hücre pozitiftir: içinde (H3 çözünürlük 9) en az bir pozitif POI varsa. Diğer aday hücreler ETİKETSİZDİR, negatif değildir (PU).
- Sızıntı kuralı: değerlendirilen iş türünün pozitif kategorisinden türeyen özellikler modelden tamamen çıkarılır."""
import json
import pathlib
import re

import numpy as np
import pandas as pd

from kategori_ozellik import kume_ayikla

TUM_POI = "__tum_poi__"          # poi_10dk: tüm Overture POI'lerinin sayımı (pozitif kategoriyi de sayar)
ETIKETLER = ("uygun", "şüpheli", "uygun değil")
KAPALI = "permanently_closed"
H3_COZUNURLUK = 9
ESIK_UYGUN = 40                  # 50 örnekte en az 40 "uygun" (%80); sonuçlardan önce sabit (görev dosyası)
ORNEK_N = 50
SEED_ORNEK = 20261210
SEED_UYGUN = 20261211
UYGUN_GOSTER_N = 10
# Tanım 2 (görev: tasks/faz5-yerlesim-a-tanim2.md; seed'ler sonuçlardan önce sabit): ticari ofis ve yazılım ofisi için daraltılmış küme
SEED_ORNEK_T2 = 20261212
SEED_UYGUN_T2 = 20261213
TANIM2_KUMELER = {"ticari_ofis": ("corporate_or_business_office",), "yazilim_ofisi": ("software_development",)}


class PozitifHatasi(ValueError):
    """Pozitif tanımı, etiket veya sızıntı sınıflaması tutarsız."""


# ---------------- pozitif kategori kümeleri ----------------
def pozitif_kumeler(dizin):
    """dizin/*.json -> {is_turu: sıralı kategori demeti} (rakip_kumelesme.kategoriler).
    Kümeleşme bileşeni olan profillerde (isaret == 'kumelesme') bileşenin kümesiyle birebir aynı olmalıdır."""
    sonuc = {}
    for yol in sorted(pathlib.Path(dizin).glob("*.json")):
        p = json.loads(yol.read_text(encoding="utf-8"))
        kat = (p.get("rakip_kumelesme") or {}).get("kategoriler")
        if not kat or not all(isinstance(k, str) for k in kat):
            raise PozitifHatasi(f"{p.get('is_turu')}: rakip_kumelesme.kategoriler yok veya metin listesi değil")
        kume = tuple(sorted(set(kat)))
        for b in p["bilesenler"]:
            if b.get("isaret") == "kumelesme" and kume_ayikla(b["tanim"]) != kume:
                raise PozitifHatasi(f"{p['is_turu']}.{b['ad']}: kümeleşme kümesi pozitif kategorilerle aynı değil")
        sonuc[p["is_turu"]] = kume
    return sonuc


def pozitif_maske(kategori, durum, kume):
    """Kategori kümede ve kalıcı kapalı değil. durum NaN/None kapalı sayılmaz."""
    kategori = np.asarray(kategori, dtype=object)
    durum = np.asarray(durum, dtype=object)
    return np.isin(kategori, list(kume)) & ~(durum == KAPALI)


# ---------------- hücre etiketi ----------------
def poi_hucresi(lat, lng, res=H3_COZUNURLUK):
    import h3
    return np.array([h3.latlng_to_cell(float(a), float(b), res) for a, b in zip(lat, lng)], dtype=object)


def hucre_sayimi(hucre_listesi, poi_hucreleri):
    """Her hücre için pozitif POI sayısı (hücre_listesi sırasıyla). Listede olmayan hücredeki POI yok sayılır
    (sayısı ayrıca dis_poi ile alınır)."""
    s = pd.Series(np.asarray(poi_hucreleri, dtype=object)).value_counts()
    return s.reindex(pd.Index(hucre_listesi)).fillna(0).astype("int64").to_numpy()


def pi_lab(aday, sayim):
    """Etiketli oran = pozitif aday hücre / aday hücre. aday: bool dizisi; sayim: hücre başına pozitif POI sayısı."""
    aday = np.asarray(aday, dtype=bool)
    poz = np.asarray(sayim) > 0
    n = int(aday.sum())
    k = int((poz & aday).sum())
    return {"aday": n, "pozitif_hucre": k, "etiketsiz_hucre": n - k, "pi_lab": (k / n) if n else float("nan")}


def kismi_payi(poz_hucre, aday, kismi):
    """Pozitif hücrelerin ve aday hücrelerin kısmi kapsamlı ilçelerdeki payı. kismi: hücre başına bool."""
    poz_hucre = np.asarray(poz_hucre, dtype=bool) & np.asarray(aday, dtype=bool)
    aday = np.asarray(aday, dtype=bool)
    kismi = np.asarray(kismi, dtype=bool)
    a, p = int(aday.sum()), int(poz_hucre.sum())
    return {"pozitif_hucre_kismi": int((poz_hucre & kismi).sum()), "pozitif_hucre": p,
            "pozitif_pay": (int((poz_hucre & kismi).sum()) / p) if p else float("nan"),
            "aday_kismi": int((aday & kismi).sum()), "aday": a,
            "aday_pay": (int((aday & kismi).sum()) / a) if a else float("nan")}


# ---------------- örnekleme ----------------
def ornek_sec(idler, n, seed):
    """Sabit seed'li basit rastgele örnek (yerine koymasız). Önce idler sıralanır ve tekilleştirilir (girdi sırasından bağımsız).
    n, kayıttan fazlaysa hepsi döner. Dönen sıra: id sırası."""
    u = sorted(set(map(str, idler)))
    if n >= len(u):
        return u
    rng = np.random.default_rng(seed)
    secim = rng.choice(len(u), size=n, replace=False)
    return [u[i] for i in sorted(secim)]


def uygun_ornek(nolar, etiketler, n, seed):
    """'uygun' etiketli satırların no'larından sabit seed'le n tanesi (sıralı). nolar ve etiketler aynı uzunlukta."""
    if len(nolar) != len(etiketler):
        raise PozitifHatasi("no ve etiket uzunlukları farklı")
    aday = sorted(int(x) for x, e in zip(nolar, etiketler) if e == "uygun")
    if n >= len(aday):
        return aday
    rng = np.random.default_rng(seed)
    return sorted(aday[i] for i in rng.choice(len(aday), size=n, replace=False))


def etiket_sayimi(etiketler):
    """{'uygun': a, 'şüpheli': b, 'uygun değil': c}; tanımsız etiket hata."""
    kotu = [e for e in etiketler if e not in ETIKETLER]
    if kotu:
        raise PozitifHatasi(f"tanımsız etiket: {sorted(set(map(str, kotu)))}")
    return {e: int(sum(1 for x in etiketler if x == e)) for e in ETIKETLER}


def kalite_karari(sayim, esik=ESIK_UYGUN):
    """Eşik: 'uygun' sayısı >= esik ise 'devam', değilse 'ertele' (öneri; kesin karar kullanıcı kontrolünden sonra)."""
    return "devam" if sayim["uygun"] >= esik else "ertele"


def etiket_dogrula(ornek_idleri, etiket_idleri, etiketler):
    """Her örnek kaydın tam bir etiketi var mı; fazla/eksik id; geçerli etiket."""
    a, b = list(map(str, ornek_idleri)), list(map(str, etiket_idleri))
    if len(set(b)) != len(b):
        raise PozitifHatasi("etiket dosyasında yinelenen id var")
    eksik, fazla = set(a) - set(b), set(b) - set(a)
    if eksik or fazla:
        raise PozitifHatasi(f"etiket/örnek uyuşmuyor: eksik {len(eksik)}, fazla {len(fazla)}")
    etiket_sayimi(etiketler)


# ---------------- sızıntı ön listesi ----------------
def bilesen_kumeleri(profil):
    """Profildeki her bileşenin türediği kategori kümesi: {ad: demet | TUM_POI | ()}.
    Tanımı tanınmayan bileşen hata verir (sessiz geçmez)."""
    sonuc = {}
    rakip = (profil.get("rakip_kumelesme") or {}).get("kategoriler")
    for b in profil["bilesenler"]:
        tanim, ad = b["tanim"], b["ad"]
        if b.get("veri_durumu") == "uretilecek":
            sonuc[ad] = kume_ayikla(tanim)
        elif re.match(r"^(rakip_10dk|cekim_)", tanim):
            if not rakip:
                raise PozitifHatasi(f"{profil['is_turu']}.{ad}: rakip kategorisi tanımsız")
            sonuc[ad] = tuple(sorted(set(rakip)))
        elif re.match(r"^poi_10dk", tanim):
            sonuc[ad] = TUM_POI
        elif re.match(r"^(nufus_10dk|isik)", tanim):
            sonuc[ad] = ()
        else:
            raise PozitifHatasi(f"{profil['is_turu']}.{ad}: bileşen tanımı sınıflanamadı: {tanim!r}")
    return sonuc


def sizinti_sinifi(kume, pozitif):
    """'yok' | 'tam' (bileşen kümesi pozitifin içinde) | 'kismi_kategori' (kesişir, taşar) | 'kismi_tum_poi' (poi_10dk)."""
    if kume == TUM_POI:
        return "kismi_tum_poi"
    k, p = set(kume), set(pozitif)
    if not (k & p):
        return "yok"
    return "tam" if k <= p else "kismi_kategori"


def sizinti_listesi(profiller, pozitif, ayrim, ayrim_alt=None, ayrim_duz=None):
    """profiller: {is_turu: profil sözlüğü}; pozitif: {is_turu: demet}; ayrim: endeks_ozgu.ortak_ozgu_ayrimi çıktısı
    ({profil: {bileşen: [(diğer_profil, diğer_bileşen), ...]}}; boş liste = özgü). ayrim_alt: karşılaştırma için ikinci ayrım.
    Döner {is_turu: {'bilesenler': [...], 'cikacak_tam', 'cikacak_kismi', 'kalacak_ozgu', 'kalacak_ortak', 'ozgu_yok', 'kalan_agirlik'}}.
    kalacak_*: sızıntısı 'yok' olan bileşenler (mevcut sütunlarla). Kısmi sızıntılı bileşen (poi_10dk) 'degistirilecek'tedir:
    karar verildi, modelde 'poi_10dk eksi iş türünün kendi kategorisi' ile değiştirilir. ayrim_duz: o düzeltilmiş sütunlarla yapılan
    ortak/özgü ayrımı; verilirse 'kalacak_ozgu_duz'/'kalacak_ortak_duz' (değiştirilen bileşen dahil) üretilir."""
    sonuc = {}
    for ad, p in profiller.items():
        if ad not in pozitif:
            raise PozitifHatasi(f"{ad}: pozitif küme yok")
        kume = bilesen_kumeleri(p)
        satir = []
        for b in p["bilesenler"]:
            es = ayrim[ad][b["ad"]]
            s = {"bilesen": b["ad"], "agirlik": float(b["agirlik"]), "kume": kume[b["ad"]],
                 "sizinti": sizinti_sinifi(kume[b["ad"]], pozitif[ad]),
                 "sinif": "ortak" if es else "ozgu", "ayni_sutun": [f"{q}.{c}" for q, c in es]}
            if ayrim_alt is not None:
                ea = ayrim_alt.get(ad, ayrim[ad])[b["ad"]]  # market 3 profilde yok: aynı ayrım
                s["sinif_alt"] = "ortak" if ea else "ozgu"
                s["ayni_sutun_alt"] = [f"{q}.{c}" for q, c in ea]
            satir.append(s)
        tam = [s["bilesen"] for s in satir if s["sizinti"] in ("tam", "kismi_kategori")]
        kismi = [s["bilesen"] for s in satir if s["sizinti"] == "kismi_tum_poi"]
        kalan = [s for s in satir if s["sizinti"] == "yok"]
        ozgu = [s["bilesen"] for s in kalan if s["sinif"] == "ozgu"]
        sonuc[ad] = {"bilesenler": satir, "cikacak_tam": tam, "degistirilecek": kismi, "kalacak_ozgu": ozgu,
                     "kalacak_ortak": [s["bilesen"] for s in kalan if s["sinif"] == "ortak"],
                     "ozgu_yok": not ozgu,
                     "cikan_agirlik": float(sum(s["agirlik"] for s in satir if s["bilesen"] in tam)),
                     "kismi_agirlik": float(sum(s["agirlik"] for s in satir if s["bilesen"] in kismi)),
                     "kalan_agirlik": float(sum(s["agirlik"] for s in kalan))}
        if ayrim_alt is not None:
            sonuc[ad]["kalacak_ozgu_alt"] = [s["bilesen"] for s in kalan if s["sinif_alt"] == "ozgu"]
        if ayrim_duz is not None:
            for s in satir:
                es = ayrim_duz[ad][s["bilesen"]]
                s["sinif_duz"] = "ortak" if es else "ozgu"
                s["ayni_sutun_duz"] = [f"{q}.{c}" for q, c in es]
            kalan_duz = [s for s in satir if s["sizinti"] in ("yok", "kismi_tum_poi")]
            sonuc[ad]["kalacak_ozgu_duz"] = [s["bilesen"] for s in kalan_duz if s["sinif_duz"] == "ozgu"]
            sonuc[ad]["kalacak_ortak_duz"] = [s["bilesen"] for s in kalan_duz if s["sinif_duz"] == "ortak"]
            sonuc[ad]["ozgu_yok_duz"] = not sonuc[ad]["kalacak_ozgu_duz"]
    return sonuc


# ---------------- ad / marka alanı uyumsuzluğu (bilgi amaçlı) ----------------
_TR = str.maketrans({"İ": "i", "I": "i", "ı": "i", "Ş": "s", "ş": "s", "Ğ": "g", "ğ": "g", "Ü": "u", "ü": "u", "Ö": "o", "ö": "o",
                     "Ç": "c", "ç": "c"})


def ad_normallestir(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).translate(_TR).lower()).strip()


def marka_adda_gecmiyor(adlar, markalar):
    """Marka alanı dolu (None/'bilinmiyor' değil) ama adda geçmeyen kayıtlar için bool maske.
    Bu kayıtlar addan tanınamaz; marka alanı tek kanıttır."""
    out = []
    for a, m in zip(adlar, markalar):
        if m is None or (isinstance(m, float) and np.isnan(m)) or str(m).strip().lower() == "bilinmiyor":
            out.append(False)
            continue
        na, nm = ad_normallestir(a), ad_normallestir(m)
        out.append(bool(nm) and nm not in na)
    return np.array(out, dtype=bool)


# ---------------- etiketleme kural tablosu (düzeltme 1) ----------------
def kural_yukle(yol):
    k = json.loads(pathlib.Path(yol).read_text(encoding="utf-8"))
    for tur, v in k.items():
        if not isinstance(v, dict) or "kurallar" not in v:
            continue
        ids = [r["id"] for r in v["kurallar"]]
        if len(set(ids)) != len(ids):
            raise PozitifHatasi(f"{tur}: yinelenen kural kimliği")
        for r in v["kurallar"] + [v["varsayilan"]]:
            if r["etiket"] not in ETIKETLER:
                raise PozitifHatasi(f"{tur}: geçersiz kural etiketi {r['etiket']!r}")
            if "kalip" not in r and "kosul" not in r and "id" in r:
                raise PozitifHatasi(f"{tur}.{r['id']}: kalıp veya koşul yok")
    return k


def _kosul_tamam(r, kategori, marka_adda_yok):
    ko = r.get("kosul")
    if ko is None:
        return True
    if ko == "marka_adda_yok":
        return bool(marka_adda_yok)
    if ko.startswith("kategori:"):
        return kategori == ko.split(":", 1)[1]
    raise PozitifHatasi(f"bilinmeyen koşul: {ko!r}")


def _kalip_tamam(r, norm, ham):
    if "kalip" not in r:
        return True
    for k in r["kalip"]:
        if k.startswith("ham:"):
            if k[4:].lower() in ham:
                return True
        elif re.search(k, norm):
            return True
    return False


def _tr2(x):
    return f"{x:.2f}".replace(".", ",")


def kural_uygula(tur, ad, kategori, guven, kurallar, marka_adda_yok=False, marka=None):
    """Ad, kategori ve güvenden etiket: (kural_id, etiket, gerekçe). Kurallar sırayla denenir, ilk eşleşen geçerlidir;
    hiçbiri eşleşmezse 'varsayilan' (kural_id 'V'). Güven etiketi değiştirmez; <0,5 ise gerekçeye not eklenir.
    Ticari ofiste kategori coworking_space ama kural O0 değilse kategori uyumsuzluğu notu eklenir."""
    if tur not in kurallar:
        raise PozitifHatasi(f"iş türü için kural yok: {tur}")
    norm = ad_normallestir(ad)
    ham = str(ad).lower()
    secili = None
    for r in kurallar[tur]["kurallar"]:
        if _kosul_tamam(r, kategori, marka_adda_yok) and _kalip_tamam(r, norm, ham):
            secili = r
            break
    if secili is None:
        v = kurallar[tur]["varsayilan"]
        kid, et, ge = "V", v["etiket"], v["gerekce"]
    else:
        kid, et, ge = secili["id"], secili["etiket"], secili["gerekce"]
    ge = ge.replace("{marka}", str(marka) if marka else "belirsiz").rstrip(".")
    if tur == "ticari_ofis" and kategori == "coworking_space" and kid != "O0":
        ge += "; kategori coworking_space ama ad ortak çalışma alanı göstermiyor"
    if guven is not None and guven < 0.5:
        ge += f"; güven düşük ({_tr2(guven)})"
    return kid, et, ge + "."


# ---------------- sonuç özeti (karar sözlüğünden) ----------------
def sonuc_ozeti(karar, esik=ESIK_UYGUN, n=ORNEK_N, isim=None):
    """karar: {iş_türü: 'devam'|'ertele'}. Özet cümlesi karar sözlüğü ve eşik sabitinden üretilir."""
    isim = isim or {}
    ad = lambda t: isim.get(t, t)
    gec = [t for t, k in karar.items() if k == "devam"]
    ger = [t for t, k in karar.items() if k == "ertele"]
    kural = f"en az {esik}/{n} 'uygun'"
    if not gec:
        s = f"{n} örnek etiketinde dört iş türünün hiçbiri sabit eşiğe ({kural}) ulaşmadı; her iş türü için öneri 'ertele' ve kullanıcıya sorulur"
    elif not ger:
        s = f"{n} örnek etiketinde dört iş türünün hepsi sabit eşiğe ({kural}) ulaştı; her iş türü için öneri 'devam'"
    else:
        s = (f"{n} örnek etiketinde sabit eşiğe ({kural}) ulaşan iş türleri: " + ", ".join(ad(t) for t in gec)
             + "; ulaşmayan ve ertelenmesi önerilenler: " + ", ".join(ad(t) for t in ger) + "; ertele önerilenler için kullanıcıya sorulur")
    return s + "."


def poi_duzeltilmis(poi_10dk, kendi_sayim):
    """poi_10dk eksi iş türünün kendi pozitif POI sayımı (aynı 10 dk eşiği). Negatif sonuç tutarsızlıktır."""
    d = np.asarray(poi_10dk, dtype=float) - np.asarray(kendi_sayim, dtype=float)
    if (d < 0).any():
        raise PozitifHatasi("düzeltilmiş poi negatif: kendi sayım poi_10dk'den büyük")
    return d


# ---------------- tanım 2 (daraltılmış pozitif kümeler) ----------------
def tanim2_kumeleri(tanim1):
    """tanim1: {is_turu: demet} (profil kümeleri). Tanım 2 yalnızca ticari ofis ve yazılım ofisini daraltır; diğer iş türleri aynı kalır.
    Daraltılmış küme tanım 1 kümesinin öz alt kümesi olmalıdır (kategori eklenmez, yalnızca çıkarılır)."""
    out = dict(tanim1)
    for tur, kume in TANIM2_KUMELER.items():
        if tur not in tanim1:
            raise PozitifHatasi(f"{tur}: tanım 1 kümesi yok")
        if not (set(kume) < set(tanim1[tur])):
            raise PozitifHatasi(f"{tur}: tanım 2 kümesi tanım 1 kümesinin öz alt kümesi değil")
        out[tur] = tuple(sorted(kume))
    return out


# ---------------- kontrol kararı katmanı (kesinleştirme) ----------------
def kontrol_karari_yukle(yol):
    """Kontrol kararları veri dosyası: {iş_türü: {'kural_kararlari': {kural: {'karar', 'satirlar'}}, 'satir_kararlari': {no: karar}}}.
    Karar değerleri ETIKETLER içinde olmalıdır. Bu katman kural tablosunu DEĞİŞTİRMEZ."""
    k = json.loads(pathlib.Path(yol).read_text(encoding="utf-8"))
    for tur, v in k.items():
        if not isinstance(v, dict) or ("kural_kararlari" not in v and "satir_kararlari" not in v):
            continue
        for kid, r in (v.get("kural_kararlari") or {}).items():
            if r.get("karar") not in ETIKETLER:
                raise PozitifHatasi(f"{tur}.{kid}: geçersiz kontrol kararı {r.get('karar')!r}")
        for no, karar in (v.get("satir_kararlari") or {}).items():
            if karar not in ETIKETLER or not str(no).isdigit():
                raise PozitifHatasi(f"{tur}.{no}: geçersiz satır kararı")
    return k


def kontrol_katmani_uygula(df, kararlar):
    """df: sütunları tur, no, etiket, kural olan tablo (ajan etiketi). Öncelik: satır kararı > kural kararı > ajan etiketi.
    Döner: df kopyası + 'kontrol_karari' (karar yoksa '') ve 'son_etiket'. Kural kararında 'satirlar' listesi varsa, o kurala bağlı
    satırlarla birebir aynı olmalıdır (tutarlılık denetimi); satır kararındaki no örnekte bulunmalıdır."""
    for c in ("tur", "no", "etiket", "kural"):
        if c not in df.columns:
            raise PozitifHatasi(f"kontrol katmanı: '{c}' sütunu yok")
    out = df.copy()
    kontrol = [""] * len(out)
    for tur in out["tur"].unique():
        v = kararlar.get(tur)
        if not v:
            continue
        idx = out.index[out["tur"] == tur]
        for kid, r in (v.get("kural_kararlari") or {}).items():
            sel = out.loc[idx][out.loc[idx, "kural"] == kid]
            if "satirlar" in r and sorted(int(x) for x in sel["no"]) != sorted(int(x) for x in r["satirlar"]):
                raise PozitifHatasi(f"{tur}.{kid}: kural kararındaki satır listesi örnekle uyuşmuyor")
            for i in sel.index:
                kontrol[out.index.get_loc(i)] = r["karar"]
        nolar = set(int(x) for x in out.loc[idx, "no"])
        for no, karar in (v.get("satir_kararlari") or {}).items():
            if int(no) not in nolar:
                raise PozitifHatasi(f"{tur}: satır kararı {no} örnekte yok")
            i = out.index[(out["tur"] == tur) & (out["no"].astype(int) == int(no))][0]
            kontrol[out.index.get_loc(i)] = karar        # satır kararı kural kararının üstündedir
    out["kontrol_karari"] = kontrol
    out["son_etiket"] = [k if k else e for k, e in zip(kontrol, out["etiket"])]
    return out


def esik_metni(karar, esik=ESIK_UYGUN, n=ORNEK_N, uygun=None):
    """Eşik sonucu cümlesi karar sözlüğü değerinden ('devam'|'ertele') üretilir; ajan kesin karar vermez."""
    if karar == "devam":
        return f"eşiğe ulaştı (en az {esik}/{n}); kural gereği devam önerisi; kesin karar kullanıcıda"
    if karar == "ertele":
        return f"eşik altı (en az {esik}/{n} gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda"
    raise PozitifHatasi(f"tanımsız karar: {karar!r}")
