# Faz 6 — Küçük metin düzeltmeleri (Mac uyum görevi, Bölüm B)

Tarih: 2026-12-25. Görev: `tasks/faz6-mac-uyum.md` Bölüm B. Sıralama, puan, ağırlık, eşik ve tanım değişmedi. Bu belge sıralama iddiası içermez.

## Bölge alanı (h3 4.5.1, `cell_area`, sıralanan bölgeler, çözünürlük 8)

| Şehir | Sıralanan bölge | En küçük (km²) | Ortanca (km²) | En büyük (km²) |
|---|---|---|---|---|
| İstanbul | 2.600 | 0,8123 | 0,8149 | 0,8170 |
| Sakarya | 3.281 | 0,8080 | 0,8123 | 0,8177 |

Beş iş türünde aynı değerler çıktı. "Yaklaşık 0,8 km²" bütün bölgelere uyuyor.

## Metin değişiklikleri

| Yer | Eski | Yeni |
|---|---|---|
| `app/sorgu.py` `TERIMLER` (harita altı cümlesi `bolge_alan_cumlesi` değeri buradan okur) | yaklaşık 0,7 km² | yaklaşık 0,8 km² |
| `app/sorgu.py` `RAKIP_DUZEY_ACIKLAMA` | düzey ortada çıkabilir | düzey orta ya da yüksek çıkabilir |
| `tests/test_rakip_gerekce.py` üst açıklaması | ilk sürümün koşulu (şehir eşiği, "İstanbul metinleri değişmez") | bugünkü koşul |
| `tests/test_sorgu.py`, `tests/test_rakip_gerekce.py` | beklentiler | yeni metinler |
| `reports/uygulama-ornekleri.md` | 6 örnekte 0,7 | 0,8 |

## Örnek dosyası
- Eski üreticiler değiştirilmedi; kopyaları `gecici/kucuk-metin/` altında çalıştırıldı, çıktı oraya yazıldı.
- Örnek 5 ve 6'nın varsayılan ekran metni dosyayla birebir aynı. Örnek 1-4'te tek fark "Nerede?" sorusunun seçenekleridir: bugün İstanbul ve Sakarya, dosyada yalnızca İstanbul.
- Dosya, örnek 1-4'ün Sakarya eklenmeden alındığını yazdığı için bu satır aktarılmadı; rapora yalnızca altı alan cümlesi aktarıldı (dosya baştan yazılmadı).

## Sınamalar
- `test_sorgu` 108, `test_rakip_gerekce` 12, `test_uygulama_metin` 61, `test_sakarya_uygulama` 55: hepsi geçti. Tam takım çalıştırılmadı (denetimde).
- `data/uygulama/`, `features/`, `models/`, `config/` SHA-256 listesi (126 dosya) önce ve sonra aynı.
- `data/uygulama/kullanim/` boş. CRLF korundu. Windows'ta çalıştırılmadı.

## Bilinmeyenler ve riskler
- Yeni döngüsellik ya da zaman sızıntısı riski yok (hesap değişmedi).
- Örnek 1-4 ekran görüntüleri şehir seçenekleri bakımından bugünkü uygulamadan eskidir (yukarıda).

## Geçici dosyalar (`gecici/kucuk-metin/`)
`alan.py`, `duzenle.py`, `karsilastir.py`, `ornek_uret_ist.py`, `ornek_uret_sak.py`, `ornek_ist.md`, `ornek_sak.txt`, `ornek_sak.err`, `sha_once.txt`, dört test çıktısı.
