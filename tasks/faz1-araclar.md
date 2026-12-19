# Görev: faz1-araclar — nüfus ve POI indirme araçları

Sorumlu: model-ajani (kullanıcı isteği). Denetim: degerlendirici.
Kullanım amacı: şimdilik TİCARİ OLMAYAN (akademik) kullanım. Yalnızca ücretsiz kaynaklar.

## Amaç
tools/ altına iki indirme betiği yazmak, birim testleriyle doğrulamak ve bbox için gerçek veriyi data/ham/ altına indirmek.
- tools/nufus_cek.py — WorldPop nüfus rasterı
- tools/poi_cek.py — Overture Maps Places POI, market süzgeci ve zincir/format etiketleri

## Girdi
- bbox (batı güney doğu kuzey, derece, WGS84): 28.5 40.8 29.5 41.3
- Bbox sırası mevcut tools/viirs_cek.py ile aynı (`--bbox bati guney dogu kuzey`). Aynı CLI biçimini kullan.

### Nüfus kaynağı (doğrulandı, 2026-11-28)
- WorldPop Global2, sürüm R2025A v1, constrained, 100 m, yıl 2025.
- URL: https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/TUR/v1/100m/constrained/tur_pop_2025_CN_100m_R2025A_v1.tif (≈73.8 MB, tüm Türkiye)
- Katalog: https://api.stac.worldpop.org/collections/TUR (lisans CC-BY-4.0), DOI 10.5258/SOTON/WP00839 (100 m ürün; 2026-12-19 düzeltildi, önceki kayıt WP00840 1 km ürünüydü)
- Yıl ve sürüm CLI parametresi olsun (`--yil`, varsayılan 2025); URL kalıbı yukarıdaki gibi.
- Yöntem: requests ile tam dosyayı data/ham/worldpop/ altına indir (varsa tekrar indirme), rasterio ile bbox'a kırp, data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif olarak yaz. Nodata değerlerini toplamdan hariç tut.
- 100 m dosyası BM toplamına göre DÜZELTİLMEMİŞTİR; raporda belirt.

### POI kaynağı (doğrulandı, 2026-11-28)
- Overture Maps Places, sürüm 2026-11-18.0 (S3 listesi: release/2026-10-21.0 ve 2026-11-18.0 mevcut; anonim erişim açık, ücretsiz).
- `overturemaps` Python paketi 2.1.1 kurulu. Önerilen: `overturemaps download --bbox=28.5,40.8,29.5,41.3 -f geoparquet --type=place -o ...` ya da paketin Python API'si. Sürümü sabitlemek için paket destekliyorsa release parametresini kullan; desteklemiyorsa hangi sürümün indiğini raporla.
- Şema v2.0.0: `categories` alanı YOK. Kullanılacak alanlar: names.primary, brand (brand.names.primary, brand.wikidata), basic_category, taxonomy (primary, hierarchy, alternates), confidence, operating_status, sources.
- Ham tüm POI: data/ham/overture/places_istanbul_bbox_2026-11-18.parquet
- Market alt kümesi: data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet
- Lisans: CDLA-Permissive-2.0 (çoğu kaynak), Apache-2.0 (Foursquare, NOTICE gerekir), CC0 (AllThePlaces). Atıf: "Overture Maps Foundation, overturemaps.org". OSM verisi KULLANMA (ODbL karışmasın).

## Market süzgeci
- Market sayılacak kategorileri Overture taksonomisinden seç (örn. supermarket, grocery_store, convenience_store, discount_store vb. — gerçek değerleri indirilen veride `basic_category` ve `taxonomy.primary` değer sayımlarına bakarak doğrula). Seçilen kategori listesini betikte sabit bir liste olarak tut ve raporda yaz.
- operating_status = permanently_closed olanları çıkar ve kaç kayıt çıkarıldığını raporla.

## Etiket kuralları (TAHMİN YOK)
- `zincir` sütunu: YALNIZCA kaynaktaki brand alanından (brand.names.primary veya brand.wikidata). Sabit bir eşleme tablosuyla normalize et (BİM, A101, ŞOK, Migros, CarrefourSA ve veride brand alanında görülen diğer market zincirleri; büyük/küçük harf ve Türkçe karakter normalizasyonu serbest). names.primary (işletme adı) metninden zincir ÇIKARMA. brand boşsa veya tabloda yoksa "bilinmiyor".
- `format` sütunu: YALNIZCA kaynağın kategori alanından (basic_category / taxonomy.primary). Eşleme: kaynakta açıkça indirim/discount kategorisi → "indirim"; supermarket → "süpermarket"; convenience_store / grocery_store gibi küçük ölçekli kategori → "mahalle market". Zincir adından format ÇIKARMA. Eşleşmeyen → "bilinmiyor". Eşleme tablosunu raporda tam yaz.

## Testler (tests/ klasörü)
- tests/test_nufus_cek.py: ağ kullanmadan küçük sentetik bir GeoTIFF üret (rasterio, tmp_path), kırpma fonksiyonunun bbox dışını attığını, nodata'yı hariç tuttuğunu ve toplamın doğru olduğunu test et; URL kalıbı fonksiyonunu test et.
- tests/test_poi_cek.py: ağ kullanmadan sentetik bir DataFrame ile market süzgecini, zincir etiketini (brand var/yok, isimde "BİM" geçiyor ama brand yok → "bilinmiyor"), format etiketini ve permanently_closed çıkarımını test et.
- Mevcut tools/test_huff.py dahil `python -m pytest -q` tamamen geçmeli.
- Ağ çağrıları ayrı fonksiyonlarda olsun ki test edilebilir mantık ağdan bağımsız kalsın.

## Çalıştırma
Testler geçtikten sonra iki betiği gerçek bbox ile çalıştır (kullanıcı onayı verildi: ücretsiz yöntemler).

## Çıktı
- tools/nufus_cek.py, tools/poi_cek.py
- tests/test_nufus_cek.py, tests/test_poi_cek.py
- data/ham/ altındaki dosyalar (yukarıdaki yollar)
- data/KUNYE.md: her kaynak için bir satır (kaynak, sürüm, çekim tarihi, çözünürlük, lisans notu — "ticari kullanım" notu da yazılsın, ama proje şimdilik ticari değil)
- reports/model-araclar.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler)

## Başarı ölçütü
1. `python -m pytest -q` geçer (çıktısını rapora koy).
2. Betikler bbox için data/ham/ altına boş olmayan veri yazar (dosya boyutu, satır/hücre sayısı raporda).
3. Raporda: toplam POI sayısı, market POI sayısı, kapalı diye çıkarılan sayısı, `zincir` için "bilinmiyor" oranı, `format` için "bilinmiyor" oranı, zincir bazında sayım tablosu, format bazında sayım tablosu. Tüm sayılar kodla üretilmiş olsun (komut ve çıktı rapora).
4. Nüfus: kırpılmış rasterın boyutu, nodata dışı hücre sayısı, toplam nüfus (kod çıktısı), değer aralığı (min/maks, negatif var mı).
5. Lisans/atıf bilgileri raporda.

## Sınırlar
- data/firma/ klasörüne DOKUNMA.
- Siyasi veri yok. OSM verisi yok. Ücretli servis yok.
- Ciro/satış yorumu yok; sayısal yorum ("bu bölge yoğun") yok, yalnızca ölçülen değerler.
- Yıkıcı komut yok (silme, paket kaldırma). Ek paket gerekirse kurmadan önce raporda belirt ve dur.
