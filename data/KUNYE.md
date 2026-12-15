
## Faz 1 kaynak satırları (model-ajani, 2026-11-28)
| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| WorldPop Global2 nüfus, Türkiye, constrained (DOI 10.5258/SOTON/WP00840) | R2025A v1, yıl 2025 | 2026-11-28 | 100 m; bbox 28.5 40.8 29.5 41.3 kırpıldı (600x1200 hücre). BM toplamına göre DÜZELTİLMEMİŞ | CC-BY-4.0, atıf zorunlu. Ticari kullanıma izin verir (atıfla); proje şimdilik ticari değil |
| Overture Maps Places (şema v2.0.0) | 2026-11-18.0 | 2026-11-28 | Nokta POI; bbox 28.5 40.8 29.5 41.3; places 432226 kayıt (ham 432711; siyasi kategoriler ve parti teşkilatı adları çıkarıldı: political_organization/political_party_office 460 kayıt + adı "partisi" ve teşkilat ifadesi içeren 25 kayıt, diskte tutulmaz); market alt kümesi 9615 (mağaza dışı adlar çıkarıldı, nokta_turu etiketli) | Çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0. Atıf: "Overture Maps Foundation, overturemaps.org". Ticari kullanıma izin verir (koşullarla; kayıt bazında kaynak lisansı `sources` alanında); proje şimdilik ticari değil |

## Faz 1 VIIRS satırı (veri-ajani, 2026-11-28)
| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| NOAA/EOG VIIRS DNB Annual VNL (Earth Engine: NOAA/VIIRS/DNB/ANNUAL_V21 için 2019; NOAA/VIIRS/DNB/ANNUAL_V22 için 2023 ve 2025), bant `average` | V2.1 (2019); V2.2 (2023, 2025) | 2026-11-28 | Doğal ızgara 15 arc-sn (~463 m; GeoTIFF 241x121, 2025); PNG ve bbox ortalaması reduceRegion 500 m ölçek; bbox 28.5 40.8 29.5 41.3 | EOG verisi; lisans koşulları doğrulanmadı, ticari kullanım durumu doğrulanmadı (proje şimdilik ticari değil). Earth Engine ticari olmayan katmanda kullanıldı |

## Faz 1 türetilmiş tablo satırı (veri-ajani, 2026-11-28)
| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| Türetilmiş tablo data/islenmis/h3_istanbul.parquet (WorldPop R2025A v1 2025 nüfus + Overture places 2026-11-18.0 [siyasi kategoriler çıkarılmış] + Overture market alt kümesi + VIIRS ANNUAL_V22 2025) | tools/h3_indirge.py | üretim 2026-11-28 | H3 res 9, 40132 hücre; bbox 28.5 40.8 29.5 41.3 | Girdi lisanslarının birleşimine tabidir (WorldPop CC-BY-4.0 atıf; Overture kayıt bazlı lisans, atıf; VIIRS EOG lisansı doğrulanmadı). Proje şimdilik ticari değil |

## Faz 5 ilçe sınırı satırı (yönetici, kullanıcı kararı 2026-12-02)
| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| HDX "Türkiye - Subnational Administrative Boundaries" (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA). Dosya: data/ham/sinir/tur_admin_boundaries.shp.zip | v01 (valid_on 2022-01-01) | 2026-12-02 | Türkiye geneli; ülke, il (81), ilçe (973) poligonları + sınır çizgileri ve idari noktalar; EPSG:4326. Eşleştirme anahtarı adm2_pcode (ad değil). Kontrol: reports/sinir-kontrol.md | Lisans belirsiz (HDX sayfasında "Other"); kullanım ticari değil. Yedek kaynak GADM (yalnızca ticari olmayan kullanım, yeniden dağıtım yok) |

## Faz 5 Sakarya POI satırı (veri-ajani, 2026-12-08)

| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| Overture Maps Places (şema v2.0.0), Sakarya; dosyalar data/ham/overture/places_sakarya_bbox_2026-11-18.parquet ve marketler_sakarya_bbox_2026-11-18.parquet (araç: tools/poi_cek.py --sehir sakarya) | 2026-11-18.0 (İstanbul ile aynı sürüm) | 2026-12-08 | Nokta POI; bbox 29.9923 40.2924 31.0108 41.1843 (config/sehirler.json, HDX COD-AB TUR054 16 ilçe birleşimi); places 35067 kayıt (ham 35123; siyasi kategoriler ve parti teşkilatı adları çıkarıldı: 56 kayıt, diskte tutulmaz); market alt kümesi 1159 (mağaza dışı adlar çıkarıldı, nokta_turu etiketli). Dosya adındaki `_bbox`, ilçe birleşiminin sınırlayıcı dikdörtgenidir; analiz alanı ilçe birleşimidir (karar 6), kırpma Faz 6.3'te. | İstanbul Overture satırıyla aynı: çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0. Atıf: "Overture Maps Foundation, overturemaps.org". Ticari kullanıma izin verir (koşullarla; kayıt bazında kaynak lisansı `sources` alanında); proje şimdilik ticari değil |

## Faz 5 Overture arşiv satırları (veri-ajani, 2026-12-15)
Arşiv; hiçbir Faz 5 sonucunda kullanılmaz (tasks/faz5-overture-arsivi.md). Mevcut 2026-11-18 satırları ve dosyaları değişmedi.

| Kaynak | Sürüm | Çekim tarihi | Çözünürlük / kapsam | Lisans notu |
|---|---|---|---|---|
| Overture Maps Places (şema v2.0.0), İstanbul, arşiv; dosyalar data/ham/overture/places_istanbul_bbox_2026-10-21.parquet ve marketler_istanbul_bbox_2026-10-21.parquet (araç: tools/poi_cek.py --sehir istanbul --surum 2026-10-21.0) | 2026-10-21.0 | 2026-12-15 | Nokta POI; bbox 28.5 40.8 29.5 41.3; places 425246 kayıt (ham 425731; siyasi kategoriler ve parti teşkilatı adları çıkarıldı: 485 kayıt, diskte tutulmaz). SHA-256 places: 79dca0a0...0334; marketler: e14c21e6...ef5c (tam değerler rapor dosyasında). Arşiv; hiçbir Faz 5 sonucunda kullanılmaz (tasks/faz5-overture-arsivi.md) | Mevcut İstanbul Overture satırıyla aynı: çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0. Atıf: "Overture Maps Foundation, overturemaps.org". Ticari kullanıma izin verir (koşullarla; kayıt bazında kaynak lisansı `sources` alanında); proje şimdilik ticari değil |
| Overture Maps Places (şema v2.0.0), Sakarya, arşiv; dosyalar data/ham/overture/places_sakarya_bbox_2026-10-21.parquet ve marketler_sakarya_bbox_2026-10-21.parquet (araç: tools/poi_cek.py --sehir sakarya --surum 2026-10-21.0) | 2026-10-21.0 | 2026-12-15 | Nokta POI; bbox 29.9923 40.2924 31.0108 41.1843 (config/sehirler.json); places 34398 kayıt (ham 34456; siyasi kategoriler ve parti teşkilatı adları çıkarıldı: 58 kayıt, diskte tutulmaz). SHA-256 places: 19c8f837...07a7; marketler: aba6624d...bdd3 (tam değerler rapor dosyasında). Arşiv; hiçbir Faz 5 sonucunda kullanılmaz (tasks/faz5-overture-arsivi.md) | İstanbul Overture satırıyla aynı: çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0. Atıf: "Overture Maps Foundation, overturemaps.org". Ticari kullanıma izin verir (koşullarla; kayıt bazında kaynak lisansı `sources` alanında); proje şimdilik ticari değil |
