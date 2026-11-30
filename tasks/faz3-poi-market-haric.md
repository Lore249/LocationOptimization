# Görev: faz3-poi-market-haric — market noktaları hariç POI yoğunluğu

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Neden: Faz 3 vekil doğrulamasında pozitif etiket zincir market konumlarıdır. features/h3_ozellikler.parquet'teki poi_10dk TÜM POI'leri (marketler dahil) sayar → doğrulamada döngüsellik. Kullanıcı: "doğrulamada rakip ve market yoğunluğu özelliklerini ÇIKAR".

## Girdi (YALNIZCA OKU)
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (432.226 POI; siyasi kategoriler zaten çıkarılmış)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (9.615 market noktası; id alanı places ile ortak)
- data/ham/overture/ altında market süzgecinin ADAY kategorileri: tools/poi_cek.py'deki market kategori listesi (grocery_store, convenience_store, discount_store, superstore, supermarket) ve mağaza dışı süzgeçle çıkarılmış market-kategorili kayıtlar
- data/islenmis/h3_istanbul.parquet (hücre merkezleri lat/lng)

## Yapılacak (mevcut testli araçlar: tools/izokron.py yaricap_toplami; tools/mesafe.py)
1. `poi_10dk_market_haric`: hücre merkezinden 615,4 m içindeki POI sayısı; places'ten şu kayıtlar ÇIKARILARAK: (a) market dosyasındaki 9.615 id; (b) taxonomy.primary market kategori listesinde olup mağaza dışı süzgeçle market dosyasına girmemiş kayıtlar (market kategorisindeki her şey çıkar — "market yoğunluğu" kapsamı geniş tutulur). Çıkarılan kayıt sayılarını (a)/(b) ayrı raporla.
2. Ek duyarlılık sütunu `poi_10dk_gida_haric`: (1)'e ek olarak market dışı gıda perakendesi kategorileri de çıkarılmış (butcher_shop, produce_store, health_food_store, organic_grocery_store, farmers_market, warehouse_club_store, wholesale_grocer, market) — Faz 1'de market dışı bırakılan ama gıda satan kategoriler.
3. Çıktı: features/poi_market_haric.parquet — h3, lat, lng, poi_10dk (kopya, karşılaştırma için), poi_10dk_market_haric, poi_10dk_gida_haric. 40.132 satır; h3 anahtarı.
4. Sağlama (kodla, komut + gerçek çıktı): poi_10dk_market_haric ≤ poi_10dk her hücrede; büyük r'de toplamlar = 432.226 − çıkarılan; negatif/NaN yok; rastgele 20 hücrede kaba kuvvet haversine ile yeniden sayım; poi_10dk ile Spearman (bilgi).
5. Test: çıkarma mantığı için sentetik test (tests/ altına).

## Çıktı
- features/poi_market_haric.parquet; (gerekirse) tools/poi_market_haric_calistir.py; testler
- reports/hesaplama-poi-market-haric.md (rapor sözleşmesi). Bilinmeyenler: Overture kategorilerinin eksik/yanlış etiketlenmiş marketleri (market olup başka kategoride duran kayıtlar) hâlâ POI sayımında kalabilir.

## Sınırlar
- data/ dosyalarını değiştirme. Skor üretme. Siyasi veri yok. Yeni paket kurma. Gerçek pytest.
