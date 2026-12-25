# Faz 6 — Ayrıntılı CSV'nin Türkçe Excel uyumu (karar 63)

Tarih: 2026-12-25. Görev: `tasks/faz6-csv-excel.md`. Sıralama, değerler, sütun adları ve sırası değişmedi. Bu belge sıralama iddiası içermez.

## Değişen
- `app/sorgu.py::csv_olustur`: ayraç ";"; `bolge_endeksi_0_100`, `enlem`, `boylam` ondalık virgülle (basamak sayısı aynı); "# " notları tek hücre (";" ya da tırnak içeren not tırnaklanır). Uydu bağlantısındaki koordinat noktalı. İndirme UTF-8 BOM'lu (değişmedi).
- Tırnaklanan not satırı artık `"# ` ile başlar. Dosyayı "#" ile başlayan satırları atlayarak okuyan bir araç bu satırları atlamaz; notlar ilk hücresi "# " ile başlayan satırlardır.
- Testler: yeni `tests/test_csv_excel.py`; `test_sorgu`, `test_rakip_gerekce`, `test_sakarya_uygulama`, `test_uydu_notu` CSV'yi yeni biçimde okur. Metin içerme denetimleri tırnaklaması çözülmüş hücrelerde yapılır. Üç sayı sütunu bu aramada noktalıya çevrilir: virgüllü koordinatlar aranan "0,939" sayısıyla rastlantıyla eşleşiyordu (ilk koşuda 5 test bu yüzden düştü).

## Eski ve yeni içerik karşılaştırması
30 sorgu (2 şehir x 5 iş türü x 3 rakip seçeneği), 85.642 veri satırı. Ayraç ve ondalık işareti geri çevrilerek SHA-256 (`gecici/csv-excel/karsilastir.py`):

| Ne | Farklı sorgu |
|---|---|
| Not sayısı ve not metinleri | 0 |
| Satır sayısı, sütunlar ve hücreler | 0 |
| Sade CSV, KML | 0 |

## Sınamalar
- `test_sorgu` 108, `test_uydu_notu` 23, `test_csv_excel` 13, `test_sakarya_uygulama` 55, `test_uygulama_metin` 61, `test_rakip_gerekce` 12: geçti.
- Tam takım çalıştırılmadı. `data/`, `features/`, `models/`, `config/` SHA-256 listesinde yalnızca `data/KUNYE.md` farklı (bu görevde dokunulmadı; çalışma sırasında başka bir işte değişti); `data/uygulama/kullanim/` boş.

## Bilinmeyenler ve riskler
- Bu Mac'te Excel yok: gerçek Excel'de açılış sınanamadı. Windows'ta çalıştırılmadı.
- Biçim, Excel'in bölge ayarı Türkçe (liste ayracı ";", ondalık ",") olan bilgisayarlar içindir; İngilizce ayarlı Excel'de sütunlar tek hücrede açılabilir (sınanmadı).
- Yeni döngüsellik ya da zaman sızıntısı riski yok (hesap değişmedi).

## Geçici dosyalar (`gecici/csv-excel/`)
`karsilastir.py`, `duzenle.py`, `ozet_once.json`, `ozet_sonra.json`, `sha_once.txt`, test çıktıları (hepsi küçük; CSV dosyası yazılmadı).
