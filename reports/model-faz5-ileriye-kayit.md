# Faz 5, Adım 5.6 C1: bugünkü sıralamanın dondurulması (İstanbul)

<!-- EK: karar 50 -->
> **Ek (karar 50, 2026-12-18):** Bu kayıttaki üç market biçimi **tanım hatası nedeniyle yanıltıcıdır (A101, ŞOK, BİM mahalle market etiketli)**. Market için esas sıralama ikinci kayıttadır: `models/ileriye_kayit_market_tek_istanbul.json` (`reports/model-faz5-market-tek.md` bölüm 7). Bu ilk kayıt değişmedi; diğer iş türleri için geçerliliğini korur.
<!-- /EK -->

Üretici: `tools/ileriye_kayit.py`, `tests/test_ileriye_kayit.py`. Görev: `tasks/faz5-geriye-test.md` C bölümü madde 1. Çıktı: `models/ileriye_kayit_istanbul.json` (git'e girer), `data/arsiv/2026-12/` (git dışı kopyalar).
Kayıt tarihi 2026-12-16. Kayıt yazılırken HEAD: `9a8c938`; kaydın kendisi bu commit'ten sonra eklenir.

**Ne yapılmadı:** hiçbir skor yeniden hesaplanmadı, hiçbir test yapılmadı. Araç yalnızca dosyaları kopyalar, SHA-256 ve satır sayısını yazar, ilk %10 sınırını mevcut sütunlardan okur. `data/ham/overture/` altındaki 2026-10-21 arşivi açılmadı.

## Ne donduruldu
14 dosya, `data/arsiv/2026-12/` altında kaynak yollarıyla aynı alt dizinlerde. Her kopyanın SHA-256 değeri kaynağınkiyle karşılaştırıldı; var olan arşiv dosyasının üzerine yazılmaz.

| Grup | Dosya | Rol |
|---|---|---|
| 6 endeks | `features/endeks_istanbul_*.parquet` (market indirim, süpermarket, mahalle market; kafe-restoran; ticari ofis; yazılım ofisi) | skor sütunu `endeks` (ana) |
| 1 model | `features/yerlesim_istanbul_market.parquet` | skor sütunu `skor_ana` (bilgi amaçlı; karar 39) |
| 1 özellik | `features/h3_ozellikler_istanbul.parquet` | yalnızca-nüfus temel çizgisi, sütun `nufus_10dk` (karar 42) |
| 4 profil | `models/profiller/*.json` | pozitif kategori kümeleri (market hariç yeterli; aşağıya bakın) |
| 2 POI (2026-11-18) | `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` (432.226 satır, SHA-256 e0217f7f) ve `marketler_istanbul_bbox_2026-11-18.parquet` (9.615 satır, SHA-256 b2c8c113) | gelecekteki testin zorunlu girdisi: yeni kaydın kimliği ve 100 m içindeki normalize adı bu sürümle karşılaştırılır; dosya adları şehir ve KUNYE'deki Overture sürümünden türetilir |

**Pozitifleri yeniden üretmek için kod atfı:** market için üç biçim ayrımı (`FORMAT_ESLEME`) ve mağaza dışı ad süzgeci (`market_sureci`) profillerde değil `tools/poi_cek.py` içindedir. Kayıtta atıf: commit `9a8c938`; çalışma kopyasının SHA-256 değeri d16f745d (Windows satır sonuyla), git'teki sürümün SHA-256 değeri fc8ea2fa; çalışma kopyası HEAD ile aynı (`git diff` boş). Kod git'te durur, kopyası alınmadı. Dosya sonradan değişirse `--dogrula` uyarı verir; hakem commit 9a8c938'deki sürümdür.

Dosya sayısı kayıtta 14 (önceki taslakta 12; POI dosyaları eklendi). Skor ve sınır değerleri değişmedi, önceki kayıtla aynı. Veri sürümleri (`data/KUNYE.md`): Overture 2026-11-18.0; WorldPop R2025A v1, yıl 2025; VIIRS V2.1 (2019), V2.2 (2023, 2025). Aday hücre sayısı 18.071 (altı endeks dosyasının hücre kümesi aynı; yerleşim dosyası aynı; temel çizgi yalnızca bu adaylarda okunur). Hücre listesi JSON'a yazılmadı.

## İlk %10 sınırı (tasks/faz5-esikler.md kesirli kuralı)
n_üst = 0,10 × 18.071 = 1.807,1; sınır skoru 1.808. en büyük skordur.

| Skor | İlk %10 hücre sayısı (kesirli / tavan) | Sınır skoru | Sınırdaki eşit grup | Gruptan sayılan kesir |
|---|---|---|---|---|
| Endeks, altı dosyanın her biri (`endeks`) | 1.807,1 / 1.808 | 90,0 | 1 hücre | 1/10 |
| Yerleşim modeli (`skor_ana`, bilgi amaçlı) | 1.807,1 / 1.808 | 0,7304 | 4 hücre | 21/40 |
| Temel çizgi `nufus_10dk` | 1.807,1 / 1.808 | 27.560,3 | 1 hücre | 1/10 |

Endeks sütunu yüzdelik tabanlı olduğundan altı dosyada sınır aynı görünür; her dosyanın kesin üstteki hücre sayısı ve ayrıntısı kayıt dosyasındadır. Yerleşim modelinde sınırda dört hücrelik eşit grup vardır: testte bu grubun 21/40'ı sayılır.

## Nasıl doğrulanır
```
.venv/Scripts/python.exe -I tools/ileriye_kayit.py --sehir istanbul --dogrula
```
14 arşiv dosyasının (POI dosyaları dahil) SHA-256 ve satır sayısını kayıtla karşılaştırır; dosya eksik ya da bozuksa çıkış kodu 1. Ayrıca ilk %10 sınırlarını arşivdeki dosyalardan yeniden türetip kayıtla karşılaştırır. Çıkış kodu 0 = tamam. Bu raporun yazıldığı gün sonuç: 14 dosya, DOĞRULAMA: TAMAM. `features/` kaynak dosyaları sonradan değişirse yalnızca uyarı verilir; hakem arşiv kopyası ve git'teki kayıttır.

## Test ne zaman, hangi kuralla
En erken 2027-06, o zamanki Overture sürümüyle. Kural `tasks/faz5-overture-arsivi.md` (Kullanım kuralı) ve karar 42: 2026-11-18 sürümünde olmayıp yeni sürümde bulunan pozitif kategorili kayıtların bu sıralamanın ilk %10'unda olma oranı en az 0,20 (rastgele beklenti 0,10); karar kaynak ekleme ve kimlik değişimi ayıklandıktan sonra kalan kayıtlarla verilir, ayıklanmamış oran yanında gösterilir; aynı ölçü yalnızca-nüfus (`nufus_10dk`) için de hesaplanır; market üç biçimiyle ayrı yazılır, kafe-restoran, ticari ofis ve yazılım ofisi için ayrı uygulanır. Ayıklama kuralı test görevi yazılırken ve sonuca bakılmadan önce ayrıntılandırılacaktır; bu adımda yazılmadı. Ekim/Aralık arşivleri Faz 5 sonuçlarında kullanılmaz.

Market sonucunun geçtiği her yerde karar 36 notu taşınır: "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı". Yerleşim modeli yalnızca-nüfustan ayırt edilemedi (karar 39); uygulamada market sıralaması endeksten gelir.

## Açık konular (ajan seçmedi; testten önce kullanıcı kararı)
- **(a) Tanım:** ticari ofis ve yazılım ofisinde gelecekteki testte tanım 1 mi (profillerdeki küme: 1.809 ve 3.094 kayıt) tanım 2 mi (karar 34: 1.402 ve 1.986) geçerli? Karar 42 söylemiyor.
- **(b) Aday dışı kayıtlar:** yeni kaydın hücresi 18.071 aday içinde değilse paydaya girsin mi? Karar testten önce gerekir (değerlendiricinin ölçtüğü bugünkü aday dışı pozitif payı: kafe-restoran %3,7, market %2,6, ticari ofis %2,7, yazılım ofisi %2,0; tanım 1).
- **(c) Aday kümesi:** testte aday kümesi endeks dosyalarından (18.071 hücre) alınır. Arşivdeki `h3_ozellikler_istanbul.parquet` içindeki `aday` sütunu eski kuraldır (19.405 hücre), farklı bir kümedir; kullanılmaz.

## Sınırlılıklar
- **2026-11-18 POI dosyası tek kopya, yerelde.** Overture sürümleri en fazla 60 gün saklandığından bu sürüm yaklaşık 2027-01-17'den sonra Overture'dan yeniden indirilemeyebilir. Kopya `data/arsiv/2026-12/` ve `data/ham/overture/` altındadır, ikisi de git dışı ve bilgisayarın dışında yedeği yoktur; kaybolursa gelecekteki test yapılamaz. (Dosyalar işletme adı içerir; yedek alınırsa depoya girmemelidir.)
- **Arşiv yalnızca yerelde.** `data/arsiv/` ve `features/*.parquet` git dışıdır; kayıtta `git_disi` listesinde on parquet vardır. Kayıt dosyası depoya girer (SHA-256 değerleriyle), ama dosyaların kendisi yedeklenmezse kaybolabilir; kaybolursa test yapılamaz (aynı sıralama yeniden üretilemeyebilir: veri ve kod sürümleri değişir). Yedek alınması kullanıcı kararıdır.
- Yeni kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi, geç kayıt). Ayıklama kuralı henüz yazılmadı.
- Yaya akışı testinde altı endeksin hiçbiri 0,4 eşiğini geçmedi (commit 9a8c938). Bu kayıt endeksin doğru olduğunu göstermez; yalnızca ileride sınanabilir bir sıralama bırakır. Gelecek testin geçmesi de ciro ya da başarı kanıtı değil, makullük testi sonucu olur.
- Sıra aralığı: sıralamadaki her iddia endeks dosyalarındaki `sira_p5`-`sira_p95` aralığıyla birlikte okunmalıdır; kayıt yalnızca nokta skorun ilk %10 sınırını dondurur.
- Kayıttaki commit kimliği kaydın yazıldığı andaki HEAD'dir; kaynak parquet dosyaları git dışı olduğundan bu kimlik onları belirlemez, belirleyici olan SHA-256 değerleridir.
- Ciro tahmini yoktur; çıktı göreli sıralamadır.
