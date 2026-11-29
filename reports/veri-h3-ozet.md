# Veri raporu: h3-tablo (faz1)

## Durum
BAŞARILI. tools/h3_indirge.py hatasız çalıştı (yaklaşık 9 sn). Başarı ölçütleri sağlandı (aşağıda).

## Girdi dosyaları
- data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet
- data/ham/viirs/viirs_2025_istanbul_bbox.tif (VIIRS yıl 2025, koleksiyon NOAA/VIIRS/DNB/ANNUAL_V22)
- bbox 28.5 40.8 29.5 41.3; H3 çözünürlüğü 9

## Çıktı dosyaları
- data/islenmis/h3_istanbul.parquet (40132 hücre; h3 benzersiz)
- reports/veri-h3-ozet.md
- data/KUNYE.md (türetilmiş tablo satırı eklendi)

## Ne yapıldı
Komut:
`python tools/h3_indirge.py --nufus data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif --poi data/ham/overture/places_istanbul_bbox_2026-11-18.parquet --market data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet --isik data/ham/viirs/viirs_2025_istanbul_bbox.tif --cikti data/islenmis/h3_istanbul.parquet --bbox 28.5 40.8 29.5 41.3 --res 9`

Betiğin JSON kontrol özeti (olduğu gibi):
`{"hucre_sayisi": 40132, "h3_cozunurluk": 9, "kaynak_nufus_toplam": 16423820.922176229, "tablo_nufus_toplam": 16423820.922176229, "nufus_goreli_fark_yuzde": 0.0, "kaynak_poi_toplam": 432226, "tablo_poi_toplam": 432226, "kaynak_market_toplam": 9615, "tablo_market_toplam": 9615, "isik_var": true, "isik_nan_hucre": 0, "isik_nan_oran": 0.0, "isik_min": 0.3988461494445801, "isik_ort": 19.146638412120264, "isik_maks": 289.12420654296875, "cikti": "data\islenmis\h3_istanbul.parquet"}`

Notlar:
- Işık, VIIRS doğal 15 arc-sn ızgarasında hücre merkezinin düştüğü pikselden örneklenmiştir.
- market_toplam 55 toptan noktayı da içerir (nokta_turu: magaza 9560, toptan 55).
- Siyasi kategoriler ve parti teşkilatı adları places dosyasından önceden çıkarılmıştır (tasks/faz1-araclar-degisiklik3.md); poi_toplam bu süzülmüş dosyadan sayılmıştır.
- Tabloda istenen sütunlara ek olarak `lat` ve `lng` sütunları vardır (araç çıktısı).

## Doğrulama
Python (python -I, pandas + rasterio) ile yapılan karşılaştırmalar:
- Nüfus: kaynak raster toplamı (nodata -99999 maskeli, rasterio) 16423822.0; tablo toplamı 16423820.922176229. Fark 1.08 (göreli yaklaşık %0.00001; sınır %2). Betik içindeki kaynak toplamı 16423820.922176229 (float64 toplamı); rasterio sayımındaki fark float32 toplama yuvarlamasından olabilir (doğrulanmadı).
- poi_toplam toplamı 432226; places satır sayısı 432226 (eşit).
- market_toplam toplamı 9615; market satır sayısı 9615 (eşit).
- market_zincir_* satır toplamı = market_toplam: tüm satırlarda doğru. market_format_* için de doğru.
- Zincir toplamları: a101 2395, bilinmiyor 3620, bim 75, bizim_toptan 17, carrefoursa 332, ekomini 183, file 47, hakmar 27, happy_center 97, kim_market 11, macrocenter 80, metro 17, migros 612, onur_market 62, sok 2040.
- Format toplamları: indirim 128, mahalle_market 9223, supermarket 264.
- Hücre sayısı 40132. Boş hücre (nufus = 0 VE poi_toplam = 0): 20411 hücre, oran 0.508597.
- isik: NaN 0 hücre, oran 0.0; VIIRS 2025, ANNUAL_V22.

Sütun başına sıfır oranı ve min / ortalama / maks:
| sütun | sıfır oranı | min | ortalama | maks |
|---|---|---|---|---|
| nufus | 0.516471 | 0 | 409.245 | 8834.76 |
| poi_toplam | 0.698146 | 0 | 10.7701 | 3295 |
| market_toplam | 0.894224 | 0 | 0.239584 | 23 |
| market_zincir_a101 | 0.951111 | 0 | 0.0596781 | 5 |
| market_zincir_bilinmiyor | 0.941917 | 0 | 0.0902023 | 19 |
| market_zincir_bim | 0.998131 | 0 | 0.00186883 | 1 |
| market_zincir_bizim_toptan | 0.999626 | 0 | 0.000423602 | 2 |
| market_zincir_carrefoursa | 0.992226 | 0 | 0.0082727 | 3 |
| market_zincir_ekomini | 0.995590 | 0 | 0.00455995 | 2 |
| market_zincir_file | 0.998854 | 0 | 0.00117114 | 2 |
| market_zincir_hakmar | 0.999352 | 0 | 0.00067278 | 2 |
| market_zincir_happy_center | 0.997633 | 0 | 0.00241702 | 2 |
| market_zincir_kim_market | 0.999751 | 0 | 0.000274095 | 2 |
| market_zincir_macrocenter | 0.998056 | 0 | 0.00199342 | 2 |
| market_zincir_metro | 0.999626 | 0 | 0.000423602 | 2 |
| market_zincir_migros | 0.986270 | 0 | 0.0152497 | 4 |
| market_zincir_onur_market | 0.998530 | 0 | 0.0015449 | 2 |
| market_zincir_sok | 0.956518 | 0 | 0.0508323 | 4 |
| market_format_indirim | 0.997060 | 0 | 0.00318947 | 4 |
| market_format_mahalle_market | 0.895869 | 0 | 0.229817 | 21 |
| market_format_supermarket | 0.993646 | 0 | 0.00657829 | 2 |
| isik | 0.000000 | 0.398846 | 19.1466 | 289.124 |
| lat | 0.000000 | 40.7985 | 41.0499 | 41.3013 |
| lng | 0.000000 | 28.4984 | 29.0003 | 29.5017 |

## Bilinmeyenler ve riskler
- bbox deniz alanını da içerir; hücre sayıları ve boş hücre oranı bu alanı kapsar (ölçüm tanımı).
- market_toplam toptan noktaları içerir; mağaza/toptan ayrımı tabloda sütun değildir.
- 3620 market kaydında zincir etiketi "bilinmiyor" bırakılmıştır.
- Işık hücre merkezi örneklemesidir; VIIRS pikseli (15 arc-sn) H3 res 9 hücresinden büyüktür, birden çok hücre aynı piksel değerini alır.
- WorldPop nüfusu BM toplamına göre düzeltilmemiştir.
- Raster toplamının iki yöntemle 1.08 farkı (yukarıda) nedeni doğrulanmadı.
