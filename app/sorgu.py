"""Faz 6.2 ve 6.2d: uygulama mantığı (Streamlit'ten bağımsız; görevler: tasks/faz6-uygulama.md, tasks/faz6-sade-arayuz.md; karar 56).

Bu modül HESAP YAPMAZ: 6.1'in hazır katmanlarını (data/uygulama/<şehir>/bolge_<iş türü>.parquet, _deneme.npy, _meta.json) ve sonuç
JSON'larını okur; sorgu mantığı tools/bolge_birlestir.py'deki `sorgu` ve `ilce_coz` fonksiyonlarıdır (yeniden yazılmadı).
Karar 64, 65: hangi şehir ve iş türü sonucunun gizleneceği config/sonuc_gosterim.json dosyasından okunur (`sonuc_kurali`).
Kalite etiketi her çağrıda models/geriye_test_market_tek_<şehir>.json dosyasından çıkarılır; koda elle yazılmaz.
Faz 6.4 (karar 59, 60): yaya akışı testinin durumu şehir başına config/sehirler.json 'uygulama' kaydında AÇIK yazılır (tools/sehir.py `uygulama_kaydi`).
Testi yapılamayan şehirde (Sakarya) etiket "Henüz sınanmadı" olur, İstanbul'un sınama sonuçları okunmaz ve gösterilmez.
Göreli endekstir; yaya sayısı ya da satış tahmini değildir. Kira ve bütçe bilgisi içermez.

Her sonuç ekranında üç madde bulunmak zorundadır (sıra aralığı kartı, kapsam bilgisi, iş türü kalite etiketi): `ucmadde_denetle`
biri eksikse EksikMaddeHatasi atar ve ekran sonuç göstermez.

6.2d: ekranda görünen metin sadedir (kart gerekçesi, sıra cümlesi, rakip cümlesi, kalite açıklaması, sade sınırlılık notu); teknik ve tam
metinler aynı veri yapısında ayrı alanlarda durur (kapalı bölümler, CSV ve KML). Hesap, veri ve kalite düzeyi kuralı değişmedi."""
import csv
import datetime
import functools
import io
import json
import pathlib
import re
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

ATIF_IBB = ATIF_SATIRLARI[4]            # yalnızca İBB verisinin kullanıldığı şehirde (kaynaklar listesinde "ibb")
KAYNAK_ADLARI = {"overture": "Overture Maps Foundation (mekânlar)", "worldpop": "WorldPop (nüfus, CC BY 4.0)",
                 "viirs": "NOAA/EOG VIIRS (gece ışığı)", "ibb": "İBB Açık Veri (raylı sistem yolcu sayıları)"}


def kaynak_satiri(kaynaklar):
    """Görünür kaynak satırı (karar 58), şehir kaydındaki 'kaynaklar' listesine göre: yalnızca o şehrin ekranında kullanılan kaynaklar."""
    bilinmeyen = [k for k in kaynaklar if k not in KAYNAK_ADLARI]
    if bilinmeyen:
        raise UygulamaHatasi(f"bilinmeyen kaynak anahtarı: {bilinmeyen}")
    return "Veri kaynakları: " + ", ".join(KAYNAK_ADLARI[k] for k in kaynaklar) + f"; harita {OSM_ATFI}. Ayrıntı aşağıda."


def atif_satirlari(kaynaklar):
    """Tam atıf satırları; İBB satırı yalnızca kaynaklarda 'ibb' varsa."""
    return [s for s in ATIF_SATIRLARI if s != ATIF_IBB or "ibb" in kaynaklar]


IS_TURU_AD = {"market": "Market", "kafe_restoran": "Kafe/Restoran", "ticari_ofis": "Ofis", "yazilim_ofisi": "Yazılım ofisi",
              "spor_salonu": "Spor salonu"}                # sade adlar (karar 56, ilke a); kodlar değişmedi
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
    "0,8 km²'lik altıgen bir gruptur (çözünürlük 8); en az 4 aday hücresi olan bölge sıralanır.",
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
RAKIP_SECENEKLERI = (("yuksek", "Fark etmez"), ("orta", "Orta düzeyde olabilir"), ("dusuk", "Az olsun"))   # anahtar: bolge_birlestir toleransı
ADET_SECENEKLERI = (3, 10, 20)                          # "Daha fazla bölge göster"

# ---- sade metinler (karar 56 ve tasks/faz6-sade-arayuz.md)
SADE_NOT = ("Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Raylı sistem (metro, tramvay, Marmaray ve diğer "
            "hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.")
# karar 58: görünür kaynak satırı (içerik ATTRIBUTION.md'deki dört veri kaynağı bölümü + harita zemini; testle karşılaştırılır)
KAYNAK_SATIRI = ("Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri "
                 "(raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda.")     # İstanbul; şehre göre kaynak_satiri(...)
# yaya akışı testi yapılamayan şehirde sade not (karar 59): ilk cümle + şehrin görünür notu (config) + son cümle
SADE_ILK = "Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir."
SADE_SON = "Son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez."
KARAR39_NOTU_KISA = 'Endeks göreli bir "ilgili insan yoğunluğu" göstergesidir; bu şehir için yerleşim modeli kurulmadı.'
YAYA_YOK_KALITE_METNI = "Yalnızca endeks. Bu şehirde yaya akışı testi yapılamadı ({gerekce}); göreli, doğrulanmamış bir ön eleme göstergesidir."
YAYA_YOK_ACIKLAMA = "Bu şehirde yaya akışı testi yapılamadı; sonuçlar yalnızca kaba bir ön elemedir."
SADE_NOT_NUFUS = "Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın."
YONLENDIRME = "Başlamak için yukarıdan ne açmak istediğinizi seçin."
KAPSAM_TAM_SUZGECLI = "Seçilen yerin verisi tam."
KAPSAM_TAM_SUZGECSIZ = "Gösterilen bölgelerin verisi tam."
# Kayıtlı mekân verisi eksik olduğu bilinen şehirde (şehir kaydında poi_kapsam_dosyasi; Sakarya) "verisi tam" cümlesi daraltılır: ilçe kapsamı tanım gereği
# tamdır, kayıtlı mekân verisi için bunu söylemek yanlış okunur. Cümle, notun ekranda sonuçların altında durduğu düzene göre "aşağıdaki nota" der.
KAPSAM_TAM_MEKAN_EKSIK_SUZGECLI = "Seçilen yerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)."
KAPSAM_TAM_MEKAN_EKSIK_SUZGECSIZ = "Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)."
KAPSAM_TAM_MEKAN_EKSIK_DOSYA = "Dosyadaki bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (dosyadaki sınırlılık notuna bakın)."
RAKIP_YOK_CUMLESI = "Rakip sayısı bu iş türünde hesaba katılmıyor."
RAKIP_SORUSU_YOK = "Bu iş türünde rakip sayısı hesaba katılmıyor."
HATA_BOS = "Bu seçimlere uyan bölge bulunamadı. Ne yapabilirsiniz: rakip sorusunda 'Fark etmez'i seçin ya da başka bir ilçe ekleyin."
HATA_VERI_YOK = ("Bu seçim için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir iş türü seçin; sorun sürerse bu ekranı proje sorumlusuna "
                 "gösterin.")
HATA_VERI_HIC_YOK = ("Uygulamanın hazır verileri bulunamadı. Ne yapabilirsiniz: uygulamayı kapatıp yeniden açın; sorun sürerse bu ekranı "
                     "proje sorumlusuna gösterin.")
HATA_DOSYA = ("Sonuç şu anda gösterilemiyor, çünkü gerekli bir açıklama dosyası okunamadı. Ne yapabilirsiniz: uygulamayı kapatıp yeniden açın; "
              "sorun sürerse bu ekranı proje sorumlusuna gösterin.")
HATA_GIRDI = "Seçimleriniz işlenemedi. Ne yapabilirsiniz: seçimlerinizi değiştirip yeniden deneyin."
HATA_KLASOR = ("Uygulama doğru klasörden başlatılmadı; bu yüzden sonuç gösterilmiyor. Ne yapabilirsiniz: uygulamayı kapatın ve proje klasöründe "
               "şu komutla yeniden açın: " + BASLATMA_KOMUTU + " ya da bu ekranı proje sorumlusuna gösterin.")
KAYIT_CUMLESI = "Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz."
# karar 62: sonuç ekranında görünür sanayi alanı notu (aynen) ve iş türüne göre ek cümle
SANAYI_NOTU = ("Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden "
               "önce yeri uydu görünümünden ya da yerinde kontrol edin.")
SANAYI_EK = {"market": "Kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez.",
             "spor_salonu": "Kayıtlı spor salonu görünmemesi puanı yükseltir; bu, orada spor salonu olmadığı anlamına gelmez."}
UYDU_METNI = "Uydu görünümünde bak"

# karar 64, 65: sonuç gösterim kuralı (şehir, iş türü, sayılar ve metinler yalnızca bu dosyada)
SONUC_KURAL_DOSYASI = "config/sonuc_gosterim.json"
GIZLE = "gizle"
KURAL_YAZI_ALANLARI = ("sehir", "is_turu", "davranis", "metin", "tarih", "kontrol_turu")
KURAL_SAYI_ALANLARI = ("sanayi_bolge_sayisi", "ilk_n")            # yalnızca metinde yer tutucu varsa; ikisi ve iki yer tutucu birlikte
KURAL_YER_TUTUCULARI = ("{sanayi_iyelik}", "{ilk_n}")

# kalite etiketindeki temel çizgi adları, düz dille: (yalın, "-den" hâli)
CIZGI_SADE = {"nufus_10dk": ("yalnızca nüfusa bakmak", "nüfusa"),
              "poi_10dk": ("yalnızca iş yeri sayısına bakmak", "iş yeri sayısına")}
CIZGI_SADE_BILINMEYEN = ("basit bir karşılaştırma yöntemi", "basit bir ölçüye")

# kart gerekçesi: bileşen -> (düşük, orta, yüksek) ifadeleri. İfade yalnızca düzeyi anlatır; neden-sonuç kurmaz. {rakip}: iş türünün rakip adı.
# Düzey, bölgedeki ham değişkenin aday hücreler arasındaki düzeyidir (ters işaretli bileşende de ham düzey; ör. rakipte "düşük" = az rakip).
DUZEY_INDEKS = {"düşük": 0, "orta": 1, "yüksek": 2}
GEREKCE_IFADE = {
    "nufus": ("çevresinde nüfus az", "çevresinde nüfus orta düzeyde", "çevresinde nüfus yoğun"),
    "isik": ("uydudan bakıldığında geceleri az ışıklı", "uydudan bakıldığında geceleri orta düzeyde ışıklı", "uydudan bakıldığında geceleri çok ışıklı"),
    "poi": ("çevresinde az iş yeri ve hizmet noktası var", "çevresinde orta sayıda iş yeri ve hizmet noktası var",
            "çevresinde çok iş yeri ve hizmet noktası var"),
    "rakip": ("çevrede az {rakip} var", "çevrede orta sayıda {rakip} var", "çevrede çok {rakip} var"),
    "cekim": ("çevredeki {rakip} başına düşen nüfus az", "çevredeki {rakip} başına düşen nüfus orta düzeyde", "çevredeki {rakip} başına düşen nüfus fazla"),
    "ofis_okul_yogunlugu": ("çevresinde az ofis ve eğitim kurumu var", "çevresinde orta sayıda ofis ve eğitim kurumu var",
                            "çevresinde çok ofis ve eğitim kurumu var"),
    "ulasim": ("toplu taşımaya uzak", "toplu taşıma imkânı orta düzeyde", "toplu taşımaya yakın"),
    "cekim_noktalari": ("park, sahil ya da AVM'ye uzak", "park, sahil ya da AVM'ye orta uzaklıkta", "park, sahil ya da AVM'ye yakın"),
    "kumelesme": ("kafe ve restoranların az olduğu bir yer", "kafe ve restoranların orta sayıda olduğu bir yer", "kafe ve restoranların toplandığı bir yer"),
    "ofis_yogunlugu": ("çevresinde az ofis ve ortak çalışma alanı var", "çevresinde orta sayıda ofis ve ortak çalışma alanı var",
                       "çevresinde çok ofis ve ortak çalışma alanı var"),
    "okul_universite": ("çevresinde az okul ve üniversite var", "çevresinde orta sayıda okul ve üniversite var",
                        "çevresinde çok okul ve üniversite var"),
    "sektor_kumesi": ("çevrede az yazılım ve bilişim şirketi var", "çevrede orta sayıda yazılım ve bilişim şirketi var",
                      "çevrede çok yazılım ve bilişim şirketi var"),
    "universite": ("üniversiteye uzak", "üniversiteye orta uzaklıkta", "üniversiteye yakın"),
    "diger_ofisler": ("çevresinde az başka ofis ve ortak çalışma alanı var", "çevresinde orta sayıda başka ofis ve ortak çalışma alanı var",
                      "çevresinde çok başka ofis ve ortak çalışma alanı var"),
    "kafe_ortak_calisma": ("çevrede az kafe ve ortak çalışma alanı var", "çevrede orta sayıda kafe ve ortak çalışma alanı var",
                           "çevrede çok kafe ve ortak çalışma alanı var"),
}
RAKIP_KISA = {"market": "market", "spor_salonu": "spor salonu"}     # gerekçe cümlesindeki kısa rakip adı (RAKIP_AD ayrıntılı ad)


class UygulamaHatasi(RuntimeError):
    """Girdi ya da dosya sorunu; ekran sonuç göstermez ve açık mesaj verir."""


class VeriYokHatasi(UygulamaHatasi):
    """Şehir ya da iş türü katmanı okunamadı (sade mesaj: 'Bu şehir için veriler henüz hazır değil')."""


class GirdiHatasi(UygulamaHatasi):
    """Kullanıcı girdisi geçersiz (bilinmeyen ya da hiç kapsanmayan ilçe)."""


class KaliteHatasi(UygulamaHatasi):
    """Kalite etiketi sonuç dosyasından çıkarılamadı (dosya yok, anahtar yapısı bozuk ya da tanınmayan fark_yorumu)."""


class EksikMaddeHatasi(UygulamaHatasi):
    """Üç maddeden (sıra aralığı, kapsam, kalite etiketi) biri eksik; ekran sonuç göstermez."""


class KuralHatasi(UygulamaHatasi):
    """Sonuç gösterim kuralı dosyası yok ya da bozuk (karar 64, 65); hiçbir sonuç gösterilmez."""


class SonucGizliHatasi(UygulamaHatasi):
    """Seçimin sonucu gösterim kuralıyla gizli (karar 64, 65): ekran verisi üretilmez. str(hata) ekranda gösterilecek metindir."""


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


_IYELIK_BIRLER = {1: "i", 2: "si", 3: "ü", 4: "ü", 5: "i", 6: "sı", 7: "si", 8: "i", 9: "u"}       # bir-i, iki-si, üç-ü, dört-ü, beş-i, altı-sı, yedi-si, sekiz-i, dokuz-u
_IYELIK_ONLAR = {0: "ı", 1: "u", 2: "si", 3: "u", 4: "ı", 5: "si", 6: "ı", 7: "i", 8: "i", 9: "ı"}  # sıfır-ı, on-u, yirmi-si, otuz-u, kırk-ı, elli-si, altmış-ı, yetmiş-i, seksen-i, doksan-ı


def sayi_iyelik(n):
    """Sayıya 3. kişi iyelik/belirtme eki, kesme işaretiyle: 13 -> "13'ü", 30 -> "30'u", 50 -> "50'si", 100 -> "100'ü". 0-9999 için."""
    n = int(n)
    if n % 10:
        ek = _IYELIK_BIRLER[n % 10]
    elif n % 100:
        ek = _IYELIK_ONLAR[(n // 10) % 10]
    elif n % 1000:
        ek = "ü"                                  # yüz-ü
    else:
        ek = "i" if n else "ı"                    # bin-i; sıfır-ı
    return f"{n}'{ek}"


def yuzde_iyelik(n):
    """%30'u gibi: yüzde işareti ve sayı iyelik ekiyle ("yaklaşık %30'u kapsanıyor")."""
    return "%" + sayi_iyelik(n)


def bulunma_eki(ad):
    """Yer adına bulunma eki, kesme işaretiyle: İstanbul -> "İstanbul'da", Sakarya -> "Sakarya'da", Kocaeli -> "Kocaeli'de", Bursa -> "Bursa'da"."""
    k = tr_kucuk(ad)
    ses = next((c for c in reversed(k) if c in "aıoueiöü"), "a")
    sert = k[-1] in "çfhkpsşt"
    return f"{ad}'" + ("t" if sert else "d") + ("a" if ses in "aıou" else "e")


def yuvarla_tam(x):
    """En yakın tam sayı, ,5 yukarı."""
    import math
    return int(math.floor(float(x) + 0.5))


def _ya_da(adlar):
    adlar = list(adlar)
    return " ya da ".join(adlar)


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


def bolge_alan_cumlesi():
    """Haritanın altındaki tek cümle; alan değeri mevcut terim metninden (TERIMLER) alınır."""
    m = re.search(r"Bölge,.*?yaklaşık ([\d,]+) km²", " ".join(TERIMLER), flags=re.S)
    if not m:
        raise UygulamaHatasi("bölge alanı terim metninde bulunamadı")
    return f"Her bölge haritada yaklaşık {m.group(1)} km²'lik bir altıgendir."


def sanayi_notu(is_turu):
    """Karar 62'nin görünür notu; ek cümle yalnızca SANAYI_EK'teki iş türlerinde."""
    return " ".join(x for x in (SANAYI_NOTU, SANAYI_EK.get(is_turu)) if x)


def uydu_baglantisi(lat, lng):
    """Bölge merkezini uydu görünümünde açan dış bağlantı (karar 62). Uygulama bu adrese istek yapmaz."""
    return f"https://www.google.com/maps/@?api=1&map_action=map&center={lat:.6f},{lng:.6f}&zoom=16&basemap=satellite"


def sonuc_kurallari(kok=None):
    """config/sonuc_gosterim.json -> {(şehir, iş türü): {'davranis', 'metin'}}; her çağrıda dosyadan okunur. Dosya yoksa, bozuksa, alan eksikse ya da
    geçersizse, davranış, şehir ya da iş türü tanınmıyorsa, aynı seçim iki kez yazılmışsa veya liste boşsa KuralHatasi (sessizce "kural yok" sayılmaz).
    Sayı alanları yalnızca metinde yer tutucu varsa yazılır; biri olup öteki olmazsa hatadır. Tek istisna,
    config/sehirler.json'u da olmayan uydurma test kökleridir (`sehir_kaydi` ile aynı): kural yoktur."""
    kok = _kok(kok)
    yol = kok / SONUC_KURAL_DOSYASI
    sehir_yolu = kok / "config" / "sehirler.json"
    if not yol.is_file():
        if kok.resolve() != KOK and not sehir_yolu.is_file():
            return {}
        raise KuralHatasi(f"sonuç gösterim kuralı dosyası yok: {SONUC_KURAL_DOSYASI}")
    try:
        kayitlar = _oku_json(yol)["kurallar"]
        sehirler = set(_oku_json(sehir_yolu)) if sehir_yolu.is_file() else None
        if not isinstance(kayitlar, list):
            raise ValueError("'kurallar' bir liste olmalı")
        out = {}
        for r in kayitlar:
            if not all(isinstance(r[a], str) and r[a].strip() for a in KURAL_YAZI_ALANLARI):
                raise ValueError(f"boş ya da yazı olmayan alan ({', '.join(KURAL_YAZI_ALANLARI)})")
            if type(r["karar_no"]) is not int:
                raise ValueError("karar_no tam sayı olmalı")
            if not all(isinstance(r["kaynak"][a], str) and r["kaynak"][a].strip() for a in ("dosya", "sutun")):
                raise ValueError("sayıların kaynağı (dosya, sutun) boş")
            if r["davranis"] != GIZLE:
                raise ValueError(f"tanınmayan davranış: {r['davranis']!r}")
            if r["is_turu"] not in IS_TURU_AD or (sehirler is not None and r["sehir"] not in sehirler):
                raise ValueError(f"tanınmayan şehir ya da iş türü: {r['sehir']!r}, {r['is_turu']!r}")
            sayilar = [a for a in KURAL_SAYI_ALANLARI if a in r]
            yer_tutucular = [y for y in KURAL_YER_TUTUCULARI if y in r["metin"]]
            degerler = {}
            if sayilar or yer_tutucular:
                if len(sayilar) != len(KURAL_SAYI_ALANLARI) or len(yer_tutucular) != len(KURAL_YER_TUTUCULARI):
                    raise ValueError(f"sayı alanları ({', '.join(KURAL_SAYI_ALANLARI)}) ile yer tutucular ({', '.join(KURAL_YER_TUTUCULARI)}) "
                                     "birlikte ve eksiksiz yazılmalı")
                if not all(type(r[a]) is int for a in KURAL_SAYI_ALANLARI):
                    raise ValueError(f"tam sayı olmayan alan ({', '.join(KURAL_SAYI_ALANLARI)})")
                if not 0 <= r["sanayi_bolge_sayisi"] <= r["ilk_n"] or r["ilk_n"] < 1:
                    raise ValueError("sanayi_bolge_sayisi 0 ile ilk_n arasında olmalı")
                degerler = {"sanayi_iyelik": sayi_iyelik(r["sanayi_bolge_sayisi"]), "ilk_n": r["ilk_n"]}
            anahtar = (r["sehir"], r["is_turu"])
            if anahtar in out:
                raise ValueError(f"aynı seçim iki kez yazılmış: {anahtar}")
            out[anahtar] = {"davranis": GIZLE, "metin": r["metin"].format(**degerler)}
        if not out:
            raise ValueError("'kurallar' listesi boş")
        return out
    except (OSError, KeyError, TypeError, ValueError, IndexError, AttributeError) as h:
        raise KuralHatasi(f"sonuç gösterim kuralı dosyası okunamadı ({SONUC_KURAL_DOSYASI}): {type(h).__name__}: {h}") from h


def sonuc_kurali(sehir, is_turu, kok=None):
    """Seçimin kuralı ya da None."""
    return sonuc_kurallari(kok).get((sehir, is_turu))


def _gizli_ise_reddet(sehir, is_turu, kok):
    # Kodun biçimi kuraldan ve veriden önce denetlenir: Mac ve Windows dosya sistemi harf ayırmadığı için "Market" kuralda bulunmaz ama katmanı açar.
    for ad, kod in (("şehir", sehir), ("iş türü", is_turu)):
        if not isinstance(kod, str) or not sh._AD.fullmatch(kod):              # tools/sehir.py şehir kodu kuralı: küçük harf ASCII, rakam, '_'
            raise GirdiHatasi(f"geçersiz {ad} kodu: {kod!r}")
    kural = sonuc_kurali(sehir, is_turu, kok)
    if kural is not None:
        raise SonucGizliHatasi(kural["metin"])


def hata_sade(h):
    """Hata nesnesinden düz dille mesaj ('Ne yapabilirsiniz' ile). Teknik metin (str(h)) ekranda yalnızca kapalı 'Teknik ayrıntılar'da gösterilir.
    Girdi hatası: seçimler işlenemedi; veri katmanı yok: veriler hazır değil; kalite, eksik madde ve diğer dosya hataları: açıklama dosyası okunamadı."""
    if isinstance(h, (GirdiHatasi, BolgeHatasi)):
        return HATA_GIRDI
    if isinstance(h, VeriYokHatasi):
        return HATA_VERI_YOK
    if isinstance(h, SonucGizliHatasi):
        return str(h)
    return HATA_DOSYA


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
        raise VeriYokHatasi(f"{is_turu_adi(is_turu)} katmanı okunamadı: {h}") from h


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


def sehir_kaydi(sehir, kok=None):
    """Şehrin uygulama kaydı (config/sehirler.json 'uygulama'; tools/sehir.py `uygulama_kaydi`). Yaya akışı testinin durumu şehir başına AÇIK yazılır:
    yapılandırma dosyası varken şehirde kayıt yoksa ya da eksikse KaliteHatasi (sessizce varsayılana düşülmez). Yapılandırma dosyası hiç yoksa
    (yalnızca uydurma test kökleri) None döner ve etiket, dosya adı kuralıyla (geriye_test_market_tek_<şehir>.json) eskisi gibi okunur."""
    yol = _kok(kok) / "config" / "sehirler.json"
    if not yol.is_file():
        return None
    try:
        return sh.uygulama_kaydi(sehir, yol=yol)
    except sh.SehirHatasi as h:
        raise KaliteHatasi(f"şehir kaydı okunamadı: {h}") from h


def yaya_testi_yok(kayit):
    return kayit is not None and kayit["yaya_testi"] == "yapilamadi"


def sehir_ad(sehir, kok=None):
    try:
        return sh.sehir_bilgi(sehir, yol=_kok(kok) / "config" / "sehirler.json")["ad"]
    except Exception:
        return sehir.capitalize()


def _kalite_kontrolu(anahtar, sehir, kok, yol=None):
    """İsteğe bağlı veri tanımı kalite kontrolü sonucu (6.2b; karar 53, 55): models/kalite_kontrol_<anahtar>_<şehir>.json.
    Zorunlu: ornek, esik. 'uygun' sayısı varsa tam sonuçtur; 'uygun' null ise yalnızca üst sınır ('uygun_en_cok') bilinir (etiketlenmeyen satır
    var). Üst sınır eşiğe ulaşıyorsa (ya da 'gecti' true ise) geçip geçmediği bilinmiyor demektir: açık hata. İsteğe bağlı: etiket_kaynagi.
    Dosya yoksa None."""
    yol = pathlib.Path(yol) if yol is not None else kok / "models" / f"kalite_kontrol_{anahtar}_{sehir}.json"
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


def _zayif_kontrol_aciklamasi(kk, is_turu, ek_not=None):
    """Zayıf (veri tanımı kalite kontrolü geçmedi) düz açıklaması; sayılar kalite kontrolü dosyasından gelir. Tam sayı biliniyorsa 'en az'
    yazılmaz. Dosyada etiket kaynağı varsa 'bir insan yapmadı' cümlesi eklenir."""
    ad = tr_kucuk(is_turu_adi(is_turu))
    yanlis = kk["ornek"] - kk["en_cok"]
    en_az = "en az " if kk["uygun"] is None else ""
    cumleler = [f"Veri kaynağındaki {ad} kayıtlarından kontrol edilen {kk['ornek']} kaydın {en_az}{sayi_iyelik(yanlis)} {ad} değil gibi görünüyor."]
    if kk["etiket_kaynagi"]:
        cumleler.append("Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir.")
    if ek_not:
        cumleler.append(ek_not)
    cumleler.append("Sonuçlara çok temkinli bakın.")
    return " ".join(cumleler)


def _kalite_yaya_testi_yok(is_turu, sehir, kok, kayit, anahtar):
    """Yaya akışı testi yapılamayan şehir (karar 59): bütün iş türleri 'Henüz sınanmadı'. Daha zayıf etiket gerektiren veri tanımı kalite kontrolü
    (ör. spor salonu) varsa o korunur; kontrolün hangi şehir dosyasından okunacağı şehir kaydında açık yazılır ('kalite_kontrolu': {anahtar: yol}),
    kayıtta olmayan iş türü için kontrol aranmaz. İstanbul'un yaya sonuç dosyaları (geriye_test, merkezilik, yerleşim modeli) okunmaz."""
    eslem = kayit.get("kalite_kontrolu") or {}
    kk = _kalite_kontrolu(anahtar, sehir, kok, kok / eslem[anahtar]) if anahtar in eslem else None
    if anahtar in eslem and kk is None:
        raise KaliteHatasi(f"kalite kontrolü dosyası yok: {eslem[anahtar]} (şehir kaydında belirtilmiş)")
    ref_ad = sehir_ad(kayit["referans_sehir"], kok)
    ek = [f"Yaya akışı testi: yapılamadı ({kayit['yaya_testi_gerekcesi'].split(' (')[0]}).",
          f"Şehirler arası aktarım sınaması: yapılamadı ({kayit['aktarim_testi_gerekcesi'].split(' (')[0]})."]
    kaynaklar = []
    if kk is not None and kk["en_cok"] < kk["esik"]:
        duzey = ZAYIF
        not_ = f"Bu kontrol {ref_ad} örneğinde yapıldı; {sehir_ad(sehir, kok)} için yeniden yapılmadı."
        aciklama = _zayif_kontrol_aciklamasi(kk, is_turu, not_)
        sonuc = f"{kk['uygun']}/{kk['ornek']}" if kk["uygun"] is not None else f"en çok {kk['en_cok']}/{kk['ornek']}"
        metin = (f"Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde {kk['esik']}/{kk['ornek']} eşiğini geçmedi ({sonuc}); "
                 f"kontrol {ref_ad} örneğinde yapıldı.")
        ek.append(f"Veri tanımı kalite kontrolü {ref_ad} örneğinde yapıldı; aynı Overture kategorisini sınadığı için bu şehirde de geçerli sayıldı, yeniden yapılmadı.")
        ek.extend(_kontrol_satirlari(kk))
        kaynaklar.append(kk["dosya"])
    else:
        duzey = SINANMADI
        metin = YAYA_YOK_KALITE_METNI.format(gerekce=kayit["yaya_testi_gerekcesi"].split(" (")[0])
        aciklama = YAYA_YOK_ACIKLAMA
        if kk is not None:
            ek.append(f"Veri tanımı kalite kontrolü ({ref_ad} örneği): {kk['uygun']}/{kk['ornek']} (eşik {kk['esik']}); bu sonuç endeksin iyi olduğunu göstermez.")
            ek.extend(_kontrol_satirlari(kk))
            kaynaklar.append(kk["dosya"])
    return {"anahtar": anahtar, "duzey": duzey, "renk": RENKLER[duzey], "metin": metin, "ek_satirlar": ek, "spearman": None,
            "kaynaklar": kaynaklar, "baslik": f"Sonuçların sağlamlığı: {duzey}", "aciklama": aciklama}


def kalite_etiketi(is_turu, sehir="istanbul", kok=None):
    """İş türü kalite etiketi: sonuç dosyalarından her çağrıda çıkarılır (görev 6.2 'İş türü kalite etiketi' kuralı).
    Dönüş: {'anahtar','duzey','renk','metin','ek_satirlar','spearman','kaynaklar'}. Dosya yoksa ya da tanınmayan değer gelirse KaliteHatasi."""
    kok = _kok(kok)
    anahtar = kalite_anahtari(is_turu)
    kayit = sehir_kaydi(sehir, kok)
    if yaya_testi_yok(kayit):
        return _kalite_yaya_testi_yok(is_turu, sehir, kok, kayit, anahtar)       # İstanbul'un sonuç dosyaları okunmaz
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

    duzey, metin, aciklama = None, None, None
    if kk is not None and kk["en_cok"] < kk["esik"]:
        duzey = ZAYIF
        aciklama = _zayif_kontrol_aciklamasi(kk, is_turu)
        sonuc = f"{kk['uygun']}/{kk['ornek']}" if kk["uygun"] is not None else f"en çok {kk['en_cok']}/{kk['ornek']}"
        metin = f"Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde {kk['esik']}/{kk['ornek']} eşiğini geçmedi ({sonuc})."
        ek.extend(_kontrol_satirlari(kk))
        kaynaklar.append(kk["dosya"])
    elif e is None:
        duzey = SINANMADI
        metin = ("Yalnızca endeks. Bu iş türü istasyon yolcu testine girmedi; "
                 "göreli, doğrulanmamış bir ön eleme göstergesidir.")
        aciklama = "Bu iş türü raylı sistem yolcu sayılarıyla henüz sınanmadı; sonuçlar yalnızca kaba bir ön elemedir."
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
            aciklama = ("Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada "
                        f"{_ya_da(CIZGI_SADE.get(k, CIZGI_SADE_BILINMEYEN)[0] for k, v in yorumlar.items() if v == YORUM_DUSUK)} "
                        "kadar bile iyi sonuç vermedi. Sonuçlara çok temkinli bakın.")
        elif ayirt:
            duzey = SINIRLI
            metin = ("Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerden ayırt edilemedi: "
                     f"{_virgullu(ayirt)}.")
            hedef = [CIZGI_SADE.get(k, CIZGI_SADE_BILINMEYEN)[1] for k, v in yorumlar.items() if v == YORUM_AYIRT]
            aciklama = (f"Bu sıralama, sınamada yalnızca {_ya_da(hedef)} bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. "
                        "Kaba bir ön eleme olarak kullanın.")
        else:
            duzey = ORTA
            aciklama = "Bu iş türünün sıralaması sınamada basit yöntemlerden daha iyi çıktı, ama kesin değildir."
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
            "kaynaklar": kaynaklar, "baslik": f"Sonuçların sağlamlığı: {duzey}", "aciklama": aciklama}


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


RAKIP_DUZEY_ACIKLAMA = ("(Bu bölgede kayıtlı rakip yok. Düzey, aday hücrelerin yüzdelik sırasından hesaplanır; sıfır değerleri ortalama sıra aldığı ve "
                        "bölgenin bazı hücrelerinde kayıtlı rakip bulunabildiği için, rakip değeri 0 olsa da düzey orta ya da yüksek çıkabilir.)")


def etken_metni(e, is_turu=None, rakip_yok=False):
    """Neden önerildi satırı: düzey (bölgedeki durum) ve yön (genel kural) ayrı cümleler. bolge_birlestir etkeninden okunur.
    rakip_yok: bölgenin rakip değeri 0 ve düzey 'düşük' değilse satırın yanına kısa açıklama eklenir (düzey metni değişmez; 6.4-D)."""
    ad = gosterim_adi(e["bilesen"], e["ad"], is_turu)
    m = f"{bb._buyuk_ilk(ad)}: bu bölgede düzeyi {e['seviye']}. Genel olarak {yon_adi(e['isaret'])} olması skoru artırır."
    if rakip_yok and e["bilesen"] == "rakip" and e["seviye"] != "düşük":
        m += " " + RAKIP_DUZEY_ACIKLAMA
    return m


# ---------------------------------------------------------------- sade kart metinleri (6.2d)
def sade_baslik(no, b):
    """'1. Güngören' ya da bölge birden çok ilçeye uzanıyorsa '1. Güngören (Bahçelievler sınırında)'. Mahalle sınırı verisi yok: bölge adı ilçe ve numaradır."""
    diger = [x for x in dict.fromkeys(i["ad"] for i in b["ilceler"]) if x != b["ilce"]]
    return f"{no}. {b['ilce']}" + (f" ({_virgullu(diger)} sınırında)" if diger else "")


def etken_ifadesi(bilesen, seviye, is_turu=None):
    """Bir etkenin düzeyi için tek sözlükten (GEREKCE_IFADE) sade ifade. Tabloda yoksa açık hata (kart gerekçesi uydurulmaz)."""
    if bilesen not in GEREKCE_IFADE or seviye not in DUZEY_INDEKS:
        raise UygulamaHatasi(f"gerekçe ifadesi tablosunda yok: bileşen {bilesen!r}, düzey {seviye!r} (GEREKCE_IFADE'ye eklenmeli)")
    return GEREKCE_IFADE[bilesen][DUZEY_INDEKS[seviye]].format(rakip=RAKIP_KISA.get(is_turu, "aynı türden işletme"))


def _olumlu(e):
    """Etkenin düzeyi skoru artıran yönde mi (yüksek olması artıran bileşende yüksek; düşük olması artıran bileşende düşük)."""
    return e["seviye"] == ("düşük" if e["isaret"] == "-" else "yüksek")


RAKIP_YOK_IFADESI = "çevrede veri kaynağında kayıtlı {rakip} yok"


def rakip_yok_mu(rakip_degeri):
    """Kartın rakip etkeni 'kayıtlı rakip yok' diye yazılmalı mı (6.4-D). Ölçüt kartın rakip satırıyla aynıdır: bölgenin rakip değeri (aday hücrelerin
    ortancası) 0 ise. Gerekçe cümlesi yüzdelik düzeyden (sıfırlar ortalama sıra alır; bölgenin bazı hücrelerinde kayıt bulunabilir) geldiğinden
    'çevrede orta sayıda ... var' ile 'kayıtlı rakip yok' satırı aynı kartta çelişebiliyordu; artık iki satır aynı değerden beslenir."""
    return not (rakip_degeri is None or rakip_degeri != rakip_degeri or float(rakip_degeri) != 0.0)


def gerekce_cumlesi(etkenler, is_turu=None, rakip_yok=False):
    """Tek cümlelik gerekçe, kartın üç etkeninden. Üçü de olumlu düzeydeyse 'Öne çıkanlar:', değilse 'Başlıca özellikleri:' (düşük düzeyi
    'öne çıkan' diye sunmamak için). rakip_yok: rakip etkeni 'kayıtlı rakip yok' olarak yazılır (olumlu sayılır; bkz. rakip_yok_mu)."""
    def ifade(e):
        if rakip_yok and e["bilesen"] == "rakip":
            return RAKIP_YOK_IFADESI.format(rakip=RAKIP_KISA.get(is_turu, "aynı türden işletme"))
        return etken_ifadesi(e["bilesen"], e["seviye"], is_turu)
    ifadeler = [ifade(e) for e in etkenler]
    giris = "Öne çıkanlar" if all(_olumlu(e) or (rakip_yok and e["bilesen"] == "rakip") for e in etkenler) else "Başlıca özellikleri"
    return f"{giris}: {', '.join(ifadeler)}."


def _aralik_cumlesi(lo, hi, kucuk_harf=False):
    if lo == hi:
        return "Varsayımlar değişse de sırası değişmiyor."
    return f"Varsayımlar değişirse {tr_sayi(lo)}.-{tr_sayi(hi)}. arasında oynar."


def sira_cumleleri(b, filtre_var, sehir_adi, sehir_bolge_sayisi, ilce_sayisi=0, rakip_suzgeci=False):
    """Düz dille sıra ve oynama aralığı. Süzgeç yok: tek cümle; süzgeç var: seçilen bölgeler içindeki sıra ve ayrı satırda bütün şehirdeki sıra
    (o da aralığıyla; CLAUDE.md kural 8). ilce_sayisi: seçili ilçe sayısı (0: yalnızca rakip süzgeci); rakip_suzgeci: rakip seçimi bölge eledi."""
    ara = _aralik_cumlesi(b["sira_alt"], b["sira_ust"])
    if not filtre_var:
        return [f"Genel sıralamada {tr_sayi(b['sira'])}. {ara}"]
    n = tr_sayi(b["kume_bolge_sayisi"])
    kume = ("Seçimlerinize uyan" if rakip_suzgeci and ilce_sayisi else
            {0: "Rakip seçiminize uyan", 1: "Seçtiğiniz ilçedeki"}.get(ilce_sayisi, "Seçtiğiniz ilçelerdeki"))
    return [f"{kume} {n} bölge arasında {tr_sayi(b['sira'])}. {ara}",
            f"Bütün {bulunma_eki(sehir_adi)} {tr_sayi(b['sehir_sira'])}. sırada ({tr_sayi(sehir_bolge_sayisi)} bölge arasında); "
            + _aralik_cumlesi(b["sehir_sira_alt"], b["sehir_sira_ust"]).replace("Varsayımlar", "varsayımlar", 1)]


def rakip_cumlesi(deger, rakip_var, is_turu):
    """Rakip sayısı düz cümle: en yakın tam sayıya yuvarlanır (,5 yukarı); tam sayıysa 'yaklaşık' yazılmaz; 0 ise 'kayıtlı rakip yok'."""
    if not rakip_var:
        return RAKIP_YOK_CUMLESI
    ad = rakip_adi(is_turu)
    if deger is None or deger != deger:
        return "Çevredeki rakip sayısı bilinmiyor."
    if deger == 0:
        return f"Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç {ad} olmadığı anlamına gelmez)."
    n = max(1, yuvarla_tam(deger))
    yak = " yaklaşık" if float(deger) != int(deger) else ""
    return f"Çevrede (10 dakika yürüme) veri kaynağında kayıtlı{yak} {tr_sayi(n)} {ad} var."


def kapsam_uyari_cumleleri(b, ilce_durum):
    """Yalnızca kısmi kapsamlı ilçe için düz uyarı: 'Bu ilçenin verisi eksik: yaklaşık %30'u kapsanıyor. ...'. Bölge birden çok ilçeye uzanırsa ilçe adı yazılır."""
    out = []
    coklu = len(b["ilceler"]) > 1
    for i in b["ilceler"]:
        r = ilce_durum.get(i["pcode"])
        if r is None:
            raise EksikMaddeHatasi(f"ilçe kaydı yok: {i['pcode']}")
        if r["durum"] == "kismi":
            yuzde = min(99, max(1, yuvarla_tam(100 * float(r["kapsama_orani"]))))
            bas = f"{r['ad']} ilçesinin verisi eksik" if coklu else "Bu ilçenin verisi eksik"
            out.append(f"{bas}: yaklaşık {yuzde_iyelik(yuzde)} kapsanıyor. Buradaki sıralama eksik veriye dayanır.")
    return out


def _kart(i, b, s, meta, filtre_var, ilce_durum, is_turu, ozel_notlar, sehir_adi="İstanbul"):
    kapsam, uyari = kapsam_satirlari(b, ilce_durum)
    coklu = len(b["ilceler"]) > 1
    ilce_metni = f"İlçe: {b['ilce']}"
    if coklu:
        ilce_metni += " (bölge birden çok ilçeye uzanıyor: " + ", ".join(f"{x['ad']} {x['hucre']} hücre" for x in b["ilceler"]) + ")"
    return {
        "no": i, "bolge": b["bolge"], "lat": b["lat"], "lng": b["lng"], "skor": b["skor"], "aday_hucre": b["aday_hucre"],
        "uydu": uydu_baglantisi(b["lat"], b["lng"]),
        "baslik": sade_baslik(i, b), "harita_cumlesi": f"Haritada {i} numaralı alan.", "gerekce": gerekce_cumlesi(b["etkenler"], is_turu, rakip_yok_mu(b["rakip_degeri"])),
        "sira_cumleleri": sira_cumleleri(b, filtre_var, sehir_adi, s["sehir_bolge_sayisi"], len(s["ilceler"] or []),
                                         s["rakip_toleransi_durumu"] == "uygulandı"),
        "rakip_cumlesi": rakip_cumlesi(b["rakip_degeri"], meta["rakip_bileseni_var"], is_turu),
        "kapsam_uyarilari": kapsam_uyari_cumleleri(b, ilce_durum),
        # özet CSV'deki sade metin; "1-9" biçimi Excel'de tarihe dönüşebileceği için kelimeyle yazılır
        "sira_araligi": (f"{b['sira_alt']} (değişmiyor)" if b["sira_alt"] == b["sira_ust"] else f"{b['sira_alt']} ile {b['sira_ust']} arası"),
        "sira": b["sira"], "sira_alt": b["sira_alt"], "sira_ust": b["sira_ust"], "kume_bolge_sayisi": b["kume_bolge_sayisi"],
        "sira_metni": sira_metni(b, filtre_var),
        "sehir_sira_metni": sehir_sira_metni(b, s["sehir_bolge_sayisi"]) if filtre_var else None,
        "aralik_notu": ARALIK_NOTU,
        "skor_metni": f"Bölge endeksi: {tr_ondalik(b['skor'], 1)} (0-100, göreli). {SKOR_NOTU}",
        "aday_hucre_metni": f"Bölge {b['aday_hucre']} aday hücreden oluşuyor (sıralanması için en az {bb.ASGARI_HUCRE} gerekir).",
        "sehir_sira": b["sehir_sira"], "sehir_sira_alt": b["sehir_sira_alt"], "sehir_sira_ust": b["sehir_sira_ust"],
        "sehir_bolge_sayisi": s["sehir_bolge_sayisi"],
        "ilce": b["ilce"], "ilce_metni": ilce_metni, "ilce_coklu": coklu, "ilceler": [dict(x) for x in b["ilceler"]],
        "kapsam": kapsam, "kapsam_uyarisi": uyari,
        "rakip_metni": rakip_satiri(b["rakip_degeri"], meta["rakip_bileseni_var"], is_turu),
        "ozel_notlar": list(ozel_notlar),
        "etkenler": [etken_metni(e, is_turu, rakip_yok_mu(b["rakip_degeri"])) for e in b["etkenler"]],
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
    """Seçimden ekran verisine. bolge_birlestir.sorgu'nun sonucunu aynen kullanır. `ilk`: ekranda gösterilecek bölge sayısı (3, 10, 20);
    ekran['kartlar'] ilk `ilk` bölgedir, ekran['tum_kartlar'] süzgece uyan bütün sıralanan bölgelerdir (dışa aktarım ve harita için).
    Hata durumları: GirdiHatasi (kapsanmayan ya da bilinmeyen ilçe), VeriYokHatasi (katman yok), BolgeHatasi (toleransın tanınmaması),
    KaliteHatasi, EksikMaddeHatasi, KuralHatasi, SonucGizliHatasi (hepsi UygulamaHatasi ya da BolgeHatasi). Boş sonuç hata değildir.
    Gizli seçim (karar 64, 65) veri okunmadan, ilçe ve rakip seçiminden bağımsız reddedilir."""
    kok = _kok(kok)
    _gizli_ise_reddet(sehir, is_turu, kok)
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
                raise GirdiHatasi(f"Bilinmeyen ilçe: {a}") from h
            kayit = next(r for r in tablo if r["pcode"] == p)
            if kayit["durum"] == "yok":
                raise GirdiHatasi(f"{kayit['ad']} ilçesi analiz alanının dışında kalıyor ve hiç kapsanmıyor; seçilemez.")
            pcodes.append(p)
    # bolge_birlestir.sorgu değişmedi: bütün sıralanan bölgeler istenir, ilk `ilk` tanesi kart olur (sıra ve aralıklar sorgunun kendisinden)
    s = bb.sorgu(kat, den, meta["ilceler"], meta["rakip_bileseni_var"], ilceler=pcodes, rakip_toleransi=rakip_toleransi, ilk=max(len(kat), 1))
    return ekran_olustur(s, meta, sehir, is_turu, ilce_adlari, kok, ilk=ilk)


def kismi_ilceler(kartlar, ilce_durum, secili_pcodes=None):
    """Kapsam uyarısına girecek kısmi kapsamlı ilçeler: SEÇİLİ ilçeler (süzgeç) ve verilen bölgelerin (kartların) ilçeleri; tekrarsız, ilk görülme sırasıyla.
    Dönüş: [(ad, 1-99 arası yuvarlanmış kapsama yüzdesi)]. Bir ilçe seçildiği halde gösterilen bölgeler başka ilçedeyse de seçilen ilçe uyarıya girer."""
    pcodes = list(secili_pcodes or [])
    for k in kartlar:
        pcodes += [i["pcode"] for i in k["ilceler"]]
    out, gorulen = [], set()
    for pc in pcodes:
        r = ilce_durum.get(pc)
        if r is not None and r["durum"] == "kismi" and pc not in gorulen:
            gorulen.add(pc)
            out.append((r["ad"], min(99, max(1, yuvarla_tam(100 * float(r["kapsama_orani"]))))))
    return out


def _kapsam_sade_satirlari(kartlar, ilce_durum, secili_pcodes, mekan_eksik=False):
    """Ekranın kapsam satırı (Kapı 6 maddesi, hep bulunur): seçili ya da gösterilen bölgelerde kısmi kapsamlı ilçe varsa uyarı satırları,
    yoksa (gerçekten tamsa) tek bilgi satırı."""
    kismi = kismi_ilceler(kartlar, ilce_durum, secili_pcodes)
    if kismi:
        return [f"{ad} ilçesinin verisi eksik: yaklaşık {yuzde_iyelik(y)} kapsanıyor. Buradaki sıralama eksik veriye dayanır." for ad, y in kismi], True
    if mekan_eksik:
        return [KAPSAM_TAM_MEKAN_EKSIK_SUZGECLI if secili_pcodes else KAPSAM_TAM_MEKAN_EKSIK_SUZGECSIZ], False
    return [KAPSAM_TAM_SUZGECLI if secili_pcodes else KAPSAM_TAM_SUZGECSIZ], False


def dosya_kapsam_notu(ekran):
    """İndirilen dosyanın (özet CSV) kapsam notu: dosyadaki BÜTÜN bölgelerden (ve seçili ilçelerden) üretilir, ekrandaki ilk N karttan değil.
    Kısmi kapsamlı ilçeler oranlarıyla yazılır."""
    kismi = kismi_ilceler(ekran["tum_kartlar"], ekran["ilce_durum"], ekran["secili_pcodes"])
    if not kismi:
        return KAPSAM_TAM_MEKAN_EKSIK_DOSYA if ekran.get("yaya_testi_yok") else "Dosyadaki bölgelerin verisi tam."
    liste = ", ".join(f"{ad} (yaklaşık {yuzde_iyelik(y)} kapsanıyor)" for ad, y in kismi)
    return (f"Bu dosyadaki {'şu ilçelerin' if len(kismi) > 1 else 'şu ilçenin'} verisi eksik: {liste}. "
            f"{'Bu ilçelerdeki' if len(kismi) > 1 else 'Bu ilçedeki'} sıralama eksik veriye dayanır.")


POI_ESIK_ANAHTARI = "50"      # poi_kapsam çıktısında nüfusu 50 kişiden fazla olan hücreler (anahtar dosyadaki eşik adıdır)


def kapsam_eksikligi_satirlari(kayit, sehir, kok):
    """Sakarya'nın kayıtlı mekân eksikliğini gösteren dayanak satırları: 6.3 kapsam çıktısından (şehir kaydındaki poi_kapsam_dosyasi) OKUNUR, koda
    yazılmaz. Dosyadaki sayılar 'daha eksik' ifadesini desteklemiyorsa (şehrin kayıtsız hücre payı, referans şehrinkinden büyük değilse) açık hata.
    Dönüş: ['Bu şehirde kayıtlı mekân verisi ... ', 'Nüfusu 50 kişiden fazla olan hücrelerde ...']."""
    yol = _kok(kok) / kayit["poi_kapsam_dosyasi"]
    if not yol.is_file():
        raise KaliteHatasi(f"POI kapsam dosyası yok: {kayit['poi_kapsam_dosyasi']}")
    d = _oku_json(yol)
    ref = kayit["referans_sehir"]
    try:
        a = d[sehir]["genel"]["poi_toplam"][POI_ESIK_ANAHTARI]
        r = d[ref]["genel"]["poi_toplam"][POI_ESIK_ANAHTARI]
        pa, pr = float(a["kayitsiz_nufuslu_hucre_payi"]), float(r["kayitsiz_nufuslu_hucre_payi"])
        na, nr = int(a["nufuslu_hucre"]), int(r["nufuslu_hucre"])
    except (KeyError, TypeError, ValueError) as h:
        raise KaliteHatasi(f"POI kapsam dosyası okunamadı ({yol.name}): {sehir} ve {ref} için genel.poi_toplam.{POI_ESIK_ANAHTARI} gerekli") from h
    if not pa > pr:
        raise KaliteHatasi(f"{yol.name}: {sehir} kayıtsız hücre payı ({pa:.3f}) {ref} payından ({pr:.3f}) büyük değil; 'daha eksik' ifadesi desteklenmiyor")
    ad, ref_ad = sehir_ad(sehir, kok), sehir_ad(ref, kok)

    def yuzde(x):
        return "%" + tr_ondalik(100 * x, 1)
    return [f"Bu şehirde kayıtlı mekân verisi {ref_ad}'dan daha eksik; sonuçlar daha az bilgiye dayanıyor.",
            (f"Nüfusu {POI_ESIK_ANAHTARI} kişiden fazla olan hücrelerde kayıtlı mekânı olmayan hücre payı: {ad} {yuzde(pa)} "
             f"({tr_sayi(round(pa * na))} / {tr_sayi(na)} hücre); {ref_ad} {yuzde(pr)} ({tr_sayi(round(pr * nr))} / {tr_sayi(nr)} hücre).")]


def istanbul_sinama_baslik(kayit, sehir, kok):
    """Karar 51 tam metninin Sakarya Ayrıntılar bölümündeki başlığı: "İstanbul'da yapılan sınama; Sakarya için geçerli değildir"."""
    return f"{bulunma_eki(sehir_ad(kayit['referans_sehir'], kok))} yapılan sınama; {sehir_ad(sehir, kok)} için geçerli değildir"


def ekran_olustur(s, meta, sehir, is_turu, ilce_adlari, kok=None, ilk=bb.ILK_N):
    kok = _kok(kok)
    _gizli_ise_reddet(sehir, is_turu, kok)
    kayit = sehir_kaydi(sehir, kok)
    yok = yaya_testi_yok(kayit)
    kaynaklar = list(kayit["kaynaklar"]) if kayit and kayit.get("kaynaklar") else ["overture", "worldpop", "viirs", "ibb"]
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
    sehir_adi = sehir_ad(sehir, kok)
    tum_kartlar = [_kart(i, b, s, meta, filtre_var, ilce_durum, is_turu, ozel, sehir_adi) for i, b in enumerate(s["bolgeler"], 1)]
    kartlar = tum_kartlar[:max(int(ilk), 0)]
    kapsam_ozet = []
    for k in kartlar:
        for satir in k["kapsam"]:
            if satir not in kapsam_ozet:
                kapsam_ozet.append(satir)
    kapsam_sade, kapsam_eksik = _kapsam_sade_satirlari(kartlar, ilce_durum, s["ilceler"], yaya_testi_yok(kayit))
    tur_ad = is_turu_adi(is_turu)
    sade_ek = []                                     # sade notun altındaki ek satırlar (karar 56)
    if yak and yak[0] >= YAKIN_ESIK:
        sade_ek.append(SADE_NOT_NUFUS)
    if kalite["spearman"] is None and not yok:
        sade_ek.append(f"Bu sınama {tr_kucuk(tur_ad)} için yapılmadı; yukarıdaki cümle diğer iş türleri içindir.")
    filtre_sade = []
    if s["ilceler"]:
        filtre_sade.append(f"Yalnızca şu ilçelere bakıldı: {_virgullu(ilce_adlari)}.")
    if meta["rakip_bileseni_var"] and s["rakip_toleransi_durumu"] == "uygulandı" and s["elenen_bolge_sayisi"] > 0:
        if s["rakip_esigi"] == 0:
            # eşik 0: şehirde bölgelerin çoğunda kayıtlı rakip yok; "çok" demek doğru olmaz ve "Orta" ile "Az olsun" aynı sonucu verir (Sakarya, 6.4)
            filtre_sade.append(f"Çevresinde kayıtlı {rakip_adi(is_turu)} bulunan {tr_sayi(s['elenen_bolge_sayisi'])} bölge listelenmedi "
                               "(bu şehirde bölgelerin çoğunda hiç kayıtlı rakip yok; bu yüzden 'Orta düzeyde olabilir' ile 'Az olsun' aynı sonucu verir).")
        else:
            filtre_sade.append(f"Çevresinde çok {rakip_adi(is_turu)} bulunan {tr_sayi(s['elenen_bolge_sayisi'])} bölge listelenmedi.")
    baslik = (f"{bulunma_eki(sehir_adi)} {tur_ad} için sıralamada ilk {len(kartlar)} bölge" if kartlar
              else f"{bulunma_eki(sehir_adi)} {tur_ad} için uygun bölge bulunamadı")
    ekran = {
        "sehir": sehir, "sehir_adi": sehir_adi, "is_turu": is_turu, "is_turu_adi": tur_ad,
        "baslik": baslik, "filtre_sade": filtre_sade,
        "ilce_adlari": list(ilce_adlari), "rakip_toleransi": s["rakip_toleransi"], "rakip_bileseni_var": bool(meta["rakip_bileseni_var"]),
        "bos": bool(s["bos"]), "mesaj": s["mesaj"], "bos_mesaji": HATA_BOS,
        "sanayi_notu": None if s["bos"] else sanayi_notu(is_turu),       # karar 62: boş listede "Bu liste" denmez
        "kume_bolge_sayisi": s["kume_bolge_sayisi"], "sehir_bolge_sayisi": s["sehir_bolge_sayisi"],
        "elenen_bolge_sayisi": s["elenen_bolge_sayisi"], "filtre_var": filtre_var,
        "filtre_ozeti": filtre_ozeti(s, meta, ilce_adlari, is_turu),
        "kartlar": kartlar, "tum_kartlar": tum_kartlar, "kalite": kalite,
        "kapsam": kapsam_ozet, "kapsam_sade": kapsam_sade, "kapsam_eksik": kapsam_eksik,
        "ilce_durum": ilce_durum, "secili_pcodes": list(s["ilceler"] or []),
        "agirlik_etiketi": AGIRLIK_ETIKETI,
        "agirliklar": [{"bilesen": b["ad"], "ad": gosterim_adi(b["ad"], b["sade_ad"], is_turu), "isaret": b["isaret"], "agirlik": b["agirlik"],
                        "yon": yon_adi(b["isaret"]), "yon_metni": f"{yon_adi(b['isaret'])} olması skoru artırır"} for b in meta["bilesenler"]],
        "terimler": [x for x in TERIMLER if not (yok and x.startswith("Temel çizgi:"))],       # Sakarya'da temel çizgi karşılaştırması yok
        "yaya_testi_yok": yok,
        "rakip_notu": (meta.get("rakip_notu") or {}).get("metin") if is_turu == "market" else None,     # BİM notu yalnızca market (karar 50)
        "ozel_notlar": ozel,
        "notlar": {"sade": SADE_NOT, "sade_ek": sade_ek, "kaynak": kaynak_satiri(kaynaklar),
                   "sinirlilik": SINIRLILIK_NOTU, "sinirlilik_ek": (f"{tur_ad} bu teste girmedi." if kalite["spearman"] is None else None),
                   "karar39": KARAR39_NOTU, "kira_butce": KIRA_BUTCE_NOTU, "aralik": ARALIK_NOTU,
                   "veri_surumu": _veri_surumu(meta, sehir), "atif": atif_satirlari(kaynaklar), "osm": OSM_ATFI},
    }
    if yok:
        # Karar 59 ve 60: görünür not ve tek cümle şehir kaydından aynen; İstanbul'un sınama metni yalnızca Ayrıntılar'da, başlığı altında
        n = ekran["notlar"]
        n["gorunur_not"], n["tek_cumle"] = kayit["gorunur_not"], kayit["tek_cumle"]
        n["sade"] = f"{SADE_ILK} {kayit['gorunur_not']} {SADE_SON}"
        n["sinirlilik"] = kayit["gorunur_not"]
        n["sinirlilik_ek"] = kayit["tek_cumle"]
        n["karar39"] = KARAR39_NOTU_KISA
        n["kapsam_eksikligi"] = kapsam_eksikligi_satirlari(kayit, sehir, kok)
        n["istanbul_sinama"] = {"baslik": istanbul_sinama_baslik(kayit, sehir, kok), "metin": SINIRLILIK_NOTU}
    ucmadde_denetle(ekran)
    return ekran


def ucmadde_denetle(ekran):
    """Kapı 6: her sonuç ekranında üç madde (sıra aralığı, kapsam, kalite etiketi; düz dille). Biri eksikse EksikMaddeHatasi (ekran sonuç
    göstermez). Sade ve tam sınırlılık notları ile ilgili zorunlu notlar da burada denetlenir."""
    k = ekran.get("kalite") or {}
    if k.get("duzey") not in DUZEYLER or not k.get("metin") or not k.get("aciklama") or k.get("baslik") != f"Sonuçların sağlamlığı: {k.get('duzey')}":
        raise EksikMaddeHatasi("iş türü kalite etiketi eksik")
    n = ekran.get("notlar") or {}
    for ad in ("sade", "kaynak", "sinirlilik", "karar39", "kira_butce", "aralik", "veri_surumu", "atif", "osm"):
        if not n.get(ad):
            raise EksikMaddeHatasi(f"zorunlu not eksik: {ad}")
    if ekran.get("yaya_testi_yok"):
        # yaya akışı testi yapılamayan şehir (karar 59, 60): görünür not, tek cümle ve İstanbul sınamasının başlıklı bloğu zorunlu; İstanbul'un
        # karar 56 sade notu ve "bu teste girmedi" satırları bu şehirde kullanılmaz
        gn, tc, ist = n.get("gorunur_not"), n.get("tek_cumle"), n.get("istanbul_sinama") or {}
        if not gn or not tc or n["sade"] != f"{SADE_ILK} {gn} {SADE_SON}" or n["sinirlilik"] != gn or n["sinirlilik_ek"] != tc:
            raise EksikMaddeHatasi("yaya testi yapılamayan şehirde görünür not (karar 59) ve tek cümle (karar 60) aynen yazılmalı")
        if ist.get("metin") != SINIRLILIK_NOTU or not ist.get("baslik") or not n.get("kapsam_eksikligi"):
            raise EksikMaddeHatasi("İstanbul sınaması başlıklı blok ya da POI eksikliği dayanak sayıları eksik")
        if k.get("duzey") not in (SINANMADI, ZAYIF):
            raise EksikMaddeHatasi("yaya testi yapılamayan şehirde etiket 'Henüz sınanmadı' ya da daha zayıf olmalı")
    else:
        if n["sade"] != SADE_NOT:
            raise EksikMaddeHatasi("sade sınırlılık notu aynen yazılmalı")
        if n["sinirlilik"] != SINIRLILIK_NOTU:
            raise EksikMaddeHatasi("sınırlılık notu aynen yazılmalı")
        if k.get("spearman") is None and not n.get("sinirlilik_ek"):
            raise EksikMaddeHatasi("yaya akışı testine girmeyen iş türünde 'bu teste girmedi' notu eksik")
        if k.get("spearman") is None and not any("için yapılmadı" in x for x in n.get("sade_ek") or []):
            raise EksikMaddeHatasi("yaya akışı testine girmeyen iş türünde sade 'için yapılmadı' satırı eksik")
    if not ekran.get("agirlik_etiketi"):
        raise EksikMaddeHatasi("ağırlık etiketi eksik")
    if ekran.get("bos"):
        if ekran.get("kartlar"):
            raise EksikMaddeHatasi("boş sonuçta kart olamaz")
        return
    if not ekran.get("kartlar") or not ekran.get("kapsam") or not ekran.get("kapsam_sade"):
        raise EksikMaddeHatasi("kapsam bilgisi eksik")
    for kart in ekran["kartlar"]:
        satirlar = kart.get("sira_cumleleri") or []
        if not satirlar or not re.search(r"Varsayımlar değişirse|Varsayımlar değişse de", satirlar[0]) or kart.get("sira_alt") is None or kart.get("sira_ust") is None:
            raise EksikMaddeHatasi("sıra aralığı kartı eksik")
        m = kart.get("sira_metni") or ""
        if "ağırlıklar değişince" not in m:
            raise EksikMaddeHatasi("sıra aralığı kartı eksik")
        if kart.get("aralik_notu") != ARALIK_NOTU:
            raise EksikMaddeHatasi("sıra aralığı notu eksik")
        if ekran["filtre_var"] and not (len(satirlar) == 2 and "bölge arasında" in satirlar[0] and kart.get("sehir_sira_metni") and "bölge içinde" in m):
            raise EksikMaddeHatasi("süzgeçli sırada 'N bölge arasında' ve şehir sırası birlikte yazılmalı")
        if ekran["filtre_var"] and not ("arasında oynar" in satirlar[1] or "sırası değişmiyor" in satirlar[1]):
            raise EksikMaddeHatasi("şehir sırası aralığıyla yazılmalı")
        if not kart.get("kapsam"):
            raise EksikMaddeHatasi("kartta kapsam bilgisi eksik")
        if kart["kapsam_uyarisi"] and not (any("kapsama oranı" in x for x in kart["kapsam"]) and kart.get("kapsam_uyarilari")):
            raise EksikMaddeHatasi("kısmi kapsam uyarısı kapsama oranını taşımalı")
        if not kart.get("gerekce") or not kart.get("rakip_cumlesi"):
            raise EksikMaddeHatasi("kart gerekçesi ya da rakip cümlesi eksik")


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
    if n.get("kapsam_eksikligi"):
        satirlar.extend(n["kapsam_eksikligi"])
    return satirlar


def _dis_aktarim_kartlari(ekran):
    """Dışa aktarılan bölgeler: süzgece uyan BÜTÜN sıralanan bölgeler (yalnızca ekranda gösterilenler değil)."""
    return ekran.get("tum_kartlar") or ekran["kartlar"]


def _virgullu_sayi(x, basamak):
    """Sayıyı verilen basamağa yuvarlar ve ondalık işaretini virgülle yazar (binlik ayracı yok)."""
    return str(float(round(x, basamak))).replace(".", ",")


def csv_olustur(ekran):
    """Ayrıntılı CSV metni, Türkçe Excel biçimi (karar 63): ayraç ';', ondalık sayılar (bölge endeksi, enlem, boylam) virgüllü; uydu bağlantısındaki
    koordinat noktalı kalır. Baştaki '# ' satırları tam notları taşır; her not tek hücredir (';' ya da tırnak içeren not tırnaklanır). Süzgece uyan bütün
    sıralanan bölgeler; ad içeren sütun yok. İndirirken UTF-8 BOM'lu kodlanır. Sütunlar: ..., 'gerekce' (6.2d), en sonda 'uydu_baglantisi' (karar 62)."""
    o = io.StringIO()
    w = csv.writer(o, delimiter=";", lineterminator="\n")
    for s in dis_aktarim_notlari(ekran):
        w.writerow(["# " + s])
    w.writerow(["suzgec_ici_sira", "suzgec_ici_sira_alt", "suzgec_ici_sira_ust", "suzgec_ici_bolge_sayisi",
                "sehir_sira", "sehir_sira_alt", "sehir_sira_ust", "sehir_bolge_sayisi", "ilce", "kapsam", "aday_hucre",
                "bolge_endeksi_0_100", "enlem", "boylam", "bolge_kodu_h3", "rakip", "etken_1", "etken_2", "etken_3", "aralik_notu", "gerekce",
                "uydu_baglantisi"])
    for k in _dis_aktarim_kartlari(ekran):
        et = (k["etkenler"] + ["", "", ""])[:3]
        w.writerow([k["sira"], k["sira_alt"], k["sira_ust"], k["kume_bolge_sayisi"], k["sehir_sira"], k["sehir_sira_alt"], k["sehir_sira_ust"],
                    k["sehir_bolge_sayisi"], k["ilce"], " | ".join(k["kapsam"]), k["aday_hucre"], _virgullu_sayi(k["skor"], 2),
                    _virgullu_sayi(k["lat"], 6), _virgullu_sayi(k["lng"], 6), k["bolge"], k["rakip_metni"], *et, ARALIK_NOTU, k["gerekce"], k["uydu"]])
    return o.getvalue()


SADE_CSV_SUTUNLARI = ("Sıra", "İlçe", "Gerekçe", "Rakip", "Sıra aralığı")


def sade_csv_olustur(ekran):
    """Özet (sade CSV): sütunlar sıra, ilçe, gerekçe, rakip, sıra aralığı; ayraç ';' (Türkçe Excel). Notlar dosyanın başında tek hücreli satırlardır:
    sade not (+ ek satırlar), karar 51 tam metni, kalite etiketi (düzey ve düz açıklama), sıra aralığı notu. Süzgece uyan bütün sıralanan bölgeler.
    Metni döndürür; indirirken UTF-8 BOM'lu kodlanır. Bölge kimliği ve işletme adı yok."""
    o = io.StringIO()
    w = csv.writer(o, delimiter=";", lineterminator="\n")
    n, k = ekran["notlar"], ekran["kalite"]
    w.writerow([f"{ekran['sehir_adi']} / {ekran['is_turu_adi']}: sıralanan bölgeler (özet)"])
    w.writerow([n["sade"]])
    for x in n["sade_ek"]:
        w.writerow([x])
    w.writerow([n["sinirlilik_ek"] if ekran.get("yaya_testi_yok") else n["sinirlilik"]])      # Sakarya: karar 59 notu sade notun içinde; burada karar 60 cümlesi
    w.writerow([f"{k['baslik']}. {k['aciklama']}"])
    w.writerow([n["aralik"]])
    if ekran["filtre_var"]:
        w.writerow(["Sıra, seçtiğiniz bölgeler arasındaki sıradır; bütün şehirdeki sıra ayrıntılı dosyadadır."])
    w.writerow([dosya_kapsam_notu(ekran)])                 # dosyadaki bütün bölgelerden; ekrandaki ilk N karttan değil
    w.writerow([])
    w.writerow(list(SADE_CSV_SUTUNLARI))
    for c in _dis_aktarim_kartlari(ekran):
        w.writerow([c["sira"], c["ilce"], c["gerekce"], c["rakip_cumlesi"], c["sira_araligi"]])
    return o.getvalue()


def kml_olustur(ekran):
    """KML metni: her bölge için altıgen çokgen ve açıklama (sıra, aralık, kapsam, neden önerildi) + belge notları."""
    belge = "\n".join(dis_aktarim_notlari(ekran))
    p = ['<?xml version="1.0" encoding="UTF-8"?>', '<kml xmlns="http://www.opengis.net/kml/2.2">', "<Document>",
         f"<name>{escape(ekran['sehir_adi'] + ' / ' + ekran['is_turu_adi'])}</name>",
         f"<description>{escape(belge)}</description>"]
    for k in _dis_aktarim_kartlari(ekran):
        halka = list(h3.cell_to_boundary(k["bolge"]))
        halka.append(halka[0])
        koord = " ".join(f"{lng:.6f},{lat:.6f},0" for lat, lng in halka)
        acik = [k["baslik"], *k["sira_cumleleri"], k["gerekce"], k["rakip_cumlesi"], *k["kapsam_uyarilari"], "Ayrıntı:"] + [k["sira_metni"]] + ([k["sehir_sira_metni"]] if k["sehir_sira_metni"] else []) + [k["aralik_notu"], k["skor_metni"],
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
             "donen_bolgeler": [{"sira": k["sira"], "bolge": k["bolge"]} for k in ekran["kartlar"][:bb.ILK_N]]}
    yol = d / f"kullanim_{simdi.strftime('%Y-%m')}.jsonl"
    with open(yol, "a", encoding="utf-8") as f:
        f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
    return yol
