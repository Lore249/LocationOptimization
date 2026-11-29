# Düzeltme 1 (faz2-harita, madde 1-3)

Neden: ilk-20 sıra numaraları şehir ölçeğinde ve yakın görünümde üst üste biniyor. Çözüm: tools/harita.py cok_panel_yakin ile her format için 20 panelli görünüm (yaricap_m = 1000, sutun = 5; panel başlığı yalnızca sıra numarası; arka plan skor gri, arka_etiket "fırsat skoru"). Dönüş: panel = 20 (üç formatta).

Yeni PNG'ler (python ile ölçüldü; imza doğru):
| PNG | piksel | bayt | benzersiz renk |
|---|---|---|---|
| reports/harita_ilk20_indirim_paneller_istanbul_2025.png | 2212 x 1679 | 421994 | 1002 |
| reports/harita_ilk20_supermarket_paneller_istanbul_2025.png | 2212 x 1679 | 424832 | 995 |
| reports/harita_ilk20_mahalle_market_paneller_istanbul_2025.png | 2212 x 1679 | 424038 | 999 |

Panel PNG'leri Read ile görsel olarak incelendi: üç dosyada da 1-20 numaralarının hepsi okunur (panel başlığı ve hücre içi etiket).

Not: "ilk-20" ve "ilk-20 yakın" PNG'lerinde etiketler üst üste binebilir; sıra numaraları için _paneller PNG'sine ve aşağıdaki tablolara bakın.

## Görsel inceleme (15 PNG, Read ile)
- Skor haritaları (3) ve belirsizlik haritaları (3): görünür çizim hatası yok; etiket içermez. Belirsizlik haritalarının renk ölçeği formatlar arasında farklıdır (maks 1249 / 1231 / 2680).
- İlk-20 haritalarında okunamayan / birleşen / görünmeyen etiketler (gözle, sıra numarası olarak):
  - indirim, tam harita: okunur 13, 15, 17, 18, 20; kısmen örtülü 11, 14, 16; okunmayan 1-10, 12, 19 (örtülü ya da kümede).
  - indirim, yakın: değerlendiricinin bulguları (2+1 "21", 20+19 "209", 18+12 "182") yeniden görüldü; kümelerdeki diğer etiketler de kısmen örtülü.
  - supermarket, tam harita: okunur 14, 18, 20; kısmen örtülü 17; okunmayan 1-13, 15, 16, 19.
  - supermarket, yakın: okunur 3, 4, 6, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20; birleşen/örtülü 1, 2, 5, 7, 11 ("112", "18"+"7", "5" kısmen).
  - mahalle_market, tam harita: okunur 11, 12, 16, 17, 19, 20; kümede örtülü 13, 14, 15, 18; okunmayan 1-10.
  - mahalle_market, yakın: okunur 10, 11, 12, 13, 14, 16, 17, 18, 19, 20; kısmen örtülü 7, 8, 15; 1. sıra "20" etiketinin altında görünmüyor; 2-6 ve 9 ayırt edilemedi.
  (Bu liste gözle yapılmıştır; kesinlik için _paneller PNG'si kullanılmalıdır.)

## İlk 20 hücre tabloları (models/skor_<format>.parquet, python)

### indirim
| sira | h3 | lat | lng | sira_p5 | sira_p95 | ayirt_edilemez |
|---|---|---|---|---|---|---|
| 1 | 891ec91114fffff | 41.038003 | 28.861028 | 1.0 | 6.0 | False |
| 2 | 891ec91114bffff | 41.038347 | 28.856625 | 1.0 | 4.0 | False |
| 3 | 891ec911187ffff | 41.054184 | 28.871795 | 1.0 | 6.0 | False |
| 4 | 891ec9113b3ffff | 41.035363 | 28.858501 | 2.0 | 6.0 | False |
| 5 | 891ec911183ffff | 41.054528 | 28.867391 | 2.0 | 8.0 | False |
| 6 | 891ec911a2bffff | 40.997822 | 28.902999 | 2.0 | 8.0 | False |
| 7 | 891ec9c5e2fffff | 41.035098 | 28.678504 | 4.0 | 13.0 | False |
| 8 | 891ec9111abffff | 41.048216 | 28.875545 | 6.0 | 13.049999999999955 | False |
| 9 | 891ec911a23ffff | 41.000462 | 28.905527 | 7.0 | 19.0 | False |
| 10 | 891ec9113b7ffff | 41.035019 | 28.862904 | 8.0 | 17.0 | False |
| 11 | 891ec903493ffff | 40.994837 | 28.904872 | 7.0 | 23.0 | True |
| 12 | 891ec9111bbffff | 41.051200 | 28.873670 | 8.0 | 20.0 | False |
| 13 | 891ec911a3bffff | 41.000808 | 28.901126 | 10.0 | 25.0 | True |
| 14 | 891ec911193ffff | 41.057512 | 28.865515 | 10.0 | 24.0 | True |
| 15 | 891ec9113a3ffff | 41.032379 | 28.860376 | 11.0 | 28.0 | True |
| 16 | 891ec91ac67ffff | 41.000004 | 28.838856 | 11.0 | 25.0 | True |
| 17 | 891ec9c5a97ffff | 41.032117 | 28.680386 | 9.0 | 27.0 | True |
| 18 | 891ec91118fffff | 41.051545 | 28.869266 | 11.0 | 27.0 | True |
| 19 | 891ec91acc7ffff | 41.012284 | 28.826951 | 12.0 | 24.0 | True |
| 20 | 891ec91acc3ffff | 41.012627 | 28.822549 | 13.0 | 26.0 | True |

### supermarket
| sira | h3 | lat | lng | sira_p5 | sira_p95 | ayirt_edilemez |
|---|---|---|---|---|---|---|
| 1 | 891ec910c2fffff | 41.071336 | 28.978233 | 1.0 | 1.0 | False |
| 2 | 891ec911e97ffff | 41.036280 | 28.883043 | 2.0 | 5.0 | False |
| 3 | 891ec910d5bffff | 41.070987 | 28.982636 | 2.0 | 7.0 | False |
| 4 | 891ec910cafffff | 41.079941 | 28.977021 | 3.0 | 6.0 | False |
| 5 | 891ec911c4bffff | 41.035935 | 28.887446 | 3.0 | 6.0 | False |
| 6 | 891ec910c2bffff | 41.071684 | 28.973829 | 3.0 | 8.0 | False |
| 7 | 891ec911c5bffff | 41.038919 | 28.885572 | 5.0 | 8.0 | False |
| 8 | 891ec91ad07ffff | 41.006208 | 28.868444 | 8.0 | 13.0 | False |
| 9 | 891ec910dcbffff | 41.076608 | 28.983296 | 5.0 | 14.0 | False |
| 10 | 891ec91adabffff | 41.008848 | 28.870971 | 9.0 | 15.0 | False |
| 11 | 891ec911e93ffff | 41.036625 | 28.878641 | 9.0 | 19.0 | False |
| 12 | 891ec910c27ffff | 41.073972 | 28.980764 | 9.0 | 20.0 | False |
| 13 | 891ec910893ffff | 41.068700 | 28.975701 | 8.0 | 28.0 | True |
| 14 | 891ec910c33ffff | 41.077305 | 28.974489 | 9.0 | 25.0 | True |
| 15 | 891ec911e83ffff | 41.033640 | 28.880515 | 11.0 | 26.0 | True |
| 16 | 891ec911e47ffff | 41.019753 | 28.876680 | 13.0 | 21.0 | True |
| 17 | 891ec91ad0fffff | 41.003567 | 28.865917 | 10.950000000000003 | 27.0 | True |
| 18 | 891ec91112fffff | 41.039264 | 28.881169 | 12.0 | 28.0 | True |
| 19 | 891ec91adb3ffff | 41.014473 | 28.871624 | 14.0 | 24.0 | True |
| 20 | 891ec911e4fffff | 41.017113 | 28.874152 | 15.0 | 23.0 | True |

### mahalle_market
| sira | h3 | lat | lng | sira_p5 | sira_p95 | ayirt_edilemez |
|---|---|---|---|---|---|---|
| 1 | 891ec9c5317ffff | 41.046735 | 28.637605 | 1.0 | 4.0 | False |
| 2 | 891ec911ad7ffff | 41.010454 | 28.886704 | 1.0 | 12.049999999999955 | False |
| 3 | 891ec911ad3ffff | 41.010799 | 28.882302 | 2.0 | 13.0 | False |
| 4 | 891ec911e6fffff | 41.013438 | 28.884830 | 3.0 | 17.0 | False |
| 5 | 891ec911a9bffff | 41.013093 | 28.889231 | 5.0 | 19.0 | False |
| 6 | 891ec9c53bbffff | 41.049380 | 28.640128 | 2.0 | 64.0 | True |
| 7 | 891ec911607ffff | 41.050386 | 28.811361 | 6.0 | 17.0 | False |
| 8 | 891ec911887ffff | 41.030876 | 28.915734 | 6.0 | 23.0 | True |
| 9 | 891ec911e63ffff | 41.016423 | 28.882956 | 7.0 | 25.049999999999955 | True |
| 10 | 891ec911e73ffff | 41.019408 | 28.881082 | 6.0 | 29.0 | True |
| 11 | 891ec91163bffff | 41.047403 | 28.813238 | 8.0 | 20.0 | False |
| 12 | 891ec91b677ffff | 40.975504 | 28.678378 | 2.0 | 93.09999999999991 | True |
| 13 | 891ec91120bffff | 41.027204 | 28.817569 | 11.0 | 26.0 | True |
| 14 | 891ec911ac3ffff | 41.007814 | 28.884176 | 10.0 | 31.0 | True |
| 15 | 891ec91adb7ffff | 41.014128 | 28.876026 | 8.0 | 38.0 | True |
| 16 | 891ec91a1b7ffff | 41.018938 | 28.814393 | 10.0 | 39.049999999999955 | True |
| 17 | 891ec9118bbffff | 41.027891 | 28.917607 | 14.0 | 24.0 | True |
| 18 | 891ec911e6bffff | 41.013783 | 28.880428 | 11.0 | 34.0 | True |
| 19 | 891ec911aabffff | 41.006432 | 28.901781 | 11.0 | 36.0 | True |
| 20 | 891ec9c53b3ffff | 41.052025 | 28.642651 | 3.0 | 101.0 | True |

## Bilinmeyenler ve riskler (Düzeltme 1)
- Şehir ölçeğindeki haritalar yalnızca genel konumu gösterir; belirsizlik haritalarının renk ölçeği formatlar arasında farklıdır (maks 1.249 / 1.231 / 2.680).
- Okunamayan etiket listesi gözle hazırlandı; araç etiket çakışmasını raporlamıyor.
- Araç ayırt_edilemez hücreleri ayrı işaretlemiyor; sütun tablolarda var.
- Uzman paketi haritaları (madde 4-5) hâlâ bekliyor.

---
# Önceki rapor (ilk tur)
# Veri raporu: faz2-harita (skor haritaları, madde 1-3)

## Durum
Madde 1-3 tamamlandı (3 format x 4 PNG = 12 PNG). Madde 4-5 (uzman paketi haritaları) görev gereği YAPILMADI (uzman seçimi kesinleşene kadar bekliyor).

## Girdi dosyaları
- models/skor_indirim.parquet, models/skor_supermarket.parquet, models/skor_mahalle_market.parquet (her biri 19405 aday hücre)
- tools/harita.py (hucre_haritasi, vurgulu_harita; değiştirilmedi)
- Çalıştırma betiği (yalnızca araç fonksiyonlarını çağırır, kendi çizim kodu yok): scratchpad harita_calistir.py

## Çıktı dosyaları
reports/ altında, her format (indirim, supermarket, mahalle_market) için:
- harita_firsat_skoru_<format>_istanbul_2025.png
- harita_ilk20_<format>_istanbul_2025.png
- harita_ilk20_<format>_yakin_istanbul_2025.png
- harita_siralama_belirsizligi_<format>_istanbul_2025.png
- reports/veri-faz2-harita.md (bu dosya)

## Ne yapıldı
- Madde 1: hucre_haritasi, değer = skor, kenar otomatik 0 (dönüş: kenar 0).
- Madde 2: vurgulu_harita; arka plan skor (gri), arka_etiket="fırsat skoru"; vurgu = sira 1-20, etiket = sıra numarası. Yakın görünüm: kapsam = ilk-20 hücre merkezlerinin sınırlayıcı kutusu + 0.02 derece pay (batı, güney, doğu, kuzey; aşağıda).
- Madde 3: hucre_haritasi, değer = sira_p95 - sira_p5 (python ile hesaplandı), kenar 0.
- Araç ayırt_edilemez hücreleri ayrı işaretlemeyi desteklemiyor; haritalarda bu hücreler diğer vurgularla aynı görünür. Ayırt_edilemez olan ilk-20 sıra numaraları:
  - indirim: 11, 13, 14, 15, 16, 17, 18, 19, 20
  - supermarket: 13, 14, 15, 16, 17, 18, 19, 20
  - mahalle_market: 6, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 20
- sira_p95 - sira_p5 genişliği (min / ortalama / maks): indirim 0.0 / 274.4462586962121 / 1249.1499999999996; supermarket 0.0 / 321.0504972945115 / 1230.6499999999978; mahalle_market 0.0 / 544.5313913939704 / 2679.7.
- Yakın görünüm kapsamları: indirim [28.6585, 40.97484, 28.92553, 41.07751]; supermarket [28.84592, 40.98357, 29.0033, 41.09994]; mahalle_market [28.61761, 40.9555, 28.93761, 41.07202].

## Doğrulama (python; PIL)
Tüm PNG'lerde dosya imzası doğru. Çizilen hücre sayısı: hucre_haritasi çağrılarında tüm 19405 hücre girdi olarak verildi (pencere yok, disarida_kalan boş); kaynak aday sayısı 19405. vurgulu_harita çağrılarında arka plan 19405 hücre verildi.
Vurgu: üç formatta da ilk-20 vurgunun 20'si çizildi (ilk20 ve yakın görünüm), disarida_kalan boş.
| PNG | piksel (en x boy) | bayt | benzersiz renk |
|---|---|---|---|
| reports/harita_firsat_skoru_indirim_istanbul_2025.png | 900 x 677 | 553312 | 45462 |
| reports/harita_ilk20_indirim_istanbul_2025.png | 929 x 677 | 235197 | 272 |
| reports/harita_ilk20_indirim_yakin_istanbul_2025.png | 929 x 677 | 160295 | 888 |
| reports/harita_siralama_belirsizligi_indirim_istanbul_2025.png | 919 x 689 | 551877 | 33809 |
| reports/harita_firsat_skoru_supermarket_istanbul_2025.png | 900 x 680 | 555702 | 45143 |
| reports/harita_ilk20_supermarket_istanbul_2025.png | 929 x 680 | 235129 | 257 |
| reports/harita_ilk20_supermarket_yakin_istanbul_2025.png | 929 x 790 | 198593 | 1135 |
| reports/harita_siralama_belirsizligi_supermarket_istanbul_2025.png | 919 x 689 | 559150 | 38940 |
| reports/harita_firsat_skoru_mahalle_market_istanbul_2025.png | 900 x 676 | 555250 | 45272 |
| reports/harita_ilk20_mahalle_market_istanbul_2025.png | 929 x 676 | 237530 | 282 |
| reports/harita_ilk20_mahalle_market_yakin_istanbul_2025.png | 929 x 676 | 156548 | 641 |
| reports/harita_siralama_belirsizligi_mahalle_market_istanbul_2025.png | 919 x 689 | 547708 | 31488 |

## Bilinmeyenler ve riskler
- Araç ayırt_edilemez hücreleri ayrı işaretleyemiyor (liste yukarıda).
- Yakın görünümde de bitişik hücrelerin sıra etiketleri üst üste biniyor (indirim yakın görünümü görsel olarak kontrol edildi; örn. 9/20, 14/18 çevresi); diğer yakın görünümler görsel olarak kontrol edilmedi.
- hucre_haritasi'nın renk çubuğunun etiketi yok; ölçüt başlıkta yazıyor. Renk ölçeği min-maks otomatik.
- Çizim, çizim aracı hücre sayısını doğrudan dönmediği için girdi uzunluğundan doğrulandı (dönüş değerinde çizilen sayısı yok).
- Madde 4-5 bekliyor.
