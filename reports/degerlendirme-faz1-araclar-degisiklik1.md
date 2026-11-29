Karar: KABUL

# Değerlendirme: faz1-araclar-degisiklik1

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Görev: tasks/faz1-araclar-degisiklik1.md. Düzeltme görevi: tasks/faz1-araclar-degisiklik1-duzeltme1.md (yalnızca rapor metni).
Tur 1 kararı RED'di (aşağıda geçmiş olarak duruyor). Tur 2 kararı KABUL.
Not: Bu dosya eskiden reports/degerlendirme-faz2-araclar-degisiklik1.md adını taşıyordu; kullanıcı kararıyla "faz1-" olarak yeniden adlandırıldı.

## Tur 2 (düzeltme 1 denetimi)
Denetlenen: reports/model-araclar.md (değişiklik zamanı 14:05). Bu sırada Değişiklik 2 ve Revizyon A da rapora eklenmişti. Bu yüzden Değişiklik 1 düzeltmelerinin Değişiklik 2 ile tutarlı olup olmadığına da baktım. Değişiklik 2'nin kendi kararı ayrı dosyada: reports/degerlendirme-faz1-araclar-degisiklik2.md.

### Düzeltme maddeleri
| No | Madde | Sonuç | Kanıt (reports/model-araclar.md) |
|---|---|---|---|
| 1 | Bilinmeyenler'deki eski "%42,9 / BİM 1" maddesi güncellendi; kategori listesi kullanıcı kararı olarak yazıldı | Yapıldı | Satır 834'te bilinmiyor 3.626 / 9.623 (%37,7) yazıyor; tarihçe olarak 3.608, 3.641 ve 4.142 de verilmiş. 3.397 kayıtta brand boş ve isim kuralıyla eşleşmiyor, 229 kayıtta brand dolu ama tabloda yok. BİM 75 = 1 + 74. Satır 838: "Market kategori listesi kullanıcı kararıyla değişmedi (2026-11-28)". Görev Değişiklik 1 değerlerini (3.641 / 3.411) istemişti; rapor bunun yerine daha güncel Değişiklik 2 değerlerini vermiş, bu doğru tercih. Değerleri bağımsız olarak doğruladım: brand boş 3.890, bunların 3.397'si bilinmiyor, brand dolu bilinmiyor 229, 3.397 + 229 = 3.626. |
| 2 | Eski ifadeler güncellendi ya da GEÇMİŞ olarak işaretlendi | Yapıldı | Satır 688: brand boşken isim kuralı açıklanmış; "hiçbir zaman kullanılmaz" ifadesi kalkmış. Satır 698: superstore → "süpermarket" (kullanıcı kararı). Satır 735-760 ve 764-826 "GEÇMİŞ" etiketli. |
| 3 | Yanlış pozitif riski kod ve çıktıyla, sayıyla eklendi | Yapıldı | Satır 848-906: anahtar kelime listeleri, k3.py metni ve çıktısı. Sonuçlar: mağaza dışı 8/501 (%1,6), toptan 15/501 (%3,0), birleşim 22 (%4,4), Metro 13/18, Migros Sanal Market tutarsızlığı. Değişiklik 2 bu kayıtları işlediği için bölüm doğru biçimde "GEÇMİŞ" olarak işaretlenmiş. |
| 3a | Değerlendiriciyle sayı farkının açıklaması | Doğru | Ajan toptan için 15 buldu, ben 12 bulmuştum. Fark tam olarak 3 kayıt: "Hakmar Toptan Fiyatına Perakende Satış Mağazası", "Bizim Toptan Satış Mağazaları Küçükyalı Şubesi" ve çakışan "Metro Grosmarket Genel Merkez". Tur 1 sınıflamamda bu üçü toptan dışında kalmıştı. Açıklama benim ölçümümle uyuşuyor. |
| 4 | Başta okuma rehberi (güncel / geçmiş) | Yapıldı | Satır 3-6. |

### Değişiklik 2 ile tutarlılık
Düzeltme 1 maddeleri Değişiklik 2'den sonra da tutarlı:
- Bilinmeyenler satır 834 ve 837 Değişiklik 2 sayılarını kullanıyor.
- GEÇMİŞ alt bölümü Değişiklik 2'nin bu kayıtları çıkardığını ya da etiketlediğini açıkça yazıyor.

Değişiklik 2 sırasında ortaya çıkan eski sayı kalıntıları (satır 489, 492, 830, 721/735'teki yönlendirmeler) Değişiklik 1 düzeltmesinin konusu değil. Bunlar Değişiklik 2 değerlendirmesinde ele alındı.

### Gerileme
- Kod ve veride Değişiklik 1 kuralı korunuyor. Kuralı Değişiklik 2 yeniden üretiminde baştan kodlayıp 9.623 kayıtta `zincir` ve `zincir_kaynak` alanlarını karşılaştırdım; fark 0 (ayrıntı: degisiklik2 dosyası).
- places SHA-256 ilk 16 hane b685d1b03cd8738d (değişmemiş). Nüfus dosyaları değişmemiş (13:35:08). data/KUNYE.md değişmemiş (13:36:21).
- data/firma/ boş ve dokunulmamış.

### Tur 2 gerekçesi
Düzeltme görevinin dört maddesi yapılmış. Sayılar bağımsız olarak doğrulandı ve geçmiş/güncel ayrımı Değişiklik 1 kapsamı için kurulmuş.

## Tur 1 (geçmiş; Karar: RED)
- Kod ve veri doğruydu. 9.646 kayıtta `zincir` ve `zincir_kaynak` bağımsız olarak doğrulandı. zincir_kaynak dağılımı: brand 5.504, isim_kurali 501, bilinmiyor 3.641. BİM 75 = 1 + 74.
- RED nedenleri:
  - Bilinmeyenler'de eski "%42,9 / BİM 1" ifadeleri kalmıştı.
  - "İşletme adı hiçbir zaman kullanılmaz" ve "superstore → süperstore" ifadeleri duruyordu.
  - Eski sayım tabloları işaretsizdi.
  - Yanlış pozitif riski sayıyla verilmemişti.
  - Tur 1 ölçümüm: 501 kaydın 8'i (%1,6) mağaza dışı, 12'si (%2,4) toptan; Metro 13/18.
- Bu maddelerin hepsi Tur 2'de giderildi.

## Kullanıcıya bakılacaklar
1. BİM sayısının (75) 74'ü isim kuralından geliyor, brand alanıyla doğrulanamıyor. Faz 4 raporunda bu sınırlılıkla birlikte yazılmalı.
2. Raporda sayı alırken yalnızca okuma rehberinin "GÜNCEL" dediği bölümleri kullanın. Değişiklik 2 sonrası kalan eski sayı kalıntıları ayrı dosyada (degisiklik2) listelendi.
3. "file" ve "metro" takma adları yaygın kelimeler. Başka bir bbox'ta bağımsız işletmeleri yakalayabilirler.
