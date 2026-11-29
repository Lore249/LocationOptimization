Karar: KABUL

# Tur 3 (kullanıcı onayıyla ek tur): faz1-viirs-arac, Düzeltme 2

Denetlenen dosyalar: tasks/faz1-viirs-arac-duzeltme2.md, reports/hesaplama-viirs-arac.md (14:23:10, "Düzeltme 2" bölümü), tests/test_viirs_cek.py (14:22:57). Kontrol için tools/viirs_cek.py.

Kısa gerekçe: Tur 2'de istenen iki zorunlu düzeltme yapılmış. İsteğe bağlı test de eklenmiş. Rapordaki 241 × 121 ve pencere sınırları benim tur 2 hesabımla birebir aynı. 240 × 120 artık yalnızca sentetik bağlamda geçiyor. Varsayım cümlesi "doğrulandı" olarak güncellenmiş. Yeni test gerçek başlangıcı doğru sınıyor ve üç hatalı uygulamayı yakalıyor. tools/viirs_cek.py tur 2'de denetlenen sürümle aynı.

## T3-1. Testler (gerçek çıktı)
- `python -m pytest -q`: `45 passed in 2.59s` (beklenen 45).
- `python -m pytest -q tests/test_viirs_cek.py`: `11 passed in 0.48s` (beklenen 11).
- Rapordaki 45 ve 11 sayıları gerçek çıktıyla aynı.

## T3-2. 241 × 121 ve pencere sınırları
Kendi betiğimle hizali_pencere'yi çağırdım (scratchpad/viirs_denetim/tur3.py). Girdi: İstanbul bbox, x0 = -180.00208333335, y0 = 75.00208333335, res = 0.0041666667.
- crs_transform `[0.0041666667, 0, 28.497918334650024, 0, -0.0041666667, 41.30208306375]`, w × h = 241 × 121, doğu 29.502085009350022, alt 40.797916393049995. Tur 2 değerleriyle karşılaştırma sonucu `True`.
- tif_parametreleri: `dimensions: '241x121'`. Rapordaki kod çıktısı bloğu (satır 5-9) bu değerlerle aynı. Rapordaki aralıklar (28.497918–29.502085 D, 40.797916–41.302083 K) de aynı.
- "240 x 120" geçen yerleri grep ile aradım (`240 ?[x×] ?120|240x120`):
  - Rapor satır 4: "yalnızca sentetik başlangıç (-180, 90) için geçerlidir".
  - Rapor satır 31: "sentetik başlangıçta 240 x 120 ve gerçek başlangıçta 241 x 121".
  - tests satır 60: sentetik (-180, 90) başlangıçlı tif_parametreleri testi.
  - Bu üç yerin dışında 240 × 120 geçmiyor. Ek bölümü artık "gerçek ızgarada 241 x 121" diyor. Yanlış piksel sayısı kalmamış.

## T3-3. Varsayım cümlesi
Rapor satır 49'da şu yazıyor: "Projeksiyon varsayımları (crs EPSG:4326, negatif y ölçeği, x0 = t[2], y0 = t[5]) değerlendirici tarafından gerçek EE `projection().getInfo()` ile doğrulandı; ben EE çalıştırmadım." Bu cümle doğru ve tur 2 T2-3 ile uyumlu. "getDownloadURL ... zip çıktısı denenmedi" notu da yerinde: indirme yapılmadı, URL üretimi değerlendiricinin işiydi.
- Not (RED nedeni değil): Satır 37'deki "Gerçek Earth Engine çağrısı denenmedi" cümlesi ajanın kendi işi için hâlâ doğru.

## T3-4. Yeni test: test_hizali_pencere_gercek_baslangic_241x121
- Test şunları sınıyor: gerçek başlangıç (-180.00208333335, 75.00208333335, 0.0041666667), (w, h) == (241, 121), dört kenarda kapsama, dört köşenin ızgaraya tam sayı piksel hizası (abs 1e-6). Ağ kullanmıyor.
- Mutasyon kontrolü yaptım (tur3.py). Test her üç hatalı uygulamada da başarısız oluyor:
  - x0/y0 yok sayılıp -180/90 sabit kullanılırsa: test yakaladı.
  - Köşeler floor/ceil yerine round ile yuvarlanırsa: test yakaladı.
  - Pencere hizasız bbox köşesinden başlatılırsa: test yakaladı.
- Eksik (RED nedeni değil): Testte "en fazla 1 piksel taşma" ve transform işareti kontrolü yok. Bunları sentetik test (test_hizali_pencere_kapsar_ve_hizali) kısmen sınıyor.

## T3-5. tools/viirs_cek.py değişmedi
- Boyut 4011 B, mtime 2026-11-28 14:13:03.192210200. Tur 2'deki listelemeyle aynı. md5 5cb767a363273bc3efd538c4bccf7075 (bu turda kayıt için alındı).
- pyc başlığındaki kaynak kaydı: mtime 14:13:03, boyut 4011. pyc dosyası 14:13:04'te yazılmış, tur 2 içe aktarımına denk geliyor. Sonradan yeniden derleme yok.
- İçeriği iki yolla kontrol ettim: tur 2 sahte modül kaydını yeniden çalıştırdım ve sonuç tur 2 ile aynı çıktı. reduceRegion scale 500, visualize 0–60, getThumbURL 1000 px ve getDownloadURL `{crs, crs_transform [.., 28.497918334650024, .., 41.30208306375], dimensions '241x121', format GEO_TIFF}` değişmemiş. Fonksiyon imzaları da aynı: koleksiyon_sec, hizali_pencere, tif_parametreleri, calistir.

## T3-6. Sınırlar ve genel kurallar
- Ciro ya da siyasi veri: rapor grep sonucu 0. Sıralama iddiası yok. EE_PROJECT değeri tools, tests, reports ve tasks içinde 0 dosyada geçiyor.
- data/ altında tur 2 raporumdan (14:17:22) sonra üç dosya değişmiş: data/ham/overture/places (14:18:22), marketler (14:18:44) ve data/KUNYE.md (14:21:04). Hepsi bu ajanın test ve rapor değişikliklerinden (14:22:57 ve 14:23:10) önce. Bu görev yalnızca test ve rapor içeriyor, data/ altına yazan bir kod yok. Değişiklikler büyük olasılıkla eş zamanlı yürüyen POI/veri görevinden geliyor ve bu ajana bağlanamıyor. O görevin denetiminde ayrıca kontrol edilmeli.

## Kullanıcıya bakılacaklar (Tur 3)
1. veri-ajani --tif ile indirme yaptığında GeoTIFF şu özellikleri taşımalı: 241 × 121 piksel; transform [0.0041666667, 0, 28.4979183, 0, -0.0041666667, 41.3020831]; zip değil tek dosya. nodata değeri de kontrol edilmeli. Bunlar indirme olmadan doğrulanamadı.
2. Ortalama ışık (reduceRegion, 500 m) ile H3 tablosundaki ışık (doğal ızgara GeoTIFF) farklı ölçeklerde. Faz 4'te aynı sayıymış gibi yan yana konmamalı. 2019 (V2.1) ile 2023 (V2.2) arasındaki sürüm farkı notu da taslakta kalmalı.
3. data/ham/overture/ ve data/KUNYE.md 14:18–14:21 arasında değişmiş. Bu iş bu görevin değil; ilgili veri görevinin denetiminden geçtiğine bakın.

---

# Tur 2 (yeniden denetim 2/2): faz1-viirs-arac, Düzeltme 1

Denetlenen dosyalar: tasks/faz1-viirs-arac-duzeltme1.md, tools/viirs_cek.py (14:13:03), tests/test_viirs_cek.py (14:12:54), reports/hesaplama-viirs-arac.md (14:13:40, "Düzeltme 1" bölümü).

Kısa gerekçe: Kod doğru. `calistir`, gerçek Earth Engine projeksiyonundan x0, y0 ve res değerlerini doğru çıkarıyor. Ürettiği pencere doğal ızgaraya tam hizalı ve bbox'ı kapsıyor. Earth Engine sunucusu parametreleri kabul edip download URL'si üretti. PNG ve reduceRegion değişmemiş. RED kararının tek nedeni raporda yanlış bir sayı olması: raporda iki yerde "İstanbul bbox için beklenen boyut 240 x 120 piksel" yazıyor. Gerçek ızgarada kodun ürettiği değer 241 x 121. Bunun nedeni gerçek ızgara başlangıcının -180/90 değil, yarım piksel kaymış -180.00208333335/75.00208333335 olması. Testler sentetik (-180, 90) başlangıçla 240 x 120'yi doğruluyor, bu yüzden gerçek durumu göstermiyorlar. CLAUDE.md'ye göre Faz 4 sayıları reports/ içinden alınıyor. Yanlış boyut veri-ajani'nin başarı kontrolüne ve sonraki raporlara geçebilir. Düzeltme yalnızca metin: kod değişikliği gerekmiyor.

## T2-1. Testler
- `python -m pytest -q` sonucu: `41 passed in 2.21s` (beklenen 41).
- `python -m pytest -q tests/test_viirs_cek.py` sonucu: `10 passed in 0.45s` (beklenen 10). Dağılım:
  - 3 V21, 3 V22, 1 ValueError
  - hizali_pencere için 2 test (İstanbul bbox; ızgara dışı köşeler)
  - tif_parametreleri için 1 test
- `python tools/viirs_cek.py --help` çalışıyor. Rapordaki 41/10 sayıları gerçek çıktıyla aynı.

## T2-2. hizali_pencere bağımsız çağrı
Betik: scratchpad/viirs_denetim/tur2_saf.py. İstanbul bbox = [28.5, 40.8, 29.5, 41.3].

| Izgara başlangıcı (x0, y0, res) | w × h | pencere (batı, güney, doğu, kuzey) | hizalı | kapsar | en büyük taşma |
|---|---|---|---|---|---|
| Sentetik -180, 90, 1/240 (testlerdeki) | 240 × 120 | 28.5, 40.8, 29.5, 41.3 | evet | evet | 0 px |
| Sentetik -180, 90, 0.0041666667 | 241 × 121 | 28.49584, 40.80000, 29.50000, 41.30417 | evet | evet | 0.9999 px |
| GERÇEK EE: -180.00208333335, 75.00208333335, 0.0041666667 | **241 × 121** | 28.497918, 40.797916, 29.502085, 41.302083 | evet | evet | 0.50 px (her kenarda yaklaşık 0.0021 derece) |

Kayan nokta ve sınır durumları (gerçek ızgara üzerinde):
- Izgaraya tam hizalı bbox ve aynı bbox'ın ±1e-12 kaydırılmış hali: ikisinde de fazladan piksel yok, aynı sonuç.
- Batı kenarı 0.001 piksel içeride: aynı pencere.
- Batı kenarı 1e-7 piksel dışarıda: eps (1e-6 piksel) değerinin altında kaldığı için hizalı sayılıyor. Kapsama hatası en fazla 1e-6 piksel, yani yaklaşık 0.4 mm; ihmal edilebilir.
- Hizasız bbox [28.503, 40.803, 29.497, 41.297] gerçek ızgarada 239 × 119 veriyor. Testteki sentetik ızgara burada 240 × 120 veriyordu.
- Tek piksel içinde kalan küçük bbox: 1 × 1. Batı yarımkürede negatif boylamlı bbox: 73 × 73, hizalı ve kapsıyor.
- 20 000 rastgele bbox (boylam -170..173, enlem -60..73): kapsama ya da fazlalık (>1 piksel) hatası 0.
- res yuvarlaması: 0.0041666667 ile 1/240 arasındaki fark 3.3e-11 derece. EE'nin kendi transform'u ve nominalScale değeri (463.8312153 m) 0.0041666667'ye karşılık geliyor. Yani kod EE'nin kullandığı ızgarayla birebir aynı değeri kullanıyor. Kayma yok.

Sonuç: Fonksiyon doğru çalışıyor. Ancak İstanbul bbox için "240 × 120" yalnızca sentetik başlangıçta doğru. Gerçek ızgarada değer 241 × 121.

## T2-3. Ajanın doğrulanmamış varsayımı: gerçek EE metadata
EE_PROJECT Windows kullanıcı ortamından yüklendi. Değeri hiçbir yere yazılmadı ve çıktıda maskelendi. Repo dosyalarında bu değerin geçtiği dosya sayısı 0. Veri indirilmedi. Betik: scratchpad/viirs_denetim/tur2_ee.py.
- V21 2019 `select('average').projection().getInfo()`: `{'type': 'Projection', 'crs': 'EPSG:4326', 'transform': [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335]}`
- V22 2025: aynı (crs EPSG:4326, transform birebir aynı).
- Kodun bu çıktıdan çıkardığı değerler: x0 = t[2] = -180.00208333335, y0 = t[5] = 75.00208333335, res = abs(t[0]) = 0.0041666667. t[4] = -0.0041666667, yani y ölçeği negatif ve varsayım doğru. t[1] = t[3] = 0, yani döndürme yok. crs = 'EPSG:4326'. Üç varsayım da bu iki görüntü için DOĞRULANDI.
- Kodun ürettiği parametreler (2019 ve 2025 için aynı): `{'crs': 'EPSG:4326', 'crs_transform': [0.0041666667, 0, 28.497918334650024, 0, -0.0041666667, 41.30208306375], 'dimensions': '241x121', 'format': 'GEO_TIFF'}`.
- `getDownloadURL` her iki görüntü için `https://earthengine.googleapis.com/...` URL'si üretti (156 karakter). URL'ler İNDİRİLMEDİ.
- Sunucunun parametreleri gerçekten doğruladığını görmek için negatif kontrol yaptım. Aynı çağrıda dimensions "60000x60000" verilince sunucu reddetti: "Pixel grid dimensions (60000x60000) must be less than or equal to 32768". Demek ki URL üretimi sırasında parametreler sunucu tarafında doğrulanıyor ve kodun parametreleri kabul edildi. Ancak dosya içeriği (boyut, nodata, tek dosya mı zip mi) indirilmeden doğrulanamaz; o iş veri-ajani'de.
- Not (RED nedeni değil): Kod t[1], t[3] = 0 ve t[4] < 0 olduğunu kontrol etmiyor. Bu iki koleksiyon için sorun yok. Başka bir veri setinde kullanılırsa bir assert eklenmesi iyi olur.

## T2-4. PNG ve reduceRegion değişmedi (sahte modül kaydı)
Betik: scratchpad/viirs_denetim/tur2_mock.py. Sahte projection() transform'u gerçek EE değeriyle aynı.
- 2019, --tif yok:
  - `ImageCollection(ANNUAL_V21)`, `filterDate(2019-01-01, 2020-01-01)`, `select('average')`
  - `reduceRegion(mean, Rectangle(28.5, 40.8, 29.5, 41.3), scale=500, maxPixels=1e9)`
  - `visualize(min=0, max=60)`, `getThumbURL({region: bbox, dimensions: 1000, format: 'png'})`
  - projection() ve getDownloadURL çağrılmıyor.
  - JSON: `yil, koleksiyon, bbox, ortalama_isik, png, png_bayt, tif: null, tif_bayt: null`. null davranışı yönetici kararıyla kabul edildi.
- 2023, --tif var:
  - PNG ve reduceRegion çağrıları birebir aynı.
  - Ardından `projection()` ve `getDownloadURL({crs: EPSG:4326, crs_transform: [0.0041666667, 0, 28.4979183, 0, -0.0041666667, 41.3020831], dimensions: '241x121', format: GEO_TIFF})` çağrılıyor. scale ve region yok.
  - JSON'da tif yolu ve tif_bayt doğru.
- Tur 1 ile karşılaştırınca: PNG ve ortalama adımlarında fark yok. Yalnızca tif adımı değişmiş.

## T2-5. Rapordaki düzeltmeler
- Düzeltme 1 bölümü raporun başında yer alıyor. Kod değişikliğini doğru anlatıyor.
- Tur 1 düzeltme 1 (JSON null): "yönetici kararıyla kabul" notu Düzeltme 1 bölümünde ve Ek bölümünde var. Uygun.
- Tur 1 düzeltme 2 (Bilinmeyenler): üç not da var: eski scale=500'ün yeniden örnekleme yaptığı (yaklaşık 377 × 500 m), doğal pikselin 350 × 464 m = 0.162 km2 olup H3 res-9 yerel hücresinin 1.39 katı olduğu (bloklu sonuç) ve ortalama (500 m) ile GeoTIFF'in (doğal ızgara) farklı ölçeklerde olduğu. Sayıları bağımsız kontrol ettim: 349.8 × 463.8 m, 0.1622 / 0.11644 = 1.39. Uygun.
- Tur 1 düzeltme 3: Doğrulama sayıları 41/10, gerçek çıktıyla aynı. "Ek bölümü yoktu" cümlesi düzeltilmiş. Uygun.
- HATALI: Ek bölümündeki "İstanbul bbox için beklenen boyut 240 x 120 piksel" cümlesi ve Doğrulama bölümündeki "hizali_pencere: İstanbul bbox 240 x 120" ifadesi. Gerçek ızgarada değer 241 × 121 (T2-2, T2-3). Raporda testlerin sentetik (-180, 90) başlangıç kullandığı da yazılmamış.
- Güncellenmesi gereken: "transform'un y ekseni negatif ve crs EPSG:4326 olduğu varsayıldı; gerçek EE çağrısıyla denenmedi" cümlesi. Bu artık değerlendiricinin metadata kontrolüyle doğrulandı (T2-3).

## T2-6. Sınırlar ve genel kurallar
- Ciro, satış ya da siyasi veri: rapor, kod ve testte grep ile arandı, eşleşme yok. Sıralama iddiası yok.
- data/ altında tur 1 raporundan (14:05:38) sonra değişen dosya yok. data/firma/ dokunulmamış.
- tools/poi_cek.py (13:54:55), tools/h3_indirge.py (13:53:23) ve bunların testleri bu turdan önceki saatlerde değişmiş. Bu ajan bu dosyalara dokunmamış. reports/viirs_istanbul_2023.png de değişmemiş (13:45:03).
- EE_PROJECT sızıntısı yok (0 dosya). Earth Engine'i ajan çalıştırmamış; yalnızca değerlendirici URL üretti, indirme yapmadı.

## Düzeltmeler (RED, tur 2)
1. reports/hesaplama-viirs-arac.md: "beklenen boyut 240 x 120" ifadelerini (Ek bölümü ve Doğrulama) düzelt. Gerçek EE ızgarasında (x0 = -180.00208333335, y0 = 75.00208333335, res = 0.0041666667) İstanbul bbox için pencere 241 × 121 piksel. Sınırlar 28.497918 ile 29.502085 doğu, 40.797916 ile 41.302083 kuzey; bbox'ın her kenarından yaklaşık yarım piksel taşıyor. 240 × 120'nin yalnızca testlerdeki sentetik (-180, 90) başlangıç için geçerli olduğunu yaz.
2. Aynı raporda "y ekseni negatif / EPSG:4326 varsayıldı, denenmedi" cümlesini güncelle: V21 2019 ve V22 2025 projection() çıktısıyla doğrulandı (bu değerlendirme, T2-3). getDownloadURL URL üretimi kabul edildi, ama dosya indirilmedi.
3. (İsteğe bağlı; yapılmazsa RED nedeni sayılmaz) tests/test_viirs_cek.py'ye gerçek EE başlangıcıyla (-180.00208333335, 75.00208333335, 0.0041666667) bir test ekle; 241 × 121 ve hizalama doğrulansın.

## Kullanıcıya bakılacaklar (Tur 2)
1. veri-ajani --tif ile indirme yaptığında GeoTIFF boyutu 241 × 121 olmalı (240 × 120 değil). Ayrıca transform'unun [0.0041666667, 0, 28.4979183, 0, -0.0041666667, 41.3020831] olduğu, dosyanın zip değil tek GeoTIFF olduğu ve nodata değeri kontrol edilmeli. Bunlar URL üretiminde doğrulanamaz.
2. Ortalama ışık değeri (reduceRegion, 500 m) ile H3 tablosundaki ışık (doğal ızgara GeoTIFF) farklı ölçeklerde. İkisi Faz 4'te aynı sayıymış gibi yan yana konmamalı.
3. 2019 (V2.1) ile 2023 (V2.2) farkının bir kısmı sürüm farkından gelebilir (doğrulanmadı). Bu not Faz 4 taslağında kalmalı. Ayrıca bu tur RED olduğu için 2/2 tur sınırı doldu; yönetici kararı size soracak.

---

# Tur 1 (önceki denetim, karar: RED)

# Değerlendirme: faz1-viirs-arac (tur 1)

Denetlenen dosyalar: tasks/faz1-viirs-arac.md (madde 1-9), reports/hesaplama-viirs-arac.md, tools/viirs_cek.py, tests/test_viirs_cek.py.

Kısa gerekçe: Kod doğru çalışıyor. Koleksiyon seçimi, korunması gereken parametreler ve --tif indirme parametreleri bağımsız olarak doğrulandı. Gerçek Earth Engine metadata kontrolü de koleksiyon sınırlarını doğruluyor. RED kararının tek nedeni görev dosyasındaki açık bir maddeye uyulmaması: madde 7'ye göre JSON'daki `tif` ve `tif_bayt` alanları "yalnızca --tif verildiyse" eklenmeliydi. Kod bu iki alanı her zaman yazıyor ve --tif verilmediğinde değerleri `null` oluyor. Ajan bunu raporda açıkça yazmış ("argüman yoksa null"), ama görev bu davranışı onaylamıyor. Bunun yanında --tif için yeniden örnekleme riski raporda risk olarak yazılmamış. Düzeltmeler küçük: kodda bir satır, raporda birkaç satır.

## 1. Testler
- `python -m pytest -q` sonucu: `39 passed in 2.48s`.
- `python -m pytest -q tests/test_viirs_cek.py` sonucu: `8 passed in 0.46s`. Bunlar 3 tane V21, 3 tane V22, 1 tane ValueError ve 1 tane tif_parametreleri testi.
- Raporda tüm proje için "38 passed" yazıyor. Şu anki sayı 39. Fark başka bir görevden geliyor: tests/test_h3_indirge.py 13:53:23'te değişmiş, yani tests/test_viirs_cek.py'den (13:52:54) sonra. Bu ajanın hatası değil.
- `python tools/viirs_cek.py --help` çalışıyor: `--bbox`, `--yil`, `--cikti` zorunlu, `[--tif TIF]` opsiyonel.
- Testler ağa ya da Earth Engine'e erişmiyor. `ee` yalnızca import ediliyor, Initialize çağrılmıyor. Testlerin hepsi 0.46 s'de bitiyor.
- Zayıf nokta (RED nedeni değil): test_tif_indirme_parametreleri içindeki `halka[0] == halka[-1] or len(halka) == 4` koşulu neredeyse her durumda sağlanıyor. Asıl doğrulamayı x ve y kümeleri yapıyor.

## 2. koleksiyon_sec sınırları (bağımsız çağrı)
Kendi betiğimle çağırdım: scratchpad/viirs_denetim/denetim_saf.py.

| yıl | sonuç |
|---|---|
| 2000, 2012 | ValueError ("VIIRS yıllık koleksiyonları 2013'ten başlar") |
| 2013, 2019, 2021 | NOAA/VIIRS/DNB/ANNUAL_V21 |
| 2022, 2023, 2025, 2026 | NOAA/VIIRS/DNB/ANNUAL_V22 |

Üst sınır sabitlenmemiş. 2026 için V22 dönüyor; görev bunu istiyordu.

## 3. Değişmemesi gerekenler
- `git diff tools/viirs_cek.py` boş çıktı veriyor, çünkü tools/ ve tests/ git'te izlenmiyor (`?? tools/`). Tek commit olan 94a2d30 yalnızca .gitignore ve data/KUNYE.md içeriyor. Bu yüzden değişiklikten önceki hal ile satır satır karşılaştırma YAPILAMADI. Eski sürüm diskte de bulunamadı.
- Bunun yerine şu iki dayanakla karşılaştırdım: tasks/faz1-viirs-istanbul.md'deki gömülü parametre listesi (bant `average`, reduceRegion 500 m, min=0 max=60, 1000 px) ve reports/veri-viirs-istanbul.md'deki eski JSON alanları (`yil, bbox, ortalama_isik, png, png_bayt`).
- Sahte bir `ee`/`requests` modülüyle `calistir` çağrılarını kaydettim (scratchpad/viirs_denetim/denetim_mock.py). --tif verilmeden 2019 çağrısının sonucu:
  - `ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V21')`, `filterDate('2019-01-01','2020-01-01')`
  - `select('average')`
  - `reduceRegion(reducer=mean, geometry=Rectangle(28.5, 40.8, 29.5, 41.3), scale=500, maxPixels=1e9)`
  - `visualize(min=0, max=60)`, `getThumbURL({region: bbox, dimensions: 1000, format: 'png'})`, timeout 180
  - getDownloadURL çağrısı yok.
  - Bbox sırası (batı, güney, doğu, kuzey) korunmuş.
- JSON (--tif yok): `yil, koleksiyon, bbox, ortalama_isik, png, png_bayt, tif: null, tif_bayt: null`. Eski alanlar aynen duruyor ve `koleksiyon` eklenmiş (madde 3 uygun). Ancak `tif` ve `tif_bayt` alanları da her zaman ekleniyor, bu madde 7'ye aykırı (bkz. Düzeltmeler 1).

## 4. --tif parametreleri ve JSON
- Sahte modülle 2023 ve --tif çağrısının sonucu: `getDownloadURL({region: [[28.5,40.8],[29.5,40.8],[29.5,41.3],[28.5,41.3]], scale: 500, crs: 'EPSG:4326', format: 'GEO_TIFF'})`, timeout 300. Görüntü `select('average')` sonrası alınan görüntünün aynısı. PNG adımı değişmemiş.
- JSON: `koleksiyon: ANNUAL_V22`, `tif: <yol>`, `tif_bayt: 9` (sahte içerik 9 bayt, dosyaya yazılan boyutla aynı).
- ee 1.7.53 kaynağını kontrol ettim (.venv/Lib/site-packages/ee/image.py, satır 290-297). Nokta listesi olarak verilen region `Geometry.Polygon(region, None, geodesic=False)` olarak işleniyor. Bu, PNG ve ortalamada kullanılan düzlemsel Rectangle ile aynı alanı veriyor. `format: GEO_TIFF` verildiğinde çıktı zip olmuyor, tek GeoTIFF geliyor (docstring satır 503-508). Raporda yazan "zip içinde gelebilir" riski bu ayarla düşük, ama gerçek indirme denenmedi.
- Boyutu bağımsız hesapladım. 500 m, EPSG:4326'da 0.0044916 derece ediyor. Bbox yaklaşık 223 × 111 piksel çıkıyor. float32 ile bu yaklaşık 0.1 MB eder, getDownloadURL sınırı ise 32 MB. Sınır sorunu beklenmiyor.

## 5. Gerçek Earth Engine metadata kontrolü (veri indirilmedi)
EE_PROJECT Windows kullanıcı ortamından yüklendi ve değeri hiçbir yere yazılmadı. Repo dosyalarında EE_PROJECT değeri geçen dosya sayısı 0. Betik: scratchpad/viirs_denetim/denetim_ee.py.
- ANNUAL_V21: 9 görüntü, yıllar 2013-2021, `average` bandı var.
- ANNUAL_V22: 4 görüntü, yıllar 2022-2025, `average` bandı var.
- `koleksiyon_sec` ve aracın filterDate penceresiyle `size().getInfo()` sonuçları: 2013, 2019, 2021 (V21) için 1; 2022, 2023, 2025 (V22) için 1; 2012 için ValueError. 2019 ve 2025 görüntüleri mevcut.
- Doğal projeksiyon, iki koleksiyonda da aynı: EPSG:4326, transform [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335].

## 6. Yöntem notu: --tif scale=500 yeniden örnekleme
- Bağımsız hesap (enlem 41.05):
  - Doğal piksel 0.0041667 derece, yani 350 × 464 m.
  - scale=500 ile dışa aktarılan piksel 0.0044916 derece, yani 377 × 500 m.
  - Bu, h3 raporundaki "377 × 500 m" ile aynı.
  - Doğal piksel alanı, dışa aktarılan piksel alanının 0.861 katı. Yani her eksende yaklaşık %7.8 daha seyrek bir ızgaraya yeniden örnekleme yapılıyor (varsayılan yöntem en yakın komşu). Izgara doğal piksel sınırlarıyla hizalı değil. Bazı doğal pikseller hiç örneklenmiyor, bazıları da kayıyor.
- Raporda bu konuda yalnızca şu cümle var: "scale=500 m EPSG:4326'da derece karşılığı ~0.00449 olur (bkz. h3 raporu)". Doğal 15 yay saniyesi ızgaradan yeniden örnekleme yapıldığı risk olarak YAZILMAMIŞ. scale=500 görev dosyasında istenmişti, bu yüzden ajan görevi doğru uygulamış. Eksik olan raporun Bilinmeyenler bölümü (bkz. Düzeltmeler 2).
- Doğal projeksiyonla dışa aktarım daha uygun görünüyor: `crs: 'EPSG:4326'` ve `crs_transform: [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335]`, ayrıca region bbox. ee docstring'ine göre crs ve crs_transform birlikte verilirse scale yok sayılıyor. Bu durumda region'ın da yok sayıldığı yazıyor (image.py satır 493-494). Bu yüzden bbox kırpması `dimensions` ve kaydırılmış transform ile ya da `clipToBoundsAndScale` ile yapılmalı. Hangisinin seçileceği kullanıcı ya da yönetici kararı (bkz. Kullanıcıya bakılacaklar 1).
- reduceRegion(scale=500) da aynı 0.00449 derecelik ızgarada çalışıyor. Bu eski davranış, görev bunu değiştirmeyi yasaklıyor. Bilgi için not edildi.

## 7. Rapordaki zorunlu notlar
- V2.1/V2.2 sürüm farkı riski var: Bilinmeyenler bölümünün 1. maddesi, 2019 ile 2023 karşılaştırmasında farkın bir kısmının sürüm farkından gelebileceğini ve bunun doğrulanmadığını yazıyor.
- "getDownloadURL denenmedi" notu var: Ek bölümünde boyut sınırı ve zip biçimi için "denenmedi" yazıyor, Durum bölümünde "Earth Engine çalıştırılmadı" yazıyor.
- Raporda "görev dosyasında Ek bölümü yoktu" yazıyor. Şu anki tasks/faz1-viirs-arac.md (mtime 13:52:35) madde 7-9'u içeriyor. Uygulanan işler bu maddelerle uyumlu; tek istisna madde 7'deki JSON koşulu.

## 8. Kapı ve genel kontrol listesi
- Görev dosyasında bir Kapı adı geçmiyor. Bu bir Faz 2 araç görevi. Rapor 1'in Bölüm 8 kontrol listesi repoda bulunamadı. Bu yüzden genel kurallar uygulandı:
  - Ciro tahmini, sıralama iddiası ya da siyasi veri: rapor, kod ve testte grep ile arandı ("ciro", "satış", "siyasi", "oy oran"), eşleşme yok.
  - EE_PROJECT sızıntısı: tools, tests, reports ve tasks içinde 0 dosya.
  - data/ altına yazma:
    - data/KUNYE.md'nin mtime'ı 13:36:21. Bu, viirs_cek.py değişikliğinden (13:52:54) önce.
    - data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet 13:55:03'te değişmiş. Bu, bu ajanın raporundan (13:53:48) sonra. Büyük olasılıkla eş zamanlı yürüyen POI görevinden geliyor. viirs_cek.py çalıştırılmadı ve data/ altına yazan bir kodu yok. Bu ajana bağlanamıyor.
    - data/firma/ içinde değişen dosya yok (0).
  - reports/viirs_istanbul_2023.png'nin mtime'ı 13:45:03 (veri-ajani). Bu ajan dosyaya dokunmamış.
  - tools/poi_cek.py ve tests/test_poi_cek.py 13:52:14'te değişmiş. Bu görevin çıktı listesinde yoklar ve hangi ajanın değiştirdiği bu denetimden belirlenemiyor. faz1-araclar-degisiklik2 kapsamında ayrıca kontrol edilmeli.

## Düzeltmeler (RED)
1. tools/viirs_cek.py: JSON özetindeki `tif` ve `tif_bayt` alanlarını yalnızca `--tif` verildiğinde ekle (madde 7). --tif verilmediğinde JSON `yil, koleksiyon, bbox, ortalama_isik, png, png_bayt` olmalı. Bunu ağ gerektirmeyen bir testle göster: sahte `ee`/`requests` ile `calistir` çağrılır ve iki durumda JSON anahtarları kontrol edilir. Yönetici her zaman `null` yazılmasını tercih ederse, bunu görev dosyasında yazılı olarak değiştirsin; o durumda bu madde düşer.
2. reports/hesaplama-viirs-arac.md, Bilinmeyenler bölümü: --tif scale=500 ile doğal 15 yay saniyesi (0.0041667 derece, İstanbul'da yaklaşık 350 × 464 m) ızgaradan 0.0044916 derecelik (yaklaşık 377 × 500 m) hizasız bir ızgaraya en yakın komşu yeniden örneklemesi yapıldığını risk olarak açıkça yaz. Doğal projeksiyonla (crs + crs_transform) dışa aktarımın alternatif olduğunu da not et.
3. reports/hesaplama-viirs-arac.md, Doğrulama bölümü: düzeltmeden sonraki güncel pytest çıktısını yaz. "Ek bölümü dosyada yoktu" cümlesini güncelle; görev dosyası artık madde 7-9'u içeriyor.

## Kullanıcıya bakılacaklar
1. H3 tablosu için gece ışığı GeoTIFF'i scale=500 ile mi (görevdeki şu anki tanım, yeniden örneklemeli, 377 × 500 m) yoksa doğal ızgarayla mı (crs + crs_transform, 350 × 464 m, kayıpsız) alınacak? Bu yöntem kararı h3_indirge'deki piksel/hücre sayılarını da etkiler.
2. 2019 (V2.1) ile 2023 (V2.2) farkı raporlanırken farkın bir kısmının sürüm farkından gelebileceği notu Faz 4 taslağında da kalmalı. Bu doğrulanmadı.
3. tools/ ve tests/ git'te izlenmiyor, bu yüzden araç değişikliklerinin önceki hali denetlenemiyor. İsterseniz bu dosyaları commit edin (commit kararı sizde).
