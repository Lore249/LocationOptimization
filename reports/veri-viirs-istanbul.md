# Veri raporu: viirs-istanbul (faz1)

## Durum
BAŞARILI. 2019, 2023 ve 2025 çekildi; üç PNG ve 2025 GeoTIFF üretildi; doğrulamalar beklentiyle uyumlu.

## Girdi dosyaları
- tasks/faz1-viirs-istanbul.md (güncelleme bölümü dahil)
- tools/viirs_cek.py (değiştirilmedi; yıla göre koleksiyon, --tif)
- bbox: 28.5 40.8 29.5 41.3

## Çıktı dosyaları
- reports/viirs_istanbul_2019.png (35021 bayt)
- reports/viirs_istanbul_2023.png (34862 bayt; yeniden üretildi. Üzerine yazılmadan önceki hali: 34862 bayt, değiştirilme 2026-11-28 13:45:03; Faz 1 ilk hali: değiştirilme 13:18:00, 34862 bayt)
- reports/viirs_istanbul_2025.png (35011 bayt)
- data/ham/viirs/viirs_2025_istanbul_bbox.tif (106402 bayt)
- data/KUNYE.md (VIIRS satırı eklendi)

## Ne yapıldı
EE_PROJECT Windows kullanıcı ortamından yüklendi (değer yazılmadı). JSON çıktıları olduğu gibi:
- `{"yil": 2019, "koleksiyon": "NOAA/VIIRS/DNB/ANNUAL_V21", "bbox": [28.5, 40.8, 29.5, 41.3], "ortalama_isik": 18.601932733098238, "png": "reports\\viirs_istanbul_2019.png", "png_bayt": 35021, "tif": null, "tif_bayt": null}`
- `{"yil": 2023, "koleksiyon": "NOAA/VIIRS/DNB/ANNUAL_V22", "bbox": [28.5, 40.8, 29.5, 41.3], "ortalama_isik": 18.234287442522135, "png": "reports\\viirs_istanbul_2023.png", "png_bayt": 34862, "tif": null, "tif_bayt": null}`
- `{"yil": 2025, "koleksiyon": "NOAA/VIIRS/DNB/ANNUAL_V22", "bbox": [28.5, 40.8, 29.5, 41.3], "ortalama_isik": 19.223108115003768, "png": "reports\\viirs_istanbul_2025.png", "png_bayt": 35011, "tif": "data/ham/viirs/viirs_2025_istanbul_bbox.tif", "tif_bayt": 106402}`

Ortalama ışık (nW/cm²/sr, reduceRegion 500 m ölçek): 2019 = 18.601932733098238 (V2.1); 2023 = 18.234287442522135 (V2.2); 2025 = 19.223108115003768 (V2.2).

Fark (python ile hesaplandı: b-a, (b-a)/a*100; a=2019, b=2023):
- 2023 − 2019 farkı: mutlak = -0.3676452905761032 nW/cm²/sr; göreli = -1.976382217112072 %
- Not: 2019 V2.1, 2023 V2.2; farkın bir kısmı sürüm farkından gelebilir (doğrulanmadı).

Ölçek notu: ortalamalar reduceRegion 500 m ölçeğinde; GeoTIFF doğal 15 arc-sn ızgarada. GeoTIFF'in tüm piksel ortalaması 18.975706136266307'dir ve bbox dışındaki yaklaşık yarım piksellik kenar halkasını da içerir. Piksel merkezi bbox içinde kalan 120x240 pikselin ortalaması (python): 19.11258641686601. Kalan fark (500 m ölçekli 19.223108115003768 ile) ölçek/ölçüm tanımı farkıdır.

## Doğrulama
PNG (python -I): üç dosyada da PNG imzası doğru, boyut 1000x502 piksel.
| Yıl | Benzersiz renk | Siyah olmayan piksel oranı |
|---|---|---|
| 2019 | 255 | 1.0 |
| 2023 | 254 | 1.0 |
| 2025 | 254 | 1.0 |

GeoTIFF data/ham/viirs/viirs_2025_istanbul_bbox.tif (python + rasterio):
- Dosya imzası b'MM\x00*' (TIFF, zip değil); tek dosya, 1 bant
- CRS EPSG:4326; boyut 241 x 121
- transform [0.0041666667, 0, 28.497918334650024, 0, -0.0041666667, 41.30208306375] (beklentiyle aynı)
- bounds: sol 28.497918334650024, alt 40.797916393049995, sağ 29.502085009350022, üst 41.30208306375 (bbox'ı kapsıyor)
- nodata: tanımlı değil (None)
- min 0.3988461494445801; ortalama 18.975706136266307; maks 289.12420654296875
- negatif değer: 0; NaN: 0
Beklentiden sapma yok.

## Bilinmeyenler ve riskler
- Ölçüm tanımı: bbox deniz alanını da içerir; ortalamalar bbox içindeki tüm piksellerin (deniz dahil) ortalamasıdır.
- 2019 (V2.1) ile 2023/2025 (V2.2) sürümleri farklı; karşılaştırılabilirlik doğrulanmadı.
- GeoTIFF'te nodata tanımlı değil.
- GeoTIFF üst değerleri (python): maks 289.12420654296875, merkez 28.975002 D, 41.004166 K. En büyük 5 değer (değer; merkez D, K): 289.12420654296875; 28.975002, 41.004166 | 285.3667907714844; 28.979168, 41.004166 | 278.829345703125; 28.975002, 41.008333 | 255.59519958496094; 28.979168, 41.008333 | 249.32943725585938; 29.012502, 41.079166. İlk 4 değer aynı 2x2 pikselde (satır 70-71, sütun 114-115). 100'den büyük piksel sayısı 415; p99.9 = 177.94148132324793. Nedenleri incelenmedi.
- EOG lisans/ticari kullanım koşulları doğrulanmadı.

## Geçmiş
Önceki kısmi çalıştırma (faz2- adıyla): araç sabit ANNUAL_V22 kullandığı için 2019 "veri yok" hatası verdi; yalnızca 2023 çekildi (ortalama 18.234287442522135, 34862 bayt), fark hesaplanamadı. Araç sonradan düzeltildi (yıla göre koleksiyon).
