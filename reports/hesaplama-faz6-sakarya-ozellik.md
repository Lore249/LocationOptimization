# Faz 6.4 A: Sakarya özellikleri (hesaplama-ajani, 2026-12-22)

Görev dosyası: `tasks/faz6-sakarya-endeks.md` (A bölümü ve ortak çerçeve). Dayanak: `reports/sakarya-veri.md`. Endeks hesaplanmadı (B bölümü).

## Durum
**TAMAM, değerlendirici denetimi bekliyor.** Altı özellik adımı `--sehir sakarya` ile İstanbul'daki sırayla ve aynı araçlarla çalıştı. Tek kod değişikliği: `ilce_calistir` aracına `--hucre-esle` (aşağıda). Profil, ağırlık ve parametre değişmedi. Var olan hiçbir çıktının üzerine yazılmadı. İstanbul SHA-256 listesi başta ve sonda aynı (76 dosya).

## Girdi
- `data/islenmis/h3_sakarya.parquet` (41.555 hücre, 20 sütun)
- `data/ham/worldpop/tur_pop_2025_100m_sakarya_bbox.tif` (WorldPop R2025A 2025)
- Kırpılmış Overture 2026-11-18.0: `data/islenmis/overture/places_sakarya_2026-11-18.parquet` (29.078 kayıt), `marketler_sakarya_2026-11-18.parquet` (931 kayıt); yollar `tools/sehir.py` ile çözüldü
- `data/ham/sinir/tur_admin_boundaries.shp.zip` (ilçe eşlemesi için), `config/sehirler.json` (bbox ve alan türü, değişmedi)
- `models/profiller/*.json` (kategori kümeleri; yalnızca okundu)

## Çıktı
Hepsi git dışıdır (`features/*.parquet` ve `data/islenmis/` .gitignore kapsamında). Hücre sırası bütün tablolarda `h3_sakarya` ile aynı.

| Adım | Çıktı | Satır | Sütun |
|---|---|---|---|
| huff_calistir | `features/huff_sakarya.parquet` | 41.555 | 24 |
| huff_calistir, sonra izokron_piksel_calistir (aynı dosya güncellenir) | `features/izokron_nufus_sakarya.parquet` | 41.555 | 7 |
| ozellik_calistir | `features/h3_ozellikler_sakarya.parquet` | 41.555 | 20 |
| poi_market_haric_calistir | `features/poi_market_haric_sakarya.parquet` | 41.555 | 6 |
| ilce_calistir `--hucre-esle` | `data/islenmis/hucre_ilce_sakarya.parquet` | 41.555 | 4 |
| ilce_calistir `--hucre-esle` | `data/islenmis/ilce_kapsam_sakarya.csv` | 16 | 7 |
| kategori_ozellik_calistir | `features/kategori_10dk_sakarya.parquet` | 41.555 | 17 |

Sütun adları ve sırası İstanbul'daki aynı dosyalarla aynıdır (`h3_ozellikler` 20, `kategori_10dk` 17, `poi_market_haric` 6, `hucre_ilce` 4, `ilce_kapsam` 7 sütun). SHA-256 değerleri `gecici/sakarya-endeks/dogrulama_sonuc.json` içindedir.

Geçici dosyalar (`gecici/sakarya-endeks/`, git dışı): `calistir.py` (tools/ içindeki cli'yi `-I` ile çağıran sarmalayıcı), `sha.sh`, `sha_once.txt`, `sha_sonra.txt`, `ozet_huff.json`, `ozet_izokron_piksel.json`, `ozet_ozellik.json`, `ozet_kategori.json`, `cikti_poi_market_haric.txt`, `dogrula.py`, `dogrulama_sonuc.json`, `kenar_etkisi.py`, `pytest_tam.txt`.

## Ne yapıldı
Sıra İstanbul'daki gibi: huff (hücre tabanlı izokron + Huff) → piksel tabanlı izokron → özellik tablosu → POI market hariç → hücre-ilçe eşlemesi → kategori sayımları. Her araç özet çıktısındaki kendi sağlamasını geçti (hücre sayısı girdiyle aynı, NaN ve negatif 0, büyük yarıçapta toplam kaynak sayısına eşit, 20 hücrelik kaba kuvvet ve 100 hücrelik BallTree yeniden sayımında uyuşmazlık 0).

**Parametreler (hepsi İstanbul'daki değer; Sakarya için KALİBRE EDİLMEDİ):**
- Yürüme eşiği: hız 80 m/dk, dolaşım katsayısı 1,3. 5 dakika = 307,7 m, 10 dakika = 615,4 m. Kuş uçuşu; yol ağı, köprü ve eğim yok. Gerekçe: İstanbul'la aynı tanım, şehirler arası karşılaştırma ve profil tanımı değişmesin diye. Sakarya'da yürüme hızı ya da dolaşım ölçülmedi.
- Huff: alfa 1,8 (ana), 1,5 ve 2,0 duyarlılık; d_max 1.500 m, d_min 50 m, çekicilik 1. Alfa için dış kaynak ya da Sakarya verisiyle kalibrasyon yok (varsayılan; kalibre edilmedi). Üç format: indirim, süpermarket, mahalle market.
- Aday hücre kuralı (`aday_f5`, karar 24): ilçeli hücre ve (nüfus > 0 veya hücre içi POI > 0). Ayrıca `h3_ozellikler.aday` = nüfus > 0 (Faz 2 kuralı).
- Kategori sayımı: 10 dakikalık yarıçapta `taxonomy.primary` kümeleri, `models/profiller/*.json` içindeki "uretilecek" bileşenlerden (ulaşım dahil: bus_station, metro_station, train_station; Overture kaynaklı, İBB verisi yok). Profil dosyasına dokunulmadı.

**Kod değişikliği (tek):** `tools/ilce_calistir.py` İstanbul'a sabit kodlanmış değildi, ama `alan_turu = ilce_birlesimi` şehirde yalnızca bbox, `alan_<sehir>.gpkg` ve yapılandırmayı yazıyor; hücre-ilçe eşlemesini (`hucre_ilce_<sehir>.parquet`, `ilce_kapsam_<sehir>.csv`) yazmıyordu. Oysa `kategori_ozellik_calistir`, `bolge_birlestir` ve endeks araçları bu iki dosyayı okur. Eklenen `--hucre-esle` bayrağı yalnızca ilçe birleşimi şehirde çalışır: eşlemeyi ve kapsamı yazar; gpkg ve yapılandırmaya dokunmaz; var olan çıktının üzerine yazmaz (FileExistsError); ilçesiz hücre çıkarsa dosya yazmadan durur. İstanbul akışı (dikdörtgen) aynen duruyor. Önce 6 test yazıldı (kırmızı), sonra işlev yazıldı: `tests/test_ilce.py` (24 test geçti). Kapsama oranı yapılandırmadaki birleşim bbox'ına göre hesaplanır, bu yüzden 16 ilçenin tamamı "tam" çıkar (en küçük oran 0,999999999999999); bu bir tanım gereği tam kapsamdır, ölçülmüş bir veri kapsamı değildir.

**İstanbul'a özgü sabit kodlama taraması (A araçları):** altı çalıştırıcıda ve yardımcı modüllerde (`izokron`, `huff_aday`, `kategori_ozellik`, `poi_market_haric`, `ilce`, `mesafe`, `siralama`) "İstanbul", il kodu ya da bbox sabiti yok; yollar `sehir.py` üzerinden çözülüyor. Bulunan tek eksik yukarıdaki ilçe eşlemesiydi.

## Sakarya aday hücre sayısı
- **`aday_f5` (İstanbul'da aynı kuralla 18.071): Sakarya'da 22.849.** 22.752'si nüfuslu (aday > 0), 97'si nüfus 0 ve POI > 0 olan hücre (bunların 110 POI'si var). İlçesiz hücre 0, dolayısıyla "il dışı" ayrımı Sakarya'da etkisiz.
- `h3_ozellikler.aday` (nüfus > 0): Sakarya 22.752 (İstanbul 19.405).
- Hücre sayısı ve aday sayısı birbirine kıyaslanamaz: Sakarya tablosu 41.555 hücrenin %55'ini aday sayıyor, İstanbul %45'ini. Sakarya'da adayların çoğu çok az nüfuslu kırsal hücrelerdir (nüfus > 50 olan nüfuslu hücre yalnızca 3.140, bkz. `reports/sakarya-veri.md`).
- Bölge kuralı (res 8, en az 4 aday hücre) bakımından: `aday_f5` hücrelerinin ilçe başına dağılımı en az 552 (Karapürçek) ile en çok 2.882 (Akyazı) arasında; 16 ilçenin hepsinde en az 4 aday var. Bölge sayısı B bölümünde hesaplanır.

## Sakarya'da boş ya da çok seyrek kalan sütunlar
Boş sütun yok (hepsi en az bir pozitif değer içeriyor). Seyrek olanlar: "sıfır oranı" = sütunun 0 olduğu hücre payı; parantez içinde İstanbul. Aday = `aday_f5` (kategori) ya da nüfus > 0 (özellik).

| Sütun | Sakarya sıfır oranı, aday hücreler | İstanbul, aday hücreler | Sakarya toplam / en büyük |
|---|---|---|---|
| `kat10_*_ulasim` (kafe, ofis, yazılım; aynı küme) | %98,0 | %83,7 | 834 / 10 |
| `kat10_ticari_ofis_ofis_yogunlugu`, `kat10_yazilim_ofisi_diger_ofisler` (aynı küme) | %98,6 | %74,7 | 647 / 8 |
| `kat10_yazilim_ofisi_sektor_kumesi` | %98,2 | %71,5 | 966 / 17 |
| `kat10_yazilim_ofisi_universite` | %97,0 | %71,0 | 1.645 / 39 |
| `kat10_ticari_ofis_okul_universite` | %95,2 | %62,1 | 2.773 / 39 |
| `kat10_kafe_restoran_ofis_okul_yogunlugu` | %94,8 | %58,0 | 3.420 / 39 |
| `kat10_kafe_restoran_cekim_noktalari` | %92,3 | %51,0 | 5.237 / 53 |
| `kat10_yazilim_ofisi_kafe_ortak_calisma` | %91,1 | %47,7 | 11.560 / 141 |
| `kat10_kafe_restoran_kumelesme` | %85,9 | %38,4 | 24.800 / 276 |
| `rakip_10dk_indirim` | %99,4 | %94,9 | 164 / 3 |
| `rakip_10dk_supermarket` | %98,6 | %89,4 | 395 / 3 |
| `rakip_10dk_mahalle_market` | %90,2 | %50,0 | 8.863 / 37 |
| `poi_10dk` | %50,6 | %9,9 | 295.652 / 2.977 |

Ek gözlemler:
- **Ulaşım:** Kırpılmış Sakarya verisinde `metro_station` kaydı 0 (İstanbul 27; aracın uyarısı da bunu verdi), `train_station` 21 (İstanbul 112), `bus_station` 63 (İstanbul 483). Sakarya'da ulaşım bileşeni yalnızca otobüs durağı ve tren istasyonu kayıtlarından gelir, toplam 84 kaynak kayıt. Sütun kullanılabilir ama çok seyrek.
- **Ofis ve iş kümeleri:** `corporate_or_business_office` 54, `coworking_space` 9, `software_development` 48, `information_technology_company` 44 kayıt (İstanbul 1.402, 407, 1.986, 1.108). Yazılım ve ticari ofis profillerinin Sakarya'daki sayımları çok az kayda dayanır.
- **Huff (rakip yok payı):** Rakipli hücre payı düşük: 1.500 m içinde rakip bulunmayan hücre oranı indirim %98,2, süpermarket %96,6, mahalle market %83,0 (İstanbul %89,1, %81,8, %56,4). Beklenen pay (alfa 1,8) tam 1 olan hücre oranı indirimde %94,2, süpermarketde %90,3, mahalle markette %64,3 (İstanbul %50,8, %40,8, %13,7). Yani Huff payı Sakarya'da çoğu hücrede ayırt etmez; rakip sütunlarının kaynağı yalnızca 16 indirim, 38 süpermarket ve 875 mahalle market kaydıdır. Huff payının alfa 1,5 ve 2,0 ile alfa 1,8 arasındaki Spearman benzerliği yuvarlanınca 1,00 ve ilk 20 çakışması 1,00 (alfa duyarlılığı bu veride sıralamayı neredeyse hiç değiştirmiyor; çünkü pay çoğunlukla 1 ve 0 bağlı değerlerden oluşuyor).
- **Etiketsiz kayıt:** `taxonomy.primary` boş POI 824 (%2,8; İstanbul %3,3). Bu kayıtlar hiçbir kategori sayımına girmez.
- **Çekim sütunları** (`cekim_*`) boş değil; sıfır oranı tüm hücrelerde %0,7 (İstanbul %26,4), aday hücrelerde 0.

## Doğrulama
Kontrol komutu: `gecici/sakarya-endeks/dogrula.py` (yalnızca okur; sonuç `dogrulama_sonuc.json`).
- **Hücre sayısı:** yedi çıktıdan altısı 41.555 satır, girdiyle aynı; hepsinde `h3` benzersiz ve `h3_sakarya` ile aynı sırada. `ilce_kapsam` 16 satır (16 ilçe).
- **NaN ve negatif:** yedi çıktıda NaN 0, negatif 0.
- **Olasılıklar:** Huff payı en küçük 0,0, en büyük 1,0; pay > 1 olan hücre 0; satır toplamı en büyük sapma 7,8e-16. Çekim değerleri negatif değil.
- **Birimler:** nüfus kişi, mesafe metre (eşik 307,7 ve 615,4 m, d_max 1.500 m), Huff çekimi nüfus birimi; `nufus_10dk >= nufus_5dk` ihlali 0; `nufus_5dk >= hücre nüfusu` ihlali 0.
- **Çapraz tutarlılık:** `h3_ozellikler.aday` = nüfus > 0 (22.752, hücre hücre aynı); `h3_ozellikler.poi_10dk` = `poi_market_haric.poi_10dk` (hücre hücre aynı); `poi_market_haric` büyük yarıçapta toplam 28.144 (market hariç) ve 27.878 (gıda hariç), beklenenle aynı; `kategori_10dk.adm2_pcode` = `hucre_ilce.adm2_pcode` (hücre hücre aynı); ilçesiz hücre 0; ilçelere dağılan hücre toplamı 41.555.
- **Bağımsız yeniden sayım:** `ozellik_calistir` 20 hücrede kaba kuvvet haversine ile POI, rakip ve kaynak sütun uyuşmazlığı 0; `kategori_ozellik_calistir` 100 hücre BallTree ve 20 hücre kaba kuvvet uyuşmazlığı 0; `poi_market_haric` 20 hücre uyuşmazlığı 0 ve kopya kontrolü farkı 0.
- **Piksel izokron:** nüfus rasteri 276.628 piksel, toplamı 1.438.333 (bbox; poligon dışı komşu il parçalarını da içerir). Büyük yarıçapta toplam rasterla aynı. Raster kenarını taşan daire: 5 dakikada 22, 10 dakikada 63 hücre (bu hücrelerde sayım eksik kalabilir; hepsi bbox kenarındadır).
- **İstanbul SHA-256:** `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*` altında 76 dosya; başlangıç (`sha_once.txt`) ve bitiş (`sha_sonra.txt`) `diff` farkı yok. Başlangıç listesi 6.3 sonundaki listeyle de aynı.
- **İstanbul kayıt doğrulamaları (dosya yazmaz):** `ileriye_kayit --sehir istanbul --dogrula` DOĞRULAMA: TAMAM (14 dosya); `market_tek --sehir istanbul --dogrula` DOĞRULAMA: TAMAM (3 dosya). İstanbul SHA-256 listesi bunlardan sonra da aynı.
- **Kontroller:** `data/uygulama/kullanim/` boş (0 dosya). Git'e girecek dosyalar yalnızca `tools/ilce_calistir.py`, `tests/test_ilce.py` ve bu rapor; hücre kimliği listesi yok.
- **Testler:** `.venv/Scripts/python.exe -I -m pytest -q`: **1172 geçti, 0 başarısız** (1 uyarı; 6 dk 27 sn; uyarı kategori sayımının "POI verisinde bulunmayan kategori" bildirimi). Yeni 6 test `tests/test_ilce.py` içinde (24 test).
- **Ad taraması:** `.venv/Scripts/python.exe -I tools/ad_taramasi.py` sonucu "AD TARAMASI: TEMİZ (bulgu yok)".
- Proje dışına dosya yazılmadı. Pytest kendi geçici klasörünü kullandı (uydurma veri; kullanıcı istisnası).

## Bilinmeyenler ve riskler
- **Seyreklik İstanbul'dan çok yüksek.** Ulaşım, ofis ve yazılım sayımlarının %91-99'u aday hücrelerde sıfırdır. Bu sütunlardan türeyen endekslerde (B bölümü) çok sayıda hücre aynı değeri (bağlı sıra) alacak; yüzdelik ve sıra aralığı bu nedenle İstanbul'dakinden daha az ayırt edici olabilir. Bu, beklenti; ölçüm B'de yapılacak.
- **Kayıtlı mekân eksikliği bu tabloları doğrudan etkiler.** 6.3 sayısı: nüfus > 50 olan nüfuslu hücrelerin %32,2'sinde (İstanbul %9,0) POI kaydı yok. Sakarya'da gerçekte var olup Overture'da olmayan mekânlar sayılamaz; sıfır değerler "mekân yok" değil "kayıt yok" anlamına da gelebilir.
- **Kenar etkisi (nüfus):** `nufus_5dk` ve `nufus_10dk` ham piksel rasterından, poligon dışı pikselleri de katarak hesaplanır; POI ve market sayıları ise poligonla kırpıldığı için sınırın dışındaki mekânları saymaz. Aday hücrelerin 827'si (%3,6) poligon sınırına 615,4 m ya da daha yakın. Bu hücrelerde nüfus ve rakip/POI sayısı aynı alanı kapsamaz (sınır komşu illerle çevrili). Huff talep tarafı da yalnızca poligon içi hücre nüfusunu kullanır; komşu il pazarları modele girmez. Etkinin büyüklüğü ölçülmedi. Not: piksel tabanlı ve hücre tabanlı `nufus_10dk` toplamının oranı sınıra yakın adaylarda 1,42, içeridekilerde 1,46; İstanbul'da da 1,46 (iki yöntemin kendi farkı, kenara özgü değil).
- **Raster kenarı:** 63 hücre (10 dakika) raster sınırında; bu hücreler sınırın dışında kalan pikselleri sayamaz. Sayı küçük (%0,15), bölgeye etkisi ölçülmedi.
- **Huff:** rakip az olduğundan payın sıralayıcılığı zayıf (yukarıdaki oranlar); alfa seçimi sıralamayı değiştirmiyor ama bu, alfa'nın doğru olduğunu göstermez. Alfa kalibre edilmedi.
- **Sakarya'ya özgü kalibrasyon yok:** yürüme hızı, dolaşım katsayısı, alfa ve d_max İstanbul'dan alınmıştır. Şehirler arası aktarım yapılmadı.
- **B bölümü için engel (bu görevde çözülmedi, karar gerekir):**
  1. `tools/market_tek.py` satır 243-248: Sakarya'da bulunmayan üç İstanbul'a özgü girdiyi zorunlu tutar: `features/endeks_sakarya_market_<indirim|mahalle_market|supermarket>.parquet` (eski üç market biçimi; `endeks_calistir.py --is-turu market` üretir, görev dosyası market için bunu kullanmamayı söylüyor), `features/yerlesim_sakarya_market.parquet` (yerleşim modeli, yalnızca İstanbul) ve `models/market_bicim_inceleme_sakarya.json`. `girdi_denetle` bunlar yoksa durur. Bu dosyalar karşılaştırma amaçlı okunuyor; aracın karşılaştırma bölümünü Sakarya için atlayan parametreli bir yol ya da eski üç biçimin Sakarya için üretilmesi gerekir. Ben endeks ürettiğim sayılacağı için dokunmadım.
  2. `tools/market_tek.py` satır 50-51: `RAKIP_NOTU` sabiti İstanbul sayılarını ("75 kayıt", "3.593 mağaza") metne gömer. Sakarya'da yanlış sayı gösterir; `bolge_birlestir.py` rakip notunu veriden üretiyor (satır 490), ama `market_tek.py` raporu sabiti kullanıyor. Görev dosyası (rakip notu Sakarya verisinden gelmeli) ile uyumlu olmak için şehir parametreli yapılmalı.
  3. `models/profiller_v2/spor_salonu.json` içindeki `ozellik_dosyasi` alanları `..._istanbul.parquet` yoluna sabit; kodda okunmuyor (yalnızca üst veri), profil değişmedi. Sakarya özelliği `features/spor_salonu_ozellik_sakarya.parquet` olacak; üst veri alanı yanıltıcı kalır.
  4. `tools/kategori_ozellik_calistir.py` yalnızca `models/profiller/` altındaki profilleri okur; spor salonu sütunları (`kat10_spor_salonu_*`) `spor_salonu_endeks.py --hesapla` ile üretilir (B bölümü). İstanbul'da da böyle.
- İstanbul ile karşılaştırmalar `h3_istanbul` bbox tablosundan yapıldı (ilçesiz hücreler dahil); Sakarya'da ilçesiz hücre olmadığı için hücre oranı karşılaştırmaları tam benzer değildir.

## Denetim sonrası not (yönetici, 2026-12-22)
- Değerlendirici: KABUL (`reports/degerlendirme-faz6-sakarya-ozellik.md`).
- Yeni test sayısı yukarıda 6 yazıyor; değerlendiricinin sayımına göre 7.
- Kenar etkisindeki 827 sayısı nüfuslu aday hücreler için geçerli; `aday_f5` tanımıyla 830 çıkıyor. Sakarya raporunda hangi tanımın kullanıldığı yazılacak.
