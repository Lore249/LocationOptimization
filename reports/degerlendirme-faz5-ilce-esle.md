Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.2b (ilçe eşleme, kapsama oranı, Sakarya bbox)

Değerlendirici: degerlendirici. Tarih: 2026-12-08. Denetlenen: `reports/hesaplama-faz5-ilce-esle.md` (hesaplama-ajani). Bağlayıcı ölçüt: `tasks/faz5-ilce-esle.md`. Dayanaklar: `tasks/kararlar-faz5.md` (karar 2, 3, 6, 7), `reports/sinir-kontrol.md`.

Yöntem: Tüm sayılar ajanın kodu kullanılmadan, kendi betiğimle yeniden hesaplandı (proje dışında geçici dizinde; `.venv/Scripts/python.exe -I`). Sınır zip'i `/vsizip/` ile okundu (çıkarılmadı). Eşleme Türkiye'nin 973 ilçesine karşı `shapely.STRtree` + `covered_by` (sınır dahil) ile yapıldı; İstanbul sonucu TUR034 ilçeleriyle süzüldü. Hiçbir proje dosyası değiştirilmedi (bu rapor hariç).

Kapı notu: `tasks/kapi-kontrol-listesi.md` yalnızca Kapı 1-4 listelerini içeriyor; Kapı 5 listesi henüz yazılmamış. Bu adım için görev dosyasındaki "Doğrulama" ve "Başarı ölçütü" maddeleri kontrol listesi olarak uygulandı.

## Kontrol tablosu

| # | Ölçüt | Rapor değeri | Benim değerim | Sonuç |
|---|---|---|---|---|
| 1 | pytest | 236 geçti (219 + 17) | `pytest -q -p no:cacheprovider`: 236 passed, 0 başarısız; `tests/test_ilce.py` içinde 17 `def test_` | GEÇTİ |
| 2 | Toplam hücre | 40.132 | `h3_istanbul.parquet` 40.132 satır; `hucre_ilce_istanbul.parquet` 40.132 satır, h3 benzersiz, sıra girdiyle aynı | GEÇTİ |
| 3 | İlçeli + ilçesiz | 25.045 + 15.087 | 25.045 + 15.087 | GEÇTİ |
| 4 | Hücre hücre eşleme karşılaştırması | (yok) | Uyuşmayan hücre: **0** / 40.132; `ilcesiz` bayrağı `adm2_pcode` boşluğuyla tutarlı | GEÇTİ |
| 5 | Çoklu eşleşme | 0 | 0 (İstanbul ilçeleri içinde 0; tüm Türkiye ilçelerine karşı da 0) | GEÇTİ |
| 6 | Hücre düşmeyen ilçe | 1: Silivri (TUR034031); en az Güngören 60 | 38 ilçeye hücre düştü; düşmeyen yalnız TUR034031; en az TUR034022 (Gungoren) 60 | GEÇTİ |
| 7 | CSV `hucre_sayisi` | toplam 25.045 | 39 ilçenin tamamında benim sayımla aynı; toplam 25.045 | GEÇTİ |
| 8 | Kapsama durum sayıları | 32 tam / 6 kısmi / 1 yok | 32 / 6 / 1; `sinir-kontrol.md:46` ile aynı ilçeler (Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik, Şile kısmi; Silivri yok) | GEÇTİ |
| 9 | Kısmi oranlar (EPSG:6933) | 0,8341 / 0,7246 / 0,1200 / 0,9960 / 0,9950 / 0,2946; Silivri 0 | 0,8341 / 0,7246 / 0,1200 / 0,9960 / 0,9950 / 0,2946; Silivri 0 | GEÇTİ |
| 10 | CSV ile karşılaştırma | — | 39 satır; en büyük oran farkı 0,0; en büyük alan farkı 0,0 km²; durumlar aynı | GEÇTİ |
| 11 | 39 ilçe alan toplamı | 5.468,3 km² | 5.468,3 km² | GEÇTİ |
| 12 | İlçesiz nüfuslu hücre | 1.582 hücre, 471.957,6 kişi; toplam 16.423.820,9 | 1.582 hücre, 471.957,6 kişi; toplam 16.423.820,9 | GEÇTİ |
| 13 | Kocaeli (TUR041) payı | 1.082 hücre, 418.573,3 kişi (Gebze 874, Çayırova 200, Darıca 8) | 1.082 hücre, 418.573,3 kişi; Gebze 874 (286.549,2), Çayırova 200 (128.276,4), Darıca 8 (3.747,7); hiçbir ilçeye düşmeyen 500 hücre, 53.384,3 kişi | GEÇTİ |
| 14 | Sakarya ilçe sayısı | 16 | 16 (TUR054) | GEÇTİ |
| 15 | Sakarya bbox | 29,99231228 40,29240697 31,01080392 41,18428960 | Aynı; config değerleriyle tam float eşitliği; 3 basamakta `sinir-kontrol.md:45` (29,992 – 40,292 – 31,011 – 41,184) ile aynı | GEÇTİ |
| 16 | Sakarya birleşim alanı | 4.831,7 km², tek Polygon, geçerli | 4.831,7 km², Polygon, `is_valid` True | GEÇTİ |
| 17 | `alan_sakarya.gpkg` | EPSG:4326, 1 kayıt | EPSG:4326, 1 kayıt, Polygon; benim birleşimimle `equals` True, simetrik fark alanı 0,0 | GEÇTİ |
| 18 | `config/sehirler.json` değişikliği | yalnız `sakarya.bbox`, `sakarya.bbox_kaynagi` | `git diff --stat`: 1 dosya, 2 ekleme 2 silme; değişen satırlar yalnız Sakarya `bbox` ve `bbox_kaynagi`; İstanbul girdisi diff'te yok (bbox hâlâ [28.5, 40.8, 29.5, 41.3]) | GEÇTİ |
| 19 | Eşleme anahtarı `adm2_pcode` | evet | `tools/ilce.py`: `sjoin` geometriyle, sıralama ve seçim `adm2_pcode` ile; `adm2_name` yalnız kopyalanıyor; `test_esleme_ad_degil_kod_ile` var | GEÇTİ |
| 20 | Sınır üstü nokta dahil | `intersects` | `predicate="intersects"` (noktada `covers` ile eşdeğer); benim `covered_by` sonucumla 0 fark; `test_sinir_uzerindeki_nokta_dahil_ve_en_kucuk_kod` var | GEÇTİ |
| 21 | Zip çıkarılmadı | evet | `data/ham/sinir/` içinde yalnız `tur_admin_boundaries.shp.zip`; MD5 `050244b674a137f45dbd5920b3fb970e` = `sinir-kontrol.md:12`; kod `/vsizip/` kullanıyor (`tools/ilce.py` `oku_ilce`) | GEÇTİ |
| 22 | Mevcut veri dosyaları değişmedi | SHA önce/sonra aynı | `h3_istanbul.parquet` mtime 2026-11-28 (değişmemiş); git'te izlenen 5 `features/*.parquet` için `git status` temiz; `features/*_istanbul.parquet` (Adım 5.2a, 10:16) eski dosyalarla SHA-256 aynı ve bu adımın çıktılarından (10:28) önce | GEÇTİ |
| 23 | Çıktı dosyaları var, boş değil | 3 dosya | `hucre_ilce_istanbul.parquet` 292.091 bayt; `ilce_kapsam_istanbul.csv` 3.167 bayt, 39 satır, istenen 7 sütun; `alan_sakarya.gpkg` 131.072 bayt | GEÇTİ |
| 24 | Ciro / siyasi veri / OSM | yok | Rapor ve kodda "ciro", "satış", "siyasi", "osm" araması: eşleşme yok | GEÇTİ |
| 25 | Bilinmeyenler bölümü | 7 madde | Merkez-nokta hata payı, sınır sürümü/lisans, 500 + 1.082 hücre, kısmi eşiği, Sakarya ham bbox, `--beklenen-ilce`, ASCII adlar yazılı; yeterli | GEÇTİ |

## Bulgular

Engelleyici bulgu yok.

Engelleyici olmayanlar:
1. **Kocaeli hücreleri mevcut skorlarda var (ajan raporu bunu "olası" diye bırakmıştı; ben saydım).** `models/skor_indirim.parquet`, `skor_mahalle_market.parquet`, `skor_supermarket.parquet` dosyalarının her biri 19.405 aday hücre içeriyor; bunların **1.082'si (%5,6) Kocaeli ilçelerine** (Gebze, Çayırova, Darıca) düşüyor. Ayrıca 500 hücre hiçbir ilçe poligonuna düşmüyor. Hiçbir skor dosyasında ilk 500 sırada (`skor`/`sira`) Kocaeli hücresi yok. Kocaeli hücrelerinin en iyi sırası: indirim 2.963, mahalle market 770, süpermarket 3.093. `sira_p5` ölçüsüne göre: mahalle market 274 (ilk 500'de 2 hücre), indirim 2.777, süpermarket 2.890. `features/firsat_skoru.parquet` (58.215 satır, üç format) içinde 3.246 satır Kocaeli hücresi. Mevcut Faz 2-4 ilk-20 listelerine doğrudan etkisi görünmüyor. Ancak bu hücrelerin nüfusu (418.573 kişi) Huff/izokron talebine ve sınır komşusu İstanbul hücrelerinin (Tuzla, Pendik vb.) skorlarına girmiş olabilir. Bu dolaylı etki ölçülmedi.
2. Raporda "Faz 5'te ilçe seçimi yapılırken ilçesiz hücreler dışarıda kalacak" deniyor. Bu yalnızca aday listesini etkiler. Kocaeli nüfusunun ve POI'lerinin komşu hücrelerin talep/rakip hesabına girmesini engellemez. Raporda bu ayrım yok. Bilgi eksikliğidir, sayı hatası değildir.
3. Bu adımda nüfuslu olmayanlar dahil toplam **1.201** hücre Kocaeli'ne düşüyor (1.082'si nüfuslu). Raporda yalnız nüfuslu olanlar var. Görev yalnız nüfusluyu istediği için bu bir eksik sayılmaz.
4. `tasks/kapi-kontrol-listesi.md` içinde Kapı 5 listesi yok. Kapı 5'e gelmeden yazılması gerekir. Bu adımın kusuru değildir.
5. Ajanın "önce/sonra SHA-256" iddiasının "önce" kısmını doğrudan doğrulayamadım. Dolaylı kanıtlar tutarlı: mtime'lar, git durumu ve 5.2a dosyalarıyla SHA eşitliği.

## Kullanıcıya bakılacaklar
1. **Kocaeli hücreleri (karar konusu):** İstanbul dikdörtgeninin doğu kenarı (29,5 boylamı) Gebze, Çayırova ve Darıca'dan 1.082 nüfuslu hücreyi (418.573 kişi) içeriyor. Bu hücreler mevcut her skor dosyasındaki 19.405 adayın içinde, yani %5,6. İlk 500'de yalnız mahalle market `sira_p5` ölçüsünde 2 hücre var. Karar verilmesi gerekenler: (a) Faz 5 endeksinde bu hücreler aday listesinden çıkarılacak mı, (b) talep tarafında (Huff/izokron nüfusu) tutulacak mı, (c) teslim edilmiş Faz 2-4 raporuna bir sınırlılık notu eklenecek mi.
2. **Kısmi kapsam eşiği:** Çatalca (%12) ve Şile (%29) "kısmi" sayılıyor ama büyük ölçüde alan dışında. Uyarının hangi oranda verileceği ya da seçimin hangi oranda engelleneceği karar 6'da tanımlı değil.
3. **Kıyı kayması:** Nüfuslu 500 hücre (53.384 kişi) hiçbir ilçe poligonuna düşmüyor. Bunlar ilçe seçimli çıktılarda görünmeyecek. Haritada yerlerine göz atmak yararlı olur.
