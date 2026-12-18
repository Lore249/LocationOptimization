# Karar 51 sınırlılık metni: iki araca uygulama (model-ajani)

Durum: üretildi; değerlendirici onayı bekliyor. Commit yapılmadı. Yeni sayı, skor ya da model hesabı yoktur; yalnızca sınırlılık cümlesi değişti.

Yeni metin (karar 51): "... 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir." Karar 48'den farkı yalnızca parantez içidir ("altı endeksin hiçbiri" yerine).

## Değişen dosyalar

| Dosya | Değişiklik |
|---|---|
| `tools/endeks_ozgu.py` | `KARAR29_CUMLE` karar 51 metnine çevrildi; üstündeki yorum güncellendi. |
| `tools/kapi5_gorsel_2.py` | Sınırlılık notu `KARAR_51` (= `endeks_ozgu.KARAR29_CUMLE`, tek kaynak) + "Market satırı yeni tek Market endeksinin sonucudur (reports/geriye-test-market-tek.md)." cümlesiyle yazılıyor; "Ek cümle (karar 50)" notta kullanılmıyor. `ek_blogunu_cikar` artık `\r?\n` kabul ediyor. |
| `tests/test_kapi5_gorsel_2.py` | Eski ek cümle assert'i yeni metne çevrildi; CRLF testi ve karar 51 metin testi eklendi. |
| `reports/endeks-ozgu-fark-istanbul.md`, `reports/endeks-ilk20-ilceler-istanbul.md`, `models/endeks_ozgu_fark_istanbul.json` | `tools/endeks_rapor.py --sehir istanbul` ile (içinde `endeks_ozgu` çağrılıyor) yeniden üretildi. |
| `reports/kapi5-ilk10-istanbul-2.md` | `tools/kapi5_gorsel_2.py --sehir istanbul --yeniden` ile yeniden üretildi. |

## Hangi çıktı hangi araçla üretiliyor

- `endeks_rapor.py` üç dosyayı birlikte yazar: `endeks-kafe-esik-duyarlilik`, `endeks-ilk20-ilceler`, `endeks-ozgu-fark` (rapor ve json). Kafe eşik raporu cümleyi içermez ve bayt bayt aynı çıktı (diff boş).
- `reports/model-faz5-endeks.md` hiçbir araçla üretilmez (elle yazılmış); eski karar 48 alıntıları (satır 943, 953, 1025) tarihsel kayıt olarak dokunulmadı. Dosya git diff'te değişmemiş.
- `endeks-ilk20-ilceler-istanbul.md` aracın çıktısında EK bloğu yoktur (blok sonradan elle/başka araçla eklenmişti); araç çıktısından sonra `<!-- EK: karar 50 -->` bloğu (satır 3-6) özgün yedekten aynen geri konuldu.

## Sayıların değişmediğinin kanıtı

Önce/sonra karşılaştırma (yedekler `gecici/karar51/once/`): her dosyada "önceki metinde `(altı endeksin hiçbiri)` yerine yeni parantez konunca sonuç sonrakine bayt bayt eşit mi" denetlendi:

| Dosya | Değişen yer | Yalnızca parantez farkı |
|---|---|---|
| `reports/endeks-ozgu-fark-istanbul.md` | 2 satır (7 ve 166) | Evet |
| `reports/endeks-ilk20-ilceler-istanbul.md` | 1 satır (206); EK bloğu korundu | Evet |
| `models/endeks_ozgu_fark_istanbul.json` | 1 alan (`karar29`) | Evet |
| `reports/endeks-kafe-esik-duyarlilik-istanbul.md` | yok | Bayt aynı |
| `reports/kapi5-ilk10-istanbul-2.md` | 1 satır (19): yalnızca sınırlılık notu (karar 48 + ek cümle yerine karar 51 + Market satırı cümlesi) | Hücre, sayı, bağlantı satırları aynı (diff'te başka satır yok) |
| `reports/kapi5-ilk10-istanbul-2.png`, `reports/kapi5-ayrisma-istanbul-2.png` | yok | Yeniden çizildi; bayt aynı (`cmp`) |
| `reports/kapi5-ilk10-istanbul.md` (eski paket, EK bloğu yeniden yazıldı) | yok | Bayt aynı (`cmp`) |

Not: `kapi5-ilk10-istanbul.md` başındaki karar 50 EK bloğu hâlâ `market_tek.KARAR_48_EK` ("Bu cümle eski üç market biçimini kapsar...") ile yazılır; dondurulan `market_tek.py`'ye dokunulmadığı ve eski paketin tarihsel kaydı olduğu için bilerek değiştirilmedi.

## Kontroller

- Tam pytest: 818 geçti, 0 hata (3 dk 46 sn).
- `tools/ad_taramasi.py`: AD TARAMASI: TEMİZ (bulgu yok).
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (14 dosya, UYARI yok).
- `tools/market_tek.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (3 dosya, UYARI yok).

## Sınırlılık ve notlar

- Çalışma ağacında `data/KUNYE.md` de değişik görünüyor (Overture 2026-12-16 arşiv satırları); bu işte yazılmadı, başka bir ajanın işidir.
- `reports/model-faz5-endeks.md`, `reports/model-faz5-market-tek.md`, `reports/geriye-test-market-tek.md` ve Faz 2-4 raporlarındaki karar 48 alıntıları tarihsel kayıt olarak durur; güncel metin karar 51'dir.
