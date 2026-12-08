# Faz 5 — Adım 5.2d-2: İBB indirme aracı

Ajan: hesaplama-ajani (araç ve test). Çalıştırma: veri-ajani (ayrı görev). Denetim: degerlendirici. Tarih: 2026-12-08.
Dayanak: `tasks/kararlar-faz5.md` karar 18; `reports/veri-faz5-ibb-ve-lisans.md` (sunucu yavaş ~24 KB/s, bağlantıyı kesiyor, byte range desteklemiyor; CKAN API çalışıyor; datastore döküm adresinden parça alınabiliyor).

## Amaç
İBB Açık Veri Portalı'ndan (CKAN) iki kaynağı güvenilir biçimde indirecek, kesintiye dayanıklı ve doğrulamalı bir araç yazmak:
1. "yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari" veri setinin **yalnızca 2025** CSV kaynağı.
2. "rayli-sistem-istasyon-noktalari-verisi" veri setinin GeoJSON kaynağı.
Bu görevde indirme ÇALIŞTIRILMAZ (yalnızca küçük bir canlı duman testi serbest, aşağıda).

**Not (değerlendirici, `reports/degerlendirme-faz5-ibb-ve-lisans.md`):** yaş kırılımlı veri seti yalnızca kişiselleştirilmiş İstanbulkart yolcularını kapsıyor; toplam yolcu sayıları ayrı bir veri setinde (`rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari`). Hangisinin indirileceği kullanıcı kararı bekliyor. Bu yüzden araç veri setinden bağımsız olmalı (`--veri-seti` argümanı); duman testinde **her iki** veri seti için `package_show` meta verisini (lisans, kaynaklar, 2025 kaynağının datastore toplamı, sütunlar) rapora yaz.

## Tasarım (`tools/ibb_indir.py`)
- `package_show` ile veri seti ve kaynak (resource) meta verisini al: kaynak kimliği, URL, biçim, boyut, `datastore_active`.
- İki yöntem:
  - `datastore`: CKAN `datastore_search` ile `limit`/`offset` sayfalama (her sayfa ayrı istek, yeniden denemeli). Sayfalar `data/ham/ibb/.parcalar/<kaynak_id>/` altına ayrı dosya olarak yazılır; araç yeniden çalıştırıldığında var olan sayfaları atlar (devam edebilir). Bitince birleştirir; toplam satır = API `total` olmalı, değilse hata.
  - `dosya`: doğrudan URL'den tam dosya; zaman aşımı + üstel bekleme ile N deneme; byte range yok varsayılır (her deneme baştan). Bitince boyut = meta veri boyutu olmalı (meta veri boyutu yoksa uyarı).
- Varsayılan: `datastore_active` doğruysa `datastore`, değilse `dosya`.
- Her çıktı için `data/ham/ibb/MANIFEST.json`'a kayıt: veri seti, kaynak kimliği, yöntem, URL, indirme zamanı, satır sayısı/boyut, SHA-256, lisans kimliği (package_show'dan).
- Komut satırı: `--veri-seti`, `--kaynak-filtre` (ör. ad/yıl içeren), `--yontem`, `--cikti-dizin` (varsayılan `data/ham/ibb`), `--sayfa-boyutu`, `--deneme`, `--zaman-asimi`. Şehre özgü değildir (İBB yalnızca İstanbul'dur; yine de sabit dosya adı kullanma, kaynak adından üret).
- Kişisel veri: araç hiçbir sütunu dönüştürmez; yalnızca ham kaydı yazar. (Veri seti toplu sayımdır; kişisel veri beklenmez — rapora bunu kontrol ettiğini yaz.)

## Testler (`tests/test_ibb_indir.py`, önce yazılır; ağ YOK, HTTP sahte)
- package_show ayrıştırma; kaynak filtreleme.
- datastore sayfalama: sahte sunucu 3 sayfa + bir sayfada geçici hata → yeniden deneme; var olan sayfanın atlanması (devam); toplam ≠ total → hata.
- dosya yöntemi: kesilen bağlantıda yeniden deneme; boyut uyuşmazlığında hata.
- MANIFEST yazımı ve SHA-256.
- Mevcut 236 test geçmeye devam etmeli.

## Canlı duman testi (izinli, küçük)
- Yalnızca `package_show` çağrıları ve 2025 kaynağı için `datastore_search` ile `limit=5` tek istek; çıktıyı proje DIŞINDA geçici dizine yaz. Tam indirme yapma.

## Çıktı
- `tools/ibb_indir.py`, `tests/test_ibb_indir.py`.
- `reports/hesaplama-faz5-ibb-indir.md` (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama [pytest, duman testi çıktısı], Bilinmeyenler — ör. tahmini indirme süresi, sunucu davranışı).

## Kısıtlar
- `data/firma/` açılmaz; siyasi veri yok; OSM yok. Paket kurma yok (requests kurulu). Git commit yok.
- `data/ham/ibb/` altına bu görevde dosya yazma (duman testi proje dışına).
