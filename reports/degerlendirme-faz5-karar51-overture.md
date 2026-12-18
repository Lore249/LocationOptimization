Karar: RED

Paket A (karar 51 metni, ajan tanımları): **RED**. Paket B (Overture Aralık arşivi): **KABUL**.
Tek satırlık karar alanı iki paketi kapsadığı için RED yazıldı; B paketi tek başına KABUL'dür.

Değerlendirici: degerlendirici (bağımsız), 2026-12-18. Taban commit: 3373d27 (çalışma ağacı commit edilmemiş).
Hiçbir proje dosyası düzeltilmedi; yazılan tek proje dosyası bu rapordur. Geçici dosyalar "Geçici dosyalar" bölümünde listelidir.

## Bitti / kalan kontroller

| Kontrol | Durum |
|---|---|
| A: metin birebirliği, sayı/hücre değişmezliği, EK blokları, dondurulan araçlar, ajan tanımları, eski EK açık noktası | Bitti |
| B: SHA-256, boyut, önceki 8 dosya, places kayıt sayısı, sınır kutusu, siyasi süzgeç, yasaklar, künye, sürüm adı, `-I` riski | Bitti (sürüm listesine ağdan bakılmadı; dolaylı kanıt aşağıda) |
| ad_taramasi, ileriye_kayit --dogrula, market_tek --dogrula | Bitti: TEMİZ / TAMAM / TAMAM, UYARI yok |
| Tam pytest | **Kısmen.** 818 testten 806'sı geçti; 12'si (hepsi `tests/test_rapor_sayi_kontrol.py`) yalnızca benim ortamım yüzünden düştü (aşağıda). Bu 12 test proje dışına yazmadan bu kurulumda koşturulamadı; kalan kontroldür. |

## Ortak kontroller (kanıt)

- **pytest:** `python -I -m pytest -q -p no:cacheprovider --basetemp=gecici/degerlendirme-karar51/pytest-tmp` (TMP/TEMP da aynı klasöre yönlendirildi) → `12 failed, 806 passed in 219.04s`. 12 hatanın hepsi `rapor_sayi_kontrol.KaynakHatasi: Kaynak yasak listede (gitignore/...)`: `tools/rapor_sayi_kontrol.py` (satır 37, 250) `.gitignore` desenlerini okur, `gecici/` artık git dışı olduğundan test kaynakları reddediliyor. `tools/rapor_sayi_kontrol.py` ve testi HEAD'e göre değişmemiş (`git diff --quiet` boş). Yani hata bu paketlerin değişikliğinden değil, geçici klasörün yerinden geliyor. model-ajani raporundaki "818 geçti" varsayılan (sistem geçici klasörü) ile alınmış olmalı; bu bilgi bağımsız doğrulanmadı.
- **İlk pytest denemem:** önce `--basetemp` vermeden başlattım, proje dışına (sistem geçici klasörü, pytest'in kendi klasörü) yazdığını fark edince yaklaşık 3 dakika sonra kendim durdurdum. O sürede pytest'in proje dışı geçici klasörüne test dosyaları yazılmış olabilir. Ben silmedim (proje dışına dokunmama kuralı); yöneticinin bilgisine.
- **ad_taramasi:** `python -I tools/ad_taramasi.py` → `AD TARAMASI: TEMİZ (bulgu yok)` (taranan tekil ad 424). Not: bu araç da (satır 106) ad listesini sistem geçici klasörüne `NamedTemporaryFile` ile yazıp sonra siliyor; benim çalıştırmam da bunu yaptı (aşağıda A-2).
- **ileriye_kayit --sehir istanbul --dogrula:** `kontrol edilen dosya: 14 ... DOĞRULAMA: TAMAM`; çıktıda "uyari" sayısı 0.
- **market_tek --sehir istanbul --dogrula:** `kontrol edilen dosya: 3 ... DOĞRULAMA: TAMAM`; "uyari/uyarı" sayısı 0.
- **Ciro, siyasi veri, işletme adı:** değişen dosyalarda ciro tahmini yok ("ciro ... değildir" sınırlılık ifadeleri dışında); siyasi veri yalnızca süzgecin çıkardığı sayı olarak geçiyor; ad taraması TEMİZ. data/firma açılmadı.

## Paket A: karar 51 (RED)

1. **Metin karar 51 ile birebir mi?** Evet. `gecici/degerlendirme-karar51/metin_esit.py`, metni `tasks/kararlar-faz5.md` karar 51'deki alıntı satırından okuyup karşılaştırdı: `endeks_ozgu.KARAR29_CUMLE` = karar 51: True; `kapi5_gorsel_2.KARAR_51` = karar 51: True (tek kaynak); `tasks/faz6-gorevler.md` 1 geçiş; `reports/endeks-ozgu-fark-istanbul.md` 2; `reports/endeks-ilk20-ilceler-istanbul.md` 1; `reports/kapi5-ilk10-istanbul-2.md` 1; `models/endeks_ozgu_fark_istanbul.json` `karar29` alanı eşit. Dayanak sayıları `models/geriye_test_market_tek_istanbul.json`'dan okundu: market_tek 0,0797; kafe_restoran 0,3926; ticari_ofis 0,3642; yazilim_ofisi 0,3524. Dördü de 0,4'ün altında; "dört iş türünün hiçbiri" doğru, karar 51'deki dayanak sayılarıyla aynı.
2. **Metin dışında sayı/hücre değişmiş mi?** Hayır. `gecici/degerlendirme-karar51/karsilastir.py`: yedekler (`gecici/karar51/once/`) satır sonları normalize edilince HEAD ile aynı. Sonraki hâlde satır sayıları aynı (213/174/2376/174). Değişen her satırda, eski parantezi yenisiyle değiştirince sonuç sonraki hâle eşit: ilk20 satır 206, ozgu-fark satır 7 ve 166, json satır 13. `kapi5-ilk10-istanbul-2.md`'de yalnızca satır 19 (sınırlılık notu) değişmiş. `endeks-kafe-esik-duyarlilik-istanbul.md`, `kapi5-ilk10-istanbul.md` ve `model-faz5-endeks.md` değişmemiş. İki PNG'nin SHA'sı yedek, çalışma ağacı ve HEAD'de aynı.
3. **EK blokları korunmuş mu?** Bloklar yerinde. `<!-- EK` içeren 10 rapordan yalnızca `endeks-ilk20-ilceler-istanbul.md` değişmiş, bloğu da aynen duruyor. **Ancak içeriği artık yanlış** (zorunlu düzeltme 1).
4. **market_tek.py ve geriye_test_market_tek.py:** HEAD ile aynı (`git diff --quiet HEAD`); son değişiklik 8fb4b61. `poi_cek.py`, `sehir.py` ve `endeks_rapor.py` de değişmemiş.
5. **Ajan tanımları:** dört dosyada (degerlendirici.md:24, hesaplama-ajani.md:18, model-ajani.md:21, veri-ajani.md:20) kural metni aynı, açık ve kendi içinde çelişkisiz. Yollar maddesindeki "proje dışında mutlak bir yol" seçeneği kaldırılmış, `mv` eklenmiş. `uzman.md` değişmemiş (git status temiz); bu ajan yalnızca `reports/uzman-yz-*.md` yazar. `.gitignore`'a `gecici/` eklenmiş; `gecici/` git dışı (`!! gecici/`). **Ancak** zorunlu iki işlem kurala aykırı düşüyor (zorunlu düzeltme 2).
6. **Açık nokta: eski `kapi5-ilk10-istanbul.md` EK bloğunun `market_tek.KARAR_48_EK` ile yazılması.** Kabul edilebilir. O dosyada karar 48 cümlesi ("altı endeksin hiçbiri") hâlâ 1 kez geçiyor. "Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir" ifadesi o dosya için hâlâ doğru. Dosya bayt bayt değişmemiş; dondurulan `market_tek.py`'ye dokunmamak doğru. Zayıflığı şu: blokta "Bu cümle"nin neyi gösterdiği açık değil (isteğe bağlı öneri 1).
7. **Yeni ek cümle:** `kapi5-ilk10-istanbul-2.md:19` (`tools/kapi5_gorsel_2.py:27`): "Market satırı yeni tek Market endeksinin sonucudur (...)". Karar 51 metni bu cümle olmadan aynen yazılmış; cümle metnin dışında. Ama "Market satırı" ifadesinin karşılığı yok (cümlede satır yok). Hemen ardındaki satır 20 ("... sonucu bu belgede yoktur; ayrı raporda verilir") ile birlikte okununca dolambaçlı (isteğe bağlı öneri 2).

### Paket A zorunlu düzeltmeler

1. **`reports/endeks-ilk20-ilceler-istanbul.md:4`:** EK bloğu iki yerde artık yanlış. "Aşağıdaki metin değiştirilmedi" diyor, oysa satır 206 karar 51 ile değişti. "Bu dosyadaki karar 48 sınırlılık cümlesi ("altı endeksin hiçbiri") eski üç market biçimini kapsar" diyor, oysa dosyada o cümle artık yok (sayım 0; tek "altı endeksin hiçbiri" geçişi EK bloğunun kendisinde). EK bloğu, sınırlılık cümlesinin karar 51 ile güncellendiğini ve geri kalan metnin değişmediğini söyleyecek biçimde düzeltilmeli. Not: `tools/endeks_rapor.py` yeniden çalışınca blok elle geri konuyor; düzeltilmiş metin de aynı yolla korunmalı.
2. **Proje dışı yazma yasağı ile zorunlu araçların çelişkisi** (ajan tanımları satır 24/18/21/20 ↔ uygulama):
   - (a) `python -m pytest -q` (değerlendirici sıra 2, Kapı 5/6 listesi) `tmp_path` için varsayılan olarak sistem geçici klasörüne yazar; `tests/` altında 624 `tmp_path/tmpdir` kullanımı var.
   - (b) `tools/ad_taramasi.py:106` her commit ve push öncesinde işletme adı listesini sistem geçici klasörüne yazıyor (sonra siliyor). Bu hem yeni kurala hem CLAUDE.md kural 14'ün amacına ters.
   - (c) Geçici klasörü proje içindeki `gecici/` yapınca `tests/test_rapor_sayi_kontrol.py`'deki 12 test düşüyor (`.gitignore` kontrolü).

   Yönetici bir çözüm seçmeli ve yazmalı (ör. pytest için proje içinde `.gitignore`'da olup `rapor_sayi_kontrol` yasak listesine takılmayan bir geçici klasör; `ad_taramasi`'nda deseni stdin ya da `gecici/` üzerinden vermek; araç değişirse testleriyle) ya da kullanıcıdan istisna kararı almalı. O zamana kadar ajanlar kuralı uygulayamaz.
3. **Görev dosyası yok:** karar 51'in araçlara uygulanması için `tasks/` altında görev dosyası yok (CLAUDE.md kural 1; yeni dosyalar yalnızca `tasks/kararlar-faz5.md` ve `tasks/faz6-gorevler.md` değişikliği). Görev dosyası yazılmalı (amaç, girdi/çıktı yolları, başarı ölçütü; ek cümle `MARKET_SATIRI_CUMLESI` ve `ek_blogunu_cikar` CRLF değişikliği dahil) ya da karar 51'deki "Uygulandığı yerler" maddesine bunların görev tanımı olduğu açıkça yazılmalı.

### Paket A isteğe bağlı öneriler

1. Eski paket EK cümlesi için `tools/kapi5_gorsel_2.py` içinde ayrı bir sabit kullanılabilir; `market_tek.py`'ye dokunulmaz. Örnek: "Bu dosyadaki karar 48 sınırlılık cümlesi ('altı endeksin hiçbiri') eski üç market biçimini kapsar; güncel metin karar 51, yeni Market sonucu reports/geriye-test-market-tek.md". `endeks-ilk20` EK'indeki açık biçim de bu.
2. `kapi5-ilk10-istanbul-2.md:19-20`: "Market satırı ..." yerine "Parantezdeki market, yeni tek Market endeksidir; yaya akışı sonucu reports/geriye-test-market-tek.md'de" denip satır 20 birleştirilebilir.
3. Kapanmış eski görevlerde scratchpad önerisi duruyor (`tasks/faz1-araclar-degisiklik1-duzeltme1.md:19`, `tasks/faz2-harita-arac2-duzeltme1.md:13`). Bunlar tarihsel kayıt; yeniden kullanılırlarsa yeni kural geçerli.

## Paket B: Overture Aralık arşivi (KABUL)

1. **SHA-256 ve boyut (kendim hesapladım, `sha256sum`, `ls -la`):** dört yeni dosyanın tam SHA ve boyutları rapordaki tabloyla aynı. İstanbul: places 78988919 bayt / 217204df…03ff, marketler 1694234 bayt / 29ff38b1…ea6a. Sakarya: places 6722038 bayt / 917f2ece…5064, marketler 223849 bayt / 026c3f4f…30a0. Künyedeki kısaltmalar da tutuyor. Dosyalar git dışı (`.gitignore:4 data/ham/`; `git ls-files data/ham` boş).
2. **Önceki 8 dosya:**
   - Ekim'in 4 dosyasının SHA'sı HEAD'deki rapor tablosunda (tam) ve künyede (kısaltma) birer kez geçiyor; hesapladığım değerler aynı.
   - Kasım'ın 4 dosyası HEAD künyesinde SHA ile yazılı değil. İstanbul'daki ikisi `models/ileriye_kayit_istanbul.json` (satır 116, 122) ve `models/ileriye_kayit_market_tek_istanbul.json` ile aynı. Sakarya'daki ikisi `reports/degerlendirme-faz5-sakarya-poi.md` (satır 20-21) ile aynı. `ileriye_kayit --dogrula` TAMAM da bunu destekliyor. Ekim dosyaları yerelde duruyor.
3. **places kayıt sayısı ve sınır kutusu** (`gecici/degerlendirme-karar51/overture_kontrol.py`, `-I`, kayıt sayısı parquet metadata'sından, kutu `bbox` sütununun min/max'ından):
   - İstanbul 462167 kayıt; kutu 28.50001 40.80000 29.49999 41.29966 (yapılandırma 28.5 40.8 29.5 41.3).
   - Sakarya 37541 kayıt; kutu 29.99233 40.29430 31.01073 41.18422 (yapılandırma 29.9923 40.2924 31.0108 41.1843).
   - İkisi de raporla aynı, ikisi de yapılandırılan kutunun içinde. Dört dosya açılıyor; marketler dosyalarında yalnızca sütun sayısına (23) bakıldı.
4. **Siyasi süzgeç:** `gecici/overture-aralik/cikti_*.txt` içinde yalnızca "Siyasi" satırı grep'lendi: `places 462676 -> 462167 (çıkarılan 509)` ve `places 37604 -> 37541 (çıkarılan 63)`. Rapor ve künyeyle aynı; 462676 − 509 = 462167, 37604 − 63 = 37541. Hata çıktıları boş (0 bayt). `data/ham/overture/` altında yalnızca 12 parquet var; `.tmp` ya da süzülmemiş dosya yok.
5. **Yasaklar ve marketler sayısı:** Rapordaki Aralık bölümünde ve künyedeki iki satırda marketler kayıt sayısı yok. `gecici/overture-aralik/kontrol.py` marketler için yalnızca "acildi (kayit sayisi yazdirilmadi)" yazıyor. Karşılaştırma, yeni kayıt sayımı ya da kırılım yapıldığına dair iz yok. Bakış beyanı (görülen toplamlar, `ls` boyutları) açıkça yazılmış.
6. **"Faz 5 sonuçlarında kullanılmaz":** künyenin iki yeni satırında var; raporda "hiçbir Faz 5 sonucunda kullanılmaz". Künyenin eski satırları değişmemiş (diff yalnızca 2 ekleme).
7. **Sürüm adı listeden mi?** Rapor `get_available_releases()` çıktısını (`2026-10-21.0, 2026-11-18.0, 2026-12-16.0`) ve `get_latest_release()` sonucunu yazıyor. Listeye ağdan ben bakmadım. Dolaylı kanıt: `poi_cek.py`, `release=2026-12-16.0` ile çıkış kodu 0 verdi ve dolu dosyalar üretti; geçersiz sürüm adıyla bu olmazdı.
8. **`-I` olmadan çalıştırma riski: düşük.**
   - `-I` olmadan `sys.path[0]` betiğin dizini (`tools/`) olur, çalışma dizini değil. `tools/` altında izlenmeyen `.py` yok (`git status --untracked-files=all tools/` yalnızca değişmiş 2 izlenen dosyayı gösteriyor), `PYTHONPATH` boş. İndirilen dosyalar `.parquet` olarak `data/ham/overture/`'a yazılıyor ve içe aktarma yolunda değil.
   - Kalan küçük risk: kullanıcı site-packages ve PYTHON* ortam değişkenleri devrede kalır; ajanın kendi ortamı doğrulanamadı.
   - Kök neden: `tools/poi_cek.py:20` `import sehir` için betik dizinine güveniyor; diğer araçlar gibi `sys.path.insert` yok.
   - `kontrol.py`'nin `-I` ile çalıştırılıp çalıştırılmadığı raporda yazmıyor.
   - Ajan bunu açıkça beyan etmiş. Bu, dürüst bir bildirim.

### Paket B zorunlu düzeltmeler
Yok.

### Paket B isteğe bağlı öneriler
1. Bir sonraki indirmeden önce `tools/poi_cek.py`'ye diğer araçlardaki gibi `sys.path.insert(0, betik dizini)` eklensin (testiyle), böylece `-I` ile çalışır. Ya da en azından `-E -s` kullanılsın.
2. Raporda `kontrol.py`'nin hangi bayraklarla çalıştırıldığı yazılsın.
3. `gecici/overture-aralik/cikti_*.txt` aracın JSON ve market özetini içeriyor (açılmadı, git dışı). Yasaklı bakışa açık kalmaması için bu dosyaların ne olacağı kullanıcıya sorulsun (silme yıkıcı işlem; kullanıcı kararı).

## Geçici dosyalar (bu değerlendirme; git dışı `gecici/degerlendirme-karar51/`)
`karsilastir.py`, `metin_esit.py`, `overture_kontrol.py`, `pytest_cikti.txt`, `pytest-tmp/` (pytest geçici klasörü), `tmp/` (TMP/TEMP yönlendirmesi). Proje dışına bilerek yazdığım dosya yok. İstemeden yazılmış olabilecekler: durdurulan ilk pytest çalıştırmasının sistem geçici klasörü ve `ad_taramasi.py`'nin geçici (silinen) ad listesi; ikisi de yukarıda açıklandı.

## Kullanıcıya bakılacaklar
1. Proje dışı yazma yasağının pytest ve `ad_taramasi` ile çelişkisi: geçici dosyaların nereye yazılacağına (ya da istisnaya) siz karar vermelisiniz (A, zorunlu 2).
2. `reports/kapi5-ilk10-istanbul-2.md` satır 19-20: yeni sınırlılık notu ile "Market satırı ..." ek cümlesinin okunuşu.
3. `gecici/overture-aralik/cikti_*.txt` (Aralık market özeti, açılmadı): saklanacak mı, silinecek mi?

---

## Tur 2: Paket A (2026-12-18)

**Karar (Paket A, Tur 2): RED**. Tek zorunlu madde var (aşağıda, Tur 2-Z1). Tur 1'in üç zorunlu maddesi içerik olarak kapandı; Tur 2-Z1, Tur 2'de oluşan bir çalışma ağacı sorunudur. Paket B commit edildi (67181a5); bu turda yeniden denetlenmedi.

### Tur 1 zorunlu maddeleri

1. **`reports/endeks-ilk20-ilceler-istanbul.md:4` EK bloğu: kapandı.**
   - Yeni metin: "Ek (karar 50, 2026-12-18; karar 51 ile güncellendi) ... Alttaki metin `tools/endeks_rapor.py` tarafından 2026-12-18'de yeniden üretildi; değişen tek şey sınırlılık cümlesidir (karar 51 ...). Sayılar değişmedi."
   - Kanıt (`gecici/degerlendirme-karar51/karsilastir.py`, yedek = HEAD): dosyada yalnızca satır 4 (EK) ve satır 206 (yalnızca parantez değişikliği) farklı; satır sayısı 213.
   - "altı endeksin hiçbiri" dosyada artık 0 kez geçiyor (`metin_esit.py`). EK'teki "değişen tek şey sınırlılık cümlesidir" ve "Sayılar değişmedi" ifadeleri doğru. Blok işaretleri yerinde.
2. **Proje dışı yazma çelişkisi:**
   - **(b) `tools/ad_taramasi.py`: kapandı.**
     - Ad listesi `gecici/ad_taramasi/` altına `NamedTemporaryFile(dir=...)` ile yazılıyor.
     - Yazmadan önce `git check-ignore` ile git dışı olduğu doğrulanıyor; değilse `RuntimeError` veriyor.
     - Dosya `finally` içinde siliniyor; yol `__file__`'dan çözülüyor.
     - Benim çalıştırmam: `AD TARAMASI: TEMİZ (bulgu yok)`; ardından `gecici/ad_taramasi/` boş (`ls -A` çıktısı yok); `git check-ignore -v` → `.gitignore:36:gecici/`.
     - Testler: 7 yeni test uydurma adlar kullanıyor ("Örnek Kuruyemiş", "Uydurma Pastanesi"). Sistem geçici klasörü tuzağı, hata durumunda silme, git dışı değilse durma ve çalışma dizininden bağımsızlık sınanıyor. Tam çalıştırmada hepsi geçti.
     - Kapsam: `git grep --untracked` .gitignore'a uyduğu için geçici dosyanın kendisi taranmıyor.
   - **(a) pytest'in sistem geçici klasörü: AÇIK** (kullanıcı kararı bekleniyor). Talimat gereği tek başına RED nedeni sayılmadı.
   - **(c) 12 `test_rapor_sayi_kontrol` hatası.** Aşağıdaki "12 hata HEAD'de de aynı nedenle mi?" bölümünde açıklandı.
3. **Görev tanımı: kapandı.** `tasks/kararlar-faz5.md` karar 51 "Uygulandığı yerler" maddesine görev tanımı yazılmış: amaç, araçlar, ek cümle, CRLF değişikliği, başarı ölçütü ("metin dışında hiçbir sayı, hücre ya da PNG değişmez; iki kayıt doğrulaması TAMAM") ve rapor yolu. "CLAUDE.md kural 1 yerine geçer" notu yöneticinin kendi beyanıdır; kullanıcıya görünür olması yeterli.

### Yeniden yapılan kontroller (Tur 2)

- **Metin birebir:** `metin_esit.py` → KARAR29_CUMLE, KARAR_51 ve JSON alanı karar 51 ile eşit. faz6-gorevler 1, ozgu-fark 2, ilk20 1, kapi5-ilk10-2 1 geçiş; "altı endeksin hiçbiri" dördünde de 0.
- **Sayı ve hücreler:** `karsilastir.py` ile Tur 1'deki sonuç aynı. ozgu-fark satır 7 ve 166, JSON satır 13, ilk20 satır 206 yalnızca parantez değişikliği. kapi5-ilk10-2'de yalnızca satır 19 değişmiş. kafe-esik, eski kapi5-ilk10 ve model-faz5-endeks değişmemiş.
- **Dondurulan araçlar ve uzman.md:** `market_tek.py` ve `geriye_test_market_tek.py` HEAD ile aynı. `uzman.md` değişmemiş.
- **Doğrulamalar:** `ileriye_kayit --sehir istanbul --dogrula` → DOĞRULAMA: TAMAM; `market_tek --sehir istanbul --dogrula` → DOĞRULAMA: TAMAM; UYARI yok.
- **Tam pytest** (`-I -m pytest -q -p no:cacheprovider --basetemp=gecici/degerlendirme-karar51/pytest-tmp`, TMP/TEMP proje içinde):
  - Düz çalıştırma: **toplama hatası**, `Interrupted: 2 errors during collection` (bkz. Tur 2-Z1).
  - `--ignore=gecici` eklenince: **12 failed, 813 passed** (toplam 825 = 818 + 7 yeni). 12 hatanın 12'si `tests/test_rapor_sayi_kontrol.py` içinde (bilinen neden); bunların dışında başarısız test yok.

### 12 hata HEAD'de de aynı nedenle mi? (kendim doğruladım)

Yöntem:
- HEAD (67181a5) sürümünden yalnızca `tools/rapor_sayi_kontrol.py`, `tests/test_rapor_sayi_kontrol.py` ve `.gitignore`, `git show` ile `gecici/degerlendirme-karar51/head/` altına çıkarıldı.
- Test dosyası `rsk_head.py` adıyla kaydedildi, böylece kökten pytest çalışınca toplanmaz.
- Aracın `KOK`'u bu kopya oluyor. Her çalıştırmada basetemp kopyanın içinde.

| Kopyadaki `.gitignore` | basetemp | Sonuç |
|---|---|---|
| HEAD hâli (`gecici/` satırı yok; `git show HEAD:.gitignore \| grep -c gecici` = 0) | `gecici/pytest-tmp` | **12 passed** |
| Çalışma ağacı hâli (`gecici/` var) | `gecici/pytest-tmp` | **12 failed** |
| Çalışma ağacı hâli | `pt/pytest-tmp` (git dışı değil) | **12 passed** |

Sonuç: **Hayır, HEAD'de aynı nedenle düşmüyor.** HEAD'in `.gitignore`'unda `gecici/` olmadığı için orada geçiyor. Hata, bu değişiklik setindeki `.gitignore` satırı (`gecici/`) ile basetemp'in `gecici/` altında olmasının birleşiminden doğuyor. `tools/rapor_sayi_kontrol.py`, `.gitignore` altındaki dosyaları kaynak olarak bilerek reddediyor; araçta ya da testte gerileme yok (ikisi de HEAD ile aynı içerikte). Varsayılan sistem geçici klasöründe bu testler geçiyordu (model-ajani 818). Bu yüzden 12 hata, açık kalan pytest geçici klasörü kararının (madde 2a) yan etkisidir. Kullanıcı hangi klasörü seçerse seçsin, o klasör `.gitignore`'da olmamalı ya da testler kendi kökünü vermeli. Karar verilirken bu bilinmeli.

### Tur 2 zorunlu düzeltme

- **Tur 2-Z1: düz `python -m pytest -q` proje kökünde toplama aşamasında duruyor.**
  - Neden: hesaplama-ajani'nın geçici kopyası `gecici/ad-taramasi-duzeltme/eski/` (içinde `test_eski.py`, `tools/geriye_test.py`, `tools/test_huff.py`) pytest tarafından toplanıyor. Hata: `import file mismatch ... gecici\ad-taramasi-duzeltme\eski\tools\geriye_test.py` ve `...test_huff.py`; `ERROR tools/geriye_test.py`, `ERROR tools/test_huff.py`.
  - Kanıt: `--ignore=gecici/ad-taramasi-duzeltme` ile toplama hatasız (825 test). Benim `head/` kopyam toplamaya girmiyor.
  - Etki: değerlendirici sıra 2 ve Kapı 5/6 listesindeki "python -m pytest -q geçiyor" maddesi bu çalışma ağacında sağlanmıyor. Yeni `gecici/` düzeni, araç kopyası bırakan her ajanda bunu yineler.
  - Düzeltme: pytest'in `gecici/` (ve `.venv`, `data`) klasörlerine inmemesi sağlanmalı. Örnek: proje köküne `norecursedirs` içeren bir pytest yapılandırması (teknik değişiklik). Ya da kopya, kullanıcı onayıyla `gecici/` dışına değil, toplanmayacak biçime getirilmeli; silme yıkıcı işlemdir, kullanıcıya sorulur.
  - Sonrasında düz `python -m pytest -q` (basetemp kararına göre) yeniden çalıştırılıp sonuç yazılmalı. Bu madde commit'e girecek dosyaların içeriğini değiştirmez. Karar 51 metni, rapor ve kod içeriği Tur 2 itibarıyla kabul edilebilir durumda.

### Tur 2 isteğe bağlı öneriler

1. `tests/test_ad_taramasi.py`'deki yeni testler gerçek proje klasöründe `gecici/ad_taramasi/` oluşturuyor. Bu proje içi ve git dışı; kabul edilebilir. Ama bu testler `gecici/` git dışı değilken (ör. temiz bir klonda `.gitignore` eksikse) bilinçli olarak `RuntimeError` verir. Bu davranış hesaplama raporunda yazılı.
2. Tur 1'deki isteğe bağlı öneriler 1-2 (eski EK'teki "Bu cümle" ifadesi, "Market satırı" cümlesi) açık; uygulanması zorunlu değil.

### Tur 2 geçici dosyaları (git dışı, `gecici/degerlendirme-karar51/`)
`pytest_cikti_tur2.txt` (toplama hatası), `pytest_cikti_tur2b.txt` (`--ignore=gecici` ile), `head/` (HEAD'den çıkarılmış üç dosya, kopya içi `.gitignore`, `gecici/`, `pt/`, `tmp/`). Hepsi proje içinde. Bu turda proje dışına yazmadım: pytest basetemp ve TMP/TEMP proje içine yönlendirildi, `ad_taramasi` artık proje içine yazıyor.

### Kullanıcıya bakılacaklar (Tur 2)
1. pytest geçici klasörü kararı. Seçilen klasör `.gitignore`'da olursa 12 `test_rapor_sayi_kontrol` testi düşer (yukarıdaki tablo).
2. `gecici/ad-taramasi-duzeltme/` kopyasının ne olacağı (saklama ya da silme; silme sizin onayınızla).
3. `reports/kapi5-ilk10-istanbul-2.md` satır 19-20'deki ek cümlenin okunuşu.

---

## Tur 3: Paket A (2026-12-18)

**Karar (Paket A, Tur 3): KABUL.** Paket B Tur 1'de KABUL aldı (commit 67181a5). Bu raporun ilk satırındaki "Karar: RED", Tur 1 ve Tur 2 içindir. Güncel durum: Paket A KABUL, Paket B KABUL.

### Tur 2-Z1 ve kullanıcı kararları

1. **Tur 2-Z1 kapandı.** Proje kökünde `pytest.ini` var (`[pytest]` / `norecursedirs = gecici .venv data .git`). `pytest --collect-only -q`: 825 test toplandı, hata yok. Dosya şu an izlenmiyor (`?? pytest.ini`); commit'e eklenmesi gerekir.
2. **İstisna cümlesi:** dört tanımda birebir aynı. Satırın SHA-256 ilk 16 hanesi dördünde de `1434ebc95e019354` (degerlendirici.md:25, hesaplama-ajani.md:19, model-ajani.md:21-22, veri-ajani.md:21). Metin: "İstisna (kullanıcı, 2026-12-18): pytest'in kendi açıp sildiği geçici dosyalar (yalnızca uydurma test verisi) sistem geçici klasöründe kalabilir; gerçek veri ve işletme adı içeren her şey proje içinde kalır." Ana yasağın hemen altında, onu daraltan bir istisna olarak duruyor; ana yasakla çelişmiyor. `tasks/kararlar-faz5.md` karar 51'deki kayıtla da tutarlı (istisna, `ad_taramasi`'nın proje içine yazması, `pytest.ini`). `uzman.md` değişmemiş (`git status` boş).

### Kontroller (kanıt)

- **Düz pytest:** `.venv/Scripts/python.exe -I -m pytest -q` (basetemp yok; istisna geçerli) → **825 passed in 228.01s**, çıkış 0. 12 `test_rapor_sayi_kontrol` testi ve 7 yeni `test_ad_taramasi` testi dahil.
- **ad_taramasi:** `AD TARAMASI: TEMİZ (bulgu yok)`; ardından `gecici/ad_taramasi/` boş (0 dosya).
- **Doğrulamalar:** `ileriye_kayit --sehir istanbul --dogrula` ve `market_tek --sehir istanbul --dogrula` → ikisi de DOĞRULAMA: TAMAM. Çıktılarda "uyar" geçişi 0.
- **Karar 51 metni ve dondurulan araçlar:** `metin_esit.py` ile karar 51 metni hâlâ birebir. `market_tek.py` ve `geriye_test_market_tek.py` HEAD ile aynı.
- **Ciro, siyasi veri, işletme adı:** yeni ya da değişen dosyalarda yok.

### İsteğe bağlı öneriler

1. pytest, geçici klasörlerin son üç çalıştırmasını kendi kendine saklar. Yani "açıp sildiği" dosyalar hemen silinmez, sonraki çalıştırmalarda temizlenir. İstisnanın kapsamı yine yalnızca uydurma test verisidir; bilgi notu olarak yeterli.
2. Commit'e `pytest.ini`, `reports/hesaplama-ad-taramasi-gecici.md`, `reports/model-faz5-karar51-metin.md` ve bu rapor eklenmeli. `gecici/` girmemeli.

### Tur 3 geçici dosyaları (git dışı, `gecici/degerlendirme-karar51/`)
`pytest_cikti_tur3.txt`, `ileriye_tur3.txt`, `markettek_tur3.txt`. Bu turda pytest istisna gereği sistem geçici klasörünü kullandı; başka dosyayı proje dışına yazmadım.
