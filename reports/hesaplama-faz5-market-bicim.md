# Hesaplama raporu: faz5-market-bicim-inceleme (Kapı 5 öncesi)

## Durum

TAMAMLANDI (hesap), değerlendirici KABUL (`reports/degerlendirme-faz5-market-bicim.md`). S0 sağlaması: **TUTTU** (en büyük mutlak fark 0 (birebir aynı)). Bu rapor bulgu yazar; "hatalı" ya da "doğru" hükmü ve öneri içermez, karar kullanıcınındır. Hiçbir veri, özellik, endeks, profil veya ağırlık dosyası değiştirilmedi; senaryolar bellekte hesaplandı.

## Kısa yanıt: "rakip 0" neden çıkıyor?

**Kısa cevap:** İlk 10 hücrenin çevresinde mağaza yok değil: indirim ve süpermarket endekslerinin ilk 10 hücresinde 10 dk yürüme mesafesinde hücre başına 18 ile 52 mağaza var. Sistem bunları "rakip" saymıyor, çünkü rakip olarak yalnızca aynı biçim etiketindeki mağazalar sayılıyor ve bu mağazaların çoğu "mahalle market" etiketli.

Sistem bir hücrenin çevresindeki rakipleri sayarken yalnızca **aynı biçimdeki** mağazaları sayıyor. Mağazanın hangi biçimde olduğu ise zincir adından değil, Overture'ün mağazaya verdiği kategori etiketinden (indirim mağazası, süpermarket, bakkal/mini market) geliyor.

- Toptan hariç 9.560 mağazanın yalnızca **126** tanesi "indirim" ve **248** tanesi "süpermarket" etiketli; **9.186** tanesi "mahalle market" etiketli.
- İndirim etiketli 126 mağazanın zinciri bilinen sayısı **0**; A101, ŞOK ve BİM'den indirim etiketli olan sayısı **0**. Bu üç zincirin toptan hariç 4.510 mağazasından 4.505'i "mahalle market" etiketli (A101 2.393, ŞOK 2.039, BİM 73).
- Sonuç olarak indirim endeksinde "rakip" yalnızca 126 noktadan sayılıyor ve bunların hiçbirinin zinciri bilinmiyor; aday 18.071 hücrenin %94,7'inde 10 dk içinde indirim etiketli mağaza yok. Süpermarket için aynı oran %89,1, mahalle market için %49,8.
- İndirim ve süpermarket endekslerinin ilk 10'unda "rakip 0" oranı %100 ve %100. Aynı 20 hücrede 10 dk içindeki **bütün** mağazalar (toptan hariç) sayılınca hücre başına 18 ile 52 mağaza çıkıyor (ortanca 31,0); 0 hücrede hiç mağaza yok. Bu mağazaların çoğu "mahalle market" etiketli (638 / 658; hücre başına sayımlar toplanmıştır, aynı mağaza komşu hücrelerde birden çok kez sayılabilir).

**Bulgu:** "Rakip 0" sonucu, o hücrelerde hiç mağaza olmadığı anlamına gelmiyor; yalnızca aynı biçim etiketinde mağaza olmadığı anlamına geliyor. A101, ŞOK ve BİM'in 4.510 mağazasının 4.505 tanesi veride "mahalle market" etiketiyle duruyor. Bu tanımın doğru ya da hatalı olduğu hükmü verilmedi; seçeneklerin sıralamaya etkisi B bölümünde. Karar kullanıcınındır.

---

## Girdi

- Market noktaları: Overture 2026-11-18.0 (sütunlar: zincir, format, nokta_turu, tax_primary, lat, lon; ad sütunu okunmadı): 9.615 nokta (9.560 mağaza, 55 toptan).
- Hücreler: 40.132 H3 hücresi (çözünürlük 9); aday (aday_f5) 18.071.
- features/h3_ozellikler, features/endeks_<şehir>_market_*, models/profiller/market.json, data/islenmis/h3_<şehir>.parquet (yalnızca okundu).
- Kod (içe aktarıldı): tools/huff_aday.py (aday_huff), tools/izokron.py (yaricap_toplami, yurume_esigi_m), tools/endeks.py ve tools/endeks_calistir.py (profil, bileşen normalizasyonu, endeks, ilçe adı), tools/siralama.py (spearman, ilk_k_ortusme).

## Çıktı

- tools/market_bicim_inceleme.py, tests/test_market_bicim_inceleme.py
- models/market_bicim_inceleme_istanbul.json (özet sayılar)
- reports/hesaplama-faz5-market-bicim.md (bu rapor)

## Ne yapıldı

1. **S0 sağlaması** (senaryolardan önce): bugünkü tanım bellekte yeniden üretildi (rakip_10dk, Huff çekimi alfa 1,8, yüzdelik normalizasyon, ağırlıklı toplam, endeks, sıra) ve üç endeks dosyasıyla 45 dizide karşılaştırıldı: en büyük mutlak fark **0 (birebir aynı)** (tolerans 1e-09). Karşılaştırma tüm 40.132 hücrede (özellikler) ve 18.071 aday hücrede (endeks) yapıldı.
2. **A1-A3**: zincir x biçim çapraz tabloları, rakip = 0 oranları ve ilk 10 hücrelerdeki bütün mağaza sayımı (kodla).
3. **A4**: karar izi, tools/market_bicim_inceleme.py içindeki düz metin araması ile dosya:satır olarak bulundu (bulunamayan açıkça yazılı).
4. **B**: S1 ve S2'de yalnızca rakip ve çekim bileşenleri yeniden hesaplandı; ağırlıklar, alfa (1,8), yarıçap (615,4 m) ve yüzdelik normalizasyon aynı. Senaryolar yaya akışı, yerleşim modeli veya başka bir sonuçla karşılaştırılmadı.

## A1. Zincir x biçim çapraz tablosu

Biçim yalnızca Overture kategorisinden (taxonomy.primary) atanıyor (tools/poi_cek.py FORMAT_ESLEME). Satırlar ve sütunlar mağaza sayısıdır; toptan noktalar ayrı tabloda.

**Mağazalar (toptan hariç)**

| zincir | indirim | süpermarket | mahalle market | toplam |
|---|---|---|---|---|
| A101 | 0 | 2 | 2.393 | 2.395 |
| ŞOK | 0 | 1 | 2.039 | 2.040 |
| BİM | 0 | 2 | 73 | 75 |
| Migros | 0 | 3 | 607 | 610 |
| CarrefourSA | 0 | 3 | 329 | 332 |
| Ekomini | 0 | 0 | 183 | 183 |
| Happy Center | 0 | 2 | 95 | 97 |
| Macrocenter | 0 | 0 | 80 | 80 |
| Onur Market | 0 | 2 | 60 | 62 |
| File | 0 | 5 | 42 | 47 |
| Hakmar | 0 | 0 | 26 | 26 |
| Bizim Toptan | 0 | 1 | 1 | 2 |
| Metro | 0 | 0 | 7 | 7 |
| Kim Market | 0 | 0 | 11 | 11 |
| bilinmiyor | 126 | 227 | 3.240 | 3.593 |
| **Toplam mağaza** | **126** | **248** | **9.186** | **9.560** |
| zinciri bilinen | 0 | 21 | 5.946 | 5.967 |
| zinciri bilinmeyen | 126 | 227 | 3.240 | 3.593 |


**Toptan noktalar (rakip ve Huff dışı, K4)**

| zincir | indirim | süpermarket | mahalle market | toplam |
|---|---|---|---|---|
| Migros | 0 | 0 | 2 | 2 |
| Hakmar | 0 | 0 | 1 | 1 |
| Bizim Toptan | 0 | 12 | 3 | 15 |
| Metro | 0 | 4 | 6 | 10 |
| bilinmiyor | 2 | 0 | 25 | 27 |
| **Toplam toptan** | **2** | **16** | **37** | **55** |


**taxonomy.primary x zincir (mağazalar; ilk beş zincir öne alındı)**

| zincir | convenience_store | discount_store | grocery_store | superstore | toplam |
|---|---|---|---|---|---|
| A101 | 5 | 0 | 2.388 | 2 | 2.395 |
| ŞOK | 2 | 0 | 2.037 | 1 | 2.040 |
| BİM | 6 | 0 | 67 | 2 | 75 |
| Migros | 6 | 0 | 601 | 3 | 610 |
| CarrefourSA | 106 | 0 | 223 | 3 | 332 |
| Ekomini | 173 | 0 | 10 | 0 | 183 |
| Happy Center | 9 | 0 | 86 | 2 | 97 |
| Macrocenter | 0 | 0 | 80 | 0 | 80 |
| Onur Market | 5 | 0 | 55 | 2 | 62 |
| File | 0 | 0 | 42 | 5 | 47 |
| Hakmar | 10 | 0 | 16 | 0 | 26 |
| Bizim Toptan | 0 | 0 | 1 | 1 | 2 |
| Metro | 3 | 0 | 4 | 0 | 7 |
| Kim Market | 4 | 0 | 7 | 0 | 11 |
| bilinmiyor | 877 | 126 | 2.363 | 227 | 3.593 |
| **Toplam** | **1.206** | **126** | **7.980** | **248** | **9.560** |


**Kategori -> biçim (mağazalar)**

| taxonomy.primary | indirim | süpermarket | mahalle market |
|---|---|---|---|
| convenience_store | 0 | 0 | 1.206 |
| discount_store | 126 | 0 | 0 |
| grocery_store | 0 | 0 | 7.980 |
| superstore | 0 | 248 | 0 |

`supermarket` kategorisinin bu sürümde kaydı yoktur (satır yok); süpermarket biçimi yalnızca `superstore` ile beslenir.

## A2. Rakip = 0 oranı

Ölçü: kendi biçiminin `rakip_10dk_<biçim>` değeri (10 dk = 615,4 m, kuş uçuşu). "İlk %10" kuralı: ham skora göre azalan sıra, bağlarda hücre sırası, ilk 1.807 hücre (kesirli değer 1807,1; ileriye dönük kayıttaki kesirli kuraldan farkı: son hücre tam sayılır). Sınır skorunda bağlı hücre sayısı aşağıdaki tabloda.

| biçim | (a) aday hücrelerde | (b) kendi endeksinin ilk %10'unda | (c) kendi ilk 10'unda | sınır skorunda bağlı hücre |
|---|---|---|---|---|
| indirim | 17.112 / 18.071 (%94,7) | 1.788 / 1.807 (%98,9) | 10 / 10 (%100) | 1 |
| süpermarket | 16.099 / 18.071 (%89,1) | 1.682 / 1.807 (%93,1) | 10 / 10 (%100) | 1 |
| mahalle market | 9.005 / 18.071 (%49,8) | 113 / 1.807 (%6,3) | 1 / 10 (%10) | 1 |

- indirim: ilk 10 hücrenin rakip sayıları [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; 10. ve 11. sıra bağlı değil.
- süpermarket: ilk 10 hücrenin rakip sayıları [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]; 10. ve 11. sıra bağlı değil.
- mahalle market: ilk 10 hücrenin rakip sayıları [0, 9, 8, 9, 9, 9, 11, 4, 8, 4]; 10. ve 11. sıra bağlı değil.

## A3. İlk 10 hücrelerde 10 dk içindeki bütün mağazalar

İndirim endeksinin ve süpermarket endeksinin ilk 10'u (20 satır, 20 benzersiz hücre). Sayım: hücre merkezinden 615,4 m içindeki, **biçime bakılmaksızın bütün** mağazalar (toptan hariç); toptan ayrı sütunda. Aynı mağaza komşu hücrelerde birden çok kez sayılabilir.

| biçim | sıra | ilçe | h3 | kendi biçimi rakip | toplam mağaza | A101 | ŞOK | BİM | Migros | CarrefourSA | diğer zincir | bilinmiyor | toptan | indirim | süpermarket | mahalle market |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| indirim | 1 | Bağcılar | 891ec91114fffff | 0 | 46 | 10 | 13 | 0 | 1 | 0 | 1 | 21 | 0 | 0 | 0 | 46 |
| indirim | 2 | Bağcılar | 891ec91114bffff | 0 | 41 | 10 | 10 | 0 | 1 | 0 | 1 | 19 | 0 | 0 | 2 | 39 |
| indirim | 3 | Esenler | 891ec911187ffff | 0 | 18 | 9 | 4 | 0 | 0 | 0 | 2 | 3 | 0 | 0 | 0 | 18 |
| indirim | 4 | Bağcılar | 891ec9113b3ffff | 0 | 52 | 13 | 12 | 0 | 2 | 0 | 2 | 23 | 0 | 0 | 1 | 51 |
| indirim | 5 | Esenler | 891ec911183ffff | 0 | 25 | 10 | 4 | 0 | 0 | 0 | 3 | 8 | 0 | 0 | 0 | 25 |
| indirim | 6 | Zeytinburnu | 891ec911a2bffff | 0 | 31 | 4 | 6 | 0 | 0 | 0 | 0 | 21 | 1 | 0 | 1 | 30 |
| indirim | 7 | Esenyurt | 891ec9c5e2fffff | 0 | 39 | 12 | 5 | 0 | 1 | 0 | 2 | 19 | 0 | 0 | 0 | 39 |
| indirim | 8 | Esenler | 891ec9111abffff | 0 | 35 | 11 | 11 | 1 | 0 | 0 | 0 | 12 | 0 | 0 | 1 | 34 |
| indirim | 9 | Zeytinburnu | 891ec911a23ffff | 0 | 31 | 2 | 7 | 0 | 1 | 0 | 0 | 21 | 1 | 0 | 1 | 30 |
| indirim | 10 | Bağcılar | 891ec9113b7ffff | 0 | 42 | 12 | 8 | 0 | 1 | 0 | 0 | 21 | 1 | 0 | 0 | 42 |
| supermarket | 1 | Kağıthane | 891ec910c2fffff | 0 | 25 | 9 | 6 | 1 | 1 | 0 | 0 | 8 | 0 | 1 | 0 | 24 |
| supermarket | 2 | Esenler | 891ec911e97ffff | 0 | 38 | 11 | 8 | 0 | 0 | 0 | 1 | 18 | 0 | 2 | 0 | 36 |
| supermarket | 3 | Kağıthane | 891ec910d5bffff | 0 | 25 | 7 | 6 | 1 | 2 | 1 | 0 | 8 | 0 | 1 | 0 | 24 |
| supermarket | 4 | Kağıthane | 891ec910cafffff | 0 | 23 | 7 | 6 | 0 | 1 | 2 | 1 | 6 | 0 | 1 | 0 | 22 |
| supermarket | 5 | Esenler | 891ec911c4bffff | 0 | 27 | 7 | 5 | 0 | 0 | 1 | 0 | 14 | 0 | 2 | 0 | 25 |
| supermarket | 6 | Kağıthane | 891ec910c2bffff | 0 | 25 | 7 | 4 | 1 | 1 | 0 | 0 | 12 | 0 | 1 | 0 | 24 |
| supermarket | 7 | Esenler | 891ec911c5bffff | 0 | 29 | 9 | 6 | 0 | 0 | 0 | 1 | 13 | 0 | 1 | 0 | 28 |
| supermarket | 8 | Kağıthane | 891ec910dcbffff | 0 | 31 | 11 | 9 | 0 | 1 | 0 | 1 | 9 | 0 | 2 | 0 | 29 |
| supermarket | 9 | Bahçelievler | 891ec91ad07ffff | 0 | 25 | 4 | 5 | 0 | 3 | 0 | 3 | 10 | 0 | 1 | 0 | 24 |
| supermarket | 10 | Esenler | 891ec911e93ffff | 0 | 50 | 13 | 14 | 0 | 0 | 0 | 0 | 23 | 1 | 2 | 0 | 48 |

**Özet**

- Hücre başına toplam mağaza: en az 18, en çok 52, ortanca 31,0; mağazasız hücre sayısı 0. İndirim ilk 10: 18-52; süpermarket ilk 10: 23-50.

| zincir grubu | indirim ilk 10 (toplam sayım) | süpermarket ilk 10 (toplam sayım) | 20 hücre |
|---|---|---|---|
| A101 | 93 | 85 | 178 |
| ŞOK | 80 | 69 | 149 |
| BİM | 1 | 3 | 4 |
| Migros | 7 | 9 | 16 |
| CarrefourSA | 0 | 4 | 4 |
| diğer zincir | 11 | 7 | 18 |
| bilinmiyor | 168 | 121 | 289 |
| **toplam** | 360 | 298 | 658 |

| biçim etiketi | indirim ilk 10 | süpermarket ilk 10 | 20 hücre |
|---|---|---|---|
| indirim | 0 | 14 | 14 |
| süpermarket | 6 | 0 | 6 |
| mahalle market | 354 | 284 | 638 |

- Kendi biçimindeki rakip toplamı: indirim ilk 10 = 0, süpermarket ilk 10 = 0; yani sistemin gördüğü "rakip" bu toplamdır. Toptan noktalar 20 hücrede toplam 4 kez sayıldı (rakip dışı).

## A4. Karar izi

Aşağıdaki satırlar düz metin araması ile dosyalarda bulundu (dosya:satır). "Bulunamadı" yazanlar yazılı kayıt bulunamadı demektir.

| dosya:satır | içerik / anlamı |
|---|---|
| `tools/poi_cek.py:5` | Kod başlığı: biçim yalnızca taxonomy.primary'den, zincirden biçim çıkarılmaz |
| `tools/poi_cek.py:35` | Biçim eşlemesi: discount_store -> indirim; convenience_store, grocery_store -> mahalle market; superstore, supermarket -> süpermarket |
| `tools/poi_cek.py:246` | Biçimin atandığı işlev (yalnızca kategori) |
| `tasks/faz1-araclar.md:37` | Faz 1 görev tanımı (model-ajani, kullanıcı isteği; satır 3): 'Zincir adından format ÇIKARMA' kuralı burada |
| `tasks/faz1-araclar-degisiklik1.md:13` | Kullanıcının yazılı kararı (2026-11-28, dosya başlığı): biçim yalnızca kategoriden, 'seçenek a' |
| `tasks/faz1-araclar-degisiklik1.md:14` | Aynı karar listesi: superstore süpermarket olur |
| `reports/degerlendirme-kapi1.md:38` | Kapı 1 kontrol maddesi 3: zincir ve biçim sütunlarının varlığı ve 'bilinmiyor' oranı denetlendi |
| `tasks/faz2-kararlar.md:3` | Faz 2 kararlarının onayı (kullanıcı, 2026-11-29) |
| `tasks/faz2-kararlar.md:14` | K5: üç biçim ayrı; her biçim yalnızca kendi biçimindeki rakiplerle; kullanıcı: 'üç format da kalsın' |
| `tasks/faz2-huff-izokron.md:14` | Huff görevi: rakip yalnızca aynı biçimdeki mağazalar |
| `tasks/faz2-ozellikler.md:17` | Rakip sütunu tanımı: o biçimdeki market noktası sayısı, toptan hariç (K4) |
| `models/profiller/market.json:83` | Faz 5 market profili (onay 2026-12-08, onaylayan kullanıcı): biçim eşlemesi koda atıf |
| `models/profiller/market.json:4` | Market profilinin onay tarihi (2026-12-08) |
| `models/profiller/market.json:5` | Market profilini onaylayan: kullanıcı |
| `reports/model-araclar.md:1340` | Faz 1 raporunda zincir x biçim tablosunun yorumu (eski sayılarla; A101'in indirimde 0 olduğu tabloda görünür, cümle olarak yazılı değil) |
| `reports/rapor-taslak.md:181` | Rapor taslağı sınırlılığı: indirimde %94,9, süpermarkette %89,4 hücrede aynı biçimde rakip yok (Faz 2 aday kümesi 19.405 hücre; bu raporda aday_f5 18.071); nedeni (zincirlerin başka biçimde olması) yazılı değil |
| `reports/veri-faz5-sakarya-poi.md:57` | Sakarya: biçimin kategoriye dayandığı, gerçek mağaza biçiminin doğrulanmadığı yazılı (zinciri bilinmeyenler için) |
| `tasks/kararlar-faz5.md:115` | Kapı 5 bu inceleme için bekletiliyor (kullanıcı, 2026-12-16) |

- Kapı onayları (git, kullanıcı onayıyla): Kapı 1 `a6b484a 2026-11-29 Faz 1 (Veri): Kapı 1 kullanıcı onayıyla geçildi`; Kapı 2 `7cb0458 2026-11-29 Faz 2 (Skorlama): Kapı 2 kullanıcı onayıyla geçildi`. Kapı 3-4 commit'leri de aynı biçimde "kullanıcı onayıyla geçildi" mesajlıdır.
- Biçim tanımı: kod `tools/poi_cek.py` (FORMAT_ESLEME, format_etiketi); kural Faz 1 görevinde (`tasks/faz1-araclar.md`) ve kullanıcının yazılı kararında (`tasks/faz1-araclar-degisiklik1.md`, 2026-11-28, "seçenek a": yalnızca kategori) bulunuyor. Üç biçimin ayrı endeks olması Faz 2 kararında (K5, kullanıcı 2026-11-29: "üç format da kalsın"); market profili 2026-12-08'de kullanıcı tarafından onaylanmış ve biçim eşlemesine koda atıfla yer veriyor.
- **"A101, ŞOK, BİM mahalle markete düşüyor" sonucunun kullanıcıya açıkça yazılması:** tasks/ ve reports/ altında aynı satırda bu üç zincirden biri ve "mahalle market" geçen 5 satır bulundu (`tasks/faz1-h3-arac.md:30`, `reports/degerlendirme-faz1-h3-arac.md:122`, `reports/degerlendirme-kapi1.md:132`, `reports/model-araclar.md:93`, `reports/model-araclar.md:1340`). Bu satırlar elle okundu: `tasks/faz1-h3-arac.md:30` ve `reports/degerlendirme-faz1-h3-arac.md:122` yalnızca ad-sadeleştirme (slug) testidir; `reports/degerlendirme-kapi1.md:132` Kapı 1 denetiminde yalnızca biçim sayımlarını (mahalle market 9.228 / süpermarket 264 / indirim 131) yazar; `reports/model-araclar.md:93` biçim sayımlarını, `:1340` ise "çapraz tablodan zincir-biçim bağı çıkmaz" yorumunu içerir. Hiçbirinde "A101, ŞOK ve BİM mahalle market etiketine düşüyor" ya da "indirim biçiminde bu zincirler yok" ifadesi bulunmadı. **Yazılı kayıt bulunamadı.** Not: Faz 1 raporunda zincir x biçim çapraz tablosu sayılarla yer alıyor (A101'in indirim sütunu 0), yani veri raporda görünür durumdaydı; sonucun yorum olarak yazılması ve kullanıcıya iletilmesi ise bu dosyalarda yok. Konuşma kayıtları bu incelemenin kapsamı dışındadır.

## B. Seçeneklerin etkisi (hiçbir dosyaya uygulanmaz)

Senaryolar sonuçtan önce `tasks/faz5-market-bicim-inceleme.md` içinde sabitlendi.

- **S0:** bugünkü tanım (S0 sağlaması yukarıda).
- **S1, zincire göre biçim:** BİM, A101, ŞOK -> indirim; Migros, Macrocenter, CarrefourSA -> süpermarket; geri kalanlar bugünkü kategori kuralında. Bu eşleme senaryo varsayımıdır (aynı zincirin küçük ve büyük mağazaları ayrılmaz).
- **S2, bütün marketler rakip:** üç biçimde de rakip sayısı ve Huff çekimi bütün mağazalarla (toptan hariç) hesaplanır.

S1'de zincir eşlemesiyle biçimi değişen mağaza sayısı: 5.526. Biçim başına mağaza sayısı (bugün -> S1 -> S2): indirim 126 -> 4.636 -> 9.560; süpermarket 248 -> 1.259 -> 9.560; mahalle market 9.186 -> 3.665 -> 9.560.

| senaryo | biçim | mağaza | rakip=0 aday | rakip=0 yeni ilk %10 | Spearman (S0'a göre) | ilk 10 ortak | ilk 20 ortak | ilk %10 ortak |
|---|---|---|---|---|---|---|---|---|
| S0 | indirim | 126 | %94,7 | %98,9 | 1,000 | 10/10 | 20/20 | 1,000 |
| S0 | süpermarket | 248 | %89,1 | %93,1 | 1,000 | 10/10 | 20/20 | 1,000 |
| S0 | mahalle market | 9.186 | %49,8 | %6,3 | 1,000 | 10/10 | 20/20 | 1,000 |
| S1 | indirim | 4.636 | %57,3 | %16,9 | 0,957 | 0/10 | 0/20 | 0,512 |
| S1 | süpermarket | 1.259 | %71,2 | %55,7 | 0,972 | 3/10 | 5/20 | 0,532 |
| S1 | mahalle market | 3.665 | %59,5 | %16,4 | 0,981 | 0/10 | 4/20 | 0,755 |
| S2 | indirim | 9.560 | %49,6 | %6,2 | 0,957 | 0/10 | 0/20 | 0,558 |
| S2 | süpermarket | 9.560 | %49,6 | %6,2 | 0,956 | 0/10 | 0/20 | 0,529 |
| S2 | mahalle market | 9.560 | %49,6 | %6,2 | 1,000 | 7/10 | 15/20 | 0,972 |

**Yeni ilk 10'un ilçe dağılımı ve S0 ilk 10'un yeni sıraları**

| senaryo | biçim | yeni ilk 10 ilçeleri | S0 ilk 10'un yeni sıraları (S0 sırasıyla) | yeni ilk 10'un rakip sayıları |
|---|---|---|---|---|
| S0 | indirim | Bağcılar 4; Esenler 3; Zeytinburnu 2; Esenyurt 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| S0 | süpermarket | Kağıthane 5; Esenler 4; Bahçelievler 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| S0 | mahalle market | Güngören 6; Bağcılar 2; Bayrampaşa 1; Esenyurt 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 | 0, 9, 8, 9, 9, 9, 11, 4, 8, 4 |
| S1 | indirim | Zeytinburnu 4; Bahçelievler 2; Bakırköy 1; Bağcılar 1; Fatih 1; Güngören 1 | 1832, 1637, 643, 1073, 280, 190, 1350, 618, 90, 1400 | 0, 0, 0, 0, 0, 0, 0, 0, 1, 0 |
| S1 | süpermarket | Esenler 10 | 636, 1, 1413, 1418, 249, 688, 2, 542, 1367, 3 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| S1 | mahalle market | Bahçelievler 3; Bağcılar 1; Eyüpsultan 1; Güngören 1; Kağıthane 1; Sultanbeyli 1; Zeytinburnu 1; Çekmeköy 1 | 22, 31, 38, 19, 20, 11, 57, 313, 26, 307 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| S2 | indirim | Güngören 7; Bağcılar 1; Esenyurt 1; Zeytinburnu 1 | 1590, 1057, 201, 1461, 186, 825, 2640, 253, 125, 1229 | 0, 10, 9, 11, 7, 11, 11, 10, 13, 10 |
| S2 | süpermarket | Güngören 7; Bağcılar 1; Esenyurt 1; Zeytinburnu 1 | 1254, 150, 711, 339, 116, 167, 139, 294, 37, 324 | 0, 10, 9, 11, 7, 11, 11, 10, 13, 10 |
| S2 | mahalle market | Güngören 7; Bağcılar 1; Esenyurt 1; Zeytinburnu 1 | 1, 2, 3, 4, 6, 8, 9, 26, 19, 31 | 0, 10, 9, 11, 7, 11, 11, 10, 13, 10 |

- **S2'de üç biçimin endeksi aynıdır:** rakip ve çekim sütunları üç biçimde aynı mağaza kümesinden hesaplandığı, diğer bileşenler de ortak olduğu için ham skor dizileri birebir aynı çıktı. S0'a göre farkları yalnızca S0'ın üç ayrı olmasından gelir.
- Karşılaştırma yalnızca S0 ile yapıldı; yaya akışı, yerleşim modeli veya uzman sonucu ile karşılaştırma yapılmadı ve bir tanım seçilmedi.

### Etkilenen donmuş işler (hesap yok)

- İleriye dönük kayıt (models/ileriye_kayit_istanbul.json, 14 dosya): Kayıt, endeks dosyalarının ve poi_cek.py'nin (FORMAT_ESLEME) SHA-256 değerlerini ve ilk %10 sınırlarını dondurdu; tanım değişirse üç market endeksi ve sınırları farklı olur.
- 5.4 etiketleri (yerleşim pozitif/negatif etiket dosyaları): Pozitif küme market kategorilerinden kurulur; biçim ayrımı kullanılmaz, ancak market endeksiyle karşılaştırmalar (Spearman, ilk %10 Jaccard) endeks değişirse yeniden hesaplanırdı.
- Yaya akışı testi (geriye test A/B): Üç market endeksi ayrı ayrı sınandı; endeks tanımı değişirse üç satır da yeniden üretilirdi.
- Kapı 5 paketi (ilk 10 ve ayrışma haritaları, ön değerlendirme): Haritalar ve ilk 10 tabloları üç market endeksinden üretildi.
- Faz 2-4 raporu (rapor taslağı, uzman paketleri, Kapı 2-4 belgeleri): Üç biçimin skorları, Huff çekimi ve 'rakip bileşeni seyrek' sınırlılığı biçim tanımına dayanıyor.

## Doğrulama

- **S0 sağlaması:** tuttu; en büyük mutlak fark 0 (birebir aynı); karşılaştırılan dizi sayısı 45 (rakip, çekim, bileşen ham/yüzdelik değerleri, ham skor, endeks, sıra; üç biçim).
- **Olasılıklar toplamı 1:** Huff olasılık satır toplamının 1'den en büyük sapması 8.9e-16 (S0, S1, S2'nin bütün Huff çalıştırmaları; talep hücresi başına).
- **Negatif değer:** 0; **NaN:** 0 (rakip, çekim, ham skor, endeks; bütün senaryolar).
- **Hücre sayısı:** özellik tabloları 40.132 hücre, endeks tabloları 18.071 aday hücre; girdiyle aynı: evet.
- **Birimler:** metre (10 dk = 615,4 m; 80 m/dk, dolaşım 1,3); Huff d_max 1.500 m, d_min 50 m (metre); endeks 0-100 aralığında (S0 0,00-100,00, S1 0,00-100,00, S2 0,00-100,00).
- **Mağaza toplamları:** S0 ve S1'de her mağaza tek biçimde (9.560 mağaza; toptan 55 hariç): S0 tutarlı, S1 tutarlı.
- **Testler (tam pytest):** 772 passed (761 önceki + 11 yeni test; tam pytest, 2 dk 49 sn)
- **Ad taraması (tools/ad_taramasi.py):** TEMİZ (bulgu yok); taranan tekil ad 424
- **Korunan dosyalar (tools/ileriye_kayit.py --dogrula):** DOĞRULAMA: TAMAM (14 dosya, kayıt commit 9a8c938)

## Bilinmeyenler

- Kategori etiketinin (grocery_store, convenience_store, discount_store, superstore) gerçek mağaza biçimini ne kadar yansıttığı doğrulanmadı; zinciri bilinmeyen kayıtların biçimi yalnızca kategoriye dayanıyor.
- S1 zincir eşlemesi bir senaryo varsayımıdır: aynı zincirin küçük ve büyük mağazaları ayrılmadı (örneğin CarrefourSA mini ve hiper, Migros jet ve büyük mağaza aynı biçimde sayıldı).
- Zinciri bilinmeyen market oranı yüksek (A1 tablosunda); bilinmeyen mağazaların bir kısmı A101, ŞOK veya BİM olabilir ve S1'de "bilinmiyor" olarak kategorisinde kaldı.
- Overture kapsamı: eksik ya da kapanmış mağazalar ayırt edilemiyor; ciro, satış veya yaya sayısı bilgisi yoktur.
- Yürüme eşiği (80 m/dk, dolaşım 1,3), Huff alfa (1,8), d_max, d_min ve çekicilik (1,0) **kalibre edilmedi**; kuş uçuşu mesafe köprü, Boğaz, demiryolu ve eğimi dikkate almaz.
- Sıralama iddialarının sıralama aralığı bu raporun konusu değildir; senaryo karşılaştırmaları yalnızca ham skor sırasındandır (ağırlık oynatma yapılmadı). Endeks bileşen ağırlıkları kalibre edilmedi.
- "Kullanıcıya açıkça yazılmış mı" sorusu yalnızca depodaki dosyalardan yanıtlandı; konuşma kayıtlarına bakılmadı.
- Bu rapordaki tüm sayılar tools/market_bicim_inceleme.py çıktısındandır; tools/ içindeki test edilmiş fonksiyonlar kullanıldı.

## Değerlendirici notları (elle eklendi, 2026-12-16; araç üretmez)

Sayılar değerlendiricinin kendi hesabıdır (`reports/degerlendirme-faz5-market-bicim.md`).

- **BİM veride çok az:** toptan hariç 75 kayıt. Zinciri bilinmeyenlerde adında BİM geçen kayıt da yalnızca 12. Kapsam eksiği gibi görünüyor; S1 ve S2 bunu kapatmaz.
- **Çift kayıt olabilir, ayıklanmadı.** 50 m içindeki kayıtlar tek sayılınca 20 hücrede hücre başına 15-43, yalnızca zinciri bilinenler sayılınca 10-29 mağaza kalıyor; bulgu değişmiyor.
- **S1 süpermarket ilk 10'unda da rakip 0'dır,** oysa çevrelerinde 18-50 mağaza vardır. "Rakip 0" görüntüsünün ikinci nedeni endeksin yapısıdır: aynı biçimde rakibi olmayan hücreyi öne alır.
