# İş türüne özgü fark gösterimi (İstanbul): kafe-restoran, ticari ofis, yazılım ofisi

Üretici: `tools/endeks_ozgu.py` (çağıran: `tools/endeks_rapor.py`); kaynak: `features/endeks_istanbul_<is_turu>.parquet` ve `models/profiller/*.json`; ek veri: `models/endeks_ozgu_fark_istanbul.json`. Hücre = H3 çözünürlük 9; sıra 1 = en yüksek.

**Ne değildir:** Bu gösterim endeksin yerine geçmez. Endeks, ağırlıklar, profiller ve sıralar değişmedi (karar 29, seçenek c); bu rapor onları yalnızca okur. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir. Çıktılar göreli sıralamadır; ciro, satış veya gerçek yaya sayısı değildir.

Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.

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

| Profil | Özgü ağırlık payı | Özgü alt skor – endeks Spearman (tüm aday) | Özgü ilk 20 ∩ endeks ilk 20 | Özgü ilk 20: endeksteki sıra ortanca (min–maks) | Fark – endeks Spearman | Fark ilk 20 ∩ endeks ilk 20 | Fark ilk 20: endeksteki sıra ortanca (min–maks) | Özgü ilk 20 ilçe özeti |
|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | 0,60 | 0,964 | 6/20 | 112 (8–924) | 0,146 | 0/20 | 11.264 (8.677–12.980) | Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1 |
| Ticari ofis | 0,25 | 0,963 | 6/20 | 83 (1–1.267) | 0,123 | 0/20 | 4.415 (1.780–12.469) | Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4 |
| Yazılım ofisi | 0,50 | 0,925 | 12/20 | 18 (1–816) | 0,100 | 0/20 | 7.908 (7.180–8.782) | Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1 |

**Profiller arası örtüşme** (iki profilin ilk 20 listesinde ortak hücre sayısı):

| Liste türü | Kafe-restoran – Ticari ofis | Kafe-restoran – Yazılım ofisi | Ticari ofis – Yazılım ofisi | Üçünde ortak | Birleşim (farklı hücre) |
|---|---|---|---|---|---|
| Endeks ilk 20 (başvuru) | 13/20 | 11/20 | 15/20 | 10 | 31 |
| Özgü alt skor ilk 20 | 7/20 | 7/20 | 10/20 | 3 | 39 |
| Göreli fark ilk 20 | 0/20 | 0/20 | 0/20 | 0 | 60 |

**Profiller arası Spearman (tüm aday):** Kafe-restoran – Ticari ofis: endeks 0,980, özgü alt skor 0,948; Kafe-restoran – Yazılım ofisi: endeks 0,976, özgü alt skor 0,921; Ticari ofis – Yazılım ofisi: endeks 0,982, özgü alt skor 0,900.

Gözlem (yorum değil, ölçü): endeks ilk 20 listelerinde ikişerli ortak hücre 11–15/20 iken özgü alt skor listelerinde 7–10/20'dir; ortak bileşenler çıkarılınca listeler birbirinden daha çok ayrışmaktadır. Göreli fark, bir profilin endeksinin diğer ikisinin ortalamasından sapmasıdır; küçük ağırlık ve normalize farklarının toplamıdır; endeksin kendisiyle ilişkisi (Spearman) ve endeks ilk 20 ile örtüşmesi yukarıdaki tabloda verilmiştir; doğrudan 'iyi yer' anlamına gelmez.

Göreli fark ilk 20 listeleri, tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler içerir (örnek: 20 → 52); bu yüzden hücre tablosu verilmedi ve tablo yer önerisi değildir. Örnek hesabı: yazılım ofisi profilinde `sektor_kumesi` sayımı 0 → 1 olan bir hücrenin endeksi (önce → sonra), ham skor dağılımının 20. yüzdeliğinde 20 → 52 (90. yüzdeliğinde 90 → 97) olarak ölçülür (ağırlık 0,25; ham skor artışı yaklaşık 0,101). Sayılar tam sayıya yuvarlanmıştır; yüzdelik referans hücresi dağılıma eklenmiş sanal bir hücredir, sayımı 0 olan en yakın gerçek hücreyle çapraz kontrol (önce → sonra, o hücrenin kendi endeksi): 20. yüzdelikte 20 → 52, 90. yüzdelikte 89 → 96.

**Sıra aralığı yöntemi:** özgü alt skor için alt kümedeki ağırlıklar çarpan U(0,8; 1,2) ile 1.000 kez oynatıldı (seed = 20261208 + profil sırası: 0 kafe, 1 ofis, 2 yazılım); p5 aşağı, p95 yukarı tam sayıya yuvarlandı. İlk 20'de kalma = oynatmalarda hücrenin özgü alt skor ilk 20'sinde kalma oranı. Göreli fark hücre tablosu kullanıcı kararıyla (2026-12-10) rapordan kaldırıldığı için göreli fark sıra aralıkları bu raporda gösterilmez (ham değerler `models/endeks_ozgu_fark_istanbul.json` içinde durur). Aralık yalnızca ağırlık belirsizliğini içerir; ortak/özgü ayrımı, kümeleşme formu ve ağırlıkların kendisi (geçici onaylı) dahil değildir.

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

## Sınırlılık

- Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.
- Bu gösterim endeksin yerine geçmez; ağırlıklar ve endeks değişmedi. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir.
- Ortak/özgü ayrımı yalnızca ham sütun değeri eşitliğine dayanır. Özdeş olmayan ama yüksek ilişkili sütunlar (ör. kafe kümeleşme ile yazılım `kafe_ortak_calisma`) özgü sayılır; özgü alt skor bu yüzden tam anlamıyla ayrışmış bilgi taşımaz.
- Özgü alt kümenin ağırlıkları geçici onaylı profil ağırlıklarından türetilmiş ve 1'e normalize edilmiştir; kalibre edilmemiştir. Özgü ağırlık payı profile göre değişir (Bölüm 1); payı küçük olan profilde liste az sayıda bileşene dayanır.
- Sıra aralıkları yalnızca ±%20 ağırlık belirsizliğini içerir. Özgü bileşenler Overture POI sayımlarına dayanır; kapsam doğrulanmamıştır; vekil doğrulaması (Adım 5.4) yalnızca market için yapıldı.
- Göreli fark bir yer önerisi değildir; üç endeksin birbirinden sapmalarını gösterir. Bu çalıştırmada göreli fark ilk 20'lerinin endeksteki sıra ortancaları Kafe-restoran 11.264, Ticari ofis 4.415, Yazılım ofisi 7.908 (toplam 18.071 aday) ve üç listedeki 60 hücrenin 38'i kısmi kapsamlı ilçelerdedir: fark, endeks sıralamasında üst sırada olmayan, çevre ve kısmi kapsamlı bölgelerdeki hücrelere yönelebilir (nedeni incelenmedi). Fark listesi endeks sırası ve özgü alt skorla birlikte okunmalıdır; tek başına aday göstermek için kullanılmamalıdır.
- İlçe, hücrenin `adm2_pcode` atamasından gelir; `kısmi` işareti ilçenin analiz dikdörtgeninde kısmen kapsandığını gösterir.
- Çıktı göreli ilgili-insan endeksinin bir ayrıştırmasıdır; ciro, satış veya gerçek yaya sayısı değildir.
