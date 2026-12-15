# Faz 5 — İkinci kaynak protokolü, otomatik kısım (kafe-restoran, ticari ofis, yazılım ofisi; İstanbul)

Durum: ONAYLI (kullanıcı, 2026-12-15, karar 39). Ajan: model-ajani. Denetim: degerlendirici (Aşama 2 sonunda).
Dayanak (bağlayıcı): `tasks/faz5-yeniden-degerlendirme.md` (tanımlar, seed'ler, eşik 40/50, birleştirme ve karar kuralı). Bu dosya onu uygulamaya çevirir; çelişkide protokol geçerlidir.

## Alan adları (veride doğrulandı, 2026-11-18 sürümü)
`websites` (liste), `brand.names.primary`, `taxonomy.alternates` (protokoldeki `categories.alternate` karşılığı), `sources[].dataset`.

## Aşama 1 — Kural dondurma (örnek çekilmeden ÖNCE)
1. Kurallar `models/yerlesim_ikinci_kaynak_kural.json` dosyasına yazılır; kod bu dosyayı okur:
   - **Web sitesi:** iş türü başına kanıt sözcükleri ve karşı kanıt sözcükleri. Başlangıç noktası 5.4a kural tablosunun sözcükleridir. Eşleşme kuralı (alan adı/yol, sözcük sınırı, kısa sözcüklerin başka sözcük içinde yanlış eşleşmesi) açıkça tanımlanır. Genel barındırıcılar (sosyal ağ, harita, bağlantı sayfası, dizin siteleri) "bilgi yok" sayılır.
   - **Marka:** iş türü başına kanıt ve karşı kanıt marka listesi; listede olmayan marka "bilgi yok".
   - **Alternatif kategoriler:** kanıt, karşı kanıt ve nötr kategori listeleri. Belirsiz kategori nötrdür.
   - **Kaynaklar:** hangi veri setlerinin bağımsız sayıldığı; yalnızca "varlık doğrulandı" işareti.
   - Aynı kayıtta kanıt ve karşı kanıt birlikteyse protokoldeki birleştirme kuralı (şüpheli).
2. **Bakılabilecekler:** yalnızca toplulaştırılmış bilgiler (kategori değerlerinin sayımı, alan doluluk oranı, veri seti adları, barındırıcı alan adlarının sayımı). **Bakılamayacaklar:** yeni seed'lerle çekilecek 50'lik örnekler; tek tek kayıtların ad, web sitesi ve etiketi; kuralların örnekte kaç satırı değiştireceği. Önceki 5.4a örneklerine göre kural ayarlanmaz.
3. Kod (`tools/yerlesim_ikinci_kaynak.py`, `--sehir`, `--is-turu`) ve testler (uydurma adlar) yazılır. Örnek çekme aşaması kodda bulunur ama **çalıştırılmaz**.
4. Burada durulur. Yönetici kural dosyasını inceler ve commit eder.

## Aşama 2 — Uygulama (yönetici kural commit'inden sonra başlatır)
1. Örnekler protokoldeki seed'lerle çekilir; 1. aşama etiketi mevcut kural tablosuyla verilir; ikinci kaynak 50 satırın **tamamına** uygulanır.
2. İş türü başına raporlanır:
   - alan doluluk oranları (evrende ve örnekte);
   - 1. aşama sayıları, ikinci kaynaktan sonraki sayılar, her kaynağın değiştirdiği satır sayısı (iki yönde);
   - önceki örnekle örtüşme;
   - **"bilgi yok" kalan satır sayısı** ve bunlardan kaçının 1. aşamada şüpheli olduğu;
   - elle kontrolün sonucu değiştirip değiştiremeyeceği: "bilgi yok" satırların hepsi uygun çıksa ulaşılabilecek en yüksek uygun sayısı (40'ın altındaysa elle kontrol sonucu değiştiremez);
   - karar kuralına göre durum. Elle kontrol yapılmaz; karar kullanıcıda.
3. **Bağımsızlık sınırı:** alternatif kategoriler aynı Overture sınıflandırmasından gelir, web adresi de çoğu kez işletme adını tekrarlar; bağımsız kanıt değildirler. Raporda yazılır. Yalnızca web sitesi + marka ile (alternatif kategori olmadan) çıkan sayı bilgi amaçlı ayrıca verilir; karara girmez.

## Çıktılar
- `models/yerlesim_ikinci_kaynak_istanbul.json`, `reports/model-faz5-yeniden-degerlendirme.md` (adsız, web adresi yok).
- Git dışı: `models/yerlesim_ikinci_kaynak_ornek_istanbul.csv`, `models/yerlesim_ikinci_kaynak_etiket_istanbul.csv`, `reports/yerlesim-ikinci-kaynak-kontrol-istanbul.md`.

## Kısıtlar ve başarı ölçütü
- Aşama 2'de kural dosyası, kural tablosu, seed, tanım ve eşik değişmez (SHA-256 önce/sonra). Kuralda hata görülürse düzeltilmez, raporlanır.
- Web sitesi açılmaz, kazıma yok, OSM yok, ücretli kaynak yok, model kurulmaz, data/firma/ açılmaz, ciro/kira/bütçe/siyasi veri yok. Ajan commit yapmaz.
- Disk raporu = kod çıktısı; pytest geçer; ad taraması TEMİZ; commit'e girecek dosyalarda web adresi ve tek işletme adı yok; korunan dosyalar (6 endeks parquet, 4 profil, agirliklar.json, endeks-ilk20-ilceler-istanbul.md, 5.4a ve 5.4b çıktıları) değişmez.
