# Rapor: model-skor (Faz 2, format başına fırsat skoru)

## Revizyon 1 (2026-11-29, kullanıcının skor talebi; tasks/faz2-skor-revizyon1.md)
- Temel ağırlık oynatma ±%20 (her ağırlık × U(0,8; 1,2), toplam 1'e normalize, seed 20261129, 1.000 deneme). ±%50 sonuçları "eski duyarlılık" olarak aşağıda ve models/duyarlilik.json içinde (`eski_duyarlilik_pm50`) kalır. Tablolardaki sira_p5/p50/p95, p_ilk10, p_ilk20, ayirt_edilemez artık ±%20'ye göredir.
- Ağırlıklar: K9 ağırlıkları kullanıldı (0,35 / 0,15 / 0,10 / 0,15 / 0,25); EŞİT AĞIRLIK KULLANILMADI. Ağırlıklar uzman görüşü değildir, kalibre edilmedi.
- Talep ve arz alt skorları ayrı sütun: talep_skoru = (0,35 nufus + 0,15 isik + 0,10 poi) / 0,60; arz_skoru = (0,15 rakip yüzdeliği + 0,25 (1 − çekim yüzdeliği)) / 0,40 (arz yüksek = rakip çok, çekim düşük). Fırsat skoru K9 formülüdür (Σ ağırlık × bileşen, rakip negatif); ek formül yoktur.
- Hane sayısı verisi YOK, kullanılmadı. Işık verisi var, kullanıldı.
- SAPMA (kullanıcı talebi "Huff beklenen payı" ↔ uygulanan): temel skorda Huff bileşeni beklenen ÇEKİM (nüfus birimi, alfa 1,8; kalibre edilmedi). Gerekçe (tasks/faz2-kararlar.md K9 revizyonu): rakipsiz hücrelerde payda sadece kendi çekimi olduğundan pay 1'e bağlanıyor ve sıralama ayırt edemiyor. Pay ile sürüm duyarlılık olarak eklendi (pay_<format>_a18, features/huff.parquet ile h3'ten birleştirildi). Pay bileşeninin bağları (aday evren): indirim 7.961 benzersiz değer, en büyük bağ 11.445 hücre; süpermarket 11.175 / 8.231; mahalle market 17.433 / 1.973. Temel sıralama ile pay sürümü arasında Spearman indirim 0,931, süpermarket 0,922, mahalle market 0,929; ilk-20 örtüşmesi 0,05 / 0,00 / 0,20 (tablo aşağıda). İlk-20 listesi pay/çekim seçimine çok duyarlıdır; karar kullanıcının.
- Katkılar: katki_<bileşen> = ağırlık × normalize bileşen (rakip için ağırlık × (1 − yüzdelik)); Σ katkı = skor (çalıştırıcıda assert ile doğrulanır).
- İlçe / mahalle düzeyi: projede sınır verisi YOK; üretilmedi, ad uydurulmadı; reports/siralama_mahalle.csv üretilmedi. KULLANICI KARARI BEKLİYOR (sınır verisinin sağlanması).
- Harita üretilmedi.
- Yeni çıktılar: features/firsat_skoru.parquet (58.215 satır = 3 format × 19.405; uzun biçim), reports/siralama_h3.csv (58.215 veri satırı), models/skor_<format>.parquet güncellendi.
- Başarı ölçütü (ilk-20'den ortalama korunan hücre, ±%20, 20 üzerinden, ağırlık oynatma denemelerinde): indirim ortalama 17,42 (min 14, p5 16, ortanca 17); süpermarket 18,13 (14, 16, 18); mahalle market 16,17 (7, 11, 16). Bu yalnızca ağırlık oynatma içindeki kararlılıktır; yeterli olup olmadığına değerlendirici ve kullanıcı karar verir.

Ciro veya satış tahmini değildir; sıralama GÖRELİDİR. UYARILAR: ağırlıklar uzman görüşü değildir, kalibre edilmedi; Huff alfa (1,8) kalibre edilmedi.

## Durum
Skor, sıralama aralığı, duyarlılık ve bağ analizi üretildi. Değerlendirici denetimi bekliyor; "başarılı" kararı değerlendirici ve kullanıcıya aittir.

## Girdi
features/h3_ozellikler.parquet (aday == True: 19.405 hücre) ve duyarlılık için features/huff.parquet (yalnızca okundu). Kararlar: tasks/faz2-kararlar.md.

## Çıktı
models/agirliklar.json, models/skor_{indirim,supermarket,mahalle_market}.parquet (19.405 satır; h3, lat, lng, p_*, skor, sira, sira_p5/p50/p95, p_ilk10, p_ilk20, ayirt_edilemez, talep_skoru, arz_skoru, katki_*), models/duyarlilik.json, features/firsat_skoru.parquet, reports/siralama_h3.csv; tools/skor.py, tools/skor_calistir.py, tests/test_skor.py, `yuzdelik_sira` (tools/siralama.py).

## Ne yapıldı
- Bileşenler ve gerekçeler: nufus_10dk +0,35 (talebin temel ölçüsü; hane verisi yok); isik +0,15 (refah vekili, doğrulanmadı); poi_10dk +0,10 (hareketlilik vekili; çok çarpık, rakiple aynı kaynak); rakip_10dk_<format> −0,15 (aynı format arz baskısı, seyrek); cekim_<format>_a18 +0,25 (Huff beklenen çekim, nüfus birimi; yürüme nüfusuyla kısmen örtüşür).
- Normalizasyon: aday evren içinde yüzdelik sıra ((ort. sıra−1)/(n−1)); negatif yön 1−yüzdelik. Sıra 1 = en yüksek; bağlarda en küçük sıra.
- ayirt_edilemez: (temel sıra ≤ 20 ve p95 > 20) veya (sıra > 20 ve p5 ≤ 20), ±%20 aralığına göre.
- Komut: `python tools/skor_calistir.py` (±%50 sonuçları aynı çalıştırmada üretilir; ±%50 ayırt edilemez sayıları önceki oturumdakiyle aynı: 35 / 29 / 57).

## Sonuçlar

Ayırt edilemez hücre sayısı (±%20, temel): indirim 19, süpermarket 18, mahalle market 32 (19.405 içinde). Eski ±%50: 35 / 29 / 57. İlk-20 tablolarında "aralik" = sira_p5–sira_p95 (±%20); p_nufus..p_cekim bileşen yüzdelikleridir (p_rakip: 1−yüzdelik, yüksek = az rakip). Yorum yapılmadı.

### İlk-20: indirim

| sira | h3 | lat | lng | aralik | sira_p50 | p_ilk10 | p_ilk20 | ayirt_edilemez | talep_skoru | arz_skoru | p_nufus | p_isik | p_poi | p_rakip | p_cekim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 891ec91114fffff | 41.038 | 28.86103 | 1–6 | 2 | 1.0 | 1.0 | False | 0.98 | 0.19 | 1.0 | 0.93 | 0.98 | 0.53 | 0.98 |
| 2 | 891ec91114bffff | 41.03835 | 28.85663 | 1–4 | 2 | 1.0 | 1.0 | False | 0.98 | 0.19 | 0.99 | 0.95 | 0.98 | 0.53 | 0.98 |
| 3 | 891ec911187ffff | 41.05418 | 28.87179 | 1–6 | 3 | 1.0 | 1.0 | False | 0.97 | 0.18 | 1.0 | 0.97 | 0.89 | 0.53 | 0.99 |
| 4 | 891ec9113b3ffff | 41.03536 | 28.8585 | 2–6 | 4 | 1.0 | 1.0 | False | 0.98 | 0.2 | 0.99 | 0.96 | 0.99 | 0.53 | 0.97 |
| 5 | 891ec911183ffff | 41.05453 | 28.86739 | 2–8 | 5 | 0.99 | 1.0 | False | 0.97 | 0.18 | 1.0 | 0.96 | 0.88 | 0.53 | 1.0 |
| 6 | 891ec911a2bffff | 40.99782 | 28.903 | 2–8 | 6 | 0.99 | 1.0 | False | 0.98 | 0.2 | 0.97 | 0.98 | 0.98 | 0.53 | 0.97 |
| 7 | 891ec9c5e2fffff | 41.0351 | 28.6785 | 4–13 | 7 | 0.84 | 1.0 | False | 0.96 | 0.18 | 0.98 | 0.91 | 0.97 | 0.53 | 1.0 |
| 8 | 891ec9111abffff | 41.04822 | 28.87554 | 6–13 | 8 | 0.82 | 1.0 | False | 0.97 | 0.19 | 1.0 | 0.93 | 0.92 | 0.53 | 0.99 |
| 9 | 891ec911a23ffff | 41.00046 | 28.90553 | 7–19 | 10 | 0.65 | 0.96 | False | 0.98 | 0.2 | 0.98 | 0.98 | 0.98 | 0.53 | 0.96 |
| 10 | 891ec9113b7ffff | 41.03502 | 28.8629 | 8–17 | 10 | 0.54 | 0.99 | False | 0.98 | 0.2 | 0.99 | 0.95 | 0.98 | 0.53 | 0.96 |
| 11 | 891ec903493ffff | 40.99484 | 28.90487 | 7–23 | 11 | 0.46 | 0.92 | True | 0.98 | 0.2 | 0.97 | 0.98 | 0.98 | 0.53 | 0.97 |
| 12 | 891ec9111bbffff | 41.0512 | 28.87367 | 8–20 | 13 | 0.31 | 0.97 | False | 0.97 | 0.18 | 1.0 | 0.93 | 0.9 | 0.53 | 0.99 |
| 13 | 891ec911a3bffff | 41.00081 | 28.90113 | 10–25 | 14 | 0.07 | 0.83 | True | 0.97 | 0.2 | 0.98 | 0.97 | 0.97 | 0.53 | 0.97 |
| 14 | 891ec911193ffff | 41.05751 | 28.86552 | 10–24 | 16 | 0.17 | 0.8 | True | 0.96 | 0.18 | 1.0 | 0.93 | 0.89 | 0.53 | 0.99 |
| 15 | 891ec9113a3ffff | 41.03238 | 28.86038 | 11–28 | 16 | 0.02 | 0.68 | True | 0.98 | 0.21 | 0.99 | 0.96 | 0.98 | 0.53 | 0.96 |
| 16 | 891ec91ac67ffff | 41.0 | 28.83886 | 11–25 | 17 | 0.02 | 0.79 | True | 0.97 | 0.19 | 0.99 | 0.92 | 0.96 | 0.53 | 0.98 |
| 17 | 891ec9c5a97ffff | 41.03212 | 28.68039 | 9–27 | 18 | 0.08 | 0.66 | True | 0.96 | 0.18 | 0.98 | 0.91 | 0.97 | 0.53 | 1.0 |
| 18 | 891ec91118fffff | 41.05154 | 28.86927 | 11–27 | 19 | 0.02 | 0.6 | True | 0.96 | 0.18 | 1.0 | 0.93 | 0.88 | 0.53 | 1.0 |
| 19 | 891ec91acc7ffff | 41.01228 | 28.82695 | 12–24 | 19 | 0.0 | 0.63 | True | 0.96 | 0.18 | 0.99 | 0.92 | 0.92 | 0.53 | 1.0 |
| 20 | 891ec91acc3ffff | 41.01263 | 28.82255 | 13–26 | 20 | 0.01 | 0.59 | True | 0.96 | 0.18 | 0.97 | 0.95 | 0.94 | 0.53 | 1.0 |

### İlk-20: supermarket

| sira | h3 | lat | lng | aralik | sira_p50 | p_ilk10 | p_ilk20 | ayirt_edilemez | talep_skoru | arz_skoru | p_nufus | p_isik | p_poi | p_rakip | p_cekim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 891ec910c2fffff | 41.07134 | 28.97823 | 1–1 | 1 | 1.0 | 1.0 | False | 0.98 | 0.17 | 0.98 | 1.0 | 0.98 | 0.55 | 1.0 |
| 2 | 891ec911e97ffff | 41.03628 | 28.88304 | 2–5 | 2 | 1.0 | 1.0 | False | 0.98 | 0.17 | 1.0 | 0.95 | 0.97 | 0.55 | 0.99 |
| 3 | 891ec910d5bffff | 41.07099 | 28.98264 | 2–7 | 3 | 1.0 | 1.0 | False | 0.98 | 0.17 | 0.97 | 0.99 | 0.98 | 0.55 | 0.99 |
| 4 | 891ec910cafffff | 41.07994 | 28.97702 | 3–6 | 4 | 1.0 | 1.0 | False | 0.98 | 0.17 | 0.98 | 0.97 | 0.97 | 0.55 | 1.0 |
| 5 | 891ec911c4bffff | 41.03593 | 28.88745 | 3–6 | 5 | 1.0 | 1.0 | False | 0.98 | 0.18 | 0.99 | 0.97 | 0.96 | 0.55 | 0.99 |
| 6 | 891ec910c2bffff | 41.07168 | 28.97383 | 3–8 | 6 | 1.0 | 1.0 | False | 0.98 | 0.17 | 0.97 | 0.98 | 0.98 | 0.55 | 1.0 |
| 7 | 891ec911c5bffff | 41.03892 | 28.88557 | 5–8 | 7 | 1.0 | 1.0 | False | 0.98 | 0.18 | 0.99 | 0.97 | 0.96 | 0.55 | 0.98 |
| 8 | 891ec91ad07ffff | 41.00621 | 28.86844 | 8–13 | 9 | 0.75 | 1.0 | False | 0.98 | 0.18 | 0.99 | 0.97 | 0.97 | 0.55 | 0.97 |
| 9 | 891ec910dcbffff | 41.07661 | 28.9833 | 5–14 | 9 | 0.72 | 1.0 | False | 0.97 | 0.17 | 1.0 | 0.92 | 0.97 | 0.55 | 1.0 |
| 10 | 891ec91adabffff | 41.00885 | 28.87097 | 9–15 | 11 | 0.38 | 1.0 | False | 0.98 | 0.18 | 0.99 | 0.97 | 0.97 | 0.55 | 0.98 |
| 11 | 891ec911e93ffff | 41.03662 | 28.87864 | 9–19 | 11 | 0.4 | 0.98 | False | 0.97 | 0.17 | 1.0 | 0.92 | 0.97 | 0.55 | 0.99 |
| 12 | 891ec910c27ffff | 41.07397 | 28.98076 | 9–20 | 12 | 0.24 | 0.96 | False | 0.97 | 0.17 | 0.99 | 0.92 | 0.98 | 0.55 | 1.0 |
| 13 | 891ec910893ffff | 41.0687 | 28.9757 | 8–28 | 14 | 0.29 | 0.79 | True | 0.97 | 0.17 | 0.96 | 0.99 | 0.97 | 0.55 | 0.99 |
| 14 | 891ec910c33ffff | 41.0773 | 28.97449 | 9–25 | 14 | 0.15 | 0.8 | True | 0.97 | 0.17 | 0.97 | 0.97 | 0.97 | 0.55 | 1.0 |
| 15 | 891ec911e83ffff | 41.03364 | 28.88052 | 11–26 | 16 | 0.01 | 0.82 | True | 0.97 | 0.17 | 1.0 | 0.93 | 0.95 | 0.55 | 0.99 |
| 16 | 891ec911e47ffff | 41.01975 | 28.87668 | 13–21 | 16 | 0.0 | 0.93 | True | 0.98 | 0.18 | 0.99 | 0.95 | 0.98 | 0.55 | 0.98 |
| 17 | 891ec91ad0fffff | 41.00357 | 28.86592 | 11–27 | 18 | 0.05 | 0.72 | True | 0.98 | 0.19 | 0.99 | 0.97 | 0.98 | 0.55 | 0.97 |
| 18 | 891ec91112fffff | 41.03926 | 28.88117 | 12–28 | 18 | 0.0 | 0.69 | True | 0.97 | 0.18 | 1.0 | 0.92 | 0.96 | 0.55 | 0.99 |
| 19 | 891ec91adb3ffff | 41.01447 | 28.87162 | 14–24 | 18 | 0.0 | 0.71 | True | 0.98 | 0.18 | 0.99 | 0.93 | 0.99 | 0.55 | 0.98 |
| 20 | 891ec911e4fffff | 41.01711 | 28.87415 | 15–23 | 18 | 0.0 | 0.72 | True | 0.98 | 0.18 | 0.99 | 0.94 | 0.98 | 0.55 | 0.98 |

### İlk-20: mahalle_market

| sira | h3 | lat | lng | aralik | sira_p50 | p_ilk10 | p_ilk20 | ayirt_edilemez | talep_skoru | arz_skoru | p_nufus | p_isik | p_poi | p_rakip | p_cekim |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 891ec9c5317ffff | 41.04673 | 28.63761 | 1–4 | 1 | 0.99 | 1.0 | False | 0.84 | 0.1 | 0.89 | 0.82 | 0.71 | 0.75 | 0.99 |
| 2 | 891ec911ad7ffff | 41.01045 | 28.8867 | 1–12 | 2 | 0.92 | 1.0 | False | 0.97 | 0.32 | 0.97 | 0.94 | 0.99 | 0.2 | 0.97 |
| 3 | 891ec911ad3ffff | 41.0108 | 28.8823 | 2–13 | 3 | 0.92 | 1.0 | False | 0.96 | 0.32 | 0.96 | 0.96 | 0.99 | 0.22 | 0.96 |
| 4 | 891ec911e6fffff | 41.01344 | 28.88483 | 3–17 | 4 | 0.86 | 0.98 | False | 0.97 | 0.32 | 0.96 | 0.96 | 0.99 | 0.2 | 0.97 |
| 5 | 891ec911a9bffff | 41.01309 | 28.88923 | 5–19 | 5 | 0.79 | 0.96 | False | 0.96 | 0.32 | 0.96 | 0.94 | 0.99 | 0.2 | 0.97 |
| 6 | 891ec9c53bbffff | 41.04938 | 28.64013 | 2–64 | 8 | 0.55 | 0.7 | True | 0.81 | 0.1 | 0.87 | 0.74 | 0.7 | 0.75 | 0.99 |
| 7 | 891ec911607ffff | 41.05039 | 28.81136 | 6–17 | 9 | 0.63 | 1.0 | False | 0.94 | 0.29 | 0.95 | 0.94 | 0.9 | 0.31 | 0.95 |
| 8 | 891ec911887ffff | 41.03088 | 28.91573 | 6–23 | 10 | 0.6 | 0.9 | True | 0.95 | 0.31 | 0.95 | 0.94 | 0.97 | 0.22 | 0.97 |
| 9 | 891ec911e63ffff | 41.01642 | 28.88296 | 7–25 | 10 | 0.55 | 0.86 | True | 0.96 | 0.33 | 0.97 | 0.93 | 0.98 | 0.2 | 0.96 |
| 10 | 891ec911e73ffff | 41.01941 | 28.88108 | 6–29 | 10 | 0.52 | 0.82 | True | 0.97 | 0.33 | 0.98 | 0.93 | 0.98 | 0.17 | 0.97 |
| 11 | 891ec91163bffff | 41.0474 | 28.81324 | 8–20 | 12 | 0.3 | 0.96 | False | 0.94 | 0.3 | 0.95 | 0.96 | 0.92 | 0.31 | 0.93 |
| 12 | 891ec91b677ffff | 40.9755 | 28.67838 | 2–93 | 11 | 0.5 | 0.64 | True | 0.81 | 0.1 | 0.78 | 0.99 | 0.65 | 0.75 | 0.99 |
| 13 | 891ec91120bffff | 41.0272 | 28.81757 | 11–26 | 15 | 0.03 | 0.79 | True | 0.95 | 0.31 | 0.96 | 0.96 | 0.89 | 0.24 | 0.96 |
| 14 | 891ec911ac3ffff | 41.00781 | 28.88418 | 10–31 | 15 | 0.12 | 0.72 | True | 0.95 | 0.32 | 0.96 | 0.91 | 0.99 | 0.2 | 0.97 |
| 15 | 891ec91adb7ffff | 41.01413 | 28.87603 | 8–38 | 16 | 0.25 | 0.64 | True | 0.98 | 0.36 | 0.98 | 0.96 | 0.99 | 0.12 | 0.96 |
| 16 | 891ec91a1b7ffff | 41.01894 | 28.81439 | 10–39 | 16 | 0.06 | 0.7 | True | 0.89 | 0.22 | 0.89 | 0.91 | 0.85 | 0.46 | 0.97 |
| 17 | 891ec9118bbffff | 41.02789 | 28.91761 | 14–24 | 18 | 0.0 | 0.76 | True | 0.93 | 0.28 | 0.92 | 0.94 | 0.95 | 0.31 | 0.96 |
| 18 | 891ec911e6bffff | 41.01378 | 28.88043 | 11–34 | 17 | 0.02 | 0.65 | True | 0.97 | 0.35 | 0.97 | 0.96 | 0.99 | 0.2 | 0.93 |
| 19 | 891ec911aabffff | 41.00643 | 28.90178 | 11–36 | 19 | 0.02 | 0.59 | True | 0.97 | 0.34 | 0.96 | 0.98 | 0.97 | 0.17 | 0.95 |
| 20 | 891ec9c53b3ffff | 41.05202 | 28.64265 | 3–101 | 20 | 0.34 | 0.5 | True | 0.8 | 0.1 | 0.85 | 0.74 | 0.7 | 0.75 | 1.0 |

### Duyarlılık (temel sıralamayla)

| format | senaryo | spearman | ilk20_ortusme |
|---|---|---|---|
| indirim | nufus_5dk | 0.995 | 0.75 |
| indirim | alfa_1.5 | 1.0 | 1.0 |
| indirim | alfa_2.0 | 1.0 | 1.0 |
| indirim | pay_yerine_cekim | 0.931 | 0.05 |
| indirim | cikar_nufus | 0.991 | 0.15 |
| indirim | cikar_isik | 0.997 | 0.15 |
| indirim | cikar_poi | 0.999 | 0.45 |
| indirim | cikar_rakip | 0.997 | 0.95 |
| indirim | cikar_cekim | 0.994 | 0.45 |
| supermarket | nufus_5dk | 0.995 | 0.75 |
| supermarket | alfa_1.5 | 1.0 | 1.0 |
| supermarket | alfa_2.0 | 1.0 | 1.0 |
| supermarket | pay_yerine_cekim | 0.922 | 0.0 |
| supermarket | cikar_nufus | 0.987 | 0.3 |
| supermarket | cikar_isik | 0.996 | 0.45 |
| supermarket | cikar_poi | 0.999 | 0.7 |
| supermarket | cikar_rakip | 0.995 | 0.95 |
| supermarket | cikar_cekim | 0.994 | 0.55 |
| mahalle_market | nufus_5dk | 0.994 | 0.8 |
| mahalle_market | alfa_1.5 | 1.0 | 0.95 |
| mahalle_market | alfa_2.0 | 1.0 | 1.0 |
| mahalle_market | pay_yerine_cekim | 0.929 | 0.2 |
| mahalle_market | cikar_nufus | 0.952 | 0.05 |
| mahalle_market | cikar_isik | 0.993 | 0.15 |
| mahalle_market | cikar_poi | 0.996 | 0.4 |
| mahalle_market | cikar_rakip | 0.992 | 0.35 |
| mahalle_market | cikar_cekim | 0.973 | 0.75 |

### İlk-20'den korunan hücre (20 üzerinden) ve denemeler arası Spearman

| format | aralik | korunan_min | p5 | ortanca | ortalama | sp_min | sp_p5 | sp_ort | ayirt_edilemez |
|---|---|---|---|---|---|---|---|---|---|
| indirim | ±%20 (temel) | 14.0 | 16.0 | 17.0 | 17.42 | 0.9994 | 0.9996 | 0.9999 | 19 |
| indirim | ±%50 (eski) | 9.0 | 12.0 | 15.0 | 14.88 | 0.9952 | 0.9974 | 0.9991 | 35 |
| supermarket | ±%20 (temel) | 14.0 | 16.0 | 18.0 | 18.13 | 0.9991 | 0.9995 | 0.9998 | 18 |
| supermarket | ±%50 (eski) | 11.0 | 13.0 | 16.0 | 15.93 | 0.992 | 0.9962 | 0.9988 | 29 |
| mahalle_market | ±%20 (temel) | 7.0 | 11.0 | 16.0 | 16.17 | 0.9955 | 0.9979 | 0.9996 | 32 |
| mahalle_market | ±%50 (eski) | 2.0 | 4.0 | 13.0 | 11.96 | 0.9656 | 0.9857 | 0.9973 | 57 |

### Pay bileşeninin bağları (aday evren)

| format | pay_benzersiz | pay_en_buyuk_bag |
|---|---|---|
| indirim | 7961 | 11445 |
| supermarket | 11175 | 8231 |
| mahalle_market | 17433 | 1973 |

### Bağ analizi

| format | sutun | benzersiz | en_buyuk_bag | oran | sifir_orani |
|---|---|---|---|---|---|
| indirim | nufus_10dk | 19319 | 5 | 0.0 | 0.0 |
| indirim | isik | 14235 | 4 | 0.0 | 0.0 |
| indirim | poi_10dk | 1671 | 1929 | 0.099 | 0.099 |
| indirim | rakip_10dk_indirim | 8 | 18415 | 0.949 | 0.949 |
| indirim | cekim_indirim_a18 | 19336 | 12 | 0.001 | 0.0 |
| supermarket | nufus_10dk | 19319 | 5 | 0.0 | 0.0 |
| supermarket | isik | 14235 | 4 | 0.0 | 0.0 |
| supermarket | poi_10dk | 1671 | 1929 | 0.099 | 0.099 |
| supermarket | rakip_10dk_supermarket | 5 | 17352 | 0.894 | 0.894 |
| supermarket | cekim_supermarket_a18 | 19336 | 12 | 0.001 | 0.0 |
| mahalle_market | nufus_10dk | 19319 | 5 | 0.0 | 0.0 |
| mahalle_market | isik | 14235 | 4 | 0.0 | 0.0 |
| mahalle_market | poi_10dk | 1671 | 1929 | 0.099 | 0.099 |
| mahalle_market | rakip_10dk_mahalle_market | 63 | 9698 | 0.5 | 0.5 |
| mahalle_market | cekim_mahalle_market_a18 | 19363 | 5 | 0.0 | 0.0 |

Bağ analizi öne çıkan: rakip bileşeni pratikte var/yok'a dönüşüyor (indirim: 8 benzersiz değer, hücrelerin %94,9'u 0; süpermarket: 5 değer, %89,4'ü 0; mahalle market: 63 değer, %50,0'ı 0). poi_10dk %9,9 sıfır; nufus, isik ve çekim bileşenleri neredeyse bağsız.

## Doğrulama
- `python -m pytest -q`: 83 passed (±%20 oynatma, katkı toplamı = skor, alt skor, yuzdelik_sira, negatif yön, ayırt edilemez kuralı vb., sentetik veriyle).
- Kod kontrolü: katkı toplamı skora eşit (assert); firsat_skoru 3 × 19.405 satır; siralama_h3.csv 58.215 veri satırı.
- Bu bir makullük kontrolüdür; denetimli doğrulama yoktur (Faz 3).

Gözlemler (sayı, yorum değil):
- Alfa 1,5 / 2,0: Spearman 1,0; ilk-20 örtüşmesi 0,95–1,0. Alfa duyarlılığı bu veride neredeyse hiç bilgi vermiyor (çekim a18-a15 Spearman 0,998–0,99998).
- Çekim ile nufus_10dk Spearman'ı: indirim 0,939, süpermarket 0,932, mahalle market 0,776 (örtüşme; Faz 3 ablasyonunda ölçülecek).
- Mahalle market sıralaması en kararsız (±%20'de bile korunan hücre min 7).
- Bileşen çıkarma ön ablasyondur; Faz 3 ablasyonunun yerini tutmaz.

## Bilinmeyenler ve riskler
- Alfa kalibre edilmedi; ağırlıklar uzman görüşü değildir, kalibre edilmedi (uzman paketiyle sınanacak, K12). ±%20 aralığı kullanıcı talebidir; dar aralık sıralamayı olduğundan kararlı gösterebilir (±%50 ile karşılaştırın).
- Çekim ↔ pay seçimi ilk-20'yi çok değiştiriyor (örtüşme 0,00–0,20); esas alınacak olan kullanıcı kararı.
- İlçe/mahalle sınır verisi yok; kullanıcı kararı bekliyor.
- Yürüme kuş uçuşu (80 m/dk, dolaşım 1,3): Boğaz, köprü, yol ağı yok; kenar hücrelerinde değerler alt sınır.
- Işık ve POI vekilleri doğrulanmadı; poi_10dk çok çarpık.
- Döngüsellik: rakip ve POI aynı kaynak (Overture).
- Zincir "bilinmiyor" %37,7; format etiketi kategori kaynaklı, format atamaları hatalı olabilir.
- Kapalı mağazalar ayırt edilemiyor; rakip sayısı fazla olabilir.
- Hane verisi yok; nüfus vekil.
- Huff talebi hücre nüfusu, izokron nüfusu piksel tabanlı (çözünürlük farkı); çekim yürüme nüfusuyla kısmen örtüşür (çift sayım riski).
- Rakip bileşeni indirim ve süpermarkette fiilen var/yok; ağırlığı etkisiz kalabilir.
- Ayırt edilemezlik ve p_ilk20 yalnızca ağırlık oynatmayı kapsar; girdi hataları ve alfa/süre belirsizliğini kapsamaz.
- Zaman: tek tarihli girdiler (POI 2026-11-18); zaman sızıntısı ve güncellik doğrulanmadı.
- Bağlarda "en küçük sıra" kullanıldı; her formatta tam 20 hücre sira ≤ 20 çıktı.
- Her sıralama iddiası sıra aralığıyla okunmalıdır; ciro/satış çıkarımı yapılamaz.
