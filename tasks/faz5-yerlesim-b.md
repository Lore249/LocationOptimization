# Faz 5 — Adım 5.4b: yerleşim modeli, yalnızca market (İstanbul)

Durum: ONAYLI (kullanıcı, 2026-12-15). 5.4b sonuçlarından önce yönetici commit eder.
Ajan: model-ajani. Denetim: degerlendirici.

## Dayanak (bağlayıcı)
- `tasks/faz5-yerlesim.md` (onaylı, commit dc4b18f), **5.4b bölümü aynen uygulanır**: özellikler, sızıntı kuralı (a)–(d), lojistik → LightGBM denemesi / HistGradientBoosting, işaret kısıtları, iç içe mekânsal blok CV (dış: `blok_ata` res 6 [duyarlılık 5], `katlama_ata` 5 kat seed 20261208; iç: 3 kat seed 20261209; seçim iç PR-AUC ile), sabit ızgaralar, az pozitif kuralı, ölçütler (ilk %10 isabeti, lift, PR-AUC, π duyarlılığı c ∈ [0,5; 1,0] — varsayım, ölçüm değil), temel çizgiler, permutation importance, aile ve özgü bileşen ablasyonu, histogram, zorunlu sınırlılıklar.
- `tasks/faz5-esikler.md` (commit 2fbe531, 7ac7d2e): üç eşik ve temel çizgi tanımları; değişmez.
- `tasks/faz5-yerlesim-b-notlar.md` (onaylı notlar) ve `tasks/kararlar-faz5.md` karar 32-37.
Aşağıdakiler bu dosyalara yapılan özelleştirme ve eklerdir; çelişki olursa bu dosya geçerlidir.

## Kapsam
- **Yalnızca market** (karar 37). Kafe-restoran, ticari ofis ve yazılım ofisi için model kurulmaz; raporda üçü için "yalnızca endeks, yerleşim modeli yok (ertelendi; ikinci kaynak protokolü: `tasks/faz5-yeniden-degerlendirme.md`)" yazılır.
- Kod **iş türü parametreli**: `tools/yerlesim_calistir.py --sehir istanbul --is-turu market`. İş türüne özgü her şey (pozitif küme, kendi kategorisi, profil bileşenleri, sızıntı listesi, işaretler) parametreden ve mevcut dosyalardan (`models/profiller/*.json`, `models/yerlesim_pozitif_istanbul.json`, kural/kontrol kararı katmanı) okunur; iş türü adı kodda sabit dallanma olarak yazılmaz. Ofis ve yazılım ileride eşiği geçerse aynı kod değişmeden çalışabilmeli; bunu sınayan bir test olur (uydurma küçük veriyle başka bir iş türü parametresi).
- Kira, bütçe, ciro, siyasi veri yok. Endeks ve ağırlık dosyaları değişmez. data/firma/ açılmaz.

## Market'e özgü sabitler (sonuçlardan önce)
- **Pozitif:** 5.4a kesin market kümesi (`grocery_store`, `convenience_store`, `discount_store`, `superstore`); aday hücre (`aday_f5`) içinde en az bir pozitif POI → pozitif; diğerleri etiketsiz (PU).
- **"Kendi kategorisi" (tek cümle, sabit):** Market'in kendi kategorisi, 5.4a'da kesinleşen market pozitif kümesidir; sızıntı kuralında çıkarılan sütunlar ve "`poi_10dk` eksi kendi kategorisi" düzeltmesi yalnızca bu kümeye göre yapılır (toptan ve ad süzgecinden geçmeyen kayıtlar bu kümede değildir ve `poi_10dk` içinde kalır; raporda yazılır).
- **Sızıntı sonrası ana model özellikleri:** `nufus` (nufus_10dk), `isik`, düzeltilmiş `poi` (= yalnızca-merkezilik temel çizgisiyle aynı tanım). Çıkanlar: `rakip`, `cekim` (5.4a sızıntı listesi).
- **Önceden yazılan gözlem:** Ana model yalnızca bu üç özelliği kullandığı için iki temel çizginin (yalnızca-nüfus, yalnızca-merkezilik) birleşimine çok yakındır; eşik 3'ün (temel çizgileri geçme) bu yapıyla zor olabileceği raporda sonuçtan bağımsız olarak yazılır.
- **Duyarlılık analizi: genişletilmiş model** (kullanıcı onaylı, 2026-12-15; sonuçlardan önce tanımlandı):
  - Özellikler: dört profilin bileşenlerinden sızıntı kuralına takılmayan (türediği kategori kümesi market pozitif kümesiyle kesişmeyen) tüm sütunların birleşimi; birebir aynı sütunlar bir kez alınır, `poi` yerine düzeltilmiş `poi` kullanılır. Sütun listesi model kurulmadan önce bu kuralla kodla üretilir, sonuca göre değiştirilmez ve raporda tablo olarak verilir.
  - Aynı dış/iç bloklar, ızgaralar, az pozitif kuralı ve seçim ölçütü kullanılır. İç döngü yalnızca bu modelin kendi ayarlarını seçer.
  - **Eşik kararına ve final model seçimine girmez.** Eşik tablosu ve final model yalnızca ana modelden gelir; genişletilmiş model eşik tablosunda satır olarak yer almaz, ayrı "Duyarlılık analizi" bölümünde raporlanır.
  - Ana model bir eşiği geçmezken genişletilmiş model aynı değeri aşarsa raporda "eşik geçildi" **yazılmaz**; "duyarlılık analizinde fark var" yazılır.
- **Özgü bileşen ablasyonu:** (i) tam, (ii) ortak (nufus, isik), (iii) kalan özgü (yalnızca düzeltilmiş `poi`). Raporda yazılır: market'te `poi` özgülüğü **biçimseldir** (kendi kategorisinin `poi_10dk` payı %2,2); (i)–(ii) farkı gerçek bir iş türü farkı olarak yorumlanmaz. (iii) modeli yalnızca-merkezilik temel çizgisiyle aynı bilgiyi kullanır; fark yalnızca model uydurmasından gelir.
- **Endeksle uyum:** Spearman, market endeksinin üç formatıyla (indirim, süpermarket, mahalle market) ayrı ayrı; ayrıca model ile her formatın ilk %10 hücre kümeleri arasında Jaccard. Endeks `rakip` ve `cekim` kullandığı, model kullanmadığı için düşük çıkabileceği açıklamasıyla yorumlanır.
- **İş türleri arası Jaccard:** "yapılamadı — tek iş türü modellendi" yazılır.

## Raporda zorunlu ifadeler (karar 36, 37)
1. "Sonuçlar yalnızca market içindir; diğer iş türlerine genellenemez."
2. "Market pozitif tanımı kalite eşiğindedir (40/50) ve M4 marka alanı kanıtına dayanır" — market sonucunun geçtiği her yerde "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı" notu.
3. "İş türleri arası ayrışma sorunu (karar 29) bu adımda sınanamadı."
4. Genişletilmiş model sonuçları yalnızca "duyarlılık analizi" başlığıyla verilir; ana model eşiği geçmezse "duyarlılık analizinde fark var" dışında bir eşik ifadesi kullanılmaz.
5. 5.4a kontrol kararlarının "Claude önerisiyle, kullanıcı onaylı" olduğu; bağımsız insan doğrulaması olmadığı.
6. `tasks/faz5-yerlesim.md` "Bilinmeyenler ve sınırlılıklar" maddelerinin hepsi (vekil etiket, aday kuralı döngüselliği, zaman, kapsam, SCAR, c aralığı, özgü katkı, açıklama).

## Çıktılar
- Kod: `tools/yerlesim.py`, `tools/yerlesim_calistir.py`, `tools/dogrulama.py` eklemeleri (ilk %10 isabeti, lift, PR-AUC, π düzeltmesi) + testler (uydurma ad; işletme adı yok).
- Git dışı: `features/yerlesim_istanbul_market.parquet` (h3, bölme dışı skor, kat, blok; ana ve genişletilmiş model ayrı sütun).
- `models/yerlesim_istanbul_market.json` (ölçütler, temel çizgiler, eşik tablosu, seçilen ayarlar ve az pozitif kuralı tablosu, ablasyon, permutation importance, LightGBM kurulum notu).
- `reports/model-faz5-yerlesim.md` (yalnızca market bölümü + ertelenen üç iş türü için tek satırlık durum; eşik tablosu "geçti / geçmedi / yapılamadı"; histogram).
- Paket: LightGBM kurulumu `.venv` içine bir kez denenir (MIT, ücretsiz); sonuç raporda. Başka paket kurulmaz.

## Kısıtlar ve başarı ölçütü
- pytest geçer; diskteki rapor kod çıktısıyla aynıdır; ad taraması TEMİZ; korunan dosyalar (6 endeks parquet, 4 profil, agirliklar.json, endeks-ilk20-ilceler-istanbul.md) SHA-256 değişmez.
- Mutlak yol yok, "başarılı" yok, nedensel dil yok; her sıralama iddiasında aralık ve sınırlılık.
- Ajan commit yapmaz. Git Bash'te `C:\` yolu yok.
- İş tamamlanma: `tasks/faz5-yerlesim.md` 5.4b başarı ölçütü (market için), yukarıdaki zorunlu ifadeler ve degerlendirici KABUL.
