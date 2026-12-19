# Faz 5, Adım 5.6, B bölümüne ek: yalnızca-merkezilik temel çizgisi (dört iş türü)

## Durum

Hesaplandı (istanbul); sayılar `models/merkezilik_temel_cizgi_istanbul.json` dosyasından koddan üretildi. Çalışma zamanı: 2026-12-19T11:09:57+03:00. **Sonradan eklenen bilgi amaçlı karşılaştırma:** bu hesap yaya akışı sonuçları bilindikten sonra istendi; eşik kararını değiştirmez (karar 51: dört iş türünün hiçbiri 0,4'ü geçmedi) ve yeni bir eşik ya da karar kuralı getirmez. Eşik, birim listesi, seed ve yöntem değişmedi; kalibre edilmedi. Yaya sayısı, gelir ya da talep tahmini içermez. Kapıyı yalnızca kullanıcı geçirir.

Test 4, yaya akışı uyumu: 244 analiz birimi (istasyon), 30 çözünürlük 6 blok; aralık %95 yüzdelik, 1.000 çekim, seed 20261220. Fark = endeks Spearman'ı eksi temel çizgi Spearman'ı, her çekimde eşleştirilmiş; aralığı 0'ı içeriyorsa "ayırt edilemiyor", tümü 0'ın üstündeyse "temel çizgiden yüksek", tümü altındaysa "temel çizgiden düşük". Market satırı yeni tek Market endeksidir (karar 50).

Bu tablo sonradan eklenen bilgi amaçlı karşılaştırmadır; yaya akışı sonuçları bilindikten sonra hesaplandı.

| İş türü | Endeks Spearman (%95 aralık) | Yalnızca nüfus | Yalnızca merkezilik | Toplam POI | Endeks − nüfus | Endeks − merkezilik | Endeks − toplam POI |
|---|---|---|---|---|---|---|---|
| Market | 0,0797 [-0,0624; 0,2396] | 0,2622 [0,1367; 0,3962] | 0,4065 [0,2557; 0,5179] | 0,4096 [0,2631; 0,5187] | -0,1825 [-0,2731; -0,0892]; temel çizgiden düşük | -0,3269 [-0,4685; -0,1480]; temel çizgiden düşük | -0,3299 [-0,4713; -0,1521]; temel çizgiden düşük |
| Kafe-restoran | 0,3926 [0,2677; 0,4985] | 0,2622 [0,1367; 0,3962] | 0,4066 [0,2556; 0,5187] | 0,4096 [0,2631; 0,5187] | +0,1304 [-0,0156; 0,2469]; ayırt edilemiyor | -0,0139 [-0,0569; 0,0490]; ayırt edilemiyor | -0,0170 [-0,0575; 0,0430]; ayırt edilemiyor |
| Ticari ofis | 0,3642 [0,1985; 0,4752] | 0,2622 [0,1367; 0,3962] | 0,4102 [0,2638; 0,5190] | 0,4096 [0,2631; 0,5187] | +0,1020 [-0,0765; 0,2315]; ayırt edilemiyor | -0,0460 [-0,1055; 0,0059]; ayırt edilemiyor | -0,0454 [-0,1046; 0,0068]; ayırt edilemiyor |
| Yazılım ofisi | 0,3524 [0,1915; 0,4802] | 0,2622 [0,1367; 0,3962] | 0,4085 [0,2608; 0,5180] | 0,4096 [0,2631; 0,5187] | +0,0902 [-0,0936; 0,2398]; ayırt edilemiyor | -0,0561 [-0,1130; 0,0099]; ayırt edilemiyor | -0,0572 [-0,1134; 0,0077]; ayırt edilemiyor |

**Fark yorumu (ölçülen sayılardan):**

- **Market:** endeks 0,0797 (geçmedi); yalnızca merkezilik 0,4065, yalnızca nüfus 0,2622. Endeks − merkezilik farkı -0,3269 [-0,4685; -0,1480]: temel çizgiden düşük. Endeks − nüfus farkı -0,1825 [-0,2731; -0,0892]: temel çizgiden düşük.
- **Kafe-restoran:** endeks 0,3926 (geçmedi); yalnızca merkezilik 0,4066, yalnızca nüfus 0,2622. Endeks − merkezilik farkı -0,0139 [-0,0569; 0,0490]: ayırt edilemiyor. Endeks − nüfus farkı +0,1304 [-0,0156; 0,2469]: ayırt edilemiyor.
- **Ticari ofis:** endeks 0,3642 (geçmedi); yalnızca merkezilik 0,4102, yalnızca nüfus 0,2622. Endeks − merkezilik farkı -0,0460 [-0,1055; 0,0059]: ayırt edilemiyor. Endeks − nüfus farkı +0,1020 [-0,0765; 0,2315]: ayırt edilemiyor.
- **Yazılım ofisi:** endeks 0,3524 (geçmedi); yalnızca merkezilik 0,4085, yalnızca nüfus 0,2622. Endeks − merkezilik farkı -0,0561 [-0,1130; 0,0099]: ayırt edilemiyor. Endeks − nüfus farkı +0,0902 [-0,0936; 0,2398]: ayırt edilemiyor.
- **Çizginin kendisi eşik 0,4 ile karşılaştırıldığında:** yalnızca merkezilik çizgisi 0,4 ve üstünde olan iş türleri: Market; Kafe-restoran; Ticari ofis; Yazılım ofisi; aralığı 0,4'ü içerenler: Market; Kafe-restoran; Ticari ofis; Yazılım ofisi. Bu bir karar kuralı değildir (temel çizgiye eşik uygulanmaz); yalnızca çizginin kendi düzeyini gösterir; endeksle karşılaştırma fark sütunlarındadır. Dört merkezilik çizgisi toplam POI çizgisine çok yakın olduğundan endeks − merkezilik ve endeks − toplam POI farkları iki bağımsız kanıt sayılmamalıdır.

**İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz.** Turnike geçişi yaya sayısı değildir. Spearman'ın temel çizgiden yüksek olması da bir başarı ya da kanıt anlamına gelmez; düşük olması endeksin yaya akışıyla ilgisiz olduğunu göstermez.

## Girdi

- Birim listesi (dondurulmuş, değişmedi): `models/geriye_test_birimler_istanbul.csv`; 257 birim, 244 analizde, 242 farklı hücre, 30 çözünürlük 6 blok. Yolcu ölçüsü: günlük ortalama `passage_cnt` (aynı sütun).
- Endeksler: `features/endeks_market_tek_istanbul.parquet` (Market), `features/endeks_istanbul_<tür>.parquet` (kafe-restoran, ticari ofis, yazılım ofisi); sütunlar `h3`, `lat`, `lng`, `endeks`.
- Nüfus ve toplam POI çizgileri: `features/h3_ozellikler_istanbul.parquet`, sütunlar `nufus_10dk` ve `poi_10dk` (önceki çalıştırmayla aynı sütunlar).
- Merkezilik için POI sayımı: Overture 2026-11-18.0, `places` parquet (`taxonomy.primary`, `operating_status`, koordinat; toplam POI ve kafe-restoran, ticari ofis, yazılım ofisi pozitifleri) ve `marketler` parquet (`nokta_turu == magaza`, `tax_primary`, `operating_status`, koordinat; Market pozitifleri). Hücre aday kümesi `data/islenmis/h3_istanbul.parquet`, `hucre_ilce_*`, `ilce_kapsam_*`, `kategori_10dk_*` ile (`aday_f5`), 5.4a ile aynı kodla (`tools/yerlesim_pozitif_calistir.py`) kuruldu. İşletme adı okunmadı ya da yazılmadı.
- Pozitif kategori listeleri `models/yerlesim_pozitif_istanbul.json` dosyasından (5.4a kesinleşen tanım; ticari ofis ve yazılım ofisi için `tanim2`, karar 34) alındı; profil kümeleri `models/profiller/*.json` içindeki `rakip_kumelesme.kategoriler` ile karşılaştırıldı (aşağıda). Kategori listeleri:

| İş türü | Kaynak | Pozitif kategoriler (`taxonomy.primary`) | Pozitif POI (şehir) | Birimlerde ortanca kendi sayım | Birimlerde ortanca merkezilik |
|---|---|---|---|---|---|
| Market | tanim1; marketler parquet (nokta_turu == 'magaza'; tax_primary, operating_status) | `convenience_store`, `discount_store`, `grocery_store`, `superstore` | 9.560 | 14,0 | 765,5 |
| Kafe-restoran | tanim1; places parquet (taxonomy.primary, operating_status) | `cafe`, `coffee_shop`, `fast_food_restaurant`, `restaurant`, `turkish_restaurant` | 35.562 | 58,5 | 730,0 |
| Ticari ofis | tanim2; places parquet (taxonomy.primary, operating_status) | `corporate_or_business_office` | 1.402 | 2,0 | 776,5 |
| Yazılım ofisi | tanim2; places parquet (taxonomy.primary, operating_status) | `software_development` | 1.986 | 2,0 | 776,0 |

Profil kümesinden farklı kesin kümeler: Ticari ofis (kesin: corporate_or_business_office; profil: corporate_or_business_office, coworking_space); Yazılım ofisi (kesin: software_development; profil: information_technology_company, software_development). Fark beklenir: karar 34 tanım 2 ticari ofis ve yazılım ofisi kümelerini daraltır; kafe-restoran ve market kümeleri profille aynıdır.

## Çıktı

- `models/merkezilik_temel_cizgi_istanbul.json` (bütün sayılar, girdi SHA-256 değerleri, seed, kategori listeleri); bu rapor (`reports/merkezilik-temel-cizgi.md`, koddan üretildi).
- Kod: `tools/merkezilik_temel_cizgi.py`; test: `tests/test_merkezilik_temel_cizgi.py` (uydurma veri). Eski sonuç dosyaları ve raporlar değişmedi.

## Ne yapıldı

- **Merkezilik tanımı** (`tasks/faz5-esikler.md`): birimin hücresinde, hücre merkezinden 615,4 m (10 dk × 80 m/dk / 1,3; kuş uçuşu, haversine; hız ve dolaşım katsayısı kalibre edilmedi) içindeki toplam Overture POI sayısı (`poi_10dk`) eksi aynı yarıçaptaki iş türünün kendi pozitif POI sayısı. Pozitif POI = kümede kategorili ve kalıcı kapalı olmayan kayıt. Bu, 5.4 yerleşim modelindeki `poi_duz` ile aynı koddur.
- **Bu temel çizgi endeksteki `poi` bileşeninin kendi kategorisi çıkarılmış hâlidir.** Kafe-restoran ve yazılım ofisi profillerinde `poi` bileşeni yoktur; yine de çizgi dört iş türü için hesaplandı.
- **Yöntem** (`tasks/faz5-geriye-test.md` B bölümü, `tools/geriye_test.py` işlevleri): Spearman eşit değerlerde ortalama sırayla; blok bootstrap 1.000 çekim, seed 20261220, çözünürlük 6 (30 blok, 244 birim); aynı çekim bütün seriler için kullanıldı, fark eşleştirilmiş hesaplandı. Tanımsız çekim atılırdı ve sayılırdı (bu çalışmada geçerli/NaN çekim aşağıda).

| İş türü | Endeks (geçerli/NaN çekim) | Nüfus | Merkezilik | Toplam POI |
|---|---|---|---|---|
| Market | 1000/0 | 1000/0 | 1000/0 | 1000/0 |
| Kafe-restoran | 1000/0 | 1000/0 | 1000/0 | 1000/0 |
| Ticari ofis | 1000/0 | 1000/0 | 1000/0 | 1000/0 |
| Yazılım ofisi | 1000/0 | 1000/0 | 1000/0 | 1000/0 |

Fark aralığının bir ucu 0'a 0,02 ya da daha yakın olan çiftler: Kafe-restoran / yalnızca nüfus [-0,0156; 0,2469]; Ticari ofis / yalnızca merkezilik [-0,1055; 0,0059]; Ticari ofis / toplam POI [-0,1046; 0,0068]; Yazılım ofisi / yalnızca merkezilik [-0,1130; 0,0099]; Yazılım ofisi / toplam POI [-0,1134; 0,0077]. Bu uçlar 1.000 çekimde örnekleme gürültüsü içindedir; etiket başka bir çekim sayısıyla değişebilir.

## Doğrulama

- **Sağlama (birebir):** aynı kodla yeniden üretilen yalnızca-nüfus ve toplam POI çizgileri ile dört endeksin (Market, kafe-restoran, ticari ofis, yazılım ofisi) Spearman, %95 aralık, karar ve fark/etiket değerleri `models/geriye_test_market_tek_istanbul.json` ile yuvarlama olmadan tam eşit: fark sayısı **0**. Karşılaştırılan seriler: `kafe_restoran:endeks`, `market_tek:endeks`, `nufus_10dk`, `poi_10dk`, `ticari_ofis:endeks`, `yazilim_ofisi:endeks`. Tutmasaydı çalışma durur, dosya yazılmazdı.
- **Toplam POI bağımsız sayımı:** `places` parquet'ten aynı yarıçapla yeniden sayılan toplam POI, `poi_10dk` ile 18.071 aday hücrenin hepsinde aynı (uyumsuz hücre: 0).
- **5.4a ile tutarlılık:** pozitif POI sayısı dört tür için 5.4a kaydıyla aynı. Kendi sayım toplamı ve düzeltilmiş toplam, 5.4a `poi_duzeltme` kaydındaki iş türleri için aynı:
  - Market: pozitif POI 9.560; kendi sayım toplamı 93.834 (5.4a: 93.834); düzeltilmiş toplam 4.109.567 (5.4a: 4.109.567).
  - Kafe-restoran: pozitif POI 35.562 (5.4a ile aynı); kendi sayım toplamı 337.563. 5.4a `poi_duzeltme` kaydında bu tür yok, toplamlar karşılaştırılamadı.
  - Ticari ofis: pozitif POI 1.402; kendi sayım toplamı 13.776 (5.4a: 13.776); düzeltilmiş toplam 4.189.625 (5.4a: 4.189.625).
  - Yazılım ofisi: pozitif POI 1.986 (5.4a ile aynı); kendi sayım toplamı 19.772. 5.4a `poi_duzeltme` kaydında bu tür yok, toplamlar karşılaştırılamadı.
- kalan birim sayısı = önceki sonuçtaki analiz birimi sayısı (244): tamam (244)
- birim adları tekil; birim hücreleri dört endeks dosyasında var: tamam (244)
- merkezilik negatif değil (bütün aday hücreler, dört tür): tamam (18071)
- merkezilik NaN değil (birimler): tamam (244)
- yolcu ölçüsü negatif/NaN değil: tamam (180.16712328767125)
- endeks 0-100 aralığında (birimler, dört dosya): tamam
- yeniden sayılan toplam POI = h3_ozellikler.poi_10dk (bütün aday hücreler; uyumsuz hücre sayısı): tamam (0)
- pozitif POI sayıları 5.4a ile aynı (dört tür): tamam ({'market': 9560, 'kafe_restoran': 35562, 'ticari_ofis': 1402, 'yazilim_ofisi': 1986})
- Spearman değerleri [-1, 1] aralığında: tamam
- bootstrap: her seri için geçerli çekim sayısı: nufus_10dk 1000, poi_10dk 1000, market_tek:endeks 1000, merkezilik:market 1000, kafe_restoran:endeks 1000, merkezilik:kafe_restoran 1000, ticari_ofis:endeks 1000, merkezilik:ticari_ofis 1000, yazilim_ofisi:endeks 1000, merkezilik:yazilim_ofisi 1000
- Girdi dosyalarının SHA-256 değerleri başta ve sonda aynı: evet (15 dosya); birim listesi dondurma commit'indeki içerikle aynı: evet.
- Olasılık değeri yoktur (toplamı 1 denetimi uygulanmaz); Spearman değerleri [-1, 1] aralığında; merkezilik, yolcu ölçüsü ve endeks negatif ya da NaN değil; uzaklıklar yalnızca metre cinsindendir (615,4 m; BallTree yarıçapı radyana, Dünya yarıçapıyla bölünerek çevrilir), kilometre karışıklığı yok; hücre ve birim sayıları girdiyle aynıdır.
- pytest (tam, düz): 850 geçti, 0 başarısız (bu aracın 25 testi dahil)
- ad taraması: TEMİZ (bulgu yok)
- ileriye_kayit --dogrula: TAMAM
- market_tek --dogrula: TAMAM

## Bilinmeyenler

- **Tanım sınırlılığı:** bu çizgi "genel kentsel yoğunluk" eksenini temsil eder; iş türünün kendi kategorisi çıkarılmıştır, ama diğer iş türlerinin POI'leri (ör. kafe-restoran çizgisinde market, ofis) ve istasyon POI'leri sayıma dahildir. İstasyon POI'lerinin etkisi ölçülmedi.
- **Düşük ya da yüksek uyumun nedeni bilinmiyor.** Bu çalışma neden ayrıştırmadı. Turnike geçişi yaya sayısı değildir; hat kapasitesi ve aktarma yapısı yolcuyu etkiler.
- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir (244 birim, 30 blok); sonuç raysız bölgelere genellenemez; aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir (eşleme hatası, ölçüm tanımı ve veri kapsamı hariç). Blok sayısı az olduğundan aralıklar gerçekte olduğundan dar çıkmış olabilir.
- **Önceden bilinenler:** Bu tablo sonradan eklenen bilgi amaçlı karşılaştırmadır; yaya akışı sonuçları bilindikten sonra hesaplandı. Bu hesap, yaya akışı sonuçları (endeks ve iki temel çizgi) bilindikten sonra istendi; tanım ise sonuçlardan önce `tasks/faz5-esikler.md` içinde yazılmıştı. Sonuç, bağımsız ve önceden belirlenmiş bir test gibi okunmamalıdır; karar 51'i değiştirmez.
- Market sonucunun geçtiği her yerde taşınan notlar (kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi) bu çalışmada geçerlidir; Market endeksi hiçbir çizgiyi geçmedi.
- Zaman: yolcu 2025, POI 2026-11-18.0. Çift kayıtlar ayıklanmadı; sayımlar yüksek tarafa sapmış olabilir. Hız ve dolaşım katsayısı kalibre edilmedi.
- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir; Kapı 5 kararı kullanıcınındır.

