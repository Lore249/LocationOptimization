## Düzeltme 2, Revizyon 2 (2026-11-29) — SON DURUM (kullanıcı kararı: supermarket Adım 3, j = 18)

Karar: indirim (Adım 0, j = 6) ve mahalle_market (Adım 0, j = 2) hedefi (iki AUC* < 0,70) tutturdu. Supermarket'te Adım 0–2'de 0/60 uygulanabilir; son Adım 3'te (B p5–p95; ≤ 10 km; orta/düşük → yüksek ≥ 2 km, orta/düşük kendi aralarında ≥ 1 km) 20/20 j uygulanabilir ama hiçbiri hedefi tutturmadı; en iyi j = 18. Kullanıcı kararıyla supermarket paketi Adım 3, j = 18 seçimiyle yeniden üretildi (Düzeltme 1 seçimi bırakıldı). Yeni gevşetme yapılmadı. Paket dosyaları yalnızca supermarket için yeniden yazıldı; indirim ve mahalle_market paket klasörleri (md5 doğrulandı) dokunulmadan kaldı. Komutlar: `python tools/uzman_duzeltme2_tani.py` (tablolar), `python tools/uzman_calistir.py` (anahtar, sizinti, supermarket paketi). Harf ataması önceki kural (seed 20261129 + k, |ρ| < 0,10 ilk k). `python -m pytest -q` → 104 passed. Metin sızıntı kontrolü: 0 ihlal.

**UYARI (yalnızca anahtar ve bu rapor; pakete yazılmadı): supermarket paketinde hedef (< 0,70) kıl payı tutmadı (AUC* en yakın komşu 0,707; AUC* nüfus 0,713); bu paketten elde edilecek uzman uyumu yapay yüksek olabilir.** Supermarket seçimi Adım 3 j = 18 ile bağımsız yeniden hesapla karşılaştırıldı: 25 h3 kümesi models/uzman-secim.json ve models/uzman-anahtar.json ile aynı (True).

| format | adım | j | B boyutu | AUC* en yakın komşu | AUC* nüfus | hedef | k | ρ (harf) |
|---|---|---|---|---|---|---|---|---|
| indirim | Adım 0 | 6 | 841 | 0.660 | 0.667 | tuttu | 0 | -0.0808 |
| supermarket | Adım 3 | 18 | 702 | 0.707 | 0.713 | kıl payı tutmadı | 0 | -0.0908 |
| mahalle_market | Adım 0 | 2 | 3212 | 0.570 | 0.613 | tuttu | 0 | -0.0685 |

### Zip paketleri (Revizyon 2 sonrası; haritalar KABUL aldıktan sonra)
Komut: `python tools/uzman_zip.py <geçici klasör>` (Python zipfile; yeni paket yok). Her zip, reports/uzman-paketi/<format>/ içindeki dosyaların hepsini "uzman-paketi-<format>/" klasörü altında içerir; anahtar ve models/ dosyaları girmez. Paketler dışarı gönderilmedi.

| zip | boyut (bayt) | içerik (uzman-paketi-<format>/ altında) |
|---|---|---|
| reports/uzman-paketi-indirim.zip | 927.067 | uzman-paketi.md, uzman-haritasi.png, uzman-yakin-gorunum.png, uzman-formu-1..5.csv (8 dosya) |
| reports/uzman-paketi-supermarket.zip | 925.456 | aynı 8 dosya |
| reports/uzman-paketi-mahalle_market.zip | 900.480 | aynı 8 dosya |

Zip kontrolü (her zip açıldı; kodla; sonuç: GEÇTİ):
- `testzip()` hatasız; dosya listesi yukarıdaki 8 dosya; dosya adlarında anahtar / secim / sizinti / tani yok (3/3).
- Zip içindeki her dosyanın md5'i reports/uzman-paketi/<format>/ içindekiyle aynı (3/3).
- Açılmış zip içeriğinde önceki metin sızıntı kontrolünün aynısı (skor, katman, yüksek/orta/düşük, bileşen, sıra*, tüm h3 kimlikleri ve deseni): 0 ihlal (3/3). Ek tarama (uyar*, sızıntı*, AUC*, "kıl payı"): eşleşme yok (3/3).
- uzman-paketi.md içindeki harita bağlantıları (uzman-haritasi.png, uzman-yakin-gorunum.png) zip içinde aynı klasörde çözülüyor (3/3).
- Zip yapısı testi: tests/test_uzman.py `test_zip_olustur_ve_yasak_ad`. `python -m pytest -q` → 105 passed.
- Uyarı: bu kontrol PNG piksel içeriğini (harita başlık/lejant metni) taramaz; PNG'ler harita değerlendirmesinde denetlendi (reports/degerlendirme-faz2-uzman-haritalari.md).

### Katman bazında ortancalar ve aday evren sıra aralıkları

| format | nufus_10dk ortancası (yüksek / orta / düşük) | en yakın komşu ortancası, m (yüksek / orta / düşük) | yüksek katmanın en büyük sırası | orta aday evren sıra aralığı | düşük aday evren sıra aralığı |
|---|---|---|---|---|---|
| indirim | 48402 / 40395 / 39772 | 2439 / 2234 / 2234 | 187 | 551–642 | 3336–4167 |
| supermarket | 47057 / 46794 / 42223 | 2324 / 1906 / 2399 | 169 | 969–1458 | 3494–4004 |
| mahalle_market | 39341 / 45551 / 22988 | 2630 / 2599 / 3305 | 198 | 1907–2107 | 4698–6668 |

Notlar: orta/düşük katmanlar B'ye göre (nüfusu yüksek katmana yakın hücreler) orta/düşüktür; şehirdeki en kötü konumlar değildir. Yüksek katman 2 km aralıklı en iyi 15'tir. Supermarket Adım 3'te orta/düşük konumlar kendi aralarında ≥ 1 km, yüksek katmana ≥ 2 km uzaktadır.

### supermarket Adım 3 (son adım), 20 j

| j | durum | AUC* en yakın komşu | AUC* nüfus | max |
|---|---|---|---|---|
| 0 | uygulandı | 0.667 | 0.747 | 0.747 |
| 1 | uygulandı | 0.827 | 0.767 | 0.827 |
| 2 | uygulandı | 0.973 | 0.720 | 0.973 |
| 3 | uygulandı | 0.907 | 0.720 | 0.907 |
| 4 | uygulandı | 0.790 | 0.713 | 0.790 |
| 5 | uygulandı | 0.820 | 0.600 | 0.820 |
| 6 | uygulandı | 0.827 | 0.747 | 0.827 |
| 7 | uygulandı | 0.893 | 0.707 | 0.893 |
| 8 | uygulandı | 0.803 | 0.667 | 0.803 |
| 9 | uygulandı | 0.780 | 0.640 | 0.780 |
| 10 | uygulandı | 1.000 | 0.600 | 1.000 |
| 11 | uygulandı | 0.870 | 0.727 | 0.870 |
| 12 | uygulandı | 0.813 | 0.747 | 0.813 |
| 13 | uygulandı | 0.757 | 0.687 | 0.757 |
| 14 | uygulandı | 0.907 | 0.733 | 0.907 |
| 15 | uygulandı | 0.710 | 0.773 | 0.773 |
| 16 | uygulandı | 0.907 | 0.600 | 0.907 |
| 17 | uygulandı | 0.820 | 0.693 | 0.820 |
| 18 | uygulandı | 0.707 | 0.713 | 0.713 |
| 19 | uygulandı | 0.913 | 0.773 | 0.913 |

Tüm adım × j tablosu (Adım 0–3, üç format) models/uzman-duzeltme2-tani.json içindedir; aşağıdaki "Revizyon" bölümü Adım 0–2'yi kapsar.

---

## GEÇMİŞ (ara durum; Revizyon 2 ile geçersiz kılındı) — Düzeltme 2, Revizyon (2026-11-29, yönetici): gevşetme merdiveni

Kural (tasks/faz2-uzman-secim-duzeltme2.md, Revizyon): iki AUC da yön bağımsız (AUC* = |AUC − 0,5| + 0,5); hedef iki AUC* < 0,70. Merdiven (2 km alt sınır sabit): Adım 0 = B yüksek katman nufus_10dk p10–p90 ve ≤ 6 km; Adım 1 = p5–p95 ve ≤ 6 km; Adım 2 = p5–p95 ve ≤ 10 km; her adımda j = 0…19 (seed 20261129 + j); hedefi tutturan ilk (adım, j). Yüksek 15 değişmedi. Orta = B yüzdeliği 0,45–0,55; düşük = B yüzdeliği ≥ 0,90; orta → düşük. Hiçbir adım tutmazsa durulur (yeni gevşetme yapılmaz).

**Durum: supermarket'te 3 adımın hiçbirinde 20 j'nin hiçbirinde seçim tamamlanamadı (0/60). Kural gereği durdum; üç formatın paket dosyaları yeniden ÜRETİLMEDİ (diskteki uzman dosyaları hâlâ Düzeltme 1 / 2 km seçimidir).** İndirim ve mahalle_market Adım 0'da hedefi tutturdu. Komut: `python tools/uzman_duzeltme2_tani.py`; ham çıktı models/uzman-duzeltme2-tani.json.

| format | seçilen adım | j | B boyutu | AUC* en yakın komşu | AUC* nüfus | hedef |
|---|---|---|---|---|---|---|
| indirim | 0 | 6 | 841 | 0.660 | 0.667 | tuttu |
| supermarket | yok | yok | - | - | - | uygulanamadı |
| mahalle_market | 0 | 2 | 3212 | 0.570 | 0.613 | tuttu |

### Adım bazında uygulanabilirlik ve aday havuzu (seed 20261129 + 0 ile)

| format | adım | B boyutu | uygulanabilir j / 20 | iki AUC* < 0,70 olan j | orta: B yüzdelik adayı / uygun aday / kendi aralarında ≥ 2 km en büyük alt küme | düşük: aynı üç sayı |
|---|---|---|---|---|---|---|
| indirim | 0 | 841 | 6 | 1 | 85 / 35 / 11 | 85 / 53 / 7 |
| indirim | 1 | 871 | 9 | 3 | 87 / 35 / 11 | 88 / 54 / 7 |
| indirim | 2 | 871 | 10 | 4 | 87 / 37 / 11 | 88 / 57 / 8 |
| supermarket | 0 | 553 | 0 | 0 | 55 / 13 / 3 | 56 / 24 / 2 |
| supermarket | 1 | 702 | 0 | 0 | 70 / 14 / 5 | 71 / 23 / 4 |
| supermarket | 2 | 702 | 0 | 0 | 70 / 22 / 7 | 71 / 42 / 6 |
| mahalle_market | 0 | 3212 | 20 | 3 | 322 / 171 / 46 | 322 / 169 / 35 |
| mahalle_market | 1 | 4191 | 20 | 0 | 419 / 250 / 53 | 420 / 193 / 37 |
| mahalle_market | 2 | 4191 | 20 | 0 | 419 / 329 / 69 | 420 / 284 / 56 |

**Neden supermarket uygulanamadı:** nüfus bandında (553–702 hücre) orta/düşük için ≥ 2 km şartını sağlayan ve yüksek katmana yakın aday çok az ve birbirine yakın kümelenmiş. Adım 0'da orta için kendi aralarında ≥ 2 km olan en fazla 3, düşük için 2 aday seçilebiliyor (5 gerekiyor). Adım 1'de 5 / 4, Adım 2'de 7 / 6 (rastgele 3.000 deneme); ama orta ve düşük birlikte, rastgele sırayla açgözlü seçimle 20 seed'in hiçbirinde 5+5 tamamlanmadı (orta 2–5, düşük 0–4; ayrıntı aşağıdaki tabloda). Gevşetme yapılmadı.

### Tüm adım × j tablosu (durum: uygulandı veya uygulanamadı (orta n, düşük n); AUC* değerleri)

| format | adım | j | durum | AUC* en yakın komşu | AUC* nüfus |
|---|---|---|---|---|---|
| indirim | 0 | 0 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 1 | uygulandı | 0.657 | 0.707 |
| indirim | 0 | 2 | uygulandı | 0.713 | 0.673 |
| indirim | 0 | 3 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 0 | 4 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 5 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 6 | uygulandı | 0.660 | 0.667 |
| indirim | 0 | 7 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 0 | 8 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 9 | uygulandı | 0.547 | 0.753 |
| indirim | 0 | 10 | uygulandı | 0.607 | 0.720 |
| indirim | 0 | 11 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 0 | 12 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 13 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 14 | uygulandı | 0.583 | 0.733 |
| indirim | 0 | 15 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 16 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 17 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 0 | 18 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 0 | 19 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 0 | uygulandı | 0.513 | 0.720 |
| indirim | 1 | 1 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 1 | 2 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 3 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 4 | uygulandı | 0.660 | 0.647 |
| indirim | 1 | 5 | uygulandı | 0.613 | 0.707 |
| indirim | 1 | 6 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 1 | 7 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 8 | uygulandı | 0.657 | 0.700 |
| indirim | 1 | 9 | uygulandı | 0.613 | 0.680 |
| indirim | 1 | 10 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 11 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 12 | uygulandı | 0.540 | 0.693 |
| indirim | 1 | 13 | uygulandı | 0.540 | 0.707 |
| indirim | 1 | 14 | uygulandı | 0.647 | 0.727 |
| indirim | 1 | 15 | uygulandı | 0.513 | 0.753 |
| indirim | 1 | 16 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 17 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 18 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 1 | 19 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 2 | 0 | uygulandı | 0.513 | 0.720 |
| indirim | 2 | 1 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 2 | 2 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 3 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 4 | uygulandı | 0.580 | 0.680 |
| indirim | 2 | 5 | uygulandı | 0.613 | 0.707 |
| indirim | 2 | 6 | uygulanamadı (orta 5, düşük 3) | - | - |
| indirim | 2 | 7 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 8 | uygulandı | 0.657 | 0.700 |
| indirim | 2 | 9 | uygulandı | 0.613 | 0.680 |
| indirim | 2 | 10 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 11 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 12 | uygulandı | 0.540 | 0.693 |
| indirim | 2 | 13 | uygulandı | 0.540 | 0.707 |
| indirim | 2 | 14 | uygulandı | 0.640 | 0.687 |
| indirim | 2 | 15 | uygulandı | 0.513 | 0.753 |
| indirim | 2 | 16 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 17 | uygulandı | 0.683 | 0.720 |
| indirim | 2 | 18 | uygulanamadı (orta 5, düşük 4) | - | - |
| indirim | 2 | 19 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 0 | 0 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 1 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 2 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 3 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 4 | uygulanamadı (orta 3, düşük 0) | - | - |
| supermarket | 0 | 5 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 6 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 7 | uygulanamadı (orta 3, düşük 0) | - | - |
| supermarket | 0 | 8 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 9 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 10 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 11 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 12 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 13 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 14 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 15 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 16 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 17 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 18 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 0 | 19 | uygulanamadı (orta 2, düşük 0) | - | - |
| supermarket | 1 | 0 | uygulanamadı (orta 5, düşük 4) | - | - |
| supermarket | 1 | 1 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 1 | 2 | uygulanamadı (orta 4, düşük 4) | - | - |
| supermarket | 1 | 3 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 4 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 5 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 6 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 1 | 7 | uygulanamadı (orta 4, düşük 3) | - | - |
| supermarket | 1 | 8 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 9 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 1 | 10 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 11 | uygulanamadı (orta 5, düşük 4) | - | - |
| supermarket | 1 | 12 | uygulanamadı (orta 4, düşük 4) | - | - |
| supermarket | 1 | 13 | uygulanamadı (orta 5, düşük 4) | - | - |
| supermarket | 1 | 14 | uygulanamadı (orta 4, düşük 4) | - | - |
| supermarket | 1 | 15 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 1 | 16 | uygulanamadı (orta 3, düşük 4) | - | - |
| supermarket | 1 | 17 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 1 | 18 | uygulanamadı (orta 5, düşük 4) | - | - |
| supermarket | 1 | 19 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 0 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 1 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 2 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 3 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 4 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 5 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 6 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 7 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 8 | uygulanamadı (orta 5, düşük 1) | - | - |
| supermarket | 2 | 9 | uygulanamadı (orta 5, düşük 1) | - | - |
| supermarket | 2 | 10 | uygulanamadı (orta 5, düşük 1) | - | - |
| supermarket | 2 | 11 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 12 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 13 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 14 | uygulanamadı (orta 5, düşük 1) | - | - |
| supermarket | 2 | 15 | uygulanamadı (orta 5, düşük 3) | - | - |
| supermarket | 2 | 16 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 17 | uygulanamadı (orta 5, düşük 2) | - | - |
| supermarket | 2 | 18 | uygulanamadı (orta 5, düşük 4) | - | - |
| supermarket | 2 | 19 | uygulanamadı (orta 5, düşük 1) | - | - |
| mahalle_market | 0 | 0 | uygulandı | 0.510 | 0.833 |
| mahalle_market | 0 | 1 | uygulandı | 0.740 | 0.787 |
| mahalle_market | 0 | 2 | uygulandı | 0.570 | 0.613 |
| mahalle_market | 0 | 3 | uygulandı | 0.650 | 0.827 |
| mahalle_market | 0 | 4 | uygulandı | 0.527 | 0.720 |
| mahalle_market | 0 | 5 | uygulandı | 0.553 | 0.813 |
| mahalle_market | 0 | 6 | uygulandı | 0.657 | 0.780 |
| mahalle_market | 0 | 7 | uygulandı | 0.520 | 0.733 |
| mahalle_market | 0 | 8 | uygulandı | 0.633 | 0.767 |
| mahalle_market | 0 | 9 | uygulandı | 0.643 | 0.687 |
| mahalle_market | 0 | 10 | uygulandı | 0.550 | 0.747 |
| mahalle_market | 0 | 11 | uygulandı | 0.697 | 0.747 |
| mahalle_market | 0 | 12 | uygulandı | 0.687 | 0.767 |
| mahalle_market | 0 | 13 | uygulandı | 0.547 | 0.720 |
| mahalle_market | 0 | 14 | uygulandı | 0.660 | 0.767 |
| mahalle_market | 0 | 15 | uygulandı | 0.530 | 0.787 |
| mahalle_market | 0 | 16 | uygulandı | 0.793 | 0.767 |
| mahalle_market | 0 | 17 | uygulandı | 0.570 | 0.693 |
| mahalle_market | 0 | 18 | uygulandı | 0.667 | 0.767 |
| mahalle_market | 0 | 19 | uygulandı | 0.607 | 0.813 |
| mahalle_market | 1 | 0 | uygulandı | 0.700 | 0.840 |
| mahalle_market | 1 | 1 | uygulandı | 0.690 | 0.827 |
| mahalle_market | 1 | 2 | uygulandı | 0.587 | 0.807 |
| mahalle_market | 1 | 3 | uygulandı | 0.510 | 0.807 |
| mahalle_market | 1 | 4 | uygulandı | 0.513 | 0.833 |
| mahalle_market | 1 | 5 | uygulandı | 0.737 | 0.840 |
| mahalle_market | 1 | 6 | uygulandı | 0.700 | 0.813 |
| mahalle_market | 1 | 7 | uygulandı | 0.633 | 0.853 |
| mahalle_market | 1 | 8 | uygulandı | 0.610 | 0.827 |
| mahalle_market | 1 | 9 | uygulandı | 0.667 | 0.813 |
| mahalle_market | 1 | 10 | uygulandı | 0.670 | 0.827 |
| mahalle_market | 1 | 11 | uygulandı | 0.540 | 0.833 |
| mahalle_market | 1 | 12 | uygulandı | 0.627 | 0.727 |
| mahalle_market | 1 | 13 | uygulandı | 0.710 | 0.827 |
| mahalle_market | 1 | 14 | uygulandı | 0.527 | 0.833 |
| mahalle_market | 1 | 15 | uygulandı | 0.527 | 0.780 |
| mahalle_market | 1 | 16 | uygulandı | 0.633 | 0.800 |
| mahalle_market | 1 | 17 | uygulandı | 0.533 | 0.807 |
| mahalle_market | 1 | 18 | uygulandı | 0.703 | 0.867 |
| mahalle_market | 1 | 19 | uygulandı | 0.527 | 0.847 |
| mahalle_market | 2 | 0 | uygulandı | 0.700 | 0.840 |
| mahalle_market | 2 | 1 | uygulandı | 0.710 | 0.813 |
| mahalle_market | 2 | 2 | uygulandı | 0.633 | 0.807 |
| mahalle_market | 2 | 3 | uygulandı | 0.510 | 0.807 |
| mahalle_market | 2 | 4 | uygulandı | 0.587 | 0.847 |
| mahalle_market | 2 | 5 | uygulandı | 0.703 | 0.853 |
| mahalle_market | 2 | 6 | uygulandı | 0.770 | 0.840 |
| mahalle_market | 2 | 7 | uygulandı | 0.707 | 0.847 |
| mahalle_market | 2 | 8 | uygulandı | 0.607 | 0.840 |
| mahalle_market | 2 | 9 | uygulandı | 0.630 | 0.827 |
| mahalle_market | 2 | 10 | uygulandı | 0.643 | 0.813 |
| mahalle_market | 2 | 11 | uygulandı | 0.567 | 0.840 |
| mahalle_market | 2 | 12 | uygulandı | 0.663 | 0.800 |
| mahalle_market | 2 | 13 | uygulandı | 0.753 | 0.827 |
| mahalle_market | 2 | 14 | uygulandı | 0.560 | 0.827 |
| mahalle_market | 2 | 15 | uygulandı | 0.513 | 0.787 |
| mahalle_market | 2 | 16 | uygulandı | 0.680 | 0.813 |
| mahalle_market | 2 | 17 | uygulandı | 0.630 | 0.833 |
| mahalle_market | 2 | 18 | uygulandı | 0.590 | 0.847 |
| mahalle_market | 2 | 19 | uygulandı | 0.617 | 0.847 |

### Düzeltme 1 → Düzeltme 2 (revizyon) AUC* karşılaştırması

| format | Düzeltme 1 AUC* nn (2 km) | Düzeltme 1 AUC* nüfus | Düzeltme 2 adım / j | AUC* nn | AUC* nüfus |
|---|---|---|---|---|---|
| indirim | 0.897 | 1.000 | 0 / 6 | 0.660 | 0.667 |
| supermarket | 0.927 | 1.000 | uygulanamadı | - | - |
| mahalle_market | 0.783 | 0.987 | 0 / 2 | 0.570 | 0.613 |

Not: indirim Adım 0'da hedefi tutturan tek j = 6 (j = 2'de ilk ölçümdeki tek yönlü 0,287, yön bağımsız 0,713 ile hedefi tutturmuyor). "Düşük" katman B'ye göre düşüktür; şehirdeki en kötü konumlar değildir.

Karar gereken (supermarket): (a) merdivene yeni adım eklemek (ör. orta/düşük için 2 km aralığı yalnızca yüksek katmana uygulanıp orta/düşük kendi aralarında daha yakın olabilsin, ya da j aralığını 20'nin ötesine uzatmak, ya da B yüzdelik bantlarını genişletmek); (b) indirim ve mahalle_market'i Adım 0 seçimleriyle üretip supermarket'i Düzeltme 1'de bırakmak (üç paket tutarsız olur); (c) Düzeltme 1'de kalmak. Yukarıdaki seçeneklerin hiçbirini kendim uygulamadım.

---

## GEÇMİŞ (Düzeltme 1; yalnızca tarihçe, güncel seçim değildir) — Düzeltme 1 (2026-11-29, kullanıcı kararı A; tasks/faz2-uzman-secim-duzeltme1.md)
Kaynak: reports/degerlendirme-faz2-uzman-secim.md (RED, tur 1/2): önceki seçimde yüksek katman sıkı kümeler, orta/düşük dağınıktı; "en yakın komşu yakınsa yüksek" kuralının AUC'si 0,943 / 1,000 / 0,947 idi; düşük katman neredeyse boş hücrelerdi.

Yeni seçim kuralı (tools/uzman.py `katmanli_sec_v2`, seed 20261129):
- P = aday hücreler içinde nufus_10dk ≥ aday evren ortancası (1.979,4; kodla hesaplandı; P = 9.703 hücre, her formatta aynı).
- Seçilen TÜM 25 konum arasında en az 2.000 m (Haversine; katmanlar arası dahil).
- Yüksek (15): aday evrende sıra sırasıyla açgözlü, 2 km şartıyla ilk 15 ("2 km aralıklı en iyi 15"; "en yüksek 15" talebinin kullanıcı kararı A ile uygulanışı).
- Orta (5): P içinde, P'ye göre sıra yüzdeliği (0 = en yüksek skor, 1 = en düşük) 0,45–0,55 olanlardan rastgele.
- Düşük (5): P içinde, P yüzdeliği ≥ 0,90 (P'nin en düşük %10'u) olanlardan rastgele. Önceki "son %10 + grup ortancası" kuralı kaldırıldı.
- Seçim sırası yüksek → orta → düşük; her adımda şart önceki tüm seçilmişlere göre.
- Harf ataması önceki kuralla aynen: seed 20261129 + k, |Spearman(harf sırası, sistem sırası)| < 0,10 olan ilk k.
- Düzeltmeler: yönergede "yaklaşık 210 m" (tutarlı; 175 m ifadesi hiçbir dosyada kalmadı); formların ilk satırı "Format: <İndirim marketi | Süpermarket | Mahalle marketi>", ikinci satır "Uzman kodu: Un"; anahtarda aday evren sırası ve P içi yüzdelik sütunları.

### SIZINTI ÖLÇÜMÜ: HEDEF (AUC < 0,70) TUTMADI
Ölçüm: seçilen 25 konumda her konumun diğer 24 konuma en yakın mesafesi; "en yakın komşu mesafesi küçükse yüksek" kuralının yüksek-vs-diğer AUC'si (Mann-Whitney, değerlendiricinin tanımı). Komut: `python tools/uzman_calistir.py`; ham çıktı models/uzman-sizinti.json.

| format | mesafe eşiği | AUC (en yakın komşu) | yüksek katmanın en büyük sırası | en yakın komşu ortancası, m (yüksek / orta / düşük) | 10 dk nüfus AUC (bilgi) | nufus_10dk ortancası (yüksek / orta / düşük) |
|---|---|---|---|---|---|---|
| indirim | 2 km (kullanılan) | 0,897 | 187 | 2.827 / 8.321 / 4.067 | 1,000 | 48.402 / 13.280 / 2.763 |
| indirim | 3 km (yalnızca ölçüm) | 0,837 | 289 | 3.512 / 5.325 / 4.138 | 1,000 | 45.308 / 13.280 / 2.763 |
| supermarket | 2 km (kullanılan) | 0,927 | 169 | 2.417 / 6.543 / 8.096 | 1,000 | 47.057 / 14.616 / 2.794 |
| supermarket | 3 km (yalnızca ölçüm) | 0,873 | 218 | 3.506 / 4.786 / 6.543 | 1,000 | 46.382 / 12.294 / 2.794 |
| mahalle_market | 2 km (kullanılan) | 0,783 | 198 | 2.438 / 5.323 / 5.615 | 0,987 | 39.341 / 12.243 / 2.959 |
| mahalle_market | 3 km (yalnızca ölçüm) | 0,790 | 248 | 3.506 / 6.469 / 5.615 | 0,953 | 37.082 / 12.243 / 2.763 |

Sonuç: hedef AUC < 0,70 ne 2 km ne 3 km ile tutuyor (en düşük 0,783). 3 km'nin üstüne ÇIKILMADI; görev kuralı gereği durulup yöneticiye bildiriliyor. Üretilen dosyalar 2 km seçimiyle yazıldı (kullanıcı kararı A'nın temel değeri); 3 km seçimi dosyalara YAZILMADI, yalnızca ölçüldü. Önceki (500 m) AUC 0,943 / 1,000 / 0,947 idi, yani sızıntı azaldı ama gitmedi. Yüksek katman hâlâ daha sık/yakın (yoğun bölgelerde 2–3,5 km), orta/düşük şehre dağılmış; 25 nokta ile AUC'nin standart hatası büyüktür (tek seed). Olası yollar (karar yöneticide/kullanıcıda; uygulanmadı): orta/düşük konumları da en yakın komşu mesafesi yüksek katmanınkine benzeyecek şekilde seçmek (mesafe eşleştirmeli seçim), ya da sızıntıyı bilerek kabul edip Bilinmeyenler'de tutmak.

10 dk nüfus AUC'si (bilgi): yüksek katman nüfus bakımından orta ve düşükten neredeyse tam ayrışıyor (AUC 0,95–1,00). Uzman haritada nüfusu gri tonda göreceği için bu meşru bağlam bilgisidir; ancak katmanın nüfustan okunabilmesi de uzman uyumunu yapay yükseltebilir (nüfus ile değerlendirme ayrı düşünülmeli).

Harf ataması (k-yöntemi; seçimden bağımsız, 25 h3 kümesi aynı, kodla assert + models/uzman-secim.json ↔ anahtar karşılaştırması: True):

| format | k | ρ |
|---|---|---|
| indirim | 1 | 0,0915 |
| supermarket | 0 | −0,0154 |
| mahalle_market | 0 | −0,0700 |

Atlanan aday sayısı (2 km şartı; yüksek / orta / düşük): indirim 172 / 0 / 0; supermarket 154 / 1 / 1; mahalle_market 183 / 1 / 0.

pytest: `python -m pytest -q` → 100 passed (tests/test_uzman.py: P kümesi ve P-yüzdeliği, 2 km şartlı seçim, en yakın komşu, AUC, harf ataması, tekrarlanabilirlik; sentetik veriyle).
Sızıntı metin kontrolü yeniden çalıştırıldı: 0 ihlal (skor, katman, yüksek/orta/düşük, bileşen, sıra*, h3 kimlikleri ve deseni; izinli: "sıralayın", "sıralama", "sirasi").

Not: Harita girdisi models/uzman-secim.json yeni seçimle değişti; haritalar yeniden çizilmeli (veri-ajani). Zip yok.

## Durum (güncel)
Seçim son durumdadır: indirim Adım 0 j = 6, mahalle_market Adım 0 j = 2, supermarket Adım 3 j = 18 (kullanıcı kararı; hedef kıl payı tutmadı). Yukarıdaki "SON DURUM" bölümü güncel sonuçların kaynağıdır; "GEÇMİŞ" başlıklı bölümler tarihçedir. Paket dışarı gönderilmedi; uzmanları ve gönderimi kullanıcı yönetir. Değerlendirici KABUL verdi (reports/degerlendirme-faz2-uzman-secim.md, tur 2); "başarılı" kararı değerlendirici ve kullanıcıya aittir. Haritalar ve zip ayrı görevdir.

## Girdi
models/skor_<format>.parquet (±%20, değiştirilmedi), features/h3_ozellikler.parquet (nufus_10dk, yalnızca okundu). Kurallar: tasks/faz2-uzman-paketi.md (değiştirilmedi), tasks/faz2-uzman-secim.md, tasks/faz2-uzman-secim-duzeltme1.md, tasks/faz2-uzman-secim-duzeltme2.md (Revizyon ve Revizyon 2 dahil).

## Çıktı
- models/uzman-secim.json (format → harf, h3, lat, lng; skor/sıra/katman yok; yalnızca harita girdisi)
- reports/uzman-paketi/<format>/uzman-paketi.md ve uzman-formu-1..5.csv (UTF-8 BOM; "Format: …", "Uzman kodu: U1..U5"; harf, uzman_sirasi, not); harita PNG'leri veri-ajanı tarafından aynı klasörlere yazılır
- reports/uzman-anahtar.md ve models/uzman-anahtar.json (UZMANA GİTMEZ; paket klasörlerinin dışında; format başına adım, j, AUC*, aday evren sırası ve B/P içi yüzdelik dahil), models/uzman-sizinti.json, models/uzman-duzeltme2-tani.json
- tools/uzman.py, tools/uzman_calistir.py, tools/uzman_duzeltme2_tani.py, tests/test_uzman.py

## Ne yapıldı
Seçim (güncel kural, ayrıntı "SON DURUM" ve "GEÇMİŞ" bölümlerinde): yüksek 15 = aday evrende sıra sırasıyla 2 km aralıklı açgözlü; orta ve düşük 5'er konum = yüksek katmanın nufus_10dk p10–p90 (Adım 0) ya da p5–p95 (Adım 3) bandındaki B hücreleri içinden; seed 20261129 + j; AUC* (yön bağımsız) ile ilk uygun j. Harf ataması: seed 20261129 + k, |ρ| < 0,10 olan ilk k (format başına k = 0). Yönerge format adıyla yazıldı ("yeni bir İNDİRİM MARKETİ / SÜPERMARKET / MAHALLE MARKETİ açmak için"); ciro/satış istenmiyor; semt/mahalle adı yazılmadı; her harf için enlem, boylam (5 ondalık), Google Maps bağlantısı; PNG'lere göreli bağlantı. Hücre kenarı yaklaşık 210 m (2.000 örnek res-9 hücresi, Haversine ortalama 211,7 m).

## Bilinmeyenler ve riskler
- AUC* değerleri İYİMSERDİR: format başına j = 0…19 arasından düşük değer veren seçildi. AUC* j'ye göre geniş oynuyor (uygulanabilir j'ler üzerinde, models/uzman-duzeltme2-tani.json'dan kodla):

| format | adım | uygulanabilir j | AUC* en yakın komşu (min–maks) | AUC* nüfus (min–maks) | seçilen j'de (nn / nüfus) |
|---|---|---|---|---|---|
| indirim | 0 | 6 | 0,547–0,713 | 0,667–0,753 | 0,660 / 0,667 |
| supermarket | 3 | 20 | 0,667–1,000 | 0,600–0,773 | 0,707 / 0,713 |
| mahalle_market | 0 | 20 | 0,510–0,793 | 0,613–0,833 | 0,570 / 0,613 |

- 25 noktayla (15 yüksek, 10 diğer) AUC* tahmininin belirsizliği büyüktür; supermarket'te 0,707 ile 0,70 hedefi arasındaki fark anlamlı değildir (hedef "tutmadı" ile "tuttu" ayrımı gürültü içinde).
- Supermarket'te orta/düşük konumlar birbirine 1,3 km'ye kadar yaklaşıyor (en küçük çift 1.304 m; Adım 3 kuralı orta/düşük arasında ≥ 1 km). Ham (tek yönlü) en yakın komşu AUC'si 0,293: yüksek katman diğerlerinden daha UZAKTA durma eğilimindedir (ters yönlü ipucu; AUC* bunu 0,707 olarak gösterir). İndirim ham 0,340, mahalle_market ham 0,570.
- "Düşük" katman yalnızca B bandına göre düşüktür (indirim ve mahalle_market'te orta/düşük konumlar yüksek katmanla benzer nüfuslu hücrelerdir; şehirdeki en kötü konumlar değildir). Aday evren sıra aralıkları: indirim orta 551–642, düşük 3.336–4.167; supermarket orta 969–1.458, düşük 3.494–4.004; mahalle_market orta 1.907–2.107, düşük 4.698–6.668.
- Yüksek katman "en yüksek 15" değil, "2 km aralıklı en iyi 15"tir (en büyük aday evren sırası: indirim 187, supermarket 169, mahalle_market 198).
- Katman oranı (15/5/5) uzmanın tahminine ipucu verebilir; pakette yazılmadı. Nüfus gri tonlu haritada görünecek; katman nüfustan ve konumdan kısmen okunabilir (yukarıdaki AUC* değerleri).
- Harf ρ küçük (|ρ| < 0,10) olması sızıntı olmadığının kanıtı değildir; yalnızca harf sırasının sistem sırasını sızdırmamasını sağlar.
- Supermarket paketinde hedef kıl payı tutmadı; bu paketten elde edilecek uzman uyumu yapay yüksek olabilir (uyarı anahtarda ve bu raporda; pakete yazılmadı).
- Konumlar H3 hücre merkezleridir; uzmanlar hücre içinde farklı noktaları düşünebilir. Google Maps bağlantıları dış servistir.
- Formlar üç formatta yalnızca "Format:" satırıyla ayrışır; klasör/zip adlarıyla da ayırın.
- Zip henüz yok (ayrı görev). Uzman görüşü yalnızca küçük bir makullük kontrolüdür, kanıt değildir.
- Skor ağırlıkları uzman görüşü değildir, kalibre edilmedi; alfa kalibre edilmedi (reports/model-skor.md).
