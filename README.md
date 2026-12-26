# Lokasyon karşılaştırma aracı: İstanbul ve Sakarya

İstanbul ya da Sakarya'da yeni bir işletme açmak isteyenler için bölgeleri birbirine göre sıralayan, yerel çalışan bir uygulama ve arkasındaki analiz. Sonuçlar kaba bir ön elemedir; kesin öneri, ciro tahmini ya da gerçek yaya sayısı değildir.

*English summary: a local Streamlit app and the analysis behind it, ranking areas (H3 resolution 8) in Istanbul and Sakarya for five business types: grocery, café/restaurant, office, software office and gym. Built from open population (WorldPop), places (Overture Maps) and night-light (VIIRS) data. Outputs are relative ranks with ranges for a rough first screening; no revenue or footfall forecasts. For Sakarya, grocery and gym results are withheld because top-ranked areas look industrial on satellite images. The prepared data layers are not in this repository, so the app shows no results from a fresh clone.*

## Uygulama
Üç soru sorar: ne açmak istiyorsunuz, nerede, çevrede ne kadar rakip olabilir (yalnızca market ve spor salonunda). Ardından en iyi sıralanan bölgeleri haritada ve kartlarda gösterir.

- **Her bölge için:** sırası ve ağırlıklar değişince oynadığı aralık, kısa gerekçe, verinin eksik olup olmadığı, uydu görünümüne bağlantı.
- **Her iş türü için:** "sonuçların sağlamlığı" etiketi (Zayıf, Sınırlı, Henüz sınanmadı).
- **İndirme:** özet CSV, ayrıntılı CSV (Türkçe Excel biçimi) ve Google Earth için KML.
- **Gizlilik:** arama kaydı yalnızca kendi bilgisayarınızda tutulur ve kapatılabilir. Harita zemini (OpenStreetMap) ve harita kitaplıkları internetten yüklenir; uydu bağlantısına tıklanırsa bölgenin koordinatı Google Haritalar'da açılır.

| İş türü | İstanbul (2.600 bölge) | Sakarya (3.281 bölge) |
|---|---|---|
| Market | Zayıf | Gösterilmiyor |
| Kafe/Restoran | Sınırlı | Henüz sınanmadı |
| Ofis | Sınırlı | Henüz sınanmadı |
| Yazılım ofisi | Sınırlı | Henüz sınanmadı |
| Spor salonu | Zayıf | Gösterilmiyor |

Sakarya'da market ve spor salonu gösterilmiyor, çünkü listenin başındaki bölgeler uydu görüntüsünde sanayi alanı gibi görünüyor ([karar 64 ve 65](tasks/kararlar-faz5.md)). Örnek ekran metinleri: [reports/uygulama-ornekleri.md](reports/uygulama-ornekleri.md).

## Nasıl çalışır
1. Nüfus, mekân ve gece ışığı verisi yaklaşık 0,1 km²'lik H3 hücrelerine (çözünürlük 9) indirgenir.
2. Her iş türü için yürüme mesafesindeki nüfus, gece ışığı ve iş türüne göre seçilen mekân sayıları ağırlıklarla toplanır; çevredeki rakip sayısı yalnızca market ve spor salonunda hesaba katılır.
3. Hücreler yaklaşık 0,8 km²'lik bölgelerde (çözünürlük 8) birleştirilip sıralanır.
4. Ağırlıklar 1.000 kez rastgele oynatılır; sıranın oynadığı aralık buradan gelir.

## Bilinen sınırlar
- **İstanbul'un tamamı kapsanmaz:** Silivri yoktur; Çatalca'nın yaklaşık %12'si, Şile'nin %29'u kapsanır.
- **Sınama sonucu zayıf:** İstanbul'da raylı sistem yolcu sayılarıyla yapılan sınamada dört iş türünün hiçbiri önceden konan 0,4 eşiğini geçmedi. Spor salonu bu sınamaya girmedi. Sakarya sahada ya da yolcu verisiyle sınanmadı.
- **Sanayi alanları:** nüfus tahmini fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. İstanbul'da da üst sıralarda sanayi görünen bölgeler var; karar vermeden önce yere uydudan ya da yerinde bakılmalıdır.
- **Sıra aralığı** yalnızca ağırlık belirsizliğini gösterir; veri hatasını ya da eksik kaydı göstermez.
- **Eksik kayıt:** mekân verisinde görünmeyen bir rakip, orada rakip olmadığı anlamına gelmez. Kayıtlar Sakarya'da İstanbul'dan daha eksiktir.
- **Ağırlıklar** varsayımdır, kalibre edilmedi. Yürüme mesafesi kuş uçuşudur; Boğaz, köprü ve otoyol engelleri hesaba katılmaz.
- **Hesaba katılmayanlar:** kira, bütçe, ciro. Siyasi görüş verisi hiçbir aşamada toplanmaz ve kullanılmaz.
- **Yerleşim modeli:** İstanbul marketleri için denenen makine öğrenmesi modeli yalnızca nüfusa göre sıralamadan ayırt edilemedi; uygulamada kullanılmaz ([rapor](reports/model-faz5-yerlesim.md)).

## Durum
| Faz | Konu | Durum |
|---|---|---|
| 1 | Veri | Tamamlandı — Kapı 1 onaylandı (2026-11-29) |
| 2 | Skorlama | Tamamlandı — Kapı 2 onaylandı (2026-11-29) |
| 3 | Vekil doğrulama | Tamamlandı — Kapı 3 onaylandı (2026-11-30) |
| 4 | Rapor ve teslim | Tamamlandı — Kapı 4 onaylandı (2026-11-30); insan uzman değerlendirmesi yapılmadı (karar 67) |
| 5 | Model | Tamamlandı — Kapı 5 sınırlı kapsamla geçti (2026-12-19, karar 52): açıklanabilir ön eleme ve sıralama aracı |
| 6 | Uygulama ve Sakarya | Tamamlandı — Kapı 6 geçti (2026-12-26, karar 66); sınırlar karar 66'da |

Kapı, bir fazın kullanıcı onayıyla kapanmasıdır. İlk dört faz yalnızca İstanbul marketleri içindi ve [danışmanlık raporuyla](reports/rapor-taslak.md) bitti; uygulama Faz 6'da eklendi. Kapı kontrol listeleri: [tasks/kapi-kontrol-listesi.md](tasks/kapi-kontrol-listesi.md).

## YZ uzman paneli (yapay zekâ çıktısı)
`reports/uzman-yz-*.md` dosyaları **yapay zekâ (Claude) tarafından üretilmiştir**: kör uzman paketi (mahalle market) üç rolle (perakende gayrimenkul danışmanı, market zinciri saha müdürü, şehir plancısı) bir YZ alt ajanına doldurtulmuş, uyum hesabı ve denetimi de YZ ajanlarınca yapılmıştır ([reports/uzman-yz-uyum.md](reports/uzman-yz-uyum.md)). Bu bir **insan uzman doğrulaması değildir** ve onun yerine geçmez; insan uzman değerlendirmesi yapılmadı ve kapatıldı ([karar 67](tasks/kararlar-faz5.md)). Sonuç: üç YZ sıralaması ile sistem sırası arasında anlamlı uyum yok (küçük n); paket haritalarındaki yürüme nüfusu gölgesi kısmi bir ipucu olarak sınırlılıklarda yazılıdır.

## Klasörler
| Klasör | İçerik |
|---|---|
| `app/` | uygulama: ekran (`uygulama.py`), sorgu mantığı (`sorgu.py`), harita (`harita.py`) |
| `config/` | şehir kayıtları ve hangi sonucun gösterilmeyeceğini belirleyen kural dosyası |
| `tools/` | veri indirme, H3 indirgeme, mesafe, Huff, endeks, sıralama ve denetim araçları |
| `tests/` | otomatik testler |
| `tasks/` | görev tanımları, kapı kontrol listeleri ve kullanıcı kararları |
| `reports/` | raporlar, bağımsız değerlendirmeler (`degerlendirme-*.md`), haritalar |
| `features/` | Faz 2-4 özellik dosyaları; yeni `features/*.parquet` dosyaları depoya eklenmez |
| `models/` | ağırlıklar, iş türü profilleri, sınama ve duyarlılık sonuçları |
| `data/KUNYE.md` | veri künyesi (kaynak, sürüm, tarih, çözünürlük, lisans) |

Ham veri (`data/ham/`), türetilmiş tablolar (`data/islenmis/`) ve uygulamanın hazır katmanları (`data/uygulama/`) depoda **yoktur**.

## Çalıştırma
Uygulama proje klasöründen açılır:

```
python -m streamlit run app/uygulama.py
```

Hazır katmanlar depoda olmadığı için yalnızca depoyu indiren biri sonuç göremez; uygulama "hazır verileri bulunamadı" der. Katmanlar `tools/` araçlarıyla, ham veriden başlayarak üretilir. Nüfus, mekân ve gece ışığı verisini `tools/nufus_cek.py`, `tools/poi_cek.py` ve `tools/viirs_cek.py` indirir; sonuncusu Earth Engine hesabı ve `EE_PROJECT` ortam değişkeni ister.

Python 3.15 ile geliştirildi; paket sürümleri [requirements.txt](requirements.txt) içindedir. Uygulama Mac'te denendi; son sürüm Windows'ta çalıştırılmadı.

Testler:

```
python -m pytest -q
```

Testlerin tamamı git dışı verilerin de bulunduğu proje klasöründe geçer. Yalnızca depoyu indirince veri isteyen testlerin çoğu atlanır, birkaçı eksik dosya yüzünden kalır.

## Veri kaynakları ve lisanslar
- **Nüfus:** WorldPop (CC BY 4.0)
- **Mekânlar:** Overture Maps Places (CDLA Permissive 2.0, Apache 2.0 ya da CC0 1.0; kaynağa göre)
- **Gece ışığı:** VIIRS Nighttime Lights, Earth Observation Group (lisans koşulları kesinleştirilmedi)
- **İlçe sınırları:** HDX "Türkiye - Subnational Administrative Boundaries" (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA; sürüm v01). Lisansı belirsiz (HDX sayfasında "Other"); ticari olmayan amaçla kullanıldı. Ayrıntı: [data/KUNYE.md](data/KUNYE.md)
- **Raylı sistem yolcu ve istasyon verisi:** İBB Açık Veri Portalı (yalnızca İstanbul)
- **Harita zemini:** © OpenStreetMap contributors (yalnızca görüntü)

Diğer kaynakların tam atıfları, lisans notları ve yapılan değişiklikler: [ATTRIBUTION.md](ATTRIBUTION.md), [NOTICE-Foursquare.txt](NOTICE-Foursquare.txt), [licenses/Apache-2.0.txt](licenses/Apache-2.0.txt).

## Kod lisansı
Henüz belirlenmedi.
