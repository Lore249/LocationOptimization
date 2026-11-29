# Düzeltme 1: faz1-araclar-degisiklik2 (+Revizyon A)

Sorumlu: model-ajani. Kaynak: reports/degerlendirme-faz1-araclar-degisiklik2.md (Karar: RED, tur 1/2). Kod/test/veri doğru bulundu (9.623 kayıtta fark 0).
Bu düzeltme tasks/faz1-araclar-degisiklik3.md ile BİRLİKTE yapılır; önce bu dosyanın maddeleri, sonra Değişiklik 3.

## Zorunlu (reports/model-araclar.md metni)
1. Satır ~489 "44 kayıt, 3'ü brand" → güncel: 23 = 15 bilinmiyor + 8 isim kuralı + 0 brand (ya da açıkça "Geçmiş (Revizyon A öncesi)" diye işaretle). Satır ~492 "group gerçek marketleri çıkarmış olabilir" ifadesini Revizyon A sonrası duruma göre güncelle.
2. Satır ~830 lisans sayımlarını güncel market kümesiyle kodla yeniden say (değerlendirici: Overture 9.623, AllThePlaces 4.752, meta 4.442, Foursquare 260, Microsoft 169). Değişiklik 3 sonrası tekrar değişirse en son değerleri yaz.
3. Satır ~217 ("Kurallar") eski 15 ifadelik listeyi güncel listeyle değiştir; satır ~721 ve ~735'teki "güncel sayım için Değişiklik 1'e bak" yönlendirmelerini güncelle.
4. "Bilinçli takas" maddesine sayı + kod + çıktı ekle: "group"/"depo" içerip kümede kalan kayıtlar (değerlendirici: 21 = 10 market gibi, 5 açık mağaza dışı, 6 belirsiz); depoların kaldığını açıkça yaz.

## Yönetici kararı: güvenli ek ifadeler (kullanıcının "mağaza dışı kayıtlar çıkarılsın" kararının uygulaması)
- `MAGAZA_DISI_IFADELER` listesine şu üç ifadeyi EKLE (tam kelime): "genel merkezi", "holding", "e ticaret" (normalize sonrası "e-ticaret" → "e ticaret"). Değerlendiricinin bulduğu kayıtlar: genel merkezi 2, e-ticaret 3 (Migros E-Ticaret dahil; çevrimiçi kanal, fiziksel mağaza değil), holding 2.
- "depo" ve "group" GERİ EKLENMEZ. Kümede kalan 5 açık mağaza dışı kayıt (Doğuş Group, Sofra Compass Group, A101 Gaziosmanpaşa depo, Onur Market Hadımköy depo, Torku bölge depo) ve 6 belirsiz kayıt artık-gürültü olarak raporda sayıyla belgelenir; kural değişmez.
- Test ekle: "Migros E-Ticaret" → çıkarılır; "X Holding" → çıkarılır; "Y Genel Merkezi" → çıkarılır.
- Market parquet'ini yeniden üret; eski → yeni sayıları yaz.

## Sınırlar
- Diğer kurallar değişmez. pytest çıktısını elle düzenleme.
- data/firma/, tools/h3_indirge.py, tools/viirs_cek.py ve testlerine dokunma.
