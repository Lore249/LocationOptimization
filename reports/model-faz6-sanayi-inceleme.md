# Sakarya market: ilk iki bölge neden sanayi alanında? (yalnızca inceleme)

Tarih: 2026-12-25. Görev: `tasks/faz6-sanayi-alani-inceleme.md`. Kod, veri, profil, ağırlık, eşik ve uygulama değişmedi. Göreli endekstir; ciro ya da yaya sayısı değildir.

## Kısa özet

1. Hendek (1., aralık 1-1) ve Akyazı (2., aralık 2-3) bölgeleri nüfus, gece ışığı, mekân sayısı ve çekimde sıralanan bölgelerin üst %11'inde.
2. Nüfus verisi (WorldPop) bu iki bölgenin içine 2.425 ve 2.639 kişi yazıyor; uydudan belirgin konut görünmüyor (Claude'un vekil kontrolü, insan kontrolü değil).
3. İç nüfus sıfır sayılırsa sıralar 19 (11-21) ve 24 (17-30); dış nüfus sıfır sayılırsa 3 (3-3) ve 4 (4-4) olur.
4. Yani iç nüfus ilk iki sırayı açıklıyor, listenin üstünde kalmayı tek başına açıklamıyor; dış nüfus da aynı veriden, gerçek yerleşim mi bilinmiyor.
5. İç nüfusun sanayi yapılarına yanlışlıkla yazılmış olması bir tahmindir, kanıtlanmadı.
6. Kayıtlı market olmaması da yükseltiyor: her bölgenin merkezine bir market konsaydı sıralar 77 (59-102) ve 117 (97-147) olurdu.
7. Sınırlılık: ağırlıklar kalibre edilmedi; parantezdeki aralıklar yalnızca ağırlık belirsizliğini gösterir, veri hatasını göstermez.
8. Öneri: sıralamaya dokunmadan, iki nedeni birlikte anan bir sınırlılık cümlesi yazmak.

## 1. Döküm

Kaynaklar: `data/uygulama/sakarya/bolge_market.parquet` (skor, sıra, aralık), `features/endeks_market_tek_sakarya.parquet` (ham değer, yüzdelik, katkı), `features/h3_ozellikler_sakarya.parquet` (ışık, 5 dk nüfus), `data/islenmis/h3_sakarya.parquet` (hücrenin kendi nüfusu). Betik: `gecici/sanayi-inceleme/incele.py`.

Bölge değeri, bölgedeki 7 aday hücrenin ortalamasıdır. "Yüzdelik" sıralanan 3.281 bölge içinde o değerin altında kalanların payıdır. "Hücre düzeyi" skora giren değerdir (aday hücreler içinde 0-1; rakipte ters çevrilmiş).

### 1. sıra, Hendek

| bileşen | ham değer | yüzdelik | şehir ortancası | hücre düzeyi | ağırlık | katkı | ortanca katkı |
|---|---|---|---|---|---|---|---|
| Nüfus, 10 dk yürüme çevresi (kişi) | 2.911 | 96,2 | 92 | 0,960 | 0,35 | 0,336 | 0,183 |
| Gece ışığı (VIIRS) | 36,4 | 97,7 | 2,5 | 0,973 | 0,15 | 0,146 | 0,078 |
| Kayıtlı mekân sayısı, 10 dk | 23,9 | 92,4 | 0,8 | 0,926 | 0,10 | 0,093 | 0,047 |
| Kayıtlı market sayısı, 10 dk (ters yönlü) | 0,00 | 0,0 | 0,00 | 0,551 | 0,15 | 0,083 | 0,083 |
| Huff beklenen çekim (kişi) | 4.412 | 99,8 | 406 | 0,998 | 0,25 | 0,250 | 0,133 |
| **Toplam ham skor** |  |  |  |  | 1,00 | **0,907** | 0,521 |

- Bölge skoru (hücre endekslerinin ortalaması, 0-100): 99,89; sıra 1, aralık 1-1. Katkıların toplamı ham skora eşittir; bölge skoru ayrıca yüzdeliğe çevrilmiş değerdir.
- Hücrenin kendi nüfusu (ortalama): 346 (yüzdelik 96,6; ortanca 8). Bölge toplamı: 2.425. 7 hücrenin 7'sinde nüfus var.

### 2. sıra, Akyazı

| bileşen | ham değer | yüzdelik | şehir ortancası | hücre düzeyi | ağırlık | katkı | ortanca katkı |
|---|---|---|---|---|---|---|---|
| Nüfus, 10 dk yürüme çevresi (kişi) | 2.926 | 96,3 | 92 | 0,960 | 0,35 | 0,336 | 0,183 |
| Gece ışığı (VIIRS) | 27,9 | 96,5 | 2,5 | 0,960 | 0,15 | 0,144 | 0,078 |
| Kayıtlı mekân sayısı, 10 dk | 14,1 | 89,9 | 0,8 | 0,900 | 0,10 | 0,090 | 0,047 |
| Kayıtlı market sayısı, 10 dk (ters yönlü) | 0,00 | 0,0 | 0,00 | 0,551 | 0,15 | 0,083 | 0,083 |
| Huff beklenen çekim (kişi) | 4.378 | 99,8 | 406 | 0,998 | 0,25 | 0,249 | 0,133 |
| **Toplam ham skor** |  |  |  |  | 1,00 | **0,902** | 0,521 |

- Bölge skoru (hücre endekslerinin ortalaması, 0-100): 99,80; sıra 2, aralık 2-3. Katkıların toplamı ham skora eşittir; bölge skoru ayrıca yüzdeliğe çevrilmiş değerdir.
- Hücrenin kendi nüfusu (ortalama): 377 (yüzdelik 97,0; ortanca 8). Bölge toplamı: 2.639. 7 hücrenin 7'sinde nüfus var.

Ortanca sütunlarındaki katkılar ayrı ayrı ortancadır; toplamları ortanca ham skora eşit olmak zorunda değildir.

### Karşılaştırma: ilk 10 ve şehir ortancası

| sıra | aralık | ilçe | skor | bölge nüfusu | nüfus 10 dk | ışık | mekân | rakip | çekim | k.nüfus | k.ışık | k.mekân | k.rakip | k.çekim | ham skor |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1-1 | Hendek | 99,89 | 2.425 | 2.911 | 36,4 | 23,9 | 0,00 | 4.412 | 0,336 | 0,146 | 0,093 | 0,083 | 0,250 | 0,907 |
| 2 | 2-3 | Akyazı | 99,80 | 2.639 | 2.926 | 27,9 | 14,1 | 0,00 | 4.378 | 0,336 | 0,144 | 0,090 | 0,083 | 0,249 | 0,902 |
| 3 | 2-3 | Arifiye | 99,80 | 1.164 | 1.872 | 41,5 | 49,1 | 0,00 | 2.264 | 0,331 | 0,147 | 0,095 | 0,083 | 0,246 | 0,902 |
| 4 | 4-4 | Arifiye | 99,74 | 1.149 | 1.566 | 47,1 | 59,3 | 0,00 | 2.141 | 0,328 | 0,148 | 0,096 | 0,083 | 0,245 | 0,899 |
| 5 | 5-5 | Hendek | 99,52 | 1.183 | 1.614 | 33,3 | 14,0 | 0,00 | 3.865 | 0,326 | 0,145 | 0,089 | 0,083 | 0,249 | 0,892 |
| 6 | 6-8 | Söğütlü | 99,43 | 1.132 | 1.158 | 25,8 | 15,1 | 0,00 | 2.557 | 0,324 | 0,143 | 0,091 | 0,083 | 0,247 | 0,887 |
| 7 | 6-8 | Adapazarı | 99,41 | 938 | 1.799 | 16,1 | 11,3 | 0,00 | 3.643 | 0,330 | 0,137 | 0,089 | 0,083 | 0,249 | 0,887 |
| 8 | 6-10 | Erenler | 99,40 | 2.259 | 3.493 | 23,7 | 42,7 | 0,43 | 2.755 | 0,338 | 0,142 | 0,095 | 0,072 | 0,247 | 0,894 |
| 9 | 8-10 | Erenler | 99,36 | 1.041 | 1.958 | 17,1 | 25,0 | 0,00 | 2.369 | 0,329 | 0,139 | 0,092 | 0,083 | 0,245 | 0,888 |
| 10 | 9-10 | Geyve | 99,27 | 1.170 | 1.227 | 29,5 | 22,1 | 0,00 | 1.639 | 0,325 | 0,144 | 0,092 | 0,083 | 0,238 | 0,882 |
| ortanca | - | - | 52,98 | 47 | 92 | 2,5 | 0,8 | 0,00 | 406 | 0,183 | 0,078 | 0,047 | 0,083 | 0,133 | 0,521 |

Rakip burada hücre ortalamasıdır (ekrandaki değer ortancadır: ilk 10'un hepsinde 0).

### Aday hücreler

Hücre kimliği ve konum yazılmadı. "1.500 m nüfus" hücre merkezleri bu yarıçapta kalan hücrelerin nüfus toplamıdır (Huff'ın erişim sınırı; yaklaşık).

**1. bölge**

| hücre | kendi nüfusu | 10 dk nüfus | ışık | mekân | rakip | çekim | 1.500 m nüfus | market 1.500 m | en yakın market (m) | k.nüfus | k.ışık | k.mekân | k.rakip | k.çekim | ham skor | hücre sırası (aralık) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a | 393 | 3.252 | 45,5 | 27 | 0 | 4.569 | 8.254 | 1 | 1.057 | 0,338 | 0,148 | 0,093 | 0,083 | 0,250 | 0,911 | 2 (2-3) |
| b | 379 | 3.098 | 39,6 | 32 | 0 | 4.556 | 8.081 | 1 | 1.271 | 0,337 | 0,147 | 0,094 | 0,083 | 0,250 | 0,910 | 4 (4-6) |
| c | 353 | 3.517 | 39,2 | 27 | 0 | 4.808 | 8.304 | 1 | 690 | 0,339 | 0,147 | 0,093 | 0,083 | 0,250 | 0,911 | 3 (2-3) |
| d | 374 | 3.991 | 51,1 | 28 | 0 | 4.978 | 8.519 | 1 | 920 | 0,340 | 0,149 | 0,093 | 0,083 | 0,250 | 0,915 | 1 (1-1) |
| e | 248 | 1.953 | 30,6 | 15 | 0 | 3.794 | 7.591 | 1 | 1.290 | 0,332 | 0,145 | 0,091 | 0,083 | 0,249 | 0,899 | 64 (60-70) |
| f | 310 | 2.148 | 28,2 | 20 | 0 | 4.019 | 7.495 | 1 | 1.425 | 0,333 | 0,144 | 0,092 | 0,083 | 0,249 | 0,901 | 51 (47-56) |
| g | 367 | 2.418 | 20,6 | 18 | 0 | 4.158 | 8.085 | 1 | 938 | 0,334 | 0,141 | 0,092 | 0,083 | 0,249 | 0,899 | 63 (59-69) |

**2. bölge**

| hücre | kendi nüfusu | 10 dk nüfus | ışık | mekân | rakip | çekim | 1.500 m nüfus | market 1.500 m | en yakın market (m) | k.nüfus | k.ışık | k.mekân | k.rakip | k.çekim | ham skor | hücre sırası (aralık) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a | 643 | 3.292 | 31,1 | 15 | 0 | 4.574 | 7.129 | 2 | 1.167 | 0,338 | 0,145 | 0,091 | 0,083 | 0,250 | 0,906 | 22 (16-26) |
| b | 139 | 1.818 | 22,4 | 9 | 0 | 3.927 | 6.943 | 1 | 1.146 | 0,331 | 0,142 | 0,087 | 0,083 | 0,249 | 0,892 | 105 (96-111) |
| c | 460 | 3.771 | 31,1 | 17 | 0 | 4.658 | 7.035 | 2 | 922 | 0,339 | 0,145 | 0,091 | 0,083 | 0,250 | 0,908 | 13 (10-15) |
| d | 101 | 2.500 | 17,7 | 20 | 0 | 4.263 | 7.336 | 3 | 821 | 0,334 | 0,140 | 0,092 | 0,083 | 0,249 | 0,898 | 69 (63-76) |
| e | 335 | 3.024 | 27,4 | 13 | 0 | 4.437 | 6.906 | 0 | 1.524 | 0,337 | 0,144 | 0,090 | 0,083 | 0,250 | 0,903 | 39 (31-46) |
| f | 261 | 2.148 | 27,4 | 13 | 0 | 4.037 | 6.720 | 1 | 1.464 | 0,333 | 0,144 | 0,090 | 0,083 | 0,249 | 0,899 | 66 (64-73) |
| g | 700 | 3.930 | 38,5 | 12 | 0 | 4.751 | 6.975 | 2 | 1.292 | 0,340 | 0,147 | 0,089 | 0,083 | 0,250 | 0,908 | 12 (9-18) |

## 2. Neden

### 2.1 Senaryolar (yalnızca açıklama, öneri değil)

Her sıra, parantez içinde uygulamadaki kuralla üretilen aralıkla verilir (1.000 ağırlık denemesi, 0,8-1,2 katı, seed 20261208; betik `gecici/sanayi-inceleme/duzeltme.py`). Aynı kural kayıtlı ilk 10 sıra ve aralıklarını birebir verdi. Hepsi bellekte hesaplandı; hiçbir dosya değişmedi.

**Bileşen çıkarma ve nötrleme.** "Çıkar": bileşen bütün şehirden çıkar, kalan ağırlıklar 1'e tamamlanır (denemeler kalan ağırlıklar üzerinde yapılır). "Nötrle": yalnızca iki bölgenin hücrelerinde bileşen aday ortancasına çekilir.

| bileşen | çıkarılırsa 1. | çıkarılırsa 2. | nötrlenirse 1. | nötrlenirse 2. |
|---|---|---|---|---|
| nüfus | 3 (1-3) | 4 (4-4) | 513 (396-628) | 540 (420-650) |
| gece ışığı | 1 (1-1) | 2 (2-2) | 63 (28-159) | 76 (32-174) |
| mekân sayısı | 1 (1-1) | 2 (2-2) | 45 (26-147) | 51 (28-156) |
| rakip | 39 (30-48) | 56 (47-61) | 1 (1-1) | 2 (2-3) |
| çekim | 1 (1-2) | 4 (3-4) | 337 (240-423) | 361 (263-442) |
| nüfus + çekim | 4 (4-4) | 12 (12-15) | - | - |
| rakip + çekim | 118 (112-121) | 138 (135-146) | - | - |

Rakipte nötrleme bir şey değiştirmez: aday ortancası zaten 0 markettir.

**Nüfus ve çekim birlikte: iç ve dış nüfus.** İki bölgenin aday hücrelerinde 10 dk nüfusu ve Huff çekimi nüfusun bir kısmı sıfır sayılarak yeniden hesaplandı; diğer bölgeler aynı kaldı. "Bölge içi" = bölgenin 7 alt hücresi.

| varsayım | 1. bölge | 2. bölge |
|---|---|---|
| kayıtlı hâl | 1 (1-1) | 2 (2-3) |
| iki bölgenin içindeki nüfus 0 | 19 (11-21) | 24 (17-30) |
| iki bölgenin dışındaki nüfus 0 | 3 (3-3) | 4 (4-4) |

- Bölge içinden gelen pay (1. ve 2. bölge): 10 dk nüfusunda %65 ve %72; 1.500 m nüfusunda %30 ve %38; çekimde %45 ve %49.
- Dışarıdaki nüfus da WorldPop'tandır. Orada gerçekten yerleşim olup olmadığı bu incelemede bilinmiyor.

**Tek market kaydı.**

| varsayım | 1. bölge | 2. bölge |
|---|---|---|
| yalnızca rakip bileşeni: hücrelerde 10 dk içinde 1 market (çekim aynı; gerçekçi değil) | 63 (45-85) | 97 (72-123) |
| her bölge merkezine 1 market: rakip ve çekim bütün şehirde yeniden | 77 (59-102) | 117 (97-147) |
| aynı, yalnızca iki bölgenin hücrelerinde yeniden | 78 (61-104) | 121 (99-151) |

### 2.2 Olası nedenler

| olası neden | veride ne görülüyor | hüküm |
|---|---|---|
| Nüfus verisi (WorldPop) sanayi alanına nüfus dağıtıyor | Kanıt: bölgelerin içinde 2.425 ve 2.639 kişi yazılı; altıgen sınırı içindeki 100 m piksellerin 124/124 ve 119/122'si nüfuslu. Bu nüfus sıfır sayılırsa sıralar 19 (11-21) ve 24 (17-30). Tahmin: nüfus sanayi yapılarına yanlış yazılmış. | İlk iki sırayı açıklayabilecek aday; neden kanıtlanmadı, üst sıralarda kalmayı tek başına açıklamıyor |
| Bölge dışındaki nüfus (yürüme ve 1.500 m çevresi) | Dış nüfus sıfır sayılırsa sıralar 3 (3-3) ve 4 (4-4); çekimin yarıdan fazlası dışarıdan geliyor (iç pay %45 ve %49). | Puana belirgin katkısı var; iç nüfus silinince bölgeleri üst sıralarda tutan da içinde. Gerçek yerleşim mi, bilinmiyor |
| Kayıtlı rakip yok | Rakipsizlik tek başına ayırt edici değil (aday hücrelerde oran %89,9). Kalabalık hücrelerde nadir: nüfusta üst %10'luk dilimde %29,1, üst %5'likte %10,2. Bölge merkezine market konursa sıralar 77 (59-102) ve 117 (97-147). | Hesap olarak kanıtlandı: sırayı belirgin yükseltiyor. Orada market olup olmadığı bilinmiyor |
| Huff çekimi (rakibe bölünen nüfus) | Çekim 4.412 ve 4.378 (ortanca 406); yüzdelik 99,8. 1.500 m içinde hücre başına 0-3 market. Çekim aynı nüfus verisinden hesaplanır: nüfus hatalıysa toplam 0,60 ağırlık (nüfus 0,35 + çekim 0,25) etkilenir. | Kanıtlandı (hesabın yapısı); nüfusun hatalı olduğu tahmin |
| Sanayi ışığı | Işık 36,4 ve 27,9 (ortanca 2,5); katkı 0,146 ve 0,144. Işığın tesislerden geldiği bu veriyle ayrılamaz. | Katkı kanıtlı, kaynağı tahmin |
| Mekân sayısı sanayi işletmelerini sayıyor | Bölge içinde 11/21 ve 6/15 kayıt imalat/sanayi türünde; 10 dk çevrelerinin birleşiminde 23/49 ve 9/29. | Kanıtlandı; ağırlığı küçük (0,10) |

Rakip dışındaki bileşenler tek tek çıkarıldığında iki bölge ilk 4'te kalıyor (nüfus çıkarılınca 3 (1-3) ve 4 (4-4); çekim çıkarılınca 1 (1-2) ve 4 (3-4)). Sakarya'nın sıralanan bölgelerinde ortanca nüfus düşük olduğu için orta büyüklükte bir nüfus bile yüzdelikte 0,95'in üstüne çıkıyor.

"Bölge içi" iki tanımla geçer: nüfus toplamı, paylar ve senaryolar bölgenin 7 alt hücresini; yalnızca nüfuslu piksel sayımı altıgen sınırını kullanır.

## 3. İlk 10'larda benzer alan var mı: sınama yöntemi (çalıştırılmadı)

**Eldeki alanlar ve bu iki bölgede gösterdikleri**

| bölge | sanayi türü kayıt / tüm kayıt | pay yüzdeliği (kaydı olan bölgeler içinde) | ışık / 10 dk nüfus | bu oranın yüzdeliği | bölge nüfusu |
|---|---|---|---|---|---|
| 1. | 11 / 21 (%52) | 98,8 | 0,0125 | 18,4 | 2.425 |
| 2. | 6 / 15 (%40) | 97,7 | 0,0095 | 10,8 | 2.639 |

- Sanayi türü: Overture `basic_category` içinde manufacturer, industrial_facility_or_service, b2b_industrial_and_machine_service, supplier_or_distributor, wholesaler. İnşaat hizmetleri karışık olduğu için dışarıda. Şehir genelinde 623 / 29078 kayıt.
- Sıralanan 3.281 bölgeden hiç mekân kaydı olmayanların sayısı 1.869; bu bölgelerde yöntem hiçbir şey göremez.
- Işık/nüfus oranı bu iki bölgeyi **yakalamıyor** (oran ortancanın altında; çünkü WorldPop nüfusu yüksek). Ölçüt olarak önerilmiyor.
- Kaynak: dosyadaki kayıt kaynakları Overture, meta, AllThePlaces, Foursquare, Microsoft, Uberall, OpenTravel, PinMeTo; OSM yok.

**Yöntem**

1. Ölçüt, başka bölgelerin sonucuna bakılmadan görev dosyasına yazılıp commit edilir: sanayi türü kayıt en az 3 **ve** payı, o şehirde en az 5 kaydı olan sıralanan bölgelerin 90. yüzdeliği ve üstü. Sayısal eşik yalnızca şehir dağılımından çıkar.
2. Gözle bakış: iki şehirde beş iş türünün ilk 10'undaki bütün bölgeler (tekrarlar tek sayılır; bilinen iki bölge hariç en çok 98). Bayrak ve skor gizlenir, sıra karıştırılır. Soru: "bölgenin çoğu sanayi/depo mu, belirgin konut var mı?" (evet / hayır / karışık).
3. Rapor: yakalanan, kaçan ve yanlış alarm sayıları; İstanbul ve Sakarya ayrı. Claude bakarsa "vekil kontrol" yazılır; insan kontrolü tercih edilir.

**Yanlış alarm ve kaçırma riski:** karma mahallelerde küçük atölyeler "imalat" sayılabilir (İstanbul'da daha olası); sanayi sitesi yanında gerçek konut olabilir; kaydı az ya da yanlış etiketli sanayi alanları kaçar.

**Döngüsellik:** sanayi kategorileri ve 3 kayıt alt sınırı bu iki bölge görülerek seçildi. Bu yüzden iki bölge ölçütün sınamasına **sayılmaz**. Aynı Overture kaynağı mekân bileşenine de giriyor.

## 4. Seçenekler

| seçenek | ne değişir | onay | dondurulmuş kayıt / ileriye dönük test | iş büyüklüğü | risk |
|---|---|---|---|---|---|
| A. Sıralama aynı kalır, sınırlılık yazılır | Sakarya ekranına ve raporuna iki nedeni birlikte anan metin: "Sıralama nüfus tahminine dayanır; bu tahmin sanayi alanlarına da nüfus yazmış olabilir. Çevrede kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez. Yerinde ya da uydudan bakın." | Görünen metin onayı | Etkilenmez | Küçük (metin ve test) | Kullanıcı notu atlayabilir; liste aynı kalır |
| B. Bölgeye özel ekran uyarısı | Ölçüte uyan bölgelerde işaret; sıra ve skor aynı | Ölçüt, eşik, başarı eşiği (yeni tanım) ve metin onayı | Skor kayıtları etkilenmez | Orta (önce 3. bölümdeki sınama, sonra arayüz) | Yanlış alarm ve kaçırma; uyarısız bölge sorunsuz sanılabilir |
| C. Süzgeç: uyan bölgeler listeden çıkar | Gösterilen sıra ve ilk 3 değişir; alttaki skorlar aynı | Tanım ve eşik onayı | Sakarya'da dondurulmuş ileriye dönük kayıt yok; İstanbul'a uygulanırsa ekran, dondurulmuş sıralamadan ayrılır | Büyük (süzgeç, testler, yeniden değerlendirme) | Gerçek karma yerleşimleri eleyebilir |

B için başarı eşiği (kaç yakalama ve kaç yanlış alarm kabul edilir) de sonuçlara bakmadan kullanıcı onayıyla sabitlenir. Örnek öneri, onaysız geçerli değil: işaretlenenlerin en az yarısı gerçekten sanayi ve sanayi bulunan bölgelerin en az yarısı işaretli.

**Öneri: A.** Düzeltme turundan sonra öneri değişmedi: sıranın en az iki nedeni var (nüfus verisi ve kayıtlı market olmaması), sanayi kaydına dayalı bir işaret (B, C) ikincisini kapsamaz ve sınanmadı; A ikisini de sıralamaya dokunmadan söyler.

## Bilinmeyenler ve riskler

- Uydu gözlemi Claude'un vekil kontrolüdür, insan kontrolü değildir; görüntü tarihi ve bölgenin tamamının görülüp görülmediği bu incelemede doğrulanmadı.
- WorldPop'un bu piksellere neden nüfus verdiği (yapı katmanı, dağıtım yöntemi) incelenmedi; dış belgeye bakılmadı. Bağımsız bir nüfus kaynağıyla karşılaştırma yapılmadı.
- Kayıtlı market 0, orada market olmadığı anlamına gelmez.
- Ağırlıklar ve Huff alfa kalibre edilmedi. Sıra aralığı yalnızca ağırlık oynatmasını (0,8-1,2; 1.000 deneme) yansıtır.
- İstanbul ve diğer iş türleri incelenmedi.
- Döngüsellik: rakip, çekim ve mekân aynı kaynaktan; çekim nüfus verisini tekrar kullanır. Zaman sızıntısı: bu incelemede tahmin testi yok; girdiler Overture 2026-11-18, WorldPop 2025, VIIRS 2025.
- Vekil doğrulama ve yeni ağırlık önerisi bu görevin kapsamında değil; yapılmadı.

## Düzeltme 1: değişenler ve denetimden farklar

- "Yakındaki yerleşim ana neden değil" hükmü kaldırıldı; yerine iç ve dış nüfus sınaması yazıldı.
- İç payda tek tanıma (7 alt hücre) geçildi: 10 dk nüfusunun iç payı önceki sürümdeki %65 ve %71 yerine %65 ve %72.
- Kendi hesabım denetim raporundan şu değerlerde farklı: iç nüfus 0, 2. bölge 24 (17-30) (denetimde 24, 17-28); yalnızca rakip 63 (45-85) ve 97 (72-123) (denetimde 46-90 ve 72-128); market merkezde 77 (59-102) ve 117 (97-147), yalnızca iki bölge hesaplanırsa 78 (61-104) ve 121 (99-151) (denetimde 78, 62-110 ve 120, 100-154). Hükümleri değiştirmiyor. Farkın nedeni, denetimin ilk turda farklı bir seed (7) kullanmasıdır; doğru aralıklar bu rapordakilerdir (`reports/degerlendirme-faz6-sanayi-inceleme.md`, Tur 2).

## Geçici dosyalar

`gecici/sanayi-inceleme/`: incele.py, ek.py, duzeltme.py, rapor.py, duzelt_rapor.py, sonuc.json, ek.json, duzeltme.json (git dışı).
