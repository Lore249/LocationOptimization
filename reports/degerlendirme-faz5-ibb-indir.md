Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.2d-2 — İBB indirme aracı

Tarih: 2026-12-08. Değerlendirici: degerlendirici (bağımsız). Denetlenen: `tools/ibb_indir.py`, `tests/test_ibb_indir.py`, `reports/hesaplama-faz5-ibb-indir.md`.
Bağlayıcı görev: `tasks/faz5-ibb-indir.md`; kararlar: `tasks/kararlar-faz5.md` karar 18 ve 20.
Kapı: görev dosyasında kapı belirtilmemiş; `tasks/kapi-kontrol-listesi.md` yalnızca Kapı 1-4'ü içeriyor (Faz 5 kapı listesi yok). Bu bir araç görevi olduğundan listedeki genel maddeler (pytest, siyasi veri yok, en az bir sayı bağımsız yeniden hesaplanmış, lisans) ve görev dosyasının başarı ölçütleri uygulandı.
Ağ kontrollerimin çıktıları proje dışı geçici klasörde; projeye dosya yazılmadı (bu rapor hariç).

## Kontrol tablosu

| # | Madde | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Tüm testler geçiyor | GEÇTİ | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` sonucu `266 passed in 28.39s`; yeni dosya tek başına `30 passed`. (Denetim sırasında başka bir ajanın `tests/test_kategori_ozellik.py` dosyası eklendi; onu hariç tutan ikinci koşu da `266 passed`.) |
| 2 | Testler ağsız | GEÇTİ | Kodda tüm HTTP `SahteOturum` ile; taban adres `https://ornek.invalid`. Ayrıca soket bağlantısı, `create_connection` ve `getaddrinfo` engellenmiş bir pytest eklentisiyle (proje dışında) koşturdum: `30 passed`. |
| 3 | Çıktı dosyaları var, boş değil | GEÇTİ | `tools/ibb_indir.py` 490 satır, `tests/test_ibb_indir.py` 419 satır, rapor 13.159 bayt. |
| 4 | Tam indirme yapılmamış, `data/ham/ibb/` boş | GEÇTİ | `find data/ham/ibb` yalnızca dizinin kendisini listeliyor. `.gitignore` satır 4 `data/ham/` (ileride oluşacak `.parcalar/` ve CSV de git dışı kalır). |
| 5 | Başka proje dosyası değişmemiş | GEÇTİ | `git diff --stat` boş (izlenen dosyalarda değişiklik yok). İzlenmeyenler: bu görevin 3 dosyası + denetim sırasında 10:43-10:44 arasında oluşan `tasks/faz5-kategori-ozellik.md`, `tools/kategori_ozellik.py`, `tests/test_kategori_ozellik.py` (başka görev, bu denetimin kapsamı dışında). |
| 6 | Datastore sayfalama limit/offset + `sort=_id asc` | GEÇTİ | `datastore_indir`: `limit=0` ile total/alanlar, sonra `{"limit", "offset", "sort": "_id asc"}`; test `test_datastore_uc_sayfa_birlesir` offsetleri `[0,10,20]` ve sort parametresini doğruluyor. |
| 7 | Devam etme: var olan sayfa atlanıyor | GEÇTİ | `_sayfa_gecerli` offset, total, alan listesi ve kayıt sayısını denetliyor; testler: `..._devam_var_olan_sayfayi_atlar` (ikinci koşu yalnızca `[10,20]`), `..._bozuk_sayfa_dosyasi_yeniden_indirilir`, `..._eski_total_ile_yazilmis_sayfa_atlanmaz`. Sayfa dosya adı sayfa boyutunu içeriyor (`s<boyut>_<offset>.json`), farklı boyutla karışma olmuyor. |
| 8 | Sayfa atomik yazılıyor | GEÇTİ | `_atomik_yaz`: önce `<ad>.tmp`, sonra `os.replace`. Yarım `.tmp` kalırsa adı farklı olduğu için geçerli sayfa sayılmaz; yarım yazılmış sayfa ayrıca JSON/sayı denetiminde reddedilir. (fsync yok; küçük not, aşağıda.) |
| 9 | Toplam = API total denetimi | GEÇTİ | Birleştirmede `satir != total` hata, `_id` yinelenmesi hata, hatada `.tmp` silinir ve birleşik CSV bırakılmaz. Sayfa düzeyinde: kısa sayfa geçici hata, sayfalar arasında total değişirse kalıcı hata. |
| 10 | Birleştirmede başlık/satır tekrarı yok | GEÇTİ | Başlık bir kez (`w.writerow(alanlar)`), satırlar sayfa JSON'larından; sayfalar başlık taşımıyor. Test: 25 satır, `_id` 1..25 sırayla. |
| 11 | Yeniden deneme + üstel bekleme | GEÇTİ | `_tekrarla`: bekleme `min(2*2^i, 60)` sn; 5xx/429, bağlantı/zaman aşımı, bozuk JSON, kısa sayfa, boyut uyuşmazlığı geçici; diğer 4xx ve `success=false` kalıcı. Testler bekleme sürelerinin arttığını ve 4xx'in yeniden denenmediğini doğruluyor. |
| 12 | Dosya yöntemi: baştan deneme + boyut denetimi | GEÇTİ | Her deneme `.part`'ı baştan yazar; Content-Length ve meta boyut ile karşılaştırma; meta boyut yoksa uyarı (MANIFEST'e yazılır). Testler: kesilen bağlantı, sessiz eksik gövde, boyut hatası (`.part` kalmaz). |
| 13 | MANIFEST + SHA-256 | GEÇTİ | `manifest_kaydet` atomik yazar, (veri seti, kaynak) anahtarıyla günceller; kayıtta veri seti, kaynak id/ad, yöntem, URL, UTC zaman, boyut, SHA-256, meta boyut, lisans id/ad/URL, satır sayısı/api_total. Test mutlak yol yazılmadığını denetliyor. |
| 14 | Sabit dosya adı yok | GEÇTİ | `cikti_dosya_adi`: `<ad-slug>_<id ilk 8>.<uzantı>`; CLI testi. (`MANIFEST.json` ve `.parcalar/` adları görev dosyasında tanımlı sabitlerdir.) |
| 15 | Varsayılan yöntem sapması gerekçeli ve test edilmiş | GEÇTİ | Sapma raporda açıkça yazılı. Bağımsız doğruladım: istasyon kaynağı `datastore_active=True`, `datastore_search` sonucu `total: 0` (alanlar `_id, ISTASYON, PROJE_ADI, PROJE_ASAMA, HAT_TURU, MUDURLUK, X, Y`). Datastore'dan alınsa araç zaten `total<=0` hatası verirdi; biçim denetimi bunu önlüyor. Test: `test_varsayilan_yontem` (GeoJSON + ds=True -> dosya). `--yontem` ile elle geçersiz kılınabiliyor. |
| 16 | Duman testi iddiaları doğru | GEÇTİ | Bağımsız ağ kontrolü (aşağıda): 2025 toplam yolcu kaynağı `cce8e138-686a-4b8d-bac0-c2a0ab294a6e`, CSV, meta boyut 14.214.417, datastore total 135.783, 12 alan (`age` yok); lisans `ibb-license`; 5 kaynak 2021-2025. Yaş kırılımlı 2025 total 678.010, 13 alan. Hepsi raporla aynı. |
| 17 | En az bir kritik sayı bağımsız yeniden hesaplandı | GEÇTİ | Sayfa sayıları: 135.783/10.000 yukarı yuvarlama = 14, 678.010/10.000 = 68 (raporla aynı). GeoJSON'u indirdim: 146.274 bayt = meta boyut (dosya yönteminin boyut denetimi bu kaynakta geçer). |
| 18 | `--kaynak-filtre 2025` tek kaynak seçer | GEÇTİ | Toplam yolcu veri setinde kaynak adları "2021 Yılı ..." … "2025 Yılı ..."; filtre ad+biçimde aradığı için yalnızca 2025 eşleşir (2023'ün URL'sinde "2023" geçiyor ama URL aranmıyor). |
| 19 | Kişisel veri kontrolü | GEÇTİ | Toplam yolcu 2025 alanları tarih, hat, istasyon adı/no, ilçe, koordinat, `passage_cnt`, `passanger_cnt`; kişi tanımlayıcı alan yok. Araç sütun dönüştürmüyor. |
| 20 | Raporda mutlak yerel yol yok | GEÇTİ | `grep "C:\\|C:/|Users|AppData"` rapor, araç ve testte eşleşme yok. |
| 21 | Ciro / siyasi veri yok | GEÇTİ | `grep -i "ciro|siyas"` eşleşme yok; veri setleri raylı sistem yolcu sayımı ve istasyon konumu. |
| 22 | Tahmini süreler "tahmin" işaretli | GEÇTİ | Rapor başlığı "Tahmini indirme süresi (TAHMİN; tam indirme yapılmadı, ölçüm değil)"; dayanak hızın önceki rapordan alındığı yazılı. |
| 23 | Siyasi veri indirilmemiş, OSM yok, `data/firma/` açılmamış | GEÇTİ | Araç yalnızca `data.ibb.gov.tr` CKAN'ına gider; `data/firma/` bu denetimde de açılmadı. |

## Bağımsız ağ kontrolü (yalnızca meta veri ve küçük istekler)
- `package_show rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari`: lisans `ibb-license`, 5 kaynak (hepsi CSV, `datastore_active=True`); boyutlar 2021 79.472.289, 2022 11.399.980, 2023 11.111.744, 2024 100.664.164, 2025 14.214.417 bayt (raporla aynı).
- `datastore_search` 2025, `limit=5`, `sort=_id asc`: başarılı, `total=135.783`; alanlar `_id, transaction_year, transaction_month, transaction_day, line, station_name, station_number, town, longitude, latitude, passage_cnt, passanger_cnt`.
- Yolcu verisindeki koordinatlar bozuk biçimde (ör. boylam `289.335.555.555.556`); karar 18'in "konumu istasyon veri setinden al" kuralını doğruluyor.
- `package_show rayli-sistem-istasyon-noktalari-verisi`: 1 GeoJSON kaynağı, 146.274 bayt; indirdiğim dosya da 146.274 bayt, HTTP 200, ~0,8 sn.

## İstasyon eşleme anahtarı bulgusu (gözlem, tahmin değil)
- GeoJSON: `FeatureCollection`, 362 nokta (hepsi `Point`), `features[].properties` alanları yalnızca `ISTASYON, PROJE_ADI, PROJE_ASAMA, HAT_TURU, MUDURLUK`. `crs` alanı yok. Sayısal ya da kod biçiminde **istasyon kimliği yok**; `station_number` karşılığı bulunmuyor.
- `PROJE_ASAMA`: 313 "Mevcut Hattaki İstasyon", 49 "İnşaat Aşamasında" (inşaat aşamasındakiler süzülmeli). `ISTASYON` 298 tekil değer; mevcut istasyonlarda 38 ad birden çok noktada geçiyor (aktarma istasyonları, farklı hatlarda aynı ad). Ad tek başına benzersiz anahtar değil; hat bilgisi gerekiyor.
- Yolcu 2025 örneği (5 satır, açık veri): hepsi `TF2-TELEFERIK EYUP PIYERLOTI` hattı; `station_name`/`station_number` çiftleri `Pierloti`/`PLT-EYU` (4 satır) ve `Eyüp`/`EYU-PLT` (1 satır). `station_number` bir istasyon-yön kodu; GeoJSON'da karşılığı yok.
- Daha geniş gözlem için tek bir küçük `distinct` isteği (34 KB) yaptım: 2025'te 362 tekil (hat, ad, no) birleşimi, 331 tekil ad, 23 hat. Ad adları giriş/yön düzeyinde bölünmüş (ör. "Acıbadem Batı/Doğu", "Bakırköy 1/2", "Arnavutköy Kuzey/Güney").
- Eşleşme gözlemi (Türkçe karakter katlanmış, büyük/küçük harf duyarsız):
  - Ad tam eşleşmesi: 331 tekil yolcu adının 168'i mevcut GeoJSON istasyonlarında var.
  - Sondaki "Batı/Doğu/Kuzey/Güney/sayı" ekleri atılınca: 362 (hat, ad, no) birleşiminin 287'sinin adı GeoJSON'da bulunuyor.
  - Hat kodu + ad birlikte (ör. `M2`, `T1`): 243/362. Hat kodları birebir aynı değil: yolcu verisinde `M1` var, GeoJSON'da `M1A`/`M1B`; yolcu verisinde `TCDD ...` (Marmaray/banliyö) ve `IETT TUNEL` var, GeoJSON'da Marmaray kodu yok, Tünel `F2`.
- Sonuç: eşleme anahtarı **`ISTASYON` (ad) + `PROJE_ADI`'ndan çıkarılan hat kodu** olmalı; ad normalizasyonu (ekleri atma), hat kodu eşleme tablosu ve eşleşmeyenler için elle tablo gerekecek. Koordinat yedeği kullanılamaz (yolcu koordinatları bozuk). Bu, karar 18'deki "istasyon numarası (veya eşdeğer kimlik)" ifadesinin bu veride karşılanamadığı anlamına gelir; eşdeğer kimlik ad+hat olur. Bu iş araç görevinin kapsamı dışında; sonraki işleme adımında yapılmalı.

## Bulgular (engelleyici değil)
1. Raporun "Durum" bölümünde "Hangi yaş/toplam veri setinin ve hangi yılların indirileceği hâlâ kullanıcı kararı bekliyor" yazıyor; oysa karar 20 (toplam yolcu veri seti, yalnızca 2025) `tasks/kararlar-faz5.md`'de var (commit 10:38, rapor 10:42). Ajan görev dosyasındaki eski nota uymuş; araç veri setinden bağımsız olduğu için kodu etkilemiyor. Yönetici özetinde ve veri-ajani çalıştırma görevinde karar 20 esas alınmalı.
2. Rapordaki "GeoJSON özellikleri incelenmedi" bilinmeyeni bu denetimle kapandı: kimlik alanı yok (yukarıdaki bölüm).
3. Birleştirme aşamasındaki `satir != total` denetimi doğrudan test edilmiyor: `test_datastore_toplam_uyusmazligi_hata` sayfa düzeyindeki kısa sayfa denetimine takılıyor (son sayfada 6 beklenip 5 geliyor). Denetim kodda var ve sayfa denetimi aynı durumu daha önce yakalıyor; açık değil, test kapsamı notu.
4. Filtresiz çalıştırma veri setinin tüm yıllarını indirir (rapor bunu uyarı olarak yazmış). Karar 20 yalnızca 2025 dediği için çalıştırma görevinde `--kaynak-filtre 2025` zorunlu yazılmalı.
5. Sayfa yazımında fsync yok; elektrik kesintisi gibi durumlarda `os.replace` sonrası bile boş/yarım dosya teorik olarak kalabilir. `_sayfa_gecerli` böyle bir dosyayı geçersiz sayıp yeniden indirdiği için veri bozulmasına yol açmaz.
6. `requests.exceptions.RequestException` geniş yakalanıyor (ör. geçersiz URL de yeniden denenir); yalnızca gereksiz bekleme üretir, sonuç yine hata.
7. Datastore'dan üretilen CSV resmî CSV ile bayt bayt aynı değil (`_id` sütunu eklenir, boyut meta boyutla karşılaştırılmaz); rapor bunu bilinmeyen olarak yazmış. SHA-256 üretilen dosyanındır, portaldaki dosyanın değil.

## Düzeltme listesi
KABUL; zorunlu düzeltme yok. Bulgu 1 ve 4 yöneticinin bir sonraki görev dosyasında (veri-ajani çalıştırması) karşılanmalı.

## Kullanıcıya bakılacaklar
1. İstasyon konumu için kimlik alanı yok: eşleme istasyon adı + hat koduyla yapılacak ve elle bir eşleme tablosu gerekecek (ör. `M1` -> `M1A`/`M1B`, Marmaray/TCDD, Tünel). Bu ek işe onay verip vermediğiniz.
2. GeoJSON'daki 49 "İnşaat Aşamasında" istasyonun dışarıda bırakılması (yolcu verisi yok; konum olarak kullanılmamalı) uygun mu.
3. Varsayılan yöntem sapması (GeoJSON'u datastore yerine dosyadan indirme) mantıklı görünüyor; görev kuralından sapma olarak kabul ettiğinizi teyit edin.
