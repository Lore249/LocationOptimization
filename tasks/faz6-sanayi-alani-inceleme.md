# Faz 6 — Sakarya market ilk iki bölgesi neden sanayi alanı? (yalnızca inceleme)

Tarih: 2026-12-25. Sorumlu: model-ajani. Denetim: degerlendirici.

## Dayanak
Uydu kontrolü (Claude'un vekil kontrolü; insan kontrolü değil): Sakarya market 1. (Hendek, 40.762371, 30.644797) organize sanayi bölgesi; 2. (Akyazı, 40.668422, 30.585780) alüminyum fabrikaları; ikisinde de belirgin konut görünmüyor.

## Kural: hiçbir şey değişmez
Kod, veri, profil, ağırlık, eşik, tanım, uygulama metni değişmez. Yalnızca rapor ve `gecici/sanayi-inceleme/` yazılır. Yeni veri indirilmez, ağa çıkılmaz. OSM ya da OSM'den türeyen veri kullanılmaz ve önerilmez (Overture `buildings`, `transportation`, `base`/arazi kullanımı temaları OSM türevi olabilir; kaynak OSM içermiyor diye bilinmiyorsa önerme ya da "kaynağı kontrol edilmeli" yaz). Ciro, siyasi veri, `data/firma/` yok. İşletme adı rapora yazılmaz; yalnızca sayı.

## Sorular
1. **İki bölgenin dökümü** (bölge ve içindeki aday hücreler): nüfus (hücrenin kendi nüfusu ile 10 dk yürüme çevresi ayrı), gece ışığı, rakip sayısı (10 dk) ve Huff çekimi; her bileşenin ham değeri, şehir içindeki yüzdeliği, ağırlığı, skor katkısı; toplam skor ve sıra (aralığıyla). Karşılaştırma: Sakarya market 3-10 ve şehir ortancası.
2. **Neden:** hangi bileşen bu bölgeleri yukarı taşıyor? Olası nedenler tek tek sınanır, tahmin ile kanıt ayrılır: sanayi ışığı, rakipsizlik puanı (kayıtlı rakip 0), rakibe bölünen nüfus/Huff, nüfus rasterinin (WorldPop) sanayi alanına nüfus dağıtması, yakındaki yerleşimin yürüme çevresine girmesi. Bir bileşen çıkarılsa ya da nötrlense bu iki bölgenin sırası ne olurdu? (yalnızca bellekte açıklama; öneri değil)
3. **Sınama yöntemi:** iki şehirde her iş türünün ilk 10'unda benzer sanayi alanı olup olmadığı nasıl sınanır? Eldeki veriyle (ör. Overture places sanayi/imalat kategorilerinin payı, ışık-nüfus oranı, bölge içi nüfus) ve gözle bakışla. Yöntem, ölçüt ve yanlış alarm riski yazılır; ölçüt sonuçlara bakmadan nasıl sabitlenir, kaç bölge gözle bakılır. Yöntem **çalıştırılmaz**; yalnızca gerekli alanların veride bulunduğu ve bu iki bölgede ne gösterdiği yazılır. İki bölgeden türetilen ölçütün aynı iki bölgeyle sınanamayacağı belirtilir.
4. **En fazla 3 seçenek:** ör. ekranda uyarı, mevcut veriyle süzgeç, olduğu gibi bırakıp sınırlılık yazmak. Her biri için: ne değişir, hangi onay gerekir (tanım/eşik/ağırlık kullanıcı onayı ister), dondurulmuş kayıt ve ileriye dönük test etkilenir mi, kabaca iş büyüklüğü, riski. Bir öneri ve tek cümle gerekçe.

## Çıktı
`reports/model-faz6-sanayi-inceleme.md`: başta kullanıcı için en fazla 10 satırlık düz Türkçe özet, sonra tablolar. Her sayının kaynağı yazılır; sıraların yanında aralık. Uydu gözleminin insan kontrolü olmadığı yazılır. Hesaplar betikle üretilir.

## Başarı ölçütü
Katkıların toplamı kayıtlı ham skora eşit; değerlendirici iki bölgenin sayılarını bağımsız doğrular; `git status`'ta yalnızca yeni rapor/görev dosyaları.

## Düzeltme 1 (2026-12-25; dayanak: `reports/degerlendirme-faz6-sanayi-inceleme.md`, RED)
Denetim raporundaki 1-6. maddelerin hepsi uygulanır:
1. "Yakındaki yerleşim ana neden değil" hükmü kaldırılır; yerine nüfus ve çekimin birlikte değiştiği iki yönlü sınama (iç nüfus 0; dış nüfus 0) sıra ve aralıklarıyla yazılır. Dış nüfusun da WorldPop'tan geldiği ve gerçek yerleşim olup olmadığının bilinmediği eklenir.
2. "En güçlü açıklama" iddiası, sınamanın gösterdiği kadarıyla sınırlanır.
3. Tek market kaydı senaryosu: yalnızca rakip bileşeni ve çekimin de değiştiği iki sürüm, aralıklarıyla.
4. Özette ve hükümlerde kullanılan bütün senaryo sıralarının yanına aralık yazılır.
5. Seçenek A'nın ekran cümlesi iki nedeni birlikte anar: nüfus verisi ve kayıtlı market olmaması.
6. Özet 1 yüzdeliklerle ölçülü yazılır.
Zorunlu olmayan notlar da uygulanır: "bölge içi" için tek tanım (ya da iki tanım açıkça adlandırılır); "sorunsuz sanılabilir" ifadesi; seçenek B için başarı eşiğinin sonuçlara bakmadan kullanıcı onayıyla sabitleneceği. Sayılar ajan tarafından yeniden hesaplanır, denetim raporundan kopyalanmaz.
