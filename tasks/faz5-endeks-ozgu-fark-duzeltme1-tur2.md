# Faz 5 — Adım 5.3d düzeltme 1, tur 2 (RED sonrası)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: `reports/degerlendirme-faz5-endeks-ozgu-fark-duzeltme1.md` (RED, 1. tur); ana görev `tasks/faz5-endeks-ozgu-fark-duzeltme1.md` (kısıtları aynen geçerli).

## Yapılacaklar
1. **Rapor–kod eşleşmesi:** `reports/endeks-ozgu-fark-istanbul.md` dosyasını yalnızca özgü fark zinciriyle (`endeks_ozgu.hesapla` + `rapor`) son kodla yeniden üret. Diskteki dosyanın kod çıktısıyla birebir eşleştiğini göster. Diskteki raporu kod çıktısıyla karşılaştıran bir test ekle. Test, veri dosyaları yoksa atlanabilir (skip); atlanma nedeni açıkça yazılsın.
2. **Türkçe ek:** `tek_poi_cumle` içindeki sabit `'den`/`'ye` ekleri yanlış ("90'den" olmalıydı: "90'dan"). Ya ekleri sayının okunuşuna göre doğru üreten ve testli küçük bir yardımcı yaz, ya da ek gerektirmeyen bir biçim kullan (ör. "20 → 52"). Kullanıcı cümlesindeki "(örnek: 20'den 52'ye)" ifadesi doğru ekle korunmalı. Test beklentisini düzelt.
3. Ajan raporunu (`reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`) güncelle: "Tur 2" bölümü ekle. Bu bölümde yeni SHA-256 değerleri, korunan dosyaların (6 endeks parquet'i, 4 profil, `models/agirliklar.json`, `reports/endeks-ilk20-ilceler-istanbul.md`) önce/sonra SHA-256'sı ve pytest sonucu yer alsın.

## Kapsam dışı
"Fark ilk 20 ilçe özeti" sütununun kaldırılması bu turda yapılmaz. O iş, bu tur KABUL aldıktan sonra ayrı bir düzeltme (düzeltme 2) olarak yapılacak.

## Başarı ölçütü
- Diskteki rapor kod çıktısıyla birebir aynı ve bunu bir test denetliyor.
- Raporda yanlış ek yok.
- Korunan dosyaların hash'i değişmedi.
- pytest geçiyor.
