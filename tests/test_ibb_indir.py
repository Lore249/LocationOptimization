"""tools/ibb_indir.py testleri. AĞ YOK: HTTP sahte oturumla taklit edilir, bekleme (uyku) kaydedilir."""
import csv
import hashlib
import json
import pathlib
import sys

import pytest
import requests

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import ibb_indir as ii  # noqa: E402

TABAN = "https://ornek.invalid"
ALANLAR = ["_id", "yil", "istasyon", "sayi"]


# ---------------------------------------------------------------- sahte HTTP
class SahteYanit:
    def __init__(self, durum=200, json_veri=None, icerik=b"", basliklar=None, kes_sonra=None):
        self.status_code = durum
        self._json = json_veri
        self._icerik = icerik
        self.headers = basliklar or {}
        self._kes = kes_sonra  # bu kadar bayttan sonra bağlantı kopar

    def json(self):
        if self._json is None:
            raise ValueError("JSON değil")
        return self._json

    def iter_content(self, chunk_size=65536):
        veri = self._icerik if self._kes is None else self._icerik[: self._kes]
        for i in range(0, len(veri), 7):  # küçük parçalar: kesilme gerçekçi olsun
            yield veri[i:i + 7]
        if self._kes is not None:
            raise requests.exceptions.ChunkedEncodingError("bağlantı kesildi")

    def close(self):
        pass


class SahteOturum:
    def __init__(self, isleyici):
        self.isleyici = isleyici
        self.cagrilar = []  # (url, params)

    def get(self, url, params=None, timeout=None, stream=False):
        self.cagrilar.append((url, dict(params or {})))
        sonuc = self.isleyici(url, dict(params or {}), len(self.cagrilar))
        if isinstance(sonuc, Exception):
            raise sonuc
        return sonuc


def kaynak_meta(kid="kaynak-2025-aaaa", ad="2025 Yılı Örnek Yolcu Sayıları", bicim="CSV", boyut=None,
                ds=True, url=None):
    return {"id": kid, "name": ad, "format": bicim, "size": boyut, "datastore_active": ds,
            "url": url or f"{TABAN}/dosya/{kid}/indir/ornek_2025.csv"}


def paket_yaniti(kaynaklar, lisans_id="ibb-license"):
    return {"success": True, "result": {
        "name": "ornek-veri-seti", "license_id": lisans_id,
        "license_title": "Istanbul Metropolitan Municipality Open Data License",
        "license_url": "https://data.ibb.gov.tr/license", "resources": kaynaklar}}


def kayitlar_uret(n):
    return [{"_id": i + 1, "yil": "2025", "istasyon": f"ist-{i % 7}", "sayi": str(i * 3)} for i in range(n)]


def ckan_isleyici(kaynaklar, kayitlar, hata_plani=None, total_sahte=None, kisa_son_sayfa=False):
    """hata_plani: {datastore sayfa sıra numarası (1 tabanlı, limit>0 istekleri): Exception|SahteYanit}."""
    sayac = {"sayfa": 0}
    hata_plani = hata_plani or {}

    def isleyici(url, params, no):
        if url.endswith("/api/3/action/package_show"):
            return SahteYanit(json_veri=paket_yaniti(kaynaklar))
        if url.endswith("/api/3/action/datastore_search"):
            limit = int(params.get("limit", 100))
            offset = int(params.get("offset", 0))
            toplam = len(kayitlar) if total_sahte is None else total_sahte
            alan = [{"id": a, "type": "int" if a == "_id" else "text"} for a in ALANLAR]
            if limit == 0:
                return SahteYanit(json_veri={"success": True, "result": {
                    "total": toplam, "fields": alan, "records": []}})
            sayac["sayfa"] += 1
            if sayac["sayfa"] in hata_plani:
                h = hata_plani[sayac["sayfa"]]
                return h
            dilim = kayitlar[offset:offset + limit]
            if kisa_son_sayfa and offset + limit >= len(kayitlar):
                dilim = dilim[:-1]
            return SahteYanit(json_veri={"success": True, "result": {
                "total": toplam, "fields": alan, "records": dilim}})
        return SahteYanit(durum=404)

    return isleyici


def uykular():
    liste = []
    return liste, liste.append


# ---------------------------------------------------------------- ayrıştırma
def test_kaynaklari_ayristir_ve_lisans():
    paket = paket_yaniti([kaynak_meta(boyut=123), kaynak_meta("b", "2024 Yılı X", "GeoJSON", None, False)])["result"]
    kaynaklar = ii.kaynaklari_ayristir(paket)
    assert [k["id"] for k in kaynaklar] == ["kaynak-2025-aaaa", "b"]
    assert kaynaklar[0]["boyut"] == 123 and kaynaklar[0]["bicim"] == "CSV" and kaynaklar[0]["datastore_active"] is True
    assert kaynaklar[1]["boyut"] is None and kaynaklar[1]["datastore_active"] is False
    lis = ii.lisans_ayristir(paket)
    assert lis["id"] == "ibb-license" and lis["url"] == "https://data.ibb.gov.tr/license"


def test_kaynaklari_ayristir_kaynaksiz_paket_hata():
    with pytest.raises(ii.IndirmeHatasi):
        ii.kaynaklari_ayristir({"name": "x", "resources": []})


def test_kaynak_filtre_yil_ve_turkce_katlama():
    ks = ii.kaynaklari_ayristir(paket_yaniti([
        kaynak_meta("a", "2024 Yılı Raylı Sistemler"), kaynak_meta("b", "2025 Yılı Raylı Sistemler"),
        kaynak_meta("c", "Raylı Sistem İstasyon Noktaları Verisi", "GeoJSON")])["result"])
    assert [k["id"] for k in ii.kaynak_filtrele(ks, "2025")] == ["b"]
    assert [k["id"] for k in ii.kaynak_filtrele(ks, "RAYLI istasyon")] == ["c"]  # İ/ı katlanır, AND
    assert [k["id"] for k in ii.kaynak_filtrele(ks, "geojson")] == ["c"]  # biçim de aranır
    assert len(ii.kaynak_filtrele(ks, None)) == 3
    with pytest.raises(ii.IndirmeHatasi):
        ii.kaynak_filtrele(ks, "2030")


def test_varsayilan_yontem():
    def ayr(**kw):
        return ii.kaynaklari_ayristir(paket_yaniti([kaynak_meta(**kw)])["result"])[0]
    assert ii.varsayilan_yontem(ayr(ds=True, bicim="CSV")) == "datastore"
    assert ii.varsayilan_yontem(ayr(ds=False, bicim="CSV")) == "dosya"
    # GeoJSON tablosal değildir: datastore kopyası geometriyi koruyan dosya olmaz
    assert ii.varsayilan_yontem(ayr(ds=True, bicim="GeoJSON")) == "dosya"


def test_dosya_adi_kaynak_adindan_uretilir():
    ad = ii.cikti_dosya_adi({"id": "abcdef12-3", "ad": "2025 Yılı Raylı Çığ Şöför", "url": "x/y/z.csv",
                             "bicim": "CSV"}, ".csv")
    assert ad.startswith("2025-yili-rayli-cig-sofor") and ad.endswith(".csv") and "abcdef12" in ad


# ---------------------------------------------------------------- datastore
def _calistir_datastore(tmp_path, kayitlar, sayfa=10, hata_plani=None, deneme=3, **kw):
    kaynak = ii.kaynaklari_ayristir(paket_yaniti([kaynak_meta()])["result"])[0]
    oturum = SahteOturum(ckan_isleyici([kaynak_meta()], kayitlar, hata_plani, **kw))
    bekleme, uyku = uykular()
    sonuc = ii.datastore_indir(kaynak, tmp_path, oturum, TABAN, sayfa_boyutu=sayfa, deneme=deneme,
                               zaman_asimi=5, uyku=uyku)
    return sonuc, oturum, bekleme


def test_datastore_uc_sayfa_birlesir(tmp_path):
    kayitlar = kayitlar_uret(25)  # sayfa=10 -> 10+10+5
    sonuc, oturum, _ = _calistir_datastore(tmp_path, kayitlar)
    assert sonuc["satir_sayisi"] == 25 and sonuc["total"] == 25 and sonuc["sayfa_sayisi"] == 3
    cikti = tmp_path / sonuc["dosya"]
    with open(cikti, encoding="utf-8", newline="") as f:
        satirlar = list(csv.DictReader(f))
    assert len(satirlar) == 25
    assert list(satirlar[0].keys()) == ALANLAR  # sütunlar dönüştürülmeden, API sırasıyla
    assert [s["_id"] for s in satirlar] == [str(i + 1) for i in range(25)]
    assert satirlar[3]["sayi"] == "9"
    # sayfa dosyaları proje düzeninde: <cikti>/.parcalar/<kaynak_id>/
    assert len(list((tmp_path / ".parcalar" / "kaynak-2025-aaaa").glob("*.json"))) == 3
    # sıralama belirtilir (sayfalamanın kararlı olması için)
    sayfa_istekleri = [p for _, p in oturum.cagrilar if int(p.get("limit", 1)) > 0]
    assert all(p.get("sort") == "_id asc" for p in sayfa_istekleri)
    assert [p["offset"] for p in sayfa_istekleri] == [0, 10, 20]


def test_datastore_gecici_hata_yeniden_dener_ustel_bekleme(tmp_path):
    kayitlar = kayitlar_uret(25)
    plan = {2: requests.exceptions.ConnectionError("koptu"), 3: SahteYanit(durum=503)}
    sonuc, oturum, bekleme = _calistir_datastore(tmp_path, kayitlar, hata_plani=plan, deneme=4)
    assert sonuc["satir_sayisi"] == 25
    assert len(bekleme) == 2 and bekleme[1] > bekleme[0] > 0  # üstel artış


def test_datastore_kalici_gecici_hata_deneme_sonunda_hata(tmp_path):
    kayitlar = kayitlar_uret(25)
    plan = {n: requests.exceptions.Timeout("yavaş") for n in range(1, 50)}
    with pytest.raises(ii.IndirmeHatasi):
        _calistir_datastore(tmp_path, kayitlar, hata_plani=plan, deneme=3)


def test_datastore_4xx_yeniden_denenmez(tmp_path):
    kayitlar = kayitlar_uret(25)
    plan = {1: SahteYanit(durum=400, json_veri={"success": False, "error": {"message": "limit çok büyük"}})}
    with pytest.raises(ii.IndirmeHatasi):
        _calistir_datastore(tmp_path, kayitlar, hata_plani=plan, deneme=5)


def test_datastore_devam_var_olan_sayfayi_atlar(tmp_path):
    kayitlar = kayitlar_uret(25)
    # birinci çalıştırma 2. sayfada kalıcı hata ile kesilir; ilk sayfa diskte kalır
    plan = {n: requests.exceptions.ConnectionError("koptu") for n in range(2, 50)}
    with pytest.raises(ii.IndirmeHatasi):
        _calistir_datastore(tmp_path, kayitlar, hata_plani=plan, deneme=2)
    parcalar = list((tmp_path / ".parcalar" / "kaynak-2025-aaaa").glob("*.json"))
    assert len(parcalar) == 1
    # ikinci çalıştırma yalnızca eksik sayfaları ister
    sonuc, oturum, _ = _calistir_datastore(tmp_path, kayitlar)
    ofsetler = [p["offset"] for _, p in oturum.cagrilar if int(p.get("limit", 1)) > 0]
    assert ofsetler == [10, 20]
    assert sonuc["atlanan_sayfa"] == 1 and sonuc["satir_sayisi"] == 25


def test_datastore_bozuk_sayfa_dosyasi_yeniden_indirilir(tmp_path):
    kayitlar = kayitlar_uret(25)
    _calistir_datastore(tmp_path, kayitlar)
    ilk = sorted((tmp_path / ".parcalar" / "kaynak-2025-aaaa").glob("*.json"))[0]
    ilk.write_text("{bozuk", encoding="utf-8")
    sonuc, oturum, _ = _calistir_datastore(tmp_path, kayitlar)
    ofsetler = [p["offset"] for _, p in oturum.cagrilar if int(p.get("limit", 1)) > 0]
    assert ofsetler == [0] and sonuc["satir_sayisi"] == 25


def test_datastore_eski_total_ile_yazilmis_sayfa_atlanmaz(tmp_path):
    # veri seti güncellendiyse (total değişti) eski sayfalar güvenilmez; yeniden indirilir
    _calistir_datastore(tmp_path, kayitlar_uret(25))
    sonuc, oturum, _ = _calistir_datastore(tmp_path, kayitlar_uret(27))
    ofsetler = [p["offset"] for _, p in oturum.cagrilar if int(p.get("limit", 1)) > 0]
    assert ofsetler == [0, 10, 20] and sonuc["satir_sayisi"] == 27 and sonuc["atlanan_sayfa"] == 0


def test_datastore_toplam_uyusmazligi_hata(tmp_path):
    # API total=26 diyor ama kayıtlar 25: toplam denetimi hata vermeli
    with pytest.raises(ii.IndirmeHatasi) as e:
        _calistir_datastore(tmp_path, kayitlar_uret(25), total_sahte=26)
    assert "total" in str(e.value).lower() or "toplam" in str(e.value).lower()
    assert not list(tmp_path.glob("*.csv"))  # eksik birleşik dosya bırakılmaz


def test_datastore_kisa_sayfa_hata(tmp_path):
    with pytest.raises(ii.IndirmeHatasi):
        _calistir_datastore(tmp_path, kayitlar_uret(25), kisa_son_sayfa=True, deneme=2)
    assert not list(tmp_path.glob("*.csv"))


def test_datastore_sifir_kayit_hata(tmp_path):
    with pytest.raises(ii.IndirmeHatasi):
        _calistir_datastore(tmp_path, [])


# ---------------------------------------------------------------- dosya yöntemi
def _dosya_calistir(tmp_path, icerik, yanitlar, boyut="ICERIK", deneme=4, basliklar_boyut=True):
    """yanitlar: istek sırasına göre ('ok'|'kes'|durum kodu|Exception)."""
    meta = kaynak_meta("g-1", "Örnek Noktalar", "GeoJSON", len(icerik) if boyut == "ICERIK" else boyut, ds=False,
                       url=f"{TABAN}/dosya/g-1/indir/noktalar.geojson")
    kaynak = ii.kaynaklari_ayristir(paket_yaniti([meta])["result"])[0]

    def isleyici(url, params, no):
        y = yanitlar[min(no - 1, len(yanitlar) - 1)]
        if isinstance(y, Exception):
            return y
        if y == "ok":
            return SahteYanit(icerik=icerik, basliklar={"Content-Length": str(len(icerik))})
        if y == "kes":
            return SahteYanit(icerik=icerik, kes_sonra=len(icerik) // 2,
                              basliklar={"Content-Length": str(len(icerik))})
        if y == "kisa":  # sessizce eksik biten gövde
            return SahteYanit(icerik=icerik[:-3])
        return SahteYanit(durum=y)

    oturum = SahteOturum(isleyici)
    bekleme, uyku = uykular()
    sonuc = ii.dosya_indir(kaynak, tmp_path, oturum, deneme=deneme, zaman_asimi=5, uyku=uyku)
    return sonuc, oturum, bekleme


def test_dosya_kesilen_baglantida_yeniden_dener(tmp_path):
    icerik = b'{"type":"FeatureCollection","features":[]}' * 20
    sonuc, oturum, bekleme = _dosya_calistir(tmp_path, icerik, ["kes", requests.exceptions.ConnectionError("x"), "ok"])
    assert len(oturum.cagrilar) == 3 and len(bekleme) == 2 and bekleme[1] > bekleme[0]
    yol = tmp_path / sonuc["dosya"]
    assert yol.read_bytes() == icerik and sonuc["boyut"] == len(icerik)
    assert sonuc["dosya"].endswith(".geojson")
    assert not list(tmp_path.glob("*.part"))


def test_dosya_boyut_uyusmazligi_hata(tmp_path):
    icerik = b"abcdefghij" * 30
    with pytest.raises(ii.IndirmeHatasi) as e:
        _dosya_calistir(tmp_path, icerik, ["kisa"], deneme=3)
    assert "boyut" in str(e.value).lower()
    assert not list(tmp_path.glob("*.geojson")) and not list(tmp_path.glob("*.part"))


def test_dosya_sessiz_eksik_gövde_sonra_tam_gelirse_basarili(tmp_path):
    icerik = b"abcdefghij" * 30
    sonuc, oturum, _ = _dosya_calistir(tmp_path, icerik, ["kisa", "ok"])
    assert len(oturum.cagrilar) == 2 and (tmp_path / sonuc["dosya"]).read_bytes() == icerik


def test_dosya_meta_boyutu_yoksa_uyari(tmp_path):
    icerik = b"xyz" * 50
    sonuc, _, _ = _dosya_calistir(tmp_path, icerik, ["ok"], boyut=None)
    assert any("boyut" in u.lower() for u in sonuc["uyarilar"])


def test_dosya_4xx_yeniden_denenmez(tmp_path):
    with pytest.raises(ii.IndirmeHatasi):
        _dosya_calistir(tmp_path, b"abc", [404], deneme=5)


def test_dosya_deneme_sonunda_hata(tmp_path):
    with pytest.raises(ii.IndirmeHatasi):
        _dosya_calistir(tmp_path, b"abc" * 30, [requests.exceptions.Timeout("t")], deneme=3)


# ---------------------------------------------------------------- MANIFEST ve bütünleşik akış
def test_sha256_dosya(tmp_path):
    p = tmp_path / "a.bin"
    p.write_bytes(b"merhaba" * 1000)
    assert ii.sha256_dosya(p) == hashlib.sha256(b"merhaba" * 1000).hexdigest()


def test_indir_datastore_manifest_ve_sha(tmp_path):
    kayitlar = kayitlar_uret(25)
    kaynaklar = [kaynak_meta("kaynak-2024-bbbb", "2024 Yılı Örnek"), kaynak_meta()]
    oturum = SahteOturum(ckan_isleyici(kaynaklar, kayitlar))
    _, uyku = uykular()
    sonuc = ii.indir("ornek-veri-seti", tmp_path, kaynak_filtre="2025", sayfa_boyutu=10, deneme=3,
                     zaman_asimi=5, oturum=oturum, taban_url=TABAN, uyku=uyku)
    assert len(sonuc) == 1
    m = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))
    kayit = m["kayitlar"][0]
    assert kayit["veri_seti"] == "ornek-veri-seti" and kayit["kaynak_id"] == "kaynak-2025-aaaa"
    assert kayit["yontem"] == "datastore" and kayit["satir_sayisi"] == 25
    assert kayit["lisans_id"] == "ibb-license" and kayit["lisans_url"].startswith("https://")
    assert kayit["url"] and kayit["indirme_zamani"].endswith("Z")
    dosya = tmp_path / kayit["dosya"]
    assert kayit["sha256"] == hashlib.sha256(dosya.read_bytes()).hexdigest()
    assert kayit["boyut_bayt"] == dosya.stat().st_size
    assert "C:\\" not in json.dumps(m) and str(tmp_path) not in json.dumps(m)  # yerel mutlak yol yazılmaz


def test_indir_manifest_ayni_kaynagi_gunceller_digerini_korur(tmp_path):
    kayitlar = kayitlar_uret(12)
    kaynaklar = [kaynak_meta("kaynak-2024-bbbb", "2024 Yılı Örnek"), kaynak_meta()]
    oturum = SahteOturum(ckan_isleyici(kaynaklar, kayitlar))
    _, uyku = uykular()
    for filtre in ("2025", "2024", "2025"):
        ii.indir("ornek-veri-seti", tmp_path, kaynak_filtre=filtre, sayfa_boyutu=10, deneme=2,
                 zaman_asimi=5, oturum=oturum, taban_url=TABAN, uyku=uyku)
    m = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))
    assert sorted(k["kaynak_id"] for k in m["kayitlar"]) == ["kaynak-2024-bbbb", "kaynak-2025-aaaa"]


def test_indir_dosya_yontemi_zorlanir(tmp_path):
    icerik = b"a,b\n1,2\n" * 10
    meta = kaynak_meta("c-9", "2025 Yılı CSV", "CSV", len(icerik), ds=True, url=f"{TABAN}/dosya/c-9/x.csv")

    def isleyici(url, params, no):
        if url.endswith("package_show"):
            return SahteYanit(json_veri=paket_yaniti([meta]))
        return SahteYanit(icerik=icerik, basliklar={"Content-Length": str(len(icerik))})

    oturum = SahteOturum(isleyici)
    _, uyku = uykular()
    ii.indir("ornek", tmp_path, kaynak_filtre="2025", yontem="dosya", oturum=oturum, taban_url=TABAN, uyku=uyku)
    kayit = json.loads((tmp_path / "MANIFEST.json").read_text(encoding="utf-8"))["kayitlar"][0]
    assert kayit["yontem"] == "dosya" and kayit["boyut_bayt"] == len(icerik)
    assert kayit["sha256"] == hashlib.sha256(icerik).hexdigest()


def test_indir_gecersiz_yontem(tmp_path):
    with pytest.raises(ii.IndirmeHatasi):
        ii.indir("x", tmp_path, yontem="ftp", oturum=SahteOturum(lambda *a: SahteYanit()), taban_url=TABAN)


def test_paket_getir_basarisiz_yanit_hata():
    oturum = SahteOturum(lambda u, p, n: SahteYanit(json_veri={"success": False, "error": {"message": "yok"}}))
    with pytest.raises(ii.IndirmeHatasi):
        ii.paket_getir("yok", oturum, TABAN, zaman_asimi=5, deneme=2, uyku=lambda s: None)


# ---------------------------------------------------------------- duman testi ve CLI
def test_duman_yalnizca_meta_ve_bes_kayit_yazar(tmp_path):
    kaynaklar = [kaynak_meta("kaynak-2024-bbbb", "2024 Yılı Örnek"), kaynak_meta()]
    oturum = SahteOturum(ckan_isleyici(kaynaklar, kayitlar_uret(25)))
    ozet = ii.duman("ornek-veri-seti", "2025", tmp_path / "duman", oturum, TABAN, zaman_asimi=5, deneme=2,
                    uyku=lambda s: None)
    assert ozet["lisans"]["id"] == "ibb-license"
    k = ozet["kaynaklar"][0]
    assert k["id"] == "kaynak-2025-aaaa" and k["datastore_toplam"] == 25 and k["alanlar"] == ALANLAR
    datastore_istekleri = [p for u, p in oturum.cagrilar if u.endswith("datastore_search")]
    assert len(datastore_istekleri) == 1 and datastore_istekleri[0]["limit"] == 5
    assert (tmp_path / "duman" / "package_show_ornek-veri-seti.json").exists()
    assert not list(tmp_path.glob("*.csv"))


def test_cli_main_sabit_dosya_adi_yok(tmp_path, capsys):
    kayitlar = kayitlar_uret(15)
    kaynaklar = [kaynak_meta()]
    oturum = SahteOturum(ckan_isleyici(kaynaklar, kayitlar))
    kod = ii.main(["--veri-seti", "ornek-veri-seti", "--kaynak-filtre", "2025", "--yontem", "datastore",
                   "--cikti-dizin", str(tmp_path), "--sayfa-boyutu", "10", "--deneme", "2", "--zaman-asimi", "5",
                   "--taban-url", TABAN], oturum=oturum, uyku=lambda s: None)
    assert kod == 0
    csvler = list(tmp_path.glob("*.csv"))
    assert len(csvler) == 1 and "2025" in csvler[0].name
    assert (tmp_path / "MANIFEST.json").exists()


def test_cli_hata_kodu_sifirdan_farkli(tmp_path):
    oturum = SahteOturum(lambda u, p, n: SahteYanit(json_veri={"success": False, "error": {"message": "yok"}}))
    kod = ii.main(["--veri-seti", "yok", "--cikti-dizin", str(tmp_path), "--deneme", "1", "--taban-url", TABAN],
                  oturum=oturum, uyku=lambda s: None)
    assert kod != 0
