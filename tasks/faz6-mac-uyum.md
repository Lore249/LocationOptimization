# Faz 6 — Mac/Windows aynı sonuç ve küçük metin düzeltmeleri

Tarih: 2026-12-25. Dayanak: `reports/degerlendirme-kapi6.md` (RED) ve kullanıcı onayı (2026-12-25). Denetim: degerlendirici (A ve B birlikte, tek tur). KABUL gelirse yerel commit; push yok. Kapı 6 geçmiş sayılmaz.

## Kullanıcının bağlayıcı koşulları
- Veri dosyaları, sıralamalar ve ağırlıklar değişmez.
- Eşit puanlarda sıra Mac ve Windows'ta aynı çıkar.
- Tolerans gevşetilmez, güvenlik kontrolü kapatılmaz ya da atlanmaz.

## Bölüm A — sayısal uyum (hesaplama-ajani)
**Neden:** `tools/skor.py::agirlikli_toplam` ve `tools/endeks_ozgu.py` içindeki `@` çarpımı işletim sistemindeki BLAS'a bağlı. Matematikte eşit skorlar son bitte ayrışıyor ya da birleşiyor; sıralar değişiyor. `tools/bolge_birlestir.py` sağlaması bu yüzden Mac'te duruyor.

**Yol:**
1. Platformdan bağımsız (BLAS kullanmayan, toplama sırası ve yuvarlaması kodda açıkça tanımlı) tek bir ağırlıklı toplam işlevi ara. Koşul: kayıtlı Windows çıktılarını **bugünkü toleranslarla** yeniden üretmesi: endeks parquet'lerindeki `ham_skor`, `endeks`, `sira`, `sira_p5/p50/p95`; bölge katmanları ve `*_deneme.npy`. İki şehir, bütün iş türleri. Adaylar: soldan sağa toplam, farklı toplama sıraları, birleşik çarp-topla (FMA) benzetimi, OpenBLAS çekirdeğinin blok düzeni.
2. Kayıtlı `ham_skor` sütunu nokta sırası için kullanılabilir (ör. `endeks_ozgu.py`: hem `ham_skor` ile yeniden hesap farkı hem de kayıtlı `ham_skor`'dan sıra → `endeks` 1e-9 ile sınanır; iki denetim de kalır, hiçbiri gevşemez).
3. Bulunan yol önce bellekte, bütün katmanlarda sınanır; sonra koda konur. `yeniden` ile gerçek `data/uygulama/` üzerine yazma; üretimi bellekte ya da `gecici/mac-uyum/` altında karşılaştır.
4. **Dur kuralı:** hiçbir yol kayıtlı çıktıları birebir üretmiyorsa kodu değiştirme. Hangi katmanda kaç hücre/bölge ayrıldığını, en üstte etkilenen sırayı ve en fazla 3 seçeneği yaz, yöneticiye dön. Yuvarlama ekleyip sağlamayı uydurmak, toleransı büyütmek ya da karşılaştırmayı daraltmak yasaktır.
5. Windows'ta çalıştırılamadığı açıkça yazılır; "Windows'ta da aynı" iddiası, işlemin platformdan bağımsız tanımı ve Windows'ta üretilmiş kayıtlı dosyalarla eşleşme üzerinden gerekçelendirilir.

**Testler:**
- `tests/test_endeks.py` uydurma verili test: iki skor kesirle tam eşittir; beklenti eşitliği açıkça sınar (eşitliğin bozulmasını beklemez). Ayrıca aynı skorların platformdan bağımsız üretildiğini sınayan yeni test (beklenen bitler sabit).
- Gerçek verili üç `test_ozgu_*` testi değiştirilmeden geçmeli; diskteki JSON/rapor değişmez.
- `tests/test_ileriye_kayit.py::test_git_kod_durumu_crlf_ve_degisiklik`: `core.autocrlf` testin kendi geçici deposuna yazılır; genel git ayarına ve denetlenen işleve dokunulmaz. Kararsızlık kalmadığı 20 ardışık çalıştırmayla gösterilir.
- `tools/bolge_birlestir.py` için iki şehirde 10 katmanın sağlaması tuttuğu gösterilir.

**Dokunulmaz:** `data/`, `features/`, `models/`, `config/`, `tools/market_tek.py`, `tools/poi_cek.py`, profiller. İki `--dogrula` TAMAM vermeli. `skor.py` ya da `endeks.py` değişirse onu kullanan bütün araçların (dondurulmuş `market_tek.py` dahil) kayıtlı çıktıyı hâlâ ürettiği gösterilir.
**Hız:** 1.000 denemelik hesap iş türü başına makul kalmalı (hedef: birkaç dakikadan az); süre raporda.
**Çıktı:** kod, testler, `reports/hesaplama-faz6-mac-uyum.md`. Geçici: `gecici/mac-uyum/`.

## Bölüm B — küçük metinler (model-ajani)
1. `app/sorgu.py`: "0,7 km²" → "yaklaşık 0,8 km²" (iki yer: terimler ve `bolge_alan_cumlesi`). Önce iki şehrin bütün sıralanan bölgelerinin alan aralığı h3 ile hesaplanır; 0,8 uymuyorsa dur ve yaz.
2. `RAKIP_DUZEY_ACIKLAMA`: "düzey ortada çıkabilir" → "düzey orta ya da yüksek çıkabilir" (`tasks/faz6-rakip-suzgeci.md` ertelenmiş madde 1).
3. `tests/test_rakip_gerekce.py` üst açıklaması güncellenir (aynı yer, madde 2).
4. İlgili test beklentileri ve `reports/uygulama-ornekleri.md` (üretici: `gecici/sade-arayuz/ornek_uret.py` ve sonraki sürümleri) yeniden üretilir; yalnızca bu metinler değişmiş olmalı.
Başka metin, tanım, eşik ya da sıralama değişmez. Kullanım kaydı boş kalır.
**Çıktı:** kod, testler, kısa `reports/model-faz6-kucuk-metin.md`. Geçici: `gecici/kucuk-metin/`.

## Ortak
A ve B aynı anda çalışır; A `app/`'a, B `tools/`'a dokunmaz. Her ajan yalnızca ilgili test dosyalarını çalıştırır; tam takım denetimde çalışır. Commit, checkout, reset, stash yok. `data/firma/` açılmaz.

## Başarı ölçütü
Bu Mac'te 1251 (artı yeni testler) testin hepsi geçer; veri ve model dosyalarının SHA-256 değerleri değişmez; ad taraması TEMİZ; toleranslar `git diff`'te aynı.

## Düzeltme 1 (2026-12-25; dayanak: `reports/degerlendirme-faz6-mac-uyum.md`, RED)
Sorumlu: hesaplama-ajani.
1. `tests/test_skor.py`: `_girdi` ağırlıkları platformdan bağımsız üretilir (tam sayıdan bölme ya da sabit değer); beklenen bitler yeniden hesaplanır ve kesirli referansla karşılaştırılır.
2. **Yönetici kararı (kullanıcının "iki sistemde aynı" koşulu gereği):** `tools/skor.py::agirlik_oynat` içindeki `rng.uniform` de son bitte platforma bağlı (numpy Mac'te FMA kullanıyor). Yerine işlem sırası açık yazılır: `alt + (ust - alt) * rng.random(...)`, her adım ayrı numpy işlemi, ayrı yuvarlama. Koşul: aynı seed'de kayıtlı bütün çıktılar (hücre `sira_p5/p50/p95`, 10 `*_deneme.npy`, `endeks_ozgu` JSON'u, market araçları) bugünkü toleranslarla ve `deneme.npy` bayt bayt aynı kalır. Kalmıyorsa bu madde geri alınır ve yazılır. Bu işlev için de sabit bitli test eklenir.
3. `reports/hesaplama-faz6-mac-uyum.md`: "14 endeks parquet'i" → 13 (bağımsız sayılır); `rng.uniform` bulgusu ve düzeltmesi; değişen uç durumlar (FMA adımında inf x 0 ve inf - inf `ValueError`, taşma `OverflowError`; tek boyutlu B ya da iki boyutlu w `ValueError`).
Tolerans, veri dosyası ve diğer araçlar değişmez.
