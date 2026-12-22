"""Şehir yapılandırması ve dosya yollarının TEK üretim yeri (CLAUDE.md kural 12).
Yapılandırma: config/sehirler.json. bbox sırası: batı güney doğu kuzey (derece).
Şehir adı küçük harf ASCII anahtardır (örn. istanbul, sakarya); dosya adlarına olduğu gibi girer.
Mevcut İstanbul dosya adları değişmez: tur_pop_2025_100m_istanbul_bbox.tif, places_istanbul_bbox_2026-11-18.parquet,
marketler_istanbul_bbox_2026-11-18.parquet, viirs_2025_istanbul_bbox.tif, h3_istanbul.parquet.
Özellik dosyaları şehirlidir: features/<ad>_<sehir>.parquet (şehirsiz eski dosyalara dokunulmaz)."""
import json
import pathlib
import re
import sys

KOK = pathlib.Path(__file__).resolve().parents[1]
YAPILANDIRMA_YOLU = KOK / "config" / "sehirler.json"

# Araç varsayılanları (argümanla değiştirilir). Bu değerler Faz 1'de indirilen verinin sürümüdür;
# başka bir şehir için aynı sürüm KALİBRE/DOĞRULANMIŞ DEĞİLDİR, yeni indirme yapılırsa argümanla verilir.
VARSAYILAN_OVERTURE_SURUM = "2026-11-18.0"
VARSAYILAN_WORLDPOP_YIL = 2025

_AD = re.compile(r"^[a-z0-9_]+$")
_ALAN_TURLERI = ("dikdortgen", "ilce_birlesimi")


class SehirHatasi(ValueError):
    """Bilinmeyen/geçersiz şehir veya bbox'ı olmayan şehir."""


def yukle(yol=None):
    yol = pathlib.Path(yol) if yol else YAPILANDIRMA_YOLU
    if not yol.exists():
        raise SehirHatasi(f"şehir yapılandırması yok: {yol}")
    return json.loads(yol.read_text(encoding="utf-8"))


def sehir_bilgi(sehir, yapilandirma=None, yol=None):
    """Şehir kaydını döndürür. yapilandirma: sözlük (verilirse dosya okunmaz); yol: json dosyası."""
    if not isinstance(sehir, str) or not _AD.match(sehir):
        raise SehirHatasi(f"geçersiz şehir adı {sehir!r}: yalnızca küçük harf ASCII, rakam ve '_' olabilir")
    y = yapilandirma if yapilandirma is not None else yukle(yol)
    if sehir not in y:
        raise SehirHatasi(f"bilinmeyen şehir {sehir!r}; tanımlı şehirler: {', '.join(sorted(y))}")
    kayit = y[sehir]
    if kayit.get("alan_turu") not in _ALAN_TURLERI:
        raise SehirHatasi(f"{sehir}: alan_turu {kayit.get('alan_turu')!r} geçersiz {_ALAN_TURLERI}")
    return kayit


def bulunma_eki(sehir, yapilandirma=None, yol=None):
    """Şehir adına bulunma eki ('da, 'de, 'ta, 'te): config/sehirler.json şehir kaydındaki `bulunma_eki` alanından OKUNUR; kodda varsayılan yoktur.
    Kayıt eksik ya da biçimi geçersizse SehirHatasi (ses uyumu kuralı elle tahmin edilmez)."""
    e = sehir_bilgi(sehir, yapilandirma, yol).get("bulunma_eki")
    if not isinstance(e, str) or e not in ("'da", "'de", "'ta", "'te"):
        raise SehirHatasi(f"{sehir}: yapılandırmada geçerli 'bulunma_eki' yok (beklenen: 'da, 'de, 'ta ya da 'te; gelen {e!r})")
    return e


YAYA_TESTI_DURUMLARI = ("yapildi", "yapilamadi")
# yaya_testi "yapilamadi" olan şehirde kayıtta bulunması zorunlu alanlar (Faz 6.4, karar 59, 60)
YAYA_TESTI_YOK_ALANLARI = ("yaya_testi_gerekcesi", "aktarim_testi_gerekcesi", "gorunur_not", "tek_cumle", "referans_sehir", "poi_kapsam_dosyasi", "kaynaklar")


def uygulama_kaydi(sehir, yapilandirma=None, yol=None):
    """Şehrin uygulama kaydı (config/sehirler.json 'uygulama'): yaya akışı testinin durumu AÇIK yazılır. Kayıt yoksa ya da eksikse SehirHatasi
    (sessizce varsayılan bir duruma düşülmez). yaya_testi: 'yapildi' (sonuç dosyası yolu 'yaya_testi_dosyasi') ya da 'yapilamadi' (gerekçe ve
    görünür not alanlarıyla)."""
    kayit = sehir_bilgi(sehir, yapilandirma, yol)
    u = kayit.get("uygulama")
    if not isinstance(u, dict):
        raise SehirHatasi(f"{sehir}: yapılandırmada 'uygulama' kaydı yok; yaya akışı testinin durumu (yapildi / yapilamadi) açıkça yazılmalı")
    if u.get("yaya_testi") not in YAYA_TESTI_DURUMLARI:
        raise SehirHatasi(f"{sehir}: uygulama.yaya_testi {u.get('yaya_testi')!r} geçersiz {YAYA_TESTI_DURUMLARI}")
    if u["yaya_testi"] == "yapilamadi":
        eksik = [a for a in YAYA_TESTI_YOK_ALANLARI if not u.get(a)]
        if eksik:
            raise SehirHatasi(f"{sehir}: yaya_testi 'yapilamadi' kaydında eksik alan: {', '.join(eksik)}")
    return u


def _bbox_denetle(bbox, kaynak):
    try:
        b, g, d, k = (float(x) for x in bbox)
    except (TypeError, ValueError):
        raise SehirHatasi(f"{kaynak}: bbox 4 sayı olmalı (batı güney doğu kuzey), gelen {bbox!r}")
    if not (b < d and g < k):
        raise SehirHatasi(f"{kaynak}: bbox sırası batı<doğu ve güney<kuzey olmalı, gelen {[b, g, d, k]}")
    if not (-180 <= b and d <= 180 and -90 <= g and k <= 90):
        raise SehirHatasi(f"{kaynak}: bbox derece sınırları dışında {[b, g, d, k]}")
    return [b, g, d, k]


def bbox_coz(sehir, bbox=None, yapilandirma=None, yol=None):
    """--bbox verilmişse onu, yoksa yapılandırmadaki bbox'ı döndürür. null ise SehirHatasi."""
    kayit = sehir_bilgi(sehir, yapilandirma, yol)
    if bbox is not None:
        return _bbox_denetle(bbox, "--bbox")
    if kayit.get("bbox") is None:
        raise SehirHatasi(f"{sehir}: yapılandırmada bbox yok (null; kaynak notu: {kayit.get('bbox_kaynagi')}). "
                          "Önce bbox üretilmeli veya --bbox verilmeli")
    return _bbox_denetle(kayit["bbox"], f"{sehir} yapılandırması")


def surum_tarih(surum):
    """'2026-11-18.0' -> '2026-11-18' (dosya adındaki tarih kısmı)."""
    return str(surum).split(".")[0]


# ---- dosya adları (yalnızca ad) ----
def nufus_dosya_adi(sehir, yil):
    return f"tur_pop_{yil}_100m_{sehir}_bbox.tif"


def places_dosya_adi(sehir, surum):
    return f"places_{sehir}_bbox_{surum_tarih(surum)}.parquet"


def marketler_dosya_adi(sehir, surum):
    return f"marketler_{sehir}_bbox_{surum_tarih(surum)}.parquet"


def viirs_dosya_adi(sehir, yil):
    return f"viirs_{yil}_{sehir}_bbox.tif"


# ---- tam yollar (kok verilmezse proje kökü) ----
def _k(kok):
    return pathlib.Path(kok) if kok else KOK


def nufus_tif(sehir, yil, kok=None):
    return _k(kok) / "data/ham/worldpop" / nufus_dosya_adi(sehir, yil)


def places_ham_parquet(sehir, surum, kok=None):
    """Ham bbox POI dosyası (data/ham/overture/places_<sehir>_bbox_<tarih>.parquet); hiçbir şehirde değişmez."""
    return _k(kok) / "data/ham/overture" / places_dosya_adi(sehir, surum)


def marketler_ham_parquet(sehir, surum, kok=None):
    return _k(kok) / "data/ham/overture" / marketler_dosya_adi(sehir, surum)


def kirpik_poi_mi(sehir, yapilandirma=None, yol=None):
    """alan_turu ilce_birlesimi ise True (POI dosyaları ilçe birleşimiyle kırpılır).
    Yapılandırmada olmayan şehir adı için False döner (eski davranış: ham yol). Yapılandırma dosyası yoksa, okunamıyorsa
    ya da şehir kaydı geçersizse SehirHatasi fırlatır (sessizce ham yola düşmez)."""
    if yapilandirma is not None:
        y = yapilandirma
    else:
        try:
            y = yukle(yol)
        except ValueError as e:  # json.JSONDecodeError de ValueError'dır; SehirHatasi da
            if isinstance(e, SehirHatasi):
                raise
            raise SehirHatasi(f"şehir yapılandırması okunamadı: {e}") from e
    if not isinstance(sehir, str) or sehir not in y:
        return False
    return sehir_bilgi(sehir, y)["alan_turu"] == "ilce_birlesimi"


def places_parquet(sehir, surum, kok=None, yapilandirma=None, yol=None):
    """Analizde kullanılan places dosyası. dikdortgen şehir (İstanbul): ham bbox dosyası (eski yol, değişmez).
    ilce_birlesimi şehir (Sakarya): ilçe birleşimiyle kırpılmış dosya data/islenmis/overture/places_<sehir>_<tarih>.parquet."""
    if kirpik_poi_mi(sehir, yapilandirma, yol):
        return _k(kok) / "data/islenmis/overture" / f"places_{sehir}_{surum_tarih(surum)}.parquet"
    return places_ham_parquet(sehir, surum, kok)


def marketler_parquet(sehir, surum, kok=None, yapilandirma=None, yol=None):
    """places_parquet ile aynı kural; kırpılmış ad marketler_<sehir>_<tarih>.parquet."""
    if kirpik_poi_mi(sehir, yapilandirma, yol):
        return _k(kok) / "data/islenmis/overture" / f"marketler_{sehir}_{surum_tarih(surum)}.parquet"
    return marketler_ham_parquet(sehir, surum, kok)


def viirs_tif(sehir, yil, kok=None):
    return _k(kok) / "data/ham/viirs" / viirs_dosya_adi(sehir, yil)


def h3_tablo(sehir, kok=None):
    return _k(kok) / "data/islenmis" / f"h3_{sehir}.parquet"


def alan_gpkg(sehir, kok=None):
    """İlçe birleşimi poligonu (alan_turu ilce_birlesimi şehirleri): data/islenmis/alan_<sehir>.gpkg."""
    return _k(kok) / "data/islenmis" / f"alan_{sehir}.gpkg"


def ozellik(ad, sehir, kok=None):
    """features/<ad>_<sehir>.parquet (örn. ozellik('huff','istanbul') -> features/huff_istanbul.parquet)."""
    return _k(kok) / "features" / f"{ad}_{sehir}.parquet"


def girdi_denetle(*yollar):
    """Eksik girdi varsa hepsini sayan FileNotFoundError."""
    eksik = [str(y) for y in yollar if not pathlib.Path(y).exists()]
    if eksik:
        raise FileNotFoundError("girdi dosyası yok: " + "; ".join(eksik))


# ---- komut satırı ----
def arg_ekle(parser):
    parser.add_argument("--sehir", required=True, help="şehir anahtarı (config/sehirler.json), örn. istanbul")
    parser.add_argument("--yapilandirma", default=None, help="şehir yapılandırma dosyası (varsayılan config/sehirler.json)")
    parser.add_argument("--kok", default=None, help="proje kökü (varsayılan: bu dosyanın üst klasörü; test için)")
    return parser


def hata_cik(hata):
    """Açık hata mesajı + çıkış kodu 2."""
    print(f"HATA: {hata}", file=sys.stderr)
    raise SystemExit(2)
