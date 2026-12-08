# Faz 5 — Adım 5.2b: ilçe eşleme, kapsama oranı, Sakarya sınırlayıcı kutusu

Ajan: hesaplama-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Ön koşul: Adım 5.2a (şehir parametresi) KABUL almış olmalı (`config/sehirler.json`, `tools/sehir.py`).
Dayanak: `tasks/kararlar-faz5.md` karar 2 (HDX COD-AB), 3 (res 9 / res 8), 6 (analiz alanı ve kapsama oranı), 7 (`adm2_pcode`); `reports/sinir-kontrol.md` (katmanlar, sütunlar, beklenen sayılar).

## Amaç
1. İstanbul'daki her H3 res 9 hücresine ilçe kodunu (`adm2_pcode`) atamak; hiçbir ilçeye düşmeyen hücreleri (deniz vb.) "ilçesiz" işaretlemek.
2. İstanbul'un 39 ilçesi için mevcut analiz alanının (dikdörtgen) kapsama oranını hesaplamak (karar 6).
3. Sakarya'nın sınırlayıcı kutusunu 16 ilçe poligonunun birleşiminden kodla üretip `config/sehirler.json`'a yazmak.

## Girdiler
- `data/ham/sinir/tur_admin_boundaries.shp.zip` — **zip'i çıkarma**; GDAL `/vsizip/` ile oku (ör. `pyogrio.read_dataframe("/vsizip/<mutlak_yol>/tur_admin2.shp")`). Katman `tur_admin2`, il kodu sütunu `adm1_pcode`, ilçe kodu `adm2_pcode`.
- `data/islenmis/h3_istanbul.parquet` (sütunlar `h3`, `lat`, `lng`).
- `config/sehirler.json` (İstanbul bbox ve `adm1_pcode`; Sakarya `adm1_pcode`).

## Yapılacaklar
1. **Araç:** `tools/ilce.py` (saf fonksiyonlar) ve `tools/ilce_calistir.py` (`--sehir` zorunlu; `tools/sehir.py` ile). Önce testleri yaz (`tests/test_ilce.py`): küçük sahte poligon ve noktalarla eşleme, sınır üzerindeki nokta, ilçesiz nokta, kapsama oranı (tam/kısmi/yok), bbox üretimi.
2. **Eşleme kuralı:** hücre merkezi (`lat`, `lng`, EPSG:4326) için nokta-poligon testi; sınır üzerindeki noktalar dahil (`covers` veya eşdeğeri). Bir nokta birden çok ilçeye düşerse en küçük `adm2_pcode` seçilir ve bu durumların sayısı raporlanır. Eşleme **ad ile değil `adm2_pcode` ile** yapılır (karar 7).
3. **Kapsama oranı (İstanbul):** her ilçe için `alan(ilçe ∩ analiz alanı) / alan(ilçe)`. Alanlar eşit alanlı bir projeksiyonda hesaplanır (EPSG:6933, World Cylindrical Equal Area; başka bir eşit alanlı CRS seçersen gerekçesini yaz). Analiz alanı İstanbul için `config/sehirler.json` bbox dikdörtgenidir. Durum: kesişim alanı 0 ise "yok"; ilçe dikdörtgenin tamamen içindeyse (shapely `within`) "tam"; diğerleri "kismi". Sonuç `reports/sinir-kontrol.md`'deki sayılarla (32 tam, 6 kısmi, 1 yok — Silivri) tutarlı olmalı; tutmazsa dur ve raporla.
4. **Sakarya bbox:** `adm1_pcode == "TUR054"` olan 16 ilçenin birleşiminin sınırlarını (batı, güney, doğu, kuzey) hesapla; `config/sehirler.json` içinde yalnızca `sakarya.bbox` ve `sakarya.bbox_kaynagi` alanlarını güncelle (kaynak: "HDX COD-AB tur_admin2, TUR054 ilçe birleşiminin sınırları, Adım 5.2b, <tarih>"). Yuvarlama yapma veya yaptıysan (ör. dışa doğru 1e-6 derece) gerekçesini yaz. İstanbul girdisine dokunma. İlçe sayısı 16 değilse dur.
5. **Sakarya analiz alanı poligonu:** 16 ilçenin birleşimini `data/islenmis/alan_sakarya.gpkg` (EPSG:4326) olarak yaz; Sakarya H3 evreninin bu poligonla süzülmesi Faz 6.3'te yapılacak (bu adımda h3_indirge'ye dokunma).

## Çıktılar
- `tools/ilce.py`, `tools/ilce_calistir.py`, `tests/test_ilce.py`.
- `data/islenmis/hucre_ilce_istanbul.parquet`: `h3`, `adm2_pcode` (ilçesizse boş), `adm2_name` (kaynaktaki ASCII ad, yalnızca okunurluk için), `ilcesiz` (bool).
- `data/islenmis/ilce_kapsam_istanbul.csv`: `adm2_pcode`, `adm2_name`, `ilce_alan_km2`, `kesisim_alan_km2`, `kapsama_orani`, `durum`, `hucre_sayisi` (o ilçeye atanan res 9 hücre sayısı).
- `data/islenmis/alan_sakarya.gpkg`; `config/sehirler.json` (yalnızca Sakarya bbox alanları).
- `reports/hesaplama-faz5-ilce-esle.md` (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler).

`data/islenmis/` git dışıdır (`.gitignore`); bu dosyalar yalnızca yerelde kalır.

## Doğrulama (rapora komut ve çıktı ile)
- Toplam hücre = 40.132 (`h3_istanbul.parquet` satır sayısı) = ilçeli + ilçesiz.
- 39 ilçenin her birine en az bir hücre düştü mü (düşmeyen varsa listele; Silivri beklenir).
- Kapsama durum sayıları `reports/sinir-kontrol.md` ile karşılaştırması.
- Nüfuslu hücrelerden (nufus > 0) ilçesiz kalanların sayısı ve toplam nüfusu (kıyı şeridi kayması göstergesi).
- Sakarya bbox'ının `reports/sinir-kontrol.md`'deki Sakarya toplam sınırlarıyla (29,992 – 40,292 – 31,011 – 41,184, 3 basamağa yuvarlanmış) uyumu.
- `pytest -q` (önceki 219 + yeni).

## Kısıtlar
- OSM yok; ilçe adı ile eşleme yok; zip çıkarılmaz. Mevcut veri dosyalarını (`data/islenmis/h3_istanbul.parquet`, `features/*`) değiştirme.
- `data/firma/` açılmaz; `reports/uzman-anahtar.md`, `models/uzman-*.json` açılmaz. Siyasi veri yok, ciro yok.
- Python: `.venv/Scripts/python.exe`; geçici betikler proje dışında. Paket kurma yok (pyogrio, geopandas, shapely kurulu). Git commit yok.

## Başarı ölçütü
- Testler geçiyor; eşleme `adm2_pcode` ile; hücre toplamı tutuyor.
- Kapsama durumları sınır kontrolüyle tutarlı (veya fark açıklanmış).
- Sakarya bbox kodla üretilip yapılandırmaya yazılmış; İstanbul girdisi değişmemiş.
