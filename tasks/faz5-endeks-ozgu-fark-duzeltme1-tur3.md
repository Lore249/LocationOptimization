# Faz 5 — Adım 5.3d düzeltme 1, tur 3 (kullanıcı izniyle)

Ajan: model-ajani. Denetim: degerlendirici (yalnızca aşağıdaki kapsam). Tarih: 2026-12-10.
Dayanak: kullanıcı kararı 2026-12-10 (tur 2 RED sonrası 3. tur izni); `reports/degerlendirme-faz5-endeks-ozgu-fark-duzeltme1.md` Tur 2.

## Kapsam (yalnızca bu)
1. **Ek üretimini bırak.** `tools/endeks_ozgu.py` içinde sayılara Türkçe ek üreten yardımcılar (`tr_den`, `tr_e`) ve onların kullanımı kaldırılır. Rapordaki örnek cümlelerde sayı çiftleri ek gerektirmeyen "a → b" biçiminde üretilir.
   - Örnek: "(örnek: 20 → 52)", "20. yüzdelikte 20 → 52 (90. yüzdelikte 90 → 97)", "`sektor_kumesi` sayımı 0 → 1".
   - Sayılar kodla üretilmeye devam eder.
   - Yardımcılar başka bir yerde kullanılıyorsa (grep ile kontrol et) dur ve bildir.
2. **İfade değişikliği:** Paragraftaki "hücreler içerebilir" ifadesi "hücreler içerir" olur. Kullanıcı gerekçesi: örnek kodla hesaplanmıştır, yani ölçülmüş bir durumdur.
3. **Test güncellemesi:** Ek yardımcısının testleri kaldırılır ya da "a → b" biçimini doğrulayan testle değiştirilir. Diskteki raporu kod çıktısıyla karşılaştıran test kalır.
4. Raporu yalnızca özgü fark zinciriyle (`hesapla` + `rapor`) yeniden üret.
5. Ajan raporuna (`reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`) "Tur 3" bölümü ekle. Bölümde şunlar olsun:
   - değişen cümlelerin önce/sonra hali;
   - 12 korunan dosyanın önce/sonra SHA-256'sı (6 endeks parquet'i, 4 profil, `models/agirliklar.json`, `reports/endeks-ilk20-ilceler-istanbul.md`);
   - diskteki raporun kod çıktısıyla birebir aynı olduğunun kanıtı;
   - pytest sonucu.

## Kapsam dışı
Başka hiçbir metin, sütun veya hesap değişmez. "Fark ilk 20 ilçe özeti" sütununa dokunulmaz (düzeltme 2).

## Kısıtlar
- Endeks, profil ve ağırlık değişmez.
- Git commit yok. `data/firma/` açılmaz.
- Raporlarda mutlak yerel yol yok.
- Git Bash'te `C:\` biçiminde yol yok.

## Başarı ölçütü
- Raporda ve kodda ek üreten yardımcı yok.
- Örnek cümleler "a → b" biçiminde ve "içerir" ifadesiyle.
- 12 korunan dosya aynı; diskteki rapor kod çıktısıyla birebir aynı; pytest geçiyor.
