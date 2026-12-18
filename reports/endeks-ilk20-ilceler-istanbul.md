# İlk 20 hücre ve ilçe dağılımı (İstanbul), her iş türü

<!-- EK: karar 50 -->
> **Ek (karar 50, 2026-12-18; karar 51 ile güncellendi):** Bu dosyadaki üç market biçimi tablosu **tanım hatası nedeniyle yanıltıcıdır (A101, ŞOK, BİM mahalle market etiketli)**. Tek "Market" endeksinin ilk 20'si: `reports/model-faz5-market-tek.md`. Diğer iş türleri etkilenmez. Alttaki metin `tools/endeks_rapor.py` tarafından 2026-12-18'de yeniden üretildi; değişen tek şey sınırlılık cümlesidir (karar 51: "dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi"). Sayılar değişmedi. Araç yeniden çalıştırılırsa bu blok elle yeniden eklenmelidir.
<!-- /EK -->

Üretici: `tools/endeks_rapor.py` (kaynak: `models/endeks_ozet_istanbul.json`). Hücre = H3 çözünürlük 9; sıra 1 = en yüksek göreli endeks; ham skoru eşit hücreler aynı sırayı alır (bağlarda en küçük sıra). Sıra aralığı: ağırlıklar çarpan U(0,8; 1,2) ile 1.000 kez oynatıldığında sırasının 5. ve 95. yüzdeliği (p5 aşağı, p95 yukarı tam sayıya yuvarlandı; seed 20261208). `kısmi` = ilçe analiz dikdörtgeninde kısmen kapsanıyor. `İlk 20'de kalma` = oynatmalarda hücrenin ilk 20'de kalma oranı.

**Ne değildir:** sıralama ciro, satış veya gerçek yaya sayısı tahmini değildir; aday hücreler içinde göreli sıradır. Kafe-restoran, ticari ofis ve yazılım ofisi ağırlıkları geçici onaylıdır; market ağırlıkları onaylıdır. Kümeleşme formları kullanıcı kararıdır (karar 28): kafe-restoran C (plato, T = sayımı > 0 olan hücrelerde p75, "varsayılan eşik"), ticari ofis ve yazılım ofisi D (log(1 + x)).

Kısmi kapsamlı ilçe işareti: bu altı listede kısmi kapsamlı ilçeye düşen hücre yoktur.

## Özet: ilk 20 hücrenin ilçe dağılımı

| İş türü (kümeleşme formu) | İlçe → ilk 20'deki hücre sayısı |
|---|---|
| Market, indirim formatı (kümeleşme bileşeni yok) | Esenler 6, Bağcılar 5, Zeytinburnu 4, Bahçelievler 3, Esenyurt 2 |
| Market, süpermarket formatı (kümeleşme bileşeni yok) | Kağıthane 8, Esenler 6, Güngören 4, Bahçelievler 2 |
| Market, mahalle market formatı (kümeleşme bileşeni yok) | Güngören 10, Bağcılar 3, Bahçelievler 2, Bayrampaşa 2, Zeytinburnu 2, Esenyurt 1 |
| Kafe-restoran (C_plato) | Fatih 8, Şişli 8, Beyoğlu 4 |
| Ticari ofis (D_log1p) | Beyoğlu 8, Şişli 8, Fatih 4 |
| Yazılım ofisi (D_log1p) | Şişli 12, Beyoğlu 7, Beşiktaş 1 |

## Market, indirim formatı

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–5 | Bağcılar | 41,03800 | 28,86103 | 1,00 |
| 2 | 1–4 | Bağcılar | 41,03835 | 28,85663 | 1,00 |
| 3 | 1–6 | Esenler | 41,05418 | 28,87179 | 1,00 |
| 4 | 2–6 | Bağcılar | 41,03536 | 28,85850 | 1,00 |
| 5 | 2–8 | Esenler | 41,05453 | 28,86739 | 1,00 |
| 6 | 3–10 | Zeytinburnu | 40,99782 | 28,90300 | 1,00 |
| 7 | 4–12 | Esenyurt | 41,03510 | 28,67850 | 1,00 |
| 8 | 6–13 | Esenler | 41,04822 | 28,87554 | 1,00 |
| 9 | 7–22 | Zeytinburnu | 41,00046 | 28,90553 | 0,93 |
| 10 | 8–18 | Bağcılar | 41,03502 | 28,86290 | 0,99 |
| 11 | 7–25 | Zeytinburnu | 40,99484 | 28,90487 | 0,86 |
| 12 | 8–20 | Esenler | 41,05120 | 28,87367 | 0,97 |
| 13 | 10–26 | Zeytinburnu | 41,00081 | 28,90113 | 0,78 |
| 14 | 9–24 | Esenler | 41,05751 | 28,86552 | 0,81 |
| 15 | 11–24 | Bahçelievler | 41,00000 | 28,83886 | 0,81 |
| 16 | 12–30 | Bağcılar | 41,03238 | 28,86038 | 0,63 |
| 17 | 9–27 | Esenyurt | 41,03212 | 28,68039 | 0,68 |
| 18 | 11–27 | Esenler | 41,05154 | 28,86927 | 0,63 |
| 19 | 12–24 | Bahçelievler | 41,01228 | 28,82695 | 0,70 |
| 20 | 13–28 | Bahçelievler | 41,01263 | 28,82255 | 0,53 |

İlçe sayım özeti (ilçe → hücre): Esenler 6, Bağcılar 5, Zeytinburnu 4, Bahçelievler 3, Esenyurt 2.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 12,00, en büyük 18,00; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 20/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 19.

## Market, süpermarket formatı

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–2 | Kağıthane | 41,07134 | 28,97823 | 1,00 |
| 2 | 1–5 | Esenler | 41,03628 | 28,88304 | 1,00 |
| 3 | 2–7 | Kağıthane | 41,07099 | 28,98264 | 1,00 |
| 4 | 3–6 | Kağıthane | 41,07994 | 28,97702 | 1,00 |
| 5 | 3–6 | Esenler | 41,03593 | 28,88745 | 1,00 |
| 6 | 3–9 | Kağıthane | 41,07168 | 28,97383 | 1,00 |
| 7 | 5–8 | Esenler | 41,03892 | 28,88557 | 1,00 |
| 8 | 5–13 | Kağıthane | 41,07661 | 28,98330 | 1,00 |
| 9 | 8–13 | Bahçelievler | 41,00621 | 28,86844 | 1,00 |
| 10 | 8–17 | Esenler | 41,03662 | 28,87864 | 0,99 |
| 11 | 9–15 | Güngören | 41,00885 | 28,87097 | 1,00 |
| 12 | 9–20 | Kağıthane | 41,07397 | 28,98076 | 0,98 |
| 13 | 8–30 | Kağıthane | 41,06870 | 28,97570 | 0,71 |
| 14 | 9–26 | Kağıthane | 41,07730 | 28,97449 | 0,74 |
| 15 | 11–25 | Esenler | 41,03364 | 28,88052 | 0,83 |
| 16 | 13–22 | Güngören | 41,01975 | 28,87668 | 0,91 |
| 17 | 12–27 | Esenler | 41,03926 | 28,88117 | 0,74 |
| 18 | 13–24 | Güngören | 41,01447 | 28,87162 | 0,76 |
| 19 | 11–27 | Bahçelievler | 41,00357 | 28,86592 | 0,70 |
| 20 | 15–24 | Güngören | 41,01711 | 28,87415 | 0,73 |

İlçe sayım özeti (ilçe → hücre): Kağıthane 8, Esenler 6, Güngören 4, Bahçelievler 2.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 8,50, en büyük 21,05; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 20/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 18.

## Market, mahalle market formatı

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–13 | Esenyurt | 41,04673 | 28,63761 | 0,98 |
| 2 | 1–6 | Güngören | 41,01045 | 28,88670 | 1,00 |
| 3 | 2–6 | Güngören | 41,01080 | 28,88230 | 1,00 |
| 4 | 3–9 | Güngören | 41,01344 | 28,88483 | 1,00 |
| 5 | 4–13 | Güngören | 41,01309 | 28,88923 | 0,99 |
| 6 | 6–19 | Güngören | 41,01642 | 28,88296 | 0,97 |
| 7 | 5–21 | Güngören | 41,01941 | 28,88108 | 0,94 |
| 8 | 6–15 | Bağcılar | 41,05039 | 28,81136 | 1,00 |
| 9 | 7–18 | Bayrampaşa | 41,03088 | 28,91573 | 0,98 |
| 10 | 7–18 | Bağcılar | 41,04740 | 28,81324 | 1,00 |
| 11 | 6–32 | Güngören | 41,01413 | 28,87603 | 0,83 |
| 12 | 11–21 | Bağcılar | 41,02720 | 28,81757 | 0,94 |
| 13 | 10–25 | Güngören | 41,00781 | 28,88418 | 0,88 |
| 14 | 9–26 | Bahçelievler | 41,01378 | 28,88043 | 0,85 |
| 15 | 10–29 | Zeytinburnu | 41,00643 | 28,90178 | 0,80 |
| 16 | 14–27 | Bayrampaşa | 41,02789 | 28,91761 | 0,73 |
| 17 | 15–33 | Güngören | 41,01011 | 28,89111 | 0,67 |
| 18 | 10–44 | Güngören | 41,01975 | 28,87668 | 0,56 |
| 19 | 15–34 | Zeytinburnu | 41,02824 | 28,91321 | 0,38 |
| 20 | 12–59 | Bahçelievler | 41,01894 | 28,81439 | 0,43 |

İlçe sayım özeti (ilçe → hücre): Güngören 10, Bağcılar 3, Bahçelievler 2, Bayrampaşa 2, Zeytinburnu 2, Esenyurt 1.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 13,00, en büyük 46,05; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 18/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 26.

## Kafe-restoran

Kümeleşme formu: C: plato, g(x) = min(x, T); T = 36 (sayımı > 0 olan aday hücrelerde 75. yüzdelik; durum: varsayilan).

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–3 | Beyoğlu | 41,03691 | 28,98308 | 1,00 |
| 2 | 1–4 | Fatih | 41,01422 | 28,94710 | 1,00 |
| 3 | 1–4 | Fatih | 41,01456 | 28,94270 | 1,00 |
| 4 | 3–7 | Fatih | 41,01755 | 28,94083 | 1,00 |
| 5 | 2–8 | Beyoğlu | 41,03427 | 28,98055 | 1,00 |
| 6 | 5–8 | Fatih | 41,01491 | 28,93830 | 1,00 |
| 7 | 4–9 | Şişli | 41,06168 | 28,99265 | 1,00 |
| 8 | 5–9 | Şişli | 41,06695 | 28,99772 | 1,00 |
| 9 | 5–11 | Fatih | 41,01720 | 28,94523 | 1,00 |
| 10 | 9–15 | Şişli | 41,06765 | 28,98891 | 1,00 |
| 11 | 10–15 | Şişli | 41,06730 | 28,99331 | 1,00 |
| 12 | 10–21 | Şişli | 41,05079 | 28,98693 | 0,94 |
| 13 | 12–16 | Beyoğlu | 41,03198 | 28,97361 | 1,00 |
| 13 | 10–17 | Fatih | 41,01685 | 28,94963 | 1,00 |
| 15 | 12–21 | Şişli | 41,06467 | 28,99078 | 0,94 |
| 16 | 11–25 | Şişli | 41,05641 | 28,98759 | 0,67 |
| 17 | 13–21 | Fatih | 41,01158 | 28,94457 | 0,93 |
| 18 | 14–21 | Fatih | 41,01123 | 28,94897 | 0,90 |
| 19 | 15–23 | Beyoğlu | 41,02900 | 28,97548 | 0,77 |
| 20 | 18–22 | Şişli | 41,06133 | 28,99705 | 0,79 |

İlçe sayım özeti (ilçe → hücre): Fatih 8, Şişli 8, Beyoğlu 4.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 5,50, en büyük 14,00; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 20/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 11.

## Ticari ofis

Kümeleşme formu: D: g(x) = log(1 + x).

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–1 | Beyoğlu | 41,03691 | 28,98308 | 1,00 |
| 2 | 2–2 | Şişli | 41,06168 | 28,99265 | 1,00 |
| 3 | 3–5 | Beyoğlu | 41,03392 | 28,98495 | 1,00 |
| 4 | 3–5 | Şişli | 41,06467 | 28,99078 | 1,00 |
| 5 | 3–9 | Beyoğlu | 41,03427 | 28,98055 | 1,00 |
| 6 | 5–9 | Şişli | 41,06730 | 28,99331 | 1,00 |
| 7 | 6–9 | Şişli | 41,06765 | 28,98891 | 1,00 |
| 8 | 5–11 | Beyoğlu | 41,03955 | 28,98561 | 1,00 |
| 9 | 6–9 | Beyoğlu | 41,03198 | 28,97361 | 1,00 |
| 10 | 7–12 | Beyoğlu | 41,03989 | 28,98121 | 1,00 |
| 11 | 10–12 | Şişli | 41,06695 | 28,99772 | 1,00 |
| 12 | 10–15 | Beyoğlu | 41,03656 | 28,98748 | 1,00 |
| 13 | 12–15 | Beyoğlu | 41,02900 | 28,97548 | 1,00 |
| 14 | 12–16 | Şişli | 41,06133 | 28,99705 | 1,00 |
| 15 | 13–18 | Şişli | 41,06203 | 28,98825 | 1,00 |
| 16 | 14–19 | Fatih | 41,01123 | 28,94897 | 1,00 |
| 17 | 15–21 | Fatih | 41,01088 | 28,95337 | 0,94 |
| 18 | 16–21 | Şişli | 41,06432 | 28,99518 | 0,94 |
| 19 | 15–21 | Fatih | 41,01422 | 28,94710 | 0,86 |
| 20 | 18–24 | Fatih | 41,01158 | 28,94457 | 0,47 |

İlçe sayım özeti (ilçe → hücre): Beyoğlu 8, Şişli 8, Fatih 4.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 4,50, en büyük 6,00; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 19/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 6.

## Yazılım ofisi

Kümeleşme formu: D: g(x) = log(1 + x).

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |
|---|---|---|---|---|---|
| 1 | 1–2 | Şişli | 41,06467 | 28,99078 | 1,00 |
| 2 | 1–2 | Şişli | 41,06168 | 28,99265 | 1,00 |
| 3 | 3–5 | Beyoğlu | 41,03392 | 28,98495 | 1,00 |
| 4 | 3–5 | Şişli | 41,06730 | 28,99331 | 1,00 |
| 5 | 4–7 | Şişli | 41,06695 | 28,99772 | 1,00 |
| 6 | 5–7 | Şişli | 41,06765 | 28,98891 | 1,00 |
| 7 | 5–8 | Beyoğlu | 41,03691 | 28,98308 | 1,00 |
| 8 | 7–11 | Beyoğlu | 41,03656 | 28,98748 | 1,00 |
| 9 | 8–12 | Şişli | 41,06432 | 28,99518 | 1,00 |
| 10 | 9–12 | Beyoğlu | 41,02900 | 28,97548 | 1,00 |
| 11 | 9–14 | Şişli | 41,06203 | 28,98825 | 1,00 |
| 12 | 9–13 | Beyoğlu | 41,03198 | 28,97361 | 1,00 |
| 13 | 9–15 | Beyoğlu | 41,03955 | 28,98561 | 1,00 |
| 14 | 11–16 | Beyoğlu | 41,03427 | 28,98055 | 1,00 |
| 15 | 13–16 | Şişli | 41,06397 | 28,99959 | 1,00 |
| 16 | 14–17 | Şişli | 41,06133 | 28,99705 | 1,00 |
| 17 | 16–17 | Şişli | 41,06502 | 28,98638 | 1,00 |
| 18 | 18–21 | Şişli | 41,05870 | 28,99452 | 0,92 |
| 19 | 18–21 | Beşiktaş | 41,06626 | 29,00652 | 0,93 |
| 20 | 18–24 | Şişli | 41,05641 | 28,98759 | 0,69 |

İlçe sayım özeti (ilçe → hücre): Şişli 12, Beyoğlu 7, Beşiktaş 1.

İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca 3,00, en büyük 6,00; ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre 20/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) 5.

## Sınırlılık (tüm tablolar için)

- Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir. İş türüne özgü fark ayrıca gösterilir: `reports/endeks-ozgu-fark-istanbul.md` (endeksin yerine geçmez).

- **Sıra aralığı yalnızca ağırlık belirsizliğini içerir** (±%20). Kümeleşme formunun veya eşiğin seçimi (karar 28) ve geçici onaylı ağırlıkların kesinleşmesi sıra aralığına dahil değildir; form/eşik değişirse ilk 20 listesi büyük ölçüde değişebilir (`reports/model-faz5-endeks.md` Bölüm 2.3, `reports/endeks-kafe-esik-duyarlilik-istanbul.md`).
- **Vekil sınırlılığı:** nüfus yerleşik nüfus vekilidir; gündüz nüfusu, hane ve gelir verisi yoktur. Ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; kapsam doğrulanmadı (Maslak, Levent gibi bilinen iş bölgeleri kontrol edilmedi). Hücreler kuş uçuşu 10 dk yürüme eşiğiyle sayılır; yol ağı yoktur.
- **Kalibrasyon yok:** ağırlıklar ve Huff alfa'sı kalibre edilmedi; vekil doğrulaması (Adım 5.4) yalnızca market için yapıldı. Endeksin gerçek ilgili-insan yoğunluğunu yansıttığına dair kanıt bu raporda yoktur.
- İlçe, hücrenin `adm2_pcode` atamasından gelir (kategori tablosu, karar 7); kısmi kapsamlı ilçelerde (işaretli) liste ilçenin yalnızca kapsanan bölümünü yansıtır.
- Çıktı göreli ilgili-insan endeksidir; ciro, satış veya gerçek yaya sayısı değildir; kira ve bütçe bilgisi içermez. Her sıra iddiası sıra aralığıyla birlikte okunmalıdır; bu listeler yer önerisi değildir.
