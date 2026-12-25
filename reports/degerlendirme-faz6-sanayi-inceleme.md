Karar: KABUL

# Tur 2 (2026-12-25): Sakarya market ilk iki bölge sanayi incelemesi

Denetlenen: `reports/model-faz6-sanayi-inceleme.md` ("Düzeltme 1" sonrası). Bu bir inceleme görevidir; Kapı 6 geçmiş sayılmaz. Tur 1 metni (RED) aşağıda değişmeden duruyor.

**Kısaca:** Altı RED maddesi giderildi. Ajanın aralıkları uygulama kuralına uyuyor; Tur 1'de yazdığım aralıklar farklı bir seed ile üretilmişti ve uygulama kuralına göre doğru değildi.

Kanıt: `gecici/degerlendirme-sanayi/sina3.py` ve `sina4.py`. Nüfus, çekim, rakip, sıra ve aralık kendi kodumla hesaplandı. `tools/skor.py` içinden yalnızca ağırlıklı toplam işlevi, son bit karşılaştırması için ayrıca çağrıldı. Test takımı talimat gereği çalıştırılmadı.

## 1. RED maddeleri

| madde | durum | kanıt |
|---|---|---|
| 1. Yakındaki yerleşim hükmü | Giderildi | Hüküm kaldırılmış; iç ve dış nüfus sınaması yazılmış. Kendi hesabım aynı: iç nüfus 0 ise 19 (11-21) ve 24 (17-30), dış nüfus 0 ise 3 (3-3) ve 4 (4-4). Dış nüfusun gerçek yerleşim olup olmadığının bilinmediği yazılı |
| 2. "En güçlü açıklama" | Giderildi | "İlk iki sırayı açıklayabilecek aday; neden kanıtlanmadı, üst sıralarda kalmayı tek başına açıklamıyor" |
| 3. Tek market senaryosu | Giderildi | Üç sürüm ayrı ve aralıklı; özette çekimin de değiştiği sürüm kullanılmış |
| 4. Senaryo aralıkları | Giderildi | 2.1'deki bütün "çıkar" ve "nötrle" sıraları ve aralıkları kendi hesabımla aynı |
| 5. Seçenek A cümlesi | Giderildi | Nüfus tahminini ve kayıtlı market görünmemesini birlikte anıyor; ikisi de temkinli |
| 6. Özet 1 | Giderildi | "Üst %11'inde"; en düşük yüzdelik 89,9 |

Yeni hükümler sayılardan çıkıyor. "Kanıtlandı" yalnızca hesabın yapısı için kullanılmış. Nüfusun yanlış yazıldığı "tahmin", dış nüfusun gerçek yerleşim olup olmadığı "bilinmiyor" diye geçiyor. Zorunlu olmayan üç not da uygulanmış.

## 2. Aralık farkının nedeni

**Neden seed.** Uygulama kuralı 1.000 deneme, seed 20261208 ve 0,8-1,2'dir. Tur 1'de deneme sayısı ve ağırlık aralığı aynıydı, ama seed olarak 7 kullandım ve bunu yazmadım. Aynı kodda yalnızca seed değişince iki sonuç da çıkıyor:

| senaryo | seed 7 (Tur 1) | seed 20261208 (uygulama kuralı) | ajan |
|---|---|---|---|
| iç nüfus 0, 2. bölge | 24 (17-28) | 24 (17-30) | 24 (17-30) |
| yalnızca rakip | 63 (46-90) / 97 (72-128) | 63 (45-85) / 97 (72-123) | aynı |
| market merkezde, yalnızca iki bölge yeniden | 78 (62-110) / 120 (100-154) | 78 (61-104) / 121 (99-151) | aynı |
| market merkezde, bütün şehir yeniden | 77 (60-107) / 117 (98-151) | 77 (59-102) / 117 (97-147) | aynı |

- **Doğru olan ajanın aralıklarıdır.** Tur 1 madde 1 ve 3'teki aralıklarımın yerine bunlar geçer. Tur 1'in hükümleri değişmiyor.
- **77/117 ile 78/120-121 farkı senaryo tanımından:** Tur 1'de yalnızca iki bölgenin hücrelerini yeniden hesaplamıştım. Ajan ikisini de veriyor; bütün şehri yeniden hesaplayan sürüm daha tutarlı.
- **120 ile 121 farkı yuvarlamadan:** hücre ham skorunu 13 ondalığa yuvarlayınca 2. bölge bir komşusuyla tam eşitleniyor (120). Uygulamanın yuvarlamasız toplamıyla komşu 0,0003 puan önde (121). Uygulama kuralına göre doğrusu 121.
- **Yalnızca rakip senaryosunda üst uç 85 ya da 86:** yüzdelik bütün şehirde yeniden hesaplanırsa 85 (ajanın yöntemi), kayıtlı yüzdelik kullanılırsa 86.
- Eşitlik kuralı ve aralığın tam sayıya yuvarlanması sonucu değiştirmiyor.
- On başka seed ile üç senaryoda uçlar birkaç sıra oynuyor (ör. 45-84 ile 45-88). Aralık uçları birkaç sıra yaklaşık okunmalı.

## 3. Market noktaları

| dosya | mağaza | kayıtlı rakip sayısından farklı aday hücre (22.849 içinde) |
|---|---|---|
| Kırpılmış (ajanın yeni girdisi, uygulamanın kullandığı) | 929 | 0 |
| Kırpılmamış (ajanın ilk sürümü ve benim Tur 1 betiğim) | 1.155 | 6 |

Kırpılmış dosyaya geçiş doğru. İki bölgenin sonuçları iki dosyayla da aynı; yani bu, aralık farkının nedeni değil.

## 4. Seçenekler, özet ve kurallar

- Üç seçenek var; onay, dondurulmuş kayıt ve risk sütunları doğru ve dengeli. B'nin başarı eşiğinin onaysız geçerli olmadığı yazılı.
- Özet 8 satır, düz Türkçe. Özetteki, 2.1'deki ve 2.2'deki bütün sıraların yanında aralık var.
- Döküm tabloları yeniden karşılaştırıldı: ilk 10 tablosunun 10 satırı ve 14 hücre satırı uyuyor.
- Uydu gözlemi "Claude'un vekil kontrolü, insan kontrolü değil" diye yazılı. OSM kullanılmamış ve önerilmemiş. Ciro tahmini ve siyasi veri yok.
- `data/`, `features/`, `models/`, `config/` içinde bugün değişen dosya yok; endeks ve profil SHA-256 değerleri Tur 1'dekiyle aynı. Kullanım kaydı boş. `app/`, `tests/`, `tools/` değişiklikleri kapsam dışı, denetlenmedi.

## Zorunlu olmayan notlar

1. Seçenek A'nın market cümlesi yalnızca market için geçerli. A seçilirse cümlenin Sakarya'nın diğer iş türlerinde nasıl görüneceği metin onayında belirlenmeli.
2. Rapordaki "Farkın nedeni incelenmedi" cümlesi artık güncellenebilir: neden seed.

## Tamamlanmayan

Oturum kapanınca `sina3.py` son üç isteğe bağlı işte (20.000 denemeli karşılaştırma) kesildi ve yeniden çalıştırılmadı. Karar için gereken bütün işler `cikti3.txt` içinde tam.

## Geçici dosyalar

`gecici/degerlendirme-sanayi/` içine eklenenler: sina3.py, cikti3.txt, sina4.py, tur1.md, tur2.md (git dışı).

## Kullanıcıya bakılacaklar

1. İki bölgenin yaklaşık 1,5 km çevresinde gerçek yerleşim var mı? Çekimin yarıdan fazlası oradan geliyor.
2. Bu iki yerin yakınında bildiğiniz bir market var mı? Veride 10 dakikalık yürüme çevresinde kayıt yok.
3. Seçenek A, B ya da C kararı; A seçilirse ekran cümlesinin onayı.

---

# Tur 1 metni (değişmedi)

Karar: RED

# Değerlendirme: Sakarya market ilk iki bölge sanayi incelemesi

Tarih: 2026-12-25. Denetlenen: `reports/model-faz6-sanayi-inceleme.md`. Görev: `tasks/faz6-sanayi-alani-inceleme.md`. Kapı maddesi değil, inceleme görevi; Kapı 6 geçmiş sayılmaz.

**Kısaca:** Raporun sayıları doğru. RED nedeni sayılar değil, iki ifade: "yakındaki yerleşim ana neden değil" hükmü veriden çıkmıyor ve "tek market kaydı olsaydı 63. ve 97." cümlesi özette koşulsuz ve aralıksız duruyor.

Kanıt: kendi betiklerim `gecici/degerlendirme-sanayi/sina.py` ve `sina2.py`; ajanın betikleri ve `tools/` çağrılmadı. Huff, mesafe, piksel toplama ve sıralama yeniden yazıldı. Test takımı talimat gereği çalıştırılmadı.

## Düzeltilecek maddeler

1. **"Yakındaki yerleşim: katkısı var, ana neden değil" hükmü (2.2 tablosu).** Dayanağı yalnızca 10 dk nüfusunun iç payı (%65 ve %71). Bu pay skora etkiyi ölçmüyor ve 0,25 ağırlıklı çekimi atlıyor. Kendi hesabım (yalnızca bellekte, nüfus ve çekim birlikte yeniden hesaplandı):

   | varsayım | 1. bölge: sıra (aralık) | 2. bölge: sıra (aralık) |
   |---|---|---|
   | Kayıtlı hâl | 1 (1-1) | 2 (2-3) |
   | Bölgelerin içindeki nüfus 0 sayılırsa | 19 (11-21) | 24 (17-28) |
   | Bölgelerin dışındaki nüfus 0 sayılırsa | 3 (3-3) | 4 (4-4) |

   - 1.500 m içindeki nüfusun yalnızca %30 ve %38'i, çekimin %45 ve %49'u bölge içinden geliyor.
   - İç nüfus tümüyle silinse bile iki bölge 3.281 bölge içinde ilk 25'te kalıyor. İç nüfus ilk iki sırayı açıklıyor; listenin üstünde olmayı tek başına açıklamıyor.
   - Hüküm bu iki yönlü sınamayla yeniden yazılmalı. Dışarıdaki nüfus da WorldPop'tandır; gerçekten yerleşim olup olmadığı bilinmiyor, bu da yazılmalı.
2. **"En güçlü açıklama" (özet 4, 2.2 ilk satır).** Tahmin olduğu dürüstçe yazılmış. Ama 1. maddeye göre kapsamı daraltılmalı: iç nüfus hatalı olsa bile bölgeler üst sıralarda kalır.
3. **Özet 5: "Tek bir market kaydı olsaydı 63. ve 97. sıraya düşerdi".** Sayılar tutuyor, ama yalnızca rakip bileşeni değiştirilmiş; gerçek bir market kaydı çekimi de düşürür. Bu koşul 2.1'de var, özette yok; sıra aralığı da yok (CLAUDE.md kural 8). Kendi hesabım:
   - Yalnızca rakip değişirse: 63 (46-90) ve 97 (72-128).
   - Market bölge merkezine konur, çekim de değişirse: 78 (62-110) ve 120 (100-154).
4. **2.1 senaryo sıraları.** "Aralık hesaplanmadı" yazılmış; kural 8 her sıra iddiasının yanında aralık istiyor. En azından özette ve hükümlerde kullanılan senaryolara aralık eklenmeli.
5. **Seçenek A'nın önerilen cümlesi.** Tek neden olarak nüfus verisini gösteriyor. 1. maddeye göre düzeltilmeli; kayıtlı market olmamasının etkisi de anılmalı.
6. **Özet 1: "hepsinde şehrin en üstünde".** Yüzdelikler 89,9 ile 99,8 arasında. "Şehrin üst %11'inde" gibi ölçülü yazılmalı.

## Zorunlu olmayan notlar

- "Bölge içi" iki farklı tanımla hesaplanmış: nüfus toplamı 7 hücreden (2.425 / 2.639), piksel ve pay altıgen sınırından (2.457 / 2.581). Fark küçük; tek cümleyle belirtilmeli.
- Sınama yönteminde seçenek B'ye geçmek için başarı eşiği yok (kaç yakalama, kaç yanlış alarm kabul edilir). Sonuçlara bakmadan o da sabitlenmeli.
- Seçenek B'deki "güvenli sanılabilir" yerine "sorunsuz sanılabilir" yazılması, "güven" kökü yasağı açısından daha temiz olur.

## Kontroller

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | İki bölgenin dökümü | Tuttu | Nüfus 10 dk 2.911 / 2.926; bölge nüfusu 2.425 / 2.639; ışık 36,4 / 27,9; mekân 23,9 / 14,1; rakip 0 / 0; çekim 4.412 / 4.378. Ham skor 0,907 / 0,902; sıra 1 (1-1) ve 2 (2-3). Katkı toplamı ile ham skor farkı en çok 2e-16. İlk 10 tablosunun 10 satırı ve 14 hücre satırı uyuyor |
| 2 | Senaryo sıraları | Sayılar tuttu, sunum eksik | Beş "çıkar", dört "nötrle", iki ikili çıkarma aynı; 1 market 63 / 97, 2 market 96 / 124. Madde 3 ve 4 |
| 3 | İç pay ve pikseller | Tuttu | %65,4 ve %71,1; nüfuslu piksel 124/124 ve 119/122 |
| 4 | Oranlar ve kayıtlar | Tuttu | Üst %10 nüfusta rakipsizlik %29,1, üst %5'te %10,2, bütün adaylarda %89,9; sanayi kaydı 11/21 ve 6/15; çevrede 23/49 ve 9/29; şehirde 623/29.078; kayıtsız bölge 1.869/3.281 |
| 5 | Kanıt ile tahmin ayrımı | **Kaldı** | WorldPop nedeni, ışığın kaynağı ve nüfus hatası doğru biçimde "tahmin"; yakındaki yerleşim hükmü desteklenmiyor (madde 1, 2) |
| 6 | Sınama yöntemi | Geçti | Ölçüt şehir dağılımından sabitlenebilir; iki bölgenin görülerek seçildiği ve sınamaya sayılmayacağı yazılmış. 98 üst sınır olarak doğru (2 x 5 x 10 - 2); tekrarlar çıkınca 63 bölge kalıyor |
| 7 | Seçenekler | Geçti (madde 5 dışında) | 3 seçenek; onaylar doğru. `models/` içinde yalnızca İstanbul'un ileriye dönük kayıtları var; bu kayıtlar endeks, özellik, profil ve kod dosyalarını izliyor, ekran metnini izlemiyor |
| 8 | OSM, vekil etiketi, yasaklar | Geçti | Kayıt kaynaklarında OSM yok; uydu gözlemi iki yerde "Claude'un vekil kontrolü, insan kontrolü değil" diye yazılı. İşletme adı yok (3 eşleşme şehir adı ve genel sözcük; ad tarama aracı ayrıca çalıştırılmadı). Ciro yalnızca "değildir" cümlesinde; siyasi veri yok. Özet 8 satır, düz Türkçe |
| 9 | Hiçbir şey değişmedi | Geçti | `data/`, `features/`, `models/`, `config/` içinde bugün değişen dosya yok; endeks ve profil SHA-256 değerleri katman kaydıyla aynı. `app/`, `tests/`, `tools/` değişiklikleri başka görevlere ait sayıldı, denetlenmedi |
| 10 | Kullanım kaydı | Boş | `data/uygulama/kullanim/` içinde dosya yok |

**Uydu kontrolü kaydı (`reports/kapi6-bolgeler.md`):** uygun. İki bölgenin tanımı görev dosyasındaki dayanakla aynı, aralıklar doğru (1-1 ve 2-3), "insan kontrolü değildir" ve "Kapı 6 geçmiş sayılmaz" yazılı. "10 bölgenin 8'i yerleşim" bilgisi görev dosyasında yok; kullanıcının mesajından geliyor.

## Geçici dosyalar

`gecici/degerlendirme-sanayi/`: sema.py, sina.py, sina2.py, cikti.txt, cikti2.txt (git dışı).

## Kullanıcıya bakılacaklar

1. İki bölgenin yaklaşık 1,5 km çevresinde gerçek yerleşim var mı? Skorun önemli bölümü oradan geliyor.
2. Bu iki yerin yakınında bildiğiniz bir market var mı? Veride 10 dakikalık yürüme çevresinde kayıt yok.
3. Seçenek kararını (A, B, C) düzeltilmiş raporu gördükten sonra verin.
