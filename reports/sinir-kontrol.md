# Sınır verisi kontrolü (`data/ham/sinir/`)

Tarih: 2026-12-02. Yalnızca okuma yapıldı: zip **çıkarılmadı**, hiçbir dosya yazılmadı; katmanlar GDAL `/vsizip/` üzerinden `pyogrio` ile zip içinden okundu (`.venv`, `python -I`). Okuma betikleri geçici dizindeydi, projeye eklenmedi. Ciro tahmini yok, siyasi değişken yok.

## Sonuç
**Beklenen sayılar tuttu:** İstanbul 39 ilçe, Sakarya 16 ilçe. Durma koşulu oluşmadı.

## Dosya
| Özellik | Değer |
|---|---|
| Yol | `data/ham/sinir/tur_admin_boundaries.shp.zip` (21.208.070 bayt; git dışı: `.gitignore:4` `data/ham/`) |
| MD5 | `050244b674a137f45dbd5920b3fb970e` |
| Zip bütünlüğü | `testzip()` sonucu: hata yok |
| Klasörde başka dosya | Yok (yalnızca bu zip) |

## Zip içeriği ve katmanlar
Her katman için `.shp .shx .dbf .prj .cpg` dosyaları var.

| Katman | Geometri | Kayıt | Alan sayısı | Not |
|---|---|---|---|---|
| `tur_admin0` | Polygon | 1 | 17 | ülke |
| `tur_admin1` | Polygon | 81 | 20 | il |
| `tur_admin2` | Polygon | **973** | 25 | **ilçe** |
| `tur_adminlines` | LineString | 3.200 | 7 | sınır çizgileri |
| `tur_adminpoints` | Point | 1.055 | 39 | idari merkez noktaları (adm4'e kadar sütun var; mahalle düzeyi içerip içermediği **bilmiyorum**, ayrıca bakılmadı) |

- **Koordinat sistemi:** hepsi EPSG:4326 (`.prj` 145 bayt, her katmanda aynı); kodlama UTF-8.
- **İlçe katmanı sütunları (`tur_admin2`):** `adm2_name, adm2_name1..3, adm2_pcode, adm1_name, adm1_name1..3, adm1_pcode, adm0_name, adm0_name1..3, adm0_pcode, valid_on, valid_to, area_sqkm, version, lang, lang1..3, center_lat, center_lon`.
- **Sürüm bilgisi:** tüm ilçe kayıtlarında `valid_on` = 2022-01-01, `version` = v01, `valid_to` boş.

## Kayıt sayıları
| Ölçüt | Sonuç |
|---|---|
| İlçe katmanı toplam kayıt | 973; `adm2_pcode` 973 benzersiz; adı boş kayıt 0 |
| İl katmanı | 81 kayıt, 81 benzersiz `adm1_pcode`; hepsinin ilçesi var |
| **İstanbul** (`TUR034`) | **39 ilçe** (39 benzersiz kod, 39 benzersiz ad); beklenen 39 ✓ |
| **Sakarya** (`TUR054`) | **16 ilçe** (16 benzersiz kod, 16 benzersiz ad); beklenen 16 ✓ |
| İl başına en çok ilçe | TUR034 İstanbul 39, TUR042 31, TUR035 30 |

- İstanbul ilçeleri: Adalar, Arnavutköy, Ataşehir, Avcılar, Bahçelievler, Bakırköy, Bayrampaşa, Bağcılar, Başakşehir, Beykoz, Beylikdüzü, Beyoğlu, Beşiktaş, Büyükçekmece, Esenler, Esenyurt, Eyüpsultan, Fatih, Gaziosmanpaşa, Güngören, Kadıköy, Kartal, Kağıthane, Küçükçekmece, Maltepe, Pendik, Sancaktepe, Sarıyer, Silivri, Sultanbeyli, Sultangazi, Tuzla, Zeytinburnu, Çatalca, Çekmeköy, Ümraniye, Üsküdar, Şile, Şişli (kaynaktaki `adm2_name1` yazımından, aşağıdaki karakter notuna bakınız).
- Sakarya ilçeleri: Adapazarı, Akyazı, Arifiye, Erenler, Ferizli, Geyve, Hendek, Karapürçek, Karasu, Kaynarca, Kocaali, Pamukova, Sapanca, Serdivan, Söğütlü, Taraklı.

## Geometri
- İlçe katmanında geçersiz geometri 0, boş geometri 0.
- İstanbul ilçelerinin toplam sınırı (batı, güney, doğu, kuzey): 27,974 – 40,803 – 29,922 – 41,583. Sakarya: 29,992 – 40,292 – 31,011 – 41,184.
- **Mevcut analiz dikdörtgeniyle (28,5 40,8 29,5 41,3) ilişki (bilgi amaçlı):** 39 ilçeden 38'i dikdörtgenle kesişiyor, 32'si tamamen içinde; hiç kesişmeyen: Silivri; kısmen dışarıda kalan 6 ilçe: Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik, Şile. Yani mevcut İstanbul verisi il sınırının tamamını kapsamıyor; `rapor-taslak.md:186` ile uyumlu.

## Metaveri / lisans dosyası
- **Zip içinde metaveri, lisans, README veya XML dosyası yok** (yalnızca `.shp/.shx/.dbf/.prj/.cpg`). `data/ham/sinir/` içinde de yok.
- Lisans bilgisi bu dosyalardan okunamadı; "Other / CC BY-IGO" bilgisi yalnızca kullanıcının kararından geliyor (`tasks/kararlar-faz5.md`). Kaynak sayfasını (HDX) bu incelemede **açmadım**.

## Dikkat edilecekler
1. **Karakter yazımı:** `adm2_name1` ve `adm1_name1` sütunlarında büyük "İ" olan adların küçük i harfleri birleşik noktalı "i̇" olarak (i + birleştirici nokta) geliyor (ör. "Ataşehi̇r", "Fati̇h") ve bazı adlarda Türkçe harf yok ("Avcilar", "Bakirköy", "Bağcilar"). `adm2_name` (ASCII yazımı) ayrı. Ad eşleştirmesi için ad yerine `adm2_pcode` kullanılmalı; tam metin eşleştirme yapılırsa normalleştirme gerekir.
2. **Sürüm:** sınırlar 2022-01-01 tarihli (v01). 2022 sonrası idari değişiklik olup olmadığını **bilmiyorum**.
3. **Mahalle düzeyi:** `tur_adminpoints` adm4/adm3 sütunları içeriyor ama mahalle poligonu yok (poligon katmanları admin0-2). Mahalle sınırı yok.
4. **Doğruluk ve kaynak:** HGK/OCHA kaynağı ve ilçe sınırlarının il bütünlüğüyle uyumu (ör. ilçe alanlarının toplamının il alanına eşitliği) denetlenmedi.
5. **Sakarya:** sınır dosyası Sakarya'yı kapsıyor (16 ilçe); Sakarya verisi (nüfus, POI, VIIRS) bu incelemede kontrol edilmedi.
