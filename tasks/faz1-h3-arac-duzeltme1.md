# Düzeltme 1: faz1-h3-arac

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz1-h3-arac.md (Karar: RED, tur 1/2).

## Zorunlu
1. reports/hesaplama-h3-arac.md ölçek paragrafını düzelt. Mevcut metin 0.001° test pikseline ait sayıları yazıyor (84 x 111 m, ~0.01 km², ~10 piksel/hücre, ~0.6 M piksel). Gerçek değerleri KODLA hesapla ve komut + çıktıyı rapora koy:
   - Gerçek raster: data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif (yalnızca metadata oku; bu dosyayı değiştirme). Piksel boyutu (derece) ve bbox orta enlemindeki (≈41.05°) metre karşılığı (doğu-batı × kuzey-güney), piksel alanı (km²).
   - Toplam piksel sayısı (genişlik × yükseklik).
   - H3 res 9 ortalama hücre alanı (h3.average_hexagon_area(9, unit='km^2')) ve hücre başına ortalama piksel sayısı (alan oranı).
   - Değerlendiricinin bulduğu yaklaşık değerler (karşılaştırma için): 0.000833°, ~70 × 93 m, ~0.0065 km², ~16-18 piksel/hücre, 720 000 piksel. Kendi kod çıktın farklıysa nedenini yaz.

## Kapsam içi küçük iyileştirme
2. `--geom-sutun` yerine (veya ona ek olarak) `--poi-geom-sutun` ve `--market-geom-sutun` ayrı argümanları ekle (varsayılan geometry); iki dosyada farklı geometri sütun adı olduğunda KeyError vermesin. Bunun için bir test ekle. Mevcut testler bozulmasın.

## Kapsam dışı (yapma)
- CRS denetimi, ışık NaN testinin güçlendirilmesi: bu turda yapma; raporun Bilinmeyenler bölümüne "açık iyileştirme" olarak yaz.
- Gerçek tablo üretme, data/ altına yazma, diğer ajanların dosyalarına dokunma.

## Başarı ölçütü
- `python -m pytest -q` geçer (çıktı rapora).
- Rapordaki ölçek sayıları gerçek raster metadata'sından kodla üretilmiş.
- Raporun başına "Düzeltme 1" bölümü ekle: ne değişti.
