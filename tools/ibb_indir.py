"""İBB Açık Veri Portalı (CKAN) için kesintiye dayanıklı, doğrulamalı indirme aracı.

Sunucu davranışı (reports/veri-faz5-ibb-ve-lisans.md): dosya adresi çok yavaş (~24 KB/s), bağlantıyı kesiyor ve
byte range desteklemiyor; CKAN API çalışıyor. Bu yüzden iki yöntem vardır:
  datastore: datastore_search ile limit/offset sayfalama. Her sayfa <cikti>/.parcalar/<kaynak_id>/ altına ayrı
             dosya olarak yazılır; yeniden çalıştırmada geçerli sayfalar atlanır (devam). Bitince tek CSV'ye
             birleştirilir; toplam satır = API total olmalıdır, değilse hata.
  dosya:     kaynak URL'sinden tam dosya; zaman aşımı + üstel bekleme ile N deneme (her deneme baştan);
             bitince boyut = meta veri boyutu (ve varsa Content-Length) olmalıdır.
Varsayılan yöntem: kaynak datastore_active ve tablosal biçimdeyse (CSV/TSV/XLS/XLSX) datastore, aksi halde dosya.
(GeoJSON gibi geometri taşıyan biçimlerde datastore kopyası özgün dosya olmadığı için dosya seçilir.)

Araç hiçbir sütunu dönüştürmez; ham kaydı yazar. Her çıktı <cikti>/MANIFEST.json dosyasına kaydedilir
(kaynak, yöntem, URL, zaman, satır/boyut, SHA-256, lisans kimliği). Dosya adları kaynak adından üretilir.
Şehre özgü değildir; İBB portalı yalnızca İstanbul'u kapsar. Ağ dışı kısımlar sahte oturumla test edilir
(tests/test_ibb_indir.py).

Kullanım:
  python tools/ibb_indir.py --veri-seti <ckan-paket-adi> --kaynak-filtre "2025" [--yontem datastore|dosya]
         [--cikti-dizin data/ham/ibb] [--sayfa-boyutu 10000] [--deneme 5] [--zaman-asimi 60]
  python tools/ibb_indir.py --veri-seti <ad> --kaynak-filtre 2025 --duman <gecici-dizin>   (yalnızca meta + limit=5)
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys
import time
import unicodedata

import requests

KOK = pathlib.Path(__file__).resolve().parents[1]
VARSAYILAN_CIKTI = KOK / "data" / "ham" / "ibb"
VARSAYILAN_TABAN = "https://data.ibb.gov.tr"
VARSAYILAN_SAYFA = 10000
VARSAYILAN_DENEME = 5
VARSAYILAN_ZAMAN_ASIMI = 60
BEKLEME_TABAN_SN = 2.0
BEKLEME_TAVAN_SN = 60.0
TABLOSAL_BICIMLER = {"csv", "tsv", "xls", "xlsx"}
YONTEMLER = ("datastore", "dosya")


class IndirmeHatasi(RuntimeError):
    """Kalıcı (yeniden denemeyle düzelmeyen veya denemeleri tüketen) indirme/doğrulama hatası."""


class _GeciciHata(Exception):
    """Yeniden denenebilir hata (5xx/429, bozuk gövde, eksik sayfa/boyut)."""


def _log(mesaj):
    print(mesaj, file=sys.stderr, flush=True)


# ------------------------------------------------------------------ yardımcılar
_TR = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                     "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"})


def _katla(metin):
    """Küçük harf, Türkçe karakterleri ASCII'ye katla, aksan işaretlerini at."""
    m = unicodedata.normalize("NFKD", str(metin).translate(_TR).lower())
    return "".join(c for c in m if not unicodedata.combining(c))


def _slug(metin, azami=80):
    return re.sub(r"[^a-z0-9]+", "-", _katla(metin)).strip("-")[:azami] or "kaynak"


def cikti_dosya_adi(kaynak, uzanti):
    """Kaynak adından dosya adı üretir (sabit ad yok): <ad-slug>_<kaynak_id ilk 8>.<uzanti>."""
    return f"{_slug(kaynak['ad'])}_{_slug(kaynak['id'], 8)}{uzanti}"


def sha256_dosya(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def _atomik_yaz(yol, icerik_bayt):
    gecici = yol.with_name(yol.name + ".tmp")
    gecici.write_bytes(icerik_bayt)
    os.replace(gecici, yol)


def oturum_olustur():
    """Gerçek HTTP oturumu. Genel istemci adı; kişisel/kurumsal bilgi göndermez. identity: Content-Length
    sıkıştırılmamış bayt sayısıyla karşılaştırılabilsin."""
    o = requests.Session()
    o.headers.update({"User-Agent": "ibb-indir/1.0", "Accept-Encoding": "identity"})
    return o


def _tekrarla(islem, deneme, uyku, ad):
    """Geçici hatada üstel beklemeyle en çok `deneme` kez dener. Kalıcı hata (IndirmeHatasi) hemen geçer."""
    if deneme < 1:
        raise IndirmeHatasi("deneme sayısı en az 1 olmalı")
    son = None
    for i in range(deneme):
        try:
            return islem()
        except (_GeciciHata, requests.exceptions.RequestException) as e:
            son = e
        if i < deneme - 1:
            bekleme = min(BEKLEME_TABAN_SN * (2 ** i), BEKLEME_TAVAN_SN)
            _log(f"[yeniden dene] {ad}: deneme {i + 1}/{deneme} başarısız ({son}); {bekleme:.0f} sn beklenecek")
            uyku(bekleme)
    raise IndirmeHatasi(f"{ad}: {deneme} denemede başarısız: {son}")


def _yanit_denetle(y, ad):
    """5xx/429 geçici, diğer 4xx kalıcı hatadır."""
    d = y.status_code
    if d >= 500 or d == 429:
        raise _GeciciHata(f"HTTP {d}")
    if d >= 400:
        ayrinti = ""
        try:
            ayrinti = json.dumps(y.json().get("error", ""), ensure_ascii=False)[:200]
        except Exception:  # noqa: BLE001 - yalnızca hata mesajı süsü
            pass
        raise IndirmeHatasi(f"{ad}: HTTP {d} {ayrinti}".strip())


def _ckan_json(oturum, url, params, zaman_asimi, deneme, uyku, ad, dogrula=None):
    """CKAN action çağrısı: yeniden denemeli; success=false kalıcı hata; `dogrula(result)` geçici hata fırlatabilir."""
    def islem():
        y = oturum.get(url, params=params, timeout=zaman_asimi)
        try:
            _yanit_denetle(y, ad)
            try:
                veri = y.json()
            except ValueError as e:
                raise _GeciciHata(f"JSON ayrıştırılamadı ({e})")
        finally:
            if hasattr(y, "close"):
                y.close()
        if not isinstance(veri, dict) or not veri.get("success"):
            raise IndirmeHatasi(f"{ad}: CKAN success=false: {json.dumps(veri.get('error') if isinstance(veri, dict) else veri, ensure_ascii=False)[:200]}")
        sonuc = veri.get("result")
        if dogrula:
            dogrula(sonuc)
        return sonuc
    return _tekrarla(islem, deneme, uyku, ad)


# ------------------------------------------------------------------ meta veri
def paket_getir(veri_seti, oturum, taban_url=VARSAYILAN_TABAN, zaman_asimi=VARSAYILAN_ZAMAN_ASIMI,
                deneme=VARSAYILAN_DENEME, uyku=time.sleep):
    return _ckan_json(oturum, f"{taban_url}/api/3/action/package_show", {"id": veri_seti}, zaman_asimi, deneme,
                      uyku, f"package_show {veri_seti}", dogrula=_paket_dogrula)


def _paket_dogrula(sonuc):
    if not isinstance(sonuc, dict) or "resources" not in sonuc:
        raise _GeciciHata("package_show yanıtında resources yok")


def _boyut(v):
    try:
        return int(v) if v not in (None, "") and int(v) > 0 else None
    except (TypeError, ValueError):
        return None


def kaynaklari_ayristir(paket):
    """package_show sonucundan kaynak listesi: id, ad, url, bicim, boyut (bayt|None), datastore_active."""
    ham = paket.get("resources") or []
    if not ham:
        raise IndirmeHatasi(f"veri setinde kaynak yok: {paket.get('name')}")
    return [{"id": r.get("id"), "ad": r.get("name") or r.get("id"), "url": r.get("url"),
             "bicim": r.get("format") or "", "boyut": _boyut(r.get("size")),
             "datastore_active": bool(r.get("datastore_active"))} for r in ham]


def lisans_ayristir(paket):
    return {"id": paket.get("license_id"), "ad": paket.get("license_title"), "url": paket.get("license_url")}


def kaynak_filtrele(kaynaklar, filtre):
    """filtre: boşlukla ayrılmış sözcükler; hepsi kaynak adında veya biçiminde geçmeli (büyük/küçük harf ve
    Türkçe karakter duyarsız). None -> tümü. Eşleşme yoksa hata."""
    if not filtre:
        return list(kaynaklar)
    sozcukler = _katla(filtre).split()
    secilen = [k for k in kaynaklar
               if all(s in _katla(f"{k['ad']} {k['bicim']}") for s in sozcukler)]
    if not secilen:
        raise IndirmeHatasi(f"filtre {filtre!r} hiçbir kaynakla eşleşmedi; kaynaklar: "
                            + "; ".join(k["ad"] for k in kaynaklar))
    return secilen


def varsayilan_yontem(kaynak):
    if kaynak["datastore_active"] and kaynak["bicim"].lower() in TABLOSAL_BICIMLER:
        return "datastore"
    return "dosya"


# ------------------------------------------------------------------ datastore yöntemi
def _sayfa_gecerli(yol, offset, beklenen, total, alanlar):
    try:
        v = json.loads(yol.read_text(encoding="utf-8"))
        return (v["offset"] == offset and v["total"] == total and v["fields"] == alanlar
                and isinstance(v["records"], list) and len(v["records"]) == beklenen)
    except (OSError, ValueError, KeyError, TypeError):
        return False


def _hucre(v):
    if v is None:
        return ""
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return v


def datastore_indir(kaynak, cikti_dizin, oturum, taban_url=VARSAYILAN_TABAN, sayfa_boyutu=VARSAYILAN_SAYFA,
                    deneme=VARSAYILAN_DENEME, zaman_asimi=VARSAYILAN_ZAMAN_ASIMI, uyku=time.sleep):
    if sayfa_boyutu < 1:
        raise IndirmeHatasi("sayfa boyutu en az 1 olmalı")
    cikti_dizin = pathlib.Path(cikti_dizin)
    parca_dizin = cikti_dizin / ".parcalar" / kaynak["id"]
    parca_dizin.mkdir(parents=True, exist_ok=True)
    url = f"{taban_url}/api/3/action/datastore_search"
    ad = f"datastore {kaynak['id']}"

    # 1) güncel toplam ve alan listesi (limit=0: yalnızca meta)
    ilk = _ckan_json(oturum, url, {"resource_id": kaynak["id"], "limit": 0}, zaman_asimi, deneme, uyku,
                     ad + " (toplam)", dogrula=lambda r: _total_dogrula(r))
    total = int(ilk["total"])
    alanlar = [f["id"] for f in ilk["fields"]]
    if total <= 0:
        raise IndirmeHatasi(f"{ad}: API total={total}; indirilecek kayıt yok")
    ofsetler = list(range(0, total, sayfa_boyutu))
    atlanan = 0

    # 2) sayfalar
    for sira, offset in enumerate(ofsetler, 1):
        yol = parca_dizin / f"s{sayfa_boyutu}_{offset:010d}.json"
        beklenen = min(sayfa_boyutu, total - offset)
        if _sayfa_gecerli(yol, offset, beklenen, total, alanlar):
            atlanan += 1
            continue

        def dogrula(r, offset=offset, beklenen=beklenen):
            _total_dogrula(r)
            if int(r["total"]) != total:
                raise IndirmeHatasi(f"{ad}: indirme sırasında API total değişti ({total} -> {r['total']}); "
                                    "veri seti güncellenmiş, işlemi baştan çalıştırın")
            if not isinstance(r.get("records"), list) or len(r["records"]) != beklenen:
                n = len(r.get("records") or [])
                raise _GeciciHata(f"sayfa offset={offset}: {n} kayıt geldi, API total'e göre {beklenen} beklenirdi")

        sonuc = _ckan_json(oturum, url, {"resource_id": kaynak["id"], "limit": sayfa_boyutu, "offset": offset,
                                         "sort": "_id asc"}, zaman_asimi, deneme, uyku,
                           f"{ad} sayfa {sira}/{len(ofsetler)}", dogrula=dogrula)
        govde = {"offset": offset, "limit": sayfa_boyutu, "total": total, "fields": alanlar,
                 "records": sonuc["records"]}
        _atomik_yaz(yol, json.dumps(govde, ensure_ascii=False).encode("utf-8"))
        _log(f"[sayfa] {sira}/{len(ofsetler)} yazıldı ({len(sonuc['records'])} kayıt)")

    # 3) birleştir + toplam denetimi
    hedef = cikti_dizin / cikti_dosya_adi(kaynak, ".csv")
    gecici = hedef.with_name(hedef.name + ".tmp")
    satir = 0
    gorulen = set()
    try:
        with open(gecici, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(alanlar)
            for offset in ofsetler:
                v = json.loads((parca_dizin / f"s{sayfa_boyutu}_{offset:010d}.json").read_text(encoding="utf-8"))
                for r in v["records"]:
                    if "_id" in r:
                        if r["_id"] in gorulen:
                            raise IndirmeHatasi(f"{ad}: yinelenen _id {r['_id']} (sayfalama tutarsız)")
                        gorulen.add(r["_id"])
                    w.writerow([_hucre(r.get(a)) for a in alanlar])
                    satir += 1
        if satir != total:
            raise IndirmeHatasi(f"{ad}: birleşik satır sayısı {satir} != API toplam (total) {total}")
        os.replace(gecici, hedef)
    except BaseException:
        if gecici.exists():
            gecici.unlink()
        raise
    return {"dosya": hedef.name, "satir_sayisi": satir, "total": total, "sayfa_sayisi": len(ofsetler),
            "atlanan_sayfa": atlanan, "url": f"{url}?resource_id={kaynak['id']}"}


def _total_dogrula(r):
    if not isinstance(r, dict) or "total" not in r or "fields" not in r:
        raise _GeciciHata("datastore_search yanıtında total/fields yok")
    try:
        int(r["total"])
    except (TypeError, ValueError):
        raise _GeciciHata("datastore_search total sayı değil")


# ------------------------------------------------------------------ dosya yöntemi
def _uzanti(kaynak):
    yol = (kaynak["url"] or "").split("?")[0]
    m = re.search(r"\.([A-Za-z0-9]{1,8})$", yol)
    if m:
        return "." + m.group(1).lower()
    return "." + (_slug(kaynak["bicim"]) if kaynak["bicim"] else "bin")


def dosya_indir(kaynak, cikti_dizin, oturum, deneme=VARSAYILAN_DENEME, zaman_asimi=VARSAYILAN_ZAMAN_ASIMI,
                uyku=time.sleep):
    if not kaynak["url"]:
        raise IndirmeHatasi(f"kaynak {kaynak['id']} için URL yok")
    cikti_dizin = pathlib.Path(cikti_dizin)
    cikti_dizin.mkdir(parents=True, exist_ok=True)
    hedef = cikti_dizin / cikti_dosya_adi(kaynak, _uzanti(kaynak))
    parca = hedef.with_name(hedef.name + ".part")
    beklenen = kaynak["boyut"]
    uyarilar = []
    if beklenen is None:
        uyarilar.append("meta veride boyut yok: boyut denetimi yalnızca Content-Length ile yapılabildi")
        _log(f"[uyarı] {kaynak['id']}: {uyarilar[-1]}")
    ad = f"dosya {kaynak['id']}"

    def islem():
        y = oturum.get(kaynak["url"], timeout=zaman_asimi, stream=True)
        try:
            _yanit_denetle(y, ad)
            yazilan = 0
            with open(parca, "wb") as f:
                for blok in y.iter_content(chunk_size=1 << 16):
                    if blok:
                        f.write(blok)
                        yazilan += len(blok)
            cl = (y.headers or {}).get("Content-Length")
        finally:
            if hasattr(y, "close"):
                y.close()
        if cl is not None and str(cl).isdigit() and yazilan != int(cl):
            raise _GeciciHata(f"boyut uyuşmazlığı: {yazilan} bayt alındı, Content-Length {cl}")
        if beklenen is not None and yazilan != beklenen:
            raise _GeciciHata(f"boyut uyuşmazlığı: {yazilan} bayt alındı, meta veri boyutu {beklenen}")
        return yazilan

    try:
        boyut = _tekrarla(islem, deneme, uyku, ad)
    except BaseException:
        if parca.exists():
            parca.unlink()  # yalnızca bu aracın kendi yarım dosyası
        raise
    os.replace(parca, hedef)
    return {"dosya": hedef.name, "boyut": boyut, "uyarilar": uyarilar, "url": kaynak["url"]}


# ------------------------------------------------------------------ MANIFEST
def manifest_kaydet(cikti_dizin, kayit):
    """MANIFEST.json: (veri_seti, kaynak_id) anahtarıyla ekler/günceller, diğer kayıtları korur."""
    cikti_dizin = pathlib.Path(cikti_dizin)
    yol = cikti_dizin / "MANIFEST.json"
    m = {"surum": 1, "kayitlar": []}
    if yol.exists():
        m = json.loads(yol.read_text(encoding="utf-8"))
    m["kayitlar"] = [k for k in m["kayitlar"]
                     if (k["veri_seti"], k["kaynak_id"]) != (kayit["veri_seti"], kayit["kaynak_id"])]
    m["kayitlar"].append(kayit)
    m["kayitlar"].sort(key=lambda k: (k["veri_seti"], k["kaynak_adi"]))
    _atomik_yaz(yol, json.dumps(m, ensure_ascii=False, indent=2).encode("utf-8"))


def indir(veri_seti, cikti_dizin, kaynak_filtre=None, yontem=None, sayfa_boyutu=VARSAYILAN_SAYFA,
          deneme=VARSAYILAN_DENEME, zaman_asimi=VARSAYILAN_ZAMAN_ASIMI, oturum=None,
          taban_url=VARSAYILAN_TABAN, uyku=time.sleep, simdi=None):
    if yontem is not None and yontem not in YONTEMLER:
        raise IndirmeHatasi(f"geçersiz yöntem {yontem!r}; seçenekler: {', '.join(YONTEMLER)}")
    oturum = oturum or oturum_olustur()
    cikti_dizin = pathlib.Path(cikti_dizin)
    paket = paket_getir(veri_seti, oturum, taban_url, zaman_asimi, deneme, uyku)
    lisans = lisans_ayristir(paket)
    kaynaklar = kaynak_filtrele(kaynaklari_ayristir(paket), kaynak_filtre)
    cikti_dizin.mkdir(parents=True, exist_ok=True)
    kayitlar = []
    for k in kaynaklar:
        y = yontem or varsayilan_yontem(k)
        if y == "datastore" and not k["datastore_active"]:
            raise IndirmeHatasi(f"kaynak {k['id']} datastore_active değil; --yontem dosya kullanın")
        _log(f"[başla] {k['ad']} ({y})")
        if y == "datastore":
            s = datastore_indir(k, cikti_dizin, oturum, taban_url, sayfa_boyutu, deneme, zaman_asimi, uyku)
        else:
            s = dosya_indir(k, cikti_dizin, oturum, deneme, zaman_asimi, uyku)
        yol = cikti_dizin / s["dosya"]
        an = simdi() if simdi else datetime.datetime.now(datetime.timezone.utc)
        kayit = {"veri_seti": veri_seti, "kaynak_id": k["id"], "kaynak_adi": k["ad"], "yontem": y,
                 "url": s["url"], "kaynak_dosya_url": k["url"],
                 "indirme_zamani": an.strftime("%Y-%m-%dT%H:%M:%SZ"), "dosya": s["dosya"],
                 "boyut_bayt": yol.stat().st_size, "sha256": sha256_dosya(yol),
                 "meta_boyut_bayt": k["boyut"], "lisans_id": lisans["id"], "lisans_adi": lisans["ad"],
                 "lisans_url": lisans["url"]}
        if y == "datastore":
            kayit.update({"satir_sayisi": s["satir_sayisi"], "api_total": s["total"],
                          "sayfa_sayisi": s["sayfa_sayisi"], "atlanan_sayfa": s["atlanan_sayfa"]})
        else:
            kayit["uyarilar"] = s["uyarilar"]
        manifest_kaydet(cikti_dizin, kayit)
        kayitlar.append(kayit)
        _log(f"[bitti] {s['dosya']} sha256={kayit['sha256'][:12]}…")
    return kayitlar


# ------------------------------------------------------------------ duman testi
def duman(veri_seti, kaynak_filtre, dizin, oturum, taban_url=VARSAYILAN_TABAN,
          zaman_asimi=VARSAYILAN_ZAMAN_ASIMI, deneme=2, uyku=time.sleep):
    """Küçük canlı doğrulama: package_show + (eşleşen datastore kaynakları için) tek datastore_search limit=5.
    Tam indirme yapmaz. Çıktı `dizin` altına (proje dışı geçici dizin önerilir) JSON olarak yazılır."""
    dizin = pathlib.Path(dizin)
    dizin.mkdir(parents=True, exist_ok=True)
    paket = paket_getir(veri_seti, oturum, taban_url, zaman_asimi, deneme, uyku)
    (dizin / f"package_show_{_slug(veri_seti, 40)}.json").write_text(
        json.dumps(paket, ensure_ascii=False, indent=1), encoding="utf-8")
    tum = kaynaklari_ayristir(paket)
    secilen = kaynak_filtrele(tum, kaynak_filtre)
    ozet = {"veri_seti": veri_seti, "paket_adi": paket.get("name"), "lisans": lisans_ayristir(paket),
            "tum_kaynaklar": [{"id": k["id"], "ad": k["ad"], "bicim": k["bicim"], "boyut": k["boyut"],
                               "datastore_active": k["datastore_active"]} for k in tum], "kaynaklar": []}
    for k in secilen:
        kayit = {"id": k["id"], "ad": k["ad"], "bicim": k["bicim"], "meta_boyut": k["boyut"],
                 "datastore_active": k["datastore_active"], "varsayilan_yontem": varsayilan_yontem(k),
                 "datastore_toplam": None, "alanlar": None, "alan_turleri": None, "istek_suresi_sn": None,
                 "yanit_json_bayt_yaklasik": None, "ornek_kayit_sayisi": 0}
        if k["datastore_active"]:
            t0 = time.perf_counter()
            r = _ckan_json(oturum, f"{taban_url}/api/3/action/datastore_search",
                           {"resource_id": k["id"], "limit": 5, "sort": "_id asc"}, zaman_asimi, deneme, uyku,
                           f"duman {k['id']}", dogrula=_total_dogrula)
            kayit["istek_suresi_sn"] = round(time.perf_counter() - t0, 3)
            govde = json.dumps(r, ensure_ascii=False)
            kayit["yanit_json_bayt_yaklasik"] = len(govde.encode("utf-8"))
            kayit["datastore_toplam"] = int(r["total"])
            kayit["alanlar"] = [f["id"] for f in r["fields"]]
            kayit["alan_turleri"] = {f["id"]: f.get("type") for f in r["fields"]}
            kayit["ornek_kayit_sayisi"] = len(r.get("records") or [])
            (dizin / f"datastore_limit5_{_slug(k['id'], 40)}.json").write_text(govde, encoding="utf-8")
        ozet["kaynaklar"].append(kayit)
    (dizin / "ozet.json").write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
    return ozet


# ------------------------------------------------------------------ komut satırı
def main(argv=None, oturum=None, uyku=time.sleep):
    p = argparse.ArgumentParser(description="İBB CKAN kaynağı indirme (yeniden denemeli, doğrulamalı)")
    p.add_argument("--veri-seti", required=True, help="CKAN paket adı")
    p.add_argument("--kaynak-filtre", default=None, help="kaynak adı/biçiminde geçmesi gereken sözcükler (örn. 2025)")
    p.add_argument("--yontem", choices=YONTEMLER, default=None, help="varsayılan: kaynağa göre otomatik")
    p.add_argument("--cikti-dizin", default=str(VARSAYILAN_CIKTI))
    p.add_argument("--sayfa-boyutu", type=int, default=VARSAYILAN_SAYFA)
    p.add_argument("--deneme", type=int, default=VARSAYILAN_DENEME)
    p.add_argument("--zaman-asimi", type=float, default=VARSAYILAN_ZAMAN_ASIMI, help="saniye")
    p.add_argument("--taban-url", default=VARSAYILAN_TABAN)
    p.add_argument("--duman", default=None, metavar="DIZIN",
                   help="indirme yapma; package_show + datastore_search limit=5 sonuçlarını DIZIN'e yaz")
    a = p.parse_args(argv)
    oturum = oturum or oturum_olustur()
    try:
        if a.duman:
            o = duman(a.veri_seti, a.kaynak_filtre, a.duman, oturum, a.taban_url, a.zaman_asimi,
                      min(a.deneme, 3), uyku)
            print(json.dumps(o, ensure_ascii=False, indent=1))
        else:
            kayitlar = indir(a.veri_seti, a.cikti_dizin, a.kaynak_filtre, a.yontem, a.sayfa_boyutu, a.deneme,
                             a.zaman_asimi, oturum, a.taban_url, uyku)
            for k in kayitlar:
                ek = f" satir={k['satir_sayisi']}" if "satir_sayisi" in k else ""
                print(f"{k['dosya']} yontem={k['yontem']} boyut={k['boyut_bayt']}{ek} sha256={k['sha256']}")
    except IndirmeHatasi as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
