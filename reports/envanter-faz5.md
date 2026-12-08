# Envanter — Faz 1-4 sonrası mevcut durum (yeni sistem öncesi)

Hazırlayan: yönetici (yalnızca okuma + `pytest` çalıştırma). Tarih: 2026-12-02. `data/firma/` açılmadı. Ciro tahmini ve siyasi değişken yoktur.
Kanıt biçimi: `dosya:satır`. Kanıt bulunamayan yerde "bilmiyorum" yazılıdır. Parquet satır/sütun sayıları `pyarrow` ile dosya metaverisinden okundu (tek seferlik komut, kalıcı betik yok). Bölüm 6'daki kategori sayıları aynı biçimde `places` parquet'inden sayıldı; bu sayılar projede başka bir raporda yoktur.

---

## 1. Klasör ağacı (2 seviye) ve ana dosyaların işlevi

| Yol | İçerik / işlev (tek cümle) |
|---|---|
| `CLAUDE.md` | Yönetici talimatı: amaç, değişmez kararlar, ekip, çalışma kuralları. |
| `README.md` | Proje özeti, durum tablosu, klasör haritası, çalıştırma (`README.md:40-46`), kod lisansı "belirlenmedi" (`README.md:51-52`). |
| `ATTRIBUTION.md`, `NOTICE-Foursquare.txt`, `licenses/Apache-2.0.txt` | WorldPop, Overture (Foursquare kayıtları için Apache-2.0) ve VIIRS atıfları. |
| `.gitignore` | `.venv/`, `.env`, `data/firma/`, `data/ham/`, uzman anahtar/seçim dosyalarını depo dışında tutar (`.gitignore:1-12`). |
| `.claude/agents/` | 5 alt ajan tanımı: degerlendirici, hesaplama-ajani, model-ajani, uzman, veri-ajani. |
| `tools/` | 28 Python dosyası (araç kitaplığı + `*_calistir.py` çalıştırıcılar, `test_huff.py` dahil); toplam 3.457 satır (`wc -l`). |
| `tests/` | 17 test dosyası, 174 test (bkz. Bölüm 5). |
| `tasks/` | 49 dosya: 47 görev tanımı (`faz1-*` 20, `faz2-*` 17, `faz3-*` 3, `faz4-*` 7), `kapi-kontrol-listesi.md`, `rapor-sablonu.md`. |
| `reports/` | Ajan raporları (`veri-*`, `hesaplama-*`, `model-*`), bağımsız denetimler (`degerlendirme-*`, 28 dosya), `rapor-taslak.md`, 18 PNG, `siralama_h3.csv`, uzman paketleri (`uzman-paketi/`, 3 zip), YZ uzman raporları (`uzman-yz-*`). |
| `data/KUNYE.md` | Veri künyesi (kaynak, sürüm, çekim tarihi, lisans); 3 tablo (`data/KUNYE.md:2-16`). |
| `data/islenmis/` | `h3_istanbul.parquet` — H3 res-9 birleşik tablo (git'te). |
| `data/ham/` | Ham indirmeler: `overture/` (2 parquet), `worldpop/` (2 tif), `viirs/` (1 tif). **Git'te değil** (`.gitignore:4`), yalnızca bu bilgisayarda. |
| `data/firma/` | Açılmadı. Varlığı `data/` listesinde görüldü; içerik bilinmiyor. |
| `features/` | 5 parquet: izokron nüfusu, Huff, özellik tablosu, POI (market hariç), fırsat skoru. |
| `models/` | `agirliklar.json`, `duyarlilik.json`, `dogrulama*.json`, 3 skor parquet'i; ayrıca git dışı 4 uzman anahtar/seçim dosyası (açılmadı, kör değerlendirme gereği). |
| `.venv/` (~895 MB), `.pytest_cache/`, `tools/__pycache__/` | Yerel ortam ve önbellek; git dışı. |

Depoda izlenen dosyalar (data/firma hariç) ~47 MB; `data/` klasörü diskte ~149 MB (ham dosyalar dahil). Git geçmişi: 8 commit.

---

## 2. Modül / araç tablosu

Girdi/çıktı yolları kodda sabit yazılıdır (satır numaraları Bölüm 3'te).

### Veri çekme
| Dosya | Ana fonksiyonlar | Girdi | Çıktı |
|---|---|---|---|
| `tools/nufus_cek.py` | `url_olustur`, `indir`, `kirp`, `ozet`, `calistir` | `--bbox`, `--yil`, WorldPop R2025A URL | `data/ham/worldpop/tur_pop_<yil>_100m_istanbul_bbox.tif` (`:83`) |
| `tools/poi_cek.py` | `indir_ham`, `places_suz`, `market_sureci`, `zincir_ve_kaynak`, `format_etiketi`, `siyasi_maske` | `--bbox`, `--surum` (varsayılan 2026-11-18.0) | `data/ham/overture/places_istanbul_bbox_<surum>.parquet`, `marketler_istanbul_bbox_<surum>.parquet` (`:311-312`) |
| `tools/viirs_cek.py` | `koleksiyon_sec`, `hizali_pencere`, `tif_parametreleri`, `calistir` | `--bbox`, `--yil`, Earth Engine hesabı | PNG + isteğe bağlı GeoTIFF; docstring "ISKELET" der (`:2`) |

### Dönüştürme
| Dosya | Ana fonksiyonlar | Girdi | Çıktı |
|---|---|---|---|
| `tools/h3_indirge.py` | `nufus_hucre`, `isik_hucre`, `poi_say`, `market_kirilim`, `evren`, `tablo_olustur` | nüfus tif, places + market parquet, ışık tif, `--bbox`, `--res` | `data/islenmis/h3_istanbul.parquet` (argümanla) |
| `tools/mesafe.py` | `haversine_m` | lat/lng | metre (kuş uçuşu) |
| `tools/izokron.py` | `yurume_esigi_m` (80 m/dk, dolaşım 1,3), `yaricap_toplami`, `raster_noktalari` | nokta/değer dizileri, raster | yarıçap içi toplam |
| `tools/izokron_piksel_calistir.py` | `main` | `h3_istanbul.parquet`, WorldPop kırpık tif | `features/izokron_nufus.parquet` |
| `tools/huff.py` | `huff_olasiliklari` (alfa 1,8) | çekicilik, mesafe matrisi | olasılık matrisi |
| `tools/huff_aday.py` | `aday_huff` | talep/aday/rakip koordinatları | beklenen çekim ve pay (nüfus birimi) |
| `tools/huff_calistir.py` | `main` | `h3_istanbul.parquet`, `marketler_istanbul_bbox_*.parquet` | `features/huff.parquet`, `features/izokron_nufus.parquet` |
| `tools/ozellik_calistir.py` | `main` | h3 tablosu, places + market parquet | `features/h3_ozellikler.parquet` |
| `tools/poi_market_haric.py` + `_calistir.py` | `cikarma_maskeleri` | places + market id'leri | `features/poi_market_haric.parquet` |

### Skor, doğrulama, rapor
| Dosya | Ana fonksiyonlar | Girdi | Çıktı |
|---|---|---|---|
| `tools/siralama.py` | `spearman`, `ilk_k_ortusme`, `yuzdelik_sira` | diziler | ölçüt |
| `tools/skor.py` | `bilesen_normalize`, `agirlikli_toplam`, `agirlik_oynat`, `sira_min`, `ayirt_edilemez_bayrak`, `katkilar`, `alt_skor` | bileşen matrisi, ağırlıklar | skor, sıra aralığı |
| `tools/skor_calistir.py` | `main` | `features/h3_ozellikler.parquet` | `models/agirliklar.json` (`:57`), `models/skor_<fmt>.parquet` (`:95`), `features/firsat_skoru.parquet` (`:135`), `reports/siralama_h3.csv` (`:139`), `models/duyarlilik.json` (`:140`) |
| `tools/dogrulama.py` | `auc`, `ilk_k_isabet`, `blok_ata`, `katlama_ata`, `permutasyon_temel`, `ablasyon_agirliklari`, `birlesik_skor` | etiket + skor | metrik sözlükleri |
| `tools/dogrulama_calistir.py` | `yukle`, `hesapla`, `karsilastir` | `h3_istanbul.parquet`, features | `models/dogrulama.json` (`:187`), `--karsilastir` ile tekrar kontrolü |
| `tools/dogrulama_rapor.py` | `main` | `models/dogrulama.json` | `reports/model-dogrulama.md` |
| `tools/rapor_sayi_kontrol.py` | `taslak_cozumle`, `kontrol`, `sayi_eslesir` (607 satır) | `reports/rapor-taslak.md`, kaynak dosyalar | eşleşme özeti (`--json`); `data/firma` ve `data/ham` yasak (`:41`) |
| `tools/harita.py` | `hucre_haritasi`, `vurgulu_harita`, `cok_panel_yakin` | H3 listesi + değerler | PNG |

### Uzman paketi (kör değerlendirme)
`tools/uzman.py`, `uzman_calistir.py`, `uzman_zip.py`, `uzman_uyum.py`, `uzman_uyum_calistir.py`, `uzman_duzeltme2_tani.py`: katmanlı konum seçimi, form/harita paketi, zip, YZ-sistem sırası uyumu. Çıktılar `reports/uzman-paketi/`, `reports/uzman-yz-*.md`, git dışı `models/uzman-*.json`. Bu hat markete özgüdür (3 format adıyla; `tools/uzman_calistir.py:18-19`).

Not: `tools/test_huff.py` test dosyasıdır ama `tools/` içindedir; pytest onu da toplar.

---

## 3. Coğrafi altyapı

- **H3 çözünürlüğü: 9.** `tools/h3_indirge.py:46`, `:81`, `:86`, `:108` (varsayılan `res=9`), `:155` (`--res` varsayılan); sonuç `reports/veri-h3-ozet.md:11`. Ortalama hücre alanı ~0,116 km² (`reports/rapor-taslak.md:29`).
- **Koordinat sistemi:** raster girdiler EPSG:4326 (`tasks/faz1-h3-arac.md:10`; `tools/viirs_cek.py:38` varsayılan `crs="EPSG:4326"`). Tablolar enlem/boylam (`lat`, `lng`) tutar. Mesafe: Haversine, yarıçap 6371008,8 m (`tools/mesafe.py:5`). Projeksiyonlu (metre) bir CRS kullanılmıyor.
- **Şehir sınırı nereden geliyor: gelmiyor.** İl/ilçe/mahalle sınır verisi yoktur; analiz alanı **dikdörtgen bbox 28.5 40.8 29.5 41.3** (batı güney doğu kuzey). Kanıt: `reports/rapor-taslak.md:186` ("Analiz alanı il sınırı değildir"), `reports/rapor-taslak.md:44` ve `:185` (ilçe/mahalle sınırı yok). bbox deniz alanını da içerir (`reports/veri-h3-ozet.md:71`). `.shp`/`.geojson`/`boundary` için `tools/` içinde arama yapıldı, sınır dosyası okuyan kod yok.
- **Hücre evreni:** bbox'taki tüm H3 hücreleri = 40.132 (`reports/veri-h3-ozet.md:23`); bunun 20.411'i boş (nüfus 0 ve POI 0, oran 0,5086; `:39`). Skorlanan "aday" evren: nüfusu olan 19.405 hücre (`reports/rapor-taslak.md:10`; `models/skor_*.parquet` satır sayısı 19.405).

### "İstanbul" / bbox'ın kodda sabit yazıldığı yerler
| Yer | Ne sabit |
|---|---|
| `tools/h3_indirge.py:154` | `--bbox` varsayılanı `[28.5, 40.8, 29.5, 41.3]` |
| `tools/h3_indirge.py:5`; `nufus_cek.py:4`; `poi_cek.py:9`; `viirs_cek.py:3` | Kullanım örneği olarak aynı bbox (docstring) |
| `tools/nufus_cek.py:83` | çıktı adı `tur_pop_{yil}_100m_istanbul_bbox.tif` |
| `tools/poi_cek.py:311-312` | çıktı adları `places_istanbul_bbox_*`, `marketler_istanbul_bbox_*` |
| `tools/huff_calistir.py:23-24` | `data/islenmis/h3_istanbul.parquet`, `marketler_istanbul_bbox_2026-11-18.parquet` |
| `tools/izokron_piksel_calistir.py:19,21` | `tur_pop_2025_100m_istanbul_bbox.tif`, `h3_istanbul.parquet` |
| `tools/ozellik_calistir.py:19,23,24` | `h3_istanbul.parquet`, `places_istanbul_bbox_2026-11-18.parquet`, `marketler_istanbul_bbox_2026-11-18.parquet` |
| `tools/poi_market_haric_calistir.py:17,19,21` | aynı üç dosya |
| `tools/dogrulama_calistir.py:30,51,56` | `h3_istanbul` girdisi |
| `tests/test_viirs_cek.py:28` | `test_hizali_pencere_istanbul_bbox` |

Sürüm tarihi de sabit: `2026-11-18` dosya adlarında ve `poi_cek.py:335` varsayılanında. `tools/harita.py` ve çekirdek hesap kitaplıkları (`huff`, `izokron`, `mesafe`, `skor`, `siralama`, `dogrulama`) içinde şehir adı bulunmadı. PNG adlarında `istanbul_2025` geçer (`reports/harita_*_istanbul_2025.png`); bu adları üreten betik depoda **yok** (bilmiyorum nasıl üretildi; `tools/harita.py` yalnızca kitaplık, çağıran betik izlenmiyor).

---

## 4. Veri katmanları

Tarih/sürüm sütunu: `data/KUNYE.md` ve rapor kaynakları. Satır/sütun sayıları dosya metaverisinden.

| Dosya | Satır | Sütunlar | Tarih / sürüm | Kaynak |
|---|---|---|---|---|
| `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` (74 MB, git dışı) | 432.226 | `id, geometry, confidence, websites, emails, socials, phones, brand{wikidata,names}, addresses, names, sources, operating_status, basic_category, taxonomy{primary,hierarchy,alternates}, version, bbox` | Overture şema v2.0.0, sürüm 2026-11-18.0; çekim 2026-11-28 (`data/KUNYE.md:6`) | Overture Maps Places; siyasi kategoriler çıkarılmış (`data/KUNYE.md:6`) |
| `data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet` (1,7 MB, git dışı) | 9.615 | `id, geometry, confidence, websites, emails, socials, phones, addresses, sources, operating_status, basic_category, version, tax_primary, format, ad, nokta_turu, zincir, zincir_kaynak, brand_ad, brand_wikidata, lon, lat` | aynı | `places`'ten `tools/poi_cek.py` ile türetilmiş |
| `data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif` (1 MB) ve `tur_pop_2025_CN_100m_R2025A_v1.tif` (77 MB, tüm Türkiye) | 600×1200 piksel (kırpık) | tek bant, kişi/piksel | R2025A v1, 2025; çekim 2026-11-28 | WorldPop Global2, CC-BY-4.0; BM toplamına göre düzeltilmemiş (`data/KUNYE.md:5`) |
| `data/ham/viirs/viirs_2025_istanbul_bbox.tif` (106 KB) | 241×121 piksel | `average` bandı | NOAA VIIRS ANNUAL_V22, 2025; çekim 2026-11-28 | EOG / Earth Engine; lisans doğrulanmadı (`data/KUNYE.md:11`) |
| `data/islenmis/h3_istanbul.parquet` | 40.132 | `h3, nufus, poi_toplam, market_toplam, market_zincir_*` (15 zincir sütunu), `market_format_{indirim,mahalle_market,supermarket}, isik, lat, lng` (25 sütun) | üretim 2026-11-28 (`data/KUNYE.md:16`) | yukarıdakilerin birleşimi |
| `features/h3_ozellikler.parquet` | 40.132 | `h3, lat, lng, aday, nufus_5dk, nufus_10dk, isik, poi_10dk, rakip_10dk_*` (3), `cekim_*_a15/a18/a20` (9) | dizin tarihi 2026-11-29; dosya tarihi bilmiyorum | türetilmiş |
| `features/izokron_nufus.parquet` | 40.132 | `h3, lat, lng, nufus_5dk, nufus_10dk, nufus_5dk_hucre, nufus_10dk_hucre` | aynı | türetilmiş |
| `features/huff.parquet` | 40.132 | `h3, lat, lng`, format × alfa için `cekim_*`, `pay_*`, `rakip_*` | aynı | türetilmiş |
| `features/poi_market_haric.parquet` | 40.132 | `h3, lat, lng, poi_10dk, poi_10dk_market_haric, poi_10dk_gida_haric` | aynı | türetilmiş |
| `features/firsat_skoru.parquet` | 58.215 (3 × 19.405) | `h3, format, lat, lng, p_*` (5), `skor, sira, sira_p5/p50/p95, p_ilk10, p_ilk20, ayirt_edilemez, talep_skoru, arz_skoru, katki_*` (5) | aynı | türetilmiş |
| `models/skor_indirim.parquet`, `skor_supermarket.parquet`, `skor_mahalle_market.parquet` | 19.405 (her biri) | yukarıdakinin `format` sütunsuz hali (23 sütun) | dizin tarihi 2026-11-29 | türetilmiş |
| `reports/siralama_h3.csv` | 58.215 | `format, sira, h3, lat, lng, sira_p5/p50/p95, p_ilk10, p_ilk20, ayirt_edilemez, talep_skoru, arz_skoru, katki_*` | — | `skor_calistir.py:139` |
| `models/agirliklar.json`, `duyarlilik.json`, `dogrulama.json`, `dogrulama_tekrar.json` | JSON | ağırlıklar (nüfus 0,35; ışık 0,15; POI 0,10; rakip 0,15; çekim 0,25), duyarlılık, doğrulama metrikleri | — | `models/agirliklar.json` |

### Overture `categories` alanını kullanan satırlar
- **Bulunan yok.** `categories` kelimesi `tools/`, `tests/`, `data/KUNYE.md`, `ATTRIBUTION.md`, `README.md` içinde **0 kez** geçer (Grep). `places` parquet şemasında `categories` sütunu da yok (Bölüm 4 tablosu). Bu sürümde kategori bilgisi `taxonomy` (`primary`, `hierarchy`, `alternates`) ve `basic_category` alanlarındadır.
- Kodun kategori için kullandığı yerler:
  - `tools/poi_cek.py:5` (format yalnızca `taxonomy.primary`'den), `:23-29` (`MARKET_KATEGORILERI`: supermarket, grocery_store, convenience_store, discount_store, superstore), `:32-38` (`FORMAT_ESLEME`), `:176-186` (`siyasi_mi`: `basic_category`, `taxonomy.primary/hierarchy/alternates`), `:216` (siyasi maske), `:231` (okunan sütunlar), `:243-259` (`format_etiketi`, `taxonomy_primary`, `market_sureci`).
  - `tools/poi_market_haric.py:7-11` ve `GIDA_KATEGORILERI` (market dışı gıda kategorileri).
- **Boş kategori:** `places` içinde 14.048 kaydın `taxonomy` ve `basic_category` değeri boş (432.226'nın ~%3,3'ü; kendi sayımım). Bu kayıtlar market sayılamaz (market tanımı `taxonomy.primary` ister); `poi_toplam`'a girip girmedikleri `h3_indirge.py:81`'e göre toplam sayıma girer, ayrıca doğrulamadım.
- Yeni Overture sürümünde şemanın değişip değişmeyeceğini **bilmiyorum**.

---

## 5. Testler

Komut: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` (proje kökü; yapılandırma dosyası yok: `pytest.ini`, `pyproject.toml`, `conftest.py` bulunmadı).

- **Sonuç: 174 geçti, 0 kaldı, 27,7 sn.**
- Dağılım: test_dogrulama 16, test_h3_indirge 10, test_harita 15, test_huff_aday 7, test_izokron 7, test_mesafe 5, test_nufus_cek 4, test_poi_cek 18, test_poi_market_haric 2, test_rapor_sayi_kontrol 12 (+ `_duzeltme1` 18, `_duzeltme2` 17), test_siralama 5, test_skor 8, test_uzman 11, test_uzman_uyum 4, test_viirs_cek 11, `tools/test_huff.py` 4.
- Kalan test yok, bu yüzden "nedeni" yok. Sınırlar:
  - `*_calistir.py` betikleri (huff, ozellik, skor, dogrulama, izokron_piksel, poi_market_haric, uzman) için doğrudan test dosyası adı yok; bunların gerçek veriyle çalışmasını bu çalıştırma doğrulamaz. `test_dogrulama.py` yalnızca `dogrulama.py` fonksiyonlarını sınar, adından çıkarım; içeriğini tek tek okumadım.
  - `viirs_cek.py` ve `nufus_cek.py`/`poi_cek.py` ağ ve Earth Engine bağlantısını bu testler üzerinden sınanmadığı düşünülür (yalnızca `hizali_pencere`, `url_olustur` gibi saf fonksiyonlar test adlarında görünüyor); doğrulamadım.
  - Çalıştırma sonrası `git status` temiz (önbellek `-p no:cacheprovider` ile kapatıldı; `__pycache__` zaten git dışı).

---

## 6. Dört iş türü için hazırlık tablosu

Hazır/eksik değerlendirmesi kod ve veriye bakışıma dayanır; kategori sayıları `places` parquet'inden `taxonomy.primary` değerleri sayılarak çıkarıldı (bu sayımlar kalıcı bir dosyada kayıtlı değil).

| İş türü | Hazır olan veri | Hazır olan kod | Eksik |
|---|---|---|---|
| **Market** | 9.615 etiketli market (zincir, format); nüfus, ışık, POI sayısı H3 tablosunda | Tam hat: `poi_cek` → `h3_indirge` → izokron → Huff → skor → doğrulama → harita → rapor sayı kontrolü | Yeni sistemde yalnızca sınır/ilçe verisi (yok), kalibrasyon yok (`models/agirliklar.json:uyari`), kapalı mağaza ayrımı yok. |
| **Kafe-restoran** | `places` içinde `restaurant` 11.009, `cafe` 10.629, `coffee_shop` 5.548, `turkish_restaurant` 4.972, `fast_food_restaurant` 3.404 vb. (aynı dosyada, indirme gerekmez). Nüfus, ışık ortak. | Genel kitaplıklar yeniden kullanılabilir (`huff`, `izokron`, `skor`, `harita`). | Kafe/restoran için `MARKET_KATEGORILERI` benzeri tanım ve alt format eşlemesi yok; rakip tanımı (aynı mutfak/format) yok; talep vekili olarak ofis/öğrenci/turist yoğunluğu yok; doğrulama için "bilinen iyi konum" listesi (market için zincir konumları vardı) yok. |
| **Ticari ofis** | `corporate_or_business_office` 1.402, `coworking_space` 407, `real_estate_service` 6.497, `commercial_real_estate` 164 (aynı dosyada). | Genel kitaplıklar. | Ofis arzı ve doluluk verisi yok; kira verisi yok (aşağıda); çalışan/istihdam verisi yok (nüfus gece/ikamet nüfusudur, gündüz nüfusu değil — bilmiyorum başka vekil var mı); doğrulama etiketi yok. |
| **Yazılım ofisi** | `software_development` 1.986, `information_technology_company` 1.108, `it_service_and_computer_repair` 781 (aynı dosyada). | Genel kitaplıklar. | Aynı eksikler; ayrıca ulaşım (metro/otoyol), üniversite yakınlığı, çalışan profili verisi yok. |
| **Kira verisi** | **Yok.** `tools/`, `tasks/`, `rapor-taslak.md`, `README.md` içinde kira verisine atıf bulunamadı (Grep). | — | Kaynak, lisans ve ilçe/mahalle düzeyinde birleştirme tamamen eksik. Sınır verisi de olmadığından (Bölüm 3) kira ancak nokta veya H3 düzeyinde bulunursa kullanılabilir. |
| **Yaya sayımı** | **Yok.** Aynı aramada yaya/footfall verisine atıf bulunamadı. Vekiller: nüfus (WorldPop), gece ışığı (VIIRS), POI yoğunluğu. | — | Gerçek yaya verisi yok; vekillerin yaya sayımıyla ilişkisi **doğrulanmadı**. Mevcut vekil doğrulama yalnızca marketin zincir konumlarına karşı yapıldı (`models/dogrulama.json`). |

---

## 7. Faz 1-4 çıktılarından yeniden kullanılabilir ve yeniden yazılması gerekenler

Bu bölüm değerlendirmedir; dayanaklar kodda ve dosya adlarındadır.

### Olduğu gibi yeniden kullanılabilir (şehir ve sektörden bağımsız)
- `tools/mesafe.py`, `tools/izokron.py`, `tools/huff.py`, `tools/huff_aday.py`, `tools/siralama.py`, `tools/skor.py`, `tools/dogrulama.py`, `tools/harita.py`: argümanla çalışan saf fonksiyonlar; şehir adı içermiyor (Bölüm 3).
- `tools/rapor_sayi_kontrol.py` + testleri (47 test): rapor sayılarını kaynak dosyalarla eşleştirme; sektöre bağlı değil.
- `tools/h3_indirge.py`: `--bbox`, `--res` argümanlı; ancak `market_kirilim` ve zincir/format sütunları markete özgü (`:86`).
- `tools/nufus_cek.py`, `tools/viirs_cek.py`: bbox argümanlı; yalnızca çıktı adındaki `istanbul` (nufus_cek `:83`) ve Türkiye dosyası URL'si ("tur") sabit.
- `tools/poi_cek.py` içindeki `places_suz` ve siyasi kategori filtresi (`:176-223`): siyasi veriyi dışarıda tutan kural; her sektörde korunmalı.
- Ham veri: `places` (432.226 kayıt, tüm kategoriler) ve WorldPop/VIIRS rasterleri yeni sektörler için de kullanılabilir; ancak yalnızca yerelde var (git dışı), sürüm 2026-11-18.
- `data/islenmis/h3_istanbul.parquet` içindeki `nufus`, `isik`, `poi_toplam`, `lat`, `lng` sütunları; market sütunları (`market_*`) sektöre özgü.
- `features/izokron_nufus.parquet` (yürüme nüfusu): sektörden bağımsız bir özellik.
- Süreç varlıkları: kapı kontrol listesi (`tasks/kapi-kontrol-listesi.md`), rapor şablonu (`tasks/rapor-sablonu.md`), degerlendirici akışı.

### Yeniden yazılması gerekenler
- Tüm `*_calistir.py` betikleri: dosya yolları ve `FORMATLAR = indirim/supermarket/mahalle_market` sabit (`tools/huff_calistir.py:16`, `tools/ozellik_calistir.py:14`, `tools/skor_calistir.py:15`).
- Skor bileşenleri ve ağırlıkları (`models/agirliklar.json`): `rakip` ve `cekim` bileşenleri "aynı formattaki market" tanımına bağlı; kafe/ofis için rakip ve talep tanımı yeniden kurulmalı. Ağırlıklar kalibre edilmemiş ve uzman görüşü değil.
- Vekil doğrulama (`dogrulama_calistir.py`): pozitifler market zincir konumları; diğer sektörler için karşılık gelen etiket yok.
- Uzman paketi hattı (`tools/uzman*.py`): markete ve 3 formata özgü.
- Skor tabloları, `siralama_h3.csv`, 15 skor haritası ve `rapor-taslak.md`: market sonuçlarıdır; yeni sektör için yeniden üretilmeli. Yöntem metni ve sınırlılık bölümleri şablon olarak kullanılabilir.
- Harita üretim betiği: depoda izlenmiyor (Bölüm 3); yeniden yazılmalı veya bulunmalı.
- Sınır verisi: ilçe/mahalle düzeyi isteniyorsa tümüyle yeni eklenecek (kaynak ve lisansı bilmiyorum).

---

## 8. Riskler ve emin olamadıklarım

**Riskler**
1. Bağımlılık dosyası yok (`README.md:40`); `.venv` Python 3.15.2 ve güncel paket sürümleriyle çalışıyor (pandas 3.1.1, numpy 2.5.5, h3 4.5.1, geopandas 1.2.0). Başka makinede yeniden kurulum sürümsüz olduğundan farklı sonuç verebilir.
2. Ham veri git'te değil (`.gitignore:4`); yalnızca bu bilgisayarda. Kaybolursa yeniden indirme Earth Engine hesabı ve `EE_PROJECT` gerektirir (`README.md:46`); aynı Overture sürümünün hâlâ erişilebilir olduğunu bilmiyorum.
3. Analiz alanı il sınırı değil, deniz dahil dikdörtgen (`rapor-taslak.md:186`); sınır verisi olmadan mahalle/ilçe sıralaması yapılamıyor.
4. Nüfus BM toplamına göre düzeltilmemiş (`data/KUNYE.md:5`); bbox toplamı 16.423.821 (`veri-h3-ozet.md:23`), resmî nüfusla karşılaştırmasını yapmadım.
5. VIIRS lisansı doğrulanmadı (`data/KUNYE.md:11`); proje "şimdilik ticari değil" ama sektör değişikliği ticari kullanıma yaklaşırsa lisans yeniden bakılmalı.
6. Kod lisansı belirlenmemiş ve depo herkese açık (`README.md:51-52`; hafıza notu).
7. `places` içinde 14.048 kaydın kategorisi boş (Bölüm 4); yeni sektör kategorileri bu yüzden eksik sayılabilir.
8. Ağırlıklar, Huff alfa (1,8) ve yürüme hızı/dolaşım katsayısı kalibre edilmedi (`models/agirliklar.json:uyari`, `tools/izokron.py:9`); yürüme mesafesi kuş uçuşu.
9. Vekil doğrulama döngüsel olabilir (POI ve rakip aynı Overture kaynağından); ayrıntı `models/dogrulama.json` `poi_10dk_surumu_BILGI_DONGUSEL`.
10. YZ uzman paneli insan doğrulaması değildir (`README.md:22-23`); insan uzman değerlendirmesi bekleniyor.
11. `tools/test_huff.py` test dosyası `tools/` içinde, `tests/` dışında (düzen tutarsızlığı).
12. Git dışı uzman anahtar dosyaları yerelde duruyor (`models/uzman-*.json`, `reports/uzman-anahtar.md`); kör değerlendirme bozulmaması için açılmadı.

**Emin olamadıklarım / bilmiyorum**
- `data/firma/` içeriği (açılmadı).
- PNG haritaları üreten betiğin yeri.
- `features/` ve `models/` içindeki tek tek dosyaların üretim tarihi (yalnızca dizin tarihi görüldü).
- `*_calistir.py` betiklerinin bugün yeniden çalıştırıldığında aynı çıktıyı verip vermediği (çalıştırılmadı; yalnızca `pytest` çalıştırıldı).
- Overture'un sonraki sürümlerinde şemanın nasıl değişeceği.
- Kafe/ofis/yazılım için Overture kategorilerinin doğruluk ve tamlığı (yalnızca sayı alındı, kalite ölçülmedi).
- Kira ve yaya verisi için ücretsiz kaynak olup olmadığı (araştırılmadı).

---

## Özet (10 satır)
1. Pipeline Faz 1-4 sonunda eksiksiz ve market için çalışır durumda: 28 araç dosyası, 174 test, **174 geçti, 0 kaldı**.
2. Coğrafya: H3 res 9, EPSG:4326, Haversine; şehir sınırı yok, dikdörtgen bbox 28.5 40.8 29.5 41.3 (deniz dahil) `tools/h3_indirge.py:154`.
3. "İstanbul" ve bbox 10 yerde sabit (çoğu dosya adı ve çalıştırıcılar); çekirdek hesap kitaplıkları şehirden bağımsız.
4. Veri: 40.132 H3 hücresi (19.405 skorlanan), 432.226 POI, 9.615 market; Overture'da `categories` alanı yok, `taxonomy`/`basic_category` kullanılıyor.
5. Kafe-restoran, ofis ve yazılım ofisi için ham POI sayıları aynı `places` dosyasında var; tanım, rakip ve doğrulama etiketi yok.
6. Kira verisi ve yaya sayımı: ikisi de yok, vekil doğrulaması yapılmadı.
7. Yeniden kullanılır: `mesafe`, `izokron`, `huff`, `skor`, `siralama`, `dogrulama`, `harita`, `rapor_sayi_kontrol`, siyasi filtre, ham `places`, süreç dosyaları.
8. Yeniden yazılır: `*_calistir.py`, skor bileşenleri/ağırlıkları, doğrulama etiketi, uzman hattı, harita betiği, tüm market çıktıları.
9. Başlıca riskler: sürümsüz bağımlılıklar, ham veri yalnızca yerelde, sınır verisi yok, VIIRS lisansı ve kod lisansı belirsiz.
10. Bilinmeyenler: `data/firma/`, harita betiğinin yeri, `*_calistir.py` yeniden çalıştırma sonucu (çalıştırılmadı).
