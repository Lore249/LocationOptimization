# Vekil doğrulama: talep skoru ve zincir market konumları (makullük testi)

Bu bir **makullük testi**dir; kanıt değildir. Ciro veya satış tahmini içermez. Denetimli model kurulmamıştır; ağırlıklar öğrenilmemiş, kalibre edilmemiştir. Sonucun yorumu ve başarı kararı degerlendirici ile kullanıcıya aittir. Tüm sayılar models/dogrulama.json dosyasından tools/dogrulama_rapor.py ile üretilmiştir.

## Özet ve kapsam

- Evren: 19.405 aday hücre (nufus > 0).
- Pozitif (zinciri bilinen en az bir market): **3.462** hücre; taban oran **17,8%**. Kalan hücreler ETİKETSİZdir (negatif değil).
- Toptan zincirler (metro, bizim_toptan) hariç pozitif sayısı: 3.454.
- Talep skoru (doğrulama sürümü): nufus_10dk, isik, poi_10dk_market_haric bileşenlerinin evren içi yüzdelik sıralarının ağırlıklı toplamı; normalize ağırlıklar: isik 0,250, nufus 0,583, poi 0,167. Rakip yoğunluğu ve Huff çekimi KULLANILMADI (market konumlarından türetildikleri için döngüsel).
- Spearman: skor ile hücredeki bilinen zincir market sayısı arasında.
- Seed 20261129, rastgele temel çizgi 1000 permütasyon.

## 1. Ana metrikler (tüm aday evren)

| Skor | AUC | ilk-100 isabet | ilk-100 lift | ilk-500 isabet | ilk-500 lift | ilk-1000 isabet | ilk-1000 lift | Spearman |
|---|---|---|---|---|---|---|---|---|
| Talep skoru | 0,914 | 87,0% | 4,88 | 77,8% | 4,36 | 75,8% | 4,25 | 0,552 |
| Yalnızca nüfus | 0,916 | 86,0% | 4,82 | 82,0% | 4,60 | 77,9% | 4,37 | 0,554 |
| Rastgele (ortalama) | 0,500 | 17,8% |  | 17,8% |  | 17,9% |  | 0,000 |
| Rastgele p2,5 | 0,489 | 10,0% |  | 14,4% |  | 15,6% |  | -0,014 |
| Rastgele p97,5 | 0,510 | 25,0% |  | 21,0% |  | 20,2% |  | 0,014 |

Rastgele satırlarında lift sütunu boştur (isabet oranı taban orana eşit beklenir). Rastgele aralığı %95 permütasyon aralığıdır; talep skoru ve nüfus bu aralığın çok dışındadır, yani skorlar etiketli konumlarla rastgele olandan belirgin biçimde ilişkilidir. Bu, ilişkinin nedeni (nüfus ve ticari yoğunluğun birlikte çıkması) hakkında bilgi vermez.

### Temel çizgilere göre fark (talep skoru eksi temel çizgi)

| Ölçüt | Talep | Yalnızca nüfus | Talep - nüfus | Talep - rastgele ort. |
|---|---|---|---|---|
| AUC | 0,914 | 0,916 | -0,0013 | 0,4141 |
| Spearman | 0,552 | 0,554 | -0,0018 | 0,5520 |
| ilk-100 isabet | 0,870 | 0,860 | 0,0100 | 0,6925 |
| ilk-500 isabet | 0,778 | 0,820 | -0,0420 | 0,6001 |
| ilk-1000 isabet | 0,758 | 0,779 | -0,0210 | 0,5793 |

Gözlem: talep skorunun AUC değeri yalnızca-nüfus temel çizgisinin altında veya eşit; ışık ve POI bileşenlerinin bu ölçütte nüfusa ek bir ayırt etme gücü getirdiği görülmüyor.

## 2. Coğrafi bloklu katlamalar (H3 res-6 blokları)

109 res-6 blok seed ile 5 katlamaya atanmıştır (hücre değil BLOK atanır; rastgele CV yoktur). **Model eğitilmediği için bu katlamalar eğitim/test ayrımı değildir**: ağırlıklar sabit olduğundan katlamalar yalnızca mekânsal olarak ayrık alt örneklerde metriğin değişkenliğini ölçer. Skorlar tüm evren üzerinden hesaplanmış, metrik katlama içinde alınmıştır. Not: ilk-k isabeti katlamalarda sabit k (100, 500, 1.000) ile alındığından, büyüklüğü ve pozitif oranı farklı katlamalar arasında ve tam evren değerleriyle doğrudan karşılaştırılamaz; katlamalar arası karşılaştırmada AUC veya lift kullanılmalıdır.

**Talep skoru**

| Katlama | Hücre | Pozitif | AUC | ilk-100 | ilk-500 | ilk-1000 | ilk-1000 lift | Spearman |
|---|---|---|---|---|---|---|---|---|
| 0 | 4422 | 1090 | 0,895 | 75,0% | 71,0% | 67,8% | 2,75 | 0,593 |
| 1 | 4596 | 1033 | 0,881 | 86,0% | 74,8% | 63,8% | 2,84 | 0,557 |
| 2 | 3524 | 310 | 0,923 | 59,0% | 46,6% | 28,7% | 3,26 | 0,415 |
| 3 | 3457 | 442 | 0,917 | 75,0% | 55,0% | 39,3% | 3,07 | 0,484 |
| 4 | 3406 | 587 | 0,944 | 84,0% | 71,4% | 55,5% | 3,22 | 0,582 |
| ortalama |  |  | 0,912 | 75,8% | 63,8% | 51,0% | 3,03 | 0,526 |
| std |  |  | 0,025 | 10,7% | 12,3% | 16,6% | 0,23 | 0,075 |
| min |  |  | 0,881 | 59,0% | 46,6% | 28,7% | 2,75 | 0,415 |
| maks |  |  | 0,944 | 86,0% | 74,8% | 67,8% | 3,26 | 0,593 |

**Yalnızca nüfus**

| Katlama | Hücre | Pozitif | AUC | ilk-100 | ilk-500 | ilk-1000 | ilk-1000 lift | Spearman |
|---|---|---|---|---|---|---|---|---|
| 0 | 4422 | 1090 | 0,897 | 84,0% | 73,2% | 68,4% | 2,77 | 0,597 |
| 1 | 4596 | 1033 | 0,881 | 89,0% | 73,0% | 64,4% | 2,87 | 0,558 |
| 2 | 3524 | 310 | 0,925 | 61,0% | 47,4% | 28,8% | 3,27 | 0,417 |
| 3 | 3457 | 442 | 0,921 | 81,0% | 56,4% | 39,6% | 3,10 | 0,489 |
| 4 | 3406 | 587 | 0,944 | 89,0% | 71,8% | 55,4% | 3,21 | 0,583 |
| ortalama |  |  | 0,914 | 80,8% | 64,4% | 51,3% | 3,05 | 0,529 |
| std |  |  | 0,025 | 11,6% | 11,8% | 16,8% | 0,22 | 0,075 |
| min |  |  | 0,881 | 61,0% | 47,4% | 28,8% | 2,77 | 0,417 |
| maks |  |  | 0,944 | 89,0% | 73,2% | 68,4% | 3,27 | 0,597 |

### Res-5 blok duyarlılığı (yalnızca AUC; 23 blok)

| Skor | Katlama 0 | Katlama 1 | Katlama 2 | Katlama 3 | Katlama 4 | Ortalama | Std |
|---|---|---|---|---|---|---|---|
| Talep skoru | 0,897 | 0,902 | 0,893 | 0,911 | 0,856 | 0,892 | 0,021 |
| Yalnızca nüfus | 0,898 | 0,900 | 0,895 | 0,905 | 0,864 | 0,892 | 0,016 |

## 3. Duyarlılık: toptan zincirler hariç pozitif tanımı

Pozitif sayısı: 3.454 (ana tanımda 3.462).

| Skor | AUC | ilk-100 isabet | ilk-100 lift | ilk-500 isabet | ilk-500 lift | ilk-1000 isabet | ilk-1000 lift | Spearman |
|---|---|---|---|---|---|---|---|---|
| Talep skoru | 0,914 | 87,0% | 4,89 | 77,8% | 4,37 | 75,7% | 4,25 | 0,551 |
| Yalnızca nüfus | 0,915 | 86,0% | 4,83 | 81,8% | 4,60 | 77,8% | 4,37 | 0,553 |

## 4. Ablasyon (özellik ailesi)

Çıkarılan ailede kalan ağırlıklar yeniden normalize edilmiştir. Farklar tam talep skoruna göredir.

| Sürüm | AUC | Fark AUC | ilk-1000 isabet | Fark isabet | Spearman | Fark Spearman |
|---|---|---|---|---|---|---|
| cikar_isik | 0,918 | 0,0038 | 79,0% | 0,032 | 0,557 | 0,0052 |
| cikar_nufus | 0,893 | -0,0216 | 59,7% | -0,161 | 0,523 | -0,0294 |
| cikar_poi | 0,913 | -0,0017 | 75,4% | -0,004 | 0,550 | -0,0023 |
| poi_10dk_surumu_BILGI_DONGUSEL | 0,914 | 0,0002 | 76,0% | 0,002 | 0,552 | 0,0003 |
| poi_gida_haric_surumu | 0,914 | -0,0000 | 75,8% | 0,000 | 0,552 | -0,0000 |
| tam | 0,914 | 0,0000 | 75,8% | 0,000 | 0,552 | 0,0000 |
| tek_isik | 0,869 | -0,0455 | 44,7% | -0,311 | 0,490 | -0,0618 |
| tek_nufus | 0,916 | 0,0013 | 77,9% | 0,021 | 0,554 | 0,0018 |
| tek_poi | 0,903 | -0,0117 | 66,0% | -0,098 | 0,537 | -0,0154 |

`poi_10dk_surumu_BILGI_DONGUSEL` yalnızca bilgi içindir; market POI'lerini içerir ve döngüseldir, karar için kullanılmaz. `poi_gida_haric_surumu` gıda ve market kategorilerinin tamamını çıkarır.

## 5. Tekrarlanabilirlik

Aynı komut iki kez, farklı çıktı yoluna çalıştırıldı:

```
python tools/dogrulama_calistir.py
python tools/dogrulama_calistir.py --cikti models/dogrulama_tekrar.json
python tools/dogrulama_calistir.py --karsilastir models/dogrulama.json models/dogrulama_tekrar.json
BİREBİR AYNI (zaman damgası hariç)
```

Girdi dosyası md5'leri (dogrulama.json): h3_istanbul: 3f3baa9217c88ee784c00c26b15216e4; h3_ozellikler: b68b50c3253ea7aa26d8238d5dc178d2; poi_market_haric: 1cd901d25a170e23db8c47b5f447932a

## Sınırlılıklar ve bilinmeyenler

- **Döngüsellik.** Pozitif etiket (zincir market konumu) ve POI bileşeni aynı kaynaktan (Overture) gelir. Market kategorileri POI sayımından çıkarılsa da kalan POI yoğunluğu ticari yoğunluğu ölçer ve market konumlarıyla birlikte değişir. Rakip ve Huff çekimi bu nedenle doğrulamada kullanılmadı. Ayrıca (değerlendirici bulgusu) market/gıda kategorisi dışında kalıp adında market, bakkal, şarküteri veya büfe geçen POI'ler talep skorunun POI bileşeninde kalıyor; döngüsellik tam kalkmıyor. Sayı ad eşleme desenine bağlıdır: yaklaşık 2.100-2.700 (bağımsız sayımlar 2.074-2.731 arasında). Bir sayımda 2.619 çıktı (kalan POI'lerin %0,62'si); yöntemi: gıda ve market kategorileri çıkarıldıktan sonra kalan POI'lerin adında market, bakkal, şarküteri veya büfe sözcüğü geçenler; Türkçe karakterler normalize edilmiş, büyük/küçük harf duyarsız, kelime sınırlı eşleme. Bu kayıtların etkisi ayrıca ölçülmedi.
- **(b) kümesi.** Market dosyasında olmayıp market kategorisinde yer alan 31 kayıt kapalı değildir; operating_status boş (açık) olup mağaza dışı süzgeciyle dışarıda kalmış kayıtlardır.
- **Zincir stratejisi.** Zincirler konumu kendi stratejilerine göre seçer (ör. indirim zincirleri yoğun mahalle ağı kurar). Bir zincirin bir konumda bulunması o konumun yeni bir mağaza için iyi olduğu anlamına gelmez.
- **Mevcut mağaza başarılı mağaza demek değildir.** Kapanan mağazalar görünmez (operating_status boş); hayatta kalma ve performans bilgisi yoktur.
- **Etiketsiz negatif değildir.** Pozitif olmayan hücrelerin bir kısmı iyi konumlar olabilir; AUC ve isabet oranları etiketsiz hücreleri negatif sayar.
- **Zincir 'bilinmiyor' oranı %37,7.** Zinciri tanınamayan market kayıtları pozitif sayılmaz; bu hücrelerin bir kısmı etiketsiz kalır. Yalnızca zinciri bilinmeyen market içeren aday hücre sayısı: 775 (etiketsiz sayılıyor; gerçekte market içerdikleri halde pozitif değiller).
- **Zaman.** Tüm veriler aynı dönemin anlık görüntüsüdür (Overture 2026-11, WorldPop 2025, VIIRS 2025). Gelecekten bilgi kullanılmadı, ancak aynı anlık görüntü olması nedensellik veya öngörü gücü göstermez.
- **Mekânsal otokorelasyon.** Komşu hücreler benzer değer alır; blok katlamaları bunu azaltır ama gidermez. Katlama std değerleri bu nedenle ve az sayıda blok nedeniyle kesin güven aralığı olarak okunmamalıdır.
- **Katlamalar model doğrulaması değildir.** Eğitilen bir model yoktur; katlamalar yalnızca alt örnek değişkenliğidir.
- **Nüfus baskınlığı.** Pozitifler nüfus yoğun hücrelerde toplanır; yalnızca-nüfus skoru çok yakın veya daha iyi sonuç verir. Talep skorunun ek bileşenleri (ışık, POI) bu testle ayırt edilemiyor; bileşen ağırlıklarının doğruluğu hakkında bu test bilgi vermez.
- **Rakip/arz tarafı doğrulanmadı.** Fırsat skorunun arz bileşeni bu testin kapsamı dışındadır.

## Dosyalar

- models/dogrulama.json, models/dogrulama_tekrar.json (tekrarlanabilirlik kopyası)
- tools/dogrulama.py, tools/dogrulama_calistir.py, tools/dogrulama_rapor.py, tests/test_dogrulama.py
