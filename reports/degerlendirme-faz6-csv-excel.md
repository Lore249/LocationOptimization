Karar: KABUL

# Değerlendirme: Faz 6, ayrıntılı CSV'nin Türkçe Excel uyumu (karar 63) ve Arifiye kaydı

Tarih: 2026-12-25. Görev: `tasks/faz6-csv-excel.md`. Denetlenen rapor: `reports/model-faz6-csv-excel.md`. Taban: HEAD (e354788; `app/` 2c33c30 ile aynı). Denetim betikleri `gecici/degerlendirme-csv-excel/` içindedir. Zorunlu düzeltme maddesi yok. Bu karar Kapı 6 onayı değildir.

**Sınanmayan:** gerçek Excel'de açılış (bu Mac'te Excel yok) ve Windows.

## 1. HEAD ile içerik karşılaştırması (`kiyas.py`)

2 şehir x 5 iş türü x 3 rakip seçeneği = 30 sorgu, 85.642 veri satırı.

| Ne | Fark |
|---|---|
| Sütun adları ve sırası, satır sayısı ve sırası | 0 |
| Sayı sütunları (endeks, enlem, boylam): virgül noktaya çevrilince eski metin, basamak sayısı dahil | 0 |
| Diğer bütün hücreler | 0 |
| 801 not satırının metni | 0 |
| Ekran verisi | 0 |
| Sade CSV ve KML (bayt bayt) | 0 |

Dosya BOM ile başlıyor; ikinci BOM ya da `sep=` satırı yok.

## 2. Biçim ve Excel

- Her not tek hücrede; not ve hücre içinde satır sonu yok. Bütün veri satırlarında sütun sayısı eşit.
- Bağlantı 85.642 satırda tek hücrede ve noktalı koordinatlı. `=`, `+`, `-`, `@` ile başlayan hücre yok.

Türkçe Excel'de olası sorunlar (biçim üzerinden inceleme):

| Olası sorun | Bulgu | Hüküm |
|---|---|---|
| Hücrenin tarihe, saate ya da üslü sayıya dönmesi | Bu biçimde metin hücresi 0; aralıklar "1-3" diye değil, ayrı tam sayı sütunlarında | sorun yok |
| H3 kodunun sayıya dönmesi | Yalnızca rakamdan ya da üslü sayı biçiminden oluşan kod 0 | sorun yok |
| Hücre sınırı | En uzun veri hücresi 425 karakter | sorun yok |
| `"# ` ile başlayan notlar (801'in 516'sı) | Excel tırnağı kaldırır, tek hücre kalır; dosyanın ilk satırı hiçbir sorguda tırnaklı değil | not |
| "#" satırlarını atlayan başka araçlar | Tırnaklı notları atlamaz; ajan raporunda yazılı | not |
| Bölge ayarı Türkçe olmayan bilgisayar | Sütunlar ayrılmayabilir; ajan raporunda yazılı | not |
| Uydu adresi | Düz metin açılabilir, tıklanmayabilir | not |

## 3. Testlerde gevşeme

**`csv_metni` yardımcısı:** Üç sayı sütununu noktalıya çeviriyor. İstanbul sınama değerleri Sakarya dosyasının farklı yerlerine konarak denendi:

| Sızıntının yeri | `test_sakarya_uygulama` | `test_csv_excel` |
|---|---|---|
| Not, İstanbul sınırlılık notu, sekiz metin sütunu, yeni sütun, tam sayı sütunu (12 deneme) | 12/12 yakaladı | 4/12 yakaladı |
| Enlem ya da endeks sütunu (2 deneme) | 0/2 | 2/2 yakaladı |

- Sakarya testi tek başına bu üç sütunda daha az şey görüyor. Örneğin endeks hücresine eklenen "(Spearman 0,3926)" metnini artık yakalamıyor.
- Bu boşluğu `test_csv_excel.py` kapatıyor: üç sütunun her hücresini iki şehir x beş iş türünde katman değeriyle karşılaştırıyor. Takımın toplam yakalama gücü azalmadı.
- Dönüşümün gerekçesi doğru: aranan "0,939" metni virgüllü koordinatların içinde rastlantıyla geçiyor.
- **Şart:** `test_csv_excel.py` kaldırılır ya da daraltılırsa boşluk açılır.

**Yeni test:** 12 biçim bozmasının 12'sini yakaladı: ayraç, noktalı ondalık, eksik basamak, tırnaksız not, `sep=`, formül, virgüllü adres, eksik sütun, hücrede satır sonu, enlem-boylam yer değişimi, kayıp not, kaymış endeks. Bozulmamış kontrol koşuları geçti. Diğer testlerde yalnızca okuma biçimi değişmiş, beklentiler aynı.

## 4. Tam test takımı

Son kodla, 56 dosya ayrı süreçlerde, `tools/test_huff.py` dahil: **toplanan 1303, geçen 1303**, kalan 0, atlanan 0, 1 uyarı. Önceki 1290'a göre artış 13 (`test_csv_excel.py`).

## 5. Arifiye metinleri

- Katman dosyasında Sakarya market 3. sıra: Arifiye, aralık 2-3, merkez 40.719895, 30.398454. Üç belgedeki değerler aynı.
- Üç belgede de "Claude'un vekil kontrolü" yazıyor; insan kontrolü olmadığı da belirtiliyor.
- `reports/sakarya-rapor.md`, nüfus ve market hesaplarının yalnızca ilk iki bölge için yapıldığını ve 3. bölgenin nedeninin incelenmediğini açıkça yazıyor. Eski sayılar değişmemiş; değişen tek eski satır B seçeneğinin durumu.
- `reports/kapi6-bolgeler.md` ve karar kaydında yalnızca ekleme var.

## 6. Kurallar

- Ad taraması: TEMİZ. `data/uygulama/kullanim/` boş. Eklenen satırlarda ciro, siyasi veri ya da yasak ifade yok.
- `tools/`, `features/`, `models/`, `config/` değişmemiş. `data/` içinde tek fark kapsam dışı `data/KUNYE.md`.

## Engel olmayan gözlemler

1. `reports/kapi6-bolgeler.md`: "Bu iki bölgenin nedeni ayrıca inceleniyor" cümlesi artık Arifiye paragrafından sonra geliyor; hangi iki bölge olduğu belirsiz. "Hendek ve Akyazı'nın nedeni" daha açık olur.
2. `tests/test_sakarya_uygulama.py` çalışma kopyasında karışık satır sonlu (423-455. satırlar LF, gerisi CRLF). Bu satırlar bu görevin farkında değil; git depoya LF yazdığı için içerik etkilenmez.

## Geçici dosyalar (`gecici/degerlendirme-csv-excel/`, 360 KB)

`kiyas.py`, `sha_basta.txt`, `head/`, `mut/`, `log/`. Önceki denetimden kalan `head.pkl` ve `yeni.pkl` izinle silindi. `gecici/sanayi-sinama/` açılmadı.

## Kullanıcıya bakılacaklar

1. Ayrıntılı CSV'ye Türkçe Excel'de çift tıklayın: sütunlar ayrılıyor mu, Türkçe harfler doğru mu?
2. Enlem, boylam ve endeks sayı olarak mı geliyor (sağa yaslı, virgüllü)?
3. Baştaki "#" notları tek hücrede mi; uydu adresi kopyalanınca doğru yeri açıyor mu?
