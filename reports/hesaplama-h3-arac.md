# hesaplama-h3-arac

## Düzeltme (ışık) 1
Yalnızca rapor metni (kod ve test değişmedi): ışık yöntemi tanımı hücre merkezi örneklemesine, hücre evreni tanımı (ışık rasteri hücre eklemez), sütun adı `[isik]`, Doğrulama sayıları (gerçek pytest çıktısı) ve eskimiş nodata satırı güncellendi.

## Düzeltme 2
Yalnızca rapor metni değişti (kod/test değişmedi). (1) Bilinmeyenler'deki "~0.6 M piksel" 720 000 piksel (1200 × 600) yapıldı. (2) 16.2 ile 17.8 piksel/hücre farkının yanlış nedeni ("bbox kenarı ve nodata/boş hücreler") kaldırıldı; doğru neden yerel hücre alanıdır. Komut: `python -I` ile h3.geo_to_cells(bbox 28.5 40.8 29.5 41.3, res 9) ve h3.cell_area(km^2):
```
hucre 40039 ort_km2 0.11644 min 0.11587 max 0.11699
kuresel_ort_km2 0.10533
yerel piksel/hucre 17.94 kuresel 16.23
```
Not: yerel oran burada küre yaklaşımlı piksel alanıyla (0.006490 km2) 17.94 çıktı; değerlendirici WGS84 piksel alanıyla (0.006484) 17.96 buldu. Fark yöntemdendir. 17.8 ölçümü ile uyumludur.

## Düzeltme 1
Değerlendirici RED verdi (tur 1/2): ölçek paragrafı 0.001 derecelik test pikseline ait sayıları yazıyordu (84 x 111 m, ~0.01 km2, ~10 piksel/hücre, ~0.6 M piksel). Düzeltildi: sayılar gerçek rasterdan kodla üretildi (aşağıda). Ayrıca `--geom-sutun` kaldırıldı, yerine `--poi-geom-sutun` ve `--market-geom-sutun` eklendi (tablo_olustur: poi_geom, market_geom) ve test yazıldı. CRS denetimi ve ışık NaN testi bu turda yapılmadı (Bilinmeyenler).

Ölçek hesabı (komut: `python -I -` ile rasterio ile yalnızca metadata okuma, h3.average_hexagon_area):
```
pikselDeg 0.00083333333 0.00083333333 orta_enlem 41.050000171799994
metre EW x NS 70.0 92.8 alan_km2 0.006489840407003423
piksel 1200 600 720000
h3_alan_km2 0.1053325134272067 piksel/hucre 16.230370366818043
```
Formül: EW = derece x 111320 x cos(enlem); NS = derece x 111320 (küre yaklaşımı). Değerlendiricinin yaklaşık değerleriyle uyumlu.

## Durum
Tamamlandı. Araç ve testler hazır; gerçek veri işlenmedi (veri-ajani'nin işi, tasks/faz1-h3-tablo.md).

## Girdi
Nüfus GeoTIFF (EPSG:4326, kişi/piksel), tüm POI GeoParquet, market POI GeoParquet (zincir, format), opsiyonel ışık GeoTIFF. Yollar ve sütun adları CLI argümanı. Gerçek dosyalar bu görev sırasında kontrol edilmedi.

## Çıktı
- tools/h3_indirge.py, tests/test_h3_indirge.py
- Betik çıktısı: parquet (h3, nufus, poi_toplam, market_toplam, market_zincir_*, market_format_*, [isik], lat, lng) ve stdout'a JSON kontrol özeti. JSON'daki `isik_ort` anahtarı `isik` değerlerinin ortalamasıdır (tablo sütunu değildir).

Kullanım:
```
python tools/h3_indirge.py \
  --nufus data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif \
  --poi data/ham/overture/places_istanbul_bbox_2026-11-18.parquet \
  --market data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet \
  --cikti <parquet_yolu> [--isik <isik.tif>] [--bbox 28.5 40.8 29.5 41.3] [--res 9]
```
Sütun adı argümanları: --poi-geom-sutun, --market-geom-sutun, --zincir-sutun, --format-sutun (varsayılan geometry, geometry, zincir, format). `--cikti` yolunu veri-ajani seçer.

## Ne yapıldı
- Önce test (sentetik, ağ yok), sonra fonksiyon, sonra pytest.
- Nüfus: nodata/NaN olmayan piksellerin merkezi h3.latlng_to_cell ile hücreye atanıp değerler toplanır; alan ağırlıklandırma yok, toplam korunur. Ölçek (gerçek rasterın metadata'sından kodla hesaplandı, aşağıdaki komut ve çıktı): piksel 0.00083333 derece (3 yay saniyesi); 41.05 derece enlemde yaklaşık 70.0 m (doğu-batı) x 92.8 m (kuzey-güney), alan 0.00649 km2; raster 1200 x 600 = 720 000 piksel; res-9 ortalama hücre alanı 0.10533 km2 (h3.average_hexagon_area), yani hücre başına teorik ortalama 16.2 piksel. Fark nedeni (kodla doğrulandı, Düzeltme 2): H3 hücre alanı konuma göre değişir; İstanbul bbox'ındaki res-9 hücrelerin yerel ortalama alanı 0.11644 km2'dir (küresel ortalama 0.10533 km2), bu da yerel olarak yaklaşık 17.9 piksel/hücre eder. İstanbul için geçerli değer 16.2 değil yaklaşık 18'dir; değerlendiricinin ölçtüğü 17.8 ile uyumludur. Piksel merkezi ataması hücre sınırındaki pikseli bölmez; toplam etkilenmez, hücre düzeyi nüfus yaklaşık değerdir (Faz 4 sınırlılığı; İstanbul için hücre başına yaklaşık 18 piksel).

- POI: nokta hücreye atanıp sayılır (poi_toplam, market_toplam). Zincir/format: slug'lanmış değerlere göre geniş sütunlar; boş/eksik değer "bilinmiyor". Farklı yazımlar aynı slug'a düşerse (örn. "ŞOK" ve "Sok") toplanır.
- Işık (opsiyonel): hücre merkezinin (h3.cell_to_latlng) düştüğü raster pikselinin değeri; raster dışı / nodata / NaN -> NaN (sütun `isik`, bkz. Değişiklik: ışık yöntemi). Argüman yoksa sütun yok.
- Hücre evreni: bbox poligonunu kapsayan res-9 hücreleri birleşim nüfus pikseli ya da POI düşen hücreler (bbox dışı nokta/piksel kaybolmaz). Işık rasteri evrene hücre eklemez. Değersiz hücrede sayımlar ve nüfus 0.
- Parametre: H3 res 9 görev tarafından verilmiş varsayılan; kalibre edilmedi (kalibrasyon konusu değil, ölçek seçimi).

## Doğrulama
- `python -m pytest -q tests/test_h3_indirge.py`: 10 passed (farklı geometri sütun adı; slug Türkçe; nüfus toplamı korunur, fark < 1e-6 %; POI/market sayıları; zincir ve format satır toplamı = market_toplam; ışık yokken `isik` sütunu ve özet alanları yok; ışık hücre merkezi örneklemesi elle hesapla eşleşir, nodata pikseli ve raster dışı hücre NaN; JSON ışık özeti tabloyla tutarlı; tüm kimlikler res 9 ve benzersiz; boş hücrede NaN yok).
- `python -m pytest -q` (tüm proje): 41 passed (model-ajani testleri ve test_viirs_cek dahil; gerçek çıktı).
- Betik her çalışmada JSON özetinde hücre sayısı, kaynak/tablo nüfus toplamı ve göreli fark, POI ve market toplamlarını verir; veri-ajani bunları kontrol etmeli. Birim: derece (koordinat), kişi, sayım; mesafe kullanılmıyor.
- CLI yalnızca --help ile denendi; uçtan uca CLI gerçek veriyle henüz çalıştırılmadı.

## Bilinmeyenler
- Gerçek dosyaların şeması değerlendirici tarafından kontrol edildi (nodata -99999, geometry/zincir/format var); ben kontrol etmedim.
- Açık iyileştirme: raster/POI CRS denetimi yok (EPSG:4326 varsayılıyor).
- Işık NaN/nodata davranışı artık testlerle kapsanıyor (nodata pikseli ve raster dışı hücre NaN).
- Market parquet'inde market olmayan POI veya bbox dışı nokta olursa sayıma girer (tasarım gereği evrene eklenir).
- POI dosyası nokta dışı geometri içerirse .x/.y hata verir.
- Belleğe tüm piksel/POI okunur; İstanbul bbox için (720 000 piksel, 1200 × 600) sorun beklenmez, ölçülmedi. Saf Python piksel döngüsü; değerlendirici 1200x600 rasterda 0.8 sn ölçtü.
- market_toplam, poi_toplam'ın alt kümesi olup olmadığı varsayılmadı; ayrı dosyalardan sayılır.

## Değişiklik: ışık yöntemi
Görev: tasks/faz1-h3-isik.md (kullanıcı kararı: gece ışığı H3 tablosuna girer).
- Eski: ışık pikselinin merkezi hücreye atanıp ortalama (`isik_ort`, kaldırıldı). Yeni: her H3 hücresinin MERKEZİNİN (h3.cell_to_latlng) düştüğü raster pikselinin değeri hücrenin ışık değeridir (en yakın komşu; rasterio.transform.rowcol). Raster dışı, nodata ve NaN merkezler NaN. Sütun adı `isik` (`isik_ort` yok); `--isik` verilmezse sütun hiç eklenmez. Nüfus ve POI yöntemi değişmedi.
- Gerekçe: VIIRS pikseli res-9 hücresinden büyük; piksel merkezi ataması hücrelerin önemli kısmını boş (NaN) bırakırdı. Ölçek (kodla, enlem 41.05, yerel hücre ortalaması 0.11644 km2): yerel 15 yay saniyesi piksel (0.004167 derece) 350 x 464 m = 0.1622 km2 (hücrenin 1.39 katı); EE'de `scale=500` ile dışa aktarılan TIFF için 500 m derece karşılığı 0.004492 derece, 377 x 500 m = 0.1885 km2 (1.62 katı). Aynı piksele birden çok hücre merkezi düşer; bu, ışığın hücre düzeyinde piksel çözünürlüğünde (kaba, bloklu) olduğu anlamına gelir.
- JSON özetine eklendi: isik_nan_hucre, isik_nan_oran, isik_min, isik_ort, isik_maks (hücre başına `isik` değerleri üzerinden). Hücre evreni artık ışık rasterından etkilenmez (ışık pikseli evren hücresi eklemez).
- Testler: 10 passed (`tests/test_h3_indirge.py`): büyük pikselli sentetik ışık rasteri (0.005 derece), her hücre için merkez pikseli elle hesapla eşleşir, nodata pikseli ve raster dışı hücre NaN, bbox hücrelerinin yarıdan fazlası değer alır, JSON özeti hücre tablosuyla tutarlı, `--isik` yoksa `isik` sütunu ve özet alanları yok. Tüm proje (güncel): 41 passed.
- Sınırlama: bilinmeyen: gerçek VIIRS rasteri bu araçla denenmedi. Açık iyileştirme: raster CRS denetimi yok (EPSG:4326 varsayılır).
