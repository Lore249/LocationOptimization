# Veri kaynakları ve atıflar / Data sources and attribution

Bu depodaki türetilmiş veriler (data/islenmis/, features/, models/, reports/ altındaki tablolar ve haritalar) aşağıdaki kaynaklardan üretilmiştir. Ham indirmeler (data/ham/) depoda YOKTUR. Ayrıntılı künye: [data/KUNYE.md](data/KUNYE.md).

Proje şimdilik ticari olmayan (akademik) amaçla yürütülmektedir.

## 1. Nüfus — WorldPop
- Ürün: WorldPop Global2, sürüm R2025A v1, Türkiye 2025, 100 m, constrained (`tur_pop_2025_CN_100m_R2025A_v1.tif`).
- Lisans: Creative Commons Attribution 4.0 International (CC BY 4.0) — kaynak: WorldPop STAC kataloğu (https://api.stac.worldpop.org/collections/TUR).
- Atıf: WorldPop (www.worldpop.org), University of Southampton. DOI: 10.5258/SOTON/WP00839 (100 m ürün; 2026-12-19 düzeltildi, önceki kayıttaki WP00840 1 km ürünüdür).
- Yapılan değişiklikler: bbox'a kırpma; H3 res-9 hücrelerine ve yarıçap tabanlı toplamlara indirgeme.

## 2. Mekânlar (POI) — Overture Maps Foundation, Places
- Sürüm: 2026-11-18.0 (bbox 28.5 40.8 29.5 41.3).
- Atıf: Overture Maps Foundation, overturemaps.org (veriye erişim tarihi: 2026-11-28).
- Overture'ın Places teması için kaynak bazında atıf satırları (https://docs.overturemaps.org/attribution/):
  - Data from Meta. Available under CDLA Permissive 2.0.
  - Data from Microsoft. Available under CDLA Permissive 2.0.
  - Data from PinMeTo. Available under CDLA Permissive 2.0.
  - Data from Krick. Available under CDLA Permissive 2.0.
  - Data from RenderSEO. Available under CDLA Permissive 2.0.
  - Data from DAC. Available under CDLA Permissive 2.0.
  - Data from BrightQuery. Available under CDLA Permissive 2.0.
  - Data from Birdeye. Available under CDLA Permissive 2.0.
  - Data from Uberall. Available under CDLA Permissive 2.0.
  - Data from OpenTravel Alliance. Available under CDLA Permissive 2.0.
  - Data from Foursquare. Copyright 2024 Foursquare Labs, Inc. All rights reserved. Available under Apache 2.0. Foursquare data was transformed to the Overture schema. Changed: 2026-03-18. — Bkz. [NOTICE-Foursquare.txt](NOTICE-Foursquare.txt) ve [licenses/Apache-2.0.txt](licenses/Apache-2.0.txt).
  - Data from AllThePlaces. Available under CC0 1.0.
- Lisans bağlantıları: CDLA Permissive 2.0 — https://cdla.dev/permissive-2-0/ ; Apache 2.0 — https://www.apache.org/licenses/LICENSE-2.0 ; CC0 1.0 — https://creativecommons.org/publicdomain/zero/1.0/
- Yapılan değişiklikler: bbox süzgeci; siyasi kategorilerin ve parti teşkilatı adlarının çıkarılması; market alt kümesi ve türetilmiş etiketler (zincir, format, mağaza/toptan); mağaza dışı adların çıkarılması; H3 ve yarıçap tabanlı sayımlar; Huff ve fırsat skoru hesapları. Ayrıntı: reports/model-araclar.md.
- OpenStreetMap verisi KULLANILMAMIŞTIR.

## 3. Gece ışığı — VIIRS Nighttime Lights (Earth Observation Group)
- Ürün: Annual VNL V2.1 (2019) ve V2.2 (2023, 2025), Google Earth Engine üzerinden (`NOAA/VIIRS/DNB/ANNUAL_V21`, `NOAA/VIIRS/DNB/ANNUAL_V22`), bant `average`.
- Kaynak ve atıf: Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines (https://eogdata.mines.edu/products/vnl/).
- Atıf yapılacak yayın: Elvidge, C.D., Zhizhin, M., Ghosh, T., Hsu, F.-C., Taneja, J. (2021). Annual time series of global VIIRS nighttime lights derived from monthly averages: 2012 to 2019. Remote Sensing, 13(5), 922. https://doi.org/10.3390/rs13050922
- Lisans: DOĞRULANMADI. EOG ürün sayfası "VIIRS gece ışığı verilerinin birçoğunun CC BY 4.0 lisanslı olduğunu" belirtir ve ayrıntı için bir lisans belgesine yönlendirir; Google Earth Engine kataloğu V2.1/V2.2 için kamu malı (public domain) ifadesi kullanır. Bu depodaki kullanım her iki durumda da yukarıdaki atfı içerir.
- Earth Engine ticari olmayan katmanda kullanılmıştır.
- Yapılan değişiklikler: bbox ortalaması (500 m ölçek), PNG görselleştirme (0–60 aralığında kesilmiş), doğal 15″ ızgarada GeoTIFF dışa aktarımı ve H3 hücre merkezi örneklemesi.

## 4. Yazılım
- H3 (Uber Technologies, Apache 2.0), Earth Engine Python API, overturemaps, numpy, pandas, pyarrow, geopandas, shapely, rasterio, scikit-learn, matplotlib, requests ve pytest kullanılmıştır; her biri kendi lisansıyla.

## 5. Raylı sistem istasyon yolcu ve konum verisi — İstanbul Büyükşehir Belediyesi (İBB) Açık Veri Portalı
- Veri setleri: "Raylı Sistemler İstasyon Bazlı Yolcu ve Yolculuk Sayıları" (yalnızca 2025 yılı kaynağı) ve "Raylı Sistem İstasyon Noktaları Verisi"; yayıncı: İBB Bilgi İşlem Daire Başkanlığı, https://data.ibb.gov.tr.
- Lisans: İBB Açık Veri Lisansı (Istanbul Metropolitan Municipality Open Data License), https://data.ibb.gov.tr/license; kullanım ticari ve ticari olmayan amaçlara açıktır, bilgi sağlayıcının atıf bildirimine uyma zorunludur. Lisans onaylama ve garanti vermeme maddeleri içerir; İBB bu projenin çıktılarını onaylamamıştır.
- Atıf metni: "Bu çalışmada İstanbul Büyükşehir Belediyesi (İBB) Açık Veri Portalı'ndan alınan 'Raylı Sistemler İstasyon Bazlı Yolcu ve Yolculuk Sayıları' (2025) ve 'Raylı Sistem İstasyon Noktaları Verisi' veri setleri, İBB Açık Veri Lisansı kapsamında kullanılmıştır."
- Yapılan değişiklikler: istasyon adı eşleme tablosu, istasyon birimlerinin kurulması (aynı adlı yakın noktaların birleştirilmesi), günlük ortalamaların hesaplanması ve H3 hücresine atama. Ham veri depoda yoktur (data/ham/ibb/, git dışı); depoda yalnızca türetilmiş birim listesi ve eşleme tablosu bulunur.

## İlçe sınırları (HDX COD-AB)
- Veri seti: "Türkiye - Subnational Administrative Boundaries" (COD-AB); kaynak Harita Genel Komutanlığı, yayıncı OCHA (HDX); sürüm v01 (geçerlilik 2022-01-01).
- Lisans: BELİRSİZ. HDX sayfasında "Other" yazar; bu projede ticari olmayan amaçla kullanılır. Kayıt: data/KUNYE.md.
- Kullanım: hücre ve bölgelerin ilçelere eşlenmesi, Sakarya'da analiz alanının sınırı. Ham sınır dosyası depoda yoktur (data/ham/, git dışı).

## Uygulamada kullanılmayan inceleme kaynağı: uydu görüntüsü (Copernicus Sentinel-2)
- Ürün: Sentinel-2 L2A gerçek renk (10 m), 2026-09-05 ile 2026-09-25 arası sahneler; erişim: Element84 Earth Search ve AWS açık veri. Sahne listesi: data/KUNYE.md.
- Atıf: Contains modified Copernicus Sentinel data 2026.
- Kullanım: yalnızca sanayi alanı ölçütünün gözle sınaması (reports/model-faz6-sanayi-sinama.md). Skor, sıra ve uygulamada kullanılmaz; görüntüler depoda yoktur, yalnızca onlardan çıkarılan etiketler rapordadır.

## Bu projenin kodu
Kod lisansı henüz belirlenmedi (proje sahibinin kararı bekleniyor). Lisans eklenene kadar kod için varsayılan telif hakları geçerlidir.
