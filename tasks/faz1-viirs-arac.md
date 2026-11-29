# Görev: faz1-viirs-arac — viirs_cek.py yıla göre koleksiyon seçimi

Sorumlu: hesaplama-ajani. Denetim: degerlendirici. Sonra veri-ajani 2019'u çekecek (tasks/faz1-viirs-istanbul.md).
Kullanıcı kararı (2026-11-28): seçenek A — araç yıla göre doğru VIIRS sürümünü seçsin.

## Sorun
tools/viirs_cek.py sabit olarak NOAA/VIIRS/DNB/ANNUAL_V22 kullanıyor. Earth Engine kataloğu (yönetici 2026-11-28'de metadata ile doğruladı):
- NOAA/VIIRS/DNB/ANNUAL_V21: 2013–2021
- NOAA/VIIRS/DNB/ANNUAL_V22: 2022–2025
- İki koleksiyonda da `average` bandı var.
Bu yüzden 2019 için koleksiyon boş döndü.

## Yapılacak
1. tools/viirs_cek.py içine saf bir fonksiyon ekle: `koleksiyon_sec(yil)` → 2013–2021 için "NOAA/VIIRS/DNB/ANNUAL_V21", 2022 ve sonrası için "NOAA/VIIRS/DNB/ANNUAL_V22"; 2013'ten önce ValueError. (Üst sınırı sabitleme; katalogda yoksa mevcut `size()==0` kontrolü yakalar.)
2. `calistir` bu fonksiyonu kullansın. Bant (`average`), ölçek (500), görselleştirme (min=0, max=60), boyut (1000), bbox sırası DEĞİŞMESİN.
3. JSON çıktısına `koleksiyon` alanını ekle (diğer alanlar aynı kalsın).
4. Testi önce yaz: tests/test_viirs_cek.py — 2013, 2019, 2021 → V21; 2022, 2023, 2025 → V22; 2012 → ValueError. Ağ/Earth Engine çağrısı YOK (ee modülü import edilebilir, Initialize çağrılmaz).
5. `python -m pytest -q` geçmeli.
6. Gerçek Earth Engine çalıştırması bu görevin işi değil (veri-ajani yapacak). Yalnızca `python tools/viirs_cek.py --help` çalıştığını göster.

## Ek (kullanıcı kararı 2026-11-28: gece ışığı H3 tablosuna girecek)
7. viirs_cek.py'ye opsiyonel `--tif <yol>` argümanı ekle: verilirse aynı görüntünün `average` bandını bbox için GeoTIFF olarak indirir (ee `getDownloadURL`, format GEO_TIFF, crs EPSG:4326, scale 500, region bbox) ve yola yazar. Argüman verilmezse davranış ve PNG çıktısı aynen kalır. JSON çıktısına `tif` ve `tif_bayt` alanlarını (yalnızca --tif verildiyse) ekle.
8. Bu ekin ağdan bağımsız kısmı için test (örn. indirme parametrelerini üreten saf bir fonksiyon: region, scale, crs, format) tests/test_viirs_cek.py'ye eklensin.
9. Yine gerçek Earth Engine çalıştırması YOK; veri-ajani çalıştıracak.

## Bilinmeyenler (rapora yaz)
- V2.1 ile V2.2 farklı işleme sürümleridir; 2019 (V21) ile 2023 (V22) karşılaştırmasında farkın bir kısmı sürüm farkından gelebilir. Bu doğrulanmadı.

## Çıktı
- tools/viirs_cek.py (değişiklik), tests/test_viirs_cek.py
- reports/hesaplama-viirs-arac.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler)

## Sınırlar
- data/ altına yazma; reports/viirs_*.png'ye dokunma. EE_PROJECT değerini hiçbir yere yazma.
- Diğer ajanların dosyalarına (tools/poi_cek.py, tests/test_poi_cek.py, reports/model-araclar.md) dokunma.
