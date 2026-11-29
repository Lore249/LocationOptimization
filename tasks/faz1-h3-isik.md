# Görev: faz1-h3-isik — H3 aracında gece ışığı yöntemi (hücre merkezi örneklemesi)

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Kullanıcı kararı (2026-11-28): gece ışığı H3 tablosuna girecek.

## Sorun
tools/h3_indirge.py ışık için piksel merkezini hücreye atayıp hücre ortalaması alıyor (`isik_ort`). VIIRS pikseli (~0.0045°, Istanbul'da ≈ 350 × 463 m ≈ 0.16 km²) H3 res-9 hücresinden (yerel ortalama ≈ 0.116 km²) büyük; bu yöntemde hücrelerin önemli kısmına hiç piksel merkezi düşmez ve değer NaN olur.

## Yapılacak
1. Işık için yöntemi değiştir: her H3 hücresinin MERKEZİNİN (h3.cell_to_latlng) düştüğü raster pikselinin değeri o hücrenin ışık değeridir (en yakın komşu örnekleme; rasterio `index` / `sample`). Raster dışında kalan veya nodata olan merkezler NaN.
2. Sütun adını `isik` yap (`isik_ort` artık yok). `--isik` argümanı aynı kalır; verilmezse sütun yine HİÇ eklenmez.
3. Nüfus ve POI yöntemi DEĞİŞMEZ (piksel merkezi ataması ve toplam koruma sürer).
4. JSON kontrol özetine ekle: ışık NaN olan hücre sayısı ve oranı; ışık değeri min/ortalama/maks.
5. Testler (tests/test_h3_indirge.py): pikseli hücreden BÜYÜK sentetik bir ışık rasterı ile her bbox hücresinin değer aldığını; hücre merkezinin düştüğü piksel değerinin doğru okunduğunu (birkaç hücreyi elle hesaplayıp karşılaştır); nodata pikseldeki merkez → NaN; --isik yoksa `isik` sütunu yok. Eski isik_ort testlerini yeni yönteme göre güncelle. Diğer testler bozulmasın.
6. reports/hesaplama-h3-arac.md'ye "Değişiklik: ışık yöntemi" bölümü ekle (yöntem, gerekçe, ölçek ilişkisi kodla: VIIRS piksel alanı vs yerel H3 alanı). Ayrıca tasks/faz1-h3-tablo.md'de beklenen sütun adı `isik` olacak (yönetici güncelledi).

## Sınırlar
- Gerçek tablo üretme, data/ altına yazma. tools/poi_cek.py, tests/test_poi_cek.py'ye dokunma.
- pytest çıktısını elle düzenleme.
