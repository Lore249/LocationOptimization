Karar: KABUL

# Değerlendirme: Faz 6.2b 2. adım — spor salonu sütunları, endeks ve kalite kontrolü örneği (İstanbul)

Tarih: 2026-12-21. Değerlendirici. Görev: `tasks/faz6-spor-salonu-endeks.md` (984f621). Kural: `tasks/faz6-spor-salonu-kalite-kurali.md` (7ecd89d). Ajan raporu: `reports/model-faz6-spor-salonu-endeks.md`.

KABUL yalnızca hesabın ve örneğin doğru üretildiği anlamına gelir. 40/50 kalite kararı **verilmedi; kullanıcı kontrolü bekliyor**. Endeks yaya akışı testine girmedi; göreli, doğrulanmamış bir ön eleme göstergesidir.

## Bulgular ve kanıt

Kendi betiklerim ajanın aracını çağırmaz: `gecici/degerlendirme-spor-endeks/hesap.py`, `karsilastir.py`, `ek.py`.

1. **Örnek: GEÇTİ.** Kural dosyası 7ecd89d'den beri değişmemiş (`git diff` 0 satır). Evren 4.426 kayıt. Seed 20261221 ile yeniden çekilen 50 kimlik ajanınkiyle birebir aynı; SHA-256 `09fe901b…d59b0` tutuyor.

2. **Endeks ve ölçümler: GEÇTİ.** Rakip sayısını 18.071 aday hücrenin hepsinde kaba kuvvet mesafe hesabıyla, yüzdelik ve ağırlıklı toplamı ayrı kodla kurdum.
   - Rakip sütununda uyumsuz hücre 0; rakip 0 olan 10.755, ortalama 2,416, en çok 72. Ofis ve ulaşım sütunları ticari ofis sütunlarıyla 40.132 hücrede eşit.
   - Ham skorda en büyük fark 2,2e-16 (bütün aday hücreler). p5 / ortanca / p95: 0,303 / 0,494 / 0,708. Tek tek bakılan beş hücre (sıra 1, 2, 3360, 12260, 14539) dosyayla aynı.
   - Ağırlıklar karar 54 ile aynı; durum "onayli"; beş bileşende de "varsayilan".

   | Karşılaştırılan | Spearman | İlk 10 | İlk 20 | İlk %10 (1.807) |
   |---|---|---|---|---|
   | Market (tek) | 0,935 | 0 | 0 | 892 |
   | Kafe-restoran | 0,917 | 0 | 0 | 1.070 |
   | Ticari ofis | 0,946 | 0 | 0 | 1.215 |
   | Yazılım ofisi | 0,927 | 0 | 0 | 1.051 |
   | Yalnızca `nufus_10dk` | 0,939 | 0 | 0 | 958 |

   Hepsi raporla aynı.
   - İlk 10'un hepsinde, ilk 20'nin 19'unda rakip 0. Rakip çıkarılınca ilk 20 ortaklığı 0/20. İlk 10 ilçe dağılımı iddiayla aynı.
   - Ağırlık denemelerini farklı bir seed'le yineledim (1.000 deneme): ilk 10'un p5-p95 sıra aralıkları aynı (1-1'den 9-15'e). İlk 10'da kalma oranları en çok 0,03 oynuyor. Geniş aralıkta ilk 20 ortaklığı ortanca 15, p5 7, en az 3.

3. **Ön etiketler: GEÇTİ, notla.** 50 satırı ajanın satır etiketlerini açmadan etiketledim; ancak ajan raporundaki toplam sayıları ve tür dökümünü önceden okumuştum, yani körlük tam değil.

   | | uygun | şüpheli | uygun değil |
   |---|---|---|---|
   | Ajan | 14 | 23 | 13 |
   | Değerlendirici | 21 | 15 | 14 |

   - **Uyuşma 42/50.** Uyuşmayan satırlar: 2, 11, 20, 23, 31, 40, 41 (ajan şüpheli, ben uygun) ve 26 (ajan şüpheli, ben uygun değil).
   - **"Şüpheli" kuraldan biraz geniş kullanılmış.** Kural "ad ve kategorisinden" der; ajan bu yedi satırda pratikte yalnızca ada bakmış. Tutarsızlık da var: genel adlı üç satır (6, 15, 25) uygun, benzer genellikte iki satır (20, 41) şüpheli. Rapor temkinli davrandığını açıkça yazıyor.
   - **Eşiğe etkisi yok.** "Uygun" sayısı ajanda 14, bende 21. Bütün şüpheliler uygun sayılsa bile üst sınır ajanda 37, bende 36. 40'a ulaşmak için "uygun değil" satırlarının da değişmesi gerekir. Bu aritmetiktir, karar değildir.

4. **Kontrol tablosu: GEÇTİ.** 50 satır, 10 sütun; "kullanıcı etiketi" sütunu 50 satırda boş; kimlik ve etiketler kaynak dosyalarla aynı. `git check-ignore` eşleşiyor (`.gitignore:43`), `git ls-files` boş. `gecici/` ve iki parquet de git dışı.

5. **Yorumlar: GEÇTİ.** Rapor genel sıralamanın nüfusa ve diğer endekslere yakın olduğunu, üst ucu rakip bileşeninin belirlediğini, 0'ın "salon yok" değil "kaynakta kayıt yok" demek olduğunu ve bunun üst ucu doğrudan etkileyen bir sınırlılık olduğunu yazıyor.

6. **İçerik kuralları: GEÇTİ.** Rapor ve JSON'larda hücre kimliği 0; ciro yalnızca "değildir" uyarısında; siyasi veri yok; kira yalnızca profilin "kullanılmayanlar" listesinde. Yasak kökler yalnızca testin yasak listesinde. "Yaya akışı testine girmedi" ve sıra aralığı yazılı.
   - **`ad_taramasi.py` bu 50 adı taramıyor:** kaynakları yalnızca `models/` ve `reports/` altındaki git dışı CSV'ler. "TEMİZ" sonucu bu örneği kapsamaz. 50 adı ve kimliği commit'e girecek metin dosyalarında ayrıca aradım: tam ad eşleşmesi 0, kimlik 0.

7. **Korunan dosyalar: GEÇTİ.** `git status` içinde `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt ve diğer profiller yok. Mevcut endeks dosyaları iki kayıt doğrulamasının kapsamında ve tutuyor; tarihleri 10-17 Aralık.

8. **Komutlar: GEÇTİ.** İki test dosyası: 26 geçti. Tam `pytest -q`: 981 geçti, 0 hata (ajanın 917'sinden fazlası sonradan eklenen testler; süren uygulama işinin testleri de içinde). `ad_taramasi.py`: TEMİZ. `ileriye_kayit.py --dogrula`: TAMAM (14 dosya). `market_tek.py --dogrula`: TAMAM (3 dosya).

## Düzeltme listesi

Zorunlu düzeltme yok. Öneriler (KABUL'ü engellemez):
1. Kullanıcıya tablo verilirken şu söylensin: kategori 50 satırda da `gym`; "şüpheli" satırlarda ajan çoğunlukla yalnızca ada bakmış.
2. `ad_taramasi.py` kaynaklarına `gecici/spor_salonu/ornek_istanbul.csv` eklensin (ayrı görev).
3. Rapordaki "Hiçbir mevcut dosya değiştirilmedi" cümlesi, aynı raporda sayılan profil, test ve `.gitignore` değişiklikleriyle çelişiyor; "korunan dosyalar değişmedi" daha doğru.

## Bilinmeyenler ve sınırlar

- Ön etiketlerin sonradan değişmediği iddiası yalnızca dosya saatleriyle uyumlu (örnek 12:32, etiket ve tablo 12:33); kesin kanıtı yok.
- 50 örnekte yaklaşık ±%14 belirsizlik var. Etiketim de yalnızca ad ve kategoriye dayanıyor.

Geçici dosyalar (`gecici/degerlendirme-spor-endeks/`, git dışı): `hesap.py`, `karsilastir.py`, `ek.py`, `kor.csv` (ad içerir), `kor_etiket.json`.

## Kullanıcıya bakılacaklar

1. `reports/spor-salonu-kontrol-istanbul.md` içindeki 50 satırın son sütunu; önce uyuşmayan satırlar: 2, 11, 20, 23, 26, 31, 40, 41.
2. "Uygun değil" denen 13 satır (1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49): sonucu bunlar belirliyor.
3. İlk 10 hücrenin birkaçında gerçekten salon olup olmadığı (kaynakta kayıt yok; ilk 10'un sıra aralıkları 1-1 ile 9-15 arasında ve yalnızca ağırlık belirsizliğini gösterir).
