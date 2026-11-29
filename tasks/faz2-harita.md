# Görev: faz2-harita — skor ve uzman paketi haritaları

Sorumlu: veri-ajani. Denetim: degerlendirici.
Önkoşullar (KABUL): faz2-skor + revizyon1 (reports/degerlendirme-faz2-skor.md), faz2-harita-arac2, faz2-uzman-secim.
Not: 2026-11-29'da güncel kararlara göre yeniden yazıldı (üç format; uzman haritaları eklendi).

## Yapılacak (YALNIZCA tools/harita.py ile; araç eksikse dur ve "araç eksik" yaz)
Her format için (indirim, supermarket, mahalle_market; kaynak models/skor_<format>.parquet):
1. reports/harita_firsat_skoru_<format>_istanbul_2025.png — aday hücreler, skor rengi (kenar 0).
2. reports/harita_ilk20_<format>_istanbul_2025.png — arka plan skor/nüfus gri, ilk-20 sıra numarasıyla etiketli; ayirt_edilemez olanlar farklı işaretli (lejantta açıklama).
3. reports/harita_siralama_belirsizligi_<format>_istanbul_2025.png — sira_p95 − sira_p5 genişliği.
Uzman paketi (kaynak: models/uzman-secim.json — harf → h3; skor/sıra bilgisini haritaya KOYMA):
4. reports/uzman-paketi/<format>/uzman-haritasi.png — arka plan nüfus (gri), 25 konum harfleriyle; başlıkta yalnızca format adı ve "konumlar".
5. reports/uzman-paketi/<format>/uzman-yakin-gorunum.png — çok panelli, her harf için ≈2 km çevre; panel başlığı yalnızca harf.
Not: dosya adındaki 2025 nüfus ve ışık verisinin yılıdır.

## Rapor
reports/veri-faz2-harita.md (Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler): her PNG için boyut ve benzersiz renk sayısı; haritadaki hücre sayısının kaynakla aynı olduğu; uzman haritalarında yalnızca harf ve format adı geçtiği (başlık/lejant metni). Yorum yok.

## Sınırlar
- data/firma/ dokunma; siyasi veri yok; skor değiştirme; dış servis yok.
