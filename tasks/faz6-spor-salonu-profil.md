# Faz 6.2b (1. adım) — Spor salonu profil taslağı, İstanbul

Tarih: 2026-12-19. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: karar 45, karar 53 (`tasks/kararlar-faz5.md`), `tasks/faz6-gorevler.md` 6.2b.

## Amaç
Beşinci iş türü "Spor salonu" için profil **taslağı**: bileşenler, işaretler (yön), varsayılan ağırlıklar ve her birinin gerekçesi. **Endeks hesaplanmaz**, sıralama ya da harita üretilmez; ağırlıklar kullanıcı onayına gelir (karar 53).

## Tanım (kullanıcı kararı)
- Yalnızca Overture `taxonomy.primary = gym`. Pilates, yoga, dövüş sporları, yüzme vb. stüdyolar dışarıda.
- Rakip = aynı tanımdaki spor salonları; işaret **negatif** (kullanıcı onayı 2026-12-19: üyeler yürüme mesafesindeki salonlar arasında paylaşılır).

## Yapılacaklar
1. Mevcut Overture places dosyasında (`2026-11-18.0`, `data/KUNYE.md`) İstanbul'da `gym` kayıt sayısını, `operating_status` dağılımını ve aday hücrelere (18.071) düşen sayıyı say. **Ad yazma**; yalnızca sayı. Yakın kategorilerin (ör. `fitness_center`, `sports_club`, `yoga_studio`, `pilates_studio` varsa) sayılarını bilgi olarak ver; tanıma eklenmez.
2. Profil taslağı `models/profiller_v2/spor_salonu.json` (taslak durumu açıkça işaretli: `"durum": "taslak, kullanıcı onayı bekliyor"`; her ağırlık `"agirlik_durumu": "varsayilan"`):
   - Aday bileşenler: yerleşik nüfus (10 dk), çalışan yoğunluğu vekili (ofis POI), ulaşım erişimi, gece ışığı, rakip (spor salonu, negatif). Her bileşen için: mevcut özellik sütunu (`features/` içinde hangisi), yön, önerilen ağırlık, gerekçe (bir cümle), kaynak varsa atıf; yoksa "varsayım" yaz.
   - Mevcut dört profilin yapısı ve ağırlık örnekleme kuralı (duyarlılık denemeleri) aynen kullanılır; yeni yöntem yok.
   - Kafe ve ofis profilleriyle benzerlik riski: hangi bileşenler ortak, ayrışmayı ne sağlayabilir (yalnızca metin; hesap yok).
3. **Kalite kontrolü kuralı** (örnek çekilmeden önce yazılır ve commit edilir): 50 örnek, seed sabit (bu dosyada değil, kural dosyasında yazılacak), eşik 40/50. Örnek çekme ve elle bakış **bu adımda yapılmaz**; ağırlık onayından sonra. Elle bakış gerekirse önce satır sayısı ve tahmini süre bildirilir. Adlı dosyalar git dışı (kural 14).
4. **40/50 geçilmezse** iş türü "yalnızca endeks" ve **Zayıf** etiketle çıkar ve raporlanır (karar 53). Yerleşim modeli ayrıca onay ister.
5. Öneri (raporda): istasyon yolcu testi spor salonu için çalıştırılırsa eşik (0,4) ve birim listesi değişmez; sonuç ne olursa olsun yazılır.

## Çıktılar
- `models/profiller_v2/spor_salonu.json` (taslak).
- `tasks/faz6-spor-salonu-kalite-kurali.md` (kalite kontrolü kuralı; seed; örnekleme evreni; geçme ölçütü; geçilmezse etiket).
- `reports/model-faz6-spor-salonu-profil.md`: sayılar, bileşen tablosu (bileşen, sütun, yön, ağırlık, gerekçe), kullanıcıya sorulacak ağırlık soruları (en fazla 3, her biri öneri + tek cümle gerekçe), bilinmeyenler.

## Başarı ölçütü
- Endeks, sıralama, harita üretilmemiş.
- Ağırlıkların toplamı ve işaret kuralı mevcut profillerle aynı biçimde; JSON şemayı mevcut profil okuyucusu okuyabiliyor (test).
- Sayımlar bağımsız olarak (değerlendirici) yeniden yapılabiliyor; ad yok.
- `pytest -q` geçer; `tools/ad_taramasi.py` TEMİZ.
- Ciro, kira, siyasi veri yok; `data/firma/` açılmaz. Proje dışına dosya yazılmaz; geçici dosyalar `gecici/spor_salonu/`. Commit yapılmaz.
