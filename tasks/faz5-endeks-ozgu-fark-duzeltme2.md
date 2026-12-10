# Faz 5 — Adım 5.3d düzeltme 2: "Fark ilk 20 ilçe özeti" sütununun kaldırılması

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: kullanıcı kararı 2026-12-10 ("sütun kalksın; ayrı küçük düzeltme; endeks çıktılarının SHA-256'sı değişmesin"); `reports/degerlendirme-faz5-endeks-ozgu-fark-duzeltme1.md` (Tur 1 "Açık nokta", madde 7). Önceki iş: düzeltme 1, commit `8cd4ed2` (KABUL).

## Kapsam (yalnızca bu)
1. `tools/endeks_ozgu.py` rapor bölümünde, Bölüm 2 özet tablosundaki **"Fark ilk 20 ilçe özeti"** sütunu (başlık ve her profil satırındaki hücre) kaldırılır.
   - Tablonun diğer sütunları aynı kalır. "Özgü ilk 20 ilçe özeti" sütunu da kalır.
   - Metinde bu sütuna atıf varsa (ör. sınırlılıkta "kısmi" ilçe sayısı) cümle anlamını koruyacak şekilde sadeleştirilir; sayı varsa kodla üretilmeye devam eder.
   - Ne değiştiğini önce/sonra olarak ajan raporunda göster.
2. `models/endeks_ozgu_fark_istanbul.json` içindeki veri kalabilir (rapor değildir). Değişirse farkı göster.
3. Raporu yalnızca özgü fark zinciriyle (`hesapla` + `rapor`) yeniden üret. Diskteki raporu kod çıktısıyla karşılaştıran test geçmeli.
4. Gerekirse sütunun raporda olmadığını denetleyen bir test ekle.
5. **SHA-256 önce/sonra** (12 korunan dosya): 6 endeks parquet'i (`features/endeks_istanbul_*.parquet`), 4 profil (`models/profiller/*.json`), `models/agirliklar.json`, `reports/endeks-ilk20-ilceler-istanbul.md`. Hepsi aynı kalmalı.
6. Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme2.md`. İçeriği: Durum, değişen satırların önce/sonra hali, SHA-256 tablosu, birebir eşleşme kanıtı, pytest sonucu, Bilinmeyenler.

## Kapsam dışı
Başka hiçbir metin, sütun veya hesap değişmez. `reports/model-faz5-endeks.md` yalnızca bu sütuna atıf varsa güncellenir; yoksa dokunulmaz.

## Kısıtlar
- Endeks, profil ve ağırlık değişmez.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (şu an 332).
- Git commit yok (commit'i yönetici yapar). `data/firma/` açılmaz.
- Raporlarda mutlak yerel yol yok. Git Bash'te `C:\` biçiminde yol yok.

## Başarı ölçütü
- Raporda "Fark ilk 20 ilçe özeti" sütunu yok (grep ile gösterilmiş).
- Diskteki rapor kod çıktısıyla birebir aynı.
- 12 korunan dosya aynı; pytest geçiyor.
