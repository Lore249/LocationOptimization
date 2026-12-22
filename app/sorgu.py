"""Faz 6.2: uygulama mantığı (Streamlit'ten bağımsız; görev: tasks/faz6-uygulama.md, ayrıntı tasks/faz6-gorevler.md 6.2).

Bu modül HESAP YAPMAZ: 6.1'in hazır katmanlarını (data/uygulama/<şehir>/bolge_<iş türü>.parquet, _deneme.npy, _meta.json) ve sonuç
JSON'larını okur; sorgu mantığı tools/bolge_birlestir.py'deki `sorgu` ve `ilce_coz` fonksiyonlarıdır (yeniden yazılmadı).
Kalite etiketi her çağrıda models/geriye_test_market_tek_<şehir>.json dosyasından çıkarılır; koda elle yazılmaz.
Göreli endekstir; yaya sayısı ya da satış tahmini değildir. Kira ve bütçe bilgisi içermez.

Her sonuç ekranında üç madde bulunmak zorundadır (sıra aralığı kartı, kapsam bilgisi, iş türü kalite etiketi): `ucmadde_denetle`
biri eksikse EksikMaddeHatasi atar ve ekran sonuç göstermez."""
import csv
import datetime
import functools
import io
import json
import pathlib
import sys
from xml.sax.saxutils import escape

import h3

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import bolge_birlestir as bb  # noqa: E402
import sehir as sh  # noqa: E402

BolgeHatasi = bb.BolgeHatasi

# ---------------------------------------------------------------- sabit metinler
SINIRLILIK_NOTU = bb.SINIRLILIK_NOTU      # karar 51, aynen (testte kararlar-faz5.md ile karşılaştırılır)
ARALIK_NOTU = bb.ARALIK_NOTU
KARAR39_NOTU = ('Endeks göreli bir "ilgili insan yoğunluğu" göstergesidir; market yerleşim modeli yalnızca nüfusa göre sıralamadan '
                'ayırt edilememiştir.')
KIRA_BUTCE_NOTU = "Kira ve bütçe bilgisi içermez. Göreli endekstir; gerçek yaya sayısı ya da satış tahmini değildir."
AGIRLIK_ETIKETI = "Varsayılan ağırlıklar (kalibre edilmedi)"
OSM_ATFI = "© OpenStreetMap contributors"
YASAK_KOKLER = bb.YASAK_KOKLER           # ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")

ATIF_SATIRLARI = (
    "Nüfus: WorldPop (www.worldpop.org), University of Southampton; Global2 R2025A v1, Türkiye 2025, 100 m; CC BY 4.0; "
    "DOI 10.5258/SOTON/WP00839. Bbox kırpma ve H3 hücrelerine indirgeme yapıldı.",
    "Mekânlar: Overture Maps Foundation, Places (overturemaps.org). Data from Meta, Microsoft, PinMeTo, Krick, RenderSEO, DAC, BrightQuery, "
    "Birdeye, Uberall, OpenTravel Alliance (CDLA Permissive 2.0); Foursquare (Copyright 2024 Foursquare Labs, Inc.; Apache 2.0; Overture "
    "şemasına dönüştürüldü); AllThePlaces (CC0 1.0). Ayrıntı: ATTRIBUTION.md ve NOTICE-Foursquare.txt.",
    "Gece ışığı: VIIRS Annual VNL V2.2 (2025), NOAA/EOG, Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines "
    "(Elvidge ve ark., 2021, Remote Sensing 13(5), 922). Lisans koşulları künyede (data/KUNYE.md) \"doğrulanmadı\" olarak kayıtlıdır.",
    "İlçe sınırları: HDX \"Türkiye - Subnational Administrative Boundaries\" (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA), sürüm v01 "
    "(geçerlilik 2022-01-01). Lisans: künyede (data/KUNYE.md) belirsiz olarak kayıtlı (HDX sayfasında \"Other\"); kullanım ticari değil.",
    "Raylı sistem yolcu verisi (yalnızca kalite etiketi için): Bu çalışmada İstanbul Büyükşehir Belediyesi (İBB) Açık Veri Portalı'ndan alınan "
    "'Raylı Sistemler İstasyon Bazlı Yolcu ve Yolculuk Sayıları' (2025) ve 'Raylı Sistem İstasyon Noktaları Verisi' veri setleri, İBB Açık Veri "
    "Lisansı kapsamında kullanılmıştır.",
    "Hücre sistemi: H3 (Uber Technologies, Apache 2.0).",
    "Harita zemini: " + OSM_ATFI + " (yalnızca görüntü karosu; veri olarak kullanılmadı).",
)

IS_TURU_AD = {"market": "Market", "kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi",
              "spor_salonu": "Spor salonu"}
IS_TURU_SIRA = list(IS_TURU_AD)

# kalite etiketi
ZAYIF, SINIRLI, ORTA, SINANMADI = "Zayıf", "Sınırlı", "Orta", "Henüz sınanmadı"
DUZEYLER = (ZAYIF, SINIRLI, ORTA, SINANMADI)
RENKLER = {ZAYIF: "kirmizi", SINIRLI: "turuncu", ORTA: "yesil", SINANMADI: "gri"}
YORUM_DUSUK, YORUM_YUKSEK, YORUM_AYIRT = "temel çizgiden düşük", "temel çizgiden yüksek", "ayırt edilemiyor"
CIZGI_ADLARI = {"nufus_10dk": "yalnızca nüfus", "poi_10dk": "yalnızca toplam mekân (POI) sayısı"}
# sade ad: profildeki bileşen adı -> ekranda gösterilen ad (yalnızca teknik terim taşıyanlar; diğerleri bolge_birlestir.ETKEN_AD'dan gelir)
GOSTERIM_AD = {"cekim": "beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi)"}
# iş türüne özgü ad (rakip bileşeni her iş türünde kendi rakibini sayar): (iş türü, bileşen) -> ad; rakip adı (işletme türü) -> metinlerde
TUR_GOSTERIM_AD = {("spor_salonu", "rakip"): "çevredeki spor salonu sayısı"}
RAKIP_AD = {"market": "market mağazası", "spor_salonu": "spor salonu"}
TERIMLER = (
    "Aday hücre: yeni işletme için değerlendirilen, yaklaşık 0,1 km²'lik altıgen alan (H3 çözünürlük 9). Bölge, bu hücrelerden oluşan yaklaşık "
    "0,7 km²'lik altıgen bir gruptur (çözünürlük 8); en az 4 aday hücresi olan bölge sıralanır.",
    "Düzey (düşük, orta, yüksek): bölgenin bir etkendeki değerinin, aday hücreler arasındaki sıraya göre üçte birlik dilimi.",
    "Temel çizgi: yalnızca nüfusa ya da yalnızca toplam mekân (POI: işyeri ve hizmet noktası) sayısına bakan basit bir sıralama; "
    "endeks bunlarla karşılaştırıldı.",
    "Spearman katsayısı: iki sıralamanın benzerliği; 1 aynı sıra, 0 ilişkisiz demektir.",
    "Huff yöntemi: nüfusun, uzaklığa ve mağaza çekiciliğine göre mağazalara nasıl dağılacağını gösteren hesap.",
    "Tohum: ağırlık denemelerinin her seferinde aynı biçimde yeniden üretilmesi için sabit tutulan rastgele sayı başlangıcı. "
    "Dosya özeti (SHA-256): bir dosyanın değişip değişmediğini denetlemeye yarayan kısa kimlik.",
)
YAKIN_ESIK = 0.9     # yalnızca "çok yakın" ifadesinin kullanılıp kullanılmayacağını seçer (Spearman >= 0,9); ölçüt ya da karar değildir
SKOR_NOTU = "Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar."
BASLATMA_KOMUTU = ".venv/Scripts/python.exe -I -m streamlit run app/uygulama.py"
YEREL_ADRESLER = ("localhost", "127.0.0.1", "::1")
RAKIP_SECENEKLERI = (("yuksek", "Yüksek (süzgeç yok)"), ("orta", "Orta"), ("dusuk", "Düşük"))


class UygulamaHatasi(RuntimeError):
    """Girdi ya da dosya sorunu; ekran sonuç göstermez ve açık mesaj verir."""


class KaliteHatasi(UygulamaHatasi):
    """Kalite etiketi sonuç dosyasından çıkarılamadı (dosya yok, anahtar yapısı bozuk ya da tanınmayan fark_yorumu)."""


class EksikMaddeHatasi(UygulamaHatasi):
    """Üç maddeden (sıra aralığı, kapsam, kalite etiketi) biri eksik; ekran sonuç göstermez."""


# ---------------------------------------------------------------- yardımcılar
def _kok(kok=None):
    return pathlib.Path(kok) if kok else KOK


def tr_sayi(n):
    """Tam sayı, Türkçe binlik ayracıyla: 1731 -> '1.731'."""
    return f"{int(n):,}".replace(",", ".")


def tr_ondalik(x, n=1):
    return f"{float(x):.{n}f}".replace(".", ",")


def tr_kucuk(s):
    return str(s).replace("İ", "i").replace("I", "ı").lower()


def yasak_bul(metin):
    """Metinde yasak kök varsa listesini döner (Türkçe İ/ı dahil küçük harfe çevirerek)."""
    k = tr_kucuk(metin)
    return [x for x in YASAK_KOKLER if x in k]


def _virgullu(adlar):
    adlar = list(adlar)
    if len(adlar) <= 1:
        return "".join(adlar)
    return ", ".join(adlar[:-1]) + " ve " + adlar[-1]


def yon_adi(isaret):
    """Profil işaretinin yönü: tools/bolge_birlestir.py YON_AD sözlüğünden ('+' yüksek, '-' düşük, 'kumelesme' yüksek). Tanınmayan işaret hata verir."""
    if isaret not in bb.YON_AD:
        raise UygulamaHatasi(f"tanınmayan profil işareti: {isaret!r}; yön yazılamıyor (geçerli: {', '.join(bb.YON_AD)})")
    return bb.YON_AD[isaret]


def gosterim_adi(bilesen, sade_ad, is_turu=None):
    return TUR_GOSTERIM_AD.get((is_turu, bilesen)) or GOSTERIM_AD.get(bilesen, sade_ad)


def rakip_adi(is_turu):
    """Rakibin metinlerdeki adı: market için 'market mağazası', spor salonu için 'spor salonu'; tanımsız iş türünde genel ifade."""
    return RAKIP_AD.get(is_turu, "aynı türden işletme")


def rakip_satiri(deger, rakip_var, is_turu):
    """Karttaki rakip satırı. 0 ise 'veri kaynağında kayıtlı rakip yok'; rakip bileşeni yoksa 'uygulanmaz' (market için bolge_birlestir.rakip_metni ile aynı)."""
    if not rakip_var:
        return "Rakip: uygulanmaz"
    ad = rakip_adi(is_turu)
    if deger is None or deger != deger:
        return "Rakip: bilinmiyor"
    if deger == 0:
        return f"Rakip: veri kaynağında kayıtlı rakip yok (0, çevrede {ad} olmadığı anlamına gelmez)"
    return f"Rakip: veri kaynağında kayıtlı {ad}: {bb._sayi_tr(deger)} (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)"


def sunucu_uyarilari(adres, istatistik):
    """Çalıştırma denetimi: adres localhost değilse ya da kullanım istatistiği açıksa uyarı listesi (boşsa sorun yok). Ayarlar yalnızca proje
    kökünden başlatılınca .streamlit/config.toml'dan okunur."""
    u = []
    if adres not in YEREL_ADRESLER:
        u.append(f"Sunucu adresi yerel (localhost) olarak ayarlı değil (şimdiki ayar: {adres or 'boş, yani bütün ağ arayüzleri'}). "
                 "Uygulama proje klasöründen başlatılmalı: " + BASLATMA_KOMUTU + " (.streamlit/config.toml yalnızca oradan okunur).")
    if istatistik:
        u.append("Kullanım istatistiği gönderimi kapalı değil; .streamlit/config.toml okunmadı. Uygulamayı proje klasöründen başlatın.")
    return u


def is_turu_adi(is_turu):
    return IS_TURU_AD.get(is_turu) or is_turu.replace("_", " ").capitalize()


def kalite_anahtari(is_turu):
    """Sonuç dosyasındaki anahtar: market için tek market endeksi (karar 50); diğerleri kendi adı."""
    return "market_tek" if is_turu == "market" else is_turu


# ---------------------------------------------------------------- şehir ve iş türü listesi (mevcut katmanlardan)
def sehir_listesi(kok=None):
    """[(kod, ad)]: data/uygulama/<şehir>/ altında en az bir katman meta dosyası olan şehirler."""
    d = _kok(kok) / "data" / "uygulama"
    out = []
    if d.is_dir():
        for p in sorted(d.iterdir()):
            if p.is_dir() and any(p.glob("bolge_*_meta.json")):
                try:
                    ad = sh.sehir_bilgi(p.name, yol=_kok(kok) / "config" / "sehirler.json")["ad"]
                except Exception:
                    ad = p.name.capitalize()
                out.append((p.name, ad))
    return out


def is_turu_listesi(sehir, kok=None):
    """[(anahtar, görünen ad)]: üç dosyası (katman, deneme, meta) da bulunan iş türleri; bilinen sıra, sonra alfabetik.
    Yeni bir katman (ör. spor salonu) eklenince kod değişmeden listeye girer."""
    d = _kok(kok) / "data" / "uygulama" / sehir
    bulunan = []
    for p in sorted(d.glob("bolge_*_meta.json")):
        t = p.name[len("bolge_"):-len("_meta.json")]
        if (d / f"bolge_{t}.parquet").is_file() and (d / f"bolge_{t}_deneme.npy").is_file():
            bulunan.append(t)
    sirali = [t for t in IS_TURU_SIRA if t in bulunan] + sorted(t for t in bulunan if t not in IS_TURU_SIRA)
    return [(t, is_turu_adi(t)) for t in sirali]


@functools.lru_cache(maxsize=16)
def _yukle(sehir, is_turu, kok):
    return bb.katman_oku(sehir, is_turu, pathlib.Path(kok))


def katman_yukle(sehir, is_turu, kok=None):
    """Hazır katmanı okur (hesap yok): (katman, deneme matrisi, meta)."""
    try:
        return _yukle(sehir, is_turu, str(_kok(kok)))
    except (BolgeHatasi, FileNotFoundError, ValueError) as h:
        raise UygulamaHatasi(f"{is_turu_adi(is_turu)} katmanı okunamadı: {h}") from h


def ilce_secenekleri(meta):
    """(seçilebilir, seçilemez). Seçilebilir: [{'pcode','ad','durum','kapsama_orani','siralanan'}] (ad sırasıyla); seçilemez: hiç
    kapsanmayan ilçelerin adları (durum 'yok'; karar 6, 17)."""
    sec, yok = [], []
    for i in meta["ilceler"]:
        if i["durum"] == "yok":
            yok.append(i["ad"])
        else:
            sec.append({"pcode": i["pcode"], "ad": i["ad"], "durum": i["durum"], "kapsama_orani": float(i["kapsama_orani"]),
                        "siralanan": int(i["siralanan_bolge_sayisi"])})
    sec.sort(key=lambda r: tr_kucuk(r["ad"]).translate(str.maketrans("çğıöşü", "cgiosu")))
    return sec, sorted(yok)


# ---------------------------------------------------------------- kalite etiketi (sonuç dosyasından)
def _oku_json(yol):
    return json.loads(pathlib.Path(yol).read_text(encoding="utf-8"))


def _kalite_kontrolu(anahtar, sehir, kok):
    """İsteğe bağlı veri tanımı kalite kontrolü sonucu (6.2b; karar 53, 55): models/kalite_kontrol_<anahtar>_<şehir>.json.
    Zorunlu: ornek, esik. 'uygun' sayısı varsa tam sonuçtur; 'uygun' null ise yalnızca üst sınır ('uygun_en_cok') bilinir (etiketlenmeyen satır
    var). Üst sınır eşiğe ulaşıyorsa (ya da 'gecti' true ise) geçip geçmediği bilinmiyor demektir: açık hata. İsteğe bağlı: etiket_kaynagi.
    Dosya yoksa None."""
    yol = kok / "models" / f"kalite_kontrol_{anahtar}_{sehir}.json"
    if not yol.is_file():
        return None
    d = _oku_json(yol)
    try:
        ornek, esik = int(d["ornek"]), int(d["esik"])
        uygun = None if d.get("uygun") is None else int(d["uygun"])
        en_cok = uygun if uygun is not None else int(d["uygun_en_cok"])
    except (KeyError, TypeError, ValueError) as h:
        raise KaliteHatasi(f"kalite kontrolü dosyası okunamadı ({yol.name}): ornek, esik ve uygun (ya da uygun null iken uygun_en_cok) gerekli") from h
    if uygun is None and (en_cok >= esik or d.get("gecti") is True):
        raise KaliteHatasi(f"{yol.name}: 'uygun' bilinmiyor ve üst sınır ({en_cok}) eşiğe ({esik}) ulaşıyor; kontrolün geçip geçmediği bilinmiyor, "
                           "etiket gösterilmez")
    kaynak = d.get("etiket_kaynagi")
    return {"uygun": uygun, "en_cok": en_cok, "ornek": ornek, "esik": esik, "etiket_kaynagi": kaynak if isinstance(kaynak, str) and kaynak else None,
            "dosya": yol.relative_to(kok).as_posix()}


MAKULLUK_NOTU = "Bu kontrol bir makullük testidir; sonuç ileride insan kontrolüyle değişebilir."


def _kontrol_satirlari(kk):
    """Kalite kontrolünün etiket kaynağı (dosyadan) ve makullük notu."""
    out = []
    if kk["etiket_kaynagi"]:
        out.append(bb._buyuk_ilk(kk["etiket_kaynagi"]).rstrip(".") + ".")
    out.append(MAKULLUK_NOTU)
    return out


def _nufus_yakinligi(anahtar, sehir, kok):
    """Endeksin yalnızca-nüfus sıralamasına yakınlığı (Spearman): models/endeks_ozet_<anahtar>_<şehir>.json 'olcumler.yalniz_nufus_10dk.spearman'
    ya da models/endeks_ek_olcum_<anahtar>_<şehir>.json 'yalniz_nufus_10dk.spearman'. Dosya ya da alan yoksa None. Değer elle yazılmaz."""
    for ad, yol_alan in ((f"endeks_ozet_{anahtar}_{sehir}.json", ("olcumler", "yalniz_nufus_10dk", "spearman")),
                         (f"endeks_ek_olcum_{anahtar}_{sehir}.json", ("yalniz_nufus_10dk", "spearman"))):
        yol = kok / "models" / ad
        if not yol.is_file():
            continue
        try:
            v = _oku_json(yol)
            for k in yol_alan:
                v = v[k]
            return float(v), yol.relative_to(kok).as_posix()
        except (KeyError, TypeError, ValueError):
            continue
    return None


def _spearman_satiri(e, esik):
    a = e["aralik"]
    return (f"İstasyon yolcu sayısıyla yaya akışı uyumu (Spearman katsayısı): {tr_ondalik(e['spearman'], 4)} "
            f"(yüzde 95 aralığı: {tr_ondalik(a['alt'], 3)} ile {tr_ondalik(a['ust'], 3)}); {tr_ondalik(esik, 1)} eşiği: {e['karar']}.")


def kalite_etiketi(is_turu, sehir="istanbul", kok=None):
    """İş türü kalite etiketi: sonuç dosyalarından her çağrıda çıkarılır (görev 6.2 'İş türü kalite etiketi' kuralı).
    Dönüş: {'anahtar','duzey','renk','metin','ek_satirlar','spearman','kaynaklar'}. Dosya yoksa ya da tanınmayan değer gelirse KaliteHatasi."""
    kok = _kok(kok)
    anahtar = kalite_anahtari(is_turu)
    gy_yol = kok / "models" / f"geriye_test_market_tek_{sehir}.json"
    if not gy_yol.is_file():
        raise KaliteHatasi(f"kalite etiketi için sonuç dosyası yok: {gy_yol.name}")
    gy = _oku_json(gy_yol)
    try:
        endeksler = gy["yaya_akisi"]["endeks"]
        esik = float(gy["meta"]["esik"])
    except (KeyError, TypeError, ValueError) as h:
        raise KaliteHatasi(f"sonuç dosyasının yapısı beklenenden farklı ({gy_yol.name})") from h
    kk = _kalite_kontrolu(anahtar, sehir, kok)
    e = endeksler.get(anahtar)
    kaynaklar = [gy_yol.relative_to(kok).as_posix()]
    ek = []
    spearman = None
    if e is not None:
        try:
            spearman = {"nokta": float(e["spearman"]), "alt": float(e["aralik"]["alt"]), "ust": float(e["aralik"]["ust"]), "karar": e["karar"]}
            ek.append(_spearman_satiri(e, esik))
        except (KeyError, TypeError, ValueError) as h:
            raise KaliteHatasi(f"{anahtar}: Spearman alanları okunamadı") from h

    duzey, metin = None, None
    if kk is not None and kk["en_cok"] < kk["esik"]:
        duzey = ZAYIF
        sonuc = f"{kk['uygun']}/{kk['ornek']}" if kk["uygun"] is not None else f"en çok {kk['en_cok']}/{kk['ornek']}"
        metin = f"Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde {kk['esik']}/{kk['ornek']} eşiğini geçmedi ({sonuc})."
        ek.extend(_kontrol_satirlari(kk))
        kaynaklar.append(kk["dosya"])
    elif e is None:
        duzey = SINANMADI
        metin = ("Yalnızca endeks. Bu iş türü istasyon yolcu testine girmedi; "
                 "göreli, doğrulanmamış bir ön eleme göstergesidir.")
        if kk is not None:
            ek.append(f"Veri tanımı kalite kontrolü: {kk['uygun']}/{kk['ornek']} (eşik {kk['esik']}); bu sonuç endeksin iyi olduğunu göstermez.")
            ek.extend(_kontrol_satirlari(kk))
            kaynaklar.append(kk["dosya"])
    else:
        tc = e.get("temel_cizgi") or {}
        yorumlar = {k: (v or {}).get("fark_yorumu") for k, v in tc.items()}
        if not yorumlar:
            raise KaliteHatasi(f"{anahtar}: temel çizgi karşılaştırması sonuç dosyasında yok")
        for k, v in yorumlar.items():
            if v not in (YORUM_DUSUK, YORUM_YUKSEK, YORUM_AYIRT):
                raise KaliteHatasi(f"{anahtar}/{k}: tanınmayan fark_yorumu değeri: {v!r}; etiket gösterilmez")
        dusuk = [CIZGI_ADLARI.get(k, k) for k, v in yorumlar.items() if v == YORUM_DUSUK]
        ayirt = [CIZGI_ADLARI.get(k, k) for k, v in yorumlar.items() if v == YORUM_AYIRT]
        if dusuk:
            duzey = ZAYIF
            metin = ("Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerin altında kaldı: "
                     f"{_virgullu(dusuk)}.")
        elif ayirt:
            duzey = SINIRLI
            metin = ("Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerden ayırt edilemedi: "
                     f"{_virgullu(ayirt)}.")
        else:
            duzey = ORTA
            metin = "Yalnızca endeks. İstasyon yolcu sayısıyla uyumu basit temel çizgilerden yüksek."
            if spearman["nokta"] < esik:
                metin += f" {tr_ondalik(esik, 1)} eşiğini geçmedi."
        if kk is not None:
            ek.append(f"Veri tanımı kalite kontrolü: {kk['uygun']}/{kk['ornek']} (eşik {kk['esik']}).")
            ek.extend(_kontrol_satirlari(kk))
            kaynaklar.append(kk["dosya"])

    if e is None:
        ek.append("Yaya akışı testi: henüz sınanmadı.")
    # yalnızca bilgi (düzeyi belirlemez): merkezilik temel çizgisi, sonradan eklenen bilgi amaçlı karşılaştırma
    mk_yol = kok / "models" / f"merkezilik_temel_cizgi_{sehir}.json"
    if e is not None and mk_yol.is_file():
        try:
            v = _oku_json(mk_yol)["yaya_akisi"]["nokta"].get(f"merkezilik:{is_turu}")
        except (KeyError, TypeError, ValueError):
            v = None
        if v is not None:
            ek.append(f"Bilgi (düzeyi belirlemez): yalnızca merkezilik temel çizgisinin Spearman katsayısı {tr_ondalik(v, 4)}; "
                      "sonradan eklenen bilgi amaçlı karşılaştırma (yaya sonuçları bilindikten sonra hesaplandı).")
            kaynaklar.append(mk_yol.relative_to(kok).as_posix())
    # market: yerleşim modeli notu (yalnızca market)
    if is_turu == "market":
        ys_yol = kok / "models" / f"yerlesim_{sehir}_market.json"
        if ys_yol.is_file():
            try:
                f = _oku_json(ys_yol)["bootstrap"]["fark"]["ana_eksi_nufus"]
                lo, hi = float(f["p2_5"]), float(f["p97_5"])
            except (KeyError, TypeError, ValueError) as h:
                raise KaliteHatasi(f"{ys_yol.name}: bootstrap.fark.ana_eksi_nufus okunamadı") from h
            aralik = f"(fark aralığı: {tr_ondalik(lo, 3)} ile {tr_ondalik(hi, 3)})"
            if lo <= 0 <= hi:
                ek.append(f"Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi. {aralik}")
            elif lo > 0:
                ek.append(f"Yerleşim modeli nüfusa göre sıralamadan daha yüksek uyum gösterdi {aralik}.")
            else:
                ek.append(f"Yerleşim modeli nüfusa göre sıralamadan daha düşük uyum gösterdi {aralik}.")
            kaynaklar.append(ys_yol.relative_to(kok).as_posix())
    return {"anahtar": anahtar, "duzey": duzey, "renk": RENKLER[duzey], "metin": metin, "ek_satirlar": ek, "spearman": spearman,
            "kaynaklar": kaynaklar}


# ---------------------------------------------------------------- ekran verisi
def sira_metni(b, filtre_var):
    """Kart sırası: süzgeç yoksa 'Sıra 2 (ağırlıklar değişince 1-9)'; süzgeç varsa 'N bölge içinde' eklenir."""
    if filtre_var:
        return f"Sıra {b['sira']} ({tr_sayi(b['kume_bolge_sayisi'])} bölge içinde; ağırlıklar değişince {b['sira_alt']}-{b['sira_ust']})"
    return f"Sıra {b['sira']} (ağırlıklar değişince {b['sira_alt']}-{b['sira_ust']})"


def sehir_sira_metni(b, sehir_bolge_sayisi):
    return (f"Şehir genelinde sıra {tr_sayi(b['sehir_sira'])} ({tr_sayi(sehir_bolge_sayisi)} bölge içinde; "
            f"ağırlıklar değişince {tr_sayi(b['sehir_sira_alt'])}-{tr_sayi(b['sehir_sira_ust'])})")


def kapsam_satirlari(b, ilce_durum):
    """Kartın ilçelerinin kapsam durumu. Kısmi kapsamlı ilçe için oranla uyarı; tam kapsam için bilgi satırı. ilce_durum: pcode -> ilçe kaydı."""
    satirlar, uyari = [], False
    for i in b["ilceler"]:
        r = ilce_durum.get(i["pcode"])
        if r is None:
            raise EksikMaddeHatasi(f"ilçe kaydı yok: {i['pcode']}")
        oran = f"%{tr_ondalik(100 * float(r['kapsama_orani']), 1)}"
        if r["durum"] == "kismi":
            uyari = True
            satirlar.append(f"{r['ad']}: kısmi kapsam (kapsama oranı {oran}; ilçe alanının yalnızca bu kadarı analiz alanında). "
                            "Bu ilçedeki sıralama eksik veriye dayanır.")
        else:
            satirlar.append(f"{r['ad']}: ilçe analiz alanında tam kapsanıyor (kapsama oranı {oran}).")
    return satirlar, uyari


def etken_metni(e, is_turu=None):
    """Neden önerildi satırı: düzey (bölgedeki durum) ve yön (genel kural) ayrı cümleler. bolge_birlestir etkeninden okunur."""
    ad = gosterim_adi(e["bilesen"], e["ad"], is_turu)
    return f"{bb._buyuk_ilk(ad)}: bu bölgede düzeyi {e['seviye']}. Genel olarak {yon_adi(e['isaret'])} olması skoru artırır."


def _kart(i, b, s, meta, filtre_var, ilce_durum, is_turu, ozel_notlar):
    kapsam, uyari = kapsam_satirlari(b, ilce_durum)
    coklu = len(b["ilceler"]) > 1
    ilce_metni = f"İlçe: {b['ilce']}"
    if coklu:
        ilce_metni += " (bölge birden çok ilçeye uzanıyor: " + ", ".join(f"{x['ad']} {x['hucre']} hücre" for x in b["ilceler"]) + ")"
    return {
        "no": i, "bolge": b["bolge"], "lat": b["lat"], "lng": b["lng"], "skor": b["skor"], "aday_hucre": b["aday_hucre"],
        "baslik": f"{i}. öneri: {b['ilce']}",
        "sira": b["sira"], "sira_alt": b["sira_alt"], "sira_ust": b["sira_ust"], "kume_bolge_sayisi": b["kume_bolge_sayisi"],
        "sira_metni": sira_metni(b, filtre_var),
        "sehir_sira_metni": sehir_sira_metni(b, s["sehir_bolge_sayisi"]) if filtre_var else None,
        "aralik_notu": ARALIK_NOTU,
        "skor_metni": f"Bölge endeksi: {tr_ondalik(b['skor'], 1)} (0-100, göreli). {SKOR_NOTU}",
        "aday_hucre_metni": f"Bölge {b['aday_hucre']} aday hücreden oluşuyor (sıralanması için en az {bb.ASGARI_HUCRE} gerekir).",
        "sehir_sira": b["sehir_sira"], "sehir_sira_alt": b["sehir_sira_alt"], "sehir_sira_ust": b["sehir_sira_ust"],
        "sehir_bolge_sayisi": s["sehir_bolge_sayisi"],
        "ilce": b["ilce"], "ilce_metni": ilce_metni, "ilce_coklu": coklu,
        "kapsam": kapsam, "kapsam_uyarisi": uyari,
        "rakip_metni": rakip_satiri(b["rakip_degeri"], meta["rakip_bileseni_var"], is_turu),
        "ozel_notlar": list(ozel_notlar),
        "etkenler": [etken_metni(e, is_turu) for e in b["etkenler"]],
        "etken_ayrinti": [{"bilesen": e["bilesen"], "ad": e["ad"], "seviye": e["seviye"], "isaret": e["isaret"], "yon": yon_adi(e["isaret"])}
                          for e in b["etkenler"]],
    }


def _veri_surumu(meta, sehir):
    ov = (meta.get("rakip_notu") or {}).get("veri_surumu") or sh.VARSAYILAN_OVERTURE_SURUM
    return (f"Veri sürümü: Overture Places {ov}; WorldPop R2025A ({sh.VARSAYILAN_WORLDPOP_YIL}); VIIRS gece ışığı Annual VNL V2.2 (2025); "
            f"ilçe sınırları HDX COD-AB v01 (2022-01-01); bölge katmanı: {tr_sayi(meta['deneme'])} ağırlık denemesi (ağırlıklar "
            f"{tr_ondalik(meta['agirlik_araligi'][0], 1)}-{tr_ondalik(meta['agirlik_araligi'][1], 1)} katı arasında rastgele değiştirildi; "
            f"tohum {meta['seed']}); endeks dosyası özeti (SHA-256, ilk 12 hane): {meta['endeks_sha256'][:12]}.")


def filtre_ozeti(s, meta, ilce_adlari, is_turu=None):
    """Sonuç başlığının altındaki süzgeç açıklaması."""
    parcalar = []
    if s["ilceler"]:
        parcalar.append(f"İlçe süzgeci: {', '.join(ilce_adlari)} ({tr_sayi(s['ilce_secili_bolge_sayisi'])} sıralanan bölge)")
    else:
        parcalar.append("İlçe süzgeci yok (bütün şehir)")
    if not meta["rakip_bileseni_var"]:
        parcalar.append("Rakip toleransı bu iş türünde uygulanmaz")
    elif s["rakip_toleransi_durumu"] == "uygulandı":
        parcalar.append(f"Rakip toleransı {s['rakip_toleransi']}: {tr_sayi(s['elenen_bolge_sayisi'])} bölge listelenmedi "
                        f"(aday hücrelerin ortanca {rakip_adi(is_turu)} sayısı {tr_ondalik(s['rakip_esigi'], 1)} değerini aşan bölgeler)")
    else:
        parcalar.append(f"Rakip toleransı {s['rakip_toleransi']} (süzgeç yok)")
    return "; ".join(parcalar) + "."


def sorgula(sehir, is_turu, *, ilce_adlari=None, rakip_toleransi="yuksek", kok=None, ilk=bb.ILK_N):
    """Seçimden ekran verisine. bolge_birlestir.sorgu'nun sonucunu aynen kullanır. Hata durumları: UygulamaHatasi (kapsanmayan ilçe,
    bilinmeyen ilçe, katman yok), BolgeHatasi (toleransın tanınmaması), KaliteHatasi, EksikMaddeHatasi. Boş sonuç hata değildir."""
    kok = _kok(kok)
    kat, den, meta = katman_yukle(sehir, is_turu, kok)
    ilce_adlari = [a for a in (ilce_adlari or []) if a]
    pcodes = None
    if ilce_adlari:
        tablo = meta["ilceler"]
        pcodes = []
        for a in ilce_adlari:
            try:
                p = bb.ilce_coz(tablo, a)
            except BolgeHatasi as h:
                raise UygulamaHatasi(f"Bilinmeyen ilçe: {a}") from h
            kayit = next(r for r in tablo if r["pcode"] == p)
            if kayit["durum"] == "yok":
                raise UygulamaHatasi(f"{kayit['ad']} ilçesi analiz alanının dışında kalıyor ve hiç kapsanmıyor; seçilemez.")
            pcodes.append(p)
    s = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pcodes, rakip_toleransi=rakip_toleransi, ilk=ilk)
    return ekran_olustur(s, meta, sehir, is_turu, ilce_adlari, kok)


def ekran_olustur(s, meta, sehir, is_turu, ilce_adlari, kok=None):
    kok = _kok(kok)
    kalite = kalite_etiketi(is_turu, sehir, kok)
    ilce_durum = {r["pcode"]: r for r in meta["ilceler"]}
    filtre_var = bool(s["ilceler"]) or s["rakip_toleransi_durumu"] == "uygulandı"
    ozel = []                                        # iş türüne özgü kart notları (sonuç dosyalarından; elle yazılmaz)
    yak = _nufus_yakinligi(kalite_anahtari(is_turu), sehir, kok)
    if yak:
        v = tr_ondalik(yak[0], 3)
        ozel.append(f"Bu endeks nüfus sıralamasına çok yakın (Spearman {v})." if yak[0] >= YAKIN_ESIK
                    else f"Bu endeksin yalnızca nüfusa göre sıralamayla benzerliği: Spearman {v}.")
        ozel.append("Spearman: iki sıralamanın benzerliği; 1'e yakınsa iki sıralama neredeyse aynıdır.")
    kartlar = [_kart(i, b, s, meta, filtre_var, ilce_durum, is_turu, ozel) for i, b in enumerate(s["bolgeler"], 1)]
    kapsam_ozet = []
    for k in kartlar:
        for satir in k["kapsam"]:
            if satir not in kapsam_ozet:
                kapsam_ozet.append(satir)
    try:
        sehir_adi = sh.sehir_bilgi(sehir, yol=kok / "config" / "sehirler.json")["ad"]
    except Exception:
        sehir_adi = sehir.capitalize()
    ekran = {
        "sehir": sehir, "sehir_adi": sehir_adi, "is_turu": is_turu, "is_turu_adi": is_turu_adi(is_turu),
        "ilce_adlari": list(ilce_adlari), "rakip_toleransi": s["rakip_toleransi"], "rakip_bileseni_var": bool(meta["rakip_bileseni_var"]),
        "bos": bool(s["bos"]), "mesaj": s["mesaj"],
        "kume_bolge_sayisi": s["kume_bolge_sayisi"], "sehir_bolge_sayisi": s["sehir_bolge_sayisi"],
        "elenen_bolge_sayisi": s["elenen_bolge_sayisi"], "filtre_var": filtre_var,
        "filtre_ozeti": filtre_ozeti(s, meta, ilce_adlari, is_turu),
        "kartlar": kartlar, "kalite": kalite,
        "kapsam": kapsam_ozet,
        "agirlik_etiketi": AGIRLIK_ETIKETI,
        "agirliklar": [{"bilesen": b["ad"], "ad": gosterim_adi(b["ad"], b["sade_ad"], is_turu), "isaret": b["isaret"], "agirlik": b["agirlik"],
                        "yon": yon_adi(b["isaret"]), "yon_metni": f"{yon_adi(b['isaret'])} olması skoru artırır"} for b in meta["bilesenler"]],
        "terimler": list(TERIMLER),
        "rakip_notu": (meta.get("rakip_notu") or {}).get("metin") if is_turu == "market" else None,     # BİM notu yalnızca market (karar 50)
        "ozel_notlar": ozel,
        "notlar": {"sinirlilik": SINIRLILIK_NOTU, "sinirlilik_ek": (f"{is_turu_adi(is_turu)} bu teste girmedi." if kalite["spearman"] is None else None), "karar39": KARAR39_NOTU, "kira_butce": KIRA_BUTCE_NOTU, "aralik": ARALIK_NOTU,
                   "veri_surumu": _veri_surumu(meta, sehir), "atif": list(ATIF_SATIRLARI), "osm": OSM_ATFI},
    }
    ucmadde_denetle(ekran)
    return ekran


def ucmadde_denetle(ekran):
    """Kapı 6: her sonuç ekranında üç madde. Biri eksikse EksikMaddeHatasi (ekran sonuç göstermez). Sınırlılık notu ve ilgili
    zorunlu notlar da burada denetlenir."""
    k = ekran.get("kalite") or {}
    if k.get("duzey") not in DUZEYLER or not k.get("metin"):
        raise EksikMaddeHatasi("iş türü kalite etiketi eksik")
    n = ekran.get("notlar") or {}
    for ad in ("sinirlilik", "karar39", "kira_butce", "aralik", "veri_surumu", "atif", "osm"):
        if not n.get(ad):
            raise EksikMaddeHatasi(f"zorunlu not eksik: {ad}")
    if n["sinirlilik"] != SINIRLILIK_NOTU:
        raise EksikMaddeHatasi("sınırlılık notu aynen yazılmalı")
    if k.get("spearman") is None and not n.get("sinirlilik_ek"):
        raise EksikMaddeHatasi("yaya akışı testine girmeyen iş türünde 'bu teste girmedi' notu eksik")
    if not ekran.get("agirlik_etiketi"):
        raise EksikMaddeHatasi("ağırlık etiketi eksik")
    if ekran.get("bos"):
        if ekran.get("kartlar"):
            raise EksikMaddeHatasi("boş sonuçta kart olamaz")
        return
    if not ekran.get("kartlar") or not ekran.get("kapsam"):
        raise EksikMaddeHatasi("kapsam bilgisi eksik")
    for kart in ekran["kartlar"]:
        m = kart.get("sira_metni") or ""
        if "ağırlıklar değişince" not in m or kart.get("sira_alt") is None or kart.get("sira_ust") is None:
            raise EksikMaddeHatasi("sıra aralığı kartı eksik")
        if kart.get("aralik_notu") != ARALIK_NOTU:
            raise EksikMaddeHatasi("sıra aralığı notu eksik")
        if ekran["filtre_var"] and not (kart.get("sehir_sira_metni") and "bölge içinde" in m):
            raise EksikMaddeHatasi("süzgeçli sırada 'N bölge içinde' ve şehir sırası birlikte yazılmalı")
        if not kart.get("kapsam"):
            raise EksikMaddeHatasi("kartta kapsam bilgisi eksik")
        if kart["kapsam_uyarisi"] and not any("kapsama oranı" in x for x in kart["kapsam"]):
            raise EksikMaddeHatasi("kısmi kapsam uyarısı kapsama oranını taşımalı")


# ---------------------------------------------------------------- metin dökümü, CSV, KML
def dis_aktarim_notlari(ekran):
    """CSV ve KML başlığındaki ortak notlar (sınırlılık, kalite etiketi, aralık, veri sürümü, atıflar)."""
    k = ekran["kalite"]
    n = ekran["notlar"]
    satirlar = [
        f"{ekran['sehir_adi']} / {ekran['is_turu_adi']}: göreli ön eleme ve sıralama çıktısı (açıklanabilir endeks).",
        ekran["filtre_ozeti"],
        f"İş türü kalite etiketi: {k['duzey']}. {k['metin']}",
        *k["ek_satirlar"],
        n["aralik"], ekran["agirlik_etiketi"] + ".", "Bölge endeksi: " + SKOR_NOTU, *ekran["terimler"],
        n["sinirlilik"], *([n["sinirlilik_ek"]] if n.get("sinirlilik_ek") else []), n["karar39"], n["kira_butce"], *ekran["ozel_notlar"],
        n["veri_surumu"], *n["atif"],
    ]
    if ekran.get("rakip_notu"):
        satirlar.append(ekran["rakip_notu"])
    return satirlar


def csv_olustur(ekran):
    """CSV metni (UTF-8; '#' ile başlayan başlık satırları notları taşır). Ad içeren sütun yok."""
    o = io.StringIO()
    for s in dis_aktarim_notlari(ekran):
        o.write("# " + s + "\n")
    w = csv.writer(o, lineterminator="\n")
    w.writerow(["suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi",
                "sehir_sira", "sehir_sira_alt", "sehir_sira_ust", "sehir_bolge_sayisi", "ilce", "kapsam", "aday_hucre",
                "bolge_endeksi_0_100", "enlem", "boylam", "bolge_kodu_h3", "rakip", "etken_1", "etken_2", "etken_3", "aralik_notu"])
    for k in ekran["kartlar"]:
        et = (k["etkenler"] + ["", "", ""])[:3]
        w.writerow([k["sira"], k["sira_alt"], k["sira_ust"], k["kume_bolge_sayisi"], k["sehir_sira"], k["sehir_sira_alt"], k["sehir_sira_ust"],
                    k["sehir_bolge_sayisi"], k["ilce"], " | ".join(k["kapsam"]), k["aday_hucre"], round(k["skor"], 2), round(k["lat"], 6),
                    round(k["lng"], 6), k["bolge"], k["rakip_metni"], *et, ARALIK_NOTU])
    return o.getvalue()


def kml_olustur(ekran):
    """KML metni: her bölge için altıgen çokgen ve açıklama (sıra, aralık, kapsam, neden önerildi) + belge notları."""
    belge = "\n".join(dis_aktarim_notlari(ekran))
    p = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2">', "<Document>",
         f"<name>{escape(ekran['sehir_adi'] + ' / ' + ekran['is_turu_adi'])}</name>",
         f"<description>{escape(belge)}</description>"]
    for k in ekran["kartlar"]:
        halka = list(h3.cell_to_boundary(k["bolge"]))
        halka.append(halka[0])
        koord = " ".join(f"{lng:.6f},{lat:.6f},0" for lat, lng in halka)
        acik = [k["sira_metni"]] + ([k["sehir_sira_metni"]] if k["sehir_sira_metni"] else []) + [k["aralik_notu"], k["skor_metni"],
                                                                                              k["ilce_metni"], *k["kapsam"],
                                                                                              k["rakip_metni"],
                                                                                              "Skora en çok katkı veren etkenler:", *k["etkenler"], *k["ozel_notlar"]]
        p += ["<Placemark>", f"<name>{escape('Sıra ' + str(k['sira']) + ' - ' + k['ilce'])}</name>",
              f"<description>{escape(chr(10).join(acik))}</description>",
              f"<Polygon><outerBoundaryIs><LinearRing><coordinates>{koord}</coordinates></LinearRing></outerBoundaryIs></Polygon>",
              "</Placemark>"]
    p += ["</Document>", "</kml>"]
    return "\n".join(p) + "\n"


def tum_metin(ekran):
    """Ekran verisindeki bütün metinler (yasak ifade taraması için): iç içe sözlük ve listelerdeki her metin."""
    out = []

    def gez(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for v in x.values():
                gez(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                gez(v)
    gez(ekran)
    return "\n".join(out)


# ---------------------------------------------------------------- kullanım kaydı (yalnızca yerel, git dışı)
def kullanim_yolu(kok=None):
    return _kok(kok) / "data" / "uygulama" / "kullanim"


def kullanim_kaydet(ekran, kok=None, simdi=None):
    """Tarih, iş türü, ilçe süzgeci ve dönen bölgeler; kişisel bilgi yok. Yalnızca yerel, git dışı (data/uygulama/ .gitignore'da)."""
    simdi = simdi or datetime.datetime.now()
    d = kullanim_yolu(kok)
    d.mkdir(parents=True, exist_ok=True)
    kayit = {"tarih": simdi.strftime("%Y-%m-%d %H:%M:%S"), "sehir": ekran["sehir"], "is_turu": ekran["is_turu"],
             "ilce_suzgeci": ekran["ilce_adlari"] or None, "rakip_toleransi": ekran["rakip_toleransi"],
             "donen_bolgeler": [{"sira": k["sira"], "bolge": k["bolge"]} for k in ekran["kartlar"]]}
    yol = d / f"kullanim_{simdi.strftime('%Y-%m')}.jsonl"
    with open(yol, "a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    return yol
