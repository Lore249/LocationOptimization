Karar: KABUL

# Tur 2 (yeniden denetim 2/2): faz1-viirs-istanbul, Düzeltme 1

Denetlenen dosyalar: tasks/faz1-viirs-istanbul-duzeltme1.md, reports/veri-viirs-istanbul.md (14:30:41, 4412 B). Değişmemiş olması gereken dosyalar: üç PNG, GeoTIFF ve data/KUNYE.md.

Kısa gerekçe: Tur 1'deki üç düzeltmenin üçü de yapılmış. Sayıları kendi ölçümümle karşılaştırdım, hepsi birebir aynı. JSON satırları, aracın üreteceği çıktıyla bayt düzeyinde aynı. Rapora yorum eklenmemiş. PNG ve TIF değişmemiş. KUNYE.md değişmiş, ama değişiklik başka bir görevin Overture satırında; VIIRS bölümü bayt bayt aynı (bkz. T2-4).

## T2-1. Düzeltme 1: üst değerler
Rapordaki satır: maks 289.12420654296875, merkez 28.975002 D, 41.004166 K. Ayrıca en büyük 5 değer konumlarıyla, ">100 piksel 415" ve "p99.9 = 177.94148132324793" var. Betik: scratchpad/viirs_denetim/ist_tur2.py.

Kendi ölçümüm:

| Sıra | Değer | Satır, sütun | Merkez D, K |
|---|---|---|---|
| 1 | 289.12420654296875 | 71, 114 | 28.975002, 41.004166 |
| 2 | 285.3667907714844 | 71, 115 | 28.979168, 41.004166 |
| 3 | 278.829345703125 | 70, 114 | 28.975002, 41.008333 |
| 4 | 255.59519958496094 | 70, 115 | 28.979168, 41.008333 |
| 5 | 249.32943725585938 | 53, 123 | 29.012502, 41.079166 |

- 100'den büyük piksel sayısı 415, p99.9 177.94148132324793. Rapordaki sayıların hepsi birebir aynı.
- **"3×3 blok" ile "2×2 piksel" tutarlı mı?** Tutarlı. Ben tur 1'de maks pikselin çevresindeki 3×3 komşuluğa (satır 70-72, sütun 113-115) bakmıştım ve ilk 4 değerin bu blokta olduğunu yazmıştım. Ajan aynı 4 değerin daha dar bir 2×2 alanda (satır 70-71, sütun 114-115) olduğunu yazıyor. 2×2 alan, 3×3 bloğun bir alt kümesi. Ajanın ifadesi daha kesin ve doğru.
- "Tek piksel aşırı değer" ifadesi kaldırılmış. Grep ile aradım ("aşırı", "hatalı"): eşleşme yok. Raporda yalnızca "Nedenleri incelenmedi" yazıyor; bu bir ölçüm tanımı, yorum değil.

## T2-2. Düzeltme 2: ölçek notu
- Rapordaki değerler: tüm piksellerin ortalaması 18.975706136266307 (yarım piksellik kenar halkası dahil), merkezi bbox içindeki 120×240 pikselin ortalaması 19.11258641686601, 500 m'de 19.223108115003768. "Kalan fark ölçek/ölçüm tanımı farkıdır" ifadesi ölçüm tanımı olarak yazılmış.
- Kendi ölçümüm: bbox içinde (120, 240) piksel, ortalama 19.11258641686601; tüm piksellerin ortalaması 18.975706136266307. Birebir aynı.
- Bilgi notu: EE doğal ızgarada bbox geometrisiyle hesaplanan değer (19.140, tur 1) raporda yok. Görev bu değeri zorunlu tutmuyordu. "Ölçek/ölçüm tanımı" ifadesi iki farkı da kapsıyor: örtüşme ağırlığı (19.113 → 19.140) ve ölçek (19.140 → 19.223).

## T2-3. Düzeltme 3: JSON ve 2023 PNG geçmişi
- Rapordaki 3 JSON satırının hepsi geçerli JSON (json.loads ile okunuyor).
- Satırları bayt düzeyinde karşılaştırdım. Ham çıktıyı yeniden üretmedim. Bunun yerine aracın kendi `json.dumps(ozet, ensure_ascii=False)` ifadesini şu girdilerle kurdum:
  - tur 1'de EE'den bağımsız hesapladığım ortalamalar,
  - diskteki PNG ve TIF bayt boyutları,
  - Windows'ta `str(Path(...))` ile oluşan png yolu (`reports\\...`),
  - --tif argümanı olarak verilen tif yolu (`data/ham/viirs/...`).
- Sonuç: 2019, 2023 ve 2025 satırlarının üçü de **bayt düzeyinde aynı** çıktı.
- 2023 PNG'nin üzerine yazılmadan önceki hali raporda var: 34862 bayt, 13:45:03. Faz 1 ilk hali de var: 13:18:00, 34862 bayt. Bu değerler önceki çalıştırmanın raporundaki kayıtla uyumlu.

## T2-4. Değişmemesi gerekenler
| Dosya | Bayt | mtime | SHA-256 ilk 16 hane | Tur 1'e göre |
|---|---|---|---|---|
| reports/viirs_istanbul_2019.png | 35021 | 14:25:35 | 33f708d79404bee7 | aynı (tur 1 sha16 33f708d79404bee7) |
| reports/viirs_istanbul_2023.png | 34862 | 14:25:42 | 757157ef15bf59a6 | aynı |
| reports/viirs_istanbul_2025.png | 35011 | 14:25:47 | a982eba368703d07 | aynı |
| data/ham/viirs/viirs_2025_istanbul_bbox.tif | 106402 | 14:25:49 | 37e5396eae80a22c | boyut ve mtime aynı; istatistikler (min, ort, maks, üst 5, p99.9) birebir aynı |
| data/KUNYE.md | 1830 (önce 1749) | 14:30:08 (önce 14:26:09) | 1b28cd75db562475 | DEĞİŞMİŞ, ayrıntı aşağıda |

**data/KUNYE.md değişikliğinin kaynağı:**
- Değişen yer Overture satırı. Metin artık "places 432226 kayıt ... siyasi kategoriler ve parti teşkilatı adları çıkarıldı ... + adı 'partisi' ve teşkilat ifadesi içeren 25 kayıt" diyor.
- Bu, tasks/faz1-araclar-degisiklik4.md madde 21'in istediği değişiklik: "Overture satırında places sayısını güncelle ...". O göreve ait reports/model-araclar.md de aynı saniyede değişmiş (14:30:08).
- VIIRS bölümü 652 bayt. Tur 1'deki değer de 652 bayttı (1749 − 1097). Metin aynı. WorldPop satırı da aynı.
- Sonuç: Değişiklik veri-ajani'ye ait değil ve bu görevin sınırlarını ihlal etmiyor. Yeni Overture sayısı (432226) faz1-araclar-degisiklik4 denetiminde kontrol edilmeli.

Diğer kontroller:
- tools/viirs_cek.py: md5 5cb767a3… (değişmemiş).
- data/firma/ boş (0 dosya).

## T2-5. Testler, sızıntı, yorum
- `python -m pytest -q` sonucu: `47 passed in 2.66s`.
- EE_PROJECT değeri tools, tests, reports, tasks ve data/KUNYE.md içinde 0 dosyada geçiyor.
- Yorum ve yasak içerik aradım ("arttı", "azaldı", "gelişti", "geriledi", "büyüdü", "düştü", "yükseldi", "aşırı", "hatalı", "ciro", "siyasi", "parti"): veri-viirs-istanbul.md içinde eşleşme yok.
- Fark satırı ve sürüm notu korunmuş: -0.3676452905761032, -1.976382217112072 %, "farkın bir kısmı sürüm farkından gelebilir (doğrulanmadı)".

## Kullanıcıya bakılacaklar (Tur 2)
1. PNG'lere gözle bakın: reports/viirs_istanbul_2019.png, reports/viirs_istanbul_2023.png, reports/viirs_istanbul_2025.png. Piksellerin yaklaşık %12'si 60 üst sınırında doygun.
2. VIIRS (EOG) lisansı ve ticari kullanım durumu "doğrulanmadı" olarak duruyor. Kapı 1'de buna sizin karar vermeniz gerekiyor.
3. data/KUNYE.md'deki Overture satırı bu sırada faz1-araclar-degisiklik4 tarafından güncellendi (432226 kayıt, +25 parti teşkilatı adı çıkarıldı). Bu değişikliğin kendi denetiminden geçtiğine bakın.

---

# Tur 1 (önceki denetim, karar: RED)

# Değerlendirme: faz1-viirs-istanbul (tur 1/2)

Denetlenen dosyalar: tasks/faz1-viirs-istanbul.md ("Güncelleme — yeniden çalıştırma" bölümü dahil), reports/veri-viirs-istanbul.md (14:26:09), reports/viirs_istanbul_2019.png, reports/viirs_istanbul_2023.png, reports/viirs_istanbul_2025.png, data/ham/viirs/viirs_2025_istanbul_bbox.tif, data/KUNYE.md.

Kısa gerekçe: Verinin kendisi doğru. Üç ortalamayı da Earth Engine'de yeniden hesapladım ve ajanın değerleriyle son haneye kadar aynı çıktı. GeoTIFF istatistikleri Earth Engine'in doğal ızgara istatistikleriyle birebir aynı. PNG'ler ve fark satırı doğru. Yeniden çekim gerekmiyor. RED kararı rapor metnindeki bir ölçüm hatasından kaynaklanıyor. Raporda maks 289.12 için "(tek piksel aşırı değer)" yazıyor. Ölçüm bunu desteklemiyor: en yüksek 5 değerin hepsi aynı 3×3 blokta. Görev "yorum yok, yalnızca ölçülen değerler" diyor; bu ifade ölçülmemiş bir nitelendirme ve yanlış. Bu satır Faz 4'te ya da H3 tablosunda maks değerin hatalı veri gibi ele alınmasına yol açabilir. Ayrıca iki küçük eksik var (bkz. Düzeltmeler 2 ve 3).

## 1. Ön koşul ve araç
- faz1-viirs-arac KABUL (reports/degerlendirme-faz1-viirs-arac.md, 14:24:49) çekimden (14:25:35) önce verilmiş. Ön koşul sağlanmış.
- tools/viirs_cek.py değişmemiş: 4011 B, mtime 14:13:03, md5 5cb767a363273bc3efd538c4bccf7075. Bunlar tur 3'te kaydettiğim değerlerle aynı.

## 2. PNG'ler (kendi ölçümüm, python -I)
Betik: scratchpad/viirs_denetim/ist_png_tif.py

| Yıl | Yol | Bayt | İmza | Boyut | Mod | Benzersiz değer | Tam siyah oranı | Gri min / medyan / ort / maks | 255'e doygun oran |
|---|---|---|---|---|---|---|---|---|---|
| 2019 | reports/viirs_istanbul_2019.png | 35021 | PNG | 1000×502 | L (gri) | 255 | 0.0000 | 1 / 14 / 65.73 / 255 | 0.1257 |
| 2023 | reports/viirs_istanbul_2023.png | 34862 | PNG | 1000×502 | L (gri) | 254 | 0.0000 | 2 / 16 / 66.93 / 255 | 0.1171 |
| 2025 | reports/viirs_istanbul_2025.png | 35011 | PNG | 1000×502 | L (gri) | 254 | 0.0000 | 2 / 18 / 69.85 / 255 | 0.1268 |

- Raporla uyumlu: bayt boyutları, 1000×502, 255/254/254 benzersiz değer ve siyah olmayan piksel oranı 1.0.
- PNG'ler tek kanallı gri görüntü. "Benzersiz renk" aslında benzersiz gri düzey sayısı.
- Doygun oran (yaklaşık %12) değeri 60'ın üzerindeki pikselleri gösteriyor (visualize max=60). Ölçüm notu: bu alanlarda PNG ayrım göstermez.

## 3. GeoTIFF (rasterio ile bağımsız okuma)
data/ham/viirs/viirs_2025_istanbul_bbox.tif:

| Özellik | Ajanın iddiası | Benim ölçümüm |
|---|---|---|
| Bayt, imza | 106402, b'MM\x00*', zip değil | 106402, b'MM\x00*', zip değil (PK yok) |
| Sürücü, bant, tür | tek TIFF, 1 bant | GTiff, 1 bant, float32 |
| CRS | EPSG:4326 | EPSG:4326 |
| w × h | 241 × 121 | 241 × 121 |
| transform | [0.0041666667, 0, 28.497918334650024, 0, -0.0041666667, 41.30208306375] | aynı |
| bounds | 28.497918 / 40.797916 / 29.502085 / 41.302083 | aynı; bbox'ı kapsıyor |
| nodata | None | None; mask all_valid, maskelenmiş piksel 0 |
| min / ort / maks | 0.3988 / 18.9757 / 289.1242 | 0.3988461 / 18.975706136266307 / 289.1242065 |
| negatif, NaN | 0, 0 | 0, 0; değeri tam 0 olan piksel 0 |

Ek dağılım ölçümleri:
- Medyan 4.176.
- Yüzdelikler: p1 0.488, p5 0.614, p50 4.176, p95 79.05, p99 106.87, p99.9 177.94.
- 60'tan büyük 3658 piksel, 100'den büyük 415 piksel.

**Maks değer, yalnızca ölçüm:**
- Konum: satır 71, sütun 114. Piksel merkezi 28.975002 D, 41.004166 K.
- 3×3 komşuluğu: [[221.25, 278.83, 255.60], [202.88, 289.12, 285.37], [78.44, 108.35, 101.36]].
- En büyük 5 değer (289.12, 285.37, 278.83, 255.60, 249.33): ilk dördü bu 3×3 blokta.
- Earth Engine'de aynı noktanın doğal ızgaradaki değeri de 289.12420654296875. Değer indirme sırasında oluşmamış, kaynak veride var.
- Raporda yazan "tek piksel aşırı değer" ifadesi bu ölçümlerle uyuşmuyor: komşu pikseller de 200'ün üzerinde.

**nodata tanımsız: H3 aracı için değerlendirme:**
- tools/h3_indirge.py `isik_hucre` (satır 52-67) maskeli okuyor. Raster dışında kalan, nodata olan ve NaN olan merkezlere NaN veriyor.
- Bu dosyada sorun yok: tüm pikseller geçerli (min 0.399 > 0, NaN 0, negatif 0, mask all_valid). Pencere bbox'ı kapsadığı için bbox içindeki her hücre merkezi raster içine düşüyor.
- Risk yalnızca başka bir yıl ya da bölge çekilirse doğar: dolgu değeri kullanan bir dosya gelirse ve nodata tanımsızsa, bu dolgu değerleri gerçek değer gibi okunur. Bu ileriye dönük bir not, şimdiki ürün için RED nedeni değil.

## 4. Ortalamaların bağımsız yeniden hesabı
**Earth Engine'de, veri indirmeden:** EE_PROJECT kullanıcı ortamından yüklendi. Değeri yazılmadı ve çıktıda maskelendi. Betik: scratchpad/viirs_denetim/ist_ee.py. Aracın tanımıyla hesapladım: reduceRegion mean, Rectangle bbox, scale 500.

| Yıl | Koleksiyon (görüntü) | Benim değerim | Ajanın JSON değeri | Sonuç |
|---|---|---|---|---|
| 2019 | ANNUAL_V21 (20190101) | 18.601932733098238 | 18.601932733098238 | aynı |
| 2023 | ANNUAL_V22 (20230101) | 18.234287442522135 | 18.234287442522135 | aynı |
| 2025 | ANNUAL_V22 (20250101) | 19.223108115003768 | 19.223108115003768 | aynı |

**GeoTIFF ile 500 m ortalamanın karşılaştırması (2025):**

| Tanım | Değer | Kaynak |
|---|---|---|
| GeoTIFF penceresinin tamamı (241×121 = 29161 piksel, bbox dışında kalan yarım piksellik kenar halkası dahil) | 18.975706 | rasterio; EE doğal ızgara reduceRegion: count 29161, mean 18.975706136266307, min ve max aynı. Dosya EE verisiyle birebir aynı. |
| Merkezi bbox içinde olan pikseller (240×120) | 19.112586 | rasterio |
| bbox ile örtüşme oranına göre ağırlıklı | 19.139634 | rasterio |
| EE doğal ızgara, bbox geometrisi | 19.140283 | EE |
| EE 500 m ölçek, bbox (aracın ortalaması) | 19.223108 | EE |

- 18.976 ile 19.223 arasındaki farkın iki bileşeni var:
  - Pencere bbox'tan geniş. Bbox dışındaki kenar halkası çıkarılınca değer yaklaşık 18.98'den 19.14'e çıkıyor.
  - Ölçek: doğal ızgara 19.14, 500 m'de yeniden örnekleme 19.22.
- Rapordaki "İki değer aynı şey değildir" notu doğru, ama yalnızca ölçek farkına değiniyor. Pencerenin bbox dışını da içerdiği yazılmamış (bkz. Düzeltmeler 2).

## 5. Fark satırı
Kendi kodumla hesapladım:
- 2023 − 2019 = -0.3676452905761032 nW/cm²/sr, göreli -1.976382217112072 %. Raporla birebir aynı.
- Sürüm notu ayrı satırda var: "2019 V2.1, 2023 V2.2; farkın bir kısmı sürüm farkından gelebilir (doğrulanmadı)".
- Yorum aradım ("arttı", "azaldı", "gelişti", "geriledi", "büyüdü", "düştü", "yükseldi"): eşleşme yok. Tek ölçüm dışı nitelendirme maks için yazılan "tek piksel aşırı değer" (bkz. Düzeltmeler 1).
- Ek bilgi (raporda yok, istenmedi): 2025 − 2019 = +0.6212 (+3.339 %), 2025 − 2023 = +0.9888.

## 6. data/KUNYE.md
- VIIRS satırı ("## Faz 1 VIIRS satırı (veri-ajani, 2026-11-28)") şu bilgileri içeriyor:
  - Kaynak: NOAA/EOG VIIRS DNB Annual VNL, EE kimlikleri ve bant `average`.
  - Sürüm: V2.1 (2019), V2.2 (2023, 2025).
  - Çekim tarihi: 2026-11-28.
  - Çözünürlük: doğal 15″ (yaklaşık 463 m), GeoTIFF 241×121; PNG ve ortalama 500 m; bbox.
  - Lisans notu: "lisans koşulları doğrulanmadı, ticari kullanım durumu doğrulanmadı (proje şimdilik ticari değil)".
  - Görevin istediği alanların hepsi var.
- **Kapı 1 notu:** Kapı 1 madde 1 (kaynak, sürüm, tarih, lisans) için VIIRS satırı artık var. Lisans alanı ise "doğrulanmadı". Bu uydurma değil, görev de bunu izin veriyor. Ancak lisansın uygunluğu kullanıcının gözle bakacağı madde (Kapı 1 madde 9b). Kapı 1'de bu satır "lisans doğrulanmadı" olarak işaretlenmeli.
- **Overture ve WorldPop satırları:**
  - VIIRS başlığından önceki kısım 1097 bayt. Dosyanın önceki hali 1096 bayttı (14:21:04). Fark, eklenen boş satırdan geliyor.
  - Overture satırı "places 432251 ... market alt kümesi 9615" diyor. Bu, faz1-araclar-degisiklik3 değerlendirmesinde doğrulanan metinle aynı. WorldPop satırı da aynı.
  - Önceki dosyanın bayt bayt kopyası elimde yok. Bu nedenle bu kontrol boyut ve metin karşılaştırmasına dayanıyor.

## 7. Testler, sızıntı, sınırlar
- `python -m pytest -q` sonucu: `47 passed in 2.68s`.
- EE_PROJECT değeri tools, tests, reports, tasks ve data/KUNYE.md içinde 0 dosyada geçiyor.
- data/firma/ boş (0 dosya); ajan dokunmamış.
- Ciro, siyasi veri ya da sıralama iddiası yok.
- Bu ajanın data/ altına yazdıkları yalnızca iki dosya: viirs tif (14:25:49) ve KUNYE.md (14:26:09).
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet.tmp (54877554 B, 14:28:20) da var. Bu dosya ajanın işini bitirmesinden sonra oluşmuş, VIIRS işine ait değil. Muhtemelen eş zamanlı yürüyen bir places görevinden geliyor; o görevin denetiminde kontrol edilmeli.
- Küçük notlar (RED nedeni değil):
  - (a) Rapordaki JSON satırları "olduğu gibi" değil. `"png": "reports\viirs_istanbul_2019.png"` tek ters eğik çizgi içeriyor. json.dumps bunu `\\` olarak basar; önceki çalıştırmanın raporunda da `\\` vardı. Gösterim düzenlenmiş, değerler doğru.
  - (b) 2023 PNG üzerine yazılmadan önceki mtime raporda yok. Boyut var: 34862, değişmemiş.

## Düzeltmeler (RED)
1. reports/veri-viirs-istanbul.md, Bilinmeyenler: "maks 289.12 değeri (tek piksel aşırı değer) incelenmedi" ifadesini yalnızca ölçümle değiştir. Yazılacaklar: maks pikselin merkezi (28.975002 D, 41.004166 K); 3×3 komşu değerleri ya da en büyük 5 değerin aynı blokta olduğu; 100'den büyük piksel sayısı (415) ve p99.9 (177.94). Değerin EE kaynak verisinde de 289.124 olduğu bu değerlendirmede doğrulandı. "Aşırı", "hatalı" gibi nitelendirmeler kullanılmasın.
2. Aynı raporda "Ölçek notu": GeoTIFF ortalamasının (18.9757) bbox dışındaki yarım piksellik kenar halkasını da içerdiğini yaz. Merkezi bbox içinde kalan piksellerin ortalaması 19.1126. Kalan fark ölçekten geliyor (500 m'de 19.2231). Bu sayıları kodla üret ve komutunu ver.
3. JSON satırlarını gerçekten olduğu gibi koy (`\\` kaçışıyla) ya da düzenlendiğini not et. 2023 PNG'nin üzerine yazılmadan önceki mtime'ını, önceki çalıştırma raporundaki 13:45:03 kaydından ekle.

## Kullanıcıya bakılacaklar
1. PNG'lere gözle bakın: reports/viirs_istanbul_2019.png, reports/viirs_istanbul_2023.png, reports/viirs_istanbul_2025.png. Görüntülerin yaklaşık %12'si 60 değerinde doygun, bu alanlarda ayrım görünmez.
2. VIIRS (EOG) lisansı "doğrulanmadı" olarak duruyor. Kapı 1'de lisans uygunluğuna sizin bakmanız gerekiyor.
3. H3 tablosundaki `isik` sütunu doğal ızgaradaki 2025 değerleri. Rapordaki bbox ortalamaları ise 500 m ölçekte. İki sayı Faz 4'te birbirinin yerine kullanılmamalı. 2019 (V2.1) ile 2023/2025 (V2.2) arasındaki sürüm notu da korunmalı.
