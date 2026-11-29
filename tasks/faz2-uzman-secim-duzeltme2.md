# Düzeltme 2: faz2-uzman-secim — eşleştirmeli seçim (kullanıcı kararı 2, 2026-11-29)

Sorumlu: model-ajani. Denetim: degerlendirici (düzeltme 1 + 2 birlikte, tek denetim).
Kaynak: Düzeltme 1 sonuçları (reports/model-uzman-paketi.md, models/uzman-sizinti.json): 2 km ile en yakın komşu AUC 0,897 / 0,927 / 0,783; nüfus AUC 0,95–1,00 → uzman yalnızca nüfusa ve yerleşime bakarak katmanı ayırabilir; uzman uyumu yapay yükselir.
Amaç: uzman testi "model nüfus dışında doğru bir şey yakalıyor mu?" sorusunu sınasın.

## Kural (her format için ayrı)
1. **Yüksek (15):** DEĞİŞMEZ — aday evrende sıra sırasıyla açgözlü, ≥ 2 km, ilk 15 (Düzeltme 1'deki küme).
2. **Nüfus bandı B:** aday hücreler içinde nufus_10dk, yüksek katmanın nufus_10dk dağılımının p10 ile p90 değerleri arasında olanlar (yüksek katmanın kendi hücreleri hariç). B'nin hücre sayısını raporla.
3. **Orta (5):** B içinde, B'ye göre skor yüzdeliği 0,45–0,55 olanlardan.
4. **Düşük (5):** B içinde, B'ye göre skor yüzdeliği en düşük %10 olanlardan.
5. **Yerleşim eşleştirmesi:** her orta/düşük adayı için (a) seçilmiş tüm konumlara ≥ 2 km, (b) seçilmiş en az bir konuma ≤ 6 km (yüksek katmanın bölgelerine serpiştirme). Seçim sırası: orta → düşük; adaylar rastgele sırayla denenir.
6. **Seed araması (belgeli, deterministik):** seed = 20261129 + j, j = 0 … 19. Her j için seçimi yap; ölç: (i) "en yakın seçili komşu mesafesi küçükse yüksek" AUC'si, (ii) nufus_10dk ile yüksek-vs-diğer AUC'si (|AUC − 0,5| + 0,5 biçiminde yön bağımsız). Her iki AUC < 0,70 olan İLK j'yi kullan. Hiçbir j tutmazsa max(AUC_i, AUC_ii) en küçük olan j'yi kullan ve "hedef tutmadı" diye raporla. Tüm 20 j'nin sonuç tablosu rapora.
7. Uygulanamazsa (B'de yeterli aday yok, 6 km şartı sağlanamıyor) dur ve nedenini sayıyla raporla; kuralı kendin gevşetme.
8. Harf ataması: önceki kural (seed 20261129 + k, |ρ| < 0,10 olan ilk k) — yeni seçime göre.

## Raporlanacaklar (reports/model-uzman-paketi.md başına "Düzeltme 2"; komut + gerçek çıktı)
- Format başına: B tanımı ve boyutu; kullanılan j; iki AUC; katman bazında en yakın komşu ortancası ve nufus_10dk ortancası; orta/düşük konumların aday evren sırası aralığı ve B içi yüzdelikleri.
- Düzeltme 1 → Düzeltme 2 karşılaştırma tablosu (AUC'ler).
- Not: "düşük" katman B'ye göre düşüktür; şehirdeki en kötü konumlar değildir.
- models/uzman-sizinti.json güncelle.

## Yeniden üretilecekler
models/uzman-secim.json, models/uzman-anahtar.json (anahtara B içi yüzdelik ve kullanılan j), reports/uzman-anahtar.md, reports/uzman-paketi/<format>/uzman-paketi.md ve uzman-formu-1..5.csv (format satırı korunur), tools/uzman*.py, tests/test_uzman.py (bant, yerleşim eşleştirmesi ve seed araması için test). Metin sızıntı kontrolü yeniden.

## Sınırlar
- Skor dosyalarına dokunma. Harita ve zip YOK. Paketi dışarı gönderme. Semt adı uydurma. Gerçek pytest.

## Revizyon (yönetici, 2026-11-29; kullanıcının teknik yetki devriyle)
Düzeltme 2 ilk uygulaması (reports/model-uzman-paketi.md "Düzeltme 2"): supermarket uygulanamadı (B = 553; ≥ 2 km ile orta en çok 3, düşük en çok 2 seçilebildi); indirim j = 2'de en yakın komşu AUC'si 0,287 (ters yönde sızıntı; yön bağımsız 0,713).
1. **İki AUC da YÖN BAĞIMSIZ:** AUC* = |AUC − 0,5| + 0,5. Hedef: her iki AUC* < 0,70. (Görev dosyasındaki tek yönlü ölçüm yöneticinin tanım hatasıydı.)
2. **Gevşetme merdiveni** (2 km alt sınırı DEĞİŞMEZ): her format için sırayla dene, hedefi (iki AUC* < 0,70) j = 0…19 içinde tutturan İLK adımı kullan:
   - Adım 0: B = yüksek katman nufus_10dk p10–p90; ≤ 6 km
   - Adım 1: B = p5–p95; ≤ 6 km
   - Adım 2: B = p5–p95; ≤ 10 km
   Her adım ve j için uygulanabilirlik ve iki AUC* tablosu rapora. Hiçbir adım tutmazsa dur ve raporla (yeni gevşetme yapma).
3. Format başına kullanılan adım ve j raporda ve anahtarda yazılı olsun; formatlar arası farklı adım kullanılması kabul (belgelenmesi şartıyla).
4. Sonra paket dosyalarını yeniden üret (üç format), harf ataması önceki kural, metin sızıntı kontrolü, gerçek pytest.

## Revizyon 2 (yönetici, 2026-11-29; kullanıcının teknik yetki devriyle)
Revizyon sonucu: indirim Adım 0 j = 6 (AUC* 0,660 / 0,667) ve mahalle_market Adım 0 j = 2 (AUC* 0,570 / 0,613) hedefi tuttu; supermarket Adım 0–2'de 0/60 (havuz küçük).
1. indirim ve mahalle_market: bu sonuçlarla paket dosyalarını ÜRET (seçim, harf ataması önceki kural, anahtar, formlar, metin sızıntı kontrolü).
2. supermarket — SON adım (Adım 3): B = p5–p95; ≤ 10 km; orta/düşük konumların YÜKSEK katmana uzaklığı ≥ 2 km, orta/düşük konumların KENDİ ARALARINDA ≥ 1 km; j = 0…19; hedef iki AUC* < 0,70.
   - Tutarsa: supermarket paketini Adım 3 ile üret.
   - Tutmazsa: supermarket paketini Düzeltme 1 (2 km) seçimiyle bırak; reports/uzman-anahtar.md ve reports/model-uzman-paketi.md'ye "supermarket paketinde konumsal ve nüfus sızıntısı var (AUC* değerleri …); bu paketten elde edilecek uzman uyumu yapay yüksek olabilir" uyarısı yaz. Uyarı PAKETE YAZILMAZ.
   - Yeni gevşetme yapma.
3. Format başına kullanılan adım/j ve AUC* değerleri anahtarda ve raporda.

- Kullanıcı onayı (2026-11-29): supermarket Adım 3 de tutmazsa "Düzeltme 1 ile devam" (uyarı anahtar ve raporda; pakette değil).
- Kullanıcı kararı GÜNCELLEME (2026-11-29, Adım 3 sonuçlarını gördükten sonra): supermarket paketi Adım 3, j = 18 seçimiyle (AUC* 0,707 / 0,713; hedefi kıl payı tutmuyor) üretilir; Düzeltme 1 seçimi BIRAKILIR. Anahtar ve raporda "hedef (< 0,70) kıl payı tutmadı" notu; pakette değil.
