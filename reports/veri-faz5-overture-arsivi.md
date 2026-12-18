# Veri raporu: Faz 5 Overture arşivi (2026-10-21.0)

## Durum
Tamamlandı (indirme ve teknik kontrol), iki sapma beyanıyla: kural 4'e aykırı biçimde market toplamları görüldü ve raporun ilk sürümüne yazıldı; karar 42 şartı Ekim sürümü için sağlanmadı (aşağıda "Yasaklara uyum"). Yalnızca 2026-10-21.0 sürümü, İstanbul ve Sakarya. Aralık sürümü denenmedi. Görev dosyası: tasks/faz5-overture-arsivi.md (karar 41, 42, 44; eski numara 43). Veri yeniden indirilmedi; bu sürümde yalnızca rapor metni düzeltildi (değerlendirici RED, Tur 1).

## Girdi dosyaları
- tasks/faz5-overture-arsivi.md
- tools/poi_cek.py, tools/sehir.py, config/sehirler.json (değiştirilmedi)
- Overture Maps Places, sürüm 2026-10-21.0 (ağdan, araç üzerinden)

## Çıktı dosyaları (data/ham/overture/, git dışı)
| Dosya | Boyut (bayt) | SHA-256 |
|---|---|---|
| places_istanbul_bbox_2026-10-21.parquet | 73992251 | 79dca0a01ebc9b64171b606995a667ded9e2b2494fa4d2ef518077d0e2820334 |
| marketler_istanbul_bbox_2026-10-21.parquet | 1671936 | e14c21e62c270346b175830352872484dad23968d75849565546cbc53d20ef5c |
| places_sakarya_bbox_2026-10-21.parquet | 6261949 | 19c8f837deb6b2737698a555a0c0071f5b9be75b45e73e46399fa01b994d07a7 |
| marketler_sakarya_bbox_2026-10-21.parquet | 222897 | aba6624db2810e1025a87106284de748930411659ca8172dbf9e6537a128bdd3 |

Ayrıca: data/KUNYE.md (yeni bölüm "Faz 5 Overture arşiv satırları"), bu rapor.

## Ne yapıldı
1. İndirmeden önce 2026-11-18 dosyalarının SHA-256 değerleri alındı. Kod okundu: dosya adı `sehir.surum_tarih(surum)` ile üretiliyor (2026-10-21), bu yüzden 2026-11-18 dosyalarının üzerine yazılmaz.
2. Komutlar (çıktı proje dışı geçici dosyalara yönlendirildi):
   - `.venv/Scripts/python.exe tools/poi_cek.py --sehir istanbul --surum 2026-10-21.0`
   - `.venv/Scripts/python.exe tools/poi_cek.py --sehir sakarya --surum 2026-10-21.0`
   İkisi de çıkış kodu 0, hata çıktısı boş. Araç kodu değiştirilmedi.
3. İzin verilen kontroller yapıldı (aşağıda); tek sapma market toplamlarının görülmesidir (bkz. Yasaklara uyum madde 1).
4. data/KUNYE.md'ye yeni bölüm eklendi; mevcut satırlar değiştirilmedi.

## Doğrulama
| Şehir | places toplam kayıt (süzgeç sonrası) | Ham | Siyasi süzgecin çıkardığı |
|---|---|---|---|
| İstanbul | 425246 | 425731 | 485 |
| Sakarya | 34398 | 34456 | 58 |

- Dosyalar açılıyor (pyarrow ve geopandas ile okundu).
- places sütunları (iki şehirde de aynı): id, geometry, confidence, websites, emails, socials, phones, brand, addresses, names, sources, operating_status, basic_category, taxonomy, version, bbox.
- marketler sütunları (iki şehirde de aynı): id, geometry, confidence, websites, emails, socials, phones, addresses, sources, operating_status, basic_category, version, tax_primary, format, ad, nokta_turu, zincir, zincir_kaynak, brand_ad, brand_wikidata, lon, lat, __index_level_0__.
- places sınır kutusu (lon_min, lat_min, lon_max, lat_max): İstanbul 28.5, 40.8, 29.5, 41.2997 (istenen 28.5 40.8 29.5 41.3); Sakarya 29.9923, 40.2943, 31.0107, 41.1841 (istenen 29.9923 40.2924 31.0108 41.1843). Hepsi istenen kutu içinde.
- Dosya boyutları sıfırdan büyük (tablo yukarıda).
- Siyasi süzgeç aracın içinde çalıştı; süzülmemiş ham/geçici dosya kalmadı: data/ham/overture/ altında `.tmp` yok, her sürüm için yalnızca 4 dosya var.
- 2026-11-18 dosyalarının SHA-256 değerleri indirmeden önce ve sonra aynı:
  - places_istanbul: e0217f7f ; marketler_istanbul: b2c8c113 ; places_sakarya: 91457552 ; marketler_sakarya: 6340a0f4 (ilk 8 hane; tam değerler değişmedi, boyutlar ve değişiklik zamanları da aynı).
- Değer aralığı kontrolü (görüntü değil, tablo): boş dosya yok.

## Bilinmeyenler ve riskler
- Araç market alt kümesi özeti (zincir dahil) yazdırdı; çıktı proje dışı geçici dosyaya gitti, rapora alınmadı. Market alt kümesi dosyalarının kayıt sayıları kontrol sırasında görüldü; bu rapor sürümünde sayı yoktur. Sayılar raporun ilk sürümüne yanlışlıkla yazılmış, değerlendirici bulgusu üzerine çıkarılmıştır (aynı cümlede "yazılmadı" denmesi yanlış beyandı).
- Sakarya places sınır kutusu, aracın yazdığı kayıtların gerçek kutusudur (istenen kutunun içinde). Başka bir sürümle karşılaştırılmadı.
- Dosya adındaki `_bbox` yalnızca sınırlayıcı dikdörtgendir; analiz alanı sınırı Faz 6.3'te kırpılır.
- Aralık sürümü henüz indirilmedi; sürüm adı listeden alınacak.
- 60 gün saklama süresi: 2026-10-21.0 için 20 Aralık 2026 öncesi indirme tamamlandı.

## Yasaklara uyum
Bu rapor sürümünde iki sapma vardır, ihlal yok denemez:
1. Kural 4'e (arşiv kuralı madde 4: araç market sayısı yazdırırsa rapora alınmaz; kontrol listesinde market sayısı yok) aykırı olarak market alt kümesi dosyalarının toplam kayıt sayıları görüldü ve raporun ilk sürümüne yazıldı. Değerlendirici bulgusuyla çıkarıldı.
2. Karar 42, "Bu karar, Overture arşivi indirilmeden önce commit'li olmalıdır" der. Bu şart Ekim sürümü için sağlanmadı: karar 42 commit'i (a41394f) indirmeden sonra atıldı. Nedeni: metin yöneticiye indirme başladıktan sonra ulaştı (bu yöneticinin beyanıdır; veri-ajanı bunu doğrulayamaz).

Bunların dışında sürüm karşılaştırması, yeni/kaybolan kayıt sayımı, kategori, ad, ilçe ve hücre kırılımı, endeksle eşleme yapılmadı. Arşiv dosyaları hiçbir Faz 5 çıktısında kullanılmadı. data/firma/ açılmadı.

## Zaman çizelgesi (kural commit'lerine göre)
- Kural commit'i 67045ba: 2026-12-15 20:50:31 (+03:00). Karar 42 commit'i a41394f: 2026-12-15 20:53:08 (+03:00).
- Ekim dosyalarının oluşma/değişme zamanları (dosya zaman damgası, +03:00): places_istanbul 20:51:59 (oluşturma 20:51:57), marketler_istanbul 20:52:08, places_sakarya 20:52:23, marketler_sakarya 20:52:24. Süreç başlangıcı 20:51:31: beyan. Kaynağı, çalışırken alınan işlem listesi çıktısındaki başlangıç saatidir (kalıcı kaydı yok); geçici çıktı dosyalarının da 20:51'de oluştuğu görülmüştür.
- Sonuç: indirme, kural commit'i 67045ba'dan SONRA ve karar 42 commit'i a41394f'den ÖNCE yapıldı. Karar 42 "Bu karar, Overture arşivi indirilmeden önce commit'li olmalıdır" der; bu şart Ekim sürümü için SAĞLANMADI. Nedeni: metin yöneticiye indirme başladıktan sonra ulaştı (yöneticinin beyanı). Arşiv kararının numarası artık karar 44'tür (eski 43).

## Bakış beyanı (dürüst dökümü)
Kategori, ad, ilçe veya hücre kırılımına, yeni/kaybolan kayda ya da iki sürüm arasındaki farka BAKILMADI. Bu ana kadar görülenlerin tamamı:
1. Aracın konsol çıktısı proje dışı dosyalara yönlendirildi. Yalnızca "Siyasi kategori süzgeci" satırları okundu (iki satır; sayılar yukarıda). JSON özetini (market ve zincir özeti) AÇMADIM; çıktının başlangıcına yalnızca indirme sürerken bir kez bakıldı, o anda dosyalar boştu.
2. Teknik kontrol betiği şunları yazdırdı: dosya adı, kayıt sayısı, boyut, sınır kutusu, sütun adları. Bu çıktıda marketler dosyalarının toplam kayıt sayıları da görüldü (sayılar bu raporda yoktur; ilk rapor sürümünde yer almış ve çıkarılmıştır, bkz. Yasaklara uyum madde 1).
3. data/KUNYE.md'yi (ekleme yapmak için) okurken 2026-11-18 satırlarındaki kayıt sayıları da görüldü (places ve market alt kümesi toplamları). Yani Ekim ve Kasım toplam kayıt sayıları aynı oturumda görünür durumdaydı. Aralarında fark hesaplanmadı, yorum yapılmadı. Bu, arşiv kuralı madde 5'teki karşılaştırma yasağına yakınlık riskidir; karşılaştırma yapılmadığı beyan edilir, görülmüş olmaları gizlenmez.
4. Dosya listesinde (ls) iki sürümün dosya boyutları yan yana görüldü; karşılaştırılmadı.
5. Başka hiçbir içeriğe (kayıt satırı, ad, kategori, ilçe, hücre) bakılmadı.

## Aralık 2026 kontrolü (2026-12-18)

### Durum
Tamamlandı: Ekim arşivi doğrulandı; Aralık sürümü (2026-12-16.0) yayımlanmıştı ve İstanbul ile Sakarya için indirildi. Kontrol zamanı: 2026-12-18 15:50 (+03:00). Görev dosyası: tasks/faz5-overture-arsivi.md (karar 41, 42, 44). Arşiv; hiçbir Faz 5 sonucunda kullanılmaz.

### 1. Ekim arşivi (2026-10-21) doğrulaması
Dosyalar açılmadı, içeriğe bakılmadı; yalnızca varlık, boyut ve SHA-256 (yukarıdaki tabloyla ve data/KUNYE.md kısaltmalarıyla karşılaştırıldı).

| Dosya | Boyut (bayt) | SHA-256 (hesaplanan) | Rapordaki değerle |
|---|---|---|---|
| places_istanbul_bbox_2026-10-21.parquet | 73992251 | 79dca0a01ebc9b64171b606995a667ded9e2b2494fa4d2ef518077d0e2820334 | eşleşti |
| marketler_istanbul_bbox_2026-10-21.parquet | 1671936 | e14c21e62c270346b175830352872484dad23968d75849565546cbc53d20ef5c | eşleşti |
| places_sakarya_bbox_2026-10-21.parquet | 6261949 | 19c8f837deb6b2737698a555a0c0071f5b9be75b45e73e46399fa01b994d07a7 | eşleşti |
| marketler_sakarya_bbox_2026-10-21.parquet | 222897 | aba6624db2810e1025a87106284de748930411659ca8172dbf9e6537a128bdd3 | eşleşti |

Dört dosya yerelde duruyor, boyutlar ve SHA-256 değerleri 2026-12-15 raporundakiyle aynı.

Kaynakta durum (yalnızca sürüm listesine bakıldı, indirme yapılmadı): `overturemaps.core.get_available_releases()` çıktısı 2026-12-18 15:50'de `2026-10-21.0, 2026-11-18.0, 2026-12-16.0`. Yani Ekim sürümü kaynak listesinde HÂLÂ görünüyor (saklama süresi dolmak üzere; 60 günlük kural gereği 2026-12-20 civarı). Listelenmesi, dosyaların erişilebilir olduğunu garanti etmez (erişim denenmedi). Bu nedenle yerel dosyalar tek kopya sayılmalı.

### 2. Aralık sürümü
Sürüm listesinden 2026-11-18.0 sonrası: `2026-12-16.0` (en son sürüm; `get_latest_release()` aynı değeri verdi). Ad listeden alındı.

Komutlar (çıktı gecici/overture-aralik/ altındaki dosyalara yönlendirildi; yalnızca "Siyasi kategori süzgeci" satırı okundu, JSON özeti ve market/zincir özeti açılmadı):
- `.venv/Scripts/python.exe tools/poi_cek.py --sehir istanbul --surum 2026-12-16.0`
- `.venv/Scripts/python.exe tools/poi_cek.py --sehir sakarya --surum 2026-12-16.0`
Çıkış kodu 0, hata çıktısı boş. Not: ilk deneme `python -I` ile yapıldı ve araç `import sehir` için betik dizinine ihtiyaç duyduğundan başlamadan düştü (ModuleNotFoundError; ağ çağrısı ve dosya yazımı olmadı, çıktı boştu); sonraki çalıştırma `-I`'sız yapıldı. Araç kodu değiştirilmedi.

Çıktı dosyaları (data/ham/overture/, git dışı):

| Dosya | Boyut (bayt) | SHA-256 |
|---|---|---|
| places_istanbul_bbox_2026-12-16.parquet | 78988919 | 217204dff022340d4939b3263f60a85a201937ff7532cbc15c53eea673a103ff |
| marketler_istanbul_bbox_2026-12-16.parquet | 1694234 | 29ff38b1ce8b5b43edf960c2f171a104899cc1899408f44cdf3c42e69e61ea6a |
| places_sakarya_bbox_2026-12-16.parquet | 6722038 | 917f2eceda05fab190cfab3499c95898120ff0c01cc5fb5bd5ce011e1a105064 |
| marketler_sakarya_bbox_2026-12-16.parquet | 223849 | 026c3f4fb72016c7a6b9806c4e0b12fba812645c157eb7f87966de24ebbc30a0 |

Teknik kontroller (izin verilenler):
| Şehir | places toplam kayıt (süzgeç sonrası) | Ham | Siyasi süzgecin çıkardığı |
|---|---|---|---|
| İstanbul | 462167 | 462676 | 509 |
| Sakarya | 37541 | 37604 | 63 |

- Dört dosya açılıyor (pyarrow). marketler_* kayıt sayısı bu kontrolde yazdırılmadı ve rapora alınmadı.
- places sütunları (iki şehirde aynı): id, geometry, confidence, websites, emails, socials, phones, brand, addresses, names, sources, operating_status, basic_category, taxonomy, version, bbox.
- marketler sütunları (iki şehirde aynı): id, geometry, confidence, websites, emails, socials, phones, addresses, sources, operating_status, basic_category, version, tax_primary, format, ad, nokta_turu, zincir, zincir_kaynak, brand_ad, brand_wikidata, lon, lat, __index_level_0__.
- places sınır kutusu (lon_min, lat_min, lon_max, lat_max): İstanbul 28.5000, 40.7999, 29.4999, 41.2997 (istenen 28.5 40.8 29.5 41.3; float32 yuvarlama payı kadar kenar farkı); Sakarya 29.9923, 40.2943, 31.0107, 41.1842 (istenen 29.9923 40.2924 31.0108 41.1843). Hepsi istenen kutu içinde (İstanbul'da 1e-5 derece mertebesinde float32 yuvarlaması).
- Dosya boyutları sıfırdan büyük; boş dosya yok. data/ham/overture/ altında `.tmp` ya da süzülmemiş ham dosya yok (toplam 12 dosya, hepsi .parquet).
- Siyasi süzgeç aracın içinde çalıştı (iki şehirde de çıkarılan sayısı yukarıda).
- 2026-11-18 ve 2026-10-21 dosyalarının (8 dosya) SHA-256 değerleri indirmeden önce ve sonra aynı (sort edilmiş çıktıların `diff`'i boş). 2026-11-18 tam değerleri: places_istanbul e0217f7f4cdc44d49cb9a92b1e54486b38b2ae71b5ba50506fd4303cedf46eb4; marketler_istanbul b2c8c11323ca1f1d3e2acc57d6aa1f9b5025a1c9e4abb27b533e28f211515918; places_sakarya 9145755204b1e5623c260c2687e149af9105168b8c758668e095893ad7365142; marketler_sakarya 6340a0f474d6157c995139c6fbdd4230d9ddeb62ed332276b95a30d6daaac6ff.
- data/KUNYE.md'ye iki satır eklendi (İstanbul ve Sakarya, 2026-12-16.0; "Faz 5 sonuçlarında kullanılmaz" ifadesiyle); mevcut satırlar değişmedi.

### Bilinmeyenler ve riskler (Aralık)
- Ekim sürümünün kaynakta erişilebilir olup olmadığı denenmedi; yalnızca sürüm listesinde göründüğü biliniyor.
- Kasım ve Aralık dosyalarının sınır kutusu ve sütun şeması aynı görünüyor; bu, içerik karşılaştırması değildir.
- Dosya adındaki `_bbox` yalnızca sınırlayıcı dikdörtgendir; analiz alanı Faz 6.3'te kırpılır.
- Sonraki ayların (2027) sürümleri bu onaya dahil değildir.

### Yasaklara uyum ve bakış beyanı
Sürüm karşılaştırması, yeni/kaybolan kayıt sayımı, kategori, ad, ilçe ve hücre kırılımı, endeksle eşleme yapılmadı. Arşiv dosyaları hiçbir Faz 5 çıktısında kullanılmadı. data/firma/ açılmadı. Görülenlerin dökümü:
1. Aracın konsol çıktısı gecici/overture-aralik/ dosyalarına yönlendirildi; yalnızca "Siyasi kategori süzgeci" satırları (grep ile) okundu. JSON özeti ve market/zincir özeti açılmadı.
2. Kontrol betiği marketler_* kayıt sayısını yazdırmadı; places kayıt sayıları ve sınır kutusu yazdırıldı.
3. data/KUNYE.md'yi ve bu raporu okurken Ekim ve Kasım places toplamları da görüldü; Aralık places toplamlarıyla aynı oturumda görünür durumdadır. Fark hesaplanmadı, yorum yapılmadı. Dosya listesinde (ls) boyutlar yan yana görüldü, karşılaştırılmadı.
4. Başka hiçbir içeriğe (kayıt satırı, ad, kategori, ilçe, hücre) bakılmadı.
5. Ad taraması (`tools/ad_taramasi.py`): TEMİZ (bulgu yok).
