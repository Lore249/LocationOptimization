# Faz 6 — Sanayi alanı notu ve uydu bağlantısı (karar 62)

Tarih: 2026-12-25. Görev: `tasks/faz6-uydu-notu.md`. Sıralama, skor, ağırlık, eşik ve tanım değişmedi. Kapı 6 geçmiş sayılmaz.

## Yapılanlar
- `app/sorgu.py`: karar 62 metinleri; `sanayi_notu(is_turu)` (ek cümle yalnızca market ve spor salonu); `uydu_baglantisi(enlem, boylam)`; kartta `uydu` alanı; boş sonuçta not yok; ayrıntılı CSV'ye son sütun `uydu_baglantisi`.
- `app/uygulama.py`: not turuncu kutuda, kapsam kutusunun altında, haritadan ve kartlardan önce; ilk üç kartta ve kısa kartlarda düz markdown bağlantısı. Uygulama adrese istek yapmaz; gömülü harita, görsel ya da anahtar yok.
- Testler: yeni `tests/test_uydu_notu.py`; `tests/test_sorgu.py` içinde CSV'nin son sütunu beklentisi (üç sütun sırayla sınanır, gevşetme yok).
- `reports/uygulama-ornekleri.md`: altı örneğe 24 satır eklendi (örnek başına bir not, üç bağlantı); silinen ya da değişen satır yok. Bağlantı adresi yazılmadı ("[Bağlantı] Uydu görünümünde bak"): dosya bölge kimliği ve yeni sayı içermiyor, koordinat bölgeyi tanımlar. Örnek 1-4'ün eski "Nerede?" satırı aynen kaldı.
- `reports/sakarya-rapor.md`: "Bilinen sorun: sanayi alanı" bölümü eklendi.
- `reports/model-faz6-sanayi-inceleme.md`: yalnızca "Farkın nedeni incelenmedi" cümlesi değişti.

## Önce ve sonra karşılaştırması (`gecici/uydu-notu/anlik.py`, `karsilastir.py`)
2 şehir x 5 iş türü x 3 rakip seçeneği = 30 sorgu, 85.642 kart. Farklı çıkan sorgu sayısı:

| Ne | Fark |
|---|---|
| Kart değerleri (sıra, aralık, şehir sırası ve aralığı, skor, ilçe, rakip, gerekçe, sıra cümleleri) | 0 |
| Ayrıntılı CSV not satırları ve eski sütunlar | 0 |
| Sade CSV, KML (SHA-256) | 0 |

"Önce" görüntüsü, aynı gün yapılan küçük metin düzeltmelerinden sonraki hâldir. Aynı kodla ve aynı veriyle alındı; veri SHA'ları (225 dosya: `data/`, `features/`, `models/`, `config/`) önce ve sonra aynı.

## Sınamalar
- `test_uydu_notu` 23, `test_sorgu` 108, `test_rakip_gerekce` 12, `test_uygulama_metin` 61, `test_sakarya_uygulama` 55: geçti.
- İlk paralel koşuda `test_uygulama_metin` içinde bir test 90 sn zaman aşımına düştü; dosya tek başına yeniden çalıştırıldığında 61 test geçti.
- Tam takım çalıştırılmadı. Windows'ta çalıştırılmadı. `data/uygulama/kullanim/` boş.

## Bilinmeyenler ve riskler
- Tarayıcıda denenmedi: notun görünümü, bağlantının yeni sekmede açılması (Streamlit'in markdown bağlantı davranışına dayanır) ve Google'ın adresi uydu görünümünde açması sınanmadı.
- Not sıralamayı düzeltmez; sanayi alanı üst sıralarda kalmaya devam eder. Kullanıcı notu atlayabilir.
- Sade CSV ve KML'de ne not ne bağlantı vardır (görev gereği); bu dosyaları alan kişi uyarıyı görmez.
- Döngüsellik ve zaman sızıntısı: yeni hesap ya da model yok. İnceleme raporundaki riskler geçerli.

## Geçici dosyalar (`gecici/uydu-notu/`)
`anlik.py`, `karsilastir.py`, `once.json`, `sonra.json`, `duzenle.py`, `raporlar.py`, `ornek_uret_ist.py`, `ornek_uret_sak.py`, `ornek_birlestir.py`, `ornek_ist.md`, `ornek_sak.txt`, `ornek_sak.err`, `uygulama-ornekleri-once.md`, `sha_once.txt`, test çıktıları. `once.json` ve `sonra.json` bölge kimliği içerir, işletme adı içermez.
