# Veri raporu: Faz 6.2c yaş katmanı ölçümü (20-34), İstanbul

Tarih: 2026-12-19. Görev: `tasks/faz6-yas-katmani.md`. Sorumlu: veri-ajani. Değerlendirici denetimi bekleniyor.

## Durum
Ölçüm tamamlandı. Sonuç: **"değişmiyor"** (sayılan 38 ilçenin 38 tanesi "dar"). Ölçüt görev dosyasında veriye bakılmadan sabitlenen ölçüttür ve değiştirilmemiştir. Bu sonuçla karar 45 ve karar 53 gereği uygulamaya yaş katmanı ve hedef kitle filtresi **eklenmez**. Sakarya ölçümü 6.3'ten sonra aynı araçla yapılır (`--sehir sakarya`; bu görevde yapılmadı).

Sonucun anlamı (yalnızca ölçülen): aday hücrelerde 20-34 payı ilçe **içinde** neredeyse sabit; ilçeler **arasında** farklı (aşağıdaki "Gözlem"). Ölçüt ilçe içi değişimi sorduğu için sonuç "değişmiyor"dur; ilçeler arası fark bu ölçütün konusu değildir ve katman kararı kullanıcıya aittir.

## Ölçüt (aynen)
- Her ilçe için aday hücrelerin 20-34 payının 10. ve 90. yüzdeliği; genişlik = p90 − p10 (yüzde puanı). Genişliği 2,0 puandan **dar** (p90 − p10 < 2,0) olan ilçe "dar" sayılır; sayılan ilçelerin en az yarısı dar ise "değişmiyor".
- **2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur.**
- Sayılan ilçe: en az 10 aday hücresi olan ilçe. Yüzdelik: numpy doğrusal aradeğerleme. Pay = (20-24 + 25-29 + 30-34, kadın + erkek) / (T_F + T_M), hücre bazında, yüzde.

## Girdi dosyaları
- `data/ham/worldpop_yas/tur_{f,m}_{20,25,30}_2025_CN_100m_R2025A_v1.tif` (6 dosya) ve `tur_T_F_...tif`, `tur_T_M_...tif` (git dışı; boyutlar ve SHA-256 `data/KUNYE.md` Faz 6 satırında).
- `features/endeks_market_tek_istanbul.parquet` (aday kümesi: 18.071 hücre; yalnızca `h3` ve `adm2_pcode` okundu, dosya değişmedi).
- `data/islenmis/h3_istanbul.parquet` (mevcut `nufus` sütunu, karşılaştırma için), `data/islenmis/hucre_ilce_istanbul.parquet` (yalnızca ilçe adı eşlemesi).
- Mevcut araçlar: `tools/h3_indirge.py` (piksel-hücre kuralı), `tools/nufus_cek.py` (kırpma), `tools/sehir.py`.

## Çıktı dosyaları
- `tools/yas_katmani.py` (şehir parametreli), `tests/test_yas_katmani.py` (uydurma veri).
- `data/islenmis/yas_2034_istanbul.parquet` (git dışı; tüm bbox hücreleri, `aday` bayrağıyla; hücre başına 20-34 nüfusu, toplam, pay).
- `models/yas_katmani_istanbul.json` (özet; hücre kimliği yok).
- `data/ham/worldpop_yas/kirpik_istanbul/` (kırpık rasterlar, git dışı), `gecici/yas_katmani/` (git dışı: bağlantı listesi, SHA listesi, ad hoc kontrol betiği `kontrol.py`, rapor üretici `rapor_yaz.py`).
- `data/KUNYE.md`: Faz 6 WorldPop yaş-cinsiyet bölümü (iki satır).
- `reports/veri-faz6-yas-katmani.md` (bu dosya).

## Ne yapıldı
1. **Kaynak kontrolü (indirmeden önce).** WorldPop dizin sayfası: `AgeSex_structures/Global_2015_2030/R2025A/2025/TUR/v1/100m/constrained/`; türü dizin yolundan (`.../constrained/`) ve dosya adındaki `CN` ekinden alındı (WorldPop DOI sayfası WP00841 türü belirtmiyor; hub dosya açıklama listesi CN'yi constrained olarak tanımlıyor), sürüm R2025A v1, yıl 2025, 100 m (DOI 10.5258/SOTON/WP00841; WorldPop sayfası: lisans CC BY 4.0). Mevcut nüfus rasteri de R2025A v1 constrained 100 m; **aynı tür ve sürüm**. HTTP başlıklarından dosya boyutları (bayt): f_20 77.292.770; f_25 77.293.088; f_30 77.282.524; m_20 77.302.872; m_25 77.304.242; m_30 77.292.104; T_F 77.383.864; T_M 77.385.138. İndirilen 8 dosyanın toplamı 618.536.602 bayt (618,5 MB) (3 GB sınırının altında). Tüm Türkiye yaş-cinsiyet paketi (zip) 4,2 GB olduğu için indirilmedi; tek tek `.tif` dosyaları indirildi. Yaş oranlarının hangi idari düzeyden geldiği WorldPop sayfasında **yazmıyor** (bkz. Bilinmeyenler).
2. **İndirme.** `curl` ile yeniden denemeli, 8 dosya; indirilen bayt sayıları başlıktaki boyutlarla birebir eşit; hepsi tek denemede tamamlandı. SHA-256 alındı (KUNYE).
3. **Kırpma ve indirgeme.** 8 raster mevcut `nufus_cek.kirp` ile İstanbul bbox'ına (28,5 40,8 29,5 41,3; 600x1200 piksel) kırpıldı. Mevcut `h3_indirge.nufus_hucre` ile (piksel merkezi hücreye atanır) H3 çözünürlük 9 hücre toplamları alındı; 6 yaş-grubu toplanıp 20-34 nüfusu, T_F + T_M toplanıp hücre toplamı elde edildi.
4. **Ölçüm.** Aday hücreler (18.071); toplamı 0 olan 248 hücre dışarıda; kalan 17.823 hücre. 38 ilçe sayıldı, sayılmayan ilçe yok (en az aday hücreli ilçe 60 hücreye sahip).

## Sonuç tablosu
Tüm değerler yüzde puanı (pay). Son sütun duyarlılıktır (toplamı 50'den az hücreler çıkarılınca: hücre / genişlik); yalnızca bilgi, karar değişmez.

| Kod | İlçe | Hücre | p10 | p90 | Genişlik (p90−p10) | Ölçüt | Duyarlılık (hücre / genişlik) |
|---|---|---|---|---|---|---|---|
| TUR034001 | Adalar | 89 | 18,818 | 18,818 | 0,0000 | dar | 39 / 0,0000 |
| TUR034002 | Arnavutkoy | 2.256 | 26,616 | 26,616 | 0,0001 | dar | 687 / 0,0000 |
| TUR034003 | Atasehir | 217 | 23,186 | 23,399 | 0,2125 | dar | 217 / 0,2125 |
| TUR034004 | Avcilar | 320 | 24,416 | 24,416 | 0,0000 | dar | 244 / 0,0000 |
| TUR034005 | Bagcilar | 193 | 25,210 | 25,211 | 0,0012 | dar | 193 / 0,0012 |
| TUR034006 | Bahcelievler | 142 | 25,219 | 25,224 | 0,0052 | dar | 142 / 0,0052 |
| TUR034007 | Bakirkoy | 255 | 19,260 | 19,676 | 0,4161 | dar | 245 / 0,5279 |
| TUR034008 | Basaksehir | 790 | 23,946 | 23,946 | 0,0001 | dar | 577 / 0,0000 |
| TUR034009 | Bayrampasa | 81 | 23,958 | 24,188 | 0,2301 | dar | 81 / 0,2301 |
| TUR034010 | Besiktas | 153 | 21,688 | 21,998 | 0,3093 | dar | 153 / 0,3093 |
| TUR034011 | Beykoz | 1.677 | 22,393 | 22,393 | 0,0001 | dar | 523 / 0,0000 |
| TUR034012 | Beylikduzu | 325 | 21,951 | 21,951 | 0,0000 | dar | 325 / 0,0000 |
| TUR034013 | Beyoglu | 74 | 25,498 | 25,586 | 0,0883 | dar | 74 / 0,0883 |
| TUR034014 | Buyukcekmece | 833 | 21,618 | 21,618 | 0,0001 | dar | 472 / 0,0000 |
| TUR034015 | Catalca | 682 | 20,492 | 20,492 | 0,0002 | dar | 43 / 0,0000 |
| TUR034016 | Cekmekoy | 780 | 24,967 | 24,967 | 0,0001 | dar | 367 / 0,0000 |
| TUR034017 | Esenler | 149 | 25,681 | 26,230 | 0,5490 | dar | 129 / 0,5490 |
| TUR034018 | Esenyurt | 370 | 26,766 | 26,923 | 0,1568 | dar | 370 / 0,1568 |
| TUR034019 | Eyupsultan | 1.232 | 24,619 | 24,620 | 0,0001 | dar | 390 / 0,0000 |
| TUR034020 | Fatih | 130 | 23,875 | 23,875 | 0,0000 | dar | 130 / 0,0000 |
| TUR034021 | Gaziosmanpasa | 99 | 24,075 | 24,133 | 0,0581 | dar | 99 / 0,0581 |
| TUR034022 | Gungoren | 60 | 25,212 | 25,270 | 0,0584 | dar | 60 / 0,0584 |
| TUR034023 | Kadikoy | 213 | 20,048 | 20,048 | 0,0000 | dar | 213 / 0,0000 |
| TUR034024 | Kagithane | 124 | 26,896 | 27,209 | 0,3131 | dar | 121 / 0,1422 |
| TUR034025 | Kartal | 308 | 23,028 | 23,060 | 0,0325 | dar | 265 / 0,0198 |
| TUR034026 | Kucukcekmece | 329 | 24,842 | 24,842 | 0,0000 | dar | 315 / 0,0000 |
| TUR034027 | Maltepe | 422 | 24,666 | 24,666 | 0,0000 | dar | 325 / 0,0000 |
| TUR034028 | Pendik | 991 | 24,475 | 24,475 | 0,0001 | dar | 578 / 0,0000 |
| TUR034029 | Sancaktepe | 388 | 26,618 | 26,618 | 0,0000 | dar | 308 / 0,0000 |
| TUR034030 | Sariyer | 1.022 | 23,371 | 23,371 | 0,0001 | dar | 543 / 0,0000 |
| TUR034032 | Sultanbeyli | 229 | 26,682 | 26,682 | 0,0000 | dar | 207 / 0,0000 |
| TUR034033 | Sultangazi | 284 | 25,482 | 25,482 | 0,0000 | dar | 225 / 0,0000 |
| TUR034034 | Sile | 726 | 20,674 | 20,674 | 0,0003 | dar | 47 / 0,0000 |
| TUR034035 | Sisli | 94 | 26,711 | 27,209 | 0,4984 | dar | 94 / 0,4984 |
| TUR034036 | Tuzla | 996 | 24,687 | 24,687 | 0,0000 | dar | 621 / 0,0000 |
| TUR034037 | Umraniye | 386 | 24,445 | 24,465 | 0,0202 | dar | 369 / 0,0273 |
| TUR034038 | Uskudar | 305 | 23,806 | 23,806 | 0,0000 | dar | 305 / 0,0000 |
| TUR034039 | Zeytinburnu | 99 | 26,447 | 27,186 | 0,7392 | dar | 99 / 0,7392 |

- Sayılan ilçe 38, dar 38, sayılmayan 0. Karar: **değişmiyor**.
- Genişlikler: en küçük 0,000001, medyan 0,000128, en büyük 0,7392 puan (Zeytinburnu). En büyük genişlik de 2,0 puanın altındadır; sonuç ölçütün sınırına yakın değildir.
- Aday hücrelerde genel pay özeti (ilçesiz, bilgi): en az 18,82, p10 20,67, medyan 24,48, p90 26,62, en çok 27,21 yüzde.

## Duyarlılık (bilgi, karar değil)
Toplam nüfusu 50'den az aday hücreler çıkarılınca kalan 10.195 hücre; sayılan 38 ilçe, dar 38, sayılmayan 0; en büyük genişlik 0,7392 puan; sonuç **değişmiyor**. Karar değişmedi.

## Gözlem (ölçüt dışı, yorumsuz)
- Aday hücrelerin 17.823 tanesinden 16.681'i (%93,6) kendi ilçesinin medyan payından 0,01 puandan az sapıyor (`gecici/yas_katmani/kontrol.py`). İlçe başına ayrı pay değeri sayısı (6 ondalık) medyanda 47,5, en çokta 414.
- İlçelerin orta değerleri (p10 ile p90 ortası) en az 18,82, en çok 27,05 yüzde arasında; yani pay ilçeler arasında değişiyor, ilçe içinde değişmiyor. Bu örüntü, yaş oranlarının ilçe (ya da benzer bir idari) düzeyinde uygulandığıyla uyumludur; WorldPop belgesinde bunu doğrulayan bir ifade bulunamadı, bu nedenle bir bilgi olarak değil olası açıklama olarak kayıtlıdır. Hücre düzeyinde yaş bilgisi taşıdığı iddia edilemez.
- Genişliği 0,2 puanı aşan ilçelerde (Zeytinburnu, Esenler, Bakırköy, Şişli, Kağıthane, Beşiktaş, Bayrampaşa, Ataşehir) küçük sapmalar var; nedeni bu görevde araştırılmadı.

## Doğrulama
- **Dosya bütünlüğü:** 8 dosyanın bayt boyutu sunucu başlığı ile aynı; hepsi GeoTIFF olarak açıldı, 22.983x7.552 piksel, EPSG:4326, float32, nodata -99999, mevcut nüfus rasteriyle aynı ızgara ve dönüşüm. Dosyalar boş değil (kırpık rasterlarda 262.345 geçerli piksel, hepsinde aynı sayı).
- **Değer aralığı (kırpık, 8 raster):** negatif değer yok; en küçük 0; en büyük: yaş grupları 20,14 ile 24,96 arası (piksel başına kişi), T_F 247,11, T_M 259,05. Kırpık toplamlar: T_F 8.244.659, T_M 8.179.162; 6 yaş grubu toplamı 4.042.469 (bbox toplamının %24,6).
- **Aday hücre sayısı:** 18.071 (18.071 ile tutarlı). Dışarıda kalan 248 hücrenin hepsinde yaş-dosyası toplamı 0; bunlar mevcut `nufus` sütunu 0 olan aday hücrelerle aynıdır (248 / 248). Başka gerekçeyle dışarıda kalan hücre yok.
- **Toplam nüfus karşılaştırması:** aday hücrelerde mevcut `nufus` toplamı 15.951.863; yaş dosyalarından T_F + T_M toplamı 15.951.863; göreli fark %-0,0000003 (eşik %2: aşılmadı). Hücre başına korelasyon 1,000000, hücre başına en büyük mutlak fark 0,00016 kişi. Bbox toplamları: mevcut 16.423.821, yaş dosyaları 16.423.821. Yani T_F + T_M, mevcut nüfus rasteriyle (satır 5) pratikte aynı değerleri taşıyor.
- **Pay aralığı:** hücre payı 0-100 içinde (en büyük 27,21).
- **Testler:** `tests/test_yas_katmani.py` 12 test (yüzdelik, 0 nüfus, 10 hücre sınırı, yarı eşitliği, 2,0 puan sınırı, duyarlılık, uçtan uca, çıktının üzerine yazmama). Tam `pytest -q`: 897 geçti, 4 atlandı (269,8 sn; testler 12 yeni test dahil).
- **Kontroller:** `tools/ad_taramasi.py`: TEMİZ (bulgu yok; rapor ve çıktılar yazıldıktan sonra yeniden çalıştırıldı). `tools/ileriye_kayit.py --sehir istanbul --dogrula`: TAMAM (14 dosya; kayıt commit 9a8c938). `tools/market_tek.py --sehir istanbul --dogrula`: TAMAM (3 dosya; kayıt commit c47808b).
- **Bağımsız yeniden hesap (değerlendirici için):** bir ilçenin p10/p90 değeri `data/islenmis/yas_2034_istanbul.parquet` içinden (`aday` ve `toplam_yas_dosyalari > 0` süzgeciyle, `pay_yuzde` üzerinde `numpy.percentile(..., [10, 90])`) yeniden hesaplanabilir; JSON ile eşleşmelidir. Bağımsız yeniden hesabı değerlendirici yapar; bu görevde yapılmadı.
- **Dokunulmayanlar:** `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt ve `features/` dosyaları değişmedi; `data/firma/` açılmadı; siyasi veri yok; proje dışına dosya yazılmadı.

## Kartta kullanılacak ifade
Uygulamada bu katman eklenirse: "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez." Uygulamada "20-34" yazılır, "18-35" yazılmaz. (Bu görevin sonucu katman eklenmemesi yönündedir.)

## Bilinmeyenler ve riskler
- **Yaş oranlarının idari düzeyi bilinmiyor.** WorldPop sayfası bunu yazmıyor; yukarıdaki örüntü yalnızca uyumlu olduğunu gösterir. "Değişmiyor" sonucu, uygulama ihtiyacını değil, **bu ürünün** hücre düzeyinde ilçe içi yaş bilgisi taşımadığını gösterir; gerçek ilçe içi yaş dağılımının sabit olduğu anlamına gelmez.
- 2 puan eşiği keyfidir ve kaynağı yoktur. Genişlikler eşikten çok küçük (en büyüğü 0,74 puan) olduğu için eşik 1 puana indirilse bile sonuç değişmezdi; bu bir not olup ölçütü değiştirmez.
- Ürün 2025 modelleme tahminidir, sayım değildir; BM toplamına göre düzeltilmemiştir. Pay "bölgede oturanları" gösterir, çalışanları ve gezenleri göstermez.
- **Kaynak kaydı uyarısı (karar yöneticide):** `data/KUNYE.md` satır 5'te mevcut nüfus rasteri için yazılan DOI (10.5258/SOTON/WP00840), WorldPop DOI sayfasında 30 arc-sn (1 km) constrained toplam olarak geçiyor; 100 m constrained toplam için sayfada 10.5258/SOTON/WP00839 listeleniyor. Dosya adı (`..._CN_100m_R2025A_v1.tif`) 100 m'dir. Satır 5 değiştirilmedi.
- Sakarya için ölçüm yapılmadı; aday kümesi ve ilçe adı eşlemesi (`hucre_ilce_sakarya.parquet`, `endeks_market_tek_sakarya.parquet`) 6.3 sonrası gerekir.
- Genişliği 0,2 puanı aşan sekiz ilçedeki küçük sapmanın nedeni (ör. sınır uyuşmazlığı) araştırılmadı.
- Değerlendirici denetimi ve ilçe p10/p90 bağımsız yeniden hesabı bekleniyor.
