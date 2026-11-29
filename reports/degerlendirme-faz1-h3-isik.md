Karar: KABUL

# Tur 2 (yeniden denetim): faz1-h3-isik, Düzeltme (ışık) 1 (yalnızca rapor metni)

Not: Dosya önekleri kullanıcı kararıyla faz2- yerine faz1- oldu. Bu dosyanın eski adı reports/degerlendirme-faz2-h3-isik.md.
Denetlenen: tasks/faz1-h3-isik-duzeltme1.md ve reports/hesaplama-h3-arac.md (8881 B, 14:13:43).

Kısa gerekçe: Tur 1'deki 5 düzeltme maddesinin hepsi raporun güncel bölümlerinde yapılmış. Eski ifadeler yalnızca tarihçe olarak işaretli satırlarda kalmış. Testler gerçek çıktıda geçiyor. Kod ve test dosyaları bu turda değişmemiş ve bağımsız yeniden hesap aynı sonucu veriyor.

## T2-1. Testler (gerçek çıktı)
- `python -m pytest -q` sonucu: `41 passed in 2.59s` (beklenen 41; artış test_viirs_cek'ten geliyor).
- `python -m pytest -q tests/test_h3_indirge.py` sonucu: `10 passed in 1.90s` (beklenen 10).
- Raporun 57-58. satırlarındaki "10 passed" ve "41 passed" ile aynı.

## T2-2. Kod ve test bu turda değişmedi mi
- tools/h3_indirge.py: 7316 B, mtime 13:53:23.86 (md5 862d8d13...).
- tests/test_h3_indirge.py: 8181 B, mtime 13:53:23.86 (md5 1c22990f...).
- Boyutlar ve zaman damgaları tur 1'de denetlediğim sürümle aynı. Düzeltme görevi 14:12:17'de yazılmış, dosyalar ondan önceki tarihte.
- İçerik kontrolü: tur 1'deki bağımsız doğrulama betiğini (scratchpad/isik_dogrula.py) yeniden çalıştırdım. Sonuç aynı:
  - 86 hücrede 0 uyuşmazlık.
  - NaN hücre 51 (beklenen 51).
  - min/ort/maks 3.7 / 44.8229 / 74.0.
  - Işıksız çıktı ve ışık sütunu atılmış ışıklı çıktı, tur 1 out_noisik ile aynı: True / True. Tur 2 çıktılarıyla aynı: True / True.

## T2-3. Tur 1'deki 5 madde (reports/hesaplama-h3-arac.md, güncel satır numaraları)

| # | Tur 1 maddesi | Güncel metin | Sonuç |
|---|---|---|---|
| 1 | Yöntem tanımı (eski satır 49) | Satır 52: "hücre merkezinin (h3.cell_to_latlng) düştüğü raster pikselinin değeri; raster dışı / nodata / NaN -> NaN (sütun `isik`)". "Ortalama alınır" ifadesi güncel bölümlerde yok (grep ile baktım). | düzeltilmiş |
| 2 | Hücre evreni (eski satır 50) | Satır 53: "bbox ... birleşim nüfus pikseli ya da POI düşen hücreler ... Işık rasteri evrene hücre eklemez." | düzeltilmiş |
| 3 | `[isik_ort]` → `[isik]` (eski satır 32) | Satır 35: `[isik]`. JSON'daki `isik_ort` anahtarının `isik` değerlerinin ortalaması olduğu ve tablo sütunu olmadığı ayrıca yazılmış. | düzeltilmiş |
| 4 | Doğrulama sayıları (eski satır 54-55) | Satır 57-58: 10 passed ve 41 passed, merkez örneklemesi testleri anlatılıyor. "9 / 23 / 38 passed" ve "ortalama elle hesapla" ifadeleri raporda hiç yok (grep ile baktım). | düzeltilmiş |
| 5 | Nodata satırı (eski satır 62) | Satır 65: "Işık NaN/nodata davranışı artık testlerle kapsanıyor". "Test edilmedi" ifadesi raporda yok (grep ile baktım). | düzeltilmiş |

- Raporun başına "Düzeltme (ışık) 1" tarihçe satırı eklenmiş (satır 3-4; görevin 6. maddesi).
- `isik_ort` geçen yerler yalnızca şunlar: satır 35 (JSON anahtarının açıklaması), satır 73 ("Eski: ... (`isik_ort`, kaldırıldı)" diye işaretli tarihçe) ve satır 75 (JSON anahtar listesi). Üçü de doğru.
- Satır 16'daki "ışık NaN testi bu turda yapılmadı" ifadesi "Düzeltme 1" tarihçe bölümünde duruyor. Kabul edilebilir.

## Kalan küçük not (engelleyici değil)
- Satır 60'ta "CLI yalnızca --help ile denendi" yazıyor. Bu ajanın kendi çalışması için doğru, ama değerlendirici CLI'yi sentetik veriyle uçtan uca çalıştırdı (bkz. Tur 1 Bölüm 2). Gerçek veriyle uçtan uca çalıştırma hâlâ yapılmadı.
- Tur 1'deki engelleyici olmayan öneriler hâlâ açık: ışık değerlerinin hepsi NaN çıkarsa JSON'a standart dışı `NaN` yazılması ve CRS denetiminin olmaması.

Rapor ve kodda ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/ altına yazılmadı; data/firma/ dokunulmadı.

## Kullanıcıya bakılacaklar (Tur 2)
1. Gerçek VIIRS rasterı üretildiğinde, h3 tablosunun JSON özetindeki isik_nan_oran ve isik_min/maks değerlerine göz atın. bbox içinde NaN oranı sıfıra yakın olmalı; tümü NaN ise JSON'da `NaN` görünür.
2. Faz 4 taslağında ışık bir bağlam değişkeni olarak sunulmalı: değerler bloklu, 1 VIIRS pikseli 1.4-1.6 hücreye karşılık geliyor.

---

# Tur 1 (önceki denetim, karar: RED)

# Değerlendirme: faz1-h3-isik (H3 aracında gece ışığı yöntemi), tur 1/2

Denetlenen: tasks/faz1-h3-isik.md, reports/hesaplama-h3-arac.md ("Değişiklik: ışık yöntemi" bölümü ve raporun güncel bölümleri), tools/h3_indirge.py (7316 B, 13:53:23), tests/test_h3_indirge.py (8181 B, 13:53:23).
Kapı: yok (araç görevi).

Kısa gerekçe: Kod ve testler görevle uyumlu ve bağımsız yeniden hesapla birebir doğrulandı. Nüfus ve POI sonuçları değişmedi. Ölçek sayıları doğru. RED kararının nedeni raporun güncel bölümleri: ışık yöntemini hâlâ eski haliyle anlatıyorlar ve yeni bölümle çelişiyorlar (Bölüm 6). Düzeltme yalnızca rapor metninde gerekiyor, kod değişikliği gerekmiyor.

## 1. Testler
- `python -m pytest -q` sonucu: `38 passed in 2.34s` (beklenen 38).
- `python -m pytest -q tests/test_h3_indirge.py` sonucu: `10 passed in 1.92s` (beklenen 10).
- Bu, faz1-h3-arac Tur 3'te not edilen "3 failed" durumunun çözüldüğünü de gösteriyor.
- Yeni ve güncellenen testler:
  - test_isik_hucre_merkezi_ornekleme: 0.005 derecelik piksel hücreden büyük. Her hücrenin merkez pikseli elle hesapla karşılaştırılıyor. Nodata pikseli NaN, raster dışındaki POI hücresi NaN, bbox hücrelerinin tamamı nodata dışında değer alıyor.
  - test_isik_json_ozeti
  - test_isik_yoksa_sutun_yok: hem `isik` hem `isik_ort` sütununun ve `isik_*` özet alanlarının yokluğunu denetliyor.
- Görevin 5. maddesindeki test şartları karşılanıyor.

## 2. Bağımsız yeniden hesap (scratchpad, CLI üzerinden)
Kendi ışık rasterımı hazırladım:
- 5x4 piksel, dikdörtgen piksel (0.006 x 0.005 derece), yani res-9 hücresinden büyük.
- Başlangıç noktası (28.955, 41.075). Bu yüzden bbox'ın (28.95 41.05 28.98 41.07) batı ve güney şeridini örtmüyor, kuzeyden ise taşıyor.
- Bir piksel nodata (-5), bir piksel NaN.
- Nüfus, POI ve market girdisi olarak faz1-h3-arac tur 1'deki sentetik verimi kullandım.
- Beklenen değeri araçtan bağımsız hesapladım: `floor((lng-x0)/dx)`, `floor((y0-lat)/dy)` ve `h3.cell_to_latlng`.

| Kontrol | Sonuç |
|---|---|
| CLI (`--isik` ile ve onsuz) | ikisi de rc=0 |
| 86 hücrenin `isik` değeri, merkezin düştüğü piksel değeriyle | 0 uyuşmazlık. 35 hücre değer aldı. 47 hücre raster dışında kaldı, 2 hücre nodata, 2 hücre NaN pikseline düştü; bu 51 hücrenin hepsi NaN |
| JSON özetindeki ışık alanları | isik_nan_hucre 51 (beklenen 51), isik_nan_oran 0.5930. min/ort/maks 3.7 / 44.8229 / 74.0; tablodan bağımsız hesapla aynı |
| `--isik` yokken | `isik` ve `isik_ort` sütunu yok. JSON'da `isik_*` anahtarı yok (yalnızca isik_var=false) |
| `--isik` varken `isik_ort` sütunu | yok |
| Aynı piksele düşen hücre merkezi sayısı | 1-3 (18 piksel). Bloklu yapı beklendiği gibi |

## 3. Nüfus ve POI değişmedi mi (DataFrame.equals)
- Yeni ışıksız çıktı, tur 1'deki out_noisik ile aynı: True.
- Yeni ışıklı çıktıdan `isik` sütunu atılınca, tur 1'deki out_noisik ile aynı: True. Yani ışık artık hücre evrenini ve diğer sütunları değiştirmiyor.
- Tur 2 çıktıları (t2_noisik, t2_varsayilan) yeni ışıksız çıktıyla aynı: ikisi de True.
- JSON: nüfus 14585.631820946932 (fark 0.0 %), POI 37/37, market 22/22, 86 hücre.
- Kod incelemesi: slug, `_raster_hucre`, `nufus_hucre`, POI/market ve evren fonksiyonları değişmemiş. Değişiklik `isik_hucre`, `tablo_olustur` ve JSON özetiyle sınırlı.

## 4. "Işık pikseli artık hücre evrenine hücre eklemiyor" kararı
Görevle tutarlı ve kabul edilebilir:
- Hücre merkezi örneklemesinde ışık hücreden piksele doğru okunuyor; piksel hücreye atanmıyor. Bu yüzden evren dışında kaybolabilecek bir ışık değeri yok.
- Orijinal evren kuralının amacı ("kenardaki hiçbir değer kaybolmaz") toplanan ya da sayılan büyüklükler için geçerliydi: nüfus ve POI. Bu kural nüfus ve POI için aynen korunuyor.
- faz1-h3-isik görevi "raster dışında kalan merkezler NaN" diyor. Bu da evrenin ışıktan bağımsız tanımlandığını varsayıyor.
- Sonuç: Tur 1'de 107 olan hücre sayısı (ışık pikselleri hücre ekliyordu) artık 86. Değişiklik raporun 72. satırında yazılı.
- Ancak 50. satırdaki genel evren tanımı ("bbox dışı nokta/piksel kaybolmaz") ışığın evrene katılmadığını belirtmiyor. Bölüm 6'daki madde 2 bununla ilgili.

## 5. Ölçek sayıları (bağımsız hesap; enlem 41.05, yerel hücre 0.11644 km²)

| Büyüklük | Rapor | Benim hesabım: küre (111320 m/derece) | Benim hesabım: WGS84 derece uzunlukları |
|---|---|---|---|
| Doğal 15″ piksel | 0.004167°, 350 x 464 m = 0.1622 km², 1.39 kat | 349.8 x 463.8 m = 0.1622 km², 1.39 kat | 350.3 x 462.7 m = 0.1621 km², 1.39 kat |
| scale=500 dışa aktarım | 0.004492°, 377 x 500 m = 0.1885 km², 1.62 kat | 0.004492° (500/111319.49), 377.1 x 500.0 m = 0.1885 km², 1.62 kat | 377.6 x 498.8 m = 0.1884 km², 1.62 kat |

- Sayıların hepsi doğru.
- tools/viirs_cek.py dışa aktarımı `scale: 500, crs: EPSG:4326` ile yapıyor (satır 27-28). Bu yüzden 0.004492° varsayımı aracın ayarıyla tutarlı.
- Gerçek VIIRS rasterı (data/ham/viirs/) henüz yok; denenmedi. Raporda bu durum bilinmeyen olarak yazılı.

## 6. Raporda bulunan hatalar
Bunlar raporun güncel bölümleri, tarihçe değil. Hepsi yeni "Değişiklik: ışık yöntemi" bölümüyle çelişiyor:
- **Satır 32 (Çıktı):** sütun listesinde hâlâ `[isik_ort]` yazıyor. Doğrusu `[isik]`.
- **Satır 49 (Ne yapıldı):** "Işık (opsiyonel): piksel merkezi hücreye atanıp ortalama alınır (`isik`, ...)" yazıyor. Bu yanlış: kod artık hücre merkezinin düştüğü pikselin değerini okuyor (tools/h3_indirge.py satır 52-67, 122-123). Rapor eski yöntemi yeni sütun adıyla anlatıyor. Faz 4'te yöntem bölümüne ve data/KUNYE.md'ye geçebilecek bir hata.
- **Satır 54-55 (Doğrulama):** "9 passed", "23 passed" ve "varken ortalama elle hesapla eşleşir" yazıyor. Güncel durum 10/38 passed ve merkez örneklemesi. Satır 73 ile çelişiyor.
- **Satır 62 (Bilinmeyenler):** "ışık rasterında nodata pikseli test edilmedi" yazıyor. Artık test ediliyor (test_isik_hucre_merkezi_ornekleme, `veri[1, 1] = nodata`). Bu satır eskimiş.

## Düzeltilecek maddeler (RED)
1. reports/hesaplama-h3-arac.md satır 49: ışık yöntemi hücre merkezi örneklemesi olarak yeniden yazılmalı. Önerilen metin: "her H3 hücresinin merkezinin (h3.cell_to_latlng) düştüğü pikselin değeri, en yakın komşu örneklemesi; raster dışı, nodata ve NaN olan merkezler NaN; sütun `isik`". "Ortalama" ifadesi çıkarılmalı.
2. Aynı rapor satır 50: evren tanımına "ışık rasterı evrene hücre eklemez; evren bbox hücreleri ∪ nüfus pikseli ve POI düşen hücrelerdir" eklenmeli.
3. Satır 32: `[isik_ort]` ifadesi `[isik]` olarak değiştirilmeli.
4. Satır 54-55: Doğrulama bölümü güncel ve elle düzenlenmemiş pytest çıktısıyla güncellenmeli (10 passed / 38 passed). Işık testinin tanımı merkez örneklemesine göre yazılmalı.
5. Satır 62: eskimiş "ışık NaN testi zayıf; nodata pikseli test edilmedi" satırı kaldırılmalı ya da güncellenmeli.

Kodda değişiklik gerekmiyor. Engelleyici olmayan öneriler:
- Bütün `isik` değerleri NaN çıkarsa (örneğin raster bbox ile hiç örtüşmüyorsa) isik_min/ort/maks NaN olur ve `json.dumps` standart dışı `NaN` yazar. Ya `None`'a çevrilmeli ya da veri-ajani bu durumu kontrol etmeli.
- JSON'daki `isik_ort` anahtarı (hücre değerlerinin ortalaması), eski `isik_ort` sütunuyla karıştırılabilir. Şimdilik bir not yeterli.
- Raster CRS denetimi hâlâ yok (açık iyileştirme olarak yazılı).

Rapor ve kodda ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/ altına yazılmadı; data/firma/ dokunulmadı.

## Kullanıcıya bakılacaklar
1. Işık değeri hücre düzeyinde bloklu: bir VIIRS pikseli hücreden 1.4-1.6 kat büyük ve aynı değer komşu 1-3 hücreye birden atanıyor. Faz 4'te ışığın hücre ayrımı yapan bir değişken olarak değil, kaba bir bağlam değişkeni olarak sunulduğunu kontrol edin.
2. Gerçek VIIRS rasterı (data/ham/viirs/viirs_2025_istanbul_bbox.tif) henüz yok. Üretildiğinde JSON'daki isik_nan_oran değerine bakın; bbox içinde bu oran sıfıra yakın olmalı.
3. faz1-h3-arac Tur 3'te not edilen kırmızı test durumu çözüldü (38 passed). Tablo üretimi bu görev KABUL alana kadar beklemeli.
