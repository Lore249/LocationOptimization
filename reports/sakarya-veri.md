# Faz 6.3 Sakarya veri hattı (veri-ajani, 2026-12-22)

Görev dosyası: `tasks/faz6-sakarya-veri.md`. Değerlendirici: Tur 1 RED (yalnızca rapor metni), Tur 2 KABUL (`reports/degerlendirme-faz6-sakarya-veri.md`).

## Durum
**TAMAM (değerlendirici denetimi bekliyor).** İlk turda ad çakışması yüzünden durdurulan adımlar, yönetici kararı (karar 33 A, `tasks/faz6-sakarya-veri.md` "Yönetici kararları") uygulanarak tamamlandı.

- `tools/sehir.py`: `ilce_birlesimi` şehirde `places_parquet` ve `marketler_parquet` artık kırpılmış dosyayı döndürür (`data/islenmis/overture/places_sakarya_2026-11-18.parquet`, `marketler_sakarya_2026-11-18.parquet`). Ham bbox dosyası için yeni `places_ham_parquet` ve `marketler_ham_parquet` işlevleri eklendi. İstanbul (`dikdortgen`) için dört işlev de bugünkü ham yolu birebir döndürür (`tests/test_sehir_kirpik_yol.py`).
- Kırpma nihai yola yazıldı; kontrol değerleri tuttu (places 29.078, market 931). Ham dosyalar değişmedi (SHA-256 aynı).
- `data/islenmis/h3_sakarya.parquet` üretildi (41.555 hücre). Kapsam karşılaştırması nihai tablodan yeniden üretildi; ilk turda deneme tablosundan üretilenle bayt bayt aynıydı. Düzeltme turunda yeni sütunlar eklendiği için dosya artık bayt bayt aynı değil; ortak sütunların değerleri aynı.
- Adım 5 (kategori sayımı): ayrı araç çalıştırılmadı; nedeni "Ne yapıldı" bölümünde. Ulaşım için yeni kaynak aranmadı (6.4).

## Girdi dosyaları
- `data/ham/worldpop/tur_pop_2025_CN_100m_R2025A_v1.tif` (yerel ülke rasterı; indirme yok)
- `data/ham/overture/places_sakarya_bbox_2026-11-18.parquet`, `data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet` (sürüm 2026-11-18.0; Ekim ve Aralık dosyaları kullanılmadı)
- `data/islenmis/alan_sakarya.gpkg` (16 ilçe birleşimi, tek Polygon, deliksiz, geçerli)
- `data/ham/sinir/tur_admin_boundaries.shp.zip` (ilçe eşlemesi, kapsam karşılaştırması için)
- İstanbul karşılaştırması için: `data/islenmis/h3_istanbul.parquet`, `data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet`, `data/ham/viirs/viirs_2025_istanbul_bbox.tif`
- `config/sehirler.json` (sakarya: `alan_turu` = `ilce_birlesimi`)

## Çıktı dosyaları
Git dışı veri:
- `data/ham/worldpop/tur_pop_2025_100m_sakarya_bbox.tif` (1.149.310 bayt)
- `data/ham/viirs/viirs_2025_sakarya_bbox.tif` (189.675 bayt)
- `data/islenmis/overture/places_sakarya_2026-11-18.parquet` (29.078 satır, 4.587.326 bayt), `data/islenmis/overture/marketler_sakarya_2026-11-18.parquet` (931 satır, 176.055 bayt)
- `data/islenmis/h3_sakarya.parquet` (41.555 satır, 20 sütun)
- Geçici (`gecici/sakarya-veri/`, git dışı): `kirpik/` ve `h3_sakarya_deneme.parquet` (ilk tur denemesi; nihai dosyalarla içerik olarak aynı), `h3_istanbul_yeniden.parquet`, `kapsam/` (deneme), `kapsam_nihai/` (nihai tablodan) ve `kapsam_nihai2/` (düzeltme turu), `sha_once.txt`, `sha_sonra.txt`, `sha_once2.txt`, `sha_sonra2.txt`, `sha.sh`, `calistir.py` (tools/ içindeki cli'yi `-I` ile çağıran küçük sarmalayıcı; `-I` altında `tools/` yolda olmadığı için)

Depoya girecek:
- `tools/poi_kirp.py` (yeni), `tools/poi_kapsam.py` (yeni), `tools/h3_indirge.py` (poligon evren süzgeci; ilce_birlesimi şehirde varsayılan POI girdisi kırpılmış dosya), `tools/sehir.py` (`alan_gpkg`, `places_ham_parquet`, `marketler_ham_parquet`, `kirpik_poi_mi`; `places_parquet` ve `marketler_parquet` şehir türüne göre yol seçer)
- `tests/test_poi_kirp.py`, `tests/test_h3_alan.py`, `tests/test_poi_kapsam.py`, `tests/test_sehir_kirpik_yol.py` (hepsi uydurma veri)
- `data/KUNYE.md` (4 satır: nüfus kırpığı, VIIRS, kırpılmış POI, `h3_sakarya`)
- `reports/viirs_sakarya_2025.png` (56.240 bayt; `.gitignore` kapsamında değil, İstanbul önizlemeleri gibi izlenir), `reports/sakarya-veri.md` (bu rapor), `reports/sakarya-veri-kapsam-ilce.csv` (ilçe bazlı kapsam tablosu; yalnızca ilçe adı ve sayı, işletme adı yok)

## Ne yapıldı
1. **Nüfus:** `tools/nufus_cek.py --sehir sakarya --yil 2025`. Yerel dosya vardı, ağ çağrısı yapılmadı. Çıktı 1.222 x 1.070 piksel (genişlik x yükseklik), nodata dışı 276.628 piksel, bbox içi toplam 1.438.333 kişi, min 0, maks 114,7, negatif 0. Bbox komşu illerin parçalarını da içerir; poligon süzgeci bunları dışarıda bırakır.
2. **VIIRS:** `tools/viirs_cek.py --sehir sakarya --yil 2025 --tif-otomatik`. Earth Engine kimlik doğrulaması çalıştı, hata yok; giriş yapılmadı, kimlik dosyası açılmadı. Koleksiyon NOAA/VIIRS/DNB/ANNUAL_V22, bant `average`. bbox ortalaması 2,956.
3. **POI kırpma:** `tools/poi_kirp.py` (poligonla kesişim, sınır dahil; yazmadan önce kontrol değeri denetlenir; çıktı girdiyle aynı yol ya da var olan dosya ise durur). Sonuç: places 35.067 -> **29.078** (dışarıda 5.989), market 1.159 -> **931** (dışarıda 228). Kontrol değerleri tuttu. Boş geometri 0. Çıktı `data/islenmis/overture/` altına yazıldı (sehir.py standart yolu); ilk turdaki deneme kırpığıyla bayt bayt aynı.
4. **Evren süzgeci:** `tools/h3_indirge.py`. `alan_turu` = `ilce_birlesimi` olan şehirde evren = (bbox hücreleri ∪ veri hücreleri), ardından **hücre merkezi `alan_<şehir>.gpkg` poligonuyla kesişmeyen hücreler çıkarılır (sınır dahil)**. `dikdortgen` için kod yolu değişmedi (`poligon=None`; özet anahtarları da aynı). Poligon dışında kalan nüfus, POI ve market toplamı özette ayrıca yazılır (`nufus_poligon_disi`, `poi_poligon_disi`, `market_poligon_disi`). Siyasi kategoriler ham POI dosyalarında zaten çıkarılmıştı (Faz 5: 56 kayıt); bu adımda yeni siyasi veri eklenmedi.
5. **Kategori sayımları (karar):** İstanbul'da `tools/kategori_ozellik_calistir.py`, her hücre için 10 dakikalık yürüme yarıçapındaki (`izokron.yurume_esigi_m(10)`) taxonomy.primary toplamını üretir; bu bir yarıçap toplamıdır, yani 6.4'ün hesap kısmıdır ve çalıştırılmadı. Salt hücre içi sayım `h3_indirge` çıktısındadır (`poi_toplam`, `market_toplam`, zincir ve format kırılımı). İBB raylı sistem ulaşım verisi İstanbul'a özeldir; Sakarya için ulaşım kaynağı seçilmedi (bilmiyorum). Taxonomy kategorisine göre hücre içi sayım yapan ayrı bir araç yoktur; yazılmadı.
6. **POI kapsam karşılaştırması:** `tools/poi_kapsam.py`. Nihai `h3_sakarya.parquet` ve kırpılmış market dosyasından yeniden üretildi; ilk turda deneme tablosundan üretilen JSON ve CSV ile bayt bayt aynıydı; düzeltme turunda yeni sütunlar eklendi, ortak sütunların değerleri aynı kaldı. Tanımlar araç başlığında: nüfuslu hücre = nufus > eşik; `toplu_oran` = nüfuslu hücrelerdeki sayı toplamı / nüfus toplamı x 1.000; dilimler nüfuslu hücrelerin kendi 1.000 kişi başına değerlerinden. İstanbul'da yalnızca ilçeli (il içi) hücreler (25.045; ilçesiz 15.087). İstanbul bbox'ı bazı ilçeleri kısmen kapsar (Silivri hiç yok); 38 ilçe karşılaştırmaya girer.
7. **Künye:** WorldPop Sakarya kırpığı, VIIRS Sakarya, kırpılmış POI ve `h3_sakarya` satırları eklendi (VIIRS lisansı "doğrulanmadı" kaldı).

### Sayılar (nihai `h3_sakarya.parquet`)
Sakarya tablosu: **41.555 hücre**, hepsi ilçeli; nüfus toplamı 1.107.711 (bbox rasterı 1.438.333; poligon dışı 330.622); nüfuslu hücre 22.752; POI toplamı 29.023, market toplamı 929 (kırpılmış 29.078 ve 931; **poligon içinde olup merkezi poligon dışında kalan hücrelere düşen 55 POI (%0,19) ve 2 market (%0,21) tabloya girmedi**, bkz. Bilinmeyenler ve riskler). Işık sütunu: NaN 0, min 0,386, ortalama 3,452, maks 83,5.

**Genel (1.000 kişi başına; nüfuslu hücreler):**

| Ölçü | Sakarya | İstanbul (il içi) |
|---|---|---|
| Nüfuslu hücre (nufus > 0) | 22.752 | 17.823 |
| POI toplu oran | 26,10 | 26,34 |
| POI hücre oranı (POI / 1.000 kişi) p10 / p25 / ortanca / p75 / p90 | 0 / 0 / 0 / 0 / 19,78 | 0 / 0 / 7,37 / 24,56 / 66,52 |
| POI kaydı olmayan nüfuslu hücre payı (nufus > 0) | %84,6 (22.752 hücrenin 19.255'i) | %39,6 (17.823 hücre) |
| Market toplu oran | 0,838 | 0,586 |
| Market hücre oranı ortanca / p90 | 0 / 0 | 0 / 0,934 |
| Nüfuslu hücre (nufus > 50) | 3.140 | 10.195 |
| POI toplu oran (nufus > 50) | 27,38 | 26,31 |
| POI hücre oranı p10 / p25 / ortanca / p75 / p90 (nufus > 50) | 0 / 0 / 10,61 / 22,92 / 47,64 | 1,58 / 6,79 / 14,09 / 28,58 / 57,30 |
| POI kaydı olmayan nüfuslu hücre payı (nufus > 50) | %32,2 (3.140 hücrenin 1.012'si) | %9,0 (10.195 hücre) |
| Market toplu oran (nufus > 50) | 0,936 | 0,587 |
| Market hücre oranı p75 / p90 (nufus > 50) | 0 / 1,95 | 0,669 / 1,355 |

**İlçeler arası (ilçe toplu oranlarının min / ortanca / maks; eşik 0):** Sakarya (16 ilçe) POI 13,3 / 22,8 / 62,5; market 0,36 / 0,76 / 1,63. İstanbul (38 ilçe) POI 10,0 / 25,0 / 95,5; market 0,37 / 0,60 / 1,13. Sakarya ilçe tablosu (eşik 0):

| İlçe | Hücre | Nüfus | POI (ilçenin tüm hücreleri) | POI (yalnızca nüfuslu hücreler) | POI / 1.000 kişi | Market (tüm hücreler) | Market (yalnızca nüfuslu hücreler) | Market / 1.000 kişi |
|---|---|---|---|---|---|---|---|---|
| Karapürçek | 1.225 | 13.684 | 182 | 182 | 13,3 | 13 | 13 | 0,95 |
| Söğütlü | 1.250 | 14.729 | 210 | 201 | 13,6 | 6 | 6 | 0,41 |
| Ferizli | 1.496 | 31.474 | 468 | 465 | 14,8 | 22 | 22 | 0,70 |
| Geyve | 5.967 | 53.614 | 898 | 885 | 16,5 | 39 | 39 | 0,73 |
| Kaynarca | 2.987 | 25.174 | 423 | 416 | 16,5 | 9 | 9 | 0,36 |
| Akyazı | 5.394 | 96.006 | 1.653 | 1.640 | 17,1 | 81 | 81 | 0,84 |
| Hendek | 5.566 | 93.432 | 1.856 | 1.850 | 19,8 | 70 | 69 | 0,74 |
| Taraklı | 2.187 | 6.892 | 156 | 155 | 22,5 | 5 | 5 | 0,73 |
| Pamukova | 2.469 | 31.073 | 726 | 718 | 23,1 | 34 | 34 | 1,09 |
| Kocaali | 2.220 | 23.270 | 581 | 578 | 24,8 | 38 | 38 | 1,63 |
| Erenler | 1.205 | 94.118 | 2.352 | 2.347 | 24,9 | 71 | 71 | 0,75 |
| Adapazarı | 2.783 | 291.341 | 8.089 | 8.081 | 27,7 | 225 | 225 | 0,77 |
| Karasu | 3.567 | 71.500 | 2.037 | 2.033 | 28,4 | 84 | 84 | 1,17 |
| Serdivan | 1.120 | 163.742 | 4.925 | 4.920 | 30,0 | 124 | 124 | 0,76 |
| Arifiye | 629 | 51.937 | 1.585 | 1.583 | 30,5 | 41 | 41 | 0,79 |
| Sapanca | 1.490 | 45.725 | 2.882 | 2.859 | 62,5 | 67 | 67 | 1,47 |
| **Toplam** | 41.555 | 1.107.711 | 29.023 | 28.913 | | 929 | 928 | |

Sütun tanımları: **"tüm hücreler"** = ilçedeki bütün hücrelerin toplamı (`h3_sakarya` tablosundaki toplamla aynı: POI 29.023, market 929). **"Yalnızca nüfuslu hücreler"** = yalnızca nüfusu sıfırdan büyük hücrelerin toplamı (POI 28.913, market 928; fark, nüfussuz hücrelerdeki 110 POI ve 1 market). "POI / 1.000 kişi" ve "Market / 1.000 kişi" = yalnızca nüfuslu hücrelerin sayı toplamı / aynı hücrelerin nüfus toplamı x 1.000. Hücre ve nüfus sütunları poligon içi merkezli hücrelerdendir. `reports/sakarya-veri-kapsam-ilce.csv` aynı tanımı kullanır; sütunlar: `nufuslu_hucre_sayi_toplami` (yalnızca nüfuslu hücreler), `nufussuz_sayi` (nüfussuz hücreler), `tum_hucre_sayi_toplami` (ikisinin toplamı), `kayitsiz_nufuslu_hucre_payi` (nüfuslu hücrelerden sayısı 0 olanların payı, 0-1), `toplu_oran` (1.000 kişi başına), `p10..p90` ve `ortanca` (hücre oranları), `min_nufus` (0 ya da 50; nüfusu bu değerden büyük hücreler). Tüm ilçeler, dilimler ve eşik 50 için bkz. CSV. Not: Sapanca ilçesinin POI oranı yüksektir; ölçüm, neden değil.

**Zinciri bilinmeyen market oranı ve BİM:**

| Küme | Market kayıt | Zinciri bilinmeyen | Oran | BİM kayıt |
|---|---|---|---|---|
| Sakarya ham bbox dosyası | 1.159 | 547 | 0,472 | 3 |
| Sakarya kırpılmış (poligon içi) | 931 | 453 | 0,487 | 2 |
| İstanbul dosyası (bbox) | 9.615 | 3.620 | 0,376 | 75 |
| İstanbul il içi hücreler | 9.360 | 3.531 | 0,377 | 75 |

Bilinen değerler (Sakarya 0,472 ve BİM 3; İstanbul 0,377 ve 75) yeniden hesapta aynı çıktı. Kırpılan 228 market içinde BİM 1 kayıt (3 -> 2).

**Nasıl okunur (tanımlar):**
- "1.000 kişi başına POI": bir hücredeki POI sayısı bölü o hücredeki nüfus, çarpı 1.000. Yalnızca nüfusu sıfırdan büyük hücreler hesaba girer. "Toplu oran" tüm bu hücrelerin POI toplamının nüfus toplamına bölünmesidir; "hücre oranı" her hücrenin kendi değeridir. Ortanca ve dilimler hücre oranlarındandır.
- Örnek cümle, birimiyle: nüfuslu hücrelerin hücre oranlarının ortancası Sakarya'da 0 POI / 1.000 kişi, İstanbul (il içi) için 7,37 POI / 1.000 kişidir. Yani Sakarya'da nüfuslu hücrelerin en az yarısında hiç POI kaydı yok. Sayısal bakış: nüfuslu hücrelerin %84,6'sında (22.752 hücrenin 19.255'i) POI kaydı yok; İstanbul il içinde bu pay %39,6'dır (17.823 hücre).
- Eşik 0'daki %84,6 ile %39,6 karşılaştırmasını çok küçük nüfuslu hücreler (nüfusu 50 ve altı) büyük ölçüde etkiliyor: Sakarya'da 22.752 nüfuslu hücrenin yalnızca 3.140'ında nüfus 50'den fazla; bu hücrelerde POI kaydı olmayan pay %32,2, İstanbul'da %9,0. Bu paylar `kayitsiz_nufuslu_hucre_payi` alanından araçla üretildi.
- Şehir toplamı olarak 1.000 kişi başına POI iki şehirde yakındır (26,10 ve 26,34); bu tek başına kapsamın eşit olduğunu göstermez, çünkü Sakarya'da kayıtlar az sayıda hücrede toplanıyor.
- Sakarya'daki market kayıtlarında zincir bilgisi daha sık eksik (kırpılmış dosyada %48,7; İstanbul %37,7). BİM kaydı çok az: 2 kayıt, İstanbul'da 75; bunlar nüfusa oranlanmamış ham sayılardır. Nedeni bilinmiyor; bu raporda neden iddia edilmez.

## Doğrulama
- **Kontrol değerleri:** places 29.078, market 931 tuttu (araç yazmadan önce denetliyor; yanlış değerde hiçbir dosya yazılmadığı testle gösterildi). Kırpılmış çıktılar ilk turdaki deneme kırpığıyla SHA-256 düzeyinde aynı.
- **İstanbul SHA-256 (başta/sonda):** `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*` altında 76 dosya. Karar sonrası turda yeniden alındı: başlangıç (`sha_once2.txt`) ve bitiş (`sha_sonra2.txt`) `diff` farkı yok; ilk turdaki liste (`sha_once.txt`) ile de aynı. Ham Sakarya POI dosyalarının SHA-256 değerleri değişmedi (places `9145755204b1...`, market `6340a0f474d6...`).
- **İstanbul yolları:** `places_parquet`, `places_ham_parquet`, `marketler_parquet`, `marketler_ham_parquet` İstanbul için bugünkü `data/ham/overture/..._bbox_...` yolunu birebir döndürür (`tests/test_sehir_kirpik_yol.py`, `tests/test_sehir.py`).
- **İstanbul H3 tablosu yeni kodla birebir yeniden üretildi:** `--sehir istanbul --isik viirs_2025_istanbul_bbox.tif` ile `gecici/sakarya-veri/h3_istanbul_yeniden.parquet`; 40.132 satır, 25 sütun, `assert_frame_equal(check_exact=True)` geçti ve dosya SHA-256 değeri de aynı (`74c6f2da3daa0328c72610168c20b3920c47343622f7a2a4920cf098a53b22fc`). Özet çıktısında yeni anahtar yok. (Bu karşılaştırma `sehir.py` değişikliğinden önce yapıldı; İstanbul yolları değişmediği için sonradan SHA listesi ve yol testleriyle yeniden doğrulandı.)
- **Nihai Sakarya H3 tablosu:** 41.555 hücre, h3 benzersiz, negatif nüfus 0, `isik` NaN 0; deneme tablosuyla `assert_frame_equal(check_exact=True)` aynı. Özet: kaynak POI 29.078, tablo 29.023 (dışarıda 55); kaynak market 931, tablo 929 (dışarıda 2); nüfus dışarıda 330.622.
- **GeoTIFF kontrolleri:** Sakarya nüfus: 1.149.310 bayt, min 0, maks 114,7, negatif 0, nodata dışı 276.628 piksel (boş değil). Sakarya VIIRS: 189.675 bayt, 246 x 215 (genişlik x yükseklik), EPSG:4326, float32, geçerli 52.890 piksel, NaN 0, min 0,359, maks 121,2, sıfır ve negatif 0. İstanbul VIIRS referansı: min 0,399, maks 289,1.
- **Testler:**
  - Yalnızca bu görevin dosyaları (`test_sehir_kirpik_yol`, `test_poi_kirp`, `test_sehir`, `test_sehir_calistiricilar`, `test_h3_alan`, `test_h3_indirge`, `test_poi_kapsam`): **81 geçti** (düzeltme turu sonrası).
  - Tam takım `.venv/Scripts/python.exe -I -m pytest -q`: **1098 geçti, 0 başarısız** (1 uyarı; 6 dk 14 sn; düzeltme turu sonrası). İlk turda görülen 38 başarısızlık (`tests/test_sorgu.py` ve `tests/test_uygulama_metin.py`, başka ajanın yarım `app/` değişikliği) bu koşuda yoktu. `app/` ve o iki dosyaya dokunulmadı.
- **Ad taraması:** `.venv/Scripts/python.exe -I tools/ad_taramasi.py` -> "AD TARAMASI: TEMİZ (bulgu yok)" (karar sonrası turda, tüm dosyalar yazıldıktan sonra)
- Proje dışına dosya yazılmadı; geçici dosyalar yalnızca `gecici/sakarya-veri/` altında. Pytest kendi geçici klasörünü kullandı (uydurma veri; kullanıcı istisnası kapsamında).

## Bilinmeyenler ve riskler
- **Sınır hücresi kaybı (sınırlılık):** "Hücre merkezi poligonda" kuralı gereği, ilçe birleşimi içinde kalan ama hücre merkezi poligon dışında olan sınır hücrelerine düşen **55 POI (poligon içi 29.078 kaydın %0,19'u) ve 2 market (931'in %0,21'i)** `h3_sakarya` tablosunda yok. Aynı hücrelerin nüfusu da yalnızca merkezi içeride olanlar için sayılır. Alternatif (kırpılmış POI'si olan hücreleri de evrene katmak) yönetici kararıyla uygulanmadı.
- **Nüfus ve poligon:** Sakarya nüfus toplamı poligon süzgeciyle 1.107.711; bu WorldPop constrained, BM toplamına göre düzeltilmemiş bir değerdir. Resmi nüfusla karşılaştırması yapılmadı (bilmiyorum).
- **Kapsam karşılaştırması:** İstanbul bbox'ı bazı ilçeleri kısmen kapsar (Silivri hiç yok); ilçe bazı karşılaştırma bu nedenle tam ilçe değildir (`ilce_kapsam_istanbul.csv` kapsama oranı verir). İstanbul'da yalnızca il içi (ilçeli) hücreler alındı.
- **Hücre düzeyinde gürültü:** H3 res 9 hücrelerinde nüfus çok küçük olabildiği için eşiksiz hücre oranları dalgalıdır; bu yüzden eşik 50 satırı da verildi. Eşik 50 için Sakarya'da yalnızca 3.140 hücre kalır.
- **Zincir ve BİM:** Sakarya'da zincir bilgisi daha sık eksik (%48,7; İstanbul %37,7); BİM kaydı çok az (2; İstanbul 75; nüfusa oranlanmamış ham sayı). Nedeni bilinmiyor.
- **Yapılandırma okunamazsa (düzeltme turu):** `sehir.kirpik_poi_mi` yapılandırma dosyası yoksa ya da bozuksa artık `SehirHatasi` fırlatır (sessizce ham yola düşmez); yapılandırmada olmayan şehir adı eski ham yola düşer. Testli (`test_sehir_kirpik_yol.py`).
- **Sonraki araçlar:** `kategori_ozellik_calistir`, `spor_salonu_endeks` vb. POI'yi `sehir.places_parquet` ile okuduğu için Sakarya'da kırpılmış dosyayı alır; bu araçlar Sakarya için henüz çalıştırılmadı (6.4).
- **Ulaşım verisi:** Sakarya için yeni ulaşım kaynağı aranmadı (yönetici kararı); ulaşım bileşeni Overture kategorilerinden 6.4'te hesaplanır. İBB raylı sistem verisi yalnızca İstanbul içindir.
- **VIIRS lisansı** İstanbul satırındaki gibi doğrulanmadı.
- **Yaya sayımı noktası seçimi** bu görevde yok (kullanıcının saha işi).
