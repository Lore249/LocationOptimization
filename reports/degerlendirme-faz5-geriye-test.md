Karar: KABUL

# Değerlendirme: Faz 5, Adım 5.6 — geriye dönük test paketi

## Taslak denetimi, Tur 1 (2026-12-15)

Denetlenen: `tasks/faz5-geriye-test.md` (commit edilmemiş taslak). Bu bir sonuç denetimi değildir: yolcu verisi indirilmedi, yolcu sayısıyla hiçbir korelasyon hesaplanmadı. `data/ham/ibb/` boş; indirme kilidi korunuyor.

**Özet:** Taslağın çerçevesi, eşikleri ve kullanıcının üç şartı yerinde. RED nedeni, sonuç görüldükten sonra seçim yapmaya izin veren sekiz tanım boşluğu ya da çelişkisi ve bir yanlış gerekçe (zamansal test). Hepsi metin düzeltmesiyle kapanır; aşağıdaki kesin metinler girerse Tur 2 kısa sürer.

### Engelleyici bulgular

**1. Birleştirme ve çok noktalı birimin hücresi tanımsız (satır 24, 26).** Satır 26 "istasyon noktasını içeren hücre" diyor; birleştirilmiş birimin birden çok noktası farklı hücrelerde olabilir. "Birbirine en çok 500 m" ifadesi de üç ve daha çok noktada zincirleme mi, bütün çiftler mi, belli değil.
> Birleştirme: normalize adı aynı olan eşleşmiş noktalar arasında haversine uzaklığı 500 m ya da daha az olan çiftler bağlanır; bağlı her bileşen tek birimdir. Adı aynı ama bağlı olmayan noktalar ayrı birimdir; yolcuları hat koduyla ayrılır. Birimin hücresi, birimin tekil noktalarının enlem ve boylam ortalamasını içeren çözünürlük 9 hücresidir. Aynı hücreye düşen farklı birimler ayrı gözlem kalır; sayıları raporlanır.

**2. Günlük ortalama ve 30 gün kuralı iki türlü okunabiliyor (satır 25).** "Önce gün içinde hatları topla, sonra ortala" ile "hat ortalamalarını topla", hatlardan biri yıl ortasında açıldıysa farklı sayı verir.
> Birimin bir gündeki değeri, o güne ait bütün satırlarının (bütün hatlar ve istasyon numaraları) `passage_cnt` toplamıdır. Günlük ortalama = bu toplamların, birimin en az bir satırı olan 2025 takvim günleri üzerinden ortalaması. Değeri 0 olan satır kayıt sayılır. Sayıya çevrilemeyen ya da negatif değerli satır çıkarılır ve sayılır. 30 gün kuralı aynı gün sayısına, birleştirmeden sonra uygulanır.

**3. %80 sınırının payı ve paydası açık değil (satır 29).** Günlük ortalama ile yıllık toplam karışabilir; eşleşmeyenlerin paydada olduğu yazılı değil.
> Payda: indirilen 2025 dosyasındaki bütün geçerli satırların `passage_cnt` toplamı; eşleşmeyen, il dışı, aday olmayan ve 30 günden az kayıtlı istasyonlar dahil. Pay: analizde kalan birimlerin aynı dosyadaki yıllık `passage_cnt` toplamı. Günlük ortalama bu oranda kullanılmaz. Oran yuvarlanmadan 0,80 ile karşılaştırılır.

**4. Market için iş türü kararı yok (satır 32).** `tasks/faz5-esikler.md` satır 18, sonucun **iş türü başına** "geçti / geçmedi / yapılamadı" yazılmasını ister. Taslak market için üç ayrı sonuç üretir ve biçimler farklı çıkarsa ne yazılacağını söylemez.
> Karar kuralı: Spearman (yuvarlanmadan) 0,4 ya da üstüyse "geçti", altındaysa "geçmedi". Market için üç biçimin değeri ve kararı ayrı satırda verilir. İş türü kararı ancak üç biçimin üçü de geçerse "geçti"dir; aksi halde "geçmedi" yazılır ve hangi biçimin geçtiği belirtilir. Ortalama alınmaz.

Not: bu, eşiğin uygulanışını belirler (karar 33 B). Önerilen kural en temkinli olanıdır; yönetici commit'ten önce kullanıcıya onaylatmalıdır.

**5. Ulaşımsız sürüm formülsüz; `poi` için "ölçülür ya da yazılır" seçimi açık (satır 33).** Sütunlar yeterli ve hesap tanımlanabilir (aşağıda kanıt 3), ama hangi sütunlarla yapılacağı yazılmalı. Ana sürümün kalıp ulaşımsız sürümün geçtiği durum da yazılı değil.
> Ulaşımsız skor = Σ(w_j × p_j) / (1 − w_ulasim); toplam `ulasim` dışındaki bileşenler üzerinden, `p_*` sütunları endeks dosyasından aynen, w_j `models/profiller/*.json` dosyasından alınır. Yüzdelikler istasyonlar üzerinde yeniden hesaplanmaz. Karar yalnızca ana endeksten gelir. Ana ≥ 0,4 ve ulaşımsız < 0,4 ise "geçti, ama ulaşım bileşenine bağlı"; ana < 0,4 ise ulaşımsız sonuç ne olursa olsun "geçmedi". İki değer her durumda yan yana verilir. `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi bu adımda ölçülmez; market ve ticari ofis için sınırlılık olarak yazılır.

**6. Aralık düzeyi ve bootstrap tanımsız (satır 34, 35).** "Aralık 0,4'ü / 0'ı içeriyorsa" kuralı, aralık %90 mı %95 mi yazılmadığı için sonradan ayarlanabilir.
> Aralık: %95, yüzdelik yöntemi (p2,5 – p97,5). Yeniden çekilen birim, en az bir analiz birimi içeren çözünürlük 6 bloklarıdır (birimin çözünürlük 9 hücresinin ebeveyni); blok sayısı kadar blok yerine koymayla çekilir. Aynı çekim endeks, ulaşımsız sürüm ve temel çizgiler için kullanılır; fark her çekimde eşleştirilmiş hesaplanır. Tanımsız (NaN) çekim atılır ve sayılır. Farkın aralığı 0'ı içeriyorsa "ayırt edilemiyor", tümü 0'ın üstündeyse "temel çizgiden yüksek", tümü altındaysa "temel çizgiden düşük" yazılır. Bu fark eşik kararını değiştirmez; özet tablosunda kararın yanında verilir.

**7. "Yalnızca-merkezilik" adı, sabit tanımla çelişiyor (satır 34).** `tasks/faz5-esikler.md` satır 23 bu adı, iş türünün kendi pozitif kategorileri **çıkarılmış** POI sayısı için sabitledi. Taslak aynı adı kategori çıkarılmadan kullanıyor.
> İkinci temel çizgi "toplam POI yoğunluğu" adıyla verilir (`poi_10dk`, hiçbir kategori çıkarılmadan). `tasks/faz5-esikler.md`'deki "yalnızca-merkezilik" tanımı değildir: orada kategori, etiket sızıntısı için çıkarılır; burada etiket yoktur. Altı endeks için aynı çizgi kullanılır.

(Alternatif: sabit tanımı aynen kullanmak. İkisinden biri şimdi seçilmeli.)

**8. Eşlemenin sonradan değişmesi yasak değil; birim listesinin dosyası yok (satır 27, 46-49).** Taslak eşleme commit'ini sonuçtan önceye koyuyor ama sonuçtan sonra düzeltmeyi engellemiyor. Commit edilecek "birim listesi" çıktılar arasında da yok.
> Birim listesi `models/geriye_test_birimler_istanbul.csv` dosyasına yazılır (birim, hücre, hatlar, gün sayısı, günlük ortalama, yıllık toplam, çıkarma nedeni; endeks sütunu yok). Eşleme tablosu ve birim listesi commit'ten sonra değişmez. B bölümünde hata bulunursa dosya sessizce düzeltilmez: ana karar commit edilmiş sürümle verilir, düzeltilmiş sürümün sonucu ayrıca ve gerekçesiyle gösterilir.

**9. Zamansal testin gerekçesi olgusal olarak yanlış (satır 14).** Overture istemcisi bugün iki yayımlanmış sürüm listeliyor (2026-10-21.0 ve 2026-11-18.0; listeyi ben de sorguladım, veri indirilmedi). "Tek sürüm" yalnızca disk için doğru.

Yöneticinin önerdiği metin bunu düzeltiyor, ama gerekçesinin bir yarısı geçersiz: nüfus ve gece ışığının yalnızca 2025 olması, T0 = 2026-10-21 için engel **değildir**; 2025 verisi o T0'dan öncedir ve zaman sızıntısı yaratmaz (CLAUDE.md kural 13). 2025 sınırı yalnızca 2025 öncesi bir T0'ı engeller. Geçerli gerekçe, aralığın 28 gün olması ve yeni kaydın yeni açılış demek olmamasıdır. Önerilen metin:
> "Yapılamadı." Diskte tek Overture sürümü var (2026-11-18). Yayında olan önceki sürüm 2026-10-21'dir; aradaki 28 gün, yeni açılışları ölçmek için kısadır ve iki sürüm arasında yeni görünen kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi); bunu ayıracak bir kural yoktur. Bu iki sürüm arasındaki yeni kayıt sayısı ölçülmedi. Daha eski bir T0 için Overture arşivi yoktur; nüfus ve gece ışığı da yalnızca 2025'tir. Yerine ileriye dönük kayıt başlatılır (C bölümü).

### Engelleyici olmayan öneriler

1. Satır 26: "Endeks bileşenleri zaten 615,4 m çevreyi topladığı için" tam doğru değil. `isik` hücrenin kendi değeridir; `cekim` Huff ile 1.500 m kullanır. "Bileşenlerin çoğu" yazılmalı.
2. Satır 13 ve 37: market sonucunun geçtiği yerde karar 36 notu ("kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı") ve "yalnızca nüfustan ayırt edilemedi" bilgisi (karar 39) zorunlu ifade olarak yazılsın. Dayanak satırına karar 35-37, 40 ve 41 eklensin.
3. Lisans: İBB verisi atıf ister; `ATTRIBUTION.md` içinde şu an İBB satırı yok; `ATTRIBUTION.md` güncellemesi A bölümüne eklensin.
4. Ad taraması: istasyon adları semt adlarıdır ve birebir metin aramasına takılabilir. Bulgu çıkarsa kural 14 işler (commit durur, kullanıcıya sorulur); baştan yazılsın.
5. `tools/dogrulama.py::blok_bootstrap` `y` değerini tam sayıya çevirir ve ikili etiket bekler; günlük ortalama yolcu için olduğu gibi kullanılmamalı.
6. 2025 dosyasının kapsadığı gün ve ay sayısı raporlansın; tam yıl olduğu doğrulanmadı. "Hafta içi" = pazartesi–cuma, resmî tatiller ayrılmaz, diye yazılsın.
7. Satır 32 "yolculuk", satır 25 `passage_cnt` diyor; tek terim kullanılsın.
8. Satır 42: `.gitignore` satırı, `data/arsiv/` altına dosya konmadan önce eklensin. Satır 44: ilk %10'un hangi skora göre olduğu (altı endeks dosyası, iş türü başına) yazılsın.

### Kanıtlar

| Konu | Sonuç | Kanıt |
|---|---|---|
| 1. Kalıcı kapalı kayıt | DOĞRU | Ham İstanbul places (432.226 kayıt): `permanently_closed` 4, `temporarily_closed` 21, `open` 886, kalanı boş. Dördünün kategorisi kargo ve paketleme; dört pozitif kümede 0. |
| 2. Bileşen ve sütunlar | DOĞRU | `ulasim` kafe (0,10), ticari ofis (0,20), yazılım (0,15) dosyalarında var; üç market dosyasında yok. `endeks` altı dosyada, `skor_ana` yerleşim dosyasında; `nufus_10dk` ve `poi_10dk` `features/h3_ozellikler_istanbul.parquet` içinde. 18.071 aday hücrede ikisi için de NaN 0; altı dosyanın hücre kümesi aday kümesiyle aynı. |
| 3. Ulaşımsız sürüm | TEKRARLANABİLİR | `ham_skor` = Σ w × `p_*` (bağımsız hesap; en büyük fark 3,3e-16). `katki_*` = w × `p_*`. İki yoldan ulaşımsız skor en çok 3,3e-16 farklı. `endeks`, `ham_skor`'un monoton yüzdeliğidir; Spearman için yeniden yüzdelik almak gerekmez. |
| 4. Seed 20261220 | KULLANILMAMIŞ | `git log --all -S` ve depo araması: yalnızca bu taslakta. En son kullanılan 20261219. |
| 5. Eşik commit'leri | DOĞRU | 2fbe531 (2026-12-10 18:36), 7ac7d2e (2026-12-10 18:45). Dosya sonradan değişmemiş. |
| 6. Blok sütunu | VAR | Aday hücrelerde 105 çözünürlük 6 blok. |
| 7. Yolcu verisi | İNDİRİLMEMİŞ | `data/ham/ibb/` boş. |
| 8. pytest | GEÇTİ | 626 geçti, 0 kaldı (179 sn). Taslak yeni kod içermez; bu yalnızca başlangıç durumudur. |

### Kullanıcının şartları

| Şart | Durum |
|---|---|
| (a) KABUL ve commit'e kadar indirme yok | VAR (satır 3) |
| (b) "İstasyon yolcu sayısı … kanıtlamaz" cümlesi | VAR, sözcüğü sözcüğüne; özet bölümünde de zorunlu (satır 38) |
| (c) Overture arşivi yalnızca sürüm yayımlandıktan sonra | VAR (satır 43); Aralık sürümü listede henüz yok |

### Kurallar ve Kapı 5

- Ciro, siyasi veri, OSM, işletme adı, `data/firma/`: taslakta ihlal yok; yasaklar satır 39, 43 ve 54'te yazılı.
- Kapı 5 zamansal test maddesi: "yapılamadı" gerekçesi ve ileriye dönük kayıt öngörülmüş; gerekçe bulgu 9 ile düzeltilmeli.
- Kapı 5 eşik maddesi: eşik commit'leri sonuçtan önce; karşılanabilir.
- Mekânsal CV, temel çizgiler, ablasyon ve histogram maddeleri 5.3-5.4 çıktılarından gelir; bu taslak onları yeniden üretmez.

### Kullanıcıya bakılacaklar

1. Market kararı: üç biçimin üçü de geçmeden "geçti" yazılmasın mı? (bulgu 4; önerim: evet)
2. Ekim sürümü (2026-10-21) arşive alınsın mı? Rapor 4, Overture'ın sürümleri en fazla 60 gün sakladığını yazıyor; buna göre yaklaşık 2026-12-20'den sonra erişilemeyebilir. Alınırsa yalnızca arşivdir, Faz 5 sonuçlarında kullanılmaz.
3. A bölümünden sonra eşleme tablosuna, özellikle aktarma istasyonlarının birleştirilmesine, yerel bilgiyle göz atın.

## Taslak denetimi, Tur 2 (2026-12-15)

**Karar: KABUL** (görev taslağı için; Tur 1 kararı RED idi). Denetlenen: `tasks/faz5-geriye-test.md` (commit edilmemiş), `tasks/kararlar-faz5.md` karar 41-46 ve `tasks/faz5-overture-arsivi.md` (commit a41394f). Yolcu verisi indirilmedi, korelasyon hesaplanmadı, Overture dosyalarının içeriği açılmadı. Bu karar sonuç için değil, kurallar içindir.

### Tur 1 bulguları

| # | Konu | Durum | Yer (satır) |
|---|---|---|---|
| 1 | Birleştirme ve birimin hücresi | KAPANDI | 24 |
| 2 | Günlük ortalama ve 30 gün | KAPANDI | 25 |
| 3 | %80 payı ve paydası | KAPANDI | 29 |
| 4 | Market kararı | KAPANDI; karar 43 ile kullanıcı onaylı | 32 |
| 5 | Ulaşımsız formül, dört durum, `poi` seçimi | KAPANDI | 33 |
| 6 | %95 aralık, blok çekimi, fark yorumu | KAPANDI | 35 |
| 7 | "Toplam POI yoğunluğu" adı | KAPANDI | 34 |
| 8 | Eşleme kilidi ve birim listesi dosyası | KAPANDI | 27, 47 |
| 9 | Zamansal test gerekçesi | KAPANDI; "sınanmış kural yoktur" ifadesi arşiv dosyasındaki kuralla çelişmez | 14 |

Engelleyici olmayan sekiz önerinin hepsi işlendi (satır 4, 21, 23, 25, 26, 32, 35, 36, 37, 42). Eski metinden kalan bir çelişki bulmadım.

### Karar kuralı tek anlamlı mı (satır 32)

Evet. "Geçti" yalnızca 3/3 durumunda yazılabilir; her biçimin değeri ve kararı her durumda ayrı verilir. Açık kalan tek şey gösterim biçimidir: "üç satır ya da kısmen geçti (2/3)". Bu, kararı değiştirmez. Eşik dosyası iş türü başına yalnızca "geçti / geçmedi / yapılamadı" tanıdığı için "kısmen geçti" eşik anlamında **"geçmedi"** demektir; son raporu bu okumayla denetleyeceğim. Aynı şeyin dosyada da yazması iyi olur (öneri 1).

### Karar 42 sıra notu

Doğru ve açık. Zaman damgaları:

| Olay | Zaman (2026-12-15) |
|---|---|
| Arşiv kuralı commit'i 67045ba (geçme eşiği içermiyor) | 20:50:31 |
| Ekim sürümünün dört dosyası | 20:51:59 – 20:52:24 |
| Karar 42-43 commit'i a41394f | 20:53:08 |

- Kullanıcının "arşiv indirilmeden önce commit'li olmalıdır" şartı Ekim sürümü için **karşılanmadı**; not bunu gizlemiyor. Aralık sürümü için şart satır 12'de kural olarak duruyor.
- Etkisi sınırlı: Ekim sürümü sınanan sürüm değildir; 0,20 değeri 2026-12-10'da commit edilen eşik 1 ile aynıdır.
- Metnin yöneticiye ne zaman ulaştığını bağımsız doğrulayamam; yalnızca dosya ve commit zamanlarını doğruladım.

### Karar numaraları

- `tasks/` altındaki bütün 41-46 atıfları doğru. `tasks/kapi-kontrol-listesi.md` satır 59'daki "43-45" de doğrudur: 46 (3D görünüm) Kapı 6 koşulu değildir.
- Eski numara yalnızca `reports/veri-faz5-overture-arsivi.md` satır 4'te kaldı: "karar 41, 43" yerine "karar 41, 42, 44" olmalı. 67045ba commit iletisi eski numaraları taşır; karar dosyasındaki numara notu bunu açıklıyor.

### Diğer kontroller

`data/ham/ibb/` boş. Eşik dosyası 7ac7d2e'den beri değişmedi. Ad taraması TEMİZ. Kullanıcının üç şartı yerinde (satır 3, 38; arşiv dosyası satır 12). pytest Tur 1'de 626 geçti; o günden beri kod değişmediği için yeniden çalıştırılmadı.

### Engelleyici olmayan öneriler

1. Satır 32'ye, commit'ten önce şu cümle eklenebilir; aynen eklenirse yeni tur gerekmez:
> "Kısmen geçti" eşik dosyası anlamında "geçmedi" demektir; yalnızca 1/3 ya da 2/3 durumunda kullanılır ve hangi biçimin geçtiği yanında yazılır.
2. `tasks/faz5-overture-arsivi.md` satır 3 ("indirilmeden önce commit edilir") yalnızca ilk sürüm için doğru; satır 40'taki değişiklik kaydına atıf eklensin.
3. Gelecek testte market'in üç biçiminden tek karar nasıl çıkar, yazılı değil. Faz 5'i etkilemez; test görevi yazılırken sonuçtan önce belirlenmeli.

### Kullanıcıya bakılacaklar

1. Ekim sürümü karar 42 commit'inden yaklaşık bir dakika önce indi; sıra notunu yeterli buluyor musunuz?
2. A bölümünden sonra eşleme tablosuna, özellikle aktarma istasyonlarının birleştirilmesine, yerel bilgiyle göz atın.
