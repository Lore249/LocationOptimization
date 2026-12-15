# Hesaplama raporu: Faz 5, Adım 5.6, A bölümü — İBB yolcu verisi ve istasyon eşlemesi

Tarih: 2026-12-15. Ajan: hesaplama-ajani. Görev dosyası: `tasks/faz5-geriye-test.md` (commit 7208190, yalnızca A bölümü). Eşik dosyası: `tasks/faz5-esikler.md` (2fbe531, 7ac7d2e; değişmedi). Dayanak: `tasks/kararlar-faz5.md` karar 16-18, 20, 24-27, 41-43, 47.

## Durum
- **Test için birim listesi kuruldu.** Kalan birim: **244** (toplam birim 257). Kapsama oranı: **0.9444925843916806** = 1.064.135.800 / 1.126.674.595 (yuvarlanmadan).
- **"Yapılamadı" koşulu SAĞLANMIYOR** (kalan 244 ≥ 50 ve oran 0.9445 ≥ 0,80); yani test B bölümünde yapılabilir. Eşik ve kural olduğu gibi uygulandı; değiştirilmedi.
- Eşleşmeyen istasyon: 12 yolcu anahtarı (8 "eşleşmedi", 4 "belirsiz"), paydadaki yolculuğun %1.241'i. Elle eşlenen: 78 anahtar.
- **Durma noktası:** A bölümü bitti; B bölümüne başlanmadı. Eşleme tablosu ve birim listesi, `degerlendirici` KABUL verip yönetici commit edene kadar bekler (görev A.7). Commit yapılmadı.
- **Yasağa uyum beyanı:** yolcu sayısı ile endeks, nüfus, POI ya da model skoru yan yana getirilmedi; ilişki, sıra uyumu ya da grafik hesaplanmadı. Endeks dosyalarından yalnızca `features/kategori_10dk_istanbul.parquet` içindeki `h3`, `adm2_pcode` ve `aday_f5` sütunları okundu (aday ve il içi kontrolü için); başka sütun okunmadı. Birim listesinde endeks sütunu yoktur. Okunan bu üç sütun yolcu sayısıyla herhangi bir hesapta birleştirilmedi (aday kontrolü yalnızca birimi dışarıda bırakıp bırakmamak içindir).

## Girdi
- `data/ham/ibb/2025-yili-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari_cce8e138.csv` (git dışı): 135.783 satır, 14.918.010 bayt, SHA-256 `4a29666dd7e2d74e45aee9af46465ad332b73acdb9de8f3f074df471bd9dced9`.
- `data/ham/ibb/rayli-sistem-istasyon-noktalari-verisi_3dc8203f.geojson` (git dışı): 362 nokta (313 "Mevcut Hattaki İstasyon", 49 "İnşaat Aşamasında"), 146.274 bayt, SHA-256 `956c23165116ae38396fc27e2d1f87d2e148176c148eecd257db0c48752d6f0d`.
- `features/kategori_10dk_istanbul.parquet`: yalnızca `h3`, `adm2_pcode`, `aday_f5` (40.132 hücre).
- `config/ibb_hat_proje_istanbul.csv`, `config/ibb_istasyon_esleme_istanbul.csv` (aşağıda).

## Çıktı
| Dosya | SHA-256 |
|---|---|
| `config/ibb_istasyon_esleme_istanbul.csv` (362 satır: 361 yolcu anahtarı, Esenler için ikinci hedef satırı) | `adc14079aeb1af8eb2026ce3d8527545fdd0ddc6aed930ecde6d6b357b866345` |
| `models/geriye_test_birimler_istanbul.csv` (257 birim) | `47272ab969b9318f70b84595d85500be6abee7d634f53063486a4c84f060eab9` |
| `config/ibb_hat_proje_istanbul.csv` (ek, 22 satır) | `bc5a2cb53101efd54f18701476b8fddea73e297f2d5901e3aaaf44f4ab830e1e` |
| `models/geriye_test_a_ozet_istanbul.json` (ek) | `5e9aaaacba64fa03af69ce96f3478106ea0b3578c3f0003baac049525493d5bc` |

Kod: `tools/geriye_test.py`, test: `tests/test_geriye_test.py`. Ayrıca `data/KUNYE.md` (İBB bölümü eklendi; mevcut satırlara dokunulmadı) ve `ATTRIBUTION.md` (bölüm 5, İBB atfı).

**Planlanandan farklı ek dosyalar ve nedenleri**
- `config/ibb_hat_proje_istanbul.csv`: yolcu verisindeki hat adı ile konum verisindeki proje adı farklı biçimdedir ve bire bir değildir (karar 25: `M1` ↔ `M1A`/`M1B`, `IETT TUNEL` ↔ F2, TCDD ↔ Marmaray). Otomatik ad eşleşmesi hattı bilmek zorundadır; bu bilgi şehre özel olduğu için koda gömülmedi (kural 12), şehirli bir yapılandırma dosyası olarak tutuldu. Her satırın gerekçesi vardır. Üç satır elle varsayımdır: TCDD (Marmaray), TCDD Gayrettepe-Havalimanı (M11), TCDD Sirkeci-Kazlıçeşme (konumda "Tramvay Hattı" adıyla). Marmaray adı yolcu verisinde geçmez; yolcu hattı işletmeci adıyla (TCDD TASIMACILIK A.S.) verilmiştir.
- `models/geriye_test_a_ozet_istanbul.json`: raporun sayılarının koddan gelmesi için (satır sayıları, payda/pay, eşleşmeyenler, birim-nokta birleşimleri, gün kapsamı). Yolcu dışında hiçbir değişken içermez, endeks sütunu yoktur. B bölümünün planlanan `models/geriye_test_istanbul.json` dosyası değildir.
- `data/ham/ibb/.parcalar/` (git dışı): indirme aracının sayfa dosyaları; araç silmez, silmedim.

## Ne yapıldı
### 1. İndirme
`tools/ibb_indir.py` ile iki kaynak indirildi (yalnızca 2025 yolcu; konum tek kaynak). Sunucu bu kez hızlı ve kesintisizdi: toplam yaklaşık 15 saniye; sayfa boyutu 10.000 kabul edildi (`--sayfa-boyutu 5000` gerekmedi); atlanan/yeniden denenen sayfa yok. Yolcu veri seti `datastore` yöntemiyle (14 sayfa, satır sayısı API `total` ile aynı: 135.783), konum `dosya` yöntemiyle indirildi. SHA-256 değerleri `data/ham/ibb/MANIFEST.json`, sürüm ve lisans `data/KUNYE.md` içindedir. Başka yıl ya da veri seti indirilmedi. Not: CSV, aracın datastore'dan kendi ürettiği CSV'dir; resmî CSV dosyasıyla bayt eşitliği doğrulanmadı (araç raporundaki sınırlılık).

### 2. Sütun tanımları (veri setinin açıklamasına göre)
- Veri setinin açıklaması yalnızca şunu söyler: "yolcu sayısı, yolculuk sayısı, hat, istasyon adı, ilçe, enlem ve boylam gibi bilgilere erişilebilmektedir". **`passage_cnt` ile `passanger_cnt` sütunlarının tanımı yoktur; hangisinin yolcu, hangisinin yolculuk (geçiş) sayısı olduğu belirsizdir.** Sütun adlarından "passage = geçiş/yolculuk, passanger = yolcu (yazım hatalı)" çıkarımı yapılabilir, ama bu bir çıkarımdır, doğrulanmadı. Alan türü portalda `text`'tir.
- Veriden gözlenen (tanım değil): her satırda `passanger_cnt` ≤ `passage_cnt` (897 satırda eşit, 134.886 satırda küçük); toplamları 1.126.674.595 ve 1.058.699.202; oran 0,9397. İkisinde de 0, negatif ya da sayıya çevrilemeyen değer yok.
- Görev kuralı gereği yolcu ölçüsü `passage_cnt`'tir. Yolcu dosyasındaki koordinat sütunları (`longitude`, `latitude`) kullanılmadı.

### 3. Gün kapsamı
Dosya 2025'in **365 gününün 365'ini** kapsar (en az bir satırı olan gün; ilk 2025-01-01, son 2025-12-31, eksik gün yok). Hiçbir satır yıl dışı ya da bozuk tarihli değildir. Satır sayısı aylara göre 10.354 (Şubat) ile 11.687 (Aralık) arasındadır. Bir (istasyon, gün) için birden çok satır vardır: 5.687 çift için toplam 11.739 satır (1.971'inde `station_number` ya da `town` farklı; kalan 3.716'sında kod ve ilçe aynı, koordinat sütunları ve sayılar farklı; ayrım değerlendiricinin yeniden hesabından). Satırların hiçbiri tam yinelenmiş değildir: yalnızca ilçe (`town`) sütunu farklı olan bir çift vardır (aynı hat, istasyon, gün, kod ve değerler; ilçe Güngören / Bağcılar; 2025-08-28, M3 hattı, bir Mahmutbey holü). Kural gereği aynı güne ait satırlar toplandı; bu çift dahil hiçbir satır ayıklanmadı.

### 4. Çıkarılan satırlar
| Neden | Satır |
|---|---|
| Toplam satır | 135.783 |
| Negatif değerli | 0 |
| Sayıya çevrilemeyen | 0 |
| Tarihi bozuk | 0 |
| Yıl dışı | 0 |
| Geçerli (paydada) | 135.783 |
| Değeri 0 olan (kayıt sayılır) | 0 (en küçük değer 1) |

Geçerli satırların `passage_cnt` toplamı (payda): **1.126.674.595**.

### 5. Eşleme ve birimler
- 361 yolcu anahtarı (hat + istasyon adı): **271 otomatik ad eşleşmesi**, **78 elle eşleşti**, **8 eşleşmedi**, **4 belirsiz**. Otomatik satırlar araçta yeniden üretilebilirlik denetiminden geçer (`tutarlilik_denetle`): tablodaki otomatik satırlar aynı kuralla yeniden üretildi, fark yok.
- Yalnızca "Mevcut Hattaki İstasyon" (313 nokta) kullanıldı; konumlar yalnızca istasyon noktaları dosyasından.
- Konum noktalarından yolcu anahtarına bağlanan: 284; bağlanmayan: 29 (tablo aşağıda).
- Normalize adı aynı ve ≤ 500 m olan eşleşmiş noktalar bağlandı → **257 birim**. Bunlardan 24 birim birden çok konum noktasını birleştirir (aktarma tablosu aşağıda).
- Birim hücresi: tekil noktaların enlem/boylam ortalamasını içeren çözünürlük 9 hücresi.

### 6. Birimlerin çıkarılması
| Neden | Birim | Yıllık yolculuk (paydaya oranı) |
|---|---|---|
| 30 günden az kayıt | 0 (en az gün sayısı 87) | 0 |
| Hücre il dışı (`adm2_pcode` yok) | 11 | |
| Hücre ızgara dışı (İstanbul dikdörtgeni dışı) | 2 | |
| **Çıkarılan toplam** | 13 | 48.556.709 (%4.310) |
| **Kalan** | **244** | 1.064.135.800 (%94.449) |

Aday olmayan (il içi ama `aday_f5` yanlış) birim: 0. Kalan birimlerde en az gün sayısı 87; 11 kalan birimin kaydı 365 günden azdır.

Çıkarılan 13 birim iki ayrı gruptur (grup ayrımı hücre merkezi koordinatından ve adlardan yapıldı; Kocaeli birimlerinin hepsi İstanbul'un doğu ucunun dışında, enlem ≤ 40,82 ve boylam ≥ 29,34 çevresindedir):

**a) İstanbul kıyısı, 8 birim (hücre merkezi bir ilçeye düşmüyor): 39.819.601 yolculuk, paydanın %3.53'si.**

| Birim | Hatlar | Yıllık toplam | Neden |
|---|---|---|---|
| Kadıköy | M4 | 11.769.712 | il_disi |
| Bostancı #1 | M8; TCDD (Marmaray) | 10.929.652 | il_disi |
| Kabataş | F1; T1 | 7.892.171 | il_disi |
| Haliç | M2 | 4.863.076 | il_disi |
| Feshane | T5 | 1.325.025 | il_disi |
| Eyüpsultan Teleferik | T5 | 1.222.200 | il_disi |
| Fındıklı | T1 | 986.268 | il_disi |
| Cibali | T5 | 831.497 | il_disi |

**b) Kocaeli tarafı (Marmaray'ın Kocaeli durakları), 5 birim (2'si ızgara dışı, 3'ü il dışı): 8.737.108 yolculuk, paydanın %0.78'si.**

| Birim | Hatlar | Yıllık toplam | Neden |
|---|---|---|---|
| Gebze | TCDD (Marmaray) | 4.089.338 | izgara_disi |
| Fatih | TCDD (Marmaray) | 2.041.391 | il_disi |
| Osmangazi | TCDD (Marmaray) | 1.170.549 | il_disi |
| Darıca | TCDD (Marmaray) | 829.914 | izgara_disi |
| Çayırova | TCDD (Marmaray) | 605.916 | il_disi |

Toplam 48.556.709 (%4.310).

**Önemli:** çıkarılanların arasında en yoğun yolculuklu birkaç İstanbul kıyı birimi (Kadıköy, Kabataş, Haliç, Bostancı #1) vardır; hücreleri bir ilçeye düşmediği için (karar 16: ilçesiz kıyı hücreleri aday değildir) kural gereği dışarıda kaldı. Kuralı değiştirmedim. B bölümü sonucu bu birimler için hiçbir şey söylemez.

### 7. Eşleşmeyenler (ad, hat, yolculuk payı)
Payda içindeki yolculuk payı; toplam 13.982.086 (%1.241), bunun 6.193.418'i (%0.550) belirsiz satırlardandır. Eşleşmeyene konum verilmedi.

| Yolcu hattı | İstasyon adı | Durum | `passage_cnt` yıllık toplam | Yolculuk payı (%) | Neden |
|---|---|---|---|---|---|
| T4 | Topkapı | eşleşmedi | 5.886.134 | 0.522 | T4 projesinde 'Topkapı' adlı nokta yok; T1 Topkapı başka hat olduğu için atanmadı; karar 47: dışarıda kalır |
| TCDD Gayrettepe-Havalimanı (M11) | HAVALİMANI (TERMİNAL 1) | belirsiz | 2.425.769 | 0.215 | konumda 'Yeni Havalimanı - 1' ve 'Yeni Havalimanı - 2' var (aralarında yaklaşık 2,2 km); hangisi olduğu ad ve numarayla kesinleşmiyor; karar 47: dışarıda kalır |
| T1 | Cami | belirsiz | 1.699.761 | 0.151 | ad eşleşmesi yok; olası aday Yavuz Selim Camii (adlar farklı), eleme tek adayı göstermiyor; karar 47: dışarıda kalır |
| T3 | (ad boş) | eşleşmedi | 1.175.997 | 0.104 | yolcu satırlarında istasyon adı boş; konum atanamaz (hat: T3 Kadıköy-Moda) |
| T5 | Alibeyköy | belirsiz | 1.132.114 | 0.100 | T5'te üç Alibeyköy durağı var; konum verilmedi (karar 47) |
| T1 | Keresteciler | belirsiz | 935.774 | 0.083 | ad eşleşmesi yok; T1'de eşleşmemiş konum noktaları Cevizlibağ, Merter Tekstil Merkezi, Seyitnizam, Yavuz Selim Camii; eleme tek adayı göstermiyor; karar 47: dışarıda kalır |
| İETT Nostaljik Tramvay | (ad boş) | eşleşmedi | 612.245 | 0.054 | yolcu satırlarında istasyon adı boş; konum atanamaz (hat: İETT nostaljik tramvay; konum verisinde bu hatta ait proje yok) |
| TCDD Halkalı-Başakşehir | Halkalı | eşleşmedi | 62.230 | 0.006 | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD Halkalı-Başakşehir | Bahçeşehir | eşleşmedi | 45.385 | 0.004 | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD Halkalı-Başakşehir | Ispartakule | eşleşmedi | 6.543 | 0.001 | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD (Marmaray) | Ünalan | eşleşmedi | 132 | 0.000 | Marmaray hattında Ünalan adlı konum noktası yok (Ünalan M4'te); tahminle başka hatta atanmadı |
| TCDD (Marmaray) | HUZUR | eşleşmedi | 2 | 0.000 | Marmaray hattında Huzur adlı konum noktası yok (Huzur başka hatta); hat kodu hatalı girilmiş olabilir, tahminle başka hatta atanmadı |

### 8. Veride bulunmayan hatlar ve işletmeciler
- **Marmaray yolcu verisinde VAR**, ancak "Marmaray" adıyla değil, işletmeci adı "TCDD TASIMACILIK A.S." hattı olarak (21.525 satır); konumdaki "Halkalı - Gebze (Marmaray)" projesiyle eşleme elle varsayımdır (`config/ibb_hat_proje_istanbul.csv`). Bu hattın 43 konum noktasının hepsi bağlandı.
- Yolcu verisinde olup konum verisinde **hattı bulunmayan**: "TCDD - HALKALI-BASAKSEHIR" (3 istasyon, payın %0,011'i). İstasyon adı boş olan iki hat: "T3-KADIKOY-MODA" ve "IETT NOSTALJIK TRAMVAY" (konumda T3'ün 10 noktası var, hiçbiri yolcu satırına bağlanamadı; nostaljik tramvay için konum projesi yok).
- Konum verisinde olup yolcu verisinde **hiç adı olmayan**: "Cendere Vadisi - Seyrantepe Füniküler" projesi (2 nokta) ve aşağıdaki tabloda "bağlanmayan nokta" sütunundaki istasyonlar (ör. M11'de 7, M5'te 4 nokta). Nedenleri bilinmiyor (yeni açılış, ad farkı ya da veri eksiği olabilir; araştırılmadı).

| Konum projesi | Mevcut nokta | Yolcu anahtarına bağlanmayan nokta | Bağlanmayan adlar |
|---|---|---|---|
| Cendere-Seyrantepe F. | 2 | 2 | Seyrantepe, Vadi İstanbul |
| F1 | 2 | 0 | - |
| F2 | 2 | 0 | - |
| F4 | 2 | 0 | - |
| Marmaray | 43 | 0 | - |
| M11 | 16 | 7 | Fenertepe, Halkalı, Kayaşehir Merkez, Olimpiyat, Tema Park, Yeni Havalimanı - 1, Yeni Havalimanı - 2 |
| M1A | 19 | 0 | - |
| M1B | 5 | 0 | - |
| M2 | 17 | 0 | - |
| M3 | 20 | 0 | - |
| M4 | 23 | 0 | - |
| M5 | 24 | 4 | Hasanpaşa, Sancaktepe Şehir Hastanesi, Sultanbeyli, Veysel Karani |
| M6 | 4 | 0 | - |
| M7 | 17 | 0 | - |
| M8 | 13 | 0 | - |
| M9 | 14 | 0 | - |
| Sirkeci-Kazlıçeşme | 8 | 0 | - |
| T1 | 32 | 3 | Merter Tekstil Merkezi, Seyitnizam, Yavuz Selim Camii |
| T3 | 10 | 10 | Altıyol, Bahariye, Damga Sk., Kilise, Moda, Moda İlkokulu, Mühürdar, Çarşı, İDO, İskele |
| T4 | 22 | 1 | Habibler |
| T5 | 14 | 1 | Alibeyköy Merkez |
| TF1 | 2 | 1 | Taşkışla |
| TF2 | 2 | 0 | - |

### 9. Aynı hücreye düşen birimler
Kalan 244 birim 242 farklı hücrededir. İki hücrede ikişer birim vardır (2 hücre, 4 birim; bir hücrede en fazla 2). Bunlar ayrı gözlem kalır (görev A.4).

| Hücre | Birimler | Sonuç |
|---|---|---|
| 891ec910137ffff | Alibeyköy, Alibeyköy Metro | kalan, kalan |
| 891ec91a993ffff | Bakırköy #2, İncirli | kalan, kalan |

Adı aynı ama 500 m'den uzak olduğu için ayrı birim olan noktalar (adlara "#1, #2" eklendi; yolcuları hat koduyla ayrıdır):

| Birim | Nokta (ad / hat) | Hücre | Sonuç |
|---|---|---|---|
| Aksaray #1 | Aksaray / M1A | 891ec911967ffff | kalan |
| Aksaray #2 | Aksaray / T1 | 891ec902693ffff | kalan |
| Bakırköy #1 | Bakırköy / Marmaray | 891ec91a947ffff | kalan |
| Bakırköy #2 | Bakırköy / M1A | 891ec91a993ffff | kalan |
| Bostancı #1 | Bostancı / Marmaray, Bostancı / M8 | 891ec9076c3ffff | il_disi |
| Bostancı #2 | Bostancı / M4 | 891ec902923ffff | kalan |
| Göztepe #1 | Göztepe / Marmaray | 891ec902883ffff | kalan |
| Göztepe #2 | Göztepe / M4 | 891ec902dc3ffff | kalan |
| Kartal #1 | Kartal / M4 | 891ec9043d3ffff | kalan |
| Kartal #2 | Kartal / Marmaray | 891ec90426bffff | kalan |
| Küçükyalı #1 | Küçükyalı / Marmaray | 891ec907603ffff | kalan |
| Küçükyalı #2 | Küçükyalı / M4 | 891ec9070dbffff | kalan |
| Maltepe #1 | Maltepe / M4 | 891ec907063ffff | kalan |
| Maltepe #2 | Maltepe / Marmaray | 891ec90722fffff | kalan |
| Pendik #1 | Pendik / M4 | 891ec905d97ffff | kalan |
| Pendik #2 | Pendik / Marmaray | 891ec905dc7ffff | kalan |
| Yenimahalle #1 | Yenimahalle / M7 | 891ec9100cbffff | kalan |
| Yenimahalle #2 | Yenimahalle / T4 | 891ec913177ffff | kalan |
| Yenimahalle #3 | Yenimahalle / Marmaray | 891ec91a90fffff | kalan |
| Zeytinburnu #1 | Zeytinburnu / M1A, Zeytinburnu / T1 | 891ec911a57ffff | kalan |
| Zeytinburnu #2 | Zeytinburnu / Marmaray | 891ec903413ffff | kalan |

### 10. Birleştirilen aktarma istasyonları (kullanıcının yerel bilgiyle bakması için)
Aşağıdaki 24 birim, normalize adı aynı ve aralarındaki haversine uzaklığı ≤ 500 m olan birden çok konum noktasından oluşur. Kural ad temellidir: adı farklı yazılan komşu aktarmalar (ör. farklı adlı yakın istasyonlar; 32 çift, bkz. sınırlılıklar) birleşmez; adı aynı olan yakın noktalar, gerçekte ayrı istasyon olsa bile birleşir. Yolculuk aktarma yolcularını iki hatta da sayabilir (sınırlılık).

| Birim | Birleşen konum noktaları (ad / hat) | Yolcu hatları | Günlük ortalama | Sonuç |
|---|---|---|---|---|
| Ataköy | Ataköy / Marmaray; Ataköy / M9 | M9; TCDD (Marmaray) | 25.123 | kalan |
| Ayrılık Çeşmesi | Ayrılık Çeşmesi / M4; Ayrılık Çeşmesi / Marmaray | M4; TCDD (Marmaray) | 66.061 | kalan |
| Bostancı #1 | Bostancı / M8; Bostancı / Marmaray | M8; TCDD (Marmaray) | 29.944 | il_disi |
| Dudullu | Dudullu / M5; Dudullu / M8 | M5; M8 | 38.315 | kalan |
| Eminönü | Eminönü / T1; Eminönü / T5 | T1; T5 | 37.165 | kalan |
| Esenler | Esenler / M1B; Esenler / M1A | M1 | 11.490 | kalan |
| Gayrettepe | Gayrettepe / M11; Gayrettepe / M2 | M2; TCDD Gayrettepe-Havalimanı (M11) | 39.940 | kalan |
| Kabataş | Kabataş / T1; Kabataş / F1 | F1; T1 | 21.622 | il_disi |
| Karaköy | Karaköy / T1; Karaköy / F2 | İETT Tünel (F2); T1 | 22.117 | kalan |
| Kazlıçeşme | Kazlıçeşme / Sirkeci-Kazlıçeşme; Kazlıçeşme / Marmaray | TCDD Sirkeci-Kazlıçeşme; TCDD (Marmaray) | 14.474 | kalan |
| Kağıthane | Kağıthane / M11; Kağıthane / M7 | M7; TCDD Gayrettepe-Havalimanı (M11) | 23.338 | kalan |
| Kirazlı | Kirazlı / M3; Kirazlı / M1B | M1; M3 | 21.162 | kalan |
| Kozyatağı | Kozyatağı / M4; Kozyatağı / M8 | M4; M8 | 35.909 | kalan |
| Levent | Levent / M2; Levent / M6 | M2; M6 | 43.793 | kalan |
| Mahmutbey | Mahmutbey / M3; Mahmutbey / M7 | M3; M7 | 47.165 | kalan |
| Rumeli Hisarüstü | Rumeli Hisarüstü / M6; Rumeli Hisarüstü / F4 | F4; M6 | 5.277 | kalan |
| Sanayi Mah. | Sanayi Mah. / M2; Sanayi Mah. / M2 | M2 | 9.356 | kalan |
| Sirkeci | Sirkeci / T1; Sirkeci / Sirkeci-Kazlıçeşme; Sirkeci / Marmaray | T1; TCDD Sirkeci-Kazlıçeşme; TCDD (Marmaray) | 63.766 | kalan |
| Taksim | Taksim / F1; Taksim / M2 | F1; M2 | 36.629 | kalan |
| Yenibosna | Yenibosna / M9; Yenibosna / M1A | M1; M9 | 19.618 | kalan |
| Yenikapı | Yenikapı / Marmaray; Yenikapı / M2; Yenikapı / Sirkeci-Kazlıçeşme; Yenikapı / M1A | M1; M2; TCDD Sirkeci-Kazlıçeşme; TCDD (Marmaray) | 195.930 | kalan |
| Zeytinburnu #1 | Zeytinburnu / T1; Zeytinburnu / M1A | M1; T1 | 36.733 | kalan |
| Üsküdar | Üsküdar / Marmaray; Üsküdar / M5 | M5; TCDD (Marmaray) | 119.519 | kalan |
| İkitelli Sanayi | İkitelli Sanayi / M9; İkitelli Sanayi / M3 | M3; M9 | 7.515 | kalan |

Not: "Sanayi Mah." satırındaki iki nokta aynı ada ve aynı projeye (M2) sahiptir, birbirine yaklaşık 31 m uzaktadır; Güney ve Kuzey girişleri olabilir (doğrulanacak).

### 11. Elle eşlenen, eşleşmeyen ve belirsiz satırların tablosu
Bunların tamamı `yontem = elle` satırlarıdır (toplam 90 anahtar). Ölçüt (karar 47 satırları hariç): konum adı yolcu adını içeriyor, yazım/kısaltma farkı var ya da hat içinde tek aday varsa "eşleşti"; ad ilişkisi yok ve yalnızca eleme bir aday gösteriyorsa ya da birden çok aday varsa "belirsiz"; aday yoksa "eşleşmedi". "(doğrulanacak)" yazan satırlar kullanıcının yerel bilgisiyle kontrol edilmelidir; özellikle zayıf kanıtlılar: IETT TUNEL / Beyoğlu, M1 İdtm, M6 Boğaziçi, M9 Halkalı Güney/Kuzey. Gerekçesi "karar 47" olan satırlar (6 eşleşen ve 5 dışarıda kalan satır; aşağıdaki bölüme bakın) kullanıcı kararıdır; kaynakları Vikipedi ve rota siteleridir, durak adı eşleşmesidir, veriyle kanıtlanmış değildir.

| Yolcu hattı | Yolcu istasyon adı | Konum adı | Konum projesi | Durum | Gerekçe |
|---|---|---|---|---|---|
| İETT Nostaljik Tramvay | (ad boş) | - | - | eşleşmedi | yolcu satırlarında istasyon adı boş; konum atanamaz (hat: İETT nostaljik tramvay; konum verisinde bu hatta ait proje yok) |
| İETT Tünel (F2) | Beyoğlu | Tünel | F2 | eşleşti | F2 hattında iki istasyon var; Karaköy otomatik eşleşti; proje adı 'Karaköy - Beyoğlu Tünel' ve eleme: kalan konum noktası Tünel |
| M1 | Ataköy | Ataköy - Şirinevler | M1A | eşleşti | konum adı yolcu adını içerir (Ataköy - Şirinevler); M1A'da başka Ataköy noktası yok |
| M1 | Davutpaşa | Davutpaşa - YTÜ | M1A | eşleşti | konum adı yolcu adını içerir (Davutpaşa - YTÜ); tek aday |
| M1 | Emniyet | Emniyet - Fatih | M1A | eşleşti | konum adı yolcu adını içerir (Emniyet - Fatih); tek aday |
| M1 | Kartaltepe | Kocatepe | M1A | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil |
| M1 | Ulubatlı | Topkapı - Ulubatlı | M1A | eşleşti | konum adı yolcu adını içerir (Topkapı - Ulubatlı); tek aday |
| M1 | İdtm | Dünya  Ticaret Merkezi | M1A | eşleşti | İDTM kısaltması = Dünya Ticaret Merkezi; M1A'da başka ticaret merkezi noktası yok (doğrulanacak) |
| M2 | Seyrantepe 3 Stad Girişi | Seyrantepe | M2 | eşleşti | Seyrantepe 1 Batı ve 2 Doğu otomatik olarak M2 Seyrantepe'ye eşleşti; 3 numaralı giriş aynı istasyon adı |
| M2 | Vezneciler Güney | Vezneciler - İstanbul Ünv. | M2 | eşleşti | konum adı yolcu adının ilk sözcüğünü içerir (Vezneciler - İstanbul Ünv.); tek aday |
| M2 | Vezneciler Kuzey | Vezneciler - İstanbul Ünv. | M2 | eşleşti | Vezneciler Güney ile aynı istasyon (yön eki) |
| M2 | İTÜ Güney | İTÜ Ayazağa | M2 | eşleşti | konum adı yolcu adını içerir (İTÜ Ayazağa); tek aday |
| M2 | İTÜ kuzey | İTÜ Ayazağa | M2 | eşleşti | İTÜ Güney ile aynı istasyon (yön eki) |
| M2 | Şişhane Güney | Şişhane - Zemin İstanbul | M2 | eşleşti | konum adı yolcu adının ilk sözcüğünü içerir (Şişhane - Zemin İstanbul); tek aday |
| M2 | Şişhane Kuzey | Şişhane - Zemin İstanbul | M2 | eşleşti | Şişhane Güney ile aynı istasyon (yön eki) |
| M3 | Bakırköy İdo | Bakırköy Sahil | M3 | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil (önceki gerekçe: M3'te 'Bakırköy' sözcüklü tek konum noktası) |
| M3 | Mahmutbey M7 Hol 1 | Mahmutbey | M3 | eşleşti | M7 ile aktarma holü; adı 'Mahmutbey' ile başlar, M3 hattında tek Mahmutbey noktası |
| M3 | Mahmutbey M7 Hol 2 | Mahmutbey | M3 | eşleşti | M7 ile aktarma holü; adı 'Mahmutbey' ile başlar, M3 hattında tek Mahmutbey noktası |
| M3 | Mahmutbey M7 Hol 3 | Mahmutbey | M3 | eşleşti | M7 ile aktarma holü; adı 'Mahmutbey' ile başlar, M3 hattında tek Mahmutbey noktası |
| M3 | Mahmutbey M7 Hol 4 | Mahmutbey | M3 | eşleşti | M7 ile aktarma holü; adı 'Mahmutbey' ile başlar, M3 hattında tek Mahmutbey noktası |
| M3 | Metrokent | Başakşehir - Metrokent | M3 | eşleşti | konum adı yolcu adını içerir (Başakşehir - Metrokent); tek aday |
| M3 | Özgürlük Meydan Kuzey | Özgürlük Meydanı | M3 | eşleşti | yazım farkı (Meydan / Meydanı); Özgürlük Meydanı Güney zaten otomatik eşleşti, yön eki |
| M4 | Ayrılıkçeşme | Ayrılık Çeşmesi | M4 | eşleşti | yazım farkı (Ayrılıkçeşme / Ayrılık Çeşmesi) |
| M4 | Esenkent Cevizli | Esenkent | M4 | eşleşti | konum adı yolcu adının ilk sözcüğüdür (Esenkent); M4'te başka Esenkent/Cevizli noktası yok |
| M4 | Fevzi Çakmak | Fevzi Çakmak - Hastane | M4 | eşleşti | konum adı yolcu adını içerir (Fevzi Çakmak - Hastane); tek aday |
| M4 | Hastane (Batı) | Hastane - Adliye | M4 | eşleşti | konum adı 'Hastane - Adliye'; Hastane (Doğu/Adliye) ile aynı istasyonun iki yönü; tek aday |
| M4 | Hastane (Doğu/Adliye) | Hastane - Adliye | M4 | eşleşti | konum adı 'Hastane - Adliye'; tek aday |
| M4 | Sabiha Gökçen Havalimanı | Sabiha Gökçen | M4 | eşleşti | konum adı yolcu adının başıdır (Sabiha Gökçen); tek aday |
| M4 | Yakacık (Batı) | Yakacık - Adnan Kahveci | M4 | eşleşti | konum adı yolcu adının ilk sözcüğünü içerir (Yakacık - Adnan Kahveci); tek aday |
| M4 | Yakacık (Doğu) | Yakacık - Adnan Kahveci | M4 | eşleşti | Yakacık (Batı) ile aynı istasyon (yön eki) |
| M4 | Yayalar | Yayalar - Şeyhli | M4 | eşleşti | konum adı yolcu adını içerir (Yayalar - Şeyhli); tek aday |
| M5 | Fıstıkağacı | Fıstık Ağacı | M5 | eşleşti | yazım farkı (Fıstıkağacı / Fıstık Ağacı) |
| M5 | İmam Hatip Lisesi | İmam Hatip | M5 | eşleşti | konum adı yolcu adının ilk iki sözcüğüdür (İmam Hatip); tek aday |
| M6 | Boğaziçi | Rumeli Hisarüstü | M6 | eşleşti | M6 proje adı 'Boğaziçi Ünv./Hisarüstü'; eleme: Levent konkors satırları Levent'e gidince kalan tek nokta Rumeli Hisarüstü; yolcu istasyon kodu F4 Rumeli Hisarüstü ile aynı ön ekte (doğrulanacak) |
| M6 | Levent Batı konkors | Levent | M6 | eşleşti | konum adı yolcu adının ilk sözcüğü (Levent); konkors = giriş holü; tek aday |
| M6 | Levent Doğu konkors | Levent | M6 | eşleşti | Levent Batı konkors ile aynı istasyon (yön eki) |
| M7 | GÖZTEPE BATI | Göztepe Mah. | M7 | eşleşti | konum adı yolcu adının ilk sözcüğünü içerir (Göztepe Mah.); M7'de tek Göztepe noktası |
| M7 | GÖZTEPE DOĞU | Göztepe Mah. | M7 | eşleşti | GÖZTEPE BATI ile aynı istasyon (yön eki) |
| M7 | KAZIMKARABEKİR | Kazım Karabekir | M7 | eşleşti | yazım farkı (bitişik / ayrı yazım) |
| M7 | M7 FULYA | Fulya | M7 | eşleşti | hat ön eki 'M7' çıkarıldığında Fulya |
| M7 | M7 YILDIZ 1 | Yıldız | M7 | eşleşti | hat ön eki 'M7' çıkarıldığında Yıldız |
| M7 | M7 YILDIZ 2 | Yıldız | M7 | eşleşti | M7 YILDIZ 1 ile aynı istasyon (giriş numarası) |
| M7 | MAHMUTBEY M3 HOL 3 | Mahmutbey | M7 | eşleşti | M3 ile aktarma holü; M7 hattında tek Mahmutbey noktası |
| M7 | MAHMUTBEY M3 HOL 4 | Mahmutbey | M7 | eşleşti | M3 ile aktarma holü; M7 hattında tek Mahmutbey noktası |
| M7 | MAHMUTBEY M7 HOL 1 | Mahmutbey | M7 | eşleşti | M7 holü; M7 hattında tek Mahmutbey noktası |
| M7 | MAHMUTBEY M7 HOL 2 | Mahmutbey | M7 | eşleşti | M7 holü; M7 hattında tek Mahmutbey noktası |
| M7 | ORUÇREİS BATI | Oruc Reis | M7 | eşleşti | yazım farkı (Oruç Reis / Oruc Reis) |
| M7 | ORUÇREİS DOĞU | Oruc Reis | M7 | eşleşti | ORUÇREİS BATI ile aynı istasyon (yön eki) |
| M7 | TEKSTİLKENT | Tekstilkent - Giyimkent | M7 | eşleşti | konum adı yolcu adını içerir (Tekstilkent - Giyimkent); tek aday |
| M7 | VEYSELKARANİ BATI | Veysel Karani  - Akşemsettin | M7 | eşleşti | yazım farkı; konum adı 'Veysel Karani  - Akşemsettin' (M7 projesindeki nokta) |
| M7 | VEYSELKARANİ DOĞU | Veysel Karani  - Akşemsettin | M7 | eşleşti | VEYSELKARANİ BATI ile aynı istasyon (yön eki) |
| M9 | 15.Tem | 15 Temmuz | M9 | eşleşti | kısaltma (Tem = Temmuz) |
| M9 | 29 EKİM CUMHURİYET-İHLAS YUVA | 29 Ekim - Cumhuriyet | M9 | eşleşti | konum adı yolcu adının ilk bölümüdür (29 Ekim - Cumhuriyet); tek aday |
| M9 | HALKALI GÜNEY | Halkalı Caddesi | M9 | eşleşti | M9'da 'Halkalı' sözcüklü tek konum noktası (Halkalı Caddesi) (doğrulanacak) |
| M9 | HALKALI KUZEY | Halkalı Caddesi | M9 | eşleşti | HALKALI GÜNEY ile aynı istasyon (yön eki) (doğrulanacak) |
| M9 | ZİYA GÖKALP MAH | Ziya Gökalp Mahallesi | M9 | eşleşti | kısaltma (Mah = Mahallesi) |
| T1 | Atatürk Öğrenci Yurdu | Cevizlibağ | T1 | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil |
| T1 | Cami | - | - | belirsiz | ad eşleşmesi yok; olası aday Yavuz Selim Camii (adlar farklı), eleme tek adayı göstermiyor; karar 47: dışarıda kalır |
| T1 | Keresteciler | - | - | belirsiz | ad eşleşmesi yok; T1'de eşleşmemiş konum noktaları Cevizlibağ, Merter Tekstil Merkezi, Seyitnizam, Yavuz Selim Camii; eleme tek adayı göstermiyor; karar 47: dışarıda kalır |
| T1 | Laleli | Üniversite-Laleli | T1 | eşleşti | konum adı yolcu adını içerir (Üniversite-Laleli); tek aday |
| T1 | MehmetAkif | Mehmet Akif | T1 | eşleşti | yazım farkı (bitişik / ayrı yazım) |
| T3 | (ad boş) | - | - | eşleşmedi | yolcu satırlarında istasyon adı boş; konum atanamaz (hat: T3 Kadıköy-Moda) |
| T4 | Baştabya | 50.Yıl | T4 | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil |
| T4 | Bereç | Uluyol-Bereç | T4 | eşleşti | konum adı yolcu adını içerir (Uluyol-Bereç); tek aday |
| T4 | Cumhuriyet | Cumhuriyet Mah. | T4 | eşleşti | konum adı yolcu adını içerir (Cumhuriyet Mah.); tek aday |
| T4 | Karadeniz Mahallesi | Karadeniz | T4 | eşleşti | konum adı 'Karadeniz'; tek aday |
| T4 | Kiptaş Venezia | Metris | T4 | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil |
| T4 | Mescidi Selam | Mescid-i Selam | T4 | eşleşti | yazım farkı (Mescidi Selam / Mescid-i Selam) |
| T4 | Sağmalcılar | Sağmalcılar-Pancar Motor | T4 | eşleşti | konum adı yolcu adını içerir (Sağmalcılar-Pancar Motor); tek aday |
| T4 | Sultançiftliği | Sultançifliği | T4 | eşleşti | yazım farkı (Sultançiftliği / Sultançifliği) |
| T4 | T4 KİPTAŞ VENEZİA | Metris | T4 | eşleşti | kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil |
| T4 | Topkapı | - | - | eşleşmedi | T4 projesinde 'Topkapı' adlı nokta yok; T1 Topkapı başka hat olduğu için atanmadı; karar 47: dışarıda kalır |
| T4 | Çukurçeşme | Bosna Çukurçeşme | T4 | eşleşti | konum adı yolcu adını içerir (Bosna Çukurçeşme); tek aday |
| T5 | Alibeyköy | - | - | belirsiz | T5'te üç Alibeyköy durağı var; konum verilmedi (karar 47) |
| T5 | Cep Otogar | Alibeyköy Cep Otogarı | T5 | eşleşti | konum adı yolcu adını içerir (Alibeyköy Cep Otogarı) |
| T5 | Eyüp Devlet Hastanesi | Eyüpsultan Devlet Hastanesi | T5 | eşleşti | Eyüp / Eyüpsultan ad farkı |
| T5 | Eyüp Teleferik | Eyüpsultan Teleferik | T5 | eşleşti | Eyüp / Eyüpsultan ad farkı |
| T5 | Silahtarağa | Silahtarağa Mahallesi | T5 | eşleşti | konum adı yolcu adını içerir (Silahtarağa Mahallesi) |
| TCDD Gayrettepe-Havalimanı (M11) | HAVALİMANI (KARGO TERMİNALİ ) | Kargo Terminali | M11 | eşleşti | konum adı 'Kargo Terminali'; tek aday |
| TCDD Gayrettepe-Havalimanı (M11) | HAVALİMANI (TERMİNAL 1) | - | - | belirsiz | konumda 'Yeni Havalimanı - 1' ve 'Yeni Havalimanı - 2' var (aralarında yaklaşık 2,2 km); hangisi olduğu ad ve numarayla kesinleşmiyor; karar 47: dışarıda kalır |
| TCDD Halkalı-Başakşehir | Bahçeşehir | - | - | eşleşmedi | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD Halkalı-Başakşehir | Halkalı | - | - | eşleşmedi | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD Halkalı-Başakşehir | Ispartakule | - | - | eşleşmedi | konum verisinde bu hatta ait proje yok (TCDD Halkalı-Başakşehir hattı konum verisinde bulunmuyor) |
| TCDD Sirkeci-Kazlıçeşme | KOCA MUSTAFA PAŞA | Kocamustafapaşa | Sirkeci-Kazlıçeşme | eşleşti | yazım farkı (ayrı / bitişik yazım) |
| TCDD (Marmaray) | Ayrılıkçeşmesi | Ayrılık Çeşmesi | Marmaray | eşleşti | yazım farkı (Ayrılıkçeşmesi / Ayrılık Çeşmesi) |
| TCDD (Marmaray) | Florya aqua | Florya Akvaryum | Marmaray | eşleşti | Florya Akvaryum (aqua = akvaryum); Florya ayrı olarak otomatik eşleşti |
| TCDD (Marmaray) | HUZUR | - | - | eşleşmedi | Marmaray hattında Huzur adlı konum noktası yok (Huzur başka hatta); hat kodu hatalı girilmiş olabilir, tahminle başka hatta atanmadı |
| TCDD (Marmaray) | M.kemal | Mustafa Kemal | Marmaray | eşleşti | kısaltma (M.kemal = Mustafa Kemal) |
| TCDD (Marmaray) | Ünalan | - | - | eşleşmedi | Marmaray hattında Ünalan adlı konum noktası yok (Ünalan M4'te); tahminle başka hatta atanmadı |
| TF2 | Pierloti | Pier Loti | TF2 | eşleşti | yazım farkı (Pierloti / Pier Loti) |

## Karar 47 değişikliği (eşleme güncellemesi)
Kullanıcı eşleme kararını (karar 47, `tasks/kararlar-faz5.md`) verdi; **değişiklik, yolcu sayısı endeksle ya da başka bir değişkenle karşılaştırılmadan önce yapıldı** (hiçbir karşılaştırma yapılmadı). Önceki taslak (değerlendirici KABUL almıştı) ile fark: yalnızca aşağıdaki satırlar değişti; araç kuralları (`tools/geriye_test.py`), `config/ibb_hat_proje_istanbul.csv` ve eşikler (50 birim, 0,80) aynıdır. Hedef noktaların hepsi "Mevcut Hattaki İstasyon" olarak konum dosyasında tektir ve değişiklikten önce başka bir yolcu adıyla eşleşmemişti (çakışma yok; iki Kiptaş Venezia yazımı bilerek aynı noktaya gider).

| Yolcu hattı | Yolcu istasyon adı | Önceki | Yeni | Yolculuk (`passage_cnt` yıllık) |
|---|---|---|---|---|
| T1 | Atatürk Öğrenci Yurdu | belirsiz, konumsuz | eşleşti → Cevizlibağ (T1) | 9.275.933 |
| M1 | Kartaltepe | belirsiz, konumsuz | eşleşti → Kocatepe (M1A) | 9.000.171 |
| T4 | Kiptaş Venezia | eşleşmedi | eşleşti → Metris (T4) | 2.447.930 |
| T4 | T4 KİPTAŞ VENEZİA | eşleşmedi | eşleşti → Metris (T4) | 4.361.443 |
| T4 | Baştabya | eşleşmedi | eşleşti → 50.Yıl (T4) | 1.704.673 |
| M3 | Bakırköy İdo | eşleşti → Bakırköy Sahil (M3) | aynı hedef; yalnızca gerekçe güncellendi | 603.757 |
| T5 | Alibeyköy | eşleşti → Alibeyköy Merkez (T5) | belirsiz, konumsuz (T5'te üç Alibeyköy durağı var) | 1.132.114 |
| T1 | Cami | belirsiz | belirsiz (gerekçeye karar 47 eklendi) | 1.699.761 |
| T1 | Keresteciler | belirsiz | belirsiz (gerekçeye karar 47 eklendi) | 935.774 |
| M11 hattı | HAVALİMANI (TERMİNAL 1) | belirsiz | belirsiz (gerekçeye karar 47 eklendi) | 2.425.769 |
| T4 | Topkapı | eşleşmedi | eşleşmedi (gerekçeye karar 47 eklendi) | 5.886.134 |

Eşleşen satırların gerekçesi: "kullanıcı kararı (karar 47); kaynak: Vikipedi ve rota siteleri; ad eşleşmesi, veriyle kanıtlanmış değil". Başka satır değişmedi (`diff` ile doğrulandı: 362 satırdan 11'i).

| Ölçü | Önceki taslak | Karar 47 sonrası |
|---|---|---|
| Birim sayısı | 254 | 257 |
| Kalan birim | 241 | **244** |
| Pay (kalan birimlerin yıllık `passage_cnt`) | 1.038.477.764 | 1.064.135.800 |
| Payda | 1.126.674.595 | 1.126.674.595 (değişmedi) |
| Kapsama oranı | 0.9217193399128699 | **0.9444925843916806** |
| Eşleşmeyen yolcu anahtarı | 16 | 12 |
| Eşleşmeyenlerin paydaya oranı | %3.518 | %1.241 |
| "Yapılamadı" koşulu (50 birim / 0,80) | sağlanmıyor | **sağlanmıyor** (244 ≥ 50; oran ≥ 0,80) |

Fark: dört yeni birim (Cevizlibağ, Kocatepe, Metris, 50.Yıl; dördü de aday hücrede, 365 gün kayıtlı ve kalan) ve bir çıkan birim (Alibeyköy Merkez). Kalan birim +3; pay +25.658.036; kapsama oranı +0.0228. Eşik ve kurallar değiştirilmedi. Raporun aşağıdaki bütün sayıları karar 47 sonrası çalıştırmadandır.

## Doğrulama
- **pytest:** `tests/test_geriye_test.py` 45 test (önce yazıldı, modül yokken toplama hatası verdi; sonra kod yazıldı). Tam paket: bkz. aşağıdaki "Son çalıştırma". Kapsanan: ad normalizasyonu (Türkçe karakter, giriş/yön ekleri), 500 m sınırı (tam sınır dahil; parametresiz varsayılan: 499 m bağlanır, 501 m bağlanmaz) ve zincirleme bileşen, adı aynı ama uzak nokta, adı farklı yakın nokta, birim hücresi (nokta ortalaması, yinelenen koordinat bir kez), gün toplamı/ortalaması (0 değerli satır sayılır, negatif/bozuk çıkarılır), 30 gün kuralı (29/30 sınırı, birleştirmeden sonra), kapsama pay/paydası, "yapılamadı" sınırları (49/50 birim; tam 0,80, 0,7999999 ve 0,8000001), eşleme tablosu tutarlılığı, aday/il içi kontrolü, aynı hücre sayısı. Testlerde uydurma ad kullanıldı.
- **Bağımsız yeniden hesap:** `tools/geriye_test.py` kullanmayan ayrı bir betik (pandas, scipy, kendi haversine ve normalizasyonu) aynı girdilerden yeniden hesapladı: bileşen sayısı 257, kalan birim 244, pay 1.064.135.800, payda 1.126.674.595, oran aynı; kalan birimlerin günlük ortalamaları arasındaki en büyük fark 0; kalan hücre kümesi aynı. Betik geçicidir, depoya girmedi.
- **Toplam eşitliği:** tüm birimlerin yıllık toplamı (1.112.692.509) + eşleşmeyen anahtarların toplamı (13.982.086) = 1.126.674.595 = payda (EŞİT).
- **Olasılık/oran:** olasılık hesabı yoktur; kapsama oranı 0 ile 1 arasında (0.944493). Negatif değer yok (birim listesinde `gunluk_ortalama` ve `yillik_toplam` ≥ 0; NaN yok, yalnızca `cikarma_nedeni` kalan birimlerde boş).
- **Birimler:** uzaklıklar metre (haversine, R = 6.371.008,8 m; bağlama eşiği 500 m); koordinatlar derece; yolculuk sayıları adettir; kilometre kullanılmadı.
- **Hücre/satır sayısı:** birim listesi 257 satır = bileşen sayısı; yolcu satırı sayısı 135.783 = girdi (hiç satır kaybolmadı: geçerli 135.783); `features/kategori_10dk_istanbul.parquet` değişmedi (SHA-256 önce = sonra); izgara 40.132 hücre.
- **Tutarlılık (aynı çalıştırma):** `tools/geriye_test.py kur --sehir istanbul` ikinci kez çalıştırıldı; birim listesi, özet JSON, eşleme tablosu ve hat-proje dosyasının SHA-256 değerleri ilk çalıştırmayla aynı çıktı. Yukarıdaki tablodaki SHA-256 değerleri bu sürümdür.
- **Korunan dosyalar:** `features/endeks_istanbul_*.parquet` (6), `models/profiller/*.json`, `models/agirliklar.json`, `models/yerlesim_*`, `features/yerlesim_istanbul_market.parquet`, `features/kategori_10dk_istanbul.parquet` (toplam 27 dosya): SHA-256 önce = sonra (bkz. "Son çalıştırma").
- **Git:** `data/ham/` `.gitignore`'dadır (`git check-ignore` doğruladı); yeni dosyalar yalnızca yukarıda sayılanlar; commit yapılmadı. `data/firma/` açılmadı, OSM kullanılmadı, ham yolcu satırları rapora yazılmadı. Yöneticinin çalışma sırasında yaptığı commit'lere (`tasks/kararlar-faz5.md`, Overture arşiv raporları) dokunmadım.
- **Ad taraması (`tools/ad_taramasi.py`):** TEMİZ, bulgu yok (istasyon adları dahil; bkz. "Son çalıştırma").

## Parametreler ve gerekçeleri (hepsi kalibre edilmedi)
- Bağlama eşiği 500 m, 30 gün, 50 birim, 0,80 kapsama, çözünürlük 9, birimin yolcu ölçüsü = günlük ortalama `passage_cnt`: **görev dosyasındaki varsayımlardır; veriye bakılmadan yazıldı; kalibre edilmedi.** Bu çalıştırmada hiçbiri değiştirilmedi.
- 500 m: aktarma yürüyüşü ve konum noktası belirsizliği için kaba bir ölçü; kuş uçuşu mesafedir.
- Ad normalizasyonunda yalnızca sondaki yön/giriş sözcükleri (batı, doğu, kuzey, güney, giriş) ve sondaki rakamlar kırpılır; baştaki/ortadaki sözcükler kalır (ör. "Doğu Sanayi"). Bu liste kalibre edilmedi; listede olmayan ekler (ör. "konkors", "hol", "(Doğu/Adliye)") otomatik eşleşmez ve elle tabloya düşer.

## Bilinmeyenler ve riskler (sınırlılıklar)
- `passage_cnt` ve `passanger_cnt` tanımı veri setinde yok (yukarıda). Ölçü "turnike geçişi/yolculuk" olabilir; **yaya sayısı değildir**.
- Eşleme ad temellidir; konum verisinde kimlik alanı yok. 78 elle eşleme, kullanıcının yerel bilgisiyle kontrol edilmeden kesin değildir; 4 belirsiz satır (yolculuğun %0.55'i) ve 8 eşleşmeyen satır test dışıdır. Yanlış elle eşleme birimin hücresini kaydırır.
- Kıyı hücreleri (ilçesiz) ve il dışı noktalar (Gebze, Darıca, Çayırova, Osmangazi ve tabloda listelenen diğerleri) karar 16 gereği dışarıdadır: yolculuğun %4.31'i. Kalan örneklem, yolculuğun %94.45'ini taşıyor ama kıyıdaki yoğun birimler eksik.
- **Adı farklı olup 500 m içinde kalan birim çiftleri: 32.** Normalize adı farklı olduğu için bağlanmadılar (ör. Sultanahmet / Çemberlitaş 376 m, Eminönü / Sirkeci 340 m, Mecidiyeköy / Şişli 242 m, Tünel / Şişhane 102 m, Eyüpsultan Teleferik / Eyüp 105 m); ad kuralı yakın istasyonları tek birim saymaz. Bunlar ayrı gözlem kalır ve komşu birimlerin yolculukları birbirinden bağımsız sayılamaz. Sayım tüm birimler (kalan ve çıkarılan) üzerindendir (birimin noktaları arası en küçük uzaklık ≤ 500 m, normalize adlar farklı). Tam liste (geçici betikle üretildi, depoya girmedi): Pazartekke / Fetihkapı 424 m; Pazartekke / Çapa 487 m; Tünel / Şişhane - Zemin İstanbul 102 m; Aksaray #1 / Haseki 350 m; Aksaray #1 / Yusufpaşa 238 m; Demirkapı / Bayrampaşa 417 m; Fındıkzade / Haseki 469 m; Sultanahmet / Çemberlitaş 376 m; İncirli / Bakırköy #2 137 m; Cumhuriyet Mah. / Karadeniz Mah. 418 m; Fındıklı / Kabataş 355 m; Fetihkapı / Topkapı - Ulubatlı 498 m; Çemberlitaş / Beyazıt 378 m; Cibali / Küçükpazar 448 m; Eminönü / Sirkeci 340 m; Vatan / Topkapı - Ulubatlı 209 m; Yenikapı / Aksaray #2 490 m; Mecidiyeköy / Şişli 242 m; Gülhane / Sirkeci 192 m; Bağcılar / Güneştepe 456 m; Bağcılar / Bağcılar Meydan 408 m; Bakırköy #1 / Özgürlük Meydanı 221 m; Karadeniz Mah. / Metris 117 m; Küçükpazar / Haliç 312 m; Haseki / Yusufpaşa 250 m; Sağmalcılar-Pancar Motor / Uluyol-Bereç 446 m; Eyüpsultan Teleferik / Pier Loti 437 m; Eyüpsultan Teleferik / Eyüp 105 m; Vezneciler - İstanbul Ünv. / Üniversite-Laleli 298 m; Alibeyköy Metro / Alibeyköy 75 m; Pier Loti / Eyüp 456 m; Üniversite-Laleli / Aksaray #2 497 m.
- **Aynı istasyon kodu altında farklı ilçe adıyla gelen satırlar.** Aynı hat ve istasyon kodu altında, yıllık yolculuğu en büyük ilçe etiketi dışındaki satırlar: 1.971 satır (%1,45), `passage_cnt` toplamının %0,10'u. Kural gereği hepsi toplandı; ayıklanmadı.
- **T1 Keresteciler gerekçesi.** Tablodaki gerekçe, karar 47'den önce yazıldığı için Cevizlibağ'ı eşleşmemiş noktalar arasında sayar; Cevizlibağ artık Atatürk Öğrenci Yurdu ile eşleşti. Satırın durumu (dışarıda) değişmez; dondurulan tablo bu yüzden düzeltilmedi.
- **Dondurma:** `config/ibb_hat_proje_istanbul.csv` (yolcu hattı ↔ konum projesi) otomatik eşlemeyi belirlediği için eşleme tablosuyla (`config/ibb_istasyon_esleme_istanbul.csv`) ve birim listesiyle birlikte dondurulur: commit'ten sonra değişmez. Hat-proje dosyasındaki bir değişiklik otomatik satırları değiştirir (araç, tablodaki otomatik satırları bu dosyayla yeniden üretip denetler).
- Birim bazlı aktarma ve satır yapısı: aktarma yolcuları iki hatta da sayılabilir; bir (istasyon, gün) için birden çok satır toplanır; hat kapasitesi yolcuyu etkiler.
- Birimler istasyonlardır; aday hücrelerin küçük, merkezî bir alt kümesidir (242 hücre). Sonuç raysız bölgelere genellenemez (B bölümünde de yazılacak).
- Zaman: yolcu 2025'tir; konum dosyası 2026-11-06 sürümüdür ("yılda bir güncellenir"); POI 2026-11-18'dir. 2025'te var olmayan ya da yolcusu kayıtlı olmayan istasyonlar yolcu satırı olmadığı için eşlenmez.
- Konum verisi ile yolcu verisinin ad ve hat uyuşmazlığı yalnızca bu tabloyla çözüldü; ad farkı olmasa da farklı istasyon olabilecek adlar (aynı adlı iki noktanın ≤ 500 m'de birleşmesi) kullanıcı kontrolüne bırakıldı (aktarma tablosu).
- Resmî CSV ile aracın datastore CSV'sinin bayt eşitliği doğrulanmadı; satır sayısı API toplamıyla aynı.

## Son çalıştırma
- `.venv/Scripts/python.exe -m pytest -q`: **671 geçti, 0 kaldı** (önceki 626 + 45 yeni; karar 47 güncellemesinden ve rapor yazımından sonra yeniden çalıştırıldı; 500 m varsayılanını sabitleyen test eklendi).
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py`: **TEMİZ (bulgu yok)**; kapsam çalışma ağacı + index (yeni dosyalar ve istasyon adları dahil).
- Korunan 27 dosyanın (altı endeks dosyası, profiller, ağırlıklar, yerleşim çıktıları, kategori özellikleri) SHA-256 değerleri çalışma başında ve sonunda karşılaştırıldı: **hepsi aynı**.
- Karar 47 sonrası `tools/geriye_test.py` ve `config/ibb_hat_proje_istanbul.csv` değişmedi (SHA-256 aynı); değişenler yalnızca eşleme tablosu, birim listesi ve özet JSON. `kur` iki kez çalıştırıldı, üç çıktının SHA-256 değerleri aynı.
- `git status`: bu rapordaki dosyalar, `ATTRIBUTION.md`, `data/KUNYE.md` ve yöneticinin `tasks/kararlar-faz5.md` karar 47 değişikliği (bana ait değil, dokunmadım); commit yok.
