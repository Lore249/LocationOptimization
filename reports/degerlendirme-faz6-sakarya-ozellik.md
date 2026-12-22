Karar: KABUL

# Değerlendirme: Faz 6.4 A, Sakarya özellikleri (hesaplama-ajani)

Tarih: 2026-12-22. Değerlendirici. Görev: `tasks/faz6-sakarya-endeks.md` (A bölümü ve "Ortak çerçeve"). Denetlenen rapor: `reports/hesaplama-faz6-sakarya-ozellik.md`. Kapı listesi: `tasks/kapi-kontrol-listesi.md` Kapı 6 (A ile ilgili maddeler). Bu karar yalnızca A bölümünü kapsar. Kapı 6 geçmiş sayılmaz; kapıyı yalnızca kullanıcı geçirir.

Ajanın anlatımına dayanılmadı. Aşağıdaki sayılar kendi betiklerimle yeniden üretildi. Betikler proje araç işlevlerini (`tools/`) çağırmaz; haversine, sjoin, h3 ve raster okumayı kendileri yapar.
- `gecici/degerlendirme-sakarya-ozellik/bagimsiz.py`, sonucu `bagimsiz_sonuc.json`
- `gecici/degerlendirme-sakarya-ozellik/kirpik_ham.py`, sonucu `kirpik_ham_sonuc.json`

## 1. Aynı tanım (İstanbul ile)
| Madde | Kanıt | Sonuç |
|---|---|---|
| 615,4 m | `tools/izokron.py:9` `yurume_esigi_m(dakika, hiz_m_dk=80.0, dolasim=1.3)`; 10 dk = 800/1,3 = 615,38 m. Bütün çalıştırıcılar bu işlevi çağırıyor (`huff_calistir`, `izokron_piksel_calistir`, `ozellik_calistir`, `kategori_ozellik_calistir`, `poi_market_haric_calistir`). | Aynı |
| Huff alfa 1,8 ve d_max | `tools/huff_calistir.py:20-21`: `ALFALAR` 1,5/1,8/2,0; `D_MAX, D_MIN, CEKICILIK = 1500.0, 50.0, 1.0`. Bu dosyalarda en son değişiklik 6.3 commit'inde (ac5c13d) yapılmış; çalışma ağacında fark yok. | Aynı |
| aday_f5 kuralı | `tools/kategori_ozellik.py:85`: il içi ve (nüfus > 0 ya da poi_toplam > 0). Bağımsız yeniden hesapta da aynı kuralı kullandım (aşağıda). | Aynı |
| Kategori listeleri | `kategori_ozellik_calistir` kümeleri `models/profiller/*.json` içindeki "uretilecek" bileşenlerden okuyor. İstanbul da aynı klasörü kullanıyor. Profilleri kendi ayrıştırıcımla okudum: 12 sütun. `kategori_10dk` sütun adları ve sırası İstanbul dosyasıyla aynı (True). | Aynı |
| Siyasi kategori süzgeci | Süzgeç `tools/poi_cek.py:163-189`'da POI çekiminde uygulanıyor (`political_organization`, `political_party_office` ve ad süzgeci). `data/KUNYE.md` satır 27: Sakarya hamından 56 kayıt çıkarılmış. Satır 62: kırpılmış dosya bu süzülmüş hamdan üretilmiş. A araçları başka bir POI kaynağı okumuyor. | Aynı |
| Profil, ağırlık, config | `git status --short`: `config/` ve `models/` altında değişiklik yok. `models/profiller*/` izlenen dosyalar temiz. `data/islenmis/alan_sakarya.gpkg` değişiklik zamanı 2026-12-08 (dokunulmamış). | Değişmemiş |
| Sütun yapısı | huff 24, izokron 7, h3_ozellikler 20, poi_market_haric 6, kategori_10dk 17, hucre_ilce 4, ilce_kapsam 7. Yedisinin sütun adı ve sırası İstanbul'dakiyle aynı (True). | Aynı |

## 2. Bağımsız yeniden hesap
- **Çıktılar var ve boş değil:** beş `features/*_sakarya.parquet` ve `hucre_ilce_sakarya.parquet` 41.555 satır. `ilce_kapsam_sakarya.csv` 16 satır. Boyutlar 1,1 ile 5,4 MB arasında; CSV 1.275 bayt. Yedisi de `git check-ignore` ile git dışında.
- **Aday hücre:** kendi ilçe eşlemem (HDX `tur_admin2`, TUR054, 16 ilçe, geopandas sjoin) ve kendi h3 res 9 POI sayımımla (kırpılmış places):
  - `aday_f5` = **22.849**: dosyadakiyle aynı, hücre hücre fark 0.
  - Bunun 22.752'si nüfuslu, 97'si yalnızca POI'li (110 POI).
  - Yeniden saydığım `poi_toplam` ile h3 tablosu arasında fark 0.
  - İstanbul dosyasında `aday_f5` 18.071.
  - İlçe başına aday sayısı en az Karapürçek 552, en çok Akyazı 2.882; 16 ilçenin hepsinde 4 ya da daha çok aday var.
- **10 dakikalık nüfus ve kategori toplamı:** 9 hücrede kaba kuvvetle yeniden hesapladım. Seçim: 6 rastgele aday, poligon sınırına 3 m uzaklıkta 2 aday ve en yoğun aday. Her hücrede raster pikselleri, POI'ler ve 12 kategori kümesi tek tek sayıldı. `nufus_10dk`, `nufus_5dk`, `poi_10dk`, 12 kategori sütunu ve 3 rakip sütunu için uyuşmazlık **0**. Örnekler:
  - en yoğun hücre: nüfus 17.808,46 ve 17.808,46; poi 2.977 ve 2.977; kategori toplamı 573 ve 573;
  - bir ara hücre: 10.128,9 ve 10.128,9; 471 ve 471; 117 ve 117.
- **Huff:**
  - 9 pay sütununun hepsi [0, 1] aralığında; en küçük 0,0, en büyük 1,0. Aralık dışı 0, NaN 0.
  - Ara değerli 3 hücrede, mahalle market, alfa 1,8: kendi Huff hesabımla yeniden hesapladım. Talep 1.500 m içinde, d_min 50 m. Pay ve çekim 6 ondalıkta aynı. Örnek pay 0,92182 ve 0,92182; 0,154037 ve 0,154037.
  - Alfa 1,8'de indirim formatında payı 1 olan hücre oranı %94,19; rapor %94,2 diyor.
- **Hücre-ilçe eşlemesi:**
  - Dosyada ilçesiz hücre 0.
  - Bağımsız sjoin'de de ilçesiz 0.
  - Dosyayla ilçe kodu farkı 0 hücre; h3 sırası aynı.
  - Kapsam dosyasında 16 ilçenin hepsi "tam"; hücre toplamı 41.555.
- **Kırpılmış POI kullanıldı, ham kullanılmadı:**
  - Bütün hücrelerde `poi_10dk`'yı iki dosyayla ayrı ayrı saydım: kırpılmış (29.078) ve ham bbox (35.067).
  - İki sayım 84 hücrede farklı. Bu 84 hücrenin hepsinde dosya değeri kırpılmış sayımla aynı, ham sayımla eşleşen hücre 0. Bütün hücrelerde dosya = kırpılmış (41.555/41.555).
  - Mahalle market rakibinde ham ile kırpılmış 6 hücrede farklı; dosya 41.555 hücrede kırpılmış sayımla aynı.
  - Kodda da durum aynı: `ozellik_calistir`, `kategori_ozellik_calistir` ve `poi_market_haric_calistir` `sh.places_parquet`'i kullanıyor; `huff_calistir` ve `ozellik_calistir` `sh.marketler_parquet`'i. İkisi de `ilce_birlesimi` şehirde `data/islenmis/overture/` yolunu döndürüyor (`tools/sehir.py:129-141`).
  - Not: araçların docstring'lerinde hâlâ `_bbox_` yolu yazıyor. Bu yalnızca belge tutarsızlığı; sonuca etkisi yok.
- **Seyreklik (rapordaki tablodan örnekler):**
  - ulaşım sütunlarında aday_f5 içinde sıfır oranı %98,03 (rapor %98,0);
  - `poi_10dk` sıfır oranı nüfuslu hücrelerde %50,6 (rapor %50,6);
  - mahalle market rakibi %90,18 (rapor %90,2);
  - ofis yoğunluğu %98,56 (rapor %98,6);
  - metro_station 0, train_station 21, bus_station 63 kayıt (rapordakilerle aynı).
- **Raster kenarı:** daire raster kenarını taşan hücre 5 dakikada 22, 10 dakikada 63; rapordakilerle aynı.
- **Kenar etkisi:** poligon sınırına 615,4 m ya da daha yakın aday sayısı tanıma göre değişiyor:
  - nüfuslu adaylarda **827** (UTM 35N'de de 36N'de de);
  - `aday_f5` tanımıyla **830**.
  - Raporun yazdığı 827 nüfus > 0 tanımına göre (ajanın `kenar_etkisi.py` betiği). Raporda "aday" kelimesinin hangi tanımı kastettiği bu cümlede yazmıyor. Küçük fark; aşağıdaki B notlarında 1. madde.

## 3. Kod değişikliği
`git diff` ile yalnızca iki dosya değişmiş: `tools/ilce_calistir.py` (+48/-2) ve `tests/test_ilce.py` (+89).
- **Yeni işlev:** `birlesim_hucre_esle`. `alan_turu != "ilce_birlesimi"` ise `SehirHatasi` veriyor.
  - Var olan çıktı varsa `FileExistsError` veriyor ve üzerine yazmıyor.
  - İlçesiz hücre varsa hiçbir dosya yazmadan `IlceHatasi` veriyor.
  - gpkg ve yapılandırma yazan bir satırı yok.
- **İstanbul akışı:** `cli`'de yalnızca `if a.hucre_esle:` dalı eklenmiş; `dikdortgen` ve `birlesim_sehir` dalları aynı kalmış.
  - Tek yan etki: `except` satırına `FileExistsError` eklenmiş. Bu yalnızca hata çıktısının biçimini değiştirir, İstanbul çıktısına etkisi yok.
- **Testler (7 yeni test; raporda "6" yazıyor, fark önemsiz):**
  - dosyalar ve sütunlar;
  - ilçesiz hücrede durma ve yarım çıktı bırakmama;
  - üzerine yazmama;
  - ilçe sayısı ve alan türü denetimi;
  - bbox yoksa açık hata;
  - CLI bayrağı;
  - dikdörtgen şehirde reddetme.
  - Testler uydurma veriyle tmp_path'te çalışıyor; gerçek veri kullanmıyor.
- `config/sehirler.json` ve `alan_sakarya.gpkg` değişmemiş (bkz. bölüm 1).

## 4. İstanbul SHA-256
Aynı glob ile listeyi şimdi yeniden aldım: `gecici/degerlendirme-sakarya-ozellik/sha_simdi.txt`, 76 dosya. Karşılaştırma:
- `gecici/sakarya-veri/sha_once.txt` (6.3 başlangıcı) ile `diff`: fark yok.
- `gecici/sakarya-veri/sha_sonra2.txt` (6.3 sonu) ile: fark yok.
- `gecici/sakarya-endeks/sha_sonra.txt` (ajanın son listesi) ile: fark yok.

## 5. Sınırlılıklar raporda açık mı
| Sınırlılık | Raporda | Yer |
|---|---|---|
| Seyreklik oranları | Var | "Sakarya'da boş ya da çok seyrek kalan sütunlar" tablosu ve "Bilinmeyenler" 1. madde |
| Kenar etkisi (827) | Var | "Bilinmeyenler", kenar etkisi maddesi. Etkinin büyüklüğü ölçülmedi diye açıkça yazıyor. |
| Raster kenarı | Var | 63 hücre (10 dk), 22 hücre (5 dk) |
| "Kayıt yok" ile "mekân yok" | Var | "sıfır değerler 'mekân yok' değil 'kayıt yok' anlamına da gelebilir"; %32,2 ve %9,0 6.3'ten |
| Kalibrasyon İstanbul'dan | Var | "Parametreler (hepsi İstanbul'daki değer; Sakarya için KALİBRE EDİLMEDİ)" ve "Sakarya'ya özgü kalibrasyon yok" |
| İlçe kapsamı tanım gereği "tam" | Var | "bu bir tanım gereği tam kapsamdır, ölçülmüş bir veri kapsamı değildir" (en küçük oran 0,999999999999999; doğrulandı) |

Raporda ciro ya da satış tahmini yok, sıralama iddiası yok, siyasi veri yok. Huff "ilk 20 çakışması 1,00" bir duyarlılık ölçümüdür, sıralama iddiası değildir; nedeni de raporda açıklanmış (bağlı değerler).

## 6. B için açık sorunlar (ajanın listesi; kendim doğruladım)
1. **`tools/market_tek.py` satır 243-248 doğru.** `girdi_denetle` şu dosyaları zorunlu tutuyor: `inc_yol` (`models/market_bicim_inceleme_<sehir>.json`), `yer_yol` (`features/yerlesim_<sehir>_market.parquet`) ve üç `endeks_<sehir>_market_<format>.parquet`. Sakarya'da bunların hiçbiri yok; araç durur. Yönetici bunu görev dosyasındaki "B için yönetici kararları" 1. maddesiyle karara bağlamış.
2. **`market_tek.py` satır 50-51 doğru.** `RAKIP_NOTU` "İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor." diyor. Kullanıldığı yerler: satır 284 (özet JSON `uyari`), 384, 409 ve 495 (rapor). Ayrıca `geriye_test_market_tek.py:494` ve `kapi5_gorsel_2.py:47`. `bolge_birlestir.py:490` ise notu veriden üretiyor (doğrulandı).
3. **`models/profiller_v2/spor_salonu.json` doğru.** Satır 21, 36, 51, 66 ve 81'de `ozellik_dosyasi` `..._istanbul.parquet` yolunu gösteriyor. `grep -rn ozellik_dosyasi tools/ app/` hiçbir sonuç vermedi; alan kodda okunmuyor, yalnızca üst veri.
4. **Ek bulgu (ajanın listesinde yok, B ve C için):** `market_tek.py:46-48` `KARAR_48` metni "Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi" cümlesini içeriyor. Bu İstanbul'a özgü bir sınama sonucu ve `market_tek.py:499`'da rapora yazılıyor.
   - Sakarya market çıktısında bu cümle olduğu gibi geçerse karar 59 ve 60'a aykırı olur: İstanbul sınaması Sakarya için geçerliymiş gibi görünür.
   - Görev C.7'deki "istasyon" yasağına da aykırı olur.
   - B'de şehre göre ele alınmalı.
5. Kontrol ettim, sorun yok: `endeks_calistir.kaynak_ad_duzelt` 39 İstanbul ilçesi için elle denetlenmişti. Sakarya'nın 16 ilçesinde Türkçe adları doğru veriyor (ör. Adapazarı, Karapürçek, Söğütlü, Taraklı).

## 7. Testler, tarama, kayıtlar, git
- **Tam pytest** (`.venv/Scripts/python.exe -I -m pytest -q -p no:cacheprovider`): **1172 passed, 1 warning in 392.25s**. Çıktı `gecici/degerlendirme-sakarya-ozellik/pytest_tam.txt`. Uyarı "POI verisinde bulunmayan kategori", beklenen bir bildirim.
- **Ad taraması** (`tools/ad_taramasi.py`): "AD TARAMASI: TEMİZ (bulgu yok)"; 474 tekil ad tarandı.
- **Kayıt doğrulamaları:**
  - `ileriye_kayit --sehir istanbul --dogrula`: "kontrol edilen dosya: 14 … DOĞRULAMA: TAMAM".
  - `market_tek --sehir istanbul --dogrula`: "kontrol edilen dosya: 3 … DOĞRULAMA: TAMAM".
  - Bu iki çalıştırmadan sonra `git status`'ta yeni değişiklik çıkmadı.
- **`data/uygulama/kullanim/`:** boş (0 dosya).
- **Git'e girecek dosyalar:** `git status --short`:
  - ajanın dosyaları `tools/ilce_calistir.py`, `tests/test_ilce.py` ve `reports/hesaplama-faz6-sakarya-ozellik.md`;
  - ayrıca yöneticinin denetim sırasında güncellediği `tasks/faz6-sakarya-endeks.md` ("B için yönetici kararları" bölümü).
  - Üç ajan dosyasında H3 kimliği deseni (`8` ile başlayan 15 onaltılık karakter) aranınca sonuç çıkmadı. İşletme adı yok (ad taraması TEMİZ).
- `data/firma/` açılmadı. Denetlenen araçlarda ve ajanın geçici betiklerinde "firma" geçmiyor. OSM kullanılmamış.

## 8. Kapı 6 kontrol listesi (A ile ilgili maddeler)
| Madde | Durum | Kanıt |
|---|---|---|
| `python -m pytest -q` geçiyor | Karşılandı (şimdilik) | 1172 geçti |
| Ciro ve siyasi veri yok | Karşılandı (A için) | Rapor taraması; siyasi süzgeç `poi_cek.py:163`, KUNYE satır 27 ve 62 |
| Sakarya: POI kapsam eksikliği raporlanmış | Kısmen (A raporunda %32,2 ve %9,0 var; nihai yer `reports/sakarya-rapor.md`, B) | A raporu "Bilinmeyenler" 2. madde |
| Sakarya: yaya akışı "yapılamadı", aktarım "yapılamadı", "Henüz sınanmadı" etiketi ve notlar | A kapsamında değil (B ve C) | A'da vekil ya da uydurma veri yok; İstanbul sınama sonucu Sakarya'ya taşınmamış |
| data/firma uygulamaya girmiyor | A için karşılandı | Yukarıda |
| Uygulama, sade arayüz, etiketler, jargon testleri | A kapsamında değil | C bölümünde denetlenecek |

Kapı 6 bu denetimle geçmiş sayılmaz.

## Gerekçe
A'da istenen altı adım, İstanbul ile aynı araç, parametre ve tanımlarla çalışmış. Bunu şu kanıtlar gösteriyor:
- Aday sayısı (22.849), ilçe eşlemesi, 10 dakikalık nüfus, kategori, rakip sayıları ve Huff payı bağımsız hesapta birebir tuttu.
- Kırpılmış POI dosyasının kullanıldığı veriyle kanıtlandı (ham ile kırpılmışın ayrıldığı 84 hücrenin hepsinde dosya = kırpılmış).
- İstanbul SHA listesi değişmedi.
- Testler geçti; ad taraması temiz.

Bulduğum farklar küçük ve sonucu değiştirmiyor: test sayısı 6 değil 7; kenar aday sayısı tanıma göre 827 ya da 830; docstring'lerde eski `_bbox_` yolu. Bunlar RED gerekçesi değil.

**B için notlar (düzeltme şartı değil):**
1. `reports/sakarya-rapor.md`'de kenar etkisi sayısının hangi aday tanımına göre olduğu yazılsın: nüfus > 0 için 827, `aday_f5` için 830.
2. `market_tek.py` `KARAR_48` metnindeki İstanbul istasyon sınaması cümlesi Sakarya çıktısına girmesin (bölüm 6, madde 4).
3. `RAKIP_NOTU` ve `girdi_denetle` için yöneticinin görev dosyasındaki 1. ve 2. kararı uygulansın; İstanbul çıktısının değişmediği testle gösterilsin.

## Geçici dosyalar (bu denetim; git dışı, `gecici/degerlendirme-sakarya-ozellik/`)
`bagimsiz.py`, `bagimsiz_sonuc.json`, `kirpik_ham.py`, `kirpik_ham_sonuc.json`, `sha_simdi.txt`, `pytest_tam.txt`. Proje dışına dosya yazılmadı (pytest `-p no:cacheprovider` ile çalıştırıldı; kendi geçici klasörünü yalnızca uydurma test verisi için kullandı).

## Kullanıcıya bakılacaklar
1. Sakarya'da ofis, yazılım ve ulaşım sayımları aday hücrelerin %91-99'unda sıfır. Mahalle marketinde Huff payı hücrelerin %64'ünde tam 1. B sonuçlarında bu yüzden çok sayıda eşit değer ve geniş sıra aralığı beklenir.
2. Sınıra yakın yaklaşık 830 aday hücrede (komşu illere bakan ilçe kenarları) nüfus komşu ili de sayıyor, mekânlar ise yalnızca Sakarya içinden sayılıyor. Bu kenarlardaki bölgeleri haritada gözle kontrol edin.
3. İlçe kapsamının "16 ilçe tam" çıkması tanım gereğidir; Sakarya'da kayıtlı mekân verisinin daha eksik olduğu anlamına gelen %32,2 bu "tam" ifadesiyle karıştırılmamalı.
