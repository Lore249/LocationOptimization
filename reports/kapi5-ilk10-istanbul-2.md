# Kapı 5 görsel paketi, ikinci sürüm: ilk 10 hücre ve iki skorun ayrıştığı hücreler (İstanbul)

Durum: üretildi (bu dosya `tools/kapi5_gorsel_2.py` ile koddan üretilir; yeni skor ya da model hesabı yoktur, yalnızca hazır dosyalar okunmuştur). Bu sürüm karar 50 sonrası yeni tek Market endeksini kullanır; ilk sürüm [kapi5-ilk10-istanbul.md](kapi5-ilk10-istanbul.md) dosyasında silinmeden kalır.

## Neye bakılacak

Bu paket Kapı 5'teki "ilk 10 hücrenin harita üzerinde mantığı" ve "iki skorun ayrıştığı hücreler" maddeleri içindir. Her satırdaki uydu bağlantısını açıp hücre merkezine bakın. Gözle sorulacak sorular:

- Orada gerçekten insan ve işyeri yoğunluğu var mı (konut, çarşı, ofis, cadde, istasyon çevresi)?
- Hücre deniz, mezarlık, orman, boş arazi, askeri alan, sanayi ya da depo alanı, havalimanı, hastane ya da üniversite kampüsü mü?
- Yanında bir istasyon, okul, hastane, iş merkezi ya da büyük bir cadde var mı? Hücrenin hemen yanında insan yoğunluğu var mı, ama hücrenin kendisi boş mu?
- Aynı bölge birden çok iş türünün ilk 10'unda görünüyor mu (aşağıdaki "Ortak hücreler" bölümü)?

"Kullanıcı notu" sütunu boştur; kendi notunuzu yazın. Bu dosya hücrelerin doğru ya da yanlış olduğunu söylemez; yalnızca bakılacak yerleri verir.

## Notlar (her okumada geçerli)

- Endeks **göreli** bir "ilgili insan yoğunluğu" göstergesidir; ciro, satış ya da gerçek yaya sayısı değildir. Sıra aralığı (p5-p95) ağırlık oynatmaya göre sıranın hangi aralıkta kaldığını gösterir.
- **Sınırlılık notu (karar 51):** Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir. Market satırı yeni tek Market endeksinin sonucudur (reports/geriye-test-market-tek.md).
- Yaya akışı testinin yeni Market endeksi için sonucu bu belgede yoktur; ayrı raporda verilir.
- **Rakip notu (karar 50):** Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.
- Market (karar 50): dört market kategorisinin bütün mağazaları tek rakip kümesidir; indirim, süpermarket ve mahalle market ayrımı yoktur. Rakip sayısı sütunu `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı) değeridir. Kafe-restoran, ticari ofis ve yazılım ofisi endekslerinde rakip sayısı bileşeni yoktur; sütunda "-" yazar.
- Market yerleşim modeli yalnızca-nüfustan ayırt edilemedi (karar 39); yerleşim modeli yalnızca market için kurulmuştur, kafe, ofis ve yazılım için kurulmadı (karar 35, 37, 40).
- Kısmi kapsamlı ilçelerde (karar 17) tabloda "kısmi kapsam" uyarısı ilçenin kapsama oranıyla birlikte yazılır.
- Aday hücre sayısı 18.071; yalnızca ilin ilçelerine düşen hücreler (karar 16).
- Bileşen sütunu: `katki_*` değerlerinin en büyük üçü (bileşen adı ve `katki_*` değeri; ham dosyadaki adlarla, aksansız).

## Haritalar

- İlk 10 hücre, dört satır (her satır bir iş türü): `reports/kapi5-ilk10-istanbul-2.png`
- İki skorun ayrıştığı hücreler (endeks tarafı yeni Market endeksi, model tarafı yerleşim modelinin `skor_ana` değeri), A ve B satırı: `reports/kapi5-ayrisma-istanbul-2.png`
- Her satırın solundaki genel görünümde yakın duran hücreler (aralarında en çok 2,5 km, zincirleme) kesikli çerçeveli bir küme olarak K1, K2... diye işaretlenir; kümedeki her hücre sağdaki yakın plan panelinde numarasıyla görünür. Tek kalan hücreler genel görünümde numarasıyla gösterilir. Etiket kutuları hiçbir hedef hücreyi örtmez; kod bunu hem yerleştirirken hem çizimden sonra denetler.
- Zemin: aday hücrelerde ham nüfus bileşeninin gri tonu (log ölçek); OSM karosu ya da OSM verisi kullanılmadı (karar 9). Ölçek her panelde ayrıdır.

## Özet: ilçe dağılımı

| İş türü | İlk 10'un ilçe dağılımı |
|---|---|
| Market | Güngören 7, Bağcılar 1, Esenyurt 1, Zeytinburnu 1 |
| Kafe-restoran | Fatih 5, Şişli 3, Beyoğlu 2 |
| Ticari ofis | Beyoğlu 6, Şişli 4 |
| Yazılım ofisi | Şişli 6, Beyoğlu 4 |

### Eski üç market biçiminin ilk 10 ilçe dağılımı

Bu üç biçim tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli). İlk sürümdeki sonuçlar silinmedi ve bilgi için aşağıda verilir; ayrıntı ve haritalar: [kapi5-ilk10-istanbul.md](kapi5-ilk10-istanbul.md). Bu üç satır yeni Market satırının yerine geçmez.

| Eski market biçimi | İlk 10'un ilçe dağılımı | Not |
|---|---|---|
| Market, indirim | Bağcılar 4, Esenler 3, Zeytinburnu 2, Esenyurt 1 | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |
| Market, süpermarket | Kağıthane 5, Esenler 4, Bahçelievler 1 | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |
| Market, mahalle market | Güngören 6, Bağcılar 2, Bayrampaşa 1, Esenyurt 1 | tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli) |

## Ortak hücreler (aynı hücrenin kaç iş türünde ilk 10'a girdiği)

Dört listede toplam 40 giriş, 29 ayrı hücre. Hücre başına giriş sayısı: 1 iş türünde: 21 hücre, 2 iş türünde: 5 hücre, 3 iş türünde: 3 hücre.

| Hücre merkezi (enlem / boylam) | İlçe | Kaç iş türünde | Hangi iş türlerinde |
|---|---|---|---|
| 41.0617 / 28.9927 | Şişli | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0369 / 28.9831 | Beyoğlu | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0677 / 28.9889 | Şişli | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0647 / 28.9908 | Şişli | 2 | Ticari ofis, Yazılım ofisi |
| 41.0343 / 28.9805 | Beyoğlu | 2 | Kafe-restoran, Ticari ofis |
| 41.0339 / 28.9849 | Beyoğlu | 2 | Ticari ofis, Yazılım ofisi |
| 41.0670 / 28.9977 | Şişli | 2 | Kafe-restoran, Yazılım ofisi |
| 41.0673 / 28.9933 | Şişli | 2 | Ticari ofis, Yazılım ofisi |

## Her iş türü için ilk 10

### Market

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Esenyurt | 41.0467 / 28.6376 | 1-9 | nufus (0,309), cekim (0,248), isik (0,122) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0467,28.6376&zoom=16&basemap=satellite) |  |
| 2 | Güngören | 41.0105 / 28.8867 | 1-9 | nufus (0,339), cekim (0,244), isik (0,141) | 10 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0105,28.8867&zoom=16&basemap=satellite) |  |
| 3 | Güngören | 41.0108 / 28.8823 | 2-9 | nufus (0,335), cekim (0,243), isik (0,143) | 9 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0108,28.8823&zoom=16&basemap=satellite) |  |
| 4 | Güngören | 41.0134 / 28.8848 | 3-14 | nufus (0,336), cekim (0,244), isik (0,143) | 11 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0134,28.8848&zoom=16&basemap=satellite) |  |
| 5 | Bağcılar | 41.0272 / 28.8176 | 5-13 | nufus (0,335), cekim (0,244), isik (0,143) | 7 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0272,28.8176&zoom=16&basemap=satellite) |  |
| 6 | Güngören | 41.0131 / 28.8892 | 5-18 | nufus (0,336), cekim (0,244), isik (0,141) | 11 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0131,28.8892&zoom=16&basemap=satellite) |  |
| 7 | Zeytinburnu | 41.0064 / 28.9018 | 4-19 | nufus (0,334), cekim (0,242), isik (0,147) | 11 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0064,28.9018&zoom=16&basemap=satellite) |  |
| 8 | Güngören | 41.0164 / 28.8830 | 6-22 | nufus (0,338), cekim (0,241), isik (0,139) | 10 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0164,28.8830&zoom=16&basemap=satellite) |  |
| 9 | Güngören | 41.0194 / 28.8811 | 6-26 | nufus (0,341), cekim (0,244), isik (0,139) | 13 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0194,28.8811&zoom=16&basemap=satellite) |  |
| 10 | Güngören | 41.0078 / 28.8842 | 8-23 | nufus (0,336), cekim (0,246), isik (0,135) | 10 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0078,28.8842&zoom=16&basemap=satellite) |  |

Rakip sayısı: `features/market_tek_ozellik_istanbul.parquet` içindeki `rakip_10dk_market` değeri. Rakip sayısı 0 olan hücrede "veri kaynağında kayıtlı rakip yok" yazar; bu, çevrede market olmadığı anlamına gelmez (karar 50 rakip notu yukarıda).

### Kafe-restoran

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Beyoğlu | 41.0369 / 28.9831 | 1-3 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,189) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 2 | Fatih | 41.0142 / 28.9471 | 1-4 | ofis_okul_yogunlugu (0,248), kumelesme (0,230), nufus (0,189) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0142,28.9471&zoom=16&basemap=satellite) |  |
| 3 | Fatih | 41.0146 / 28.9427 | 1-4 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,189) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0146,28.9427&zoom=16&basemap=satellite) |  |
| 4 | Fatih | 41.0175 / 28.9408 | 3-7 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,190) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0175,28.9408&zoom=16&basemap=satellite) |  |
| 5 | Beyoğlu | 41.0343 / 28.9805 | 2-8 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,190) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0343,28.9805&zoom=16&basemap=satellite) |  |
| 6 | Fatih | 41.0149 / 28.9383 | 5-8 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,189) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0149,28.9383&zoom=16&basemap=satellite) |  |
| 7 | Şişli | 41.0617 / 28.9927 | 4-9 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,189) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 8 | Şişli | 41.0670 / 28.9977 | 5-9 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,188) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0670,28.9977&zoom=16&basemap=satellite) |  |
| 9 | Fatih | 41.0172 / 28.9452 | 5-11 | ofis_okul_yogunlugu (0,247), kumelesme (0,230), nufus (0,190) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0172,28.9452&zoom=16&basemap=satellite) |  |
| 10 | Şişli | 41.0677 / 28.9889 | 9-15 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,186) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |

### Ticari ofis

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Beyoğlu | 41.0369 / 28.9831 | 1-1 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 2 | Şişli | 41.0617 / 28.9927 | 2-2 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 3 | Beyoğlu | 41.0339 / 28.9849 | 3-5 | ofis_yogunlugu (0,298), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0339,28.9849&zoom=16&basemap=satellite) |  |
| 4 | Şişli | 41.0647 / 28.9908 | 3-5 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0647,28.9908&zoom=16&basemap=satellite) |  |
| 5 | Beyoğlu | 41.0343 / 28.9805 | 3-9 | ofis_yogunlugu (0,299), ulasim (0,196), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0343,28.9805&zoom=16&basemap=satellite) |  |
| 6 | Şişli | 41.0673 / 28.9933 | 5-9 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0673,28.9933&zoom=16&basemap=satellite) |  |
| 7 | Şişli | 41.0677 / 28.9889 | 6-9 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |
| 8 | Beyoğlu | 41.0395 / 28.9856 | 5-11 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0395,28.9856&zoom=16&basemap=satellite) |  |
| 9 | Beyoğlu | 41.0320 / 28.9736 | 6-9 | ofis_yogunlugu (0,299), ulasim (0,198), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0320,28.9736&zoom=16&basemap=satellite) |  |
| 10 | Beyoğlu | 41.0399 / 28.9812 | 7-12 | ofis_yogunlugu (0,298), ulasim (0,196), poi (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0399,28.9812&zoom=16&basemap=satellite) |  |

### Yazılım ofisi

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Şişli | 41.0647 / 28.9908 | 1-2 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0647,28.9908&zoom=16&basemap=satellite) |  |
| 2 | Şişli | 41.0617 / 28.9927 | 1-2 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 3 | Beyoğlu | 41.0339 / 28.9849 | 3-5 | sektor_kumesi (0,248), universite (0,150), diger_ofisler (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0339,28.9849&zoom=16&basemap=satellite) |  |
| 4 | Şişli | 41.0673 / 28.9933 | 3-5 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0673,28.9933&zoom=16&basemap=satellite) |  |
| 5 | Şişli | 41.0670 / 28.9977 | 4-7 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0670,28.9977&zoom=16&basemap=satellite) |  |
| 6 | Şişli | 41.0677 / 28.9889 | 5-7 | sektor_kumesi (0,249), diger_ofisler (0,150), universite (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |
| 7 | Beyoğlu | 41.0369 / 28.9831 | 5-8 | sektor_kumesi (0,246), universite (0,149), diger_ofisler (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 8 | Beyoğlu | 41.0366 / 28.9875 | 7-11 | sektor_kumesi (0,248), universite (0,150), diger_ofisler (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0366,28.9875&zoom=16&basemap=satellite) |  |
| 9 | Şişli | 41.0643 / 28.9952 | 8-12 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0643,28.9952&zoom=16&basemap=satellite) |  |
| 10 | Beyoğlu | 41.0290 / 28.9755 | 9-12 | sektor_kumesi (0,248), diger_ofisler (0,150), universite (0,149) | - | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0290,28.9755&zoom=16&basemap=satellite) |  |

## İki skorun ayrıştığı hücreler (yalnızca market)

Yalnızca market için yerleşim modeli vardır; diğer üç iş türü için bu bölüm yoktur (karar 35, 37, 40). Karşılaştırılan iki skor: yeni tek Market endeksi (`endeks`) ve yerleşim modelinin ana skoru (`skor_ana`). İlk sürümdeki (mahalle market endeksi tarafıyla yapılmış, tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)) ayrışma haritası [kapi5-ilk10-istanbul.md](kapi5-ilk10-istanbul.md) dosyasında kalır.

Seçim kuralı (sonuca bakmadan sabit, ilk sürümle aynı): 18.071 aday hücrede endeks ve `skor_ana` için ortalama-sıra yüzdeliği (0-100, yüksek = iyi) hesaplanır; fark = endeks yüzdeliği - skor yüzdeliği. Yalnızca iki yüzdelikten en az biri 90'dan büyük olan hücreler (ilk %10) arasından seçilir (bu hücre sayısı: 2.564; ikisinde de ilk %10'da olan: 1.053). A grubu: fark en büyük 10 hücre (endeks yüksek, model düşük). B grubu: fark en küçük (en negatif) 10 hücre (model yüksek, endeks düşük). Eşitlikte h3 metni artan sıra.

Not: yerleşim modeli yalnızca-nüfustan ayırt edilemedi (karar 39). Ayrışan hücrelere bakmak, iki skorun neyi farklı gördüğünü anlamak içindir; hangisinin doğru olduğunu göstermez. Endeks göreli bir göstergedir; ciro değildir.

### A: Endeks yüksek, model düşük

| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, Market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Beylikdüzü | 40.9666 / 28.6840 | 90,2 | 45,3 | 44,8 | 1.778 (960-2.874) | cekim (0,245), nufus (0,201), isik (0,150) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9666,28.6840&zoom=16&basemap=satellite) |  |
| A2 | Beylikdüzü | 40.9722 / 28.6847 | 96,1 | 52,8 | 43,3 | 714 (249-1.378) | cekim (0,247), nufus (0,230), isik (0,150) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9722,28.6847&zoom=16&basemap=satellite) |  |
| A3 | Beylikdüzü | 40.9695 / 28.6821 | 97,2 | 56,0 | 41,3 | 498 (141-1.095) | cekim (0,248), nufus (0,234), isik (0,150) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9695,28.6821&zoom=16&basemap=satellite) |  |
| A4 | Beylikdüzü | 40.9699 / 28.6777 | 99,2 | 59,3 | 39,9 | 141 (30-537) | nufus (0,255), cekim (0,248), isik (0,150) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9699,28.6777&zoom=16&basemap=satellite) |  |
| A5 | Arnavutköy | 41.2569 / 28.7440 | 90,5 | 52,1 | 38,4 | 1.723 (853-2.892) | cekim (0,244), nufus (0,178), isik (0,149) | veri kaynağında kayıtlı rakip yok | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2569,28.7440&zoom=16&basemap=satellite) |  |
| A6 | Beylikdüzü | 40.9725 / 28.6803 | 99,6 | 61,4 | 38,2 | 82 (13-364) | nufus (0,261), cekim (0,248), isik (0,150) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9725,28.6803&zoom=16&basemap=satellite) |  |
| A7 | Arnavutköy | 41.2595 / 28.7465 | 92,3 | 54,2 | 38,1 | 1.401 (645-2.508) | cekim (0,245), nufus (0,184), isik (0,149) | veri kaynağında kayıtlı rakip yok | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2595,28.7465&zoom=16&basemap=satellite) |  |
| A8 | Maltepe | 40.9650 / 29.2076 | 96,0 | 58,4 | 37,6 | 719 (270-1.319) | cekim (0,239), nufus (0,237), isik (0,144) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9650,29.2076&zoom=16&basemap=satellite) |  |
| A9 | Beylikdüzü | 40.9752 / 28.6828 | 98,1 | 60,7 | 37,4 | 347 (96-878) | cekim (0,247), nufus (0,242), isik (0,146) | veri kaynağında kayıtlı rakip yok | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9752,28.6828&zoom=16&basemap=satellite) |  |
| A10 | Arnavutköy | 41.2572 / 28.7396 | 90,6 | 53,5 | 37,2 | 1.697 (837-2.862) | cekim (0,243), nufus (0,179), isik (0,148) | veri kaynağında kayıtlı rakip yok | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2572,28.7396&zoom=16&basemap=satellite) |  |

### B: Model yüksek, endeks düşük

| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, Market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Kadıköy | 40.9884 / 29.0218 | 60,0 | 96,0 | -35,9 | 7.226 (6.745-7.697) | nufus (0,265), cekim (0,115), isik (0,106) | 35 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9884,29.0218&zoom=16&basemap=satellite) |  |
| B2 | Kadıköy | 40.9851 / 29.0281 | 62,7 | 98,0 | -35,2 | 6.740 (6.111-7.315) | nufus (0,300), cekim (0,106), isik (0,100) | 42 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9851,29.0281&zoom=16&basemap=satellite) |  |
| B3 | Beşiktaş | 41.0438 / 29.0039 | 63,3 | 96,8 | -33,5 | 6.642 (6.024-7.286) | nufus (0,272), isik (0,147), poi (0,100) | 35 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0438,29.0039&zoom=16&basemap=satellite) |  |
| B4 | Beşiktaş | 41.0468 / 29.0020 | 66,1 | 98,4 | -32,2 | 6.119 (5.446-6.780) | nufus (0,292), isik (0,144), poi (0,100) | 40 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0468,29.0020&zoom=16&basemap=satellite) |  |
| B5 | Kadıköy | 40.9881 / 29.0262 | 66,9 | 98,2 | -31,3 | 5.990 (5.325-6.673) | nufus (0,303), isik (0,136), poi (0,100) | 51 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9881,29.0262&zoom=16&basemap=satellite) |  |
| B6 | Kadıköy | 40.9911 / 29.0243 | 65,7 | 96,7 | -31,0 | 6.205 (5.573-6.832) | nufus (0,282), isik (0,146), poi (0,100) | 42 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9911,29.0243&zoom=16&basemap=satellite) |  |
| B7 | Bakırköy | 40.9770 / 28.8784 | 61,4 | 92,4 | -31,0 | 6.974 (6.437-7.477) | nufus (0,260), isik (0,132), cekim (0,103) | 31 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9770,28.8784&zoom=16&basemap=satellite) |  |
| B8 | Bakırköy | 40.9804 / 28.8721 | 66,6 | 96,1 | -29,6 | 6.045 (5.494-6.618) | nufus (0,283), isik (0,136), cekim (0,113) | 39 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9804,28.8721&zoom=16&basemap=satellite) |  |
| B9 | Bakırköy | 40.9800 / 28.8765 | 66,0 | 95,5 | -29,5 | 6.140 (5.502-6.752) | nufus (0,284), isik (0,146), poi (0,100) | 44 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9800,28.8765&zoom=16&basemap=satellite) |  |
| B10 | Bakırköy | 40.9747 / 28.8715 | 60,6 | 90,0 | -29,4 | 7.116 (6.654-7.539) | nufus (0,249), isik (0,123), cekim (0,110) | 21 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9747,28.8715&zoom=16&basemap=satellite) |  |

## Üretim

`python tools/kapi5_gorsel_2.py --sehir istanbul`. Girdi: `features/endeks_market_tek_istanbul.parquet`, `features/endeks_istanbul_<kafe_restoran|ticari_ofis|yazilim_ofisi>.parquet`, `features/market_tek_ozellik_istanbul.parquet`, `features/yerlesim_istanbul_market.parquet` (`skor_ana`), `data/islenmis/ilce_kapsam_istanbul.csv` (kapsam durumu ve oranı). Eski üç market biçiminin ilk 10 ilçe dağılımı `features/endeks_istanbul_market_*.parquet` dosyalarından yalnızca okunarak yazıldı. İlçe adları: Türkçe yazım, `tools/endeks_calistir.py` `ilce_adlari` işlevinin okuduğu sınır dosyasından (`adm2_name1`).
