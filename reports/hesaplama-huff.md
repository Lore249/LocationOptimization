# hesaplama-huff

## Değişiklik: piksel tabanlı izokron
Görev: tasks/faz2-izokron-piksel.md (kullanıcı kararı A, 2026-11-29). Neden: hücre merkezli yöntemde 5 dk yarıçapı (307,7 m) komşu merkez mesafesinden (~362 m) küçük olduğundan `nufus_5dk` hücrenin kendi nüfusuna, 10 dk ise hücre + 6 komşuya indirgeniyordu (aşağıdaki "Ayrıklaştırma bulgusu").
- **Yöntem:** data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif (yalnızca okundu; nodata hariç 262345 geçerli piksel, toplam 16.423.820,92 kişi). Her pikselin merkezi nokta; her hücre merkezi için 5 dk (307,7 m) ve 10 dk (615,4 m) kuş uçuşu yarıçap içindeki (dahil) piksel değerleri `izokron.yaricap_toplami` ile toplandı (yardımcı: `izokron.raster_noktalari`, testli). Eşikler değişmedi (80 m/dk, dolaşım 1,3; kalibre edilmedi).
- **Çıktı:** features/izokron_nufus.parquet: h3, lat, lng, `nufus_5dk`, `nufus_10dk` (PİKSEL tabanlı, yeni temel) ve izlenebilirlik için `nufus_5dk_hucre`, `nufus_10dk_hucre` (eski, hücre merkezli). 40132 satır. features/huff.parquet DEĞİŞMEDİ (Huff talebi hücre nüfusuyla kalır).
- **Komut:** `cd tools && python izokron_piksel_calistir.py --ozet <ozet.json>`
- **Sağlama (kodla):** negatif 0; NaN 0; nufus_10dk < nufus_5dk ihlali 0; r = 1e7 m için toplam 16.423.820,92 (raster toplamı 16.423.820,92 ile aynı, 3 hücre için denendi); hücre sayısı 40132.
- **Daireye düşen geçerli piksel sayısı:** 5 dk: ortalama 16.7, ortanca 3, %95 47, maks 49 (tam dolu dairede teorik ≈ 46; maks 49 piksel merkezi ızgara hizasından gelir); 10 dk: ortalama 66.6, ortanca 30, %95 184, maks 188 (teorik ≈ 184). Ortalama ve ortancanın düşüklüğü, raster nodata pikselleri (deniz vb.) hariç tutulduğundandır; geçerli piksel sayısı 262345 / 720.000.
- **Raster/bbox kenarı:** merkezi raster sınırına 5 dk yarıçapından yakın hücre sayısı 828, 10 dk yarıçapından yakın olan 1559; bunlarda dairenin bbox dışı kalan kısmındaki nüfus sayılamaz, değerler eksik kalır (alt sınır).
- **Nüfus dağılımı (kişi):** piksel 5 dk ort. 1.044,5, ortanca 1,4, %95 6.825,0, maks 22.038,9; piksel 10 dk ort. 4.178,1, ortanca 26,1, %95 26.401,2, maks 81.653,0. Eski hücre merkezli 5 dk ortalaması 409,2, 10 dk 2.863,8. Toplam nüfus oranı 10 dk / 5 dk = 4.00 (eskiden 7,00; alan oranı 4'e yakın).
- **Karşılaştırma (tools/siralama.py):** piksel 5 dk vs 10 dk: Spearman 0.9507, ilk-20 örtüşmesi 0.75. Piksel 10 dk vs eski hücre 10 dk: Spearman 0.9922, ilk-20 0.95. Piksel 5 dk vs eski 5 dk: Spearman 0.9683, ilk-20 0.70. 10/5 oranı (5 dk > 0 olan 21858 hücre): ortanca 4.31, %5 1.97, %95 44.47. Yani 5 dk ve 10 dk artık farklı bilgi taşıyor.
- **Sınır:** yöntem sınırı (kuş uçuşu; Boğaz, köprü, otoyol, demiryolu, eğim yok; hız/katsayı kalibre edilmedi) aynen geçerli. Nüfus pikseli WorldPop modellemesidir (yaklaşık). Aşağıdaki "Doğrulama" bölümündeki 5 dk / 10 dk tablosu ve ayrıklaştırma bulgusu ESKİ hücre merkezli değerlere aittir (tarihçe).
- **Gerçek pytest:** `70 passed in 4.17s`.

## Durum
Tamamlandı (denetim bekliyor; izokron piksel tabanlı güncellendi). Araçlar testli; gerçek veri üzerinde çalıştırıldı; iki özellik tablosu üretildi. Skor veya sıralama önerisi değildir; ciro/satış yoktur.

## UYARILAR (zorunlu)
- **alfa kalibre edilmedi.** 1,5 / 1,8 / 2,0 varsayılan duyarlılık değerleridir (temel 1,8); şube/ciro verisi olmadığı için kalibrasyon mümkün değil.
- **İzokron yöntemi sınırı:** mesafe kuş uçuşudur (haversine). Köprü, otoyol, Boğaz, demiryolu, eğim gibi engeller ve yol ağı hesaba katılmaz. Yürüme hızı (80 m/dk) ve dolaşım katsayısı (1,3) kalibre edilmedi. Boğaz'ın iki yakası arasındaki kuş uçuşu yakınlık gerçek yürüme erişimi değildir.
- **Varsayılan parametreler (kullanıcı onayladı, 2026-11-29; tasks/faz2-kararlar.md; kalibre edilmedi):** d_max = 1.500 m (talep hücresi - mağaza etki mesafesi); d_min = 50 m (alttan kırpma); tüm mağazaların ve yeni mağazanın çekiciliği = 1,0; toptan noktalar (nokta_turu = toptan, 55 nokta) rakip sayılmaz; yürüme hızı 80 m/dk; dolaşım katsayısı 1,3; üç formatın ayrı ayrı rekabeti (yönetici yorumu).
- **(Eski hücre merkezli yöntem) 5 dk izokron = yalnızca hücrenin kendisi** (eşik 307,7 m < en yakın komşu mesafesi ~362 m); 10 dk = hücre + 6 komşu (bkz. Doğrulama).
- `beklenen_cekim` nüfus birimidir (kişi), ciro/satış değildir; `beklenen_pay` orandır.

## Girdi
- data/islenmis/h3_istanbul.parquet (40132 hücre; yalnızca h3, lat, lng, nufus okundu; toplam nüfus 16423820.9).
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (yalnızca format, nokta_turu, lat, lon okundu).
- tools/huff.py `huff_olasiliklari` (değiştirilmedi).

## Çıktı
- tools/mesafe.py, tools/izokron.py, tools/huff_aday.py, tools/siralama.py; testleri tests/test_mesafe.py, test_izokron.py, test_huff_aday.py, test_siralama.py.
- tools/huff_calistir.py (gerçek veri çalıştırıcısı; yeniden üretim için).
- features/izokron_nufus.parquet: h3, lat, lng, nufus_5dk, nufus_10dk (piksel tabanlı), nufus_5dk_hucre, nufus_10dk_hucre (eski) (40132 satır).
- features/huff.parquet: h3, lat, lng; her format (indirim, supermarket, mahalle_market) x alfa (a15, a18, a20) için `cekim_<format>_<alfa>` ve `pay_<format>_<alfa>`; her format için `rakip_<format>` (aday hücre merkezinden d_max içindeki rakip sayısı). 40132 satır.
- Yeniden üretim: `cd tools && python huff_calistir.py --ozet <ozet.json>` (yaklaşık 15 sn).

## Ne yapıldı
- Eşikler kodla (`yurume_esigi_m`): 5 dk = 307.7 m, 10 dk = 615.4 m (dakika x 80 / 1,3).
- İzokron nüfusu (GÜNCEL, piksel tabanlı): WorldPop 100 m piksel merkezleri (nodata hariç; 262345 geçerli piksel) ve değerleri; her hücre merkezinden 307,7 m (5 dk) ve 615,4 m (10 dk) kuş uçuşu yarıçap içindeki piksel değerlerinin toplamı (`izokron.raster_noktalari` + `izokron.yaricap_toplami`, BallTree haversine) -> `nufus_5dk`, `nufus_10dk`. ESKİ hücre merkezli tanım (yalnızca `*_hucre` sütunları): yarıçap içindeki hücrelerin nüfus toplamı.
- Huff: her aday hücre (tüm 40132 hücre) için, d_max içindeki nüfuslu talep hücrelerinin (19405) her birinde {d_max içindeki aynı formatlı mevcut mağazalar + aday} üzerinde `huff_olasiliklari(cekicilik, mesafe, alfa)` çağrıldı; mesafeler d_min'e kırpıldı. `beklenen_cekim` = Σ nüfus x P(aday); `beklenen_pay` = beklenen_cekim / Σ nüfus (d_max içindeki talep). d_max içinde talep yoksa pay = 0, çekim = 0.
- Rakip sayıları (nokta_turu = magaza): indirim 126, süpermarket 248, mahalle market 9186.
- Sıralama benzerliği için tools/siralama.py (Spearman, bağlarda ortalama sıra; ilk-k örtüşmesi) yazıldı.

## Doğrulama
- Gerçek pytest çıktısı (`python -m pytest -q`, bu düzeltme turunda yeniden çalıştırıldı): `70 passed in 4.16s`. Yeni araç testleri + mevcut tools/test_huff.py ayrıca: `27 passed in 2.50s`. (İlk Huff turundaki 69 passed / 26 passed, piksel yardımcısı testi eklenmeden önceki ESKİ değerlerdir.)
- **En büyük |olasılık satır toplamı - 1|, tüm 3 format x 3 alfa çalıştırmasında: 8.88e-16.**
- İzokron sağlamaları (kodla, sütun bazında; hücre sayısı 40132, girdiyle aynı; birim: mesafe metre, nüfus kişi). PİKSEL tabanlı `nufus_5dk`/`nufus_10dk`: negatif 0, NaN 0, nufus_10dk < nufus_5dk ihlali 0, nufus_5dk < hücrenin kendi nüfusu ihlali 0 (bilgi amaçlı); büyük r'de toplam = raster toplamı (başa bakın). ESKİ hücre merkezli `nufus_5dk_hucre`/`nufus_10dk_hucre`: negatif 0, NaN 0, 10 dk < 5 dk ihlali 0, nufus_5dk_hucre < hücrenin kendi nüfusu ihlali 0.
- Huff: hücre sayısı 40132; negatif 0; NaN 0; pay > 1 olan 0.
- Testler: haversine bilinen mesafe/simetri/sıfır/dizi; eşik formülü, elle örnek, sınır içi/dışı, r çok büyükken toplam korunur, monotonluk, BallTree = saf numpy; rakipsiz pay 1, eşit rakip 0,5, uzak rakip etkisi azalır, d_max dışı yok sayılır, d_min kırpması, satır toplamı; Spearman (bağlı değerli bilinen örnek) ve ilk-k.

### 5 dk vs 10 dk nüfus (ESKİ hücre merkezli; güncel piksel tabanlı değerler için başa bakın)
| | ortalama | ortanca | %90 | maks |
|---|---|---|---|---|
| nufus_5dk_hucre (eski) | 409.2 | 0.0 | 1632.6 | 8834.8 |
| nufus_10dk_hucre (eski) | 2863.8 | 13.4 | 11207.3 | 57742.8 |

Spearman (5 dk, 10 dk) = 0.9275; ilk-20 örtüşmesi = 0.70; toplam nüfus oranı 10 dk / 5 dk = 7.00.

**Ayrıklaştırma bulgusu (kodla ölçüldü):** H3 res-9 hücre merkezleri arası en yakın komşu mesafesi 360,7-363,1 m (ortalama 361,9 m). 5 dk eşiği (307,7 m) bu aralıktan KÜÇÜK olduğu için her hücrenin 5 dk yarıçapında yalnızca kendisi vardır (hücre sayısı: ortalama 1,00, maks 1); yani `nufus_5dk` = hücrenin kendi nüfusudur. 10 dk eşiği (615,4 m) birinci halkayı (6 komşu) içerir, ikinci halkayı (en az 625,8 m) içermez: hücre sayısı ortalama 6,96, ortanca 7, maks 7; bu yüzden 10 dk / 5 dk nüfus oranı yaklaşık 7'dir. Sonuç: bu hücre ızgarasında 5 dk "izokronu" ek bilgi taşımaz, 10 dk ise hücre + 6 komşudur. Hücre merkezi tabanlı kuş uçuşu yöntemin doğal sınırıdır; daha ince ayrım için nüfus rasterı piksellerinden (100 m) yaralanmak gerekir (bu görevin kapsamı dışı, onay gerekir).

### Alfa duyarlılık tablosu (temel alfa 1,8)
Spearman ve ilk-20 temel alfa 1,8 çıktısıyla karşılaştırılır; tüm 40132 aday hücre üzerinden.

| format | alfa | pay min | pay ort | pay maks | Spearman (pay) | Spearman (çekim) | ilk-20 örtüşme (çekim) |
|---|---|---|---|---|---|---|---|
| indirim | 1,5 | 0.000 | 0.6493 | 1.000 | 1.00000 | 0.99999 | 1.00 |
| indirim | 1,8 (temel) | 0.000 | 0.6486 | 1.000 | 1.00000 | 1.00000 | 1.00 |
| indirim | 2,0 | 0.000 | 0.6482 | 1.000 | 1.00000 | 1.00000 | 1.00 |
| süpermarket | 1,5 | 0.000 | 0.5834 | 1.000 | 0.99998 | 0.99999 | 1.00 |
| süpermarket | 1,8 (temel) | 0.000 | 0.5822 | 1.000 | 1.00000 | 1.00000 | 1.00 |
| süpermarket | 2,0 | 0.000 | 0.5815 | 1.000 | 0.99999 | 0.99999 | 1.00 |
| mahalle market | 1,5 | 0.000 | 0.2883 | 1.000 | 0.99969 | 0.99963 | 0.85 |
| mahalle market | 1,8 (temel) | 0.000 | 0.2872 | 1.000 | 1.00000 | 1.00000 | 1.00 |
| mahalle market | 2,0 | 0.000 | 0.2866 | 1.000 | 0.99988 | 0.99988 | 0.90 |

Rakip/bağ yapısı (alfa 1,8):

| format | rakip (mağaza) | aday başına ort. rakip (d_max içi) | maks | pay = 1 (rakipsiz, bağlı) hücre | pay = 0 (talep yok) hücre | ara değerli hücre |
|---|---|---|---|---|---|---|
| indirim | 126 | 0.19 | 11 | 20391 | 10587 | 9154 |
| süpermarket | 248 | 0.37 | 10 | 16372 | 10587 | 13173 |
| mahalle market | 9186 | 13.86 | 233 | 5510 | 10587 | 24035 |

Yorum sınırı: pay = 1 olan hücreler (d_max içinde aynı formatta rakip yok) çok sayıda ve birbirine eşit (bağlı) olduğundan, pay üzerinden ilk-k örtüşmesi anlamsızdır (bağ indeks sırasına göre çözülür); bu yüzden ilk-20 örtüşmesi `beklenen_cekim` üzerinden verildi. Alfa değişimi hücre sıralamasını çok az etkiliyor (Spearman yüksek), çünkü sıralamayı esas olarak d_max içindeki talep ve rakipsizlik belirliyor; bu, alfa'nın önemsiz olduğu anlamına gelmez, yalnızca bu varsayılan kurguda sıralamaya duyarlılığının düşük olduğunu gösterir. Pay ortalaması alfa ile az değişiyor (tablodaki sütun).

## Bilinmeyenler
- alfa, d_max, d_min, çekicilik, hız ve dolaşım katsayısı kalibre edilmedi; kullanıcı varsayılan olarak onayladı (2026-11-29; tasks/faz2-kararlar.md).
- (Eski hücre merkezli sonuç, piksel tabanlıyla aşıldı) 5 dk ile 10 dk karşılaştırması (Spearman 0,93) büyük ölçüde bu ayrıklaştırmanın sonucudur; yürüme süresine duyarlılık olarak yorumlanmamalıdır.
- Kuş uçuşu mesafe: Boğaz ve diğer engeller yok; özellikle iki yaka kenarında izokron nüfusu ve rakip sayıları şişmiş olabilir. Doğrulanmadı.
- Mağaza çekiciliği eşit (1,0) varsayıldı; gerçek mağaza büyüklüğü/zincir etkisi yok. Marketler verisi Overture kaynaklıdır; eksik/fazla nokta olabilir (kapsama doğrulanmadı).
- Aday hücre ile talep hücreleri arası mesafe hücre merkezleri üzerindendir (hücre içi dağılım yok); nüfus piksel merkezi ataması yaklaşıktır (hesaplama-h3-arac.md).
- Talep yalnızca nüfus (gece nüfusu); gündüz nüfusu, iş yeri, geçiş trafiği yok.
- beklenen_cekim farklı formatlar arasında doğrudan karşılaştırılmamalıdır (her format kendi rakip kümesine göre).
- `beklenen_cekim` hücreler arasında TOPLANMAMALI: her aday hücrenin çekimi aynı talebi paylaşan rakip senaryolardır (aday hücreler birbirinin alternatifi, aynı anda açılmış mağazalar değil); toplam talep paylaşımı anlamlı değildir. Formatlar arasında da karşılaştırılmamalıdır.
- Huff talebi hücre nüfusundan (H3 res-9 hücresi), izokron nüfusu ise 100 m piksellerden hesaplanıyor; iki çözünürlük farklıdır, aynı mekânsal ölçekte değildir (Faz 4 sınırlılığı).
