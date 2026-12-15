# Faz 5, Adım 5.6 — Geriye dönük test paketi

Durum: kullanıcı onayladı (2026-12-15, karar 41), şartlı: **değerlendirici bu dosyayı KABUL edip dosya commit edilene kadar yolcu verisi indirilmez** ve hiçbir sonuç hesaplanmaz. Eşik 0,4 ile 50 birim / %80 sınırı commit'ten sonra değişmez.
Dayanak: `reports/rapor4.md` Bölüm 6 ve Adım 5.6; `tasks/faz5-esikler.md` (eşikler değişmez); `tasks/kararlar-faz5.md` karar 1, 8, 16-18, 20, 24-27, 35-37, 39-44. Taslak denetimi: `reports/degerlendirme-faz5-geriye-test.md`.

## Amaç
Endeksin ve market modelinin makullüğünü, önceden yazılmış kurallarla sınamak. Yapılamayan test gizlenmez; "yapılamadı" ve nedeni yazılır. Kötü sonuç da raporlanır.

## Testlerin durumu (hesaptan önce)

| Test | Bu adımda ne yapılır |
|---|---|
| 1. Mekânsal blok doğrulama | Market için 5.4b'de yapıldı; yeniden hesaplanmaz, rapora özetlenir. Diğer üç iş türünde model yok (karar 35, 37, 40): "yapılamadı". |
| 2. Zamansal test | "Yapılamadı." Diskte tek Overture sürümü vardı (2026-11-18). Önceki sürüm 2026-10-21'dir; aradaki 28 gün, yeni açılışları ölçmek için kısadır ve iki sürüm arasında yeni görünen kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi); bunu ayıracak sınanmış bir kural yoktur. Ekim sürümü yalnızca arşivdir ve Faz 5'te kullanılmaz (karar 44, `tasks/faz5-overture-arsivi.md`); iki sürüm arasındaki yeni kayıt sayısı ölçülmedi. Daha eski bir T0 için Overture arşivi yoktur; nüfus ve gece ışığı da yalnızca 2025'tir. Yerine ileriye dönük kayıt başlatılır (C bölümü). |
| 3. Kapanış testi | Bu sürümde `permanently_closed` 4 kayıt ve pozitif kümelerde 0 (`reports/model-araclar.md`, `reports/model-faz5-yerlesim-pozitif.md`). Sayı doğrulanır ve "yapılamadı" yazılır. `temporarily_closed` yerine konmaz. |
| 4. Yaya akışı | Yapılır (A ve B bölümleri). |
| 5. Şehirler arası aktarım | Faz 6.3 (Sakarya). Bu adımda yok. |
| 6. Kira testi | Karar 8 gereği yok. |

## A. Yolcu verisi ve istasyon eşlemesi (hesaplama-ajani)
1. `tools/ibb_indir.py` ile iki kaynak `data/ham/ibb/` altına indirilir: `rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari` (yalnızca 2025) ve `rayli-sistem-istasyon-noktalari-verisi`. SHA-256 MANIFEST'e, sürüm ve lisans `data/KUNYE.md`'ye, İBB atfı `ATTRIBUTION.md`'ye yazılır. Başka yıl veya veri seti indirilmez. Dosyanın 2025'in kaç gününü kapsadığı raporlanır.
2. Konum yalnızca istasyon noktaları dosyasından alınır; yolcu dosyasındaki koordinatlar kullanılmaz. Yalnızca "Mevcut Hattaki İstasyon" (karar 26).
3. Eşleme istasyon adı + hat kodu ile, elle tutulan tablo `config/ibb_istasyon_esleme_istanbul.csv` ile yapılır (karar 25). Tahminle konum atanmaz. Eşleşmeyenler sayı, `passage_cnt` payı ve adla raporlanır (istasyon adı işletme adı değildir). İstasyon adı ad taramasında bulgu verirse kural 14 işler: commit yapılmaz, kullanıcıya sorulur.
4. **Birim = istasyon.** Normalize adı aynı olan eşleşmiş noktalar arasında haversine uzaklığı 500 m ya da daha az olan çiftler bağlanır; bağlı her bileşen tek birimdir. Adı aynı ama bağlı olmayan noktalar ayrı birimdir; yolcuları hat koduyla ayrılır. Birimin hücresi, birimin tekil noktalarının enlem ve boylam ortalamasını içeren çözünürlük 9 hücresidir. Aynı hücreye düşen farklı birimler ayrı gözlem kalır; sayıları raporlanır. 500 m varsayımdır.
5. **Yolcu ölçüsü = günlük ortalama `passage_cnt`.** Birimin bir gündeki değeri, o güne ait bütün satırlarının (bütün hatlar ve istasyon numaraları) `passage_cnt` toplamıdır. Günlük ortalama = bu toplamların, birimin en az bir satırı olan 2025 takvim günleri üzerinden ortalaması. Değeri 0 olan satır kayıt sayılır. Sayıya çevrilemeyen ya da negatif değerli satır çıkarılır ve sayılır. 30 günden az kaydı olan birim dışarıda bırakılır ve sayılır; kural aynı gün sayısına, birleştirmeden sonra uygulanır. Sütunun tanımı veri setinin açıklamasından alınır; belirsizse öyle yazılır.
6. **Komşu ortalaması alınmaz**, çünkü endeks bileşenlerinin çoğu zaten 615,4 m çevreyi toplar (istisna: `isik` hücrenin kendi değeri, `cekim` 1.500 m). Birimin hücresi aday (karar 24) ya da il içi değilse birim çıkarılır ve sayılır.
7. **Durma noktası:** Birim listesi `models/geriye_test_birimler_istanbul.csv` dosyasına yazılır (birim, hücre, hatlar, gün sayısı, günlük ortalama, yıllık toplam, çıkarma nedeni; endeks sütunu yok). Eşleme tablosu ve birim listesi, yolcu sayısıyla endeks yan yana getirilmeden yöneticiye teslim edilir. `degerlendirici` KABUL verince yönetici commit eder; B bölümü ancak bundan sonra başlar. İki dosya commit'ten sonra değişmez. B bölümünde hata bulunursa dosya sessizce düzeltilmez: ana karar commit edilmiş sürümle verilir, düzeltilmiş sürümün sonucu ayrıca ve gerekçesiyle gösterilir.

**"Yapılamadı" koşulu (veriye bakılmadan yazıldı, varsayım):** Analizde kalan birim 50'den azsa ya da kalan birimler yolculuğun %80'inden azını taşıyorsa test "yapılamadı" yazılır; yerine başka test konmaz (`tasks/faz5-esikler.md`). Payda: indirilen 2025 dosyasındaki bütün geçerli satırların `passage_cnt` toplamı; eşleşmeyen, il dışı, aday olmayan ve 30 günden az kayıtlı istasyonlar dahil. Pay: analizde kalan birimlerin aynı dosyadaki yıllık `passage_cnt` toplamı. Günlük ortalama bu oranda kullanılmaz. Oran yuvarlanmadan 0,80 ile karşılaştırılır.

## B. Yaya akışı uyumu (hesaplama-ajani)
1. **Ana ölçüt:** günlük ortalama `passage_cnt` ile `endeks` sütunu arasında Spearman. Altı endeks dosyası ayrı ayrı (market için üç biçim, kafe-restoran, ticari ofis, yazılım ofisi). **Karar kuralı:** Spearman (yuvarlanmadan) 0,4 ya da üstüyse "geçti", altındaysa "geçmedi". **Market (karar 43):** "geçti" yalnızca üç biçimin (indirim, süpermarket, mahalle market) üçü de ≥ 0,4 ise yazılır. Her biçimin değeri ve kararı her zaman ayrı yazılır; ilk tabloda tek bir "market" satırı olmaz: üç satır ya da "kısmen geçti (2/3)" biçimi. "Geçti" başarı ya da kanıt anlamına gelmez. "Kısmen geçti" eşik dosyası anlamında "geçmedi" demektir; yalnızca 1/3 ya da 2/3 durumunda kullanılır ve hangi biçimin geçtiği yanında yazılır. Ortalama alınmaz. Bir sonuç diğerine aktarılmaz.
2. **Döngüsellik denetimi (zorunlu):** Kafe, ofis ve yazılım endekslerinde `ulasim` bileşeni var; istasyonların kendisi endeksi yükseltebilir. Ulaşımsız skor = Σ(w_j × p_j) / (1 − w_ulasim); toplam `ulasim` dışındaki bileşenler üzerinden, `p_*` sütunları endeks dosyasından aynen, w_j `models/profiller/*.json` dosyasından alınır (yalnızca bu testte; endeks dosyaları değişmez). Yüzdelikler istasyonlar üzerinde yeniden hesaplanmaz. Karar yalnızca ana endeksten gelir. Ana ≥ 0,4 ve ulaşımsız < 0,4 ise "geçti, ama ulaşım bileşenine bağlı"; ana < 0,4 ise ulaşımsız sonuç ne olursa olsun "geçmedi". İki değer her durumda yan yana verilir. `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi bu adımda ölçülmez; market ve ticari ofis için sınırlılık olarak yazılır.
3. **Temel çizgiler:** aynı birimlerde yalnızca-nüfus (`nufus_10dk`) ve "toplam POI yoğunluğu" (`poi_10dk`, hiçbir kategori çıkarılmadan). İkincisi `tasks/faz5-esikler.md`'deki "yalnızca-merkezilik" tanımı değildir: orada kategori, etiket sızıntısı için çıkarılır; burada etiket yoktur. Altı endeks için aynı çizgi kullanılır.
4. **Belirsizlik:** Aralık %95, yüzdelik yöntemi (p2,5 – p97,5); 1.000 çekim, seed 20261220. Yeniden çekilen birim, en az bir analiz birimi içeren çözünürlük 6 bloklarıdır (birimin çözünürlük 9 hücresinin ebeveyni); blok sayısı kadar blok yerine koymayla çekilir. Aynı çekim endeks, ulaşımsız sürüm ve temel çizgiler için kullanılır; fark (endeks − temel çizgi) her çekimde eşleştirilmiş hesaplanır. Tanımsız (NaN) çekim atılır ve sayılır. Farkın aralığı 0'ı içeriyorsa "ayırt edilemiyor", tümü 0'ın üstündeyse "temel çizgiden yüksek", tümü altındaysa "temel çizgiden düşük" yazılır. Bu fark eşik kararını değiştirmez; özet tablosunda kararın yanında verilir. Birim ve blok sayısı raporlanır; endeksin aralığı 0,4'ü içeriyorsa özette söylenir. `tools/dogrulama.py` içindeki `blok_bootstrap` ikili etiket beklediği için olduğu gibi kullanılmaz.
5. **Duyarlılık (karara girmez):** yalnızca hafta içi (pazartesi-cuma, tatiller ayrılmaz); `passanger_cnt`; birleştirmesiz istasyonlar.
6. **Bilgi amaçlı:** market modelinin `skor_ana` sütunu için aynı Spearman. Uygulamaya etkisi yok (karar 39). Market sonucunun geçtiği her yerde iki not taşınır: "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı" (karar 36) ve "yerleşim modeli yalnızca-nüfustan ayırt edilemedi".
7. **Rapora girecek zorunlu cümle (kullanıcı, karar 41; özet bölümünde de yer alır):** "İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz."
8. **Rapora girecek sınırlılıklar:** turnike geçişi yaya sayısı değildir; istasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir, sonuç raysız bölgelere genellenemez; hat kapasitesi ve aktarma yapısı yolcuyu etkiler; yolcu 2025, POI 2026-11-18 tarihlidir; veride bulunmayan işletmeciler (ör. Marmaray) varsa yazılır. Eşiği geçmek ciro veya başarı kanıtı değildir.

## C. İleriye dönük kayıt (model-ajani ve veri-ajani)
1. **Bugünkü sıralamanın dondurulması (model-ajani):** `models/ileriye_kayit_istanbul.json`: tarih, 6 endeks dosyası ve `features/yerlesim_istanbul_market.parquet` SHA-256 değerleri, veri sürümleri, aday hücre sayısı, her endeks dosyası için ilk %10 hücre sayısı (skor = `endeks` sütunu; model için `skor_ana`, bilgi amaçlı). Değişmezlik kopyası `data/arsiv/2026-12/` altına alınır; önce `.gitignore` satırı eklenir, sonra dosya konur.
2. **Overture arşivi ve gelecek testin kuralı:** `tasks/faz5-overture-arsivi.md` (karar 41, 42, 44). Geçme ölçütü karar 42'dedir: yeni kayıtların ilk %10'da olma oranı en az 0,20; yalnızca-nüfus için de hesaplanır. Bu test Faz 5'te yapılmaz; arşiv sürümleri hiçbir Faz 5 sonucunda kullanılmaz.

## Çıktılar
- `tools/geriye_test.py`, `tests/test_geriye_test.py` (şehir parametreli; şehre özel sabit yok).
- `config/ibb_istasyon_esleme_istanbul.csv`, `models/geriye_test_birimler_istanbul.csv`, `models/geriye_test_istanbul.json`, `models/ileriye_kayit_istanbul.json`.
- `reports/geriye-test.md`: en üstte her testin "geçti / geçmedi / yapılamadı" tablosu; eşik dosyasının (2fbe531, 7ac7d2e) ve bu dosyanın commit kimliği.

## Başarı ölçütü
- Sayılar koddan gelir; pytest geçer; korunan dosyaların (endeksler, profiller, ağırlıklar, 5.4 çıktıları) SHA-256 değerleri aynı kalır.
- Eşleme commit'i Spearman sonucundan önce gelir (`git log` ile gösterilir).
- İşletme adı, ciro ifadesi ve siyasi veri yok; `data/firma/` açılmaz; OSM kullanılmaz.
- `degerlendirici` iki kez çalışır: A'dan sonra (eşleme) ve sonunda (bütün rapor). Ajan commit yapmaz.
- Bu adımdan sonra Kapı 5 listesi doldurulur; kapıyı yalnızca kullanıcı geçirir.
