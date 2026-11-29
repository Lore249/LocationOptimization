Karar: KABUL

# Tur 3 (yeniden denetim): faz1-h3-arac, Düzeltme 2 (yalnızca rapor metni)

Denetlenen dosyalar: tasks/faz1-h3-arac-duzeltme2.md, reports/hesaplama-h3-arac.md ("Düzeltme 2" bölümü). Kod ve testlerin durumuna da bakıldı.

Karar kapsamı: Bu karar yalnızca düzeltme 2'yi, yani iki metin düzeltmesini kapsar. Kod ve testler kabul edilmiş tur 2 durumuyla değerlendirildi. Aşağıdaki T3-1'de anlatılan, araçla testler arasında şu an süren uyuşmazlık başka bir görevin (faz1-h3-isik) yarım kalmış işidir ve bu kararın kapsamında değildir. Yine de bu uyuşmazlık nedeniyle tools/h3_indirge.py şu haliyle veri-ajani'ye verilmemeli.

## T3-1. Testler ve dosya durumu
- `python -m pytest -q` sonucu: `3 failed, 35 passed in 2.68s`. `python -m pytest -q tests/test_h3_indirge.py` sonucu: `3 failed, 7 passed in 2.62s`. Başarısız testler:
  - test_isik_yoksa_sutun_yok: `assert not any(k.startswith("isik_") for k in ozet)` satırı sağlanmıyor.
  - test_isik_hucre_merkezi_ornekleme: tablo `isik` sütunu bekliyor, araç hâlâ `isik_ort` üretiyor.
  - test_isik_json_ozeti: `KeyError: 'isik'`.
- Nedeni: tests/test_h3_indirge.py 13:53:12'de değiştirilmiş (8197 B). Bu, tasks/faz1-h3-isik.md dosyasının oluşturulmasından (13:52:35) hemen sonraya denk geliyor. Testlerde ışık yöntemi için yeni hücre merkezi örneklemesi, `isik` sütunu ve `isik_nan_hucre`/`isik_min` gibi alanlar bekleniyor. tools/h3_indirge.py ise değişmemiş: son değişiklik 13:39:08 (6294 B), ilk 95 satırın md5 değeri tur 1/2 ile aynı (4b36e53a...). Yani testler ışık görevi için önceden yazılmış, ama o göreve ait kod henüz yazılmamış. Düzeltme 2'yi yapan ajanın raporundaki "kod/test değişmedi" ifadesi kendi işi için doğru.
- Işık dışındaki 7 test (slug, nüfus toplamı, POI/market sayıları, zincir/format satır toplamı, res 9, boş hücre, farklı geometri sütunu) geçiyor. Projenin geri kalanı 35 passed.
- Not: Düzeltme 2 bölümünde yeni bir pytest çıktısı yok. Doğrulama bölümündeki "9 passed / 23 passed" sayıları tur 2'den kalma ve şu anki duruma uymuyor (bkz. Kullanıcıya bakılacaklar 1).

## T3-2. Eski ölçek sayıları
`grep "0\.6 M|84 x 111|0\.01 km|10 piksel|bbox kenar|nodata/boş"` aramasında eşleşmeler yalnızca tarihçe satırlarında çıktı: satır 4 (Düzeltme 2 açıklaması) ve satır 13 (Düzeltme 1 tarihçesi).
- Güncel bölümlerde eski sayı yok.
- Bilinmeyenler satır 65 artık "720 000 piksel, 1200 × 600" diyor.
- Satır 46: 70.0 x 92.8 m, 0.00649 km², 720 000 piksel, 0.10533 km², teorik 16.2, yerel yaklaşık 17.9 ya da yaklaşık 18. Hepsi tutarlı.

## T3-3. Farkın nedeni: bağımsız yeniden hesap
Yanlış neden ("bbox kenarı ve nodata/boş hücreler") güncel metinden çıkarılmış. Doğru neden (yerel hücre alanı) komut ve çıktısıyla rapora yazılmış (satır 4-10, 46).

| Büyüklük | Ajan | Benim hesabım | Sonuç |
|---|---|---|---|
| bbox res-9 hücre sayısı (geo_to_cells) | 40039 | 40039 | eşit |
| Yerel ortalama / en küçük / en büyük alan (km²) | 0.11644 / 0.11587 / 0.11699 | 0.11644 / 0.11587 / 0.11699 | eşit |
| Küresel ortalama alan (km²) | 0.10533 | 0.10533 | eşit |
| Yerel piksel/hücre, küre piksel alanıyla (0.006490 km²) | 17.94 | 17.94 | eşit |
| Yerel piksel/hücre, WGS84 piksel alanıyla (0.006484 km²) | 17.96 olarak anılıyor | 17.96 | eşit |
| Teorik piksel/hücre (küresel ortalama, küre) | 16.23 | 16.23 | eşit |

Yöntem farkıyla ilgili açıklama doğru. 17.94 ile 17.96 arasındaki fark yalnızca piksel alanının nasıl hesaplandığından geliyor. Küre yaklaşımında bir derece kuzey-güney 111320 m alınıyor ve 92.8 m çıkıyor; WGS84 meridyen derecesiyle 92.5 m çıkıyor. Bu, piksel alanında yaklaşık %0.1 fark demek ve sonuç için önemsiz. Ölçülen 17.8 değerinin yerel teorik değerden biraz düşük olması kenar hücrelerinden geliyor (40412 hücre ile 40039 hücre). Ajan bu ayrıntıyı yazmamış ama yazdığı hiçbir şey yanlış değil.

## T3-4. Kod ve test değişikliği
- tools/h3_indirge.py: Bu turda değişmemiş (mtime 13:39:08, tur 2 öncesi).
- tests/test_h3_indirge.py: Bu turda değişmiş, ama değişiklik düzeltme 2'nin değil faz1-h3-isik görevinin işi (bkz. T3-1). Koordinatörün notu da bu yönde. Işık değişikliği koda geçtiğinde ayrı denetlenecek.

Rapor ve kodda ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/ altına yazılmadı; data/firma/ dokunulmadı.

## Kullanıcıya bakılacaklar (Tur 3)
1. Test paketi şu an kırmızı: tests/test_h3_indirge.py'de 3 ışık testi başarısız. Bunlar faz1-h3-isik için önceden yazılmış testler; kodu henüz yazılmadı. Bu görev kapanıp denetimden geçmeden veri-ajani tabloyu üretmemeli. Faz 4 öncesinde reports/hesaplama-h3-arac.md'deki Doğrulama sayılarının (9/23 passed) ve ışık satırının (`isik_ort`, satır 49) güncellendiğini kontrol edin.
2. Faz 4 taslağında hücre başına piksel sayısı İstanbul için yaklaşık 18 (yerel) olarak yazılmalı, 16.2 (küresel) değil.
3. Zincir yazım farkları ("ŞOK" ile "Şok Market") ayrı sütun üretiyor. Gerçek marketler dosyasındaki `zincir` değerlerinin tek biçime getirildiğine bakın.

---

# Tur 2 (önceki denetim, karar: RED)


Denetlenen dosyalar: tasks/faz1-h3-arac-duzeltme1.md, reports/hesaplama-h3-arac.md ("Düzeltme 1" bölümü), tools/h3_indirge.py, tests/test_h3_indirge.py.

Kısa gerekçe: Kod tarafı KABUL düzeyinde. Testler geçiyor, ayrı geometri sütunu argümanları çalışıyor, sonuçlar tur 1 çıktılarıyla birebir aynı ve gerileme yok. RED kararı yalnızca rapor metnindeki iki hatadan kaynaklanıyor: zorunlu düzeltme 1 tam uygulanmamış ve rapordaki bir neden açıklaması yanlış. İkisi de yalnızca metin değişikliği gerektiriyor, kod değişikliği gerekmiyor.

## T2-1. Testler
- `python -m pytest -q` sonucu: `23 passed in 2.20s`. Buna test_nufus_cek ve test_poi_cek de dahil, ikisi de geçti.
- `python -m pytest -q tests/test_h3_indirge.py` sonucu: `9 passed in 1.95s`. Yeni test `test_poi_ve_market_farkli_geometri_sutunu` (satır 140-149): POI dosyasının geometri sütunu geom_a, market dosyasınınki geom_b olduğunda poi ve market toplamları 5/5 çıkıyor. Raporda yazan 9 ve 23 ile aynı.

## T2-2. Ölçek sayıları: bağımsız yeniden hesap
Kaynak: gerçek rasterın yalnızca metadata'sı (data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif).

| Büyüklük | Rapor | Benim hesabım | Sonuç |
|---|---|---|---|
| Piksel (derece) | 0.00083333333 | 0.00083333333 x 0.00083333333 | eşit |
| Orta enlem | 41.05 | 41.0500 | eşit |
| Doğu-batı x kuzey-güney (m) | 70.0 x 92.8 (küre, 111320) | küre: 70.0 x 92.8; WGS84 derece uzunluklarıyla: 70.1 x 92.5 | uyumlu (fark %0.3, yöntem farkı) |
| Piksel alanı (km²) | 0.00649 | küre 0.006490; WGS84 0.006484 | eşit |
| Toplam piksel | 1200 x 600 = 720 000 | 720 000 | eşit |
| res-9 ortalama alan (km²) | 0.10533 | 0.1053325 (h3.average_hexagon_area) | eşit |
| Piksel/hücre (teorik, küresel ortalama) | 16.2 | 16.25 | eşit |

**16.2 ile 17.8 arasındaki fark.** Bu fark "araştırılmadı" diye bırakılmış. Asıl sorun şu: rapor farka bir neden de yazıyor ve o neden yanlış. Rapordaki cümle: "hücre sayısı bbox kenarında ve nodata/boş hücrelerde farklı olduğundan oran sapar". Bu cümleyi kendim sınadım:
- 17.8 ölçümünü yaptığım sentetik rasterda hiç nodata yoktu ve bütün pikseller doluydu. Yani nodata ya da boş hücre bu farkın nedeni olamaz.
- Kenarda kısmen kalan hücreler hücre sayısını artırır, piksel/hücre oranını ise düşürür. Ölçümde 40412 hücre vardı, bbox merkez içerme hücresi sayısı 40039. Kenar etkisi oranı 16.2'nin üstüne değil altına çeker.
- Asıl neden yerel hücre alanı. H3 hücre alanı konuma göre değişir. İstanbul bbox'ındaki 40039 res-9 hücresinin `h3.cell_area` ortalaması 0.11644 km² (en küçük 0.11587, en büyük 0.11699). Küresel ortalama ise 0.10533 km². Yerel ortalamayla hesaplanan oran 0.11644 / 0.006484 = 17.96 piksel/hücre. Bu değer 17.8 ölçümüyle uyuşuyor; aradaki küçük fark kenar hücrelerinden geliyor.
- Değerlendirme: Görev 16.2 için küresel ortalama alanı istemişti ve bu sayı kendi içinde doğru. Ama farka verilen neden yanlış, ve İstanbul için doğru değer yaklaşık 18 piksel/hücre (yerel hücre alanı yaklaşık 0.116 km²). Faz 4 taslağına girebilecek bir metinde yanlış bir neden, sınırlılık notu olarak kabul edilemez. "Araştırılmadı" demek tek başına kabul edilebilirdi; yanlış neden yazmak kabul edilemez.

**Düzeltme 1 tam uygulanmamış.** reports/hesaplama-h3-arac.md satır 56 (Bilinmeyenler) hâlâ "İstanbul bbox için (~0.6 M piksel)" diyor. Tur 1'deki madde 1 ve düzeltme görevindeki madde 1 bu ifadenin 720 000 olarak değiştirilmesini açıkça istiyordu. Ana paragraf (satır 37) düzeltilmiş, bu satır unutulmuş.

## T2-3. Ayrı geometri sütunlarıyla CLI (tur 1 sentetik verisiyle)
- POI geometrisi `konum`, market geometrisi `geom` adıyla yeniden yazıldı. Çalıştırma `--poi-geom-sutun konum --market-geom-sutun geom` ile yapıldı; ışıksız ve ışıklı iki çalıştırma da rc=0 ile bitti ve KeyError oluşmadı.
- JSON çıktısı: kaynak ve tablo nüfusu 14585.631820946932, fark 0.0 %, POI 37/37, market 22/22, hücre sayısı 86 (ışıksız) ve 107 (ışıklı). Tur 1 ile aynı.
- `DataFrame.equals` karşılaştırması: t2_noisik = out_noisik (86x19), t2_isik = out_isik (107x20), varsayılan argümanlarla yapılan çalıştırma = out_noisik. Üçü de True.
- scratchpad'deki dogrula.py tekrar çalıştırıldı: hücre bazlı nüfus, POI ve market eşleşmeleri, zincir/format satır toplamı, hücre evreni ve ışık ortalaması kontrollerinin hepsi geçti.

## T2-4. Gerileme kontrolü
- tools/h3_indirge.py'nin 1-95. satırları (slug, raster, POI ve evren fonksiyonları) değişmemiş. Değişiklik tablo_olustur imzası ve argparse kısmıyla sınırlı.
- Eski `--geom-sutun` argümanı artık "unrecognized arguments" hatası veriyor. tasks/ ve tools/ altında bu argümana başka bir referans yok (grep ile baktım). tasks/faz1-h3-tablo.md de onu kullanmıyor.
- tablo_olustur'un konumsal argüman sırası değişti: `res`ten sonra artık `poi_geom, market_geom` geliyor. Projede bu fonksiyonu konumsal argümanla çağıran başka kod yok; testler anahtar kelimeyle çağırıyor. Risk düşük.
- CRS denetimi ve ışık NaN testi, görevin istediği gibi Bilinmeyenler'e "açık iyileştirme" olarak yazılmış.

## Düzeltilecek maddeler (Tur 2 RED)
1. reports/hesaplama-h3-arac.md satır 56: "(~0.6 M piksel)" ifadesi "720 000 piksel (1200 x 600)" olarak değiştirilmeli.
2. reports/hesaplama-h3-arac.md satır 37: 16.2 ile 17.8 arasındaki farkın nedeni düzeltilmeli. "bbox kenarı ve nodata/boş hücreler" ifadesi çıkarılmalı. Yerine şu yazılmalı: H3 res-9 hücre alanı konuma göre değişir, İstanbul bbox'ında yerel ortalama yaklaşık 0.116 km² (h3.cell_area ile ölçülür), bu da yaklaşık 18 piksel/hücre eder. Bu değer komut ve çıktısıyla rapora konmalı. Hücre düzeyi sınırlılığında İstanbul için bu yerel değer kullanılmalı.

Not (yönetici için): Bu, 2. ve son tur. İki madde de yalnızca rapor metninde ve birkaç dakikalık iş; araç (tools/h3_indirge.py) ile testler bu turda kabul edilebilir durumda. CLAUDE.md'ye göre bundan sonraki adımı kullanıcı seçer.

Rapor ve kodda ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/ altına yazılmadı; data/firma/ dokunulmadı.

## Kullanıcıya bakılacaklar (Tur 2)
1. Hücre başına piksel sayısı İstanbul için yaklaşık 18, küresel ortalamayla 16.2. Faz 4 taslağında hangisinin yazıldığını kontrol edin (doğrusu yerel değer).
2. Zincir yazım farkları ("ŞOK" ile "Şok Market") ayrı sütun üretiyor. Gerçek marketler dosyasındaki `zincir` değerlerinin tek biçime getirildiğine bakın.
3. data/ham/overture/_deneme.parquet places dosyasıyla aynı boyutta. Bu dosyanın tutulup tutulmayacağına siz karar verin.

---

# Tur 1 (önceki denetim, karar: RED)

# Değerlendirme: faz1-h3-arac (H3 indirgeme aracı)

Denetlenen: tasks/faz1-h3-arac.md, reports/hesaplama-h3-arac.md, tools/h3_indirge.py, tests/test_h3_indirge.py.
Kapı: yok (araç görevi). Denetim görev dosyasındaki başarı ölçütleri ve yöntem şartlarına göre yapıldı.

Kısa gerekçe: Araç doğru çalışıyor. Bağımsız yeniden hesapta nüfus toplamı, hücre bazlı nüfus, POI/market sayıları, zincir/format satır toplamları, ışık ortalaması ve hücre evreni birebir tuttu. Ancak görevin raporda açıkça istediği "100 m piksel ile res-9 hücre ölçek ilişkisi" yanlış sayılarla yazılmış. Bu sayılar reports/ altında durduğu için Faz 4 taslağına olduğu gibi geçebilir. Düzeltme yalnızca rapor metninde gerekiyor, kodda gerekmiyor.

## 1. Testler
- `python -m pytest -q` sonucu: `22 passed in 1.82s`. Bu sayıya model-ajani'nin tests/test_nufus_cek.py ve tests/test_poi_cek.py dosyaları da dahil. Bu çalıştırmada ikisi de geçti; kararı etkilemiyor.
- `python -m pytest -q tests/test_h3_indirge.py` sonucu: `8 passed in 1.79s`. Raporda yazan "8 passed" ve "22 passed" ile aynı.
- Testlerin kapsadığı konular: slug (ŞOK, BİM, mahalle market, boş değer ve None), nüfusun nodata pikseli hariç korunması, POI/market sayıları (bbox dışı nokta dahil), zincir/format satır toplamı = market_toplam, ışık verilmezse sütunun olmaması, ışık verilirse ortalamanın elle hesapla eşleşmesi, res 9 ve benzersiz kimlik, boş hücrenin 0 olması.
- Zayıf nokta (engelleyici değil): test_isik_ortalamasi'nin son satırı (`t.isna().any() or len(t) == len(grup)`) neredeyse her durumda doğru çıkıyor. Ayrıca ışık rasterında nodata pikseli yok.

## 2. Çıktı dosyaları
- tools/h3_indirge.py (5995 B) ve tests/test_h3_indirge.py (5435 B) var, ikisi de boş değil. reports/hesaplama-h3-arac.md (3788 B) var.
- Rapor sözleşmesindeki bölümler eksiksiz: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler. Kullanım komutu örneği raporda var (başarı ölçütü 2 karşılanıyor).

## 3. Bağımsız yeniden hesap (scratchpad, CLI üzerinden)
Hazırladığım girdiler test verisinden farklı:
- Nüfus rasterı: 40x30 piksel, 1/1200 derece (WorldPop'a benzer), gamma dağılımlı değerler. Piksellerin yaklaşık %15'i nodata (-99999), bir piksel NaN. Raster bbox'ın güney ve doğu kenarından taşıyor.
- Işık rasterı: 0.004 derece piksel, nodata -1.
- POI: 37 nokta. Dördü bbox dışında ya da köşede.
- Market: 22 nokta. Biri bbox dışında. Sütun adları değiştirildi (`zin`, `fmt`). Zincir değerleri: Migros, MİGROS, ŞOK, Şok Market, None, bilinmiyor, Carrefour SA, A-101, BİM, Hakmar Express.

Çalıştırma: `--bbox 28.95 41.05 28.98 41.07 --zincir-sutun zin --format-sutun fmt`, bir kez `--isik` ile, bir kez onsuz. İki çalıştırma da rc=0 ile bitti, parquet dosyaları yazıldı (16002 B ve 17643 B).

| Kontrol | Benim hesabım | Araç | Sonuç |
|---|---|---|---|
| Kaynak nüfus toplamı (nodata ve NaN hariç, 1034 geçerli piksel) | 14585.631820946932 | tablo 14585.631820946932, göreli fark 0.0 % | eşit |
| Hücre bazlı nüfus (piksel merkezlerini afin dönüşümle kendim hesapladım) | - | en büyük mutlak fark 0.0; atanmayan hücrede nüfus>0 olan hücre 0 | eşit |
| poi_toplam (kaynak/tablo) | 37 | 37 / 37, hücre bazında eşleşiyor | eşit |
| market_toplam (kaynak/tablo) | 22 | 22 / 22, hücre bazında eşleşiyor | eşit |
| Zincir sütunlarının satır toplamı = market_toplam | - | tüm satırlarda doğru (iki çıktıda da) | tamam |
| Format sütunlarının satır toplamı = market_toplam | - | tüm satırlarda doğru | tamam |
| `--isik` yokken isik_ort | yok olmalı | sütun yok | tamam |
| `--isik` varken isik_ort ortalaması | elle ortalama | en büyük mutlak fark 0.0; ışıksız 35 hücre NaN (beklenen 35) | tamam |
| Tüm hücreler res 9, benzersiz, h3 string | - | doğru, doğru, dtype str | tamam |
| Hücre evreni = polygon_to_cells(bbox) ∪ değer düşen hücreler | 86 (ışıksız), 107 (ışıklı); bbox hücresi 47 | 86 / 107 | eşit |
| Işık dışı sütunlarda NaN | olmamalı | yok | tamam |
| lat/lng = hücre merkezi | - | doğru | tamam |

Slug sonuçları: "Migros" ve "MİGROS" tek sütunda birleşti (market_zincir_migros). None değeri market_zincir_bilinmiyor'a düştü. "A-101" market_zincir_a_101 oldu. "indirim/discount" market_format_indirim_discount oldu. Kural görevle uyumlu.

Ek ölçüm: 1200x600 piksellik tam boy sentetik raster (gerçek bbox ve gerçek piksel boyutu) için `nufus_hucre` 0.8 sn sürdü, toplam farkı 0.0 çıktı ve 40412 hücre üretti. Bu ortalama 17.8 piksel/hücre demek. Raporda yazan "dakikalar sürebilir" riski bu adımda gerçekleşmiyor.

## 4. Yöntem şartları
- Piksel merkezi ataması: doğru. `rasterio.transform.xy(..., offset="center")` ve ardından `h3.latlng_to_cell(lat, lng)` kullanılıyor; argüman sırası doğru (tools/h3_indirge.py satır 40-42). Nodata maskesi ve NaN dışlanıyor (satır 37-38).
- Işık için ortalama: doğru. `groupby.mean` kullanılıyor (satır 55). Değeri olmayan hücre NaN. Argüman verilmezse sütun hiç eklenmiyor (satır 110-111).
- Hücre evreni: doğru. `geo_to_cells(LatLngPoly)` ile tüm değer hücrelerinin birleşimi alınıyor (satır 87-93). Not: h3 bbox'ta merkez içerme kuralı uygulanıyor. Merkezi bbox dışında kalan kenar hücreleri ancak içine değer düşerse evrene giriyor. Görev bu fonksiyonu adıyla istediği için kabul edilebilir.
- Slug kuralı: doğru. Türkçe karakterler `lower()` çağrısından önce çevriliyor, böylece İ→i doğru dönüşüyor. NFKD+ASCII uygulanıyor, alfanümerik olmayan karakterler `_` oluyor, boş değer "bilinmiyor" oluyor.
- JSON kontrol özeti: istenen tüm alanlar var. hucre_sayisi, kaynak/tablo nüfus toplamı, göreli fark %, kaynak/tablo POI toplamı, kaynak/tablo market toplamı; ek olarak h3_cozunurluk, isik_var ve cikti.
- Sabit yol gömülü değil. Yollar ve sütun adları argüman olarak alınıyor, varsayılan res 9. Yeni paket kurulmamış.

## 5. Gerçek veri uyumluluğu (yalnızca şema ve metadata; tablo üretilmedi, data/ altına yazılmadı)
- places_istanbul_bbox_2026-11-18.parquet: 432711 satır, `geometry` sütunu Point tipinde. GeoParquet metadata'sında crs alanı yok; spesifikasyona göre varsayılan CRS84 kullanılır.
- marketler_istanbul_bbox_2026-11-18.parquet: 9646 satır. `geometry` (Point), `zincir` ve `format` sütunları var. Varsayılan argümanlarla uyumlu.
- tur_pop_2025_100m_istanbul_bbox.tif: 1 bant, float32, EPSG:4326, nodata=-99999.0 tanımlı (maskeleme çalışır), 1200x600 piksel, piksel boyutu 0.00083333 derece, sınırlar 28.5 40.8 29.5 41.3.

## 6. Bulunan hata
Rapordaki ölçek ilişkisi yanlış. reports/hesaplama-h3-arac.md, "Ne yapıldı" bölümünde şu yazıyor: "100 m piksel (~0.01 km2, enlem 41 derecede yaklaşık 84 x 111 m) ... yaklaşık 10 piksel/hücre".
- 84 x 111 m, 0.001 derecelik piksele karşılık gelir; bu test verisinin piksel boyutu. Gerçek WorldPop pikseli 3 yay saniyesi, yani 0.000833 derece. Bu, 41. enlemde yaklaşık 70 m (doğu-batı) x 92.5 m (kuzey-güney) ve yaklaşık 0.0065 km² eder.
- res-9 ortalama alanı 0.1053 km² (h3.average_hexagon_area). Buna göre hücre başına teorik değer yaklaşık 16 piksel. Tam boy sentetik ölçümde 17.8 piksel/hücre çıktı, rapordaki "~10" değil.
- Raporda "~0.6 M piksel" yazıyor; gerçek bbox rasterı 1200x600 = 720 000 piksel.

## Düzeltilecek maddeler (RED gerekçesi)
1. reports/hesaplama-h3-arac.md içindeki ölçek paragrafı gerçek piksel boyutuyla düzeltilmeli: 0.000833 derece, yaklaşık 70 x 93 m, yaklaşık 0.0065 km², res-9 hücre başına yaklaşık 16-18 piksel. "~0.6 M piksel" ifadesi 720 000 olarak değiştirilmeli. Bu sayıların nasıl elde edildiği (formül ya da h3 fonksiyonu) yazılmalı. Bu düzeltme kodda değişiklik gerektirmiyor.

Engelleyici olmayan öneriler (düzeltme turunda istenirse yapılabilir):
- `--geom-sutun` tek bir argüman ve iki parquet dosyasına birden uygulanıyor. İki dosyada geometri sütunu farklı adlıysa araç KeyError veriyor; bunu denemede doğruladım. Etkin geometriyi (`gdf.geometry`) kullanmak ya da dosya başına ayrı argüman vermek daha sağlam olur.
- Raster ve POI CRS'i denetlenmiyor (EPSG:4326 varsayılıyor). Uyuşmazlıkta uyarı ya da hata verilmesi önerilir.
- test_isik_ortalamasi'nin NaN kontrolü güçlendirilmeli. Işık rasterına bir nodata pikseli eklenmeli.
- Raporda gerçek dosyalar için "kontrol edilmedi" yazıyor. Dosyalar şu an mevcut ve şemaları uyumlu (Bölüm 5); rapor bu bilgiyle güncellenebilir.

Rapor ve kodda ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/firma/ boş ve dokunulmadı.

## Kullanıcıya bakılacaklar
1. Zincir değerlerindeki yazım farkları ayrı sütun üretiyor (benim denememde "ŞOK" ve "Şok Market", market_zincir_sok ve market_zincir_sok_market olarak ayrıldı). Gerçek marketler dosyasındaki `zincir` değerlerinin önceden tek biçime getirildiğine göz atın.
2. data/ham/overture/_deneme.parquet dosyası places dosyasıyla aynı boyutta (74463837 B). Geçici bir dosya gibi görünüyor; tutulup tutulmayacağına siz karar verin (silme işlemi yapılmadı).
3. Ölçek düzeltmesinden sonra, hücre düzeyi nüfusun yaklaşık değer olduğunu (piksel bölünmesi yok sayılıyor) belirten cümlenin Faz 4 taslağına sınırlılık olarak geçtiğini kontrol edin.
