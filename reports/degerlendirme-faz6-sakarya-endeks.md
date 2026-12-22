Karar: KABUL

# Değerlendirme: Faz 6.4 B ve C (Sakarya endeksi, ağırlık duyarlılığı, uygulamaya Sakarya)

Tarih: 2026-12-22. Değerlendirici: degerlendirici (bağımsız). Girdi: `tasks/faz6-sakarya-endeks.md` (B, C, "B için" ve "B/C sonrası" yönetici kararları), `tasks/kararlar-faz5.md` (50, 51, 56-60), `reports/model-faz6-sakarya-endeks.md` (bölüm 9 dahil), `reports/sakarya-rapor.md`, `git status` / `git diff HEAD`. Hiçbir proje dosyası düzeltilmedi; commit yapılmadı; `data/firma/` açılmadı.

Özet: Sayılar, kod, İstanbul değişmezliği ve uygulama denetimlerinin hepsi geçti. RED'in tek nedeni `reports/sakarya-rapor.md` içinde **sıra aralığı yazılmamış iki sıralama iddiasıdır** (kural 8; değerlendirici kuralı "sıralama aralığı olmayan kesin sıralama iddiası varsa RED"). Düzeltmesi küçüktür; aralıkları aşağıda bağımsız olarak hesapladım.

## 1. Kod kontrolü ve bağımsız yeniden hesap

| Madde | Kanıt | Sonuç |
|---|---|---|
| Tam pytest | `.venv/Scripts/python.exe -I -m pytest -q` → `1239 passed, 1 warning in 463.38s` (çıktı `gecici/degerlendirme-sakarya-endeks/pytest_tam.txt`) | geçti (beklenen 1.239) |
| Aday hücre 22.849 | 5 endeks parquet'inin her biri 22.849 satır. Not: `h3_ozellikler_sakarya.parquet` içindeki `aday` sütunu 22.752 verir; raporda sayı doğru biçimde `aday_f5` tanımıyla verilmiş | tuttu |
| 5.104 / 3.281 / 1.823 bölge | Bağımsız betik (`gecici/degerlendirme-sakarya-endeks/yeniden_hesap.py`): h3 res-8 ebeveyni, en az 4 aday hücre. Beş iş türünde de 5104 / 3281 / 1823 | tuttu |
| Ağırlıklar, tohum, deneme | Profil dosyalarından okundu (git'te değişmemiş). `endeks_calistir.py` içinde `SEED, N_DENEME = 20261208, 1000`, `ARALIK_ANA = (0.8, 1.2)` diff'te değişmemiş. Katman meta: `seed 20261208`, `deneme 1000`, `[0.8, 1.2]` | değişmemiş |
| Sıra aralıkları (1.000 deneme, kendi `default_rng` + yüzdelik sıra + bölge ortalaması kodumla) | Katmandaki `sira_p5` ve `sira_p95` ile en büyük fark beş iş türünde de **0,0**. İlk 10 en geniş uç: market 10, kafe 10, ofis 11, yazılım 12, **spor salonu 72** (8. bölge 4-72). Ortanca genişlik 71 / 33 / 52 / 36 / 47; ilk 10'un en geniş aralığı 4 / 3 / 3 / 5 / 68 | raporla aynı |
| İlk 10/20 bölge kimliği | Benim nokta sıralamamla katmanın ilk 10 ve ilk 20'si beş iş türünde de aynı. Ayrıntı: sıraların tamamı %98,7-99,9 eşleşiyor; kalan fark kayan nokta bağ kırılımından (skor farkı en çok 0,002); ilk 20'yi etkilemiyor | tuttu |
| Rakip=0 payı | market %89,86, spor salonu %96,49 | %89,9 / %96,5 tuttu |
| Nüfusla Spearman (`ham_nufus`) | 0,9604 / 0,9638 / 0,9443 / 0,9569 / 0,9790 | 0,944-0,979 tuttu |
| Karar 60 sayıları | `reports/sakarya-veri.md` satır 93: 931 kayıt / 453 / 0,487 / BİM 2. `models/yerlesim_istanbul_market.json` `bootstrap.fark.ana_eksi_nufus`: ortalama 0,0041, aralık -0,0062 ile 0,0164 | tuttu |
| POI eksiklik sayıları | `models/poi_kapsam_sakarya.json` `genel.poi_toplam.50`: Sakarya 0,3223 (3.140 hücre), İstanbul 0,0898 (10.195 hücre). Ekranda %32,2 ve %9,0 yazıyor; `app/` ve `config/` içinde "32,2" ya da "9,0" sabiti yok | dosyadan okunuyor |

## 2. Dondurulmuş kod ve kayıt doğrulamaları
- `git diff HEAD --quiet -- tools/market_tek.py`: değişiklik yok.
- `tools/market_tek.py --sehir istanbul --dogrula`: "DOĞRULAMA: TAMAM", çıktıda UYARI sayısı 0. `tools/ileriye_kayit.py --sehir istanbul --dogrula`: "DOĞRULAMA: TAMAM", UYARI 0.
- `tools/market_tek_sehir.py --sehir sakarya` (bayraksız): "HATA: --karsilastirma-yok açıkça verilmelidir ..." mesajı, çıkış kodu 2. Hiçbir dosya yazılmadı.
- Karar 48 metni ("altı endeksin hiçbiri", "istasyon yolcu", "eski üç market biçimini kapsar") `models/*sakarya*.json`, `reports/model-faz6-market-tek-sakarya.md`, `reports/sakarya-rapor.md` ve `tools/market_tek_sehir.py` içinde yok. Özet JSON'da `karsilastirma.yapildi = false` ve gerekçesi (karar 50 ve 60) var.
- Market parquet SHA'sı (`d6bb28a9...`) bölge katmanı meta'sındaki `endeks_sha256` ile aynı; yeniden üretimden sonra katman tutarlı.

## 3. İstanbul çıktıları (SHA-256)
`data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*` → 76 dosya (`gecici/degerlendirme-sakarya-endeks/sha_simdi.txt`). Hem `gecici/sakarya-endeks/sha_once.txt` (A tabanı, 12:59) hem de `b_sha_once.txt` (B tabanı) ile `diff` boş. `git status` İstanbul'a ait izlenen dosyalarda değişiklik göstermiyor.

## 4. Uygulama denetimi
Denetim betiği: `gecici/degerlendirme-sakarya-endeks/ekran_denetim.py` (bellekte üretir, dosyaya ya da kullanım kaydına yazmaz). Çıktı: `ekran_denetim_cikti.txt`.
- **Şehir listesi:** `[('istanbul','İstanbul'), ('sakarya','Sakarya')]`.
- **Etiketler:** Sakarya'da market, kafe/restoran, ofis ve yazılım ofisi "Henüz sınanmadı". Spor salonu "Zayıf"; metinde "kontrol İstanbul örneğinde yapıldı" ve "Sakarya için yeniden yapılmadı" geçiyor. İstanbul etiketleri değişmedi (Zayıf / Sınırlı ×3 / Zayıf).
- **Karar 59 notu (aynen):** ekrandaki sade notta, sade CSV'de, ayrıntılı CSV'de ve KML'de var; beş iş türü ve iki rakip seçeneğinde True. Metin `tasks/kararlar-faz5.md` ile aynı (test `test_karar_dosyasindaki_metinler_kayittakiyle_ayni`).
- **Karar 60 cümlesi:** Ayrıntılar'da (`sinirlilik_ek`) aynen var. `app/uygulama.py` bu cümleyi genişletici içinde yazıyor.
- **Karar 51 metni:** yalnızca "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" başlığının altında, Ayrıntılar'da. Metin `SINIRLILIK_NOTU` ile aynı. CSV ve KML'de yok.
- **Yasak kelimeler:** bu blok dışındaki görünen metinde, sade CSV'de, ayrıntılı CSV'de ve KML'de şunların hiçbiri yok: "raylı sistem", "metro", "Marmaray", "istasyon", 0,939, 0,0797, 0,3926, 0,3642, 0,3524. Karar 52'deki beş ifade de yok.
- **Kaynak satırı:** Sakarya'da Overture, WorldPop, VIIRS ve OSM var, İBB yok. Atıf listesinde, CSV'de ve KML'de de İBB yok. İstanbul'da `KAYNAK_SATIRI` ve atıflar birebir aynı.
- **"Verisi tam" cümlesi:** Sakarya'da daraltılmış ("Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)."). İstanbul'da "Gösterilen bölgelerin verisi tam." değişmedi.
- **Bulunma eki:** rakip notunda (`bolge_birlestir`, `market_tek_sehir`) eki `config/sehirler.json`'dan okunuyor; kayıt yoksa `SehirHatasi` veriliyor. Bu, yönetici kararı 4'ün kapsamı. Ekran başlıkları ve "İstanbul'da yapılan sınama" başlığı ise `sorgu.bulunma_eki` ses uyumu kuralıyla üretiliyor, kayıttan okunmuyor. Ajan bunu açıkça yazmış. Bugünkü iki şehirde sonuç doğru; not olarak bırakıyorum.
- **İlk 3/10/20 bölge:** beş iş türünde ve "orta" rakip seçeneğinde `bb.sorgu` ile birebir aynı.
- **Rakip eşiği 0:** market için 328 ve spor salonu için 116 bölge eleniyor. Açık not var (yönetici kararı 2).
- **Mutasyonlar** (yedek `gecici/degerlendirme-sakarya-endeks/yedek/sorgu.py`; her mutasyondan sonra geri alındı; son durumda `app/sorgu.py` SHA'sı başlangıçla aynı):
  1. Sakarya etiketi `SINANMADI` yerine `SINIRLI` yapıldı (satır 524): 4 test düştü. Geçen tek test spor salonu durumu; bu beklenen davranış.
  2. Karar 59 notu dışa aktarım notlarından çıkarıldı (satır 1066): 5 test düştü.
  3. İBB atfı her şehirde gösterildi (satır 76): 6 test düştü.

## 5. Diğer denetimler
- `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)". Sınırlılığı: ad kaynakları yalnızca İstanbul örnek dosyaları.
- `data/uygulama/kullanim/`: boş (0 öğe). Pytest'ten önce de sonra da boştu.
- `models/*sakarya*.json` (7 dosya): `h3`, `lat`, `lng`, `enlem` ve `boylam` anahtarı yok. Geçerli H3 kimliği olan alt dizi de yok (`h3.is_valid_cell` ile 0). `betimleme_sakarya.json` içindeki `bolge` anahtarı bir sayıdır (5104), kimlik değildir. Sakarya raporlarında ve `uygulama-ornekleri.md`'de H3 kimliği 0.
- Yasak ifadeler: yeni raporlarda "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi" ve "model destekli" yok. "Ciro" yalnızca "ciro içermez / değildir" uyarılarında geçiyor. Siyasi veri yok, ciro tahmini yok.
- `reports/uygulama-ornekleri.md` Sakarya örnekleri (5, 6): bölge kimliği ve işletme adı yok. Kartlarda sıra aralığı var ("2.-3. arasında oynar"). Karar 59 notu var, İBB yok.

## 6. Rapor okuması ve Kapı 6
- "Yapılamadı" ifadeleri ve karar 60 gerekçesi doğru (`sakarya-rapor.md` bölüm 6). Üç neden ve sayıları kaynaklarla aynı. Tek cümle aynen yer alıyor.
- Kapı 6 geçmiş sayılmamış (satır 3 ve 208).
- Bölge düzeyindeki ilk 10 iddiaları aralıkla birlikte verilmiş (bölüm 4 tabloları, kalma oranı).
- **Eksik (RED nedeni):**
  - Bölüm 5.5 "Hücre düzeyi ilk 10'un ilçe dağılımı": market ve spor salonunda ilk 10 hücre, diğer türlerde ilk 20 hücre için ilçe sayıları veriliyor, ama **sıra aralığı yok**.
  - Bölüm 1 (madde 4) ve 5.4: "ilk 10 hücrede 10/10 rakipsiz" iddiası hücre sıra aralığı olmadan yazılmış.
- **Kapı 6 kontrol listesi (bu görevle ilgili maddeler):**
  - pytest geçiyor: evet.
  - Sakarya maddesi (POI kapsam eksikliği raporlanmış; yaya testi "yapılamadı"; vekil ya da uydurma veri yok; etiketler; not ekranda, CSV'de ve KML'de; İstanbul sınaması geçerliymiş gibi gösterilmiyor; testi var; aktarım gerekçesi yazılı): kanıtlarla karşılanıyor.
  - Yasak ifade maddesi: karşılanıyor.
  - Kapıyı yalnızca kullanıcı geçirir.

## Düzeltilecekler (RED)
1. `reports/sakarya-rapor.md` bölüm 5.5: her satırın yanına hücre düzeyi sıra aralığını ve kısa sınırlılığı yazın (aralık yalnızca ağırlık belirsizliğini gösterir). Değerler `features/endeks_*sakarya*.parquet` `sira_p95` sütunundan alınmalı. Benim bağımsız ölçümüm, karşılaştırma için:
   - market ilk 10 hücrede en geniş üst uç 12 (2 hücrenin p95'i 10'u aşıyor);
   - spor salonu ilk 10 hücrede 10;
   - kafe/restoran ilk 20 hücrede 21;
   - ofis ilk 20 hücrede 20;
   - yazılım ofisi ilk 20 hücrede 21.
2. Aynı raporun bölüm 1 madde 4 ile bölüm 5.4'teki "ilk 10 hücre / ilk 10 bölge rakipsiz" iddialarının yanına ilgili sıra aralığını yazın ya da aralığın verildiği tabloya açık atıf yapın.

İsteğe bağlı (RED nedeni değil): ekran başlıklarındaki bulunma eki ses uyumu kuralıyla üretiliyor. Yönetici kararı 4'ün tam kapsamı buysa (bütün ekler kayıttan okunmalı), `sorgu.bulunma_eki` de kayda bağlanabilir.

## Geçici dosyalar (git dışı, `gecici/degerlendirme-sakarya-endeks/`)
`pytest_tam.txt`, `sha_simdi.txt`, `kolonlar.py`, `yeniden_hesap.py`, `yeniden_hesap_cikti.txt`, `sira_fark.py`, `ilk10_esit.py`, `ekran_denetim.py`, `ekran_denetim_cikti.txt`, `json_tara.py`, `hucre_ilk10.py`, `yedek/sorgu.py` (mutasyon yedeği; `app/sorgu.py` ile aynı).

## Kullanıcıya bakılacaklar
1. Tarayıcıda Sakarya ekranı: karar 59 notu ve daraltılmış kapsam cümlesi düzen içinde anlaşılır mı? Rakip sorusunda "Orta" ile "Az olsun"un aynı sonucu vermesi kafa karıştırıyor mu?
2. Sakarya'da en az 5 bölgenin uydu görünümü ve yerel bilgiyle çelişen bölge var mı (Kapı 6 göz kontrolü). Özellikle spor salonunda ilk 10'un 8. bölgesinin aralığı 4-72.
3. Ad taraması yalnızca İstanbul ad listeleriyle çalışıyor. Commit'ten önce Sakarya örnek metinlerinde işletme adı olmadığına bir göz atın.

Tur 1 sonucu: RED

## Tur 2 (2026-12-22)

Kapsam: Tur 1'deki iki düzeltme maddesi ve `reports/model-faz6-sakarya-endeks.md` bölüm 10. Ses uyumlu ek, yönetici kararıyla RED nedeni sayılmadı.

**Kod, veri ve testler değişmedi:**
- `git diff --stat` Tur 1 ile aynı: 10 dosya, +466/-50. İzlenmeyen dosya listesi de aynı; tek yeni dosya bu değerlendirme raporu.
- `app/sorgu.py`, Tur 1 mutasyon yedeğiyle (`gecici/degerlendirme-sakarya-endeks/yedek/sorgu.py`) `cmp` ile aynı.
- `find app tools tests config features models data/uygulama -newer <Tur 1 raporu>` boş döndü: Tur 1'den sonra bu klasörlerde hiçbir dosya değişmedi.
- Kısıt: Tur 1'de bütün `app/`, `tools/` ve `tests/` dosyalarının SHA listesini kaydetmemiştim. Yukarıdaki teyit bu yüzden diff istatistiğine, yedekle karşılaştırmaya ve değişiklik zamanına dayanıyor.

**1. Aralıklar parquet'ten yeniden okundu** (`gecici/degerlendirme-sakarya-endeks/tur2_aralik.py`; en küçük `sira_p5` ile en büyük `sira_p95`):
- market ilk 10: 1-12
- kafe/restoran ilk 20: 1-21
- ofis ilk 20: 1-20
- yazılım ofisi ilk 20: 1-21
- spor salonu ilk 10: 1-10

Hepsi bölüm 5.5 tablosu, bölüm 1 madde 4 ve bölüm 5.4 ile aynı. İlk 10 hücrede rakipsizlik market ve spor salonunda 10/10; bu da raporla aynı. Bölüm 5.5'e sınırlılık cümlesi eklenmiş.

**2. Aralıksız ya da yanlış sıralama iddiası taraması:** "ilk 10/20/100", "en yüksek" ve "sırada" ifadeleri tarandı.
- Bölüm 4 tabloları ve "Okuma" paragrafı, bölüm 5.4 ve bölüm 5.5 aralıklı.
- Bölüm 5.2'deki "ilk 100 hücre ortak" bir benzerlik ölçüsüdür, sıralama iddiası değildir.
- **Kalan bulgu:** bölüm 8 madde 7'nin son cümlesi (rapor satırı 233): "İlk 10'un tamamı rakipsiz hücre ya da bölgelerdir."
  - Bu cümlede aralık yok.
  - Spor salonunda **yanlış**. Bölge katmanından bağımsız olarak okudum: ilk 10 bölgenin 9'unda `rakip_degeri` 0, 8. bölgede 15. Raporun kendi tablosu da (bölüm 5.4) "9 / 10" diyor.
  - Bu cümle Tur 1'de de vardı ve ben gözden kaçırdım. Bu benim denetim eksiğim.

**3. Taramalar:**
- Yasak ifadeler ("doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli", "siyasi") `reports/sakarya-rapor.md` ve `reports/model-faz6-sakarya-endeks.md` içinde yok.
- `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)".

**Düzeltilecek (Tur 2 RED):**
1. `reports/sakarya-rapor.md` bölüm 8 madde 7'nin son cümlesi düzeltilmeli. Önerilen metin: "İlk 10 hücrenin tamamı rakipsizdir (sıra aralığı market 1-12, spor salonu 1-10); ilk 10 bölge marketde 10/10, spor salonunda 9/10 rakipsizdir (bölge aralıkları bölüm 4: market 1-10, spor salonu 1-72)."
   - Başka bir değişiklik gerekmiyor.
   - Not: bu, düzeltme turu sınırının (2 tur) sonudur; ilerleme yöneticinin ve kullanıcının kararıdır.

Tur 2 sonucu: RED

## Tur 3 (2026-12-22; kullanıcı izniyle, yalnızca "rakipsiz" cümle grubu için)

**Kod, veri ve testler değişmedi:**
- `git diff --stat` önceki turlarla aynı: 10 dosya, +466/-50.
- `git status` satır sayısı 29: Tur 1'deki 28 satır ve bu değerlendirme raporu.
- `app/sorgu.py`, Tur 1 yedeğiyle `cmp` ile aynı.
- `find app tools tests config features models data/uygulama -newer gecici/degerlendirme-sakarya-endeks/tur2_aralik.py` boş döndü.
- `data/uygulama/kullanim/` boş.

**Sayılar** (Tur 1 ve Tur 2'de parquet ve bölge katmanından bağımsız okunan değerlerle karşılaştırıldı):

| Yer | Rapordaki değer | Bağımsız okuma |
|---|---|---|
| Bölüm 8 madde 7, bölüm 5.4: aday hücrelerde kayıtlı rakip yok | market %89,9, spor salonu %96,5 | %89,86 / %96,49 |
| Bölüm 5.5: ilk 10 hücrede kayıtlı rakip yok | 10/10, 10/10 | 10/10, 10/10 |
| İlk 10 hücrenin sıra aralığı | market 1-12, spor salonu 1-10 | 1-12 / 1-10 |
| İlk 10 bölgede kayıtlı rakip yok | markette 10/10, spor salonunda 9/10 | 10/10; 9/10 (8. bölgede `rakip_degeri` 15) |
| İlk 10 bölgenin sıra aralığı | market 1-10, spor salonu 1-72 | 1-10 / 1-72 (bölüm 4) |

Hepsi bölüm 4, 5.4 ve 5.5 tablolarıyla tutarlı. Satır 233 artık doğru ve aralıklı; satır 184 ve `model-faz6-sakarya-endeks.md` satır 62 istenen anlamda.

**"Rakipsiz" taraması:**
- `reports/sakarya-rapor.md`, `reports/model-faz6-sakarya-endeks.md`, `app/` ve `reports/uygulama-ornekleri.md` içinde 0.
- Kalan tek yer: `reports/model-faz6-market-tek-sakarya.md` satır 8, "Rakipsiz görünen hücreler".

**Görüşüm (RED nedeni değil):** Bu satır, `tools/market_tek_sehir.py` aracının ürettiği teknik rapordadır. İfade şunlarla zaten sınırlanmış:
- "görünen" sözcüğü;
- aynı cümlede "kaynakta hiç market kaydı yok";
- hemen ardından "Bu, orada market olmadığı anlamına gelmez".

Aynı kalıp dondurulmuş `tools/market_tek.py` satır 380'de de var. Düzeltmek kod değişikliği ve yeniden üretim gerektirir; bu, kullanıcının bu tur için verdiği "yalnızca bu cümle grubu" izninin dışında kalır. Kapsam dışı bırakılabilir. İstenirse ayrı küçük bir görevde araç metni değiştirilip yalnızca rapor yeniden üretilir; parquet'ler değişmez.

**Taramalar:**
- Yasak ifadeler ("doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli", "siyasi") iki raporda yok.
- `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)".

Tur 3 sonucu: Tur 1 ve Tur 2'deki bütün düzeltme maddeleri karşılandı; açık RED maddesi kalmadı. Kapı 6 geçmiş sayılmaz; kapıyı yalnızca kullanıcı geçirir.

KABUL
