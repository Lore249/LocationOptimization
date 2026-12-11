# Faz 5 — Adım 5.4a düzeltme 1 (RED sonrası, tur 2)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-11.
Dayanak: `reports/degerlendirme-faz5-yerlesim-pozitif.md` (RED, tur 1). Ana görev: `tasks/faz5-yerlesim-a.md`. Ana görevin kısıtları aynen geçerlidir: model yok, commit yok, `data/firma` yok, paket kurma yok.

## Yapılacaklar
1. **Etiketleme kuralı ve tutarlılık**
   - Önce, bilinen satırlara bakmadan, iş türü başına kısa bir **etiketleme kural tablosu** yaz: hangi ad kalıbı "uygun", hangisi "şüpheli", hangisi "uygun değil".
     - Kural tablosu bir veri dosyasında tutulsun (ör. `models/yerlesim_pozitif_kural_istanbul.json`) ve raporda gösterilsin.
     - Değerlendiricinin bulduğu kalıplar tabloda açıkça kurala bağlanmalı. Bunlar: yabancı dilde "Technology/Teknoloji", tatlıcı/muhallebici/baklavacı/pastane, kasap/kuruyemiş/peynirci gibi market dışı gıda satıcıları, inşaat firmaları, coworking.
   - Kural tablosunu 200 satırın tümüne aynı biçimde yeniden uygula.
   - Değişen her satırı önce/sonra etiketiyle ve gerekçesiyle tablo olarak raporla. Değişikliğin yönü fark etmez; uygun → şüpheli değişiklikleri de yazılır.
   - Amaç tutarlılıktır, eşiği geçmek değildir. Eşik (40/50) değişmez.
   - Ticari ofis 11'in gerekçesindeki güven değerini tablodaki değerle eşitle. Gerekçelerdeki sayılar mümkünse koddan gelsin.
   - Kontrol tablosunu yeniden üret. "Uygun" kümesi değişirse seed 20261211 ile seçilen 10 satır da değişebilir; bunu raporda belirt.
   - Bir kalıba bağlı satırlar kontrol tablosunda görünmüyorsa (ör. kafe 9), kural tablosu bölümünde bu satırlara atıf yap. Böylece kullanıcı farkı görebilir.
2. **Güven tablosu:** "Güven ≥ 0,5" sütunu başlıkla tutarlı olsun. Sayım aday hücrelerdeki pozitif POI'lerle yapılsın (market 8.457 bekleniyor). Gerekirse tüm pozitifler ayrı bir sütunda verilsin, başlıkları açık olsun.
3. **Sabit özet:** "Sonuç özeti" cümlesi ve "40/50" ifadesi karar sözlüğünden ve eşik sabitinden üretilsin. Bunu bir testle sabitle.
4. **Kapalı kayıt bilgisi:** Bölüm 1'e kalıcı kapalı süzgecinin bu sürümde kaç kaydı düşürdüğü (0) yazılsın; sayı kodla üretilsin.
5. **Sızıntı listesi notu (yönetici bilgisi):** Sızıntı kuralı gereği `poi_10dk`, modelde "`poi_10dk` eksi iş türünün kendi kategorisi" sürümüyle değiştirilecek. Bu karar verilmiştir, "karar bekliyor" değildir. Sızıntı ön listesinde bunu yaz ve ortak/özgü ayrımını bu düzeltilmiş sütunlarla da ver. Değiştirilmiş `poi` sütunları iş türleri arasında artık eşit olmayabilir. Bu durumda "market için özgü bileşen kalmıyor" ifadesi güncellenir: hangi ayrımda neyin kaldığı iki tabloda gösterilir (mevcut sütunlar ve düzeltilmiş sütunlar).
6. Raporları araçla yeniden üret. pytest geçmeli.
7. Ajan raporuna "Düzeltme 1" bölümü ekle. İçeriği: değişen satırlar, yeni uygun/şüpheli/uygun değil sayıları, kural tablosu, test sayısı.

## Kısıtlar
- Model kurma, eğitme, skor yok.
- Eşik ve seed'ler değişmez.
- Commit yok. `data/firma` yok. Paket kurma yok.
- Raporlarda mutlak yol, koordinat, ciro, siyasi veri ve "başarılı" yok.
- Git Bash'te `C:\` yok.

## Başarı ölçütü
- Aynı kalıba aynı etiket verilmiş (kural tablosuyla gösterilmiş).
- Güven tablosu başlıkla tutarlı.
- Özet ve eşik ifadesi koddan geliyor ve testli.
- Kapalı kayıt sayısı raporda.
- Sızıntı listesi düzeltilmiş `poi` sütunuyla da verilmiş.
- pytest geçiyor.
