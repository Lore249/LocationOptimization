# Faz 5 — Adım 5.4: vekil etiketli yerleşim modeli (İstanbul) — TASLAK

**Durum: ONAYLI (kullanıcı, 2026-12-10).** Onay kapsamı: (a)–(g) maddeleri, kullanıcının 6 eki, yöneticinin 3 teknik noktası (ayar seçiminde PR-AUC, küçük sabit ızgaralar, model türünün iç döngüde seçimi) ve kullanıcının 2 son eki (özgü bileşen kalmazsa (iii) modeli; iç katlamada az pozitif durumu).
- Commit'i yönetici yapar; ajan yapmaz.
- 5.4a, düzeltme 1'in 3. tur denetimi ve düzeltme 2 kapanmadan başlamaz.

Ajan: model-ajani (gerekirse hesaplama-ajani). Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: `reports/rapor4.md` Adım 5.4; `tasks/kararlar-faz5.md` (özellikle 8, 10, 13, 24, 28, 29); `tasks/faz5-esikler.md` (commit `2fbe531` ve `7ac7d2e`, sonuçlardan önce); `tasks/kapi-kontrol-listesi.md` Kapı 5.

## Amaç
Her iş türü için **vekil etiketli** bir yerleşim modeli kurmak. Model, "mevcut işletmelerin bulunduğu hücrelere benzeyen hücreler" sıralamasını üretir. Modeli mekânsal blok doğrulamayla sınamak. Modelde kalan iş türüne özgü bileşenlerin katkısını ablasyonla ölçmek (karar 29).
Bu bir makullük testidir, kanıt değildir. Ciro, satış veya talep tahmini değildir.

## Kapsam ve yasaklar
- Şehir: İstanbul. Kod `--sehir` parametresi alır (CLAUDE.md kural 12). Sakarya Faz 6.3'te.
- **Kira ve bütçe yok** (karar 8). Ciro modeli yok. Siyasi veri yok.
- Ağırlıklar ve endeks dosyaları (`features/endeks_istanbul_*.parquet`) değişmez. Bu adım yalnızca yeni dosyalar üretir.
- Eşikler `tasks/faz5-esikler.md` dosyasındadır ve değiştirilmez.

## İki aşama
- **5.4a: Pozitif tanımı ve kalite.** Bu aşamadan sonra durulur. Degerlendirici denetler; kullanıcı kontrol tablosunu inceler.
- **5.4b: Model, doğrulama, ablasyon.** Yalnızca 5.4a'da kalitesi yeterli bulunan iş türleri için yapılır.

## 5.4a — Pozitif tanımı ve 50 örnek kalite kontrolü
1. Her iş türü için pozitif kategori kümesini Overture `taxonomy.primary` / `basic_category` değerleriyle yaz. Başlangıç önerisi aşağıda; ajan, verideki gerçek kategori adlarını listeleyip kesinleştirir:
   - market: Faz 5 market endeksinde rakip olarak sayılan market kategorileri (formatlar birleşik; format kırılımı ayrıca raporlanır).
   - kafe-restoran: kafe ve restoran kategorileri (endeks profilindeki küme).
   - ticari ofis: `corporate_or_business_office`, `coworking_space`.
   - yazılım ofisi: `software_development` ve yazılım profilindeki sektör kümesi.
2. **Etiket:** Bir aday hücre (`aday_f5`, karar 24), içinde en az bir pozitif POI varsa pozitiftir. Diğer aday hücreler etiketsizdir (pozitif-etiketsiz öğrenme, PU). Etiketsiz hücre negatif değildir.
3. **50 örnek kontrol:** Her iş türünün pozitif POI'lerinden sabit seed'le (20261210) 50 kayıt seç. Ajan her kaydı ad, kategori ve güven alanına bakarak "uygun / şüpheli / uygun değil" diye etiketler ve gerekçesini yazar.
   - **Kalite eşiği** (sonuçlardan önce sabit): en az 40/50 "uygun" (%80) ise iş türü devam eder. Altındaysa ertelenir ve kullanıcıya sorulur.
4. **Kullanıcı kontrol tablosu** (ayrı dosya, kolay okunur): `reports/yerlesim-pozitif-kontrol-istanbul.md`
   - Her iş türü için ayrı bölüm.
   - Bölümde "şüpheli" ve "uygun değil" satırlarının hepsi yer alır. Ayrıca "uygun" satırlardan sabit seed'le (20261211) seçilmiş 10 satır bulunur.
   - Sütunlar: no, işletme adı, Overture kategorisi, güven, ajan etiketi, kısa gerekçe (en çok bir cümle). Kullanıcı kararı için boş bir "Kullanıcı" sütunu bırakılır.
   - Mutlak yol yok, koordinat yok. Satırlar kısa tutulur.
   - Kullanıcının kararı ajanın etiketinden farklıysa kullanıcının kararı geçerlidir. Kalite kararı kullanıcı kontrolünden sonra kesinleşir.
5. Pozitif POI sayısı, pozitif hücre sayısı, etiketli oran (π_lab) ve kısmi kapsamlı ilçelerdeki payı raporla.
6. **Sızıntı ön listesi:** Her iş türü için, sızıntı kuralı (5.4b madde 2a) nedeniyle modelden çıkacak bileşenleri ve modelde kalacak özgü bileşenleri bu aşamada listele. Ortak/özgü ayrımı `tools/endeks_ozgu.py` sütun eşitliği kuralıyla yapılır.
7. Çıktılar: `reports/model-faz5-yerlesim-pozitif.md`, `reports/yerlesim-pozitif-kontrol-istanbul.md` (ve gerekirse `models/yerlesim_pozitif_istanbul.json`).

## 5.4b — Model
1. **Özellikler:** Profil bileşenleri (nüfus, ışık, ulaşım, POI, kategori sayımları; hepsi 615,4 m eşiğinde). Kafe için `rakip_huff` kullanılmaz (karar 10). İlçe kimliği özellik olarak kullanılmaz.
2. **Kendi işletmesi sızıntısının çıkarılması:**
   - (a) Değerlendirilen iş türünün kendi pozitif kategorisinden türeyen özellikler (rakip, kümeleşme ve sektör sayımları gibi) modelden tamamen çıkarılır (model-ajani kuralı: döngüsellik).
   - (b) `poi_10dk` yerine "`poi_10dk` eksi iş türünün kendi kategorisi" kullanılır. Bu, yalnızca-merkezilik temel çizgisiyle aynı tanımdır; karşılaştırma bu sayede adil olur.
   - (c) Duyarlılık için hücrenin kendi tüm POI'leri de çıkarılarak model yeniden kurulur ve fark raporlanır. Emsal: `features/poi_market_haric_istanbul.parquet` yaklaşımı.
   - (d) Raporda iş türü başına iki liste tablo olarak verilir: **sızıntı kuralı nedeniyle modelden çıkan özgü bileşenler** ve **modelde kalan özgü bileşenler**.
3. **Modeller:**
   - Önce lojistik regresyon (scikit-learn; standartlaştırılmış özellikler, sabit seed).
   - Sonra LightGBM kurulumu `.venv` içine denenir (MIT lisanslı, ücretsiz). Kurulamazsa scikit-learn `HistGradientBoostingClassifier` kullanılır. Kurulum sonucu raporda yer alır.
4. **İşaret kısıtları:** Profildeki `isaret` alanına uyulur.
   - Lojistikte katsayı işareti kontrol edilir; ihlaller tablo olarak raporlanır, gizlenmez.
   - Ağaç modelinde monoton kısıt kullanılır: "+" → 1, "−" → −1. Kümeleşme bileşenleri (C/D formu, karar 28) 0 olur; gerekçe raporda.
5. **Mekânsal blok çapraz doğrulama (iç içe):**
   - **Dış döngü:** `tools/dogrulama.py` içindeki `blok_ata` (ana çözünürlük 6, duyarlılık 5) ve `katlama_ata` (5 katlama, seed 20261208). Rastgele bölme kullanılmaz. Raporlanan bütün ölçütler dış döngünün bölme dışı (out-of-fold) tahminlerinden hesaplanır.
   - **İç döngü (hiperparametre ve model türü seçimi):** Her dış katlamada yalnızca eğitim blokları kullanılır. Bu bloklar `katlama_ata` ile 3 iç katlamaya bölünür (seed 20261209). Hiperparametreler iç katlamaların ortalama PR-AUC'si ile seçilir. **Dış test bloğu ayar ya da seçim için hiçbir aşamada kullanılmaz.**
   - **Sabit aday ızgaraları** (sonuçlardan önce sabit):
     - lojistik: C ∈ {0,01; 0,1; 1; 10}.
     - ağaç: öğrenme hızı ∈ {0,05; 0,1}, yaprak sayısı üst sınırı ∈ {15; 31}, yapraktaki en az örnek ∈ {20; 100}.
   - **Final model türü** (lojistik ya da ağaç) da iç döngüde aynı ölçütle seçilir. İki türün dış döngü ölçütleri de raporlanır.
   - **Az pozitif kuralı:** Bir dış katlamadaki iç katlamalardan herhangi birinde pozitif hücre sayısı 30'un altındaysa, o dış katlamada iç seçim yapılmaz. Varsayılan ayarlar kullanılır:
     - lojistik: C = 1;
     - ağaç: öğrenme hızı 0,1, yaprak sayısı üst sınırı 31, yapraktaki en az örnek 20 (scikit-learn varsayılanları);
     - model türü: lojistik.
     
     Kuralın hangi iş türü ve hangi katlamada uygulandığı raporda tablo olarak yazılır.
   - Her dış katlamada seçilen ayarlar raporlanır.

## Ölçütler (tools/dogrulama.py'ye eklenir, testli)
- **İlk %10 isabeti** (`tasks/faz5-esikler.md` tanımı; sınırdaki eşit skorlar kesirli dağıtılır) ve **lift** (isabet / 0,10).
- **PR-AUC** (average precision) ve bunun π_lab'a oranı.
- **π duyarlılığı:** Etiketsiz hücrelerin bir kısmı gerçekte pozitif olabilir, çünkü Overture kapsamı doğrulanmadı.
  - Etiket sıklığı c = P(etiketli | gerçek pozitif) için kullanılan aralık c ∈ [0,5; 1,0], yani π ∈ [π_lab; 2·π_lab]. **Bu aralık bir varsayımdır, ölçüm değildir.**
  - Gerekçe: c = 1 tam kapsam demektir; c = 0,5 pozitiflerin yarısının veride eksik olduğu kötümser durumdur.
  - AUC ve PR-AUC bu aralığın uçlarında ve ortasında π düzeltmesiyle raporlanır.
  - π düzeltmesi SCAR varsayımına dayanır (Bölüm "Bilinmeyenler"). Aralık sonuçlardan önce bu dosyada sabittir.
- **AUC** ve blok bootstrap aralıkları (`permutasyon_temel` mevcut).
- **İş türleri arası ilk %10 örtüşmesi:** Her iş türü çifti için modellerin ilk %10 hücre kümeleri arasındaki Jaccard (kesişim / birleşim).
- **Endeksle uyum:** Her iş türü modelinin bölme dışı skoru ile aynı iş türünün endeks puanı arasındaki Spearman (aday hücreler). Market modeli market endeksinin üç formatıyla ayrı ayrı karşılaştırılır.
  - Raporda şu açıklamayla yorumlanır: Model, iş türünün kendi kategorisinden türeyen özellikleri (rakip, kümeleşme, sektör sayımı) kullanmaz; endeks ise bunları kullanır. Bu nedenle Spearman düşük çıkabilir. Düşük değer tek başına modelin ya da endeksin hatalı olduğunu göstermez.

## Temel çizgiler (aynı bölmeler, aynı etiket)
- Rastgele (beklenti 0,10; ayrıca `permutasyon_temel`).
- Yalnızca-nüfus ve yalnızca-merkezilik, `tasks/faz5-esikler.md` tanımlarıyla (615,4 m).
- Eşik kararı iş türü başına yazılır: "geçti / geçmedi / yapılamadı". Bu ifade başarı ya da kanıt anlamına gelmez.

## Açıklama ve ablasyon
- **Dil:** Açıklamalarda "modele en çok katkı veren özellikler" ifadesi kullanılır. Nedensel dil kullanılmaz ("X yerleşimi artırır", "X'in etkisi" gibi ifadeler olmaz).
- **Permutation importance:** Bölme dışı veride, `sklearn.inspection.permutation_importance` ile; sabit seed, en az 10 tekrar. Başlık: "Modele en çok katkı veren özellikler (permutation importance)".
- **Hücre başına modele en çok katkı veren üç özellik:** Lojistik modelde katsayı × standart değer katkısı. SHAP yok. **Final model ağaç çıkarsa hücre başına açıklama verilmez; bu, sınırlılık olarak yazılır.**
- **Özellik ailesi ablasyonu:** Her aile (talep, refah, hareketlilik, ulaşım, kümeleşme vb.) çıkarılıp model yeniden eğitilir; iç döngü seçimi her seferinde yeniden yapılır. İlk %10 isabeti, PR-AUC ve sıralama değişimi (Spearman, ilk %10 örtüşmesi) tablo olarak verilir.
  - Mevcut `ablasyon_agirliklari` skor ağırlığı içindir; özellik ablasyonu yeni yazılır.
- **İş türüne özgü bileşen ablasyonu (karar 29):** Ortak/özgü ayrımı `tools/endeks_ozgu.py` sütun eşitliği kuralıyla yapılır. Üç model karşılaştırılır: (i) tam model, (ii) yalnızca ortak bileşenler, (iii) yalnızca **modelde kalan** özgü bileşenler. (i) ile (ii) arasındaki fark "modelde kalan özgü bileşenlerin katkısı" olarak raporlanır.
  - Rapora açıkça yazılacak: **Özgü katkı ablasyonu yalnızca sızıntı kuralından sonra modelde kalan özgü bileşenleri kapsar. İş türünün kendi kategorisinden türeyen kümeleşme bileşeninin katkısı bu modelde ölçülemez.**
  - Sızıntı kuralından sonra bir iş türünde hiç özgü bileşen kalmazsa (iii) modeli kurulmaz. Raporda "yapılamadı" yazılır ve nedeni belirtilir. Bu durumda (i)–(ii) farkı da "ölçülemedi" olarak yazılır.
- Ayrıca skor dağılımının histogramı (Kapı 5) üretilir.

## Bilinmeyenler ve sınırlılıklar (raporda zorunlu)
- **Vekil etiket:** Mevcut işletme konumu iyi yer demek değildir; etiket yalnızca mevcut yerleşime benzerliği ölçer.
- **Aday kuralı döngüselliği:** Aday kuralı (`poi > 0`) ile etiket arasında bağ var. Pozitif hücreler her zaman adaydır; bu, ölçütleri şişirebilir.
- **Zaman:** Overture tek anlık görüntüdür. Bu adım kesitseldir; gelecekteki açılışları öngörme testi değildir (CLAUDE.md kural 13 uyarınca zamansal test iddia edilmez).
- **Kapsam:** Kısmi kapsamlı ilçeler ve analiz dikdörtgeninin kenarı.
- **SCAR varsayımı:** π düzeltmesi, etiketlenme olasılığının hücrenin özelliklerinden bağımsız olduğunu varsayar (SCAR: Selected Completely At Random). Overture kapsamı şehir merkezinde çevreden daha iyi olabilir. Bu durumda c merkezde yüksek, çevrede düşüktür ve SCAR bozulur. Kapsam farkı merkezilikle karışır: model ve yalnızca-merkezilik temel çizgisi, gerçek yerleşim örüntüsü yerine kısmen kapsam örüntüsünü öğrenmiş olabilir. Bu etki bu adımda ayrıştırılamaz.
- **c aralığı:** [0,5; 1,0] bir varsayımdır, ölçüm değildir; Overture kapsamı doğrulanmadı.
- **Özgü katkı:** Özgü katkı ablasyonu yalnızca modelde kalan özgü bileşenleri kapsar; kümeleşmenin katkısı ölçülemez (bkz. "Açıklama ve ablasyon").
- **Açıklama:** Önem ölçüleri modele katkıyı gösterir, nedensellik göstermez. Final model ağaçsa hücre başına açıklama yoktur.

## Çıktılar
- Kod: `tools/yerlesim.py`, `tools/yerlesim_calistir.py` (+ testler), `tools/dogrulama.py` eklemeleri (+ testler).
- Veri (git dışı): `features/yerlesim_istanbul_{is_turu}.parquet` (h3, bölme dışı skor, kat, blok).
- Model özeti: `models/yerlesim_istanbul_{is_turu}.json` (ölçütler, temel çizgiler, seçilen ayarlar, ablasyon, permutation importance, kurulum notu).
- Raporlar:
  - `reports/model-faz5-yerlesim-pozitif.md` ve `reports/yerlesim-pozitif-kontrol-istanbul.md` (5.4a);
  - `reports/model-faz5-yerlesim.md` (5.4b; iş türü bölümleri, eşik tablosu, Jaccard ve endeks Spearman tabloları, histogramlar).

## Kısıtlar
- `.venv/Scripts/python.exe -m pytest -q` geçmeli.
- Raporlarda mutlak yerel yol yok; "başarılı" yok; nedensel dil yok; her sıralama iddiasında aralık ve sınırlılık var.
- `data/firma/` ve uzman anahtarları açılmaz. **Ajan git commit yapmaz.** Git Bash'te `C:\` biçiminde yol yok.
- Bu görev dosyası (kalite eşiği, c aralığı, hiperparametre ızgaraları dahil) 5.4 sonuçlarından önce yönetici tarafından commit edilir.

## Başarı ölçütü (iş tamamlanma ölçütü; sonuç değerlendirmesi değil)
- **5.4a:** pozitif tanımları, 50 örnek tabloları, kullanıcı kontrol tablosu, sızıntı ön listesi ve kalite kararı raporda; degerlendirici KABUL; kullanıcı kontrolü tamamlandı.
- **5.4b:** her iş türü için şunlar raporda; degerlendirici KABUL:
  - bölme dışı ölçütler (iç içe blok CV ile);
  - üç temel çizgi ve eşik tablosu;
  - Jaccard ve endeks Spearman tabloları;
  - permutation importance;
  - aile ve özgü bileşen ablasyonu;
  - çıkan ve kalan özgü bileşen listeleri.
