Karar: KABUL

# Değerlendirme (Tur 1: RED; Tur 2: KABUL, bkz. sondaki Tur 2 bölümü): faz5-market-tek, A bölümü (tek market endeksi ve ikinci kayıt) + D belgesi `reports/not-faz2-4-market-bicim.md`

Tarih: 2026-12-18. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz5-market-tek.md` A ve D. Yaya akışı hesaplanmadı.

## Özet
Hesaplar ve ikinci kayıt bağımsız olarak doğrulandı. Rakip sayıları 40.132 hücrenin hepsinde aynı, Huff çekimi 5,5e-12 farkla aynı, ham skor ve endeks 0 farkla aynı. İlk 10, rakip = 0 sayıları, Spearman değerleri, ortaklıklar ve sıra aralıkları da aynı çıktı. Kayıt bütünlüğü sağlam: arşiv SHA-256 değerleri tutuyor ve kayıttaki kod sürümü dosyaları birebir yeniden üretiyor. RED kararı yalnızca **belgelerdeki üç eksik** nedeniyle verildi. Hiçbir dosya yeniden hesaplanmayacak.

## 1. Kod kontrolü

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Tam pytest | `.venv/Scripts/python.exe -I -m pytest -q`: **795 passed in 199.18s** | geçti |
| İkinci kayıt doğrulaması | `tools/market_tek.py --sehir istanbul --dogrula`: "kontrol edilen dosya: 3 ... DOĞRULAMA: TAMAM", UYARI satırı yok, rc=0 | geçti |
| İlk kayıt doğrulaması | `tools/ileriye_kayit.py --sehir istanbul --dogrula`: "kontrol edilen dosya: 14 ... DOĞRULAMA: TAMAM", UYARI satırı yok, rc=0 | geçti |
| Ad taraması | `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)", 424 tekil ad | geçti |
| Çıktılar var ve boş değil | `features/endeks_market_tek_istanbul.parquet` 18.071 satır, 28 sütun (eski endeks dosyalarıyla aynı sütun düzeni); `features/market_tek_ozellik_istanbul.parquet` 40.132 satır (h3, rakip_10dk_market, cekim_market_a18); `models/endeks_ozet_market_tek_istanbul.json` 34.426 bayt; `reports/endeks_hist_market_tek_istanbul.png` 37.043 bayt (görsel olarak bakıldı, boş değil); `models/ileriye_kayit_market_tek_istanbul.json` 7.118 bayt; `data/arsiv/2026-12-market-tek/` altında 3 dosya | geçti |

## 2. Bağımsız yeniden hesap (kendi kodum, proje araçları içe aktarılmadı)
Kendi haversine (R = 6.371.008,8 m) ve Huff uygulamamı yazdım (alfa 1,8, d_max 1.500, d_min 50, talep = nüfus > 0). Yüzdelik normalizasyonu, ağırlıklı toplamı ve ağırlık oynatmayı da kendim kurdum. Market dosyasından yalnızca nokta_turu, lat ve lon sütunlarını okudum.

| Ölçü | Benim hesabım | Rapor / dosya |
|---|---|---|
| Mağaza / toptan | 9.560 / 55 | 9.560 / 55 |
| `rakip_10dk_market` (40.132 hücre) | farklı hücre sayısı 0 | aynı |
| `cekim_market_a18` | en büyük mutlak fark 5,5e-12 | aynı |
| `ham_skor`, `endeks` (18.071 aday) | en büyük fark 0,0 / 0,0 | aynı |
| İlk 10 H3 ve rakip sayıları | `891ec9c5317ffff` ... `891ec911ac3ffff`; [0, 10, 9, 11, 7, 11, 11, 10, 13, 10] | rapor tablo bölüm 2 ile aynı; ilçe kodu yapısı 7/1/1/1 |
| Rakip = 0: aday / ilk %10 (1.807) / ilk 10 | 8.964 / 112 / 1 | 8.964 / 112 / 1 |
| Eski biçimlerle Spearman | 0,9565 / 0,9558 / 0,9997 | aynı |
| İlk 10 / ilk 20 / ilk %10 ortaklığı | 0-0-1.008; 0-0-955; 7-15-1.756 | aynı |
| `nufus_10dk` ile / `skor_ana` ile Spearman | 0,9556 / 0,9309 | aynı |
| Sıra aralığı (ilk 20; 1.000 deneme, seed 20261208, 0,8-1,2) | p5, p95 ve p(ilk 10) dosyayla birebir aynı (ör. sıra 9: 6-26, 0,585) | aynı |
| İlk %10 (kesirli) özeti | endeks > 90 olan 1.807 hücre, = 90 olan 1 hücre: kesir 1/10 | kayıttakiyle aynı |
| Kayıtlı S2 değerleri | `models/market_bicim_inceleme_istanbul.json` senaryolar.S2 (üç biçim): 8.964, 112, 1; Spearman 0,95655 / 0,95577 / 0,99971; ilk 10 ilçe Güngören 7, Bağcılar 1, Esenyurt 1, Zeytinburnu 1 | rapor ve özet JSON ile aynı (`saglama.tuttu = true`, fark 0,0) |

Ham ışık, nüfus ve POI sütunları `features/h3_ozellikler_istanbul.parquet` (isik, nufus_10dk, poi_10dk) ile aynı.

## 3. Sıra, dokunulmayacaklar, ezilme
- **Commit sırası:** `c47808b` (2026-12-17 18:21:58) karar 50, `tasks/faz5-market-tek.md` ve `models/profiller_v2/market.json` dosyalarını içeriyor. Sonuç dosyalarının zamanları daha sonra: test 18:30:13, özellik ve endeks 18:33:06, özet ve histogram 18:33:07, arşiv 18:33:50, kod 18:35:09, kayıt 18:35:11, rapor 2026-12-18 15:00. Görev dosyası commit'tekiyle aynı (`git show c47808b:tasks/faz5-market-tek.md | diff` boş). Profilin SHA-256 değeri (e86a67a4...) commit'tekiyle, kayıttakiyle ve arşivdekiyle aynı.
- **Dokunulmayacaklar:** `git status` çıktısında değişen izlenen dosya yok, yalnızca 7 yeni izlenmeyen dosya var. `find ... -newer tasks/faz5-market-tek.md` yalnızca yeni market-tek dosyalarını ve `reports/not-faz2-4-market-bicim.md` dosyasını listeliyor. `data/arsiv/2026-12/`, eski `features/endeks_istanbul_*`, `features/yerlesim_*`, `models/yerlesim_*`, `models/profiller/`, `config/`, eski `reports/kapi5-*` ve `reports/endeks_hist_*` dosyalarından hiçbiri değişmedi. İlk kaydın SHA-256 değeri (48497d75...) atıftakiyle aynı.
- **Araç yasağı:** Eski araçların hiçbir çıktısının zaman damgası değişmedi. Kod eski araçlardan yalnızca işlev içe aktarıyor (`mb.ozellik_uret`, `mb.endeks_bellek`, `mb.senaryo_kumeleri`, `ec.calistir_profil`). `calistir` ve `kaydet` var olan dosyayı ezmiyor (`MarketTekHatasi`, `ArsivCakismasi`). Overture 2026-10-21 ve `data/firma/` kodda açılmıyor.
- **İkinci kaydın A.4 ile uyumu:** Kayıtta şunlar var: esas sıralama notu ("market için esas sıralama (karar 50) ..."), `ilk_kayit_atif` (dosya, SHA-256, tarih, commit, arşiv), kesirli ilk %10 kuralı, karar 42 test kuralı (eşik 0,20), temel çizgi ve POI dosyaları için ilk kaydın SHA-256 değerleri, eski üç biçimin yanıltıcı notu ve karar 50 rakip notu. Bu SHA-256 değerleri disktekilerle aynı: 1764a371..., e0217f7f..., b2c8c113... Yeni kod SHA-256 değeri (98194861...) bugünkü `tools/market_tek.py` ile aynı.
- **İlk taslak kaydın yeniden yazılması (etkisi):** Arşiv dosyaları 18:33:50'de yazıldı, kod 18:35:09'da düzeltildi, kayıt 18:35:11'de yeniden yazıldı. Arşivdeki iki parquet dosyasının SHA-256 değeri `features/` altındakilerle aynı. Ayrıca bugünkü kodun `hesapla()` işlevini bellekte (dosya yazmadan) çalıştırdım: endeks ve özellik tabloları dosyalarla `DataFrame.equals` ile **birebir aynı**. Yani veri bütünlüğü etkilenmedi. Ancak (a) dosyaları üreten kod sürümü kayıttaki kod sürümünden farklı; bu farkın çıktıyı değiştirmediği gösterildi. (b) Taslak kayıt proje klasörünün dışına taşındı. Bu, "var olan kayıt ezilmez" kuralının amacına ve CLAUDE.md kural 10'a (yalnızca proje içinde çalış) aykırı. (c) Raporda bu durumdan söz edilmiyor. Bkz. zorunlu düzeltme 1.

## 4. Rapor içeriği (`reports/model-faz5-market-tek.md`)
- Sıra aralığı: ilk 10 / ilk 20 tablosunda p5-p95, ortanca, p(ilk 10) ve p(ilk 20) var. Özette 1-26 ve 0,50-0,97 aralıkları yazılı. "İlk 10 kesin liste değil" uyarısı var (satır 7, 33-58, 66).
- Karar 48 cümlesi ve karar 50 ek cümlesi tam metin olarak var (satır 163-164). Karar 50 rakip notu da tam metin (satır 12, 60, 159).
- Yeni endeks için yaya akışı sonucu yok (satır 11, 164). Eski üç değer (0,1652 / 0,1133 / 0,0873) yalnızca "önceden bilinenler" bölümünde, karar 50'den alıntı olarak geçiyor.
- "Önceden bilinenler" bölümü var (satır 166-168), ama eksik alıntı: bkz. zorunlu düzeltme 2.
- Ciro, siyasi veri ve işletme adı yok. Yalnızca "ciro ... değildir" gibi olumsuz uyarılar var. Ad taraması TEMİZ. Testlerde yalnızca serbest zincir adları kullanılmış (`tests/test_market_tek.py:35`).
- Uygulamada yasak sözcükler (yalnızca gözlem; rapor uygulama ekranı değildir): "olasılık" bir kez geçiyor: satır 7, "ilk 10'da kalma olasılığı 0,50 ile 0,97". Bölüm 2'de aynı ölçü "kalma oranı" diye anlatılıyor. "doğruluk" bir kez olumsuz kullanımda geçiyor: satır 157, "doğruluk ölçüsü değildir". "güven" ve "model destekli" geçmiyor. Bu ifadeler Faz 6 ekranına taşınmamalı.

## 5. D belgesi (`reports/not-faz2-4-market-bicim.md`)
- `reports/hesaplama-faz5-market-bicim.md` ile karşılaştırıldı: 126 / 248 / 9.186 / 9.560 (satır 13), indirim etiketlilerin zinciri bilinen sayısı 0 (satır 14), 4.510'un 4.505'i (satır 14), 18-52 market (satır 158; 615,4 m, biçime bakılmaksızın), BİM 75 (satır 52), 3.593 (satır 64). Hepsi **aynı**.
- "Faz 3 etkilenmez" iddiası doğru: `reports/model-dogrulama.md` satır 10'a göre rakip ve Huff kullanılmadı.
- "Beyaz alan" bölümü `reports/rapor-taslak.md` satır 132-135'te var.
- Sorunlu iki ifade: bkz. zorunlu düzeltme 3.

## 6. Kapı 5 kontrol listesi (`tasks/kapi-kontrol-listesi.md` satır 45-56; bu alt görevle ilgili kısmı)

| Madde | Kanıt | Durum |
|---|---|---|
| pytest geçiyor | 795 passed | geçti |
| Profil dosyası var, ağırlıklar gerekçeli | `models/profiller_v2/market.json`: beş bileşenin hepsinde `agirlik_durumu: gerekceli` ve gerekçe metni var; ağırlık toplamı 1,0 | geçti (yeni market profili) |
| Mekânsal blok CV / sızıntı | Bu alt görevde değişen yok; önceki adımlarda denetlendi | uygulanmaz |
| Temel çizgi ve ablasyon | `nufus_10dk` ile Spearman 0,956 ve ortaklıklar (satır 128); bileşen çıkarma tablosu (satır 74-80) | geçti |
| Zamansal test / ileriye dönük kayıt | İkinci kayıt başladı; `--dogrula` TAMAM; ilk kayıt değişmedi (TAMAM, 14 dosya) | geçti (düzeltme 1 açıklaması gerekli) |
| Eşikler sonuçlardan önce | `tasks/faz5-esikler.md` son commit 7ac7d2e (2026-12-10), değişmedi; karar 50'ye göre yeni eşik dosyası gerekmiyor; tanım commit'i c47808b sonuçlardan önce | geçti |
| Histogram, dar aralıkta toplanma yok | Ham skor yaklaşık 0,09-0,86 arasında; p95-p5 0,6041. Üstte yoğunlaşma var: ilk 20 aralığı 0,0232; 30 bağlı hücre | geçti (üst uçtaki sıkışma sıra aralığıyla birlikte okunmalı) |
| Kararlar yazılı | Karar 50: `tasks/kararlar-faz5.md` satır 116-126 | geçti |
| Ciro / siyasi / data/firma yok | grep ve kod incelemesi: yok | geçti |
| Kullanıcının gözle bakacakları (haritalar) | C görevine ait; bu denetimin dışında | beklemede |

## Zorunlu düzeltmeler
1. **İlk taslak kaydı açıklayın** (`reports/model-faz5-market-tek.md` bölüm 7, satır 131-145). Bölüm 7'ye kısa bir not eklenmeli: ilk taslak 18:33:50'de yazıldı; kod düzeltmesinden sonra kayıt 18:35:11'de yeniden yazıldı; taslakla son kayıt arasında hangi alanların farklı olduğu (en azından `kod_sha256`) belirtilmeli; arşiv dosyalarının değişmediği ve bugünkü kodun dosyaları birebir ürettiği yazılmalı. Taslağın bugün nerede durduğu yöneticiye ve kullanıcıya bildirilmeli. Yönetici kullanıcıya sormalı: taslak proje içine, git dışı bir yere geri alınsın mı (ör. `data/arsiv/2026-12-market-tek/` altında `taslak` adlı bir alt klasör), yoksa silinsin mi? Proje dışında kalmamalı (CLAUDE.md kural 10). Kayıt JSON'u ve arşiv dosyaları **değiştirilmemeli**.
2. **"Önceden bilinenler" alıntısını tamamlayın** (`reports/model-faz5-market-tek.md:168`). Karar 50'deki şu cümle (`tasks/kararlar-faz5.md:124`) eksik: "Yeni tanımın yaya akışı sonucu hesaplanmadı; ancak eski "mahalle market" sonucu (0,0873) bilindiği için yeni değerin ona yakın çıkması beklenir." Bölüm başlığı karar 50'ye atıf yaptığı için bu cümle de yazılmalı.
3. **D belgesindeki iki ifadeyi düzeltin** (`reports/not-faz2-4-market-bicim.md`):
   - (a) Satır 21, "Oranlar doğru": dayanağı yok. Faz 2-4 oranları (%94,9, %89,4; `reports/rapor-taslak.md:181`) yeniden denetlenmedi; Faz 5 aday hücrelerinde oranlar %94,7 ve %89,1. Öneri: "Oranlar o dönemin hesabıdır (Faz 5 aday hücrelerinde %94,7 ve %89,1); nedeni yazılmamıştı: ..."
   - (b) Satır 20, "Spearman 0,9997": satır 9 "Sayılar `reports/hesaplama-faz5-market-bicim.md` dosyasındandır" diyor, ama o dosyada bu değer "1,000" olarak yuvarlanmış. 0,9997 değerinin kaynağı `models/market_bicim_inceleme_istanbul.json` ya da `reports/model-faz5-market-tek.md` olarak yazılmalı.

**Uyarı:** Düzeltme 1 ve 2 için `tools/market_tek.py` değiştirilirse kayıttaki `kod_sha256` artık tutmaz ve `--dogrula` "kod kayıttan sonra değişmiş" UYARI'sı verir. Bu yüzden ya rapor dosyası doğrudan düzenlenmeli ya da `--rapor-yeniden --dis` ile yazılmalı. Kod değiştirilirse bu UYARI raporda açıklanmalı. Hiçbir veri, endeks, kayıt ya da arşiv dosyası yeniden üretilmemeli.

## İsteğe bağlı öneriler
- Bölüm 6 tablosunda (satır 118) mahalle market Spearman değeri "1,000" yazıyor; özetteki 0,9997 ile tutarlı olması için 4 basamak kullanılabilir.
- Satır 7'deki "kalma olasılığı" yerine bölüm 2'deki gibi "kalma oranı" yazılabilir. Faz 6 ekran diliyle de uyumlu olur.
- Türkçe ekler: "%49,6'inde" yerine "%49,6'sında", "%6,2'unda" yerine "%6,2'sinde" (satır 8), "99'inde" yerine "99'unda" (satır 107).
- Bölüm 3'teki ilçe dağılımının yanına "(sıra aralıkları bölüm 2)" eklenebilir.

## Kullanıcıya bakılacaklar
1. İlk 10'un 7'si Güngören'de toplanıyor (p(ilk 10) 0,50-0,97). Kapı 5 haritalarında (C görevi) bu hücrelere uydudan bakın. 1. sıradaki Esenyurt hücresi `891ec9c5317ffff`, rakip sayısı 0 olan tek ilk 10 hücresi.
2. Taslak kaydın proje dışındaki kopyası geri alınsın mı, silinsin mi? Kararı siz verin (düzeltme 1).
3. Yeni endeks eski "mahalle market" endeksiyle neredeyse aynı (Spearman 0,9997; ilk 10'da 7/10 ortak). Faz 2-4'teki mahalle market tablolarını okurken D notunu birlikte okuyun.

---

## Tur 2 (2026-12-18): yalnızca üç zorunlu düzeltme ve `--dogrula`

Kapsam: Bu turda yalnızca Tur 1'in üç zorunlu düzeltmesi, uygulanan iki isteğe bağlı öneri ve ikinci kayıt doğrulaması denetlendi. Yeni hesap yapılmadı.

**Değişmeyenler**
- `tools/market_tek.py` SHA-256 değeri hâlâ `98194861...`; kayıttaki `kod_sha256` ile aynı.
- `models/ileriye_kayit_market_tek_istanbul.json` değişmedi: zaman damgası 2026-12-17 18:35:11.
- Arşivdeki üç dosyanın SHA-256 değerleri Tur 1'deki gibi: `36c19416...`, `7287c231...`, `e86a67a4...`.
- Tur 1 raporundan sonra değişen dosyalar (`find -newer`) yalnızca `reports/model-faz5-market-tek.md` ve `reports/not-faz2-4-market-bicim.md`.
- `git status`: değişen izlenen dosya yok.

**Komut çıktıları**
- `tools/market_tek.py --sehir istanbul --dogrula`: "kontrol edilen dosya: 3 ... DOĞRULAMA: TAMAM", UYARI yok, rc=0.
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: "kontrol edilen dosya: 14 ... DOĞRULAMA: TAMAM".
- `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)".

| Düzeltme | Kanıt | Sonuç |
|---|---|---|
| 1. Kaydın yazılış sırası ve taslak | Bölüm 7, satır 145'e not eklendi. Taslak proje içinde ve git dışında: `data/arsiv/2026-12-market-tek-taslak/ileriye_kayit_market_tek_ilk_deneme.json`. `.gitignore:34 data/arsiv/` kuralına giriyor. Dosyanın SHA-256 değeri `3ad0bf06...`, raporda yazılanla aynı; özgün zaman damgası (2026-12-17 18:33:50) korunmuş. Taslakla son kayıt arasındaki `diff`: yalnızca satır 158, `kod_sha256` (`05e6a4d7...` → `98194861...`). Bu, raporun "tek fark" iddiasıyla aynı. Notta iki tespit daha yazılı: dosyaların düzeltme öncesi kodla üretildiği ve kural 10 ihlali. Taslağın saklanması kararı kullanıcıya bırakılmış. | düzeltildi |
| 2. "Önceden bilinenler" | Satır 169'daki cümle `tasks/kararlar-faz5.md:124` ile birebir aynı: "Yeni tanımın yaya akışı sonucu hesaplanmadı; ancak eski "mahalle market" sonucu (0,0873) bilindiği için yeni değerin ona yakın çıkması beklenir." | düzeltildi |
| 3a. D notu, "oranlar doğru" | Satır 20'de artık şu yazıyor: "Faz 2-4 oranları (%94,9 / %89,4) bu notta yeniden denetlenmedi; Faz 5 aday hücrelerinde aynı oranlar %94,7 / %89,1". %94,7 ve %89,1, `reports/hesaplama-faz5-market-bicim.md:15` ile aynı. | düzeltildi |
| 3b. D notu, 0,9997 kaynağı | Satır 19'da kaynak `reports/model-faz5-market-tek.md` olarak yazılmış. Değer o raporun satır 9 ve 118'iyle ve Tur 1'deki bağımsız hesabımla (0,9997) aynı. | düzeltildi |
| İsteğe bağlı: "olasılık" | Satır 7'de artık "kalma oranı (denemelerin payı)" yazıyor. Raporda "olasılık" sözcüğü kalmadı. | uygulandı |
| İsteğe bağlı: 1,000 | Satır 118'de artık 0,9997 yazıyor. | uygulandı |

**Kalan gözlemler (zorunlu değil)**
- Rapor elle düzenlendi; kod değişmedi. Bu yüzden `market_tek.py --rapor-yeniden` yeniden çalıştırılırsa satır 7, 118, 145 ve 169'daki düzeltmeler kaybolur. O komut bu rapor için çalıştırılmamalı, ya da çalıştırılmadan önce düzeltmeler koda taşınmalı (bu durumda kod SHA-256 uyarısı açıklanmalı).
- Türkçe ek hataları duruyor: satır 8'de "%49,6'inde" ve "%6,2'unda", satır 107'de "99'inde". Bunlar isteğe bağlıydı.

**Tur 2 kararı: KABUL.** Üç zorunlu düzeltme kanıtla uygulanmış. Kod, kayıt ve arşiv değişmemiş. `--dogrula` TAMAM ve UYARI yok. Raporda ciro tahmini, aralıksız sıralama iddiası ya da siyasi veri yok. Kapı 5'i yalnızca kullanıcı geçirir. B ve C bölümleri ayrıca denetlenecek.

**Kullanıcıya bakılacaklar (Tur 2)**
1. Taslak kayıt (`data/arsiv/2026-12-market-tek-taslak/`) saklansın mı, silinsin mi? Git dışında duruyor; karar sizin.
2. İlk 10'un 7'si Güngören'de. Kapı 5 haritalarında (C görevi) bu hücrelere ve rakip sayısı 0 olan Esenyurt hücresine (`891ec9c5317ffff`) uydudan bakın.
3. Rapordaki "yeni değerin 0,0873'e yakın çıkması beklenir" cümlesi, yaya akışı sonucu (B görevi) geldiğinde o sonuçla birlikte okunmalı.
