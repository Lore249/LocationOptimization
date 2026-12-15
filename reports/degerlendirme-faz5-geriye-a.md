Karar: KABUL

# Değerlendirme: Faz 5, Adım 5.6, A bölümü (İBB yolcu verisi ve istasyon eşlemesi)

Tarih: 2026-12-15. Denetlenen: `reports/hesaplama-faz5-geriye-a.md` ve eşlik eden dosyalar (commit edilmemiş). Bağlayıcı: `tasks/faz5-geriye-test.md` A bölümü (7208190). Kapı: Kapı 5'in bu adıma uyan maddeleri.

**Geçerli karar: yeniden denetim (karar 47), en alttaki bölüm.** KABUL aşağıdaki SHA-256 değerlerine verilmiştir. Bu dosyalardan biri commit'ten önce değişirse yeniden denetim gerekir. Bölüm 1-7, "Kapı 5 maddeleri" ve "öneriler" ilk denetimin kaydıdır; içlerindeki sayılar karar 47 öncesi taslağa aittir (eski eşleme tablosu `8bc82139`, eski birim listesi `a6fcb045`, eski özet `635ed3b8`; artık geçersiz).

| Dosya | SHA-256 |
|---|---|
| `config/ibb_istasyon_esleme_istanbul.csv` | `adc14079aeb1af8eb2026ce3d8527545fdd0ddc6aed930ecde6d6b357b866345` |
| `config/ibb_hat_proje_istanbul.csv` | `bc5a2cb53101efd54f18701476b8fddea73e297f2d5901e3aaaf44f4ab830e1e` |
| `models/geriye_test_birimler_istanbul.csv` | `47272ab969b9318f70b84595d85500be6abee7d634f53063486a4c84f060eab9` |
| `models/geriye_test_a_ozet_istanbul.json` | `5e9aaaacba64fa03af69ce96f3478106ea0b3578c3f0003baac049525493d5bc` |

Yasağa uyum: endeks tarafından yalnızca `h3`, `adm2_pcode`, `aday_f5` okundu; yolcu sayısı endeks, nüfus, POI ya da skorla yan yana getirilmedi. Yolcu dosyasındaki koordinatlar konum için kullanılmadı; yeniden denetimde bu sütunların yalnızca çoklu satırları ayırıp ayırmadığına bakıldı.

## 1. Bağımsız yeniden hesap
Kendi betiğim (kendi ad normalizasyonu, haversine ve bağlama; `tools/geriye_test.py` kullanılmadan):

| Ölçü | Rapor | Benim hesabım |
|---|---|---|
| Satır / gün | 135.783 / 365 | aynı |
| Payda | 1.126.674.595 | aynı |
| Pay | 1.038.477.764 | aynı |
| Oran | 0,9217193399128699 | aynı |
| Toplam / kalan birim | 254 / 241 | aynı |
| Kalan birimin hücre sayısı | 239 | aynı |
| En az gün; 365 günden az kayıtlı kalan birim | 87; 11 | aynı |
| Eşleşmeyen yolculuk | 39.640.122 (%3,518) | aynı |
| Çıkarılan | 11 il_disi, 2 izgara_disi | aynı |

254 birimin hücre, gün sayısı, yıllık toplam ve çıkarma nedeni birebir aynı; günlük ortalama = yıllık toplam / gün sayısı (fark 0). Araç bellekte yeniden çalıştırıldı, CSV ile aynı sonucu verdi. "Yapılamadı" koşulu sağlanmıyor (241 ≥ 50; 0,9217 ≥ 0,80).

Sıra: görev dosyası 20:54:59'da commit edildi, ilk indirme 20:55:40 (MANIFEST 17:55:40Z). Veri commit'ten sonra indirilmiş.

## 2. Eşleme
- 361 anahtarın hepsi tabloda: 271 otomatik (272 satır; Esenler iki hedefli), 74 elle eşleşti, 11 eşleşmedi, 5 belirsiz. Otomatik satırların tümü kendi normalizasyonumla ve hat-proje tablosuyla doğrulandı.
- 74 elle eşlemenin hepsinde gerekçe var, hedef doğru hattın projesinde ve mevcut hatta. Yolcu dosyasındaki ilçe adı ile konumun ilçe kodu karşılaştırıldı: çelişki yok, farklar sınır komşusu ya da hat geneli ilçe etiketi düzeyinde. Bu sütun koordinat değildir ve atama için kullanılmadı.
- Koordinat yasağı (karar 18): kodda `longitude`/`latitude` sütunları kullanılmıyor; gerekçelerin hiçbiri yolcu koordinatına dayanmıyor.

Zayıf kanıtlı sayılanlar (hiçbiri "belirsiz"e çekilmeyi gerektirmiyor):

| Satır | Ek kanıt (istasyon kodu ya da hat yapısı) | Sonuç |
|---|---|---|
| İETT Tünel / Beyoğlu → Tünel | Hatta iki istasyon var, diğeri Karaköy; proje adında "Beyoğlu" geçiyor | yeterli |
| M1 İdtm → Dünya Ticaret Merkezi | kod `DTM-DTM` | yeterli |
| M3 Bakırköy İdo → Bakırköy Sahil | M3'te Bakırköy adlı tek nokta; ilçe Bakırköy | yeterli |
| M6 Boğaziçi → Rumeli Hisarüstü | kod `BIU`, F4 Rumeli Hisarüstü koduyla aynı ön ek; proje adı | yeterli |
| M9 Halkalı Güney/Kuzey → Halkalı Caddesi | iki giriş aynı kod ön ekinde (`HLL`); M9'da tek aday | yeterli |
| T5 Alibeyköy → Alibeyköy Merkez | ad içeriyor; diğer iki Alibeyköy noktası kendi adlarıyla eşleşmiş | yeterli, en zayıfı |
| TCDD ↔ Marmaray | 43 konum noktasının 43'ü bağlandı | yeterli |

Bu satırların her biri yolculuğun %0,05-0,12'sidir (Marmaray hariç); "yapılamadı" kararını etkilemez.

**Kaçmış olabilecekler:** ad + hat kuralıyla eşleşmesi gerekip kaçan satır yok. Ancak şu adlar, aynı istasyonun eski ya da ikinci adı olabilir. Eşleştirme önerisi benim genel bilgimdir, veriden kanıtlanmadı; bu yüzden ajanın atamaması kurala uygundur:

| Yolcu adı | Olası konum noktası | Yolculuk payı |
|---|---|---|
| T1 Atatürk Öğrenci Yurdu | Cevizlibağ | %0,823 |
| M1 Kartaltepe | Kocatepe (M1A'da boşta kalan tek nokta) | %0,799 |
| T4 Kiptaş Venezia (iki satır) | Metris (kod `MRS`; aynı ön ek M7 Karadeniz Mah.'de de var, kesin değil) | %0,604 |
| T4 Baştabya | 50.Yıl | %0,151 |
| T1 Cami | Yavuz Selim Camii | %0,151 |
| T1 Keresteciler | Merter Tekstil Merkezi | %0,083 |

## 3. Birleştirme
- Adı aynı uzak istasyonlar ayrı kalmış (Aksaray, Bakırköy, Bostancı, Göztepe, Kartal, Küçükyalı, Maltepe, Pendik, Yenimahalle, Zeytinburnu); yanlış birleşme görmedim.
- Adı farklı olup 500 m içinde kalan 31 birim çifti kural gereği ayrı. Bir kısmı gerçek aktarma (Mecidiyeköy/Şişli 242 m, Tünel/Şişhane 102 m, İncirli/Bakırköy M1 137 m, Alibeyköy/Alibeyköy Metro 75 m, Vezneciler/Laleli 298 m), bir kısmı ardışık durak. Sınırlılık raporda yazılı, sayısı yazılmamış.
- İnşaat aşamasındaki 49 nokta dışarıda, 313 mevcut nokta kullanılmış (karar 26).

## 4. İl dışı çıkarmalar
Karar 16/24'e uygun: 11 birimin hücresinde `adm2_pcode` boş, 2 birim ızgara dışında; en yakın ilçeye atama yapılmamış. Rapor yoğun kıyı istasyonlarının dışarıda kaldığını, kuralın değiştirilmediğini ve B sonucunun bu birimler için bir şey söylemeyeceğini yazıyor; yön tahmini yok.
Ayrım raporda açık değil: 13 birimin 8'i İstanbul'da, hücresi ilçesiz kıyı istasyonu (39.819.601 yolculuk, paydanın %3,53'ü); 5'i Kocaeli tarafında (8.737.108, %0,78).

## 5. Belirsiz satırlar ve dondurma
Rapor 5 belirsiz ve 11 eşleşmeyen satırın test dışı olduğunu yazıyor. Dosyaların commit'ten sonra değişmeyeceği görev dosyası A.7'de açık; rapor buna atıf yapıyor.

## 6. Kod, test ve güvenlik
- Tam `pytest`: 670 geçti. Ad taraması: TEMİZ.
- Kuralları bozan 15 küçük değişiklik denedim (proje dışında kopya): 14'ünü testler yakaladı. Kaçan: `BAGLAMA_M` varsayılanı 500 yerine 900 yapılınca testler geçiyor. Gerçek koddaki değer 500'dür. `tutarlilik_denetle`, `kapsam_gun` ve `calistir_kur` için test yok.
- Şehre özel sabit yok; şehir adı yalnızca kullanım örneğinde geçiyor.
- `data/ham/` git dışı (`.gitignore:4`), izlenen ham dosya yok. Ham dosya SHA-256 değerleri MANIFEST, künye ve raporla aynı.
- Korunan dosyalar: 20:50'den sonra `features/` ve `models/` altında yalnızca iki yeni dosya yazılmış; izlenen dosyalarda değişiklik yok.
- Lisans ve atıf `reports/veri-faz5-ibb-ve-lisans.md` ile uyumlu. Mutlak yol, işletme adı, ciro ve siyasi veri yok.

## 7. Rapor ile dosyaların uyumu
Çıkarılan (13), eşleşmeyen (16), aktarma (23) ve elle satır (90) tabloları CSV/JSON ile aynı. İki küçük metin hatası var (aşağıda 1 ve 2).

## Kapı 5 maddeleri (bu adıma uyanlar)
| Madde | Durum |
|---|---|
| pytest geçiyor | 670 geçti |
| Eşikler sonuçtan önce commit edilmiş | evet (2fbe531, 7ac7d2e; görev 7208190) |
| Ciro yok, siyasi veri yok, `data/firma` kullanılmamış | raporda ve kodda yok; `data/firma` açılmadı |
| Diğer maddeler | bu adımın konusu değil |

## Engelleyici bulgu
Yok.

## Engelleyici olmayan öneriler
1. Rapor Bölüm 5 ve 10: "23 birim birden çok noktayı birleştirir" yerine 24 olmalı. M2 Sanayi Mah. iki ayrı noktadan oluşuyor (yaklaşık 31 m) ve tabloda yok; hücresi doğru.
2. Rapor Bölüm 3: "1 satır tam yinelenmiş" doğru değil. Tam aynı satır yok; yalnızca ilçe sütunu farklı olan 1 satır çifti var.
3. Birkaç istasyonda aynı gün, aynı kod altında farklı ilçe adıyla ek satır var (ör. M7 Mahmutbey Hol 1: Fatih ve Esenyurt). Kural gereği toplandı; payı %0,10. Sınırlılık olarak yazılabilir.
4. Bölüm 4'teki kıyı / Kocaeli ayrımı ve 31 yakın çift sayısı rapora eklenebilir.
5. `config/ibb_hat_proje_istanbul.csv` de aynı commit'e girmeli ve dondurulmuş sayılmalı; eşleme ona bağlı.
6. 500 m varsayılanını sabitleyen bir test eklenebilir.

## Yeniden denetim (karar 47)
Karar: KABUL. Tarih: 2026-12-15. Aynı yasakla çalışıldı; yolcu sayısı başka hiçbir değişkenle yan yana getirilmedi.

### 1. Tablo
- 362 veri satırından tam 11'i değişti. Kanıt: bu 11 satırı ilk denetimdeki içeriğe geri çevirince eski dosyanın SHA-256 değeri (`8bc82139...`) birebir çıkıyor. Yani başka hiçbir satır değişmemiş.
- 11 satır karar 47 ile aynı: 5 satır yeni eşleşti (Cevizlibağ, Kocatepe, iki yazımla Metris, 50.Yıl), Bakırköy İdo'nun hedefi aynı ve gerekçesi yeni, T5 Alibeyköy çıkarıldı, 4 satır dışarıda kaldı (yalnızca gerekçe).
- Yeni dört hedef "Mevcut Hattaki İstasyon", konum dosyasında tek ve başka bir yolcu adıyla eşleşmemiş.
- 361 / 362 farkı başlık satırı değildir: dosyada 1 başlık + 362 veri satırı vardır; 361 farklı yolcu anahtarından biri (M1 Esenler) iki konum hedefli olduğu için iki satırdır.

### 2. Yeniden hesap (kendi kodum)
| Ölçü | Sonuç |
|---|---|
| Birim / kalan / kalan hücre | 257 / 244 / 242 |
| Pay / payda | 1.064.135.800 / 1.126.674.595 |
| Oran | 0,9444925843916806 |
| Eşleşmeyen | 12 anahtar, 13.982.086 (%1,241) |
| "Yapılamadı" | sağlanmıyor |

Birim listesi satır satır aynı. Eski listeye göre tek fark: Cevizlibağ, Kocatepe, Metris ve 50.Yıl eklendi, Alibeyköy Merkez çıktı. Çıkarılan 13 birim aynı.

### 3. Rapor
- Eski sayı yalnızca "Karar 47 değişikliği" bölümünde var. Aktarma tablosu (24 birim) ve çıkarılan birimler CSV ile aynı. "Veriyle kanıtlanmış değil" notu raporda ve tablonun ilgili 6 satırında yazılı.
- Önceki öneriler işlenmiş: 24 birim, yinelenen satır, kıyı / Kocaeli ayrımı, yakın çiftler (yeni tabloyla 32; Metris / M7 Karadeniz Mah. 117 m eklendi), hat-proje dosyasının dondurulması, 500 m testi. Yalnızca ilçe etiketi maddesindeki yüzdeler düzeltilmeli.
- **%0,10 / %0,147 / %0,498 farkı:** Üçü de aynı 1.971 satırı (satırların %1,45'i) anlatıyor; fark hangi ilçe etiketinin "asıl" sayıldığından geliyor.
  - %0,10: aynı (hat, kod) altında yıllık `passage_cnt` toplamı en büyük olan etiket asıl sayılır. Tek sonucu vardır (1.139.822 yolculuk).
  - %0,147: asıl etiket "en sık görülen" seçilirse eşitlik oluyor (M7 Çırçır Doğu'da boş etiket 365, Eyüpsultan 365 satır); boş etiket azınlık sayılınca bu değer çıkıyor. Eşitlik bozma kuralına göre %0,10 ile %0,36 arasında değişiyor.
  - %0,498: günün ilk satırı dışındakiler; dosyadaki satır sırasına bağlı, sıraya göre %0,10 ile %0,89 arasında değişiyor.
  - **Yazılması önerilen:** "Aynı hat ve istasyon kodu altında, yıllık yolculuğu en büyük ilçe etiketi dışındaki satırlar: 1.971 satır (%1,45), `passage_cnt` toplamının %0,10'u." Diğer iki yüzde çıkarılmalı. İlk denetimde tanımı yazmamam benim eksiğimdi.

### 4. Testler ve güvenlik
`pytest` 671 geçti. Yeni test 500 m varsayılanını sabitliyor (499 m bağlanır, 501 m bağlanmaz). Ad taraması TEMİZ. `data/ham` git dışı, izlenen dosya 0. `tools/geriye_test.py` ve hat-proje dosyası değişmemiş. `features/` ve `models/` altında yalnızca bu adımın iki dosyası yeni.

### Engelleyici bulgu
Yok.

### Engelleyici olmayan metin düzeltmeleri (yalnızca rapor; dondurulacak dosyalara dokunmadan)
1. İlçe etiketi maddesi yukarıdaki cümleyle değiştirilmeli.
2. Bölüm 3'te 5.687 çoklu kaydın nedeni "farklı `station_number` ya da `town`" yazılmış. Bu yalnızca 1.971'i için doğru; kalan 3.716'sında kod ve ilçe aynı, yalnızca koordinat sütunları ve sayılar farklı. Sonucu değiştirmez; kural hepsini toplar. İlk denetimde bunu yakalamamıştım.
3. T1 Keresteciler gerekçesi Cevizlibağ'ı hâlâ "eşleşmemiş nokta" sayıyor; karar 47'den sonra doğru değil. Tabloyu değiştirmek SHA-256'yı bozar, rapora tek cümlelik not yeter.
4. Raporun başındaki dayanak satırına karar 47 eklenmeli.

## Kullanıcıya bakılacaklar
1. Karar 47'deki beş ad eşleşmesi sizin kararınızdır ve veriyle kanıtlanmamıştır; commit'ten sonra tablo donar.
2. Metris (T4) ile Karadeniz Mah. (M7) 117 m arayla ayrı birim kalıyor; kural gereğidir, bilginize.
3. İstanbul kıyısındaki 8 yoğun istasyon birimi (Kadıköy, Kabataş, Bostancı, Haliç ve diğerleri; yolculuğun %3,53'ü) testin dışındadır.
