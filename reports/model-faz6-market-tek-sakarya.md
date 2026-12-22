# Market endeksi, Sakarya (karşılaştırmasız mod)

## Sade özet

Market için tek bir göreli sıralama kuruldu: veri kaynağındaki 929 market mağazasının hepsi (dört market kategorisi; toptan noktalar hariç) rakip sayıldı; biçim ya da zincir ayrımı yapılmadı. Sonuç, aday hücreleri birbirine göre dizen bir sıralamadır; ciro ya da yaya sayısı tahmini değildir.

- **Sıralamanın en üstü:** 22.849 aday hücre arasında ilk 10 hücrenin ilçeleri: Hendek 6; Serdivan 2; Adapazarı 1; Erenler 1. Ağırlıklar biraz oynatılınca (0,8-1,2 katı) bu 10 hücrenin sırası 1 ile 12 arasında değişiyor; hücrelerin ilk 10'da kalma oranı 0,64 ile 1,00 arasında. İlk 10 kesin bir liste olarak okunmamalıdır.
- **Veri kaynağında kayıtlı rakibi olmayan hücreler:** aday hücrelerin %89,9'inde, ilk %10'un %62,4'unda ve ilk 10'un 10/10'unda 10 dk yürüme çevresinde kaynakta hiç market kaydı yok. Bu, orada market olmadığı anlamına gelmez; nedeni bu veriyle ayırt edilemiyor.
- **Sağlama:** üretilen sonuç, bellekte yeniden kurulan S2 hesabıyla birebir aynı çıktı: **TUTTU** (en büyük mutlak fark 0 (birebir aynı)).
- **Karşılaştırma:** Karşılaştırma yapılmadı: bu şehirde eski üç market biçimi, market yerleşim modeli ve biçim inceleme dosyası yoktur. Eski biçimler karar 50 ile bırakıldı; yerleşim modeli aktarımı karar 60 ile çalıştırılmadı.
- Yaya akışı sınaması ve şehirler arası aktarım sınaması yapılmadı (karar 59, 60); bu raporda başarı ya da kalite hükmü verilmez.
- **Rakip notu (karar 50):** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. Sakarya'da BİM için yalnızca 2 kayıt var; 451 mağazanın zinciri bilinmiyor.

## Girdi ve çıktı

- Girdi: Overture 2026-11-18.0 market noktaları (931 nokta: 929 mağaza, 2 toptan; ad sütunu okunmadı), 41.555 H3 hücresi (çözünürlük 9), 22.849 aday hücre (aday_f5), `models/profiller_v2/market.json`.
- Çıktı: `features/market_tek_ozellik_sakarya.parquet`, `features/endeks_market_tek_sakarya.parquet`, `models/endeks_ozet_market_tek_sakarya.json`, `reports/endeks_hist_market_tek_sakarya.png` ve bu rapor. İkinci ileriye dönük kayıt yazılmadı.

## 1. Tanım ve sağlama

- **Rakip kümesi:** nokta türü mağaza olan bütün kayıtlar; zincir ve biçim kullanılmaz. Çift kayıt ayıklanmadı.
- **Sütunlar:** `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı), `cekim_market_a18` (Huff beklenen çekim, alfa 1,8, d_max 1.500 m, d_min 50 m).
- **Sağlama 1 (bellek S2):** `senaryo_kumeleri(S2)`, `ozellik_uret` ve `endeks_bellek` (eski profil) ile bellekte yeniden kurulan sonuç ile üretilen sonuç 15 dizide karşılaştırıldı: en büyük mutlak fark **0 (birebir aynı)** (tolerans 1e-09); küme büyüklüğü aynı: evet.
- **Sağlama 2 (kayıtlı S2):** yapılmadı; bu şehirde biçim inceleme dosyası ve eski üç biçim endeksi yok.

## 2. İlk 10 ve ilk 20 (sıra aralığıyla)

Sıra aralığı: ağırlıklar ana aralıkta (0,8-1,2 katı) 1.000 kez rastgele oynatıldı (seed 20261208); "sıra aralığı" bu denemelerin 5. ve 95. yüzdeliğidir. p(ilk 10) ve p(ilk 20): hücrenin o denemelerde ilk 10 ya da ilk 20'de kalma oranı. Bağlarda sıra, bağlı grubun en küçük sırasıdır.

| sıra | ilçe | endeks | sıra aralığı (p5-p95) | ortanca sıra | p(ilk 10) | p(ilk 20) | rakip (10 dk) | nüfus (10 dk) |
|---|---|---|---|---|---|---|---|---|
| 1 | Hendek | 100,00 | 1-1 | 1 | 1,00 | 1,00 | 0 | 3.990 |
| 2 | Hendek | 100,00 | 2-3 | 3 | 1,00 | 1,00 | 0 | 3.252 |
| 3 | Hendek | 99,99 | 2-3 | 2 | 1,00 | 1,00 | 0 | 3.517 |
| 4 | Hendek | 99,99 | 4-6 | 4 | 1,00 | 1,00 | 0 | 3.098 |
| 5 | Serdivan | 99,98 | 3-8 | 6 | 1,00 | 1,00 | 0 | 3.194 |
| 6 | Adapazarı | 99,98 | 4-9 | 6 | 0,99 | 1,00 | 0 | 4.330 |
| 7 | Hendek | 99,97 | 5-9 | 7 | 1,00 | 1,00 | 0 | 3.053 |
| 8 | Hendek | 99,97 | 6-10 | 8 | 0,99 | 1,00 | 0 | 2.817 |
| 9 | Serdivan | 99,96 | 5-11 | 8 | 0,92 | 1,00 | 0 | 3.347 |
| 10 | Erenler | 99,96 | 8-12 | 10 | 0,64 | 1,00 | 0 | 3.390 |
| 11 | Arifiye | 99,96 | 10-15 | 12 | 0,14 | 1,00 | 0 | 2.590 |
| 12 | Akyazı | 99,95 | 9-18 | 12 | 0,25 | 0,99 | 0 | 3.929 |
| 13 | Akyazı | 99,95 | 10-15 | 12 | 0,05 | 1,00 | 0 | 3.770 |
| 14 | Adapazarı | 99,94 | 13-17 | 14 | 0,00 | 1,00 | 0 | 3.457 |
| 15 | Erenler | 99,94 | 13-19 | 15 | 0,00 | 1,00 | 0 | 3.642 |
| 16 | Serdivan | 99,93 | 12-21 | 16 | 0,00 | 0,95 | 0 | 3.093 |
| 17 | Arifiye | 99,93 | 12-24 | 17 | 0,00 | 0,74 | 0 | 3.484 |
| 18 | Erenler | 99,93 | 17-22 | 19 | 0,00 | 0,81 | 0 | 3.299 |
| 19 | Erenler | 99,92 | 16-27 | 20 | 0,00 | 0,58 | 0 | 4.271 |
| 20 | Arifiye | 99,92 | 16-24 | 20 | 0,00 | 0,54 | 0 | 2.328 |

- İlk 20'de sıra aralığı genişliği (p95 - p5): ortanca 5,0, en geniş 12,0; ilk 20'deki hücrelerden p(ilk 20) >= 0,5 olan sayı 20; sırası ayırt edilemeyen (bağlı) hücre sayısı (tüm aday) 10.
- Yoğunlaşma (ham skor): ilk 20 aralığı 0,0086; p95-p5 aralığı 0,6677; ham skorda benzersiz değer sayısı 22.602, en büyük bağ grubu 2.
- Rakip sayıları için karar 50 notu: Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. Sakarya'da BİM için yalnızca 2 kayıt var; 451 mağazanın zinciri bilinmiyor.

## 3. İlçe dağılımı

- İlk 10: Hendek 6; Serdivan 2; Adapazarı 1; Erenler 1.
- İlk 20: Hendek 6; Erenler 4; Arifiye 3; Serdivan 3; Adapazarı 2; Akyazı 2.
- Bunlar sıralama bilgisidir; ilk 10'un birkaç ilçeye toplanması, ağırlıklar ve alfa kalibre edilmediği için bu ilçelerin "en iyi" olduğu anlamına gelmez.

## 4. Ağırlık duyarlılığı ve bileşen çıkarma

Geniş oynatma (0,5-1,5 katı, 1.000 deneme, aynı seed): ana ham skorla Spearman ortanca 0,998 (en küçük 0,984); ilk 20'nin korunan hücre sayısı ortanca 18,0 / 20 (en az 12).

**Bileşen çıkarma** (kalan ağırlıklar 1'e normalize; ana ham skorla karşılaştırma):

| çıkarılan bileşen | ağırlığı | Spearman | ilk 20 ortak |
|---|---|---|---|
| nufus | 0,35 | 0,971 | 10/20 |
| isik | 0,15 | 0,994 | 16/20 |
| poi | 0,10 | 0,996 | 11/20 |
| rakip | 0,15 | 0,997 | 0/20 |
| cekim | 0,25 | 0,978 | 13/20 |

Ham sütunlar arasında Spearman >= 0,9 olan çift yok.

Dağılım: ham skor ve endeks histogramı `reports/endeks_hist_market_tek_sakarya.png` (endeks aday içi yüzdelik olduğu için düzdür).

## 5. Rakip = 0 oranı

Ölçü: `rakip_10dk_market` = 0 (10 dk = 615,4 m, kuş uçuşu). İlk %10 = ham skora göre ilk 2.284 hücre (bağlarda hücre sırası).

| endeks | aday hücrelerde | kendi ilk %10'unda | kendi ilk 10'unda |
|---|---|---|---|
| Market (tek endeks) | 20.533 / 22.849 (%89,9) | 1.426 / 2.284 (%62,4) | 10 / 10 (%100) |

- Aday hücrelerde nüfus (10 dk) çeyreğine göre rakip = 0 oranı (çeyrek sınırları p25 19, p50 70, p75 247): 1. çeyrek %100,0 (5.712/5.713); 2. çeyrek %99,3 (5.674/5.712); 3. çeyrek %97,6 (5.574/5.712); 4. çeyrek %62,6 (3.573/5.712).
- Rakip = 0 olan 20.533 hücre (aday hücrelerde): nüfus (10 dk) sıfır olan 11; POI (10 dk) sıfır olan 11.512; 20 dk (1.230 m) içinde en az bir mağaza olan 2.794, hiç mağaza olmayan 17.739; nüfus çeyreklerine dağılım (1. ... 4.) [5712, 5674, 5574, 3573].
- Rakip = 0 olan 1.426 hücre (ilk %10'da): nüfus (10 dk) sıfır olan 0; POI (10 dk) sıfır olan 8; 20 dk (1.230 m) içinde en az bir mağaza olan 727, hiç mağaza olmayan 699; nüfus çeyreklerine dağılım (1. ... 4.) [0, 0, 4, 1422].
- Rakip = 0 olan 10 hücre (ilk 10'da): nüfus (10 dk) sıfır olan 0; POI (10 dk) sıfır olan 0; 20 dk (1.230 m) içinde en az bir mağaza olan 9, hiç mağaza olmayan 1; nüfus çeyreklerine dağılım (1. ... 4.) [0, 0, 0, 10].
- Aday içinde rakip = 0 sayısı en yüksek ilçeler: Hendek 2.658/2.878 (%92,4); Akyazı 2.588/2.882 (%89,8); Geyve 2.374/2.489 (%95,4); Karasu 2.211/2.358 (%93,8); Kaynarca 1.638/1.681 (%97,4).
- **Neden:** bilinmiyor. Çevrede gerçekten market olmaması, kaynakta kayıt eksikliği (özellikle zinciri bilinmeyen ve küçük mağazalar) ve yürüme eşiğinin kuş uçuşu olması bu veriyle ayrılamıyor; kaynak dışı bir kontrol yapılmadı.

## 6. Eski üç biçim, yerleşim modeli ve inceleme dosyası

Karşılaştırma yapılmadı: bu şehirde eski üç market biçimi, market yerleşim modeli ve biçim inceleme dosyası yoktur. Eski biçimler karar 50 ile bırakıldı; yerleşim modeli aktarımı karar 60 ile çalıştırılmadı. İstanbul'daki eski biçim karşılaştırması ve yerleşim modeli sonuçları bu şehir için okunmadı ve gösterilmedi.

## 7. Kontroller

- **Tam pytest:** bu çalıştırmada bildirilmedi
- **Ad taraması:** bu çalıştırmada bildirilmedi

## 8. Sınırlılıklar

- **Göreli endeks:** aday hücreleri birbirine göre sıralar; ciro, satış, yaya sayısı veya başarı ölçüsü değildir. Her sıralama iddiası sıra aralığıyla birlikte okunmalıdır.
- Ağırlıklar (nüfus 0,35, ışık 0,15, POI 0,10, rakip 0,15, çekim 0,25) ve Huff alfa (1,8), d_max, d_min, çekicilik ve yürüme eşiği (80 m/dk, dolaşım 1,3) **kalibre edilmedi**; İstanbul'dan alındı. Ağırlık oynatma yalnızca duyarlılık gösterir.
- **Karar 50 rakip notu:** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. Sakarya'da BİM için yalnızca 2 kayıt var; 451 mağazanın zinciri bilinmiyor.
- **Çift kayıt ayıklanmadı:** aynı mağazanın birden çok kaydı rakip sayısını şişirebilir; ne kadar olduğu bilinmiyor.
- Rakip = 0 oranı yüksek (bölüm 5); nedeni bilinmiyor.
- Kuş uçuşu mesafe köprü, nehir, demiryolu ve eğimi dikkate almaz.
- Yaya akışı sınaması yapılmadı (saha sayımı yapılmadı, karar 59); şehirler arası aktarım sınaması çalıştırılmadı (karar 60). Bu endeks İstanbul'daki sınama sonuçlarıyla desteklenmez.

## 9. Bilinmeyenler ve riskler

- **Döngüsellik:** rakip, çekim ve POI bileşenleri aynı kaynaktan (Overture); market kategorisi hem rakip sayımına hem POI sayımına girer. Endeks bağımsız bir etiketle sınanmadı.
- **Zaman:** girdilerin tamamı Overture 2026-11-18 ve WorldPop 2025 ile kuruldu; ileriye dönük kayıt yazılmadı.
- Kategori etiketlerinin gerçek mağaza türünü ne kadar yansıttığı ve kaynaktaki kapsam eksikliği bilinmiyor.
- Nüfus vekili (WorldPop) hane sayısı yerine kullanılıyor; refah vekili (VIIRS) sınanmadı.