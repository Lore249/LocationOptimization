# Kafe-restoran kümeleşme eşiği duyarlılığı (İstanbul)

Üretici: `tools/endeks_rapor.py` (sayılar `models/endeks_ozet_istanbul.json` ve `features/endeks_istanbul_kafe_restoran.parquet` dosyalarından). Ağırlıklar profildedir ve değişmedi; yalnızca kümeleşme bileşeninin plato eşiği T oynatıldı. Çıktı göreli endekstir; ciro, satış veya gerçek yaya sayısı değildir.

Form: C: plato, g(x) = min(x, T); T = sayımı > 0 olan aday hücrelerde q. yüzdelik (aday 18.071 hücre; sayımı > 0 olan 11.126). Sayım sütunu: `kat10_kafe_restoran_kumelesme`. **75. yüzdelik "varsayılan eşik"tir**; eşik durumu profilde `varsayilan` (kullanıcı kesinleştirmedi).

| Yüzdelik (q) | T | İlk 20 örtüşmesi (75'e göre) | İlk 100 örtüşmesi | İlk 500 örtüşmesi | Spearman (75'e göre, tüm aday) | İlk 20'de sayım (min–maks) | Eşik üstü bağ grubu (sayım ≥ T) | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|---|---|
| p60 | 18 | 1,00 (20/20) | 1,00 | 0,98 | 0,9996 | 190–751 | 4.573 (aday payı %25,3) | Fatih 8, Şişli 8, Beyoğlu 4 |
| p75 (varsayılan eşik) | 36 | 1,00 (20/20) | 1,00 | 1,00 | 1,0000 | 190–751 | 2.839 (aday payı %15,7) | Fatih 8, Şişli 8, Beyoğlu 4 |
| p90 | 77 | 1,00 (20/20) | 1,00 | 0,88 | 0,9999 | 190–751 | 1.120 (aday payı %6,2) | Fatih 8, Şişli 8, Beyoğlu 4 |

## Sade açıklama

T büyüdükçe sayımı eşiğin üstünde kalan hücreler (bağ grubu) küçülür; bu hücrelerin hepsi kümeleşme bileşeninde aynı değeri alır (p60: 4.573, p75: 2.839, p90: 1.120 hücre). Üç eşikte de ilk 20 hücre **aynı hücrelerdir** (örtüşme 20/20): bu hücrelerin kümeleşme sayımı en az 190 olduğundan üç eşiğin de üstündedir ve sıraları eşik değil diğer bileşenler belirler. Tüm adayların genel sırası eşikle az değişir (75'e göre Spearman en düşük 0,9996); ilk 100 örtüşmesi en düşük 1,00, ilk 500 örtüşmesi en düşük 0,88. Bu tablo eşiğin sıralamaya etkisini ölçer; hangi eşiğin 'doğru' olduğunu söylemez, çünkü eşiği sınayacak etiket veya ciro verisi yoktur.

## Sınırlılık

- Eşik yüzdeliği ve plato formu kullanıcı kararıdır (karar 28); T durumu `varsayilan`, kalibre edilmedi.
- Bu tablodaki ilk 20 örtüşmesi yalnızca T farkını içerir; ağırlık belirsizliği ayrı ölçülür (sıra aralığı p5–p95, `reports/endeks-ilk20-ilceler-istanbul.md`). Sıra aralıkları T belirsizliğini içermez.
- Kümeleşme sayımı Overture POI kapsamına bağlıdır; kafe-restoran kategorilerinin kapsamı doğrulanmadı. Plato formu doygunluğu cezalandırmaz (karar 28 sınırlılığı); eşiği aşan hücreler aynı değeri alır.
- Spearman tüm aday hücreler üzerindedir ve ilk 20 hakkında bilgi vermez; ilk 20 örtüşmesi ile birlikte okunmalıdır.
- Çıktı göreli ilgili-insan endeksidir; ciro, satış veya gerçek yaya sayısı değildir.
