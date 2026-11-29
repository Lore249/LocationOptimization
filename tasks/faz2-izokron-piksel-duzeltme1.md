# Düzeltme 1: faz2-izokron-piksel (yalnızca rapor metni)

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz2-izokron-piksel.md (Karar: RED, tur 1/2). Hesaplar ve dosyalar doğru bulundu (40.132 hücrede fark 0); kod, test ve veriye DOKUNMA.

## Zorunlu (reports/hesaplama-huff.md, güncel bölümler)
1. Satır ~40 ("Ne yapıldı"): izokron nüfusunun tanımını piksel tabanlı yönteme göre yaz (WorldPop 100 m piksel merkezleri, nodata hariç, hücre merkezinden 307,7 / 615,4 m kuş uçuşu). Eski hücre merkezli tanım yalnızca ESKİ etiketli bölümde kalsın.
2. Satır ~46 ("Doğrulama"): "69 passed" → güncel gerçek pytest çıktısı (komutu yeniden çalıştır ve olduğu gibi koy) ya da satırı ESKİ diye etiketle ve güncel çıktıyı ayrıca ekle.
3. Satır ~48: sağlamaların hangi sütunlara ait olduğunu açıkça yaz (piksel tabanlı nufus_5dk/nufus_10dk ve eski *_hucre sütunları için ayrı ayrı).
4. Bilinmeyenler'e ekle: Huff talebi hücre nüfusundan, izokron piksellerden hesaplanıyor — iki çözünürlük farklı (Faz 4 sınırlılığı).
