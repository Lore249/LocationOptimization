# Model raporu: faz6-spor-salonu-profil (spor salonu profil taslağı, İstanbul)

## Sade özet

Beşinci iş türü "Spor salonu" için yalnızca bir **profil taslağı** hazırlandı: beş bileşen, işaretleri ve "varsayılan" ağırlıkları var; her ağırlığın tek cümlelik gerekçesi yazıldı. **Endeks hesaplanmadı, sıralama ve harita üretilmedi**; ağırlıklar kullanıcı onayına gelir ve onaydan önce kesin sayılmaz (karar 53). Tanım yalnızca Overture `taxonomy.primary = gym`; rakip aynı tanımdaki salonlardır ve işareti negatiftir (kullanıcı kararı, 2026-12-19).

- **Kayıt sayısı:** İstanbul'da (Overture 2026-11-18.0) 4.426 `gym` kaydı var; hepsinin `operating_status` değeri boş (kalıcı ya da geçici kapalı kayıt yok). 4.341'i aday hücrelerde, 4.426'sı H3 tablosundaki hücrelerde; 2.485 hücrede en az bir kayıt var, hücre başına en çok 14.
- **Aday hücrelerde rakip sayısı (10 dk yürüme çevresi):** 18.071 aday hücrenin 10.755'inde (%59,5) kaynakta hiç `gym` kaydı yok; ortalama 2,42, medyan 0, 75. yüzdelik 3, 90. yüzdelik 8, 95. yüzdelik 13, en çok 72. Bu, o hücrelerde salon olmadığı anlamına gelmez; yalnızca veri kaynağında kayıt yok.
- **Kalite kontrolü kuralı** (`tasks/faz6-spor-salonu-kalite-kurali.md`) örnek çekilmeden yazıldı: 50 örnek, seed 20261221 (alt örnek 20261222), eşik 40/50. **Örnek çekilmedi, elle bakış yapılmadı.** 40/50 geçilmezse iş türü "yalnızca endeks" ve Zayıf etiketle çıkar (karar 53).
- Bu raporda başarı ya da kalite hükmü verilmez; değerlendirmeyi değerlendirici ve kullanıcı yapar.

## Durum

Taslak tamamlandı; değerlendirici denetimi bekliyor. Commit yapılmadı. Ağırlıklar kullanıcı onayı bekliyor.

## Girdi ve çıktı

- Girdi: Overture `places_istanbul_bbox_2026-11-18.parquet` (432.226 kayıt; yalnızca `geometry`, `taxonomy`, `operating_status` okundu; **ad sütunu okunmadı**), `features/kategori_10dk_istanbul.parquet` (40.132 hücre, `aday_f5` = 18.071), mevcut profiller (`models/profiller/*.json`, `models/profiller_v2/market.json`; değiştirilmedi).
- Çıktı: `models/profiller_v2/spor_salonu.json` (taslak), `tasks/faz6-spor-salonu-kalite-kurali.md`, `models/spor_salonu_sayim_istanbul.json` (yalnızca sayılar), `tools/spor_salonu_sayim.py`, `tests/test_spor_salonu.py`, bu rapor.
- Geçici dosyalar (git dışı): `gecici/spor_salonu/sayim_istanbul.json` (aracın ilk çıktısı; `models/` içindekiyle aynı), `gecici/spor_salonu/bagimsiz.py` (bağımsız yeniden sayım betiği).

## 1. Sayımlar (ad yok)

Sayım aracı: `tools/spor_salonu_sayim.py` (mevcut `kategori_say` ve `yurume_esigi_m` kullanır; yeni sayım yöntemi yok). Eşik: 10 dk = 615,4 m kuş uçuşu (hız ve dolaşım katsayısı kalibre edilmedi).

| Ölçü | Değer |
|---|---|
| `gym` kaydı (İstanbul, 2026-11-18.0) | 4.426 |
| `operating_status` dağılımı | boş 4.426; kapalı 0 |
| H3 tablosunda hücresi olan kayıt | 4.426 |
| Aday hücrede (aday_f5) bulunan kayıt | 4.341 |
| En az bir kaydı olan hücre | 2.485 |
| Hücre başına en çok kayıt | 14 |
| Aday hücre sayısı | 18.071 |
| Aday hücrede 10 dk içi `gym` = 0 | 10.755 (%59,5) |
| Aday hücrede 10 dk içi ortalama / medyan / en çok | 2,42 / 0 / 72 |
| Aday hücrede 10 dk içi 75. / 90. / 95. yüzdelik | 3 / 8 / 13 |

Bağımsız yeniden sayım (`gecici/spor_salonu/bagimsiz.py`; geopandas yerine shapely/pyarrow, `BallTree.query_radius(count_only)`, H3 ataması ayrı): 4.426 kayıt, 10.755 sıfır, ortalama 2,416, en çok 72, 4.341 aday hücrede kayıt, 2.485 dolu hücre; hepsi araç çıktısıyla aynı.

**Yakın kategoriler (yalnızca bilgi; tanıma eklenmez):**

| `taxonomy.primary` | Kayıt |
|---|---|
| `pilates_studio` | 858 |
| `swimming_pool` | 455 |
| `sport_or_fitness_facility` | 436 |
| `dance_studio` | 351 |
| `martial_arts_club` | 203 |
| `yoga_studio` | 141 |
| `fitness_trainer` | 96 |
| `gymnastics_center` | 60 |
| `boxing_class` | 45 |
| `sport_or_recreation_club` | 19 |
| `boxing_gym`, `health_and_wellness_club`, `sports_school` | 2 + 2 + 2 |
| `fitness_center`, `sports_club` (bu Overture sürümünde kategori yok) | 0 |

`sport_or_fitness_facility` (436) adı itibarıyla salon içerebilir; tanım kullanıcı kararıyla yalnızca `gym` olduğu için sayılmaz. Bu kategorinin içeriği incelenmedi (bilinmeyenler).

## 2. Bileşen tablosu (taslak, endeks hesaplanmadı)

| Bileşen | Özellik sütunu | Yön | Önerilen ağırlık | Gerekçe (tek cümle) | Kaynak |
|---|---|---|---|---|---|
| Yerleşik nüfus (10 dk) | `nufus_10dk` (`features/h3_ozellikler_istanbul.parquet`; mevcut) | + | 0,35 | Üyelerin büyük bölümünün evine yakın salonu seçtiği varsayımıyla yürüme erişimindeki yerleşik nüfus talebin ana ölçüsüdür. | varsayım |
| Çalışan yoğunluğu vekili (ofis POI) | `kat10_spor_salonu_ofis_yogunlugu` (üretilecek; küme `coworking_space` + `corporate_or_business_office`, `kat10_ticari_ofis_ofis_yogunlugu` ile aynı) | + | 0,15 | Gündüz nüfusu verisi olmadığından ofis POI sayısı, işine yakın salon arayan çalışan kitlesinin vekilidir. | varsayım |
| Ulaşım erişimi | `kat10_spor_salonu_ulasim` (üretilecek; küme `bus_station`, `metro_station`, `train_station`, `kat10_ticari_ofis_ulasim` ile aynı) | + | 0,10 | Duraklara yakınlık işe gidiş-dönüş yolunda salona uğranabilirliğin vekilidir; Overture durak kapsamı eksik olabileceğinden düşük ağırlık. | varsayım |
| Gece ışığı | `isik` (VIIRS; mevcut) | + | 0,15 | Üyelik ücreti ödeme gücü için doğrulanmamış bir refah vekili; market profilindeki 0,15 ağırlık örnek alındı. | varsayım |
| Rakip: spor salonu | `kat10_spor_salonu_rakip` (üretilecek; küme `gym`) | - | 0,25 | Üyeler yürüme mesafesindeki salonlar arasında paylaşıldığı için aynı tanımdaki salon sayısı negatif yönlü arz baskısıdır. | kullanıcı kararı (yön); ağırlık varsayım |
| **Toplam** | | | **1,00** | | |

Yöntem mevcut profillerle aynıdır; yeni yöntem yok: bileşenler aday hücrelerde yüzdelik sırasına çevrilir ('-' için 1 - yüzdelik), ağırlıklı toplam alınır. Sıra aralığı örnekleme kuralı: 1.000 deneme, seed 20261208, her ağırlık 0,8-1,2 katı (geniş duyarlılık 0,5-1,5), satır toplamı 1'e normalize. Hiçbir ağırlığın kaynağı yoktur; hepsi "varsayilan". Taslakta olmayanlar (`bekleyen_bilesenler`): Huff beklenen çekim, `poi_10dk`, yaş katmanı (6.2c ölçümü bitmedi), `sport_or_fitness_facility`.

`ofis_yogunlugu` ve `ulasim` sütunları ticari ofis profilindekilerle aynı kümeden sayılır; onaydan sonra yeni sütun üretmek yerine mevcut sütunlar yeniden kullanılabilir (sonuç aynıdır). Bu bir öneridir, uygulama onay sonrası görevde karar verilir.

### Kafe ve ofis profilleriyle benzerlik riski (yalnızca metin; hesap yok)

- **Ortak bileşenler:** nüfus ve ışık kafe ve ofis profillerinde de var; ofis yoğunluğu ticari ofis profilindeki kümeyle aynı; ulaşım ticari ofis ve kafe profilindeki kümeyle aynı. Karar 51 bu üç profilin zaten "büyük ölçüde ortak kentsel yoğunluk bileşenine dayandığını" kayda geçirdi; spor salonu da aynı kentsel yoğunluk bileşenini paylaşıyor.
- **Ayrışmayı ne sağlayabilir:** (a) rakip bileşeni negatif işaretli ve kafe profilindeki olumlu kümeleşmenin tersi yönde; (b) ofis ve ulaşım toplam ağırlığı 0,25 (ticari ofiste 0,50, kafe-restoranda 0,35); (c) nüfus ağırlığı 0,35 ile en yüksek. Bunların gerçekte ne kadar ayrıştırdığı bilinmiyor; benzerlik ölçümü (ilk 20 ortaklığı, Spearman) onaydan sonra endeks hesaplanınca yapılır (6.2b 3. adım).
- Rakip bileşeninin işareti negatif olduğu için, talebi yüksek yerlerde çok sayıda salon varsa o hücreler aşağı çekilir; salon kümelerinin olumlu etkisi (aynı caddede birbirini besleyen salonlar) modellenmedi.

## 3. Kullanıcıya sorulacak ağırlık soruları (en fazla 3)

Kalite kontrolünün eşiği (40/50) ve seed'ler kural dosyasında sabit; yön (rakip negatif) kullanıcı kararıdır. Soru olarak yalnızca ağırlıklar kaldı:

1. **Rakip ağırlığı.** Öneri: 0,25. Gerekçe: bu taslakta arzı gösteren tek bileşendir (Huff çekim yok) ve aday hücrelerin %59,5'inde sıfır olduğu için küçük tutulursa arz etkisi neredeyse görünmez, büyük tutulursa kayıt eksikliği sıralamayı bozar; ara değer.
2. **Yerleşik nüfus (0,35) ile ofis yoğunluğu (0,15) dağılımı.** Öneri: 0,35 / 0,15. Gerekçe: salon üyeliğinde ev yakınlığının iş yakınlığından ağır bastığı bir varsayımdır ve elimizde bunu sınayacak veri yok; kafe ve ofis profilleriyle ayrışmayı da nüfus ağırlığı artırır.
3. **Ulaşım (0,10) ile gece ışığı (0,15).** Öneri: 0,10 / 0,15. Gerekçe: ikisi de doğrulanmamış vekildir; ulaşım Overture durak kapsamının eksikliği nedeniyle daha düşük tutuldu, ışık market profilindeki değerle aynı bırakıldı.

## 4. Kalite kontrolü ve etiket

- Kural dosyası: `tasks/faz6-spor-salonu-kalite-kurali.md`. Evren 4.426 `gym` kaydı; `ornek_sec` (mevcut `yerlesim_pozitif` işlevi) ile 50 kayıt, seed 20261221; "uygun / şüpheli / uygun değil" etiketleri; eşik 40/50 (Adım 5.4a ile aynı).
- **Kural, örnek çekilmeden önce yazıldı; commit edilmedi.** Örnek çekimi ve elle bakıştan önce yöneticinin bu kural dosyasını commit etmesi gerekir.
- 40/50'nin altı: "yalnızca endeks" ve Zayıf etiket (karar 53). 40/50 ve üstü: yine yalnızca endeks; etiket, istasyon testi çalıştırılmadıkça "Henüz sınanmadı". Bu sonuçların hiçbiri bu adımda oluşmadı.
- Öneri: istasyon yolcu testi spor salonu için çalıştırılırsa eşik (0,4) ve birim listesi değişmez; sonuç ne olursa olsun yazılır. Kullanıcı kararı gerekir.

## 5. Kontroller

- `tests/test_spor_salonu.py`: 10 test geçti. Kapsam: taslak durumu, ağırlık toplamı 1 ve işaretlerin mevcut okuyucuyla (`endeks.agirlik_denetle`, `ISARETLER`) uyumu, her ağırlığın "varsayilan" olması ve tek cümle gerekçe, **mevcut `profil_oku` taslağı reddediyor** (onaysız ağırlık endekse girmez), `sutun_coz` ile sütun çözümü, `gym` kümesi ve ofis/ulaşım kümelerinin ticari ofis profiliyle aynılığı, yasak ifade kökleri, uydurma veriyle sayım özeti (kapalı kayıt, yakın kategori, sıfır aday), gerçek sayım dosyasında ad olmaması.
- Tam `pytest -q` ve `tools/ad_taramasi.py`: aşağıdaki "Sonuç" satırında.
- Değişmeyenler: `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt dosyası ve mevcut profil dosyalarına dokunulmadı. `tools/bolge_birlestir.py` ve ona ait dosyalara dokunulmadı.
- Ad: hiçbir dosyada işletme adı yok; ad sütunu okunmadı. Ciro, kira ve siyasi veri kullanılmadı; `data/firma/` açılmadı. Proje dışına dosya yazılmadı.

## 6. Bilinmeyenler ve riskler

- **Tanım kapsamı:** Overture'da `sport_or_fitness_facility` (436 kayıt) ve `fitness_trainer` (96 kayıt) ayrı kategori; bunların içinde salon sayılabilecek kayıtlar olabilir, incelenmedi. Tanım yalnızca `gym` olduğundan rakip sayısı eksik olabilir.
- **Rakip kapsamı:** İstanbul'da bu sürümde 4.426 salon kaydı var; gerçek salon sayısı bilinmiyor. Aday hücrelerin %59,5'inde 10 dk çevrede kayıt yok; "kayıt yok" ile "salon yok" ayırt edilemez. Market için kapsam eksikliği (zinciri bilinmeyen mağazalar) belgelenmişti; salon için benzeri sınanmadı.
- **Ağırlıkların kaynağı yok;** hepsi varsayım. Sıra aralığı yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- **Benzerlik:** spor salonunun kafe, ofis ve yazılım endekslerinden ne kadar ayrıştığı sınanmadı (onaydan sonra). Karar 51 benzerliği zaten kayda geçirdi.
- **Negatif rakip işareti:** kümeleşmenin olumlu etkisi modellenmedi; talep yüksek yerlerde salon yoğunluğu doğal olarak yüksek olduğundan negatif işaret bazı iyi alanları aşağı çekebilir. Yön kullanıcı kararıdır; etkisi ölçülmedi.
- **Döngüsellik:** salon kayıtları, hem kalite kontrolünde pozitif etiket hem rakip bileşeni olacak; yerleşim modeli kurulursa rakip bileşeni modelden çıkarılmalıdır (sızıntı kuralı, Adım 5.4a madde 6; yerleşim modeli ayrıca onay ister). Bu adımda model yok.
- **Zaman:** Overture sürümü tek (2026-11-18.0); salon açılış/kapanış zamanı bilinmiyor (kapalı kayıt sayısı 0, bu kapanmış salon olmadığı anlamına gelmez, kaynak durumu işaretlemiyor olabilir).
- **Kuş uçuşu 10 dk:** yol ağı, Boğaz, eğim yok; eşik ve hız kalibre edilmedi.
- **Kalite kontrolü etiketleri ajan değerlendirmesidir;** kullanıcının etiketi farklıysa kullanıcınınki geçerlidir.

## Sonuç (kontroller)

- Tam `pytest -q`: 860 geçti (4 dk 4 sn; 10'u bu görevin testi).
- `tools/ad_taramasi.py`: TEMİZ (bulgu yok); taranan tekil ad 424, serbest zincir adı 6.
