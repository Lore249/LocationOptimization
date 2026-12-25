# Faz 6 — Ayrıntılı CSV'nin Türkçe Excel uyumu (karar 63)

Tarih: 2026-12-25. Sorumlu: model-ajani. Denetim: degerlendirici. KABUL gelirse ayrı yerel commit; push için liste kullanıcıya gösterilir.

## İşler
1. `app/sorgu.py::csv_olustur`: ayraç ";". `enlem`, `boylam`, `bolge_endeksi_0_100` ondalık virgülle; basamak sayısı bugünküyle aynı (yeniden yuvarlama yok). Tam sayı sütunları ve metinler aynı.
2. "# " not satırları tek hücrede kalır: ";" ya da tırnak içeren not doğru tırnaklanır, satır sonu içermez. Not metinleri değişmez.
3. `uydu_baglantisi` içindeki koordinat noktalı, enlem ile boylam arasındaki virgül aynen; bağlantı tek hücrede.
4. İndirme UTF-8 BOM'lu kalır. Sütun adları, sırası, satır sırası ve değerler değişmez. Sade CSV ve KML bayt bayt aynı kalır.
5. İşlevin açıklama metni ve dosyayı okuyan testler yeni biçime uyarlanır; hiçbir kontrol gevşetilmez.
6. Yeni testler (iki şehir x beş iş türü): ayraç; üç sütun virgüllü ve sayıya çevrilince katman değeriyle aynı; her not satırı tek hücre; bağlantı noktalı ve merkezle aynı; bütün veri satırlarında sütun sayısı eşit; `sep=` satırı ya da formül gibi başlayan hücre (=, +, -, @) yok; BOM.
7. Eski ve yeni CSV'nin içerik karşılaştırması (30 sorgu): ayraç ve ondalık işareti dışında fark 0.

## Dokunulmaz
`tools/`, `data/`, `features/`, `models/`, `config/`; kullanım kaydı boş; commit yok; CRLF korunur.

## Çıktı
Kod, testler, kısa `reports/model-faz6-csv-excel.md`. Geçici: `gecici/csv-excel/` (büyük ara dosya bırakma). Bu Mac'te Excel yok: gerçek Excel açılışı sınanamadı diye yazılır.
