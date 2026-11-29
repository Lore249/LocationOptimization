# Görev: faz1-h3-arac — H3 indirgeme aracı (test edilmiş)

Sorumlu: hesaplama-ajani. Denetim: degerlendirici. Aracı çalıştıracak olan: veri-ajani (bkz. tasks/faz1-h3-tablo.md).
Neden: veri-ajani yalnızca tools/ betiklerini çalıştırır, betik yazmaz. Bu görev o betiği üretir.

## Amaç
tools/h3_indirge.py: nüfus rasterını, POI noktalarını ve (varsa) gece ışığı rasterını H3 çözünürlük 9 hücrelerine indirgeyip tek bir parquet tablo yazan, test edilmiş betik.

## Girdi biçimleri (betik yolları CLI argümanı olarak alsın; sabit yol gömme)
- Nüfus: tek bantlı GeoTIFF, EPSG:4326, piksel değeri = kişi sayısı (WorldPop R2025A 100 m constrained, bbox'a kırpılmış). Beklenen yol: data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif. Nodata hücreleri hariç.
- Tüm POI: GeoParquet, nokta geometrisi, EPSG:4326. Beklenen yol: data/ham/overture/places_istanbul_bbox_2026-11-18.parquet
- Market POI: GeoParquet, nokta geometrisi, `zincir` ve `format` metin sütunları ("bilinmiyor" değeri olabilir). Beklenen yol: data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet
- Gece ışığı (OPSİYONEL): tek bantlı GeoTIFF. Argüman verilmezse ışık sütunu HİÇ eklenmez.
- Not: bu girdileri model-ajani şu an üretiyor (tasks/faz1-araclar.md). Gerçek dosyalar henüz olmayabilir; testleri sentetik veriyle yaz. Gerçek dosyalar varsa sütun adlarını kontrol et; yoksa sütun adlarını argümanla değiştirilebilir yap (varsayılan: zincir, format, geometry).
- bbox (batı güney doğu kuzey): 28.5 40.8 29.5 41.3. H3 çözünürlüğü: 9 (CLI parametresi olabilir, varsayılan 9; görev çözünürlüğü değiştirmez).

## Yöntem (zorunlu)
- Nüfus: her pikselin merkezini (lat, lng) h3.latlng_to_cell ile hücreye ata ve piksel değerlerini topla. Bu yöntem toplamı korur (alan ağırlıklandırma yok, kayıp yok). Yöntemi ve 100 m piksel vs res-9 hücre (~0.1 km²) ölçek ilişkisini rapora yaz.
- POI: her noktayı hücresine ata ve say. `poi_toplam` = tüm POI sayısı; `market_toplam` = market POI sayısı.
- Zincir/format kırılımı: geniş sütunlar: `market_zincir_<slug>` ve `market_format_<slug>`. Slug: küçük harf, ASCII (ı→i, ş→s, ğ→g, ü→u, ö→o, ç→c, İ→i), boşluk ve noktalama → `_`. Örn. market_zincir_bim, market_zincir_a101, market_zincir_sok, market_zincir_bilinmiyor, market_format_mahalle_market, market_format_bilinmiyor. Her satırda zincir sütunlarının toplamı = market_toplam olmalı; format sütunları için de aynı.
- Gece ışığı (varsa): piksel merkezlerini hücreye ata, hücre başına ORTALAMA (ışık yoğunluk birimidir, toplanmaz). Sütun adı `isik_ort`.
- Hücre evreni: bbox poligonunu kapsayan res-9 hücreleri (h3 polygon_to_cells / geo_to_cells) ∪ herhangi bir piksel ya da POI'nin düştüğü hücreler. Böylece kenardaki hiçbir değer kaybolmaz. Değeri olmayan hücrelerde sayımlar 0, nüfus 0, isik_ort NaN.
- Çıktı: parquet; sütunlar en az: h3 (string), nufus, poi_toplam, market_toplam, market_zincir_*, market_format_*, (varsa) isik_ort. Hücre merkezinin lat/lng sütunları da eklenebilir.
- Betik ayrıca kontrol amaçlı bir JSON özet bassın: hücre sayısı, kaynak raster nüfus toplamı (nodata hariç), tablo nüfus toplamı, göreli fark (%), POI ve market toplamları (kaynak ve tablo).

## Testler (tests/test_h3_indirge.py, ağ yok, sentetik veri)
- Sentetik küçük GeoTIFF (rasterio, tmp_path) → tablo nüfus toplamı = raster toplamı (nodata hariç), fark ~0.
- Sentetik POI noktaları → poi_toplam ve market_toplam doğru; zincir ve format sütunlarının satır toplamı = market_toplam.
- Işık argümanı verilmezse `isik_ort` sütunu YOK; verilirse ortalama doğru.
- Slug fonksiyonu Türkçe karakterleri doğru dönüştürür (ŞOK→sok, "mahalle market"→mahalle_market, BİM→bim).
- Tüm hücre kimlikleri res 9.
- Sonra `python -m pytest -q` çalıştır. Not: model-ajani aynı anda tests/test_nufus_cek.py ve tests/test_poi_cek.py dosyalarını yazıyor olabilir; onlar geçici olarak başarısız olursa DOKUNMA, kendi testlerini ayrıca çalıştır (`python -m pytest -q tests/test_h3_indirge.py`) ve iki sonucu da raporla.

## Çıktı
- tools/h3_indirge.py, tests/test_h3_indirge.py
- reports/hesaplama-h3-arac.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler); içinde kullanım komutu örneği.

## Başarı ölçütü
- Testler geçer; nüfus toplamını koruduğu testle gösterilir.
- Kullanım örneği komutu raporda.

## Sınırlar
- Gerçek veriyi işleme/tablo üretme bu görevin işi değil (veri-ajani yapacak). data/ham/ dosyalarına yazma, değiştirme.
- data/firma/ dokunma. Siyasi veri yok. Yeni paket kurma (h3 4.5.1, rasterio, geopandas, pandas, pyarrow kurulu); gerekirse raporda belirt.
- Diğer ajanların dosyalarını (tools/nufus_cek.py, tools/poi_cek.py, tests/test_nufus_cek.py, tests/test_poi_cek.py) düzenleme.
