# Hesaplama raporu: Faz 5, Adım 5.2b ilçe eşleme, kapsama oranı, Sakarya bbox

Ajan: hesaplama-ajani. Tarih: 2026-12-08. Görev dosyası: `tasks/faz5-ilce-esle.md`. Denetim: degerlendirici (bekliyor).

## Durum
Tamamlandı, denetim bekliyor. Durma koşulu oluşmadı: İstanbul 39 ilçe, Sakarya 16 ilçe; kapsama durumları `reports/sinir-kontrol.md` ile tuttu (32 tam, 6 kısmi, 1 yok). Kapı geçilmedi, commit yapılmadı.

## Girdi
- `data/ham/sinir/tur_admin_boundaries.shp.zip`, katman `tur_admin2` (zip çıkarılmadı; `/vsizip/` ile `pyogrio`; yalnızca `adm2_pcode`, `adm2_name`, `adm1_pcode` sütunları okundu). Sürüm v01, 2022-01-01 (`reports/sinir-kontrol.md`).
- `data/islenmis/h3_istanbul.parquet` (`h3`, `lat`, `lng`, `nufus`; yalnızca okundu).
- `config/sehirler.json` (İstanbul bbox ve `adm1_pcode`; Sakarya `adm1_pcode`).

## Çıktı
- Kod: `tools/ilce.py` (saf fonksiyonlar), `tools/ilce_calistir.py` (`--sehir` ve `--beklenen-ilce` zorunlu), `tests/test_ilce.py` (17 test).
- `data/islenmis/hucre_ilce_istanbul.parquet`: `h3`, `adm2_pcode`, `adm2_name`, `ilcesiz` (40.132 satır).
- `data/islenmis/ilce_kapsam_istanbul.csv`: 39 satır; `adm2_pcode`, `adm2_name`, `ilce_alan_km2`, `kesisim_alan_km2`, `kapsama_orani`, `durum`, `hucre_sayisi`.
- `data/islenmis/alan_sakarya.gpkg` (katman `alan_sakarya`, EPSG:4326, tek Polygon, 16 ilçenin birleşimi).
- `config/sehirler.json`: yalnızca `sakarya.bbox` ve `sakarya.bbox_kaynagi` değişti (`git diff`: 2 satır eklendi, 2 satır silindi; İstanbul girdisi aynı).
- `data/islenmis/` git dışıdır (`.gitignore:14`); üç veri dosyası yalnızca yerelde.

## Ne yapıldı
Testler önce yazıldı (`tests/test_ilce.py`), sonra kod; testler geçmeden araç kullanılmadı.

1. **Eşleme (karar 7).** Hücre merkezi (`lat`, `lng`) nokta-poligon testiyle `adm2_pcode`'a eşlendi; `intersects` kullanıldığı için sınır üzerindeki noktalar dahil. Birden çok ilçeye düşen noktada en küçük `adm2_pcode` seçilir ve sayılır. Ad ile eşleme yok; `adm2_name` yalnızca okunurluk için kopyalandı.
2. **Kapsama oranı (karar 6).** `alan(ilçe ∩ dikdörtgen) / alan(ilçe)`. Dikdörtgen `config/sehirler.json` İstanbul bbox'ı [28.5, 40.8, 29.5, 41.3]. Alan hesabı EPSG:6933 (World Cylindrical Equal Area, eşit alanlı, km²; görev dosyasının önerdiği CRS, başka seçilmedi). Durum: kesişim alanı 0 ise `yok`; ilçe dikdörtgenin içindeyse (derece düzleminde shapely `within`) `tam`; diğerleri `kismi`.
3. **Sakarya bbox.** `adm1_pcode == TUR054` olan 16 ilçenin birleşiminden `total_bounds`; yuvarlama veya dışa genişletme yapılmadı (ham sınırlar; böylece sınırdaki bir hücre merkezi birleşim bbox'ının dışına düşme riski yalnızca poligon kenarındadır, Faz 6.3'te poligonla süzme zaten yapılacak). İlçe sayısı beklenenle tutmazsa yapılandırma yazılmadan durur (testli; deneme: `--beklenen-ilce 15` kod 2 verdi, yapılandırma değişmedi).
4. **Yapılandırma yazımı.** `ilce_calistir.yapilandirma_bbox_yaz` yalnızca verilen şehrin iki alanını günceller; biçim önceki dosya biçimiyle aynı (bbox tek satır). Önce, mevcut dosyanın aynı biçimlendirmeyle yeniden yazımı bayt bayt aynı çıktı verdi (kontrol edildi).
5. `h3_indirge`, `data/islenmis/h3_istanbul.parquet` ve `features/*` değiştirilmedi.

Parametre notu: yeni model parametresi seçilmedi. EPSG:6933 seçimi yukarıda gerekçeli. Hücre merkezi esas alındı (hücre-poligon kesişimi değil): res 9 hücre yaklaşık 0,1 km², sınıra bir hücre kadar hata payı vardır (kalibre edilmedi, ölçülmedi).

## Doğrulama

### Hücre toplamı
Komut: `.venv/Scripts/python.exe tools/ilce_calistir.py --sehir istanbul --beklenen-ilce 39`

| Ölçüt | Değer |
|---|---|
| `h3_istanbul.parquet` satır | 40.132 |
| `hucre_ilce_istanbul.parquet` satır | 40.132 (h3 benzersiz, sıra girdiyle aynı) |
| İlçeli + ilçesiz | 25.045 + 15.087 = 40.132 |
| Çoklu eşleşme (iki ilçeye düşen hücre merkezi) | 0 |
| İlçe CSV `hucre_sayisi` toplamı | 25.045 (= ilçeli hücre) |
| Hücre alınmayan ilçe | 1: Silivri (`TUR034031`, kapsama 0). Diğer 38 ilçeye en az bir hücre düştü (en az: Güngören 60). |

### Kapsama durumları ve `reports/sinir-kontrol.md` karşılaştırması
| Durum | Bu adım | sinir-kontrol.md | Tutuyor mu |
|---|---|---|---|
| tam | 32 | 32 | evet |
| kısmi | 6 | 6 | evet |
| yok | 1 (Silivri) | 1 (Silivri) | evet |

Kısmi ilçeler sinir-kontrol.md'deki 6 ilçenin aynısı; sıfır fark. "Tam" ilçelerde en küçük oran 0,9999999999999982 (kayan nokta; tam sayılır).

| Kod | İlçe | İlçe alanı km² | Kesişim km² | Kapsama oranı | Durum | Hücre |
|---|---|---|---|---|---|---|
| TUR034002 | Arnavutköy | 453,15 | 377,97 | 0,8341 | kısmi | 3256 |
| TUR034014 | Büyükçekmece | 173,62 | 125,81 | 0,7246 | kısmi | 1082 |
| TUR034015 | Çatalca | 1143,23 | 137,16 | 0,1200 | kısmi | 1200 |
| TUR034019 | Eyüpsultan | 229,81 | 228,88 | 0,9960 | kısmi | 1975 |
| TUR034028 | Pendik | 190,73 | 189,78 | 0,9950 | kısmi | 1625 |
| TUR034034 | Şile | 799,79 | 235,59 | 0,2946 | kısmi | 2028 |
| TUR034031 | Silivri | 859,28 | 0,00 | 0,0000 | yok | 0 |

(Adlar kaynak ASCII yazımından Türkçeye çevrilerek yazıldı; tam tablo `data/islenmis/ilce_kapsam_istanbul.csv`.) Tüm oranlar [0, 1] aralığında, ilçe alanları > 0, 39 `adm2_pcode` benzersiz. 39 ilçe alanı toplamı 5.468,3 km².
Not: Çatalca %12 ve Şile %29 kapsamla "kısmi" olsa da fiilen büyük ölçüde dışarıda; uygulamada kısmi kapsam uyarısı düzeyi karar 6'ya göre kullanıcıyla netleşmeli (eşik seçilmedi).

### Nüfuslu hücrelerden ilçesiz kalanlar (kıyı/sınır kayması göstergesi)
| Ölçüt | Değer |
|---|---|
| Nüfuslu (nufus > 0) ve ilçesiz hücre | 1.582 |
| Bunların toplam nüfusu | 471.957,6 (toplam nüfus 16.423.820,9 içinde yaklaşık %2,87) |
| İlçeli hücrelerdeki nüfus | 15.951.863,3 (toplamla toplanınca 471.957,6 ile 16.423.820,9'a tamamlar) |

Ek tanı (aynı hücreler, tüm Türkiye ilçe katmanına karşı; geçici betik, projeye eklenmedi): 1.582 hücrenin 1.082'si (nüfus 418.573,3) İstanbul dışı ilçelere düşüyor: Gebze 874 hücre (286.549,2), Çayırova 200 (128.276,4), Darıca 8 (3.747,7). Bunlar Kocaeli ilçeleridir; yani İstanbul dikdörtgeninin doğu kenarı (29,5 boylamı) il dışı nüfus içeriyor. Kalan 500 hücre (nüfus 53.384,3) hiçbir ilçe poligonuna düşmüyor (kıyı şeridi / deniz-kara sınırı kayması; ilçe poligonu ile WorldPop pikseli/H3 merkezi uyumsuzluğu). Bu yüzden mevcut İstanbul skor tablosunda (`models/skor_*.parquet`, 19.405 aday hücre) Kocaeli hücrelerinin varlığı olası; Faz 5'te ilçe seçimi yapılırken ilçesiz hücreler dışarıda kalacak.

### Sakarya bbox
Komut: `.venv/Scripts/python.exe tools/ilce_calistir.py --sehir sakarya --beklenen-ilce 16`

| | batı | güney | doğu | kuzey |
|---|---|---|---|---|
| Üretilen (yuvarlamasız) | 29,99231228 | 40,29240697 | 31,01080392 | 41,18428960 |
| 3 basamak yuvarlanmış | 29,992 | 40,292 | 31,011 | 41,184 |
| `reports/sinir-kontrol.md` | 29,992 | 40,292 | 31,011 | 41,184 |

Uyum: dört değer de eşit. Birleşim tek Polygon, geçerli geometri, alanı 4.831,7 km² (EPSG:6933). `alan_sakarya.gpkg` geri okundu: EPSG:4326, 1 kayıt, sınırlar aynı. Yapılandırmada `bbox_kaynagi` = "HDX COD-AB tur_admin2, TUR054 ilçe birleşiminin sınırları (16 ilçe, yuvarlama yok), Adım 5.2b, 2026-12-08".

### Bütünlük
Önce/sonra SHA-256: `data/islenmis/h3_istanbul.parquet`, `features/*.parquet`, `data/ham/overture/*`, `data/ham/viirs/*`, WorldPop İstanbul tif: değişen dosya yok. Yeni olan yalnızca `hucre_ilce_istanbul.parquet`, `ilce_kapsam_istanbul.csv`, `alan_sakarya.gpkg` ve kodlar.

### pytest
`.venv/Scripts/python.exe -m pytest -q`: **236 passed** (önceki 219 + 17 yeni), başarısız 0. Yeni testler: eşleme (iç nokta, lat/lng sırası, sınır üstü çift eşleşmede en küçük kod, dış sınır dahil, ilçesiz nokta, sıra/uzunluk korunması, ad yerine kod), kapsama (tam/kısmi/yok, km² birimi, sadece kenar teması), bbox/birleşim (yuvarlamasız), ilçe sayısı denetimi, yapılandırmada yalnızca hedef şehir alanlarının değişmesi, CLI'da `--sehir` zorunluluğu ve bilinmeyen şehir (kod 2), uçtan uca sahte il, birleşim akışı ve sayı tutmayınca yapılandırmanın değişmemesi.

## Bilinmeyenler
1. **Eşleme hücre merkezine dayanır**; hücre ilçe sınırını kesiyorsa tek ilçeye atanır, hücre içi pay hesaplanmadı. Hata payı ölçülmedi.
2. **Sınır sürümü 2022-01-01 (v01)**; sonraki idari değişiklik olup olmadığını bilmiyorum. Lisans belirsiz (kullanıcı kararı: ticari olmayan kullanım).
3. **500 nüfuslu hücre (53.384 kişi) hiçbir ilçeye düşmüyor.** Nedeni (kıyı çizgisi genelleştirmesi mi, WorldPop'un denizdeki/kıyıdaki pikselleri mi) ayrıca incelenmedi. Ayrıca 1.082 nüfuslu hücre Kocaeli'ne düşüyor (yukarıda). Mevcut Faz 2-4 skorlarının bu hücreleri içerip içermediği bu adımda kontrol edilmedi (skor dosyalarına bakılmadı).
4. **"Kısmi" eşiği yok:** Çatalca (%12) ve Şile (%29) için uygulamada hangi kapsama oranında uyarı verileceği/seçimin engelleneceği karar 6'da tanımlı değil; yalnızca oran ve durum üretildi.
5. **Sakarya bbox'ı yuvarlamasız ham sınır**; Sakarya H3 evreni bbox ile oluşturulursa deniz/komşu il hücreleri girer, poligonla süzme Faz 6.3'te (`alan_sakarya.gpkg`). Sakarya için nüfus, POI ve VIIRS verisi hâlâ yok; bu adımda hiçbir Sakarya H3 hücresi üretilmedi.
6. **`--beklenen-ilce` komut satırı argümanı**: ilçe sayısı (39, 16) yapılandırmada tutulmuyor, çağrıda veriliyor; yanlış verilirse araç durur ama doğru değeri bilmek çağıranın işi. İsterseniz yapılandırmaya `beklenen_ilce` alanı eklenebilir (bu görevde yapılmadı).
7. `ilce_kapsam_istanbul.csv`'deki `adm2_name` kaynak ASCII yazımıdır (Türkçe karakter yok); kullanıcıya gösterim için ad eşlemesi ayrıca gerekir.
