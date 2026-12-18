# Faz 5, Adım 5.6, B bölümü: yaya akışı uyumu ve geriye dönük test paketi

<!-- EK: karar 50 -->
> **Ek (karar 50, 2026-12-18):** Bu rapordaki üç market biçimi (indirim, süpermarket, mahalle market) **tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)**. Yeni tek "Market" endeksiyle yaya akışı testi ikinci kez çalıştırıldı (aynı birimler, eşik 0,4, seed ve yöntem): Spearman 0,0797 (%95 aralık [-0,0624; 0,2396]), karar **geçmedi**. Bu sonuç eskisinin yerine geçmez; ikisi birlikte okunur: `reports/geriye-test-market-tek.md`. Kafe-restoran, ticari ofis ve yazılım ofisi satırları etkilenmez. Aşağıdaki metin değiştirilmedi.
<!-- /EK -->

Durum: B bölümü hesaplandı (istanbul); sonuçlar `models/geriye_test_istanbul.json` dosyasından koddan üretildi. Çalışma zamanı: 2026-12-15T21:47:33+03:00. C bölümü (ileriye dönük kayıt) bu raporun konusu değildir. Eşik 0,4 ve "yapılamadı" sınırları (50 birim, yolculuğun %80'i) görev dosyasından alındı; kalibre edilmedi.

## 1. Testlerin durumu

| Test | Sonuç | Dayanak |
|---|---|---|
| 1. Mekânsal blok doğrulama, market | **geçti** (eşik 1) ve **geçti** (eşik 3), 5.4b'de yapıldı; bu adımda yeniden hesaplanmadı; markete genel bir karar değildir: yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi | models/yerlesim_istanbul_market.json; not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; "geçti" kanıt değildir |
| 1. Mekânsal blok doğrulama, kafe-restoran, ticari ofis, yazılım ofisi | **yapılamadı** | yerleşim modeli kurulmadı (karar 35, 37, 40: yalnızca endeks) |
| 2. Zamansal test | **yapılamadı** | tek Overture sürümü; ayrıntı Bölüm 5.2 |
| 3. Kapanış testi | **yapılamadı** | `permanently_closed` toplam 4, pozitif kümelerde 0 (Bölüm 5.2) |
| 4. Yaya akışı, market indirim | **geçmedi** | Spearman 0,1652 (eşik 0,4); market notları tablonun altında |
| 4. Yaya akışı, market süpermarket | **geçmedi** | Spearman 0,1133 (eşik 0,4); market notları tablonun altında |
| 4. Yaya akışı, market mahalle market | **geçmedi** | Spearman 0,0873 (eşik 0,4); market notları tablonun altında |
| 4. Yaya akışı, kafe-restoran | **geçmedi** | Spearman 0,3926 (eşik 0,4) |
| 4. Yaya akışı, ticari ofis | **geçmedi** | Spearman 0,3642 (eşik 0,4) |
| 4. Yaya akışı, yazılım ofisi | **geçmedi** | Spearman 0,3524 (eşik 0,4) |
| 5. Şehirler arası aktarım | bu adımda yok | Faz 6.3 (Sakarya) |
| 6. Kira testi | yok | karar 8 |

**Test 4: yaya akışı uyumu** (eşik 0,4000; yuvarlanmadan karşılaştırılır; 244 birim, 30 blok; aralık %95, 1.000 çekim, seed 20261220). Ulaşımsız: ana değer eşiğin altındaysa karar "geçmedi" kalır. Fark: endeks eksi temel çizgi.

| Satır | Spearman | %95 aralık | Karar (eşik 0,4) | Ulaşımsız Spearman | Yalnızca-nüfus Spearman | Toplam POI yoğunluğu Spearman | Fark yorumu (nüfus) | Fark yorumu (toplam POI) |
|---|---|---|---|---|---|---|---|---|
| Market, indirim | 0,1652 | [0,0317; 0,3186] | **geçmedi** | yok (ulaşım bileşeni yok) | 0,2622 | 0,4096 | ayırt edilemiyor | temel çizgiden düşük |
| Market, süpermarket | 0,1133 | [0,0163; 0,2529] | **geçmedi** | yok (ulaşım bileşeni yok) | 0,2622 | 0,4096 | temel çizgiden düşük | temel çizgiden düşük |
| Market, mahalle market | 0,0873 | [-0,0568; 0,2465] | **geçmedi** | yok (ulaşım bileşeni yok) | 0,2622 | 0,4096 | temel çizgiden düşük | temel çizgiden düşük |
| Kafe-restoran | 0,3926 | [0,2677; 0,4985] | **geçmedi** | 0,3797 (karar aynı) | 0,2622 | 0,4096 | ayırt edilemiyor | ayırt edilemiyor |
| Ticari ofis | 0,3642 | [0,1985; 0,4752] | **geçmedi** | 0,3487 (karar aynı) | 0,2622 | 0,4096 | ayırt edilemiyor | ayırt edilemiyor |
| Yazılım ofisi | 0,3524 | [0,1915; 0,4802] | **geçmedi** | 0,3460 (karar aynı) | 0,2622 | 0,4096 | ayırt edilemiyor | ayırt edilemiyor |

**Market (karar 43):** geçmedi; biçimler: indirim geçmedi, süpermarket geçmedi, mahalle market geçmedi. Eşik dosyası anlamı: geçmedi. Not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi.

## 2. Özet

- Bu test, endeksin istasyon başına günlük ortalama yolcu geçişiyle sıra uyumuna (Spearman) bakar. Eşik 0,4000; yuvarlanmadan karşılaştırıldı. Birim: İstanbul raylı sistem istasyonları, yolcu 2025, endeks 2026-11-18 Overture verisiyle. "Geçti" bu raporda başarı ya da kanıt anlamına gelmez; vekil etiketli bir makullük testinin sonucudur. Turnike geçişi yaya sayısı değildir.
- **İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz.**
- Altı satırın hiçbiri eşiği geçmedi: Market, indirim (0,1652); Market, süpermarket (0,1133); Market, mahalle market (0,0873); Kafe-restoran (0,3926); Ticari ofis (0,3642); Yazılım ofisi (0,3524). Market: **geçmedi**; üç biçimin üçü de eşiğe ulaşmadıkça "geçti" yazılmaz (karar 43). Market notları: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi (5.4b).
- Endeks eksi temel çizgi Spearman farkı, aralığa göre: yalnızca-nüfus çizgisine göre (ayırt edilemiyor: Market, indirim; Kafe-restoran; Ticari ofis; Yazılım ofisi | temel çizgiden düşük: Market, süpermarket; Market, mahalle market); toplam POI yoğunluğu çizgisine göre (ayırt edilemiyor: Kafe-restoran; Ticari ofis; Yazılım ofisi | temel çizgiden düşük: Market, indirim; Market, süpermarket; Market, mahalle market). Hiçbir endeks, yalnızca-nüfus ya da toplam POI yoğunluğu çizgisinden ayırt edilebilir biçimde yüksek değil. Market üç biçimde toplam POI yoğunluğundan, iki biçimde (süpermarket, mahalle market) yalnızca-nüfustan da düşük. Toplam POI yoğunluğu çizgisinin Spearman değeri (0,4096) endeksinkinden yüksek olan satırlar: Market, indirim; Market, süpermarket; Market, mahalle market; Kafe-restoran; Ticari ofis; Yazılım ofisi. Temel çizgilere eşik kararı yazılmaz; değerleri karşılaştırma içindir.
- %95 aralığı 0,4000 değerini içeren satırlar: Kafe-restoran [0,2677; 0,4985]; Ticari ofis [0,1985; 0,4752]; Yazılım ofisi [0,1915; 0,4802]. Bu satırlarda karar nokta değerle verildi; örnekleme belirsizliği içinde 0,4'ün altı ve üstü ayırt edilemez. Fark etiketlerinden bazıları aralık sınırında (Bölüm 7).
- Ulaşımsız sürüm (istasyon bileşeni çıkarılarak): Kafe-restoran 0,3797; Ticari ofis 0,3487; Yazılım ofisi 0,3460. Karar yalnızca ana değerden gelir; ana değerler eşiğin altında olduğu için ulaşımsız değer sonucu değiştirmez. Duyarlılık (hafta içi, `passanger_cnt`, birleştirmesiz istasyonlar; karara girmez): üç duyarlılık çözümünde hiçbir satırın kararı değişmedi.
- Geçmeyen satırlardaki düşük uyumun nedeni bilinmiyor; hipotezler Bölüm 7'de, sınanmadı. Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; benzer üç Spearman değeri üç bağımsız kanıt sayılmaz (karar 29).

## 3. Girdi

- Birim listesi: `models/geriye_test_birimler_istanbul.csv` (257 birim; 244 analizde kaldı; 242 farklı hücre; 30 çözünürlük 6 blok). Kapsama: 1.064.135.800 / 1.126.674.595 = 0,9444925843916806 (yuvarlanmadan; 50 birim ve %80 sınırı aşıldığı için "yapılamadı" koşulu sağlanmıyor). Yolcu dosyası 365 günü kapsar.
- Günlük ortalama `passage_cnt` (analizdeki birimler): en küçük 180, ortanca 7.996, en büyük 195.930.
- Endeks: `features/endeks_<şehir>_*.parquet` altı dosya (`endeks`, `p_*` sütunları); profiller `models/profiller/*.json`; temel çizgiler `features/h3_ozellikler_<şehir>.parquet` (`nufus_10dk`, `poi_10dk`); bilgi amaçlı `features/yerlesim_<şehir>_market.parquet` (`skor_ana`).
- Dondurulan dosyaların ve tüm girdilerin SHA-256 değerleri başta ve sonda aynıdır (Bölüm 6); tam liste JSON'dadır. Dondurulan dosyaların ilk 8 hanesi:

| Dosya | SHA-256 (ilk 8) | Dondurma commit'iyle içerik eşit |
|---|---|---|
| `config/ibb_istasyon_esleme_istanbul.csv` | adc14079 | evet |
| `config/ibb_hat_proje_istanbul.csv` | bc5a2cb5 | evet |
| `models/geriye_test_birimler_istanbul.csv` | 47272ab9 | evet |
| `models/geriye_test_a_ozet_istanbul.json` | 5e9aaaac | evet (git satır sonunu CRLF'e çevirdiği için satır sonu normalleştirilerek) |

## 4. Çıktı

- `models/geriye_test_istanbul.json` (bütün sayılar, girdi SHA-256 değerleri, seed, commit kimlikleri); bu rapor (`reports/geriye-test.md`, koddan üretildi).
- Kod: `tools/geriye_test.py` (B işlevleri), `tools/geriye_test_b.py` (çalıştırıcı), `tools/geriye_test_rapor.py` (rapor); test: `tests/test_geriye_test.py`.

## 5. Ne yapıldı

### 5.1 Yöntem (görev B bölümü; tanımlar değiştirilmedi)

- Ölçü: birimin günlük ortalama `passage_cnt` değeri (A bölümü). Endeks: her satırın `endeks` sütunu; birimin hücresindeki değer (komşu ortalaması yok). Spearman eşit değerlerde ortalama sıra kullanır. Eşik kararı: Spearman (yuvarlanmadan) ≥ 0,4000 "geçti", altı "geçmedi".
- Market (karar 43): üç biçim ayrı değerlendirilir; "geçti" yalnızca üçü de ≥ 0,4 ise; 1/3 ya da 2/3 "kısmen geçti" (eşik dosyası anlamında "geçmedi"); ortalama alınmaz.
- Ulaşımsız sürüm (kafe-restoran, ticari ofis, yazılım ofisi): Σ(w_j × p_j) / (1 − w_ulasim), toplam `ulasim` dışındaki bileşenlerden; `p_*` endeks dosyasından aynen, w_j profil dosyasından; yüzdelikler istasyonlar üzerinde yeniden hesaplanmadı. Karar yalnızca ana endeksten gelir. Marketin profilinde `ulasim` bileşeni yoktur. Formülün dayanağı kodla denetlendi: ağırlıklar ve `p_*` ile yeniden kurulan skor, `ham_skor` sütunundan en çok 3,3e-16 farklıdır (tüm hücreler).
- Temel çizgiler (aynı birimler): yalnızca-nüfus = `nufus_10dk`; toplam POI yoğunluğu = `poi_10dk` (hiçbir kategori çıkarılmadan). İkincisi `tasks/faz5-esikler.md`'deki "yalnızca-merkezilik" tanımı değildir (orada kendi kategori çıkarılır; burada etiket yoktur). Altı endeks için aynı çizgiler kullanıldı.
- Belirsizlik: %95 aralık, yüzdelik yöntemi (p2,5 - p97,5), 1.000 çekim, seed 20261220. Yeniden çekilen birim, en az bir analiz birimi içeren çözünürlük 6 bloklarıdır (30 blok; 244 birim); blok sayısı kadar blok yerine koymayla çekilir ve bir blok birden çok gelirse birimleri o kadar tekrarlanır. Aynı çekim endeks, ulaşımsız sürüm, temel çizgiler ve `skor_ana` için kullanıldı; fark (endeks − temel çizgi) her çekimde eşleştirilmiş hesaplandı. Tanımsız (NaN) çekim atılır ve sayılır (aşağıdaki tabloda).
- Fark etiketi: farkın %95 aralığı 0'ı içeriyorsa "ayırt edilemiyor"; aralığın tümü 0'ın üstündeyse "temel çizgiden yüksek"; tümü altındaysa "temel çizgiden düşük". Bu etiket eşik kararını değiştirmez.

### 5.2 Testlerin ayrıntısı

**Test 1, mekânsal blok doğrulama.** Market için 5.4b'de yapıldı; yeniden hesaplanmadı, `models/yerlesim_istanbul_market.json` dosyasından özetlendi (Overture 2026-11-18.0; 18.071 aday hücre, 4.085 pozitif hücre; 105 blok):

- Eşik 1: ilk %10 isabeti 0,3695, %95 aralık [0,3104; 0,4556], koşul ≥ 0,20: **geçti**.
- Eşik 3: yalnızca-nüfus 0,3658, yalnızca-merkezilik 0,3410: **geçti**. Fark model − nüfus [-0,0062; 0,0164] (ayırt edilemiyor); model − merkezilik [0,0125; 0,0474] (temel çizgiden yüksek). Eşik 3'ün geçilmesi iş türüne özgü katkıyı kanıtlamaz.
- Not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi. Diğer üç iş türü için yerleşim modeli yoktur (karar 35, 37, 40): **yapılamadı**.

**Test 2, zamansal test: yapılamadı.** Diskte tek Overture sürümü vardı (2026-11-18). Önceki sürüm 2026-10-21'dir; aradaki 28 gün yeni açılışları ölçmek için kısadır ve iki sürüm arasında yeni görünen kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi); bunu ayıracak sınanmış bir kural yoktur. Ekim sürümü yalnızca arşivdir ve Faz 5'te kullanılmaz (karar 44); iki sürüm arasındaki yeni kayıt sayısı ölçülmedi. Daha eski bir T0 için Overture arşivi yoktur; nüfus ve gece ışığı da yalnızca 2025'tir. Yerine ileriye dönük kayıt başlatılır (C bölümü; bu raporda yapılmadı).

**Test 3, kapanış testi: yapılamadı.** Sayı koddan doğrulandı (Overture 2026-11-18.0, yalnızca bu sürüm; `operating_status` ve kategori sütunları okundu): `places_istanbul_bbox_2026-11-18.parquet` içinde 432.226 kayıttan `permanently_closed` olan 4. Pozitif kümelerde (kategori kümesi içindeki kayıtlar): kafe-restoran 35.562 kayıttan 0 kalıcı kapalı, 0 geçici kapalı; market 9.646 kayıttan 0 kalıcı kapalı, 0 geçici kapalı; ticari ofis 1.809 kayıttan 0 kalıcı kapalı, 0 geçici kapalı; yazılım ofisi 3.094 kayıttan 0 kalıcı kapalı, 0 geçici kapalı. `operating_status` dağılımı: (boş) 431.315, open 886, temporarily_closed 21, permanently_closed 4. Market mağaza noktaları dosyasında (9.560 mağaza kaydı) kalıcı kapalı 0; pozitif süzgeçle düşen kayıt: kafe-restoran 0, market 0, ticari ofis 0, yazılım ofisi 0. Kapanışı ölçecek pozitif kümede kalıcı kapalı kayıt olmadığı için test kurulamaz; `temporarily_closed` yerine konmaz. `operating_status` sütunu kayıtların çoğunda boştur (yukarıdaki dağılım); "kapalı değil" bilgisi kaynakta fiilen yoktur.

**Test 4, yaya akışı:** Bölüm 1'deki tablo ve aşağıdaki ayrıntı.

| Satır | Spearman | %95 aralık (geçerli/NaN çekim) | Ulaşımsız Spearman, %95 aralık | Yalnızca-nüfus: Spearman | Fark (nokta) | Fark %95 aralık (geçerli/NaN) | Etiket | Toplam POI: Spearman | Fark (nokta) | Fark %95 aralık (geçerli/NaN) | Etiket |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Market, indirim | 0,1652 | [0,0317; 0,3186] (1000/0) | yok | 0,2622 | -0,0970 | [-0,2274; 0,0244] (1000/0) | ayırt edilemiyor | 0,4096 | -0,2444 | [-0,4036; -0,0285] (1000/0) | temel çizgiden düşük |
| Market, süpermarket | 0,1133 | [0,0163; 0,2529] (1000/0) | yok | 0,2622 | -0,1489 | [-0,2532; -0,0301] (1000/0) | temel çizgiden düşük | 0,4096 | -0,2963 | [-0,4101; -0,1277] (1000/0) | temel çizgiden düşük |
| Market, mahalle market | 0,0873 | [-0,0568; 0,2465] (1000/0) | yok | 0,2622 | -0,1749 | [-0,2610; -0,0861] (1000/0) | temel çizgiden düşük | 0,4096 | -0,3223 | [-0,4614; -0,1460] (1000/0) | temel çizgiden düşük |
| Kafe-restoran | 0,3926 | [0,2677; 0,4985] (1000/0) | 0,3797 [0,2467; 0,4979] | 0,2622 | +0,1304 | [-0,0156; 0,2469] (1000/0) | ayırt edilemiyor | 0,4096 | -0,0170 | [-0,0575; 0,0430] (1000/0) | ayırt edilemiyor |
| Ticari ofis | 0,3642 | [0,1985; 0,4752] (1000/0) | 0,3487 [0,1877; 0,4677] | 0,2622 | +0,1020 | [-0,0765; 0,2315] (1000/0) | ayırt edilemiyor | 0,4096 | -0,0454 | [-0,1046; 0,0068] (1000/0) | ayırt edilemiyor |
| Yazılım ofisi | 0,3524 | [0,1915; 0,4802] (1000/0) | 0,3460 [0,1830; 0,4715] | 0,2622 | +0,0902 | [-0,0936; 0,2398] (1000/0) | ayırt edilemiyor | 0,4096 | -0,0572 | [-0,1134; 0,0077] (1000/0) | ayırt edilemiyor |

**Bilgi amaçlı, market modelinin `skor_ana` sütunu** (tek değer; modelde biçim ayrımı yoktur; uygulamaya etkisi yok, karar 39): Spearman 0,3670, %95 aralık [0,2375; 0,4804]. Eşik kararı yazılmaz. Not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi.

**Test 5** Faz 6.3'te (Sakarya) yapılır; bu adımda yok. **Test 6** karar 8 gereği yok.

### 5.3 Duyarlılık (karara girmez)

Hafta içi: yalnızca pazartesi-cuma günleri (resmî tatiller ayrılmadı); aynı 244 birim. `passanger_cnt`: aynı kurallarla (gün toplamı, günlük ortalama) bu sütun; aynı birimler. Birleştirmesiz istasyonlar: aynı kurallar, bağlama eşiği 0 m yani 500 m birleştirmesi uygulanmadı; birim = eşleşmiş konum noktası.

| Satır | Ana (n=244) | Hafta içi (n=244) | `passanger_cnt` (n=244) | Birleştirmesiz (n=267) |
|---|---|---|---|---|
| Market, indirim | 0,1652 (geçmedi) | 0,1692 (geçmedi) | 0,1687 (geçmedi) | 0,1598 (geçmedi) |
| Market, süpermarket | 0,1133 (geçmedi) | 0,1131 (geçmedi) | 0,1165 (geçmedi) | 0,1122 (geçmedi) |
| Market, mahalle market | 0,0873 (geçmedi) | 0,0934 (geçmedi) | 0,0880 (geçmedi) | 0,0656 (geçmedi) |
| Kafe-restoran | 0,3926 (geçmedi) | 0,3892 (geçmedi) | 0,3810 (geçmedi) | 0,3923 (geçmedi) |
| Ticari ofis | 0,3642 (geçmedi) | 0,3673 (geçmedi) | 0,3566 (geçmedi) | 0,3856 (geçmedi) |
| Yazılım ofisi | 0,3524 (geçmedi) | 0,3555 (geçmedi) | 0,3452 (geçmedi) | 0,3662 (geçmedi) |

Kararı değiştiren duyarlılık sonucu: yok. Market kararı (üç biçim birlikte): ana geçmedi; hafta içi geçmedi; `passanger_cnt` geçmedi; birleştirmesiz geçmedi.
Birleştirmesiz çözümde birim sayısı 280 (kalan 267); kapsama 0,9474401426438482; aynı hücreye düşen birim: 33 birim, 16 hücrede (en çok 3); birden çok konum noktasına eşlenen 3 yolcu anahtarı (yıllık 7.608.713 geçiş) hangi noktaya ait olduğu bilinmediği için dışarıda kaldı; çıkarma nedenleri: il_disi 11, izgara_disi 2. Hafta içi günlerde birim başına gün sayısı 63 - 261. Ana ölçüyle sıra uyumu: hafta içi 0,9978, `passanger_cnt` 0,9987.

### 5.4 Tanımın uygulamada belirsiz kaldığı yerler (ajan beyanı: sonuca bakmadan seçildiği commit ile kanıtlanamaz)

1. **"Tümü 0'ın üstünde / altında" ifadesi.** Yorum: farkın %95 aralığının tümü (alt ve üst sınır). Seçim sonuçlar görülmeden kodlandı (testi yazılırken; ajan beyanı, kod commit'li olmadığı için kanıtlanamaz; dosya zamanları beyanla çelişmiyor). Sözcük sözcük "bütün çekimler" okunsaydı etiket şu satırlarda farklı olurdu: Market, indirim / toplam POI yoğunluğu: aralık yorumu "temel çizgiden düşük", tüm çekimler yorumu "ayırt edilemiyor"; Market, süpermarket / yalnızca-nüfus: aralık yorumu "temel çizgiden düşük", tüm çekimler yorumu "ayırt edilemiyor". Eşik kararını etkilemez.
2. **"Birleştirmesiz istasyonlar".** Yorum: A bölümündeki bağlama adımı kapatıldı (eşik 0 m: yalnızca aynı koordinatlı noktalar tek nokta sayılır), her eşleşmiş konum noktası ayrı birim; birimleri kuran A işlevi aynen kullanıldı. Bir yolcu anahtarı farklı birimlere düşen birden çok noktaya eşlenmişse (tahmin yapılmaz) o anahtar dışarıda kalır (3 anahtar). Aynı ad ve hatta birden çok anahtar tek noktaya eşleniyorsa toplanır. Başka yorum (ör. yolcu anahtarı = birim) denenmedi.
3. **Hafta içi.** Birimin bir gündeki değeri yine o güne ait bütün satırların toplamıdır; ortalama, birimin pazartesi-cuma günlerinden kaydı olanlar üzerindendir; 30 gün kuralı yeniden uygulanmadı (birim kümesi ana analizle aynı).
4. **Aralık yöntemi.** p2,5 ve p97,5, geçerli (NaN olmayan) çekimler üzerinde doğrusal yüzdelik (varsayılan `numpy.percentile`). Fark noktası, nokta değerlerin farkıdır (bootstrap ortalaması değil). Bir blok birden çok çekilince birimleri tekrarlanır ve Spearman bu yeniden çekilmiş örneklemde (eşitlikli sıralarla) hesaplanır; çekilen blokların seçim olasılığı eşittir (birim sayısıyla ağırlıklandırılmadı).
5. **`skor_ana`.** Market modelinde biçim ayrımı olmadığı için tek sütun; bir değer verilir, üç biçime kopyalanmaz.
6. **Ulaşımsız karar dalı.** Ana ≥ 0,4 ve ulaşımsız tanımsızsa ayrı bir etiket ("geçti (ulaşımsız değer tanımsız)") tanımlandı; bu sonuçta oluşmadı.
7. **Dondurulan dosya karşılaştırması.** Windows çalışma ağacında git `models/geriye_test_a_ozet_<şehir>.json` dosyasını CRLF satır sonuyla çıkarır; dondurma commit'indeki blob LF'tir. Bayt eşitliği yalnızca satır sonu normalleştirilince sağlanır; çalışma ağacındaki SHA-256 görevde verilen ilk 8 haneyle aynıdır (Bölüm 3).
8. **JSON'daki ek alanlar.** `fark_cekim_en_kucuk`, `fark_cekim_en_buyuk` ve `fark_cekim_pozitif_pay` görevde tanımlı değildir; ilk ikisi yalnızca madde 1'deki okuma farkını göstermek için tutuldu; üçü de karara ve etikete girmedi, `fark_cekim_pozitif_pay` raporlanmadı.

## 6. Doğrulama

- kalan birim sayısı = donmuş listedeki kalan birim sayısı: tamam (244)
- birim adları tekil: tamam (244)
- birim hücreleri endeks dosyalarında bulundu (6 dosya): tamam (244)
- yolcu ölçüsü negatif değil: tamam (180.16712328767125)
- yolcu ölçüsü NaN değil: tamam
- kapsama oranı donmuş özetle aynı: tamam (0.9444925843916806)
- Spearman değerleri [-1, 1] aralığında: tamam
- bootstrap: her seri için geçerli çekim sayısı: nufus_10dk 1000, poi_10dk 1000, skor_ana 1000, market_indirim:endeks 1000, market_supermarket:endeks 1000, market_mahalle_market:endeks 1000, kafe_restoran:endeks 1000, kafe_restoran:ulasimsiz 1000, ticari_ofis:endeks 1000, ticari_ofis:ulasimsiz 1000, yazilim_ofisi:endeks 1000, yazilim_ofisi:ulasimsiz 1000
- ana ölçüde yeniden kurulan birimler donmuş CSV ile birebir: tamam (257)
- Girdi dosyası SHA-256 değerleri başta ve sonda aynı: evet (20 dosya: yolcu, konum, altı endeks, dört profil, temel çizgi özellikleri, yerleşim çıktıları, kategori özellikleri, dört dondurulan dosya).
- Dondurulan dört dosya, dondurma commit'indeki içerikle aynıdır (Bölüm 3). Yeniden kurulan birim listesi donmuş CSV ile birebir aynıdır; hata bulunmadı, hiçbir dosya düzeltilmedi.
- Olasılık değeri yoktur; Spearman değerleri [-1, 1] aralığındadır; yolcu ölçüsü negatif ya da NaN değildir; birim sayısı girdiyle aynıdır; birimler günlük ortalama geçiş adedidir, uzaklık kullanılmadı (metre/kilometre karışıklığı yok); %95 aralıklar için geçerli çekim sayıları yukarıdaki tablodadır.
- pytest: tam paket: 701 geçti, 0 kaldı (önceki 697 + 4 yeni; .venv/Scripts/python.exe -m pytest -q; düzeltme turu 1)
- ad taramasi: TEMİZ (bulgu yok); kapsam çalışma ağacı + index (yeni dosyalar dahil)
- korunan dosyalar sha256: 6 endeks parquet, profiller, ağırlıklar, yerleşim çıktıları, kategori ve h3 özellikleri, dört dondurulan dosya ve models/geriye_test_istanbul.json (33 dosya): SHA-256 düzeltme öncesi = sonrası

## 7. Bilinmeyenler ve sınırlılıklar

- **Düşük uyumun nedeni bilinmiyor.** Geçmeyen satırlar için bu çalışma bir neden ayrıştırmadı. Hipotezler (hepsi **hipotez**, sınanmadı): (a) turnike geçişi, aktarma ve hat kapasitesi yaya sayısından ve mahalle nüfusundan farklı bir akışı ölçüyor olabilir; (b) analizdeki 244 birim aday hücrelerin küçük ve merkezî bir alt kümesidir, yalnızca 30 blokta toplandığı için sıra uyumu geniş bir belirsizlik taşır; (c) eşleme ad temelli olduğundan bazı birimlerin hücresi yanlış olabilir.
- Karar 29: kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; benzer üç Spearman değeri üç bağımsız kanıt sayılmaz.
- Fark etiketlerinin sınırda olduğu çiftler (aralığın bir ucu 0'a 0,02 ya da daha yakın; raporun kendi aralığıyla): Kafe-restoran / yalnızca-nüfus [-0,0156; 0,2469] (ayırt edilemiyor); Ticari ofis / toplam POI yoğunluğu [-0,1046; 0,0068] (ayırt edilemiyor); Yazılım ofisi / toplam POI yoğunluğu [-0,1134; 0,0077] (ayırt edilemiyor). 1.000 çekimle bu uçlar örnekleme gürültüsü içindedir; etiketler bu çekimle "ayırt edilemiyor" ya da "düşük" yazıldı ve başka bir çekim sayısıyla değişebilir. Değerlendirici denemesi (kendi kodu, başka seed; bu rapora girdi değildir): kafe-restoran / yalnızca-nüfus farkının alt ucu 1.000 çekimde +0,0020 (bu durumda etiket "temel çizgiden yüksek" olurdu), 10.000 çekimde -0,0136, 20.000 çekimde -0,0118 çıktı. Bu rapordaki sayılar değişmedi.
- İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz. Test geçilmediğinde de endeksin yaya akışıyla ilişkisiz olduğu söylenemez; ölçüm turnike geçişidir ve yalnızca raylı sistem durağı olan hücreleri kapsar.
- Turnike geçişi yaya sayısı değildir. `passage_cnt` ve `passanger_cnt` sütunlarının tanımı veri setinde yoktur (A raporu).
- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir; sonuç raysız bölgelere genellenemez. Hat kapasitesi ve aktarma yapısı yolcuyu etkiler; aktarma yolcuları iki hatta da sayılmış olabilir.
- Dışarıda kalan 13 birim (hücreleri ilçesiz kıyıda ya da il dışında; il_disi 11, izgara_disi 2) yolculuğun %4,31 kadarını taşır; bunların 8'i İstanbul'un ilçesiz kıyı hücrelerindeki yoğun istasyonlardır (A raporu bölüm 6), kalanı Kocaeli tarafıdır. Kural gereği (karar 16) çıkarıldı; bu sonuç o birimler için bir şey söylemez ve etkisinin yönü bilinmiyor.
- Karar 47'deki ad eşleşmeleri (Cevizlibağ, Kocatepe, Metris ve 50.Yıl hedefleri ile Bakırköy Sahil gerekçesi) kullanıcı kararıdır; kaynak Vikipedi ve rota siteleridir, durak adı eşleşmesidir ve veriyle kanıtlanmış değildir. Eşleşmeyen ya da belirsiz kalan yolcu anahtarları (A raporu bölüm 7) test dışıdır; 78 elle eşleme kullanıcının yerel bilgisiyle kontrol edilmemiştir.
- Adı farklı olup 500 m içinde kalan 32 birim çifti ayrı gözlemdir ve komşu birimlerin yolculukları birbirinden bağımsız sayılamaz (A raporu); aynı hücreye düşen birimler ayrı gözlem kalır.
- Zaman: yolcu 2025, POI 2026-11-18, konum dosyası 2026-11-06 sürümüdür. 2025'te var olmayan istasyonlar yolcu satırı olmadığı için eşlenmez.
- Veride bulunmayan işletmeci hatları: Marmaray yolcu verisinde yalnızca işletmeci adıyla (TCDD Taşımacılık) vardır ve konumdaki projeyle eşlemesi elle varsayımdır; Halkalı-Başakşehir hattı konum verisinde yoktur; iki hatta istasyon adı boştur (A raporu bölüm 8).
- `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi bu adımda ölçülmedi (market ve ticari ofis endeksinde `poi` bileşeni, ayrıca toplam POI yoğunluğu temel çizgisi bu POI'leri sayar); ulaşımsız sürüm yalnızca `ulasim` bileşenini çıkarır.
- Blok sayısı 30, birim sayısı 244: aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir (eşleme hatası, ölçüm tanımı ve veri kapsamı hariç).
- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir.

## 8. Eşik, görev ve eşleme commit kimlikleri; sıra kanıtı

- Eşik dosyası `tasks/faz5-esikler.md`: 2fbe531 ve 7ac7d2e.
- Görev dosyası `tasks/faz5-geriye-test.md`: 7208190.
- Eşleme ve birim listesi (A bölümü): ae55db0. Çalıştırma sırasındaki HEAD: ae55db0.
- Sonuç dosyaları (`models/geriye_test_*.json`, bu rapor, kod ve test) henüz commit edilmedi; commit kimlikleri commit sonrası `git log` ile görülür.

| Sıra | Adım | Commit | Zaman | Not |
|---|---|---|---|---|
| 1 | eşik dosyası, ilk commit | 2fbe531 | 2026-12-10T18:36:42+03:00 | Faz 5: test eşikleri (sonuçlardan önce sabitlendi) |
| 2 | eşik dosyası, temel çizgi tanımları | 7ac7d2e | 2026-12-10T18:45:24+03:00 | Faz 5: eşik dosyasına temel çizgi tanımları (yalnızca-nüfus, yalnızca-merkezilik) |
| 3 | görev dosyası (bu adım) | 7208190 | 2026-12-15T20:54:59+03:00 | Faz 5 Adım 5.6: görev dosyası donduruldu (değerlendirici KABUL, Tur 2; yolcu verisinden önce) |
| 4 | yolcu verisi indirme (MANIFEST) | - | 2026-12-15T17:55:54Z | ham dosya git dışı |
| 5 | eşleme ve birim listesi (donduruldu) | ae55db0 | 2026-12-15T21:36:49+03:00 | Faz 5 Adım 5.6 A: istasyon eşlemesi ve birim listesi donduruldu (değerlendirici KABUL; endeksle karşılaştırmadan önce) |
| 6 | bu sonuç dosyalarının çalıştırılması | commit yok | 2026-12-15T21:47:33+03:00 | models/geriye_test_istanbul.json ve bu rapor |

Zaman sırası (her adım bir öncekinden sonra): doğrulandı. Eşik commit'leri, yolcu indirmesinden ve eşlemeden önce; eşleme commit'i Spearman hesabından önce.

