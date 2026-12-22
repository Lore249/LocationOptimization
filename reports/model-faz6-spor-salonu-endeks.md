# Model raporu: faz6-spor-salonu-endeks (spor salonu endeksi ve kalite kontrolü örneği, İstanbul)

## Sade özet

Spor salonu profili onaylı ağırlıklarla (karar 54) endekse çevrildi: 18.071 aday hücre için göreli bir sıralama var. **Bu bir ciro ya da yaya sayısı değildir; spor salonu endeksi yaya akışı testine girmedi; göreli, doğrulanmamış bir ön eleme göstergesidir.** Ağırlıkların hepsi varsayılan ve kaynaksızdır (ev yakınlığı varsayımı).

- **Endeks, diğer endekslerden ayrışmıyor.** Aday hücrelerde ham skorun Spearman değeri: market (tek) 0,935, kafe-restoran 0,917, ticari ofis 0,946, yazılım ofisi 0,927; yalnızca `nufus_10dk` ile 0,939. Ayrışma yalnızca en üstte görülüyor: ilk 10 ve ilk 20 ortaklığı dört endeksle de 0/10 ve 0/20.
- **İlk 10'un hepsinde 10 dk çevrede kayıtlı salon yok** (rakip sayısı 0). Aday hücrelerin %59,5'inde rakip sayısı 0; bu "salon yok" değil "kaynakta kayıt yok" demektir. İlk %10'da rakip-sıfır payı %18,8.
- **Sıra aralığı (ağırlıklar 0,8-1,2 katı, 1.000 deneme, seed 20261208):** ilk 10 hücrenin ilk-10'da kalma oranı 1,00 / 1,00 / 1,00 / 1,00 / 1,00 / 1,00 / 0,995 / 0,944 / 0,662 / 0,531; sıra aralığı (p5-p95) 1-1'den 9-15'e. İlk 20'de ayırt edilemez 5 hücre.
- **Kalite kontrolü geçmedi (karar 55, 2026-12-21): en çok 37/50, eşik 40/50.** 50 örneğin 13 satırı "uygun değil" etiketlendi; **bu etiketler kullanıcı adına vekil etiketidir; insan elle kontrolü yapılmadı.** Kalan 37 satır etiketlenmedi, bu yüzden `uygun` sayısı bilinmiyor (uydurulmadı); yalnızca üst sınır (en çok 37) biliniyor. İş türü **"yalnızca endeks" ve Zayıf** etiketle çıkar (karar 53). Kalite kontrolü bir makullük testidir, kanıt değildir; sonuç ileride insan kontrolüyle değişebilir.
- Bu raporda başarı ya da kalite hükmü verilmez; değerlendirmeyi değerlendirici ve kullanıcı yapar.

## Durum

Hesap ve örnek tamamlandı; endeks işi KABUL aldı ve commit edildi (4018dc1). Bu güncelleme (3. adım, karar 55) kalite sonucunu ve bölge katmanını ekler; değerlendirici denetimi bekliyor. Commit yapılmadı.

## Girdi ve çıktı

- Girdi: `models/profiller_v2/spor_salonu.json` (onaylı, 2026-12-19, karar 54), Overture `places_istanbul_bbox_2026-11-18.parquet`, `features/h3_ozellikler_istanbul.parquet`, `features/kategori_10dk_istanbul.parquet` (aday_f5 = 18.071; yalnızca okundu), `models/spor_salonu_sayim_istanbul.json`, mevcut endeks dosyaları (yalnızca karşılaştırma), `tasks/faz6-spor-salonu-kalite-kurali.md`.
- Depoya girecek çıktı: `models/profiller_v2/spor_salonu.json` (onaylı), `tools/spor_salonu_endeks.py`, `tests/test_spor_salonu.py` (güncellendi), `tests/test_spor_salonu_endeks.py`, `models/endeks_ozet_spor_salonu_istanbul.json` (hücre kimliği ve konum yok), `models/endeks_ek_olcum_spor_salonu_istanbul.json`, `reports/endeks_hist_istanbul_spor_salonu.png`, `.gitignore` (kontrol tablosu satırı), bu rapor.
- Git dışı çıktı: `features/spor_salonu_ozellik_istanbul.parquet` (üç sütun), `features/endeks_istanbul_spor_salonu.parquet` (SHA-256 `ff1f048c1f57ca1f308a41eb80cc621de5d1cd909c767e2c36f05a30aff8833b`), `reports/spor-salonu-kontrol-istanbul.md` (adlı kontrol tablosu; `.gitignore` satırı dosya yazılmadan önce eklendi), `gecici/spor_salonu/` altında `ornek_istanbul.csv` (adlı örnek), `on_etiket_istanbul.json` (ajan ön etiketleri), `pytest_tam.txt` (tam test çıktısı), eski `sayim_istanbul.json` ve `bagimsiz.py`.
- 3. adım (karar 55, görev `tasks/faz6-spor-salonu-bolge.md`) ek çıktıları: `models/kalite_kontrol_spor_salonu_istanbul.json` (`tools/spor_salonu_endeks.py --kalite-sonuc`; var olan dosyanın üzerine yazmaz), `data/uygulama/istanbul/bolge_spor_salonu.*` (git dışı), `models/bolge_ozet_istanbul.json` (spor salonu bölümü eklendi), `tools/bolge_birlestir.py` (en küçük genişletme), `tests/test_bolge_spor_salonu.py`, `reports/model-faz6-bolge.md` ("Ek: spor salonu"). Git dışı kontrol tablosu güncellendi (13 vekil etiket). Bölge katmanı ayrıntıları `reports/model-faz6-bolge.md` içindedir.
- Korunan dosyalar değişmedi; bu adımda profil dosyası, `tests/test_spor_salonu.py` ve `.gitignore` güncellendi (araç var olan çıktıya yazmayı reddeder). `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt, mevcut endeks dosyaları, diğer profiller ve `tools/endeks.py` (profil_oku) değişmedi: okuyucu onaylı profili olduğu gibi okudu.

## 1. Profil onayı ve sütunlar

- Profil durumu "onayli", onay 2026-12-19 (kullanıcı, karar 54). Ağırlıklar aynı: nüfus 0,35, ofis yoğunluğu 0,15, ulaşım 0,10, gece ışığı 0,15, rakip (yalnızca `gym`) 0,25 negatif. Her bileşenin `agirlik_durumu` değeri "varsayilan"; gerekçelere "Varsayılan, kaynaksız; ev yakınlığı varsayımı (karar 54)." eklendi.
- Sütunlar `features/spor_salonu_ozellik_istanbul.parquet` içinde (40.132 hücre; `features/kategori_10dk_istanbul.parquet` korumalı olduğu için yeni dosya): `kat10_spor_salonu_ofis_yogunlugu` ve `kat10_spor_salonu_ulasim` mevcut ticari ofis sütunlarıyla **tüm hücrelerde birebir eşit** (sınandı; küme ve sayım yöntemi aynı), `kat10_spor_salonu_rakip` yalnızca `gym`, 615,4 m, Overture 2026-11-18.0 (kalıcı kapalı kayıt 0).
- Tutarlılık (sayım dosyasıyla): aday 18.071, rakip = 0 olan 10.755, ortalama 2,416, en çok 72; aday hücrede kayıt sayısı dosyada 4.341. Hepsi `models/spor_salonu_sayim_istanbul.json` ile aynı.
- Bağımsız yeniden hesap (`tools/spor_salonu_endeks.py --dogrula`, dosya yazmaz): 300 hücrede BallTree sayımı üç sütunla 0 uyumsuz; nokta endeksi (ham skor) yüzdelik ve ağırlıklı toplam numpy ile yeniden kuruldu: en büyük fark 0,0 (rastgele 5 hücre dahil). Test dosyası ayrıca 3 hücreyi başka bir yoldan elle yeniden hesaplar.

## 2. Endeks (mevcut yol; yeni yöntem yok)

Bileşenler aday hücrelerde yüzdelik sırasına çevrildi (rakip için 1 - yüzdelik), ağırlıklı toplam alındı; endeks 0-100 aday içi yüzdelik. Sıra aralığı: 1.000 deneme, seed 20261208, her ağırlık 0,8-1,2 katı, toplam 1'e normalize; geniş duyarlılık 0,5-1,5.

**Ham skor dağılımı (histogram: `reports/endeks_hist_istanbul_spor_salonu.png`):** p5 0,303, ortanca 0,494, p95 0,708, en küçük 0,213, en büyük 0,875 (p95-p5 = 0,405). Benzersiz değer 17.732 / 18.071, en büyük bağ grubu 3 hücre. Ham skorun eşit genişlikli 10 diliminde en kalabalık dilim hücrelerin %16,7'sini taşıyor (hücre sayıları 109, 2.347, 2.855, 3.016, 2.838, 2.549, 2.447, 1.663, 232, 15). Dar bir aralıkta toplanma görülmedi; ilk 20'nin ham skor aralığı 0,074. Diğer endekslerin p95-p5 aralığı: market 0,604, kafe 0,694, ofis 0,643, yazılım 0,595; spor salonu daha dar (0,405). Histogramda ~0,27'de bir basamak var: rakip = 0 olan hücrelerin en düşük ham skoru 0,274; 0,27'nin altındaki 29 hücrenin hepsinde rakip sayısı en az 1.

**Ağırlık duyarlılığı:**
- Dar aralık (0,8-1,2): ilk 20'nin sıra aralığı (p95-p5) ortancası 5,5 sıra, en çok 29. İlk 20'de sıra 16-20 olan 5 hücre "ayırt edilemez" (bayrak tanımı `tools/skor.py`); tüm adaylarda toplam 14 hücre. Bir denemede bile ilk 10'a giren hücre 17; ilk-10'da kalma oranı ≥ 0,5 olan 11.
- Geniş aralık (0,5-1,5): ilk 20 ortaklığı ortanca 15/20 (p5 7/20, en az 3/20); Spearman ortanca 0,993 (p5 0,939, en az 0,589). Yani sıralamanın genel düzeni dayanıklı, ilk 20 listesi ağırlık seçimine duyarlı.
- Bileşen çıkarma (kalan ağırlık normalize): nüfusu çıkarınca Spearman 0,680, ilk 20 ortaklığı 12/20; ofis yoğunluğunu çıkarınca 0,980 ve 16/20; ulaşımı çıkarınca 0,994 ve 10/20; ışığı çıkarınca 0,980 ve 14/20; **rakibi çıkarınca 0,965 ve 0/20.** İlk 20'yi rakip bileşeni belirliyor: ilk 20'nin 19'unda rakip sayısı 0 (biri 1; sıfır sayımın katkısı 0,176) ve bu listede nüfus ağır basıyor.
- Ham sütunlar arasında yüksek (> 0,9) Spearman çifti: nüfus-ışık (0,900).

**İlk 10 hücre (aday sırası, sıra aralığı p5-p95, ilk-10'da kalma oranı):**

| Sıra | Sıra aralığı | İlk-10'da kalma oranı |
|---|---|---|
| 1 | 1-1 | 1,000 |
| 2 | 2-2 | 1,000 |
| 3 | 3-4 | 1,000 |
| 4 | 3-4 | 1,000 |
| 5 | 5-6 | 1,000 |
| 6 | 5-8 | 1,000 |
| 7 | 6-8 | 0,995 |
| 8 | 7-11 | 0,944 |
| 9 | 7-12 | 0,662 |
| 10 | 9-15 | 0,531 |

İlk 10'un ilçe dağılımı (yalnızca ilçe ve sayı): Zeytinburnu 4, Bayrampaşa 2, Beyoğlu 1, Fatih 1, Gazi Osmanpaşa 1, Ümraniye 1. İlk 20: Zeytinburnu 6, Küçükçekmece 3, Ümraniye 3, Bayrampaşa 2, geri kalan altı ilçede 1'er. İlk %10'un (1.807 hücre) en kalabalık ilçeleri: Ümraniye 130, Esenyurt 111, Bahçelievler 98, Pendik 95, Fatih 92. Sıra aralıkları yalnızca ağırlık belirsizliğini gösterir; veri hatasını ya da işletme başarısını göstermez.

## 3. Diğer endekslerle benzerlik (ham skor, 18.071 aday hücre)

| Karşılaştırılan | Spearman | İlk 10 | İlk 20 | İlk 100 | İlk 500 | İlk %10 (1.807) |
|---|---|---|---|---|---|---|
| Market (tek) | 0,935 | 0 | 0 | 20 | 171 | 892 |
| Kafe-restoran | 0,917 | 0 | 0 | 0 | 151 | 1.070 |
| Ticari ofis | 0,946 | 0 | 0 | 0 | 143 | 1.215 |
| Yazılım ofisi | 0,927 | 0 | 0 | 0 | 104 | 1.051 |
| Yalnızca `nufus_10dk` (bilgi) | 0,939 | 0 | 0 | 2 | 85 | 958 |

Yorum (sınırlı): genel sıralama dört endekse ve tek başına nüfusa yakın (Spearman > 0,9); karar 51'deki "ortak kentsel yoğunluk bileşeni" gözlemi spor salonu için de geçerli. Üst uçta ayrışma var, ancak bunun kaynağı iş türüne özgü bir talep sinyali olmayabilir: ilk 10 hücre rakip = 0 olduğu için seçiliyor. Bu ayrışmanın doğru ya da yararlı olduğunu bu veriyle söyleyemiyoruz.

**Rakip sınıfına göre sıra (bilgi):** rakip = 0 olan 10.755 hücrede sıra ortancası 12.227, ilk %10'a girenlerin payı %3,2; rakip 1-2 (2.648 hücre): 7.289 ve %10,3; 3-7 (2.713): 4.192 ve %21,1; 8+ (1.955): 2.766 ve %31,8. Yani negatif işaretli rakip bileşeni, talep bileşenlerinin yüksek olduğu salon yoğun hücreleri sıralamanın altına itmiyor; salon yoğun yerler genel olarak üstte kalıyor. Ayrıca rakip = 0 hücreler çoğunlukla düşük nüfus ve POI bölgeleri olduğundan, "rakip yok" ile "talep yok ya da kayıt yok" ayırt edilemiyor.

## 4. Kalite kontrolü örneği (kural: `tasks/faz6-spor-salonu-kalite-kurali.md`)

- Evren: 4.426 `gym` kaydı (kalıcı kapalı 0). Örnek: 50 kayıt, `ornek_sec`, seed 20261221 (kimlikler sıralanıp tekilleştirildi; sıralı kimlik listesinin SHA-256 değeri `09fe901b319a198ff59bf14cab4cd0218035f594ac63c1da178127e4434d59b0`; seed'den yeniden üretildiği testle sınandı). Kullanıcıya gösterim için uygun satırlardan 10'luk alt örnek (seed 20261222): satır no 4, 6, 9, 15, 25, 29, 33, 34, 37, 45.
- Etiketleme yalnızca ad, `taxonomy.primary`, `confidence` ve `alternates` alanlarına göre yapıldı; `alternates` 50 kayıtta da boş; web araması yok. **Bu etiketler ajan ön etiketidir; kullanıcının etiketi farklıysa kullanıcınınki geçerlidir.**

| Ajan ön etiketi | Kayıt |
|---|---|
| uygun | 14 |
| şüpheli | 23 |
| uygun değil | 13 |

- "Uygun değil" 13 kaydın türü: cimnastik 2, boks/dövüş 4, futbol ya da voleybol okulu 2, halı saha 2, pilates 1, otel spa 1, haber sitesi 1.
- "Şüpheli" 23 kaydın türü: kişisel antrenör hizmeti gibi 3, spor kulübü ya da akademi adı 4, "fit" çağrışımlı kısa ad 4, yalnızca marka, kişi ya da anlaşılmayan ad 12. Ön etiket bilinçli olarak temkinli: salon olduğunu ad ya da kategori açıkça göstermeyen satırlar (marka adı dahil) "şüpheli" yazıldı; kullanıcı bu satırları tanıyorsa farklı etiketleyebilir.
- Satır numaraları ve adlar yalnızca git dışı `reports/spor-salonu-kontrol-istanbul.md` içindedir (sütunlar: no, gösterim işareti, id, ad, kategori, confidence, alternates, ajan ön etiketi, tek cümle gerekçe, boş "kullanıcı etiketi"). Elle bakılacak satır sayısı 50 (kural dosyasındaki tahmin gibi, kısa bir bakış).
- **Vekil etiketi (karar 55): kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı.** 1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47 ve 49 numaralı 13 satırı kullanıcı adına Claude (sohbet asistanı) "uygun değil" etiketledi; yalnızca ad, kategori ve confidence alanlarına baktı, web araması yapılmadı. Bu 13 satır, yukarıdaki ajan ön etiketindeki "uygun değil" satırlarının aynısıdır (ön etiket sonradan değişmedi). Ön etiketleri de bir yapay zekâ ajanı verdi; vekil etiketi bundan bağımsız bir insan görüşü değildir ve insan kontrolü gibi sunulmaz.
- **Sonuç: geçmedi.** Kalan 37 satır etiketlenmedi; 13 "uygun değil" ile en çok 37 "uygun" çıkabilir, bu da 40/50 eşiğinin altındadır. `uygun` sayısı bilinmiyor (null); yalnızca üst sınır (en çok 37) yazıldı. Kural dosyasındaki "kullanıcı kontrolünden sonra kesinleşir" koşulu, kullanıcının yazılı kararıyla (karar 55) karşılandı sayılır. İş türü **"yalnızca endeks" ve Zayıf** etiketle çıkar (karar 53); yerleşim modeli kurulmaz.
- Sonuç dosyası: `models/kalite_kontrol_spor_salonu_istanbul.json` (ad ve kayıt kimliği yok; örnek 50, eşik 40, uygun null, uygun_en_cok 37, uygun_degil 13, etiketlenmeyen 37, gecti false, etiket kaynağı, seed'ler, 50 kimliğin SHA-256 değeri, tarih, karar 55, "Zayıf" etiket metni ve kart notu "Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939)."). Uygulama etiketi ve metni bu dosyadan okumalıdır. Git dışı kontrol tablosunda 13 satırın son sütunu "uygun değil (vekil)", 37 satırınki boştur.
- **Sınırlılık:** bu kontrol bir makullük testidir, kanıt değildir; yalnızca `gym` etiketinin makullüğüne bakar, endeksin iyi olduğunu ya da rakip sayısının eksiksiz olduğunu sınamaz. Sonuç ileride insan elle kontrolüyle değişebilir (50 örnekte yaklaşık ±%14 belirsizlik; 37 satır hiç etiketlenmedi).

## 5. Kontroller

- `tests/test_spor_salonu.py` (profil onayı, okuyucu) ve `tests/test_spor_salonu_endeks.py` (sayım, evren, rakip işareti, özetlerde hücre kimliği ve yasak ifade yok, çıktıların üzerine yazılmaması, kontrol tablosu biçimi ve boş kullanıcı sütunu, seed'in kural dosyasıyla aynılığı, gerçek endeksten 3 hücrenin elle yeniden hesabı, gerçek örneğin seed'den yeniden üretilmesi): hepsi geçti.
- Ön etiketler örnek çekildikten sonra hiç değiştirilmedi (sonuca bakılarak değişen etiket yok); örnek yeniden çekilmedi, aynı 50 kimlik seed'den testle yeniden üretildi.

## 6. Bilinmeyenler ve riskler

- **Ağırlıkların kaynağı yok** (hepsi varsayım; ev yakınlığı varsayımı). Sıra aralığı yalnızca ağırlık belirsizliğini gösterir; veri hatasını, kapsam eksikliğini ve işletme başarısını göstermez.
- **Yaya akışı testine girmedi.** Spor salonu için istasyon yolcu testi çalıştırılmadı; endeksin gerçek hareketlilikle uyumu bilinmiyor. Kalite etiketi: Zayıf (kalite kontrolü geçmedi, karar 55).
- **Rakip kapsamı:** İstanbul'da 4.426 `gym` kaydı var; gerçek salon sayısı bilinmiyor. İlk 10'un tamamı "kayıtlı salon yok" hücresi; bunların bir bölümünde salon olup Overture'da olmaması, `sport_or_fitness_facility` (436), `fitness_trainer` (96) gibi ayrı kategorilerde yer alması mümkün (incelenmedi). Bu, sıralamanın üst ucunu doğrudan etkiler.
- **Etiket kalitesi:** ön etiketlerin 36'sı (23 şüpheli + 13 uygun değil) "uygun" değil; örneğe göre `gym` etiketi cimnastik, dövüş, futbol okulu, halı saha ve pilates gibi yakın işleri de kapsıyor. Bu, rakip sayısını şişirebilir (rakip bileşenine salon olmayan kayıtlar giriyor) ve endeksin hangi işi ölçtüğünü bulanıklaştırır. Kullanıcının elle kontrolü bunu netleştirir.
- **Benzerlik:** genel sıralama diğer endekslere ve yalnızca nüfusa çok yakın (Spearman > 0,9); iş türüne özgü ayrışma sınanamadı (yerleşim modeli kurulmadı).
- **Negatif rakip işareti:** salon kümelerinin olumlu etkisi modellenmedi; ölçüm, salon yoğun hücrelerin yine de üst sıralarda kaldığını gösteriyor (rakip 8+ olan hücrelerin %31,8'i ilk %10'da), yani işaret sıralamayı sınırlı değiştiriyor; bu yönün doğru olduğu da sınanmadı.
- **Döngüsellik:** salon kayıtları hem kalite kontrolündeki etiket hem rakip bileşeni. Endeks tek başına bir model değildir ve burada denetimli model kurulmadı; yerleşim modeli ileride kurulursa rakip bileşeni modelden çıkarılmalı (sızıntı kuralı).
- **Zaman sızıntısı:** tek Overture sürümü (2026-11-18.0) ve güncel WorldPop/VIIRS kullanıldı; geriye dönük test yok. Salonların açılış-kapanış zamanı bilinmiyor.
- **Kuş uçuşu 10 dk:** yol ağı, Boğaz ve eğim yok; eşik ve hız kalibre edilmedi. Hücre 18.071 aday ve il içi (aday_f5) ile sınırlı.
- **Ön etiket ve vekil etiketi öznel:** ön etiketleri de, 13 vekil etiketini de yapay zekâ verdi; adlar ve kategori dışındaki bilgiye başvurulmadı. İnsan elle kontrolü yapılmadı; 37 satır etiketlenmedi ve `uygun` sayısı bilinmiyor. Sonuç (geçmedi) insan kontrolüyle ileride değişebilir. 50 örnekte yaklaşık ±%14 belirsizlik.
- **Ek ölçüm ve özet dosyaları** hücre kimliği ve konum içermez; ad içeren tek dosya git dışı kontrol tablosu ve geçici örnektir.

## Sonuç (kontroller)

- Tam `pytest -q`: 917 geçti, 0 hata (4 dk 3 sn; 26'sı bu görevin testi).
- `tools/ad_taramasi.py`: TEMİZ (bulgu yok); taranan tekil ad 424, serbest zincir adı 6.
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (14 dosya).
- `tools/market_tek.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (3 dosya).
- `git status`: yalnızca yukarıda listelenen yeni ve değişen dosyalar; `features/*.parquet`, `gecici/` ve `reports/spor-salonu-kontrol-istanbul.md` git tarafından yok sayılıyor (`git check-ignore` ile sınandı).

## Sonuç (3. adım kontrolleri, karar 55)

- Tam `pytest -q`: 1.017 geçti, 1 hata. Hata, diğer ajanın `tests/test_sorgu.py::test_ornek_rapor_yasak_ifade_ve_kimlik_yok` testidir ve o ajan `reports/uygulama-ornekleri.md` dosyasını yazarken çalışan koşuya denk geldi; testler yeniden çalıştırıldığında geçti (`test_sorgu`, `test_uygulama_metin`, `test_bolge`, `test_bolge_spor_salonu`, `test_spor_salonu`, `test_spor_salonu_endeks`: 156 geçti). Tam koşu çıktısı: `gecici/spor_salonu/pytest_tam2.txt`. Bu görevin yeni testleri (`tests/test_bolge_spor_salonu.py`, 12 test) geçti.
- `tools/ad_taramasi.py`: TEMİZ. `tools/ileriye_kayit.py --sehir istanbul --dogrula`: TAMAM. `tools/market_tek.py --sehir istanbul --dogrula`: TAMAM.
- Korunan dosyalar (`tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt) `git diff` ile değişmemiş. Diğer ajanın dosyalarına (`app/`, `tests/test_sorgu.py`, `tests/test_uygulama_metin.py`, `requirements.txt`, `.streamlit/`, `reports/uygulama-ornekleri.md`) dokunulmadı.
- Git dışı kontrol tablosu: `git check-ignore -v reports/spor-salonu-kontrol-istanbul.md` -> `.gitignore:43`.

