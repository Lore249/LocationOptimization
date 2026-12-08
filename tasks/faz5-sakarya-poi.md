# Faz 5 — Adım 5.2c: Sakarya POI indirmesi (Overture 2026-11-18.0)

Ajan: veri-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Ön koşul: Adım 5.2b KABUL (Sakarya bbox `config/sehirler.json`'da kodla üretilmiş olmalı).
Dayanak: kullanıcı kararı 2026-12-08 ("Sakarya POI'sini aynı Overture sürümüyle indir; ham dosya data/ham/overture/ altında, git dışı"); `tasks/kararlar-faz5.md` (karar 1 OSM yok, 4 ücretli kaynak yok, 6 analiz alanı).

## Amaç
Sakarya için Overture Maps Places verisini İstanbul ile **aynı sürümden (2026-11-18.0)** indirmek; siyasi kategori süzgeci ve market etiketleme mevcut araçla aynı kurallarla uygulanır.

## Yapılacaklar
1. `config/sehirler.json`'da `sakarya.bbox` dolu mu kontrol et; boşsa dur ("araç/ön koşul eksik").
2. Çalıştır (proje kökünden): `.venv/Scripts/python.exe tools/poi_cek.py --sehir sakarya --surum 2026-11-18.0` (çıktı dizini varsayılan `data/ham/overture`; not: görev ilk yazıldığında argüman adı yanlışlıkla `--overture-surum` yazılmıştı, araçtaki ad `--surum`). bbox'ı elle verme; yapılandırmadan gelsin.
3. Sürüm erişilemiyorsa (silinmiş/404 vb.) **başka sürüme geçme**; dur ve hatayı raporla.
4. Çıktılar: `data/ham/overture/places_sakarya_bbox_2026-11-18.parquet`, `data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet`. İstanbul dosyalarına dokunma (SHA-256 ile önce/sonra göster).
5. Kontroller (komut çıktısıyla): satır sayıları; ham/süzülmüş kayıt farkı (siyasi kategoriler ve parti teşkilatı adları çıkarıldı mı — aracın özet JSON'u); `categories` sütunu olmadığı, `taxonomy`/`basic_category` boş oranı; market alt kümesi, zincir ve format dağılımı, "bilinmiyor" oranı; nokta koordinatlarının bbox içinde olduğu; dosya boyutları.
6. **Önemli:** bbox bir dikdörtgendir ve Sakarya il sınırı dışını da içerir (karar 6: Sakarya analiz alanı ilçe birleşimidir). Bu adımda kırpma YAPMA; yalnızca `data/islenmis/alan_sakarya.gpkg` poligonu içinde kalan kayıt sayısını ve oranını ölç ve raporla (kırpma Faz 6.3'te).
7. `data/KUNYE.md` sonuna Sakarya POI satırı ekle (kaynak, sürüm, çekim tarihi, kapsam, lisans notu; İstanbul Overture satırıyla aynı lisans notu). Satıra şunu da yaz: "Dosya adındaki `_bbox`, ilçe birleşiminin sınırlayıcı dikdörtgenidir; analiz alanı ilçe birleşimidir (karar 6), kırpma Faz 6.3'te."

## Kısıtlar
- OSM yok; ücretli kaynak yok; siyasi veri yok (araç süzgeci zorunlu). `data/firma/` açılmaz. Ham veri git dışıdır (`data/ham/`); git commit yapma.
- Araç yazma; yalnızca `tools/poi_cek.py`'yi çalıştır. Kod hatası çıkarsa düzeltme; "araç eksik/hatalı" diye raporla.
- Yalnızca `data/ham/overture/` (Sakarya dosyaları), `data/KUNYE.md` (sona ekleme) ve raporuna yaz.

## Çıktı
`reports/veri-faz5-sakarya-poi.md` (Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler).

## Başarı ölçütü
- İki Sakarya dosyası 2026-11-18.0 sürümünden üretilmiş, boş değil; siyasi süzgeç uygulanmış (sayılarla).
- İstanbul ham dosyaları değişmemiş.
- Poligon içi kayıt oranı raporlanmış; KUNYE satırı eklenmiş.
