# Hesaplama raporu: Faz 5 Adım 5.3a, kategori özellikleri ve aday kümesi (İstanbul)

Ajan: hesaplama-ajani. Tarih: 2026-12-08. Görev: `tasks/faz5-kategori-ozellik.md`. Değerlendirici kararı: bekleniyor.

## Durum
Tamamlandı, değerlendirici denetimi bekleniyor. Endeks/skor hesaplanmadı. Tüm sayılar `tools/kategori_ozellik_calistir.py` çıktısındandır (özet JSON'u proje dışı geçici klasörde; rapora buradan aktarıldı).

## Girdi
- `data/islenmis/h3_istanbul.parquet` (`h3`, `lat`, `lng`, `nufus`, `poi_toplam`), 40.132 hücre.
- `data/islenmis/hucre_ilce_istanbul.parquet` (`h3`, `adm2_pcode`, `ilcesiz`).
- `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` (`taxonomy.primary`, `geometry`), 432.226 POI.
- `models/profiller/*.json` (4 profil; yalnızca `veri_durumu == "uretilecek"` bileşenlerin `tanim` alanı).
- `tools/izokron.py` (`yurume_esigi_m`, `yaricap_toplami`), `tools/sehir.py`. `data/firma/` açılmadı.

## Çıktı
- `features/kategori_10dk_istanbul.parquet` (git dışı): 40.132 satır, 17 sütun: `h3`, `lat`, `lng`, `adm2_pcode`, `aday_f5`, 12 adet `kat10_*`.
- `tools/kategori_ozellik.py`, `tools/kategori_ozellik_calistir.py`, `tests/test_kategori_ozellik.py` (12 test).
- Çalıştırma: `python tools/kategori_ozellik_calistir.py --sehir istanbul --ozet <ozet.json>` (yaklaşık 7 sn).

## Ne yapıldı
### 1. Kategori grupları (JSON'dan koda okundu, elle kopyalama yok)
Eşik: `yurume_esigi_m(10)` = 10 dk x 80 m/dk / 1,3 = **615,4 m** (Faz 2 ile aynı; hız ve dolaşım katsayısı **kalibre edilmedi**, kuş uçuşu). Hücrenin kendi POI'leri dahil. 9 benzersiz küme bir kez sayıldı; aynı küme birden çok profilde geçtiğinde değerler her profilin kendi sütun adına kopyalandı (sütunlar özdeş; 12 sütun, 9 sayım).

| Sütun | Küme (taxonomy.primary) | Kaynak POI |
|---|---|---|
| `kat10_kafe_restoran_ofis_okul_yogunlugu` | corporate_or_business_office, coworking_space, college_university, high_school | 4.796 |
| `kat10_kafe_restoran_ulasim`, `kat10_ticari_ofis_ulasim`, `kat10_yazilim_ofisi_ulasim` (özdeş) | bus_station, train_station, metro_station | 622 |
| `kat10_kafe_restoran_cekim_noktalari` | park, beach, shopping_mall | 5.434 |
| `kat10_kafe_restoran_kumelesme` | cafe, coffee_shop, restaurant, turkish_restaurant, fast_food_restaurant | 35.562 |
| `kat10_ticari_ofis_ofis_yogunlugu`, `kat10_yazilim_ofisi_diger_ofisler` (özdeş) | corporate_or_business_office, coworking_space | 1.809 |
| `kat10_ticari_ofis_okul_universite` | college_university, high_school | 2.987 |
| `kat10_yazilim_ofisi_sektor_kumesi` | software_development, information_technology_company | 3.094 |
| `kat10_yazilim_ofisi_universite` | college_university | 1.855 |
| `kat10_yazilim_ofisi_kafe_ortak_calisma` | cafe, coffee_shop, coworking_space | 16.584 |

Market profilinde "uretilecek" bileşen yoktur (hepsi "mevcut"), bu yüzden market için `kat10_market_*` sütunu yok. Kafe-restoran, ticari ofis ve yazılım profillerindeki "eşiğe kadar artı, sonra eksi" formu (kümeleşme, ofis yoğunluğu, sektör kümesi) bu adımda uygulanmadı; yalnızca ham sayım üretildi (form 5.3b'nin işi).

### 2. Aday işareti (karar 16, 21)
`aday_f5 = (ilcesiz == False) ve (nufus > 0 veya poi_toplam > 0)`. Nüfus NaN ise 0 sayıldı. Sayım için tüm 40.132 hücre ve tüm POI'ler kullanıldı (Kocaeli ve ilçesiz dahil; karar 21).

| | Faz 2 aday (nufus > 0) | Faz 2 aday değil | Toplam |
|---|---|---|---|
| aday_f5 = True | 17.823 | 248 | 18.071 |
| aday_f5 = False | 1.582 | 20.479 | 22.061 |
| Toplam | 19.405 | 20.727 | 40.132 |

- `aday_f5` = **18.071**; Faz 2 aday = **19.405**; net fark = -1.334.
- Çıkanlar (1.582 hücre): hepsi nüfuslu ama ilçesiz (Kocaeli ve hiçbir ilçeye düşmeyen kıyı hücreleri; karar 16); bu hücrelerin toplam nüfusu 471.958 (WorldPop birimi).
- Girenler (248 hücre): il içi, nüfusu 0, en az 1 POI'si var; bu hücrelerde toplam 309 POI (hücre başına ortalama 1,25). İlçe dağılımı: Sarıyer 40, Arnavutköy 38, Eyüpsultan 32, Pendik 25, Beykoz 20, Çekmeköy 16, Şile 12, Başakşehir 11, Avcılar 9, Büyükçekmece 8, Çatalca 7, Tuzla 7, Sultangazi 5, Esenler 5, Maltepe 4, Sancaktepe 3, Kartal 3, Ümraniye 2, Küçükçekmece 1 (toplam 248; ilçe adları kayıttaki ASCII yazımdan Türkçe yazıma çevrildi).
- Not: 15.087 ilçesiz hücrenin hepsinin `adm2_pcode` değeri boş (NaN) bırakıldı; en yakın ilçeye atama yapılmadı.

## Doğrulama
1. **Satır sayısı:** 40.132 = girdi (h3_istanbul) satır sayısı; `h3` benzersiz. Parquet yeniden okununca (40132, 17).
2. **Negatif/NaN:** `kat10_*` sütunlarında negatif 0; NaN yalnızca `adm2_pcode` (15.087 = ilçesiz hücre sayısı, beklenen). Sayım sütunları tamsayı (int64).
3. **Birim:** eşik metre (615,4 m); `yaricap_toplami` yarıçapı Dünya yarıçapına (m) bölüp haversine kullanır; km karışımı yok. Olasılık veya oran sütunu üretilmediği için "olasılık toplamı 1" kontrolü uygulanmaz.
4. **Sütun istatistikleri (40.132 hücre):**

| Sütun | Toplam | Sıfır oranı | Min | Ort. | Maks | Toplam / kaynak POI |
|---|---|---|---|---|---|---|
| kafe_restoran_ofis_okul_yogunlugu | 48.839 | 0,791 | 0 | 1,217 | 84 | 10,18 |
| kafe_restoran / ticari_ofis / yazilim_ofisi _ulasim | 6.342 | 0,921 | 0 | 0,158 | 56 | 10,20 |
| kafe_restoran_cekim_noktalari | 55.502 | 0,741 | 0 | 1,383 | 80 | 10,21 |
| kafe_restoran_kumelesme | 363.051 | 0,678 | 0 | 9,046 | 873 | 10,21 |
| ticari_ofis_ofis_yogunlugu = yazilim_ofisi_diger_ofisler | 18.437 | 0,876 | 0 | 0,459 | 45 | 10,19 |
| ticari_ofis_okul_universite | 30.402 | 0,814 | 0 | 0,758 | 56 | 10,18 |
| yazilim_ofisi_sektor_kumesi | 31.716 | 0,861 | 0 | 0,790 | 108 | 10,25 |
| yazilim_ofisi_universite | 18.856 | 0,860 | 0 | 0,470 | 54 | 10,16 |
| yazilim_ofisi_kafe_ortak_calisma | 169.194 | 0,731 | 0 | 4,216 | 490 | 10,20 |

5. **Toplam / POI sağlaması (yalnızca gözlem):** her POI yaklaşık eşik dairesindeki hücre merkezi sayısı kadar sayılır. Kuramsal değer pi x 0,6154^2 km2 / 0,1053 km2 (res 9 ortalama hücre alanı, yaklaşık) = 11,3. Gözlenen 10,16-10,25, tutarlı ve dar aralıkta; fark kıyı/sınır etkisinden (daire hücre ağının dışına, denize ve bbox kenarına taşar) beklenir. Gözlemdir, kesin eşitlik değil.
6. **Bağımsız yeniden sayım:** seed 20261208, 100 rastgele hücre, 9 küme (12 sütun). Yöntem: kümeye göre süzülmüş POI'lerle ayrı bir `BallTree(haversine).query_radius(count_only=True)`. Sonuç: **uyumsuz hücre-sütun = 0 / 1.200**. Ek kaba kuvvet `haversine_m` kontrolü (ilk 20 hücre x 9 küme): uyumsuz = 0. Örnekte her sütun için sıfırdan büyük hücre sayısı 9-26 olup karşılaştırma yalnızca sıfırlardan ibaret değil.
7. **Testler:** `.venv/Scripts/python.exe -m pytest -q` sonucu **278 geçti** (önceki 266 + yeni 12; 266 içinde başka ajanın `tests/test_ibb_indir.py` dosyası da vardır). Testler araçtan önce yazıldı; ilk çalıştırmada modül yoktu (toplama hatası), sonra 12/12 geçti. Kapsam: profil ayrıştırma, yalnızca "uretilecek" süzme, adlandırma, ortak kümeyi bir kez sayma, sütun adı çakışması, gerçek profillerde bileşen sayısı eşleşmesi, yarıçap sayımı (sınır dahil), bilinmeyen kategori uyarısı, boş POI, aday kuralı, NaN nüfus.

## Bilinmeyenler
- Yürüme hızı (80 m/dk) ve dolaşım katsayısı (1,3) kalibre edilmedi; kuş uçuşu mesafedir. Yol ağı, Boğaz, köprü, eğim yok.
- Overture `taxonomy.primary` kodları etiket kalitesine bağlıdır: 14.048 POI'de taxonomy boş (sayıma girmez). Ofis ve yazılım kategorilerinin Overture'daki kapsamı ve güncelliği doğrulanmadı.
- Sayım ham adettir; ağırlıklandırma, ölçekleme, "eşiğe kadar artı sonra eksi" formu ve kendi hücre sızıntısı (yerleşim modelinde) 5.3b'ye bırakıldı. Hücrenin kendi POI'leri dahil olduğundan, özelliği hedefle birlikte kullanan bir modelde sızıntı olabilir.
- Aday kuralındaki "poi_toplam > 0" Overture'daki her POI'yi (market olsun olmasın) sayar; tek POI'li hücre aday olur. Asgari POI eşiği konmadı; yönetici tercihi kuralı olduğu gibi uygulandı.
- Üç ulaşım sütunu ve iki ofis sütunu özdeştir; 5.3b'de aynı bilgi birden çok kez ağırlıklanmasın diye bileşenler arası örtüşme ayrıca ele alınmalı.
- Bu adım sıralama üretmediği için sıralama aralığı/sınırlılık beyanı yoktur; ciro veya satış tahmini yoktur.
