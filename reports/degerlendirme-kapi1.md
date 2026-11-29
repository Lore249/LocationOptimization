Öneri: KAPI 1 GEÇEBİLİR

# Değerlendirme: Kapı 1 — Veri (Faz 1)

Kapıyı kullanıcı geçirir. Bu belge yalnızca bir öneridir. Kontrol listesi: tasks/kapi-kontrol-listesi.md, "Kapı 1 — Veri (Faz 1)" bölümü.
Belgenin yapısı: önce "Tur 2 (yeniden denetim)" (güncel). Altında "Tur 1 (ilk denetim, GEÇMİŞ)" olduğu gibi duruyor.

# Tur 2 (yeniden denetim)

## Zaman damgası ve kanıt anı
- Denetim 2026-11-29'da, 09:15:30 ile 09:18:21 (+0300) arasında yapıldı. Bu bir anlık görüntüdür; kanıtlar bu aralıkta alındı.
- `find ... -newermt "2026-11-29 09:15:00"` 09:18:21'de boş döndü, yani denetim sırasında hiçbir dosya değişmedi. Bu dosya (reports/degerlendirme-kapi1.md) yazılmadan önceki durum budur.
- Denetimden 47 saniye önce değişmiş bir dosya var: reports/degerlendirme-faz1-h3-tablo.md (2026-11-29 09:14:43, 11.964 bayt). Bu durumu yalnızca bilgi olarak yazıyorum.
- Bağımsız hesap betikleri: C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\kapi1_tur2\ (h3tablo.py, poi_siyasi.py, idx.py, viirs.py). Hepsi `python -I` ile çalıştı. Proje betikleri içe aktarılmadı.
- Kanıt dosyaları (değiştirilme zamanı, bayt):

| Dosya | Değiştirilme | Bayt |
|---|---|---|
| data/KUNYE.md | 11-28 14:35:07 | 2.475 |
| data/islenmis/h3_istanbul.parquet | 11-28 14:34:34 | 1.557.835 |
| data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif | 11-28 13:35:08 | 1.006.989 |
| data/ham/worldpop/tur_pop_2025_CN_100m_R2025A_v1.tif | 11-28 13:35:08 | 77.387.739 |
| data/ham/overture/places_istanbul_bbox_2026-11-18.parquet | 11-28 14:28:21 | 74.306.437 |
| data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet | 11-28 14:29:05 | 1.660.183 |
| data/ham/viirs/viirs_2025_istanbul_bbox.tif | 11-28 14:25:49 | 106.402 |
| reports/viirs_istanbul_2019.png / _2023.png / _2025.png | 11-28 14:25:35 / 14:25:42 / 14:25:47 | 35.021 / 34.862 / 35.011 |
| reports/veri-h3-ozet.md | 11-28 14:35:07 | 5.262 |
| reports/veri-viirs-istanbul.md | 11-28 14:30:41 | 4.412 |
| reports/model-araclar.md | 11-28 14:37:33 | 113.455 |
| tools/poi_cek.py / tools/viirs_cek.py / tools/h3_indirge.py | 14:27:51 / 14:13:03 / 13:53:23 | 14.094 / 4.011 / 7.316 |

## Madde madde

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | Her veri kaynağı data/KUNYE.md içinde var (kaynak, sürüm, çekim tarihi, lisans) | GEÇTİ | data/KUNYE.md (2.475 bayt) 3 bölüm ve 4 satırdan oluşuyor; başlıklar "Faz 1". Satırlar: **WorldPop:** Global2 TUR constrained, DOI 10.5258/SOTON/WP00840; R2025A v1, yıl 2025; çekim 2026-11-28; CC-BY-4.0, atıf zorunlu. **Overture Places:** şema v2.0.0; sürüm 2026-11-18.0; çekim 2026-11-28; CDLA-Permissive-2.0 / Apache-2.0 (NOTICE) / CC0. Places 432226 ve market 9615 sayıları dosyalarla aynı (aşağıda madde 3). **VIIRS:** NOAA/EOG VNL; ANNUAL_V21 (2019), ANNUAL_V22 (2023, 2025); çekim 2026-11-28; GeoTIFF 241x121 (dosyayla aynı, madde 6). Lisans alanı dolu ama içeriği "lisans koşulları doğrulanmadı". Bu, görevin istediği dürüst ifadedir; ticari uygunluk kullanıcıya bırakıldı (9b). **Türetilmiş tablo:** girdi kaynakları, H3 res 9, 40132 hücre (tabloyla aynı), üretim 2026-11-28, lisans birleşimi notu. |
| 2 | data/islenmis/h3_istanbul.parquet var ve boş değil | GEÇTİ | 1.557.835 bayt. h3tablo.py: 40.132 satır, 25 sütun, `h3` benzersiz. Bütün hücreler geçerli ve çözünürlük 9 (`{9: 40132}`). Hiçbir sütunda NaN yok. Sütunlar: h3, nufus, poi_toplam, market_toplam, 15 market_zincir_*, 3 market_format_*, isik, ayrıca lat ve lng. |
| 3 | Market POI'leri zincir ve format sütunlarıyla etiketli; "bilinmiyor" oranı raporlanmış | GEÇTİ | **Ham market dosyası** (poi_siyasi.py): 9.615 satır, id benzersiz. zincir, format ve nokta_turu sütunlarında boş değer yok. zincir bilinmiyor 3.620 / 9.615 = 0,376495; format bilinmiyor 0. zincir_kaynak brand 5.502 / isim_kurali 493 / bilinmiyor 3.620. Format mahalle market 9.223 / süpermarket 264 / indirim 128. nokta_turu magaza 9.560 / toptan 55. **Tablo düzeyi** (h3tablo.py): zincir toplamları a101 2395, bilinmiyor 3620, bim 75, sok 2040, migros 612 vb.; format toplamları 128 / 9223 / 264. Her satırda zincir ve format sütunlarının toplamı market_toplam'a eşit. **Raporlandığı yerler:** reports/model-araclar.md Bilinmeyenler ("3.620 / 9.615 (%37,6)"), Değişiklik 4 satır 93, reports/veri-h3-ozet.md ("3620 market kaydında zincir etiketi bilinmiyor"). Hepsi benim sayılarımla aynı. |
| 4 | Boş hücre oranı raporlanmış | GEÇTİ | Kendi hesabım (tanım: nufus = 0 VE poi_toplam = 0): 20.411 / 40.132 = **0,508597**. Sıfır oranları: nufus 0,516471, poi_toplam 0,698146, market_toplam 0,894224. reports/veri-h3-ozet.md'deki değerler ("20411 hücre, oran 0.508597" ve sütun tablosu) bunlarla aynı. Rapor, deniz alanının bu orana dahil olduğunu ölçüm tanımı olarak yazmış. |
| 5 | Toplam nüfus kaynakla aynı mertebede (en fazla %2 fark ya da fark açıklanmış) | GEÇTİ | Tablo toplamı 16.423.820,9222. Kaynak raster, nodata maskeli float64 toplamı 16.423.820,9222; göreli fark %0,00000000. Aynı maskeli diziyi float32 ile toplayınca 16.423.822,0000 çıkıyor (fark 1,08; %0,0000066). Rapor bu farkın nedenini "doğrulanmadı" diye bırakmıştı. Ben aynı veriyi iki farklı veri tipiyle topladım ve bu farkı yeniden ürettim; dolayısıyla fark yalnızca toplama hassasiyetinden geliyor. İki karşılaştırma da %2 sınırının çok altında. Kenar notu: merkezi bbox dışında kalan 93 hücre var (5.561,71 kişi, 116 POI). Hücre evreni bbox'a değen hücreleri de kapsadığı için toplam korunuyor. |
| 6 | Gece ışığı kurulduysa: PNG'ler boş/siyah değil, değer aralığı makul | GEÇTİ (kuruldu yolu) | Kullanıcı ışığın tabloya gireceğine karar verdi (tasks/faz1-h3-tablo.md). **PNG'ler** (viirs.py): üçünün de PNG imzası doğru, hepsi 1000x502 gri ton. Benzersiz değer 255 / 254 / 254; siyah olmayan piksel oranı üçünde de 1,0. Parlaklık ortalaması 65,73 / 66,93 / 69,85, maks 255. 2019 ile 2023 PNG'leri birbirinin kopyası değil (ortalama piksel farkı 6,21). En güney kafes satırının batısı 2-5 (karanlık), orta bant yaklaşık 120. **GeoTIFF** data/ham/viirs/viirs_2025_istanbul_bbox.tif: TIFF imzası `MM\0*`, EPSG:4326, 241x121, 1 bant, piksel 0,0041666667°, nodata None. bbox'ı kapsıyor (28,497918 / 40,797916 / 29,502085 / 41,302083). Değerler min 0,3988, ortalama 18,9757, maks 289,1242; negatif 0, NaN 0; 100'ün üstünde 415 piksel. Merkezi bbox içinde kalan 120x240 pikselin ortalaması 19,1126. **Raporla karşılaştırma:** JSON ortalamaları 2019 18,6019 (V21), 2023 18,2343 (V22), 2025 19,2231 (V22). PNG'den (min=0, max=60) bulduğum eşdeğerler 15,47 / 15,75 / 16,44; 60'ta kesildikleri için alttan sınırdır ve aynı mertebededir. Fark satırını kendim hesapladım: 2023 − 2019 = −0,367645 nW/cm²/sr, %−1,9764. Bu, reports/veri-viirs-istanbul.md ile aynı; V21/V22 sürüm notu raporda var. **Tablo:** `isik` NaN 0. 40.132 hücre merkezini GeoTIFF'ten kendim örnekledim; tabloyla uyuşmazlık 0, raster dışında kalan merkez 0. Değer aralığı makul: deniz dahil bbox ortalaması yaklaşık 19, şehir merkezinde yüksek değerler. Maks 289'un yeri raporda yazılı; nedeni incelenmemiş, aşağıda kullanıcıya bırakıldı. |
| 7 | Siyasi veri indirilmemiş | GEÇTİ | **Gerekçe:** Siyasi görüş verisi (seçim sonucu, oy oranı vb.) hiç indirilmemiş. Projedeki tek veri dosyaları WorldPop (2 tif), Overture (2 parquet), VIIRS (1 tif) ve H3 tablosu (`find` ile *.parquet/csv/json/tif/gpkg/shp/xlsx/zip/pkl/feather araması; data/firma/ boş). Kaynak URL'leri: yalnızca data.worldpop.org. Diğer erişimler Overture `record_batch_reader` (tools/poi_cek.py:300) ve Earth Engine `ImageCollection` (tools/viirs_cek.py:50). "secim sonuc / oy oran / ysk / vote_share / election_result" araması tools/, tests/ ve KUNYE'de eşleşme vermedi. Genel Overture POI indirmesinde siyasi kuruluş kategorili 460 kayıt vardı (Tur 1'de ben de saymıştım). Kullanıcı kararıyla bunlar ve ad tabanlı 25 parti teşkilatı kaydı çıkarıldı. **Diskte kalmadığının kanıtı** (poi_siyasi.py): places dosyasında (432.226 satır) taxonomy.primary, hierarchy, alternates ve basic_category alanlarında "politic / election / campaign / party_office" içeren kategori değeri 0; market dosyasında da 0. Adında "partisi" geçip teşkilat ifadesi içeren kayıt 0. Çıkarılan kayıtları ayrıca hiçbir dosyada bulamadım: data/ altında başka veri dosyası yok, yedek kopya yok. **Bilinçli kalanlar** (kullanıcı kararı seçenek b): adında "partisi" geçen 33 kayıt places'te tutuldu. Bunların 15'i (birleşim; kelime başına temsilciligi 4, il 4, ilce 5, secim 2, burosu 1) listede olmayan örgütsel bir kelime içeriyor ve bu sayı bir üst sınır. Market kümesinde bu kayıtlardan 0 var. Bu 33 kayıt poi_toplam'a giriyor. Bunlar yer kaydıdır, siyasi görüş değişkeni değil. Bu 33 kaydın tam adlarının proje metin dosyalarında (reports, tasks, data/*.md, tools, tests, CLAUDE.md) geçme sayısı 0; adlar yazdırılmadan kodla kontrol edildi. |
| 8 | python -m pytest -q geçiyor | GEÇTİ | `python -m pytest -q` sonucu: `...............................................  [100%]` / `47 passed in 2.10s`. `--collect-only` dağılımı: test_h3_indirge 10, test_nufus_cek 4, test_poi_cek 18, test_viirs_cek 11, tools/test_huff 4. |
| 9a | Kullanıcının gözle bakacakları: PNG haritalarının şehir yapısıyla uyumu | KULLANICIYA BIRAKILDI | Aşağıdaki "Kullanıcının gözle bakacakları" bölümünde, madde 1. |
| 9b | Kullanıcının gözle bakacakları: lisans notları ticari kullanıma uygun mu | KULLANICIYA BIRAKILDI | Aşağıdaki bölümde, madde 2. Bağlam: proje şimdilik ticari değil (KUNYE satırlarında da yazılı). Bu yalnızca bağlam bilgisidir, karar değildir. |
| Ek | Faz 1 denetimleri (listede ayrı madde değil; CLAUDE.md kural 2) | GEÇTİ | `head -1` sonuçları, hepsi "Karar: KABUL": degerlendirme-faz1-araclar, -araclar-degisiklik1, -degisiklik2 (Revizyon A dahil), -degisiklik3, -degisiklik4, -h3-arac (Tur 3), -h3-isik (Tur 2), -h3-tablo, -viirs-arac (Tur 3; tif/tif_bayt null davranışı yönetici kararıyla kabul edilmiş, satır 103/112), -viirs-istanbul (Tur 2). |
| Ek | Değişiklik 4 notu (tasks/faz1-araclar-degisiklik4-not.md; ayrıca denetlenmemişti) | GEÇTİ | reports/model-araclar.md "Tutulan partisi kayıtlarında..." alt bölümünde ad yok. Yukarıdaki kodlu kontrol 0 ad buldu; çıktı bloklarında da yalnızca sayılar var. Sayılar benimkiyle aynı: 33 tutulan, birleşim 15, kelime başına 4/4/5/2/1 (toplam 16; "16 ile 15 arasındaki farkın açıklaması" doğru). Market 0 ve poi_toplam'a giriş (432.226 içinde) doğru. Kullanıcı kararı "seçenek b, 2026-11-28" yazılı; okuma rehberi (satır 4) güncellenmiş. 1 bayt fark açıklaması kısmen doğrulandı: market parquet'inde `__index_level_0__` sütunu var (pandas index meta). Değerleri 101 ile 432.213 arasında ve güncel places dosyasındaki satır konumlarıyla 9.615 kaydın hepsinde id eşleşiyor (idx.py, oran 1,0). Bu, index değerlerinin 25 satır çıkarıldıktan sonra kaydığını gösteriyor. Eski dosya diskte olmadığı için "tam 1 bayt" farkını yeniden üretemedim. Bu bir kapı maddesi değil. |

## Kalan eksikler
Kapı 1 listesinde GEÇMEDİ madde yok. Kapıyı engellemeyen, metinsel küçük notlar:
1. reports/veri-viirs-istanbul.md "Geçmiş" bölümünde "faz2- adıyla" ifadesi var. Bu tarihsel bir kayıt; düzeltme gerekmiyor.
2. reports/veri-h3-ozet.md'deki "float32 yuvarlaması (doğrulanmadı)" notu artık bu denetimle doğrulandı (madde 5). İsterseniz raporda güncellenebilir.

## Kullanıcının gözle bakacakları
1. **PNG ve şehir yapısı:** reports/viirs_istanbul_2019.png, reports/viirs_istanbul_2023.png, reports/viirs_istanbul_2025.png (hepsi 1000x502 gri ton, min=0 max=60 ölçek). Kontrol edilecekler:
   - Tarihi Yarımada, Beyoğlu–Şişli–Levent, Kadıköy–Ataşehir ve havalimanları parlak mı?
   - Marmara Denizi, Karadeniz kıyısı ve kuzey ormanları karanlık mı? Boğaz bir karanlık şerit olarak seçiliyor mu?
   - GeoTIFF'in en parlak 2x2 pikseli yaklaşık 28,975 D / 41,004 K'de (maks 289,1; reports/veri-viirs-istanbul.md). Bu nokta yerel bilgiyle tutarlı mı (liman/ışıklı alan vb.)?
   - 2019 (V2.1) ile 2023/2025 (V2.2) farklı işleme sürümleri. Görsel farkların bir kısmı bundan kaynaklanabilir.
2. **Lisanslar:** data/KUNYE.md ve reports/model-araclar.md "Lisans ve atıf".
   - WorldPop CC-BY-4.0: atıf zorunlu (DOI 10.5258/SOTON/WP00840).
   - Overture: çoğunlukla CDLA-Permissive-2.0. Foursquare kayıtları Apache-2.0 ve NOTICE gerekiyor (rapora göre market kümesinde 260). AllThePlaces CC0. Atıf "Overture Maps Foundation". Kayıt bazında lisans `sources` alanında.
   - VIIRS/EOG: lisans ve ticari kullanım "doğrulanmadı". Earth Engine ticari olmayan katmanda kullanıldı.
   - Bağlam: proje şimdilik ticari değil. Ticari teslimattan önce VIIRS ve Earth Engine koşulları özellikle okunmalı.
3. **Bilinçli olarak tutulan kayıtlar:** places'te adında "partisi" geçen 33 kayıt (en fazla 15'i örgütsel kelime içeriyor) ve market kümesinde kalan "group"/"depo" gürültüsü (11 kayıt; reports/model-araclar.md satır 111). Bu kararlar (seçenek b ve Revizyon A takası) sizin kararınızdır; poi_toplam ve market_toplam'a girdiklerini bilerek onaylayın.

## Bilgi (madde durumu değildir; kapı kararını etkileyebilecek açık riskler)
- **Sürüm kontrolü:** git'te yalnızca tek bir commit var (94a2d30 "Faz 1 tamamlandı"; içeriği .gitignore + boş KUNYE). tools/, tests/, reports/, tasks/ ve data/islenmis/ izlenmiyor (`git status`: `??`); data/ham/ .gitignore'da; data/KUNYE.md değişikliği commit edilmemiş. Kodun ve raporların geçmiş sürümleri geri alınamaz; Tur 1'de de eski sürüm karşılaştırması bu yüzden yapılamamıştı. Commit mesajı da fazın bittiğine kanıt sayılmaz (CLAUDE.md kural 11).
- **Zincir bilinmiyor oranı yüksek:** 3.620 / 9.615 (%37,65). BİM 75 kaydın 74'ü isim kuralından geliyor; brand ile doğrulanabilen yalnızca 1. Zincire bağlı skorlar (Faz 2 arz boşluğu) bu belirsizliği taşır.
- **Toptan noktalar:** market_toplam 55 toptan noktayı da sayıyor (nokta_turu tabloda sütun değil). Toptan 55 = bilinmiyor 27, Bizim Toptan 15, Metro 10, Migros 2, Hakmar 1 (toptan.py).
- **Boş ve deniz hücreleri:** Boş hücre oranı 0,5086 deniz ve orman hücrelerini de içeriyor. Merkezi bbox dışında 93 hücre var. Faz 2'de skor evreninin nasıl süzüleceği (ör. nufus > 0) bir karar konusu.
- **Kapalı ve güncel olmayan işletmeler:** Market kayıtlarında operating_status boş; kapalı mağazalar ayırt edilemiyor. POI (2026-11-18), nüfus (2025 modeli) ve ışık (2025) farklı zamanları temsil ediyor.
- **WorldPop:** BM toplamına göre düzeltilmemiş. bbox toplamı (16,42 milyon) resmi nüfusla karşılaştırılmadı.
- **Siyasi süzgecin sınırı:** Adında "partisi" geçmeyen parti birimleri (kısaltma kullananlar vb.) ad süzgeciyle yakalanmaz. Kategori süzgeci yalnızca iki açık siyasi kategoriyi kapsıyor; social_or_community_service gibi kamu/sivil kategoriler tutuldu.
- **VIIRS GeoTIFF'te nodata tanımlı değil:** Şu anki değerlerde NaN ve negatif yok. İleride başka bir yıl indirilirse aynı kontrol tekrarlanmalı.
- **Vekil doğrulamada döngüsellik (Faz 3 riski):** Zincir konumları ile POI aynı kaynaktan (Overture) geliyor.

---

# Tur 1 (ilk denetim, GEÇMİŞ; 2026-11-28 14:08–14:13) — o anki öneri: KAPI 1 GEÇEMEZ

Aşağıdaki metin Tur 1'deki hâliyle duruyor; sayıları ve durumları güncel değil.

## Değerlendirme: Kapı 1 — Veri (Faz 1) [Tur 1]

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Kontrol listesi: tasks/kapi-kontrol-listesi.md, "Kapı 1 — Veri (Faz 1)" bölümü. CLAUDE.md'deki "Rapor 1 / Bölüm 8" dosyası projede yok; liste bu dosyadan alındı.
Bağımsız hesap betikleri: C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\kapi1\ (nufus.py, poi.py, poi2.py, png.py, pol.py). Hepsi `python -I` ile çalıştırıldı. Proje betikleri içe aktarılmadı.
Kapıyı kullanıcı geçirir. Bu belge yalnızca bir öneridir.

## Denetim zaman damgası ve kanıt anı (anlık görüntü)
- Bu denetim bir anlık görüntüdür. Denetim aralığı: 2026-11-28 yaklaşık 14:08 ile 14:13 (+0300) arası. Başlangıç: ilk dosya listesinde tasks/kapi-kontrol-listesi.md 14:08:03 tarihliydi, tasks/faz1-viirs-arac-duzeltme1.md (14:09:09) henüz yoktu. İlk rapor yazımı 14:11:53. Son durum kontrolü (`date` + `stat`) 14:12:45.
- Kanıtlar 14:08–14:12 arasında alındı. `python -m pytest -q` sonucu (39 passed), nufus.py, poi.py, poi2.py, png.py, pol.py çıktıları ve grep/ls sonuçları bu aralığa ait.
- 14:12:45'teki `stat` ile kanıt dosyalarının denetim boyunca değişmediği doğrulandı (değiştirilme zamanı ve bayt):

| Dosya | Değiştirilme | Bayt |
|---|---|---|
| data/KUNYE.md | 13:36:21 | 905 |
| data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif | 13:35:08 | 1.006.989 |
| data/ham/worldpop/tur_pop_2025_CN_100m_R2025A_v1.tif | 13:35:08 | 77.387.739 |
| data/ham/overture/places_istanbul_bbox_2026-11-18.parquet | 13:34:26 | 74.463.837 |
| data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet | 13:55:03 | 1.660.529 |
| reports/viirs_istanbul_2023.png | 13:45:03 | 34.862 |
| tools/viirs_cek.py | 13:52:54 | 3.025 |
| tests/test_viirs_cek.py | 13:52:54 | 952 |
| tools/h3_indirge.py / tests/test_h3_indirge.py | 13:53:23 | 7.316 / 8.181 |
| tools/poi_cek.py / tests/test_poi_cek.py | 13:54:55 | 10.431 / 6.389 |
| reports/model-araclar.md | 14:05:38 | 67.604 |
| reports/hesaplama-h3-arac.md / reports/hesaplama-viirs-arac.md | 14:05:38 | 8.262 / 2.543 |
| reports/veri-viirs-istanbul.md | 14:05:42 | 2.421 |
| reports/degerlendirme-faz1-*.md (5 dosya) | 14:05:38 | değişmedi |
| data/islenmis/ | boş | – |
| data/ham/viirs/ | yok | – |

- Denetim sırasında değişen veya oluşan dosyalar. Hepsi yönetici görev dosyası; hiçbiri kanıt dosyası değil:
  - tasks/faz1-viirs-arac-duzeltme1.md: 14:09:09'da yeni oluştu (2.875 bayt). Başlama koşulu "Kapı 1 denetimi tamamlandıktan sonra".
  - tasks/faz1-h3-isik-duzeltme1.md: 14:12:17'de yeni oluştu (1.322 bayt).
  - tasks/faz1-viirs-istanbul.md: 14:12:17'de değişti. Okuduğumda 3.421 bayttı, şimdi 5.281 bayt. Eklenen bölüm "Güncelleme (yönetici) — yeniden çalıştırma" (2019, 2023 ve 2025 + GeoTIFF; başlama koşulu viirs-arac KABUL). Madde 6'daki kararımı değiştirmiyor: dosyalar henüz üretilmedi.
- Yöneticinin bildirimine göre (2026-11-28) bu andan sonra hesaplama-ajani tools/viirs_cek.py, tests/test_viirs_cek.py ve reports/hesaplama-*.md dosyalarını değiştirecek. POI işini başka bir değerlendirici denetleyecek. Yukarıdaki zamanlardan sonra yapılan değişiklikler bu denetimin kapsamında değildir. Kapı 1, eksikler tamamlandıktan sonra yeniden denetlenmelidir. Bu belgedeki satır numaraları (ör. hesaplama-h3-arac.md satır 32/49, viirs_cek.py satır 66-68) yukarıdaki sürümlere aittir.

Kısa gerekçe: Ham nüfus ve POI verisi var, sayıları bağımsız hesapla birebir tutuyor. Testler geçiyor. Siyasi veri yok. Kapı yine de açılamaz:
- Kapının merkezindeki dosya data/islenmis/h3_istanbul.parquet üretilmemiş. Bu yüzden üç madde (tablo, boş hücre oranı, nüfus karşılaştırması) kanıtsız kalıyor.
- Gece ışığı kurulum kararı alınmış ama eksik: 2019 PNG yok, VIIRS GeoTIFF yok, KUNYE satırı yok.
- Dört Faz 1 denetimi açık.

## Madde madde

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | Her veri kaynağı data/KUNYE.md içinde var (kaynak, sürüm, çekim tarihi, lisans) | GEÇMEDİ | data/KUNYE.md 905 bayt, 2 kaynak satırı var. **WorldPop:** kaynak (Global2, TUR, constrained, DOI 10.5258/SOTON/WP00840), sürüm (R2025A v1, yıl 2025), çekim tarihi (2026-11-28) ve lisans (CC-BY-4.0) var. **Overture Places:** kaynak (şema v2.0.0), sürüm (2026-11-18.0), çekim tarihi (2026-11-28) ve lisans (CDLA-Permissive-2.0 / Apache-2.0 / CC0) var. **VIIRS: satır YOK.** `grep -i viirs data/KUNYE.md` boş dönüyor. reports/veri-viirs-istanbul.md de "KUNYE.md güncellenmedi" diyor. Ek sorunlar: (a) Başlık "Faz 2 kaynak satırları" diyor. CLAUDE.md kural 11'e göre nüfus ve POI Faz 1 işidir. (b) Overture satırında "market alt kümesi 9646" yazıyor. Güncel dosyada 9.623 satır var (aşağıda madde 3). (c) Türetilmiş H3 tablosu için satır yok. Tablo üretilmediği için bu beklenen bir durum. |
| 2 | data/islenmis/h3_istanbul.parquet var ve boş değil | GEÇMEDİ | `ls -la data/islenmis` sonucu: klasör boş, yalnızca `.` ve `..` var. `find data -type f` 5 dosya listeliyor: KUNYE.md, 2 Overture parquet, 2 WorldPop tif. h3 dosyası yok. tasks/faz1-h3-tablo.md bekliyor. Önkoşullarından faz1-h3-isik hâlâ RED (aşağıda "Ek" satırı). |
| 3 | Market POI'leri zincir ve format sütunlarıyla etiketli; "bilinmiyor" oranı raporlanmış | GEÇTİ (ham dosya ve rapor düzeyinde) | data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet 1.660.529 bayt. poi.py: 9.623 satır, id benzersiz. `zincir`, `zincir_kaynak`, `format`, `nokta_turu` sütunları var ve hiçbirinde boş değer yok. zincir bilinmiyor 3.626 / 9.623 = 0,376806; format bilinmiyor 0 / 9.623 = 0,0. zincir_kaynak dağılımı brand 5.504 / isim_kurali 493 / bilinmiyor 3.626. Format dağılımı mahalle market 9.228 / süpermarket 264 / indirim 131. nokta_turu dağılımı magaza 9.568 / toptan 55. poi2.py: brand boş 3.890, bunların 3.397'si bilinmiyor; brand dolu ve bilinmiyor 229; BİM = isim_kurali 74 + brand 1. Hepsi reports/model-araclar.md "Revizyon A" tablosu (satır 15-28) ve "Bilinmeyenler" (satır 834) ile birebir aynı. Bu madde için iki not var: H3 tablosunun `market_zincir_*` / `market_format_*` sütunları üretilmediği için tablo düzeyinde doğrulanamadı. Bu etiketleri üreten Değişiklik 1 RED'de, Değişiklik 2 + Revizyon A hiç denetlenmedi (bkz. "Ek"). |
| 4 | Boş hücre oranı raporlanmış | GEÇMEDİ | Bu oranın tanımı H3 tablosuna dayanıyor (tasks/faz1-h3-tablo.md: nufus = 0 VE poi_toplam = 0 olan hücreler / tüm hücreler). Tablo ve reports/veri-h3-ozet.md yok (`ls reports` bu dosyayı listelemiyor). Rasterdaki nodata oranı (457.655 / 720.000, model-araclar.md satır 842; nufus.py ile 720.000 − 262.345 = 457.655 doğrulandı) H3 boş hücre oranı yerine geçmez. |
| 5 | Toplam nüfus kaynakla aynı mertebede (en fazla %2 fark ya da fark açıklanmış) | GEÇMEDİ | Kaynak tarafı kanıtlandı, karşılaştırma yapılamadı. nufus.py, kırpılmış raster (data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif, 1.006.989 bayt): 1200x600, EPSG:4326, nodata -99999, 262.345 geçerli hücre, toplam **16.423.820,92**, min 0, maks 506,164, negatif 0. Tam Türkiye rasterından (77.387.739 bayt) bağımsız pencereyle aynı toplam çıktı: 16.423.820,92. Kenarda kısmen giren pikseller de dahil edilince 16.434.632,30 çıkıyor. Fark 10.811 kişi ve 340 hücre, yani %0,066. Bu sayı model-araclar.md satır 835 ile aynı. Ancak maddenin istediği "tablo toplamı ile kaynak toplamı" karşılaştırması tablo olmadığı için yapılamıyor. Kanıtı olmayan karşılaştırma GEÇMEDİ sayılır. |
| 6 | Gece ışığı kurulduysa: PNG'ler boş/siyah değil, değer aralığı makul; kurulmadıysa "uygulanmadı" | GEÇMEDİ | "Uygulanmadı" seçeneği bu durumda kullanılamaz. Kullanıcı 2026-11-28'de ışığın tabloya gireceğine karar vermiş (tasks/faz1-h3-tablo.md, tasks/faz1-h3-isik.md), yani katman kurulum kapsamında. **2023 PNG geçiyor:** reports/viirs_istanbul_2023.png 34.862 bayt, PNG imzası doğru, 1000x502, mod L (gri). png.py sonuçları: benzersiz değer 254, tam siyah piksel oranı 0,0, parlaklık min 2 / ort 66,93 / maks 255, medyan 16, p90 255. Pikselin %32,7'si 50'nin üstünde, %12,0'si 250'nin üstünde. Bu dağılım, karanlık deniz/kırsal zemin üzerinde parlak bir kentsel kümeyi gösteriyor. Kaba 4x10 kafeste en güney satırın batı ve ortası 3-9 (karanlık), orta satırlar 105-196 (parlak). Raporda ortalama ışık 18,234 nW/cm²/sr (reports/veri-viirs-istanbul.md, betik JSON'u). Benim PNG'den min=0 / max=60 doğrusal ölçekle bulduğum eşdeğer 15,75 (60'ta kesildiği için alttan sınır). İkisi aynı mertebede; deniz dahil bbox ortalaması olarak makul. **2019 eksik:** `ls reports/*.png` yalnızca viirs_istanbul_2023.png'yi listeliyor. reports/veri-viirs-istanbul.md'de "2019 için veri yok" hatası ve "2019 PNG'si yok, fark hesaplanamadı" yazıyor. Araç düzeltildi (2019 artık ANNUAL_V21'e gidiyor; tests/test_viirs_cek.py 8 test geçiyor) ama yeniden çalıştırılmadı. **Tablo girdisi yok:** data/ham/viirs/ klasörü yok (`ls data/ham` yalnızca overture ve worldpop). viirs_2025_istanbul_bbox.tif indirilmemiş. **Açık denetimler:** faz1-viirs-arac RED. Kod hâlâ `"tif": tif, "tif_bayt": tif_bayt` alanlarını koşulsuz yazıyor (tools/viirs_cek.py satır 66-68). faz1-h3-isik de RED (aşağıda "Ek"). |
| 7 | Siyasi veri indirilmemiş | GEÇTİ | `find data -type f`: yalnızca WorldPop (2 tif), Overture (2 parquet), KUNYE.md var. data/firma/ boş. tools/ ve tests/ içindeki URL'ler (`grep -rnoE "https?://..."`): yalnızca data.worldpop.org. Diğer veri erişimleri Overture `core.record_batch_reader("place", ..., release=...)` (tools/poi_cek.py:216) ve Earth Engine (`import ee`, tools/viirs_cek.py). `grep -rniE "secim\|seçim\|ysk\|parti\|siyasi\|politic\|election\|vote"` tools/*.py, tests/*.py, data/KUNYE.md ve rapor metinlerinde yalnızca "Siyasi veri yok" yasak ifadelerini ve değerlendirici notlarını buldu. Seçim veya oy verisi yok. Bir not: ham places dosyasında Overture'un kendi kategorisi olarak `political_organization` 460 POI var (pol.py; parti binası gibi yer kayıtları). Bu bir siyasi görüş değişkeni değil, genel POI dökümünün parçası. Market alt kümesine girmiyor. Ancak `poi_toplam` sayımına girecekleri için aşağıda öneri olarak yazdım. |
| 8 | python -m pytest -q geçiyor | GEÇTİ | Kök dizinde `python -m pytest -q` (Python 3.15.2) sonucu: `.......................................  [100%]` / `39 passed in 2.65s`. Bu sayı model-araclar.md satır 707'deki "39 passed" ile aynı. |
| 9a | Kullanıcının gözle bakacakları: PNG haritalarının şehir yapısıyla uyumu | KULLANICIYA BIRAKILDI | Aşağıdaki bölüme bakın. Bakılabilecek tek PNG reports/viirs_istanbul_2023.png. 2019 PNG yok. |
| 9b | Kullanıcının gözle bakacakları: lisans notları ticari kullanıma uygun mu | KULLANICIYA BIRAKILDI | Aşağıdaki bölüme bakın. Bağlam: kullanıcı projeyi şimdilik ticari olmayan amaçla yürütüyor (KUNYE satırlarında da yazılı). Bu yalnızca bağlam bilgisidir, karar değildir. |
| Ek | Açık Faz 1 denetimleri (listede ayrı madde değil; CLAUDE.md kural 2: KABUL gelmeden iş bitmiş sayılmaz) | GEÇMEDİ | `head -1 reports/degerlendirme-faz1-*.md`: araclar KABUL, h3-arac KABUL, **araclar-degisiklik1 RED**, **h3-isik RED**, **viirs-arac RED**. faz1-araclar-degisiklik2 (+ Revizyon A) için değerlendirme dosyası yok. degisiklik1-duzeltme1'in sonrası da yeniden denetlenmemiş. Rapor metnine bakınca Değişiklik 1'in RED nedenleri (%42,9 / BİM 1 / süperstore) düzeltilmiş görünüyor (model-araclar.md satır 834, 698), ama resmi tur yapılmamış. h3-isik RED maddeleri hâlâ duruyor: reports/hesaplama-h3-arac.md satır 32'de `[isik_ort]`, satır 49'da "piksel merkezi hücreye atanıp ortalama alınır" yazıyor. viirs-arac RED maddesi 1 de duruyor (koşulsuz `tif` alanı). |

## Kapıyı açmak için yapılması gerekenler

1. faz1-viirs-arac RED maddelerini kapatın. tools/viirs_cek.py JSON'una `tif` / `tif_bayt` alanları yalnızca --tif verildiğinde eklenmeli. --tif yeniden örnekleme riski raporda yazılmalı. Sonra yeniden denetim.
2. faz1-h3-isik RED maddelerini kapatın: reports/hesaplama-h3-arac.md satır 32, 49, 50, 54-55, 62 (değerlendirmedeki 5 madde). Sonra yeniden denetim.
3. faz1-araclar-degisiklik1 için düzeltme turunu denetletin. faz1-araclar-degisiklik2 + Revizyon A için ilk denetimi yaptırın (mağaza dışı süzgeç, nokta_turu, 9.646 → 9.623 düşüş).
4. VIIRS 2025 GeoTIFF'i data/ham/viirs/viirs_2025_istanbul_bbox.tif olarak indirin (tools/viirs_cek.py --yil 2025 --tif ...). Bayt boyutunu, CRS'i ve değer aralığını raporlayın.
5. VIIRS 2019 PNG'sini düzeltilmiş araçla yeniden üretin. 2023 − 2019 farkını kodla hesaplayın ve V21/V22 sürüm farkını not edin. Alternatif: kullanıcı 2019'u kapsamdan çıkardığını yazılı olarak bildirir ve bu raporda belirtilir.
6. data/KUNYE.md'ye VIIRS satırı ekleyin: koleksiyon (ANNUAL_V21 / V22), yıllar, çekim tarihi, çözünürlük, lisans (bilinmiyorsa "doğrulanmadı").
7. data/KUNYE.md başlığındaki "Faz 2"yi "Faz 1" yapın. Overture satırındaki "market alt kümesi 9646"yı güncel sayıyla (9.623, Revizyon A) değiştirin. reports/model-araclar.md başlığındaki "Faz 2" de aynı şekilde düzeltilmeli.
8. 1-6 KABUL aldıktan sonra tasks/faz1-h3-tablo.md'yi çalıştırın. Çıktılar: data/islenmis/h3_istanbul.parquet (boş olmamalı), reports/veri-h3-ozet.md (hücre sayısı, boş hücre oranı, sütun başına sıfır oranı, min/ort/maks, ışık NaN oranı) ve KUNYE'de türetilmiş tablo satırı.
9. Tablo raporunda nüfus toplamını kaynak raster toplamıyla (16.423.820,92; nodata hariç) karşılaştırın. Fark %2'nin altında olmalı ya da açıklanmalı. POI toplamı 432.711 ve market toplamı 9.623 ile eşleşmeli. Sonra tablo denetimi ve Kapı 1 yeniden denetimi.
10. (Öneri, engelleyici değil) Ham places dosyasındaki 460 `political_organization` POI'nin `poi_toplam`'a girip girmeyeceğine kullanıcı karar versin. Siyasi görüş değişkeni değiller, ama dışarıda tutmak kapalı değişken kuralıyla daha açık bir uyum sağlar.

## Kullanıcının gözle bakacakları

1. **PNG ve şehir yapısı:** reports/viirs_istanbul_2023.png'ye bakın (1000x502, gri ton, min=0 max=60 ölçek). Kontrol edilecekler: Tarihi Yarımada, Beyoğlu–Şişli–Levent, Kadıköy–Ataşehir parlak mı? Marmara Denizi, Karadeniz kıyısı ve kuzey ormanları karanlık mı? Boğaz bir karanlık şerit olarak seçiliyor mu? Benim kaba ölçümüm güney şeridin büyük kısmının karanlık (deniz), orta bandın parlak olduğunu gösteriyor; bu yalnızca bir piksel istatistiği, coğrafi doğrulama değil. 2019 PNG yok, karşılaştırma yapılamaz.
2. **Lisans ve ticari kullanım:** data/KUNYE.md ve reports/model-araclar.md "Lisans ve atıf" (satır 828-830). WorldPop CC-BY-4.0 (atıf zorunlu). Overture market kümesinde 261 Foursquare kaydı Apache-2.0 (NOTICE gerekir). Kayıt bazında lisans `sources` alanında. VIIRS / Earth Engine lisansı hiç yazılmamış: EOG verisi koşulları ve Earth Engine'in ticari olmayan katmanda kullanılması. Proje şimdilik ticari değil; ileride ticari teslimatta bu üç nokta yeniden okunmalı.
3. **Overture kapsamı:** reports/model-araclar.md satır 213. Revizyon A'dan sonra market kümesinde kalan mağaza dışı kayıtları ("Onur Group Finanskent", "Süt Depo" vb.) ve market kategori tanımının (warehouse_club_store hariç, satır 665) kabul edilebilir olup olmadığını kontrol edin.
