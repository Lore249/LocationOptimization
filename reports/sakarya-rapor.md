# Sakarya göreli ilgili-insan endeksi: sonuç raporu (Faz 6.4)

Tarih: 2026-12-22. Hazırlayan: model-ajani (görev `tasks/faz6-sakarya-endeks.md`, B ve C bölümleri). Bu rapor bir ön eleme çıktısını anlatır; **ciro, satış ya da gerçek yaya sayısı tahmini içermez**. Başarı ya da kalite hükmü vermez: karar değerlendiricinin ve kullanıcınındır; Kapı 6 geçmiş sayılmaz.

## 1. Kısa özet

- Sakarya için beş iş türünde (market, kafe/restoran, ofis, yazılım ofisi, spor salonu) göreli sıralama üretildi. Sıralama 22.849 aday hücre üzerinden kuruldu; bunlar 5.104 bölgeye (H3 çözünürlük 8) toplandı, 3.281 bölge sıralandı, 1.823 bölge sıralanamadı (en az 4 aday hücre gerekir).
- Her sıralamanın yanında, ağırlıklar 1.000 kez rastgele (0,8-1,2 katı) oynatılarak bulunan **sıra aralığı** vardır. İlk 10 bölgenin sırası dar oynar; sıralamanın ortasında aralıklar genişler (aşağıdaki tablolar).
- **Bütün endeksler nüfus sıralamasına çok yakındır** (hücre düzeyinde Spearman 0,94-0,98); iş türleri arasında da birbirine çok yakındır. Bu, sıralamanın nüfustan ayrışan bilgi taşıdığına dair kanıt değildir.
- Market ve spor salonunda aday hücrelerin %89,9 ve %96,5'inde kayıtlı rakip yoktur; ilk 10 hücrenin hepsinde rakip kaydı yoktur (bu 10 hücrenin sıra aralığı: market 1-12, spor salonu 1-10; ağırlıklar 0,8-1,2 katı oynatılınca; bölüm 5.5). Bu, "orada rakip yok" anlamına gelmez: kayıt yoktur.
- Sakarya'da kayıtlı mekân verisi İstanbul'dan daha eksiktir; sonuçlar daha az bilgiye dayanır (bölüm 7 ve 8).
- **Yaya akışı testi: yapılamadı** (saha sayımı yapılmadı, karar 59). **Şehirler arası aktarım: yapılamadı** (karar 60). Ayrıntı bölüm 6'da.

- **Market ve spor salonu sıralaması uygulamada gösterilmiyor (karar 64 ve 65, 2026-12-26).** Uydu görüntüsünde market ilk 10'unun (sıra aralığı 1-10) 9'u sanayi alanı gibi görünüyor (yapay zekâ kontrolü, insan kontrolü değil). Spor salonunda bu sayı 10'da 4'tür (ilk 10'un sıra aralığı 1-72); kullanıcı da 1. (1-2) ve 2. (1-2) sıradaki bölgelerde sanayi gördü (insan kontrolü). Bu rapordaki market ve spor salonu sayıları kayıt için durur; bölge önerisi olarak kullanılmamalıdır. Ayrıntı: "Bilinen sorun: sanayi alanı".

## 2. Ne yapıldı

- Sakarya özellikleri (A bölümü, `reports/hesaplama-faz6-sakarya-ozellik.md`; değerlendirici KABUL) üzerinde beş endeks kuruldu: market `tools/market_tek_sehir.py` (dondurulmuş `market_tek.py`'nin hesap parçalarını kullanan karşılaştırmasız şehir modu), kafe/restoran, ofis ve yazılım ofisi `tools/endeks_calistir.py`, spor salonu `tools/spor_salonu_endeks.py --hesapla`. İstanbul'daki profiller, varsayılan ağırlıklar ve parametreler değiştirilmeden kullanıldı; yüzdelikler Sakarya içinde hesaplandı.
- Bölge katmanı `tools/bolge_birlestir.py --sehir sakarya` ile üretildi (1.000 ağırlık denemesi, tohum 20261208, çarpan 0,8-1,2). Katmanlar `data/uygulama/sakarya/` altındadır (git dışı); git'e giren özetler `models/` altında ve kimliksizdir (hücre ya da bölge kimliği, koordinat yok).
- Ek olarak hücre düzeyinde geniş aralık (0,5-1,5 katı) ve bileşen çıkarma (ablasyon) ölçümleri yapıldı; bunlar endeks özet dosyalarındadır.
- Uygulamaya Sakarya eklendi (bölüm 7).

## 3. Sayılar

| Ölçü | Sayı |
|---|---|
| H3 hücresi (çözünürlük 9) | 41.555 |
| Aday hücre (`aday_f5`) | 22.849 |
| Bölge (çözünürlük 8), toplam | 5.104 |
| Sıralanan bölge (en az 4 aday hücre) | 3.281 |
| Sıralanamayan bölge | 1.823 (1 aday hücreli 666, 2 hücreli 585, 3 hücreli 572) |
| Birden çok ilçeye uzanan bölge | 215 |
| İlçe sayısı (sıralanan bölgesi olan) | 16 |
| Market mağazası (kırpılmış Overture dosyası) | 929 (toptan 2) |
| Spor salonu kaydı | 193 |

## 4. Endeksler, sıra aralıkları ve ağırlık duyarlılığı

Ağırlıklar İstanbul profillerinden alınmıştır ve **kalibre edilmemiştir**; profil dosyasındaki onay durumu aşağıda yazılıdır (bu rapor ağırlıkları onaylamaz ya da kesinleştirmez; onay kullanıcıya aittir).

| İş türü | Profil durumu (dosyada) | Ağırlıklar (bileşen: ağırlık) |
|---|---|---|
| Market | onayli | nufus 0,35, isik 0,15, poi 0,10, rakip 0,15, cekim 0,25 |
| Kafe/Restoran | gecici_onay | ofis_okul_yogunlugu 0,25, nufus 0,20, isik 0,10, ulasim 0,10, cekim_noktalari 0,10, kumelesme 0,25 |
| Ofis | gecici_onay | ofis_yogunlugu 0,30, ulasim 0,20, nufus 0,15, poi 0,15, isik 0,10, okul_universite 0,10 |
| Yazılım ofisi | gecici_onay | sektor_kumesi 0,25, universite 0,15, diger_ofisler 0,15, ulasim 0,15, kafe_ortak_calisma 0,10, nufus 0,10, isik 0,10 |
| Spor salonu | onayli | nufus 0,35, ofis_yogunlugu 0,15, ulasim 0,10, isik 0,15, rakip 0,25 |

**İlk 10 bölge ve sıra aralığı (bölge düzeyi, 1.000 deneme).** "İlk 10'da kalma oranı" = bölgenin ağırlık denemelerinin kaçında ilk 10'da çıktığı. Aralık, 5. ile 95. yüzdelik sıradır.

| İş türü | İlk 10'un ilçe dağılımı | İlk 10'un sıra aralığı (en geniş uç) | İlk 10'da kalma oranı (en düşük / ortanca) | İlk 10'da en az bir denemede dışarı çıkan bölge |
|---|---|---|---|---|
| Market | Hendek 2, Arifiye 2, Erenler 2, Akyazı 1, Söğütlü 1, Adapazarı 1, Geyve 1 | 1-10 | 0,99 / 1,00 | 3 / 10 |
| Kafe/Restoran | Adapazarı 6, Akyazı 1, Karasu 1, Sapanca 1, Hendek 1 | 1-10 | 1,00 / 1,00 | 0 / 10 |
| Ofis | Adapazarı 6, Hendek 1, Sapanca 1, Serdivan 1, Erenler 1 | 1-11 | 0,61 / 1,00 | 3 / 10 |
| Yazılım ofisi | Adapazarı 5, Serdivan 3, Akyazı 1, Erenler 1 | 1-12 | 0,78 / 1,00 | 3 / 10 |
| Spor salonu | Adapazarı 4, Hendek 2, Arifiye 2, Karasu 2 | 1-72 | 0,52 / 0,98 | 6 / 10 |

**Bütün sıralanan bölgelerde aralık genişliği** (p95 eksi p5 sıra; sıra sayısı olarak, 3.281 bölge arasında).

| İş türü | Ortanca genişlik | p5 - p95 (genişliklerin) | İlk 10'un en geniş aralığı |
|---|---|---|---|
| Market | 71 | 13 - 160 | 4 |
| Kafe/Restoran | 33 | 6 - 145 | 3 |
| Ofis | 52 | 5 - 175 | 3 |
| Yazılım ofisi | 36 | 7 - 163 | 5 |
| Spor salonu | 47 | 7 - 170 | 68 |

Okuma: ilk 10'daki bölgeler için sıra aralığı dardır (market ve kafe/restoran, ofis, yazılım ofisinde çoğunlukla 1-5 sıra); spor salonunda ilk 10'un birkaç bölgesinin aralığı çok geniştir (en geniş uç yukarıda). Sıralamanın ortasındaki bir bölge için aynı ağırlık oynatması onlarca sıra fark yaratır (ortanca genişlik yukarıda): **orta sıralardaki fark anlamlı bir ayrım değildir**.

**Geniş aralıkta (0,5-1,5 katı, hücre düzeyi, 1.000 deneme)** her endeksin ana sıralamayla Spearman'ı ve ilk 20 hücrenin korunması:

| İş türü | Spearman ortanca (en düşük) | İlk 20 örtüşmesi ortanca (en düşük) |
|---|---|---|
| Market | 0,9978 (0,9838) | 0,90 (0,60) |
| Kafe/Restoran | 0,9985 (0,9907) | 1,00 (0,85) |
| Ofis | 0,9981 (0,9874) | 1,00 (0,90) |
| Yazılım ofisi | 0,9987 (0,9910) | 0,95 (0,85) |
| Spor salonu | 0,9979 (0,9606) | 1,00 (0,65) |

**Bölgelerin en etkili bileşeni** (her bölgenin en çok katkı veren bileşeni, sıralanan bölge sayısı):

| İş türü | Dağılım |
|---|---|
| Market | nufus 2.487, rakip 419, cekim 363, isik 11, poi 1 |
| Kafe/Restoran | ofis_okul_yogunlugu 1.908, nufus 857, kumelesme 516 |
| Ofis | ofis_yogunlugu 3.240, ulasim 35, nufus 4, poi 2 |
| Yazılım ofisi | sektor_kumesi 3.223, universite 26, ulasim 22, diger_ofisler 10 |
| Spor salonu | nufus 2.262, rakip 1.016, isik 3 |

**Ablasyon (hücre düzeyi; bileşen çıkarılıp ağırlıklar yeniden normalleştirilince).** Spearman: tam endeksle; örtüşme: ilk 20 hücrenin kalan payı.

| İş türü | Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|---|
| Market | nufus | 0,971 | 0,50 |
| Market | isik | 0,994 | 0,80 |
| Market | poi | 0,996 | 0,55 |
| Market | rakip | 0,997 | 0,00 |
| Market | cekim | 0,978 | 0,65 |
| Kafe/Restoran | ofis_okul_yogunlugu | 0,998 | 0,95 |
| Kafe/Restoran | nufus | 0,947 | 0,90 |
| Kafe/Restoran | isik | 0,987 | 1,00 |
| Kafe/Restoran | ulasim | 1,000 | 0,80 |
| Kafe/Restoran | cekim_noktalari | 0,998 | 1,00 |
| Kafe/Restoran | kumelesme | 0,986 | 1,00 |
| Ofis | ofis_yogunlugu | 1,000 | 0,90 |
| Ofis | ulasim | 1,000 | 0,75 |
| Ofis | nufus | 0,973 | 1,00 |
| Ofis | poi | 0,970 | 1,00 |
| Ofis | isik | 0,988 | 1,00 |
| Ofis | okul_universite | 0,999 | 0,95 |
| Yazılım ofisi | sektor_kumesi | 0,999 | 0,90 |
| Yazılım ofisi | universite | 0,998 | 0,90 |
| Yazılım ofisi | diger_ofisler | 1,000 | 0,85 |
| Yazılım ofisi | ulasim | 0,999 | 0,85 |
| Yazılım ofisi | kafe_ortak_calisma | 0,996 | 0,95 |
| Yazılım ofisi | nufus | 0,967 | 1,00 |
| Yazılım ofisi | isik | 0,967 | 0,95 |
| Spor salonu | nufus | 0,879 | 0,95 |
| Spor salonu | ofis_yogunlugu | 0,999 | 0,10 |
| Spor salonu | ulasim | 0,999 | 0,20 |
| Spor salonu | isik | 0,985 | 1,00 |
| Spor salonu | rakip | 0,992 | 0,00 |

Okuma: nüfus bileşeni çıkarılınca Spearman en düşük değerlerden birine iner (spor salonunda 0,879); diğer bileşenler çıkarılınca sıralama neredeyse değişmez, çünkü Sakarya'da bu bileşenlerin çoğu hücrede sıfırdır (bölüm 8). Bu tablo, bileşenlerin Sakarya'da ayrıştırıcı olmadığını gösterir; bileşenlerin doğru olduğunu göstermez.

## 5. Betimleme ölçüleri (doğrulama değildir)

Bu bölümdeki ölçüler endekslerin kendi içindeki davranışını betimler. Hiçbiri sıralamanın gerçek talep ya da yaya akışıyla uyumunu ölçmez.

**5.1 Nüfus sıralamasıyla benzerlik** (hücre düzeyi Spearman; yalnızca nüfusa göre sıralama ile).

| İş türü | Spearman |
|---|---|
| Market | 0,960 |
| Kafe/Restoran | 0,964 |
| Ofis | 0,944 |
| Yazılım ofisi | 0,957 |
| Spor salonu | 0,979 |

**5.2 İş türleri arası benzerlik** (hücre düzeyi Spearman; bölge düzeyi aynı bölgelerde skor Spearman'ı; ilk 100 hücrenin ortak sayısı).

| Çift | Hücre Spearman | Bölge Spearman | İlk 100 hücre ortak |
|---|---|---|---|
| Market - Kafe/Restoran | 0,956 | 0,958 | 0 |
| Market - Ofis | 0,950 | 0,949 | 0 |
| Market - Yazılım ofisi | 0,960 | 0,959 | 0 |
| Market - Spor salonu | 0,966 | 0,970 | 12 |
| Kafe/Restoran - Ofis | 0,968 | 0,972 | 73 |
| Kafe/Restoran - Yazılım ofisi | 0,984 | 0,985 | 62 |
| Kafe/Restoran - Spor salonu | 0,972 | 0,978 | 6 |
| Ofis - Yazılım ofisi | 0,968 | 0,971 | 55 |
| Ofis - Spor salonu | 0,958 | 0,962 | 9 |
| Yazılım ofisi - Spor salonu | 0,979 | 0,982 | 1 |

**5.3 Sıralanan bölge sayısı, ilçe başına** (en az 4 aday hücre kuralı; sıralanamayan bölgeler yan sütunda).

| İlçe | Sıralanan | Sıralanamayan |
|---|---|---|
| Adapazarı | 294 | 88 |
| Akyazı | 410 | 242 |
| Arifiye | 85 | 3 |
| Erenler | 117 | 39 |
| Ferizli | 148 | 54 |
| Geyve | 339 | 358 |
| Hendek | 408 | 251 |
| Karapürçek | 69 | 58 |
| Karasu | 364 | 106 |
| Kaynarca | 240 | 134 |
| Kocaali | 244 | 57 |
| Pamukova | 175 | 142 |
| Sapanca | 90 | 50 |
| Serdivan | 123 | 31 |
| Söğütlü | 107 | 59 |
| Taraklı | 68 | 151 |

İlçe kapsamı bütün ilçelerde "tam" görünür; bu **tanım gereğidir** (analiz alanı ilçelerin birleşimidir), verinin tam olduğu anlamına gelmez. Sıralanamayan bölge payı en yüksek ilçeler: Taraklı %69, Geyve %51, Karapürçek %46, Pamukova %45.

**5.4 Rakip = 0 payı** (market ve spor salonu).

| İş türü | Aday hücrelerde | Sıralanan bölgelerde | İlk 10 hücrede | İlk 10 bölgede |
|---|---|---|---|---|
| Market | %89,9 | %90,0 | 10 / 10 | 10 / 10 |
| Spor salonu | %96,5 | %96,5 | 10 / 10 | 9 / 10 |

"İlk 10 hücrede" sütunu: ilk 10 hücrenin sıra aralığı market 1-12, spor salonu 1-10 (hücre düzeyi, 1.000 deneme; bölüm 5.5); "ilk 10 bölgede" sütunu için sıra aralıkları bölüm 4'teki ilk 10 tablosundadır (market 1-10, spor salonu 1-72). Veri kaynağında kayıtlı rakip olmaması, çevrede rakip olmadığını göstermez.

Rakip bileşenli iş türlerinde (market, spor salonu) yüzdelik eşikleri Sakarya'da sıfırdır; bu yüzden uygulamadaki "Orta düzeyde olabilir" ve "Az olsun" seçenekleri **aynı bölgeleri eler** (market 328, spor salonu 116 bölge). Ekran bunu açık yazar (bölüm 7).

**5.5 Hücre düzeyi ilk 10 (market, spor salonu) ve ilk 20 (diğer üç iş türü) hücrenin ilçe dağılımı ve sıra aralığı** (bölge düzeyindeki dağılımdan farklı birimdir). Sıra aralığı: o hücrelerin en küçük 5. yüzdelik ve en büyük 95. yüzdelik sırası (ağırlıklar 0,8-1,2 katı, 1.000 deneme; değerler `features/endeks_*sakarya*.parquet` içindeki `sira_p5` ve `sira_p95` sütunlarından betikle okundu).

| İş türü | Hücre | İlçe dağılımı | Sıra aralığı (en küçük p5 - en büyük p95) |
|---|---|---|---|
| Market | ilk 10 | Hendek 6, Serdivan 2, Adapazarı 1, Erenler 1 | 1-12 |
| Kafe/Restoran | ilk 20 | Adapazarı 20 | 1-21 |
| Ofis | ilk 20 | Adapazarı 18, Hendek 2 | 1-20 |
| Yazılım ofisi | ilk 20 | Adapazarı 20 | 1-21 |
| Spor salonu | ilk 10 | Arifiye 6, Adapazarı 3, Akyazı 1 | 1-10 |

Sınırlılık: aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını, kayıt eksikliğini ve işletme başarısını göstermez. Hücre düzeyindeki bu sıralar bölge sıralarından ayrı bir birimdir; ilk 20 hücre sıralamasında 21'e kadar çıkan üst uçlar, ilk 20'nin kesin bir liste olmadığını gösterir. Dağılımların tamamı Sakarya'nın kayıtlı mekân verisinden gelir ve bu veri İstanbul'dan daha eksiktir (bölüm 8).

## 6. Yapılamayan sınamalar

**Yaya akışı testi: yapılamadı (saha sayımı yapılmadı, karar 59).** Sakarya'da yaya sayımı yapılmayacağı kullanıcı kararıyladır; yerine vekil ya da uydurma veri konmadı ve başka bir ölçüm sınama gibi sunulmadı. Ekranda etiket dört iş türünde "Henüz sınanmadı"dır; spor salonu, İstanbul örneğinde yapılan kalite kontrolü nedeniyle "Zayıf" kalır ("kontrol İstanbul örneğinde yapıldı; Sakarya için yeniden yapılmadı").

**Şehirler arası aktarım: yapılamadı.** İstanbul'da kurulan market yerleşim modeli Sakarya'ya uygulanmadı. Gerekçe: test teknik olarak çalıştırılabilirdi, ancak sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı; çünkü:

- Sakarya'da market zincir bilgisi %48,7 oranında eksik (kırpılmış dosyada 931 market kaydının 453'ünün zinciri bilinmiyor; `reports/sakarya-veri.md`). İstanbul'da bu oran %37,7'dir. (Uygulamadaki rakip notunda geçen "451" yalnızca mağaza kayıtlarını sayar: 929 mağaza içinde 451; 2 toptan kaydı da eklenince 453 / 931 olur.)
- BİM'in yalnızca 2 kaydı var (İstanbul'da 75).
- Model İstanbul'da da nüfus sıralamasından ayırt edilemedi: İstanbul modelinin ilk %10 isabeti ile yalnızca-nüfus temel çizgisinin farkının %95 aralığı sıfırı içeriyor (ortalama 0,004; aralık -0,006 ile 0,016; `models/yerlesim_istanbul_market.json`, `bootstrap.fark.ana_eksi_nufus`).

**Sakarya'da ne yaya akışı sınaması (saha sayımı yapılmadı) ne de İstanbul modelinin Sakarya'ya aktarım sınaması (sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı) yapıldı.**

Kapı 6'daki "şehirler arası aktarım sonucu ya da 'yapılamadı' gerekçesi yazılı" maddesi için gerekçe bu bölümdedir; kapıyı yalnızca kullanıcı geçirir.

## 7. Uygulamada yapılanlar

- "Nerede?" sorusunda Sakarya seçilebilir; ilçe listesi şehre bağlıdır (Sakarya'nın 16 ilçesi). Her şehir için `config/sehirler.json` içinde açık bir uygulama kaydı vardır; kayıt eksikse ya da geçersizse uygulama düz bir hata verir ve sonuç göstermez (sessiz varsayılan yoktur).
- Etiketler: market, kafe/restoran, ofis ve yazılım ofisinde "Henüz sınanmadı"; spor salonunda "Zayıf" (kontrol İstanbul örneğinde yapıldı).
- Karar 59 notu ekranda görünür ve özet CSV, ayrıntılı CSV ve KML dosyalarında yer alır: "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik."
- Karar 60 tek cümlesi "Ayrıntılar ve sınırlılıklar" bölümünde ve ayrıntılı CSV/KML notlarında yer alır. İstanbul'daki sınamanın tam metni (karar 51) bu bölümde "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" başlığı altındadır; Sakarya'nın görünür metinlerinde, CSV ve KML'sinde raylı sistem, metro, Marmaray, istasyon ya da İstanbul sınama sayıları geçmez.
- Kayıtlı mekân eksikliği düz dille ve görünür: "Bu şehirde kayıtlı mekân verisi İstanbul'dan daha eksik; sonuçlar daha az bilgiye dayanıyor." Dayanak sayıları ayrıntıda ve dosyalarda, kapsam dosyasından okunarak yazılır: nüfusu 50 kişiden fazla hücrelerde kayıtlı mekânı olmayan hücre payı Sakarya %32,2 (1.012 / 3.140 hücre), İstanbul %9,0 (916 / 10.195 hücre).
- Veri kaynağı satırı şehre göre yazılır; Sakarya satırında İBB yoktur (Overture, WorldPop CC BY 4.0, NOAA/EOG VIIRS, harita © OpenStreetMap contributors).
- Eşik sıfırsa (Sakarya) rakip süzgeci cümlesi "çok" demez; "Orta düzeyde olabilir" ile "Az olsun" aynı sonucu verdiğini açıkça yazar.
- Karar 64 ve 65 (2026-12-26): market ve spor salonu sonucu, haritası, etiketi ve dosyaları artık gösterilmez; bu bölümde bu iki iş türü için yazılanlar 2026-12-22 tarihli hâli anlatır.
- Örnek ekranlar: `reports/uygulama-ornekleri.md` (Örnek 5 ve 6).

## 8. Sınırlılıklar

1. **Seyreklik.** Aday hücrelerde ulaşım, ofis ve yazılım sayımlarının %91-99'u sıfırdır (ulaşım, ofis yoğunluğu ve diğer ofisler %98'in üzerinde; İstanbul'da %75-84). Çok sayıda hücre aynı değeri alır; yüzdelik ve sıra aralığı İstanbul'dakinden az ayırt edicidir. Ayrıntı: `reports/hesaplama-faz6-sakarya-ozellik.md`.
2. **"Kayıt yok" mekân yok demek değildir.** Sıfır değerler gerçekte var olup Overture'da bulunmayan mekânlardan da doğabilir. Nüfusu 50 kişiden fazla hücrelerin %32,2'sinde (İstanbul %9,0) hiç kayıtlı mekân yoktur; bu oran sıfır değerlerin bir kısmının kayıt eksikliğinden geldiğini düşündürür, ama payı ölçülemez.
3. **Kenar etkisi.** Nüfus değerleri ham piksel rasterından, poligon dışı pikselleri de katarak hesaplanır; mekân ve market sayıları poligonla kırpıldığı için sınırın dışındakileri saymaz. Poligon sınırına 615,4 m ya da daha yakın aday hücre sayısı: **827** (nüfusu sıfırdan büyük aday hücreler; %3,6) ve **830** (`aday_f5` tanımıyla). Bu hücrelerde nüfus ve rakip/mekân sayıları aynı alanı kapsamaz; Huff talep tarafı da komşu illerin nüfusunu içermez. Etkinin büyüklüğü ölçülmedi.
4. **Raster kenarı.** 10 dakikalık dairesi raster sınırını taşan 63 hücre (%0,15) vardır; bu hücrelerde nüfus sayımı eksik kalabilir. Bölgeye etkisi ölçülmedi.
5. **İstanbul kökenli kalibrasyon.** Yürüme yarıçapı (615,4 m: 80 m/dk, dolaşım katsayısı 1,3), Huff alfa değeri (1,8), d_max (1.500 m) ve profil ağırlıkları İstanbul'dan alındı; Sakarya'da yürüme hızı, yol ağı, eğim ve köprüler hesaba katılmadı (kuş uçuşu). Hiçbiri Sakarya için kalibre edilmedi.
6. **Ulaşım bileşeni.** Sakarya kayıtlarında metro kaydı yoktur; ulaşım yalnızca otobüs durağı ve tren istasyonu kayıtlarından gelir ve %98 sıfırdır.
7. **Veri kaynağında kayıtlı rakibi olmayan hücrelerin yüksek payı.** Market için aday hücrelerin %89,9'unda, spor salonu için %96,5'inde veri kaynağında kayıtlı rakip yoktur; Huff payı bu yüzden sıralayıcı değildir (çoğu hücrede rakip bileşeni aynı). İlk 10 hücrenin tamamında veri kaynağında kayıtlı rakip yoktur (sıra aralığı: market 1-12, spor salonu 1-10). İlk 10 bölgede bu durum markette 10/10, spor salonunda 9/10'dur (bölge aralıkları, bölüm 4: market 1-10, spor salonu 1-72). Bu, çevrede rakip olmadığını göstermez.
8. **"Verisi tam" ifadesi.** İlçe kapsamı tanım gereği tamdır; bu, kayıtlı mekân verisinin tam olduğu anlamına gelmez. Bu yüzden Sakarya ekranında ve özet CSV'de kapsam cümlesi daraltıldı: "Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)." İstanbul'un cümlesi değişmedi.
9. **Nüfusa yakınlık.** Beş endeksin de nüfus sıralamasıyla çok yüksek benzerliği (bölüm 5.1) sıralamanın büyük ölçüde nüfusu yansıttığını gösterir; diğer bileşenler Sakarya'da ayrıştırıcı değildir.
10. **Bölge sıralanamayan alan.** Bölgelerin %35,7'si (4 aday hücreden az) sıralanamaz; seyrek yerleşimli ilçelerde sıralı bölge payı düşüktür (bölüm 5.3).

## Bilinen sorun: sanayi alanı

Tarih: 2026-12-25 (karar 62). Ayrıntı ve sayıların kaynağı: `reports/model-faz6-sanayi-inceleme.md`. Sıralama, skor, ağırlık, eşik ve tanım değişmedi.

**Sorun.** Sakarya market sıralamasında 1. bölge (Hendek; sıra aralığı 1-1) ve 2. bölge (Akyazı; 2-3) uydu görüntüsünde sanayi alanında görünüyor ve belirgin konut seçilmiyor. Bu, Claude'un vekil kontrolüdür; insan kontrolü değildir.

**Ek (2026-12-25).** 3. bölge de (Arifiye; sıra aralığı 2-3) uydu görüntüsünde ağırlıklı sanayi alanı görünüyor; yani market ilk 3'ünün üçü de öyle. Bu da Claude'un vekil kontrolüdür; insan kontrolü değildir. Aşağıdaki nüfus ve market hesapları yalnızca ilk iki bölge için yapıldı; 3. bölgenin nedeni incelenmedi.

**İnceleme özeti.** Aralıklar yalnızca ağırlık oynatmasını (0,8-1,2 katı, 1.000 deneme) gösterir; veri hatasını göstermez.

- Nüfus verisi (WorldPop) bu iki bölgenin içine 2.425 ve 2.639 kişi yazıyor.
- İç nüfus sıfır sayılırsa sıralar 19 (11-21) ve 24 (17-30); dış nüfus sıfır sayılırsa 3 (3-3) ve 4 (4-4) olur.
- İki bölgede kayıtlı market yok; her bölge merkezine bir market konsaydı sıralar 77 (59-102) ve 117 (97-147) olurdu. Kayıt olmaması orada market olmadığı anlamına gelmez.
- **Neden kanıtlanmadı.** Nüfusun sanayi yapılarına yanlış yazıldığı bir tahmindir; dışarıdaki nüfusun gerçek yerleşim olup olmadığı bilinmiyor.
- **Sonraki sınama (2026-12-25, `reports/model-faz6-sanayi-sinama.md`).** İki şehirde beş iş türünün ilk 10'undaki bölgelere uydu görüntüsünden bakıldı (Claude'un vekil kontrolü; insan kontrolü değil). Sakarya market ilk 10'unun 9'u (Hendek ve Akyazı dahil) sanayi alanı görünüyor. Kayıtlara dayalı ölçüt, Hendek ve Akyazı dışındaki 63 bölgede 7 sanayi bölgesini yakaladı, 6'sını kaçırdı, 2 yanlış alarm verdi. İlk 10 dışındaki bölgelere bakılmadı.

**Uygulamada ne yapıldı.** İki şehirde ve beş iş türünde (2026-12-26'dan beri Sakarya market ve spor salonu hariç; karar 64, 65), sonuç listesinin üstünde görünür bir not vardır (tahmini nüfus verisinin fabrika ve depo alanlarını da insan yaşıyor gibi gösterebileceği; markette ve spor salonunda ayrıca kayıtlı rakip görünmemesinin puanı yükselttiği). Her sonuç kartında ve ayrıntılı CSV'de bölge merkezini açan "Uydu görünümünde bak" bağlantısı vardır. Bağlantı yalnızca dış bağlantıdır; uygulama Google'dan veri okumaz.

**Süren ve gelecek iş.** Seçenek B'nin sınaması kullanıcı isteğiyle yapıldı: ölçüt sonuçlara bakılmadan sabitlendi (`tasks/faz6-sanayi-olcut-sinama.md`). Ölçüt 13 sanayi bölgesinin 6'sını kaçırdı; bölgelere uyarı işareti eklenmedi (kullanıcı, karar 64).

**Karar 64 (2026-12-25).** Uygulamada Sakarya ve Market seçilince sonuç, harita ve indirme gösterilmez; yerine nedeni ve ne yapılabileceğini anlatan kısa bir metin çıkar. Sıralama, skor, ağırlık ve veri dosyaları değişmedi. Metindeki sayı bütün Sakarya'nın süzgeçsiz ilk 10'u içindir; sıralama yeniden üretilirse yeniden sayılmalıdır.

**Karar 65 (2026-12-26).** Kullanıcı 10 bölgeye uydu görünümünden baktı (insan kontrolü; `reports/kapi6-bolgeler.md`). Sakarya'da sanayi gördüğü iki bölge spor salonu 1. (Hendek, aralık 1-2) ve 2. (Arifiye, aralık 1-2) sırasıdır; İstanbul'daki 5 bölgede sanayi görmedi. Bu yüzden Sakarya spor salonu sonucu da market gibi gösterilmez. Sakarya'da kafe/restoran, ofis ve yazılım ofisi gösterilmeye devam eder.

## 9. Bilinmeyenler ve riskler

- **Doğrulama yok.** Sakarya'da ne saha sayımı ne yolcu verisi ne de şube verisi var; endeksin gerçek ilgili-insan yoğunluğuyla ilişkisi **bilinmiyor**. Vekil doğrulama (yerleşim modeli) Sakarya'da kurulmadı (karar 60). Hiçbir sonuç "doğru" ya da "iyi" diye sunulamaz.
- **Döngüsellik riski.** Endeks bileşenleri aynı mekân kaynağından (Overture) türetilir; ileride bir vekil doğrulama yapılırsa pozitif etiket de aynı kaynaktan geleceği için, etiketin ve özelliğin birbirini beslememesi için etiketlenen kategorinin yoğunluğu özellikten çıkarılmalıdır. Sakarya için böyle bir doğrulama yapılmadığından bu risk ölçülmedi.
- **Zaman sızıntısı riski.** Bütün girdiler tek bir anlık kesittir (Overture 2026-11-18, WorldPop 2025, VIIRS 2025); test tarihi öncesi ayrımı yoktur. Sakarya'da ileriye dönük bir test tasarlanmadı; mekân kaydı zaman içinde değiştikçe sonuçların ne kadar oynadığı bilinmiyor.
- **Kayıt eksikliğinin nedeni bilinmiyor.** Zincir bilgisinin eksikliği ve BİM kaydının azlığı gerçek bir fark mı, veri kaynağının Sakarya kapsamı mı bilinmiyor (`reports/sakarya-veri.md`).
- **Ağırlıklar** İstanbul'dan alınmıştır; Sakarya için uygun olup olmadığı bilinmiyor. Dört profilin onay durumu dosyalarında yazılıdır; üçü "geçici onay"dır (kafe/restoran, ofis, yazılım ofisi).
- **Sıra aralığının kapsamı.** Aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını, kayıt eksikliğini ve işletme başarısını göstermez.
- **Spor salonu kalite kontrolü** İstanbul örneğinde yapıldı; Sakarya'daki 193 kaydın ne kadarının gerçekten spor salonu olduğu bilinmiyor.
- **Rakip süzgeci:** Sakarya'da "Orta" ve "Az olsun" aynı bölgeleri eler; bunun kullanıcı için yeterince anlaşılır olup olmadığı tarayıcıda denenmedi.
- **Başsız test kapsamı:** ekran metinleri ve öğe yapısı sınandı; görsel düzen, harita karoları, tarayıcı ve Excel'de açılış sınanmadı (kullanıcı tarayıcı kontrolü gerekir).

## 10. Dosyalar

Git'e girenler: `models/endeks_ozet_sakarya.json`, `models/endeks_ozet_market_tek_sakarya.json`, `models/endeks_ozet_spor_salonu_sakarya.json`, `models/bolge_ozet_sakarya.json`, `models/betimleme_sakarya.json`, `models/poi_kapsam_sakarya.json`, `models/spor_salonu_sayim_sakarya.json`, `reports/model-faz6-market-tek-sakarya.md`, `reports/endeks_hist_*_sakarya*.png`, bu rapor. Git dışı: `features/*sakarya*.parquet`, `data/uygulama/sakarya/`. Hiçbirinde bölge/hücre kimliği ya da işletme adı yoktur.
