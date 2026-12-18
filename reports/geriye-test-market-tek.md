# Faz 5, Adım 5.6, B bölümü, ikinci çalıştırma: yaya akışı uyumu, tek "Market" endeksi (karar 50)

Durum: ikinci çalıştırma hesaplandı (istanbul); sonuçlar `models/geriye_test_market_tek_istanbul.json` dosyasından koddan üretildi. Çalışma zamanı: 2026-12-18T15:17:11+03:00. Bu rapor ilk çalıştırmanın (`reports/geriye-test.md`) yerine geçmez; yanına eklenir. Eşik 0,4, "yapılamadı" sınırları (50 birim, yolculuğun %80'i), birim listesi ve seed değişmedi; kalibre edilmedi. Yaya sayısı, kazanç ya da talep tahmini içermez. Kapıyı yalnızca kullanıcı geçirir.

## Sade özet

- **Ne sorduk?** İstasyon yolcu sayısı çok olan yerlerde endeks de yüksek mi? Aynı 244 istasyon, aynı eşik (Spearman 0,4), aynı yöntemle bu kez yeni tek "Market" endeksine baktık. Spearman, iki sıralamanın ne kadar benzediğini -1 ile +1 arasında gösterir (0: benzerlik yok). Bu bir makullük testidir; yaya sayısını ya da kazancı tahmin etmez.
- **Sonuç:** Market için Spearman 0,0797 (%95 aralık [-0,0624; 0,2396]); eşik 0,4'ün altında: karar **geçmedi**. Aralık 0,4 değerini içermiyor.
- **Eski üç biçim yanında:** indirim 0,1652 (geçmedi); süpermarket 0,1133 (geçmedi); mahalle market 0,0873 (geçmedi). Yeni değer eski üç değerin hepsinden düşük. Bu üç satır tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli); silinmedi, yalnızca yanıltıcı olduğu belirtilerek gösteriliyor. Yeni sonuç eskisinin yerine geçmiş gibi sunulmuyor; ikisi birlikte okunmalı. Eski üç biçim için karar 43 sonucu: geçmedi.
- **Temel çizgilerle karşılaştırma:** yalnızca-nüfus çizgisi 0,2622, toplam POI yoğunluğu çizgisi 0,4096. Market eksi nüfus farkı -0,1825 (temel çizgiden düşük); Market eksi toplam POI farkı -0,3299 (temel çizgiden düşük).
- **Bu ikinci çalıştırmadır.** İlk çalıştırmada üç biçimli market endeksleri sınandı ve hiçbiri eşiği geçmedi. Yeni tanım (karar 50) rakip = 0 incelemesi ve biçim tanımı hatası nedeniyle yazıldı; ama eski üç sonuç tanım yazılırken biliniyordu (bkz. Bölüm 2). Commit sırası kuralın sonuçtan önce yazıldığını gösterir; sonucun tahmin edilemez olduğunu göstermez. Eşik, birim listesi ve seed değişmedi.
- **İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz.**
- "Geçti" bu raporda başarı ya da kanıt anlamına gelmez; "geçmedi" de endeksin yaya akışıyla ilgisiz olduğu anlamına gelmez. Turnike geçişi yaya sayısı değildir; istasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir.

## 1. Sonuç tablosu (yedi satır)

Test 4, yaya akışı uyumu: eşik 0,4000, yuvarlanmadan; 244 birim, 30 blok; aralık %95, 1.000 çekim, seed 20261220. İlk satır yeni tek Market endeksidir (karar 50: tek eşik). Sonraki altı satır ilk çalıştırmanın sonucudur, aynı kodla yeniden üretildi ve donmuş sonuçla birebir aynıdır (Bölüm 6). Fark: endeks eksi temel çizgi (nokta, %95 aralık; yorum aralığa göre).

| Satır | Spearman | %95 aralık | Karar (eşik 0,4) | Yalnızca-nüfus çizgisine göre fark; yorum | Toplam POI çizgisine göre fark; yorum | Not |
|---|---|---|---|---|---|---|
| Market | 0,0797 | [-0,0624; 0,2396] | **geçmedi** | -0,1825 [-0,2731; -0,0892]; temel çizgiden düşük | -0,3299 [-0,4713; -0,1521]; temel çizgiden düşük |  |
| Market, indirim | 0,1652 | [0,0317; 0,3186] | **geçmedi** | -0,0970 [-0,2274; 0,0244]; ayırt edilemiyor | -0,2444 [-0,4036; -0,0285]; temel çizgiden düşük | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |
| Market, süpermarket | 0,1133 | [0,0163; 0,2529] | **geçmedi** | -0,1489 [-0,2532; -0,0301]; temel çizgiden düşük | -0,2963 [-0,4101; -0,1277]; temel çizgiden düşük | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |
| Market, mahalle market | 0,0873 | [-0,0568; 0,2465] | **geçmedi** | -0,1749 [-0,2610; -0,0861]; temel çizgiden düşük | -0,3223 [-0,4614; -0,1460]; temel çizgiden düşük | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |
| Kafe-restoran | 0,3926 | [0,2677; 0,4985] | **geçmedi** | +0,1304 [-0,0156; 0,2469]; ayırt edilemiyor | -0,0170 [-0,0575; 0,0430]; ayırt edilemiyor |  |
| Ticari ofis | 0,3642 | [0,1985; 0,4752] | **geçmedi** | +0,1020 [-0,0765; 0,2315]; ayırt edilemiyor | -0,0454 [-0,1046; 0,0068]; ayırt edilemiyor |  |
| Yazılım ofisi | 0,3524 | [0,1915; 0,4802] | **geçmedi** | +0,0902 [-0,0936; 0,2398]; ayırt edilemiyor | -0,0572 [-0,1134; 0,0077]; ayırt edilemiyor |  |

Eski üç biçim için karar 43 (yalnızca bu üç biçim için geçerli): **geçmedi**; biçimler: indirim geçmedi, süpermarket geçmedi, mahalle market geçmedi. tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli). Yeni Market satırına 3/3 kuralı uygulanmaz.

Ulaşımsız sürüm: yeni Market profilinde `ulasim` bileşeni yoktur, bu yüzden yoktur. Kafe-restoran, ticari ofis ve yazılım ofisi için ulaşımsız değerler ilk çalıştırmayla aynıdır: Kafe-restoran 0,3797; Ticari ofis 0,3487; Yazılım ofisi 0,3460. Ana değerler eşiğin altındadır; karar yalnızca ana değerden gelir.

## 2. İkinci çalıştırma, önceden bilinenler ve zorunlu cümle

- **Bu ikinci çalıştırmadır.** Aynı birimler, aynı eşik ve aynı yöntemle bir kez daha sınama yapıldı; sebep, market tanımının değişmesidir (karar 50: indirim, süpermarket ve mahalle market ayrımı kaldırıldı, dört kategorideki bütün mağazalar rakip sayıldı). İki sonuç birlikte gösterilir; yalnızca uygun olanı seçilmedi. Eşik, birim listesi ve seed hesaplardan önce sabitti ve değişmedi.
- **Önceden bilinenler (karar 50):** tanım yazılırken yeni tanım inceleme sırasında bellekte hesaplanmıştı. İlk 10 ilçeleri, rakip sayıları, rakip = 0 oranları (adaylarda %49,6, ilk %10'da %6,2), eski üç biçimle sıra uyumu (0,957 / 0,956 / 0,9997) ve ilk 10, ilk 20, ilk %10 ortaklıkları biliniyordu. Üç eski biçimin yaya akışı sonuçları da biliniyordu 0,1652 / 0,1133 / 0,0873. Yeni tanımın yaya akışı sonucu hesaplanmamıştı; ancak eski mahalle market sonucu bilindiği için yeni değerin ona yakın çıkması beklenirdi. Commit sırası kuralın sonuçtan önce yazıldığını gösterir, sonucun tahmin edilemez olduğunu göstermez. Karar 50 yaya akışı sonucuna dayanmaz.
- **İstasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; bu yüzden testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz.**
- Karar 48 metnindeki "altı endeksin hiçbiri" ifadesi ilk çalıştırmanın altı endeksini anlatır. Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir (bu rapor). Güncel metin önerisi yöneticiye ve kullanıcıya bırakıldı.

## 3. Girdi

- Birim listesi (dondurulmuş, değişmedi): `models/geriye_test_birimler_istanbul.csv`; 257 birim, 244 analizde, 242 farklı hücre, 30 çözünürlük 6 blok; kapsama 1.064.135.800 / 1.126.674.595 = 0,9444925843916806; yolcu dosyası 365 günü kapsar.
- Günlük ortalama `passage_cnt`: en küçük 180, ortanca 7.996, en büyük 195.930.
- Yeni endeks: `features/endeks_market_tek_istanbul.parquet` (git dışı; SHA-256 ikinci kayıttakiyle aynı); profil `models/profiller_v2/market.json`; ikinci kayıt `models/ileriye_kayit_market_tek_istanbul.json`. Eski altı endeks dosyası, dört profil, temel çizgi özellikleri (`nufus_10dk`, `poi_10dk`), bilgi amaçlı `skor_ana` ve dondurulan dört dosya ilk çalıştırmadakiyle aynı SHA-256 değerindedir (Bölüm 6).

## 4. Çıktı

- `models/geriye_test_market_tek_istanbul.json` (bütün sayılar, girdi SHA-256 değerleri, seed, commit kimlikleri); bu rapor (`reports/geriye-test-market-tek.md`, koddan üretildi).
- Kod: `tools/geriye_test_market_tek.py`; test: `tests/test_geriye_test_market_tek.py`. Eski dosyalar (`models/geriye_test_istanbul.json`, `reports/geriye-test.md` gövdesi) değişmedi; `reports/geriye-test.md` başına yalnızca bu rapora bağlantı veren kısa bir ek blok eklendi.

## 5. Ne yapıldı

- **Yöntem** (`tasks/faz5-geriye-test.md` B bölümü, değişmedi; `tools/geriye_test.py` işlevleri): ölçü birimin günlük ortalama `passage_cnt` değeri; endeks birimin hücresindeki `endeks` değeri (komşu ortalaması yok); Spearman eşit değerlerde ortalama sıra; karar ≥ 0,4000 "geçti", altı "geçmedi". Aralık %95 yüzdelik (p2,5 - p97,5), 1.000 çekim, seed 20261220; yeniden çekilen birim çözünürlük 6 blokları (30 blok, 244 birim); aynı çekim yedi endeks, ulaşımsız sürümler, temel çizgiler ve `skor_ana` için kullanıldı; fark eşleştirilmiş hesaplandı. Bir seri eklemek çekimi değiştirmez; bu yüzden eski altı seri birebir yeniden çıkar (B.3).
- **Yeni satır için tek istisna:** karar 43'ün 3/3 kuralı yeni endekse uygulanmadı (karar 50); tek satır, tek eşik. Eski üç biçim için karar 43 aynen kaldı.
- **Temel çizgiler:** yalnızca-nüfus (`nufus_10dk`) ve toplam POI yoğunluğu (`poi_10dk`, kategori çıkarılmadan); yedi satır için aynı çizgiler. Fark etiketi: aralık 0'ı içeriyorsa "ayırt edilemiyor"; tümü 0'ın üstündeyse "temel çizgiden yüksek"; tümü altındaysa "temel çizgiden düşük". Etiket eşik kararını değiştirmez.

| Satır | Spearman (geçerli/NaN çekim) | Yalnızca-nüfus Spearman | Fark (nokta) | Fark %95 aralık | Etiket | Toplam POI Spearman | Fark (nokta) | Fark %95 aralık | Etiket |
|---|---|---|---|---|---|---|---|---|---|
| Market | 0,0797 [-0,0624; 0,2396] (1000/0) | 0,2622 | -0,1825 | [-0,2731; -0,0892] | temel çizgiden düşük | 0,4096 | -0,3299 | [-0,4713; -0,1521] | temel çizgiden düşük |
| Market, indirim | 0,1652 [0,0317; 0,3186] (1000/0) | 0,2622 | -0,0970 | [-0,2274; 0,0244] | ayırt edilemiyor | 0,4096 | -0,2444 | [-0,4036; -0,0285] | temel çizgiden düşük |
| Market, süpermarket | 0,1133 [0,0163; 0,2529] (1000/0) | 0,2622 | -0,1489 | [-0,2532; -0,0301] | temel çizgiden düşük | 0,4096 | -0,2963 | [-0,4101; -0,1277] | temel çizgiden düşük |
| Market, mahalle market | 0,0873 [-0,0568; 0,2465] (1000/0) | 0,2622 | -0,1749 | [-0,2610; -0,0861] | temel çizgiden düşük | 0,4096 | -0,3223 | [-0,4614; -0,1460] | temel çizgiden düşük |
| Kafe-restoran | 0,3926 [0,2677; 0,4985] (1000/0) | 0,2622 | +0,1304 | [-0,0156; 0,2469] | ayırt edilemiyor | 0,4096 | -0,0170 | [-0,0575; 0,0430] | ayırt edilemiyor |
| Ticari ofis | 0,3642 [0,1985; 0,4752] (1000/0) | 0,2622 | +0,1020 | [-0,0765; 0,2315] | ayırt edilemiyor | 0,4096 | -0,0454 | [-0,1046; 0,0068] | ayırt edilemiyor |
| Yazılım ofisi | 0,3524 [0,1915; 0,4802] (1000/0) | 0,2622 | +0,0902 | [-0,0936; 0,2398] | ayırt edilemiyor | 0,4096 | -0,0572 | [-0,1134; 0,0077] | ayırt edilemiyor |

Fark aralığının bir ucu 0'a 0,02 ya da daha yakın olan çiftler: Kafe-restoran / yalnızca-nüfus [-0,0156; 0,2469]; Ticari ofis / toplam POI yoğunluğu [-0,1046; 0,0068]; Yazılım ofisi / toplam POI yoğunluğu [-0,1134; 0,0077]. Bu uçlar 1.000 çekimde örnekleme gürültüsü içindedir; etiket başka bir çekim sayısıyla değişebilir.

**Duyarlılık (karara girmez).** Hafta içi (pazartesi-cuma; tatiller ayrılmadı), `passanger_cnt` ve birleştirmesiz istasyonlar (bağlama eşiği 0 m). Aynı kurallar, yedi endeks:

| Satır | Ana (n=244) | Hafta içi (n=244) | `passanger_cnt` (n=244) | Birleştirmesiz (n=267) |
|---|---|---|---|---|
| Market | 0,0797 (geçmedi) | 0,0858 (geçmedi) | 0,0810 (geçmedi) | 0,0581 (geçmedi) |
| Market, indirim (tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)) | 0,1652 (geçmedi) | 0,1692 (geçmedi) | 0,1687 (geçmedi) | 0,1598 (geçmedi) |
| Market, süpermarket (tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)) | 0,1133 (geçmedi) | 0,1131 (geçmedi) | 0,1165 (geçmedi) | 0,1122 (geçmedi) |
| Market, mahalle market (tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)) | 0,0873 (geçmedi) | 0,0934 (geçmedi) | 0,0880 (geçmedi) | 0,0656 (geçmedi) |
| Kafe-restoran | 0,3926 (geçmedi) | 0,3892 (geçmedi) | 0,3810 (geçmedi) | 0,3923 (geçmedi) |
| Ticari ofis | 0,3642 (geçmedi) | 0,3673 (geçmedi) | 0,3566 (geçmedi) | 0,3856 (geçmedi) |
| Yazılım ofisi | 0,3524 (geçmedi) | 0,3555 (geçmedi) | 0,3452 (geçmedi) | 0,3662 (geçmedi) |

Kararı değiştiren duyarlılık sonucu: yok. Eski üç biçim için karar 43 (üç biçim birlikte): ana geçmedi; hafta içi geçmedi; `passanger_cnt` geçmedi; birleştirmesiz geçmedi.

## 6. Doğrulama

- **Sağlama B.3:** aynı kod, eski altı endeksin Spearman, %95 aralık, karar, ulaşımsız, temel çizgi (Spearman, fark, fark aralığı, etiket), karar 43 market sonucu, `skor_ana` ve bootstrap künyesi değerlerini `models/geriye_test_istanbul.json` ile birebir üretti (yuvarlama yok, tam eşitlik): fark sayısı **0**. Üç duyarlılık çözümünde de eski altı endeksin Spearman ve kararları birebir aynı. Tutmasaydı çalışma durur, dosya yazılmazdı.
- kalan birim sayısı = donmuş listedeki kalan birim sayısı: tamam (244)
- birim adları tekil: tamam (244)
- birim hücreleri yedi endeks dosyasında bulundu: tamam (244)
- yeni endeks dosyasında hücre sayısı = ikinci kayıttaki satır sayısı: tamam (18071)
- yeni endeks: h3 tekil, endeks 0-100 aralığında, NaN yok: tamam ([0.0, 100.0])
- yeni endeks: ham_skor, ağırlıklar ve p_* ile yeniden kurulunca en büyük fark <= 1e-9: tamam (2.220446049250313e-16)
- yolcu ölçüsü negatif değil: tamam (180.16712328767125)
- yolcu ölçüsü NaN değil: tamam
- kapsama oranı donmuş özetle aynı: tamam (0.9444925843916806)
- Spearman değerleri [-1, 1] aralığında: tamam
- bootstrap: her seri için geçerli çekim sayısı: nufus_10dk 1000, poi_10dk 1000, skor_ana 1000, market_tek:endeks 1000, market_indirim:endeks 1000, market_supermarket:endeks 1000, market_mahalle_market:endeks 1000, kafe_restoran:endeks 1000, kafe_restoran:ulasimsiz 1000, ticari_ofis:endeks 1000, ticari_ofis:ulasimsiz 1000, yazilim_ofisi:endeks 1000, yazilim_ofisi:ulasimsiz 1000
- yeni profil ağırlık toplamı 1: tamam (1.0)
- Girdi dosyası SHA-256 değerleri başta ve sonda aynı: evet (25 dosya); eski girdilerin (20 dosya) ilk çalıştırmadakiyle aynı olması: evet; yeni endeks, yeni özellik ve yeni profil dosyalarının ikinci kayıttaki SHA-256 ile aynı olması: evet.
- Dondurulan dört dosya, dondurma commit'indeki içerikle aynıdır; yeniden kurulan birim listesi donmuş CSV ile birebir aynıdır; hiçbir dosya düzeltilmedi.
- Olasılık değeri yoktur; Spearman değerleri [-1, 1] aralığındadır; yolcu ölçüsü negatif ya da NaN değildir; hücre ve birim sayıları girdiyle aynıdır; birimler günlük ortalama geçiş adedidir, uzaklık kullanılmadı (metre/kilometre karışıklığı yok).
- pytest: tam pytest (python -m pytest -q): 816 geçti, 0 başarısız (2026-12-18)
- ad taramasi: tools/ad_taramasi.py: AD TARAMASI: TEMİZ (bulgu yok); 424 tekil ad tarandı
- ileriye_kayit --dogrula: tools/ileriye_kayit.py --sehir istanbul --dogrula: kontrol edilen dosya 14; DOĞRULAMA: TAMAM; UYARI satırı yok
- market_tek --dogrula: tools/market_tek.py --sehir istanbul --dogrula: kontrol edilen dosya 3; DOĞRULAMA: TAMAM; UYARI satırı yok
- korunan dosyalar sha256: iş başında ve sonunda 118 korunan dosyanın (ileriye dönük kayıt ve arşiv, profiller, ağırlıklar, endeks özetleri, ilk yaya akışı sonucu, birim listesi, yerleşim çıktıları, eski endeks ve özellik parquet dosyaları, eski görseller, Faz 2-4 raporları, eşik ve görev dosyaları, ikinci kayıt) SHA-256 değerleri aynı; fark 0

## 7. Bilinmeyenler ve sınırlılıklar

- **Düşük ya da yüksek uyumun nedeni bilinmiyor.** Bu çalışma neden ayrıştırmadı. Turnike geçişi yaya sayısı değildir; hat kapasitesi ve aktarma yapısı yolcuyu etkiler; aktarma yolcuları iki hatta da sayılmış olabilir.
- İstasyonlar aday hücrelerin küçük ve merkezî bir alt kümesidir (244 birim, 30 blok); sonuç raysız bölgelere genellenemez; aralıklar geniştir ve yalnızca örnekleme belirsizliğini gösterir (eşleme hatası, ölçüm tanımı ve veri kapsamı hariç). Aralık 0,4'ü içeriyorsa karar nokta değerle verilmiştir ve 0,4'ün altı ile üstü ayırt edilemez.
- **Rakip sayımı sınırlılığı (karar 50):** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor. Çift kayıtlar ayıklanmadı; rakip sayısı yüksek tarafa sapmış olabilir.
- **İkinci çalıştırma:** aynı eşik iki tanım için sınandı; tanım, ilk sonuçlar bilinirken yazıldı (Bölüm 2). Bu yüzden yeni sonuç, bağımsız ve önceden belirlenmiş bir test gibi okunmamalı; iki sonuç birlikte okunur.
- Market sonucunun geçtiği her yerde (ilk çalıştırmadaki gibi): kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı; yerleşim modeli yalnızca-nüfustan ayırt edilemedi (5.4b). Bu raporda yeni Market satırı için yerleşim modeli yeniden kurulmadı; model dört kategoriyi zaten tek pozitif küme olarak kullanır.
- `poi` ve `poi_10dk` içindeki istasyon POI'lerinin etkisi ölçülmedi (yeni Market endeksinde `poi` bileşeni ve toplam POI yoğunluğu temel çizgisi bu POI'leri sayar). Yeni endekste `ulasim` bileşeni olmadığı için ulaşımsız sürüm yoktur.
- Zaman: yolcu 2025, POI 2026-11-18. 2025'te var olmayan istasyonlar yolcu satırı olmadığı için eşlenmez. Dondurulan eşlemenin sınırlılıkları (ad temelli eşleme, 500 m birleştirme, dışarıda kalan birimler) ilk çalıştırma raporundakiyle (`reports/geriye-test.md`, Bölüm 7) aynıdır.
- Eşiği geçmek ya da geçememek iş sonucuyla ilgili bir kanıt değildir. Çıktı göreli bir sıralama endeksidir; Kapı 5 kararı kullanıcınındır.

## 8. Commit kimlikleri ve sıra kanıtı

- Eşik dosyası: 2fbe531 ve 7ac7d2e; ilk çalıştırma görevi: 7208190; eşleme ve birim listesi: ae55db0; karar 50, yeni tanım ve görev dosyası: c47808b; yeni endeks ve ikinci kayıt: 3531c0b. Çalıştırma sırasındaki HEAD: 3531c0b.
- Sonuç dosyaları (`models/geriye_test_market_tek_*.json`, bu rapor, kod ve test) henüz commit edilmedi; commit kimlikleri commit sonrası `git log` ile görülür.

| Sıra | Adım | Commit | Zaman | Not |
|---|---|---|---|---|
| 1 | eşik dosyası, ilk commit | 2fbe531 | 2026-12-10T18:36:42+03:00 | Faz 5: test eşikleri (sonuçlardan önce sabitlendi) |
| 2 | eşik dosyası, temel çizgi tanımları | 7ac7d2e | 2026-12-10T18:45:24+03:00 | Faz 5: eşik dosyasına temel çizgi tanımları (yalnızca-nüfus, yalnızca-merkezilik) |
| 3 | yaya akışı görevi (ilk çalıştırma) | 7208190 | 2026-12-15T20:54:59+03:00 | Faz 5 Adım 5.6: görev dosyası donduruldu (değerlendirici KABUL, Tur 2; yolcu verisinden önce) |
| 4 | yolcu verisi indirme (MANIFEST) | - | 2026-12-15T17:55:54Z | ham dosya git dışı |
| 5 | eşleme ve birim listesi (donduruldu) | ae55db0 | 2026-12-15T21:36:49+03:00 | Faz 5 Adım 5.6 A: istasyon eşlemesi ve birim listesi donduruldu (değerlendirici KABUL; endeksle karşılaştırmadan önce) |
| 6 | karar 50, yeni market tanımı ve görev dosyası | c47808b | 2026-12-17T18:21:58+03:00 | Faz 5 karar 50: tek market endeksi; tanım ve görev, hesaplardan önce (değerlendirici KABUL, Tur 2) |
| 7 | yeni endeks ve ikinci ileriye dönük kayıt | 3531c0b | 2026-12-18T15:10:49+03:00 | Faz 5 tek market endeksi (A): endeks, ikinci ileriye dönük kayıt, Faz 2-4 notu (değerlendirici KABUL, Tur 2) |
| 8 | bu sonuç dosyalarının çalıştırılması | commit yok | 2026-12-18T15:17:11+03:00 | models/geriye_test_market_tek_istanbul.json ve bu rapor |

Zaman sırası (her adım bir öncekinden sonra): doğrulandı. Karar 50 ve yeni endeks commit'leri, Spearman hesabından önce.

