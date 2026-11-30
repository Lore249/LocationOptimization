# İstanbul'da yeni market için konum fırsatları — rapor taslağı
<!-- kaynak: reports/model-skor.md -->

Durum: TASLAK (Faz 4). Kullanıcı onayı ve Kapı 4 denetimi öncesi; teslim edilmiş sayılmaz.
Şablon: tasks/rapor-sablonu.md. Bu rapor ciro veya satış tahmini içermez; çıktı göreli bir fırsat sıralamasıdır.

## 1. Yönetici özeti
<!-- kaynak: reports/model-skor.md; reports/model-dogrulama.md; reports/veri-h3-ozet.md -->

**Ne yaptık.** İstanbul'un büyük bölümünü kapsayan dikdörtgen bir analiz alanını (doğu boylamı 28,5–29,5, kuzey enlemi 40,8–41,3) 40.132 küçük altıgen hücreye böldük ve içinde nüfus bulunan 19.405 hücreyi yeni bir market açmak için göreli olarak sıraladık. Üç format için ayrı sıralama ürettik: indirim marketi, süpermarket ve mahalle marketi. Her hücrenin sırası tek bir sayı değil, ağırlıklar 1.000 kez rastgele oynatıldığında oluşan bir aralıktır. Analiz alanı İstanbul il sınırıyla aynı değildir: projede il sınırı verisi olmadığından il topraklarının bir kısmı dışarıda, il dışından bazı alanlar içeride kalabilir; alan deniz yüzeyini de içerir.

**En güçlü konumlar (sıra aralığıyla).**
- İndirim marketi: 1. sıra enlem 41,038, boylam 28,86103 (aralık 1–6); 2. sıra enlem 41,03835, boylam 28,85663 (aralık 1–4).
- Süpermarket: 1. sıra enlem 41,07134, boylam 28,97823 (aralık 1–1); 2. sıra enlem 41,03628, boylam 28,88304 (aralık 2–5).
- Mahalle marketi: 1. sıra enlem 41,04673, boylam 28,63761 (aralık 1–4); 2. sıra enlem 41,01045, boylam 28,8867 (aralık 1–12).

**Karar için ne anlama gelir.** Liste, saha incelemesine hangi konumlardan başlanacağını önceliklendirmek için kullanılabilir. Sıra aralıkları geniş olan ve "ayırt edilemez" işaretli konumlar birbirinden güvenilir biçimde ayrılamaz.

**Ne anlama gelmez.** Bu sıralama bir konumun kârlı olacağını, ne kadar satış yapacağını veya bir mağazanın orada başarılı olacağını söylemez.

**En önemli üç sınırlılık.**
1. Sıralama gücünün büyük kısmı nüfustan geliyor: vekil doğrulamada talep skoru (AUC 0,914) yalnızca nüfusa dayalı sıralamayla (AUC 0,916) aynı düzeyde. AUC, bir skorun iki grubu ne kadar iyi ayırdığını gösterir: 0,5 rastgele, 1 kusursuz demektir.
2. Rakip ve Huff bileşenleri (skorun 0,40'ı) vekil doğrulamayla sınanamadı.
3. Ağırlıklar ve model parametreleri kalibre edilmedi; ağırlıklar uzman görüşü değil, yönetici önerisi ve kullanıcı onayıdır.

## 2. Yöntem
<!-- kaynak: reports/model-skor.md; reports/hesaplama-huff.md; reports/hesaplama-h3-arac.md; reports/veri-h3-ozet.md -->

**Birim.** H3 adlı altıgen ızgara kullanıldı (H3 res 9; İstanbul'da bir hücre ortalama yaklaşık 0,116 km²). İlçe ve mahalle sınır verisi projede bulunmadığı için sonuçlar hücre düzeyindedir.

**Veri katmanları.** Nüfus (WorldPop, 100 m çözünürlük), mekânlar ve marketler (Overture Maps), gece ışığı (VIIRS). Ayrıntı: Sınırlılıklar bölümü ve Ek'teki veri künyesi.

**Talep.** Her hücre için 10 dk yürüme mesafesindeki nüfus, gece ışığı (refah göstergesi olarak) ve 10 dk mesafedeki mekân yoğunluğu (hareketlilik göstergesi olarak). Yürüme mesafesi kuş uçuşudur: dakikada 80 m ve dolaşım katsayısı 1,3 ile 10 dk = 615,4 m.

**Arz.** Aynı formattaki rakip market sayısı ve Huff modeli. Huff modeli, bir müşterinin yakın ve çekici mağazaları seçme olasılığını mesafeye göre hesaplar; burada yeni bir mağazanın çevresindeki nüfustan beklenen çekimi verir (nüfus birimi; ciro değildir). Mesafe üssü (alfa) 1,8; etki mesafesi 1.500 m.

**Fırsat skoru.** Beş bileşen hücreler arasında 0–1 aralığına getirildi ve ağırlıklı toplandı (ağırlıklar Ek'teki tabloda; yönetici önerisi, kullanıcı onayı; uzman görüşü değildir). Talebi yüksek, arzı düşük hücre yüksek skor alır.

**Sıralama aralığı.** Ağırlıklar ±%20 aralığında 1.000 kez rastgele oynatıldı (seed 20261129; seed, rastgele denemelerin aynı komutla birebir tekrarlanabilmesini sağlayan sabit başlangıç sayısıdır). Her hücre için, en düşük ve en yüksek %5'lik denemeler dışarıda bırakıldığında kalan sıra aralığı "sıra aralığı" olarak verildi. İlk 20 sınırında aralığı bu sınırı aşan hücreler "ayırt edilemez" işaretlendi.

## 3. İstanbul ilçe ve mahalle sıralaması
<!-- kaynak: reports/model-skor.md -->

**Önemli not.** Projede ilçe ve mahalle sınır verisi yoktur; kullanıcı kararıyla sıralama H3 hücresi düzeyinde verilir. Konumlar enlem ve boylamla gösterilir; ilçe veya mahalle adı yazılmamıştır. Konumu haritada bulmak için enlem ve boylam bir harita uygulamasına girilebilir.

**Tablo nasıl okunur.** "Sıra aralığı", ağırlık oynatmada en düşük ve en yüksek %5'lik denemeler dışarıda bırakıldığında hücrenin aldığı sıraların aralığıdır. "İlk 20 olasılığı" denemelerin yüzde kaçında hücrenin ilk 20 içinde kaldığıdır. Aynı semtteki komşu hücreler listede yan yana çıkabilir. Format başına ilk 20 hücre aşağıdadır; bileşen değerleri reports/model-skor.md dosyasındadır.

### İndirim marketi (ilk 20)
<!-- kaynak: reports/model-skor.md -->

| Sıra | Enlem | Boylam | Sıra aralığı | İlk 20 olasılığı | Ayırt edilemez |
|---|---|---|---|---|---|
| 1 | 41,038 | 28,86103 | 1–6 | %100 | Hayır |
| 2 | 41,03835 | 28,85663 | 1–4 | %100 | Hayır |
| 3 | 41,05418 | 28,87179 | 1–6 | %100 | Hayır |
| 4 | 41,03536 | 28,8585 | 2–6 | %100 | Hayır |
| 5 | 41,05453 | 28,86739 | 2–8 | %100 | Hayır |
| 6 | 40,99782 | 28,903 | 2–8 | %100 | Hayır |
| 7 | 41,0351 | 28,6785 | 4–13 | %100 | Hayır |
| 8 | 41,04822 | 28,87554 | 6–13 | %100 | Hayır |
| 9 | 41,00046 | 28,90553 | 7–19 | %96 | Hayır |
| 10 | 41,03502 | 28,8629 | 8–17 | %99 | Hayır |
| 11 | 40,99484 | 28,90487 | 7–23 | %92 | Evet |
| 12 | 41,0512 | 28,87367 | 8–20 | %97 | Hayır |
| 13 | 41,00081 | 28,90113 | 10–25 | %83 | Evet |
| 14 | 41,05751 | 28,86552 | 10–24 | %80 | Evet |
| 15 | 41,03238 | 28,86038 | 11–28 | %68 | Evet |
| 16 | 41,0 | 28,83886 | 11–25 | %79 | Evet |
| 17 | 41,03212 | 28,68039 | 9–27 | %66 | Evet |
| 18 | 41,05154 | 28,86927 | 11–27 | %60 | Evet |
| 19 | 41,01228 | 28,82695 | 12–24 | %63 | Evet |
| 20 | 41,01263 | 28,82255 | 13–26 | %59 | Evet |

İndirim formatında 11. sıra ve 13–20. sıralar "ayırt edilemez" işaretlidir; bu konumlar birbirinden güvenilir biçimde ayrılamaz.

### Süpermarket (ilk 20)
<!-- kaynak: reports/model-skor.md -->

| Sıra | Enlem | Boylam | Sıra aralığı | İlk 20 olasılığı | Ayırt edilemez |
|---|---|---|---|---|---|
| 1 | 41,07134 | 28,97823 | 1–1 | %100 | Hayır |
| 2 | 41,03628 | 28,88304 | 2–5 | %100 | Hayır |
| 3 | 41,07099 | 28,98264 | 2–7 | %100 | Hayır |
| 4 | 41,07994 | 28,97702 | 3–6 | %100 | Hayır |
| 5 | 41,03593 | 28,88745 | 3–6 | %100 | Hayır |
| 6 | 41,07168 | 28,97383 | 3–8 | %100 | Hayır |
| 7 | 41,03892 | 28,88557 | 5–8 | %100 | Hayır |
| 8 | 41,00621 | 28,86844 | 8–13 | %100 | Hayır |
| 9 | 41,07661 | 28,9833 | 5–14 | %100 | Hayır |
| 10 | 41,00885 | 28,87097 | 9–15 | %100 | Hayır |
| 11 | 41,03662 | 28,87864 | 9–19 | %98 | Hayır |
| 12 | 41,07397 | 28,98076 | 9–20 | %96 | Hayır |
| 13 | 41,0687 | 28,9757 | 8–28 | %79 | Evet |
| 14 | 41,0773 | 28,97449 | 9–25 | %80 | Evet |
| 15 | 41,03364 | 28,88052 | 11–26 | %82 | Evet |
| 16 | 41,01975 | 28,87668 | 13–21 | %93 | Evet |
| 17 | 41,00357 | 28,86592 | 11–27 | %72 | Evet |
| 18 | 41,03926 | 28,88117 | 12–28 | %69 | Evet |
| 19 | 41,01447 | 28,87162 | 14–24 | %71 | Evet |
| 20 | 41,01711 | 28,87415 | 15–23 | %72 | Evet |

Süpermarket formatında 13–20. sıralar "ayırt edilemez" işaretlidir.

### Mahalle marketi (ilk 20)
<!-- kaynak: reports/model-skor.md -->

| Sıra | Enlem | Boylam | Sıra aralığı | İlk 20 olasılığı | Ayırt edilemez |
|---|---|---|---|---|---|
| 1 | 41,04673 | 28,63761 | 1–4 | %100 | Hayır |
| 2 | 41,01045 | 28,8867 | 1–12 | %100 | Hayır |
| 3 | 41,0108 | 28,8823 | 2–13 | %100 | Hayır |
| 4 | 41,01344 | 28,88483 | 3–17 | %98 | Hayır |
| 5 | 41,01309 | 28,88923 | 5–19 | %96 | Hayır |
| 6 | 41,04938 | 28,64013 | 2–64 | %70 | Evet |
| 7 | 41,05039 | 28,81136 | 6–17 | %100 | Hayır |
| 8 | 41,03088 | 28,91573 | 6–23 | %90 | Evet |
| 9 | 41,01642 | 28,88296 | 7–25 | %86 | Evet |
| 10 | 41,01941 | 28,88108 | 6–29 | %82 | Evet |
| 11 | 41,0474 | 28,81324 | 8–20 | %96 | Hayır |
| 12 | 40,9755 | 28,67838 | 2–93 | %64 | Evet |
| 13 | 41,0272 | 28,81757 | 11–26 | %79 | Evet |
| 14 | 41,00781 | 28,88418 | 10–31 | %72 | Evet |
| 15 | 41,01413 | 28,87603 | 8–38 | %64 | Evet |
| 16 | 41,01894 | 28,81439 | 10–39 | %70 | Evet |
| 17 | 41,02789 | 28,91761 | 14–24 | %76 | Evet |
| 18 | 41,01378 | 28,88043 | 11–34 | %65 | Evet |
| 19 | 41,00643 | 28,90178 | 11–36 | %59 | Evet |
| 20 | 41,05202 | 28,64265 | 3–101 | %50 | Evet |

Mahalle marketi sıralaması üç format içinde en kararsız olanıdır: 6. sıradaki hücrenin aralığı 2–64, 12. sıradakinin 2–93, 20. sıradakinin 3–101'dir ve ağırlık oynatmada ilk 20'den ortalama 16,17 hücre korunur (indirimde 17,42, süpermarkette 18,13).

## 4. Beyaz alan haritası
<!-- kaynak: reports/veri-faz2-harita.md; reports/veri-viirs-istanbul.md -->

"Beyaz alan", talebi yüksek ama aynı formatta arzı düşük alanlardır; bu raporda fırsat skoru haritası olarak gösterilir. Format başına üç harita vardır:

| Format | Fırsat skoru | İlk 20 (her hücre ayrı panelde, sıra numarasıyla) | Sıralama belirsizliği |
|---|---|---|---|
| İndirim marketi | `harita_firsat_skoru_indirim_istanbul_<yıl>.png` | `harita_ilk20_indirim_paneller_istanbul_<yıl>.png` | `harita_siralama_belirsizligi_indirim_istanbul_<yıl>.png` |
| Süpermarket | `harita_firsat_skoru_supermarket_istanbul_<yıl>.png` | `harita_ilk20_supermarket_paneller_istanbul_<yıl>.png` | `harita_siralama_belirsizligi_supermarket_istanbul_<yıl>.png` |
| Mahalle marketi | `harita_firsat_skoru_mahalle_market_istanbul_<yıl>.png` | `harita_ilk20_mahalle_market_paneller_istanbul_<yıl>.png` | `harita_siralama_belirsizligi_mahalle_market_istanbul_<yıl>.png` |

Dosyalar reports/ klasöründedir; `<yıl>` nüfus ve gece ışığı verisinin yılıdır (2025) (tam dosya adları: reports/veri-faz2-harita.md).

**Okuma notları.** Şehir ölçeğindeki haritalar yalnızca genel konumu gösterir; sıra numaraları için panelli haritalara ve bölüm 3'teki tablolara bakılmalıdır. Belirsizlik haritalarının renk ölçeği formatlar arasında farklıdır; formatlar renge bakılarak karşılaştırılmamalıdır. Haritalarda yol veya kıyı çizgisi gibi bir taban harita yoktur.

## 5. Doğrulama

### Vekil doğrulama
<!-- kaynak: reports/model-dogrulama.md -->

**Ne sınandı.** Gerçek mağaza performans verisi olmadığı için dolaylı bir test yapıldı: talep skoru, içinde zinciri bilinen en az bir market bulunan hücreleri (3.462 hücre; taban oran %17,8 — yani rastgele seçilen bir hücrenin pozitif olma olasılığı) diğer hücrelerden ayırabiliyor mu? Rakip ve Huff bileşenleri bu testte kullanılmadı, çünkü ikisi de market konumlarından türetilir; mekân yoğunluğundan da marketler çıkarıldı.

| Skor | AUC | İlk 1.000 hücrede isabet | Taban orana göre kat | Spearman |
|---|---|---|---|---|
| Talep skoru | 0,914 | %75,8 | 4,25 | 0,552 |
| Yalnızca nüfus | 0,916 | %77,9 | 4,37 | 0,554 |
| Rastgele sıralama (ortalama) | 0,500 | %17,9 | — | 0,000 |

AUC, rastgele bir pozitif hücrenin rastgele bir etiketsiz hücreden yüksek skor alma olasılığıdır (0,5 = rastgele, 1 = kusursuz). "Taban orana göre kat", ilk 1.000 hücredeki pozitif oranının taban orana bölümüdür. Spearman, skor sırası ile hücredeki zincir market sayısı sırası arasındaki uyumdur (0 = ilişkisiz, 1 = aynı sıra). Rastgele sıralamanın %95 aralığı AUC için 0,489–0,510'dur; talep skoru bu aralığın çok dışındadır.

**Coğrafi bloklu katlama.** Hücreler 109 bloğa ve 5 katlamaya ayrıldı (çözünürlük düzeyi 6 üst hücreleri: her blok, analizdeki küçük hücrelerin birleşiminden oluşan daha büyük bir altıgen bölgedir; komşu hücreler aynı blokta kalır; hücre bazında rastgele bölme yok). Talep skorunun AUC değeri katlamalarda 0,881 ile 0,944 arasında, ortalama 0,912. Model eğitilmediği için bu katlamalar bir eğitim/test ayrımı değil, metriğin şehrin farklı bölgelerinde ne kadar değiştiğinin ölçüsüdür.

**Ablasyon (bileşen çıkarma).** AUC'deki değişim: nüfus çıkarılınca -0,0216 (düşüş); ışık çıkarılınca 0,0038 (artış; AUC 0,918); mekân yoğunluğu çıkarılınca -0,0017 (küçük düşüş).

**Sonuç.** Bu bir makullük testidir, kanıt değildir. Talep skoru rastgeleden belirgin biçimde iyi, ancak yalnızca nüfusa dayalı sıralamayla aynı düzeydedir. Işık ve mekân yoğunluğu bu testte nüfusa ek ayırt etme gücü göstermedi. Kullanıcı kararıyla Faz 2 ağırlıkları değiştirilmedi; bu bulgu sınırlılık olarak raporlanır.

### Uzman değerlendirmesi
<!-- kaynak: reports/model-uzman-paketi.md -->

Her format için kör (puansız) bir uzman paketi hazırlandı: 25 konum karışık sırada harflerle verilir; pakette skor, sıra veya grup bilgisi yoktur; uzmanlar için 5 boş form vardır; sistem sırasını gösteren anahtar ayrı tutulur ve pakete girmez. Kullanıcı kararıyla uzman değerlendirmesi projenin sonunda yapılacaktır; sonuç bu taslakta YOKTUR. Uzman sıralaması geldiğinde sistem sırasıyla karşılaştırılacaktır. Bu rapordaki konumların bir kısmı uzman paketlerinde de yer aldığından, rapor (ve proje deposu) uzman değerlendirmesi bitmeden uzmanlarla paylaşılmamalıdır; aksi halde kör test bozulur.

## 6. Sınırlılıklar
<!-- kaynak: reports/model-skor.md; reports/model-dogrulama.md; reports/hesaplama-huff.md; reports/veri-viirs-istanbul.md; reports/model-araclar.md; reports/veri-h3-ozet.md -->

- **Ciro tahmini yoktur.** Bu rapor hiçbir konum için satış, ciro veya kârlılık tahmini vermez. Huff "beklenen çekim" değeri nüfus birimidir; ciro değildir.
- **Vekil doğrulama bir makullük testidir.** Bir zincirin bir konumda bulunması o konumun yeni bir mağaza için iyi olduğu anlamına gelmez; mevcut mağaza başarılı mağaza demek değildir (kapanan mağazalar veride görünmez). Etiketsiz hücreler negatif sayılamaz.
- **Nüfus baskınlığı ve arz tarafı.** Sıralama gücünün büyük kısmı nüfustan geliyor. Rakip ve Huff bileşenleri skorun 0,40'ını oluşturur ve vekil doğrulamayla sınanamadı.
- **Kalibre edilmeyen parametreler.** Ağırlıklar, Huff mesafe üssü (alfa 1,8), yürüme hızı ve dolaşım katsayısı kalibre edilmedi. Ağırlıklar uzman görüşü değildir.
- **Huff ölçüsü seçimi.** Huff bileşeninde "çekim" yerine "pay" kullanılsaydı ilk 20 listesi büyük ölçüde değişirdi (ilk 20 örtüşmesi indirimde 0,05, süpermarkette 0,00, mahalle marketinde 0,20). Çekim, payda çok sayıda rakipsiz hücre aynı değere bağlandığı için seçildi.
- **Rakip bileşeni seyrek.** İndirim formatında hücrelerin %94,9'unda, süpermarkette %89,4'ünde aynı formatta rakip yoktur; bu formatlarda rakip bileşeni pratikte yalnızca var/yok bilgisi taşır.
- **Gece ışığı kaba çözünürlüktedir.** Bir gece ışığı pikseli bir H3 hücresinden büyüktür; komşu hücreler aynı ışık değerini alabilir, bu nedenle ışık bileşeni hücreler arasında ince ayrım yapmaz.
- **Yürüme mesafesi kuş uçuşudur.** Köprü, otoyol, Boğaz, demiryolu ve eğim hesaba katılmaz; Boğaz'ın iki yakası arasındaki kuş uçuşu yakınlık gerçek yürüme erişimi değildir.
- **Veri kalitesi.** Market kayıtlarının %37,7'sinde zincir bilinmiyor; yalnızca zinciri bilinmeyen market içeren 775 hücre doğrulamada etiketsiz sayıldı. Market kategorisi dışında kalıp adında market, bakkal, şarküteri veya büfe geçen mekânlar mekân yoğunluğunda kaldı; sayıları ad eşleme desenine göre yaklaşık 2.100 ile 2.700 arasındadır (bağımsız sayımlar 2.074 ile 2.731 arasında; bir sayımda 2.619). Kapalı mağazalar ayırt edilemiyor. Hane sayısı verisi yok.
- **İlçe ve mahalle düzeyi yok.** Sınır verisi olmadığından sonuçlar yalnızca hücre düzeyindedir.
- **Analiz alanı il sınırı değildir.** Tüm veri doğu boylamı 28,5–29,5 ve kuzey enlemi 40,8–41,3 arasındaki dikdörtgene kırpıldı. İl sınırı verisi olmadığından ilin bir kısmı dışarıda, il dışından bazı alanlar içeride kalabilir; alan deniz yüzeyini de içerir. Toplamlar (nüfus, mekân sayısı) İstanbul il toplamı değil, bu dikdörtgenin toplamıdır.
- **Veri kaynakları ve tarihleri.** Nüfus: WorldPop R2025A v1 (yıl 2025). Mekânlar: Overture Maps Places, 2026-11-18 sürümü (tam sürüm kimliği data/KUNYE.md'de). Gece ışığı: VIIRS V2.2 (yıl 2025; karşılaştırma için 2019 V2.1 ve 2023 V2.2). Tüm veriler aynı dönemin anlık görüntüsüdür.

## 7. Ek

### Ağırlıklar
<!-- kaynak: reports/model-skor.md -->

| Bileşen | Yön | Ağırlık | Gerekçe |
|---|---|---|---|
| 10 dk yürüme nüfusu | + | 0,35 | Talebin temel ölçüsü (hane verisi yok) |
| Gece ışığı | + | 0,15 | Refah göstergesi (doğrulanmadı) |
| 10 dk mekân yoğunluğu | + | 0,10 | Hareketlilik göstergesi (doğrulanmadı) |
| Aynı format rakip sayısı | − | 0,15 | Arz baskısı |
| Huff beklenen çekim | + | 0,25 | Rekabet altında beklenen çekim (nüfus birimi) |

Kaynak: yönetici önerisi, kullanıcı onayı; uzman görüşü değildir, kalibre edilmedi. Ayrıntı: models/agirliklar.json, tasks/faz2-kararlar.md.

### Veri künyesi
<!-- kaynak: reports/veri-h3-ozet.md; reports/veri-viirs-istanbul.md; reports/hesaplama-huff.md; reports/model-araclar.md -->

| Kaynak | Sürüm / tarih | Çözünürlük ve kapsam | Kullanım | Lisans |
|---|---|---|---|---|
| WorldPop Global2 nüfus, Türkiye (constrained) | R2025A v1, yıl 2025; çekim 2026-11-28 | 100 m piksel; analiz dikdörtgenine kırpıldı; BM nüfus toplamına göre düzeltilmemiş sürüm | 10 dk yürüme nüfusu ve hücre nüfusu (dikdörtgen içindeki toplam 16.423.820,92 kişi; İstanbul il nüfusu değildir) | CC BY 4.0, atıf zorunlu |
| Overture Maps Places | 2026-11-18 sürümü (tam kimlik: data/KUNYE.md); çekim 2026-11-28 | Nokta veri; analiz dikdörtgeni içi | 432.226 mekân; 9.615 market (dikdörtgen içi) | Kaynağa göre CDLA Permissive 2.0 / Apache 2.0 (NOTICE gerekli) / CC0 1.0 |
| VIIRS gece ışığı (EOG), Earth Engine | V2.2 yıl 2025 (karşılaştırma: 2019 V2.1, 2023 V2.2); çekim 2026-11-28 | Doğal 15 arc-sn ızgara; analiz dikdörtgeni | Hücre merkezindeki gece ışığı değeri | Lisans koşulları doğrulanmadı; atıf: Earth Observation Group |
| Türetilmiş tablo | H3 res 9; üretim 2026-11-28 | Analiz dikdörtgeni: doğu boylamı 28,5–29,5, kuzey enlemi 40,8–41,3 | 40.132 hücre | Girdi lisanslarına tabidir |

Siyasi kategoriler ve parti teşkilatı adları mekân verisinden çıkarılmıştır; rapor siyasi veri içermez. Ayrıntılı künye: data/KUNYE.md. Atıflar ve lisans yükümlülükleri: ATTRIBUTION.md, NOTICE-Foursquare.txt.
