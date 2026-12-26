Karar: KABUL

Son karar Tur 2'nindir (2026-12-26; dosyanın sonunda). Aşağıdaki ilk bölüm Tur 1 kaydıdır; Tur 1 kararı RED idi.

# Değerlendirme: Sakarya market ve spor salonu sonuçlarının gizlenmesi (karar 64, 65) ve belgeler

Tarih: 2026-12-26. Tur 1. Denetlenen: commit edilmemiş bütün değişiklikler (HEAD ed1becb). Görev: `tasks/faz6-sakarya-market-gizleme.md` ("Ek (karar 65)" dahil). Kapı 6 geçmiş sayılmaz.

İşin büyük bölümü doğru: metinler aynen, gizli olmayan sonuçlar değişmemiş, testlerin tümü geçiyor. RED nedeni iki küçük bulgudur; ikisi de kısa düzeltmedir.

## Engelleyen bulgular

1. **`app/sorgu.py`, satır 412-415 (`_gizli_ise_reddet`; çağrılar 947 ve 1042): iş türü kodu büyük harfle verilince gizleme atlanıyor.**
   - Kanıt (`gecici/degerlendirme-gizleme/buyuk.py`, bu Mac): `sorgula("sakarya", "Market")`, `"MARKET"` ve `"Spor_salonu"` hata vermedi; üçünde de 3.281 bölgelik ekran verisi, ayrıntılı CSV ve KML üretildi.
   - Neden: kural küçük harfli kodla aranıyor, bulunmuyor; dosya sistemi harf ayırmadığı için katman yine açılıyor. Windows'ta da beklenir (sınanmadı).
   - Etki: ekrandan ulaşılamaz; uygulama kodu dosya adından (küçük harf) alıyor. Ama görev "gizli seçim için ekran verisi üretilmez, CSV ve KML de üretilemez" diyor. Uygulayıcı raporu bu durumu "sınanmadı" diye yazmış; sınanınca açık çıktı.
   - Şehir kodunda sorun yok: `"Sakarya"`, `"SAKARYA"`, `"./sakarya"`, `"sakarya/"` ve `"sakarya "` hata veriyor.
   - Düzeltme: `sorgula` ve `ekran_olustur` tanınan yazımla birebir aynı olmayan iş türü kodunu reddetsin (örneğin şehir kodundaki gibi yalnızca küçük harf ASCII, rakam ve `_`). Yeni katmanın kod değişmeden listeye girme özelliği korunsun. "Market", "MARKET", "Spor_salonu" için test eklensin; rapordaki "sınanmadı" cümlesi güncellensin.

2. **`reports/kapi6-bolgeler.md`, satır 70: "Hendek spor salonunda 1. sırada (aralık 1-2) görünür" artık yanlış.**
   - Karar 65'ten sonra Sakarya spor salonu sonucu gösterilmiyor. Cümle aynı dosyadaki "Karar 65" paragrafıyla ve ekranla çelişiyor.
   - Düzeltme: örneğin "Hendek, spor salonu 1. sırasıyla (aralık 1-2) listede kaldı; karar 65'ten sonra bu sonuç da uygulamada gösterilmiyor."

## Öneriler (engellemez)

1. `reports/sakarya-rapor.md`, satır 257: "İki şehirde ve beş iş türünde ... görünür bir not vardır" bugünkü ekranda Sakarya market ve spor salonu için geçerli değil. Altındaki karar 64 ve 65 paragrafları bunu düzeltiyor; "(Sakarya market ve spor salonu hariç; karar 64, 65)" eklenmesi iyi olur.
2. `reports/kapi6-bolgeler.md`, satır 27 ve 29: "uygulamadaki sağlamlık etiketi: ... Spor salonu: Zayıf" Sakarya ekranında artık görünmüyor. "Bakarken buna özellikle dikkat edin" cümlesi kontrol bittiği için eskidi.
3. `reports/kapi6-bolgeler.md`, kullanıcı kontrolü bölümü: "Yanıt bu listedeki 5 Sakarya bölgesi içindir" cümlesi kullanıcının sözü değil, ama "Yorum (kullanıcı ...)" başlığı altında duruyor. Yönetici notu olarak ayrılmalı.
4. `tasks/kapi-kontrol-listesi.md`, etki notu 1: "yeni ekranlar eklenir" yerine "eklendi".

## A) Kod

| Madde | Sonuç | Kanıt |
|---|---|---|
| İki metin harfi harfine | Uygun | Ekran metni karar 64 ve 65 kayıtlarıyla aynı; test bunu karar dosyasından okuyarak karşılaştırıyor |
| Sayı ve kural kodda yok | Uygun | `app/` içinde yalnızca kural dosyasının yolu, alan adları ve `gizle` sözcüğü var; 9/10 yalnızca `config/sonuc_gosterim.json` içinde |
| Gizlemeyi atlatan yol yok | **Uygun değil** | Bulgu 1. Diğer yollar kapalı: ilçe ve rakip süzgeci, `ekran_olustur`, şehir ve iş türü geçişleri, kullanım kaydı |
| Dosya yok, bozuk, eksik, yinelenen | Uygun | Hepsi `KuralHatasi`; hiçbir seçimde sonuç yok. `ek_cumle` tanınmayan davranış olarak reddediliyor |
| Boş `kurallar` listesi | Uygun | Artık hata; ilk hâldeki güvenli taraf çelişkisi kapanmış |
| Bir kuralın silinmesi | Uygun | Uygulama bunu kendisi fark etmez (kalan kural geçerli sayılır), testler yakalar. Özel kopyada market kuralı silinince 8, spor salonu kuralı silinince 7 test kaldı |
| Gizleme denetiminin kaldırılması | Uygun | Özel kopyada `sorgula` çağrısı kaldırılınca 40, `ekran_olustur` çağrısı kaldırılınca 10 test kaldı |
| `ek_cumle` kalıntısı | Yok | `app/`, `config/`, `tests/` taraması; kalan eşleşmeler başka adlar (`tek_cumle`) |

**Var olan testler.** Farkta silinen `assert` satırı yok. HEAD'deki 1.296 test adının hepsi duruyor (HEAD kopyasında git dışı veri olmadığı için 7 spor salonu parametresi toplanmıyor; bu yüzden 1.303 değil). `tests/test_csv_excel.py` yine 2 şehir x 5 iş türünü denetliyor; tek değişiklik `gizlemeyi_kapat()` çağrısı. Bu yardımcı yalnızca `tests/` içinde.

**Değişmezlik.** HEAD kopyası ile bugünkü kod aynı veriyle çalıştırıldı (`gecici/degerlendirme-gizleme/anlik.py`).
- Gizli olmayan 8 seçim x 3 rakip seçeneği (24) ve ilçe süzgeçli 7 seçim: 31/31 aynı. Karşılaştırılan: ekran verisinin tamamı, bütün kartlar, sade CSV, ayrıntılı CSV, KML.
- İlçe süzgeçli seçimler: İstanbul market (Esenyurt ve Pendik, az rakip), spor salonu (Zeytinburnu), ofis (Şişli); Sakarya kafe/restoran (Hendek), ofis (Akyazı ve Arifiye), yazılım ofisi (Serdivan, orta), kafe/restoran (Karasu, az rakip).
- Gizli 8 deneme (ikisi ilçe süzgeçli) reddedildi.
- `data/uygulama/`, `models/`, `features/`: izlenen dosyalarda git farkı yok. 121 dosyanın SHA-256 değerleri denetimin başında ve sonunda aynı. Git dışı dosyaların uygulayıcıdan önceki hâlini kendim görmedim.

**Testler.** `tests/` altındaki 56 dosya ve `tools/test_huff.py`, dosya başına ayrı süreç: toplanan 1.368, geçen 1.368, kalan 0, atlanan 0 (yaklaşık 8 dakika). 1.368 = 1.303 + 65. `tests/test_csv_excel.py`: 13 geçti; karar 63 işi bozulmamış.

## B) Belgeler

| Madde | Sonuç | Kanıt |
|---|---|---|
| Sınama sayıları | Uygun | Kaynak raporla aynı: 63 bölge; 7, 6, 2, 48; market 9/10; spor salonu 4/10 |
| Yeni Sakarya listesi | Uygun | Kuralı katmanlardan kendim uyguladım: kafe/restoran 1 (1-1), spor salonu 1 (1-2), kafe/restoran 2 (2-2), yazılım ofisi 2 (2-3), spor salonu 2 (1-2). İlçe, koordinat ve 3.281 bölge sayısı aynı. İstanbul listesi de aynı |
| Akyazı başka ilk 10'da yok | Doğru | Kafe/restoran 382 (350-406), ofis 207 (203-210), yazılım ofisi 263 (257-269), spor salonu 36 (27-45) |
| İlk 10 aralıkları | Doğru | Market 1-10, spor salonu 1-72 |
| Kullanıcının sözleri | Uygun | 10 hücre verilen sözlerle birebir aynı; yorum ayrı yazılmış |
| İnsan ve yapay zekâ kontrolü ayrımı | Uygun | Kullanıcının kontrolü "insan kontrolü", önceki bakışlar "Claude'un vekil kontrolü" ya da "yapay zekâ kontrolü" diye yazılı |
| Karar 64'ün eski spor salonu maddesi | Uygun | "2026-12-26'da karar 65 ile değişti, uygulanmıyor" yazılı; karar 65 yerine geçtiğini söylüyor |
| Kapı 6 etki notları | Doğru | 8 seçim kaldı; listedeki Sakarya 1 (Hendek) ve 3 (Arifiye) artık görünmez; 3 bölge görülebilir |
| Belgelerin ekranla tutarlılığı | **Uygun değil** | Bulgu 2; ayrıca öneri 1 ve 2 |
| Ölçüt dosyası | Uygun | e354788'deki metin aynen duruyor, yalnızca sona ek yapılmış |
| Yasak ifade, ciro, siyasi veri | Yok | Bölge listesindeki "satış tahmini değildir" bir sınırlılık cümlesidir. Sıraların yanında aralık var. Kapı 6 geçmiş gösterilmemiş |

**ATTRIBUTION.md'deki numarasız başlık: doğru.** Test yalnızca numaralı başlıkları ekrandaki kaynak satırıyla karşılaştırır ve tam 4 kaynak bekler. Sentinel-2 uygulamada kullanılmadığı için ekranda sayılmamalıdır. Dört kaynağın denetimi aynen çalışıyor; başlık da nedenini açıkça yazıyor.

**KUNYE.md:** yazılan 7 sahne adının hepsi `gecici/sanayi-sinama/` kayıtlarında bulundu.

## C) Commit güvenliği

- İşletme adı taraması (çalışma ağacı): TEMİZ, 474 tekil ad. Windows yolu Mac'te çalışmadığı için `.venv/bin/python` kullanıldı.
- İzlenmeyen 6 dosya kural, test, görev ve rapor dosyasıdır; git dışı kalması gereken dosya yok. Bu rapor da eklenince 7 olur.
- `data/uygulama/kullanim/` boş. `data/firma/` açılmadı.

## Yapılamayan kontroller

- Tarayıcıdaki görünüm ve gerçek Excel'de açılış; denetim başsız test aracıyla yapıldı.
- Windows'ta çalıştırma.
- Uydu görüntülerine yeniden bakılmadı; 9/10 ve 4/10 yalnızca kaynak rapordan okundu.
- Sentinel-2 lisans bağlantısı internetten açılmadı.
- `--aralik origin/main..HEAD` taraması yapılmadı; push öncesi adımdır.

Geçici dosyalar (git dışı): `gecici/degerlendirme-gizleme/` (betikler, `head/` ve `mut/` kopyaları, `log/`, SHA listeleri, `.pkl` ve deneme `kural_*.json` dosyaları). Hiçbiri silinmedi.

## Kullanıcıya bakılacaklar

1. Tarayıcıda Sakarya + Market ve Sakarya + Spor salonu seçin: yalnızca kısa açıklama görünmeli; İstanbul'a geçince sonuç geri gelmeli.
2. "Yerel bilgimle çelişen bölge yok" yanıtınız listedeki 5 Sakarya bölgesi için miydi? Belgede böyle yazıldı.
3. Ayrıntılı CSV'yi Excel'de açın: sütunlar ayrı, sayılar virgüllü görünmeli.

---

# Tur 2 (2026-12-26)

**Karar (Tur 2): KABUL.** Tur 1'deki iki engelleyen bulgu kapandı. Yeni engelleyen bulgu yok. Kapı 6 geçmiş sayılmaz.

Denetlenen kod ve testler, Tur 2 başındaki SHA-256 listesiyle aynı (130/130 dosya; `gecici/degerlendirme-gizleme/kod_sha_t2.txt`). Denetim bir kez yarıda kaldı; testler, yazım denemesi, değişmezlik ve ad taraması sonradan baştan çalıştırıldı.

## Tur 1 bulguları

| Bulgu | Sonuç | Kanıt |
|---|---|---|
| 1. Büyük harfli iş türü kodu gizlemeyi atlatıyordu | Kapandı | `_gizli_ise_reddet` şehir ve iş türü kodunun biçimini kuraldan ve veriden önce denetliyor. 86 deneme, hem `sorgula` hem `ekran_olustur`: hiçbiri sonuç vermedi |
| 2. "Hendek ... görünür" cümlesi | Kapandı | `reports/kapi6-bolgeler.md`: sonucun karar 65'ten sonra gösterilmediği yazılı |

**Denenen yazımlar:** büyük ve karışık harf, Türkçe İ, birleşen nokta, Kelvin işareti, uzun s, Kiril ve tam genişlikte harfler, görünmez boşluk, boşluk, sekme, satır sonu, boş karakter, "..", iki yönlü yol ayırıcı, sondaki nokta, "MARKET~1", boş değer ve yazı olmayan türler. 83'ü girdi hatası verdi. Biçimi geçerli ama var olmayan iki kod (`market_`, `_market`) için katman bulunamadı. Doğru yazılmış kod gizleme metnini verdi.

**Açık bırakılan nokta: `katman_yukle` ham katmanı okuyor.** Engel değil. Üretim kodunda iki çağrısı var:
- `sorgula` içinde, gizleme denetiminden sonra.
- `app/uygulama.py` içinde, yalnızca ilçe listesi ve rakip sorusunun gösterilip gösterilmeyeceği için; katmanın kendisi kullanılmıyor.

CSV ve KML işlevleri yalnızca `sorgula` çıktısıyla çağrılıyor. Ham katmandan ekrana ya da dosyaya giden yol bulmadım.

## Testler

- **Tam takım (son kod, baştan):** `tests/` altındaki 56 dosya ve `tools/test_huff.py`. Toplanan 1.412, geçen 1.412, kalan 0, atlanan 0 (439 saniye; `log3/`). 1.412 = 1.303 + 109.
- **Yarıda kalan önceki çalışma (`log2/`) kanıt sayılmadı.** Orada 55 dosya bitmişti ve 3 test ekran denemesi zaman aşımıyla kalmıştı (90 ve 120 saniye sınırı; dosyaların kendi süresi 64 ve 80 saniye). Bilgisayarın uykuya geçmesiyle uyumlu, ama nedeni kanıtlamadım. Aynı kodla yeni çalışmada üçü de geçti.
- **Gevşetme yok:** Tur 1'deki 1.368 test adının hepsi duruyor; yeni 44 testin tümü `tests/test_sakarya_gizleme.py` içinde. Var olan test dosyaları Tur 1'den beri değişmedi; silinen `assert` yok.
- **Yeni testler gerçekten yakalıyor:** özel kopyada biçim denetimi kaldırılınca 40, tam eşleşme gevşetilince 3 test kaldı.
- **Yeni katman:** kod değişmeden listeye giriyor ve sorgulanıyor; testi var.

## Değişmezlik

- Gizli olmayan 8 seçim x 3 rakip seçeneği ve ilçe süzgeçli 7 seçim HEAD ile aynı (31/31). Gizli 8 deneme reddedildi.
- `data/uygulama/`, `models/`, `features/`: 121 dosyanın SHA-256 değerleri Tur 1 başındakiyle aynı.

## Belgeler

- `reports/kapi6-bolgeler.md`: etiket paragrafına eklenen parantez eski hâli anlattığını söylüyor. Yönetici notu kullanıcının sözünden ayrıldı.
- `reports/sakarya-rapor.md`: "Uygulamada ne yapıldı" cümlesinde Sakarya market ve spor salonu hariç tutulmuş.
- `tasks/kapi-kontrol-listesi.md`: "eklendi" olarak düzeltilmiş.
- `tasks/faz6-sakarya-market-gizleme.md`, "Düzeltme 1": bulguyu ve yapılan işi doğru anlatıyor. Uygulayıcı raporundaki "sınanmadı" cümlesi güncellenmiş.

## Commit güvenliği

- İşletme adı taraması (çalışma ağacı): TEMİZ. `data/uygulama/kullanim/` boş. Hazırlanmış (staged) değişiklik yok.
- Deneme kopyalarım (`mut/`, `mut2/`) yalnızca git dışı `gecici/` altında; çalışma ağacına karışmadı.

## Öneriler (engellemez)

1. `app/sorgu.py`, `tools/sehir.py` içindeki `_AD` adlı iç kuralı kullanıyor. Kural bir gün yalnızca şehir için değişirse iş türü denetimi de değişir; ortak ve açık adlı bir işlev daha sağlam olur.
2. Büyük harfli adla eklenen bir katman listede görünür ama sorgulanamaz. Böyle bir katman şu an yok.

## Yapılamayan kontroller

- Tarayıcı görünümü, gerçek Excel ve Windows'ta çalıştırma.
- Uydu görüntülerine yeniden bakılmadı; Sentinel-2 lisans bağlantısı açılmadı.
- Yönetici notundaki "soru, listede baktığı Sakarya bölgeleri için sorulmuştu" ifadesini doğrulayamadım; sorunun kendisini görmedim.
- `--aralik origin/main..HEAD` taraması push öncesine kaldı.

Ek geçici dosyalar (git dışı, `gecici/degerlendirme-gizleme/`): `log2/`, `log3/`, `mut2/`, `yazim.py`, `tur2.md`, `kod_sha_t2.txt`, `simdi_t1.json`, `t_t2.txt`.

## Kullanıcıya bakılacaklar (güncel liste)

1. Tarayıcıda Sakarya + Market ve Sakarya + Spor salonu seçin: yalnızca kısa açıklama görünmeli; İstanbul'a geçince sonuç geri gelmeli.
2. Ayrıntılı CSV'yi Excel'de açın: sütunlar ayrı, sayılar virgüllü görünmeli.
3. "Yerel bilgimle çelişen bölge yok" yanıtınız belgede yalnızca listedeki Sakarya bölgeleri için sayılıyor. Yanlışsa söyleyin.
