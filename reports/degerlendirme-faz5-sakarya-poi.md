Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.2c, Sakarya POI (Overture 2026-11-18.0)

Değerlendirici: degerlendirici. Tarih: 2026-12-08.
Denetlenen: `tasks/faz5-sakarya-poi.md` (bağlayıcı), `tasks/kararlar-faz5.md` (karar 1, 4, 6), `reports/veri-faz5-sakarya-poi.md`, `data/KUNYE.md` eklemesi, `data/ham/overture/places_sakarya_bbox_2026-11-18.parquet`, `data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet`, `data/islenmis/alan_sakarya.gpkg`, `config/sehirler.json`.
Yöntem: Dosyalar salt okunur açıldı; tüm sayılar proje dışı geçici klasördeki iki betikle (`python -I`) bağımsız olarak yeniden hesaplandı. Siyasi süzgeç kontrolü için `tools/poi_cek.py` içe aktarılmadı, kural kendi kodumla yeniden yazıldı. Ağ çağrısı yapılmadı. Proje dosyalarından yalnızca bu rapor yazıldı.

## 1. Testler
- `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider`: toplama aşamasında 1 hata. `tests/test_ibb_indir.py` dosyası `ModuleNotFoundError: No module named 'ibb_indir'` veriyor. Bu dosya ve `tools/ibb_indir.py` başka bir ajanın eşzamanlı yürüttüğü işe ait (git'te izlenmiyor). **Bu işin bulgusu sayılmadı**, ayrıca not edildi.
- Aynı komut `--ignore=tests/test_ibb_indir.py` ile: **236 passed** (29,45 s). Bu adım kod değiştirmediği için ilgili testler etkilenmemiştir.

## 2. Kontrol tablosu

| Ölçüt | Rapor | Benim değerim | Sonuç |
|---|---|---|---|
| places satır | 35067 | 35067 (parquet meta ve geopandas) | Uyumlu |
| market satır | 1159 | 1159 | Uyumlu |
| Sütun sayısı (üst düzey) | 15 / 22 | 15 / 22 (iç içe alanlar dahil yaprak sütun 53 / 36) | Uyumlu |
| places SHA-256 | 9145755204b1… | 9145755204b1e5623c260c2687e149af9105168b8c758668e095893ad7365142 | Uyumlu |
| market SHA-256 | 6340a0f474d6… | 6340a0f474d6157c995139c6fbdd4230d9ddeb62ed332276b95a30d6daaac6ff | Uyumlu |
| Dosya boyutu (bayt) | 6289509 / 220384 | 6289509 / 220384 | Uyumlu, boş değil |
| `categories` sütunu | yok | yok (iki dosyada da) | Uyumlu |
| taxonomy boş oranı | 0,0279 | 977 / 35067 = 0,0279 | Uyumlu |
| basic_category boş oranı | 0,0279, aynı kayıtlar | 977, aynı kayıtlar (eşitlik doğru) | Uyumlu |
| market basic_category boş | 0,0 | 0,0 | Uyumlu |
| Market kategorili kayıt (places içinden, kendi süzgecim) | 1162 | 1162; permanently_closed 0 | Uyumlu (1162 − 3 mağaza dışı = 1159) |
| market id'leri places içinde | — | Tümü var, tekil | Tutarlı |
| bbox içi (places) | 35067 içi / 0 dışı | 35067 / 0; null geometri 0; tümü Point | Uyumlu |
| bbox içi (market) | 1159 / 0 | 1159 / 0; null geometri 0 | Uyumlu |
| places boylam / enlem aralığı | 29,99231–31,01073 / 40,29431–41,18409 | 29,99231–31,01073 / 40,29431–41,18409 | Uyumlu |
| Poligon içi places | 29078 (0,8292) | 29078 (0,8292); within ve intersects aynı; dışı 5989 | Uyumlu |
| Poligon içi market | 931 (0,8033) | 931 (0,8033); dışı 228 | Uyumlu |
| Zincir dağılımı | bilinmiyor 547, A101 280, ŞOK 195, Migros 55, Ekomini 49, CarrefourSA 18, Hakmar 6, File 3, BİM 3, Macrocenter 2, Metro 1 | Aynı (11 değerin tamamı) | Uyumlu |
| Zincir bilinmiyor oranı | 0,4720 | 0,4720 | Uyumlu |
| zincir_kaynak | brand 579, isim_kurali 33, bilinmiyor 547 | Aynı | Uyumlu |
| Format dağılımı | mahalle market 1090, süpermarket 48, indirim 21 | Aynı; format bilinmiyor 0 | Uyumlu |
| Format ↔ tax_primary tutarlılığı | kategoriden türetilir | Eşleme tablosuyla tüm satırlar tutarlı | Uyumlu |
| tax_primary | grocery 857, convenience 233, superstore 48, discount 21 | Aynı | Uyumlu |
| Zincir bilinmeyenlerin formatı | 481 / 45 / 21 | 481 / 45 / 21 | Uyumlu |
| nokta_turu | mağaza 1155, toptan 4 | magaza 1155, toptan 4 | Uyumlu |
| Siyasi kategori kalan (basic_category, taxonomy.primary/hierarchy/alternates ∈ {political_organization, political_party_office}) | süzgeç uygulandı, 56 çıkarıldı | 0 kayıt kaldı | Geçti |
| "politic" alt dizesi içeren herhangi bir kategori değeri | — | 0 | Geçti (daha geniş kontrol) |
| Adında "partisi" geçen kayıt (names.primary, normalize) | — | 0 | Geçti |
| Herhangi bir ad alanında (common/rules dahil) "partisi" | — | 0 | Geçti (daha geniş kontrol) |
| Market dosyasında "partisi" | — | 0 | Geçti |
| Ham 35123 → 35067 (56 çıkarıldı) | aracın özeti | Doğrulanamadı: ham hal diskte tutulmuyor (dosya yerinde yeniden yazılıyor), yeniden indirme ağ gerektirir | Doğrulanamadı (engelleyici değil; çıktıda siyasi kayıt 0) |
| Sürüm 2026-11-18.0 | iddia | Dosyada sürüm kimliği yok. Dolaylı: `schema_versions` meta verisi İstanbul dosyasıyla birebir aynı (overture-schema-system 2.0.0.post4), `sources.update_time` en büyük değeri 2026-11-11 (İstanbul dosyasında da 2026-11-11), 2026-11-18 sonrası tarih 0. `version` sütunu kayıt düzeyinde revizyon numarasıdır, sürüm değildir | Dolaylı tutarlı; doğrudan doğrulanamadı |
| OSM kaynağı (karar 1) | — | `sources.dataset` değerleri: Overture, meta, AllThePlaces, Foursquare, Microsoft, Uberall, OpenTravel, PinMeTo; OpenStreetMap yok | Geçti |
| İstanbul places | 432226 satır, SHA e0217f7f… | 432226; 74306437 bayt; değişim tarihi 2026-11-28 14:28; SHA e0217f7f4cdc44d49cb9a92b1e54486b38b2ae71b5ba50506fd4303cedf46eb4 | Uyumlu; KUNYE:6 ve envanter-faz5.md:107 ile tutarlı |
| İstanbul market | 9615 satır, SHA b2c8c113… | 9615; 1660183 bayt; değişim tarihi 2026-11-28 14:29; SHA b2c8c11323ca1f1d3e2acc57d6aa1f9b5025a1c9e4abb27b533e28f211515918 | Uyumlu; KUNYE:6 ve envanter-faz5.md:108 ile tutarlı |
| `git diff data/KUNYE.md` | yalnızca ekleme | 6 ekleme, 0 silme; yalnızca "Faz 5 Sakarya POI satırı" bölümü | Uyumlu |

## 3. Kapı / görev ölçütleri (görev dosyası "Başarı ölçütü" ve madde 7)
1. İki Sakarya dosyası var, boş değil, 2026-11-18.0 ile tutarlı (dolaylı kanıt, yukarıda): **Geçti**.
2. Siyasi süzgeç uygulanmış, sayıyla: çıktıda siyasi kategori 0, "partisi" adı 0; 56 sayısı aracın özetinden: **Geçti**.
3. İstanbul ham dosyaları değişmemiş: SHA ve tarih 2026-11-28, satırlar 432226 / 9615: **Geçti**.
4. Poligon içi oran raporlanmış ve bağımsız olarak doğrulanmış (0,8292 / 0,8033), kırpma yapılmamış (dosyalarda poligon dışı kayıt duruyor): **Geçti**.
5. KUNYE satırı (madde 7): kaynak (Overture Places şema v2.0.0), sürüm (2026-11-18.0), çekim tarihi (2026-12-08), kapsam (bbox, sayılar), İstanbul Overture satırıyla aynı lisans notu ve görevin istediği `_bbox` cümlesi birebir var: **Geçti**.
6. Raporda mutlak yerel yol yok (grep: `C:\`, `C:/`, `Users` eşleşme 0); ciro/satış ifadesi yok; siyasi içerik yalnızca sayı (56), ad veya kategori listesi yok; kesin sıralama iddiası yok: **Geçti**.
7. Kısıt uyumu: OSM yok, ücretli kaynak yok, araç değiştirilmemiş (`tools/poi_cek.py` git'te değişiklik yok), commit yapılmamış, yazılan dosyalar görev kapsamında: **Geçti**.
8. Rapor bölümleri (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler): **Geçti**.

## 4. Bulgular
- Raporun sayısal iddialarının tamamı bağımsız hesapla birebir tuttu; uydurma veya kanıtsız sayı bulunmadı.
- Doğrulanamayan iki iddia var, raporda açıkça aracın çıktısına dayandırılmış: ham satır sayısı 35123 (ham hal saklanmıyor) ve "çıkış kodu 0". Çıktı dosyalarının durumu bu iddialarla çelişmiyor.
- KUNYE'deki İstanbul satırı siyasi süzgeci kategori (460) ve ad (25) olarak ayırıyor, Sakarya satırı yalnızca toplam 56 veriyor. Araç özeti bu ayrımı üretmediği için ajan uydurmamış, raporda da belirtmiş. Engelleyici değil.
- Görev dosyasındaki argüman adı (`--overture-surum` → `--surum`) görev dosyasında zaten düzeltme notuyla yer alıyor; ajan da `--help` ile doğrulamış.

## 5. Risk değerlendirmesi
- **Zinciri bilinmeyen oranı 0,472 (547/1159):** Engelleyici değil. İstanbul market dosyasında oran 0,3765 (3620/9615); Sakarya'da daha yüksek olması kırsal ve yerel işletme payının fazla olmasıyla uyumlu, ama nedeni doğrulanmadı. Etiket tahmin edilmemiş, "bilinmiyor" bırakılmış; bu doğru davranış. Zincir bazlı arz değişkenleri Sakarya'da İstanbul'dan daha fazla eksik sayım içerecek; Faz 6 skorlamasında zincir sütunlarına dayalı karşılaştırmalar bu sınırlılıkla sunulmalı.
- **BİM 3 kayıt:** Engelleyici değil, ama bir kapsam sinyali. Kendi kontrolüm: places içinde adı veya brand'i "bim" ile başlayan yalnızca 5 kayıt var (3'ü grocery_store, market dosyasında; 2'si "shopping" kategorisinde, market tanımı dışında). Yani eksiklik ad eşleme kuralından değil, Overture'ün Sakarya'da BİM kaydı taşımamasından kaynaklanıyor (İstanbul'da da BİM 75'te kalıyor, A101 2395 iken). BİM gerçekte yaygın bir zincir olduğundan, zincir bazlı rekabet yoğunluğu Sakarya'da BİM için ciddi biçimde eksik sayılır. Raporda "Bilmiyorum" denmiş; bu bulgu sonraki adımda "Bilinmeyenler ve riskler"e taşınmalı.
- **Poligon dışı kayıtlar ham dosyada (places 5989, market 228):** Engelleyici değil. Görev açıkça "kırpma YAPMA, Faz 6.3'te" diyor; dosya adındaki `_bbox` ve KUNYE notu bunu belgeliyor. Risk, Faz 6.3 kırpması yapılmadan bu dosyaların H3 indirgemeye girmesi; o adımın görev dosyasında kırpmanın zorunlu olduğu ve poligon içi sayıların (29078 / 931) kontrol değeri olarak kullanılacağı yazılmalı.

## 6. Ayrı not (bu işin bulgusu değil)
- `tests/test_ibb_indir.py` toplama hatası (`ibb_indir` modülü bulunamıyor). Başka bir ajanın eşzamanlı işi; o işin denetiminde ele alınmalı.

## Kullanıcıya bakılacaklar
1. BİM'in Sakarya'da yalnızca 3 kayıtla temsil edilmesi (İstanbul'da 75): zincir bazlı rekabet çıktılarında BİM'in eksik görüneceğini kabul edip etmediğiniz.
2. Faz 6.3 görev dosyasında Sakarya kırpmasının zorunlu olduğunun ve kontrol değerlerinin (places 29078, market 931) yazılı olması.
3. Sürüm kimliği dosyada yok; 2026-11-18.0 uyumu yalnızca dolaylı kanıtla (şema meta verisi ve kaynak tarihleri İstanbul ile aynı) destekleniyor. Bunun yeterli olup olmadığına siz karar verin.
