# Düzeltme 1: faz1-viirs-arac (+ kullanıcı kararı: doğal ızgara)

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz1-viirs-arac.md (Karar: RED, tur 1/2).
BAŞLAMA KOŞULU: Kapı 1 denetimi (reports/degerlendirme-kapi1.md) tamamlandıktan sonra yönetici başlatır.

## Kullanıcı kararı (2026-11-28): GeoTIFF VIIRS'ın kendi ızgarasıyla
`--tif` dışa aktarımı artık `scale=500` ile YENİDEN ÖRNEKLEME YAPMAYACAK; doğal ızgara kullanılacak.
- Doğal ızgara (değerlendirici EE metadata ile doğruladı): iki koleksiyonda da EPSG:4326, piksel 0.0041666667° (15″).
- Yöntem: görüntünün doğal projeksiyonunu (`image.projection()` → crs ve transform) oku; bbox'ı kapsayan, doğal ızgaraya HİZALI bir pencere hesapla (köşeleri ızgaraya yasla: batı/güney aşağı, doğu/kuzey yukarı); `getDownloadURL` için `crs`, `crs_transform` (hizalı pencerenin sol üst köşesiyle) ve `dimensions` (genişlik×yükseklik piksel) ver. Not (değerlendirici, ee 1.7.53 docstring): crs ve crs_transform birlikte verildiğinde `region` yok sayılır; bu yüzden kırpma `dimensions` + kaydırılmış transform ile yapılır.
- Saf (ağsız) fonksiyon: `hizali_pencere(bbox, x0, y0, res)` → (crs_transform, genişlik, yükseklik). Test: köşelerin ızgaraya hizalı olduğu, pencerenin bbox'ı tamamen kapsadığı, piksel sayısının beklenen (≈ 240 × 120) olduğu, res ve köşe değerlerinin korunduğu.
- `tif_parametreleri` artık doğal ızgara parametrelerini döndürsün; eski scale=500 dışa aktarma kaldırılsın.
- PNG üretimi ve reduceRegion (scale=500) DEĞİŞMEZ — 2019/2023 ortalamalarının karşılaştırılabilirliği için. Bu farkı (ortalama 500 m ölçekte, GeoTIFF doğal ızgarada) raporda açıkça yaz.

## Değerlendirici düzeltmeleri
1. JSON `tif` ve `tif_bayt` alanları: yönetici `null` davranışını KABUL ETTİ (--tif verilmeyince null). Kodu değiştirme; raporda "yönetici kararıyla kabul" diye not et.
2. Raporun Bilinmeyenler bölümüne: eski scale=500 dışa aktarımın yeniden örnekleme yaptığı (≈377 × 500 m) ve bu yüzden doğal ızgaraya geçildiği; doğal pikselin H3 res-9 yerel hücresinden ≈1.39 kat büyük olduğu (hücre merkezi örneklemesi bloklu sonuç verir).
3. Raporun Doğrulama bölümündeki test sayısını gerçek pytest çıktısıyla güncelle; "Ek bölümü dosyada yoktu" cümlesini düzelt (görev dosyası madde 7-9'u içeriyor).

## Sınırlar
- Earth Engine'i gerçekten ÇALIŞTIRMA (yalnızca --help); veri-ajani çalıştıracak. EE_PROJECT değerini hiçbir yere yazma.
- tools/poi_cek.py, tools/h3_indirge.py ve testlerine dokunma. data/ altına yazma.
- pytest çıktısını elle düzenleme.

## Başarı ölçütü
- `python -m pytest -q` geçer; hizalı pencere testleri var.
- Raporun başında "Düzeltme 1" bölümü: ne değişti.
