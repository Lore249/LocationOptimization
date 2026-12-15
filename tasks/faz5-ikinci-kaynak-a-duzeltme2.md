# Faz 5 ikinci kaynak, otomatik kısım — düzeltme 2 (3. tur, kullanıcı izniyle)

Kaynak: `reports/degerlendirme-faz5-yeniden-degerlendirme.md`, Tur 2 (RED); karar 40. Ajan: model-ajani.
**Değişmez:** örnek, etiket, kural dosyası (7add47c), seed, eşik, mevcut sayılar, "üç iş türü de 40/50 altında" sonucu.

1. **Payda düzeltmesi:** %56,5 / %69,7 / %64,3 oranları "bilgi yok satırların" değil, "1. aşamada uygun olmayan, dönüşebilecek satırların" oranıdır; cümle düzeltilir.
2. **Dizin sitesi satırı:** `DIZIN_SITESI_SATIRLARI` şehir anahtarına bağlanır; listede olmayan şehirde hiçbir satır dizin sitesi diye raporlanmaz (test). Raporda satırın değerlendirici tarafından elle belirlendiği yazılır.
3. **Elle kontrol kuralı (karar 40):** iş türü başına tablo, sayılar koddan: çözülmemiş satır; çözülmüş satırlardaki uygun; 40 için çözülmemişlerden gereken uygun; oran; kural sonucu (oran ≤ 0,50 → elle kontrol, süre bildirilir; > 0,50 → uygulanmaz, "yalnızca endeks"). Yanında bilgi için yalnızca dönüşebilecek satırlar üzerinden oran. Eşitlik (tam yarı) "uygulanır" sayılır. Testler: yarının altı, tam yarı, üstü.
4. Raporda karar 40'ın zamanlama notu aynen yer alır: kural elle kontrolden önce yazıldı, ama otomatik sayılar o sırada biliniyordu.

Başarı ölçütü: etiket ve örnek CSV SHA-256 önce/sonra aynı; JSON'daki eski alanlarda fark yok (yalnızca ekleme); disk raporu = kod çıktısı; pytest geçer; ad taraması TEMİZ; web adresi yok; değerlendirme raporuna ve 5.4b dosyalarına dokunulmaz; commit yok.
