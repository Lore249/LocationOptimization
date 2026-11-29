Karar: KABUL

# Değerlendirme: faz1-araclar (nüfus ve POI indirme araçları)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Kapı: bu bir araç/veri görevi, karar kapısı değil. Görev dosyasındaki başarı ölçütlerine göre denetlendi.
Tur 1 kararı RED'di (aşağıda geçmiş olarak duruyor). Tur 2 kararı KABUL.

## Tur 2 (düzeltme 1 denetimi)
Denetlenenler: tasks/faz1-araclar-duzeltme1.md, reports/model-araclar.md ("Düzeltme 1" bölümü), tools/poi_cek.py, tests/test_poi_cek.py ve yeniden üretilen data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (1.661.794 bayt, değişiklik zamanı 13:41).
Bağımsız yeniden hesap betiği: scratchpad/denetle_tur2.py. Proje betikleri çağrılmadı. Brand bilgisi ham places dosyasından id ile birleştirilerek alındı.

### T2-1. pytest
- `python -m pytest -q` sonucu: `24 passed in 2.22s`.
- `--collect-only` dağılımı: tests/test_h3_indirge.py 9, tests/test_nufus_cek.py 4, tests/test_poi_cek.py 7, tools/test_huff.py 4.
- Yeni test `test_bim_ve_metro_turkiye_brand_esleme` üç eşlemeyi sınıyor: brand "BİM Türkiye" → BİM, "Metro Türkiye" → Metro, "Metro Market" → Metro. Ayrıca brand None → bilinmiyor.

### T2-2. Güncellenen market parquet'i
| Ölçü | Beklenen | Benim hesabım | Sonuç |
|---|---|---|---|
| Satır sayısı | 9.646 | 9.646, id benzersiz | Tamam |
| id kümesi (ham + süzgeç, tur 1 ile aynı) | aynı | True | Tamam |
| BİM | 1 | 1 (brand "BİM Türkiye", grocery_store) | Tamam |
| Metro | 2 | 2 (brand "Metro Market" 1, "Metro Türkiye" 1, ikisi de grocery_store) | Tamam |
| zincir bilinmiyor | 4.142 | 4.142 (0,429401) | Tamam |
| Brand dolu ama tabloda yok | 230 | 230 | Tamam |
| Brand boş (ad ve wikidata) | 3.912 | 3.912 | Tamam |
| Brand boş ama zincir atanmış | 0 | 0 | Tamam (tahmin yasağı sağlanıyor) |
| Benim tablomla etiketleme = dosya `zincir` | - | 9.646 kayıtta aynı (fark 0) | Tamam |
| Format sayımı | değişmemiş | mahalle market 9.247, süperstore 267, indirim 132 | Tamam |
| `format` yalnızca taxonomy.primary'den | - | 9.646 kayıtta aynı | Tamam |
| Diğer zincirlerin sayımı | değişmemiş | A101 2.341, ŞOK 2.015, Migros 559, Ekomini 153, CarrefourSA 149, Happy Center 89, Macrocenter 79, Onur Market 53, File 25, Bizim Toptan 16, Hakmar 15, Kim Market 7 | Tamam |

Kullanıcı kararına bırakılanların sayısı değişmemiş: A101İletisim 10, Migros Sanal Market 4, Migros Bayrampaşa Dağıtım Merkezi 1. Bunlar eşlemeye eklenmemiş.

### T2-3. Rapor düzeltmeleri
- Üç BİM ifadesi düzeltilmiş.
  - Satır 74 artık "brand alanı 'BİM Türkiye' olan 1 kayıt var" diyor.
  - Satır 213'te "73 kaydın 1'inde brand dolu, 72'sinde boş" yazıyor.
  - Satır 221'de (Bilinmeyenler) "BİM için sıfır" yerine "BİM etiketi yalnızca 1 kayıtta, çok düşük sayar" var.
  - Eski yanlış ifadelerin hiçbiri kalmamış.
- Ek sayıların komut ve çıktısı eklenmiş (betik ve çıktı satır 151-212'de):
  - 3.912 / 230 ayrışması
  - 73 BİM sayımı (1 dolu, 72 boş)
  - Zincir x format çapraz tablosu
  - Üç "kullanıcı kararı" brand'inin sayısı

  Bu çıktıların hepsini bağımsız olarak yeniden ürettim, birebir aynı (çapraz tablo dahil; örneğin bilinmiyor 131 / 3.759 / 252).
- Kırpma kenar kuralı Bilinmeyenler bölümünde (satır 222): 340 hücre, yaklaşık 10.811 kişi, %0,066.
- "Kullanıcı kararı bekleniyor" işaretlemesi satır 22 ve 223'te mevcut.

### T2-4. Lisans sayımları ve ajanın fark açıklaması
Ham places (432.711 kayıt) için iki yoldan saydım:
- **Satır bazlı** (sources listesi açılmış; tur 1'deki sayımım buydu): Uberall 1.503, PinMeTo 78, OpenTravel 51.
- **Kayıt bazlı** (her kayıtta bir veri seti bir kez sayılır): Uberall 821, PinMeTo 50, OpenTravel 39.
- Diğer veri setlerinde iki yol aynı sonucu veriyor: Overture 432.711, meta 394.110, Foursquare 18.392, AllThePlaces 13.055, Microsoft 6.421, DAC 11, Overture-signals 1.

Ajanın rapordaki kayıt bazlı sayıları ve lisans eşleri benim kayıt bazlı sayımımla birebir aynı. Lisans eşleri: Overture, meta, Microsoft, Uberall, PinMeTo, OpenTravel, DAC ve Overture-signals CDLA-Permissive-2.0; Foursquare Apache-2.0; AllThePlaces CC0-1.0. Ajanın "değerlendirici satır bazlı saydı" açıklaması doğru. OpenStreetMap yok.

Market alt kümesi (9.646):
- Her kayıtta tam 2 sources satırı var: Overture (CDLA-Permissive-2.0) ve bir ek kaynak.
- Ek kaynak dağılımı: AllThePlaces CC0-1.0 4.752, meta CDLA-Permissive-2.0 4.464, Foursquare Apache-2.0 261, Microsoft CDLA-Permissive-2.0 169.
- Uberall, PinMeTo, OpenTravel ve DAC yok.
- Raporun ifadesi doğru.

Tur 1 notumu düzeltiyorum: orada market lisanslarını yalnızca sources[0] satırından saymıştım ("CDLA-Permissive-2.0 4.633"). Her kayıttaki Overture CDLA satırı bu sayıma girmemişti. Ajanın sayımı daha eksiksiz.

### T2-5. Gerileme ve sınırlar
- Nüfus dosyaları değişmemiş (zaman damgası 13:35). Tur 1'deki doğrulamam geçerli.
- tools/h3_indirge.py ve tests/test_h3_indirge.py en son 13:39'da değişmiş. Bu, düzeltme 1'deki poi_cek.py değişikliğinden (13:40) önce ve başka bir görev. Bu görevde dokunulmamış görünüyor.
- data/firma/: boş, değişiklik zamanı 2026-11-26. Görev dosyasından daha yeni dosya yok.
- _deneme.parquet değişmemiş. superstore eşlemesi ve kategori listesi değişmemiş.
- Siyasi veri, OSM, ciro tahmini ve sıralama iddiası yok.

### T2-6. Engelleyici olmayan küçük tutarsızlıklar (düzeltilmesi önerilir, RED nedeni değil)
1. reports/model-araclar.md "Çıktı" bölümü (satır 34 ve 38) güncellenmemiş. Hâlâ "tests/test_poi_cek.py (6 test)" yazıyor, doğrusu 7. Market parquet boyutu "1.661.777 bayt" yazıyor, güncel boyut 1.661.794.
2. Rapordaki pytest çıktı bloğunda (satır 91-92) 22 nokta var ama "24 passed in 2.25s" yazıyor. Blok elle güncellenmiş görünüyor, bire bir yapıştırılmış bir çıktı değil. Bağımsız koşumum 24 passed verdiği için sonuç doğru, ama ileride çıktılar düzenlenmeden yapıştırılmalı.

### Tur 2 gerekçesi
Düzeltme görevinin zorunlu beş maddesi yapılmış ve bağımsız olarak doğrulandı. Sayılar birebir tutuyor, tahmin yasağı sağlanıyor ve yasak olan değişikliklerin hiçbiri yapılmamış. Kalan iki tutarsızlık yalnızca metin düzeyinde ve sonucu değiştirmiyor.

## Tur 1 (geçmiş; Karar: RED)
- pytest 22 passed.
- Nüfus (600x1200; 262.345 geçerli hücre; toplam 16.423.820,92; min 0; maks 506,164; negatif yok) bağımsız olarak doğrulandı.
  - Tam Türkiye rasterından okunan pencerenin [0:600, 0:1200] alt kümesi, kırpılmış rasterla hücre hücre aynı.
  - Kenarda kısmen kesişen 340 hücre (10.811 kişi) betik tarafından dışarıda bırakılıyor.
- POI (ham 432.711; market 9.646; kapalı çıkarılan 0; zincir ve format sayımları) bağımsız olarak doğrulandı.
- RED nedenleri:
  - Market kümesinde brand alanı "BİM Türkiye" olan 1 kayıt vardı ama "bilinmiyor" etiketi almıştı. Tabloda "migros turkiye" vardı, "bim turkiye" yoktu; normalizasyon tutarsızdı.
  - Raporda üç yanlış BİM ifadesi vardı.
  - Ek sayıların komutu ve çıktısı yoktu.
  - Kırpma kenar kuralı yazılmamıştı.
- Bu maddelerin hepsi Tur 2'de giderildi.

## Görev dışı yargılar (RED nedeni değil; karar kullanıcının)
- `superstore` → "süperstore" format eşlemesi görev dosyasında tanımlı değil (267 kayıt).
- Market dışı bırakılan kategoriler: warehouse_club_store 1.569, department_store 1.342, butcher_shop 712, health_food_store 572, farmers_market 246, produce_store 144, organic_grocery_store 132, wholesale_grocer 29, taxonomy.primary = market 8.
- Brand dolu ama tabloda olmayan 230 kayıt. Zincir adı içerenler: A101İletisim 10, Migros Sanal Market 4, Migros Bayrampaşa Dağıtım Merkezi 1.
- data/ham/overture/_deneme.parquet: places dosyasıyla bayt düzeyinde aynı (SHA-256 ilk 16 hane b685d1b03cd8738d), yaklaşık 74 MB.

## Kullanıcıya bakılacaklar
1. Market tanımı: warehouse_club_store (1.569) ile superstore'un (267) dahil edilip edilmeyeceğine ve "süperstore" etiketine siz karar verin.
2. Zincir kapsaması: BİM etiketi yalnızca 1 kayıtta var. Adı BİM ile başlayan 72 kaydın brand alanı boş. Zincir bazlı rakip analizi BİM'i çok eksik sayacak.
3. data/ham/overture/_deneme.parquet (ham dosyanın kopyası, yaklaşık 74 MB): silinsin mi?
