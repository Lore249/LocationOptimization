# hesaplama-viirs-arac

## Düzeltme 2
Kod değişmedi; yalnızca rapor ve bir test. "240 x 120" yalnızca sentetik başlangıç (-180, 90) için geçerlidir (görev dosyasındaki yanlış beklenti). Gerçek VIIRS ızgarasında (EE metadata, değerlendirici doğruladı: EPSG:4326, transform [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335]; V21 2019 ve V22 2025'te aynı) İstanbul penceresi 241 x 121 pikseldir. Kodla üretildi (`python -I`, `hizali_pencere([28.5, 40.8, 29.5, 41.3], -180.00208333335, 75.00208333335, 0.0041666667)`):
```
crs_transform [0.0041666667, 0, 28.497918334650024, 0, -0.0041666667, 41.30208306375]
boyut 241 x 121
bati 28.497918334650024 dogu 29.502085009350022 ust 41.30208306375 alt 40.797916393049995
```
Yani pencere yaklaşık 28.497918-29.502085 D, 40.797916-41.302083 K; her kenardan yaklaşık 0.5 piksel taşma. "y negatif varsayıldı, denenmedi" cümlesi güncellendi (aşağıda). Yeni test: test_hizali_pencere_gercek_baslangic_241x121.

## Düzeltme 1
Kullanıcı kararı (2026-11-28): GeoTIFF VIIRS'ın kendi ızgarasıyla. `--tif` artık scale=500 yeniden örneklemesi yapmaz. Eklendi: saf `hizali_pencere(bbox, x0, y0, res)` -> (crs_transform, genişlik, yükseklik); köşeler doğal ızgaraya yaslanır (batı/güney aşağı, doğu/kuzey yukarı). `tif_parametreleri(bbox, x0, y0, res, crs)` artık `crs`, `crs_transform`, `dimensions` ("WxH"), `format` döndürür; `scale` ve `region` yok (crs ve crs_transform birlikte verilince region yok sayılır, kırpma dimensions ile yapılır; ee 1.7.53 docstring'ine göre, değerlendirici notu). `calistir` doğal projeksiyonu `goruntu.projection().getInfo()` ile okur (crs, transform: x0, y0, res). PNG ve reduceRegion (scale 500) DEĞİŞMEDİ; yani ortalama 500 m ölçekte, GeoTIFF doğal ızgarada (15 yay saniyesi, 0.0041666667 derece) üretilir. Raporun Doğrulama, Bilinmeyenler ve "Ek bölümü" cümleleri düzeltildi. JSON `tif`/`tif_bayt` alanlarının --tif yokken `null` olması yönetici kararıyla kabul edildi (kod değişmedi).

## Durum
Tamamlandı. Earth Engine çalıştırılmadı (veri-ajani'nin işi); yalnızca `--help` denendi.

## Girdi
tasks/faz1-viirs-arac.md. Katalog bilgisi yönetici tarafından doğrulanmış: ANNUAL_V21 2013-2021, ANNUAL_V22 2022-2025, ikisinde `average` bandı.

## Çıktı
- tools/viirs_cek.py (değişti), tests/test_viirs_cek.py (yeni), bu rapor.
- Araç JSON özetine `koleksiyon` alanı eklendi; diğer alanlar aynı.

## Ne yapıldı
- Önce test, sonra kod. Saf `koleksiyon_sec(yil)`: 2013-2021 V21, 2022 ve sonrası V22 (üst sınır sabit değil; katalogda yoksa mevcut `size()==0` kontrolü yakalar), 2013 öncesi ValueError.
- `calistir` bu fonksiyonu kullanıyor. Bant (average), ölçek (500), görselleştirme (min=0, max=60), boyut (1000), bbox sırası değişmedi.
- Kullanım: `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2019 --cikti <png_yolu>`

## Doğrulama
- `python -m pytest -q tests/test_viirs_cek.py`: 11 passed (2013, 2019, 2021 -> V21; 2022, 2023, 2025 -> V22; 2012 -> ValueError; hizali_pencere: İstanbul bbox sentetik başlangıçta 240 x 120 ve gerçek başlangıçta 241 x 121, kapsama, ızgara hizası, ızgara dışı köşeler; tif_parametreleri: doğal ızgara, scale/region yok). Test ağ/Earth Engine çağırmaz, Initialize çağrılmaz.
- `python -m pytest -q` (tüm proje, model-ajani testleri dahil): 45 passed (gerçek pytest çıktısı).
- `python tools/viirs_cek.py --help` çalışıyor.

## Bilinmeyenler
- V2.1 ve V2.2 farklı işleme sürümleridir; 2019 (V21) ile 2023 (V22) karşılaştırmasında farkın bir kısmı sürüm farkından gelebilir. Doğrulanmadı.
- Gerçek Earth Engine çağrısı denenmedi; koleksiyon kimlikleri yönetici metadata doğrulamasına dayanır.
- 2026 ve sonrası yıllar için V22 seçilir; katalogda yoksa araç "veri yok" ile durur.

## Ek: --tif (GeoTIFF dışa aktarımı, doğal ızgara)
- `--tif <yol>` opsiyonel; verilirse `average` bandı `getDownloadURL` ile GEO_TIFF olarak, görüntünün doğal ızgarasında (crs + hizalı crs_transform + dimensions) indirilir; yeniden örnekleme yok. İstanbul bbox için beklenen boyut gerçek ızgarada 241 x 121 piksel (Düzeltme 2). JSON'a `tif` ve `tif_bayt` eklendi (argüman yoksa null; yönetici kararıyla kabul).
- Kullanım: `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2019 --cikti <png> --tif <tif_yolu>`
- Doğrulama: `python -m pytest -q`: 45 passed; `--help` çalışıyor. Earth Engine çalıştırılmadı.
- Görev dosyası (tasks/faz1-viirs-arac.md) madde 7-9'u (Ek) içeriyor; ilk uygulamada dosyayı eksik okuduğum için yönetici mesajının özetine göre yaptım, sonradan düzeltme görevi ile hizalandı.
- Bilinmeyenler:
  - Eski scale=500 dışa aktarım EPSG:4326'da yeniden örnekleme yapıyordu (yaklaşık 377 x 500 m piksel); bu yüzden doğal ızgaraya geçildi.
  - Doğal piksel 15 yay saniyesi, enlem 41.05'te yaklaşık 350 x 464 m = 0.162 km2; H3 res-9 yerel hücresinden (0.11644 km2) yaklaşık 1.39 kat büyük. Hücre merkezi örneklemesi bloklu sonuç verir (bkz. hesaplama-h3-arac.md).
  - Ortalama (reduceRegion, 500 m ölçek) ile GeoTIFF (doğal ızgara) farklı ölçeklerdedir; sayısal olarak birebir aynı ortalamayı vermesi beklenmez.
  - Projeksiyon varsayımları (crs EPSG:4326, negatif y ölçeği, x0 = t[2], y0 = t[5]) değerlendirici tarafından gerçek EE `projection().getInfo()` ile doğrulandı; ben EE çalıştırmadım. getDownloadURL boyut sınırı (241 x 121 küçük, beklenen sorun yok) ve olası zip çıktısı denenmedi.
