Karar: KABUL

(Tur 2 kararı. Tur 1 kararı RED idi; Tur 1 bölümü aşağıda olduğu gibi korunmuştur, Tur 2 bölümü en sonda.)

# Değerlendirme: Faz 6.3 Sakarya veri hattı (degerlendirici, 2026-12-22)

## Tur 1 (Tur 1 kararı: RED)

Görev: `tasks/faz6-sakarya-veri.md` ("Yönetici kararları (2026-12-22)" dahil). Ajan raporu: `reports/sakarya-veri.md`.

**Özet:** Veri, kod ve testler sağlam. Kontrol değerleri, hücre, nüfus, sınır kaybı (55 ve 2), kapsam oranları, zincir ve BİM sayıları bağımsız yeniden hesapla birebir tuttu. İstanbul SHA-256 listesi değişmedi. İstanbul H3 tablosu **şimdiki** kodla yeniden üretildi ve bayt bayt aynı çıktı. Pytest tam takımı geçti, ad taraması TEMİZ. RED'in nedeni yalnızca rapor metnindeki iki yanlış bilgi ve bir belirsiz cümledir. Bunlar yeniden hesap gerektirmez (bkz. "Düzeltilecekler").

## 1. Bağımsız yeniden hesap
Betikler araç kodunu (`poi_kirp`, `h3_indirge`, `poi_kapsam`, `ilce`) kullanmaz. Doğrudan geopandas, shapely, h3, rasterio ve pyogrio ile hesaplar. Yollar: `gecici/degerlendirme-sakarya-veri/dogrula.py` ve `dogrula2.py`; çıktıları `dogrula_cikti.json` ve `dogrula2_cikti.json`.

| Beyan | Rapordaki değer | Değerlendirici | Sonuç |
|---|---|---|---|
| places ham → kırpılmış | 35.067 → 29.078 | 35.067 → 29.078 (`poly.covers`). Kırpılmış dosyanın kimlik kümesi aynı, kimlikler benzersiz | Tuttu |
| market ham → kırpılmış | 1.159 → 931 | 1.159 → 931, kimlik kümesi aynı | Tuttu |
| Ham dosyalar değişmedi | SHA 9145755204b1…, 6340a0f474d6… | Tam SHA değerleri `reports/veri-faz5-sakarya-poi.md` satır 16-17 ile aynı. mtime 2026-12-08 | Tuttu |
| Kırpık = ilk tur denemesi | bayt bayt aynı | `gecici/sakarya-veri/kirpik/*` ile `data/islenmis/overture/*` SHA-256 aynı | Tuttu |
| h3_sakarya hücre | 41.555 | 41.555, h3 benzersiz, çözünürlük 9 | Tuttu |
| Nüfus toplamı | 1.107.711 | 1.107.711,01 (tablo). Rasterdan bağımsız hesap da 1.107.711,01: piksel merkezi → res 9, tablo hücreleri | Tuttu |
| bbox rasterı / poligon dışı | 1.438.333 / 330.622 | 1.438.333,19 / 330.622,18 | Tuttu |
| POI / market tabloda | 29.023 / 929 | 29.023 / 929 | Tuttu |
| Dışarıda kalan | 55 POI (%0,19), 2 market (%0,21) | Kırpılmış kayıtlar → res 9 hücre; tabloda olmayan hücreye düşen: 55 (%0,189) ve 2 (%0,215) | Tuttu |
| Hücre merkezi kuralı | merkez poligonda | Merkezi poligon dışında kalan hücre sayısı 0 | Tuttu |
| Işık sütunu | NaN 0; min 0,386, ort. 3,452, maks. 83,5 | Aynı | Tuttu |
| VIIRS GeoTIFF | 246x215, EPSG:4326, float32, geçerli 52.890, min 0,359, maks. 121,2 | Aynı. Önizleme PNG'si gözle makul (Adapazarı merkezi parlak) | Tuttu |
| Nüfus GeoTIFF | 1070x1222, EPSG:4326 | Genişlik 1222, yükseklik 1070 (rapor satır x sütun yazıyor, VIIRS'i ise genişlik x yükseklik). Değer doğru, sıra tutarsız | Tuttu (küçük not) |
| Zinciri bilinmeyen, BİM | Sakarya ham 547/1.159 = 0,472, BİM 3. Kırpılmış 453/931 = 0,487, BİM 2. İstanbul 3.620/9.615 = 0,376, BİM 75. İl içi 3.531/9.360, BİM 75 | Hepsi aynı | Tuttu |
| Genel oranlar (eşik 0 / 50) | Sakarya nüfuslu 22.752 / 3.140; POI toplu 26,10 / 27,38; dilimler 0/0/0/0/19,78 ve 0/0/10,61/22,92/47,64; market 0,838 / 0,936 | Hepsi aynı | Tuttu |
| İstanbul il içi | ilçeli 25.045, ilçesiz 15.087, 38 ilçe; nüfuslu 17.823 / 10.195; POI toplu 26,34 / 26,31; dilimler 0/0/7,37/24,56/66,52 ve 1,58/6,79/14,09/28,58/57,30 | İlçe katmanı ile ayrı sjoin yapıldı, hepsi aynı | Tuttu |
| POI kaydı olmayan nüfuslu hücre payı | Sakarya %84,6 (19.255/22.752), İstanbul %39,6 | %84,63 (19.255), %39,56 | Tuttu |
| İlçeler arası min / ortanca / maks. | Sakarya POI 13,3/22,8/62,5, market 0,36/0,76/1,63. İstanbul POI 10,0/25,0/95,5, market 0,37/0,60/1,13 | Aynı | Tuttu |
| İlçe tablosu POI/1.000 ve Market/1.000 | 16 satır | 16 satırın hepsi aynı | Tuttu |
| İlçe tablosu "POI" ve "Market" sütunları | ör. Söğütlü 201, Adapazarı 8.081, Hendek market 69 | İlçenin tüm hücrelerinde: Söğütlü 210, Adapazarı 8.089, Hendek 70. Rapordaki değerler yalnızca nüfuslu hücrelerin toplamı (CSV `sayi_toplam`). Sütun toplamı 28.913 POI ve 928 market; tablo toplamı 29.023 ve 929 (nüfussuz hücrelerde 110 POI ve 1 market) | **Etiket yanlış (Düzeltme 1)** |

`reports/sakarya-veri-kapsam-ilce.csv` (217 satır), `gecici/sakarya-veri/kapsam_nihai/` ve `kapsam/` içindeki CSV'ler ile `cmp` ile karşılaştırıldı: aynı.

## 2. İstanbul değişmezliği
- SHA-256 listesi şimdi yeniden alındı (`gecici/degerlendirme-sakarya-veri/sha_simdi.txt`, 76 dosya). `sha_once.txt` ve `sha_once2.txt` ile `diff` farkı yok.
- İstanbul H3 tablosu şimdiki kodla yeniden üretildi: `--sehir istanbul --isik viirs_2025_istanbul_bbox.tif`, çıktı `gecici/degerlendirme-sakarya-veri/h3_istanbul_simdi.parquet`. SHA-256 `74c6f2da…53b22fc`, `data/islenmis/h3_istanbul.parquet` ile aynı. Özette yeni anahtar yok. Ajanın karşılaştırması `sehir.py` değişikliğinden önce yapılmıştı; bu boşluk şimdi kapandı.
- Sakarya tablosu da şimdiki kodla yeniden üretildi (`h3_sakarya_simdi.parquet`). SHA-256 `854baff7…a1208`, nihai dosyayla aynı. Özette `poi_poligon_disi` 55, `market_poligon_disi` 2.

## 3. Kod ve yollar
- `git diff tools/sehir.py`: İstanbul (`dikdortgen`) için `places_parquet` ve `marketler_parquet`, `places_ham_parquet` ve `marketler_ham_parquet` üzerinden eski yolu döndürür. Canlı çağrıda İstanbul `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` döner. Sakarya `data/islenmis/overture/places_sakarya_2026-11-18.parquet` döner.
- `h3_indirge.evren`: `poligon=None` ise kod yolu eskisiyle aynı. Süzgeç yalnızca `alan_turu == "ilce_birlesimi"` olduğunda kurulur.
- Sonraki araçlar `sh.places_parquet(sehir, surum, kok)` ve `sh.marketler_parquet(...)` ile okur. `grep` ile bakılanlar: `kategori_ozellik_calistir.py:26`, `spor_salonu_endeks.py`, `huff_calistir.py:28`, `bolge_birlestir.py:415`, `yerlesim_*`, `merkezilik_temel_cizgi.py:207`. Hepsi Sakarya'da kırpılmış dosyayı alır.
- Düşük risk (engelleyici değil): `kirpik_poi_mi` yapılandırma okunamazsa sessizce ham yola düşer. `kategori_ozellik_calistir` gibi araçlar `--yapilandirma` değerini `sehir_bilgi`'ye geçirir, `places_parquet`'e geçirmez. Varsayılan yapılandırmada sorun yok.
- Adım 5: `kategori_say` gerçekten 10 dakikalık yarıçap toplamıdır (`tools/kategori_ozellik.py:64-82`). Ajanın "sayım değil hesap, 6.4" gerekçesi doğru. Hücre içi salt sayım `poi_toplam`, `market_toplam` ve kırılımlarda var.

## 4. Siyasi süzgeç
`poi_cek.siyasi_maske` (kategori ve ad kuralı, İstanbul ile aynı fonksiyon) şu dosyalara uygulandı: Sakarya kırpılmış places 0, Sakarya ham places 0, İstanbul places 0. Sakarya kırpılmış market dosyasında siyasi kategori değeri 0. Faz 5'te çıkarılan 56 kayıt `reports/degerlendirme-faz5-sakarya-poi.md` satır 42 ile tutarlı. Kırpma yeni siyasi veri eklemiyor.

## 5. Testler ve taramalar
- Bu görevin testleri: `test_poi_kirp`, `test_h3_alan`, `test_poi_kapsam`, `test_sehir_kirpik_yol`, `test_sehir`, `test_sehir_calistiricilar`, `test_h3_indirge`. Sonuç: **78 passed**.
- Tam takım `.venv/Scripts/python.exe -I -m pytest -q`: **1095 passed, 1 warning, 0 failed** (6 dk 20 sn; çıktı `gecici/degerlendirme-sakarya-veri/pytest_tam.txt`). Uyarı, `test_spor_salonu_endeks`'teki bilinen eksik kategori uyarısı. Bu koşuda `test_sorgu.py` ve `test_uygulama_metin.py` (diğer ajan) da geçti. Not: yeni `tests/conftest.py` 6.2d işine ait ve her testte `app.sorgu`'yu içe aktarıyor. Bu görevin konusu değil.
- `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)".
- Git'e girecek yeni dosyalarda H3 kimliği aranarak (`\b89[0-9a-f]{13}\b`) tarandı: eşleşme yok. Bakılanlar: rapor, ilçe CSV, `tools/` ve `tests/` dosyaları, KUNYE. CSV'de yalnızca ilçe kodu, ilçe adı ve sayılar var.
- `git check-ignore`: `data/islenmis/h3_sakarya.parquet`, `data/islenmis/overture/*`, `data/ham/viirs/...sakarya...tif`, `data/ham/worldpop/...sakarya...tif` ve `gecici/` git dışında. **`reports/viirs_sakarya_2025.png` ve `reports/sakarya-veri-kapsam-ilce.csv` git dışı değil.** PNG'nin depoya girmesi İstanbul örneğiyle tutarlı (`reports/viirs_istanbul_2025.png` izleniyor). Ancak rapor PNG'yi "Git dışı veri" altında sayıyor (Düzeltme 2).
- OSM: yeni ve değişen araçlarda ve raporda `osm|openstreetmap|overpass` eşleşmesi yok. Raporda ciro ifadesi yok. Raporda ve KUNYE'de mutlak yerel yol yok. Proje kökünde beklenmedik klasör yok. Proje dışına yazılmadığı yalnızca dolaylı kanıtlanabilir: ajan betikleri (`sha.sh`, `calistir.py`) proje içine yazıyor. Kural 10 gereği proje dışına bakılmadı.

## 6. KUNYE
4 satır eklenmiş: nüfus kırpığı, VIIRS, kırpılmış POI ve `h3_sakarya`. Her satırda kaynak, sürüm, tarih, işlem ve lisans var. VIIRS satırında "lisans koşulları doğrulanmadı, ticari kullanım durumu doğrulanmadı" yazıyor. Sayılar bağımsız hesapla aynı. **Geçti.**

## 7. Kapı 6 kontrol listesi (bu alt işe düşen maddeler)
| Madde | Kanıt | Durum |
|---|---|---|
| `python -m pytest -q` geçiyor | 1095 passed, 0 failed | Geçti |
| Sakarya: POI kapsam eksikliği raporlanmış | Genel tablo, ilçe tablosu ve zincir/BİM tablosu var, sayılar tuttu. İlçe tablosunda sütun etiketi hatalı, BİM cümlesi belirsiz | Kısmen: Düzeltme 1 ve 3 |
| Ciro ve siyasi veri yok | Ciro yok. Siyasi süzgeç 0 kayıt (Bölüm 4) | Geçti |
| `data/firma` uygulamaya girmiyor | Yeni ve değişen araçlarda `firma` eşleşmesi yok | Geçti |
| Yaya sayımı Spearman, şehirler arası aktarım, sade arayüz maddeleri | Bu alt işin kapsamında değil (6.4 ve sonrası, 6.2d) | Uygulanmaz |
| Sıralama iddiası ve sıralama aralığı | Raporda sıralama iddiası yok. İlçe tablosu ölçümdür ve "ölçüm, neden değil" notu var | Geçti |

## 8. Rapor dili ("sıradan okuyucu anlar mı")
- "1.000 kişi başına POI hücre oranının ortancası": tanım doğru ve rapordaki tanımla tutarlı. Hemen ardından "nüfuslu hücrelerin en az yarısında hiç POI kaydı yok" cümlesi var. Bu sade ve doğru (gerçek pay %84,6). Yeterli.
- "Şehir toplamı yakın; bu tek başına kapsamın eşit olduğunu göstermez": doğru. Neden uydurulmamış.
- Eşik 0'daki %84,6 / %39,6 karşılaştırmasını çok küçük nüfuslu hücreler sürüklüyor: Sakarya'da 22.752 nüfuslu hücrenin yalnızca 3.140'ında nüfus 50'den fazla. Eşik 50'de POI kaydı olmayan pay Sakarya'da %32,2 (1.012/3.140), İstanbul'da %9,0. Raporda bu satır yok. Eklenmesi önerilir, zorunlu değil.
- "Zinciri bilinmeyen market oranı ve BİM kayıt sayısı ... eksik görünüyor" cümlesi belirsiz. Eksik görünen şey oran değil, zincir bilgisi. BİM 2'ye 75 karşılaştırması da nüfusa oranlanmamış ham sayı (Düzeltme 3).

## Düzeltilecekler (RED gerekçesi; yalnızca `reports/sakarya-veri.md` metni, yeniden hesap gerekmez)
1. **İlçe tablosu sütun etiketi:** "POI" ve "Market" sütunları yalnızca nüfuslu hücrelerdeki toplamı gösteriyor (CSV `sayi_toplam`; sütun toplamı 28.913 ve 928). Bunu tablo başlığında ya da altındaki notta açıkça yazın (ör. "POI (nüfuslu hücrelerde)"). Nüfussuz hücrelerdeki 110 POI ve 1 marketin bu sütunlara girmediğini de belirtin. Ya da sütunları ilçenin tüm hücrelerindeki toplamla değiştirip oran sütunlarının yalnızca nüfuslu hücrelerden hesaplandığını yazın. Şu anki not ("Nüfus ve sayılar poligon içi merkezli hücrelerdendir") eksik ve okuru 29.023 ile çelişkiye düşürüyor.
2. **Git durumu:** `reports/viirs_sakarya_2025.png` "Git dışı veri" listesinden çıkarılsın ve "Depoya girecek" listesine eklensin. Dosya `.gitignore` kapsamında değil (`git check-ignore` boş). İstanbul PNG'leri de izleniyor.
3. **Zincir ve BİM cümlesi:** "Bilinmeyenler ve riskler" bölümündeki ve "Nasıl okunur" maddesindeki cümle düzeltilsin. Örnek: "Sakarya'daki market kayıtlarında zincir bilgisi İstanbul'a göre daha sık eksik (%48,7'ye %37,7), BİM kaydı çok az (2'ye 75). Kapsam eksik görünüyor, nedeni bilinmiyor." BİM ham sayısının iki şehrin nüfus farkını hesaba katmadığı bir yan cümleyle belirtilsin (nüfusa oranlı sayıyı yazmak isteğe bağlıdır; yazılacaksa `tools/` ile hesaplansın).

İsteğe bağlı (engelleyici değil): nüfus ve VIIRS boyutlarını aynı sırayla yazın (genişlik x yükseklik). Eşik 50 için "POI kaydı olmayan nüfuslu hücre payı" satırını ekleyin. `kirpik_poi_mi`'nin sessiz geri düşüşünü 6.4 görevine not edin.

## Bu denetimde yazılan geçici dosyalar (git dışı, `gecici/degerlendirme-sakarya-veri/`)
`dogrula.py`, `dogrula_cikti.json`, `dogrula_hata.txt`, `dogrula2.py`, `dogrula2_cikti.json`, `dogrula2_hata.txt`, `calistir.py`, `sha_simdi.txt`, `h3_istanbul_simdi.parquet`, `h3_sakarya_simdi.parquet`, `h3_ist_ozet.txt`, `h3_sak_ozet.txt`, `pytest_tam.txt`. Başka dosya düzeltilmedi ya da değiştirilmedi.

## Kullanıcıya bakılacaklar
1. `reports/viirs_sakarya_2025.png`: gece ışığı önizlemesi Sakarya'yı tanıdığınız haliyle örtüşüyor mu (Adapazarı ve Serdivan merkezi, Sapanca, kıyı şeridi)?
2. Sakarya nüfus toplamı 1.107.711 (WorldPop, BM'ye göre düzeltilmemiş). Bildiğiniz il nüfusuyla kabaca uyumlu mu?
3. İlçe tablosunda Sapanca'nın POI oranı belirgin yüksek (62,5 / 1.000 kişi). Yerel bilgiyle bu makul mü, yoksa veri tuhaflığı mı?

---

# Tur 2 (2026-12-22, düzeltme turu sonrası)

**Tur 2 kararı: KABUL.** Tur 1'deki üç RED maddesi kapandı. İki isteğe bağlı öneri doğru uygulandı. Yeni sayılar bağımsız hesapla tuttu. İstanbul değişmedi.

## T2.1 Tur 1 RED maddeleri
| Madde | Kanıt | Durum |
|---|---|---|
| 1. İlçe tablosu sütun etiketi | `reports/sakarya-veri.md` ilçe tablosunda artık ayrı sütunlar var: "POI (ilçenin tüm hücreleri)", "POI (yalnızca nüfuslu hücreler)", "Market (tüm hücreler)" ve "Market (yalnızca nüfuslu hücreler)". Toplam satırı 29.023 / 28.913 ve 929 / 928. Altında sütun tanımları ve 110 POI / 1 market farkı yazılı. 16 ilçenin "tüm hücreler" değerleri Tur 1'deki bağımsız hesabımla (`dogrula2_cikti.json`) birebir aynı: Söğütlü 210, Adapazarı 8.089, Hendek market 70 vb. CSV'de `tum_hucre_sayi_toplami` toplamı 29.023 (POI) ve 929 (market); her satırda `tum = nufuslu + nufussuz` | Kapandı |
| 2. PNG git durumu | PNG "Depoya girecek" listesinde ve ".gitignore kapsamında değil, İstanbul önizlemeleri gibi izlenir" notu var. "Git dışı veri" listesinde artık yok | Kapandı |
| 3. Zincir ve BİM cümlesi | "Nasıl okunur" ve "Bilinmeyenler" bölümlerinde artık şu yazıyor: "zincir bilgisi daha sık eksik (%48,7; İstanbul %37,7)", "BİM ... 2 kayıt, İstanbul'da 75; nüfusa oranlanmamış ham sayılardır", "Nedeni bilinmiyor". Sayılar Tur 1 hesabıyla aynı (453/931 = 0,487; 3.620/9.615 = 0,376) | Kapandı |

## T2.2 İsteğe bağlı öneriler
- **Boyut sırası:** rapor ve KUNYE'de "1.222 x 1.070 piksel (genişlik x yükseklik)" ve "246 x 215 (genişlik x yükseklik)". Rasterio ile ölçtüğüm değerlerle aynı (1222/1070, 246/215). Doğru.
- **Eşik 50'de POI kaydı olmayan pay:** genel tabloda yeni satır var: Sakarya %32,2 (3.140 hücrenin 1.012'si), İstanbul %9,0 (10.195 hücre). Bağımsız hesap: Sakarya 1.012/3.140 = 0,3223, İstanbul 0,0898. Araç çıktısı (`gecici/sakarya-veri/kapsam_nihai2/kapsam_sakarya_istanbul.json`, `kayitsiz_nufuslu_hucre_payi`) da aynı. Doğru.
- **`kirpik_poi_mi`:** yapılandırma dosyası yoksa ya da JSON bozuksa `SehirHatasi` veriyor. Geçersiz `alan_turu` için de `SehirHatasi`, yapılandırmada olmayan şehir için `False` (eski ham yol). Yeni iki test bu üç durumu sınıyor (`tests/test_sehir_kirpik_yol.py`).

## T2.3 Alan adı değişikliği (`sayi_toplam` kaldırıldı)
- `grep` (`*.py`, `*.md`, `*.csv`; `gecici/` ve `.venv/` hariç): `sayi_toplam` yalnızca bu değerlendirme raporunun Tur 1 bölümünde (tarihsel atıf) geçiyor. Hiçbir araç, test ya da başka rapor bu alanı okumuyor.
- `poi_kapsam`, `kapsam_sakarya_istanbul` ve `sakarya-veri-kapsam-ilce` adlarını kullanan dosyalar yalnızca `tools/poi_kapsam.py`, `tests/test_poi_kapsam.py`, `reports/sakarya-veri.md` ve bu rapor. Başka tüketici yok, kırılma yok.
- Yeni CSV (216 veri satırı, 19 sütun) ile Tur 1'deki CSV (`kapsam_nihai`) karşılaştırıldı. `sayi_toplam` → `nufuslu_hucre_sayi_toplami` eşlemesiyle ortak sütunlar `assert_frame_equal(check_exact=True)` ile aynı. Yani yalnızca sütun eklendi ve ad değişti, eski değerler değişmedi. `reports/sakarya-veri-kapsam-ilce.csv`, `gecici/sakarya-veri/kapsam_nihai2/` çıktısıyla `cmp` ile aynı.

## T2.4 İstanbul yolu ve değişmezlik
- Canlı çağrı:
  - İstanbul `places_parquet`, `marketler_parquet` ve `places_ham_parquet` → `data/ham/overture/..._istanbul_bbox_2026-11-18.parquet` (eski yol).
  - Sakarya → `data/islenmis/overture/..._sakarya_2026-11-18.parquet`.
- İstanbul H3 tablosu şimdiki kodla yeniden üretildi (`gecici/degerlendirme-sakarya-veri/h3_istanbul_tur2.parquet`). SHA-256 `74c6f2da…53b22fc`, `data/islenmis/h3_istanbul.parquet` ile aynı. Sakarya da yeniden üretildi (`h3_sakarya_tur2.parquet`): `854baff7…a1208`, nihai dosyayla aynı.
- İstanbul SHA-256 listesi yeniden alındı (`gecici/degerlendirme-sakarya-veri/sha_simdi_tur2.txt`, 76 dosya). `gecici/sakarya-veri/sha_once.txt` ile `diff` farkı yok.

## T2.5 Testler ve taramalar
- Bu görevin testleri (7 dosya): **81 passed**.
- `tools/ad_taramasi.py`: **AD TARAMASI: TEMİZ (bulgu yok)**.
- Tam takım (`gecici/degerlendirme-sakarya-veri/pytest_tam_tur2.txt`): **1080 passed, 18 failed**. Başarısızların **hepsi** `tests/test_sorgu.py` (13) ve `tests/test_uygulama_metin.py` (5) içinde. Hata satırları ekran metni karşılaştırmaları (sade not, sıra cümleleri, kalite açıklaması); hiçbiri `tools/sehir.py`, `poi_kapsam`, `h3_indirge` ya da POI yollarına değinmiyor (`grep` eşleşmesi 0). `app/sorgu.py` ve `app/uygulama.py` 10:42'de, bu iki test dosyası 10:48'de koşu sürerken değişti: model-ajani'nin eşzamanlı 6.2d işi. Hemen ardından yalnızca bu iki dosya yeniden koşturuldu: **142 passed, 1 failed** (`test_uydurma_kokte_kart_alanlari_kapsam_cumlesi_ve_tum_kartlar`); iş hâlâ sürüyor. **Bu denetimin konusu değil.** 6.2d'nin denetiminde tam takım yeniden koşturulmalı. Ajanın "1.098 geçti" beyanı, toplam test sayısı (1.098) ile tutarlı; bu koşuda yalnızca app/ testleri başarısız.
- Git'e girecek değişen dosyalarda (rapor, CSV, `sehir.py`, `poi_kapsam.py`, iki test) H3 kimliği eşleşmesi 0. Raporda mutlak yerel yol yok.

## T2.6 Engelleyici olmayan notlar (commit öncesi yönetici isterse düzeltilir)
1. `reports/sakarya-veri.md` "Durum" ve "Ne yapıldı 6" bölümlerinde "kapsam karşılaştırması ... deneme tablosundan üretilenle bayt bayt aynı" cümlesi Tur 1 koşusuna ait. Şimdiki CSV'de yeni sütunlar olduğu için o dosyalarla bayt bayt aynı değil; ortak sütunların değerleri aynı (T2.3). Cümleye "(ilk tur; düzeltme turunda sütun eklendi, değerler aynı)" eklenebilir.
2. Raporun 3. satırı hâlâ "Değerlendirici denetimi henüz yapılmadı" diyor. Geçici dosya listesinde `kapsam_nihai2/` yok.

## Tur 2 bu denetimde yazılan geçici dosyalar (`gecici/degerlendirme-sakarya-veri/`, git dışı)
`sha_simdi_tur2.txt`, `h3_istanbul_tur2.parquet`, `h3_sakarya_tur2.parquet`, `pytest_tam_tur2.txt`, `tur2_ek.md` (bu bölümün taslağı).

## Kullanıcıya bakılacaklar (Tur 2; Tur 1 listesi geçerli)
1. `reports/viirs_sakarya_2025.png`: gece ışığı önizlemesi Sakarya'yı tanıdığınız haliyle örtüşüyor mu?
2. Sakarya nüfus toplamı 1.107.711 (WorldPop, düzeltilmemiş). Bildiğiniz il nüfusuyla kabaca uyumlu mu?
3. Sapanca'nın POI oranı (1.000 kişi başına 62,5) yerel bilgiyle makul mü?
