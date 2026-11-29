# Görev: faz1-viirs-istanbul — VIIRS yıllık gece ışığı 2019 ve 2023

Sorumlu: veri-ajani. Denetim: degerlendirici.

## Amaç
İstanbul bbox'ı için VIIRS yıllık gece ışığını 2019 ve 2023 yıllarında çekip iki PNG harita üretmek; bbox ortalamalarını ve farkını raporlamak.

## Girdi
- bbox (batı güney doğu kuzey): 28.5 40.8 29.5 41.3
- Araç: tools/viirs_cek.py (değiştirme). Koleksiyon NOAA/VIIRS/DNB/ANNUAL_V22, bant `average`, reduceRegion ölçeği 500 m, PNG görselleştirme min=0 max=60, 1000 px. Bu parametreler betiğe gömülü; değiştirme.
- Earth Engine: kimlik bilgisi ~/.config/earthengine/credentials içinde mevcut. `EE_PROJECT` ortam değişkeni Windows KULLANICI düzeyinde tanımlı ama Git Bash oturumunda görünmüyor. Her komutta şöyle yükle (değeri ekrana veya rapora YAZMA):
  `export EE_PROJECT="$(powershell.exe -NoProfile -Command "[Environment]::GetEnvironmentVariable('EE_PROJECT','User')" | tr -d '\r')"`

## Komutlar
- `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2019 --cikti reports/viirs_istanbul_2019.png`
- `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2023 --cikti reports/viirs_istanbul_2023.png`
- Not: reports/viirs_istanbul_2023.png Faz 1'den mevcut; yeniden üretilip üzerine yazılacak (aynı araç ve parametreler). Üzerine yazmadan önce mevcut dosyanın boyutunu ve değiştirilme zamanını rapora not et.
- Her betik stdout'a JSON basar (yil, bbox, ortalama_isik, png, png_bayt). Bu JSON çıktılarını olduğu gibi rapora koy.

## Fark satırı
- 2023 − 2019 farkını ZİHİNDEN yazma. İki JSON çıktısından python ile hesapla (mutlak fark ve göreli fark %); komutu ve çıktısını rapora koy.

## Çıktı
- reports/viirs_istanbul_2019.png, reports/viirs_istanbul_2023.png
- reports/veri-viirs-istanbul.md — rapor biçimi: Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler. İçinde:
  - her yıl için ortalama ışık (birim: nW/cm²/sr), PNG yolu, PNG bayt boyutu
  - ayrı bir satırda: 2023 − 2019 farkı (mutlak ve %)
  - doğrulama: PNG boyutları > 0; PNG gerçekten PNG mi (dosya imzası), görüntü boyutu (piksel), tek renk/boş görüntü olmadığını gösteren basit bir kontrol (örn. benzersiz renk sayısı veya piksel değer aralığı; python ile)
- data/KUNYE.md: VIIRS kaynağı için satır ekle (yoksa) veya güncelle: kaynak NOAA/EOG VIIRS DNB Annual VNL V2.2 (Earth Engine: NOAA/VIIRS/DNB/ANNUAL_V22), yıllar 2019 ve 2023, çekim tarihi 2026-11-28, çözünürlük ~463 m (15 arc-sn) / reduceRegion 500 m, lisans notu (EOG verisi; ticari kullanım notunu yaz ama proje şimdilik ticari değil; Earth Engine ticari olmayan katmanda kullanıldı). Lisans bilgisini bilmiyorsan "doğrulanmadı" yaz, uydurma.

## Başarı ölçütü
- İki PNG de var ve boş değil.
- İki yılın ortalama ışık değeri raporda (betik JSON çıktısından).
- 2023 − 2019 farkı ayrı satırda, kodla hesaplanmış.

## Sınırlar
- Yorum yapma ("ışık arttı, bölge gelişti" vb. YOK); yalnızca ölçülen değerler.
- Not: bbox deniz alanı da içerir; bunu Bilinmeyenler'e yalnızca ölçüm tanımı olarak yaz (yorum değil).
- tools/viirs_cek.py çalışmazsa betiği kendin düzeltme; hatayı rapora yaz ve dur ("araç hatalı").
- data/firma/ dokunma. Siyasi veri yok. EE_PROJECT değerini hiçbir dosyaya yazma.

## Güncelleme (yönetici, 2026-11-28) — yeniden çalıştırma
Önceki çalıştırmada 2019 boş döndü: araç sabit ANNUAL_V22 (2022–2025) kullanıyordu; 2019 ANNUAL_V21'de (2013–2021). Araç düzeltildi (tasks/faz1-viirs-arac.md, tasks/faz1-viirs-arac-duzeltme1.md): yıla göre koleksiyon seçiyor, JSON'da `koleksiyon` alanı var, `--tif` doğal ızgarada GeoTIFF indiriyor.
BAŞLAMA KOŞULU: faz1-viirs-arac denetimi KABUL.

Çalıştırılacaklar (EE_PROJECT yükleme satırı yukarıda):
1. `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2019 --cikti reports/viirs_istanbul_2019.png`
2. `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2023 --cikti reports/viirs_istanbul_2023.png` (araç değiştiği için yeniden; JSON'da koleksiyon alanı görünsün)
3. H3 tablosu için (kullanıcı kararı: ışık tabloya girer, yıl 2025, VIIRS doğal ızgarası): `python tools/viirs_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2025 --cikti reports/viirs_istanbul_2025.png --tif data/ham/viirs/viirs_2025_istanbul_bbox.tif`
- Fark satırı: 2023 − 2019 (mutlak ve %), python ile. Ayrı satırda not: 2019 V2.1, 2023 V2.2 — farkın bir kısmı sürüm farkından gelebilir (doğrulanmadı). Yorum yok.
- GeoTIFF doğrulaması (python + rasterio): CRS, piksel boyutu (≈0.0041667°), genişlik×yükseklik, bbox'ı kapsıyor mu, nodata, min/ortalama/maks, negatif değer var mı, NaN sayısı.
- PNG doğrulaması: üç PNG için imza, boyut, benzersiz renk sayısı; tamamen siyah değil (siyah olmayan piksel oranı).
- data/KUNYE.md: VIIRS satırı — V21 (2019) ve V22 (2023, 2025) sürümleri, çekim tarihi, çözünürlük (PNG/ortalama 500 m ölçek; GeoTIFF doğal 15″), lisans notu.
- reports/veri-viirs-istanbul.md'yi bu çalıştırmaya göre yeniden yaz (önceki kısmi çalıştırma "Geçmiş" bölümüne).
