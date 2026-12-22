# Faz 6.4-D: rakip süzgeci incelemesi ve kart çelişkisi düzeltmesi

Tarih: 2026-12-22. Ajan: model-ajani. Görev: `tasks/faz6-rakip-suzgeci.md`. Denetim: degerlendirici (bekliyor). Bu rapor göreli sıralama üzerine yazılmıştır; ciro, satış veya yaya sayısı içermez. Başarı hükmü degerlendirici ve kullanıcıya aittir.

## Sonuç (kısa)

- **A (inceleme): (b).** Kod doğru çalışıyor; ilk 3'ün değişmemesi süzgeç tanımından geliyor. Kod hatası bulunmadı (bölüm A.5). Hesap ve süzgeç tanımı değiştirilmedi.
- **B (kart çelişkisi): düzeltildi, Sakarya ve İstanbul için.** Bölgenin rakip değeri 0 ise gerekçe artık "çevrede orta/çok sayıda ... var" demiyor, "çevrede veri kaynağında kayıtlı <rakip> yok" diyor. İlk sürümde koşul "şehir rakip eşiği 0" idi ve İstanbul'a dokunmuyordu; yönetici kararıyla (2026-12-22) bu şart kaldırıldı (bölüm "İstanbul düzeltmesi"; B.2-B.5 ilk sürümü anlatır, o bölüm geçerlidir).
- `tools/market_tek.py` dokunulmadı. Veri, özellik ve model dosyalarının SHA-256 değerleri değişmedi; yalnızca rapor metinleri değişti.

## A. İnceleme

Yöntem: `bolge_birlestir.sorgu` ile her şehir x iş türü (Market, Spor salonu) x seçenek için hazır katmandan ölçüm; ayrıca uygulama (AppTest, başsız) ile uçtan uca kontrol. Araç ve betikler `gecici/rakip-suzgeci/` altındadır. Sıra değişimleri "Fark etmez" sırasına göre sayılmıştır. Tüm sıralar göreli endeks sırasıdır; sıra aralığı için her bölgenin kartında yazan 1.000 denemelik aralık geçerlidir ve bu tablolar yalnızca süzgecin hangi bölgeleri elediğini gösterir, ilk 3'ün kesin olduğunu göstermez.

### A.1 Seçenek başına elenen bölge ve ilk 3/10/20'de değişen bölge (şehir geneli)

Eşik, şehirdeki sıralanan bölgelerin rakip değeri dağılımından: "Orta" = 90., "Az" = 75. yüzdelik. Değişen = "Fark etmez" ilk N'inde olup süzgeçten sonra ilk N'de olmayan bölge sayısı.

| şehir | iş türü | seçenek | eşik (rakip değeri) | elenen / sıralanan | ilk 3 | ilk 10 | ilk 20 |
|---|---|---|---|---|---|---|---|
| İstanbul | Market | Orta | 18 | 240 / 2.600 | 0 | 1 | 4 |
| İstanbul | Market | Az | 7 | 630 / 2.600 | 3 | 8 | 18 |
| İstanbul | Spor salonu | Orta | 7 | 257 / 2.600 | 0 | 2 | 4 |
| İstanbul | Spor salonu | Az | 3 | 558 / 2.600 | 1 | 5 | 15 |
| Sakarya | Market | Orta = Az | 0 | 328 / 3.281 | 0 | 0 | 0 |
| Sakarya | Spor salonu | Orta = Az | 0 | 116 / 3.281 | 0 | 1 | 3 |

Sıralanan bölgelerde rakip değeri dağılımı (bölgedeki aday hücrelerin ortancası): İstanbul market p50 = 1, p75 = 7, p90 = 18, en büyük 57, sıfır payı %48,7; İstanbul spor salonu p50 = 0, p75 = 3, p90 = 7, en büyük 58, sıfır payı %58,4; Sakarya market sıfır payı %90,0, en büyük 31; Sakarya spor salonu sıfır payı %96,5, en büyük 15.

### A.2 "Fark etmez" ilk 3/10/20 bölgelerinin rakip değeri ve şehirdeki konumu

Konum = o değerde ya da altında kalan sıralanan bölgelerin payı (sıfırlar bağlı olduğu için küçük değerlerde yüksek çıkar).

| şehir | iş türü | küme | en küçük | ortanca | en büyük | rakip değeri 0 olan |
|---|---|---|---|---|---|---|
| İstanbul | Market | ilk 3 | 10 (%81) | 11 (%83) | 12 (%84) | 0 / 3 |
| İstanbul | Market | ilk 10 | 0 (%49) | 11 (%83) | 21 (%93) | 1 / 10 |
| İstanbul | Market | ilk 20 | 0 (%49) | 13 (%85) | 28 (%97) | 1 / 20 |
| İstanbul | Spor salonu | ilk 3 | 1 (%69) | 3 (%79) | 6 (%87) | 0 / 3 |
| İstanbul | Spor salonu | ilk 10 | 0 (%58) | 4 (%82) | 17 (%98) | 1 / 10 |
| İstanbul | Spor salonu | ilk 20 | 0 (%58) | 5 (%85) | 17 (%98) | 1 / 20 |
| Sakarya | Market | ilk 3 / 10 / 20 | 0 (%90) | 0 (%90) | 0 (%90) | 3 / 10 / 20 |
| Sakarya | Spor salonu | ilk 3 | 0 (%97) | 0 (%97) | 0 (%97) | 3 / 3 |
| Sakarya | Spor salonu | ilk 10 | 0 (%97) | 0 (%97) | 15 (%100) | 9 / 10 |
| Sakarya | Spor salonu | ilk 20 | 0 (%97) | 0 (%97) | 15 (%100) | 17 / 20 |

Sınırlılık: rakip değeri, bölgedeki aday hücrelerin 10 dakika yürüme çevresindeki veri kaynağında kayıtlı rakip sayısının ortancasıdır; kayıt eksikliği (özellikle Sakarya) bu sayıyı gerçekten az gösterebilir.

### A.3 İlçe süzgeçli örnekler (ilçeler veriye bakmadan seçildi)

Hücre: ilk 3'ten değişen bölge sayısı; parantez içinde elenen / ilçedeki sıralanan bölge. "boş" = ilçedeki bütün bölgeler elendi.

| şehir | iş türü | ilçe | Orta | Az |
|---|---|---|---|---|
| İstanbul | Market | Kadıköy | 1 (14 / 30) | 3 (29 / 30) |
| İstanbul | Market | Esenyurt | 0 (22 / 53) | 0 (35 / 53) |
| İstanbul | Market | Pendik | 0 (6 / 143) | 1 (36 / 143) |
| İstanbul | Market | Beşiktaş | 0 (2 / 22) | 2 (14 / 22) |
| İstanbul | Market | Fatih | 1 (10 / 19) | 3 (18 / 19) |
| İstanbul | Spor salonu | Kadıköy | 3 (29 / 30) | boş (30 / 30) |
| İstanbul | Spor salonu | Esenyurt | 1 (8 / 53) | 1 (28 / 53) |
| İstanbul | Spor salonu | Pendik | 0 (10 / 143) | 0 (28 / 143) |
| İstanbul | Spor salonu | Beşiktaş | 3 (16 / 22) | 3 (21 / 22) |
| İstanbul | Spor salonu | Fatih | 2 (11 / 19) | 2 (16 / 19) |
| Sakarya | Market | Adapazarı | 0 (57 / 294) | 0 (57 / 294) |
| Sakarya | Market | Serdivan | 0 (36 / 123) | 0 (36 / 123) |
| Sakarya | Market | Erenler | 0 (19 / 117) | 0 (19 / 117) |
| Sakarya | Spor salonu | Adapazarı | 1 (30 / 294) | 1 (30 / 294) |
| Sakarya | Spor salonu | Serdivan | 0 (20 / 123) | 0 (20 / 123) |
| Sakarya | Spor salonu | Erenler | 0 (7 / 117) | 0 (7 / 117) |

**Eşik kaynağı (koddan okundu):** ilçe seçiliyken de eşik **şehir dağılımından** gelir. `bolge_birlestir.sorgu` eşiği `rakip_esikleri(katman)` ile şehirdeki bütün sıralanan bölgelerden hesaplar; ilçe maskesi yalnızca hangi bölgelerin değerlendirileceğini belirler. Ekrandaki "X bölge listelenmedi" sayısı yalnızca seçili ilçelerdeki elenenleri sayar (doğrulama: İstanbul Market, Kadıköy, Orta: 14 bölge listelenmedi, kalan 16).

### A.4 Neden ilk 3 genelde değişmiyor

1. **İstanbul, "Orta düzeyde olabilir":** eşik 90. yüzdelik (market 18, spor salonu 7); "Fark etmez" ilk 3'ünün rakip değeri bunun altında (market 10-12, spor salonu 1-6), bu yüzden hiçbiri elenmez. Süzgeç yalnızca eler, ağırlıkları değiştirmez (görev 6.0 madde 3). Elenen en üst bölge marketlerde 10., spor salonunda 7. sıradadır; ilk 10'dan market 1, spor salonu 2 bölge, ilk 20'den 4'er bölge düşer. Yani "Orta" seçimi şehir geneli ilk 3'ü değiştirmez, ilk 20'yi biraz değiştirir.
2. **İstanbul, "Az olsun":** eşik 75. yüzdelik (market 7, spor salonu 3) ve ilk 3 bunun üstünde olduğu için market ilk 3'ünün üçü de, spor salonu ilk 3'ünün biri elenir. Yani İstanbul'da "Az olsun" sıralamayı belirgin değiştirir; kullanıcının gördüğü "değişmiyor" davranışı bu seçeneğe İstanbul'da uymuyor.
3. **Sakarya:** bölgelerin %90'ında (market) ve %96,5'inde (spor salonu) kayıtlı rakip yok. 75. ve 90. yüzdelik de 0 olduğundan "Orta" ve "Az olsun" aynı eşiği (0) kullanır ve yalnızca kayıtlı rakibi olan bölgeleri eler. Sakarya market ilk 20'sinin hepsinin rakip değeri zaten 0, bu yüzden hiçbir seçenek ilk 3/10/20'yi değiştirmez; elenen bölgelerin en iyisi şehir genelinde 32. sırada (market) ve 8. sırada (spor salonu). Ekran bu durumu zaten yazıyor ("'Orta düzeyde olabilir' ile 'Az olsun' aynı sonucu verir").
4. Profil etkisi: market profilinde rakip ağırlığı -0,15, Huff çekimi +0,25, nüfus +0,35; spor salonunda rakip -0,25. İstanbul market ilk 3'ünün rakip değeri şehir ortancasının (1) çok üstünde (10-12): endeks, rakibi az olan bölgeleri değil nüfus ve çekimi yüksek bölgeleri öne çıkarıyor. Bu bir hata değil; ağırlıklar kalibre edilmedi (CLAUDE.md, kararlar 50-60).

### A.5 Kod hatası kontrolü

- **Seçenek değişince süzgeç uygulanıyor mu:** evet. 4 şehir x iş türü için seçenekler karışık sırayla (Az, Fark etmez, Orta, Az, Fark etmez) AppTest ile değiştirildi; her adımda ekrandaki ilk 3 kart başlığı ve "X bölge listelenmedi" sayısı `bolge_birlestir.sorgu` sonucuyla eşleşti (20/20). Uygulama uç anahtarları (`yuksek`, `orta`, `dusuk`) doğru eşleniyor (`RAKIP_SECENEKLERI`, `RAKIP_ANAHTAR`).
- **"X bölge listelenmedi" sayısı doğru mu:** evet; şehir geneli sayılar A.1'deki "elenen" ile aynı (630, 240, 558, 257, 328, 116); ilçe seçiliyken yalnızca ilçedeki elenenler sayılır (A.3).
- **Önbellek ya da oturum durumu:** `functools.lru_cache` yalnızca hazır katmanı okuma işlevinde (`_yukle`); seçime bağlı sonuç önbelleklenmiyor. Karışık sıralı seçimde eski sonuç görünmedi. `soru_rakip` oturum anahtarı seçeneği doğru taşıyor.
- **Kullanım kaydı:** denemeler `kullanim_kaydet` devre dışı bırakılarak yapıldı; `data/uygulama/kullanim/` boş.

**Sonuç: (b). Kod doğru çalışıyor ve ilk 3'ün değişmemesi tanımdan geliyor.** (Dolaylı bir not: Sakarya'da iki seçenek aynı sonucu veriyor; bu ekranda zaten yazılı.)

### A.6 Tanım için seçenekler (karar kullanıcınındır; hiçbiri uygulanmadı)

Aşağıdaki sayılar "Fark etmez" sırasından süzgeçle hesaplandı; ilk N'den değişen bölge sayısı ve elenen bölge sayısıdır. Hepsi göreli sıralama üzerinedir; ağırlıklar değişince sıraların oynadığı aralık her kartta ayrıca yazılır.

**Seçenek 1: Olduğu gibi bırakmak.** Artı: tanım değişmez, test ve kayıtlar aynı. Eksi: kullanıcı "Orta" seçiminin neden ilk 3'ü değiştirmediğini ekrandan anlayamaz.

**Seçenek 2: Ekranda "bu seçim ilk 3'ü değiştirmedi" bilgisi.** Elenen bölgelerin en iyisinin şehir genelindeki sırası yazılır (mevcut eşiklerle): İstanbul market Orta 10. sıra (240 bölge elendi), Az 1. sıra; İstanbul spor salonu Orta 7., Az 3.; Sakarya market 32. (328 bölge); Sakarya spor salonu 8. (116 bölge). Artı: tanım değişmez, davranışı açıklar. Eksi: yeni ekran metni ve test gerekir; Sakarya'da "Orta" ile "Az" farkı hâlâ yok.

**Seçenek 3: Şehir eşiklerini sıkılaştırmak** (şehir dağılımından, ilçe seçiliyken de şehir eşiği):

| eşik çifti (Orta / Az) | İstanbul market Orta | İstanbul market Az | İstanbul spor Orta | İstanbul spor Az | Sakarya market | Sakarya spor |
|---|---|---|---|---|---|---|
| mevcut: p90 / p75 | 240 elenen; 0 / 1 / 4 | 630; 3 / 8 / 18 | 257; 0 / 2 / 4 | 558; 1 / 5 / 15 | 328; 0 / 0 / 0 | 116; 0 / 1 / 3 |
| p75 / p50 | 630; 3 / 8 / 18 | 1.119; 3 / 9 / 19 | 558; 1 / 5 / 15 | 1.082; 3 / 9 / 19 | 328; 0 / 0 / 0 | 116; 0 / 1 / 3 |
| p50 / p25 | 1.119; 3 / 9 / 19 | 1.335; 3 / 9 / 19 | 1.082; 3 / 9 / 19 | 1.082; 3 / 9 / 19 | 328; 0 / 0 / 0 | 116; 0 / 1 / 3 |

(Hücre: elenen; ilk 3 / ilk 10 / ilk 20'den değişen.) Artı: İstanbul'da seçenekler arasında belirgin fark oluşur. Eksi: p50 / p25 İstanbul spor salonunda iki seçeneği aynı yapar (ortanca 0) ve "Orta" seçeneği bölgelerin yarısını eler (market 1.119 / 2.600); Sakarya'da ortanca 0 olduğundan hiçbir şey değişmez, sorun orada çözülmez. Sıfırları dışarıda bırakan yüzdelikler (Sakarya market p75 / p50 eşik 5 ve 2, 72 ve 132 bölge elenir) de Sakarya ilk 3/10/20'yi değiştirmez; çünkü ilk 20'nin hepsi zaten 0.

**Seçenek 4: Eşiği seçilen ilçenin dağılımından almak** (ilçe seçiliyken; p90 / p75, ilçedeki sıralanan bölgelerden). İlk 3'ten değişen (Orta / Az), İstanbul market: Kadıköy 0 / 0, Esenyurt 0 / 0, Pendik 0 / 1, Beşiktaş 1 / 1, Fatih 0 / 0; İstanbul spor salonu: Kadıköy 0 / 1, Esenyurt 1 / 1, Pendik 0 / 2, Beşiktaş 2 / 2, Fatih 1 / 1; Sakarya market: Adapazarı 0 / 0, Serdivan 0 / 0, Erenler 0 / 0; Sakarya spor salonu: Adapazarı 1 / 1, Serdivan 0 / 0, Erenler 0 / 0. Artı: küçük ilçede bütün bölgeler elenmez (şehir eşiğiyle Kadıköy "Az" spor salonunda boş sonuç veriyor). Eksi: "Az" ilçeden ilçeye farklı bir sayı demek olur (Kadıköy market Az eşiği 22,5, Pendik 7,5); az bölgeli ilçelerde eşik oynaktır; ilçe seçilince şehir geneliyle tutarsız hale gelir. Ürün tanımını değiştirir.

Bu bölümdeki hiçbir seçenek ağırlık değiştirmez; süzgeç yalnızca eler.

## B. Kart çelişkisinin düzeltilmesi

### B.1 Neden

Kartın "Öne çıkanlar / Başlıca özellikleri" cümlesindeki rakip ifadesi, bölgenin rakip değişkeninin aday hücreler arasındaki **yüzdelik düzeyinden** (`en_etkili_uc` içindeki `seviye`) gelir; "kayıtlı rakip yok" satırı ise bölgenin rakip değerinin **ortancasından** (0) gelir. Yüzdelik sırada sıfırlar bağlıdır ve ortalama sıra alır (`siralama.yuzdelik_sira`, `method="average"`); hücrelerin üçte ikisinden fazlasında değer 0 ise 0 değerli bir hücre bile "orta" (ya da daha yüksek) düzeye düşer. Sakarya'da (market %90, spor salonu %96,5 sıfır) kartta "çevrede orta sayıda market var" ile "veri kaynağında kayıtlı rakip yok" birlikte çıkıyordu.

Sayım (rakip bileşeni kartın üç etkeninden biri olan bölgeler): Sakarya market 1.790 bölgede rakip değeri 0 iken düzey "orta"; Sakarya spor salonu 3.135 bölgede "orta", 17 bölgede "yüksek". Ekranda, CSV'de ve KML'de gösterilen gerekçe bu bölgeler için çelişkiliydi (rakip bileşeni yalnızca market ve spor salonunda var).

### B.2 Yapılan değişiklik (ilk sürüm; B.2-B.5 İstanbul düzeltmesiyle güncellendi, bkz. "İstanbul düzeltmesi")

`app/sorgu.py`:

- Yeni `rakip_yok_mu(rakip_degeri, rakip_esikleri)`: bölgenin rakip değeri 0 **ve** şehir katmanının rakip eşiği ("orta") 0 ise doğru. Bu koşul, ekrandaki süzgeç notunun kullandığı koşulla aynıdır ("bölgelerin çoğunda hiç kayıtlı rakip yok"); şehir adı yazılmaz (kural 12).
- `gerekce_cumlesi(etkenler, is_turu, rakip_yok=False)`: `rakip_yok` doğruysa rakip etkeni "çevrede veri kaynağında kayıtlı market yok" ya da "... spor salonu yok" olarak yazılır ve olumlu sayılır (diğer iki etken de olumluysa giriş "Öne çıkanlar"). `_kart` bayrağı `rakip_yok_mu` ile verir. Bayrak yoksa eski davranış aynen sürer.
- Teknik ayrıntılar bölümündeki etken satırı ("... bu bölgede düzeyi orta ...") değiştirilmedi (bkz. B.4).

`tools/market_tek_sehir.py` satır 191: "Rakipsiz görünen hücreler" -> "Veri kaynağında kayıtlı rakibi olmayan hücreler"; `reports/model-faz6-market-tek-sakarya.md` aracın kendisiyle yeniden üretildi (`--sehir sakarya --karsilastirma-yok --kimliksiz --yeniden`); rapordaki tek fark bu satır. `tools/market_tek.py` değişmedi (`git diff` boş).

`reports/uygulama-ornekleri.md` Örnek 6: AppTest ile yeniden üretildi; değişen yalnızca 2. ve 3. kartın gerekçe satırı: "Başlıca özellikleri: ... çevrede orta sayıda spor salonu var." -> "Öne çıkanlar: ... çevrede veri kaynağında kayıtlı spor salonu yok." Örnek 5 (Sakarya market, ilk 3) değişmedi (ilk 3'ün gerekçesinde rakip etkeni yok).

### B.3 İstanbul kuralı ve açık karar (ilk sürüm; karar verildi, düzeltme uygulandı)

İstanbul'da aynı çelişki var: rakip değeri 0 iken gerekçe "orta" diyen 123 market ve 249 spor salonu bölgesi (toplam 372 kayıt; sayım "Fark etmez" seçeneğinde, bütün sıralanan bölgeler). Nedeni Sakarya'dakinden farklı olabilir: İstanbul'da sıfırların payı düşük olduğundan ortalama sıra tek başına "orta" düzeyi üretmez; muhtemelen bu bölgelerde ortanca 0 olduğu halde bazı hücrelerin değeri 0'dan büyük ve yüzdelik ortalaması "orta"ya çıkıyor. Bunu hücre düzeyinde ayrıca ölçmedim. İstanbul'un rakip eşiği 0 değil (market 18/7, spor salonu 7/3); koşulum bu yüzden İstanbul'da hiç tetiklenmiyor ve İstanbul metinleri birebir aynı kaldı (aşağıdaki kanıt). Sonuç olarak:

- Şu an İstanbul'da 372 bölge kaydında aynı çelişki **sürüyor** (ekranda ilk 20'de görünüp görünmediği seçime bağlı; CSV ve KML'de bütün bölgeler var).
- Koşuldan "şehir eşiği 0" şartını kaldırmak tek satırlık değişikliktir ve İstanbul metinlerini değiştirir. Bu, görevdeki "İstanbul birebir aynı" kuralıyla çeliştiği için yapmadım; karar yöneticide ve kullanıcıdadır.

### B.4 Başka kalan çelişki: teknik ayrıntılar (ilk sürüm; açıklama eklenerek giderildi)

Kartın kapalı "Teknik ayrıntılar" bölümünde "Çevredeki market mağazası sayısı: bu bölgede düzeyi orta. Genel olarak az olması skoru artırır." satırı (düzey yüzdelikten) Sakarya'da rakip değeri 0 olan bölgelerde duruyor. Görevde yalnızca gerekçe cümlesi istendiği için değiştirmedim; rakip satırı ("kayıtlı rakip yok") aynı kartta altındadır. İsterseniz aynı koşulla düzeltilir.

### B.5 Kanıt

- **İstanbul birebir aynı (ilk sürümün kanıtı; artık geçerli değil, yerine "İstanbul düzeltmesi" kanıtı geldi):** `gecici/rakip-suzgeci/once_sonra.py`: bayrak devre dışıyken (eski davranış) ve etkinken beş iş türü x üç rakip seçeneği = 15 kombinasyonun hepsinde ekran gerekçeleri, ayrıntılı CSV, sade CSV ve KML birebir aynı (15 / 15). 
- **Sakarya:** 15 kombinasyondan 9'u aynı, 6'sında (market ve spor salonu x 3 seçenek) yalnızca gerekçe sütunu/satırı değişti (CSV, sade CSV, KML); gerekçesi değişen kart sayısı 14.826 (kart x seçenek). Rakip değeri 0 olup gerekçesi "orta/çok sayıda" diyen kart: önce 4.942, sonra 0 ("Fark etmez" seçeneğinde, iki iş türü).
- **SHA-256 (107 dosya):** `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*`, aynı kapsamda Sakarya dosyaları ve `data/uygulama/sakarya/*` (parquet, npy, meta): değişmedi. Değişen yalnızca `reports/model-faz6-market-tek-sakarya.md` ve `reports/uygulama-ornekleri.md`.
- **Yeni testler** (`tests/test_rakip_gerekce.py`, 9 test): `rakip_yok_mu` koşulları; `gerekce_cumlesi` eski ve yeni davranış, tek cümle; uydurma veride (rakip değeri hep 0) market ve spor salonu için üç seçenekte kartta "orta/çok sayıda ... var" geçmez ve sade CSV'de yeni ifade bulunur; uydurma veride eşik 0 değilse CSV bayraksız sürümle aynı; gerçek Sakarya katmanında (market, spor salonu) rakip değeri 0 olan bütün kartlarda çelişki yok, ilçe süzgeçli ve "Az olsun" görünümlerinde de.

## İstanbul düzeltmesi (yönetici kararı, 2026-12-22)

Karar: İstanbul'daki aynı çelişki hata düzeltmesi olarak giderilir; "İstanbul metinleri değişmez" kuralının istisnasıdır. A.6'daki süzgeç tanımına dokunulmadı.

**Değişiklik (`app/sorgu.py`).**
- `rakip_yok_mu(rakip_degeri)`: "şehir rakip eşiği 0" şartı kaldırıldı. Ölçüt kartın rakip satırıyla aynı: bölgenin rakip değeri (aday hücre ortancası) 0 ise doğru. Böylece "kayıtlı rakip yok" satırı ile gerekçe cümlesi aynı değerden beslenir.
- `etken_metni(e, is_turu, rakip_yok)`: "Teknik ayrıntılar"daki satır ("... bu bölgede düzeyi orta. Genel olarak az olması skoru artırır.") aynen kalır; rakip değeri 0 ve düzey "düşük" değilse sonuna şu açıklama eklenir: "(Bu bölgede kayıtlı rakip yok. Düzey, aday hücrelerin yüzdelik sırasından hesaplanır; sıfır değerleri ortalama sıra aldığı ve bölgenin bazı hücrelerinde kayıtlı rakip bulunabildiği için, rakip değeri 0 olsa da düzey ortada çıkabilir.)" Sakarya'da da aynı açıklama gelir.

**Açıklama kararı ve gerekçesi (teknik karar).** Eklemek doğru: satır bölgedeki yüzdelik düzeyi anlatıyor ve kartın aynı bölümünde altta "kayıtlı rakip yok" satırı var; açıklamasız bırakınca okuyan iki satırı çelişkili sanar. Önerilen metin ("çoğu bölgede kayıtlı rakip olmadığı için ...") İstanbul için doğru olmaz, bu yüzden sözcükleri değiştirdim: aday hücre düzeyinde ölçtüm (`gecici/rakip-suzgeci/mekanizma.py`) ve İstanbul'da rakip değeri 0 olup düzeyi "orta" çıkan 123 (market) ve 249 (spor salonu) bölgenin hiçbirinde bütün hücreler 0 değil; yani neden ortak sıfır bağı değil, bölgenin bazı hücrelerinde kaydın bulunması. Sakarya'da ise iki neden birlikte var: market 1.775 bölge tamamen sıfır hücreli, 15 bölge değil; spor salonu 3.078 tamamen sıfır, 74 değil. Metin ikisini de kapsar. Düzey "düşük" olduğunda açıklama eklenmez (çelişki yok).

**İstanbul'da metni değişen kartlar** (`gecici/rakip-suzgeci/once_sonra_2.py`; bayrak kapalı/açık karşılaştırması, her iş türü x üç rakip seçeneği). Değişen kart sayısı rakip seçeneğinden bağımsızdır, çünkü rakip değeri 0 olan bölgeler her süzgeçte kalır; sayılar o seçenekte listelenen kartlardır, ekranda ilk 3/10/20 yalnızca bunlardan görünür; ayrıntılı CSV, özet CSV ve KML aynı sayıda satır ya da Placemark değişir (her biri kart başına bir satır).

| iş türü | değişen kart | önceki düzey "düşük" (yalnızca ifade "az ... var" -> "kayıtlı ... yok") | önceki düzey "orta" (çelişki giderildi) | giriş "Başlıca özellikleri" -> "Öne çıkanlar" | Teknik ayrıntılar açıklaması eklenen |
|---|---|---|---|---|---|
| Market | 1.231 / 2.600 | 1.108 | 123 | 1 | 123 |
| Spor salonu | 1.518 / 2.600 | 1.269 | 249 | 31 | 249 |
| Kafe/Restoran, Ofis, Yazılım ofisi | 0 | - | - | - | - |

("Değişen kart" "Fark etmez" seçeneğindeki bütün sıralanan bölgeler içindir; "Orta" ve "Az" seçeneklerinde de aynı 1.231 ve 1.518 kart değişir, yalnızca toplam kart sayısı küçülür.) Sakarya: market 1.790 / 3.281 (hepsi önceki düzey "orta"), spor salonu 3.152 / 3.281 (3.135 "orta", 17 "yüksek"); diğer iş türleri 0. Sakarya sayıları ilk sürümdekiyle aynı bölgelerdir; fark, Sakarya'da da Teknik ayrıntılar açıklamasının eklenmesidir.

Not (karar için): İstanbul'daki değişimin büyük kısmı (market 1.108, spor salonu 1.269 kart) çelişki giderme değil, düzeyi zaten "düşük" olan bölgelerin ifadesinin "az ... var"dan "kayıtlı ... yok"a dönmesidir. Bu, yöneticinin verdiği ölçütten ("rakip değeri 0 ise") çıkar ve kartın iki rakip satırını aynı tutar. Yalnızca çelişen kartların değişmesi isteniyorsa koşula "düzey düşük değil" şartı eklenir (İstanbul'da 123 + 249 kart, Sakarya'da değişmez); bu yapılmadı.

**Kanıt (testle).** `tests/test_rakip_gerekce.py`, gerçek İstanbul katmanında beş iş türü x üç rakip seçeneği için bayrak kapalı (eski) ve açık (yeni) çıktıyı karşılaştırır:
- Aynı bölgeler, aynı sırada; süzgeç/başlık/not alanları aynı.
- Kartta değişen her alan yalnızca `gerekce` ve `etkenler` ve değişen her kartın rakip satırı "kayıtlı rakip yok" (yani rakip değeri 0); rakip değeri 0 olmayan hiçbir kart değişmez; değişen kartlarda "orta/çok sayıda" ifadesi kalmaz.
- Ayrıntılı CSV: başlık aynı; satır satır yalnızca değişen kartların satırı farklı ve farklı sütunlar yalnızca etken_1-3 ve gerekce. Özet CSV: farklı satır sayısı = değişen kart sayısı. KML: yalnızca değişen kartların Placemark'ı farklı.
- Rakip bileşeni olmayan iş türlerinde (kafe/restoran, ofis, yazılım) hiçbir şey değişmez; market ve spor salonunda 1.000'den fazla kart değişir.
- Uydurma verilerde (rakip değeri hep 0; ve rastgele) aynı karşılaştırma. Ayrıca `rakip_yok_mu` koşulu ve `etken_metni` açıklaması (düzey metni aynen durur, düşükte eklenmez, rakip dışı etken etkilenmez) ve Sakarya gerçek katmanında çelişki yok testleri (toplam 12 test).

**Örnekler.** `reports/uygulama-ornekleri.md` Örnek 1-4 yeniden üretilip karşılaştırıldı: yalnızca Örnek 3'ün 1. kartı değişti ("... çevrede az market var." -> "... çevrede veri kaynağında kayıtlı market yok."); Örnek 1, 2, 4 aynı. Örnek 5-6 (Sakarya) önceki durumdadır (6. örnekte önceki sürümle aynı). Not: Örnek 1-4'ün "Nerede?" sorusu satırları Sakarya eklenmeden önceki ekrandan kaldı (şehir seçeneği yok); bu görevden önce de böyleydi ve değiştirilmedi.

## Kontroller

- Tam `pytest -q` (İstanbul düzeltmesinden sonra): 1251 geçti, 1 uyarı (kategori_ozellik.py içindeki mevcut UserWarning).
- `tools/ad_taramasi.py`: TEMİZ (bulgu yok).
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: DOĞRULAMA TAMAM (14 dosya); `tools/market_tek.py --sehir istanbul --dogrula`: DOĞRULAMA TAMAM (3 dosya); ikisinde de uyarı yok.
- `data/uygulama/kullanim/` boş. Proje dışına yazılmadı, dosya silinmedi, commit yapılmadı, `data/firma/` açılmadı.
- Görünen yeni metinlerde yasak kök yok.

## Bilinmeyenler ve riskler

- Rakip değeri veri kaynağındaki kayıtlı mekânlardan sayılır; kayıtsızlığın nedeni (gerçek yokluk mu, kayıt eksikliği mi) bu veriyle ayırt edilemez. Sakarya'da bu daha belirgin (karar 59).
- Süzgeç eşikleri kalibre edilmedi; yüzdelik eşikler ürün tanımıdır, ölçülmüş bir iş sonucu değildir.
- Düzey (seviye) yüzdelikten gelir ve sıfır bağlarında ortalama sıra alır (Sakarya) ya da bölgenin bazı hücrelerindeki kayda göre ortada çıkar (İstanbul); bu, gerekçe ile rakip satırı arasında çelişki doğuruyordu. Düzey hesabının kendisi ve "Teknik ayrıntılar"daki düzey metni değiştirilmedi; gerekçe cümlesi ve açıklama eklendi.
- Döngüsellik: rakip değeri ve bölge sırasını belirleyen nüfus, POI ve çekim bileşenleri aynı kaynaktan (Overture) türetildiği için A bölümündeki tablolar bağımsız bir sınama değildir; yalnızca süzgecin mekaniğini gösterir. Zaman sızıntısı bu görevde yoktur (yeni veri okunmadı).
- Kullanıcının tarayıcıda gördüğü davranış İstanbul "Az olsun" seçeneği için bu ölçümlerle uyuşmuyor (market ilk 3'ün üçü değişiyor). Kullanıcının hangi şehir ve seçenekle denediği bilinmiyor; tarayıcıdaki seçimleri doğrulamadım.

## Geçici dosyalar

`gecici/rakip-suzgeci/`: `analiz.py`, `analiz_cikti.json`, `secenekler.py`, `secenekler_cikti.json`, `uctan_uca.py`, `uctan_uca_cikti.json`, `celiski_say.py`, `once_sonra.py`, `once_sonra_cikti.json`, `sha.py`, `sha_once.txt`, `sha_sonra.txt`, `sha_son.txt`, `market_tek_sakarya_once.md`, `ornek_yeni.txt`, `ornek6_eski.txt`, `ornek6_yeni.txt`, `pytest_tam_1.txt`, `pytest_tam_2.txt`, `pytest_tam_3.txt`, `mekanizma.py`, `once_sonra_2.py`, `once_sonra_2_cikti.json`, `ornek_ist.py`, `ornek_ist_yeni.txt`.

## Değişen dosyalar

`app/sorgu.py`, `tools/market_tek_sehir.py`, `reports/model-faz6-market-tek-sakarya.md`, `reports/uygulama-ornekleri.md`, `tests/test_rakip_gerekce.py` (yeni, 12 test), `reports/model-faz6-rakip-suzgeci.md` (bu rapor).
