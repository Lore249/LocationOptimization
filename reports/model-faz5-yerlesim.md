# Faz 5, Adım 5.4b: vekil etiketli yerleşim modeli, yalnızca market (İstanbul)

<!-- EK: karar 50 -->
> **Ek (karar 50, 2026-12-18):** Bu rapordaki market endeksi karşılaştırmaları eski üç biçime (indirim, süpermarket, mahalle market) dayanır ve **tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)**. Yerleşim modelinin kendisi etkilenmez: pozitif küme zaten dört market kategorisidir. Yeni tek Market endeksiyle model `skor_ana` sütununun Spearman değeri 0,9309'dur (`reports/model-faz5-market-tek.md`). Aşağıdaki metin değiştirilmedi.
<!-- /EK -->

Üretici: `tools/yerlesim.py`, `tools/yerlesim_calistir.py`, `tools/yerlesim_rapor.py`, `tools/dogrulama.py` (5.4b eklemeleri). Görev: `tasks/faz5-yerlesim-b.md` (onaylı), dayanak `tasks/faz5-yerlesim.md` 5.4b bölümü, eşikler `tasks/faz5-esikler.md`. Overture sürümü 2026-11-18.0; hücre = H3 çözünürlük 9; sayılar kodla üretildi (`models/yerlesim_istanbul_market.json`). Komut: `python tools/yerlesim_calistir.py --sehir istanbul --is-turu market`.

**Eşik dosyası ve görev sırası:** eşik dosyası `tasks/faz5-esikler.md` commit 2fbe531 ve 7ac7d2e (2026-12-10); yerleşim görevi dc4b18f (2026-12-10); 5.4b görevi 38b633a (2026-12-15); 5.4b sonuç dosyaları 4c97882 (2026-12-15); gece ışığı ek inceleme görevi 015354c (2026-12-15). Sıra `git log` ile doğrulandı: eşik ve görev commit'leri sonuç dosyalarından önceydi. Bu sürümün commit kimliği dosyanın içinde yer alamaz; `git log -- reports/model-faz5-yerlesim.md` ile görülür.

**Ne değildir:** Bu bir makullük testidir, kanıt değildir; vekil etiket (mevcut işletme konumu) iyi yer demek değildir. Ciro, satış veya talep tahmini değildir. Çıktı göreli sıralamadır. Etiketsiz hücre negatif değildir (pozitif-etiketsiz öğrenme).

**Zorunlu ifadeler:**

1. Sonuçlar yalnızca market içindir; diğer iş türlerine genellenemez.
2. Market pozitif tanımı kalite eşiğindedir (40/50) ve M4 marka alanı kanıtına dayanır. Market sonucunun geçtiği her yerde "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı" notu taşınır.
3. İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı.
4. Genişletilmiş model sonuçları yalnızca "duyarlılık analizi" başlığıyla (Bölüm 8) verilir; eşik tablosuna, eşik kararına ve final model seçimine girmez. Ana model bir değeri aşmazken duyarlılık modeli aşarsa "duyarlılık analizinde fark var" yazılır.
5. 5.4a kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması yoktur.
6. `tasks/faz5-yerlesim.md` "Bilinmeyenler ve sınırlılıklar" maddelerinin hepsi Bölüm 11'dedir.

## 1. Özet

Aday hücre 18.071; pozitif hücre 4.085 (π_lab = %22,6); etiketsiz hücre 13.986. Final model türü: **lojistik regresyon** (dış katlamalarda seçilme: lojistik 4, ağaç 1). Dış doğrulama: blok çözünürlüğü 6 (105 blok), 5 katlama. Bu bir makullük testidir.

| Eşik | Ölçüt | Değer (nokta) | Blok bootstrap aralığı | Karar |
|---|---|---|---|---|
| 1 | İlk %10 isabeti ≥ 0,20 (rastgele beklenti 0,10 × 2) | 0,370 | [0,310; 0,456] | geçti |
| 2 | Yaya akışı uyumu: Spearman ≥ 0,4 | - | - | yapılamadı (Bu eşik Adım 5.6'ya aittir; 5.4b'de ölçülmedi) |
| 3 | İlk %10 isabeti, yalnızca-nüfus ve yalnızca-merkezilik temel çizgilerinden büyük | model 0,370; nüfus 0,366; merkezilik 0,341 | fark (model − nüfus) [-0,006; 0,016]; fark (model − merkezilik) [0,013; 0,047] | geçti |

**Eşik tablosunun okunması ("geçti" tek başına bir üstünlük ya da kanıt değildir):**

- **Model ile yalnızca-nüfus ayırt edilemiyor.** İsabet farkı (model − yalnızca-nüfus) +0,004; blok bootstrap aralığı [-0,006; 0,016] ve 0'ı içeriyor. Model − yalnızca-merkezilik farkı +0,029; aralığı [0,013; 0,047] ve 0'ı içermiyor.
- **PR-AUC:** yalnızca-nüfus 0,767, model 0,765; yalnızca-nüfusun PR-AUC'si modelinkinden yüksek.
- **Katlama içi isabet:** 5 dış katlamanın 2 tanesinde yalnızca-nüfusun katlama içi isabeti modelinkinden yüksek (kat 2: 0,391 > 0,383; kat 4: 0,364 > 0,362).
- **Eşik 3'ün nokta değerle geçilmesi iş türüne özgü katkıyı kanıtlamaz.** Kalan özgü bileşen (`poi`) biçimseldir (kendi kategorisinin `poi_10dk` payı %2,2); tam − ortak farkı isabette +0,002, PR-AUC'de -0,002 (Bölüm 6.1). Eşik 3 geçilmezse iş türüne özgü katkı kanıtlanmamış sayılır (karar 29); geçilmesi kanıtlandığı anlamına gelmez.

Karar nokta değerle verilir (`tasks/faz5-esikler.md`); aralık sınırlılık olarak yazılır. "geçti" ifadesi başarı ya da kanıt anlamına gelmez; vekil etiketli bir makullük testinin sonucudur.

Duyarlılık analizleri (blok çözünürlüğü 5, genişletilmiş model, kendi hücresi çıkarılmış model) ayrı bölümdedir (Bölüm 8) ve eşik kararına girmez.

**Karar 39 (kullanıcı, 2026-12-15):** Yerleşim modeli yalnızca bu raporda kalır; uygulamadaki market sıralaması endeksten gelir.

Ek inceleme (keşifsel, sonuçtan sonra; Bölüm 13): `isik` katsayısı yalnızca `isik` içeren modelde pozitif (5/5 katlama), `nufus` eklenince pozitif (5/5 katlama; bootstrap aralığı 0'ı içeriyor), düzeltilmiş `poi` eklenince pozitif (5/5 katlama), `nufus` ve `poi` birlikte eklenince negatif (5/5 katlama). Neden: bilinmiyor; bu bir neden açıklaması değildir ve ana model, skorlar ve eşik kararları değişmedi.

İlk %10 isabeti 0,370 (lift 3,70), PR-AUC 0,765 (PR-AUC / π_lab = 3,39), AUC 0,925. Her sıralama iddiasında aralık ve sınırlılık Bölüm 5 ve 11'dedir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## 2. Kapsam ve diğer iş türleri

Kod iş türü parametrelidir (`--is-turu`); iş türüne özgü her şey (pozitif küme, profil bileşenleri, sızıntı sınıfı, ortak/özgü ayrımı) dosyalardan okunur. Bu çalıştırma yalnızca market içindir (görev: `tasks/faz5-yerlesim-b.md`).

| İş türü | Durum |
|---|---|
| Market | modellendi (bu rapor) |
| Kafe-restoran | yalnızca endeks, yerleşim modeli yok (ertelendi; ikinci kaynak protokolü: `tasks/faz5-yeniden-degerlendirme.md`) |
| Ticari ofis | yalnızca endeks, yerleşim modeli yok (ertelendi; ikinci kaynak protokolü: `tasks/faz5-yeniden-degerlendirme.md`) |
| Yazılım ofisi | yalnızca endeks, yerleşim modeli yok (ertelendi; ikinci kaynak protokolü: `tasks/faz5-yeniden-degerlendirme.md`) |

**İş türleri arası ilk %10 Jaccard:** yapılamadı — tek iş türü modellendi. İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı.

## 3. Etiket ve özellikler

**Pozitif küme (5.4a kesin küme):** convenience_store, discount_store, grocery_store, superstore. Aday hücrede (`aday_f5`, karar 24) en az bir pozitif POI varsa pozitif; diğerleri etiketsiz. Pozitif POI 9.560; pozitif hücre 4.085; 5.4a sayılarıyla tutarlılık denetimi kodda yapıldı (pozitif hücre 4.085 = 4.085; düzeltilmiş poi toplamı 4.109.567 = 4.109.567).

**Kendi kategorisi (tek cümle, sabit):** Market'in kendi kategorisi, 5.4a'da kesinleşen pozitif kümesidir; sızıntı kuralında çıkarılan sütunlar ve "`poi_10dk` eksi kendi kategorisi" düzeltmesi yalnızca bu kümeye göre yapılır. Toptan ve ad süzgecinden geçmeyen kayıtlar bu kümede değildir ve `poi_10dk` içinde kalır. Kendi sayımın `poi_10dk` içindeki payı %2,2; bu nedenle düzeltilmiş `poi` özgülüğü **biçimseldir** (Bölüm 6 yorumu).

**Ana model özellikleri** (sızıntı kuralından sonra; hepsi 615,4 m yürüme eşiğinde, kuş uçuşu; kalibre edilmedi). İlçe kimliği özellik değildir.

| Özellik | Aile | Profil işareti | Monoton kısıt (ağaç) | Kaynak sütun(lar) | Düzeltilmiş poi |
|---|---|---|---|---|---|
| nufus | talep | + | 1 | market.nufus | hayır |
| isik | refah | + | 1 | market.isik | hayır |
| poi | hareketlilik | + | 1 | market.poi | evet |

**Sızıntı kuralı nedeniyle modelden çıkan özgü bileşenler** (5.4a sızıntı listesi):

| Bileşen | Aile | Profil ağırlığı | Sızıntı sınıfı |
|---|---|---|---|
| rakip | rakip | 0,15 | tam |
| cekim | rakip | 0,25 | tam |

**Modelde kalan özgü bileşenler** (düzeltilmiş sütunlarla): poi. **Modelde kalan ortak bileşenler:** nufus, isik. Mevcut (düzeltilmemiş) sütunlarla hiç özgü bileşen kalmaz; düzeltilmiş `poi` yalnızca biçimsel olarak özgüdür.

**Önceden yazılan gözlem (sonuçtan bağımsız):** Ana model yalnızca bu üç özelliği kullandığı için iki temel çizginin (yalnızca-nüfus, yalnızca-merkezilik) birleşimine çok yakındır; eşik 3'ün (temel çizgileri geçme) bu yapıyla zor olabileceği sonuçlar görülmeden yazılmıştır.

## 4. Yöntem

- **İç içe mekânsal blok CV.** Dış: `blok_ata` (çözünürlük 6) ve `katlama_ata` (5 katlama, seed 20261208); rastgele bölme yok. İç: her dış katlamanın yalnızca eğitim blokları, 3 iç katlama (seed 20261209). Ayar ve model türü yalnızca iç katlamaların ortalama PR-AUC'siyle seçilir; dış test bloğu ayar, seçim ya da ön işlemde hiçbir aşamada kullanılmaz. Standartlaştırma yalnızca eğitim katlamasında öğrenilir.
- **Sabit ızgaralar (sonuçlardan önce):** lojistik C ∈ {0,01; 0,10; 1,00; 10,00}; ağaç öğrenme hızı ∈ {0,05; 0,10}, yaprak sayısı üst sınırı ∈ {15; 31}, yapraktaki en az örnek ∈ {20; 100}; ağaç sayısı sabit 100.
- **Az pozitif kuralı:** bir dış katlamadaki iç katlamalardan birinde pozitif hücre sayısı 30 altındaysa o dış katlamada iç seçim yapılmaz; varsayılanlar (lojistik C = 1; ağaç 0,1 / 31 / 20; model türü lojistik) kullanılır. Uygulama tablosu Bölüm 5.5'tedir.
- **Ağaç motoru:** LightGBM 4.7.0; monoton kısıt: "+" → 1, "−" → −1, kümeleşme ve çakışan işaret → 0 (kümeleşme bileşenlerinde monoton kısıt yoktur: kümeleşme formu doygunluk içerebilir, karar 28). Lojistikte katsayı işareti kontrol edilir, ihlaller tabloda raporlanır (Bölüm 5.6).
- **Ölçütler** (bölme dışı skorlardan; `tools/dogrulama.py`): ilk %10 isabeti (ilk %10 hücredeki etiketli pozitiflerin tüm etiketli pozitiflere oranı; sınırdaki eşit skorlar kesirli dağıtılır), lift (= isabet / 0,10), PR-AUC (average precision) ve PR-AUC / π_lab, AUC; π duyarlılığı ve blok bootstrap aralığı.
- **π duyarlılığı:** c = P(etiketli | gerçek pozitif) ∈ {0,50; 0,75; 1,00}, yani π ∈ [π_lab; 2 π_lab]. **Bu aralık bir varsayımdır, ölçüm değildir**; düzeltme SCAR varsayımına dayanır (Bölüm 11).
- **Blok bootstrap:** 1.000 çekim, dış bloklar yerine koymayla yeniden çekilir (aynı çekim tüm skorlar için; seed 20261215). Rastgele temel çizgi: 1.000 permütasyon (seed 20261217).

## 5. Sonuçlar (bölme dışı)

### 5.1 Eşik tablosu ve temel çizgiler (aynı bölmeler, aynı etiket)

| Eşik | Ölçüt | Değer (nokta) | Koşul | Karar |
|---|---|---|---|---|
| 1 | İlk %10 isabeti | 0,370 | ≥ 0,20 | geçti |
| 2 | Yaya akışı uyumu (Spearman) | - | ≥ 0,4 | yapılamadı (Bu eşik Adım 5.6'ya aittir; 5.4b'de ölçülmedi) |
| 3 | İlk %10 isabeti, yalnızca-nüfus temel çizgisine göre | 0,370 ve 0,366 | model > nüfus | geçti |
| 3 | İlk %10 isabeti, yalnızca-merkezilik temel çizgisine göre | 0,370 ve 0,341 | model > merkezilik | geçti |
| 3 (toplam) | Her iki temel çizgiyi geçme | - | ikisi de | geçti |

Temel çizgiler: yalnızca-nüfus = 615,4 m yarıçaptaki WorldPop nüfusu (`nufus_10dk`); yalnızca-merkezilik = 615,4 m yarıçaptaki POI sayısı eksi iş türünün kendi pozitif POI sayımı (modeldeki düzeltilmiş `poi` ile aynı tanım); rastgele beklenti 0,10. Temel çizgilerin skoru modelsizdir; sıralama tüm hücreler üzerinde yapılır.

| Skor | İlk %10 isabeti [blok bootstrap %95] | Lift | PR-AUC [aralık] | PR-AUC / π_lab | AUC [aralık] |
|---|---|---|---|---|---|
| Model (karma: her dış katta iç döngünün seçtiği tür) | 0,370 [0,310; 0,456] | 3,70 | 0,765 [0,719; 0,802] | 3,39 | 0,925 [0,911; 0,937] |
| Lojistik (final tür; iç seçimli ayar, her katta lojistik skor) | 0,376 [0,314; 0,456] | 3,76 | 0,776 [0,729; 0,811] | 3,43 | 0,927 [0,912; 0,938] |
| Ağaç (iç seçimli ayar, her katta ağaç skoru) | 0,371 [0,310; 0,457] | 3,71 | 0,771 [0,723; 0,806] | 3,41 | 0,926 [0,912; 0,937] |
| Yalnızca-nüfus | 0,366 [0,309; 0,450] | 3,66 | 0,767 [0,718; 0,803] | 3,39 | 0,923 [0,908; 0,935] |
| Yalnızca-merkezilik | 0,341 [0,283; 0,420] | 3,41 | 0,715 [0,669; 0,749] | 3,16 | 0,915 [0,898; 0,930] |
| Rastgele (permütasyon) | 0,100 [0,092; 0,108] | 1,00 | - | - | 0,500 [0,490; 0,510] |

**Karma skor.** "Model" satırı karma bir skordur: her dış katta iç döngünün seçtiği türün bölme dışı skorlarının birleşimidir (kat 0: lojistik regresyon; kat 1: lojistik regresyon; kat 2: lojistik regresyon; kat 3: ağaç (gradyan artırma); kat 4: lojistik regresyon). Final tür olan lojistiğin kendi değeri ayrı satırdadır (ilk %10 isabeti 0,376; karma skorda 0,370). Eşik kararı karma skordadır; bu kural (türün her dış katta yalnızca iç döngüyle seçilmesi ve bölme dışı skorların birleştirilmesi) `tasks/faz5-yerlesim.md` ve kodda sonuçlardan önce sabitti.

Aralıklar blok bootstrap (model ve temel çizgiler) ya da permütasyon (rastgele) aralığıdır; blok sayısı sınırlıdır ve aralıklar kararı değiştirmez, yalnızca belirsizliği gösterir. Katlamalar arası skor ölçeği farkı bölme dışı skorların birleştirilmesinde sıralamayı bulanıklaştırabilir (Bölüm 11).

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

**Blok bootstrap farkları (ilk %10 isabeti):**

| Fark | Nokta fark | Aralık [%95] |
|---|---|---|
| model − yalnızca-nüfus | +0,004 | [-0,006; 0,016] |
| model − yalnızca-merkezilik | +0,029 | [0,013; 0,047] |

### 5.2 π duyarlılığı (c ∈ [0,5; 1,0]; varsayım, ölçüm değil)

Etiketli pozitifler gerçek pozitiflerin yalnızca bir kısmı olabilir (Overture kapsamı doğrulanmadı). SCAR altında: gözlenen AUC = (1 − α) AUC_gerçek + α 0,5 (α = etiketsizler içindeki gerçek pozitif payı); gözlenen kesinlik = c × gerçek kesinlik, geri çağırma aynı kalır. İlk %10 isabeti bir geri çağırma ölçüsü olduğu için SCAR altında düzeltmeyle değişmez.

| Skor | c | π | α | AUC (düzeltilmiş) | PR-AUC (düzeltilmiş) | PR-AUC / π |
|---|---|---|---|---|---|---|
| Model | 0,50 | 0,452 | 0,292 | 1,101 (1'i aşıyor: bu c SCAR ile uyumsuz) | 0,992 | 2,19 |
| Model | 0,75 | 0,301 | 0,097 | 0,971 | 0,939 | 3,11 |
| Model | 1,00 | 0,226 | 0,000 | 0,925 | 0,765 | 3,39 |
| Yalnızca-nüfus | 0,50 | 0,452 | 0,292 | 1,098 (1'i aşıyor: bu c SCAR ile uyumsuz) | 0,991 | 2,19 |
| Yalnızca-nüfus | 0,75 | 0,301 | 0,097 | 0,969 | 0,936 | 3,11 |
| Yalnızca-nüfus | 1,00 | 0,226 | 0,000 | 0,923 | 0,767 | 3,39 |
| Yalnızca-merkezilik | 0,50 | 0,452 | 0,292 | 1,087 (1'i aşıyor: bu c SCAR ile uyumsuz) | 0,992 | 2,19 |
| Yalnızca-merkezilik | 0,75 | 0,301 | 0,097 | 0,960 | 0,923 | 3,06 |
| Yalnızca-merkezilik | 1,00 | 0,226 | 0,000 | 0,915 | 0,715 | 3,16 |

Düzeltilmiş AUC 1'i aştığında değer olduğu gibi yazılmıştır (kırpılmamıştır): bu, gözlenen AUC'nin o c değerinde SCAR altında alabileceği en büyük değerin (1 − 0,5 α) üstünde olduğunu gösterir; yani o c değeri bu skorla SCAR varsayımı altında tutarsızdır. Düzeltilmiş PR-AUC'de kesinlik 1'e kırpılır. Bu bir tutarlılık göstergesidir, c'nin ölçümü değildir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.3 Katlama başına sonuçlar (dış katlamanın kendi hücreleri içinde ilk %10 isabeti)

| Dış katlama | Test hücresi | Test pozitifi | Model | Yalnızca-nüfus | Yalnızca-merkezilik |
|---|---|---|---|---|---|
| 0 | 3.388 | 716 | 0,408 | 0,402 | 0,354 |
| 1 | 3.473 | 902 | 0,351 | 0,343 | 0,308 |
| 2 | 3.577 | 634 | 0,383 | 0,391 | 0,345 |
| 3 | 3.875 | 991 | 0,336 | 0,333 | 0,324 |
| 4 | 3.758 | 842 | 0,362 | 0,364 | 0,324 |

Dış katlamalarda blok sayısı katlama başına yaklaşık 21; katlamalar arası dalgalanma belirsizliğin göstergesidir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.4 Seçilen ayarlar (her dış katlamada, yalnızca iç döngüyle)

| Dış katlama | Seçilen tür | Lojistik ayarı | Ağaç ayarı | İç ort. PR-AUC (lojistik) | İç ort. PR-AUC (ağaç) |
|---|---|---|---|---|---|
| 0 | lojistik regresyon | C = 10,00 | öğrenme hızı 0,10, yaprak ≤ 15, en az örnek 20 | 0,760 | 0,751 |
| 1 | lojistik regresyon | C = 1,00 | öğrenme hızı 0,05, yaprak ≤ 31, en az örnek 20 | 0,755 | 0,749 |
| 2 | lojistik regresyon | C = 10,00 | öğrenme hızı 0,05, yaprak ≤ 31, en az örnek 20 | 0,770 | 0,764 |
| 3 | ağaç (gradyan artırma) | C = 10,00 | öğrenme hızı 0,10, yaprak ≤ 31, en az örnek 20 | 0,754 | 0,754 |
| 4 | lojistik regresyon | C = 10,00 | öğrenme hızı 0,10, yaprak ≤ 31, en az örnek 100 | 0,787 | 0,784 |

Final model türü, dış katlamalarda en çok seçilen türdür: lojistik regresyon. Eşik tablosu ve final model yalnızca ana modelden gelir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.5 Az pozitif kuralı (iç seçimin yapılmadığı katlamalar)

| Dış katlama | İç test katlamalarında pozitif sayısı | Kural uygulandı (< 30) |
|---|---|---|
| 0 | 1593, 803, 973 | hayır (iç seçim yapıldı) |
| 1 | 1647, 660, 876 | hayır (iç seçim yapıldı) |
| 2 | 2079, 927, 445 | hayır (iç seçim yapıldı) |
| 3 | 1462, 1007, 625 | hayır (iç seçim yapıldı) |
| 4 | 1431, 1047, 765 | hayır (iç seçim yapıldı) |

Kural bu çalıştırmada hiçbir katlamada uygulanmadı (market).

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.6 Lojistik katsayı işareti denetimi (profil işaretiyle)

| Özellik | Profil işareti | Kat 0 katsayısı | Kat 1 katsayısı | Kat 2 katsayısı | Kat 3 katsayısı | Kat 4 katsayısı | İhlal sayısı |
|---|---|---|---|---|---|---|---|
| nufus | + | 2,450 | 2,460 | 2,673 | 2,680 | 2,542 | 0 |
| isik | + | -0,492 | -0,616 | -0,719 | -0,622 | -0,624 | 5 |
| poi | + | 1,356 | 1,437 | 1,474 | 1,436 | 1,412 | 0 |

Katsayılar log1p dönüşümlü ve standartlaştırılmış özellikler içindir; ihlal = katsayı işaretinin profil işaretine ters olması (kümeleşme ve çakışan işaretlerde tanımsız). İhlaller gizlenmez; ihlal sayısı sıfır değilse ilgili özelliğin lojistik katsayısı yorumlanmaz.

**İşaret ihlali:** `isik` 5/5 katlamada profil işaretine ters. Ağaç modelinde aynı özellik için profil işaretine göre monoton kısıt uygulanır; lojistikte kısıt yoktur. Nedeni (özellikler arası ilişki, log dönüşümü, vekil etiket örüntüsü) ayrıştırılmadı.

`isik` katsayısının işareti sonuçtan sonra, tek değişkenli ve kontrollü modellerle ayrıca incelendi: Bölüm 13 (keşifsel; neden: bilinmiyor).

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.7 Modele en çok katkı veren özellikler (permutation importance)

| Özellik | Ortalama PR-AUC düşüşü | Katlamalar arası std | En küçük | En büyük |
|---|---|---|---|---|
| nufus | 0,3368 | 0,0944 | 0,1747 | 0,4225 |
| isik | 0,0403 | 0,0217 | 0,0046 | 0,0638 |
| poi | 0,2337 | 0,0264 | 0,2027 | 0,2579 |

Bölme dışı (test katlaması) verisinde, katlama başına seçilen modelle, 10 tekrar (seed 20261216 + katlama); ölçüt average precision. Önem ölçüleri modele katkıyı gösterir, nedensellik göstermez; ilişkili özelliklerde (nüfus ve poi) önem paylaşılabilir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.8 Hücre başına açıklama

Final model lojistik olduğu için hücre başına katkı (katsayı × standart değer) üretildi ve parquet'te `katki_*` sütunlarındadır (SHAP yok). Her hücrenin "modele en çok katkı veren üç özelliği" bu sütunların sıralamasıdır (özellik sayısı üçtür). İlk %10 hücrelerde en büyük katkıyı veren özelliğin dağılımı:

| Özellik | İlk %10'da en büyük katkı veren olduğu hücre sayısı |
|---|---|
| nufus | 1.735 |
| isik | 0 |
| poi | 73 |

Katkılar modele katkıdır, nedensel değildir.

**Sınırlılık (karma skor):** `katki_*` sütunları ve yukarıdaki tablo her katta lojistik modelden gelir. Bu açıklamalar yalnızca bölme dışı skoru lojistik olan katlarda `skor_ana` değerini açıklar. İç döngünün ağacı seçtiği katlarda (kat 3 (3.875 hücre; ilk %10'daki 1.808 hücrenin 656'sı)) `skor_ana` ağaç skorudur; bu hücrelerin katkıları `skor_ana` değerini değil `skor_ana_lojistik` değerini açıklar. Etkilenen hücre: toplam 3.875; ilk %10 kümesinde 656. Tablo `skor_ana` ilk %10 kümesi üzerinden verilmiştir; lojistik skorun ilk %10'una göre ayrıca hesaplanmadı.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 5.9 Skor histogramı (Kapı 5)

Bölme dışı skorların histogramı: `reports/yerlesim_hist_istanbul_market.png` (doğrusal ve log ölçek; pozitif ve etiketsiz hücre ayrı). Sayılar:

| Skor aralığı | Pozitif hücre | Etiketsiz hücre |
|---|---|---|
| 0,000–0,050 | 117 | 9.078 |
| 0,050–0,099 | 100 | 1.021 |
| 0,099–0,149 | 76 | 616 |
| 0,149–0,198 | 56 | 391 |
| 0,198–0,248 | 65 | 309 |
| 0,248–0,298 | 109 | 317 |
| 0,298–0,347 | 108 | 282 |
| 0,347–0,397 | 181 | 278 |
| 0,397–0,446 | 166 | 241 |
| 0,446–0,496 | 189 | 270 |
| 0,496–0,546 | 226 | 249 |
| 0,546–0,595 | 265 | 201 |
| 0,595–0,645 | 244 | 181 |
| 0,645–0,694 | 375 | 166 |
| 0,694–0,744 | 423 | 125 |
| 0,744–0,794 | 435 | 125 |
| 0,794–0,843 | 406 | 69 |
| 0,843–0,893 | 262 | 23 |
| 0,893–0,942 | 163 | 32 |
| 0,942–0,992 | 119 | 12 |

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## 6. Ablasyon

Her aile çıkarılıp model yeniden eğitildi; iç döngü seçimi her seferinde yeniden yapıldı (aynı dış/iç bloklar). Referans: tam model. Spearman ve Jaccard (ilk %10 kümeleri) tam modelin bölme dışı skoruyla.

| Model | Özellikler | İlk %10 isabeti | PR-AUC | AUC | Spearman (tam model) | İlk %10 Jaccard (tam model) | Final tür |
|---|---|---|---|---|---|---|---|
| tam | nufus, isik, poi | 0,370 | 0,765 | 0,925 | 1,000 | 1,000 | lojistik regresyon |
| aile çıkarıldı: talep | isik, poi | 0,337 | 0,711 | 0,915 | 0,971 | 0,525 | lojistik regresyon |
| aile çıkarıldı: refah | nufus, poi | 0,369 | 0,764 | 0,925 | 0,995 | 0,921 | lojistik regresyon |
| aile çıkarıldı: hareketlilik | nufus, isik | 0,368 | 0,768 | 0,923 | 0,982 | 0,666 | lojistik regresyon |

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 6.1 İş türüne özgü bileşen ablasyonu (karar 29)

| Model | Özellikler | İlk %10 isabeti | PR-AUC | AUC | Spearman (tam model) | İlk %10 Jaccard (tam model) |
|---|---|---|---|---|---|---|
| (i) tam model | nufus, isik, poi | 0,370 | 0,765 | 0,925 | 1,000 | 1,000 |
| (ii) yalnızca ortak bileşenler | nufus, isik | 0,368 | 0,768 | 0,923 | 0,982 | 0,666 |
| (iii) yalnızca modelde kalan özgü bileşenler | poi | 0,341 | 0,715 | 0,915 | 0,965 | 0,517 |

(i) ile (ii) arasındaki fark: ilk %10 isabeti 0,002, PR-AUC -0,002.

**Yorum sınırı:** Market'te `poi` özgülüğü **biçimseldir** (kendi kategorisinin `poi_10dk` payı %2,2); (i)–(ii) farkı gerçek bir iş türü farkı olarak yorumlanmaz. (iii) modeli yalnızca-merkezilik temel çizgisiyle aynı bilgiyi kullanır; fark yalnızca model uydurmasından gelir. **Özgü katkı ablasyonu yalnızca sızıntı kuralından sonra modelde kalan özgü bileşenleri kapsar. İş türünün kendi kategorisinden türeyen rakip ve çekim bileşenlerinin katkısı bu modelde ölçülemez.**

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## 7. Endeksle uyum

Model skoru (bölme dışı, aday hücreler) ile aynı iş türünün endeks puanı arasında Spearman ve model ile endeksin ilk %10 hücre kümeleri arasında Jaccard, endeksin üç formatıyla ayrı ayrı. Model `rakip` ve `cekim` bileşenlerini kullanmaz; endeks bunları kullanır (ağırlık 0,40). Bu nedenle uyum düşük çıkabilir; düşük değer tek başına modelin ya da endeksin hatalı olduğunu göstermez. Yüksek Spearman da bağımsız bir doğrulama değildir: model ve endeks kalan ortak bileşenleri (nufus, isik, poi; endeks ağırlığının 0,60) paylaşır; Spearman tüm hücreleri, Jaccard yalnızca ilk %10'u karşılaştırır.

| Endeks formatı | Spearman | İlk %10 Jaccard | İlk %10 küme boyu (hücre) |
|---|---|---|---|
| indirim | 0,969 | 0,481 | 1.808 |
| mahalle market | 0,932 | 0,414 | 1.808 |
| süpermarket | 0,966 | 0,427 | 1.808 |

İş türleri arası Jaccard: yapılamadı — tek iş türü modellendi.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## 8. Duyarlılık analizi (eşik kararına ve final model seçimine girmez)

Bu bölümdeki modeller eşik tablosunda satır olarak yer almaz; eşik kararı ve final model yalnızca ana modelden gelir. Ana model bir değeri aşmazken buradaki model aşarsa "duyarlılık analizinde fark var" yazılır; bu bir eşik kararı değildir.

### 8.1 Dış blok çözünürlüğü 5

Aynı model, aynı ızgaralar ve seed'ler; yalnızca dış bloklar çözünürlük 5 (22 blok). Bu çalıştırmada final tür: lojistik regresyon.

| Model | İlk %10 isabeti | Lift | PR-AUC | AUC | Spearman (ana model) | İlk %10 Jaccard (ana model) |
|---|---|---|---|---|---|---|
| Ana model, blok çözünürlüğü 5 | 0,368 | 3,68 | 0,763 | 0,925 | 0,986 | 0,882 |

Eşik 1 değeri: ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir. Eşik 3 değeri: ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 8.2 Genişletilmiş model

**Sütun kuralı (model kurulmadan önce kodla üretildi, sonuca göre değiştirilmedi):** dört profilin bileşenlerinden, türediği kategori kümesi pozitif kümeyle kesişmeyen tüm sütunların birleşimi; `poi_10dk` bileşenleri düzeltilmiş `poi` ile değiştirilir; değerleri birebir aynı sütunlar bir kez alınır; çakışan işaretler kısıtsız (monoton kısıt 0) alınır. Sütun listesi:

| Sütun | Aile | İşaret | Monoton kısıt | Birebir aynı sütunlar (profil.bileşen) |
|---|---|---|---|---|
| market.nufus | talep | + | 1 | market.nufus, kafe_restoran.nufus, ticari_ofis.nufus, yazilim_ofisi.nufus |
| market.isik | refah | + | 1 | market.isik, kafe_restoran.isik, ticari_ofis.isik, yazilim_ofisi.isik |
| market.poi | hareketlilik | + | 1 | market.poi, ticari_ofis.poi |
| kafe_restoran.ofis_okul_yogunlugu | talep | + | 1 | kafe_restoran.ofis_okul_yogunlugu |
| kafe_restoran.ulasim | ulaşım | + | 1 | kafe_restoran.ulasim, ticari_ofis.ulasim, yazilim_ofisi.ulasim |
| kafe_restoran.cekim_noktalari | hareketlilik | + | 1 | kafe_restoran.cekim_noktalari |
| kafe_restoran.kumelesme | kümeleşme | kumelesme | 0 | kafe_restoran.kumelesme |
| ticari_ofis.ofis_yogunlugu | kümeleşme | kisitsiz | 0 | ticari_ofis.ofis_yogunlugu, yazilim_ofisi.diger_ofisler |
| ticari_ofis.okul_universite | talep | + | 1 | ticari_ofis.okul_universite |
| yazilim_ofisi.sektor_kumesi | kümeleşme | kumelesme | 0 | yazilim_ofisi.sektor_kumesi |
| yazilim_ofisi.universite | talep | + | 1 | yazilim_ofisi.universite |
| yazilim_ofisi.kafe_ortak_calisma | hareketlilik | + | 1 | yazilim_ofisi.kafe_ortak_calisma |

Kural gereği çıkarılan bileşenler (kendi kategorisinden türeyen): market.rakip, market.cekim.

| Model | İlk %10 isabeti [blok bootstrap] | Lift | PR-AUC | AUC | Final tür | Spearman (ana model) | İlk %10 Jaccard (ana model) |
|---|---|---|---|---|---|---|---|
| Genişletilmiş model | 0,381 [0,324; 0,458] | 3,81 | 0,788 | 0,929 | lojistik regresyon | 0,987 | 0,706 |

Eşik 1 değeri (≥ 0,20): ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir. Eşik 3 değeri (iki temel çizgiden büyük): ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir.

Genişletilmiş modelin seçilen ayarları ve türleri: kat 0: lojistik regresyon; kat 1: lojistik regresyon; kat 2: lojistik regresyon; kat 3: lojistik regresyon; kat 4: lojistik regresyon.

| Endeks formatı | Spearman (genişletilmiş model) | İlk %10 Jaccard (genişletilmiş model) |
|---|---|---|
| indirim | 0,966 | 0,432 |
| mahalle market | 0,925 | 0,352 |
| süpermarket | 0,962 | 0,395 |

Genişletilmiş modelde lojistik katsayı işareti ihlali (katlama sayısı): market.isik 5/5; kafe_restoran.ofis_okul_yogunlugu 5/5; kafe_restoran.ulasim 5/5; yazilim_ofisi.universite 5/5; yazilim_ofisi.kafe_ortak_calisma 2/5.

Genişletilmiş model kendi kategorisinden türeyen bileşenleri (rakip, çekim) içermez ama kümeleşme, ulaşım, ofis ve okul sayımlarını içerir; bunların pozitiflerle ortak yoğunluk bilgisini taşıması döngüsellik riskini ortadan kaldırmaz (Bölüm 11).

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### 8.3 Kendi hücresi çıkarılmış model

`poi` özelliğinden hücrenin kendi tüm POI'leri (hücre içi, kendi kategorisi dışındakiler dahil) da çıkarılır (düzeltilmiş `poi` eksi hücre içi diğer POI); diğer özellikler aynıdır. Emsal: `features/poi_market_haric_*.parquet` yaklaşımı.

| Model | İlk %10 isabeti [blok bootstrap] | Lift | PR-AUC | AUC | Final tür | Spearman (ana model) | İlk %10 Jaccard (ana model) | Fark: isabet (bu − ana) |
|---|---|---|---|---|---|---|---|---|
| Kendi hücresi çıkarılmış | 0,374 [0,313; 0,455] | 3,74 | 0,774 | 0,925 | lojistik regresyon | 0,992 | 0,854 | 0,004 |

Eşik 1 değeri: ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir. Eşik 3 değeri: ana modelle aynı yönde (değer aşıldı); eşik kararı yalnızca ana modelden gelir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## 9. Alınan teknik kararlar

Görev dosyasının belirsiz bıraktığı noktalarda verilen kararlar. "Önce" = model sonuçları görülmeden kodda sabitlendi. Tek istisna: kod doğrulaması için yapılan ilk deneme çalıştırmasında dış katlamalara ait iç seçim PR-AUC değerleri ve seçilen türler yazdırıldı; bölme dışı ölçütler (isabet, AUC, temel çizgi karşılaştırması) bu çalıştırmada görülmedi ve hiçbir tasarım kararı bu bilgiye göre değiştirilmedi. "Sonradan" = ana çalıştırma sonuçları görüldükten sonra verilen sunum kararı (hesaplamayı değiştirmeyen).

1. Lojistikte özellikler log1p ile dönüştürülür, sonra standartlaştırılır (sayım/yoğunluk özellikleri çarpık). Ağaçta dönüşüm yok (monoton dönüşüme duyarsız). Negatif değer hata verir. (karar zamanı: sonuçtan önce)
2. Ağaç: LightGBM kuruldu; yaprak sayısı üst sınırı = `num_leaves`, yapraktaki en az örnek = `min_child_samples`. Ağaç sayısı sabit 100, erken durdurma ve alt örnekleme yok, tek iş parçacığı, deterministik. Kurulmasaydı HistGradientBoostingClassifier (`max_leaf_nodes`, `min_samples_leaf`, erken durdurma kapalı) kullanılacaktı (kod yolu testlidir). (karar zamanı: sonuçtan önce)
3. İç seçimde eşit PR-AUC'de ızgara sırasındaki ilk ayar; iki tür eşitse lojistik. Final model türü = dış katlamalarda en çok seçilen tür. (karar zamanı: sonuçtan önce)
4. Az pozitif kuralı iç TEST katlamalarındaki pozitif sayısına uygulanır (iç eğitim bölümleri daha büyüktür). (karar zamanı: sonuçtan önce)
5. İlk %10 kümesi: k = 0,10 × n kesirli kabul edilir; sınır skorundaki eşit gruplar kesirli dağıtılır (`tasks/faz5-esikler.md`). Jaccard için küme boyu ceil(0,10 × n); bağlarda indeks sırası. (karar zamanı: sonuçtan önce)
6. π düzeltmesi: AUC_gerçek = (AUC_gözlenen − 0,5 α) / (1 − α); α = (π − π_lab) / (1 − π_lab), π = π_lab / c. PR-AUC: kesinlik = min(1, gözlenen kesinlik / c). SCAR varsayımı (Bölüm 11). (karar zamanı: sonuçtan önce)
7. Blok bootstrap 1.000 çekim (aynı çekim tüm skorlar için); aralıklar yüzde 95 (p2,5–p97,5). Rastgele temel çizgi permütasyonla. Seed'ler: bootstrap 20261215, permutation importance 20261216, rastgele 20261217, model 20261218. (karar zamanı: sonuçtan önce)
8. Bölme dışı skorlar katlamalar arasında birleştirilip tek sıralama yapılır (görev tanımı). Katlama başına isabet ayrıca raporlanır (Bölüm 5.3). (karar zamanı: sonuçtan önce)
9. Genişletilmiş model: profil sırası hedef iş türü önce, sonra ad sırası; çakışan işaret kısıtsız; formata bağlı bileşenler (varsa) format başına sütun. Sızıntı sınıfı 5.4a kuralıyla (`sizinti_sinifi`) hesaplanır. (karar zamanı: sonuçtan önce)
10. Kendi hücresi çıkarılmış model: `poi` = düzeltilmiş `poi` − (hücre içi toplam POI − hücre içi pozitif POI); diğer özellikler ana modelle aynı. (karar zamanı: sonuçtan önce)
11. Özgü ablasyonda (ii) ortak ve (iii) özgü bileşen kümeleri 5.4a düzeltilmiş sütunlu ayrımından okunur (`kalacak_ortak_duz`, `kalacak_ozgu_duz`). (karar zamanı: sonuçtan önce)
12. Endeks karşılaştırması: Spearman endeks puanıyla (`endeks`); ilk %10 kümesi endeksin `ham_skor` değerinden (sürekli). (karar zamanı: sonuçtan önce)
13. Eşik 2 (yaya akışı uyumu) Adım 5.6'ya aittir; bu adımda "yapılamadı" yazılır, yerine başka test konmaz. (karar zamanı: sonuçtan önce)
14. Pozitif POI tablosu 5.4a koduyla aynı fonksiyondan (`yerlesim_pozitif_calistir.pozitif_tablolari`) alınır; sayılar 5.4a sayılarıyla kodda karşılaştırılır, uyuşmazlıkta çalışma durur. (karar zamanı: sonuçtan önce)
15. LightGBM kurulumu `pip install --no-deps --only-binary=:all: lightgbm` ile bir kez denendi (bağımlılık sürümleri değişmesin diye). (karar zamanı: sonuçtan önce)
16. Histogram: [0, en büyük skor] aralığında 20 eşit genişlikte bin; doğrusal ve log ölçek. (karar zamanı: sonuçtan önce)
17. Ara sonuçlar git dışı önbelleğe yazılır; önbellek anahtarı özellik adları, seed'ler, motor ve veri toplamını içerir. (karar zamanı: sonuçtan önce)
18. Düzeltilmiş AUC 1'i aşarsa kırpılmaz, değer ve "bu c SCAR ile uyumsuz" uyarısıyla yazılır (hesaplama aynıdır; yalnızca gösterim). (karar zamanı: sonuçtan sonra)
19. İsabet farkının blok bootstrap aralığı 0'ı içeriyorsa raporda "aralık uyarısı" yazılır; eşik kararı nokta değerle verilmeye devam eder (eşik dosyası değişmedi). (karar zamanı: sonuçtan sonra)
20. Lojistik katsayı işareti ihlali varsa raporda ayrı uyarı satırı yazılır (kod tablosu zaten ihlali sayıyordu). (karar zamanı: sonuçtan sonra)
21. Düzeltme 1 (değerlendirici Tur 1, RED; yalnızca rapor metni ve rapor üretici kod): Özet'e model − nüfus farkı, PR-AUC ve katlama içi karşılaştırma, "eşik 3 geçildi = özgü katkı kanıtlandı" okumasına karşı cümle; karma skor açıklaması ve `katki_*` sınırlılığı; kalite notunun 5.3-5.9 ve 8.1-8.2'ye eklenmesi; fark tablosuna nokta fark; rapor üretici kodun iş türünden bağımsızlaştırılması (ertelenen iş türleri 5.4a veri dosyasından, başka iş türünün raporu `reports/model-faz5-yerlesim.md` üzerine yazılmaz). Model yeniden eğitilmedi; skorlar, ölçütler ve eşik kararları değişmedi. (karar zamanı: sonuçtan sonra)
22. `aciklama.karma_skor` alanı (katlama başına tür, hücre sayısı, ilk %10 hücre sayısı) JSON'a eklendi; mevcut parquet'teki `kat_res6` ve `skor_ana` sütunlarından hesaplandı. (karar zamanı: sonuçtan sonra)
23. Ek inceleme düzeltme 1 (değerlendirici RED, yalnızca rapor ve ek inceleme kodu): grup içi AUC için blok bootstrap aralığı eklendi (aynı çekimler); katsayıların çözücü toleransına duyarlılığı (sıkı tolerans) JSON'a ve rapora eklendi; `--asama` verilmeden çalışan komut `isik_inceleme` alanını korur (girdi parmak izi değiştiyse uyarıp yeniden hesaplar); commit kimlikleri güncellendi. Analiz 1-5, nokta değerler ve ana model değişmedi. (karar zamanı: sonuçtan sonra)
24. Ek inceleme (Bölüm 13; `tasks/faz5-yerlesim-b-isik.md`, karar 39): 7 analiz önceden sabitlendi ve hepsi raporlandı; `isik_inceleme` JSON alanı eklendi; model yeniden eğitilmedi, parquet değişmedi. Analiz 5'te "log dönüşümsüz" yalnızca `isik` için uygulandı (`nufus` log1p'li kaldı); bu, görev metninin yorumudur. C = 1 sabit (5.4b'de C iç döngüde seçilir). (karar zamanı: sonuçtan sonra)
**Kod değişikliği beyanı (düzeltme 1, madde 7).** `tools/yerlesim.py` ilk tam çalıştırmadan yaklaşık bir dakika sonra (12:44) bir kez daha değiştirildi. Bildiğim değişiklik tek satırdır: ablasyon bölümünde "tam" satırına `final_tur` alanının eklenmesi (`abl[0]["final_tur"] = s_ana["final_tur"]`); bu, ablasyon tablosunun "Final tür" sütununu "tam" satırı için doldurur (ilk raporda "-" idi). Hesaplamaya dokunmaz. İç içe CV sonuçları ilk çalıştırmada önbelleğe yazılmıştı (önbellek dosyalarının zamanı 12:41-12:42, kodun değiştiği 12:44'ten önce) ve ikinci çalıştırma bunları yeniden kullandı; yalnızca bootstrap (aynı seed) ve türetilen tablolar yeniden hesaplandı. İlk çalıştırmanın JSON ve parquet kopyasını saklamadım, bu yüzden iki çalıştırma arasında bayt düzeyinde karşılaştırma gösteremem. İlk raporu okuduğumda gördüğüm ana değerler (model 0,370; yalnızca-nüfus 0,366; yalnızca-merkezilik 0,341; blok çözünürlüğü 5: 0,368; genişletilmiş 0,381; kendi hücresi çıkarılmış 0,374; ablasyon 0,337 / 0,369 / 0,368) bu raporunkilerle aynıdır; bunun ötesinde kanıtım yoktur. Dosyanın 12:44 öncesi hâlinin kopyası olmadığı için başka bir değişiklik olmadığını kanıtlayamam; hatırladığım tek değişiklik yukarıdakidir. Düzeltme 1 sırasında `tools/yerlesim.py` dosyasına ayrıca `karma_skor_bilgisi` işlevi ve `aciklama.karma_skor` alanı eklendi (hesaplamayı değiştirmez).

## 10. Yapılamayan maddeler

- Eşik 2 (yaya akışı uyumu, Adım 5.6): bu adımda ölçülmedi.
- İş türleri arası ilk %10 Jaccard: tek iş türü modellendi.
- Kafe-restoran, Ticari ofis, Yazılım ofisi: yerleşim modeli kurulmadı (ertelendi; karar 35, 37).
- Kira ve bütçe modeli: kapsam dışı (karar 8). Ciro modeli kurulmaz.
- Genişletilmiş modelde aile ablasyonu ve permutation importance bu adımın gereği değildir; yapılmadı.
- Zamansal geçerlik: tek Overture sürümü olduğu için zamansal test yapılamadı (CLAUDE.md kural 13).

## 11. Bilinmeyenler ve sınırlılıklar

- **Vekil etiket:** Mevcut işletme konumu iyi yer demek değildir; etiket yalnızca mevcut yerleşime benzerliği ölçer.
- **Aday kuralı döngüselliği:** Aday kuralı (`poi > 0` ya da `nüfus > 0`) ile etiket arasında bağ vardır. Pozitif hücreler her zaman adaydır; bu, ölçütleri şişirebilir. Ölçülmedi.
- **Zaman:** Overture tek anlık görüntüdür. Bu adım kesitseldir; gelecekteki açılışları öngörme testi değildir; özellikler ve etiketler aynı anın görüntüsüdür (zaman sızıntısı ayrıştırılamaz).
- **Kapsam:** Kısmi kapsamlı ilçeler ve analiz dikdörtgeninin kenarı; pozitif hücrelerin kısmi kapsamlı ilçe payı tüm adaylarınkinden düşüktür (5.4a). Bölgesel kapsam farkı ölçülmedi.
- **SCAR varsayımı:** π düzeltmesi, etiketlenme olasılığının hücrenin özelliklerinden bağımsız olduğunu varsayar. Overture kapsamı şehir merkezinde çevreden daha iyi olabilir; bu durumda c merkezde yüksek, çevrede düşüktür ve SCAR bozulur. Kapsam farkı merkezilikle karışır: model ve yalnızca-merkezilik temel çizgisi, gerçek yerleşim örüntüsü yerine kısmen kapsam örüntüsünü öğrenmiş olabilir. Bu bu adımda ayrıştırılamaz.
- **c aralığı:** [0,5; 1,0] bir varsayımdır, ölçüm değildir; Overture kapsamı doğrulanmadı.
- **Özgü katkı:** Özgü katkı ablasyonu yalnızca modelde kalan özgü bileşenleri kapsar; kendi kategorisinden türeyen bileşenlerin katkısı ölçülemez. Düzeltilmiş `poi` özgülüğü biçimseldir.
- **Açıklama:** Önem ölçüleri modele katkıyı gösterir, nedensellik göstermez. Final model ağaçsa hücre başına açıklama yoktur.
- **Pozitif tanımı:** 5.4a pozitif tanımı kalite eşiğinde (40/50) ve M4 marka alanı kanıtına dayanır; marka alanı doğrulanmadı; tek bir satırın etiketi değişirse eşik sonucu değişirdi. 5.4a kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması değildir.
- **Dolaylı sızıntı:** Kendi kategorisinden türeyen bileşenler çıkarılsa da nüfus, ışık ve POI yoğunluğu pozitiflerle ilişkili kalır; dolaylı ipuçları ölçülmedi.
- **Skor ölçeği:** Bölme dışı skorlar farklı katlama modellerinden gelir ve tek sıralamada birleştirilir; katlamalar arası ölçek farkı sıralamayı bulanıklaştırabilir.
- **Ağırlıklar ve kalibrasyon:** Model kalibre edilmiş olasılık üretmez; skor yalnızca göreli sıralama içindir. Yürüme eşiği (615,4 m) kuş uçuşudur; hız ve dolaşım katsayısı kalibre edilmedi.
- **Aralıklar:** Blok bootstrap aralıkları blok sayısı (çözünürlük 6) sınırlı olduğu için geniş olabilir; aralık yalnızca örnekleme belirsizliğini gösterir, veri kapsamı veya etiket hatasını içermez.

## 12. Testler, kontroller ve dosyalar

- Test: 601 geçti (`.venv/Scripts/python.exe -m pytest -q`; ek inceleme ve düzeltmesi için `tests/test_yerlesim_isik.py` 28 test; diskteki rapor = kod çıktısı testleri dahil; `isik_inceleme` alanı yoksa disk testi atlamaz, hata verir).
- Ad taraması (`tools/ad_taramasi.py`): Bu görevde yazılan ya da değiştirilen dosyalarda bulgu yok. Araç genel olarak başka 10 eski dosyada 20 ad-konum bulgusu veriyor (kaynağı bu görevle ilgisiz; araç değiştirilmedi).
- Korunan dosyaların SHA-256 karşılaştırması (önce/sonra): Korunan dosyaların (6 endeks parquet, 4 profil, `models/agirliklar.json`, `reports/endeks-ilk20-ilceler-istanbul.md`, 5.4a kontrol tabloları ve yedeği, `models/yerlesim_pozitif_*`) ve ikinci kaynak görevinin dosyalarının SHA-256 değeri önce ve sonra aynı; `features/yerlesim_istanbul_market.parquet` SHA-256 değeri ek inceleme ve düzeltmesi öncesi ve sonrası aynı (f7036dea…eca41); `models/yerlesim_istanbul_market.json` HEAD sürümüne göre yalnızca `isik_inceleme` alanı (ve ona ait yeni alt alanlar) eklendi, `dis_kontrol` metinleri güncellendi.
- LightGBM kurulumu: `pip install --no-deps --only-binary=:all: lightgbm` bir kez denendi ve kuruldu (lightgbm 4.7.0, Windows tekerlek dosyası); `pip freeze` önce/sonra karşılaştırması: tek fark `lightgbm==4.7.0` satırının eklenmesi (68 satır -> 69 satır), mevcut hiçbir paketin sürümü değişmedi; başka paket kurulmadı; HistGradientBoostingClassifier yedeği kullanılmadı (kod yolu testlidir).
- Depoya girecek: `tools/yerlesim.py`, `tools/yerlesim_calistir.py`, `tools/yerlesim_rapor.py`, `tools/dogrulama.py` (eklemeler), `tests/test_yerlesim.py`, `tests/test_dogrulama_yerlesim.py`, `tools/yerlesim_isik.py`, `tests/test_yerlesim_isik.py`, `models/yerlesim_istanbul_market.json`, `reports/model-faz5-yerlesim.md`, `reports/yerlesim_hist_istanbul_market.png`.
- Git dışı: `features/yerlesim_istanbul_market.parquet` (h3, etiket, dış katlama, blok, bölme dışı skorlar; ana ve duyarlılık modelleri ayrı sütun), ara önbellek `data/islenmis/yerlesim_ara_*`.
- Değişmeyenler: endeks parquet dosyaları, profiller, `models/agirliklar.json`, 5.4a çıktıları. Bu adım git commit yapmaz.

## 13. Ek inceleme: gece ışığı (`isik`) katsayısının işareti (keşifsel, sonuçtan sonra)

**Etiket: keşifsel inceleme; 5.4b sonuçları görüldükten sonra yapıldı.** Kullanıcı kararıyla (karar 39) ve analizler çalıştırılmadan önce sabitlenen görev dosyasıyla (`tasks/faz5-yerlesim-b-isik.md`, commit 015354c, 2026-12-15) yapıldı. 5.4b sonuç dosyaları 4c97882 ile commit edilmişti; bu inceleme ondan sonra yapıldı. Ana model, skorlar, eşik kararları, endeks, ağırlıklar ve profil işaretleri değişmedi; model yeniden eğitilmedi. Bulgular tanımlayıcıdır, neden açıklaması değildir. Görev dosyasındaki 7 analizin hepsi raporlanmıştır.

**Komut (yalnızca ek inceleme; model yeniden eğitilmez, yalnızca `isik_inceleme` alanını yazar):** `python tools/yerlesim_calistir.py --sehir istanbul --is-turu market --asama isik`; ardından `--asama rapor`. `--asama` verilmeden çalıştırılan komut (hepsi) `isik_inceleme` alanını SİLMEZ: girdi (özellikler, etiket, bloklar, dış katlama) değişmediyse korur, değiştiyse uyarı verip yeniden hesaplar. Bu sürümün commit kimliği dosyanın içinde yer alamaz; `git log -- reports/model-faz5-yerlesim.md` ile görülür.

**Soru:** Market modelinde `isik` katsayısı 5/5 katlamada negatif, profil işareti "+" (Bölüm 5.6). İşaret `isik` tek başına da mı negatif, yoksa yalnızca `nufus` (ve `poi`) hesaba katılınca mı?

**Yöntem:** lojistik regresyon (C = 1, L2), log1p + standartlaştırma (analiz 5'te yalnızca `isik` için log1p yok; `nufus` log1p'li kalır), 5.4b'nin dış katlamaları (her katlamada katsayı o katlamanın eğitim verisinden), tüm aday hücreler (18.071 hücre, 4.085 pozitif) üzerinde blok bootstrap (çözünürlük 6, 105 blok, 1.000 çekim, geçerli 1.000, seed 20261215, yüzde 95 aralık). Katsayılar standartlaştırılmış özellik başınadır (log1p'li ölçekte; analiz 5 hariç). 5.4b'de C iç döngüde seçildiği için 5.6'daki katsayılarla küçük farklar olur; iki değer kümesi yan yana verilmiştir. `nufus`: ana modeldeki `nufus` özelliği; `poi`: düzeltilmiş `poi` (kendi pozitif POI sayımı çıkarılmış).

### 13.1 `isik` katsayısı: analiz 1-5

| Model | Kat 0 | Kat 1 | Kat 2 | Kat 3 | Kat 4 | Negatif katlama | Tüm veri | Bootstrap aralığı |
|---|---|---|---|---|---|---|---|---|
| 1. Tek değişkenli: yalnızca `isik` | 2,505 | 2,581 | 2,636 | 2,556 | 2,741 | 0/5 | 2,608 | [2,349; 2,872] |
| 2. Nüfus kontrollü: `isik` + `nufus` | 0,264 | 0,102 | 0,116 | 0,149 | 0,152 | 0/5 | 0,157 | [-0,146; 0,447] |
| 3. POI kontrollü: `isik` + düzeltilmiş `poi` | 0,359 | 0,314 | 0,234 | 0,376 | 0,344 | 0/5 | 0,324 | [0,039; 0,590] |
| 4. Tam: `isik` + `nufus` + `poi` | -0,472 | -0,616 | -0,691 | -0,596 | -0,597 | 5/5 | -0,600 | [-0,916; -0,246] |
| 5a. Tek değişkenli, `isik` log dönüşümsüz (yalnızca standartlaştırılmış) | 1,591 | 1,598 | 1,687 | 1,602 | 1,729 | 0/5 | 1,642 | [1,472; 1,797] |
| 5b. Nüfus kontrollü, `isik` log dönüşümsüz (`nufus` log1p'li kalır) | 0,209 | 0,128 | 0,125 | 0,163 | 0,159 | 0/5 | 0,156 | [0,029; 0,286] |
| Karşılaştırma: 5.6 ana model (`nufus` + `isik` + `poi`, C iç döngüde seçilir) | -0,492 | -0,616 | -0,719 | -0,622 | -0,624 | 5/5 | - | - |

**Çözücü toleransı:** Katsayıların üçüncü ondalığı çözücü toleransına bağlıdır. Tablodaki "tüm veri" değerleri scikit-learn varsayılan toleransıyla (1e-4) hesaplandı; aynı veriden sıkı toleransla (tol = 1e-10) hesaplanan değerler biraz farklıdır: örneğin tam modelde `isik` -0,600 (varsayılan) ve -0,594 (sıkı), nüfus kontrollü modelde 0,157 ve 0,160; tüm katsayılarda en büyük fark 0,006 (model 4). Tüm katsayılarda işaret aynıdır. Bu nedenle üçüncü ondalığa anlam yüklenmemelidir; bootstrap aralıkları ve katlama katsayıları varsayılan toleransla hesaplandı.

**Aynı modellerde diğer özelliklerin katsayıları (tüm veri; bootstrap aralığı):**

| Model | Özellik | Katsayı (tüm veri) | Bootstrap aralığı |
|---|---|---|---|
| 2 | nufus | 3,490 | [2,946; 4,027] |
| 3 | poi | 2,364 | [2,056; 2,685] |
| 4 | nufus | 2,540 | [1,912; 3,096] |
| 4 | poi | 1,418 | [1,194; 1,706] |
| 5b | nufus | 3,413 | [2,934; 3,904] |

### 13.2 Nüfusa göre 10 eşit büyüklükte grupta `isik` (analiz 6)

| Grup | `nufus` aralığı | Hücre | Pozitif | Pozitif oranı | `isik` grup içi AUC | AUC bootstrap aralığı (sonradan eklendi) | Aralık 0,5'i içeriyor mu | Yön (nokta) |
|---|---|---|---|---|---|---|---|---|
| 1 | 0,0 – 31,8 | 1.808 | 6 | %0,3 | 0,568 | [0,276; 0,917] (989/1.000 çekim) | evet | düz (> 0,5) |
| 2 | 31,8 – 99,0 | 1.807 | 3 | %0,2 | 0,742 | [0,250; 0,994] (949/1.000 çekim) | evet | düz (> 0,5) |
| 3 | 99,0 – 255,8 | 1.807 | 19 | %1,1 | 0,557 | [0,452; 0,659] | evet | düz (> 0,5) |
| 4 | 255,8 – 633,4 | 1.807 | 20 | %1,1 | 0,504 | [0,399; 0,586] | evet | düz (> 0,5) |
| 5 | 633,6 – 1807,6 | 1.807 | 80 | %4,4 | 0,517 | [0,454; 0,581] | evet | düz (> 0,5) |
| 6 | 1807,9 – 4956,4 | 1.807 | 142 | %7,9 | 0,534 | [0,472; 0,599] | evet | düz (> 0,5) |
| 7 | 4957,1 – 10657,0 | 1.807 | 373 | %20,6 | 0,560 | [0,511; 0,607] | hayır | düz (> 0,5) |
| 8 | 10664,7 – 18008,2 | 1.807 | 775 | %42,9 | 0,525 | [0,485; 0,563] | evet | düz (> 0,5) |
| 9 | 18010,4 – 27560,3 | 1.807 | 1.173 | %64,9 | 0,563 | [0,506; 0,618] | hayır | düz (> 0,5) |
| 10 | 27561,0 – 81653,0 | 1.807 | 1.494 | %82,7 | 0,520 | [0,490; 0,565] | evet | düz (> 0,5) |

AUC özeti (10 grup): en küçük 0,504, ortanca 0,545, en büyük 0,742 (grup 2, yalnızca 3 pozitif); 0,5'in altında 0 grup, üstünde 10 grup. Gruplar `nufus` sırasına göre eşit büyüklükte bölünür; eşit `nufus` değerinde sıra hücre dizinine göredir (hiçbir sınırda eşit değer bölünmedi). Grup içi AUC için %95 blok bootstrap aralığı **değerlendirici isteğiyle sonradan eklendi** (aynı çekimler: 1.000 çekim, seed 20261215; bir çekimde grupta pozitif ya da etiketsiz hücre yoksa o çekim o grup için atlanır, geçerli çekim sayısı 1.000'in altındaysa tabloda yazılıdır). Aralığı 0,5'i içeren grup sayısı 8/10; içermeyen gruplar: 7, 9. Düşük `nufus` gruplarında pozitif sayısı azdır.

### 13.3 `isik`, `nufus`, `poi` arası Spearman (analiz 7; tüm aday hücreler)

| Çift | Spearman |
|---|---|
| `isik` – `nufus` | 0,900 |
| `isik` – `poi` | 0,890 |
| `nufus` – `poi` | 0,934 |

### 13.4 Bulgular (tanımlayıcı) ve yorum

- `isik` katsayısı: yalnızca `isik` modelinde pozitif (5/5 katlama); `nufus` eklenince pozitif (5/5 katlama; bootstrap aralığı 0'ı içeriyor); düzeltilmiş `poi` eklenince pozitif (5/5 katlama); `nufus` ve `poi` birlikte eklenince negatif (5/5 katlama).
- Tek değişkenli modele göre `isik` işareti 4. modelde değişiyor.
- `isik` log dönüşümsüz: yalnızca `isik` modelinde pozitif (5/5 katlama); `nufus` kontrollü modelde pozitif (5/5 katlama) (log1p'li karşılıkları: pozitif ve pozitif; `nufus` kontrollü modelde bootstrap aralığı log1p'li `isik` ile 0'ı içeriyor, log dönüşümsüz `isik` ile içermiyor).
- Nüfus gruplarında `isik` grup içi AUC'si (nokta değer) 10 grubun 10'unda 0,5'in üstünde, 0 grubunda altında (en küçük 0,504, en büyük 0,742). Ancak bootstrap aralığı 0,5'i içeren grup sayısı 8/10; bu gruplarda AUC'nin 0,5'ten ayrıldığı söylenemez. En büyük değer (0,742) yalnızca 3 pozitifli gruptan (grup 2) gelir.
- `isik`, `nufus` ve `poi` arasındaki Spearman değerleri 0,90, 0,89 ve 0,93.

**Neden: bilinmiyor.** Bu incelemede işaretin neden değiştiği ayrıştırılmadı; yukarıdakiler yalnızca gözlenen desenlerdir.

**Hipotez (sınanmadı):** `isik`, `nufus` ve `poi` arasındaki yüksek sıra ilişkisi (Spearman mutlak değer 0,89-0,93) altında, `isik`'in diğer ikisi hesaba katıldıktan sonra kalan bilgisinin işareti, tek değişkenli ilişkinin işaretinden farklı olabilir. Bu raporda sınanmadı (kısmi ilişki ya da ortak doğrusallık tanısı yapılmadı).

**Hipotez (sınanmadı):** Ters işaretin yalnızca `nufus` ve `poi` birlikte modelde iken görülmesi, iki kontrolün birlikte `isik` ile ilişkili bilgiyi taşıdığıyla uyumlu olabilir; bu ayrıca sınanmadı (kontrol sırası ve alt kümeleri bu incelemenin kapsamı dışındadır).

**Sınırlılıklar (ek inceleme):** Keşifsel ve sonuçtan sonra yapılmıştır; tek bir veri kümesi, tek bir blok bölümü ve tek bir C değeri (1) kullanıldı. Aralıklar yalnızca blok örnekleme belirsizliğini gösterir. Katsayı işareti özelliklerin dönüşümüne ve modeldeki diğer özelliklere göre değişebilir (analiz 5 yalnızca iki modelde `isik` log dönüşümünü kaldırdı). Vekil etiket, aday kuralı döngüselliği ve Overture kapsamı sınırlılıkları (Bölüm 11) aynen geçerlidir. `isik` değerinin ölçüm ve hücreye indirgeme sınırlılıkları bu incelemede ele alınmadı. Ağaç modelinin `isik` kullanımı bu incelemenin konusu değildir.

Not (market): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.
