<!-- EK: karar 50 -->
> **Karar 50 eki:** bu dosyadaki üç market biçimi (indirim, süpermarket, mahalle market) bölümleri, ilçe dağılımı ve ayrışma haritasındaki mahalle market endeksi tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli). Yeni tek Market endeksiyle ve dört iş türüyle hazırlanan ikinci sürüm: [kapi5-ilk10-istanbul-2.md](kapi5-ilk10-istanbul-2.md). Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir. Bu dosyanın alttaki metni değişmedi; ilk sürümün kaydı olarak kalır.
<!-- /EK -->

# Kapı 5 görsel paketi: ilk 10 hücre ve iki skorun ayrıştığı hücreler (İstanbul)

Durum: üretildi (bu dosya `tools/kapi5_gorsel.py` ile koddan üretilir; yeni skor ya da model hesabı yoktur, yalnızca hazır dosyalar okunmuştur).

## Neye bakılacak

Bu paket Kapı 5'teki "ilk 10 hücrenin harita üzerinde mantığı" ve "iki skorun ayrıştığı hücreler" maddeleri içindir. Her satırdaki uydu bağlantısını açıp hücre merkezine bakın. Gözle sorulacak sorular:

- Orada gerçekten insan ve işyeri yoğunluğu var mı (konut, çarşı, ofis, cadde, istasyon çevresi)?
- Hücre deniz, mezarlık, orman, boş arazi, askeri alan, sanayi ya da depo alanı, havalimanı, hastane ya da üniversite kampüsü mü?
- Yanında bir istasyon, okul, hastane, iş merkezi ya da büyük bir cadde var mı? Hücrenin hemen yanında insan yoğunluğu var mı, ama hücrenin kendisi boş mu?
- Aynı bölge birden çok iş türünün ilk 10'unda görünüyor mu (aşağıdaki "Ortak hücreler" bölümü)?

"Kullanıcı notu" sütunu boştur; kendi notunuzu yazın. Bu dosya hücrelerin doğru ya da yanlış olduğunu söylemez; yalnızca bakılacak yerleri verir.

## Notlar (her okumada geçerli)

- Endeks **göreli** bir "ilgili insan yoğunluğu" göstergesidir; ciro, satış ya da gerçek yaya sayısı değildir. Sıra aralığı (p5-p95) ağırlık oynatmaya göre sıranın hangi aralıkta kaldığını gösterir.
- Market için: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı. Market yerleşim modeli yalnızca-nüfustan ayırt edilemedi; market sıralaması endeksten gelir (karar 39).
- Yaya akışı testinde (`reports/geriye-test.md`) altı endeksin hiçbiri 0,4 eşiğini geçmedi.
- Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın (karar 29). Bu üç tür için yerleşim modeli kurulmadı (karar 35, 37, 40); iş türüne özgü ayrışma Faz 5'te sınanamadı.
- Kısmi kapsamlı ilçelerde (karar 17) tabloda "kısmi kapsam" uyarısı ilçenin kapsama oranıyla birlikte yazılır.
- Aday hücre sayısı 18.071; yalnızca ilin ilçelerine düşen hücreler (karar 16).
- Bileşen sütunu: `katki_*` değerlerinin en büyük üçü (bileşen adı ve `katki_*` değeri; ham dosyadaki adlarla, aksansız).

## Haritalar

- İlk 10 hücre, altı satır (her satır bir endeks): `reports/kapi5-ilk10-istanbul.png`
- İki skorun ayrıştığı hücreler, A ve B satırı: `reports/kapi5-ayrisma-istanbul.png`
- Her satırın solundaki genel görünümde yakın duran hücreler (aralarında en çok 2,5 km, zincirleme) kesikli çerçeveli bir küme olarak K1, K2... diye işaretlenir; kümedeki her hücre sağdaki yakın plan panelinde numarasıyla görünür. Tek kalan hücreler genel görünümde numarasıyla gösterilir. Etiket kutuları hiçbir hedef hücreyi örtmez; kod bunu hem yerleştirirken hem çizimden sonra denetler.
- Zemin: aday hücrelerde ham nüfus bileşeninin gri tonu (log ölçek); OSM karosu ya da OSM verisi kullanılmadı (karar 9). Ölçek her panelde ayrıdır.

## Özet: ilçe dağılımı

| Endeks | İlk 10'un ilçe dağılımı |
|---|---|
| Market, indirim | Bağcılar 4, Esenler 3, Zeytinburnu 2, Esenyurt 1 |
| Market, süpermarket | Kağıthane 5, Esenler 4, Bahçelievler 1 |
| Market, mahalle market | Güngören 6, Bağcılar 2, Bayrampaşa 1, Esenyurt 1 |
| Kafe-restoran | Fatih 5, Şişli 3, Beyoğlu 2 |
| Ticari ofis | Beyoğlu 6, Şişli 4 |
| Yazılım ofisi | Şişli 6, Beyoğlu 4 |

## Ortak hücreler (aynı hücrenin kaç endekste ilk 10'a girdiği)

Altı listede toplam 60 giriş, 49 ayrı hücre. Hücre başına giriş sayısı: 1 endekste: 41 hücre, 2 endekste: 5 hücre, 3 endekste: 3 hücre.

| Hücre merkezi (enlem / boylam) | İlçe | Kaç endekste | Hangi endekslerde |
|---|---|---|---|
| 41.0617 / 28.9927 | Şişli | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0369 / 28.9831 | Beyoğlu | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0677 / 28.9889 | Şişli | 3 | Kafe-restoran, Ticari ofis, Yazılım ofisi |
| 41.0647 / 28.9908 | Şişli | 2 | Ticari ofis, Yazılım ofisi |
| 41.0343 / 28.9805 | Beyoğlu | 2 | Kafe-restoran, Ticari ofis |
| 41.0339 / 28.9849 | Beyoğlu | 2 | Ticari ofis, Yazılım ofisi |
| 41.0670 / 28.9977 | Şişli | 2 | Kafe-restoran, Yazılım ofisi |
| 41.0673 / 28.9933 | Şişli | 2 | Ticari ofis, Yazılım ofisi |

## Her endeks için ilk 10

### Market, indirim

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Bağcılar | 41.0380 / 28.8610 | 1-5 | nufus (0,349), cekim (0,244), isik (0,139) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0380,28.8610&zoom=16&basemap=satellite) |  |
| 2 | Bağcılar | 41.0383 / 28.8566 | 1-4 | nufus (0,346), cekim (0,244), isik (0,142) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0383,28.8566&zoom=16&basemap=satellite) |  |
| 3 | Esenler | 41.0542 / 28.8718 | 1-6 | nufus (0,348), cekim (0,248), isik (0,145) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0542,28.8718&zoom=16&basemap=satellite) |  |
| 4 | Bağcılar | 41.0354 / 28.8585 | 2-6 | nufus (0,345), cekim (0,242), isik (0,144) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0354,28.8585&zoom=16&basemap=satellite) |  |
| 5 | Esenler | 41.0545 / 28.8674 | 2-8 | nufus (0,349), cekim (0,249), isik (0,145) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0545,28.8674&zoom=16&basemap=satellite) |  |
| 6 | Zeytinburnu | 40.9978 / 28.9030 | 3-10 | nufus (0,341), cekim (0,242), isik (0,148) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9978,28.9030&zoom=16&basemap=satellite) |  |
| 7 | Esenyurt | 41.0351 / 28.6785 | 4-12 | nufus (0,344), cekim (0,250), isik (0,136) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0351,28.6785&zoom=16&basemap=satellite) |  |
| 8 | Esenler | 41.0482 / 28.8755 | 6-13 | nufus (0,350), cekim (0,247), isik (0,139) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0482,28.8755&zoom=16&basemap=satellite) |  |
| 9 | Zeytinburnu | 41.0005 / 28.9055 | 7-22 | nufus (0,341), cekim (0,240), isik (0,147) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0005,28.9055&zoom=16&basemap=satellite) |  |
| 10 | Bağcılar | 41.0350 / 28.8629 | 8-18 | nufus (0,345), cekim (0,240), isik (0,142) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0350,28.8629&zoom=16&basemap=satellite) |  |

Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_indirim` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.

### Market, süpermarket

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Kağıthane | 41.0713 / 28.9782 | 1-2 | nufus (0,341), cekim (0,249), isik (0,149) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0713,28.9782&zoom=16&basemap=satellite) |  |
| 2 | Esenler | 41.0363 / 28.8830 | 1-5 | nufus (0,350), cekim (0,247), isik (0,142) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0363,28.8830&zoom=16&basemap=satellite) |  |
| 3 | Kağıthane | 41.0710 / 28.9826 | 2-7 | nufus (0,339), cekim (0,248), isik (0,149) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0710,28.9826&zoom=16&basemap=satellite) |  |
| 4 | Kağıthane | 41.0799 / 28.9770 | 3-6 | nufus (0,341), cekim (0,250), isik (0,146) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0799,28.9770&zoom=16&basemap=satellite) |  |
| 5 | Esenler | 41.0359 / 28.8874 | 3-6 | nufus (0,348), cekim (0,246), isik (0,145) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0359,28.8874&zoom=16&basemap=satellite) |  |
| 6 | Kağıthane | 41.0717 / 28.9738 | 3-9 | nufus (0,339), cekim (0,250), isik (0,147) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0717,28.9738&zoom=16&basemap=satellite) |  |
| 7 | Esenler | 41.0389 / 28.8856 | 5-8 | nufus (0,347), cekim (0,245), isik (0,145) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0389,28.8856&zoom=16&basemap=satellite) |  |
| 8 | Kağıthane | 41.0766 / 28.9833 | 5-13 | nufus (0,349), cekim (0,249), isik (0,137) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0766,28.9833&zoom=16&basemap=satellite) |  |
| 9 | Bahçelievler | 41.0062 / 28.8684 | 8-13 | nufus (0,346), cekim (0,243), isik (0,146) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0062,28.8684&zoom=16&basemap=satellite) |  |
| 10 | Esenler | 41.0366 / 28.8786 | 8-17 | nufus (0,350), cekim (0,247), isik (0,137) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0366,28.8786&zoom=16&basemap=satellite) |  |

Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_supermarket` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.

### Market, mahalle market

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Rakip sayısı (10 dk yürüme) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|
| 1 | Esenyurt | 41.0467 / 28.6376 | 1-13 | nufus (0,309), cekim (0,249), isik (0,122) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0467,28.6376&zoom=16&basemap=satellite) |  |
| 2 | Güngören | 41.0105 / 28.8867 | 1-6 | nufus (0,339), cekim (0,245), isik (0,141) | 9 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0105,28.8867&zoom=16&basemap=satellite) |  |
| 3 | Güngören | 41.0108 / 28.8823 | 2-6 | nufus (0,335), cekim (0,244), isik (0,143) | 8 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0108,28.8823&zoom=16&basemap=satellite) |  |
| 4 | Güngören | 41.0134 / 28.8848 | 3-9 | nufus (0,336), cekim (0,245), isik (0,143) | 9 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0134,28.8848&zoom=16&basemap=satellite) |  |
| 5 | Güngören | 41.0131 / 28.8892 | 4-13 | nufus (0,336), cekim (0,245), isik (0,141) | 9 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0131,28.8892&zoom=16&basemap=satellite) |  |
| 6 | Güngören | 41.0164 / 28.8830 | 6-19 | nufus (0,338), cekim (0,243), isik (0,139) | 9 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0164,28.8830&zoom=16&basemap=satellite) |  |
| 7 | Güngören | 41.0194 / 28.8811 | 5-21 | nufus (0,341), cekim (0,245), isik (0,139) | 11 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0194,28.8811&zoom=16&basemap=satellite) |  |
| 8 | Bağcılar | 41.0504 / 28.8114 | 6-15 | nufus (0,329), cekim (0,242), isik (0,141) | 4 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0504,28.8114&zoom=16&basemap=satellite) |  |
| 9 | Bayrampaşa | 41.0309 / 28.9157 | 7-18 | nufus (0,333), cekim (0,246), isik (0,140) | 8 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0309,28.9157&zoom=16&basemap=satellite) |  |
| 10 | Bağcılar | 41.0474 / 28.8132 | 7-18 | nufus (0,330), cekim (0,236), isik (0,143) | 4 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0474,28.8132&zoom=16&basemap=satellite) |  |

Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_mahalle_market` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.

### Kafe-restoran

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|
| 1 | Beyoğlu | 41.0369 / 28.9831 | 1-3 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,189) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 2 | Fatih | 41.0142 / 28.9471 | 1-4 | ofis_okul_yogunlugu (0,248), kumelesme (0,230), nufus (0,189) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0142,28.9471&zoom=16&basemap=satellite) |  |
| 3 | Fatih | 41.0146 / 28.9427 | 1-4 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,189) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0146,28.9427&zoom=16&basemap=satellite) |  |
| 4 | Fatih | 41.0175 / 28.9408 | 3-7 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,190) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0175,28.9408&zoom=16&basemap=satellite) |  |
| 5 | Beyoğlu | 41.0343 / 28.9805 | 2-8 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,190) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0343,28.9805&zoom=16&basemap=satellite) |  |
| 6 | Fatih | 41.0149 / 28.9383 | 5-8 | ofis_okul_yogunlugu (0,249), kumelesme (0,230), nufus (0,189) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0149,28.9383&zoom=16&basemap=satellite) |  |
| 7 | Şişli | 41.0617 / 28.9927 | 4-9 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,189) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 8 | Şişli | 41.0670 / 28.9977 | 5-9 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,188) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0670,28.9977&zoom=16&basemap=satellite) |  |
| 9 | Fatih | 41.0172 / 28.9452 | 5-11 | ofis_okul_yogunlugu (0,247), kumelesme (0,230), nufus (0,190) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0172,28.9452&zoom=16&basemap=satellite) |  |
| 10 | Şişli | 41.0677 / 28.9889 | 9-15 | ofis_okul_yogunlugu (0,250), kumelesme (0,230), nufus (0,186) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |

### Ticari ofis

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|
| 1 | Beyoğlu | 41.0369 / 28.9831 | 1-1 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 2 | Şişli | 41.0617 / 28.9927 | 2-2 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 3 | Beyoğlu | 41.0339 / 28.9849 | 3-5 | ofis_yogunlugu (0,298), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0339,28.9849&zoom=16&basemap=satellite) |  |
| 4 | Şişli | 41.0647 / 28.9908 | 3-5 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0647,28.9908&zoom=16&basemap=satellite) |  |
| 5 | Beyoğlu | 41.0343 / 28.9805 | 3-9 | ofis_yogunlugu (0,299), ulasim (0,196), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0343,28.9805&zoom=16&basemap=satellite) |  |
| 6 | Şişli | 41.0673 / 28.9933 | 5-9 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0673,28.9933&zoom=16&basemap=satellite) |  |
| 7 | Şişli | 41.0677 / 28.9889 | 6-9 | ofis_yogunlugu (0,300), ulasim (0,199), poi (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |
| 8 | Beyoğlu | 41.0395 / 28.9856 | 5-11 | ofis_yogunlugu (0,299), ulasim (0,199), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0395,28.9856&zoom=16&basemap=satellite) |  |
| 9 | Beyoğlu | 41.0320 / 28.9736 | 6-9 | ofis_yogunlugu (0,299), ulasim (0,198), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0320,28.9736&zoom=16&basemap=satellite) |  |
| 10 | Beyoğlu | 41.0399 / 28.9812 | 7-12 | ofis_yogunlugu (0,298), ulasim (0,196), poi (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0399,28.9812&zoom=16&basemap=satellite) |  |

### Yazılım ofisi

| Sıra | İlçe | Hücre merkezi (enlem / boylam) | Sıra aralığı (p5-p95) | En etkili üç bileşen | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|
| 1 | Şişli | 41.0647 / 28.9908 | 1-2 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0647,28.9908&zoom=16&basemap=satellite) |  |
| 2 | Şişli | 41.0617 / 28.9927 | 1-2 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0617,28.9927&zoom=16&basemap=satellite) |  |
| 3 | Beyoğlu | 41.0339 / 28.9849 | 3-5 | sektor_kumesi (0,248), universite (0,150), diger_ofisler (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0339,28.9849&zoom=16&basemap=satellite) |  |
| 4 | Şişli | 41.0673 / 28.9933 | 3-5 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0673,28.9933&zoom=16&basemap=satellite) |  |
| 5 | Şişli | 41.0670 / 28.9977 | 4-7 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0670,28.9977&zoom=16&basemap=satellite) |  |
| 6 | Şişli | 41.0677 / 28.9889 | 5-7 | sektor_kumesi (0,249), diger_ofisler (0,150), universite (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0677,28.9889&zoom=16&basemap=satellite) |  |
| 7 | Beyoğlu | 41.0369 / 28.9831 | 5-8 | sektor_kumesi (0,246), universite (0,149), diger_ofisler (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0369,28.9831&zoom=16&basemap=satellite) |  |
| 8 | Beyoğlu | 41.0366 / 28.9875 | 7-11 | sektor_kumesi (0,248), universite (0,150), diger_ofisler (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0366,28.9875&zoom=16&basemap=satellite) |  |
| 9 | Şişli | 41.0643 / 28.9952 | 8-12 | sektor_kumesi (0,250), diger_ofisler (0,150), universite (0,150) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0643,28.9952&zoom=16&basemap=satellite) |  |
| 10 | Beyoğlu | 41.0290 / 28.9755 | 9-12 | sektor_kumesi (0,248), diger_ofisler (0,150), universite (0,149) | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0290,28.9755&zoom=16&basemap=satellite) |  |

## İki skorun ayrıştığı hücreler (yalnızca market)

Yalnızca market için yerleşim modeli vardır; diğer üç iş türü için bu bölüm yoktur (karar 35, 37, 40). Endeks olarak her üç market biçimi ayrı alınmadı; **mahalle market** endeksi dosyası kullanıldı. Karşılaştırılan iki skor: endeks (mahalle market) ve yerleşim modelinin ana skoru (`skor_ana`).

Seçim kuralı (sonuca bakmadan sabit): 18.071 aday hücrede endeks ve `skor_ana` için ortalama-sıra yüzdeliği (0-100, yüksek = iyi) hesaplanır; fark = endeks yüzdeliği - skor yüzdeliği. Yalnızca iki yüzdelikten en az biri 90'dan büyük olan hücreler (ilk %10) arasından seçilir (bu hücre sayısı: 2.557; ikisinde de ilk %10'da olan: 1.060). A grubu: fark en büyük 10 hücre (endeks yüksek, model düşük). B grubu: fark en küçük (en negatif) 10 hücre (model yüksek, endeks düşük). Eşitlikte h3 metni artan sıra.

Not: yerleşim modeli yalnızca-nüfustan ayırt edilemedi; sıralama endeksten gelir (karar 39). Ayrışan hücrelere bakmak, iki skorun neyi farklı gördüğünü anlamak içindir; hangisinin doğru olduğunu göstermez. Endeks göreli bir göstergedir; ciro değildir. Kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

### A: Endeks yüksek, model düşük

| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, mahalle market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | Beylikdüzü | 40.9666 / 28.6840 | 90,1 | 45,3 | 44,7 | 1.797 (991-2.893) | cekim (0,245), nufus (0,201), isik (0,150) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9666,28.6840&zoom=16&basemap=satellite) |  |
| A2 | Beylikdüzü | 40.9722 / 28.6847 | 95,9 | 52,8 | 43,1 | 747 (266-1.400) | cekim (0,247), nufus (0,230), isik (0,150) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9722,28.6847&zoom=16&basemap=satellite) |  |
| A3 | Beylikdüzü | 40.9695 / 28.6821 | 97,0 | 56,0 | 41,1 | 535 (156-1.115) | cekim (0,248), nufus (0,234), isik (0,150) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9695,28.6821&zoom=16&basemap=satellite) |  |
| A4 | Beylikdüzü | 40.9699 / 28.6777 | 99,1 | 59,3 | 39,8 | 160 (38-566) | nufus (0,255), cekim (0,248), isik (0,150) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9699,28.6777&zoom=16&basemap=satellite) |  |
| A5 | Beylikdüzü | 40.9725 / 28.6803 | 99,5 | 61,4 | 38,1 | 91 (18-381) | nufus (0,261), cekim (0,248), isik (0,150) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9725,28.6803&zoom=16&basemap=satellite) |  |
| A6 | Arnavutköy | 41.2569 / 28.7440 | 90,2 | 52,1 | 38,1 | 1.776 (905-2.932) | cekim (0,243), nufus (0,178), isik (0,149) | 0 | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2569,28.7440&zoom=16&basemap=satellite) |  |
| A7 | Arnavutköy | 41.2595 / 28.7465 | 92,1 | 54,2 | 37,9 | 1.432 (671-2.542) | cekim (0,245), nufus (0,184), isik (0,149) | 0 | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2595,28.7465&zoom=16&basemap=satellite) |  |
| A8 | Maltepe | 40.9650 / 29.2076 | 95,8 | 58,4 | 37,4 | 757 (287-1.347) | cekim (0,239), nufus (0,237), isik (0,144) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9650,29.2076&zoom=16&basemap=satellite) |  |
| A9 | Beylikdüzü | 40.9752 / 28.6828 | 98,0 | 60,7 | 37,3 | 371 (106-899) | cekim (0,248), nufus (0,242), isik (0,146) | 0 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9752,28.6828&zoom=16&basemap=satellite) |  |
| A10 | Arnavutköy | 41.2572 / 28.7396 | 90,2 | 53,5 | 36,8 | 1.765 (894-2.910) | cekim (0,242), nufus (0,179), isik (0,148) | 0 | kısmi kapsam (%83) | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.2572,28.7396&zoom=16&basemap=satellite) |  |

### B: Model yüksek, endeks düşük

| Etiket | İlçe | Hücre merkezi (enlem / boylam) | Endeks yüzdeliği | Model yüzdeliği | Fark | Endeks sırası (aralık p5-p95) | En etkili üç endeks bileşeni | Rakip sayısı (10 dk yürüme, mahalle market) | Kısmi kapsam uyarısı | Uydu bağlantısı | Kullanıcı notu |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | Kadıköy | 40.9884 / 29.0218 | 59,8 | 96,0 | -36,1 | 7.261 (6.762-7.723) | nufus (0,265), cekim (0,114), isik (0,106) | 33 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9884,29.0218&zoom=16&basemap=satellite) |  |
| B2 | Kadıköy | 40.9851 / 29.0281 | 62,6 | 98,0 | -35,3 | 6.752 (6.129-7.344) | nufus (0,300), cekim (0,106), isik (0,100) | 41 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9851,29.0281&zoom=16&basemap=satellite) |  |
| B3 | Beşiktaş | 41.0438 / 29.0039 | 63,4 | 96,8 | -33,4 | 6.623 (6.016-7.264) | nufus (0,272), isik (0,147), poi (0,100) | 34 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0438,29.0039&zoom=16&basemap=satellite) |  |
| B4 | Beşiktaş | 41.0468 / 29.0020 | 66,4 | 98,4 | -32,0 | 6.079 (5.433-6.749) | nufus (0,292), isik (0,144), poi (0,100) | 39 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0468,29.0020&zoom=16&basemap=satellite) |  |
| B5 | Kadıköy | 40.9881 / 29.0262 | 66,9 | 98,2 | -31,3 | 5.988 (5.333-6.680) | nufus (0,303), isik (0,136), poi (0,100) | 49 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9881,29.0262&zoom=16&basemap=satellite) |  |
| B6 | Kadıköy | 40.9911 / 29.0243 | 65,7 | 96,7 | -31,0 | 6.203 (5.580-6.833) | nufus (0,282), isik (0,146), poi (0,100) | 40 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9911,29.0243&zoom=16&basemap=satellite) |  |
| B7 | Bakırköy | 40.9770 / 28.8784 | 61,5 | 92,4 | -30,9 | 6.960 (6.414-7.455) | nufus (0,260), isik (0,132), cekim (0,103) | 29 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9770,28.8784&zoom=16&basemap=satellite) |  |
| B8 | Kadıköy | 40.9825 / 29.0255 | 63,5 | 93,0 | -29,5 | 6.603 (6.188-7.018) | nufus (0,273), cekim (0,133), poi (0,098) | 20 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9825,29.0255&zoom=16&basemap=satellite) |  |
| B9 | Beşiktaş | 41.0464 / 29.0064 | 67,9 | 97,1 | -29,3 | 5.808 (5.229-6.376) | nufus (0,279), isik (0,148), cekim (0,113) | 35 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=41.0464,29.0064&zoom=16&basemap=satellite) |  |
| B10 | Bakırköy | 40.9800 / 28.8765 | 66,3 | 95,5 | -29,2 | 6.086 (5.476-6.713) | nufus (0,284), isik (0,146), cekim (0,101) | 42 | - | [uydu](https://www.google.com/maps/@?api=1&map_action=map&center=40.9800,28.8765&zoom=16&basemap=satellite) |  |

Rakip sayısı: h3_ozellikler dosyasındaki `rakip_10dk_mahalle_market` değeri. Rakip sayısı 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.

## Üretim

`python tools/kapi5_gorsel.py --sehir istanbul`. Girdi: `features/endeks_istanbul_*.parquet`, `features/yerlesim_istanbul_market.parquet` (`skor_ana`), `data/islenmis/ilce_kapsam_istanbul.csv` (kapsam durumu ve oranı). Hücre-ilçe eşlemesi için endeks dosyalarındaki `adm2_pcode` kullanıldı. Rakip sayısı: `features/h3_ozellikler_istanbul.parquet`. İlçe adları: Türkçe yazım, `tools/endeks_calistir.py` `ilce_adlari` işlevinin okuduğu sınır dosyasından (`adm2_name1`).
