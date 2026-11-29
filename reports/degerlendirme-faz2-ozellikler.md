Karar: KABUL

# Değerlendirme: faz2-ozellikler (skor özellik tablosu ve harita aracı), tur 1/2

Denetlenen: tasks/faz2-ozellikler.md, reports/hesaplama-faz2-ozellikler.md.
Ürünler:
- features/h3_ozellikler.parquet (4394891 B, 2026-11-29 09:45:23, md5 b68b50c3...)
- tools/ozellik_calistir.py (4620 B)
- tools/harita.py (3037 B)
- tests/test_harita.py (1336 B)

Kapı: Bu bir karar kapısı değil. Kapı 2'yi besleyen bir ara ürün denetlendi.

Kısa gerekçe: Ajanın araçlarını hiç çağırmadan iki ayrı yoldan yeniden saydım: tüm hücrelerde 3B kiriş mesafesiyle cKDTree, ayrıca 40 hücrede kaba kuvvet haversine. poi_10dk ve üç rakip sütunu her iki yoldan da birebir tuttu. Birleştirilen sütunların tamamı kaynaklarla TÜM hücrelerde bit düzeyinde aynı. Toptan noktalar gerçekten hariç. Harita aracı sentetik ve gerçek boyutta çalışıyor. Raporda istenen Bilinmeyenler listesi eksiksiz.

## 1. pytest
- `python -m pytest -q` sonucu: `74 passed in 4.94s`. Rapordaki `74 passed in 5.01s` ile aynı; yalnızca süre farklı.
- tests/test_harita.py'de 4 test var: PNG oluşuyor ve imzası doğru, etiketli ve kategorik çizim, NaN değerin çizilmesi, uzunluk uyuşmazlığında ValueError.

## 2. Bağımsız yeniden hesap (scratchpad/ozellik_dogrula.py)
Yöntem:
- Kendi haversine fonksiyonumu yazdım (R = 6371008.8 m).
- Tüm hücreler için ajanın kullandığı BallTree yerine scipy cKDTree kullandım. Noktaları 3B birim vektöre çevirdim; arama yarıçapı kiriş uzunluğu olarak 2R·sin(r/2R), r = 615.38 m.
- Market konumlarını ajanın kullandığı `lat`/`lon` sütunlarından değil, geometry'den aldım.

| Sütun | Kaynak (benim süzgecim) | Tüm hücrelerde uyumsuz (cKDTree) |
|---|---|---|
| poi_10dk | places, 432226 nokta | 0 |
| rakip_10dk_indirim | format == "indirim" ve nokta_turu == "magaza": 126 | 0 |
| rakip_10dk_supermarket | format == "süpermarket" ve magaza: 248 | 0 |
| rakip_10dk_mahalle_market | format == "mahalle market" ve magaza: 9186 | 0 |

- **Kaba kuvvet örneği:** Seed 20261129 ile 40 hücre seçtim: 15 aday hücre, 10 kenar hücresi (bbox sınırına 615 m'den yakın ve POI'si olan; havuz 404 hücre) ve en yoğun 500 POI hücresinden 15'i (poi_10dk 1448 ile 4682 arası). Her hücrede tüm noktalara haversine ile mesafe hesapladım. Uyumsuz hücre-sütun sayısı 0.
- **Toptanın gerçekten hariç olduğu:** Toptanı dahil ederek de saydım. O durumda indirimde 22, süpermarkette 159, mahalle markette 356 hücre farklı çıkıyor. Yani tablodaki değerler toptan hariç sayımla birebir aynı, toptan dahil sayımla değil.
- **Format eşlemesi:** indirim → `rakip_10dk_indirim`, süpermarket → `rakip_10dk_supermarket`, mahalle market → `rakip_10dk_mahalle_market`. Her sütun yalnızca kendi formatının sayımıyla tutuyor (tüm hücrelerde 0 uyumsuzluk). Kod: tools/ozellik_calistir.py satır 14 ve 36.
- **Dağılım:** Raporla aynı.
  - poi_10dk: ortalama 110.00, ortanca 1, %95 665.45, en çok 7276
  - rakip_10dk_mahalle_market: ortalama 2.34, %95 16, en çok 77
  - rakip_10dk_indirim: en çok 7
  - rakip_10dk_supermarket: en çok 4

## 3. Birleştirilen sütunlar (TÜM hücreler, h3 anahtarıyla, tam eşitlik)
- Tablo 40132 x 20. h3 benzersiz; h3 kümesi h3_istanbul ile aynı. NaN yok, negatif yok.
- Tip dağılımı: aday bool, sayımlar int64, diğerleri float64.
- Karşılaştırmalar (her birinde == ile tam eşitlik):
  - lat, lng ve isik: h3_istanbul ile aynı.
  - nufus_5dk ve nufus_10dk: izokron_nufus'un piksel tabanlı sütunlarıyla aynı. Eski `*_hucre` sütunlarıyla aynı değiller; yani eski sütunlar kullanılmamış.
  - 9 çekim sütunu (cekim_<format>_a18/a15/a20): huff.parquet ile aynı.
- Tabloda `*_hucre` adlı sütun yok.
- Not (engelleyici değil): `isik` sütunu h3 ile birleştirilerek değil, sırayla atanmış (`t["isik"] = h["isik"].to_numpy()`, satır 32). Tablo zaten h3_istanbul'dan türetildiği ve `merge(how="left")` sol tablonun sırasını koruduğu için sonuç doğru; benim h3 anahtarıyla yaptığım karşılaştırma tam eşitlik verdi. Görevin "satır sırasına güvenme" kuralı izokron ve huff birleştirmelerinde uygulanmış (`validate="1:1"`).

## 4. Aday bayrağı
- `aday` = nufus > 0. h3 anahtarıyla karşılaştırdım, tüm hücrelerde doğru. 19405 aday var; huff görevindeki talep hücresi sayısıyla aynı. K2 ile tutarlı.

## 5. tools/harita.py (çıktılar yalnızca scratchpad/harita/ altında)
- **Sayısal, etiketli, NaN'lı çizim:** 19 hücre (testtekinden farklı), 1-19 sıra etiketi, bir hücre NaN. PNG 102722 B, 822x1016, 8292 farklı renk. Göz kontrolü: renk skalası doğru, NaN hücre gri, etiketler okunuyor.
- **Kategorik, A-S harfli çizim:** PNG 117150 B, 5720 farklı renk.
- Uzunluk uyuşmazlığında ValueError veriyor.
- **Gerçek boyutta deneme:** 40132 hücre ve log(1 + nufus_10dk) ile çizim **1.1 sn** sürdü. PNG 1041311 B, 689x983. Göz kontrolünde şehir yapısı (Boğaz, Haliç, kıyı çizgisi) tanınıyor.
- Küçük kozmetik notlar (engelleyici değil):
  - 40 bin hücrede siyah hücre kenarları (`edgecolors="k"`, 0.2) haritayı koyulaştırıyor; büyük haritalarda `linewidths=0` önerilir.
  - Dar alanlarda x ekseni etiketleri üst üste biniyor.
  - Bunlar veri-ajani'nin üreteceği haritaların okunabilirliğini etkiler, doğruluğunu etkilemez.

## 6. Rapor (reports/hesaplama-faz2-ozellikler.md)

| İstenen | Kanıt | Sonuç |
|---|---|---|
| Rapor biçimi | Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler | tamam |
| Gerçek pytest çıktısı | `74 passed in 5.01s`; harita testleri `4 passed` | var (benim çalıştırmamla aynı) |
| Sağlamalar | satır sayısı, h3 benzersizliği, NaN ve negatif yok; büyük r ile [432226]x3 ve 126/248/9186 x3; 20 hücrede uyumsuzluk 0 | var |
| Bilinmeyenler: kuş uçuşu (Boğaz, köprü, otoyol yok) | var, hız ve katsayının kalibre edilmediği de yazılı | tamam |
| Bilinmeyenler: kenar hücrelerinde alt sınır | var | tamam |
| Bilinmeyenler: POI hareketlilik vekili, ışık refah vekili (doğrulanmadı) | var | tamam |
| Bilinmeyenler: kapalı mağazalar | var | tamam |
| Bilinmeyenler: rakip ve POI aynı kaynak (Faz 3 döngüsellik riski) | var | tamam |
| Bilinmeyenler: hane verisi yok | var ("Hane/gelir verisi yok") | tamam |
| Ciro | yalnızca olumsuzlama olarak geçiyor ("ciro yok", "ciro/satış değildir") | tamam |
| Skor/sıralama | üretilmemiş; tabloda skor sütunu yok | tamam |

- Rapor harita aracının gerçek boyutta denenmediğini dürüstçe yazmış. Bu denemeyi ben yaptım: 1.1 sn sürdü (Bölüm 5).

## 7. Değişmemesi gereken dosyalar
- features/huff.parquet: md5 c649f08e... Önceki denetimlerde kaydettiğim değerle aynı.
- features/izokron_nufus.parquet: md5 a2a00e22... Önceki denetimlerde kaydettiğim değerle aynı.
- data/:
  - `git status --short data/` boş.
  - h3_istanbul.parquet 1557835 B, mtime 2026-11-28 14:34:34.
  - data/ham/ altındaki dosyaların boyut ve mtime değerleri öncekiyle aynı (marketler 14:29:05, places 14:28:21, viirs 14:25:49, worldpop 13:35:08).
  - data/firma/ boş.
- Benim ürettiğim dosyaların hepsi scratchpad'de; reports/ altına yalnızca bu rapor yazıldı.

## Engelleyici olmayan notlar
1. `isik` sütunu h3 anahtarıyla değil sırayla atanmış (Bölüm 3). Sonuç doğru, ama ileride tablo başka bir sırayla üretilirse kırılabilir; `merge(on="h3")` önerilir.
2. Harita kozmetiği (Bölüm 5): büyük haritalarda kenar çizgilerini kapatmak ve eksen etiketlerinin üst üste binmesini düzeltmek.

Rapor ve ürünlerde ciro tahmini, sıralama iddiası ya da siyasi veri yok.

## Kullanıcıya bakılacaklar
1. Rakip sayıları çok seyrek: indirimde ortalama 0.03, süpermarkette 0.06, ortanca 0, %95 değerleri 0 ve 1. K9'daki "10 dk aynı format rakip sayısı" (−0,15) bu iki formatta pratikte "rakip var/yok" ayrımı yapıyor; yüzdelik sıraya çevrildiğinde çok sayıda bağ oluşacak. Model-ajani'nin bağları nasıl ele aldığına bakın.
2. poi_10dk çok çarpık bir dağılım (ortanca 1, en çok 7276). Hareketlilik vekili olarak doğrulanmadı ve aynı kaynaktan (Overture) geldiği için Faz 3 doğrulamasında döngüsellik riski taşıyor.
3. Harita aracı 40 bin hücrede 1.1 sn'de okunabilir bir harita üretiyor. Veri-ajani haritayı ürettiğinde şehir yapısıyla uyumuna (kıyı, Boğaz) ve renk skalasının (log ya da yüzdelik) seçimine göz atın.
