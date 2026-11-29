# Not ekleme: faz1-araclar-degisiklik4 (kullanıcı kararı 2026-11-28: seçenek b)

Sorumlu: model-ajani. Denetim: Kapı 1 yeniden denetimi sırasında degerlendirici.
Kullanıcı kararı: ad tabanlı siyasi süzgece "temsilciliği"/"seçim" EKLENMEYECEK; tutulan kayıtlar sınırlılık olarak belgelenecek. Kod ve veri DEĞİŞMEZ.

## Yapılacak (yalnızca reports/model-araclar.md metni)
1. Bilinmeyenler (satır ~98 civarı, Değişiklik 4 sınırı): adında "partisi" geçip tutulan 33 kaydın 16'sının listede olmayan örgütsel kelimeler içerdiğini (temsilciligi 4, il/ilçe 9, seçim 2, büro 1 vb.; "il"/"merkez" adres parçası olabileceği için üst sınır) KODLA say ve yaz. AD YAZMA; yalnızca sayılar. Kullanıcı kararını ("seçenek b, 2026-11-28") not et. Bu kayıtların market kümesinde 0 olduğunu ve H3 tablosunda poi_toplam'a girdiğini (432.226 içinde) belirt.
2. Satır ~36 civarı: market parquet 1 bayt farkının nedeni — içerik aynı; pandas index sütunu (`__index_level_0__`) places satır numaralarını tutuyor ve 25 satır çıkarılınca kaydı (değerlendirici doğruladı).
3. Okuma rehberini güncelle.

## Sınırlar
- Kod, test, veri, KUNYE'ye dokunma. Siyasi kayıtların adlarını hiçbir yere yazma.
