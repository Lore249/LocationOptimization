# Rapor 4 ile mevcut kod ve veri karşılaştırması

Tarih: 2026-12-02. Yalnızca okuma yapıldı; `reports/rapor4.md` bir plan olarak ele alındı, içindeki hiçbir istem çalıştırılmadı, kod yazılmadı veya değiştirilmedi, Faz 5/6'ya başlanmadı. `data/firma/` açılmadı. Ciro tahmini yok, siyasi değişken yok.
Dayanak: `reports/envanter-faz5.md` (aynı gün) ve bu oturumda yapılan ek aramalar (kod `grep`, paket listesi). `rapor4.md`'deki dış bağlantılara (Overture sürüm notları, İBB, Emlakjet, GİB vb.) **bakmadım**; o iddialar için "doğrulanmadı" yazılmıştır.
Kanıt biçimi: `dosya:satır`.

---

## 1. Rapor §2 eşleştirme tablosu: satır satır

Rapor §2'nin kendisi şunu söylüyor: "yerel kodunuzu göremediğim için" (`rapor4.md:25`). Aşağıdaki karşılaştırma bu eksikliği kapatır.

| # | Rapor satırı (`rapor4.md`) | Karar | Kanıt |
|---|---|---|---|
| 1 | **H3 hücre hattı** (`data/islenmis`, `features`): "Çözünürlük 8 (yaklaşık 0,7 km²) bölge birleştirme için kullanılır; Sakarya aynı hatla gelir" (`:29`) | **Kısmen** | Dizinler var (`data/islenmis/h3_istanbul.parquet`, `features/`). Ama tüm katmanlar **res 9** (`tools/h3_indirge.py:46,81,86,108,155`; `reports/veri-h3-ozet.md:11`). Res 8 katmanı veya res 8'e toplama kodu yok; `h3.cell_to_parent` yalnızca doğrulama blokları için kullanılıyor (`tools/dogrulama.py:49`). "Aynı hatla" yalnızca kısmen: `--bbox` argümandır (`h3_indirge.py:154`), ama dosya adları ve çalıştırıcılar İstanbul'a sabit (`envanter-faz5.md` Bölüm 3: `huff_calistir.py:23-24`, `ozellik_calistir.py:19,23,24`, `izokron_piksel_calistir.py:19,21`, `poi_market_haric_calistir.py:17,19,21`, `dogrulama_calistir.py:30,51,56`, `nufus_cek.py:83`, `poi_cek.py:311-312`). |
| 2 | **Nüfus ve POI araçları**: "POI sınıflarını dört iş türüne göre genişlet; Overture'da `categories` alanı Eylül 2026'da kaldırıldı, kod `basic_category` ve `taxonomy` kullanmalı" (`:30`) | **Kısmen** | Genişletme ihtiyacı doğru: kod yalnızca market kategorilerini tanıyor (`tools/poi_cek.py:23-29` `MARKET_KATEGORILERI`, `:32-38` `FORMAT_ESLEME`). `categories` uyarısı **kod için gereksiz**: kodda `categories` kelimesi 0 kez geçer; kod zaten `taxonomy` ve `basic_category` kullanıyor (`poi_cek.py:5,176-186,231,243-259`) ve ham dosya şemasında `categories` sütunu yok (`places_istanbul_bbox_2026-11-18.parquet`: `basic_category`, `taxonomy`). "Eylül 2026" tarihi doğrulanmadı; rapor kendi kaynak bağlantısında 2026-08-19 sürüm notunu gösteriyor (`rapor4.md:330`), yani Ağustos olabilir. |
| 3 | **`tools/huff.py` ve testleri**: "Her iş türü için ayrı çekim parametresi; testleri genişlet" (`:31`) | **Doğru** | `huff_olasiliklari(cekicilik, mesafe, alfa=1.8)` (`tools/huff.py:5`) ve `aday_huff(..., alfa, d_max, d_min, cekicilik)` (`tools/huff_aday.py:11-12`) parametreleri zaten argüman. Sektöre özgü değerler hiçbir dosyada tutulmuyor; `FORMATLAR` ve alfa listesi çalıştırıcıya gömülü (`tools/huff_calistir.py:16`). Testler: `tools/test_huff.py` (4) + `tests/test_huff_aday.py` (7). Not: Huff'ın "kümeleşme olumlu" davranışı (kafe, ofis) yoktur; `huff.py` yalnızca azalan etkiyi modelliyor. |
| 4 | **VIIRS aracı**: "Aynı kalır; Sakarya için çalıştırılır" (`:32`) | **Kısmen** | `--bbox`, `--yil`, `--tif` argümandır (`tools/viirs_cek.py:91-94`), yani Sakarya bbox'ıyla çalışması beklenir. Ama aracın kendi docstring'i "ISKELET" der (`viirs_cek.py:2`), Earth Engine hesabı ve `EE_PROJECT` gerekir (`README.md:46`), ağ/EE tarafı testlerde kapsanmıyor (`tests/test_viirs_cek.py`: saf fonksiyonlar). Sakarya çalıştırması denenmedi. |
| 5 | **Skor ve ağırlık oynatma (`model-ajani`)**: "Profil ağırlıkları iş türü başına dosyaya yazılır (`models/profiller/`)" (`:33`) | **Kısmen** | `agirlik_oynat` genel bir fonksiyon (`tools/skor.py:18`). Ama ağırlıklar `skor_calistir.py` içinde **koda gömülü** ve tek dosyaya yazılıyor (`tools/skor_calistir.py:43-57` → `models/agirliklar.json`); beş bileşen market formatına bağlı (`rakip_10dk_<format>`, `cekim_<format>_a18`; `models/agirliklar.json`). `models/profiller/` yok. Ayrıca ajan tanımı ağırlığı ajana bırakmıyor: "Ağırlıklar kullanıcı veya uzman kararıdır; kendin değiştirme" (`.claude/agents/model-ajani.md:13`); rapor Adım 5.1 ise ağırlıkları `model-ajani`'na yazdırıyor (`rapor4.md:221`). Çelişki. |
| 6 | **Vekil doğrulama (Faz 3)**: "Mekânsal blok çapraz doğrulama yeniden kullanılır; zamansal test eklenir" (`:34`) | **Doğru** | `blok_ata`, `katlama_ata`, `katlama_maskeleri` (`tools/dogrulama.py:46,52,63`); gerçek kullanım: res 6 blokları (`tools/dogrulama_calistir.py:119-121`) ve res 5 blokları (`:135-138`). Zamansal test kodu yok. Pozitifler market zincir konumlarıdır (`model-ajani.md:15`); diğer üç sektör için pozitif tanımı yok. |
| 7 | **Harita çıktısı** (Bölüm 7.6a: HTML, KML, CSV): "Kod fonksiyona dönüşür, uygulama çağırır" (`:35`) | **Yanlış** | Mevcut harita çıktısı **PNG**'dir: matplotlib, Agg (`tools/harita.py:2,10-12`, `:62` `savefig`). HTML ve KML üreten kod yok (`tools/`, `tests/`, `tasks/`, `CLAUDE.md`, `README.md` içinde `folium`/`kml` 0 sonuç). `folium` 1.0.0 kurulu ama hiçbir kod kullanmıyor (`pip list`). Rapor §5'teki `app/harita.py  folium haritası (Faz 4'teki koddan taşınır)` (`:141`) ve Adım 6.2'deki `tools/harita_uret.py` (`:281`) **depoda yok**. CSV kısmı var: `reports/siralama_h3.csv` (`tools/skor_calistir.py:139`). "Bölüm 7.6a" bu klasörde bulunmayan bir belgeye (Rapor 3) atıf; içeriğini bilmiyorum. |
| 8 | **Değerlendirici ve kapı dosyası**: "Aynı kalır; Kapı 5 ve 6 eklenir" (`:36`) | **Doğru** | `.claude/agents/degerlendirici.md` var; `tasks/kapi-kontrol-listesi.md` Kapı 1-4 içeriyor (`:5,16,27,37`), Kapı 5-6 yok. |
| 9 | **`uzman` ajanı**: "İsteğe bağlı ön kontrol; yerleşim modeli gelince zorunlu olmaz" (`:37`) | **Kısmen** | "İsteğe bağlı" doğru (`CLAUDE.md:23`). Ama ajan ve hattı İstanbul'a ve markete sabit: `uzman.md:9,13` ("İstanbul perakendesini… yeni bir market için"), `tools/uzman_calistir.py:18-19` (3 market formatı), tüm `tools/uzman*.py`. Yeni sektör ve şehir için kullanılamaz; yeniden yazılmadan "ön kontrol" rolü verilemez. |
| 10 | **`CLAUDE.md`**: "Üç değişiklik: ML kuralı, şehir parametresi, iş türü listesi" (`:38`) | **Kısmen** | ML satırı rapordaki cümleyle birebir mevcut (`CLAUDE.md:9`: "Denetimli ML kurma."). Kural numaraları 11'de bitiyor (`CLAUDE.md:36`), yeni 12-13 uyumlu. Eksik: `CLAUDE.md:8` "Sektör market, pilot şehir İstanbul." değişmeyen kararlar altında duruyor ve yeni kapsamla çelişir; rapor bu satırın değişeceğini söylemiyor. Ayrıca rapor §1 "değişen **tek** kural" der (`:19`), §2 ve Adım 5.0 ise **üç** değişiklik der (`:38`, `:212`): iç tutarsızlık. |

Özet: 10 satırdan 3 doğru (3, 6, 8), 6 kısmen (1, 2, 4, 5, 9, 10), 1 yanlış (7).

---

## 2. Varsayımlardan kodla çelişenler

| # | Rapordaki varsayım | Gerçek | Kanıt |
|---|---|---|---|
| 1 | Kod `categories`'ten `taxonomy`'ye geçirilmeli (`:30`, `:215`). | Geçiş gerekmiyor; kod `categories`'i hiç kullanmadı. Adım 5.0'ın envanter sorusunun cevabı: kullanılmıyor. | `envanter-faz5.md` Bölüm 4; `poi_cek.py:5,176-186,243-259` |
| 2 | H3 çözünürlüğü 8 ve ~1 km² bölge (`:7`, `:29`, `:275`). | Mevcut tüm katmanlar res 9 (~0,116 km² hücre); skor, Huff, izokron ve doğrulama bu çözünürlükte üretildi. Res 8'e geçiş: ya res 9 skorlarının ana hücre başına toplanması ya da hattın yeniden çalıştırılması; rapor hangisini kastettiğini söylemiyor. Adım 6.1'in "1-2 hücre ≈ 1 km²" varsayımı yalnızca res 8'de doğrudur (res 9'da 1-2 hücre ≈ 0,1-0,2 km²). | `h3_indirge.py:155`; `rapor-taslak.md:29`; `rapor4.md:275` |
| 3 | "Şehir parametresi alır" (kural 12, `:212`) ve "Sakarya aynı hatla gelir". | Şehir parametresi yok. `--bbox` argümanı var, ama şehir adı dosya adlarına gömülü (`*_istanbul_bbox_*`, `h3_istanbul`) ve tüm `*_calistir.py` betiklerinde yollar sabit. Şehir sınırı (poligon) hiç kullanılmadı: analiz alanı deniz dahil dikdörtgen. | `envanter-faz5.md` Bölüm 3; `rapor-taslak.md:186`; `veri-h3-ozet.md:71` |
| 4 | Kullanıcı girdisi "İlçeler (isteğe bağlı)" (`:69`), blok = "ilçe" (`:239`), "leave-one-district-out" (`:245`), Emlakjet ilçe tabloları (`:90`). | **İlçe/mahalle sınır verisi projede yok**; sonuçlar yalnızca hücre düzeyinde ve bu bilinçli bir sınırlılık olarak yazılı. Hücre→ilçe eşleme olmadan ilçe filtresi, ilçe bloklu CV, ilçe dışlama kira testi ve ilçe ₺/m² tabanının hücreye indirilmesi yapılamaz. | `rapor-taslak.md:44,185`; `rapor4.md` boyunca sınır kaynağı anılmıyor |
| 5 | OSM serbestçe kullanılır: OSMnx yol ağı, OSM binaları, ohsome geçmişi, OSM harita zemini ve atıf (`:163`, `:193`, `:227`, `:251`, `:321`). | Projede **OSM verisi kullanmama kararı** var: "OSM verisi KULLANMA (ODbL karışmasın)". Bu karar rapor 4'te anılmıyor, tersine çevrildiği de yazılmıyor. | `tasks/faz1-araclar.md:29,64`; `tools/poi_cek.py:4`; `ATTRIBUTION.md:31` |
| 6 | "Denetimli ML" artık serbest; LightGBM, SHAP, OSMnx, Streamlit kullanılır (`:153`, `:227`, `:239`). | Bu paketlerin **hiçbiri kurulu değil** (`lightgbm`, `shap`, `osmnx`, `streamlit`, `streamlit-folium` listede yok). scikit-learn 1.9.1 kurulu (lojistik regresyon yeterli). Sürüm sabitleyen bağımlılık dosyası da yok. | `.venv` `pip list`; `README.md:40` |
| 7 | Testler: "testleri genişlet" (`:31`); Kapı 5 "python -m pytest -q geçiyor" (`:258`). | Taban sağlam: 174 test geçti, 0 kaldı. Ama `*_calistir.py` betikleri için doğrudan test yok; yeni çalıştırıcılar bu açığı büyütür. `tools/test_huff.py` `tests/` dışında. | `envanter-faz5.md` Bölüm 5 |
| 8 | Zamansal test T0 tarihli özelliklerle yapılır (`:195`, `:251`). | T0 verisi yok: Overture tek sürüm (2026-11-18); WorldPop yalnızca 2025 kırpığı (araç `--yil` alır, `nufus_cek.py:94`, ama başka yıl indirilmedi); VIIRS GeoTIFF yalnızca 2025, 2019 ve 2023 için yalnızca PNG üretildi (`reports/veri-viirs-istanbul.md:20-22`: `"tif": null`). Dolayısıyla "o yılın nüfusu, o tarihli POI" şu an üretilemez. | `data/KUNYE.md:5-11`; `veri-viirs-istanbul.md:20-22` |
| 9 | Kapanış testi veri gerektirir (`:184`). | Kodda `operating_status` kullanılıyor (`poi_cek.py:261` `permanently_closed`), ancak README "kapalı mağazalar ayırt edilemiyor" diyor (`README.md:10`). İkisi çelişiyor; kaç kayıtın kapalı olduğu bu incelemede **ölçülmedi**. | `poi_cek.py:261`; `README.md:10` |
| 10 | Pozitif-etiketsiz öğrenmede AUC düzeltmesi ve PR-AUC (`:182`, `:239`). | Kodda yalnızca standart AUC, ilk-k isabeti ve lift var; π düzeltmesi ve PR-AUC yok. | `tools/dogrulama.py:11,28-38` (`pi`, `average_precision` aramalarında sonuç yok) |
| 11 | Market profilinde "hane sayısı" ana özellik (`:57`). | Hane verisi yok; mevcut ağırlık gerekçesi "Hane verisi yok, nüfus vekil" der. Rapor Adım 5.2 hane verisi çekmiyor. | `models/agirliklar.json` (nüfus gerekçesi); `.claude/agents/model-ajani.md:12` |
| 12 | Kafe ve ofis profillerinde "gündüz çalışanlar", "ofis ve okul yoğunluğu" (`:58-60`). | WorldPop gece/ikamet nüfusudur; gündüz nüfusu verisi yok. Okul, üniversite, AVM, park kategorileri `places` içinde var (ör. `college_university` 1.855, `shopping_mall` 1.933, `park` 2.966, `school` 1.684; kendi sayımım), ama bunların ofis yoğunluğu için yeterli vekil olup olmadığı bilinmiyor. | `places_istanbul_bbox_2026-11-18.parquet` |
| 13 | Ajan tanımları yeni kapsamla uyumlu. | `model-ajani.md:18` "…denetimli model kurma"; `veri-ajani.md:14` yalnızca market etiketleri; `uzman.md:9` İstanbul/market. Üç ajan tanımı da güncellenmeden Faz 5'in istemleri ajan kuralıyla çelişir. | `.claude/agents/*.md` |

---

## 3. Faz 5, Adım 5.0-5.6: mevcut koda göre değişmesi gerekenler

İş yükü tahmini **benim kaba değerlendirmemdir** (küçük: bir oturumda; orta: birkaç görev ve denetim turu; büyük: çok görevli ve harici veri/karar bağımlı). Süre tahmini yapmıyorum.

| Adım | Rapordaki iş | Mevcut koda göre değişmesi gerekenler | İş yükü |
|---|---|---|---|
| **5.0** Hazırlık | `CLAUDE.md` 3 değişiklik; envanter istemi | Envanter **zaten yapıldı** (`reports/envanter-faz5.md`, `categories` sorusu cevaplandı: kullanılmıyor); istem yeniden çalıştırılmaz. `CLAUDE.md:8` ("Sektör market, pilot şehir İstanbul") da değişmeli. `.claude/agents/model-ajani.md:13,15,18`, `veri-ajani.md:14`, `uzman.md:9` güncellenmeli. OSM kararı (Bölüm 2 madde 5) ve ilçe sınırı kararı bu adımda netleşmeli. Değişiklikler kullanıcı onayıyla yapılır. | Küçük |
| **5.1** İş türü profilleri | `models/profiller/<is_turu>.json`, 4 dosya, ağırlık + işaret kısıtı | Şema yeni; mevcut `agirliklar.json` yalnızca marketin 5 bileşenini taşıyor. `model-ajani.md:13` ağırlığı kullanıcı/uzman kararı sayıyor: ağırlıkları ajan yazarsa kullanıcı onayı adımı gerekir (daha önce de "yönetici önerisi, kullanıcı onayı": `agirliklar.json` `kaynak`). Kümeleşme kuralı (olumlu/olumsuz) için kodda karşılık yok (Huff yalnızca olumsuz). | Küçük (yazım), onay bağımlı |
| **5.2** Veri tamamlama | İBB ray yolcu; OSMnx yol ağı; bina/arazi; `overture_arsiv.py`; `kira_dogrula.py` | (a) `overture_arsiv.py`: `poi_cek.indir_ham` zaten `overturemaps.core.record_batch_reader("place", bbox, release=surum)` kullanıyor (`poi_cek.py:295-302`); yalnızca `place` türü, bina türü ve dizin düzeni (`<sürüm>/`) yok; dosya adı kuralı farklı (`poi_cek.py:311-312`). (b) OSMnx kurulu değil ve OSM kararıyla çelişiyor. (c) Yol ağı, bina, arazi kullanımı, ray istasyonu: kodda hiçbiri yok. (d) Hücre→ilçe için sınır verisi yok. (e) `kira_dogrula.py` saf doğrulama, yeni ve basit. (f) Gündüz nüfusu ve hane verisi için kaynak yok. (g) `data/KUNYE.md` lisans satırları (Overture/WorldPop/VIIRS ile aynı biçim) eklenebilir. | Büyük |
| **5.3** İlgili insan endeksi | 4 iş türü × şehir endeksi, ağırlık oynatma | `skor.py` (`bilesen_normalize`, `agirlikli_toplam`, `agirlik_oynat`, `sira_min`, `ayirt_edilemez_bayrak`) genel ve yeniden kullanılabilir. `skor_calistir.py` markete ve `features/h3_ozellikler.parquet` şemasına bağlı; profil dosyasını okuyan, sektör ve şehir parametreli yeni çalıştırıcı gerekir. Her sektör için yeni özellik tabloları gerekir (kategori başına yürüme-eşiği POI sayımı: `izokron.yaricap_toplami` genel, ama `ozellik_calistir.py` markete sabit). Çıktı yolu rapor içinde tutarsız: Adım 5.3 `features/endeks_<sehir>_<is_turu>.parquet` (`:233`), §5 `data/uygulama/<sehir>/skor_<is_turu>.parquet` (`:143`). 0-100 ölçeği yeni (mevcut yüzdelik 0-1). | Büyük |
| **5.4** Yerleşim modeli | PU öğrenme, lojistik regresyon + LightGBM, işaret kısıtı, mekânsal blok CV, SHAP | Yeniden kullanılır: `blok_ata`/`katlama_*` (res 5-6), `ilk_k_isabet`, `auc`, `permutasyon_temel`, `features/poi_market_haric.parquet` (sızıntı azaltma emsali). Yeni: model eğitimi (sklearn var; LightGBM ve SHAP kurulu değil); işaret kısıtının uygulanması (lojistik regresyonda doğrudan yok, LightGBM'de monoton kısıt; bu kararı bilmiyorum, uygulayıcı seçmeli); hücrenin kendi işletmesini özellikten çıkarma (mevcut `poi_10dk` kendi hücresini içerir); PR-AUC ve π aralığı; model özelliği ablasyonu (mevcut `ablasyon_agirliklari` skor ağırlığı ablasyonudur, model özelliği değil); her sektör için pozitif tanımı (Overture kategorileri: örn. `software_development` 1.986, `corporate_or_business_office` 1.402; kalite ölçülmedi). Rapor §3'te "sıra ortalaması" birleştirme kuralı ve `ayirt_edilemez` bayrağı yeniden tanımlanmalı. | Büyük |
| **5.5** Kira modeli | Elle ilanlar + ilçe ₺/m² → hücre kantil bandı, leave-one-district-out | Mevcut kodda **hiç karşılığı yok**; kira verisi yok (`envanter-faz5.md` Bölüm 6). İlçe sınırı olmadan "ilçe dışla" testi ve ilçe tabanı yapılamaz. Kantil regresyon sklearn'de var (`GradientBoostingRegressor`/`QuantileRegressor`); veri azlığı (200-500 ilan) bandı belirler. Kullanıcı elle toplama işini tamamlamadan başlayamaz. Ücretli kaynak (Endeksa) için kayıtlı kullanıcı tercihi "yalnızca ücretsiz yöntemler" ile gerilim (hafıza notu: ticari olmayan, ücretsiz kaynak). | Büyük (veri bağımlı) |
| **5.6** Geriye dönük test | 6 testten 1, 2, 4, 6; eşik dosyası önce | Test 1: `dogrulama.py` temelinde küçük-orta. Test 2: T0 tarihli özellik ve geçmiş POI verisi yok (Bölüm 2 madde 8), OSM geçmişi kararı bekliyor, hücre başına sızıntısız yeniden kurulum gerekir: büyük. Test 4: `siralama.spearman` hazır; İBB ray verisi indirilmedi (varlığı/lisansı doğrulanmadı) ve Sakarya sayımı elle: orta-büyük. Test 6: 5.5'e bağımlı. Test 3 raporun kendisinde "yapılamadı" seçeneği var. `tasks/faz5-esikler.md`'nin sonuçlardan önce yazıldığı dosya tarihiyle gösterilecek (Kapı 5, `:263`): git commit zamanı da kanıt olarak kullanılabilir. | Büyük |

Not (sıra): rapor Faz 5'i "önce market ve ticari ofisle bitir" diye öneriyor (`:310`). Mevcut koda göre market en hazır sektör; ticari ofis için pozitif kategori sayısı küçük (`corporate_or_business_office` 1.402, `coworking_space` 407) ve rakip/kümeleşme kuralı yok.

---

## 4. Rapora eklenmesi gereken eksikler

1. **Yönetim sınırı verisi:** ilçe (ve mahalle) poligonları nereden gelecek, lisansı ne; ilçe filtresi, ilçe bloklu CV, kira ilçe tabanı ve leave-one-district-out hepsi buna bağlı.
2. **OSM kararı:** önceki "OSM verisi kullanma (ODbL)" kararının bilinçli olarak kaldırıldığı veya sınırlandığı (veri mi, yalnızca harita zemini mi); `ATTRIBUTION.md:31` ve `poi_cek.py:4` ile uyum. Hukuki sonuç konusunda bir şey söylemiyorum, bilmiyorum.
3. **Çözünürlük politikası:** res 9 skor katmanlarının res 8 bölgelere nasıl indirileceği (toplama kuralı) veya hattın res 8'de yeniden kurulup kurulmayacağı.
4. **Şehir parametresi tasarımı:** dosya adlandırma (`<sehir>`), yol sabitlerinin kaldırılması, `*_calistir.py` betiklerinin yeniden yazımı ve bunlar için test; rapor yalnızca kural 12'yi ekliyor.
5. **Var olan ajan tanımlarının güncellenmesi** (`.claude/agents/*.md` 3 dosya) ve `CLAUDE.md:8`.
6. **Mevcut verinin korunması:** `data/ham/overture/*_2026-11-18.parquet` rapor 6'daki "Overture arşivi" mantığıyla aynı, ilk arşiv anıdır; ham veri git dışı olduğu için yedeği sorulmalı. `tur_pop_2025_CN_100m_R2025A_v1.tif` tüm Türkiye dosyasıdır (`nufus_cek.py:13-14`) ve Sakarya nüfusu için yeniden indirmeyi gereksiz kılar; silinmemeli.
7. **Bağımlılıklar:** yeni paketlerin (streamlit, streamlit-folium, lightgbm, shap, osmnx, vb.) listesi ve sürüm sabitleme (`requirements` dosyası yok).
8. **Lisans ve ticari durum:** Endeksa (ücretli) ve ticari ilan kullanımı projenin "şimdilik ticari değil, ücretsiz kaynak" tercihiyle nasıl uzlaşacak; VIIRS lisansı doğrulanmadı (`data/KUNYE.md:11`); kod lisansı belirsiz ve depo herkese açık (`README.md:51-52`). Rapor §5 paylaşımda lisansları yalnızca anıyor.
9. **Gündüz nüfusu/hane verisi** için kaynak ve vekil tanımı (kafe-ofis-yazılım ofisi profilleri bu vekillere dayanıyor).
10. **Kapanış verisi gerçekliği:** `operating_status` ile README çelişkisinin (Bölüm 2 madde 9) çözülmesi, kapanış testi gerçekten yapılabilir mi diye bir ön ölçüm.
11. **Çıktı dosyası düzeni:** `features/endeks_*` ile `data/uygulama/<sehir>/skor_*` arasındaki tutarsızlık; KUNYE kaydı için hangisinin kanonik olduğu.
12. **İç tutarsızlıklar:** "tek kural" / "üç değişiklik" (`:19` / `:38`); Overture `categories` tarihi (Eylül / 2026-08-19 bağlantısı).
13. **Kapı 5 maddesi:** "dosya tarihi bunu gösteriyor" (`:263`) kırılgandır (dosya tarihi değişir); commit zamanı veya hash ile kanıtlamak daha sağlam.
14. **`data/firma/` sınırı** uygulamada korunuyor (`:161`) ama Streamlit içinden bu klasöre erişimi engelleyen bir kontrol testi (örn. `rapor_sayi_kontrol.py:41`'deki yasak yol mantığının uygulamaya taşınması) yazılı değil.

---

## 5. Bilmediklerim

- Rapor 3'ün içeriği ("Bölüm 7.6a", "Rapor 3'teki dosya adları"); bu klasörde yok.
- Overture `categories` alanının kaldırıldığı sürüm ve tarih (rapor Eylül diyor, kaynak bağlantısı 2026-08-19); sürüm notlarını açmadım.
- Overture'un 60 günlük saklama süresi, bir sonraki sürümün (16 Aralık 2026) tarihi.
- İBB ray yolcu veri setinin varlığı, koordinat kapsamı, lisansı, Sakarya portalının içeriği, Emlakjet/Endeksa kullanım koşulları, Sahibinden koşulları (hiçbirini açmadım).
- Sakarya'nın bbox'ı, hücre sayısı, Overture POI yoğunluğu, WorldPop/VIIRS kapsamı (ülke dosyası Sakarya'yı kapsamalı, ancak kırpma denenmedi).
- OSM kullanımının lisans sonuçları (ODbL türetilmiş veri koşulları).
- `*_calistir.py` betiklerinin bugün yeniden çalıştırıldığında aynı çıktıyı verip vermediği (çalıştırılmadı).
- Yeni sektörlerin Overture pozitif kategorilerinin doğruluğu ve tamlığı (yalnızca sayı alındı, kalite ölçülmedi); metro/tren/tramvay kategorilerinin varlığı (sayım yalnızca ilk 30 eşleşmeyi gördü; `bus_station` 483 görüldü).
- Kapalı işletme sayısı (`operating_status`).
- PNG haritaları üreten betiğin yeri (envanterden devam eden bilinmeyen).
- İş yükü tahminlerinin takvim karşılığı (bilmiyorum; rapor kendi Hafta 10-18 takvimini veriyor, doğrulayamam).
- LightGBM'in bu Python sürümünde (3.15.2) kurulabilirliği (denenmedi).

---

## Özet (10 satır)
1. Rapor §2 tablosu: 10 satırdan 3 doğru, 6 kısmen, 1 yanlış (harita çıktısı: mevcut olan PNG, rapor HTML/KML/folium varsayıyor).
2. `categories` uyarısı kod için gereksiz: kodda hiç kullanılmadı, `taxonomy`/`basic_category` zaten kullanılıyor.
3. H3 çözünürlüğü çelişkisi: tüm katmanlar res 9; rapor res 8 ve ~1 km² bölge varsayıyor, res 8'e geçiş yolu tanımsız.
4. Şehir parametresi yok: `--bbox` argüman ama dosya adları ve çalıştırıcılar İstanbul'a sabit; poligon sınır yok.
5. İlçe/mahalle sınır verisi yok; ilçe filtresi, ilçe bloklu CV ve ilçe dışlama kira testi buna dayanıyor ve rapor bu kaynağı anmıyor.
6. Önceki "OSM kullanma (ODbL)" kararı (`tasks/faz1-araclar.md:29`, `ATTRIBUTION.md:31`) raporda anılmıyor; OSMnx, OSM geçmişi ve OSM binaları bu kararı tersine çeviriyor.
7. Ağırlıkları ajan yazamaz (`model-ajani.md:13`); `CLAUDE.md:8` ve 3 ajan tanımı güncellenmeli; "tek kural" / "üç değişiklik" tutarsız.
8. Kurulu olmayan paketler: LightGBM, SHAP, OSMnx, Streamlit; kira verisi, yaya verisi, T0 tarihli veri ve zamansal test altyapısı yok.
9. İş yükü: 5.0 ve 5.1 küçük; 5.2-5.6 büyük (veri ve karar bağımlı); en hazır sektör market.
10. Bilmediklerim: Rapor 3, dış kaynakların içeriği, Sakarya kapsamı, kapalı işletme sayısı, OSM lisans sonuçları. Korunması gerekenler: `data/ham/overture/` (ilk arşiv) ve Türkiye geneli WorldPop dosyası (Sakarya için).
