# Değişiklik 4: faz1-araclar — ad tabanlı siyasi teşkilat süzgeci (kullanıcı kararı 2026-11-28)

Sorumlu: model-ajani. Denetim: degerlendirici.

## Bağlam
Değişiklik 3 siyasi kayıtları yalnızca kategori alanlarından süzüyor. Değerlendirici (reports/degerlendirme-faz1-araclar-degisiklik3.md) güncel places dosyasında adında "partisi" geçen 58 kaydın başka kategorilerde (social_or_community_service, printing_service vb.) durduğunu saydı. Kullanıcı: ad tabanlı süzgeç eklensin; yalnızca AÇIKÇA parti teşkilatı olanlar çıkarılsın.

## Yapılacak (tools/poi_cek.py)
1. Normalize ad (mevcut normalizasyon: küçük harf, Türkçe → ASCII, noktalama → boşluk) TAM KELİME olarak "partisi" içeriyorsa VE aşağıdaki teşkilat ifadelerinden birini tam kelime/ifade olarak içeriyorsa kayıt places dosyasından çıkarılır:
   - "il baskanligi", "ilce baskanligi", "belde baskanligi", "genel merkezi", "genel merkez", "teskilati", "genclik kollari", "kadin kollari", "secim irtibat burosu", "irtibat burosu"
   - Liste betikte sabit küme (`SIYASI_AD_IFADELERI` gibi); raporda tam yaz.
2. "partisi" içerip teşkilat ifadesi İÇERMEYEN kayıtlar TUTULUR (örn. etkinlik hizmeti adları). Bunların sayısını ve kategori dağılımını raporla.
3. Süzgeç Değişiklik 3'teki kategori süzgeciyle birlikte çalışır; places dosyası yerinde yeniden yazılır. Çıkarılan kayıtlar hiçbir dosyaya yazılmaz.
4. RAPORDA AD YAZMA: ne çıkarılan ne tutulan "partisi" kayıtlarının adları rapora yazılmaz. Yalnızca sayılar: aday sayısı (beklenen ≈58), çıkarılan, tutulan, her iki grubun taxonomy.primary dağılımı, eşleşen teşkilat ifadesi başına sayı.
5. Market kümesinin etkilenip etkilenmediğini kodla kontrol et (beklenen: etkilenmez, 9.615).
6. Testler (sentetik, gerçek parti adı KULLANMA; "Örnek Partisi" gibi kurgusal ad): "Örnek Partisi İlçe Başkanlığı" → çıkarılır; "Örnek Partisi Gençlik Kolları" → çıkarılır; "Doğum Günü Partisi Organizasyon" → tutulur; "Partisiz Kafe" → tutulur (kelime sınırı).

## Rapor (reports/model-araclar.md)
- Başa "Değişiklik 4" bölümü; places eski → yeni (432.251 → ?); süzgeç sınırı Bilinmeyenler'e: adında "partisi" geçmeyen parti birimleri (yalnızca kısaltma kullananlar vb.) yakalanmaz.
- Değerlendiricinin not ettiği metin kalıntılarını temizle: satır ~636 "Listeye ek yapmadım" (artık geçersiz), satır ~428 geçmiş bölümdeki 13 ifadelik listenin "Güncel liste" diye anılması, satır ~1268 "Değişiklik 2"yi gösteren yönlendirme. Okuma rehberini güncelle.
- data/KUNYE.md Overture satırında places sayısını güncelle ve notu "siyasi kategoriler ve parti teşkilatı adları çıkarıldı" yap. Diğer satırlara dokunma.

## Sınırlar
- pytest çıktısını elle düzenleme. data/firma/, tools/h3_indirge.py, tools/viirs_cek.py ve testlerine dokunma.
