# Faz 6.3 — Sakarya veri hattı

Tarih: 2026-12-22. Sorumlu: veri-ajani. Denetim: degerlendirici. Dayanak: `tasks/faz6-gorevler.md` 6.3, `tasks/kararlar-faz5.md` (karar 1, 19, 23; "Bu kararlardan doğan açık işler" bölümündeki Sakarya maddeleri), `reports/degerlendirme-faz5-sakarya-poi.md`, `config/sehirler.json` (sakarya: `alan_turu` = `ilce_birlesimi`).
Bu adım 6.2d'ye (sade arayüz) paralel yürür. Kota sıkışırsa 6.2d önceliklidir; bu iş beklemeye alınabilir.

## Amaç
Faz 1 veri hattını Sakarya için şehir parametresiyle çalıştırmak. Çıktı: Sakarya H3 res 9 tablosu (nüfus, gece ışığı, POI, market) ve POI kapsam karşılaştırması. Endeks, izokron, Huff ve aday hücre tanımı bu adımda yapılmaz; bunlar 6.4'tür.

## Girdiler (var olanlar)
- Sınır: `data/islenmis/alan_sakarya.gpkg` (16 ilçenin birleşimi), ham `data/ham/sinir/tur_admin_boundaries.shp.zip` (HDX COD-AB v01).
- Nüfus: `data/ham/worldpop/tur_pop_2025_CN_100m_R2025A_v1.tif` (ülke rasterı; yeniden indirilmez).
- POI: `data/ham/overture/places_sakarya_bbox_2026-11-18.parquet`, `data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet`. **Sürüm 2026-11-18** (İstanbul ile aynı). Ekim ve Aralık dosyaları kullanılmaz; sürüm değişikliği ayrı kullanıcı kararıdır.
- Gece ışığı: Sakarya için henüz yok. `tools/viirs_cek.py --sehir sakarya --yil 2025 --tif-otomatik` ile Earth Engine'den alınır (İstanbul ile aynı ürün, ANNUAL_V22 2025, bant `average`).

## Adımlar
1. **Nüfus:** `tools/nufus_cek.py --sehir sakarya --yil 2025` ile Sakarya bbox'ına kırp (indirme yapılmaz, yerel dosya kullanılır).
2. **Gece ışığı:** `tools/viirs_cek.py` ile 2025 Sakarya bbox GeoTIFF'i al. **Earth Engine kimlik doğrulaması yoksa ya da hata verirse dur ve raporla.** Giriş yapmaya çalışma ve proje dışındaki kimlik dosyalarını açma; kullanıcı yapacak. Bu durumda 1, 3 ve 6. adımları yine tamamla, 4. ve 5. adımları beklet.
3. **POI kırpma (zorunlu):** iki ham dosyayı `alan_sakarya.gpkg` poligonuyla kırp. Kontrol değerleri: places **29.078**, market **931**. Değerler tutmazsa dur ve raporla. Ham dosyalar değişmez. Kırpılmış çıktılar `tools/sehir.py`'nin standart adlarıyla yazılır (`places_parquet`, `marketler_parquet`); ad çakışması varsa dur ve raporla. Kırpma kodu `tools/` altında ve testli olur.
4. **Evren süzgeci:** `tools/h3_indirge.py`, `alan_turu` = `ilce_birlesimi` olan şehirde hücre evrenini ilçe birleşimi poligonuyla süzer (merkezi poligon içinde kalan res 9 hücreleri; kuralı rapora yaz). `dikdortgen` (İstanbul) davranışı **birebir aynı kalır**. Bunu testle göster: İstanbul tablosunu `gecici/sakarya-veri/` altına yeniden üret ve mevcut `data/islenmis/h3_istanbul.parquet` ile içerik olarak karşılaştır. Ardından `--sehir sakarya` ile `data/islenmis/h3_sakarya.parquet` üret. Siyasi kategorilerin çıkarılması İstanbul'daki gibi uygulanır.
5. **Ulaşım ve kategori sayıları:** İstanbul'da hücre düzeyinde kategori sayımı (ulaşım durakları vb.) hangi araçla yapıldıysa (`tools/kategori_ozellik.py` ve ilgili çalıştırıcılar), salt sayım kısmını Sakarya için çalıştır. 10 dakikalık yürüme toplamı ve izokron hesabı 6.4'tür (hesaplama-ajani); yapma. Hangi kısmın sayım, hangisinin hesap olduğunu rapora yaz.
6. **POI kapsam karşılaştırması** (İstanbul'a göre eksiklik; karar 23):
   - Nüfuslu hücrelerde 1.000 kişi başına POI ve market, Sakarya ile İstanbul karşılaştırması. Hem şehir geneli hem ilçe bazında, ortanca ve dilimlerle.
   - Zinciri bilinmeyen market oranı (bilinen değerler: Sakarya %47,2, İstanbul %37,7; yeniden hesapla ve karşılaştır).
   - BİM kayıt sayısı (bilinen: Sakarya 3, İstanbul 75).
   - Sayılar `tools/` fonksiyonlarıyla hesaplanır. Yorum kısa olur: "eksik görünüyor" der, nedenini uydurmaz.
7. **Künye:** `data/KUNYE.md`'ye yeni dosyaların her biri için satır ekle (kaynak, sürüm, tarih, işlem, lisans). VIIRS lisans notu İstanbul satırındaki gibi "doğrulanmadı" kalır.

## Yönetici kararları (2026-12-22, ilk turdan sonra; karar 33 A)
- **Ad çakışması:** `tools/sehir.py` içinde ham ve kırpılmış POI yolları ayrılır. `alan_turu` = `ilce_birlesimi` olan şehirde `places_parquet` ve `marketler_parquet`, kırpılmış dosyayı döndürür: `data/islenmis/overture/places_<sehir>_<tarih>.parquet` ve `marketler_<sehir>_<tarih>.parquet` (git dışı). Ham bbox dosyası için yeni `places_ham_parquet` ve `marketler_ham_parquet` işlevleri yazılır. `dikdortgen` şehirde (İstanbul) dört işlev de bugünkü yolu birebir döndürür; bu testle gösterilir. Böylece sonraki araçlar (`kategori_ozellik_calistir` vb.) değişmeden kırpılmış dosyayı okur. Ham dosya yeniden adlandırılmaz.
- **Evren kuralı:** hücre merkezi kuralı kalır (görev dosyasındaki gibi). Merkezi poligon dışında kalan sınır hücrelerine düşen 55 POI ve 2 market tabloya girmez. Bu, raporda sınırlılık olarak sayısıyla ve oranıyla yazılır.
- **Ulaşım:** Sakarya için yeni ulaşım kaynağı aranmaz. Endeksteki ulaşım bileşeni Overture kategorilerinden gelir ve 6.4'te hesaplanır. İBB raylı sistem verisi yalnızca İstanbul'daki kalite testi içindir.

## Değişmeyenler
- **İstanbul çıktılarının SHA-256 değerleri değişmez.** Başlamadan önce ve bittikten sonra şu dosyaların SHA-256 listesini al ve karşılaştır: `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*`.
- OSM kaynaklı veri yok (karar 1, 19). Siyasi veri yok. `data/firma/` açılmaz.
- Yaya sayımı noktalarının seçimi bu görevde yok (kullanıcının saha işi; ayrı adım).

## Çıktılar
- `data/islenmis/h3_sakarya.parquet`, kırpılmış POI dosyaları, Sakarya nüfus ve VIIRS GeoTIFF'leri (git dışı klasörlerde).
- `tools/` değişiklikleri ve testleri.
- `reports/sakarya-veri.md`: adımlar, kontrol değerleri, hücre sayıları, evren kuralı, kapsam karşılaştırma tabloları, İstanbul SHA karşılaştırması, açık sorunlar. İşletme adı içermez; zincir adları (tools/poi_cek.py listesi) serbesttir.
- `data/KUNYE.md` güncellemesi.

## Başarı ölçütü
- Kontrol değerleri tutar (29.078 / 931).
- İstanbul SHA-256 listeleri öncesi ve sonrası aynıdır. İstanbul H3 tablosu yeni kodla birebir yeniden üretilir.
- `.venv/Scripts/python.exe -I -m pytest -q` geçer. Başka bir ajan aynı anda `app/` ve uygulama testleri üzerinde çalışıyor; o testlerden kaynaklanan geçici bir hata görürsen raporla, o dosyalara dokunma.
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py` TEMİZ çıkar.
- Proje dışına dosya yazılmaz. Geçici dosyalar `gecici/sakarya-veri/` altına konur. Commit yapılmaz.
