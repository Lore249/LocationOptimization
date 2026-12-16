"""Faz 5, Adım 5.6, A bölümü: İBB raylı sistem yolcu verisi ve istasyon eşlemesi (görev: tasks/faz5-geriye-test.md).

Bu modül YALNIZCA birim listesini kurar (istasyon eşlemesi, bağlama, günlük ortalama, "yapılamadı" koşulu). Yolcu sayısı ile
endeks, nüfus, POI ya da model skoru YAN YANA GETİRİLMEZ; endeks dosyalarından yalnızca `h3`, `adm2_pcode` ve `aday_f5`
sütunları okunur (aday ve il içi kontrolü için). Spearman ve grafik B bölümündedir ve bu modülde yoktur.

Tanımlar görev dosyasındadır ve burada değiştirilmez:
  * Birim = istasyon. Normalize adı aynı olan eşleşmiş noktalar arasında haversine uzaklığı 500 m ya da daha az olan çiftler bağlanır;
    bağlı her bileşen tek birimdir. Birimin hücresi, tekil noktalarının enlem ve boylam ortalamasını içeren çözünürlük 9 hücresidir.
  * Yolcu ölçüsü = günlük ortalama `passage_cnt`: birimin bir gündeki değeri o güne ait bütün satırlarının toplamıdır; ortalama, birimin
    en az bir satırı olan günler üzerindendir. Değeri 0 olan satır kayıttır; sayıya çevrilemeyen ya da negatif satır çıkarılır.
    30 günden az kaydı olan birim (birleştirmeden sonra) çıkarılır. Birimin hücresi aday ya da il içi değilse çıkarılır.
  * "Yapılamadı": kalan birim < 50 ya da kalan birimlerin yıllık toplamı / dosyadaki bütün geçerli satırların toplamı < 0,80.

Şehir parametrelidir; şehre özel sabit yoktur (şehir adı yalnızca dosya adlarına girer). 500 m, 30 gün, 50 birim, 0,80 ve çözünürlük 9
görev dosyasındaki varsayımlardır, kalibre edilmemiştir.

Kullanım:
  python tools/geriye_test.py oner --sehir istanbul --cikti <gecici.csv>   # otomatik ad eşleşmesi önerisi (elle tablo için taslak)
  python tools/geriye_test.py kur  --sehir istanbul                         # birim listesi ve özet
"""
import argparse
import csv
import datetime
import json
import math
import pathlib
import sys
from fractions import Fraction

import h3
import numpy as np

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
from mesafe import haversine_m  # noqa: E402

BAGLAMA_M = 500.0
ASGARI_GUN = 30
ASGARI_BIRIM = 50
ASGARI_KAPSAMA = 0.80
COZUNURLUK = 9
MEVCUT_ASAMA = "Mevcut Hattaki İstasyon"
YON_EKLERI = {"bati", "dogu", "kuzey", "guney", "giris"}
DURUMLAR = ("eşleşti", "eşleşmedi", "belirsiz")
ESLEME_SUTUNLARI = ("yolcu_hat", "yolcu_istasyon", "konum_ad", "konum_proje", "yontem", "durum", "gerekce")
BIRIM_SUTUNLARI = ("birim", "hucre", "hatlar", "gun_sayisi", "gunluk_ortalama", "yillik_toplam", "cikarma_nedeni")
YOLCU_VERI_SETI = "rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari"
KONUM_VERI_SETI = "rayli-sistem-istasyon-noktalari-verisi"
YILLIK_GUN_SAYISI = 365


class GeriyeTestHatasi(ValueError):
    """Girdi ya da tablo tutarsızlığı; sessizce düzeltilmez."""


# ------------------------------------------------------------------ ad normalizasyonu
def ad_normalize(ad):
    """Küçük harf, Türkçe karakter sadeleştirme, noktalama -> boşluk; SONDAKİ yön/giriş ekleri (batı, doğu, kuzey, güney, giriş)
    ve sondaki rakamlar kırpılır (sırayla, tükenene kadar). Baştaki ya da ortadaki sözcükler ve rakamlar kalır ('Doğu Sanayi', '4 Levent').
    Kırpma adın tamamını silecekse ek kırpılmaz (örn. yalnızca 'Batı' -> 'bati')."""
    if not isinstance(ad, str):
        return ""
    m = ad.replace("İ", "i").replace("I", "i").replace("ı", "i").lower()
    for a, b in (("ç", "c"), ("ğ", "g"), ("ö", "o"), ("ş", "s"), ("ü", "u"), ("â", "a"), ("î", "i"), ("û", "u")):
        m = m.replace(a, b)
    m = "".join(ch if ch.isalnum() else " " for ch in m)
    ham = m.split()
    belirt = list(ham)
    while len(belirt) > 1 and (belirt[-1] in YON_EKLERI or belirt[-1].isdigit()):
        belirt.pop()
    if len(belirt) == 1 and (belirt[0].isdigit()):
        belirt = ham
    return " ".join(belirt)


# ------------------------------------------------------------------ konum noktaları
def konum_noktalari(geojson, asama=MEVCUT_ASAMA):
    """GeoJSON (sözlük) -> [{ad, proje, lat, lon}]; yalnızca `PROJE_ASAMA == asama` ve Point (karar 26). Dosya sırası korunur."""
    cikti = []
    for f in geojson.get("features", []):
        p = f.get("properties") or {}
        g = f.get("geometry") or {}
        if p.get("PROJE_ASAMA") != asama or g.get("type") != "Point":
            continue
        lon, lat = g["coordinates"][0], g["coordinates"][1]
        cikti.append({"ad": p.get("ISTASYON"), "proje": p.get("PROJE_ADI"), "lat": float(lat), "lon": float(lon)})
    return cikti


# ------------------------------------------------------------------ bağlama ve birim hücresi
def baglanti_bilesenleri(noktalar, esik_m=BAGLAMA_M):
    """Noktalar: [{ad, lat, lon, ...}]. Normalize adı aynı olan noktalardan haversine uzaklığı <= esik_m olanlar bağlanır; bağlı bileşenler
    (zincirleme dahil) döner: indeks listeleri, her biri artan; bileşenler en küçük indeksine göre sıralı."""
    n = len(noktalar)
    ebeveyn = list(range(n))

    def bul(i):
        while ebeveyn[i] != i:
            ebeveyn[i] = ebeveyn[ebeveyn[i]]
            i = ebeveyn[i]
        return i

    gruplar = {}
    for i, p in enumerate(noktalar):
        gruplar.setdefault(ad_normalize(p["ad"]), []).append(i)
    for idxler in gruplar.values():
        for a in range(len(idxler)):
            for b in range(a + 1, len(idxler)):
                i, j = idxler[a], idxler[b]
                d = float(haversine_m(noktalar[i]["lat"], noktalar[i]["lon"], noktalar[j]["lat"], noktalar[j]["lon"]))
                if d <= esik_m:
                    ra, rb = bul(i), bul(j)
                    if ra != rb:
                        ebeveyn[max(ra, rb)] = min(ra, rb)
    bilesen = {}
    for i in range(n):
        bilesen.setdefault(bul(i), []).append(i)
    return sorted(bilesen.values(), key=lambda l: l[0])


def birim_hucresi(koordinatlar, cozunurluk=COZUNURLUK):
    """koordinatlar: [(lat, lon)]. Tekil (aynı koordinat bir kez) noktaların enlem ve boylam ortalamasını içeren hücre."""
    tekil = sorted(set((float(a), float(b)) for a, b in koordinatlar))
    if not tekil:
        raise GeriyeTestHatasi("birim hücresi: nokta yok")
    lat = sum(a for a, _ in tekil) / len(tekil)
    lon = sum(b for _, b in tekil) / len(tekil)
    return h3.latlng_to_cell(lat, lon, cozunurluk)


# ------------------------------------------------------------------ satır ayıklama, gün toplamı, 30 gün
def satir_coz(satir, yil):
    """Bir yolcu satırı -> (gun, deger, neden). Geçerliyse neden None. Neden önceliği: tarih_bozuk, yil_disi,
    sayiya_cevrilemedi, negatif. Değeri 0 olan satır geçerlidir."""
    try:
        y, a, g = int(str(satir["transaction_year"]).strip()), int(str(satir["transaction_month"]).strip()), \
            int(str(satir["transaction_day"]).strip())
        gun = datetime.date(y, a, g)
    except (KeyError, ValueError, TypeError):
        return None, None, "tarih_bozuk"
    if gun.year != int(yil):
        return gun, None, "yil_disi"
    ham = satir.get("passage_cnt")
    if ham is None:
        return gun, None, "sayiya_cevrilemedi"
    s = str(ham).strip()
    deger = None
    try:
        deger = int(s)
    except ValueError:
        try:
            f = float(s)
        except ValueError:
            return gun, None, "sayiya_cevrilemedi"
        if not math.isfinite(f):
            return gun, None, "sayiya_cevrilemedi"
        deger = f
    if deger < 0:
        return gun, None, "negatif"
    return gun, deger, None


def gun_toplamlari(kayitlar):
    """[(gun, deger)] -> {gun: toplam}. Aynı güne ait bütün satırlar toplanır (0 değerli satır gün kaydı oluşturur)."""
    t = {}
    for gun, deger in kayitlar:
        t[gun] = t.get(gun, 0) + deger
    return t


def birim_ozeti(toplamlar):
    """{gun: toplam} -> gun_sayisi, gunluk_ortalama (kayıtlı günler üzerinden), yillik_toplam."""
    if not toplamlar:
        raise GeriyeTestHatasi("birim özeti: kayıtlı gün yok")
    yillik = sum(toplamlar.values())
    n = len(toplamlar)
    return {"gun_sayisi": n, "gunluk_ortalama": yillik / n, "yillik_toplam": yillik}


def gun_kurali_gecer(gun_sayisi, asgari=ASGARI_GUN):
    """30 günden az kaydı olan birim dışarıda kalır; tam 30 kalır."""
    return gun_sayisi >= asgari


# ------------------------------------------------------------------ kapsama ve "yapılamadı"
def kapsama_orani(pay, payda):
    """Yuvarlanmadan tam kesir."""
    if payda <= 0:
        raise GeriyeTestHatasi("kapsama oranı: payda 0 ya da negatif")
    return Fraction(pay) / Fraction(payda)


def yapilamadi_kosulu(kalan_birim, pay, payda, asgari_birim=ASGARI_BIRIM, asgari_kapsama=ASGARI_KAPSAMA):
    """Kalan < asgari_birim ya da kapsama < asgari_kapsama ise yapılamadı. Karşılaştırma tam kesirle (yuvarlama yok)."""
    oran = kapsama_orani(pay, payda)
    esik = Fraction(str(asgari_kapsama))
    nedenler = []
    if kalan_birim < asgari_birim:
        nedenler.append(f"kalan birim {kalan_birim} < {asgari_birim}")
    if oran < esik:
        nedenler.append(f"kapsama oranı {float(oran)!r} < {asgari_kapsama}")
    return {"yapilamadi": bool(nedenler), "nedenler": nedenler, "kalan_birim": kalan_birim,
            "kapsama_orani": float(oran), "kapsama_pay": pay, "kapsama_payda": payda}


# ------------------------------------------------------------------ eşleme
def esle_otomatik(anahtarlar, noktalar, hat_proje):
    """(hat, istasyon) -> {'durum', 'hedefler': [(konum_ad, konum_proje)], 'neden'}. Hattın izin verilen projelerinde normalize adı
    aynı olan konum adları hedeftir (aynı ad birden çok projede ya da birden çok noktada olabilir). Hat tanımsız, ad boş ya da aday yoksa
    'eşleşmedi'. Tahminle konum atanmaz."""
    idx = {}
    for p in noktalar:
        idx.setdefault((p["proje"], ad_normalize(p["ad"])), set()).add((p["ad"], p["proje"]))
    sonuc = {}
    for hat, ad in anahtarlar:
        n = ad_normalize(ad)
        if not n:
            sonuc[(hat, ad)] = {"durum": "eşleşmedi", "hedefler": [], "neden": "istasyon adı boş"}
            continue
        projeler = hat_proje.get(hat)
        if not projeler:
            sonuc[(hat, ad)] = {"durum": "eşleşmedi", "hedefler": [], "neden": "hat konum verisinde tanımsız"}
            continue
        hedef = set()
        for pr in projeler:
            hedef |= idx.get((pr, n), set())
        if hedef:
            sonuc[(hat, ad)] = {"durum": "eşleşti", "hedefler": sorted(hedef), "neden": ""}
        else:
            sonuc[(hat, ad)] = {"durum": "eşleşmedi", "hedefler": [], "neden": "aynı normalize adlı konum yok"}
    return sonuc


def esleme_coz(tablo, noktalar):
    """Eşleme tablosu satırları -> {(hat, istasyon): {'durum', 'nokta_idx', 'hedefler', 'yontem'}}.
    Tutarlılık: durum bilinen; 'elle' satırın gerekçesi var; eşleşti ise hedef var ve konumda bulunur; eşleşmedi/belirsiz ise hedef yok;
    aynı anahtar yalnızca 'eşleşti' + birden çok hedef olabilir. Hata sessizce düzeltilmez."""
    hedef_idx = {}
    for i, p in enumerate(noktalar):
        hedef_idx.setdefault((p["ad"], p["proje"]), []).append(i)
    sonuc = {}
    for satir in tablo:
        hat, ad = satir["yolcu_hat"], satir["yolcu_istasyon"]
        durum, yontem = (satir.get("durum") or "").strip(), (satir.get("yontem") or "").strip()
        gerekce = (satir.get("gerekce") or "").strip()
        kad, kpr = (satir.get("konum_ad") or "").strip(), (satir.get("konum_proje") or "").strip()
        if durum not in DURUMLAR:
            raise GeriyeTestHatasi(f"eşleme: bilinmeyen durum {durum!r} ({hat} / {ad})")
        if not (yontem.startswith("otomatik") or yontem == "elle"):
            raise GeriyeTestHatasi(f"eşleme: bilinmeyen yöntem {yontem!r} ({hat} / {ad})")
        if yontem == "elle" and not gerekce:
            raise GeriyeTestHatasi(f"eşleme: elle satırın gerekçesi yok ({hat} / {ad})")
        if durum == "eşleşti":
            if not kad or not kpr:
                raise GeriyeTestHatasi(f"eşleme: eşleşti ama konum hedefi yok ({hat} / {ad})")
            if (kad, kpr) not in hedef_idx:
                raise GeriyeTestHatasi(f"eşleme: hedef konum verisinde yok: {kad!r} / {kpr!r} ({hat} / {ad})")
        elif kad or kpr:
            raise GeriyeTestHatasi(f"eşleme: {durum} satırında konum hedefi olmamalı ({hat} / {ad})")
        k = (hat, ad)
        if k in sonuc:
            onceki = sonuc[k]
            if durum != "eşleşti" or onceki["durum"] != "eşleşti":
                raise GeriyeTestHatasi(f"eşleme: aynı anahtar için çelişen/yinelenen satır ({hat} / {ad})")
            if (kad, kpr) in onceki["hedefler"]:
                raise GeriyeTestHatasi(f"eşleme: yinelenen hedef ({hat} / {ad} -> {kad})")
            onceki["hedefler"].append((kad, kpr))
            onceki["nokta_idx"] = sorted(set(onceki["nokta_idx"]) | set(hedef_idx[(kad, kpr)]))
            continue
        sonuc[k] = {"durum": durum, "yontem": yontem,
                    "hedefler": [(kad, kpr)] if durum == "eşleşti" else [],
                    "nokta_idx": sorted(hedef_idx[(kad, kpr)]) if durum == "eşleşti" else []}
    return sonuc


# ------------------------------------------------------------------ birim kurma
def birimleri_kur(satirlar, noktalar, esleme, h3_durum, yil=2025, baglama_m=BAGLAMA_M, asgari_gun=ASGARI_GUN,
                  cozunurluk=COZUNURLUK, asgari_birim=ASGARI_BIRIM, asgari_kapsama=ASGARI_KAPSAMA):
    """satirlar: yolcu satırları (sözlük: transaction_year/month/day, line, station_name, passage_cnt).
    noktalar: konum_noktalari() çıktısı. esleme: esleme_coz() çıktısı. h3_durum: {h3: (adm2_pcode | None, aday_bool)}.
    Döner: sözlük (birimler, satır sayıları, payda/pay, kalan birim, kapsama, yapılamadı, eşleşmeyenler, aynı hücre, birim noktaları)."""
    sayilar = {"toplam": 0, "gecerli": 0, "negatif": 0, "sayiya_cevrilemedi": 0, "tarih_bozuk": 0, "yil_disi": 0}
    anahtar_kayit = {}      # (hat, ad) -> [(gun, deger)]
    anahtarlar = set()
    for s in satirlar:
        sayilar["toplam"] += 1
        k = (s["line"], s["station_name"])
        anahtarlar.add(k)
        gun, deger, neden = satir_coz(s, yil)
        if neden:
            sayilar[neden] += 1
            continue
        sayilar["gecerli"] += 1
        anahtar_kayit.setdefault(k, []).append((gun, deger))
    eksik = sorted(k for k in anahtarlar if k not in esleme)
    if eksik:
        raise GeriyeTestHatasi(f"eşleme tablosunda olmayan yolcu anahtarı {len(eksik)} adet, ilk: {eksik[0]!r}")

    payda = sum(d for kay in anahtar_kayit.values() for _, d in kay)

    # eşleşmiş noktalar -> bileşenler (yalnızca bir anahtarın hedefi olan noktalar)
    esli = sorted({i for k in anahtar_kayit if esleme[k]["durum"] == "eşleşti" for i in esleme[k]["nokta_idx"]})
    alt = [noktalar[i] for i in esli]
    bilesenler = baglanti_bilesenleri(alt, baglama_m)
    nokta_bilesen = {}
    for b_no, b in enumerate(bilesenler):
        for j in b:
            nokta_bilesen[esli[j]] = b_no

    anahtar_birim, eslesmeyen = {}, []
    for k, kay in anahtar_kayit.items():
        e = esleme[k]
        if e["durum"] != "eşleşti":
            eslesmeyen.append({"hat": k[0], "istasyon": k[1], "neden": e["durum"],
                               "passage_toplam": sum(d for _, d in kay)})
            continue
        bl = {nokta_bilesen[i] for i in e["nokta_idx"]}
        if len(bl) != 1:
            eslesmeyen.append({"hat": k[0], "istasyon": k[1], "neden": "belirsiz_bilesen",
                               "passage_toplam": sum(d for _, d in kay)})
            continue
        anahtar_birim[k] = next(iter(bl))
    for e in eslesmeyen:
        e["pay_orani"] = float(Fraction(e["passage_toplam"]) / Fraction(payda)) if payda else None
    eslesmeyen.sort(key=lambda e: (-e["passage_toplam"], e["hat"], e["istasyon"]))

    birim_anahtar = {}
    for k, b in anahtar_birim.items():
        birim_anahtar.setdefault(b, []).append(k)
    # ad çakışmasında numara (#1, #2)
    ad_say = {}
    for b_no in sorted(birim_anahtar):
        ad_say.setdefault(noktalar[esli[bilesenler[b_no][0]]]["ad"], []).append(b_no)

    birimler, birim_noktalari, pay = [], {}, 0
    for b_no in sorted(birim_anahtar):
        pts = [noktalar[esli[j]] for j in bilesenler[b_no]]
        temel = pts[0]["ad"]
        ad = temel if len(ad_say[temel]) == 1 else f"{temel} #{ad_say[temel].index(b_no) + 1}"
        hucre = birim_hucresi([(p["lat"], p["lon"]) for p in pts], cozunurluk)
        kayitlar = [kv for k in birim_anahtar[b_no] for kv in anahtar_kayit[k]]
        oz = birim_ozeti(gun_toplamlari(kayitlar))
        nedenler = []
        if not gun_kurali_gecer(oz["gun_sayisi"], asgari_gun):
            nedenler.append(f"{asgari_gun}_gunden_az_kayit")
        if hucre not in h3_durum:
            nedenler.append("izgara_disi")
        else:
            adm2, aday = h3_durum[hucre]
            if adm2 is None:
                nedenler.append("il_disi")
            elif not aday:
                nedenler.append("aday_degil")
        kalan = not nedenler
        if kalan:
            pay += oz["yillik_toplam"]
        hatlar = "|".join(sorted({k[0] for k in birim_anahtar[b_no]}))
        birimler.append({"birim": ad, "hucre": hucre, "hatlar": hatlar, "gun_sayisi": oz["gun_sayisi"],
                         "gunluk_ortalama": oz["gunluk_ortalama"], "yillik_toplam": oz["yillik_toplam"],
                         "cikarma_nedeni": ";".join(nedenler)})
        birim_noktalari[ad] = {"noktalar": sorted({(p["ad"], p["proje"]) for p in pts}),
                               "anahtarlar": sorted(birim_anahtar[b_no]), "hatlar": hatlar}

    kalan_birimler = [b for b in birimler if not b["cikarma_nedeni"]]
    hucre_say = {}
    for b in kalan_birimler:
        hucre_say[b["hucre"]] = hucre_say.get(b["hucre"], 0) + 1
    coklu = {h: n for h, n in hucre_say.items() if n >= 2}
    ayni_hucre = {"coklu_hucre_sayisi": len(coklu), "coklu_hucredeki_birim": sum(coklu.values()),
                  "en_fazla_birim_bir_hucrede": max(hucre_say.values()) if hucre_say else 0,
                  "kalan_birim_hucre_sayisi": len(hucre_say)}
    out = {"satir_sayilari": sayilar, "payda": payda, "pay": pay, "birimler": birimler,
           "kalan_birim": len(kalan_birimler), "eslesmeyenler": eslesmeyen, "ayni_hucre": ayni_hucre,
           "birim_noktalari": birim_noktalari}
    if payda > 0:
        oran = kapsama_orani(pay, payda)
        out["kapsama_orani"] = float(oran)
        out["kapsama_orani_kesir"] = f"{pay}/{payda}"
        out["yapilamadi"] = yapilamadi_kosulu(len(kalan_birimler), pay, payda, asgari_birim, asgari_kapsama)
    else:
        raise GeriyeTestHatasi("geçerli satırların toplamı 0: kapsama oranı tanımsız")
    return out


# ------------------------------------------------------------------ dosya girdi/çıktı (CLI tarafı)
def csv_oku(yol):
    with open(yol, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def csv_yaz(yol, sutunlar, satirlar):
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sutunlar), lineterminator="\n")
        w.writeheader()
        for s in satirlar:
            w.writerow({k: s.get(k, "") for k in sutunlar})


def hat_proje_oku(yol):
    """config/ibb_hat_proje_<sehir>.csv: yolcu_hat, konum_proje, gerekce -> {yolcu_hat: [konum_proje]}"""
    hp = {}
    for s in csv_oku(yol):
        hp.setdefault(s["yolcu_hat"], []).append(s["konum_proje"])
    return hp


def tutarlilik_denetle(tablo, noktalar, hat_proje):
    """'otomatik' satırların hedefleri esle_otomatik ile aynı olmalı. Fark listesi döner (boş = tutarlı)."""
    ot = {}
    for s in tablo:
        if (s.get("yontem") or "").startswith("otomatik"):
            ot.setdefault((s["yolcu_hat"], s["yolcu_istasyon"]), []).append(
                (s["konum_ad"], s["konum_proje"]) if s["durum"] == "eşleşti" else None)
    onerilen = esle_otomatik(list(ot), noktalar, hat_proje)
    farklar = []
    for k, hedefler in ot.items():
        beklenen = onerilen[k]["hedefler"]
        gercek = sorted(h for h in hedefler if h)
        if gercek != beklenen:
            farklar.append((k, gercek, beklenen))
    return farklar


def _manifest_dosya(ibb_dizin, veri_seti, yil=None):
    m = json.loads((ibb_dizin / "MANIFEST.json").read_text(encoding="utf-8"))
    adaylar = [k for k in m["kayitlar"] if k["veri_seti"] == veri_seti and (yil is None or str(yil) in k["kaynak_adi"])]
    if len(adaylar) != 1:
        raise GeriyeTestHatasi(f"MANIFEST'te {veri_seti} ({yil}) için {len(adaylar)} kayıt var")
    return ibb_dizin / adaylar[0]["dosya"], adaylar[0]


def yollar(sehir, kok=KOK):
    k = pathlib.Path(kok)
    return {"ibb": k / "data" / "ham" / "ibb",
            "kategori": k / "features" / f"kategori_10dk_{sehir}.parquet",
            "esleme": k / "config" / f"ibb_istasyon_esleme_{sehir}.csv",
            "hat_proje": k / "config" / f"ibb_hat_proje_{sehir}.csv",
            "birimler": k / "models" / f"geriye_test_birimler_{sehir}.csv",
            "ozet": k / "models" / f"geriye_test_a_ozet_{sehir}.json"}


def _h3_durum(parquet_yolu):
    """Yalnızca h3, adm2_pcode, aday_f5 sütunları okunur (başka sütun okunmaz)."""
    import pyarrow.parquet as pq
    t = pq.read_table(parquet_yolu, columns=["h3", "adm2_pcode", "aday_f5"]).to_pydict()
    return {h: (a2 if a2 else None, bool(ad)) for h, a2, ad in zip(t["h3"], t["adm2_pcode"], t["aday_f5"])}


def _yolcu_satirlari(yol):
    with open(yol, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def kapsam_gun(satirlar, yil):
    """Dosyanın yıl içindeki kapsadığı takvim günleri (en az bir geçerli tarihli satır)."""
    gunler = set()
    for s in satirlar:
        gun, _, neden = satir_coz(s, yil)
        if neden in (None, "negatif", "sayiya_cevrilemedi"):
            gunler.add(gun)
    ilk, son = (min(gunler), max(gunler)) if gunler else (None, None)
    takvim = (datetime.date(yil + 1, 1, 1) - datetime.date(yil, 1, 1)).days
    eksik = [datetime.date(yil, 1, 1) + datetime.timedelta(days=i) for i in range(takvim)]
    eksik = [g.isoformat() for g in eksik if g not in gunler]
    return {"gun_sayisi": len(gunler), "takvim_gun": takvim, "ilk": ilk.isoformat() if ilk else None,
            "son": son.isoformat() if son else None, "eksik_gunler": eksik}


def calistir_kur(sehir, yil, kok=KOK):
    y = yollar(sehir, kok)
    geojson_yol, _ = _manifest_dosya(y["ibb"], KONUM_VERI_SETI)
    yolcu_yol, yolcu_man = _manifest_dosya(y["ibb"], YOLCU_VERI_SETI, yil)
    noktalar = konum_noktalari(json.loads(geojson_yol.read_text(encoding="utf-8")))
    hat_proje = hat_proje_oku(y["hat_proje"])
    tablo = csv_oku(y["esleme"])
    farklar = tutarlilik_denetle(tablo, noktalar, hat_proje)
    if farklar:
        raise GeriyeTestHatasi(f"otomatik satırlar yeniden üretilemedi: {len(farklar)} fark, ilk: {farklar[0]!r}")
    esleme = esleme_coz(tablo, noktalar)
    satirlar = _yolcu_satirlari(yolcu_yol)
    sonuc = birimleri_kur(satirlar, noktalar, esleme, _h3_durum(y["kategori"]), yil=yil)
    sonuc["kapsam_gun"] = kapsam_gun(satirlar, yil)
    sonuc["yolcu_sha256"] = yolcu_man["sha256"]
    sonuc["konum_nokta_sayisi_mevcut"] = len(noktalar)
    return y, noktalar, hat_proje, tablo, esleme, satirlar, sonuc


# ================================================================== B bölümü: yaya akışı uyumu
# Tanımlar görev dosyasındadır (tasks/faz5-geriye-test.md, B) ve burada değiştirilmez. Aşağıdakiler saf işlevlerdir; dosya okuma/yazma
# `tools/geriye_test_b.py` içindedir. A bölümü işlevlerinin davranışı değişmedi.
SPEARMAN_ESIGI = 0.4          # tasks/faz5-esikler.md (eşik 2); yuvarlanmadan karşılaştırılır
BOOT_N = 1000
BOOT_SEED = 20261220
BLOK_RES = 6
ARALIK_ALT, ARALIK_UST = 2.5, 97.5
MARKET_BICIMLERI = ("indirim", "supermarket", "mahalle_market")
KAPALI = "permanently_closed"
GECICI_KAPALI = "temporarily_closed"


def _sira(x):
    """Ortalama sıra (eşit değerler için); 1'den başlar."""
    u, ters, say = np.unique(x, return_inverse=True, return_counts=True)
    ilk = np.cumsum(say) - say
    return (ilk + (say + 1) / 2.0)[ters]


def spearman(x, y):
    """Eşit değerlerde ortalama sırayla Spearman (sıralar üzerinde Pearson). Sabit dizi ya da n < 2 ise NaN. NaN girdi hata."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.shape != y.shape or x.ndim != 1:
        raise GeriyeTestHatasi(f"spearman: uzunluk uyuşmuyor ({x.shape} / {y.shape})")
    if np.isnan(x).any() or np.isnan(y).any():
        raise GeriyeTestHatasi("spearman: girdide NaN var")
    if len(x) < 2:
        return float("nan")
    rx, ry = _sira(x), _sira(y)
    if np.all(rx == rx[0]) or np.all(ry == ry[0]):
        return float("nan")
    cx, cy = rx - rx.mean(), ry - ry.mean()
    r = float((cx * cy).sum() / math.sqrt(float((cx * cx).sum()) * float((cy * cy).sum())))
    return max(-1.0, min(1.0, r))


def spearman_karari(deger, esik=SPEARMAN_ESIGI):
    """Yuvarlanmadan: deger >= esik 'geçti', altı 'geçmedi'; NaN 'yapılamadı'."""
    if deger is None or (isinstance(deger, float) and math.isnan(deger)):
        return "yapılamadı"
    return "geçti" if deger >= esik else "geçmedi"


def market_karari(degerler, esik=SPEARMAN_ESIGI):
    """Karar 43: market 'geçti' yalnızca üç biçimin üçü de >= esik ise. Her biçimin kararı ayrı döner; ortalama yok.
    1/3 ya da 2/3 'kısmen geçti (k/3)' (eşik dosyası anlamında 'geçmedi'); 0/3 'geçmedi'."""
    eksik = [b for b in MARKET_BICIMLERI if b not in degerler]
    if eksik:
        raise GeriyeTestHatasi(f"market kararı: biçim eksik {eksik}")
    bk = {b: spearman_karari(degerler[b], esik) for b in MARKET_BICIMLERI}
    gecen = [b for b in MARKET_BICIMLERI if bk[b] == "geçti"]
    k = len(gecen)
    if k == len(MARKET_BICIMLERI):
        karar = "geçti"
    elif k == 0:
        karar = "geçmedi"
    else:
        karar = f"kısmen geçti ({k}/{len(MARKET_BICIMLERI)})"
    return {"karar": karar, "sayi": k, "gecen": gecen, "bicim_kararlari": bk,
            "esik_dosyasi_anlami": "geçti" if k == len(MARKET_BICIMLERI) else "geçmedi"}


def profil_agirliklari(profil):
    """Profil sözlüğü (models/profiller/*.json) -> {bileşen adı: ağırlık}."""
    return {b["ad"]: float(b["agirlik"]) for b in profil["bilesenler"]}


def ulasimsiz_skor(p, agirlik, ulasim="ulasim"):
    """Ulaşımsız skor = Σ(w_j × p_j) / (1 − w_ulasim), toplam `ulasim` dışındaki bileşenler üzerinden. p: {ad: dizi} (endeks dosyasındaki
    p_* sütunları aynen), agirlik: {ad: w}. Ağırlık toplamı 1 değilse ya da ulaşım bileşeni yoksa hata."""
    if ulasim not in agirlik:
        raise GeriyeTestHatasi(f"ulaşımsız skor: profilde '{ulasim}' bileşeni yok")
    if abs(sum(agirlik.values()) - 1.0) > 1e-9:
        raise GeriyeTestHatasi(f"ulaşımsız skor: ağırlık toplamı 1 değil ({sum(agirlik.values())!r})")
    w_u = agirlik[ulasim]
    if not (1.0 - w_u) > 1e-12:
        raise GeriyeTestHatasi("ulaşımsız skor: ulaşım ağırlığı 1 (payda 0)")
    eksik = [a for a in agirlik if a not in p]
    if eksik:
        raise GeriyeTestHatasi(f"ulaşımsız skor: p sütunu eksik {eksik}")
    toplam = None
    for a, w in agirlik.items():
        if a == ulasim:
            continue
        t = w * np.asarray(p[a], dtype=float)
        toplam = t if toplam is None else toplam + t
    if toplam is None:
        raise GeriyeTestHatasi("ulaşımsız skor: ulaşım dışında bileşen yok")
    return toplam / (1.0 - w_u)


def ulasimsiz_karari(ana, ulasimsiz, esik=SPEARMAN_ESIGI):
    """Karar yalnızca ana değerden gelir. ana >= esik ve ulaşımsız < esik: 'geçti, ama ulaşım bileşenine bağlı'; ana < esik: 'geçmedi'
    (ulaşımsız ne olursa olsun). İki değer her durumda döner."""
    if isinstance(ana, float) and math.isnan(ana):
        karar = "yapılamadı"
    elif ana < esik:
        karar = "geçmedi"
    elif isinstance(ulasimsiz, float) and math.isnan(ulasimsiz):
        karar = "geçti (ulaşımsız değer tanımsız)"
    elif ulasimsiz >= esik:
        karar = "geçti"
    else:
        karar = "geçti, ama ulaşım bileşenine bağlı"
    return {"ana": ana, "ulasimsiz": ulasimsiz, "karar": karar}


def fark_yorumu(alt, ust):
    """Fark (endeks − temel çizgi) yüzdelik aralığına göre etiket. Aralık 0'ı içeriyorsa (alt <= 0 <= ust) 'ayırt edilemiyor'; alt > 0
    'temel çizgiden yüksek'; ust < 0 'temel çizgiden düşük'. Eşik kararını değiştirmez."""
    if alt is None or ust is None or math.isnan(alt) or math.isnan(ust):
        return "yapılamadı"
    if alt > 0:
        return "temel çizgiden yüksek"
    if ust < 0:
        return "temel çizgiden düşük"
    return "ayırt edilemiyor"


def aralik_yuzdelik(dizi):
    """NaN çekimler atılır ve sayılır; yüzde 95 aralık = p2,5 – p97,5 (doğrusal yüzdelik)."""
    d = np.asarray(dizi, dtype=float)
    nan_say = int(np.isnan(d).sum())
    g = d[~np.isnan(d)]
    if len(g) == 0:
        return {"alt": float("nan"), "ust": float("nan"), "gecerli": 0, "nan": nan_say, "cekim": int(len(d))}
    return {"alt": float(np.percentile(g, ARALIK_ALT)), "ust": float(np.percentile(g, ARALIK_UST)),
            "gecerli": int(len(g)), "nan": nan_say, "cekim": int(len(d))}


def blok_ata(hucreler, res=BLOK_RES):
    """Çözünürlük 9 hücre -> çözünürlük `res` ebeveyn (blok) listesi."""
    return [h3.cell_to_parent(h, res) for h in hucreler]


def blok_bootstrap_spearman(y, skorlar, bloklar, farklar=(), n=BOOT_N, seed=BOOT_SEED):
    """Blok bootstrap (görev B.4). Yeniden çekilen birim: en az bir analiz birimi içeren bloklar; her çekimde blok sayısı kadar blok yerine
    koymayla çekilir (bir blok birden çok kez gelirse birimleri o kadar tekrarlanır). AYNI çekim bütün skorlar için kullanılır; fark
    (a − b) her çekimde eşleştirilmiş hesaplanır. Tanımsız (NaN) çekim atılmaz burada; `aralik_yuzdelik` atar ve sayar.
    skorlar: {ad: dizi}; farklar: [(a, b)]. Döner {'spearman': {ad: dizi(n)}, 'fark': {(a, b): dizi(n)}}.
    `tools/dogrulama.py::blok_bootstrap` ikili etiket beklediği için kullanılmaz."""
    y = np.asarray(y, dtype=float)
    bl = np.asarray(bloklar).astype(str)
    sk = {k: np.asarray(v, dtype=float) for k, v in skorlar.items()}
    if len(bl) != len(y) or any(len(v) != len(y) for v in sk.values()):
        raise GeriyeTestHatasi("bootstrap: y, skorlar ve bloklar aynı uzunlukta olmalı")
    for a, b in farklar:
        if a not in sk or b not in sk:
            raise GeriyeTestHatasi(f"bootstrap: fark için skor yok ({a!r}, {b!r})")
    benz, ters = np.unique(bl, return_inverse=True)
    idx = [np.flatnonzero(ters == i) for i in range(len(benz))]
    rng = np.random.default_rng(seed)
    sp = {k: np.full(n, np.nan) for k in sk}
    for t in range(n):
        sec = rng.integers(0, len(benz), size=len(benz))
        ii = np.concatenate([idx[j] for j in sec])
        yy = y[ii]
        for k, s in sk.items():
            sp[k][t] = spearman(s[ii], yy)
    fark = {(a, b): sp[a] - sp[b] for a, b in farklar}
    return {"spearman": sp, "fark": fark}


# ---- alternatif yolcu ölçüleri (duyarlılık; karara girmez)
def satir_coz_kolon(satir, yil, kolon="passage_cnt"):
    """`satir_coz` ile aynı kurallar, ölçü sütunu seçilebilir (tarih ve yıl denetimi, sayıya çevrilemeyen ya da negatif satır, 0 geçerli)."""
    s = dict(satir)
    s["passage_cnt"] = satir.get(kolon)
    return satir_coz(s, yil)


def birim_olcusu(satirlar, birim_anahtarlari, yil, kolon="passage_cnt", hafta_ici=False):
    """{birim: {gun_sayisi, gunluk_ortalama, yillik_toplam}}. birim_anahtarlari: {birim: [(hat, istasyon)]}. Birimin bir gündeki değeri
    o güne ait bütün satırlarının toplamıdır; ortalama en az bir satırı olan günler üzerindendir. hafta_ici=True: yalnızca pazartesi-cuma
    (resmî tatiller ayrılmaz). Kayıtlı günü olmayan birim hata verir (sessizce atılmaz)."""
    anahtar_birim = {}
    for b, anahtarlar in birim_anahtarlari.items():
        for k in anahtarlar:
            anahtar_birim[tuple(k)] = b
    kayit = {b: [] for b in birim_anahtarlari}
    for s in satirlar:
        b = anahtar_birim.get((s["line"], s["station_name"]))
        if b is None:
            continue
        gun, deger, neden = satir_coz_kolon(s, yil, kolon)
        if neden:
            continue
        if hafta_ici and gun.weekday() >= 5:
            continue
        kayit[b].append((gun, deger))
    return {b: birim_ozeti(gun_toplamlari(k)) for b, k in kayit.items()}


# ---- Test 3 (kapanış) sayımı
def kapali_sayilari(kategori, durum, kumeler):
    """kategori, durum: eşit uzunlukta diziler; kumeler: {ad: kategori demeti}. Toplam kayıt, toplam `permanently_closed` ve her kümede
    kategorili kayıt / kalıcı kapalı / geçici kapalı sayısı."""
    kat = np.asarray(kategori, dtype=object)
    dur = np.asarray(durum, dtype=object)
    if len(kat) != len(dur):
        raise GeriyeTestHatasi("kapalı sayımı: kategori ve durum uzunlukları farklı")
    kal = dur == KAPALI
    ge = dur == GECICI_KAPALI
    out = {"toplam_kayit": int(len(dur)), "toplam_kalici_kapali": int(kal.sum()), "kumeler": {}}
    for ad, kume in kumeler.items():
        m = np.isin(kat, list(kume))
        out["kumeler"][ad] = {"kategorili_kayit": int(m.sum()), "kalici_kapali": int((m & kal).sum()), "gecici_kapali": int((m & ge).sum())}
    return out


def _json_uygun(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, tuple):
        return list(o)
    raise TypeError(type(o))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    alt = ap.add_subparsers(dest="komut", required=True)
    o = alt.add_parser("oner", help="otomatik ad eşleşmesi önerisi (taslak CSV)")
    o.add_argument("--sehir", required=True)
    o.add_argument("--yil", type=int, default=2025)
    o.add_argument("--cikti", required=True)
    k = alt.add_parser("kur", help="birim listesi ve özet")
    k.add_argument("--sehir", required=True)
    k.add_argument("--yil", type=int, default=2025)
    a = ap.parse_args(argv)
    y = yollar(a.sehir)
    if a.komut == "oner":
        geojson_yol, _ = _manifest_dosya(y["ibb"], KONUM_VERI_SETI)
        yolcu_yol, _ = _manifest_dosya(y["ibb"], YOLCU_VERI_SETI, a.yil)
        noktalar = konum_noktalari(json.loads(geojson_yol.read_text(encoding="utf-8")))
        hp = hat_proje_oku(y["hat_proje"])
        anahtarlar = sorted({(s["line"], s["station_name"]) for s in _yolcu_satirlari(yolcu_yol)})
        oneri = esle_otomatik(anahtarlar, noktalar, hp)
        satirlar = []
        for (hat, ad), e in oneri.items():
            if e["durum"] == "eşleşti":
                for kad, kpr in e["hedefler"]:
                    satirlar.append({"yolcu_hat": hat, "yolcu_istasyon": ad, "konum_ad": kad, "konum_proje": kpr,
                                     "yontem": "otomatik ad eşleşmesi", "durum": "eşleşti", "gerekce": ""})
            else:
                satirlar.append({"yolcu_hat": hat, "yolcu_istasyon": ad, "konum_ad": "", "konum_proje": "",
                                 "yontem": "otomatik ad eşleşmesi", "durum": "eşleşmedi", "gerekce": e["neden"]})
        csv_yaz(a.cikti, ESLEME_SUTUNLARI, satirlar)
        n_es = sum(1 for e in oneri.values() if e["durum"] == "eşleşti")
        print(f"anahtar {len(oneri)}; otomatik eşleşen {n_es}; eşleşmeyen {len(oneri) - n_es}")
        return 0
    y, noktalar, hat_proje, tablo, esleme, satirlar, sonuc = calistir_kur(a.sehir, a.yil)
    csv_yaz(y["birimler"], BIRIM_SUTUNLARI, sorted(sonuc["birimler"], key=lambda b: (b["cikarma_nedeni"] != "", b["birim"])))
    ozet = {k: v for k, v in sonuc.items() if k != "birimler"}
    y["ozet"].write_text(json.dumps(ozet, ensure_ascii=False, indent=2, default=_json_uygun), encoding="utf-8")
    ya = sonuc["yapilamadi"]
    print(f"birim {len(sonuc['birimler'])}; kalan {sonuc['kalan_birim']}; kapsama {sonuc['kapsama_orani']!r}; "
          f"yapılamadı={ya['yapilamadi']} {ya['nedenler']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
