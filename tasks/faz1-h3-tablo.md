# Görev: faz1-h3-tablo — H3 res-9 birleşik tablo

Sorumlu: veri-ajani. Denetim: degerlendirici.
Önkoşullar: (1) tasks/faz1-araclar.md işi degerlendirici'den KABUL almış olmalı; (2) tools/h3_indirge.py (tasks/faz1-h3-arac.md) testleri geçmiş ve KABUL almış olmalı.

## Amaç
data/ham/ altındaki nüfus ve POI verisini (gece ışığı rasterı varsa onu da) H3 çözünürlük 9'a indirgeyip tek tablo yapmak. İşleme YALNIZCA tools/h3_indirge.py ile yapılır.

## Girdi
- data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif (nüfus)
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (tüm POI)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (market POI; zincir, format)
- Gece ışığı (kullanıcı kararı 2026-11-28: tabloya GİRECEK): VIIRS 2025 yıllık `average` GeoTIFF, data/ham/viirs/viirs_2025_istanbul_bbox.tif (tools/viirs_cek.py --yil 2025 --tif ... ile üretilecek; bkz. tasks/faz1-viirs-arac.md). PNG bir veri rasterı değildir, kullanma. Işık değeri hücre merkezinin düştüğü pikselden alınır (tasks/faz1-h3-isik.md); sütun adı `isik`.
- Boş hücre tanımı kullanıcı tarafından onaylandı (2026-11-28).
- bbox: 28.5 40.8 29.5 41.3. H3 çözünürlüğü: 9 — DEĞİŞTİRME.

## Çıktı
- data/islenmis/h3_istanbul.parquet — sütunlar: h3, nufus, poi_toplam, market_toplam, market_zincir_*, market_format_*, isik
- reports/veri-h3-ozet.md — rapor biçimi: Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler. İçinde:
  - hücre sayısı
  - boş hücre oranı (tanım: nufus = 0 VE poi_toplam = 0 olan hücreler / tüm hücreler); ayrıca sütun başına sıfır oranı
  - sütun başına min / ortalama / maks tablosu
  - ışık sütunu için NaN hücre sayısı/oranı, VIIRS yılı ve koleksiyonu
- data/KUNYE.md: türetilmiş tablo için bir satır (kaynaklar, H3 res 9, üretim tarihi).

## Başarı ölçütü
- Tablo nüfus toplamı, kaynak raster nüfus toplamından (nodata hariç) en fazla %2 farklı. Fark çıkarsa nedenini yaz.
- POI ve market toplamları kaynak dosyalardaki satır sayılarıyla eşleşir.
- Tüm sayılar betik çıktısından (komut + çıktı rapora).

## Sınırlar
- Yorum yapma ("bu bölge yoğun" vb.); yalnızca ölçülen değerler.
- H3 çözünürlüğünü değiştirme. Araç eksik/hatalıysa kendin betik yazma; raporda "araç eksik/hatalı" de ve dur.
- data/firma/ dokunma. Siyasi veri yok.

## Güncelleme (yönetici, 2026-11-28)
- Önkoşullar (güncel): faz1-araclar-degisiklik1/2/3, faz1-h3-isik ve faz1-viirs-arac denetimleri KABUL; faz1-viirs-istanbul (2025 GeoTIFF dahil) KABUL.
- Siyasi kuruluş kayıtları (political_organization vb.) kullanıcı kararıyla places dosyasından çıkarıldı (tasks/faz1-araclar-degisiklik3.md). poi_toplam bu süzülmüş dosyadan sayılır; karşılaştırma için güncel places satır sayısını kullan.
- Market dosyasında `nokta_turu` (magaza/toptan) sütunu var; tablo market_toplam'ı toptan dahil sayar (araç değişikliği yapılmadı). Bunu raporda belirt.
- Kapı 1 madde 5 için: tablo nüfus toplamını kaynak raster toplamıyla (değerlendirici: 16.423.820,92) karşılaştır.
