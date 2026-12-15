"""Faz 5 ikinci kaynak protokolü, otomatik kısım (kafe-restoran, ticari ofis, yazılım ofisi).
Görev: tasks/faz5-ikinci-kaynak-a.md; bağlayıcı protokol: tasks/faz5-yeniden-degerlendirme.md.
Model KURMAZ, skor ÜRETMEZ. Etiket yalnızca "pozitif tanımı uygun mu" kontrol etiketidir; ciro, satış veya talep tahmini değildir.

Kaynaklar yalnızca Overture alanlarıdır: websites (yalnızca adres METNİ; site açılmaz, kazıma yok), brand.names.primary,
taxonomy.alternates, sources[].dataset. OpenStreetMap kullanılmaz. Kurallar models/yerlesim_ikinci_kaynak_kural.json dosyasından okunur
(Aşama 1'de dondurulur; Aşama 2'de değişmez).

Aşamalar (CLI):
  evren-ozet    Yalnızca alan doluluk oranları ve alternatif kategori değer sayımları (evren düzeyi). Örnek ÇEKMEZ, kural çıktısı HESAPLAMAZ.
  ornek-etiket  Aşama 2: kural dosyası git'te commit edilmiş ve değişmemiş olmalı (değilse hata verip durur). Protokoldeki seed'lerle 50'şer örnek
                çeker, 1. aşama etiketini (5.4a kural tablosu) verir, ikinci kaynağı 50 satırın TAMAMINA uygular; git dışı CSV'ler yazar.
  rapor         Aşama 2: models/yerlesim_ikinci_kaynak_<sehir>.json ve reports/model-faz5-yeniden-degerlendirme.md (adsız) ile git dışı
                reports/yerlesim-ikinci-kaynak-kontrol-<sehir>.md dosyalarını yazar; kural dosyalarının SHA-256 değerini önce/sonra karşılaştırır.
Kullanım: python tools/yerlesim_ikinci_kaynak.py <aşama> --sehir istanbul [--is-turu kafe_restoran|ticari_ofis|yazilim_ofisi|hepsi]

Birleştirme kuralı (protokol, sabit): karşı kanıt -> "uygun değil"; kanıt -> "uygun"; ikisi birlikte (aynı kaynakta ya da kaynaklar arası)
-> "şüpheli"; hiçbirinde bilgi yok -> 1. aşama etiketi. Her satırda etiketi belirleyen kaynak yazılır. "Kaynaklar" yalnızca varlık işaretidir."""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sehir as sh
import yerlesim_pozitif as yp
from poi_cek import normalize_isim

TURLER = ("kafe_restoran", "ticari_ofis", "yazilim_ofisi")
KAYNAKLAR = ("web", "marka", "alternatif")          # tür kanıtı verebilen kaynaklar ("kaynaklar" yalnızca varlık işareti)
DURUMLAR = ("kanit", "karsi", "ikisi", "yok")
KURAL_GORELI = pathlib.PurePosixPath("models/yerlesim_ikinci_kaynak_kural.json")
EN_KISA = {"kenar": 4, "icerir": 5}                 # kısa terimlerin başka sözcük içinde yanlış eşleşmesini önleyen alt sınırlar
ESLESME_TURLERI = ("tam", "kenar", "icerir")
KONTROL_MD = "reports/yerlesim-ikinci-kaynak-kontrol-{sehir}.md"
RAPOR_MD = "reports/model-faz5-yeniden-degerlendirme.md"
SEHIRSIZ_AD = {"kafe_restoran": "kafe-restoran", "ticari_ofis": "ticari ofis", "yazilim_ofisi": "yazılım ofisi"}
TR_ETIKET = {"uygun": "uygun", "şüpheli": "şüpheli", "uygun değil": "uygun değil"}


class IkinciKaynakHatasi(ValueError):
    """Kural dosyası, commit denetimi veya veri tutarsız."""


# ---------------------------------------------------------------- kural dosyası
def _norm_terim(t):
    return normalize_isim(t)


def _sozcuk_kumesi_dogrula(ad, k):
    if not isinstance(k, dict) or set(k) != set(ESLESME_TURLERI):
        raise IkinciKaynakHatasi(f"{ad}: tam/kenar/icerir anahtarları gerekli")
    gorulen = set()
    for tur in ESLESME_TURLERI:
        for w in k[tur]:
            if _norm_terim(w) != w or not w:
                raise IkinciKaynakHatasi(f"{ad}.{tur}: terim katlanmış (küçük harf, ASCII) biçimde değil: {w!r}")
            bitisik = w.replace(" ", "")
            if " " in w and tur != "icerir":
                raise IkinciKaynakHatasi(f"{ad}.{tur}: boşluklu terim yalnızca 'icerir' listesinde olabilir: {w!r}")
            if tur in EN_KISA and len(bitisik) < EN_KISA[tur]:
                raise IkinciKaynakHatasi(f"{ad}.{tur}: terim çok kısa ({len(bitisik)} < {EN_KISA[tur]}): {w!r}")
            if w in gorulen:
                raise IkinciKaynakHatasi(f"{ad}: terim birden çok listede: {w!r}")
            gorulen.add(w)
    return gorulen


def kural_yukle(yol):
    """Kural dosyasını okur ve doğrular (terim biçimi, kısa terim alt sınırları, çakışmalar, alternatif kategori tamlığı)."""
    k = json.loads(pathlib.Path(yol).read_text(encoding="utf-8"))
    for anahtar in ("protokol", "web", "marka", "alternatif_kategoriler", "kaynaklar"):
        if anahtar not in k:
            raise IkinciKaynakHatasi(f"kural dosyasında '{anahtar}' yok")
    for tur in TURLER:
        for ks in ("kanit", "karsi_kanit"):
            for t in ("web", "marka", "alternatif_kategoriler"):
                if tur not in k[t]["is_turu"] or ks not in k[t]["is_turu"][tur]:
                    raise IkinciKaynakHatasi(f"{t}.{tur}.{ks} yok")
        wk = _sozcuk_kumesi_dogrula(f"web.{tur}.kanit", k["web"]["is_turu"][tur]["kanit"])
        wr = _sozcuk_kumesi_dogrula(f"web.{tur}.karsi_kanit", k["web"]["is_turu"][tur]["karsi_kanit"])
        if wk & wr:
            raise IkinciKaynakHatasi(f"web.{tur}: kanıt ve karşı kanıt aynı terimi içeriyor: {sorted(wk & wr)}")
    # marka: gruplar ayrık; tür başına kanıt/karşı grupları kesişmez
    gruplar = k["marka"]["gruplar"]
    gorulen = {}
    for g, lis in gruplar.items():
        for m in lis:
            if _norm_terim(m) != m or not m:
                raise IkinciKaynakHatasi(f"marka.{g}: giriş katlanmış biçimde değil: {m!r}")
            if m in gorulen and gorulen[m] != g:
                raise IkinciKaynakHatasi(f"marka girişi iki grupta: {m!r}")
            gorulen[m] = g
    for tur in TURLER:
        mk, mr = k["marka"]["is_turu"][tur]["kanit"], k["marka"]["is_turu"][tur]["karsi_kanit"]
        for g in mk + mr:
            if g not in gruplar:
                raise IkinciKaynakHatasi(f"marka.{tur}: tanımsız grup {g!r}")
        if set(mk) & set(mr):
            raise IkinciKaynakHatasi(f"marka.{tur}: kanıt ve karşı kanıt grubu kesişiyor")
    # alternatif kategoriler: her iş türü için kanıt/karşı/nötr ayrık ve birleşimi bilinen değerler
    alt = k["alternatif_kategoriler"]
    bilinen = set(alt["bilinen_degerler"])
    for tur in TURLER:
        a = alt["is_turu"][tur]
        parcalar = [set(a["kanit"]), set(a["karsi_kanit"]), set(a.get("notr", []))]
        if sum(len(p) for p in parcalar) != len(set().union(*parcalar)):
            raise IkinciKaynakHatasi(f"alternatif_kategoriler.{tur}: kanıt/karşı/nötr kesişiyor")
        if set().union(*parcalar) != bilinen:
            raise IkinciKaynakHatasi(f"alternatif_kategoriler.{tur}: bilinen değerlerin tamamı sınıflı değil")
    # protokol sabitleri 5.4a sabitleriyle uyumlu olmalı
    p = k["protokol"]
    if p["esik_uygun"] != yp.ESIK_UYGUN or p["ornek_n"] != yp.ORNEK_N or p["uygun_goster_n"] != yp.UYGUN_GOSTER_N:
        raise IkinciKaynakHatasi("protokol eşik/örnek sayısı 5.4a sabitleriyle uyuşmuyor")
    for tur in TURLER:
        if tur not in p["seed_ornek"] or tur not in p["seed_uygun"] or tur not in p["pozitif_kume"]:
            raise IkinciKaynakHatasi(f"protokol.{tur}: seed veya pozitif küme yok")
    return k


# ---------------------------------------------------------------- yardımcılar
def _liste(x):
    if x is None:
        return []
    if isinstance(x, np.ndarray):
        return x.tolist()
    if isinstance(x, (list, tuple)):
        return list(x)
    if isinstance(x, str):
        return [x]
    return []


def sozcukler_eslesir(tokenlar, w, mod):
    """Tek terimin sözcük (token) listesinde eşleşip eşleşmediği. mod: tam | kenar | icerir (tanımlar modül başlığında)."""
    if " " in w:
        parca = w.split()
        n = len(parca)
        if any(tokenlar[i:i + n] == parca for i in range(len(tokenlar) - n + 1)):
            return True
        bitisik = "".join(parca)
        return any(bitisik in t for t in tokenlar)
    if mod == "tam":
        return w in tokenlar
    if mod == "kenar":
        return any(t.startswith(w) or t.endswith(w) for t in tokenlar)
    return any(w in t for t in tokenlar)


def sozcuk_bul(tokenlar, kume):
    """kume: {'tam': [...], 'kenar': [...], 'icerir': [...]} -> eşleşen terimlerin sıralı listesi."""
    return sorted({w for mod in ESLESME_TURLERI for w in kume[mod] if sozcukler_eslesir(tokenlar, w, mod)})


def durum_ver(kanit, karsi):
    return "ikisi" if (kanit and karsi) else ("kanit" if kanit else ("karsi" if karsi else "yok"))


# ---------------------------------------------------------------- web sitesi (yalnızca adres metni)
def web_ayristir(url, kural):
    """url metninden (host, tokenlar, genel_mi). Bozuk adreste (None, [], False); genel barındırıcıda (host, [], True)."""
    u = str(url).strip()
    if not u:
        return None, [], False
    ham = u if "://" in u else "http://" + u.lstrip("/")
    try:
        p = urlsplit(ham)
        host = (p.hostname or "").strip(".")
    except ValueError:
        return None, [], False
    host = re.sub(r"^www\d*\.", "", host)
    if not host:
        return None, [], False
    genel = {g for lis in kural["web"]["genel_barindirici"]["gruplar"].values() for g in lis}
    if any(host == g or host.endswith("." + g) for g in genel):
        return host, [], True
    etiketler = host.split(".")
    son_ek = set(kural["web"]["alan_adi_son_ekleri"])
    while len(etiketler) > 1 and etiketler[-1] in son_ek:
        etiketler.pop()
    tokenlar = normalize_isim(" ".join(etiketler)).split() + normalize_isim(unquote(p.path)).split()
    return host, tokenlar, False


def web_degerlendir(urls, tur, kural):
    """{'dolu', 'kullanilabilir', 'kanit': [...], 'karsi': [...], 'durum'}. Genel barındırıcı ve bozuk adres 'bilgi yok' (kullanılabilir değil)."""
    liste = [u for u in _liste(urls) if isinstance(u, str) and u.strip()]
    kanit, karsi, kullan = set(), set(), False
    for u in liste:
        host, tokenlar, genel = web_ayristir(u, kural)
        if host is None or genel:
            continue
        kullan = True
        kanit |= set(sozcuk_bul(tokenlar, kural["web"]["is_turu"][tur]["kanit"]))
        karsi |= set(sozcuk_bul(tokenlar, kural["web"]["is_turu"][tur]["karsi_kanit"]))
    return {"dolu": bool(liste), "kullanilabilir": kullan, "kanit": sorted(kanit), "karsi": sorted(karsi),
            "durum": durum_ver(kanit, karsi)}


# ---------------------------------------------------------------- marka
def marka_adi(brand):
    if isinstance(brand, dict):
        n = brand.get("names")
        if isinstance(n, dict) and isinstance(n.get("primary"), str):
            return n["primary"]
    return None


def _marka_grubu(norm, kural):
    for g, lis in kural["marka"]["gruplar"].items():
        if any(norm == m or norm.startswith(m + " ") for m in lis):
            return g
    return None


def marka_degerlendir(brand, tur, kural):
    """{'dolu', 'grup', 'durum'}. Listede olmayan marka ya da boş marka 'bilgi yok'."""
    ad = marka_adi(brand)
    norm = normalize_isim(ad) if ad else ""
    if not norm:
        return {"dolu": False, "grup": None, "durum": "yok"}
    g = _marka_grubu(norm, kural)
    kd = kural["marka"]["is_turu"][tur]
    return {"dolu": True, "grup": g, "durum": durum_ver(g in kd["kanit"], g in kd["karsi_kanit"])}


# ---------------------------------------------------------------- alternatif kategoriler
def alternatif_degerlendir(alternates, tur, kural):
    """{'dolu', 'kanit', 'karsi', 'siniflanmamis', 'durum'}. Bilinmeyen değer nötrdür ve 'siniflanmamis' sayılır."""
    a = kural["alternatif_kategoriler"]["is_turu"][tur]
    degerler = [d for d in _liste(alternates) if isinstance(d, str) and d.strip()]
    kanit = sorted({d for d in degerler if d in a["kanit"]})
    karsi = sorted({d for d in degerler if d in a["karsi_kanit"]})
    bilinmeyen = sorted({d for d in degerler if d not in set(kural["alternatif_kategoriler"]["bilinen_degerler"])})
    return {"dolu": bool(degerler), "kanit": kanit, "karsi": karsi, "siniflanmamis": bilinmeyen, "durum": durum_ver(kanit, karsi)}


# ---------------------------------------------------------------- kaynaklar (yalnızca varlık)
def kaynak_degerlendir(sources, kural):
    k = kural["kaynaklar"]
    kume = {x.get("dataset") for x in _liste(sources) if isinstance(x, dict) and x.get("dataset")}
    bag = sorted(kume & set(k["bagimsiz_veri_setleri"]))
    return {"dolu": bool(kume), "veri_setleri": sorted(kume), "bagimsiz": bag,
            "varlik_dogrulandi": len(bag) >= k["esik_varlik_dogrulandi"]}


# ---------------------------------------------------------------- birleştirme (protokol, sabit)
def birlestir(durumlar, birinci_etiket):
    """durumlar: {'web'|'marka'|'alternatif': kanit|karsi|ikisi|yok}. Döner (etiket, belirleyen, cakisma).
    karşı kanıt -> 'uygun değil'; kanıt -> 'uygun'; ikisi birlikte -> 'şüpheli'; hiçbirinde bilgi yok -> 1. aşama etiketi."""
    if birinci_etiket not in yp.ETIKETLER:
        raise IkinciKaynakHatasi(f"tanımsız 1. aşama etiketi: {birinci_etiket!r}")
    for ad, d in durumlar.items():
        if ad not in KAYNAKLAR or d not in DURUMLAR:
            raise IkinciKaynakHatasi(f"tanımsız kaynak/durum: {ad!r}={d!r}")
    kanit = [a for a in KAYNAKLAR if durumlar.get(a) in ("kanit", "ikisi")]
    karsi = [a for a in KAYNAKLAR if durumlar.get(a) in ("karsi", "ikisi")]
    belirleyen = [a for a in KAYNAKLAR if durumlar.get(a, "yok") != "yok"]
    if not belirleyen:
        return birinci_etiket, "birinci_asama", False
    ad = "+".join(belirleyen)
    if kanit and karsi:
        return "şüpheli", ad, True
    return ("uygun" if kanit else "uygun değil"), ad, False


def satir_degerlendir(tur, ad, kategori, guven, ham, birinci_kurallar, kural):
    """Bir kayıt için 1. aşama etiketi + üç kaynak + birleştirme. ham: websites, brand, alternates, sources."""
    kid, birinci, _ge = yp.kural_uygula(tur, ad, kategori, guven, birinci_kurallar)
    w = web_degerlendir(ham.get("websites"), tur, kural)
    m = marka_degerlendir(ham.get("brand"), tur, kural)
    a = alternatif_degerlendir(ham.get("alternates"), tur, kural)
    s = kaynak_degerlendir(ham.get("sources"), kural)
    # adı tekrar eden kanıt: web adresinde eşleşen kanıt sözcüklerinden en az biri işletme adında da (aynı eşleşme kuralıyla) geçiyor mu
    ad_tok = normalize_isim(ad).split() if isinstance(ad, str) else []
    ad_sozcuk = set(sozcuk_bul(ad_tok, kural["web"]["is_turu"][tur]["kanit"]))
    w["adda_tekrar"] = bool(set(w["kanit"]) & ad_sozcuk)
    durumlar = {"web": w["durum"], "marka": m["durum"], "alternatif": a["durum"]}
    son, belirleyen, cakisma = birlestir(durumlar, birinci)
    return {"birinci_kural": kid, "birinci_etiket": birinci, "web": w, "marka": m, "alternatif": a, "kaynak": s,
            "son_etiket": son, "belirleyen": belirleyen, "cakisma": cakisma,
            "tek_kaynak": {k: birlestir({k: durumlar[k]}, birinci)[0] for k in KAYNAKLAR},
            "web_marka": birlestir({"web": durumlar["web"], "marka": durumlar["marka"]}, birinci)[0]}


# ---------------------------------------------------------------- sayımlar
def _oran(a, n):
    return (a / n) if n else float("nan")


def doluluk(satirlar):
    """satirlar: satir_degerlendir çıktıları. Alan doluluk sayıları (kural SONUCU değil, yalnızca alanın dolu olup olmadığı;
    web için ek olarak genel barındırıcı/bozuk olmayan adres sayısı)."""
    n = len(satirlar)
    s = lambda f: int(sum(1 for r in satirlar if f(r)))
    d = {"n": n, "web_dolu": s(lambda r: r["web"]["dolu"]), "web_kullanilabilir": s(lambda r: r["web"]["kullanilabilir"]),
         "marka_dolu": s(lambda r: r["marka"]["dolu"]), "alternatif_dolu": s(lambda r: r["alternatif"]["dolu"]),
         "kaynak_dolu": s(lambda r: r["kaynak"]["dolu"]), "kaynak_bagimsiz_2": s(lambda r: r["kaynak"]["varlik_dogrulandi"])}
    for k in ("web_dolu", "web_kullanilabilir", "marka_dolu", "alternatif_dolu", "kaynak_dolu", "kaynak_bagimsiz_2"):
        d[k + "_oran"] = _oran(d[k], n)
    return d


def tek_kaynak_etkisi(birinci, tek):
    """1. aşama etiketiyle kaynağın TEK BAŞINA verdiği etiket karşılaştırması (iki yönde): {'degisen', 'uygun_artis', 'uygun_azalis', 'gecisler'}.
    uygun_artis = uygun olmayan -> uygun; uygun_azalis = uygun -> uygun olmayan."""
    gec = {}
    for b, t in zip(birinci, tek):
        if b != t:
            gec[f"{b} -> {t}"] = gec.get(f"{b} -> {t}", 0) + 1
    return {"degisen": int(sum(gec.values())),
            "uygun_artis": int(sum(1 for b, t in zip(birinci, tek) if b != "uygun" and t == "uygun")),
            "uygun_azalis": int(sum(1 for b, t in zip(birinci, tek) if b == "uygun" and t != "uygun")),
            "gecisler": dict(sorted(gec.items()))}


def tur_ozeti(rows, esik=yp.ESIK_UYGUN):
    """Bir iş türünün örnek satırlarından (tablo sütunları: birinci_etiket, son_etiket, belirleyen, tek_*, web_marka, kaynak_*)
    rapor sayıları. rows: DataFrame (50 satır)."""
    n = len(rows)
    birinci = yp.etiket_sayimi(list(rows["birinci_etiket"]))
    son = yp.etiket_sayimi(list(rows["son_etiket"]))
    wm = yp.etiket_sayimi(list(rows["web_marka_etiket"]))
    yok = rows["belirleyen"] == "birinci_asama"
    yok_suphe = int((yok & (rows["birinci_etiket"] == "şüpheli")).sum())
    yok_degil = int((yok & (rows["birinci_etiket"] == "uygun değil")).sum())
    yok_uygun = int((yok & (rows["birinci_etiket"] == "uygun")).sum())
    en_yuksek = son["uygun"] + yok_suphe + yok_degil          # "bilgi yok" satırların hepsi uygun çıksa
    karar = "devam" if son["uygun"] >= esik else "ertele"
    return {
        "n": n, "esik": esik,
        "birinci_asama": birinci, "ikinci_kaynak_sonrasi": son,
        "yalniz_web_marka": wm,
        "kaynak_etkisi": {k: tek_kaynak_etkisi(list(rows["birinci_etiket"]), list(rows[f"tek_{k}"])) for k in KAYNAKLAR},
        "belirleyen_sayim": {str(k): int(v) for k, v in rows["belirleyen"].value_counts().sort_index().items()},
        "cakisma_suphe": int(rows["cakisma"].sum()),
        "bilgi_yok": {"satir": int(yok.sum()), "birinci_uygun": yok_uygun, "birinci_suphe": yok_suphe, "birinci_uygun_degil": yok_degil},
        "elle_kontrol": {"en_yuksek_uygun": int(en_yuksek), "esik": esik, "degistirebilir": bool(en_yuksek >= esik),
                         "gereken_net_donusum": int(max(0, esik - son["uygun"])), "donusebilecek_satir": int(yok_suphe + yok_degil),
                         "gereken_oran": _oran(max(0, esik - son["uygun"]), yok_suphe + yok_degil),
                         "dusebilecek_uygun": yok_uygun, "sure_dakika": int(yok.sum()),
                         "not": "Elle kontrol yapılmaz; karar kullanıcıdadır. 'Değiştirebilir' yalnızca bilgi yok satırların hepsi uygun çıksaydı eşiğe ulaşılıp ulaşılamayacağını gösterir."},
        "karar": karar,
        "elle_kontrol_kurali": elle_kontrol_kurali(rows, esik),
        "varlik_dogrulandi": int(rows["varlik_dogrulandi"].sum()),
        "adi_tekrar_eden_kanit": adi_tekrar(rows),
    }


def elle_kontrol_kurali(rows, esik=yp.ESIK_UYGUN):
    """Karar 40 (kullanıcı, 2026-12-15). çözülmemiş satır = ikinci kaynakta 'bilgi yok' kalan satır (belirleyen == 'birinci_asama');
    çözülmüş satırlardaki uygun = çözülmüş satırlar arasında son etiketi 'uygun' olanlar; gereken uygun = esik - çözülmüş uygun;
    oran = gereken / çözülmemiş. oran <= 0,50 (tam yarı dahil) -> elle kontrol UYGULANIR (süre bildirilir, kullanıcı onaylamadan başlamaz);
    oran > 0,50 -> uygulanmaz, iş türü 'yalnızca endeks, yerleşim modeli yok'. Karşılaştırma tam sayıyla yapılır (gereken * 2 <= çözülmemiş).
    Bilgi amaçlı ikinci oran: gereken net dönüşüm / 1. aşamada uygun olmayan çözülmemiş satır (çözülmemiş uygunlar uygun kalırsa)."""
    yok = rows["belirleyen"] == "birinci_asama"
    cozulmemis = int(yok.sum())
    cozulmus_uygun = int(((~yok) & (rows["son_etiket"] == "uygun")).sum())
    gereken = int(esik - cozulmus_uygun)
    if gereken <= 0:
        sonuc, oran = "gerekmez", 0.0
    else:
        oran = (gereken / cozulmemis) if cozulmemis else None   # çözülmemiş satır yok: oran tanımsız, sonuç 'uygulanmaz'
        sonuc = "uygulanir" if (cozulmemis > 0 and gereken * 2 <= cozulmemis) else "uygulanmaz"
    donusebilecek = int((yok & (rows["birinci_etiket"] != "uygun")).sum())
    net = max(0, esik - int((rows["son_etiket"] == "uygun").sum()))
    return {"cozulmemis_satir": cozulmemis, "cozulmus_satirlarda_uygun": cozulmus_uygun, "gereken_uygun": gereken,
            "oran": oran, "sonuc": sonuc, "esik": esik,
            "sure_dakika": cozulmemis if sonuc == "uygulanir" else None,
            "bilgi_amacli": {"donusebilecek_satir": donusebilecek, "gereken_net_donusum": int(net),
                             "oran": (net / donusebilecek) if donusebilecek else (0.0 if net == 0 else None),
                             "not": "Yalnızca bilgi: çözülmemiş satırlar içindeki 'uygun' satırlar uygun kalır varsayımıyla, yalnızca 1. aşamada uygun olmayan çözülmemiş satırlar üzerinden oran. Karar bu orana göre verilmez."}}


def adi_tekrar(rows):
    """Kanıt YALNIZCA web adresinden geldiyse (belirleyen == 'web') ve eşleşen sözcük işletme adında da geçiyorsa 'adı tekrar eden kanıt'.
    web_kanitli_satir: web adresinde kanıt sözcüğü olan satırlar (belirleyen ne olursa olsun); bunların kaçında sözcük adda da geçiyor."""
    web_kanit = rows["web_kanit"].fillna("").astype(str) != ""
    adda = rows["web_kanit_adda"].astype(bool)
    yalniz = (rows["belirleyen"] == "web") & (rows["son_etiket"] == "uygun")
    return {"yalniz_web_uygun": int(yalniz.sum()), "yalniz_web_uygun_adda_tekrar": int((yalniz & adda).sum()),
            "yalniz_web_uygun_adda_yok": int((yalniz & ~adda).sum()),
            "web_kanitli_satir": int(web_kanit.sum()), "web_kanitli_adda_tekrar": int((web_kanit & adda).sum()),
            "not": "Adı tekrar eden kanıt, adın göstermediği bilgiyi getirmez; bağımsız kanıt sayılmaz."}


# ---------------------------------------------------------------- 1. aşama ad normalleştirmesi: bilinen hata (YALNIZCA RAPORLANIR)
def _katla_duzeltilmis(ad):
    """poi_cek.normalize_isim: Türkçe dışı aksanlı harfi de katlar (é -> e). 1. aşamadaki yp.ad_normallestir ise onu boşluğa çevirir."""
    return normalize_isim(ad) if isinstance(ad, str) else ""


class _DuzeltilmisNormallestirme:
    """Geçici olarak yp.ad_normallestir'i düzeltilmişiyle değiştirir (yalnızca 'ya olsaydı' hesabı için; kural tablosu ve kod dosyaları değişmez)."""
    def __enter__(self):
        self._eski = yp.ad_normallestir
        yp.ad_normallestir = _katla_duzeltilmis
        return self

    def __exit__(self, *a):
        yp.ad_normallestir = self._eski
        return False


def _birinci_iki_surum(tur, ad, kategori, guven, kurallar, marka_adda_yok=False, marka=None):
    """(mevcut etiket, mevcut kural, düzeltilmiş normalleştirmeyle etiket, kural)."""
    k0, e0, _ = yp.kural_uygula(tur, ad, kategori, guven, kurallar, marka_adda_yok, marka)
    with _DuzeltilmisNormallestirme():
        k1, e1, _ = yp.kural_uygula(tur, ad, kategori, guven, kurallar, marka_adda_yok, marka)
    return e0, k0, e1, k1


def aksan_evren(evren, birinci_kurallar):
    """Evren: adı 1. aşamada farklı katlanan kayıt sayısı ve bunlardan 1. aşama etiketi DEĞİŞENLER (geçişleriyle)."""
    out = {}
    for tur, df in evren.items():
        farkli, degisen, gecis = 0, 0, {}
        for r in df.itertuples():
            if not isinstance(r.ad, str) or yp.ad_normallestir(r.ad) == _katla_duzeltilmis(r.ad):
                continue
            farkli += 1
            g = None if pd.isna(r.guven) else float(r.guven)
            e0, _, e1, _ = _birinci_iki_surum(tur, r.ad, r.kategori, g, birinci_kurallar)
            if e0 != e1:
                degisen += 1
                gecis[f"{e0} -> {e1}"] = gecis.get(f"{e0} -> {e1}", 0) + 1
        out[tur] = {"evren": int(len(df)), "ad_farkli_katlanan": farkli, "etiketi_degisen": degisen, "gecisler": dict(sorted(gecis.items()))}
    return out


def aksan_ikinci_ornek(ornek, etiket, birinci_kurallar):
    """Bu işin 150 satırı: etiketi değişecek satırlar (no) ve ikinci kaynak sonrası 'uygun' sayısının ne olacağı (yalnızca bilgi)."""
    out = {}
    for tur in sorted(set(etiket["tur"])):
        o = ornek[ornek["tur"] == tur].reset_index(drop=True)
        e = etiket[etiket["tur"] == tur].reset_index(drop=True)
        degisen, yeni_son = [], list(e["son_etiket"])
        farkli = 0
        for i, r in enumerate(o.itertuples()):
            if isinstance(r.ad, str) and yp.ad_normallestir(r.ad) != _katla_duzeltilmis(r.ad):
                farkli += 1
            e0, _, e1, _ = _birinci_iki_surum(tur, r.ad, r.kategori, None if pd.isna(r.guven) else float(r.guven), birinci_kurallar)
            if e0 != e["birinci_etiket"][i]:
                raise IkinciKaynakHatasi(f"{tur} satır {r.no}: yeniden hesaplanan 1. aşama etiketi etiket dosyasıyla uyuşmuyor")
            if e0 != e1:
                durum = {k: e[f"{c}_durum"][i] for k, c in (("web", "web"), ("marka", "marka"), ("alternatif", "alternatif"))}
                yeni, _, _ = birlestir(durum, e1)
                degisen.append({"no": int(r.no), "birinci": f"{e0} -> {e1}", "son": f"{yeni_son[i]} -> {yeni}"})
                yeni_son[i] = yeni
        out[tur] = {"ornek_ad_farkli_katlanan": farkli, "etiketi_degisen_satir": degisen,
                    "karar40_cozulmus_uygun_simdi": int(sum(1 for x, b in zip(e["son_etiket"], e["belirleyen"]) if b != "birinci_asama" and x == "uygun")),
                    "karar40_cozulmus_uygun_duzeltilmis_olsaydi": int(sum(1 for x, b in zip(yeni_son, e["belirleyen"]) if b != "birinci_asama" and x == "uygun")),
                    "son_uygun_simdi": int(sum(1 for x in e["son_etiket"] if x == "uygun")),
                    "son_uygun_duzeltilmis_olsaydi": int(sum(1 for x in yeni_son if x == "uygun"))}
    return out


def aksan_54a(kok, sehir, birinci_kurallar):
    """5.4a'nın mevcut örnekleri (tanım 1: dört iş türü; tanım 2: ticari ofis ve yazılım ofisi): aynı hata kaç satırın etiketini etkilerdi.
    Dosyalar OKUNUR, DEĞİŞTİRİLMEZ. Son etiket kontrol kararı katmanıyla (varsa) yeniden hesaplanır; 'uygun' sayısı önce/sonra yazılır."""
    kok = pathlib.Path(kok)
    out = {}
    dosyalar = {"tanim1": ("yerlesim_pozitif_ornek_{s}.csv", "yerlesim_pozitif_etiket_{s}.csv", True),
                "tanim2": ("yerlesim_pozitif_ornek_tanim2_{s}.csv", "yerlesim_pozitif_etiket_tanim2_{s}.csv", False)}
    kontrol_yol = kok / "models" / f"yerlesim_pozitif_kontrol_karari_{sehir}.json"
    for ad, (oy, ey, kontrol_var) in dosyalar.items():
        oyol, eyol = kok / "models" / oy.format(s=sehir), kok / "models" / ey.format(s=sehir)
        if not (oyol.exists() and eyol.exists()):
            out[ad] = None
            continue
        o, e = pd.read_csv(oyol), pd.read_csv(eyol)
        yeni = []
        for r in o.itertuples():
            yok = bool(r.marka_adda_yok) if hasattr(r, "marka_adda_yok") else False
            marka = r.marka if isinstance(getattr(r, "marka", None), str) else None
            e0, k0, e1, k1 = _birinci_iki_surum(r.tur, r.ad, r.kategori, None if pd.isna(r.guven) else float(r.guven),
                                                birinci_kurallar, yok, marka)
            yeni.append({"tur": r.tur, "no": int(r.no), "e0": e0, "k0": k0, "e1": e1, "k1": k1})
        yeni = pd.DataFrame(yeni)
        m = e.merge(yeni, on=["tur", "no"])
        if len(m) != len(e) or (m["etiket"] != m["e0"]).any():
            raise IkinciKaynakHatasi(f"5.4a {ad}: yeniden hesaplanan etiket dosyadaki ajan etiketiyle uyuşmuyor")
        sonuc = {}
        for tur in sorted(set(m["tur"])):
            t = m[m["tur"] == tur]
            d = t[t["e0"] != t["e1"]]
            if kontrol_var and kontrol_yol.exists():
                kk = yp.kontrol_karari_yukle(kontrol_yol)
                try:
                    a = yp.kontrol_katmani_uygula(pd.DataFrame({"tur": t["tur"], "no": t["no"], "etiket": t["e0"], "kural": t["k0"]}), kk)["son_etiket"]
                    b = yp.kontrol_katmani_uygula(pd.DataFrame({"tur": t["tur"], "no": t["no"], "etiket": t["e1"], "kural": t["k1"]}), kk)["son_etiket"]
                    not_ = None
                except yp.PozitifHatasi as ex:
                    a, b, not_ = t["e0"], t["e1"], f"kontrol katmanı yeni kural kimlikleriyle uyuşmadı ({ex}); ajan etiketi sayıldı"
            else:
                a, b, not_ = t["e0"], t["e1"], None
            sonuc[tur] = {"etiketi_degisen_satir": [{"no": int(r.no), "gecis": f"{r.e0} -> {r.e1}"} for r in d.itertuples()],
                          "uygun_simdi": int((a == "uygun").sum()), "uygun_duzeltilmis_olsaydi": int((b == "uygun").sum()),
                          "esik_kosulu_degisir": bool(((a == "uygun").sum() >= yp.ESIK_UYGUN) != ((b == "uygun").sum() >= yp.ESIK_UYGUN)),
                          "not": not_}
        out[ad] = sonuc
    return out


# ---------------------------------------------------------------- önceki örneklerle örtüşme (her önceki örnekle ayrı ayrı)
ONCEKI_ORNEKLER = {
    "kafe_restoran": [("5.4a örneği (tanım 1, seed 20261210)", "yerlesim_pozitif_ornek_{s}.csv")],
    "ticari_ofis": [("5.4a tanım 1 örneği (seed 20261210)", "yerlesim_pozitif_ornek_{s}.csv"),
                    ("5.4a tanım 2 örneği (seed 20261212)", "yerlesim_pozitif_ornek_tanim2_{s}.csv")],
    "yazilim_ofisi": [("5.4a tanım 1 örneği (seed 20261210)", "yerlesim_pozitif_ornek_{s}.csv"),
                      ("5.4a tanım 2 örneği (seed 20261212)", "yerlesim_pozitif_ornek_tanim2_{s}.csv")],
}


def ortusme_hepsi(sehir, kok, tur, ids):
    sonuc = []
    for ad, dosya in ONCEKI_ORNEKLER[tur]:
        yol = pathlib.Path(kok) / "models" / dosya.format(s=sehir)
        if not yol.exists():
            sonuc.append({"ornek": ad, "onceki_ornek": None, "ortusen": None})
            continue
        e = pd.read_csv(yol, usecols=["tur", "id"])
        eski = set(e.loc[e["tur"] == tur, "id"].astype(str))
        sonuc.append({"ornek": ad, "onceki_ornek": len(eski), "ortusen": int(sum(1 for i in ids if str(i) in eski))})
    return sonuc


# ---------------------------------------------------------------- sınırlılık: dondurulmuş genel listede olmayan dizin sitesi kanıtı
# Değerlendirici (Tur 1) tarafından belirlenen satırlar (iş türü -> örnek satır no). Etiket DEĞİŞMEZ; yalnızca "sayılmasaydı" hesabı yapılır.
# Şehir anahtarlıdır: listede olmayan şehirde hiçbir satır dizin sitesi diye raporlanmaz. Satırlar değerlendirici tarafından ELLE belirlendi (otomatik tespit değildir).
DIZIN_SITESI_SATIRLARI = {"istanbul": {"kafe_restoran": [44]}}


def dizin_sitesi_duyarliligi(etiket, sehir):
    out = {}
    for tur, nolar in DIZIN_SITESI_SATIRLARI.get(sehir, {}).items():
        if tur not in set(etiket["tur"]):
            continue
        e = etiket[etiket["tur"] == tur].reset_index(drop=True)
        yeni = list(e["son_etiket"])
        for no in nolar:
            i = int(e.index[e["no"] == no][0])
            durum = {"web": "yok", "marka": e["marka_durum"][i], "alternatif": e["alternatif_durum"][i]}
            yeni[i] = birlestir(durum, e["birinci_etiket"][i])[0]
        out[tur] = {"satirlar": nolar, "belirleyen": "değerlendirici (Tur 1), elle; otomatik tespit değil",
                    "uygun_simdi": int((e["son_etiket"] == "uygun").sum()), "uygun_sayilmasaydi": int(sum(1 for x in yeni if x == "uygun"))}
    return out


def karar_metni(karar, esik=yp.ESIK_UYGUN, n=yp.ORNEK_N):
    if karar == "devam":
        return (f"son etiketle en az {esik}/{n} 'uygun': protokol gereği 5.4b bu iş türü için aynı kodla ve aynı sabitlerle çalıştırılmak üzere "
                "ÖNERİLİR; kurulup kurulmayacağına kullanıcı karar verir")
    if karar == "ertele":
        return (f"son etiketle {esik}/{n} altı: iş türü 'yalnızca endeks, yerleşim modeli yok' olarak kalır; Faz 5'te yeniden deneme yapılmaz")
    raise IkinciKaynakHatasi(f"tanımsız karar {karar!r}")


# ---------------------------------------------------------------- git denetimi (Aşama 2 kapısı)
def _git(kok, *args):
    try:
        return subprocess.run(["git", *args], cwd=str(kok), capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError as e:
        raise IkinciKaynakHatasi("git bulunamadı; kural dosyasının commit durumu denetlenemedi") from e


def sha256(yol):
    return hashlib.sha256(pathlib.Path(yol).read_bytes()).hexdigest()


def commit_denetle(kok, goreli_yollar):
    """Her dosya git'te İZLENİYOR ve HEAD ile AYNI (indekste ve çalışma ağacında değişiklik yok) olmalı; değilse hata verip durur.
    Döner {yol: {'sha256', 'commit'}}."""
    kok = pathlib.Path(kok)
    sonuc = {}
    for g in goreli_yollar:
        g = str(g)
        r = _git(kok, "ls-files", "--error-unmatch", "--", g)
        if r.returncode != 0:
            raise IkinciKaynakHatasi(f"{g}: git'te izlenmiyor ya da git deposu yok; Aşama 2 durduruldu (kural dosyası önce commit edilmeli)")
        r = _git(kok, "status", "--porcelain", "--", g)
        if r.returncode != 0 or r.stdout.strip():
            raise IkinciKaynakHatasi(f"{g}: commit edilmemiş değişiklik var; Aşama 2 durduruldu")
        r = _git(kok, "log", "-1", "--format=%H", "--", g)
        if r.returncode != 0 or not r.stdout.strip():
            raise IkinciKaynakHatasi(f"{g}: commit geçmişi okunamadı; Aşama 2 durduruldu")
        sonuc[g] = {"sha256": sha256(kok / g), "commit": r.stdout.strip()[:12]}
    return sonuc


def _kural_yollari(sehir):
    return [str(KURAL_GORELI), f"models/yerlesim_pozitif_kural_{sehir}.json"]


# ---------------------------------------------------------------- evren ve örnek (veri girişi)
def evren_yukle(sehir, kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM):
    """5.4a ile aynı evren: {tür: DataFrame[id, ad, kategori, guven, websites, brand, alternates, sources]} (aday hücrede, kalıcı kapalı olmayan
    pozitif POI; ticari ofis ve yazılım ofisi tanım 2, kafe-restoran 5.4a kümesi). Örnek ÇEKMEZ."""
    import yerlesim_pozitif_calistir as yc
    kok = pathlib.Path(kok) if kok else sh.KOK
    prof = kok / "models" / "profiller"
    sh.girdi_denetle(sh.h3_tablo(sehir, kok), sh.places_parquet(sehir, surum, kok), sh.marketler_parquet(sehir, surum, kok),
                     sh.ozellik("kategori_10dk", sehir, kok), prof)
    t, pl, mk = yc.yukle(kok, sehir, surum)
    pozitif = yp.tanim2_kumeleri(yp.pozitif_kumeler(prof))
    tablo = yc.pozitif_tablolari(pl, mk, pozitif)
    hucreler = t["h3"].to_numpy()
    adaylar = set(hucreler[t["aday_f5"].to_numpy(dtype=bool)])
    ham = pd.read_parquet(sh.places_parquet(sehir, surum, kok), columns=["id", "websites", "brand", "taxonomy", "sources"])
    ham = ham.drop_duplicates("id").set_index("id")
    ham["alternates"] = [(x or {}).get("alternates") if isinstance(x, dict) else None for x in ham["taxonomy"]]
    out = {}
    for tur in TURLER:
        d = tablo[tur].copy()
        d["h3"] = yp.poi_hucresi(d["lat"], d["lng"])
        d = d[d["h3"].isin(adaylar)].reset_index(drop=True)
        r = ham.reindex(d["id"])
        out[tur] = pd.DataFrame({"id": d["id"].astype(str).to_numpy(), "ad": d["ad"].to_numpy(), "kategori": d["kategori"].to_numpy(),
                                 "guven": d["guven"].to_numpy(), "websites": r["websites"].to_numpy(), "brand": r["brand"].to_numpy(),
                                 "alternates": r["alternates"].to_numpy(), "sources": r["sources"].to_numpy()})
    return out


def _satirlar(df, tur, birinci_kurallar, kural):
    return [satir_degerlendir(tur, r.ad, r.kategori, (None if pd.isna(r.guven) else float(r.guven)),
                              {"websites": r.websites, "brand": r.brand, "alternates": r.alternates, "sources": r.sources},
                              birinci_kurallar, kural) for r in df.itertuples()]


def evren_ozeti(evren, kural, birinci_kurallar):
    """Evren düzeyi: yalnızca alan doluluk oranları ve alternatif kategori değer sayımları. Kural SONUCU (etiket değişimi) hesaplanmaz."""
    out = {}
    for tur, df in evren.items():
        rows = []
        for r in df.itertuples():
            ham = {"websites": r.websites, "brand": r.brand, "alternates": r.alternates, "sources": r.sources}
            rows.append({"web": web_degerlendir(ham["websites"], tur, kural), "marka": marka_degerlendir(ham["brand"], tur, kural),
                         "alternatif": alternatif_degerlendir(ham["alternates"], tur, kural), "kaynak": kaynak_degerlendir(ham["sources"], kural)})
        d = doluluk(rows)
        sayim = {}
        for a in df["alternates"]:
            for v in set(_liste(a)):
                sayim[v] = sayim.get(v, 0) + 1
        d["alternatif_deger_sayimi"] = dict(sorted(sayim.items()))
        d["alternatif_siniflanmamis"] = sorted(v for v in sayim if v not in set(kural["alternatif_kategoriler"]["bilinen_degerler"]))
        out[tur] = d
    return out


def _tur_sec(is_turu):
    if is_turu in (None, "hepsi"):
        return list(TURLER)
    if is_turu not in TURLER:
        raise IkinciKaynakHatasi(f"bilinmeyen iş türü: {is_turu!r}")
    return [is_turu]


def _join(x, ayrac=" | "):
    return ayrac.join(str(v) for v in _liste(x))


def etiket_satiri(tur, no, kimlik, df_satir, s):
    return {"tur": tur, "no": no, "id": kimlik, "birinci_kural": s["birinci_kural"], "birinci_etiket": s["birinci_etiket"],
            "web_dolu": s["web"]["dolu"], "web_kullanilabilir": s["web"]["kullanilabilir"], "web_durum": s["web"]["durum"],
            "web_kanit": ";".join(s["web"]["kanit"]), "web_kanit_adda": s["web"]["adda_tekrar"], "web_karsi": ";".join(s["web"]["karsi"]),
            "marka_dolu": s["marka"]["dolu"], "marka_grup": s["marka"]["grup"] or "", "marka_durum": s["marka"]["durum"],
            "alternatif_dolu": s["alternatif"]["dolu"], "alternatif_durum": s["alternatif"]["durum"],
            "alternatif_kanit": ";".join(s["alternatif"]["kanit"]), "alternatif_karsi": ";".join(s["alternatif"]["karsi"]),
            "alternatif_siniflanmamis": ";".join(s["alternatif"]["siniflanmamis"]),
            "kaynak_dolu": s["kaynak"]["dolu"], "veri_setleri": ";".join(s["kaynak"]["veri_setleri"]),
            "varlik_dogrulandi": s["kaynak"]["varlik_dogrulandi"],
            "tek_web": s["tek_kaynak"]["web"], "tek_marka": s["tek_kaynak"]["marka"], "tek_alternatif": s["tek_kaynak"]["alternatif"],
            "web_marka_etiket": s["web_marka"], "son_etiket": s["son_etiket"], "belirleyen": s["belirleyen"], "cakisma": s["cakisma"]}


def ornek_etiket(sehir, is_turu="hepsi", kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, evren_fn=None):
    """Aşama 2, adım 1. Kural dosyaları git'te commit edilmiş ve değişmemiş değilse HATA verir (hiçbir şey yazılmaz, evren yüklenmez).
    Sonra protokol seed'leriyle örnek çeker, 1. aşama etiketini verir ve ikinci kaynağı 50 satırın tamamına uygular.
    Yazar (git dışı): models/yerlesim_ikinci_kaynak_ornek_<sehir>.csv, models/yerlesim_ikinci_kaynak_etiket_<sehir>.csv; ayrıca
    models/yerlesim_ikinci_kaynak_<sehir>.json içindeki meta.sha256_once. evren_fn: test için evren sağlayıcı."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    turler = _tur_sec(is_turu)
    gorelis = _kural_yollari(sehir)
    ozet = commit_denetle(kok, gorelis)                       # değilse hata; evren yüklenmeden durur
    kural = kural_yukle(kok / gorelis[0])
    birinci = yp.kural_yukle(kok / gorelis[1])
    ham_yol = kok / "models" / f"yerlesim_ikinci_kaynak_{sehir}.json"
    onceki = json.loads(ham_yol.read_text(encoding="utf-8")) if ham_yol.exists() else {}
    once = (onceki.get("meta") or {}).get("sha256_once")
    simdi = {g: v["sha256"] for g, v in ozet.items()}
    if once and once != simdi:
        raise IkinciKaynakHatasi("kural dosyalarının SHA-256 değeri önceki çalıştırmadakiyle farklı; Aşama 2 durduruldu")
    evren = (evren_fn or (lambda: evren_yukle(sehir, kok, surum)))()
    p = kural["protokol"]
    ornek_s, etiket_s = [], []
    for tur in turler:
        df = evren[tur].drop_duplicates("id").set_index("id", drop=False)
        sec = yp.ornek_sec(df["id"], p["ornek_n"], p["seed_ornek"][tur])
        sub = df.loc[sec]
        sat = _satirlar(sub, tur, birinci, kural)
        for no, (r, s) in enumerate(zip(sub.itertuples(), sat), 1):
            ornek_s.append({"tur": tur, "no": no, "id": r.id, "ad": r.ad, "kategori": r.kategori,
                            "guven": round(float(r.guven), 3) if not pd.isna(r.guven) else "", "websites": _join(r.websites),
                            "marka": marka_adi(r.brand) or "", "alternatifler": _join(r.alternates, ";"),
                            "veri_setleri": ";".join(s["kaynak"]["veri_setleri"])})
            etiket_s.append(etiket_satiri(tur, no, r.id, r, s))

    def birlestir_csv(yol, yeni):
        yeni = pd.DataFrame(yeni)
        if yol.exists():
            eski = pd.read_csv(yol)
            yeni = pd.concat([eski[~eski["tur"].isin(turler)], yeni], ignore_index=True)
        yeni["_s"] = yeni["tur"].map({t: i for i, t in enumerate(TURLER)})
        yeni = yeni.sort_values(["_s", "no"]).drop(columns="_s")
        yeni.to_csv(yol, index=False, encoding="utf-8")
    birlestir_csv(kok / "models" / f"yerlesim_ikinci_kaynak_ornek_{sehir}.csv", ornek_s)
    birlestir_csv(kok / "models" / f"yerlesim_ikinci_kaynak_etiket_{sehir}.csv", etiket_s)
    onceki.setdefault("meta", {})["sha256_once"] = simdi
    onceki["meta"]["kural_commit"] = {g: v["commit"] for g, v in ozet.items()}
    ham_yol.write_text(json.dumps(onceki, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return pd.DataFrame(etiket_s)


# ---------------------------------------------------------------- rapor
def _ortusme(sehir, kok, tur, ids):
    """Önceki 5.4a örneğiyle (yalnızca kimlikler) örtüşen kayıt sayısı. Kafe: 5.4a örneği; ofis ve yazılım: tanım 2 örneği."""
    ad = f"yerlesim_pozitif_ornek_{sehir}.csv" if tur == "kafe_restoran" else f"yerlesim_pozitif_ornek_tanim2_{sehir}.csv"
    yol = pathlib.Path(kok) / "models" / ad
    if not yol.exists():
        return {"onceki_ornek": None, "ortusen": None, "not": "önceki örnek dosyası yok"}
    e = pd.read_csv(yol, usecols=["tur", "id"])
    eski = set(e.loc[e["tur"] == tur, "id"].astype(str))
    return {"onceki_ornek": len(eski), "ortusen": int(sum(1 for i in ids if str(i) in eski))}


def rapor_hazirla(sehir, is_turu="hepsi", kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, evren_fn=None):
    """Aşama 2, adım 2. Etiket CSV'sinden tür sayılarını, evren doluluğunu ve (önce/sonra) SHA-256 denetimini birleştirir;
    models/yerlesim_ikinci_kaynak_<sehir>.json yazar (adsız) ve JSON'u döndürür."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    turler = _tur_sec(is_turu)
    gorelis = _kural_yollari(sehir)
    ozet = commit_denetle(kok, gorelis)
    kural = kural_yukle(kok / gorelis[0])
    birinci = yp.kural_yukle(kok / gorelis[1])
    ham_yol = kok / "models" / f"yerlesim_ikinci_kaynak_{sehir}.json"
    cikti = json.loads(ham_yol.read_text(encoding="utf-8")) if ham_yol.exists() else {}
    once = (cikti.get("meta") or {}).get("sha256_once")
    sonra = {g: v["sha256"] for g, v in ozet.items()}
    if not once:
        raise IkinciKaynakHatasi("meta.sha256_once yok: önce 'ornek-etiket' aşaması çalıştırılmalı")
    if once != sonra:
        raise IkinciKaynakHatasi("kural dosyası/tablosu 'önce' ile 'sonra' arasında DEĞİŞMİŞ (SHA-256 farklı); rapor yazılmadı")
    et = pd.read_csv(kok / "models" / f"yerlesim_ikinci_kaynak_etiket_{sehir}.csv")
    for c in ("web_dolu", "web_kullanilabilir", "marka_dolu", "alternatif_dolu", "kaynak_dolu", "varlik_dogrulandi", "cakisma"):
        et[c] = et[c].astype(bool)
    evren = (evren_fn or (lambda: evren_yukle(sehir, kok, surum)))()
    evren_ozet = evren_ozeti({t: evren[t] for t in turler}, kural, birinci)
    p = kural["protokol"]
    cikti["meta"] = {**cikti.get("meta", {}), "sehir": sehir, "overture_surum": surum, "sha256_sonra": sonra, "kural_degismedi": True,
                     "esik_uygun": p["esik_uygun"], "ornek_n": p["ornek_n"], "seed_ornek": p["seed_ornek"], "seed_uygun": p["seed_uygun"],
                     "pozitif_kume": p["pozitif_kume"], "birlestirme": p["birlestirme"],
                     "yonetici_incelemesi": kural.get("yonetici_incelemesi"),
                     "uyari": "Vekil etiket kontrolü; ciro, satış veya talep tahmini değildir. Elle kontrol yapılmadı; karar kullanıcıdadır."}
    cikti.setdefault("tur", {})
    for tur in turler:
        rows = et[et["tur"] == tur].reset_index(drop=True)
        if len(rows) != p["ornek_n"]:
            raise IkinciKaynakHatasi(f"{tur}: etiket dosyasında {len(rows)} satır var, {p['ornek_n']} olmalı")
        ozet_tur = tur_ozeti(rows, p["esik_uygun"])
        ozet_tur["alan_doluluk_ornek"] = doluluk_csv(rows)
        ozet_tur["alan_doluluk_evren"] = evren_ozet[tur]
        ozet_tur["ortusme"] = _ortusme(sehir, kok, tur, rows["id"])
        ozet_tur["ortusme_tum_onceki_ornekler"] = ortusme_hepsi(sehir, kok, tur, rows["id"])
        ozet_tur["karar_metni"] = karar_metni(ozet_tur["karar"], p["esik_uygun"], p["ornek_n"])
        cikti["tur"][tur] = ozet_tur
    ornek = pd.read_csv(kok / "models" / f"yerlesim_ikinci_kaynak_ornek_{sehir}.csv")
    cikti["aksan_hatasi"] = {
        "aciklama": "1. aşama ad normalleştirmesi (yerlesim_pozitif.ad_normallestir) Türkçe dışı aksanlı harfleri (ör. é) harfe katlamıyor, boşluğa çeviriyor; "
                    "aksanlı yazılan bir sözcük (ör. 'café') kural kalıbıyla eşleşmiyor. Düzeltilmedi, etiket ve kural değişmedi; yalnızca 'düzeltilmiş olsaydı' hesabı raporlanır.",
        "evren": aksan_evren({t: evren[t] for t in turler}, birinci),
        "bu_is_ornek": aksan_ikinci_ornek(ornek[ornek["tur"].isin(turler)], et[et["tur"].isin(turler)], birinci),
        "ornek_54a": aksan_54a(kok, sehir, birinci)}
    cikti["dizin_sitesi_sinirliligi"] = dizin_sitesi_duyarliligi(et[et["tur"].isin(turler)], sehir)
    ham_yol.write_text(json.dumps(cikti, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return cikti


def doluluk_csv(rows):
    n = len(rows)
    d = {"n": n}
    for k, c in (("web_dolu", "web_dolu"), ("web_kullanilabilir", "web_kullanilabilir"), ("marka_dolu", "marka_dolu"),
                 ("alternatif_dolu", "alternatif_dolu"), ("kaynak_dolu", "kaynak_dolu"), ("kaynak_bagimsiz_2", "varlik_dogrulandi")):
        d[k] = int(rows[c].sum())
        d[k + "_oran"] = _oran(d[k], n)
    return d


def _p(x):
    return "yok" if x is None or (isinstance(x, float) and np.isnan(x)) else f"%{100 * x:.1f}".replace(".", ",")


def _tek_kaynak_cumlesi(T):
    """Ticari ofis ve yazılım ofisi için 'fiilen tek kaynak web adresi'; kafe-restoranda marka alanının katkısı ayrıca belirtilir (sayılar T'den)."""
    parca = []
    dar = [t for t in ("ticari_ofis", "yazilim_ofisi") if t in T]
    if dar:
        parca.append("Ticari ofis ve yazılım ofisinde fiilen tek kaynak web adresidir ve çoğu kez işletme adını tekrarlar (marka alanı evrende "
                     + ", ".join(f"{SEHIRSIZ_AD[t]} {_p(T[t]['alan_doluluk_evren']['marka_dolu_oran'])}" for t in dar) + " dolu; alternatif kategori alanı boştur).")
    if "kafe_restoran" in T:
        k = T["kafe_restoran"]
        parca.append(f"Kafe-restoranda marka alanı da katkı verir (evrende {_p(k['alan_doluluk_evren']['marka_dolu_oran'])} dolu; örnekte etiketi tek başına değiştiren satır: "
                     f"web {k['kaynak_etkisi']['web']['degisen']}, marka {k['kaynak_etkisi']['marka']['degisen']}, alternatif kategori {k['kaynak_etkisi']['alternatif']['degisen']}); "
                     "yine de kanıtın çoğu adın zaten gösterdiği bilgidir.")
    return " ".join(parca)


def rapor_metni(cikti):
    """reports/model-faz5-yeniden-degerlendirme.md: adsız, web adresi yok; her sayı JSON'dan."""
    m, T = cikti["meta"], cikti["tur"]
    L = ["# Faz 5 — İkinci kaynak (Overture alanları) yeniden değerlendirme raporu", "",
         "Durum: Aşama 2 çıktısı (kod çıktısı; elle düzenlenmez). Kapı kararı ve elle kontrol kullanıcıdadır. Kesin sonuç değildir; "
         "bu bir pozitif tanımı kalite kontrolüdür, bağımsız insan doğrulaması değildir. Ciro, satış veya talep tahmini içermez.", "",
         f"Şehir: {m['sehir']}; Overture sürümü {m['overture_surum']}; eşik en az {m['esik_uygun']}/{m['ornek_n']} 'uygun'. Kural dosyası ve 5.4a kural tablosu "
         "önce/sonra SHA-256 ile karşılaştırıldı ve değişmedi.", "",
         f"Birleştirme kuralı (sabit): {m['birlestirme']}", "",
         "## Kuralların dondurulması", "",
         "Kurallar (`models/yerlesim_ikinci_kaynak_kural.json`) yeni 50'lik örnekler çekilmeden ÖNCE yazıldı, yönetici tarafından incelenip commit edildi ve donduruldu. "
         "Kural dosyasının son commit kimliği: " + ", ".join(f"`{v}`" for g, v in m.get("kural_commit", {}).items() if "ikinci_kaynak" in g) + ". "
         "5.4a kural tablosu değiştirilmedi (son commit: " + ", ".join(f"`{v}`" for g, v in m.get("kural_commit", {}).items() if "pozitif_kural" in g) + "). "
         "Kural dosyası, kural tablosu, seed, tanım ve eşik Aşama 2 boyunca değişmedi (SHA-256 önce = sonra). Kuralda hata görülürse düzeltilmez, raporlanır.", ""] + (
         ["Yönetici düzeltmeleri (örnekten önce):"] + [f"- {x}" for x in (m.get("yonetici_incelemesi") or {}).get("duzeltmeler", [])] + [""]
         + ["Sınır aşımı beyanı (Aşama 1): " + (m.get("yonetici_incelemesi") or {}).get("sinir_asimi", "yok"), ""]) + [
         "## Bağımsızlık sınırı", "",
         "Alternatif kategoriler aynı Overture sınıflandırmasından gelir; web adresi çoğu kez işletme adını tekrarlar. Bunlar bağımsız kanıt değildir; "
         "ikinci kaynak yalnızca adın göstermediği bilgiyi aynı veri kümesinin başka alanlarından okur. Bu evrende her kayıt tek bir kaynak veri setinden gelir "
         "(en az iki bağımsız veri setinde geçen kayıt: " + ", ".join(f"{SEHIRSIZ_AD[t]} {T[t]['alan_doluluk_evren']['kaynak_bagimsiz_2']}" for t in T) + "); alternatif kategori alanı "
         "evrende " + ", ".join(f"{SEHIRSIZ_AD[t]} {T[t]['alan_doluluk_evren']['alternatif_dolu']}/{T[t]['alan_doluluk_evren']['n']}" for t in T) + " kayıtta dolu. " + _tek_kaynak_cumlesi(T) + " Kaynak veri seti alanı yalnızca varlık "
         "işaretidir ve etiketi değiştirmez. Aşağıda yalnızca web + marka ile (alternatif kategori olmadan) çıkan sayı bilgi amaçlıdır; karara girmez.", ""]
    for tur, t in T.items():
        ad = SEHIRSIZ_AD[tur]
        b, s, wm = t["birinci_asama"], t["ikinci_kaynak_sonrasi"], t["yalniz_web_marka"]
        L += [f"## {ad[0].upper() + ad[1:]}", "",
              f"- 1. aşama: uygun {b['uygun']}, şüpheli {b['şüpheli']}, uygun değil {b['uygun değil']} (50 satır).",
              f"- İkinci kaynaktan sonra (karara girer): uygun {s['uygun']}, şüpheli {s['şüpheli']}, uygun değil {s['uygun değil']}.",
              f"- Yalnızca web + marka (bilgi amaçlı, karara girmez): uygun {wm['uygun']}, şüpheli {wm['şüpheli']}, uygun değil {wm['uygun değil']}.",
              f"- Aynı kayıtta kanıt ve karşı kanıt (şüpheli): {t['cakisma_suphe']}.",
              "- Önceki örneklerle örtüşen kayıt (önceki örnekler karar için kullanılmadı; sayı = örtüşen / önceki örnekteki kayıt): " + "; ".join(
                  f"{x['ornek']}: {x['ortusen']} / {x['onceki_ornek']}" for x in t["ortusme_tum_onceki_ornekler"]) + ".",
              f"- Kanıt yalnızca web adresinden geldi ve 'uygun' verdi: {t['adi_tekrar_eden_kanit']['yalniz_web_uygun']} satır; bunların "
              f"{t['adi_tekrar_eden_kanit']['yalniz_web_uygun_adda_tekrar']} tanesinde eşleşen sözcük işletme adında da geçiyor (adı tekrar eden kanıt), "
              f"{t['adi_tekrar_eden_kanit']['yalniz_web_uygun_adda_yok']} tanesinde geçmiyor. Web adresinde kanıt sözcüğü olan {t['adi_tekrar_eden_kanit']['web_kanitli_satir']} satırın "
              f"{t['adi_tekrar_eden_kanit']['web_kanitli_adda_tekrar']} tanesinde sözcük adda da geçiyor.",
              f"- Varlık doğrulandı (en az iki bağımsız veri seti): {t['varlik_dogrulandi']} / 50.", "",
              "| Kaynak (tek başına, 1. aşamaya göre) | Değişen satır | Uygun olmayan -> uygun | Uygun -> uygun olmayan |", "|---|---|---|---|"]
        for k, kad in (("web", "Web sitesi"), ("marka", "Marka"), ("alternatif", "Alternatif kategori")):
            e = t["kaynak_etkisi"][k]
            L.append(f"| {kad} | {e['degisen']} | {e['uygun_artis']} | {e['uygun_azalis']} |")
        by = t["bilgi_yok"]
        el = t["elle_kontrol"]
        L += ["", f"- Etiketi belirleyen kaynak (satır sayısı): " + "; ".join(f"{k} {v}" for k, v in t["belirleyen_sayim"].items()) + ".",
              f"- 'Bilgi yok' kalan satır: {by['satir']} (1. aşamada uygun {by['birinci_uygun']}, şüpheli {by['birinci_suphe']}, uygun değil {by['birinci_uygun_degil']}).",
              f"- Bilgi yok satırların hepsi uygun çıksa ulaşılabilecek en yüksek 'uygun': {el['en_yuksek_uygun']} / 50 (eşik {el['esik']}); bu yalnızca kuramsal üst sınırdır, "
              f"elle kontrolün uygulanıp uygulanmayacağını aşağıdaki karar 40 kuralı belirler. Elle kontrol yapılmadı.",
              f"- Sınırlılık: son 'uygun' {s['uygun']} olduğundan eşiğe ({el['esik']}) ulaşmak için en az {el['gereken_net_donusum']} net dönüşüm gerekir; "
              f"1. aşamada uygun olmayan ve ikinci kaynakta çözülmemiş {el['donusebilecek_satir']} satır dönüşebilir. Bu, o {el['donusebilecek_satir']} satırın en az "
              f"{_p(el['gereken_oran'])}'inin uygun çıkması demektir (payda: dönüşebilecek satır; 'bilgi yok' satırların tamamı değil). "
              f"'Bilgi yok' satırlar arasındaki {el['dusebilecek_uygun']} uygun satır da elle kontrolde düşebilir; her düşüş gereken dönüşüm sayısını bir artırır. "
              f"Süre: {el['sure_dakika']} satır için yaklaşık {el['sure_dakika']} dakika (satır başına 1 dakika)."
              + (" Haritada ad ve sokak görüntüsüyle bir yerin varlığı görülebilir, ancak 'ticari ofis' ya da 'yazılım ofisi' türü çoğu kez belirlenemeyebilir "
                 "(tabelasız plaza katı, kayıtlı adres); bu sınırlılık kafe-restoranda daha azdır." if tur != "kafe_restoran" else
                 " Kafe-restoranda tür çoğu kez haritada görülebilir; bu sınırlılık ofis ve yazılımda daha büyüktür."),
              f"- Karar kuralına göre durum (otomatik sayılarla): {t['karar_metni']}. Elle kontrol kuralı (karar 40) sonucu: {AD_SONUC[t['elle_kontrol_kurali']['sonuc']]} "
              f"(ayrıntı aşağıdaki karar 40 tablosunda).", "",
              "| Alan doluluğu | Evren n | Evren dolu | Örnek dolu (50) |", "|---|---|---|---|"]
        ev, od = t["alan_doluluk_evren"], t["alan_doluluk_ornek"]
        for k, kad in (("web_dolu", "Web sitesi dolu"), ("web_kullanilabilir", "Web sitesi genel olmayan"), ("marka_dolu", "Marka dolu"),
                       ("alternatif_dolu", "Alternatif kategori dolu"), ("kaynak_bagimsiz_2", "En az iki bağımsız veri seti")):
            L.append(f"| {kad} | {ev['n']} | {ev[k]} ({_p(ev[k + '_oran'])}) | {od[k]} ({_p(od[k + '_oran'])}) |")
        L.append("")
    L += _karar40_metni(cikti)
    L += _aksan_ve_dizin_metni(cikti)
    L += ["## Bilinmeyenler ve riskler", "",
          "- Döngüsellik: pozitif tanım Overture kategorisidir; ikinci kaynak da Overture alanlarıdır. Alternatif kategori aynı sınıflandırmadan, web adresi ve marka çoğu kez aynı ad alanından türer; bağımsız kanıt sayılmaz.",
          "- Web adresi yalnızca metin olarak okundu; site açılmadı, içerik doğrulanmadı. Alan adı ile gerçek faaliyet arasında fark olabilir.",
          "- Kısa terimler (kafe, cafe, pide, ofis, soft vb.) sözcük kenarında eşleşir; nadir yanlış eşleşme mümkündür.",
          "- Kaynak veri setleri: bu evrende her kayıt tek bir kaynak veri setinden geliyorsa 'varlık doğrulandı' işareti bilgi vermez.",
          "- Kurallardaki seçimler (hangi sözcük, marka, kategori) Aşama 1'de örnekten önce yazıldı; yine de tartışmalıdır ve kullanıcı incelemesine açıktır.",
          "- Örnek 50 satırdır; sayılardaki belirsizlik büyüktür. Eşik kararı kullanıcıya aittir.", ""]
    return "\n".join(L)


AD_SONUC = {"uygulanir": "elle kontrol UYGULANIR", "uygulanmaz": "elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok",
            "gerekmez": "eşik ulaşıldı; elle kontrol gerekmez"}


def _karar40_metni(cikti):
    T = cikti["tur"]
    esik = cikti["meta"]["esik_uygun"]
    L = ["## Elle kontrol kuralı (karar 40)", "",
         f"Kural (kullanıcı, karar 40): {esik}/50'ye ulaşmak için çözülmemiş satırların EN FAZLA YARISININ uygun çıkması gerekiyorsa o türün çözülmemiş bütün satırlarına "
         "elle kontrol uygulanır (süre önce bildirilir, kullanıcı onaylamadan başlamaz). Yarıdan fazlası gerekiyorsa uygulanmaz; tür 'yalnızca endeks, yerleşim modeli yok' kalır. "
         "Eşitlik (tam yarı) 'uygulanır' sayılır. Tanım: çözülmemiş satır = ikinci kaynakta 'bilgi yok' kalan satır; gereken uygun = "
         f"{esik} - (çözülmüş satırlardaki uygun); oran = gereken uygun / çözülmemiş satır.", "",
         "Zamanlama notu: kural elle kontrolün sonuçlarından önce yazıldı; ancak otomatik kısmın sayıları (kafe-restoran 27, ticari ofis 17, yazılım ofisi 22 uygun; "
         "43 / 48 / 42 bilgi yok) kuralın yazıldığı sırada biliniyordu.", "",
         "| İş türü | Çözülmemiş satır | Çözülmüş satırlardaki uygun | Eşik için gereken uygun | Oran (gereken / çözülmemiş) | Kural sonucu | Bilgi amaçlı: dönüşebilecek satır üzerinden oran |",
         "|---|---|---|---|---|---|---|"]
    for tur, t in T.items():
        k = t["elle_kontrol_kurali"]
        b = k["bilgi_amacli"]
        L.append(f"| {SEHIRSIZ_AD[tur]} | {k['cozulmemis_satir']} | {k['cozulmus_satirlarda_uygun']} | {k['gereken_uygun']} | {_p(k['oran'])} | {AD_SONUC[k['sonuc']]}"
                 + (f" (süre yaklaşık {k['sure_dakika']} dakika)" if k['sonuc'] == "uygulanir" else "")
                 + f" | {_p(b['oran'])} ({b['gereken_net_donusum']} / {b['donusebilecek_satir']}) |")
    L += ["", "Bilgi amaçlı sütun karara girmez: çözülmemiş satırlar içindeki uygun satırların uygun kalacağı varsayımıyla, yalnızca 1. aşamada uygun olmayan çözülmemiş satırlar üzerinden hesaplanır.", ""]
    return L


def _aksan_ve_dizin_metni(cikti):
    ak, dz = cikti.get("aksan_hatasi"), cikti.get("dizin_sitesi_sinirliligi") or {}
    L = []
    if ak:
        L += ["## Kural hatası bildirimi: 1. aşama ad normalleştirmesi", "",
              ak["aciklama"] + " Karar durumu değişmedi.", "",
              "| İş türü | Evren kaydı | Adı farklı katlanan | 1. aşama etiketi değişecek (evren) | Bu işin örnek satırı: adı farklı katlanan | Etiketi değişecek satır (no) |",
              "|---|---|---|---|---|---|"]
        for tur, e in ak["evren"].items():
            o = ak["bu_is_ornek"].get(tur, {})
            nolar = ", ".join(f"{x['no']} ({x['birinci']}; ikinci kaynak sonrası {x['son']})" for x in o.get("etiketi_degisen_satir", [])) or "yok"
            gec = "; ".join(f"{k}: {v}" for k, v in e["gecisler"].items())
            L.append(f"| {SEHIRSIZ_AD[tur]} | {e['evren']} | {e['ad_farkli_katlanan']} | {e['etiketi_degisen']}" + (f" ({gec})" if gec else "") +
                     f" | {o.get('ornek_ad_farkli_katlanan', 'yok')} | {nolar} |")
        L.append("")
        for tur, o in ak["bu_is_ornek"].items():
            L.append(f"- {SEHIRSIZ_AD[tur]}: düzeltilmiş normalleştirmeyle ikinci kaynak sonrası 'uygun' {o['son_uygun_simdi']} yerine {o['son_uygun_duzeltilmis_olsaydi']} olurdu "
                     f"(karar 40 için çözülmüş satırlardaki uygun {o['karar40_cozulmus_uygun_simdi']} yerine {o['karar40_cozulmus_uygun_duzeltilmis_olsaydi']}; "
                     f"eşik {cikti['meta']['esik_uygun']}: {'değişmez' if (o['son_uygun_simdi'] >= cikti['meta']['esik_uygun']) == (o['son_uygun_duzeltilmis_olsaydi'] >= cikti['meta']['esik_uygun']) else 'DEĞİŞİR'}).")
        L += ["", "Aynı hata 5.4a'nın mevcut örneklerinde (yalnızca raporlanır; 5.4a dosyaları değiştirilmedi):", ""]
        for ad, sonuc in ak["ornek_54a"].items():
            if sonuc is None:
                L.append(f"- {ad}: örnek dosyası yok.")
                continue
            for tur, x in sonuc.items():
                nolar = ", ".join(f"{y['no']} ({y['gecis']})" for y in x["etiketi_degisen_satir"]) or "yok"
                L.append(f"- {'tanım 1' if ad == 'tanim1' else 'tanım 2'}, {SEHIRSIZ_AD.get(tur, tur)}: etiketi değişecek satır sayısı {len(x['etiketi_degisen_satir'])} (no: {nolar}); "
                         f"'uygun' {x['uygun_simdi']} yerine {x['uygun_duzeltilmis_olsaydi']}; eşik koşulu {'DEĞİŞİR' if x['esik_kosulu_degisir'] else 'değişmez'}."
                         + (f" Not: {x['not']}." if x.get("not") else ""))
        L.append("")
    if dz:
        L += ["## Sınırlılık: dondurulmuş genel listede olmayan dizin sitesi", "",
              "Protokol dizin sitelerini 'bilgi yok' sayar; ancak aşağıdaki satır(lar)ın web kanıtı, dondurulmuş genel barındırıcı listesinde bulunmayan bir dizin sitesinden gelir. "
              "Satır değerlendirici tarafından elle belirlendi (otomatik tespit değildir). Liste değiştirilmedi ve etiket değişmedi; yalnızca bu kanıt sayılmasaydı ne olacağı yazılır.", ""]
        for tur, x in dz.items():
            L.append(f"- {SEHIRSIZ_AD[tur]} satır {', '.join(map(str, x['satirlar']))}: son 'uygun' {x['uygun_simdi']}; bu kanıt sayılmasaydı {x['uygun_sayilmasaydi']}.")
        L.append("")
    return L


def kontrol_metni(sehir, kok, turler):
    """Git dışı, adlı kontrol tablosu (reports/yerlesim-ikinci-kaynak-kontrol-<sehir>.md): ad, web, marka, etiketler; 10 'uygun' örnek (seed)."""
    kok = pathlib.Path(kok)
    o = pd.read_csv(kok / "models" / f"yerlesim_ikinci_kaynak_ornek_{sehir}.csv")
    e = pd.read_csv(kok / "models" / f"yerlesim_ikinci_kaynak_etiket_{sehir}.csv")
    kural = kural_yukle(kok / str(KURAL_GORELI))
    L = ["# İkinci kaynak kontrol tablosu (GİT DIŞI: işletme adı ve web adresi içerir)", "",
         "Kod çıktısıdır. Elle kontrol yapılmadı; kararlar kullanıcıya aittir. Claude önerisi değildir; ikinci kaynak etiketi kural dosyasından gelir.", ""]
    for tur in turler:
        a, b = o[o["tur"] == tur].reset_index(drop=True), e[e["tur"] == tur].reset_index(drop=True)
        L += [f"## {SEHIRSIZ_AD[tur]}", "", "| no | ad | kategori | web | marka | alternatifler | 1. aşama | ikinci kaynak sonrası | belirleyen |", "|---|---|---|---|---|---|---|---|---|"]
        for i in range(len(a)):
            c = lambda x: "" if pd.isna(x) else str(x).replace("|", "/")
            L.append(f"| {a.loc[i, 'no']} | {c(a.loc[i, 'ad'])} | {c(a.loc[i, 'kategori'])} | {c(a.loc[i, 'websites'])} | {c(a.loc[i, 'marka'])} | "
                     f"{c(a.loc[i, 'alternatifler'])} | {b.loc[i, 'birinci_etiket']} | {b.loc[i, 'son_etiket']} | {b.loc[i, 'belirleyen']} |")
        goster = yp.uygun_ornek(list(b["no"]), list(b["son_etiket"]), kural["protokol"]["uygun_goster_n"], kural["protokol"]["seed_uygun"][tur])
        L += ["", f"'Uygun' etiketli satırlardan {kural['protokol']['uygun_goster_n']} tanesi (seed {kural['protokol']['seed_uygun'][tur]}): " + ", ".join(map(str, goster)), ""]
    return "\n".join(L)


def rapor(sehir, is_turu="hepsi", kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, evren_fn=None):
    kok = pathlib.Path(kok) if kok else sh.KOK
    cikti = rapor_hazirla(sehir, is_turu, kok, surum, evren_fn)
    (kok / "reports").mkdir(exist_ok=True)
    (kok / RAPOR_MD).write_text(rapor_metni(cikti), encoding="utf-8")
    (kok / KONTROL_MD.format(sehir=sehir)).write_text(kontrol_metni(sehir, kok, list(cikti["tur"])), encoding="utf-8")
    return cikti


# ---------------------------------------------------------------- CLI
def cli(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("asama", choices=["evren-ozet", "ornek-etiket", "rapor"])
    sh.arg_ekle(ap)
    ap.add_argument("--is-turu", default="hepsi", help="kafe_restoran | ticari_ofis | yazilim_ofisi | hepsi (varsayılan)")
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    a = ap.parse_args(argv)
    try:
        sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)
        kok = pathlib.Path(a.kok) if a.kok else sh.KOK
        if a.asama == "evren-ozet":
            kural = kural_yukle(kok / str(KURAL_GORELI))
            birinci = yp.kural_yukle(kok / f"models/yerlesim_pozitif_kural_{a.sehir}.json")
            turler = _tur_sec(a.is_turu)
            ev = evren_yukle(a.sehir, kok, a.overture_surum)
            print(json.dumps(evren_ozeti({t: ev[t] for t in turler}, kural, birinci), ensure_ascii=False, indent=1, default=float))
        elif a.asama == "ornek-etiket":
            ornek_etiket(a.sehir, a.is_turu, kok, a.overture_surum)
            print("ornek-etiket bitti")
        else:
            rapor(a.sehir, a.is_turu, kok, a.overture_surum)
            print("rapor bitti")
    except (sh.SehirHatasi, IkinciKaynakHatasi, yp.PozitifHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)


if __name__ == "__main__":
    cli()
