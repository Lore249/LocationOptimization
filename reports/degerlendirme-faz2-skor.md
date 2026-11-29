Karar: KABUL

# Değerlendirme: faz2-skor + faz2-skor-revizyon1 (tur 1/2, tek karar)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-29.
Denetlenen: tasks/faz2-skor.md, tasks/faz2-skor-revizyon1.md, tasks/faz2-kararlar.md (ONAYLI; K9 pay→çekim revizyonu, K10 ±%20), reports/model-skor.md ve listelenen çıktılar.
Bağlam: bu denetim Kapı 2 denetimi DEĞİLDİR. Kapı 2'yi yalnızca kullanıcı geçirir.
Geçici kod (proje dışında, scratchpad): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\skor_denetim\ (bagimsiz.py, mc.py, duy.py, tutarlilik.py, rapor_tablo.py, repro\).

## 1. pytest (gerçek çıktı)
`python -m pytest -q` → `83 passed in 5.27s`. Ajanın iddiasıyla (83 passed) aynı. tests/test_skor.py içinde negatif yön, ağırlıklı toplam, oynatma normalizasyonu (±%50 ve ±%20), bağlarda sıra, ayırt edilemez kuralı, bağ özeti, katkı toplamı = skor ve alt skor testleri var.

## 2. Bağımsız yeniden hesap (temel skor, sıra, alt skorlar, katkılar)
Ajanın tools/skor.py, tools/skor_calistir.py ve tools/siralama.py dosyalarını çağırmadan kendi kodumu yazdım (scipy.stats.rankdata). Girdi: features/h3_ozellikler.parquet, aday == True.
- Aday evren 19.405 hücre (iddiayla aynı).
- Yüzdelik sıra (bağlarda ortalama sıra) = (r−1)/(n−1); rakip için 1 − yüzdelik; K9 ağırlıkları 0,35/0,15/0,10/0,15/0,25; sıra = azalan skora göre, bağlarda en küçük sıra.

| format | max ¦skor farkı¦ (19.405 hücre) | sira birebir | p_* bileşen farkı | talep farkı | arz farkı | katki_* farkı | ¦Σkatkı − skor¦ |
|---|---|---|---|---|---|---|---|
| indirim | 0,0 | True | 0,0 | 2,2e-16 | 0,0 | 0,0 | 2,2e-16 |
| supermarket | 0,0 | True | 0,0 | 2,2e-16 | 0,0 | 0,0 | 2,2e-16 |
| mahalle_market | 0,0 | True | 0,0 | 2,2e-16 | 0,0 | 0,0 | 2,2e-16 |

Ek kontrol: skor = 0,6 × talep_skoru + 0,4 × (1 − arz_skoru) her formatta sağlanıyor (fark 2,2e-16). Yani fırsat skoru K9 formülüyle aynı; alt skorlar yeni bir formül getirmiyor. Her formatta tam 20 hücrenin sırası 20 veya daha iyi. İlk-5 h3 değerleri rapor tablosuyla aynı.

## 3. Sıralama aralığı (±%20, seed 20261129, 1.000 deneme), üç formatın tamamı
(a) Aynı üretici (`np.random.default_rng(20261129).uniform(0.8, 1.2, (1000, 5))`), kendi sıralama kodumla:

| format | sira_p5/p50/p95, p_ilk10, p_ilk20 | ayirt_edilemez (benim / dosya) | korunan ortalama (benim / rapor) | min / p5 / ortanca |
|---|---|---|---|---|
| indirim | 19.405 hücrenin tamamında birebir | 19 / 19, bayraklar birebir | 17,422 / 17,42 | 14 / 16 / 17 |
| supermarket | birebir | 18 / 18, birebir | 18,127 / 18,13 | 14 / 16 / 18 |
| mahalle_market | birebir | 32 / 32, birebir | 16,17 / 16,17 | 7 / 11 / 16 |

(b) Farklı üretici (np.random.RandomState, sütun sütun çekim), yalnızca dağılımın tutarlı olup olmadığını görmek için:
- indirim: ayırt edilemez 20 (dosyada 19; kesişim 19), korunan ortalama 17,31 (fark 0,11)
- supermarket: 18 (kesişim 18), 18,03 (fark 0,10)
- mahalle_market: 30 (kesişim 30), 16,20 (fark 0,03)
- İlk-20 hücrelerde sira_p50 farkı en çok 1, p_ilk20 farkı en çok 0,053.

Dağılım tutarlı: ortalama korunan farkı ±0,5 eşiğinin altında.

(c) Eski ±%50 sürümü (aynı seed): ayırt edilemez 35 / 29 / 57, korunan ortalama 14,88 / 15,93 / 11,96. Raporla aynı.

(d) Yeniden üretilebilirlik: ajanın kodunu, girdilerin kopyasıyla scratchpad\skor_denetim\repro altında yeniden çalıştırdım. Çıkan üç skor_<format>.parquet ve firsat_skoru.parquet proje dosyalarıyla `DataFrame.equals` = True. duyarlilik.json, agirliklar.json ve siralama_h3.csv md5'leri proje dosyalarıyla aynı.

## 4. ayirt_edilemez tanımı
Kod (`ayirt_edilemez_bayrak`): `((sira <= 20) & (p95 > 20)) | ((sira > 20) & (p5 <= 20))`. Bu, tasks/faz2-skor.md'deki tanımın birebir aynısı. Kullanılan aralık ±%20 (revizyon1 ve K10 ile uyumlu). Benim bağımsız bayraklarım dosyayla birebir aynı.

## 5. models/agirliklar.json
- Ağırlıklar nufus_10dk +0,35; isik +0,15; poi_10dk +0,10; rakip_10dk_<format> −0,15; cekim_<format>_a18 +0,25. K9 ile aynı, toplamları 1.
- Yönler ve sütunlar doğru; her bileşenin gerekçesi var.
- Normalizasyon ve skor tanımı yazılı.
- kaynak: "yönetici önerisi, kullanıcı onayı 2026-11-29 (tasks/faz2-kararlar.md); uzman görüşü değildir". Görev dosyasındaki metinle birebir aynı.
- Uyarı alanında "uzman görüşü değildir, kalibre edilmedi" ve "alfa kalibre edilmedi" yazıyor.
- aralik alanı: U(0,8; 1,2), seed 20261129, 1.000 deneme; ±%50 yalnızca duyarlılık olarak.
- esit_agirlik: "KULLANILMADI".

## 6. Dosyalar arası tutarlılık
- features/firsat_skoru.parquet: 58.215 satır (her format 19.405). Format bazında models/skor_<format>.parquet ile `equals` = True (aynı skor, sıra ve tüm sütunlar).
- reports/siralama_h3.csv: 58.215 veri satırı (her format 19.405), NaN yok, h3 her formatta tekil.
  - sira ve ayirt_edilemez parquet dosyalarıyla birebir aynı.
  - CSV'de skor sütunu yok (görevde de istenmiyor). Katkıların toplamı skorla en çok 1,6e-6 farklı.
  - sira_p5/p50/p95 değerlerinde en çok 0,05 fark var. Nedeni CSV'nin `%.6g` biçimiyle yazılması (5 haneli sıralarda ondalık yuvarlanıyor). Kararı etkilemez.
- Raporun üç ilik-20 tablosunu (60 satır) parquet dosyalarıyla karşılaştırdım: sira, aralık, p50, p_ilk20, ayirt_edilemez, talep_skoru ve p_cekim değerlerinde uyumsuz satır yok.

## 7. Duyarlılık (bağımsız; senaryoların tamamı yeniden hesaplandı)
Benim Spearman değerlerim ve ilk-20 örtüşmelerim, duyarlilik.json ile 27 senaryo × formatın tamamında 3 ondalıkta aynı. Örnekler:
- nufus_5dk: 0,995/0,75; 0,995/0,75; 0,994/0,80
- alfa 1,5: 1,0/1,0; 1,0/1,0; 1,0/0,95
- alfa 2,0: 1,0/1,0 (üç formatta)
- pay sürümü: 0,931/0,05; 0,922/0,00; 0,929/0,20
- cikar_nufus: 0,991/0,15; 0,987/0,30; 0,952/0,05

Raporun yan iddiaları da tutuyor:
- çekim ile nufus_10dk Spearman: 0,939 / 0,932 / 0,776
- çekim a18 ile a15 Spearman: 0,99998 / 0,99996 / 0,99779
- rakip sıfır oranı: 0,949 / 0,894 / 0,500

Pay sürümünde ilk-20 örtüşmesi neden çok düşük (ölçüm):
- 20. sınırda bağ YOK. Pay sürümünde 20. skora eşit tek bir hücre var ve ilk 50 skorun hepsi farklı. Düşük örtüşme sınırdaki bağdan değil, gerçek sıra farkından geliyor.
- Farkı yaratan, pay = 1 değerindeki büyük bağ kümesi, yani bölgede rakipsiz hücreler (11.445 / 8.231 / 1.973 hücre). Bu hücrelerin hepsi aynı yüksek yüzdeliği alıyor. Pay sürümünün ilk-20'sinde pay = 1 olan hücre sayısı: indirim 20/20, süpermarket 17/20, mahalle market 12/20.
- Bu hücrelerin temel sıradaki ortancası 701 / 863 / 1.364.
- Tersi yönde, temel ilk-20 hücreleri yoğun ve rekabetli bölgelerde. Pay yüzdeliklerinin ortalaması 0,21 / 0,23 / 0,26; pay sürümündeki sıra ortancaları 490 / 412 / 254.
- Sonuç: pay "rakipsizliği", çekim "erişilebilir nüfusu" ödüllendiriyor. İki sürüm yapısal olarak farklı alanları öne çıkarıyor. K9 revizyonunun gerekçesi (pay 1'e bağlanıyor) ölçümle doğrulandı.

## 8. Rapor zorunlulukları (reports/model-skor.md)
| madde | durum | kanıt |
|---|---|---|
| "alfa kalibre edilmedi" | var | satır 15 "Huff alfa (1,8) kalibre edilmedi"; Bilinmeyenler ilk madde |
| "ağırlıklar uzman görüşü değildir, kalibre edilmedi" | var | Revizyon 1 ikinci madde, satır 15, Bilinmeyenler |
| her sıralama iddiasının yanında sıra aralığı | var | üç ilik-20 tablosunda "aralik" (p5–p95), sira_p50, p_ilk10, p_ilk20, ayirt_edilemez; metinde tek tek hücre için aralıksız sıra iddiası yok |
| ilik-20 tabloları | var | üç format, 20'şer satır; dosyayla uyumlu (bölüm 6) |
| duyarlılık tablosu ve ayırt edilemez sayısı | var | 27 satır; 19 / 18 / 32 (±%50 için 35 / 29 / 57) |
| Huff pay→çekim sapması açıkça yazılmış | var | "SAPMA (kullanıcı talebi 'Huff beklenen payı' ↔ uygulanan)…" gerekçesiyle; pay sürümü duyarlılıkta |
| eşit ağırlık kullanılmadı | var | Revizyon 1 ikinci madde |
| hane verisi yok | var | Revizyon 1 ve Bilinmeyenler |
| ilçe/mahalle "kullanıcı kararı bekliyor", uydurma ad yok | var | "KULLANICI KARARI BEKLİYOR"; raporda ilçe veya mahalle adı yok (yalnızca h3/lat/lng); siralama_mahalle.csv üretilmemiş |
| görev dosyasındaki Bilinmeyenler | var | kuş uçuşu yürüme (Boğaz, köprü, yol ağı yok), kenar hücrelerinde değerler alt sınır, ışık ve POI doğrulanmadı, Overture döngüselliği, zincir "bilinmiyor" %37,7, kapalı mağazalar, hane yok, çözünürlük farkı, çekim ile yürüme nüfusunun örtüşmesi: hepsi var |
| ciro yok | uygun | "ciro" ve "satış" sözcükleri yalnızca olumsuz uyarı olarak geçiyor ("tahmini değildir", "çıkarımı yapılamaz"); sayısal ciro yok |
| "başarılı" iddiası yok | uygun | "'başarılı' kararı değerlendirici ve kullanıcıya aittir"; "Başarı ölçütü" ifadesi görev dosyasındaki terim, sayıyla veriliyor |
| siyasi veri | yok | grep (siyasi/oy/seçim/parti) sonuç vermedi; bileşen listesinde yok |
| gerçek pytest | uygun | 83 passed, benim çalıştırmamla aynı |

## 9. Girdilerin değişmediği
- features/h3_ozellikler.parquet md5 b68b50c3…, mtime 2026-11-29 09:45:23
- features/huff.parquet md5 c649f08e…, 09:31:53
- features/izokron_nufus.parquet md5 a2a00e22…, 09:38:49
- Üçü de önceki KABUL denetimlerinde kaydedilen değerlerle aynı.
- data/islenmis/h3_istanbul.parquet git'te izleniyor ve `git status` temiz; data/ altında huff.parquet'ten yeni dosya yok.
- data/firma/ boş (0 dosya) ve .gitignore'da (`data/firma/`).
- Ajanın yeniden çalıştırmasını scratchpad kopyasında yaptım; proje dosyalarına dokunulmadı.

## Engelleyici olmayan notlar (kararı değiştirmez; Faz 4'e kadar düzeltilmesi önerilir)
1. Senaryo adı `pay_yerine_cekim` (duyarlilik.json ve rapor tablosu) Türkçede "pay yerine çekim", yani temel sürüm diye okunur. Oysa bu senaryoda pay kullanılıyor. Rapor metni "pay sürümü" diye açıklıyor, ama ad `cekim_yerine_pay` olmalı.
2. Rapordaki "sp_ort" sütunu ortancayı gösteriyor (ör. indirim 0,9999 = ortanca 0,99986; ortalama 0,99984). Ad "sp_ortanca" olmalı.
3. reports/siralama_h3.csv `%.6g` ile yazıldığı için 5 haneli sıralarda p5/p50/p95 değerleri 0,05'e kadar yuvarlanıyor. Kesin değerler parquet dosyalarında.
4. Ayırt edilemezlik ve p_ilk20 yalnızca ağırlık oynatmayı kapsıyor. Pay ile çekim arasındaki seçim ilk-20'yi büyük ölçüde değiştiriyor (örtüşme 0,00–0,20). Rapor bunu Bilinmeyenler'de yazıyor. Kapı 2'de kullanıcının bilinçli seçmesi gerekir.

## Kullanıcıya bakılacaklar
1. Huff bileşeni: çekim (temel) mi, pay mı? İki sürümün ilk-20 listeleri neredeyse hiç örtüşmüyor (indirim 1, süpermarket 0, mahalle market 4 ortak hücre). Pay sürümü bölgede rakipsiz hücreleri, çekim sürümü yoğun nüfuslu ve erişilebilir hücreleri öne çıkarıyor. Hangisinin iş sorusuna uyduğuna karar verin.
2. Mahalle market ilk-20'sinde batıdaki (lng ≈ 28,64–28,68) üç hücrenin aralığı çok geniş: 6. sıra 2–64, 12. sıra 2–93, 20. sıra 3–101. 1. sıradaki hücre (aralık 1–4) de aynı kümede. Bu bölgenin öne çıkışını yerel bilgiyle ve haritada gözle kontrol edin.
3. ±%20 aralığı sıralamayı ±%50'ye göre daha kararlı gösteriyor: ayırt edilemez 19/18/32 yerine 35/29/57; mahalle market korunan ortalaması 16,17 yerine 11,96. Rapor ve sunumda hangi aralığın esas alınacağını onaylayın.
