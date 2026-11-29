# Düzeltme 2 (tur 3, kullanıcı onayıyla): faz1-h3-arac — yalnızca rapor metni

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz1-h3-arac.md (Tur 2: RED). Kullanıcı 2026-11-28'de 3. tura izin verdi (yalnızca iki metin düzeltmesi).
Kod ve test dosyalarına DOKUNMA.

## Zorunlu (reports/hesaplama-h3-arac.md)
1. Bilinmeyenler bölümündeki (satır ~56) "~0.6 M piksel" ifadesini "720 000 piksel (1200 × 600)" olarak düzelt; raporda başka eski ölçek sayısı kalmadığını kontrol et (grep).
2. Satır ~37'deki 16.2 (teorik) ile 17.8 (ölçülen) piksel/hücre farkının yanlış nedenini ("bbox kenarı ve nodata/boş hücreler") kaldır. Doğru açıklamayı KODLA hesaplayıp yaz: İstanbul bbox'ındaki res-9 hücrelerin `h3.cell_area(..., unit='km^2')` ortalaması (değerlendirici: 40 039 hücre, ortalama 0.1164 km²; küresel ortalama 0.1053 km²) ve buna göre yerel piksel/hücre (değerlendirici: ≈17.96). Komut + çıktı rapora. Farklı sonuç çıkarsa nedenini yaz.
3. Raporun başına "Düzeltme 2" bölümü: ne değişti.

## Başarı ölçütü
- `python -m pytest -q` geçer (gerçek çıktı, elle düzenlenmeden).
- Raporda yanlış ölçek sayısı veya yanlış neden kalmamış.
