# Model-ajani raporu: Faz 6.4 B ve C (Sakarya endeksleri, bölge katmanı, uygulama)

Tarih: 2026-12-22. Görev: `tasks/faz6-sakarya-endeks.md` (B ve C). Kullanıcıya dönük sonuç raporu: `reports/sakarya-rapor.md`. Bu rapor yalnızca ne değiştiğini, teknik kararları, testlerin neyi kapsayıp kapsamadığını ve açık konuları yazar. Ciro tahmini yoktur; başarı hükmü verilmez (karar değerlendiricinin ve kullanıcınındır). Commit yapılmadı.

## 1. Üretilen çıktılar

Git'e girecek (kimliksiz; hücre/bölge kimliği, koordinat ve işletme adı yok):
- `models/endeks_ozet_sakarya.json` (kafe/restoran, ofis, yazılım ofisi), `models/endeks_ozet_market_tek_sakarya.json`, `models/endeks_ozet_spor_salonu_sakarya.json`, `models/bolge_ozet_sakarya.json`, `models/betimleme_sakarya.json` (betimleme ölçüleri), `models/poi_kapsam_sakarya.json` (6.3 kapsam aracının çıktısı; yalnızca sayı), `models/spor_salonu_sayim_sakarya.json`.
- `reports/model-faz6-market-tek-sakarya.md`, `reports/endeks_hist_market_tek_sakarya.png`, `reports/endeks_hist_sakarya_{kafe_restoran,ticari_ofis,yazilim_ofisi,spor_salonu}.png`, `reports/sakarya-rapor.md`, `reports/uygulama-ornekleri.md` (Örnek 5 ve 6 eklendi).
- Testler: `tests/test_sakarya_uygulama.py` (48), `tests/test_market_tek_karsilastirmasiz.py` (10); `tests/test_sorgu.py` içinde iki düzenleme (aşağıda).

Git dışı: `features/*sakarya*.parquet`, `data/uygulama/sakarya/` (5 iş türü: bölge katmanı, deneme matrisi, üst veri). Her iş türü: 5.104 bölge, 3.281 sıralanan, 1.823 sıralanamayan; bölge aracının "sağlama tuttu" çıktısı True. Aday hücre 22.849.

Geçici dosyalar (git dışı, `gecici/sakarya-endeks/`): `calistir_b.py` (araç sarmalayıcı), `sha.sh`, `b_sha_once.txt`, `b_sha_sonra.txt`, `betimleme.py`, `betimleme_cikti.txt`, `kontrol_sira.py`, `rapor_uret.py`, `ornek_uret.py`, `ornek_cikti.txt`, `rakip_tol.py`, `ekran_bak.py`, `duzelt_test*.py`, `pytest_tam_b.txt`, `yedek/` (market_tek çıktılarının yenilenmeden önceki kopyaları), `kapsam/`, ve A bölümünden kalan dosyalar.

Not: `market_tek --sehir sakarya` çıktıları (özet JSON ve rapor), araçtaki iki küçük metin düzeltmesinden sonra bu aracın kendi çıktısı olarak `--yeniden` ile bir kez yenilendi; parquet dosyalarının SHA-256 değerleri aynı kaldı, özet JSON'da yalnızca yeni `meta.sehir_adi` alanı eklendi. Başka hiçbir çıktının üzerine yazılmadı; betimleme ve rapor üreticileri yalnızca kendi çıktılarını `--yeniden` ile yeniler.

## 2. Kod değişiklikleri (tracked)

- `tools/sehir.py`: `uygulama_kaydi(sehir, ...)`. Şehir başına açık kayıt (`config/sehirler.json` → `uygulama`): `yaya_testi` "yapildi" ya da "yapilamadi"; "yapilamadı" için gerekçe, aktarım gerekçesi, görünür not, tek cümle, referans şehir, POI kapsam dosyası ve kaynak listesi zorunludur. Kayıt yoksa ya da eksikse `SehirHatasi` (sessiz varsayılan yok).
- `config/sehirler.json`: İstanbul `yaya_testi: yapildi` (sonuç dosyası yolu açık, kaynaklarda İBB); Sakarya `yapilamadi` (karar 59 notu ve karar 60 cümlesi karar dosyasından aynen; spor salonu kalite kontrolü dosyası açıkça `models/kalite_kontrol_spor_salonu_istanbul.json`; kaynaklarda İBB yok; ulaşım etiketi "toplu taşıma durakları (otobüs, tren)" ki Sakarya metninde "metro" geçmesin).
- `tools/market_tek.py`: `--karsilastirma-yok` (eski üç biçim, yerleşim ve biçim inceleme girdileri atlanır; bayrak verilmeden eksik dosya sessizce atlanmaz, `girdi_denetle` durur), `--kimliksiz`, şehir parametreli rakip notu (`rakip_notu`), karşılaştırmasız kipte varsayılan rapor `reports/model-faz6-market-tek-<şehir>.md` (İstanbul'un raporu yoluna yazılmaz), özet JSON'a açık "karşılaştırma yapılmadı" kaydı ve gerekçe. İstanbul kipi dondurulmuş `RAKIP_NOTU` sabitini kullanır; İstanbul çıktısı aynıdır. `kaydet` ve `dogrula` değişmedi.
- `tools/endeks_calistir.py`: `--kimliksiz` (özet dosyasından h3/lat/lng çıkarılır).
- `tools/bolge_birlestir.py`: etken adı şehir kaydından geçersiz kılınabilir (`etken_adi`, `en_etkili_uc`, `birlestir`), şehir sınırlılık notu (`sinirlilik_notu_sehir`: yaya testi yapıldıysa karar 51, yapılamadıysa şehrin görünür notu), rakip notunda şehir adı kayıttan (önceden sabit "İstanbul").
- `app/sorgu.py`, `app/uygulama.py`: Sakarya dalı (kalite etiketi, notlar, kaynak/atıf satırları şehre göre, kapsam eksikliği satırları kapsam dosyasından, `ucmadde_denetle` Sakarya kuralları, CSV/KML notları, Ayrıntılar bölümü). Ek olarak rakip süzgeci cümlesi: yüzdelik eşiği 0 ise "çok" denmez ve "Orta düzeyde olabilir" ile "Az olsun"un aynı sonucu verdiği yazılır (İstanbul'da eşik 0 değildir; İstanbul metni testle değişmediği gösterildi).

## 3. Teknik kararlar

1. **Karşılaştırma atlama açık bayrakla** (yönetici kararı B1): sessiz atlama yok; özet ve rapor "yapılmadı" ve gerekçeyi taşır.
2. **Rakip notu şehir parametreli, İstanbul metni birebir** (B2): gerçek veriyle `rakip_notu("istanbul") == RAKIP_NOTU` testi (veri yoksa atlanır).
3. **`models/profiller_v2/spor_salonu.json` `ozellik_dosyasi` üst verisi** (B3) değiştirilmedi; alan İstanbul dosyasına işaret eder ama kod tarafından okunmaz (yalnızca üst veri). Raporlarda böyle yazıldı.
4. **Yapılandırma dosyası yoksa eski yol:** yalnızca uydurma test köklerinde (`config/sehirler.json` yok) `sorgu.sehir_kaydi` None döner ve etiket eski dosya adı kuralıyla okunur; gerçek kökte yapılandırma varken şehir kaydı zorunludur (eksikse `KaliteHatasi`, ekranda düz hata).
5. **Kenar etkisi sayısı** (B6): 827 (nüfusu sıfırdan büyük aday hücreler) ve 830 (`aday_f5` tanımı) iki tanımıyla `reports/sakarya-rapor.md` bölüm 8'de yazıldı.
6. **İstanbul karar 48 metni** Sakarya çıktısına girmez; karar 59/60 ifadesi kullanıldı.
7. **Ağırlıklar ve parametreler değişmedi**; İstanbul profillerinin Sakarya'da kullanıldığı ve kalibre edilmediği raporda yazılıdır. Profil onay durumları dosyada yazıldığı gibi aktarıldı (market ve spor salonu "onaylı", üç profil "geçici onay"); bu işte kesinleştirilmedi.
8. **Betimleme** (bölüm 5 of `reports/sakarya-rapor.md`) doğrulama olarak sunulmadı; nüfusla Spearman, iş türleri arası benzerlik, sıra aralığı genişlikleri, ilk 10 ilçe dağılımı, ilçe başına sıralanan bölge, rakip = 0 payları `models/betimleme_sakarya.json` içindedir. Bölge ilk-10 kalma oranı, aracın kendi `sirala` işleviyle deneme matrisinden hesaplandı.

## 4. Kontroller

| Kontrol | Sonuç |
|---|---|
| Tam `pytest -q` | 1230 geçti (önceki taban 1172; 58 yeni test), 1 uyarı (var olan, ilgisiz) |
| `tools/ad_taramasi.py` | TEMİZ (bulgu yok) |
| `ileriye_kayit --sehir istanbul --dogrula` | DOĞRULAMA: TAMAM |
| `market_tek --sehir istanbul --dogrula` | DOĞRULAMA: TAMAM; ek olarak "UYARI: kod kayıttan sonra değişmiş (tools/market_tek.py)" (aşağıda açık konu 1) |
| İstanbul SHA-256 listesi (`data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*`) | 76 dosya, başlangıç ve bitiş listesi birebir aynı |
| `data/uygulama/kullanim/` | boş (testler gerçek kayda yazmaz; ayrıca test: oturum sonu denetimi ve Sakarya kullanım kaydı testi) |
| Yasak ifade kökleri (görev kuralındaki beş ifade) | yeni Sakarya raporlarında, özet JSON'larında ve ekran/CSV/KML testlerinde yok |

## 5. Başsız testlerin kapsadığı ve kapsamadığı

Kapsar (Sakarya katmanı varsa; yoksa atlanır): beş iş türünün etiketi (dört "Henüz sınanmadı", spor salonu "Zayıf" ve İstanbul örneği notu, kontrol dosyası kayıtta açık); karar 59 notunun ekranda (kapalı bölümler dışında), sade CSV'de, ayrıntılı CSV'de ve KML'de aynen bulunması; karar 60 cümlesinin ve karar 51 metninin yalnızca Ayrıntılar'da, doğru başlık altında bulunması; kayıt dosyasındaki metinlerin `tasks/kararlar-faz5.md` ile aynılığı; Sakarya görünen metin, CSV ve KML'sinde "raylı sistem", "metro", "Marmaray", "istasyon", "gerçek yaya yoğunluğu" ve İstanbul Spearman değerlerinin bulunmaması; kaynak satırının şehre göre farkı (İBB yalnızca İstanbul) ve `ATTRIBUTION.md` ile uyumu; jargon, yasak ifade, "üç madde", 3 tık; ilk 3, 10 ve 20 bölgenin bölge aracıyla birebir aynılığı; şehir kaydı eksikse açık hata; POI eksikliği sayılarının dosyadan okunması; "Nerede?" listesi ve şehre bağlı ilçe listesi; kullanım kaydının gerçek klasöre yazılmaması; eşik 0 rakip süzgeci metni; İstanbul ekranının, metinlerinin ve etiketlerinin değişmediği; `market_tek` karşılaştırmasız kip (eski dosyalar olmadan çalışır, kimliksiz çıktı, İstanbul rapor yoluna yazmaz, çarpışmada ezmez).

Kapsamaz: görsel düzen ve renkler (yalnızca kutu türü), harita karoları ve harita çizimi, tarayıcıya özgü davranış, indirilen dosyanın Excel'de açılışı, gerçek kullanıcının metni anlayıp anlamadığı, KML'nin Google Earth'te açılışı. Bunlar için kullanıcı tarayıcı kontrolü gerekir.

## 6. Açık konular (karar yöneticide / kullanıcıda)

1. **`tools/market_tek.py` kod SHA'sı değişti.** İstanbul ikinci kaydı (`models/ileriye_kayit_market_tek_istanbul.json`) kodun SHA-256 değerini saklar; `--dogrula` TAMAM kalır ama "kod kayıttan sonra değişmiş" uyarısı verir. İstanbul çıktıları ve arşiv aynı (SHA listesi aynı), ancak karar 51'deki "kod dondurulmuş" ifadesiyle gerilim vardır. Seçenekler: (a) uyarıyı değerlendirici/kullanıcı kabul eder, (b) değişiklik ayrı araca taşınır ve `market_tek.py` eski haline getirilir (bu görevde yapılmadı).
2. **Rakip süzgeci Sakarya'da iki seçenek yerine bir.** Market ve spor salonunda yüzdelik eşikleri 0'dır; "Orta düzeyde olabilir" ve "Az olsun" aynı bölgeleri eler (market 328, spor salonu 116 bölge). Ekran bunu açık yazar; ancak seçeneklerin Sakarya'da anlamlı olmadığı, kullanıcı kararı gerektirir (eşik tanımı bu görevde değiştirilmedi).
3. **"Gösterilen bölgelerin verisi tam" cümlesi** Sakarya'da ilçe kapsamının tanım gereği tam olmasından gelir; kayıtlı mekân eksikliğiyle çelişir gibi okunabilir. Karar 59 notu eksikliği ayrıca yazıyor; yine de cümlenin Sakarya için değiştirilmesi bir karardır.
4. **Rakip notunda "'da" eki sabit** (`bolge_birlestir.rakip_notu_metni`): İstanbul ve Sakarya için doğru; ünlü uyumuna aykırı bir şehir adı eklenirse yanlış olur. Ekranın başlığı `bulunma_eki` kullanıyor.
5. **Sıfır oranları ve ablasyon:** Sakarya'da ulaşım, ofis ve yazılım bileşenleri %91-99 sıfırdır; bu bileşenler çıkarılınca sıralama neredeyse değişmez. Sıralama büyük ölçüde nüfus ve (market, spor salonunda) veri kaynağında kayıtlı rakip olmaması tarafından belirlenir; bu, çevrede rakip olmadığını göstermez.
6. **Bölge ilçesi:** 215 bölge birden çok ilçeye uzanır; ekranda "(X sınırında)" biçiminde gösterilir.
7. **Yeni dosyaların git'e girmesi** kullanıcı kararıdır (commit yapılmadı); `models/*sakarya*.json` ve PNG'ler tracked dizinlerdedir, hiçbirinde ad ya da kimlik yok (ad taraması temiz).
8. Kapı 6 geçmiş sayılmadı; "yapılamadı" gerekçesi `reports/sakarya-rapor.md` bölüm 6'dadır.

## 9. Düzeltme turu (yönetici kararları: `tasks/faz6-sakarya-endeks.md`, "B/C sonrası yönetici kararları")

Bu bölüm, yukarıdaki bölümlerin bazı ifadelerini geçersiz kılar: `tools/market_tek.py` artık değiştirilmemiştir (bölüm 2 ve 6'daki market_tek değişikliği ve açık konu 1 kapandı); karşılaştırmasız mod `tools/market_tek_sehir.py` içindedir.

1. **Dondurulmuş kod.** `tools/market_tek.py` `git checkout HEAD -- tools/market_tek.py` ile HEAD sürümüne döndü (`git status` bu dosya için temiz). Karşılaştırmasız şehir modu yeni `tools/market_tek_sehir.py` aracına taşındı: market_tek'in hesap parçalarını içe aktarır (rakip kümesi, özellik, Huff çekimi, rakip=0 ayrıştırma, ilk tablo, yardımcılar), kayıtlı S2 karşılaştırması olmayan bellek S2 sağlamasını kendi içinde taşır, rapor ve özet yazımı onundur. `--karsilastirma-yok` bayrağı açık verilmelidir; verilmezse araç çıkış kodu 2 ile durur (eksik dosya yüzünden sessiz atlama yok). `market_tek.py` içindeki karşılaştırmalı akış, eksik karşılaştırma dosyasında yine `FileNotFoundError` verir (testle).
   - Sakarya çıktıları yeni araçla yeniden üretildi (`--yeniden`; yalnızca bu aracın kendi çıktıları). Eski çıktıların kopyası `gecici/sakarya-endeks/yedek2/`.
   - Fark: `features/endeks_market_tek_sakarya.parquet` ve `features/market_tek_ozellik_sakarya.parquet` SHA-256 değerleri öncekiyle birebir aynı; özet JSON'da hiçbir alan farkı yok; rapor ve histogram dosyaları bayt düzeyinde aynı.
   - `market_tek --sehir istanbul --dogrula`: UYARI yok, DOĞRULAMA: TAMAM.
   - `tests/test_market_tek_karsilastirmasiz.py` yeni araca göre uyarlandı (ek testler: bayrak olmadan durma, `market_tek.py` içinde karşılaştırmasız mod kodu olmadığı, rapor yolu).
2. **Rakip eşikleri 0:** seçenekler aynı kaldı; ekrandaki açık not yeterli sayıldı (yönetici kararı, kod değişmedi).
3. **"Verisi tam" cümlesi, yalnızca Sakarya.** Ekran (kapsam kutusu): "Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın)." İlçe seçiliyse "Seçilen yerde ...". Özet CSV: "Dosyadaki bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (dosyadaki sınırlılık notuna bakın)." **Önerilen metinden tek sapma:** "yukarıdaki nota" yerine "aşağıdaki nota"; çünkü karar 59 notu ekranda sonuçların altındadır (kalite kutusu üstte ama kapsam cümlesinin atıf yaptığı not altta). Kısmi kapsamlı ilçe uyarıları değişmedi. Koşul, şehir kaydındaki "yaya testi yapılamadı + POI kapsam dosyası" durumudur (kodda şehir adı yok). İstanbul metinleri ("Gösterilen bölgelerin verisi tam.", "Seçilen yerin verisi tam.", "Dosyadaki bölgelerin verisi tam.") testle değişmediği gösterildi; yasak kökler yok. `reports/uygulama-ornekleri.md` Sakarya örnekleri ve `reports/sakarya-rapor.md` bölüm 8 güncellendi.
4. **Sabit "'da" eki kaldırıldı.** `config/sehirler.json` her şehirde `bulunma_eki` taşır (İstanbul ve Sakarya "'da"); `tools/sehir.bulunma_eki(sehir)` kayıttan okur, kayıt eksikse ya da değer 'da/'de/'ta/'te dışındaysa `SehirHatasi` verir. `bolge_birlestir.rakip_notu_metni(s, ad, bulunma_eki)` eki parametre olarak alır; hem bölge aracı hem `market_tek_sehir` kayıttan okur. İstanbul metni birebir aynı (testle: gerçek veride `rakip_notu("istanbul") == market_tek.RAKIP_NOTU`, ve "İstanbul'da BİM ..." biçimi). Not: uygulama başlıklarındaki ek (`sorgu.bulunma_eki`) ünlü uyumu kuralıyla üretilmeye devam eder; bu görevde değiştirilmedi.
5. **Kontroller (düzeltme turu sonrası):**

| Kontrol | Sonuç |
|---|---|
| Tam `pytest -q` | 1239 geçti, 1 eski uyarı |
| `tools/ad_taramasi.py` | TEMİZ (bulgu yok) |
| `ileriye_kayit --sehir istanbul --dogrula` | TAMAM |
| `market_tek --sehir istanbul --dogrula` | TAMAM, UYARI yok |
| İstanbul SHA-256 listesi (76 dosya) | başlangıç listesiyle birebir aynı |
| `data/uygulama/kullanim/` | boş |
| `models/*sakarya*.json` içinde h3, lat, lng anahtarı ya da bölge kimliği | yok (7 dosya taranıp 0 bulundu) |
| `tools/market_tek.py` git durumu | HEAD ile aynı (değişiklik yok) |

Geçici dosyalar (ek): `gecici/sakarya-endeks/market_tek_degisik_yedek.py` (geri alınan sürümün kopyası), `market_tek_sehir_baslik.py`, `rapor_parca.py`, `yedek2/`, `pytest_tam_c.txt`.

## 10. Düzeltme turu 2 (değerlendirici Tur 1 RED: `reports/degerlendirme-faz6-sakarya-endeks.md`)

Yalnızca `reports/sakarya-rapor.md` değişti (kod, veri ve testler değişmedi; rapor üreticisi `gecici/sakarya-endeks/rapor_uret.py` ile yeniden yazıldı).
- **Bölüm 5.5:** hücre düzeyi ilk 10 (market, spor salonu) ve ilk 20 (kafe/restoran, ofis, yazılım ofisi) için ilçe dağılımının yanına sıra aralığı ve sınırlılık yazıldı. Aralıklar `features/endeks_*sakarya*.parquet` içindeki `sira_p5` (en küçük) ve `sira_p95` (en büyük) sütunlarından betikle okundu: market 1-12, kafe/restoran 1-21, ofis 1-20, yazılım ofisi 1-21, spor salonu 1-10 (değerlendiricinin ölçtüğü üst uçlarla aynı).
- **Bölüm 1 madde 4 ve bölüm 5.4:** "ilk 10 hücrede rakip kaydı yok" iddialarının yanına hücre aralığı (market 1-12, spor salonu 1-10) ve bölüm 5.5'e atıf eklendi; "ilk 10 bölgede" sütunu için bölüm 4'teki bölge aralıklarına (market 1-10, spor salonu 1-72) açık atıf eklendi.
- Ekran başlıklarındaki ses uyumlu bulunma eki yönetici kararıyla olduğu gibi bırakıldı.
- Kontroller: yasak ifade taraması (rapor) temiz, `tools/ad_taramasi.py` TEMİZ.
