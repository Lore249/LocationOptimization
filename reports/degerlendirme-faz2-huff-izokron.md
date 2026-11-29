Karar: KABUL

# Değerlendirme: faz2-huff-izokron (yürüme izokronu nüfusu ve aynı formatta Huff beklenen payı), tur 1/2

Denetlenen: tasks/faz2-huff-izokron.md, tasks/faz2-kararlar.md (ONAYLANDI, 2026-11-29), reports/hesaplama-huff.md.
Ürünler:
- Araçlar: tools/mesafe.py, tools/izokron.py, tools/huff_aday.py, tools/siralama.py, tools/huff_calistir.py
- Testler: tests/test_mesafe.py, tests/test_izokron.py, tests/test_huff_aday.py, tests/test_siralama.py
- Özellik tabloları: features/izokron_nufus.parquet (1482463 B, 09:31:41), features/huff.parquet (5087485 B, 09:31:53)

Kapı: Bu bir karar kapısı değil. Kapı 2'yi besleyen bir ara ürün denetlendi.

Kısa gerekçe: Ajanın araçlarını hiç çağırmadan, kendi haversine ve Huff kodumla yeniden hesap yaptım. İzokron nüfusu, Huff çekimi ve payı, rakip sayıları, satır toplamları, rakipsiz/talepsiz hücre sayıları ve duyarlılık tablosunun tamamı raporla eşleşti. 5 dk bulgusu tüm hücrelerde doğrulandı. Rapordaki zorunlu uyarıların hepsi var.

## 1. pytest ve tools/huff.py
- `python -m pytest -q` sonucu: `69 passed in 4.06s`. Raporda yazan "69 passed" ile aynı.
- Yalnızca yeni araçların testleri ve tools/test_huff.py birlikte: `26 passed`. Raporla aynı.
- Testler görevin istediği durumları kapsıyor:
  - mesafe: sıfır, 1 derece enlem, boylamın enlemle kısalması, simetri, dizi girdisi, broadcast
  - izokron: eşik formülü, geçersiz girdi, elle hesaplanan örnek ve sınır durumu, r çok büyükken toplamın korunması, monotonluk, BallTree sonucunun saf numpy ile aynı olması
  - huff_aday: rakipsiz pay 1, eşit mesafedeki eşit rakipte 0,5, uzak rakibin etkisinin azalması, d_max dışının sayılmaması, d_min kırpması, alfa etkisi ve satır toplamı, çekicilik
  - siralama: mükemmel ve ters sıra, bağlı değerler, sabit dizide NaN, ilk-k
- tools/huff.py değişmemiş:
  - `git diff HEAD -- tools/huff.py` boş.
  - Dosya 907 B, mtime 2026-11-28 12:49, md5 ccd7accd...
  - Dosya ilk kez a6b484a commit'inde git'e eklenmiş (94a2d30'da yok), o tarihten beri aynı.
  - Araç bu dosyayı import edip `huff_olasiliklari` fonksiyonunu çağırıyor (tools/huff_aday.py satır 7 ve 45).

## 2. Bağımsız yeniden hesap
Betik: scratchpad/huff_dogrula.py. Kendi haversine kodumu yazdım (R = 6371008.8 m). Huff hesabını kaba kuvvetle, her mağaza için `d^-alfa` ile ve aracın kodunu kullanmadan yaptım. Spearman için scipy kullandım. Seed: 20261129.
- **Tablo yapısı:** iki tabloda da 40132 satır. h3 sırası ve lat/lng değerleri h3_istanbul ile aynı. NaN yok.
  - izokron_nufus sütunları: h3, lat, lng, nufus_5dk, nufus_10dk.
  - huff sütunları: h3, lat, lng, 9 adet cekim_<format>_<alfa>, 9 adet pay_<format>_<alfa> ve 3 adet rakip_<format>.
- **Eşikler:** 5 dk için 5x80/1,3 = 307.69 m, 10 dk için 615.38 m. Raporla aynı.
- **İzokron nüfusu:** 20 rastgele hücrede ve ayrıca 20 rastgele nüfuslu hücrede, kendi haversine ve `<=` eşiğimle hesapladım. nufus_5dk ve nufus_10dk için en büyük mutlak fark 0.
- **Huff:** 20 rastgele aday hücrede üç ayrı çalıştırma yaptım. Her birinde bulunan değerler:

| Format × alfa | en büyük \|çekim farkı\| | en büyük \|pay farkı\| | rakip sayısı uyuşmazlığı | ara değerli (0 < pay < 1) örnek | satır sapması (benim) |
|---|---|---|---|---|---|
| mahalle_market × 1,8 | 9.1e-13 | 1.1e-16 | 0 | 17 / 20 | 4.4e-16 |
| indirim × 1,8 | 7.3e-12 | 5.6e-17 | 0 | 9 / 20 | 2.2e-16 |
| supermarket × 1,5 | 9.1e-13 | 5.6e-17 | 0 | 10 / 20 | 2.2e-16 |

- **Tek bir talep hücresinde satır toplamı:** En kalabalık talep hücresini seçtim; mahalle market formatında, 1500 m içinde 175 rakibi var. Aday aynı hücrede olduğunda mesafe d_min = 50 m'ye kırpılıyor. Bu durumda P(aday) = 0.2037 ve satır toplamı − 1 = 0.0. Raporda tüm çalıştırmalar için verilen en büyük sapma 8.88e-16; bu da kayan nokta mertebesinde ve benim örneklerimle tutarlı.

## 3. 5 dakika bulgusu
- **Halka mesafeleri:** Tüm 40132 hücre için birinci halka (6 komşu) merkez mesafeleri 360.7 ile 371.9 m arasında, ortalama 366.7 m. Hücre başına en yakın komşu mesafesi 360.7 ile 363.1 m arasında, ortalama 361.9 m; raporla aynı. İkinci halkada hücre başına en yakın mesafe 625.8 ile 629.2 m arasında, ortalama 627.5 m.
- **Eşiklerle karşılaştırma:** Birinci halkanın en küçük mesafesi (360.7 m), 5 dk eşiğinden (307.7 m) büyük. Birinci halkanın en büyük mesafesi (371.9 m), 10 dk eşiğinden (615.4 m) küçük. İkinci halkanın en küçük mesafesi (625.8 m), 10 dk eşiğinden büyük. Üç karşılaştırma da doğru.
- **nufus_5dk ile nufus eşitliği:** 40132 hücrenin TÜMÜNDE doğru; en büyük mutlak fark 0.0.
- **nufus_10dk:** Tüm hücrelerde "hücrenin kendi nüfusu + evrende bulunan birinci halka komşularının nüfusu"na eşit; en büyük mutlak fark 0.0. Hücre sayısı ortalama 6.96, ortanca 7, en çok 7; raporla aynı.
- **Diğer sayılar:** Spearman(5 dk, 10 dk) = 0.92750 (scipy). Nüfus oranı 10 dk / 5 dk = 6.998. Dağılım tablosu (ortalama 409.2 / 2863.8, ortanca 0.0 / 13.4, %90 1632.6 / 11207.3, en büyük 8834.8 / 57742.8) raporla aynı.
- **Küçük bir hassasiyet notu (engelleyici değil):** Rapor ikinci halka için "yaklaşık 627 m ve üstü" diyor. Ölçülen en küçük değer 625.8 m. Sonuç değişmiyor: 10 dk eşiğinin ikinci halkadan en az 10.4 m uzakta olduğu doğrulandı.

## 4. Rakipler, toptanın dışlanması, format kuralı, d_min ve d_max
- **Market dosyasındaki format × nokta_turu dağılımı:**
  - indirim: magaza 126, toptan 2
  - mahalle market: magaza 9186, toptan 37
  - süpermarket: magaza 248, toptan 16
  - Toptan toplamı 55. Raporlanan rakip sayıları (126 / 248 / 9186) yalnızca mağazalardan oluşuyor; toptan gerçekten dışarıda. Seçim kodu: tools/huff_calistir.py satır 57, `nokta_turu == "magaza" & format == F`.
- **Konum kaynağı:** Araç market konumu olarak `lat`/`lon` sütunlarını kullanıyor. Bu sütunlar geometry ile birebir aynı (`np.allclose` True).
- **Aynı format kuralı:** Her format için rakip kümesi yalnızca o formatın mağazalarından oluşuyor. Benim kaba kuvvet hesabım da aynı kuralla yapıldı ve 20 hücrede rakip sayısı uyuşmazlığı 0 çıktı.
- **Talep evreni:** nufus > 0 olan 19405 hücre; raporla aynı.
- **d_max ve d_min:**
  - Talep hücresi için aday ve rakip mesafeleri 1500 m ile sınırlanıyor; sınır dahil (`query_radius`, benim hesabımda `<=`).
  - Mesafeler en az 50 m'ye kırpılıyor (tools/huff_aday.py satır 39-40). Kırpma, adayın talep hücresinin kendisi olduğu 0 m durumunu da kapsıyor.
  - d_max içinde talep hücresi yoksa pay = 0.
  - Üç sınır da kaba kuvvet sonuçlarımla birebir tuttu.
- **Talep yoksa pay = 0 olan hücre sayısı:** Üç formatta da 10587. Bu tutarlı, çünkü talep evreni formattan bağımsız.

## 5. Duyarlılık tablosu ve bağlar
Değerleri kendim hesapladım (Spearman için scipy, ilk-20 için kendi argsort kodum):

| Format | alfa | pay min/ort/maks | Spearman pay | Spearman çekim | ilk-20 (çekim) |
|---|---|---|---|---|---|
| indirim | 1,5 / 1,8 / 2,0 | 0 / 0.6493, 0.6486, 0.6482 / 1 | 1.00000 / 1 / 1.00000 | 0.99999 / 1 / 1.00000 | 1.00 / 1.00 / 1.00 |
| süpermarket | 1,5 / 1,8 / 2,0 | 0 / 0.5834, 0.5822, 0.5815 / 1 | 0.99998 / 1 / 0.99999 | 0.99999 / 1 / 0.99999 | 1.00 / 1.00 / 1.00 |
| mahalle market | 1,5 / 1,8 / 2,0 | 0 / 0.2883, 0.2872, 0.2866 / 1 | 0.99969 / 1 / 0.99988 | 0.99963 / 1 / 0.99988 | 0.85 / 1.00 / 0.90 |

- Tablodaki tüm değerler raporla aynı.
- Rakip ve bağ yapısı (alfa 1,8) da raporla aynı:

| Format | pay = 1 | pay = 0 | ara değerli | d_max içindeki rakip, ortalama / en çok |
|---|---|---|---|---|
| indirim | 20391 | 10587 | 9154 | 0.19 / 11 |
| süpermarket | 16372 | 10587 | 13173 | 0.37 / 10 |
| mahalle market | 5510 | 10587 | 24035 | 13.86 / 233 |

- **"Pay ile ilk-k bağlar yüzünden anlamsız" iddiası doğru.** Her formatta pay için en büyük 20. değer 1.0 ve bu değere eşit hücre sayısı indirimde 20391, süpermarkette 16372, mahalle markette 5510. Yani pay üzerinden ilk-20, bağların indeks sırasına göre çözülmesiyle belirleniyor. Çekim için 20. değerde bağ yok (eşit değerli hücre sayısı 1), bu yüzden ilk-20'yi çekim üzerinden vermek doğru bir seçim.
- **Yorum sınırı:** Alfa'ya duyarlılığın düşük olması, rakipsiz hücrelerin çok fazla olmasından ve d_max içindeki talebin sıralamaya baskın gelmesinden kaynaklanıyor. Rapor bu sınırı kendisi yazmış ("alfa'nın önemsiz olduğu anlamına gelmez").

## 6. Rapor zorunlulukları

| Gereken | Kanıt (reports/hesaplama-huff.md) | Sonuç |
|---|---|---|
| "alfa kalibre edilmedi" | satır 7, kalın; Bilinmeyenler satır 75 | var |
| İzokron yönteminin sınırı | satır 8: kuş uçuşu; köprü, otoyol, Boğaz, demiryolu ve eğim yok; hız ve katsayı kalibre edilmedi | var |
| Satır toplamı sapması | Doğrulama: 8.88e-16 (9 çalıştırmanın tümü) | var |
| Gerçek pytest çıktısı | `69 passed in 4.08s`; benim çalıştırmamda `69 passed in 4.06s` (yalnızca süre farklı) | var |
| Ciro ifadesi | "ciro" yalnızca olumsuzlama olarak geçiyor (satır 7 "şube/ciro verisi olmadığı için", satır 11 "ciro/satış değildir") | tamam |
| Sıralama iddiası | yok. Spearman ve ilk-k yalnızca duyarlılık için; skor ya da öneri yok | tamam |
| Rapor biçimi | Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler | tamam |

- **Not (koordinatörün talimatı gereği RED nedeni sayılmadı):** Satır 9'daki "Varsayılan, onay bekliyor listesi" ve satır 75'teki "onay bekliyor" ifadeleri artık geçersiz. tasks/faz2-kararlar.md 2026-11-29'da ONAYLANDI (K4 toptan hariç; K5 üç format ayrı, çekicilik 1,0; K7 d_max 1500 m / d_min 50 m). Bu ifadeler "kullanıcı onayladı (2026-11-29), kalibre edilmedi" olarak güncellenmeli. Faz 4 taslağına "onay bekliyor" diye geçmemeli.
- Hız (80 m/dk) ve dolaşım katsayısı (1,3) da K3 ile onaylandı. Bunlar "onaylı ama kalibre edilmedi" olarak kalmalı.

## 7. Veri dosyaları değişmedi
- `git status --short data/` boş. data/islenmis/h3_istanbul.parquet git'te izleniyor ve değişmemiş (1557835 B, mtime 2026-11-28 14:34:34).
- data/ham/ git'te izlenmiyor (.gitignore). mtime değerleri faz1-h3-tablo denetimindekiyle aynı:
  - marketler: 14:29:05
  - places: 14:28:21
  - viirs: 14:25:49
  - worldpop: 13:35:08
- data/firma/ boş, mtime 2026-11-26.
- Araç data/ altına yazmıyor; yalnızca features/ altına yazıyor (tools/huff_calistir.py satır 26, 36 ve 68).
- Ben de data/ ya da features/ altına hiçbir şey yazmadım.

## Engelleyici olmayan notlar
1. "Onay bekliyor" ifadeleri (satır 9 ve 75) güncellenmeli (bkz. 6).
2. İkinci halka mesafesi "yaklaşık 627 m ve üstü" yerine "en az 625.8 m" yazılmalı (bkz. 3).
3. `beklenen_cekim` nüfus birimi, ama hücre çekimleri toplandığında aynı kişi birden çok aday hücrede sayılıyor. Rapor çekimi formatlar arasında karşılaştırmayı uyarı olarak yazmış. Model-ajani bu değeri yalnızca format içinde, yüzdelik sıra (K8) olarak kullanmalı, toplamamalı.

Rapor ve ürünlerde ciro tahmini, sıralama iddiası ya da siyasi veri yok. data/firma/ dokunulmamış.

## Kullanıcıya bakılacaklar
1. **5 dk izokronu bu kurguda bilgi taşımıyor (yöntem değerlendirmesi).** Hücre merkezinden hücre merkezine kuş uçuşu ölçüm yapıldığı için 307.7 m eşiği hiçbir komşuya ulaşmıyor (en yakın komşu 360.7 m). Bu yüzden `nufus_5dk`, tüm hücrelerde hücrenin kendi nüfusuna eşit. 10 dk ise her zaman "hücre + 6 komşu" oluyor; ikisi de ayrık basamaklar. Üç seçenek görüyorum:
   - **(a) 100 m nüfus pikselleriyle izokron.** WorldPop rasterında 262345 geçerli piksel var. Her hücre merkezinden r içindeki piksel merkezlerinin nüfusu toplanır. Mevcut BallTree aracıyla (yaricap_toplami) yeni bir yöntem gerekmeden ve hızla yapılabilir. 5 dk için yaklaşık 0.30 km²'lik bir daire, yaklaşık 46 piksel eder; böylece gerçek bir ara değer ortaya çıkar. Kuş uçuşu ve engelsizlik sınırı aynen kalır.
   - **(b) 5 dk'yı duyarlılıktan çıkarmak.** K3'te 5 dk zaten yalnızca duyarlılık için var. Bu sonuçla onu "hücrenin kendi nüfusu" olarak adlandırmak daha dürüst olur.
   - **(c) Yol ağı ile izokron.** OSM ODbL lisansı ve ek veri gerektiriyor, süreyi uzatır.

   Benim önerim (a) ya da (b). Hangisinin seçileceği sizin kararınız. Seçim K9'daki "10 dk yürüme nüfusu" ağırlığını da etkiler, çünkü 10 dk değeri şu an "7 hücrelik blok" anlamına geliyor.
2. Alfa duyarlılığı çok düşük çıktı (Spearman ≥ 0.9996). Bunun nedeni alfa'nın önemsiz olması değil; d_max içinde rakipsiz hücrelerin çok olması ve talep hacminin baskın gelmesi. İndirim formatında hücrelerin %50.8'inde, süpermarkette %40.8'inde pay = 1. Bu iki formatta Huff payı büyük ölçüde "1,5 km içinde aynı formatta rakip var mı" sorusuna dönüşüyor. Skorda (K9) ağırlığının buna göre yorumlanması gerekiyor.
3. Kuş uçuşu mesafe, Boğaz'ın iki yakasını 1,5 km içinde rakip ya da talep olarak birbirine bağlıyor. Kıyıdaki ilk sıralarda çıkan hücrelere harita üzerinde göz atın.
