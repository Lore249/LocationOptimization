# Görev: faz2-harita — skor ve ilk-20 haritaları

Sorumlu: veri-ajani. Denetim: degerlendirici.
Önkoşul: tasks/faz2-skor.md KABUL; tools/harita.py (tasks/faz2-hesap-araclari.md) KABUL.

## Yapılacak (YALNIZCA tools/harita.py ile; araç eksikse dur ve "araç eksik" yaz)
1. reports/harita_firsat_skoru_istanbul_2025.png — aday evrendeki tüm hücreler, skor rengi.
2. reports/harita_ilk20_istanbul_2025.png — ilk-20 hücre, sıra numarası etiketli; ayirt_edilemez olanlar ayrı işaretli (lejantta açıklama).
3. reports/harita_siralama_belirsizligi_istanbul_2025.png — p95 − p5 sıra aralığı genişliği.
Not: dosya adındaki 2025 nüfus ve ışık verisinin yılıdır.

## Rapor
reports/veri-faz2-harita.md (Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler): PNG boyutları, boş olmadıkları (benzersiz renk sayısı), haritadaki hücre sayısının skor dosyasıyla aynı olduğu. Yorum yok ("bu bölge iyi" vb.).

## Sınırlar
- data/firma/ dokunma; siyasi veri yok; skor değiştirme.
