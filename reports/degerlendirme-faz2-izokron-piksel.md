Karar: KABUL

# Tur 2 (yeniden denetim): faz2-izokron-piksel, Düzeltme 1 (yalnızca rapor metni)

Denetlenen: tasks/faz2-izokron-piksel-duzeltme1.md, reports/hesaplama-huff.md (13269 B, 2026-11-29 09:42:54).

Kısa gerekçe: Tur 1'deki 3 RED maddesi ve istenen yeni Bilinmeyenler maddesi raporun güncel bölümlerinde yapılmış. Eski tanım ve eski sayılar yalnızca ESKİ etiketli yerlerde kalmış. pytest gerçek çıktısı doğru. Kod, test, features ve data dosyaları bu turda değişmemiş.

## T2-1. pytest (kendi çalıştırmam)
- `python -m pytest -q` sonucu: `70 passed in 4.06s`. Rapordaki 46. satır `70 passed in 4.16s` diyor; yalnızca süre farklı.
- Araç testleri ile huff testleri birlikte (`tests/test_mesafe.py tests/test_izokron.py tests/test_huff_aday.py tests/test_siralama.py tools/test_huff.py`): `27 passed in 2.62s`. Rapordaki 27 ile aynı. 26'dan 27'ye artışın nedeni yeni raster_noktalari testi.

## T2-2. Dosyalar bu turda değişmedi mi (tur 1'de kaydettiğim değerlerle karşılaştırma)

| Dosya | Boyut / mtime | Tur 1 | Sonuç |
|---|---|---|---|
| tools/izokron.py | 1561 B, 09:38:26 | aynı | değişmemiş |
| tests/test_izokron.py | 3389 B, 09:38:22 | aynı | değişmemiş |
| tools/izokron_piksel_calistir.py | 3969 B, 09:38:45 | aynı | değişmemiş |
| features/izokron_nufus.parquet | 1928491 B, 09:38:49, md5 a2a00e22... | aynı md5 | değişmemiş |
| features/huff.parquet | 5087485 B, 09:31:53, md5 c649f08e... | aynı md5 | değişmemiş |
| data/islenmis/h3_istanbul.parquet | 1557835 B, 2026-11-28 14:34:34 | aynı | değişmemiş |
| data/ham/ (4 dosya) | worldpop 13:35:08, places 14:28:21, marketler 14:29:05, viirs 14:25:49 | aynı | değişmemiş |
| data/firma/ | 0 girdi | aynı | dokunulmamış |

Ek olarak `git status --short data/` boş.
İzokron dosyasının md5 değeri değişmediği için tur 1'deki bağımsız doğrulama (40132 hücrede fark 0) geçerliliğini koruyor.

## T2-3. Tur 1 maddeleri

| # | Madde | Güncel metin | Sonuç |
|---|---|---|---|
| 1 | Satır 40: piksel tabanlı tanım | "İzokron nüfusu (GÜNCEL, piksel tabanlı): WorldPop 100 m piksel merkezleri (nodata hariç; 262345 geçerli piksel) ... 307,7 m (5 dk) ve 615,4 m (10 dk) kuş uçuşu yarıçap içindeki piksel değerlerinin toplamı (`raster_noktalari` + `yaricap_toplami`) -> `nufus_5dk`, `nufus_10dk`." Eski tanım aynı maddede "ESKİ ... (yalnızca `*_hucre` sütunları)" diye etiketli. | düzeltilmiş |
| 2 | Satır 46: pytest | "70 passed in 4.16s" ve "27 passed in 2.50s". Eski 69 / 26 değerleri "ESKİ" diye etiketli. | düzeltilmiş |
| 3 | Satır 48: sağlamalar sütun bazında | Piksel tabanlı nufus_5dk/nufus_10dk ve ESKİ *_hucre sütunları ayrı ayrı yazılmış. | düzeltilmiş |
| 4 | Bilinmeyenler: çözünürlük farkı | Satır 96: "Huff talebi hücre nüfusundan (H3 res-9 hücresi), izokron nüfusu ise 100 m piksellerden ...; iki çözünürlük farklıdır ... (Faz 4 sınırlılığı)." | eklenmiş |

- **Satır 48'deki değerler doğru:** Piksel tabanlı sütunlarda negatif 0, NaN 0, 10 < 5 ihlali 0 ve "5 dk < hücre nüfusu" ihlali 0; bunları tur 1'de kendim ölçmüştüm. Eski sütunlarda nufus_5dk_hucre hücre nüfusuna tam eşit, nufus_10dk_hucre de hücre + birinci halka toplamına tam eşit (tur 1 Bölüm 4). Bu yüzden ihlal 0.
- **grep kontrolü:**
  - "69 passed", "26 passed", "onay bekliyor", "627" ve "hücrelerin nüfus toplamı" aramalarında eşleşme yalnızca satır 40 ve 46'da. İkisinde de bu ifadeler ESKİ etiketiyle geçiyor.
  - Satır 52-58'deki eski tablo satırları `nufus_5dk_hucre (eski)` ve `nufus_10dk_hucre (eski)` olarak yeniden adlandırılmış.

## Kalan küçük not (engelleyici değil)
- Satır 60'taki "Ayrıklaştırma bulgusu" ESKİ etiketli bölümde ve satır 13'te tarihçe olarak işaretli. Ancak bu satırda "yani `nufus_5dk` = hücrenin kendi nüfusudur" deniyor. Güncel `nufus_5dk` artık piksel tabanlı olduğu için doğrusu `nufus_5dk_hucre`. Bir sonraki rapor güncellemesinde düzeltilmeli. Faz 4'te bu bölümden alıntı yapılmamalı.

Rapor ve ürünlerde ciro tahmini, sıralama iddiası ya da siyasi veri yok.

## Kullanıcıya bakılacaklar (Tur 2)
1. Skorlamada (K9) `nufus_10dk` sütununun piksel tabanlı yeni temel değer olarak kullanıldığını kontrol edin; `*_hucre` sütunları yalnızca izlenebilirlik için var.
2. Huff talebi (hücre nüfusu) ile izokron (piksel) farklı çözünürlükte. Bu fark Faz 4 sınırlılıklarına geçmeli.
3. Raporun 60. satırındaki `nufus_5dk` adı eski anlamda kullanılmış. Faz 4 taslağına alıntı yaparken `*_hucre` ile karıştırmayın.

---

# Tur 1 (önceki denetim, karar: RED)

# Değerlendirme: faz2-izokron-piksel (yürüme nüfusunun 100 m nüfus piksellerinden hesaplanması), tur 1/2

Denetlenen: tasks/faz2-izokron-piksel.md, reports/hesaplama-huff.md ("Değişiklik: piksel tabanlı izokron" bölümü ve raporun güncel bölümleri).
Ürünler:
- tools/izokron.py (1561 B, 09:38:26; `raster_noktalari` eklendi)
- tests/test_izokron.py (3389 B, 09:38:22)
- tools/izokron_piksel_calistir.py (3969 B, 09:38:45)
- features/izokron_nufus.parquet (1928491 B, 09:38:49)

Kapı: Bu bir karar kapısı değil.

Kısa gerekçe: Hesap kusursuz. Ajanın araçlarını hiç kullanmadan iki ayrı yöntemle doğruladım; 40132 hücrenin hepsi birebir tuttu. Kenar sayıları, eski sütunlar, Spearman ve ilk-20 değerleri de doğru. features/huff.parquet ve data/ değişmemiş. RED kararı yalnızca rapor metninden geliyor: güncel bölümlerden ikisi hâlâ eski yöntemi ve eski pytest sayısını, ESKİ etiketi olmadan anlatıyor (Bölüm 6). Benzer bir durumda faz1-h3-isik tur 1 de RED almıştı. Gereken düzeltme yalnızca metin, kod değişikliği gerekmiyor.

## 1. pytest
- `python -m pytest -q` sonucu: `70 passed in 4.02s`. Rapordaki 14. satırla ("70 passed") aynı.
- Yeni test `test_raster_noktalari_nodata_haric_ve_toplam` sentetik bir GeoTIFF kullanıyor ve nodata'nın dışarıda kaldığını ve toplamın korunduğunu sınıyor. Görevin 1. maddesindeki test şartı karşılanıyor.
- `yaricap_toplami` fonksiyonu değişmemiş (tools/izokron.py satır 16-22). Görevin istediği gibi yeniden kullanılmış.

## 2. Bağımsız yeniden hesap (scratchpad/piksel_dogrula.py)
Hesapta ajanın araçlarını kullanmadım:
- Rasterı rasterio ile kendim okudum (`a != -99999` ve sonlu değerler).
- Piksel merkezlerini affine dönüşümden kendim hesapladım: (satır + 0.5), (sütun + 0.5).
- Kendi haversine fonksiyonumu kullandım.

Sonuçlar:
- **Geçerli piksel ve toplam:** 262345 geçerli piksel, toplam 16423820.922176229. Raporla aynı.
- **Kaba kuvvet örnekleri:** Seed 20261129 ile 40 hücre seçtim: 20 nüfuslu, 10 kenar hücresi (10 dk dairesi taşan ve nüfuslu) ve 10 rastgele hücre. Her hücre için 262345 pikselin hepsine mesafeyi hesapladım. nufus_5dk ve nufus_10dk için en büyük mutlak fark 0.0.
- **Tüm hücreler, ikinci bağımsız yöntem:** Pikselleri 3B birim vektörlere çevirip scipy cKDTree ile kiriş yarıçapında sorguladım; ajanın kullandığı BallTree'den farklı bir yöntem. 40132 hücrede 5 dk ve 10 dk için en büyük mutlak fark 0.0; farklı çıkan hücre 0.
- **Daireye düşen piksel sayısı:**
  - 5 dk: ortalama 16.7, ortanca 3, %95 47, en çok 49
  - 10 dk: ortalama 66.6, ortanca 30, %95 184, en çok 188
  - Tam dolu bir dairede teorik değer 5 dk için 45.9, 10 dk için 183.7.
  - Hepsi raporla aynı.
- **Sağlamalar:** negatif değer 0, NaN 0, 10 dk < 5 dk ihlali 0. Ayrıca piksel tabanlı 5 dk değerinin hücrenin kendi nüfusundan küçük olduğu hücre de yok (0). Bunun nedeni, hücre içindeki piksel merkezlerinin hücre merkezine en fazla altıgenin dış yarıçapı (yaklaşık 212 m) kadar uzak olması; bu da 307.7 m'den küçük.
- **Nüfus dağılımı:**
  - 5 dk: ortalama 1044.5, ortanca 1.4, %95 6825.0, en çok 22038.9
  - 10 dk: ortalama 4178.1, ortanca 26.1, %95 26401.2, en çok 81653.0
  - Toplam oranı 10 dk / 5 dk = 4.0003.
  - Hücre bazında oran (5 dk > 0 olan 21858 hücre): ortanca 4.31, %5 1.97, %95 44.47.
  - Hepsi raporla aynı.
- **Sıralama benzerliği (Spearman scipy ile, ilk-20 kendi argsort kodumla):**

| Karşılaştırma | Spearman | ilk-20 | Rapor |
|---|---|---|---|
| piksel 5 dk ile piksel 10 dk | 0.9507 | 0.75 | aynı |
| piksel 10 dk ile eski 10 dk | 0.9922 | 0.95 | aynı |
| piksel 5 dk ile eski 5 dk | 0.9683 | 0.70 | aynı |

## 3. Kenar hücreleri
- **Ajanın tanımı** (tools/izokron_piksel_calistir.py satır 76-81): Hücre merkezinden raster sınırının dört kenarına olan haversine mesafelerinin en küçüğü r'den küçükse hücre kenar hücresi sayılıyor. Batı ve doğu kenarı için aynı enlemdeki, güney ve kuzey kenarı için aynı boylamdaki nokta alınıyor.
- **Benim iki bağımsız tanımım:**
  - (a) Aynı haversine ölçütünü kendim hesapladım: 5 dk için 828, 10 dk için 1559 hücre.
  - (b) Dairenin üzerine 1 derece aralıkla 360 nokta koyup herhangi biri raster dışına düşüyor mu diye baktım: yine 828 ve 1559.
- Raporla aynı.
- **Alt sınır notu:** Raporun 10. satırında var: "bunlarda dairenin bbox dışı kalan kısmındaki nüfus sayılamaz, değerler eksik kalır (alt sınır)".
- Yorum: Kenar hücrelerinin çoğu bbox sınırına denk geliyor; bbox Marmara Denizi ve Karadeniz kıyılarını da kesiyor. Etki yalnızca bbox dışında nüfus olan kara kenarlarında (batıda ve doğuda) gerçek bir eksiklik yaratır. Rapor bunu ayrıca nitelemiyor; engelleyici değil.

## 4. Eski sütunlar
- nufus_5dk_hucre: hücre nüfusuyla tüm hücrelerde aynı (en büyük fark 0.0).
- nufus_10dk_hucre: "hücre + evrende bulunan birinci halka komşuları" nüfusuyla tüm hücrelerde aynı (en büyük fark 0.0).
- Özet değerler önceki denetimde kaydettiğim değerlerle aynı (reports/degerlendirme-faz2-huff-izokron.md Bölüm 3): ortalama 409.2 / 2863.8, ortanca 0.0 / 13.4, en çok 8834.8 / 57742.8.
- Eski değerler h3_istanbul'dan baştan yeniden üretildi ve dosyadakilerle eşleşti.
- h3 sırası h3_istanbul ile aynı. Dosyada 7 sütun var: h3, lat, lng, nufus_5dk, nufus_10dk, nufus_5dk_hucre, nufus_10dk_hucre. Görevin istediği sütunların hepsi var.

## 5. features/huff.parquet ve data/ değişmedi
- **features/huff.parquet:**
  - 5087485 B, mtime 2026-11-29 09:31:53. Önceki denetimde kaydettiğim boyut ve zamanla aynı.
  - İçerik kontrolü: 40132 x 24. pay = 1 olan hücre sayıları 20391 / 16372 / 5510, pay_mahalle_market_a15 ortalaması 0.2883, rakip_mahalle_market en çok 233. Hepsi önceki denetimdeki değerlerle aynı.
  - Çalıştırıcı (izokron_piksel_calistir.py) yalnızca izokron_nufus.parquet dosyasına yazıyor (satır 53 ve 70).
- **data/:**
  - `git status --short data/` boş.
  - data/islenmis/h3_istanbul.parquet 1557835 B, mtime 2026-11-28 14:34:34.
  - data/ham/ altındaki dört dosyanın mtime değerleri öncekiyle aynı (worldpop 13:35:08, places 14:28:21, marketler 14:29:05, viirs 14:25:49).
  - data/firma/ boş.

## 6. Rapor (reports/hesaplama-huff.md)

| İstenen | Kanıt | Sonuç |
|---|---|---|
| Başta "Değişiklik: piksel tabanlı izokron" bölümü | satır 3-14: yöntem, sonuçlar, sınır, komut, gerçek pytest | var |
| "onay bekliyor" kaldırıldı | grep: 0 eşleşme. Satır 22 ve 88 artık "kullanıcı onayladı (2026-11-29; tasks/faz2-kararlar.md)" diyor | düzeltilmiş |
| 625.8 m düzeltmesi | satır 60: "ikinci halkayı (en az 625,8 m) içermez" | düzeltilmiş |
| Çekim toplanmaz notu | satır 95: "`beklenen_cekim` hücreler arasında TOPLANMAMALI ..." | var |
| "alfa kalibre edilmedi" | satır 20 | var |
| İzokron yöntem sınırı | satır 13 ve 21 | var |
| Gerçek pytest | satır 14: `70 passed in 4.17s`; benim çalıştırmamda 70 passed | var |
| Ciro | yalnızca olumsuzlama olarak geçiyor (satır 20 ve 24) | tamam |
| ESKİ etiketleri | satır 13, 23, 52 ve 89 etiketli. Satır 40 ve 46 etiketsiz (aşağıda) | EKSİK |

Güncel bölümlerde kalan eskimiş ifadeler (ESKİ etiketi yok):
- **Satır 40 ("Ne yapıldı"):** "İzokron nüfusu: her hücre merkezinin eşik yarıçapı içindeki (dahil, hücrenin kendisi dahil) hücrelerin nüfus toplamı (BallTree haversine)." Bu, ESKİ hücre merkezli yöntemin tanımı. Güncel `nufus_5dk` ve `nufus_10dk` piksel tabanlı. Satır 34 (Çıktı) ve satır 3-14 ile çelişiyor ve Faz 4 yöntem metnine yanlış tanım olarak geçebilir.
- **Satır 46 ("Doğrulama"):** "Gerçek pytest çıktısı: `69 passed in 4.08s`". Güncel değer 70 (satır 14). İkisi de "gerçek pytest" diye sunulduğu için çelişiyor.
- **Satır 48 (Doğrulama, izokron sağlamaları):** Hangi yönteme ait olduğu belirtilmemiş. Bu satır engelleyici değil, çünkü sağlamalar piksel tabanlı değerler için de doğru: 10 < 5 ihlali 0, 5 dk < hücre nüfusu ihlali 0, negatif ve NaN 0 (benim ölçümüm). Yine de etiketlenmeli.

## Düzeltilecek maddeler (RED)
1. reports/hesaplama-huff.md satır 40: İzokron nüfusu tanımı piksel tabanlı yöntemle değiştirilmeli. Önerilen metin: "her hücre merkezinin 5/10 dk yarıçapı içindeki (dahil) 100 m WorldPop piksel merkezlerinin değer toplamı; `raster_noktalari` + `yaricap_toplami`". Eski tanım korunacaksa "(ESKİ, `*_hucre` sütunları)" olarak ayrıca etiketlenmeli.
2. Satır 46: pytest satırı güncel ve gerçek çıktıyla değiştirilmeli (70 passed) ya da açıkça "(ESKİ çalıştırma)" diye etiketlenmeli.
3. Satır 48: İzokron sağlamalarının hangi sütunlara ait olduğu yazılmalı. Bu sağlamalar piksel tabanlı değerler için de geçerli (Bölüm 2), bu yüzden metin "piksel ve eski sütunlar için" diye güncellenebilir.

Kodda değişiklik gerekmiyor. Ürünler (features/izokron_nufus.parquet ve araçlar) mevcut haliyle kabul edilebilir.

## Engelleyici olmayan notlar
- izokron_piksel_calistir.py satır 57'deki `eski.rename(columns={})` hiçbir şey yapmayan bir satır; zararsız. Betiği yeniden çalıştırmak eski sütunları koruyor (satır 56-58).
- Kenar hücrelerinin çoğu deniz kıyısında. Gerçek eksikliğin yalnızca bbox'ın batı ve doğu kara sınırlarında olduğu raporda ayrıca belirtilebilir.

Rapor ve ürünlerde ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/firma/ dokunulmamış.

## Kullanıcıya bakılacaklar
1. 5 dk ile 10 dk artık farklı bilgi taşıyor: Spearman 0.9507, ilk-20 0.75; hücre bazında 10/5 oranının ortancası 4.31, %5-%95 aralığı 1.97-44.47. K9'daki "10 dk yürüme nüfusu" artık "hücre + 6 komşu" bloğu değil, gerçek bir 615 m dairesi. Eski 10 dk ile sıralama benzerliği yüksek (0.9922), yani 10 dk tabanlı skor büyük ölçüde değişmeyecek.
2. Huff talebi hâlâ hücre nüfusundan hesaplanıyor (features/huff.parquet değişmedi). Bu, görevin kararı. Huff ile izokron arasında talep çözünürlüğü farklı olduğunu Faz 4'te sınırlılık olarak yazdırın.
3. bbox'ın batı ve doğu kara sınırındaki hücrelerde (5 dk için 828, 10 dk için 1559 hücrenin bir kısmı) yürüme nüfusu alt sınır. İlk sıralarda bbox kenarına yakın bir hücre çıkarsa haritada göz atın.
