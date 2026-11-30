# Hesaplama raporu: poi-market-haric

## Durum
Tamamlandı, degerlendirici denetimi bekliyor. Faz 3 (vekil doğrulama) ön hesabı. Skor üretilmedi.

## Girdi
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (432.226 POI; yalnızca id, geometry, taxonomy)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (9.615 id; yalnızca id)
- data/islenmis/h3_istanbul.parquet (h3, lat, lng); features/h3_ozellikler.parquet (poi_10dk)
- Market kategori listesi tools/poi_cek.py MARKET_KATEGORILERI'nden okundu: supermarket, grocery_store, convenience_store, discount_store, superstore.

## Çıktı
- features/poi_market_haric.parquet (40.132 satır; h3, lat, lng, poi_10dk, poi_10dk_market_haric, poi_10dk_gida_haric)
- tools/poi_market_haric.py (çıkarma maskeleri), tools/poi_market_haric_calistir.py (üretim + sağlama), tests/test_poi_market_haric.py (sentetik test, önce yazıldı)

## Ne yapıldı
- Yarıçap 615,4 m = tools/izokron.py yurume_esigi_m(10) (80 m/dk, dolaşım 1,3; kalibre edilmedi), kuş uçuşu; sayım yaricap_toplami (BallTree haversine). Yol ağı, köprü, Boğaz yok.
- (a) market dosyasındaki id'ler, (b) market kategorisinde olup dosyada olmayan kayıtlar çıkarıldı (poi_10dk_market_haric).
- poi_10dk_gida_haric: (a)+(b) + market dışı gıda kategorileri.
- Çıkarılan kayıt sayıları (kod çıktısı):
  - (a) market dosyası: 9.615 (hepsi places'te bulundu)
  - (b) market kategorili, dosyada yok: 31 (grocery_store 14, convenience_store 10, discount_store 4, superstore 3)
  - Gıda ek kategorileri: 3.412 = warehouse_club_store 1.569, butcher_shop 712, health_food_store 572, farmers_market 246, produce_store 144, organic_grocery_store 132, wholesale_grocer 29, market 8
  - Toplam: market_haric 9.646 çıkarıldı; gida_haric 13.058 çıkarıldı.
- Toplam POI yoğunluğunda azalma: market_haric %2,23; gida_haric %3,02.

## Doğrulama
Komut: `cd tools && python poi_market_haric_calistir.py`; gerçek çıktı:
```
satır: 40132 | girdi hücre: 40132 | h3 benzersiz: True | sıra aynı: True
NaN: 0 | negatif: 0
market_haric <= poi_10dk ihlal: 0 | gida_haric <= market_haric ihlal: 0
poi_10dk yeniden hesap farkı (tüm POI, kopya kontrolü): 0
büyük r (1e7 m) market_haric: [422580, 422580, 422580] beklenen 422580   (432226-9646)
büyük r (1e7 m) gida_haric: [419168, 419168, 419168] beklenen 419168     (432226-13058)
kaba kuvvet 20 hücre uyuşmazlık: {'poi_10dk_market_haric': 0, 'poi_10dk_gida_haric': 0}   (haversine, seed 20261129)
Spearman(poi_10dk, poi_10dk_market_haric) = 0.9991
Spearman(poi_10dk, poi_10dk_gida_haric) = 0.9988
```
- Birim: yarıçap metre, mesafe haversine metre; tutarlı. Olasılık yok (sayım).
- Testler: `python -m pytest -q --ignore=tests/test_dogrulama.py` -> 107 passed; tests/test_poi_market_haric.py 2 passed. Tüm paket `python -m pytest -q` şu an tests/test_dogrulama.py'de ModuleNotFoundError ('dogrulama') veriyor; bu model-ajani'nın eş zamanlı yazdığı dosya, bana ait değil.
- Yorum: Spearman ~0,999 ve toplam azalma %2-3; marketlerin çıkarılması POI yoğunluğunun sıralamasını neredeyse hiç değiştirmiyor. Hücre bazında ortalama 110,0 -> 107,55 -> 106,68.

## Bilinmeyenler
- Overture'da market olup başka kategoride (ör. genel "retail", yanlış etiket) duran kayıtlar POI sayımında kalır.
- warehouse_club_store 1.569 kayıt: bu kategorinin gerçekte ne tür işletmeleri içerdiği incelenmedi; gıda duyarlılığına kategori adına göre dahil edildi.
- Kapalı (permanently_closed) market kayıtları market dosyasında yok; (b) kapsamında olanlar çıkarıldı, ayrıca ayrıştırılmadı.
- Kalan POI'ler de ticari yoğunluğu ölçer; döngüsellik tam ortadan kalkmaz. Yarıçap/hız/dolaşım parametreleri kalibre edilmedi.
