Karar: KABUL

# Değerlendirme: faz1-h3-tablo (H3 res-9 birleşik tablo, gerçek veri), tur 1/2

Denetlenen: tasks/faz1-h3-tablo.md (sonundaki Güncelleme dahil), reports/veri-h3-ozet.md, data/islenmis/h3_istanbul.parquet (1557835 B, 14:34:34), data/KUNYE.md (2475 B, 14:35:07).
Girdiler ve değiştirilme zamanları:
- tur_pop_2025_100m_istanbul_bbox.tif (13:35)
- places_istanbul_bbox_2026-11-18.parquet (14:28:21)
- marketler_istanbul_bbox_2026-11-18.parquet (14:29:05)
- viirs_2025_istanbul_bbox.tif (14:25:49)

Tablo, girdilerin hepsinden sonra üretilmiş.
Kapı: Bu bir karar kapısı değil. Kapı 1'i besleyen maddeler aşağıda kanıtlarıyla işaretlendi; kapıyı kullanıcı geçirir.

Kısa gerekçe: Aracı çağırmadan, ham girdilerden bağımsız olarak yeniden hesap yaptım. Nüfus (hücre bazında ve toplamda), POI ve market sayıları, zincir/format kırılımları, ışık değerleri, hücre evreni, boş hücre oranı ve sütun özet tablosunun tamamı raporla birebir eşleşti. Rapordaki 1,08'lik farkın nedenini belirledim: float32 ile biriktirmeden gelen bir yuvarlama farkı, tablo hatası değil. Rapor Kapı 1 için gereken bilgileri içeriyor ve yorum yapmıyor.

## 1. Tablo yapısı
Doğrulama betiği: scratchpad/tablo_dogrula.py (python -I, pandas + rasterio + h3 + geopandas; aracı import etmiyor).
- 40132 satır, 25 sütun. h3 sütununun hepsi geçerli kimlik (`is_valid_cell`), hepsi res 9, hepsi benzersiz. Tiplerin dağılımı: int64 20, float64 4, str 1. Hiçbir sütunda NaN yok.
- Sütunlar: h3, nufus, poi_toplam, market_toplam, 15 market_zincir_* (a101, bilinmiyor, bim, bizim_toptan, carrefoursa, ekomini, file, hakmar, happy_center, kim_market, macrocenter, metro, migros, onur_market, sok), 3 market_format_* (indirim, mahalle_market, supermarket), isik, lat, lng. Zorunlu sütunlardan eksik yok. Fazla olarak yalnızca lat ve lng var; görev bunlara izin veriyor ve rapor bunu belirtmiş.
- Hücre evreni, "bbox içindeki res-9 hücreler (40039) ∪ nüfus pikseli düşen hücreler ∪ POI düşen hücreler ∪ market düşen hücreler" kümesine tam eşit: 40132 hücre.

## 2. Nüfus: bağımsız yeniden hesap ve 1,08'lik farkın nedeni
- Raster: float32, 600x1200, nodata -99999.0. Geçerli piksel sayısı 262345; negatif değerli geçerli piksel 0.
- Her pikselin merkezini kendim hesapladım (affine + 0.5), h3.latlng_to_cell ile hücreye atadım ve float64 ile topladım:

| Ölçüm | Değer |
|---|---|
| Bağımsız hücre toplamı (math.fsum) | 16423820.922176229 |
| Tablo nufus toplamı | 16423820.922176229 (fark 0.0) |
| Hücre bazında (19437 nüfuslu hücrenin hepsi) en büyük mutlak fark | 0.0 |
| 20 rastgele hücre (seed 20261128) en büyük mutlak fark | 0.0 |
| Bende nüfusu olmayıp tabloda nufus>0 olan hücre | 0 |

- **1,08'lik farkın nedeni (rapor "doğrulanmadı" diyor; ben doğruladım):** Aynı geçerli pikselleri farklı yollarla topladım:
  - float64 toplam: 16423820.922176229
  - `np.ma.masked_equal(...).sum()` (float32 biriktirme): 16423822.0
  - `np.ma` ile `sum(dtype=float64)`: 16423820.92217623
  - düz float32 `np.sum` (ikili toplama): 16423820.0

  Yani 16423822.0 değeri, maskeli float32 dizinin float32 biriktiriciyle toplanmasından gelen yuvarlama hatası. Doğru kaynak toplamı 16423820.92; görev Güncellemesindeki değerlendirici değeriyle aynı.
- **%2 ölçütü:** Tablo ile kaynak arasındaki fark float64'te 0, float32 sonucuna göre bile 1.08 / 16423820.92, yani %0.0000066. Ölçüt rahatça sağlanıyor. Rapordaki "göreli yaklaşık %0.00001" ifadesi doğru mertebede.

## 3. POI ve market: bağımsız sayım
- places: 432226 satır, geometrilerin hepsi Point. Tablodaki poi_toplam toplamı 432226. Tüm hücrelerde eşleşiyor; 20 rastgele hücrede de eşleşiyor.
- marketler: 9615 satır, hepsi Point. Tablodaki market_toplam toplamı 9615. Tüm hücrelerde ve 20 rastgele hücrede eşleşiyor.
- Zincir ve format sütunlarının satır toplamı her satırda market_toplam'a eşit.
- Zincir toplamları raporla birebir aynı: a101 2395, bilinmiyor 3620, bim 75, bizim_toptan 17, carrefoursa 332, ekomini 183, file 47, hakmar 27, happy_center 97, kim_market 11, macrocenter 80, metro 17, migros 612, onur_market 62, sok 2040.
- Format toplamları raporla birebir aynı: indirim 128, mahalle_market 9223, supermarket 264.
- nokta_turu dağılımı: magaza 9560, toptan 55 (raporla aynı). Toptan noktaların zincir dağılımı (yalnızca sayı): bilinmiyor 27, Bizim Toptan 15, Metro 10, Migros 2, Hakmar 1.
- Zincir "bilinmiyor" oranı: 3620 / 9615 = 0.376495.

## 4. Işık: bağımsız örnekleme
- VIIRS GeoTIFF: 121x241, EPSG:4326, piksel 0.0041666667 derece. Sınırlar: batı 28.497918, güney 40.797916, doğu 29.502085, kuzey 41.302083. nodata tanımsız; NaN piksel 0. Değer aralığı 0.39885-289.12421.
- Hücre merkezlerinin aralığı: enlem 40.798505-41.301268, boylam 28.498432-29.501671. Bu aralığın tamamı raster sınırlarının içinde, yani raster bbox'ı kenar halkasıyla birlikte tamamen kapsıyor. Rasterda nodata ve NaN olmadığı için NaN 0 sonucu evren tanımıyla tutarlı.
- Kendi okuduğum değerler: Her hücrenin merkezini h3.cell_to_latlng ile aldım, satır ve sütunu `floor` ile kendim hesaplayıp piksel değerini okudum. 20 rastgele hücrede en büyük mutlak fark 0. 40132 hücrenin tamamında da 0.
- Tablodaki isik min / ortalama / maks (0.398846 / 19.146638 / 289.124207) JSON özetiyle ve raporla aynı.
- VIIRS yılı ve koleksiyonu (2025, NOAA/VIIRS/DNB/ANNUAL_V22): GeoTIFF etiketlerinde bu bilgi yok. Kaynağı data/KUNYE.md'deki VIIRS satırı ve KABUL almış faz1-viirs-istanbul raporu. Ben bağımsız doğrulayamadım; dosyanın kendisi bunu taşımıyor.

## 5. Boş hücre oranı ve sütun özeti
- Boş hücre (nufus = 0 VE poi_toplam = 0): 20411 hücre, oran 0.508597. Rapordaki değerle aynı.
- 24 sütunun her biri için sıfır oranını, min, ortalama ve maksı kendim hesapladım (scratchpad/tablo_ozet.csv). Rapor tablosundaki 24 satırın hepsi, yazılan basamak hassasiyetinde eşit. Örnekler:
  - nufus: 0.516471 / 0 / 409.245 / 8834.76
  - poi_toplam: 0.698146 / 0 / 10.7701 / 3295
  - market_toplam: 0.894224 / 0 / 0.239584 / 23
  - isik: 0 / 0.398846 / 19.1466 / 289.124
  - lat: 40.7985-41.3013; lng: 28.4984-29.5017

## 6. Rapor içeriği (Kapı 1 için gerekenler)

| Gereken | Raporda | Sonuç |
|---|---|---|
| Hücre sayısı | 40132 (Çıktı ve Doğrulama bölümleri) | var |
| Boş hücre oranı ve sütun başına sıfır oranı | 20411 hücre, 0.508597; ayrıca sütun tablosu | var |
| Sütun başına min / ortalama / maks | 24 satırlık tablo | var |
| Nüfus karşılaştırması | JSON: kaynak = tablo 16423820.922, fark 0.0 %; ayrıca 1.08 notu | var. Nedeni artık belli (bkz. 2) |
| Toptanın market_toplam'a dahil olduğu | "market_toplam 55 toptan noktayı da içerir (magaza 9560, toptan 55)", ayrıca Bilinmeyenler'de | var |
| Işığın yılı, koleksiyonu ve yöntemi | 2025, ANNUAL_V22; 15 arc-sn ızgarada hücre merkezi örneklemesi | var |
| Işık NaN sayısı ve oranı | 0, 0.0 | var |
| Siyasi süzgeç notu | "Siyasi kategoriler ve parti teşkilatı adları ... önceden çıkarılmıştır" | var |
| Komut ve JSON çıktısı | Komut ve JSON özeti olduğu gibi verilmiş | var |
| Yorum yok | "yoğun/yüksek/düşük/fazla/az" gibi değerlendirme sözcükleri için grep yaptım, 0 eşleşme. Bilinmeyenler'deki "bbox deniz alanını da içerir" ifadesi bir ölçüm tanımı, yorum değil | tamam |
| Rapor biçimi | Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler | tamam |

Siyasi süzgecin mevcut durumu (yalnızca toplu sayılar; ham satır yazılmadı):
- places'te basic_category veya taxonomy alanında "politic" geçen kayıt sayısı 0.
- Ad içinde tam kelime "partisi" geçen kayıt 33. Bunların basic_category dağılımı: social_or_community_service 9, civic_organization 5, printing_service 5, real_estate_service 3, kategorisiz 2, event_or_party_service 2, professional_service 2, diğer 5.
- Bu 33 kaydın 4'ünde "temsilciligi", 2'sinde "secim" de geçiyor.
- Bunlar, kabul edilmiş süzgeç kuralının ("partisi" VE teşkilat ifadesi) tasarım gereği tuttuğu kayıtlar. Tabloda yalnızca poi_toplam sayımına giriyorlar (en fazla 33 / 432226 = %0.008). Tabloda ad ya da kategori sütunu yok ve siyasi bir değişken üretilmiyor. Süzgecin genişletilip genişletilmeyeceği kullanıcı kararı; koordinatörün notu da bu yönde. Bu karar mevcut duruma göre verildi. Sonradan gelen bilgi: kullanıcı süzgece ek ifade eklenmemesine karar verdi (seçenek b), dolayısıyla mevcut durum nihaidir.

## 7. data/KUNYE.md
- Yeni bölüm eklenmiş: "Faz 1 türetilmiş tablo satırı (veri-ajani, 2026-11-28)". İçeriği: kaynaklar (WorldPop R2025A v1 2025; Overture places 2026-11-18.0, siyasi kategoriler çıkarılmış; market alt kümesi; VIIRS ANNUAL_V22 2025), araç (tools/h3_indirge.py), üretim tarihi 2026-11-28, H3 res 9, 40132 hücre, bbox ve lisans birleşimi notu. Görevin istediği alanların hepsi var.
- Diğer satırlar değişmemiş. Dosyanın bu bölümden önceki ilk 1830 baytının sha256 değeri 1b28cd75db562475... ile başlıyor. Bu, faz1-viirs-istanbul denetiminde (reports/degerlendirme-faz1-viirs-istanbul.md satır 48) kaydedilen 1830 bayt / 1b28cd75db562475 değeriyle aynı. Yani WorldPop, Overture ve VIIRS satırları bayt düzeyinde aynı kalmış.

## 8. pytest ve sınırlar
- `python -m pytest -q` sonucu: `47 passed in 2.56s`. Denetime devam edilirken 2026-11-29'da yeniden çalıştırıldı: yine 47 passed. O tarihte tablo, girdiler, KUNYE ve rapor dosyalarının zaman damgaları değişmemişti. Diğer görevlerin testleri eklendiği için sayı artmış; başarısız test yok.
- tools/h3_indirge.py (7316 B, 13:53:23) ve tests/test_h3_indirge.py değişmemiş. Rapordaki komut aracın kendisi; veri-ajani işleme betiği yazmamış.
- data/firma/ boş (0 girdi, mtime 2026-11-26); dokunulmamış. Ben data/ altına hiçbir şey yazmadım; doğrulama dosyaları yalnızca scratchpad'de.
- Raporda ve tabloda ciro tahmini, sıralama iddiası ya da siyasi değişken yok.

## Engelleyici olmayan notlar
1. Görevin başarı ölçütü "tüm sayılar betik çıktısından (komut + çıktı rapora)" diyor. Rapordaki Doğrulama bölümü ve sütun özeti tablosu "python -I, pandas + rasterio" ile üretilmiş, ama bu komutlar rapora konmamış. Sayıların hepsini bağımsız olarak yeniden ürettiğim için doğruluk sorunu yok. Bir sonraki üretimde (örneğin süzgeç genişletilirse) kontrol komutu da rapora eklenmeli.
2. Rapordaki 1,08 notu "doğrulanmadı" diyor. Nedeni artık belli: float32 biriktirme (Bölüm 2). Kapı 1 madde 5 için geçerli kaynak toplamı 16423820.92.
3. Kapı 1 madde 3 "bilinmiyor oranı raporlanmış" istiyor. Raporda yalnızca sayı var (3620); oran (0.3765) açıkça yazılmamış. Değer bu raporda verildi.

## Kullanıcıya bakılacaklar
1. Siyasi ad süzgeci: Kullanıcı ek ifade eklenmemesine karar verdi (seçenek b) ve tablo yeniden üretilmeyecek. Bu nedenle adı tam kelime "partisi" içeren 33 kayıt (4'ünde "temsilciliği", 2'sinde "seçim" de geçiyor) poi_toplam içinde kalıyor; etkisi en fazla %0.008. Faz 4 taslağında bu kalan kayıtların sınırlılık olarak yazılıp yazılmayacağına siz karar verin.
2. Market kümesinin %37.6'sında zincir etiketi "bilinmiyor" (3620 / 9615). 55 toptan nokta da market_toplam'a dahil (Bizim Toptan, Metro vb.). Arz boşluğu skorunda bu ikisinin nasıl ele alınacağına siz karar verin.
3. Hücrelerin yarısı (0.5086) boş; bbox'ın deniz alanını da kapsadığını unutmayın. Faz 2 skorlamasında bu hücrelerin sıralamaya dahil edilip edilmeyeceğini gözden geçirin.
