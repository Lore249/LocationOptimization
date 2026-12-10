# İş türüne özgü fark gösterimi (İstanbul): kafe-restoran, ticari ofis, yazılım ofisi

Üretici: `tools/endeks_ozgu.py` (çağıran: `tools/endeks_rapor.py`); kaynak: `features/endeks_istanbul_<is_turu>.parquet` ve `models/profiller/*.json`; ek veri: `models/endeks_ozgu_fark_istanbul.json`. Hücre = H3 çözünürlük 9; sıra 1 = en yüksek.

**Ne değildir:** Bu gösterim endeksin yerine geçmez. Endeks, ağırlıklar, profiller ve sıralar değişmedi (karar 29, seçenek c); bu rapor onları yalnızca okur. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir. Çıktılar göreli sıralamadır; ciro, satış veya gerçek yaya sayısı değildir.

Kafe, ofis ve yazılım endeksleri şu an büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma Adım 5.4 yerleşim modelinden gelecek.

**Tanımlar.** *Ortak bileşen:* ham sütun değerleri, üç profilden birinin başka bir bileşeniyle birebir aynı olan bileşendir (sütun adı değil değer eşitliği; ör. ofis sayımı iki profilde farklı adla aynı sütundur). *Özgü bileşen:* hiçbir diğer profilde birebir aynı sütunu olmayan bileşendir. *Özgü alt skor:* yalnızca özgü bileşenlerin, profildeki ağırlıklar bu alt küme içinde 1'e normalize edilerek hesaplanan ağırlıklı toplamının aday hücreler içindeki yüzdeliği (0-100). *Göreli fark:* endeks_i − ortalama(diğer iki profilin endeksi), endeks puanı olarak (0-100 ölçeğinde fark; yüzdelik değil).

## 1. Ortak ve özgü bileşenler (kodla belirlendi)

**Kafe-restoran**

| Bileşen | Profil ağırlığı | Sınıf | Birebir aynı sütun (profil.bileşen) | Özgü alt kümede normalize ağırlık |
|---|---|---|---|---|
| ofis_okul_yogunlugu | 0,25 | özgü | - | 0,417 |
| nufus | 0,20 | ortak | ticari_ofis.nufus, yazilim_ofisi.nufus | - |
| isik | 0,10 | ortak | ticari_ofis.isik, yazilim_ofisi.isik | - |
| ulasim | 0,10 | ortak | ticari_ofis.ulasim, yazilim_ofisi.ulasim | - |
| cekim_noktalari | 0,10 | özgü | - | 0,167 |
| kumelesme | 0,25 | özgü | - | 0,417 |

Özgü bileşenler: ofis_okul_yogunlugu, cekim_noktalari, kumelesme; profil ağırlığının özgü payı 0,60.

**Ticari ofis**

| Bileşen | Profil ağırlığı | Sınıf | Birebir aynı sütun (profil.bileşen) | Özgü alt kümede normalize ağırlık |
|---|---|---|---|---|
| ofis_yogunlugu | 0,30 | ortak | yazilim_ofisi.diger_ofisler | - |
| ulasim | 0,20 | ortak | kafe_restoran.ulasim, yazilim_ofisi.ulasim | - |
| nufus | 0,15 | ortak | kafe_restoran.nufus, yazilim_ofisi.nufus | - |
| poi | 0,15 | özgü | - | 0,600 |
| isik | 0,10 | ortak | kafe_restoran.isik, yazilim_ofisi.isik | - |
| okul_universite | 0,10 | özgü | - | 0,400 |

Özgü bileşenler: poi, okul_universite; profil ağırlığının özgü payı 0,25.

**Yazılım ofisi**

| Bileşen | Profil ağırlığı | Sınıf | Birebir aynı sütun (profil.bileşen) | Özgü alt kümede normalize ağırlık |
|---|---|---|---|---|
| sektor_kumesi | 0,25 | özgü | - | 0,500 |
| universite | 0,15 | özgü | - | 0,300 |
| diger_ofisler | 0,15 | ortak | ticari_ofis.ofis_yogunlugu | - |
| ulasim | 0,15 | ortak | kafe_restoran.ulasim, ticari_ofis.ulasim | - |
| kafe_ortak_calisma | 0,10 | özgü | - | 0,200 |
| nufus | 0,10 | ortak | kafe_restoran.nufus, ticari_ofis.nufus | - |
| isik | 0,10 | ortak | kafe_restoran.isik, ticari_ofis.isik | - |

Özgü bileşenler: sektor_kumesi, universite, kafe_ortak_calisma; profil ağırlığının özgü payı 0,50.

## 2. Özet

| Profil | Özgü ağırlık payı | Özgü alt skor – endeks Spearman (tüm aday) | Özgü ilk 20 ∩ endeks ilk 20 | Özgü ilk 20: endeksteki sıra ortanca (min–maks) | Fark – endeks Spearman | Fark ilk 20 ∩ endeks ilk 20 | Fark ilk 20: endeksteki sıra ortanca (min–maks) | Özgü ilk 20 ilçe özeti | Fark ilk 20 ilçe özeti |
|---|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | 0,60 | 0,964 | 6/20 | 112 (8–924) | 0,146 | 0/20 | 11.264 (8.677–12.980) | Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1 | Şile (kısmi) 15, Beykoz 5 |
| Ticari ofis | 0,25 | 0,963 | 6/20 | 83 (1–1.267) | 0,123 | 0/20 | 4.415 (1.780–12.469) | Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4 | Esenyurt 6, Tuzla 5, Arnavutköy (kısmi) 3, Ataşehir 1, Başakşehir 1, Beykoz 1, Esenler 1, Eyüpsultan (kısmi) 1, Ümraniye 1 |
| Yazılım ofisi | 0,50 | 0,925 | 12/20 | 18 (1–816) | 0,100 | 0/20 | 7.908 (7.180–8.782) | Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1 | Eyüpsultan (kısmi) 13, Pendik (kısmi) 2, Çatalca (kısmi) 2, Arnavutköy (kısmi) 1, Büyükçekmece (kısmi) 1, Tuzla 1 |

**Profiller arası örtüşme** (iki profilin ilk 20 listesinde ortak hücre sayısı):

| Liste türü | Kafe-restoran – Ticari ofis | Kafe-restoran – Yazılım ofisi | Ticari ofis – Yazılım ofisi | Üçünde ortak | Birleşim (farklı hücre) |
|---|---|---|---|---|---|
| Endeks ilk 20 (başvuru) | 13/20 | 11/20 | 15/20 | 10 | 31 |
| Özgü alt skor ilk 20 | 7/20 | 7/20 | 10/20 | 3 | 39 |
| Göreli fark ilk 20 | 0/20 | 0/20 | 0/20 | 0 | 60 |

**Profiller arası Spearman (tüm aday):** Kafe-restoran – Ticari ofis: endeks 0,980, özgü alt skor 0,948; Kafe-restoran – Yazılım ofisi: endeks 0,976, özgü alt skor 0,921; Ticari ofis – Yazılım ofisi: endeks 0,982, özgü alt skor 0,900.

Gözlem (yorum değil, ölçü): endeks ilk 20 listelerinde ikişerli ortak hücre 11–15/20 iken özgü alt skor listelerinde 7–10/20'dir; ortak bileşenler çıkarılınca listeler birbirinden daha çok ayrışmaktadır. Göreli fark, bir profilin endeksinin diğer ikisinin ortalamasından sapmasıdır; küçük ağırlık ve normalize farklarının toplamıdır; endeksin kendisiyle ilişkisi (Spearman) ve endeks ilk 20 ile örtüşmesi yukarıdaki tabloda verilmiştir; doğrudan 'iyi yer' anlamına gelmez.

**Sıra aralığı yöntemi:** özgü alt skor için alt kümedeki ağırlıklar çarpan U(0,8; 1,2) ile 1.000 kez oynatıldı (seed = 20261208 + profil sırası: 0 kafe, 1 ofis, 2 yazılım); göreli fark için üç profilin ağırlıklarının hepsi aynı anda oynatıldı (her profil kendi çarpan akışıyla, aynı seed kuralı) ve fark her denemede yeniden hesaplandı. p5 aşağı, p95 yukarı tam sayıya yuvarlandı. İlk 20'de kalma = oynatmalarda hücrenin ilgili listenin ilk 20'sinde kalma oranı. Aralık yalnızca ağırlık belirsizliğini içerir; ortak/özgü ayrımı, kümeleşme formu ve ağırlıkların kendisi (geçici onaylı) dahil değildir.

## 3. Kafe-restoran

### 3.1 Özgü alt skor, ilk 20 (özgü bileşenler: ofis_okul_yogunlugu, cekim_noktalari, kumelesme)

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Özgü skor (0-100) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–1 | Fatih | 41,01283 | 28,96471 | 145 | 100,00 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 2 | 2–3 | Fatih | 41,01019 | 28,96218 | 111 | 99,99 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 3 | 2–3 | Fatih | 41,01317 | 28,96030 | 131 | 99,99 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 4 | 4–5 | Fatih | 41,01581 | 28,96283 | 924 | 99,98 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 5 | 5–6 | Kadıköy | 40,99072 | 29,02871 | 113 | 99,98 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 6 | 4–6 | Şişli | 41,06695 | 28,99772 | 8 | 99,97 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 7 | 7–7 | Şişli | 41,06730 | 28,99331 | 11 | 99,97 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 8 | 8–11 | Şişli | 41,06467 | 28,99078 | 15 | 99,96 | ofis_okul_yogunlugu 0,417 | 1,00 |
| 9 | 8–10 | Kadıköy | 40,98773 | 29,03058 | 227 | 99,96 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 10 | 8–12 | Fatih | 41,01054 | 28,95778 | 835 | 99,95 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 11 | 9–12 | Fatih | 41,01352 | 28,95590 | 79 | 99,94 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 12 | 10–12 | Kadıköy | 40,99037 | 29,03311 | 163 | 99,94 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 13 | 13–16 | Şişli | 41,06765 | 28,98891 | 10 | 99,93 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 14 | 13–17 | Kadıköy | 40,98808 | 29,02618 | 210 | 99,93 | ofis_okul_yogunlugu 0,415 | 1,00 |
| 15 | 13–21 | Şişli | 41,06432 | 28,99518 | 27 | 99,92 | ofis_okul_yogunlugu 0,417 | 0,92 |
| 16 | 15–20 | Şişli | 41,06502 | 28,98638 | 42 | 99,92 | ofis_okul_yogunlugu 0,416 | 0,99 |
| 17 | 15–22 | Beyoğlu | 41,02900 | 28,97548 | 19 | 99,91 | ofis_okul_yogunlugu 0,417 | 0,86 |
| 18 | 14–18 | Şişli | 41,05079 | 28,98693 | 12 | 99,91 | ofis_okul_yogunlugu 0,416 | 1,00 |
| 19 | 15–19 | Kadıköy | 40,99107 | 29,02432 | 263 | 99,90 | ofis_okul_yogunlugu 0,415 | 1,00 |
| 20 | 19–22 | Kadıköy | 40,99335 | 29,03124 | 143 | 99,89 | ofis_okul_yogunlugu 0,415 | 0,56 |

İlçe sayım özeti (ilçe → hücre): Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1. Ayırt edilemez bayraklı hücre (tüm aday, özgü alt skor, ilk 20 ve ±%20 oynatma): 6.

### 3.2 Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Fark (endeks puanı) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–2 | Şile (kısmi) | 41,10711 | 29,41133 | 10.675 | 27,57 | kumelesme 0,260 | 1,00 |
| 2 | 1–14 | Beykoz | 41,12612 | 29,24921 | 8.677 | 25,91 | ofis_okul_yogunlugu 0,263 | 1,00 |
| 3 | 2–16 | Şile (kısmi) | 41,11163 | 29,42521 | 11.451 | 24,93 | kumelesme 0,296 | 0,98 |
| 4 | 3–12 | Şile (kısmi) | 41,10901 | 29,42267 | 11.073 | 24,88 | kumelesme 0,306 | 1,00 |
| 5 | 3–14 | Şile (kısmi) | 41,11126 | 29,42961 | 11.311 | 24,76 | kumelesme 0,296 | 0,99 |
| 6 | 4–27 | Şile (kısmi) | 41,10937 | 29,41827 | 11.531 | 24,48 | kumelesme 0,291 | 0,91 |
| 7 | 6–22 | Şile (kısmi) | 41,10638 | 29,42012 | 11.334 | 24,39 | kumelesme 0,296 | 0,94 |
| 8 | 2–14 | Şile (kısmi) | 41,10412 | 29,41318 | 10.296 | 24,38 | kumelesme 0,260 | 1,00 |
| 9 | 4–14 | Beykoz | 41,14225 | 29,26004 | 11.757 | 24,19 | kumelesme 0,213 | 1,00 |
| 10 | 4–15 | Beykoz | 41,14786 | 29,26072 | 11.074 | 24,01 | kumelesme 0,232 | 1,00 |
| 11 | 8–22 | Şile (kısmi) | 41,10602 | 29,42452 | 11.041 | 24,00 | kumelesme 0,303 | 0,94 |
| 12 | 7–25 | Şile (kısmi) | 41,10864 | 29,42706 | 11.218 | 23,99 | kumelesme 0,296 | 0,91 |
| 13 | 8–21 | Şile (kısmi) | 41,10827 | 29,43146 | 11.046 | 23,89 | kumelesme 0,296 | 0,94 |
| 14 | 4–20 | Beykoz | 41,12278 | 29,25547 | 10.305 | 23,27 | kumelesme 0,232 | 0,95 |
| 15 | 3–47 | Beykoz | 41,12911 | 29,24734 | 9.891 | 23,14 | ofis_okul_yogunlugu 0,299 | 0,65 |
| 16 | 8–19 | Şile (kısmi) | 41,21132 | 29,35070 | 12.524 | 23,04 | kumelesme 0,181 | 0,97 |
| 17 | 6–23 | Şile (kısmi) | 41,14463 | 29,47148 | 12.980 | 22,98 | kumelesme 0,181 | 0,87 |
| 18 | 8–21 | Şile (kısmi) | 41,21096 | 29,35511 | 11.839 | 22,79 | kumelesme 0,181 | 0,93 |
| 19 | 11–23 | Şile (kısmi) | 41,20833 | 29,35256 | 11.880 | 22,48 | kumelesme 0,181 | 0,77 |
| 20 | 14–37 | Şile (kısmi) | 41,14164 | 29,47333 | 12.907 | 22,04 | kumelesme 0,181 | 0,47 |

İlçe sayım özeti (ilçe → hücre): Şile (kısmi) 15, Beykoz 5. İlk 20'de fark 22,0 ile 27,6 puan arasındadır; endeksteki sıraları tabloda.

## 4. Ticari ofis

### 4.1 Özgü alt skor, ilk 20 (özgü bileşenler: poi, okul_universite)

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Özgü skor (0-100) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–1 | Şişli | 41,06467 | 28,99078 | 4 | 100,00 | poi 0,600 | 1,00 |
| 2 | 2–4 | Fatih | 41,01248 | 28,96911 | 85 | 99,99 | poi 0,600 | 1,00 |
| 3 | 2–3 | Kadıköy | 40,99072 | 29,02871 | 41 | 99,99 | poi 0,600 | 1,00 |
| 4 | 2–4 | Beyoğlu | 41,03427 | 28,98055 | 5 | 99,98 | poi 0,599 | 1,00 |
| 5 | 5–5 | Beyoğlu | 41,03164 | 28,97801 | 87 | 99,98 | poi 0,600 | 1,00 |
| 6 | 6–9 | Şişli | 41,05905 | 28,99012 | 101 | 99,97 | poi 0,600 | 1,00 |
| 7 | 7–11 | Şişli | 41,05940 | 28,98572 | 1.267 | 99,97 | poi 0,600 | 1,00 |
| 8 | 7–10 | Beyoğlu | 41,03129 | 28,98242 | 107 | 99,96 | poi 0,599 | 1,00 |
| 9 | 6–12 | Fatih | 41,01283 | 28,96471 | 431 | 99,96 | poi 0,599 | 1,00 |
| 10 | 8–13 | Fatih | 41,00984 | 28,96658 | 391 | 99,95 | poi 0,599 | 1,00 |
| 11 | 9–12 | Kadıköy | 40,98808 | 29,02618 | 90 | 99,94 | poi 0,599 | 1,00 |
| 12 | 10–14 | Beyoğlu | 41,03392 | 28,98495 | 3 | 99,94 | poi 0,599 | 1,00 |
| 13 | 9–17 | Şişli | 41,06203 | 28,98825 | 15 | 99,93 | poi 0,600 | 1,00 |
| 14 | 8–22 | Şişli | 41,05641 | 28,98759 | 31 | 99,93 | poi 0,600 | 0,90 |
| 15 | 14–17 | Beyoğlu | 41,03691 | 28,98308 | 1 | 99,92 | poi 0,599 | 1,00 |
| 16 | 15–18 | Kadıköy | 40,99107 | 29,02432 | 96 | 99,92 | poi 0,599 | 1,00 |
| 17 | 15–21 | Şişli | 41,06502 | 28,98638 | 24 | 99,91 | poi 0,599 | 0,93 |
| 18 | 16–21 | Kadıköy | 40,99370 | 29,02685 | 82 | 99,91 | poi 0,599 | 0,95 |
| 19 | 16–24 | Şişli | 41,06168 | 28,99265 | 2 | 99,90 | poi 0,600 | 0,52 |
| 20 | 13–24 | Fatih | 41,01019 | 28,96218 | 268 | 99,89 | poi 0,598 | 0,53 |

İlçe sayım özeti (ilçe → hücre): Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4. Ayırt edilemez bayraklı hücre (tüm aday, özgü alt skor, ilk 20 ve ±%20 oynatma): 9.

### 4.2 Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Fark (endeks puanı) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–15 | Tuzla | 40,88535 | 29,38206 | 2.810 | 16,91 | poi 0,383 | 0,97 |
| 2 | 1–9 | Tuzla | 40,87265 | 29,39824 | 3.711 | 16,38 | poi 0,330 | 0,99 |
| 3 | 1–27 | Ümraniye | 40,99259 | 29,18209 | 1.780 | 16,29 | poi 0,490 | 0,93 |
| 4 | 1–19 | Esenyurt | 41,05467 | 28,64517 | 4.299 | 15,62 | poi 0,417 | 0,96 |
| 5 | 2–35 | Esenler | 41,07541 | 28,85426 | 5.897 | 14,76 | poi 0,351 | 0,88 |
| 6 | 5–44 | Esenyurt | 41,05698 | 28,65210 | 4.222 | 14,59 | poi 0,423 | 0,74 |
| 7 | 2–88 | Eyüpsultan (kısmi) | 41,12102 | 28,95962 | 6.621 | 14,30 | poi 0,293 | 0,63 |
| 8 | 6–60 | Esenyurt | 41,05731 | 28,64770 | 4.300 | 14,28 | poi 0,413 | 0,56 |
| 9 | 7–43 | Tuzla | 40,89850 | 29,39474 | 5.620 | 14,27 | poi 0,354 | 0,68 |
| 10 | 5–103 | Esenyurt | 41,03284 | 28,63380 | 2.904 | 14,26 | poi 0,390 | 0,53 |
| 11 | 8–53 | Arnavutköy (kısmi) | 41,13739 | 28,63902 | 5.828 | 14,25 | poi 0,337 | 0,67 |
| 12 | 4–105 | Esenyurt | 41,03548 | 28,63633 | 2.391 | 14,25 | poi 0,423 | 0,55 |
| 13 | 8–47 | Arnavutköy (kısmi) | 41,13475 | 28,63649 | 5.755 | 14,24 | poi 0,344 | 0,71 |
| 14 | 6–50 | Arnavutköy (kısmi) | 41,13706 | 28,64343 | 5.418 | 14,20 | poi 0,341 | 0,70 |
| 15 | 2–132 | Beykoz | 41,11406 | 29,22331 | 12.469 | 14,19 | poi 0,295 | 0,55 |
| 16 | 6–103 | Başakşehir | 41,08882 | 28,79135 | 2.264 | 14,12 | poi 0,527 | 0,52 |
| 17 | 11–50 | Ataşehir | 40,98027 | 29,19393 | 5.031 | 14,03 | poi 0,401 | 0,46 |
| 18 | 5–84 | Tuzla | 40,87302 | 29,39385 | 3.207 | 14,02 | poi 0,384 | 0,46 |
| 19 | 10–64 | Esenyurt | 41,05400 | 28,65399 | 4.530 | 13,91 | poi 0,391 | 0,35 |
| 20 | 9–56 | Tuzla | 40,88272 | 29,37952 | 5.103 | 13,91 | poi 0,367 | 0,37 |

İlçe sayım özeti (ilçe → hücre): Esenyurt 6, Tuzla 5, Arnavutköy (kısmi) 3, Ataşehir 1, Başakşehir 1, Beykoz 1, Esenler 1, Eyüpsultan (kısmi) 1, Ümraniye 1. İlk 20'de fark 13,9 ile 16,9 puan arasındadır; endeksteki sıraları tabloda.

## 5. Yazılım ofisi

### 5.1 Özgü alt skor, ilk 20 (özgü bileşenler: sektor_kumesi, universite, kafe_ortak_calisma)

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Özgü skor (0-100) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–1 | Şişli | 41,06467 | 28,99078 | 1 | 100,00 | sektor_kumesi 0,500 | 1,00 |
| 2 | 2–2 | Şişli | 41,06432 | 28,99518 | 9 | 99,99 | sektor_kumesi 0,500 | 1,00 |
| 3 | 3–3 | Şişli | 41,06695 | 28,99772 | 5 | 99,99 | sektor_kumesi 0,500 | 1,00 |
| 4 | 4–4 | Şişli | 41,06730 | 28,99331 | 4 | 99,98 | sektor_kumesi 0,500 | 1,00 |
| 5 | 5–5 | Şişli | 41,06994 | 28,99584 | 78 | 99,98 | sektor_kumesi 0,500 | 1,00 |
| 6 | 6–7 | Şişli | 41,06168 | 28,99265 | 2 | 99,97 | sektor_kumesi 0,499 | 1,00 |
| 7 | 6–7 | Şişli | 41,05905 | 28,99012 | 66 | 99,97 | sektor_kumesi 0,499 | 1,00 |
| 8 | 8–9 | Şişli | 41,06203 | 28,98825 | 11 | 99,96 | sektor_kumesi 0,499 | 1,00 |
| 9 | 8–10 | Şişli | 41,05940 | 28,98572 | 779 | 99,96 | sektor_kumesi 0,499 | 1,00 |
| 10 | 9–10 | Şişli | 41,06502 | 28,98638 | 17 | 99,95 | sektor_kumesi 0,500 | 1,00 |
| 11 | 11–13 | Şişli | 41,06397 | 28,99959 | 15 | 99,94 | sektor_kumesi 0,500 | 1,00 |
| 12 | 12–13 | Şişli | 41,05641 | 28,98759 | 20 | 99,94 | sektor_kumesi 0,498 | 1,00 |
| 13 | 12–19 | Şişli | 41,06661 | 29,00212 | 775 | 99,93 | sektor_kumesi 0,500 | 1,00 |
| 14 | 12–19 | Kadıköy | 40,99072 | 29,02871 | 24 | 99,93 | sektor_kumesi 0,497 | 1,00 |
| 15 | 13–18 | Beyoğlu | 41,03392 | 28,98495 | 3 | 99,92 | sektor_kumesi 0,497 | 1,00 |
| 16 | 14–20 | Şişli | 41,06238 | 28,98385 | 64 | 99,92 | sektor_kumesi 0,499 | 0,98 |
| 17 | 15–21 | Beyoğlu | 41,03164 | 28,97801 | 56 | 99,91 | sektor_kumesi 0,497 | 0,83 |
| 18 | 17–21 | Şişli | 41,06765 | 28,98891 | 6 | 99,91 | sektor_kumesi 0,499 | 0,77 |
| 19 | 15–24 | Şişli | 41,06959 | 29,00025 | 816 | 99,90 | sektor_kumesi 0,500 | 0,55 |
| 20 | 16–23 | Beşiktaş | 41,06626 | 29,00652 | 19 | 99,89 | sektor_kumesi 0,499 | 0,51 |

İlçe sayım özeti (ilçe → hücre): Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1. Ayırt edilemez bayraklı hücre (tüm aday, özgü alt skor, ilk 20 ve ±%20 oynatma): 8.

### 5.2 Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20

| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | Fark (endeks puanı) | En büyük özgü katkı | İlk 20'de kalma |
|---|---|---|---|---|---|---|---|---|
| 1 | 1–1 | Eyüpsultan (kısmi) | 41,26114 | 28,87142 | 8.782 | 30,61 | sektor_kumesi 0,380 | 1,00 |
| 2 | 2–4 | Eyüpsultan (kısmi) | 41,26412 | 28,86954 | 8.690 | 29,18 | sektor_kumesi 0,380 | 1,00 |
| 3 | 2–4 | Eyüpsultan (kısmi) | 41,26080 | 28,87584 | 8.546 | 29,11 | sektor_kumesi 0,380 | 1,00 |
| 4 | 2–5 | Eyüpsultan (kısmi) | 41,20569 | 28,85606 | 7.972 | 29,08 | sektor_kumesi 0,380 | 1,00 |
| 5 | 4–6 | Eyüpsultan (kısmi) | 41,26974 | 28,87020 | 8.503 | 28,69 | sektor_kumesi 0,380 | 1,00 |
| 6 | 5–6 | Eyüpsultan (kısmi) | 41,20935 | 28,84535 | 7.845 | 27,72 | sektor_kumesi 0,380 | 1,00 |
| 7 | 7–8 | Eyüpsultan (kısmi) | 41,20637 | 28,84723 | 7.817 | 26,99 | sektor_kumesi 0,380 | 1,00 |
| 8 | 7–10 | Büyükçekmece (kısmi) | 41,05110 | 28,54252 | 8.220 | 25,82 | sektor_kumesi 0,380 | 1,00 |
| 9 | 8–17 | Eyüpsultan (kısmi) | 41,20832 | 28,85859 | 7.349 | 24,80 | sektor_kumesi 0,380 | 0,98 |
| 10 | 9–15 | Arnavutköy (kısmi) | 41,11485 | 28,67426 | 7.576 | 24,79 | sektor_kumesi 0,380 | 1,00 |
| 11 | 9–16 | Çatalca (kısmi) | 41,18674 | 28,54891 | 8.185 | 24,57 | sektor_kumesi 0,380 | 1,00 |
| 12 | 11–20 | Eyüpsultan (kısmi) | 41,14756 | 28,83817 | 7.623 | 24,23 | sektor_kumesi 0,380 | 0,95 |
| 13 | 10–22 | Çatalca (kısmi) | 41,18377 | 28,55080 | 8.330 | 24,16 | sektor_kumesi 0,380 | 0,93 |
| 14 | 9–23 | Eyüpsultan (kısmi) | 41,20867 | 28,85418 | 7.260 | 24,12 | sektor_kumesi 0,380 | 0,91 |
| 15 | 10–26 | Tuzla | 40,84805 | 29,31772 | 7.298 | 23,83 | sektor_kumesi 0,380 | 0,82 |
| 16 | 11–23 | Eyüpsultan (kısmi) | 41,26905 | 28,87903 | 8.236 | 23,79 | sektor_kumesi 0,380 | 0,88 |
| 17 | 11–29 | Eyüpsultan (kısmi) | 41,20901 | 28,84976 | 7.231 | 23,52 | sektor_kumesi 0,380 | 0,68 |
| 18 | 17–25 | Pendik (kısmi) | 40,95092 | 29,37895 | 7.671 | 23,38 | sektor_kumesi 0,380 | 0,51 |
| 19 | 12–28 | Eyüpsultan (kısmi) | 41,26343 | 28,87837 | 8.432 | 23,36 | sektor_kumesi 0,380 | 0,68 |
| 20 | 11–37 | Pendik (kısmi) | 40,91854 | 29,32402 | 7.180 | 23,16 | sektor_kumesi 0,380 | 0,48 |

İlçe sayım özeti (ilçe → hücre): Eyüpsultan (kısmi) 13, Pendik (kısmi) 2, Çatalca (kısmi) 2, Arnavutköy (kısmi) 1, Büyükçekmece (kısmi) 1, Tuzla 1. İlk 20'de fark 23,2 ile 30,6 puan arasındadır; endeksteki sıraları tabloda.

## Sınırlılık

- Kafe, ofis ve yazılım endeksleri şu an büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma Adım 5.4 yerleşim modelinden gelecek.
- Bu gösterim endeksin yerine geçmez; ağırlıklar ve endeks değişmedi. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir.
- Ortak/özgü ayrımı yalnızca ham sütun değeri eşitliğine dayanır. Özdeş olmayan ama yüksek ilişkili sütunlar (ör. kafe kümeleşme ile yazılım `kafe_ortak_calisma`) özgü sayılır; özgü alt skor bu yüzden tam anlamıyla ayrışmış bilgi taşımaz.
- Özgü alt kümenin ağırlıkları geçici onaylı profil ağırlıklarından türetilmiş ve 1'e normalize edilmiştir; kalibre edilmemiştir. Özgü ağırlık payı profile göre değişir (Bölüm 1); payı küçük olan profilde liste az sayıda bileşene dayanır.
- Sıra aralıkları yalnızca ±%20 ağırlık belirsizliğini içerir. Özgü bileşenler Overture POI sayımlarına dayanır; kapsam doğrulanmamıştır; vekil doğrulaması (Adım 5.4) yapılmadı.
- Göreli fark bir yer önerisi değildir; üç endeksin birbirinden sapmalarını gösterir. Bu çalıştırmada göreli fark ilk 20'lerinin endeksteki sıra ortancaları Kafe-restoran 11.264, Ticari ofis 4.415, Yazılım ofisi 7.908 (toplam 18.071 aday) ve üç listedeki 60 hücrenin 38'i kısmi kapsamlı ilçelerdedir: fark, endeks sıralamasında üst sırada olmayan, çevre ve kısmi kapsamlı bölgelerdeki hücrelere yönelebilir (nedeni incelenmedi). Fark listesi endeks sırası ve özgü alt skorla birlikte okunmalıdır; tek başına aday göstermek için kullanılmamalıdır.
- İlçe, hücrenin `adm2_pcode` atamasından gelir; `kısmi` işareti ilçenin analiz dikdörtgeninde kısmen kapsandığını gösterir.
- Çıktı göreli ilgili-insan endeksinin bir ayrıştırmasıdır; ciro, satış veya gerçek yaya sayısı değildir.
