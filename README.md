# İstanbul market lokasyon optimizasyonu

İstanbul'da yeni bir market açmak için H3 hücresi düzeyinde **göreli fırsat sıralaması** üreten bir analiz projesi. Teslimat bir yazılım ürünü değil, danışmanlık raporudur.

*English summary: a relative site-ranking analysis for new grocery stores in Istanbul at H3 resolution 9, built from open population (WorldPop), places (Overture Maps) and night-light (VIIRS) data. No revenue forecasts; outputs are relative ranks with uncertainty ranges.*

## Ne yapar, ne yapmaz
- **Yapar:** nüfus, gece ışığı ve mekân verisini H3 res-9 hücrelerine indirger; yürüme erişimi (kuş uçuşu 5 / 10 dk) ve aynı formattaki rakiplere göre Huff modeliyle beklenen çekimi hesaplar; üç market formatı (indirim, süpermarket, mahalle market) için ayrı fırsat skoru ve ağırlıklar rastgele oynatılarak sıra aralığı üretir.
- **Yapmaz:** ciro veya satış tahmini; denetimli makine öğrenmesi; siyasi görüş verisi (kapalı — hiçbir aşamada toplanmaz, kullanılmaz).
- **Sınırlılıklar (özet):** ağırlıklar ve Huff mesafe üssü (alfa) kalibre edilmedi; ağırlıklar uzman görüşü değildir; yürüme mesafesi kuş uçuşudur (Boğaz, köprü, otoyol engelleri yok); zincir etiketlerinin bir kısmı bilinmiyor; kapalı mağazalar ayırt edilemiyor. Ayrıntılar ilgili raporların "Bilinmeyenler" bölümlerinde.

## Durum
| Faz | Konu | Durum |
|---|---|---|
| 1 | Veri | Tamamlandı — Kapı 1 onaylandı (2026-11-29) |
| 2 | Skorlama | Tamamlandı — Kapı 2 onaylandı (2026-11-29) |
| 3 | Vekil doğrulama | Tamamlandı — Kapı 3 onaylandı (2026-11-30) |
| 4 | Rapor ve teslim | Tamamlandı — Kapı 4 onaylandı (2026-11-30); uzman değerlendirmesi proje sonunda |
| 5 | Model | Tamamlandı — Kapı 5 sınırlı kapsamla geçti (2026-12-19, karar 52): açıklanabilir ön eleme ve sıralama aracı |
| 6 | Uygulama ve Sakarya | Tamamlandı — Kapı 6 geçti (2026-12-26, karar 66); sınırlar karar 66'da |

Kapı kontrol listeleri: [tasks/kapi-kontrol-listesi.md](tasks/kapi-kontrol-listesi.md).

## YZ uzman paneli (yapay zekâ çıktısı)
`reports/uzman-yz-*.md` dosyaları **yapay zekâ (Claude) tarafından üretilmiştir**: kör uzman paketi (mahalle market) üç rolle (perakende gayrimenkul danışmanı, market zinciri saha müdürü, şehir plancısı) bir YZ alt ajanına doldurtulmuş, uyum hesabı ve denetimi de YZ ajanlarınca yapılmıştır ([reports/uzman-yz-uyum.md](reports/uzman-yz-uyum.md)). Bu bir **insan uzman doğrulaması değildir** ve onun yerine geçmez; insan uzman değerlendirmesi ayrıca beklenmektedir. Sonuç: üç YZ sıralaması ile sistem sırası arasında anlamlı uyum yok (küçük n); paket haritalarındaki yürüme nüfusu gölgesi kısmi bir ipucu olarak sınırlılıklarda yazılıdır.

## Klasörler
| Klasör | İçerik |
|---|---|
| `tools/` | veri indirme, H3 indirgeme, mesafe/izokron, Huff, skor ve harita araçları |
| `tests/` | birim testleri (`python -m pytest -q`) |
| `tasks/` | her görevin tanımı (amaç, girdi/çıktı, başarı ölçütü) ve kullanıcı kararları |
| `reports/` | ajan raporları, bağımsız değerlendirmeler (`degerlendirme-*.md`), haritalar |
| `features/` | Faz 2-4 skor özellikleri (izokron nüfusu, Huff, özellik tablosu, fırsat skoru); yeni `features/*.parquet` dosyaları (Faz 5 şehirli kopyalar dahil) depoya eklenmez; eski dosyalar izlenmeye devam eder |
| `models/` | ağırlıklar, format başına skor ve sıra aralıkları, duyarlılık |
| `data/KUNYE.md` | veri künyesi (kaynak, sürüm, tarih, çözünürlük, lisans) |

`data/ham/` (ham indirmeler), `data/islenmis/` (H3 res-9 birleşik tablo ve ilçe eşlemesi gibi türetilmiş tablolar; 2026-12-08 itibarıyla) ve `data/firma/` (varsa müşteri verisi) depoya **eklenmez**. Bu dosyalar `tools/` araçlarıyla yeniden üretilir.

## Çalıştırma
Python 3 ve başlıca paketler: numpy, pandas, pyarrow, geopandas, shapely, rasterio, h3, scikit-learn, matplotlib, requests, overturemaps, earthengine-api, pytest. (Sürüm sabitlenmiş bir bağımlılık dosyası henüz yok.)

```
python -m pytest -q
```

Ham veriyi yeniden indirmek için `tools/nufus_cek.py`, `tools/poi_cek.py` ve `tools/viirs_cek.py` (Earth Engine hesabı ve `EE_PROJECT` ortam değişkeni gerekir) kullanılır; kullanım örnekleri ilgili raporlarda.

## Veri kaynakları ve lisanslar
WorldPop (CC BY 4.0), Overture Maps Places (CDLA Permissive 2.0 / Apache 2.0 / CC0 1.0, kaynağa göre) ve VIIRS Nighttime Lights (Earth Observation Group). Tam atıflar ve yapılan değişiklikler: [ATTRIBUTION.md](ATTRIBUTION.md), [NOTICE-Foursquare.txt](NOTICE-Foursquare.txt), [licenses/Apache-2.0.txt](licenses/Apache-2.0.txt).

## Kod lisansı
Henüz belirlenmedi.
