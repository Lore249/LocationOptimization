# Rapor şablonu — İstanbul market lokasyon fırsat raporu

Kullanıcı talebi (2026-11-30). Taslak: reports/rapor-taslak.md.

## Yazım kuralları (her bölüm için)
- Sayılar YALNIZCA reports/ ve features/ içindeki dosyalardan alınır; yönetici hiçbir sayıyı kendisi hesaplamaz. Her sayısal bölüm başlığının hemen altına `<!-- kaynak: dosya1; dosya2 -->` yorumu konur (dosya yolu; dizin değil). degerlendirme-*, uzman-anahtar, models/uzman-* kaynak gösterilmez.
- Sayılar Türkçe biçimde: binlik nokta ("19.405"), ondalık virgül ("0,914"); sayı ile birim arasında boşluk ("10 dk", "100 m").
- Ciro / satış tahmini YOK. Siyasi veri YOK. Müşteri verisi YOK.
- Her sıralama iddiasının yanında sıralama aralığı (p5–p95) ve sınırlılık.
- Dil: müşteri brifine uygun, sade; teknik terimler ilk geçtiği yerde bir cümleyle açıklanır.
- Hedef: `python tools/rapor_sayi_kontrol.py` → eşleşmeyen 0, belirsiz 0, kaynaksız bölüm 0, kapanış tutarlı.

## Bölümler
1. **Yönetici özeti** — ne yapıldı (bir paragraf), üç format için en güçlü konumlar (sıralama aralığıyla), en önemli üç sınırlılık, karar için ne anlama gelir / gelmez.
2. **Yöntem (kısa, anlaşılır)** — birim (H3 hücresi, ≈ 0,1 km²), veri katmanları, talep ve arz bileşenleri, ağırlıklar (yönetici önerisi, kullanıcı onaylı; uzman görüşü değil), Huff modeli bir cümleyle, sıralama aralığının nasıl üretildiği.
3. **İstanbul ilçe ve mahalle sıralaması** — ilçe/mahalle sınır verisi projede YOK (kullanıcı kararı: birim H3 hücresi); bu nedenle sıralama H3 konumları düzeyinde verilir ve ilçe/mahalle adı uydurulmaz. Format başına ilk-20 tablosu: sıra, enlem, boylam, sıra aralığı (p5–p95), ilk-20'de kalma olasılığı, "ayırt edilemez" işareti. Tablonun nasıl okunacağı.
4. **Beyaz alan haritası** — "beyaz alan" = talebi yüksek, aynı formatta arzı düşük alanlar = fırsat skoru haritası. Format başına harita dosyaları (fırsat skoru, ilk-20 panelleri, sıralama belirsizliği) ve okuma notları.
5. **Doğrulama** — 5.1 Vekil doğrulama (zincir marketler; AUC, ilk-k, Spearman; rastgele ve yalnızca-nüfus karşılaştırması; bloklu katlama; ablasyon; sonuç: makullük testi). 5.2 Uzman değerlendirmesi (kör paket hazır; kullanıcı kararıyla proje sonunda; sonuç bekleniyor).
6. **Sınırlılıklar** — ciro tahmini yoktur; vekil doğrulama bir makullük testidir; nüfus baskınlığı ve arz tarafının sınanamaması; kalibre edilmeyen parametreler; kuş uçuşu yürüme; veri kalitesi (zincir bilinmiyor, kapalı mağazalar); veri kaynakları ve tarihleri.
7. **Ek** — 7.1 Ağırlıklar (tablo); 7.2 Veri künyesi (kaynak, sürüm, tarih, çözünürlük, lisans; data/KUNYE.md ve ATTRIBUTION.md'ye atıf).
