# Düzeltme 1: faz1-h3-isik (yalnızca rapor metni)

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz1-h3-isik.md (Karar: RED, tur 1/2). Kod ve testler doğru bulundu; DEĞİŞTİRME.

## Zorunlu (reports/hesaplama-h3-arac.md)
1. Satır ~49: ışık yöntemi tanımını güncelle — "hücre merkezinin (h3.cell_to_latlng) düştüğü raster pikselinin değeri; raster dışı / nodata / NaN → NaN". "Piksel merkezi hücreye atanıp ortalama alınır" ifadesi güncel bölümlerde kalmasın.
2. Satır ~50: hücre evreni tanımına "ışık rasterı evrene hücre eklemez (yalnızca bbox hücreleri ∪ nüfus pikseli / POI düşen hücreler)" ekle.
3. Satır ~32: `[isik_ort]` → `[isik]` (sütun adı). JSON'daki `isik_ort` anahtarının "ışık değerlerinin ortalaması" olduğunu, sütun olmadığını bir cümleyle belirt.
4. Satır ~54-55: Doğrulama bölümündeki eski "9 / 23 passed" ve "ortalama elle hesapla eşleşir" ifadelerini güncel GERÇEK pytest çıktısı ve merkez örneklemesi testleriyle değiştir.
5. Satır ~62: "nodata pikseli test edilmedi" satırını kaldır/güncelle (artık test ediliyor).
6. Raporun başındaki düzeltme tarihçesine "Düzeltme (ışık) 1" satırı ekle.

## Sınırlar
- Kod, test, veri dosyalarına dokunma. pytest çıktısını elle düzenleme.
