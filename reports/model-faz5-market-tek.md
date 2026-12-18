# Model raporu: faz5-market-tek (tek "market" endeksi)

## Sade özet

Market için tek bir göreli sıralama kuruldu: veri kaynağındaki 9.560 market mağazasının hepsi (dört market kategorisi; toptan noktalar hariç) rakip sayıldı; biçim ya da zincir ayrımı yapılmadı. Sonuç, aday hücreleri birbirine göre dizen bir sıralamadır; ciro ya da yaya sayısı tahmini değildir. Eski üç biçimli sıralamalar silinmedi, yan yana duruyor ("tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)").

- **Sıralamanın en üstü:** 18.071 aday hücre arasında ilk 10 hücrenin ilçeleri: Güngören 7; Bağcılar 1; Esenyurt 1; Zeytinburnu 1. Ağırlıklar biraz oynatılınca (0,8-1,2 katı) bu 10 hücrenin sırası 1 ile 26 arasında değişiyor; hücrelerin ilk 10'da kalma oranı (denemelerin payı) 0,50 ile 0,97 arasında. İlk 10 kesin bir liste olarak okunmamalıdır (tablo bölüm 2).
- **Rakipsiz görünen hücreler:** aday hücrelerin %49,6'sında, ilk %10'un %6,2'sinde ve ilk 10'un 1/10'unda 10 dk yürüme çevresinde kaynakta hiç market kaydı yok. Bu, orada market olmadığı anlamına gelmez; nedeni bu veriyle ayırt edilemiyor (bölüm 5).
- **Eski üç biçimle ilişki:** sıra uyumu (Spearman) 0,9565 indirim, 0,9558 süpermarket, 0,9997 mahalle market. İlk 10 hücrenin ortak sayısı 0/10, 0/10 ve 7/10.
- **Sağlama:** üretilen sonuç, daha önce bellekte hesaplanmış S2 sonucuyla ve incelemede kayıtlı değerlerle birebir aynı çıktı: **TUTTU** (en büyük mutlak fark 0 (birebir aynı)).
- Yaya akışı testi bu raporda hesaplanmadı (ayrı görev). Bu raporda başarı ya da kalite hükmü verilmez; değerlendirmeyi değerlendirici ve kullanıcı yapar.
- **Rakip notu (karar 50):** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.

## Durum

Hesap tamamlandı; değerlendirici denetimi bekliyor. Tanım (rakip kümesi, ağırlıklar, normalizasyon, aday hücreler, sıra aralığı: 1.000 deneme, seed 20261208, 0,8-1,2) `tasks/faz5-market-tek.md` ve `models/profiller_v2/market.json` içinde, hesaptan önce commit edilerek sabitlendi; sonuç ne olursa olsun tanım değişmedi.

## Girdi ve çıktı

- Girdi: Overture 2026-11-18.0 market noktaları (9.615 nokta: 9.560 mağaza, 55 toptan; yalnızca zincir, biçim, nokta türü, kategori ve konum sütunları okundu; ad sütunu okunmadı), 40.132 H3 hücresi (çözünürlük 9), 18.071 aday hücre (aday_f5), `models/profiller_v2/market.json`.
- Çıktı: `features/market_tek_ozellik_istanbul.parquet`, `features/endeks_market_tek_istanbul.parquet`, `models/endeks_ozet_market_tek_istanbul.json`, `reports/endeks_hist_market_tek_istanbul.png`, bu rapor, `models/ileriye_kayit_market_tek_istanbul.json` ve `data/arsiv/2026-12-market-tek/`.
- Kod: `tools/market_tek.py` (inceleme aracının `ozellik_uret`, `endeks_bellek`, `senaryo_kumeleri` ve `endeks_calistir.calistir_profil` işlevleri içe aktarıldı; yeniden yazılmadı), `tests/test_market_tek.py`.

## 1. Tanım ve sağlama (A.2)

- **Rakip kümesi:** nokta türü mağaza olan bütün kayıtlar; zincir ve biçim kullanılmaz. Çift kayıt ayıklanmadı.
- **Sütunlar:** `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı), `cekim_market_a18` (Huff beklenen çekim, alfa 1,8, d_max 1.500 m, d_min 50 m). Bu iki sütun aday tablosuna ve sütun kümesine eklendi.
- **Sağlama 1 (bellek S2):** inceleme aracının `senaryo_kumeleri(S2)`, `ozellik_uret` ve `endeks_bellek` (eski profil) işlevleriyle bellekte yeniden kurulan sonuç ile üretilen sonuç 15 dizide karşılaştırıldı (rakip, çekim, bileşen ham ve yüzdelik değerleri, ham skor, endeks, sıra): en büyük mutlak fark **0 (birebir aynı)** (tolerans 1e-09); küme büyüklüğü aynı: evet.
- **Sağlama 2 (kayıtlı S2):** `models/market_bicim_inceleme_<şehir>.json` içindeki S2 kayıtlarıyla (rakip = 0 sayıları, Spearman, ilk 10 / ilk 20 / ilk %10 ortaklıkları, ilk 10 ilçe dağılımı ve rakip sayıları; üç biçim için ayrı kayıt) karşılaştırma: **aynı**.

## 2. İlk 10 ve ilk 20 (sıra aralığıyla)

Sıra aralığı: ağırlıklar ana aralıkta (0,8-1,2 katı) 1.000 kez rastgele oynatıldı (seed 20261208); "sıra aralığı" bu denemelerin 5. ve 95. yüzdeliğidir. p(ilk 10) ve p(ilk 20): hücrenin o denemelerde ilk 10 ya da ilk 20'de kalma oranı. Bağlarda sıra, bağlı grubun en küçük sırasıdır.

| sıra | ilçe | H3 hücresi | endeks | sıra aralığı (p5-p95) | ortanca sıra | p(ilk 10) | p(ilk 20) | rakip (10 dk) | nüfus (10 dk) |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Esenyurt | `891ec9c5317ffff` | 100,00 | 1-9 | 1 | 0,97 | 0,99 | 0 | 25.784 |
| 2 | Güngören | `891ec911ad7ffff` | 99,99 | 1-9 | 2 | 0,97 | 1,00 | 10 | 44.309 |
| 3 | Güngören | `891ec911ad3ffff` | 99,99 | 2-9 | 3 | 0,96 | 1,00 | 9 | 39.541 |
| 4 | Güngören | `891ec911e6fffff` | 99,98 | 3-14 | 4 | 0,90 | 0,98 | 11 | 40.299 |
| 5 | Bağcılar | `891ec91120bffff` | 99,98 | 5-13 | 7 | 0,89 | 1,00 | 7 | 39.340 |
| 6 | Güngören | `891ec911a9bffff` | 99,97 | 5-18 | 7 | 0,80 | 0,96 | 11 | 40.245 |
| 7 | Zeytinburnu | `891ec911aabffff` | 99,97 | 4-19 | 7 | 0,77 | 0,96 | 11 | 38.404 |
| 8 | Güngören | `891ec911e63ffff` | 99,96 | 6-22 | 9 | 0,69 | 0,94 | 10 | 43.078 |
| 9 | Güngören | `891ec911e73ffff` | 99,96 | 6-26 | 9 | 0,58 | 0,89 | 13 | 46.414 |
| 10 | Güngören | `891ec911ac3ffff` | 99,95 | 8-23 | 10 | 0,50 | 0,92 | 10 | 40.130 |
| 11 | Bahçelievler | `891ec91127bffff` | 99,94 | 11-22 | 14 | 0,04 | 0,90 | 4 | 34.064 |
| 12 | Bahçelievler | `891ec91a1b7ffff` | 99,94 | 8-44 | 14 | 0,32 | 0,71 | 1 | 25.437 |
| 13 | Esenyurt | `891ec9c53bbffff` | 99,93 | 2-116 | 15 | 0,39 | 0,55 | 0 | 23.816 |
| 14 | Beylikdüzü | `891ec91b677ffff` | 99,93 | 2-138 | 18 | 0,39 | 0,51 | 0 | 15.361 |
| 15 | Zeytinburnu | `891ec911aafffff` | 99,92 | 11-33 | 15 | 0,04 | 0,76 | 13 | 40.777 |
| 16 | Küçükçekmece | `891ec911663ffff` | 99,92 | 13-26 | 17 | 0,00 | 0,80 | 7 | 37.422 |
| 17 | Güngören | `891ec911a8bffff` | 99,91 | 12-32 | 16 | 0,00 | 0,74 | 11 | 39.636 |
| 18 | Bahçelievler | `891ec911e6bffff` | 99,91 | 11-33 | 17 | 0,04 | 0,70 | 10 | 42.339 |
| 19 | Bayrampaşa | `891ec911887ffff` | 99,90 | 15-35 | 20 | 0,00 | 0,57 | 11 | 37.081 |
| 20 | Zeytinburnu | `891ec91188fffff` | 99,89 | 15-37 | 23 | 0,00 | 0,35 | 7 | 38.697 |

- İlk 20'de sıra aralığı genişliği (p95 - p5): ortanca 15,5, en geniş 136,1; ilk 20'deki hücrelerden p(ilk 20) >= 0,5 olan sayı 19; sırası ayırt edilemeyen (bağlı) hücre sayısı (tüm aday) 30.
- Yoğunlaşma (ham skor): ilk 20 aralığı 0,0232; p95-p5 aralığı 0,6041; ham skorda benzersiz değer sayısı 17.844, en büyük bağ grubu 3.
- Rakip sayıları için karar 50 notu: Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.

## 3. İlçe dağılımı

- İlk 10: Güngören 7; Bağcılar 1; Esenyurt 1; Zeytinburnu 1.
- İlk 20: Güngören 8; Bahçelievler 3; Zeytinburnu 3; Esenyurt 2; Bayrampaşa 1; Bağcılar 1; Beylikdüzü 1; Küçükçekmece 1.
- Bunlar sıralama bilgisidir; ilk 10'un tek ilçeye (Güngören) toplanması, ağırlıklar ve alfa kalibre edilmediği için ilçenin "en iyi" olduğu anlamına gelmez.

## 4. Ağırlık duyarlılığı ve bileşen çıkarma

Geniş oynatma (0,5-1,5 katı, 1.000 deneme, aynı seed): ana ham skorla Spearman ortanca 0,998 (en küçük 0,961); ilk 20'nin korunan hücre sayısı ortanca 13,0 / 20 (en az 2).

**Bileşen çıkarma** (kalan ağırlıklar 1'e normalize; ana ham skorla karşılaştırma):

| çıkarılan bileşen | ağırlığı | Spearman | ilk 20 ortak |
|---|---|---|---|
| nufus | 0,35 | 0,956 | 1/20 |
| isik | 0,15 | 0,993 | 4/20 |
| poi | 0,10 | 0,997 | 8/20 |
| rakip | 0,15 | 0,993 | 7/20 |
| cekim | 0,25 | 0,976 | 13/20 |

Ham sütunlar arasında Spearman >= 0,9 olan çiftler: nufus-isik (0,900); nufus-poi (0,935).

Dağılım: ham skor ve endeks histogramı `reports/endeks_hist_market_tek_istanbul.png` (endeks aday içi yüzdelik olduğu için düzdür).

## 5. Rakip = 0 oranı

Ölçü: `rakip_10dk_market` = 0 (10 dk = 615,4 m, kuş uçuşu). İlk %10 = ham skora göre ilk 1.807 hücre (incelemedeki kural; bağlarda hücre sırası).

| endeks | aday hücrelerde | kendi ilk %10'unda | kendi ilk 10'unda |
|---|---|---|---|
| **Market (yeni, tek endeks)** | 8.964 / 18.071 (%49,6) | 112 / 1.807 (%6,2) | 1 / 10 (%10) |
| indirim (eski; yanıltıcı) | 17.112 / 18.071 (%94,7) | 1.788 / 1.807 (%98,9) | 10 / 10 (%100) |
| süpermarket (eski; yanıltıcı) | 16.099 / 18.071 (%89,1) | 1.682 / 1.807 (%93,1) | 10 / 10 (%100) |
| mahalle market (eski; yanıltıcı) | 9.005 / 18.071 (%49,8) | 113 / 1.807 (%6,3) | 1 / 10 (%10) |

Eski üç satır, `models/market_bicim_inceleme_istanbul.json` içindeki kayıtlı S0 değerleridir (okundu, yeniden hesaplanmadı); her biri "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)". Yeni satır, aynı incelemedeki S2 kaydıyla aynıdır (sağlama 2).

**Ayrıştırma** (nedeni değil, yapıyı gösterir):

- Aday hücrelerde nüfus (10 dk) çeyreğine göre rakip = 0 oranı (çeyrek sınırları p25 158, p50 1.807, p75 13.964): 1. çeyrek %96,7 (4.371/4.518); 2. çeyrek %78,8 (3.560/4.518); 3. çeyrek %22,3 (1.006/4.517); 4. çeyrek %0,6 (27/4.518).
- Rakip = 0 olan 8.964 hücre (aday hücrelerde): nüfus (10 dk) sıfır olan 46; POI (10 dk) sıfır olan 1.825; 20 dk (1.230 m) içinde en az bir mağaza olan 3.404, hiç mağaza olmayan 5.560; nüfus çeyreklerine dağılım (1. ... 4.) [4371, 3560, 1006, 27].
- Rakip = 0 olan 112 hücre (ilk %10'da): nüfus (10 dk) sıfır olan 0; POI (10 dk) sıfır olan 0; 20 dk (1.230 m) içinde en az bir mağaza olan 99, hiç mağaza olmayan 13; nüfus çeyreklerine dağılım (1. ... 4.) [0, 0, 85, 27].
- Rakip = 0 olan 1 hücre (ilk 10'da): nüfus (10 dk) sıfır olan 0; POI (10 dk) sıfır olan 0; 20 dk (1.230 m) içinde en az bir mağaza olan 1, hiç mağaza olmayan 0; nüfus çeyreklerine dağılım (1. ... 4.) [0, 0, 0, 1].
- Aday içinde rakip = 0 sayısı en yüksek ilçeler: Arnavutköy 1.861/2.294 (%81,1); Beykoz 1.109/1.697 (%65,4); Eyüpsultan 956/1.264 (%75,6); Şile 663/738 (%89,8); Çatalca 639/689 (%92,7).
- **Eski biçimlerle sayısal karşılaştırma:** aday hücrelerde rakip = 0 oranı tek endekste %49,6; eski indirim %94,7, süpermarket %89,1, mahalle market %49,8.
- **Okuma:** rakip = 0 hücrelerin %88,5'i nüfusu en düşük iki çeyrekte (seyrek yerleşimli hücreler). İlk %10'da rakip = 0 olan 112 hücrenin nüfus çeyreği dağılımı [0, 0, 85, 27]; bunların 99'unda 20 dk içinde en az bir mağaza kaydı var.
- **Neden:** bilinmiyor. Çevrede gerçekten market olmaması, kaynakta kayıt eksikliği (özellikle zinciri bilinmeyen ve küçük mağazalar) ve yürüme eşiğinin kuş uçuşu olması bu veriyle ayrılamıyor; kaynak dışı bir doğrulama yapılmadı. Oran yüksek kaldığı için rakip bileşeni (ağırlık 0,15) ve Huff çekimi (0,25) bu hücrelerde "rakipsiz" yönünde okunmamalıdır.

## 6. Eski üç biçimle ortaklık

Eski üç biçimin her biri "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)". Eski sonuçlar silinmedi; yan yana bilgi olarak verilir. Karşılaştırma ham skor üzerindendir; ilk %10 = ilk 1.807 hücre.

| eski biçim | Spearman | ilk 10 ortak | ilk 20 ortak | ilk %10 ortak |
|---|---|---|---|---|
| indirim (eski; yanıltıcı) | 0,957 | 0/10 | 0/20 | 1.008/1.807 (0,558) |
| süpermarket (eski; yanıltıcı) | 0,956 | 0/10 | 0/20 | 955/1.807 (0,529) |
| mahalle market (eski; yanıltıcı) | 0,9997 | 7/10 | 15/20 | 1.756/1.807 (0,972) |

Eski üç biçimin ilk 10 ilçe dağılımı (kendi endekslerinde; yanıltıcı notuyla):

| eski biçim | ilk 10 ilçeleri | ilk 10 rakip sayıları |
|---|---|---|
| indirim | Bağcılar 4; Esenler 3; Zeytinburnu 2; Esenyurt 1 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| süpermarket | Kağıthane 5; Esenler 4; Bahçelievler 1 | 0, 0, 0, 0, 0, 0, 0, 0, 0, 0 |
| mahalle market | Güngören 6; Bağcılar 2; Bayrampaşa 1; Esenyurt 1 | 0, 9, 8, 9, 9, 9, 11, 4, 8, 4 |

- **nufus_10dk ile (temel çizgi):** Spearman 0,956; ilk 10 ortak 0/10, ilk 20 ortak 0/20, ilk %10 ortak 1.199/1.807.
- **5.4b yerleşim modeli `skor_ana` ile (yalnızca bilgi; geçme ölçütü değildir):** Spearman 0,931; ilk 10 ortak 0/10, ilk 20 ortak 0/20, ilk %10 ortak 1.051/1.807.

## 7. İkinci ileriye dönük kayıt

- Kayıt: `models/ileriye_kayit_market_tek_istanbul.json` (kayıt tarihi 2026-12-17); arşiv: `data/arsiv/2026-12-market-tek/` (git dışı). Yeni dosyalar kayıt anındaki HEAD'den (`c47808b`) sonra eklenir.
- Not (kayıtta yazılı): market için esas sıralama (karar 50): bu kayıttaki yeni market endeksidir; ilk kayıttaki üç biçimli market endeksleri yanında bilgi olarak kalır ve değişmez.
- İlk kayıt değişmedi; atıf: `models/ileriye_kayit_istanbul.json` SHA-256 `48497d75febf01c8...`, tarih 2026-12-16.
- Kuralı: ilk %10 ilk kayıttakiyle aynı (kesirli): n = 18.071; ilk %10 kesirli 1807.1; sınır skoru 90.0; sınırda eşit grup 1; sınır kesri 1/10. Test kuralı karar 42 (eşik 0,20; temel çizgi nufus_10dk); temel çizgi ve POI dosyaları için ilk kaydın SHA-256 değerleri atıf olarak yazıldı (yeniden kopyalanmadı).
- Kayıttaki dosyalar:

| dosya | rol | satır | SHA-256 (ilk 16) |
|---|---|---|---|
| `features/endeks_market_tek_istanbul.parquet` | endeks | 18.071 | `36c19416e840d6d5...` |
| `features/market_tek_ozellik_istanbul.parquet` | ozellik | 40.132 | `7287c2316e1ea0d8...` |
| `models/profiller_v2/market.json` | profil | - | `e86a67a4057a613f...` |

- **Kaydın yazılış sırası (değerlendirici notu üzerine eklendi, 2026-12-18):** kayıt önce 2026-12-17 18:33:50'de yazıldı. Sentetik testte bir rapor satırının hata vermesi üzerine `tools/market_tek.py` düzeltildi ve kayıt 18:35:11'de yeniden yazıldı. İki sürüm arasındaki tek fark `yeni_tanim/kod_sha256` alanıdır (`05e6a4d7...` → `98194861...`). Endeks ve özellik dosyaları 18:33'te, düzeltmeden önceki kodla üretildi. Arşiv dosyaları değişmedi; düzeltilmiş kod bellekte çalıştırıldığında iki dosyayı birebir yeniden üretiyor (değerlendirici). İlk taslak silinmedi: ajan onu proje dışındaki geçici klasöre taşımıştı (kural 10'a aykırı). Yönetici taslağı proje içine, git dışı `data/arsiv/2026-12-market-tek-taslak/ileriye_kayit_market_tek_ilk_deneme.json` yoluna geri aldı (SHA-256 `3ad0bf06...`). Saklanıp saklanmayacağına kullanıcı karar verir. Kayıt JSON'una ve arşive dokunulmadı.
- Eski üç biçimin ilk %10 özetleri kayıtta bilgi olarak, "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)" notuyla duruyor.

## 8. Kontroller

- **Tam pytest:** 795 geçti, 0 başarısız (tam pytest, 200,8 sn; tests/test_market_tek.py 23 test dahil)
- **Ad taraması (tools/ad_taramasi.py):** TEMİZ (bulgu yok); 424 tekil ad tarandı
- **İlk kayıt (tools/ileriye_kayit.py --sehir istanbul --dogrula):** kontrol edilen dosya 14; DOĞRULAMA: TAMAM; UYARI satırı yok
- **İkinci kayıt (tools/market_tek.py --sehir istanbul --dogrula):** kontrol edilen dosya 3; DOĞRULAMA: TAMAM; UYARI satırı yok
- **Dokunulmayacak dosyaların SHA-256 karşılaştırması (iş öncesi / sonrası):** 86 dosyanın (ilk kayıttaki 14 dosya, data/arsiv/2026-12/ altındaki dosyalar, models/profiller/, models/agirliklar.json, endeks özeti, geriye test dosyaları, inceleme JSON, models/yerlesim_*, eski kapi5 PNG ve endeks histogramları, config/ibb_*, Faz 2-4 raporları ve ilgili görev dosyaları dahil) SHA-256 değeri iş öncesi ve sonrası birebir aynı; fark yok

## 9. Sınırlılıklar

- **Göreli endeks:** aday hücreleri birbirine göre sıralar; ciro, satış, yaya sayısı veya doğruluk ölçüsü değildir. Her sıralama iddiası sıra aralığıyla birlikte okunmalıdır (bölüm 2).
- Ağırlıklar (nüfus 0,35, ışık 0,15, POI 0,10, rakip 0,15, çekim 0,25) ve Huff alfa (1,8), d_max, d_min, çekicilik ve yürüme eşiği (80 m/dk, dolaşım 1,3) **kalibre edilmedi**; ağırlık oynatma yalnızca duyarlılık gösterir.
- **Karar 50 rakip notu:** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.
- **Çift kayıt ayıklanmadı:** aynı mağazanın birden çok kaydı rakip sayısını şişirebilir; ne kadar olduğu bilinmiyor.
- Rakip = 0 oranı yüksek kaldı (bölüm 5); nedeni bilinmiyor.
- Kuş uçuşu mesafe köprü, Boğaz, demiryolu ve eğimi dikkate almaz.
- **Karar 48 sınırlılık notu:** Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir.
  Ek cümle (karar 50): Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir. Yeni Market endeksi için yaya akışı testi bu raporda hesaplanmadı.

## 10. Önceden bilinenler (karar 50, yönetici)

Bu tanım yazılırken yeni tanım inceleme sırasında bellekte hesaplanmıştı (S2). İlk 10 ilçeleri ve rakip sayıları, rakip = 0 oranları (adaylarda %49,6, ilk %10'da %6,2), eski üç biçimle sıra uyumu (0,957 / 0,956 / 0,9997) ve ilk 10, ilk 20, ilk %10 ortaklıkları önceden biliniyordu; bu rapordaki sağlama bu değerleri doğrular, yeni bir bulgu üretmez. Üç eski biçimin yaya akışı sonuçları da (0,1652 / 0,1133 / 0,0873) biliniyordu. Yeni tanımın yaya akışı sonucu hesaplanmadı; ancak eski "mahalle market" sonucu (0,0873) bilindiği için yeni değerin ona yakın çıkması beklenir. Commit sırası kuralın sonuçtan önce yazıldığını gösterir, sonucun tahmin edilemez olduğunu göstermez.

## 11. Bilinmeyenler ve riskler

- **Döngüsellik:** rakip, çekim ve POI bileşenleri aynı kaynaktan (Overture); market kategorisi hem rakip sayımına hem POI sayımına girer. Endeks vekil etiketle doğrulanmadı; bu raporda doğrulama yoktur.
- **Zaman sızıntısı:** girdilerin tamamı Overture 2026-11-18 ve WorldPop 2025 ile kuruldu; 2026-10-21 arşiv sürümü ve `data/firma/` açılmadı. İleriye dönük kayıt, testin yeni sürümlerle (en erken 2027-06) yapılması için sıralamayı dondurur.
- Kategori etiketlerinin gerçek mağaza türünü ne kadar yansıttığı ve kaynaktaki kapsam eksikliği bilinmiyor.
- Nüfus vekili (WorldPop) hane sayısı yerine kullanılıyor; refah vekili (VIIRS) doğrulanmadı.
- Yaya akışı testi ve Kapı 5 görselleri bu görevin dışındadır; Kapı 5'i yalnızca kullanıcı geçirir.