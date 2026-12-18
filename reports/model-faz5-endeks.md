# Rapor: model-faz5-endeks (Faz 5 Adım 5.3b, İstanbul ilgili-insan endeksi)

<!-- EK: karar 50 -->
> **Ek (karar 50, 2026-12-18):** Bu rapordaki üç market biçimi (indirim, süpermarket, mahalle market) **tanım hatası nedeniyle yanıltıcıdır (A101, ŞOK, BİM mahalle market etiketli)**. Faz 5'ten itibaren tek "Market" endeksi geçerlidir: `reports/model-faz5-market-tek.md`. Kafe-restoran, ticari ofis ve yazılım ofisi bölümleri etkilenmez. Aşağıdaki metin değiştirilmedi. Bu dosyadaki karar 48 sınırlılık cümlesi ("altı endeksin hiçbiri") eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir (`reports/geriye-test-market-tek.md`).
<!-- /EK -->

Ajan: model-ajani. Görev: `tasks/faz5-endeks.md`. Denetim: degerlendirici (bekliyor). Bu rapor yalnızca sonuçları ve ölçümleri aktarır; sonucun yeterli olup olmadığına değerlendirici ve kullanıcı karar verir.

**Ne değildir:** endeks göreli bir sıralama ölçüsüdür (aday hücreler içinde yüzdelik, 0-100). Ciro, satış veya gerçek yaya sayısı değildir. Ağırlıklar kalibre edilmemiştir; Kafe-restoran, ticari ofis ve yazılım ofisi ağırlıkları kullanıcının **geçici onayındadır** (karar 11), market ağırlıkları onaylıdır. Kümeleşme eşiği T kullanıcı seçene kadar **kesinleşmemiştir**; ana çalıştırmadaki 75. yüzdelik yalnızca "varsayılan başlangıç" değeridir (karar 12). Ağırlıklar ve eşik bu adımda değiştirilmedi.

**Karar 28 güncellemesi (2026-12-10, Adım 5.3c; görev `tasks/faz5-endeks-form.md`):** kullanıcı kümeleşme formunu seçti: ticari ofis ve yazılım ofisi D (log(1 + x)), kafe-restoran C (plato, T = sayımı > 0 olan aday hücrelerde p75, "varsayılan eşik"). Endeks bu formlarla yeniden üretildi; ağırlıklar ve market çıktıları değişmedi. **Güncel sonuçlar Bölüm 9'dadır.** Bölüm 2 (tanı ve form karşılaştırması) karar öncesi durumu anlatır; Bölüm 3, 4, 5 ve 8'deki kafe-restoran, ticari ofis ve yazılım ofisi sayıları A formuna (karar 28 öncesi) aittir ve Bölüm 9 ile yer değiştirmiştir. Kullanıcı inceleme raporları: `reports/endeks-kafe-esik-duyarlilik-istanbul.md`, `reports/endeks-ilk20-ilceler-istanbul.md`.

## Girdi, çıktı, yöntem özeti

- Aday = `aday_f5` (18.071 hücre, karar 24); yüzdelik normalizasyon aday kümesi içinde. Özellik değerleri il dışı hücrelerin nüfus/POI'sini de içerir (karar 21).
- Girdiler: `models/profiller/*.json` (durum: market `onayli`, diğer üçü `gecici_onay`; başka durumda araç hata verir), `features/h3_ozellikler_istanbul.parquet`, `features/kategori_10dk_istanbul.parquet`, `data/islenmis/ilce_kapsam_istanbul.csv`; ilçe Türkçe adları HDX COD-AB `adm2_name1` alanından (kaynaktaki i/ı kodlama kusuru `tools/endeks_calistir.py` içinde düzeltilir; 39 ad elle denetlendi; `Gazi Osmanpaşa` kaynak yazımıdır).
- İşaret: `+` yüzdelik; `-` 1 − yüzdelik; `kumelesme` profildeki `kumelesme_form`'a göre dönüştürülür, sonra yüzdelik (karar 28: kafe C_plato g(x) = min(x, T); ofis ve yazılım D_log1p g(x) = log(1 + x)). Bölüm 2'deki tanı A formu içindir: g(x) = x (x ≤ T), g(x) = 2T − x (x > T). Endeks = 100 × yüzdelik(ağırlıklı toplam). Sıra 1 = en yüksek endeks; bağlarda en küçük sıra.
- Sıra aralığı: `agirlik_oynat`, 1000 deneme, çarpan U(0,8; 1,2), seed 20261208; her hücre için sıra p5/p50/p95, `p_ilk10`, `p_ilk20`, `ayirt_edilemez` (ilk 20 için).
- Araçlar: `tools/endeks.py`, `tools/endeks_calistir.py` (`--sehir` zorunlu), testler `tests/test_endeks.py` (50 test; Bölüm 9.2 ve 9.10). Komutlar: `python tools/endeks_calistir.py --sehir istanbul` (ana endeks); `python tools/endeks_calistir.py --sehir istanbul --form-karsilastir` (yalnızca tanı ve form karşılaştırması; ana çıktılara yazmaz, çıktı `models/endeks_form_karsilastirma_istanbul.json`). Tam test paketi: 328 geçti (karar 28 adımından önce 308: önceki 278 + 30; karar 28 adımında +14 = 322; Adım 5.3d'de +6 = 328).
- Çıktılar (git dışı özellik dosyaları): `features/endeks_istanbul_<is_turu>.parquet` (market: `endeks_istanbul_market_<format>.parquet`), `models/endeks_ozet_istanbul.json`, `reports/endeks_hist_istanbul_*.png`. Faz 2 `models/skor_*` ve `features/firsat_skoru.parquet` dahil mevcut veri/özellik/model dosyalarının üzerine yazılmadı. Karar 28 adımında kafe, ofis ve yazılım endeks parquet'leri, özet JSON ve ilgili PNG'ler yeni formlarla yeniden yazıldı (market parquet'leri birebir aynı kaldı: Bölüm 9.3).

## 1. Bileşen ve sütun eşlemesi (profilden kodla çözüldü)

`veri_durumu == mevcut` bileşen, profil `tanim` metninin ilk simgesinden `h3_ozellikler` sütununa; `uretilecek` bileşen `kat10_<is_turu>_<bilesen_ad>` sütununa eşlendi. Market formatları profil tanımındaki `formatlar` listesinden okundu. Ağırlıklar profildedir, burada yalnızca aktarıldı.

**Market, indirim formatı** (profil durumu: `onayli`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| nufus | `nufus_10dk` | mevcut | + | 0,35 | gerekceli |
| isik | `isik` | mevcut | + | 0,15 | gerekceli |
| poi | `poi_10dk` | mevcut | + | 0,10 | gerekceli |
| rakip | `rakip_10dk_indirim` | mevcut | - | 0,15 | gerekceli |
| cekim | `cekim_indirim_a18` | mevcut | + | 0,25 | gerekceli |

**Market, süpermarket formatı** (profil durumu: `onayli`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| nufus | `nufus_10dk` | mevcut | + | 0,35 | gerekceli |
| isik | `isik` | mevcut | + | 0,15 | gerekceli |
| poi | `poi_10dk` | mevcut | + | 0,10 | gerekceli |
| rakip | `rakip_10dk_supermarket` | mevcut | - | 0,15 | gerekceli |
| cekim | `cekim_supermarket_a18` | mevcut | + | 0,25 | gerekceli |

**Market, mahalle market formatı** (profil durumu: `onayli`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| nufus | `nufus_10dk` | mevcut | + | 0,35 | gerekceli |
| isik | `isik` | mevcut | + | 0,15 | gerekceli |
| poi | `poi_10dk` | mevcut | + | 0,10 | gerekceli |
| rakip | `rakip_10dk_mahalle_market` | mevcut | - | 0,15 | gerekceli |
| cekim | `cekim_mahalle_market_a18` | mevcut | + | 0,25 | gerekceli |

**Kafe-restoran** (profil durumu: `gecici_onay`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| ofis_okul_yogunlugu | `kat10_kafe_restoran_ofis_okul_yogunlugu` | uretilecek | + | 0,25 | varsayilan |
| nufus | `nufus_10dk` | mevcut | + | 0,20 | varsayilan |
| isik | `isik` | mevcut | + | 0,10 | varsayilan |
| ulasim | `kat10_kafe_restoran_ulasim` | uretilecek | + | 0,10 | varsayilan |
| cekim_noktalari | `kat10_kafe_restoran_cekim_noktalari` | uretilecek | + | 0,10 | varsayilan |
| kumelesme | `kat10_kafe_restoran_kumelesme` | uretilecek | kumelesme | 0,25 | varsayilan |

**Ticari ofis** (profil durumu: `gecici_onay`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| ofis_yogunlugu | `kat10_ticari_ofis_ofis_yogunlugu` | uretilecek | kumelesme | 0,30 | varsayilan |
| ulasim | `kat10_ticari_ofis_ulasim` | uretilecek | + | 0,20 | varsayilan |
| nufus | `nufus_10dk` | mevcut | + | 0,15 | varsayilan |
| poi | `poi_10dk` | mevcut | + | 0,15 | varsayilan |
| isik | `isik` | mevcut | + | 0,10 | varsayilan |
| okul_universite | `kat10_ticari_ofis_okul_universite` | uretilecek | + | 0,10 | varsayilan |

**Yazılım ofisi** (profil durumu: `gecici_onay`)

| Bileşen | Sütun | Tür | İşaret | Ağırlık | Ağırlık durumu |
|---|---|---|---|---|---|
| sektor_kumesi | `kat10_yazilim_ofisi_sektor_kumesi` | uretilecek | kumelesme | 0,25 | varsayilan |
| universite | `kat10_yazilim_ofisi_universite` | uretilecek | + | 0,15 | varsayilan |
| diger_ofisler | `kat10_yazilim_ofisi_diger_ofisler` | uretilecek | + | 0,15 | varsayilan |
| ulasim | `kat10_yazilim_ofisi_ulasim` | uretilecek | + | 0,15 | varsayilan |
| kafe_ortak_calisma | `kat10_yazilim_ofisi_kafe_ortak_calisma` | uretilecek | + | 0,10 | varsayilan |
| nufus | `nufus_10dk` | mevcut | + | 0,10 | varsayilan |
| isik | `isik` | mevcut | + | 0,10 | varsayilan |

## 2. Kümeleşme bileşeni: T adayları, tanı ve form karşılaştırması (karar 12; karar öncesi tanı, A formu)

> Karar 28 ile kapandı: kafe C, ofis ve yazılım D seçildi. Bu bölüm seçimden önceki ölçümleri (A formu) olduğu gibi korur; güncel sonuçlar Bölüm 9'dadır.

### 2.1 T adayları

T adayları, kümeleşme bileşeninin `kat10_*` sayımının aday hücrelerdeki 50., 75., 90., 95. yüzdelikleridir (doğrusal aradeğer). Sayımlar tam sayı ve seyrek olduğundan düşük yüzdeliklerde T küçük tam sayıya çöker. **75. yüzdelik ana çalıştırmada "varsayılan başlangıç"tır; eşik kesinleşmemiştir, seçim kullanıcıdadır.** Ana çalıştırma ile örtüşme: ana çalıştırmanın ilk 20'si ile ilgili T'nin ilk 20'sinin kesişimi / 20. Spearman aday hücrelerin tamamı üzerindedir.

**Kafe-restoran** (kümeleşme bileşeni: `kat10_kafe_restoran_kumelesme`)

| Yüzdelik | T | Aday hücrelerde x ≤ T oranı | İlk 20 örtüşmesi (ana ile) | Spearman (ana ile) | İlk 20'de sayım = T olan hücre | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| p50 | 2,0 | 0,538 | 0,10 | 0,9214 | 9/20 | Sancaktepe 5, Küçükçekmece 2, Maltepe 2, Sultanbeyli 2, Üsküdar 2, Avcılar 1, Başakşehir 1, Esenyurt 1, Güngören 1, Sarıyer 1, Tuzla 1, Zeytinburnu 1 |
| p75 (varsayılan başlangıç) | 18,0 | 0,754 | 1,00 | 1,0000 | 3/20 | Güngören 4, Bağcılar 3, Eyüpsultan 3, Maltepe 2, Zeytinburnu 2, Bahçelievler 1, Bayrampaşa 1, Esenler 1, Kağıthane 1, Küçükçekmece 1, Üsküdar 1 |
| p90 | 55,0 | 0,901 | 0,00 | 0,9546 | 1/20 | Güngören 8, Bahçelievler 3, Bayrampaşa 3, Esenler 1, Eyüpsultan 1, Kağıthane 1, Maltepe 1, Zeytinburnu 1, Şişli 1 |
| p95 | 87,0 | 0,950 | 0,00 | 0,9495 | 2/20 | Bayrampaşa 4, Esenyurt 4, Kağıthane 3, Şişli 3, Bahçelievler 2, Bağcılar 1, Fatih 1, Gazi Osmanpaşa 1, Maltepe 1 |

**Ticari ofis** (kümeleşme bileşeni: `kat10_ticari_ofis_ofis_yogunlugu`)

| Yüzdelik | T | Aday hücrelerde x ≤ T oranı | İlk 20 örtüşmesi (ana ile) | Spearman (ana ile) | İlk 20'de sayım = T olan hücre | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| p50 | 0,0 (T = 0: dönüşüm yalnızca sayımı sıfır olan hücreleri en üste koyar) | 0,747 | 0,00 | 0,9074 | 20/20 | Bağcılar 4, Küçükçekmece 4, Esenler 3, Güngören 3, Bahçelievler 2, Fatih 2, Bayrampaşa 1, Ümraniye 1 |
| p75 (varsayılan başlangıç) | 1,0 | 0,848 | 1,00 | 1,0000 | 20/20 | Esenler 6, Bağcılar 5, Pendik 4, Fatih 2, Küçükçekmece 2, Zeytinburnu 1 |
| p90 | 3,0 | 0,920 | 0,00 | 0,9690 | 14/20 | Fatih 4, Bahçelievler 3, Bayrampaşa 3, Gazi Osmanpaşa 3, Küçükçekmece 3, Esenyurt 1, Eyüpsultan 1, Zeytinburnu 1, Üsküdar 1 |
| p95 | 5,0 | 0,950 | 0,00 | 0,9597 | 11/20 | Fatih 12, Ümraniye 3, Gazi Osmanpaşa 2, Küçükçekmece 2, Beylikdüzü 1 |

**Yazılım ofisi** (kümeleşme bileşeni: `kat10_yazilim_ofisi_sektor_kumesi`)

| Yüzdelik | T | Aday hücrelerde x ≤ T oranı | İlk 20 örtüşmesi (ana ile) | Spearman (ana ile) | İlk 20'de sayım = T olan hücre | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| p50 | 0,0 (T = 0: dönüşüm yalnızca sayımı sıfır olan hücreleri en üste koyar) | 0,715 | 0,00 | 0,9327 | 20/20 | Zeytinburnu 10, Beyoğlu 3, Pendik 3, Bayrampaşa 2, Esenler 1, Fatih 1 |
| p75 (varsayılan başlangıç) | 1,0 | 0,805 | 1,00 | 1,0000 | 20/20 | Fatih 6, Zeytinburnu 4, Bayrampaşa 3, Pendik 3, Bahçelievler 1, Beyoğlu 1, Eyüpsultan 1, Güngören 1 |
| p90 | 4,0 | 0,908 | 0,00 | 0,9719 | 11/20 | Fatih 11, Küçükçekmece 3, Maltepe 3, Gazi Osmanpaşa 2, Bayrampaşa 1 |
| p95 | 9,0 | 0,952 | 0,00 | 0,9684 | 3/20 | Fatih 16, Maltepe 2, Beyoğlu 1, Şişli 1 |

Not: T = 0 adayında g(x) sıfırdan büyük her sayımı aşağı iter; bu durum tepe noktasının "hiç yok" olması demektir ve profilin kümeleşme tarifinin (eşiğe kadar artı) amacına uymayabilir. Tüm hücrelerde sıra benzerliği (Spearman) yüksek kalırken ilk 20 listesinin T'ye göre değiştiği tabloda görülmektedir; Bölüm 2.2 ve 2.3 nedenini sayılarla gösterir.

### 2.2 Tanı tablosu: kümeleşme bileşeni sayıma göre nasıl davranıyor

Bu bölüm yalnızca ölçümdür (`models/endeks_form_karsilastirma_istanbul.json`, `python tools/endeks_calistir.py --sehir istanbul --form-karsilastir`). Ana çalıştırma ve ağırlıklar değişmedi. "Normalize" = kümeleşme bileşeninin yüzdelik değeri (0-1; bileşenin endekse katkısı = ağırlık × bu değer). "En yoğun %1" = kümeleşme sayımı en yüksek 181 hücre (aday hücrelerin %1'i; bağlarda hücre sırası); "sıra" ilgili T ile hesaplanan endeks sırasıdır (1 = en yüksek, toplam 18.071).

#### Kafe-restoran (`kat10_kafe_restoran_kumelesme`, ağırlık 0,25)

Aday hücrelerde sayım dağılımı (n = 18.071): sayımı 0 olan 6.945 hücre (%38,4); x=0: %38,4; x=1: %10,0; x=2: %5,4; x=3: %3,5; x=4: %2,5; x=5: %1,7; x=6: %1,8; x=7: %1,3; x=8: %1,4; x=9: %1,3. Yüzdelikler: p50 = 2, p75 = 18, p90 = 55, p95 = 87, p99 = 204; en büyük sayım 873. Sayımı > 0 olan 11.126 hücrede p75 = 36.

Sayım → normalize bileşen değeri (her aday T için; sütun başlığı = T):

| Sayım (x) | Hücre | T = 2 (p50) | T = 18 (p75) | T = 55 (p90) | T = 87 (p95) |
|---|---|---|---|---|---|
| 0 | 6.945 | 0,607 | 0,347 | 0,223 | 0,206 |
| 1 | 1.802 | 0,878 | 0,593 | 0,466 | 0,448 |
| 2 | 984 | 0,973 | 0,674 | 0,543 | 0,525 |
| 3 | 626 | 0,878 | 0,722 | 0,588 | 0,570 |
| 4 | 452 | 0,607 | 0,756 | 0,619 | 0,600 |
| 5 | 301 | 0,394 | 0,781 | 0,641 | 0,621 |
| 6 | 317 | 0,376 | 0,802 | 0,658 | 0,638 |
| 7 | 239 | 0,361 | 0,822 | 0,675 | 0,653 |
| 8 | 252 | 0,347 | 0,841 | 0,689 | 0,667 |
| 9 | 234 | 0,334 | 0,860 | 0,703 | 0,681 |
| 204 | 2 | 0,010 | 0,010 | 0,010 | 0,010 |
| 873 | 2 | 0,000 | 0,000 | 0,000 | 0,000 |
| x = 2T (satır başına T'ye göre) | x=4: 452 hücre, normalize 0,607 | x=36: 68 hücre, normalize 0,347 | x=110: 11 hücre, normalize 0,223 | x=174: 2 hücre, normalize 0,206 | |

| T | x = T hücre (aday payı) | İlk 20 / 100 / 500'de x = T | En yoğun %1: sıra ortancası (en iyi sıra) | En yüksek sayımlı 10 hücrenin sırası (min–maks) | g(0) = g(2T) normalize | x = 2T hücre | x > 2T hücre (en yüksek normalize; sıra ortancası) |
|---|---|---|---|---|---|---|---|
| 2 (p50) | 984 (%5,4) | 9 / 30 / 51 | 629 (102) | 131–1.228 | 0,607 | 452 | 7.262 (0,394; 4.316) |
| 18 (p75, varsayılan başlangıç) | 132 (%0,7) | 3 / 8 / 28 | 3.001 (2.244) | 2.298–3.676 | 0,347 | 68 | 2.771 (0,152; 4.757) |
| 55 (p90) | 44 (%0,2) | 1 / 5 / 12 | 4.428 (3.880) | 3.917–4.907 | 0,223 | 11 | 551 (0,030; 4.804) |
| 87 (p95) | 17 (%0,1) | 2 / 2 / 5 | 4.588 (4.081) | 4.127–4.969 | 0,206 | 2 | 243 (0,013; 4.636) |

Ölçülen bulgular (T = 18, varsayılan başlangıç): (1) g(0) ile g(2T) eşit olduğundan sayımı 0 olan hücreler ile sayımı 36 olan 68 hücre kümeleşme bileşeninde aynı değeri (0,347) alır; sayımı > 36 olan 2.771 hücrenin bileşen değeri en çok 0,152, yani sayımı 0 olan hücrelerden daha düşüktür. (2) Sayımı en yüksek 10 hücre 2.298–3.676. sıradadır; en yoğun %1'in sıra ortancası 3.001 (%16,6 konumu), en iyi sırası 2.244. (3) x = T olan 132 hücre bir bağ grubudur; ilk 20'nin 3, ilk 100'ün 8, ilk 500'ün 28 hücresi x = T'dir.

Bu profilde sayım 0 olan hücre 0,347, sayımı 9 olan 0,860; sayımı en yüksek %1 hücre %16,6 konumuna iniyor.

#### Ticari ofis (`kat10_ticari_ofis_ofis_yogunlugu`, ağırlık 0,30)

Aday hücrelerde sayım dağılımı (n = 18.071): sayımı 0 olan 13.502 hücre (%74,7); x=0: %74,7; x=1: %10,0; x=2: %4,6; x=3: %2,6; x=4: %1,9; x=5: %1,2; x=6: %1,0; x=7: %0,9; x=8: %0,5; x=9: %0,4. Yüzdelikler: p50 = 0, p75 = 1, p90 = 3, p95 = 5, p99 = 15; en büyük sayım 45. Sayımı > 0 olan 4.569 hücrede p75 = 4.

Sayım → normalize bileşen değeri (her aday T için; sütun başlığı = T):

| Sayım (x) | Hücre | T = 0 (p50) | T = 1 (p75) | T = 3 (p90) | T = 5 (p95) |
|---|---|---|---|---|---|
| 0 | 13.502 | 0,626 | 0,503 | 0,418 | 0,394 |
| 1 | 1.814 | 0,203 | 0,950 | 0,853 | 0,821 |
| 2 | 830 | 0,129 | 0,503 | 0,941 | 0,899 |
| 3 | 476 | 0,093 | 0,093 | 0,987 | 0,942 |
| 4 | 337 | 0,071 | 0,071 | 0,941 | 0,974 |
| 5 | 210 | 0,056 | 0,056 | 0,853 | 0,994 |
| 6 | 185 | 0,045 | 0,045 | 0,418 | 0,974 |
| 7 | 163 | 0,035 | 0,035 | 0,035 | 0,942 |
| 8 | 91 | 0,028 | 0,028 | 0,028 | 0,899 |
| 9 | 71 | 0,024 | 0,024 | 0,024 | 0,821 |
| 15 | 23 | 0,010 | 0,010 | 0,010 | 0,010 |
| 45 | 1 | 0,000 | 0,000 | 0,000 | 0,000 |
| x = 2T (satır başına T'ye göre) | x=0: 13.502 hücre, normalize 0,626 | x=2: 830 hücre, normalize 0,503 | x=6: 185 hücre, normalize 0,418 | x=10: 52 hücre, normalize 0,394 | |

| T | x = T hücre (aday payı) | İlk 20 / 100 / 500'de x = T | En yoğun %1: sıra ortancası (en iyi sıra) | En yüksek sayımlı 10 hücrenin sırası (min–maks) | g(0) = g(2T) normalize | x = 2T hücre | x > 2T hücre (en yüksek normalize; sıra ortancası) |
|---|---|---|---|---|---|---|---|
| 0 (p50) | 13.502 (%74,7) | 20 / 100 / 494 | 2.184 (1.103) | 1.246–5.134 | 0,626 | 13.502 | 4.569 (0,203; 5.212) |
| 1 (p75, varsayılan başlangıç) | 1.814 (%10,0) | 20 / 100 / 492 | 3.367 (2.344) | 2.462–5.781 | 0,503 | 830 | 1.925 (0,093; 4.638) |
| 3 (p90) | 476 (%2,6) | 14 / 50 / 142 | 4.201 (3.488) | 3.574–5.906 | 0,418 | 185 | 717 (0,035; 4.755) |
| 5 (p95) | 210 (%1,2) | 11 / 34 / 91 | 4.418 (3.802) | 3.872–5.917 | 0,394 | 52 | 340 (0,017; 4.699) |

Ölçülen bulgular (T = 1, varsayılan başlangıç): (1) g(0) ile g(2T) eşit olduğundan sayımı 0 olan hücreler ile sayımı 2 olan 830 hücre kümeleşme bileşeninde aynı değeri (0,503) alır; sayımı > 2 olan 1.925 hücrenin bileşen değeri en çok 0,093, yani sayımı 0 olan hücrelerden daha düşüktür. (2) Sayımı en yüksek 10 hücre 2.462–5.781. sıradadır; en yoğun %1'in sıra ortancası 3.367 (%18,6 konumu), en iyi sırası 2.344. (3) x = T olan 1.814 hücre bir bağ grubudur; ilk 20'nin 20, ilk 100'ün 100, ilk 500'ün 492 hücresi x = T'dir.

Bu profilde T = 1 iken kümeleşme bileşeni fiilen "10 dk içinde tam 1 POI var mı" göstergesine dönüşüyor: x = 1 hücreleri 0,950, sayımı 0 olanlar 0,503, sayımı 3 olanlar 0,093 alır. T = 0 (p50) iken ise tepe sıfırdadır: sayımı 0 olan 13.502 hücre en yüksek değeri, sayımı pozitif olan her hücre ise daha düşük değeri alır.

#### Yazılım ofisi (`kat10_yazilim_ofisi_sektor_kumesi`, ağırlık 0,25)

Aday hücrelerde sayım dağılımı (n = 18.071): sayımı 0 olan 12.912 hücre (%71,5); x=0: %71,5; x=1: %9,1; x=2: %4,9; x=3: %3,2; x=4: %2,2; x=5: %1,5; x=6: %1,0; x=7: %0,7; x=8: %0,7; x=9: %0,5. Yüzdelikler: p50 = 0, p75 = 1, p90 = 4, p95 = 9, p99 = 28; en büyük sayım 108. Sayımı > 0 olan 5.159 hücrede p75 = 6.

Sayım → normalize bileşen değeri (her aday T için; sütun başlığı = T):

| Sayım (x) | Hücre | T = 0 (p50) | T = 1 (p75) | T = 4 (p90) | T = 9 (p95) |
|---|---|---|---|---|---|
| 0 | 12.912 | 0,643 | 0,527 | 0,413 | 0,378 |
| 1 | 1.639 | 0,240 | 0,955 | 0,823 | 0,783 |
| 2 | 889 | 0,170 | 0,527 | 0,902 | 0,854 |
| 3 | 580 | 0,130 | 0,130 | 0,955 | 0,897 |
| 4 | 396 | 0,103 | 0,103 | 0,989 | 0,927 |
| 5 | 264 | 0,084 | 0,084 | 0,955 | 0,948 |
| 6 | 182 | 0,072 | 0,072 | 0,902 | 0,964 |
| 7 | 135 | 0,063 | 0,063 | 0,823 | 0,977 |
| 8 | 118 | 0,056 | 0,056 | 0,413 | 0,989 |
| 9 | 97 | 0,050 | 0,050 | 0,050 | 0,997 |
| 28 | 20 | 0,010 | 0,010 | 0,010 | 0,010 |
| 108 | 1 | 0,000 | 0,000 | 0,000 | 0,000 |
| x = 2T (satır başına T'ye göre) | x=0: 12.912 hücre, normalize 0,643 | x=2: 889 hücre, normalize 0,527 | x=8: 118 hücre, normalize 0,413 | x=18: 44 hücre, normalize 0,378 | |

| T | x = T hücre (aday payı) | İlk 20 / 100 / 500'de x = T | En yoğun %1: sıra ortancası (en iyi sıra) | En yüksek sayımlı 10 hücrenin sırası (min–maks) | g(0) = g(2T) normalize | x = 2T hücre | x > 2T hücre (en yüksek normalize; sıra ortancası) |
|---|---|---|---|---|---|---|---|
| 0 (p50) | 12.912 (%71,5) | 20 / 99 / 266 | 1.493 (275) | 310–2.258 | 0,643 | 12.912 | 5.159 (0,240; 3.970) |
| 1 (p75, varsayılan başlangıç) | 1.639 (%9,1) | 20 / 100 / 394 | 2.403 (965) | 1.008–3.296 | 0,527 | 889 | 2.631 (0,130; 3.840) |
| 4 (p90) | 396 (%2,2) | 11 / 44 / 110 | 3.548 (2.379) | 2.425–4.285 | 0,413 | 118 | 956 (0,050; 3.926) |
| 9 (p95) | 97 (%0,5) | 3 / 16 / 38 | 3.811 (2.874) | 2.920–4.425 | 0,378 | 44 | 350 (0,019; 3.895) |

Ölçülen bulgular (T = 1, varsayılan başlangıç): (1) g(0) ile g(2T) eşit olduğundan sayımı 0 olan hücreler ile sayımı 2 olan 889 hücre kümeleşme bileşeninde aynı değeri (0,527) alır; sayımı > 2 olan 2.631 hücrenin bileşen değeri en çok 0,130, yani sayımı 0 olan hücrelerden daha düşüktür. (2) Sayımı en yüksek 10 hücre 1.008–3.296. sıradadır; en yoğun %1'in sıra ortancası 2.403 (%13,3 konumu), en iyi sırası 965. (3) x = T olan 1.639 hücre bir bağ grubudur; ilk 20'nin 20, ilk 100'ün 100, ilk 500'ün 394 hücresi x = T'dir.

Bu profilde T = 1 iken kümeleşme bileşeni fiilen "10 dk içinde tam 1 POI var mı" göstergesine dönüşüyor: x = 1 hücreleri 0,955, sayımı 0 olanlar 0,527, sayımı 3 olanlar 0,130 alır. T = 0 (p50) iken ise tepe sıfırdadır: sayımı 0 olan 12.912 hücre en yüksek değeri, sayımı pozitif olan her hücre ise daha düşük değeri alır.

**Profil gerekçesiyle çelişki (açıkça):** Ticari ofis profili "ofis yoğunluğu kümeleşme olarak olumlu", yazılım profili "sektör kümesi olumlu", kafe-restoran profili "kümeleşme bir noktaya kadar olumlu, doygunlukta olumsuz" der. Ölçülen: ticari ofis ve yazılım ofisinde T = 1 iken 2 sayımlı hücre ile 0 sayımlı hücre eşit bileşen değeri alır ve 3+ sayımlı hücreler 0 sayımlılardan düşük kalır; en yoğun kümeler iner: sayımı en yüksek 10 hücre ticari ofiste 2.462–5.781., yazılım ofisinde 1.008–3.296. sıradadır (18.071 hücre içinde). Bu davranış "ofis/yazılım kümesi olumlu" gerekçesiyle çelişir. T büyütüldüğünde (p90, p95) çelişki kaybolmaz, yalnızca kayar: tepe sağa gittikçe en yoğun hücreler yine tepenin ötesine düşer ve bileşen değerleri sıfıra yaklaşır (tablo). Kafe-restoranda 2T'den sonraki kol "doygunlukta olumsuz" gerekçesine uyar, ancak T'nin yeri tepeyi belirler ve ilk 20 listesi T'ye göre tamamen değişir.

### 2.3 Alternatif kümeleşme formları (yalnızca karşılaştırma; form ve T seçilmedi)

Aynı ağırlıklar, ana dosyalara yazılmadan:

- **A (mevcut):** tepe, g(x) = x (x ≤ T), 2T − x (x > T); T = aday hücrelerde p75. Ödüllendirir: eşiğe kadar artan sayımı. Cezalandırır: eşiği aşan sayımı (2T'den sonra sayımı 0 olandan da düşük).
- **B:** A ile aynı tepe formu; T = yalnızca sayımı > 0 olan aday hücrelerde p75. Sıfır payının T'yi aşağı çekmesini ortadan kaldırır, tepe ve doygunluk kolu kalır.
- **C (plato):** g(x) = min(x, T); T = sayımı > 0 olanlarda p75. Eşiğe kadar artar, sonra düz kalır; kalabalık hücreler cezalandırılmaz ama ek ödül de almaz.
- **D (monoton yumuşak):** g(x) = log(1 + x). Sayı arttıkça artar, artış yavaşlar; doygunluk yoktur, hiçbir hücre cezalandırılmaz.

**Kafe-restoran**

| Form | T | Spearman (A ile, tüm aday) | İlk 20 örtüşmesi (A ile) | En yoğun %1: sıra ortancası (en iyi) | İlk 20'de sayım ortanca (min–maks) | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| A | 18 | 1,0000 | 1,00 | 3.001 (2.244) | 22 (16–31) | Güngören 4, Bağcılar 3, Eyüpsultan 3, Maltepe 2, Zeytinburnu 2, Bahçelievler 1, Bayrampaşa 1, Esenler 1, Kağıthane 1, Küçükçekmece 1, Üsküdar 1 |
| B | 36 | 0,9700 | 0,20 | 4.012 (3.366) | 37,5 (29–46) | Güngören 6, Zeytinburnu 4, Bahçelievler 3, Bağcılar 3, Esenler 1, Kağıthane 1, Maltepe 1, Ümraniye 1 |
| C | 36 | 0,9486 | 0,00 | 208 (1) | 310,5 (190–751) | Fatih 8, Şişli 8, Beyoğlu 4 |
| D | - | 0,9490 | 0,00 | 144 (1) | 325,5 (221–751) | Fatih 9, Şişli 6, Beyoğlu 5 |

Sayım → normalize (form başına):

| Sayım (x) | A | B | C | D |
|---|---|---|---|---|
| 0 | 0,347 | 0,261 | 0,192 | 0,192 |
| 1 | 0,593 | 0,504 | 0,434 | 0,434 |
| 2 | 0,674 | 0,582 | 0,511 | 0,511 |
| 3 | 0,722 | 0,629 | 0,556 | 0,556 |
| 4 | 0,756 | 0,660 | 0,586 | 0,586 |
| 5 | 0,781 | 0,683 | 0,606 | 0,606 |
| 6 | 0,802 | 0,702 | 0,624 | 0,624 |
| 7 | 0,822 | 0,719 | 0,639 | 0,639 |
| 8 | 0,841 | 0,734 | 0,653 | 0,653 |
| 9 | 0,860 | 0,749 | 0,666 | 0,666 |
| 204 | 0,010 | 0,010 | 0,921 | 0,990 |
| 873 | 0,000 | 0,000 | 0,921 | 1,000 |

**Ticari ofis**

| Form | T | Spearman (A ile, tüm aday) | İlk 20 örtüşmesi (A ile) | En yoğun %1: sıra ortancası (en iyi) | İlk 20'de sayım ortanca (min–maks) | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| A | 1 | 1,0000 | 1,00 | 3.367 (2.344) | 1 (1–1) | Esenler 6, Bağcılar 5, Pendik 4, Fatih 2, Küçükçekmece 2, Zeytinburnu 1 |
| B | 4 | 0,9624 | 0,00 | 4.347 (3.699) | 4 (3–5) | Fatih 9, Gazi Osmanpaşa 4, Bahçelievler 3, Bayrampaşa 2, Küçükçekmece 2 |
| C | 4 | 0,9553 | 0,00 | 285 (1) | 12,5 (5–42) | Fatih 11, Beyoğlu 6, Şişli 3 |
| D | - | 0,9554 | 0,00 | 193 (1) | 26,5 (10–43) | Beyoğlu 8, Şişli 8, Fatih 4 |

Sayım → normalize (form başına):

| Sayım (x) | A | B | C | D |
|---|---|---|---|---|
| 0 | 0,503 | 0,402 | 0,374 | 0,374 |
| 1 | 0,950 | 0,833 | 0,797 | 0,797 |
| 2 | 0,503 | 0,915 | 0,871 | 0,871 |
| 3 | 0,093 | 0,962 | 0,907 | 0,907 |
| 4 | 0,071 | 0,991 | 0,960 | 0,929 |
| 5 | 0,056 | 0,962 | 0,960 | 0,944 |
| 6 | 0,045 | 0,915 | 0,960 | 0,955 |
| 7 | 0,035 | 0,833 | 0,960 | 0,965 |
| 8 | 0,028 | 0,402 | 0,960 | 0,972 |
| 9 | 0,024 | 0,024 | 0,960 | 0,976 |
| 15 | 0,010 | 0,010 | 0,960 | 0,990 |
| 45 | 0,000 | 0,000 | 0,960 | 1,000 |

**Yazılım ofisi**

| Form | T | Spearman (A ile, tüm aday) | İlk 20 örtüşmesi (A ile) | En yoğun %1: sıra ortancası (en iyi) | İlk 20'de sayım ortanca (min–maks) | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|---|
| A | 1 | 1,0000 | 1,00 | 2.403 (965) | 1 (1–1) | Fatih 6, Zeytinburnu 4, Bayrampaşa 3, Pendik 3, Bahçelievler 1, Beyoğlu 1, Eyüpsultan 1, Güngören 1 |
| B | 6 | 0,9694 | 0,00 | 3.696 (2.653) | 6 (4–8) | Fatih 15, Maltepe 2, Beyoğlu 1, Kadıköy 1, Küçükçekmece 1 |
| C | 6 | 0,9682 | 0,00 | 494 (2) | 33 (6–108) | Beyoğlu 8, Şişli 8, Fatih 4 |
| D | - | 0,9682 | 0,00 | 396 (1) | 54 (22–108) | Şişli 12, Beyoğlu 7, Beşiktaş 1 |

Sayım → normalize (form başına):

| Sayım (x) | A | B | C | D |
|---|---|---|---|---|
| 0 | 0,527 | 0,394 | 0,357 | 0,357 |
| 1 | 0,955 | 0,800 | 0,760 | 0,760 |
| 2 | 0,527 | 0,875 | 0,830 | 0,830 |
| 3 | 0,130 | 0,921 | 0,870 | 0,870 |
| 4 | 0,103 | 0,954 | 0,897 | 0,897 |
| 5 | 0,084 | 0,979 | 0,916 | 0,916 |
| 6 | 0,072 | 0,995 | 0,962 | 0,928 |
| 7 | 0,063 | 0,979 | 0,962 | 0,937 |
| 8 | 0,056 | 0,954 | 0,962 | 0,944 |
| 9 | 0,050 | 0,921 | 0,962 | 0,950 |
| 28 | 0,010 | 0,010 | 0,962 | 0,990 |
| 108 | 0,000 | 0,000 | 0,962 | 1,000 |

C formunda sayımı T'ye eşit veya büyük olan tüm hücreler aynı bileşen değerini alır (bağ grubu): Kafe-restoran T = 36: sayımı ≥ 36 olan 2.839 hücre; Ticari ofis T = 4: sayımı ≥ 4 olan 1.449 hücre; Yazılım ofisi T = 6: sayımı ≥ 6 olan 1.391 hücre. D formunda böyle bir bağ yoktur (sayım ne kadar yüksekse değer o kadar yüksektir).

**Değerlendirme (gözlem; seçim değildir):** Dört form tüm adaylarda benzer genel sıra üretir (A ile Spearman 0,95-0,97, B/C/D) ama ilk 20 listeleri A ile örtüşmez (kafe B: 0,20; diğer tüm B/C/D hücreleri 0,00). Dolayısıyla ilk 20 listesi, kümeleşme formu ve T seçimiyle büyük ölçüde belirleniyor. A ve B kalabalık kümeleri bileşende aşağı iter (en yoğun %1'in sıra ortancası, yukarıdaki form tablolarında ve Bölüm 2.2 tanı tablosunda binlerce sıra), C ve D ise onları üst yüzlere taşır (sıra ortancası 144-494) ve ilk 20 Fatih/Şişli/Beyoğlu'na kayar. C ve D kafe-restoran profilinin "doygunlukta olumsuz" gerekçesini uygulamaz; A ve B ofis/yazılım profillerinin "kümeleşme olumlu" gerekçesiyle çelişir. Bu gözlemlerden hangisinin amaca uyduğu kullanıcı kararıdır.

## 3. Dağılım, histogram ve yoğunlaşma ölçüsü

> Kafe-restoran, ticari ofis ve yazılım ofisi satırları A formudur (karar 28 öncesi); güncel değerler Bölüm 9.4'tedir. Market satırları güncel.

Endeks aday içi yüzdelik olduğu için tanım gereği düzdür (0-100); asıl bilgi ham ağırlıklı toplamın dağılımındadır. Her PNG iki panel içerir: ham ağırlıklı toplam (20. sıra çizgisiyle) ve endeks. Ölçüler yorumsuzdur (ham toplam 0-1 ölçeğindedir).

| Profil | Ham toplam p5 | p50 | p95 | p95 − p5 | İlk 20 aralığı (1. − 20. sıra) | İlk 20 aralığı / (p95 − p5) | 20. − 200. sıra farkı | Benzersiz ham değer | En büyük bağ grubu |
|---|---|---|---|---|---|---|---|---|---|
| Market, indirim formatı | 0,1395 | 0,5012 | 0,8523 | 0,7128 | 0,0055 | 0,0078 | 0,0178 | 17.897 | 2 |
| Market, süpermarket formatı | 0,1439 | 0,5020 | 0,8452 | 0,7013 | 0,0078 | 0,0112 | 0,0274 | 17.887 | 3 |
| Market, mahalle market formatı | 0,1741 | 0,5163 | 0,7792 | 0,6051 | 0,0203 | 0,0336 | 0,0272 | 17.872 | 3 |
| Kafe-restoran | 0,2466 | 0,4765 | 0,8117 | 0,5650 | 0,0362 | 0,0641 | 0,0397 | 17.553 | 3 |
| Ticari ofis | 0,2960 | 0,4732 | 0,7891 | 0,4931 | 0,0235 | 0,0477 | 0,0503 | 17.782 | 3 |
| Yazılım ofisi | 0,3405 | 0,4567 | 0,7474 | 0,4069 | 0,0273 | 0,0671 | 0,0927 | 17.112 | 5 |

- Market, indirim formatı: `reports/endeks_hist_istanbul_market_indirim.png`
- Market, süpermarket formatı: `reports/endeks_hist_istanbul_market_supermarket.png`
- Market, mahalle market formatı: `reports/endeks_hist_istanbul_market_mahalle_market.png`
- Kafe-restoran: `reports/endeks_hist_istanbul_kafe_restoran.png`
- Ticari ofis: `reports/endeks_hist_istanbul_ticari_ofis.png`
- Yazılım ofisi: `reports/endeks_hist_istanbul_yazilim_ofisi.png`

## 4. Sıra aralığı özeti

> Kafe-restoran, ticari ofis ve yazılım ofisi satırları A formudur (karar 28 öncesi); güncel değerler Bölüm 9.5'tedir. Market satırları güncel.

| Profil | Aday | Ayırt edilemez hücre (ilk 20 ve ±%20 oynatma) | İlk 20'den p_ilk20 ≥ 0,5 olan | İlk 20'de sıra aralığı (p95 − p5) ortanca / maks |
|---|---|---|---|---|
| Market, indirim formatı | 18.071 | 19 | 20/20 | 12,00 / 18,00 |
| Market, süpermarket formatı | 18.071 | 18 | 20/20 | 8,50 / 21,05 |
| Market, mahalle market formatı | 18.071 | 26 | 18/20 | 13,00 / 46,05 |
| Kafe-restoran | 18.071 | 19 | 20/20 | 7,00 / 25,00 |
| Ticari ofis | 18.071 | 6 | 20/20 | 3,00 / 8,00 |
| Yazılım ofisi | 18.071 | 6 | 20/20 | 3,00 / 7,00 |

## 5. Duyarlılık taraması (karar 11: geçici onaylı üç profil için zorunlu; market bilgi)

> Kafe-restoran, ticari ofis ve yazılım ofisi tabloları A formudur (karar 28 öncesi); güncel değerler Bölüm 9.6'dadır. Market tabloları güncel.

(a) Geniş oynatma: her ağırlık U(0,5; 1,5) ile çarpılıp toplam 1'e normalize, 1.000 deneme, seed 20261208; her denemede ana ham skorla Spearman ve ilk 20 örtüşmesi (ana T = p75 varsayılan başlangıç). (b) Bileşen-çıkar: her bileşen tek tek çıkarılır, kalan ağırlıklar 1'e normalize edilir.

**(a) Geniş oynatma**

| Profil | Spearman min | p5 | ortanca | İlk 20 korunan hücre min | p5 | ortanca | ortalama | maks |
|---|---|---|---|---|---|---|---|---|
| Market, indirim formatı | 0,9945 | 0,9975 | 0,9991 | 9,00 | 12,00 | 15,00 | 14,74 | 20,00 |
| Market, süpermarket formatı | 0,9916 | 0,9964 | 0,9988 | 12,00 | 13,00 | 16,00 | 15,92 | 20,00 |
| Market, mahalle market formatı | 0,9620 | 0,9890 | 0,9976 | 1,00 | 1,00 | 14,00 | 12,83 | 19,00 |
| Kafe-restoran | 0,9463 | 0,9808 | 0,9951 | 10,00 | 12,00 | 15,00 | 15,18 | 20,00 |
| Ticari ofis | 0,9534 | 0,9864 | 0,9961 | 15,00 | 17,00 | 18,00 | 18,32 | 20,00 |
| Yazılım ofisi | 0,9584 | 0,9865 | 0,9953 | 14,00 | 16,00 | 18,00 | 18,04 | 20,00 |

**(b) Bileşen-çıkar** (hücre: Spearman / ilk 20 örtüşmesi)

Market, indirim formatı

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| nufus | 0,9902 | 0,15 |
| isik | 0,9967 | 0,15 |
| poi | 0,9988 | 0,45 |
| rakip | 0,9970 | 0,95 |
| cekim | 0,9938 | 0,45 |

Market, süpermarket formatı

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| nufus | 0,9869 | 0,30 |
| isik | 0,9965 | 0,45 |
| poi | 0,9987 | 0,70 |
| rakip | 0,9946 | 0,95 |
| cekim | 0,9934 | 0,55 |

Market, mahalle market formatı

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| nufus | 0,9573 | 0,00 |
| isik | 0,9936 | 0,25 |
| poi | 0,9968 | 0,35 |
| rakip | 0,9927 | 0,40 |
| cekim | 0,9766 | 0,80 |

Kafe-restoran

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| ofis_okul_yogunlugu | 0,9736 | 0,30 |
| nufus | 0,9854 | 0,50 |
| isik | 0,9954 | 0,70 |
| ulasim | 0,9959 | 0,40 |
| cekim_noktalari | 0,9952 | 0,70 |
| kumelesme | 0,9440 | 0,00 |

Ticari ofis

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| ofis_yogunlugu | 0,9618 | 0,00 |
| ulasim | 0,9859 | 0,70 |
| nufus | 0,9915 | 0,70 |
| poi | 0,9886 | 0,90 |
| isik | 0,9944 | 0,80 |
| okul_universite | 0,9947 | 0,85 |

Yazılım ofisi

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| sektor_kumesi | 0,9731 | 0,00 |
| universite | 0,9874 | 0,75 |
| diger_ofisler | 0,9891 | 0,75 |
| ulasim | 0,9926 | 0,70 |
| kafe_ortak_calisma | 0,9923 | 0,90 |
| nufus | 0,9909 | 0,90 |
| isik | 0,9879 | 0,85 |

## 6. Profil içi bileşen Spearman matrisi (ham sütunlar, aday hücreler)

Çift ağırlık/bilgi tekrarı kontrolü; 0,9'u aşan çiftler listelenir. Ağırlık değiştirilmedi (kullanıcı kararı).

**Market, indirim formatı**

| | nufus | isik | poi | rakip | cekim |
|---|---|---|---|---|---|
| nufus | 1,00 | 0,90 | 0,94 | 0,30 | 0,94 |
| isik | 0,90 | 1,00 | 0,89 | 0,28 | 0,87 |
| poi | 0,94 | 0,89 | 1,00 | 0,31 | 0,87 |
| rakip | 0,30 | 0,28 | 0,31 | 1,00 | 0,19 |
| cekim | 0,94 | 0,87 | 0,87 | 0,19 | 1,00 |

0,9'u aşan çiftler: nufus – isik (0,900; `nufus_10dk`, `isik`); nufus – poi (0,935; `nufus_10dk`, `poi_10dk`); nufus – cekim (0,937; `nufus_10dk`, `cekim_indirim_a18`)

**Market, süpermarket formatı**

| | nufus | isik | poi | rakip | cekim |
|---|---|---|---|---|---|
| nufus | 1,00 | 0,90 | 0,94 | 0,41 | 0,93 |
| isik | 0,90 | 1,00 | 0,89 | 0,37 | 0,87 |
| poi | 0,94 | 0,89 | 1,00 | 0,40 | 0,87 |
| rakip | 0,41 | 0,37 | 0,40 | 1,00 | 0,27 |
| cekim | 0,93 | 0,87 | 0,87 | 0,27 | 1,00 |

0,9'u aşan çiftler: nufus – isik (0,900; `nufus_10dk`, `isik`); nufus – poi (0,935; `nufus_10dk`, `poi_10dk`); nufus – cekim (0,930; `nufus_10dk`, `cekim_supermarket_a18`)

**Market, mahalle market formatı**

| | nufus | isik | poi | rakip | cekim |
|---|---|---|---|---|---|
| nufus | 1,00 | 0,90 | 0,94 | 0,87 | 0,81 |
| isik | 0,90 | 1,00 | 0,89 | 0,79 | 0,76 |
| poi | 0,94 | 0,89 | 1,00 | 0,87 | 0,70 |
| rakip | 0,87 | 0,79 | 0,87 | 1,00 | 0,57 |
| cekim | 0,81 | 0,76 | 0,70 | 0,57 | 1,00 |

0,9'u aşan çiftler: nufus – isik (0,900; `nufus_10dk`, `isik`); nufus – poi (0,935; `nufus_10dk`, `poi_10dk`)

**Kafe-restoran**

| | ofis_okul_yogunlugu | nufus | isik | ulasim | cekim_noktalari | kumelesme |
|---|---|---|---|---|---|---|
| ofis_okul_yogunlugu | 1,00 | 0,78 | 0,76 | 0,53 | 0,75 | 0,81 |
| nufus | 0,78 | 1,00 | 0,90 | 0,48 | 0,79 | 0,86 |
| isik | 0,76 | 0,90 | 1,00 | 0,50 | 0,73 | 0,82 |
| ulasim | 0,53 | 0,48 | 0,50 | 1,00 | 0,50 | 0,52 |
| cekim_noktalari | 0,75 | 0,79 | 0,73 | 0,50 | 1,00 | 0,83 |
| kumelesme | 0,81 | 0,86 | 0,82 | 0,52 | 0,83 | 1,00 |

0,9'u aşan çiftler: nufus – isik (0,900; `nufus_10dk`, `isik`)

**Ticari ofis**

| | ofis_yogunlugu | ulasim | nufus | poi | isik | okul_universite |
|---|---|---|---|---|---|---|
| ofis_yogunlugu | 1,00 | 0,48 | 0,62 | 0,68 | 0,63 | 0,62 |
| ulasim | 0,48 | 1,00 | 0,48 | 0,52 | 0,50 | 0,50 |
| nufus | 0,62 | 0,48 | 1,00 | 0,94 | 0,90 | 0,74 |
| poi | 0,68 | 0,52 | 0,94 | 1,00 | 0,89 | 0,77 |
| isik | 0,63 | 0,50 | 0,90 | 0,89 | 1,00 | 0,71 |
| okul_universite | 0,62 | 0,50 | 0,74 | 0,77 | 0,71 | 1,00 |

0,9'u aşan çiftler: nufus – poi (0,935; `nufus_10dk`, `poi_10dk`); nufus – isik (0,900; `nufus_10dk`, `isik`)

**Yazılım ofisi**

| | sektor_kumesi | universite | diger_ofisler | ulasim | kafe_ortak_calisma | nufus | isik |
|---|---|---|---|---|---|---|---|
| sektor_kumesi | 1,00 | 0,63 | 0,70 | 0,49 | 0,72 | 0,66 | 0,67 |
| universite | 0,63 | 1,00 | 0,57 | 0,45 | 0,68 | 0,62 | 0,61 |
| diger_ofisler | 0,70 | 0,57 | 1,00 | 0,48 | 0,66 | 0,62 | 0,63 |
| ulasim | 0,49 | 0,45 | 0,48 | 1,00 | 0,53 | 0,48 | 0,50 |
| kafe_ortak_calisma | 0,72 | 0,68 | 0,66 | 0,53 | 1,00 | 0,83 | 0,81 |
| nufus | 0,66 | 0,62 | 0,62 | 0,48 | 0,83 | 1,00 | 0,90 |
| isik | 0,67 | 0,61 | 0,63 | 0,50 | 0,81 | 0,90 | 1,00 |

0,9'u aşan çiftler: nufus – isik (0,900; `nufus_10dk`, `isik`)

## 7. Faz 2 sağlaması (yalnızca market)

Faz 2 `models/skor_<format>.parquet` (19.405 aday, kural: nüfus > 0) ile bu adımın ham ağırlıklı toplamı ortak hücrelerde karşılaştırıldı. Aday kümesi değiştiği (18.071, karar 24: il içi ve nüfus > 0 veya POI > 0; il dışı ve ilçesiz hücreler çıktı) ve yüzdelik normalizasyon aday içinde yapıldığı için birebir aynı sonuç beklenmez.

| Format | Faz 2 aday | Yeni aday | Ortak hücre | Spearman (ham skor / Faz 2 skor, ortak) | İlk 20 örtüşmesi (h3) |
|---|---|---|---|---|---|
| indirim | 19.405 | 18.071 | 17.823 | 0,99999 | 1,00 |
| supermarket | 19.405 | 18.071 | 17.823 | 0,99998 | 1,00 |
| mahalle_market | 19.405 | 18.071 | 17.823 | 0,99993 | 0,85 |

İki ilk 20 listesi de diğerinin aday kümesinde yer alıyor (20/20).

**Mahalle market ilk 20 farkı (örtüşme 0,85) hücre düzeyinde.** Çıkan (Faz 2'de aday, yeni adayda yok) hücre sayısı: 1.582 (hepsi il dışı veya ilçesiz, yani `adm2_pcode` boş; nüfusu > 0; karar 16/21/24); giren (yeni adayda, Faz 2'de yok): 248 (nüfussuz, POI > 0). Bu hücrelerin hiçbiri iki sıralamanın ilk 100'ünde yoktur (çıkanların Faz 2 sırası ≥ 529; girenlerin yeni sırası ≥ 7.335). Yani fark, listeden çıkan/giren hücrelerden değil, normalizasyon kümesinin değişmesinden gelir. Yüzdelik değer hücrenin değerinin altında kalan hücre sayısına bağlıdır: yeni yüzdelik ≈ (Faz 2 sırası − hücrenin altında kalan çıkan + hücrenin altında kalan giren) / (18.071 − 1). Çıkanların ortanca değeri aday ortancasının üstünde, girenlerinki altındadır: nüfus medyanı çıkanlarda 2227, girenlerde 14, tüm yeni adaylarda 1808; POI medyanı çıkanlarda 37, girenlerde 2, tüm yeni adaylarda 27.

Ortak 17.823 hücrede bileşen yüzdeliğinin ortalama kayması (yeni − Faz 2; normalize bileşen değeri, rakip için 1 − yüzdelik): nufus 0,0029 (min -0,0133, maks 0,0167); isik 0,0034 (min -0,0089, maks 0,0119); poi 0,0026 (min -0,0092, maks 0,0149); rakip 0,0034 (min 0,0000, maks 0,0083); cekim 0,0086 (min 0,0001, maks 0,0129).

İki sıralamada farklı çıkan 6 hücre (yalnızca bir listede olanlar):

| Hücre (h3) | Yeni sıra | Faz 2 sırası | Ham skor yeni / Faz 2 | nufus: Faz 2 → yeni (fark) | isik: Faz 2 → yeni (fark) | poi: Faz 2 → yeni (fark) | rakip: Faz 2 → yeni (fark) | cekim: Faz 2 → yeni (fark) |
|---|---|---|---|---|---|---|---|---|
| `891ec911a8bffff` | 17 | 21 | 0,8444 / 0,8415 | 0,9607 → 0,9578 (−0,0029) | 0,9422 → 0,9394 (−0,0027) | 0,9877 → 0,9871 (−0,0005) | 0,1822 → 0,1905 (+0,0083) | 0,9512 → 0,9639 (+0,0126) |
| `891ec911e47ffff` | 18 | 24 | 0,8436 / 0,8404 | 0,9874 → 0,9865 (−0,0009) | 0,9543 → 0,9523 (−0,0020) | 0,9829 → 0,9820 (−0,0009) | 0,0876 → 0,0933 (+0,0058) | 0,9608 → 0,9732 (+0,0124) |
| `891ec91188fffff` | 19 | 22 | 0,8431 / 0,8413 | 0,9582 → 0,9551 (−0,0031) | 0,8416 → 0,8351 (−0,0065) | 0,9725 → 0,9711 (−0,0014) | 0,2604 → 0,2683 (+0,0080) | 0,9735 → 0,9847 (+0,0112) |
| `891ec9c53bbffff` | 21 | 6 | 0,8428 / 0,8473 | 0,8718 → 0,8623 (−0,0095) | 0,7437 → 0,7352 (−0,0085) | 0,6983 → 0,6904 (−0,0079) | 0,7501 → 0,7509 (+0,0007) | 0,9929 → 0,9963 (+0,0034) |
| `891ec91b677ffff` | 24 | 12 | 0,8425 / 0,8459 | 0,7813 → 0,7687 (−0,0127) | 0,9858 → 0,9854 (−0,0004) | 0,6542 → 0,6485 (−0,0057) | 0,7501 → 0,7509 (+0,0007) | 0,9867 → 0,9929 (+0,0063) |
| `891ec9c53b3ffff` | 44 | 20 | 0,8367 / 0,8421 | 0,8539 → 0,8431 (−0,0108) | 0,7437 → 0,7352 (−0,0085) | 0,6989 → 0,6910 (−0,0079) | 0,7501 → 0,7509 (+0,0007) | 0,9971 → 0,9983 (+0,0013) |

Bu 6 hücrenin ham değerinin altında kalan çıkan / giren hücre sayısı (çıkan toplam 1.582, giren toplam 248); tam sayılar kayma miktarını belirler:

| Hücre (h3) | nufus: çıkan altında / giren altında | isik: çıkan altında / giren altında | poi: çıkan altında / giren altında | rakip: çıkan altında / giren altında | cekim: çıkan altında / giren altında |
|---|---|---|---|---|---|
| `891ec911a8bffff` | 1.582 / 248 | 1.550 / 244 | 1.575 / 248 | 1.481 / 248 | 1.289 / 248 |
| `891ec911e47ffff` | 1.582 / 248 | 1.554 / 244 | 1.575 / 248 | 1.568 / 248 | 1.305 / 248 |
| `891ec91188fffff` | 1.582 / 248 | 1.484 / 244 | 1.571 / 248 | 1.367 / 248 | 1.344 / 248 |
| `891ec9c53bbffff` | 1.582 / 248 | 1.389 / 243 | 1.322 / 248 | 0 / 0 | 1.511 / 248 |
| `891ec91b677ffff` | 1.519 / 248 | 1.568 / 246 | 1.224 / 248 | 0 / 0 | 1.451 / 248 |
| `891ec9c53b3ffff` | 1.582 / 248 | 1.389 / 243 | 1.322 / 248 | 0 / 0 | 1.555 / 248 |

Not: rakip sütununda 0 / 0 gören hücrelerin mahalle market rakip sayısı 0'dır (aday hücrelerin %49,8'i aynı değerde, bağ grubu); bu grubun ortalama sırası çıkan/giren hücrelerin grup içindeki payına göre çok az kayar (ilgili kayma +0,0007).

Yeni sıralamada 16.-24. sıranın ham skor aralığı 0,0025; 20. ve 21. sıra arasındaki ham fark 0,00008. Altı hücrenin ham skoru Faz 2'ye göre -0,0054 ile 0,0033 arasında değişmiştir. Yani aday kümesinin değişmesiyle bileşen yüzdeliklerinde oluşan binde bir ile yüzde bir düzeyindeki kayma, ilk 20 sınırındaki hücreler arasındaki ham farktan büyüktür; ilk 20 sınırı bu formatta ağırlık oynatmasından önce de ince bir kenardır (aynı formatın `ayirt_edilemez` sayısı 26). Faz 2 sırası 6 olan hücre (`891ec9c53bbffff`) yeni listede 21'e inmiş, Faz 2 sırası 12 olan hücre (`891ec91b677ffff`) 24'e, 20 olan hücre (`891ec9c53b3ffff`) 44'e inmiştir; Faz 2'de 22, 21 ve 24. sıradaki üç hücre ilk 20'ye girmiştir.

## 8. İlk 20 tabloları

> Üç market tablosu güncel. Kafe-restoran, ticari ofis ve yazılım ofisi tabloları A formudur (karar 28 öncesi, eski ilk 20); güncel listeler `reports/endeks-ilk20-ilceler-istanbul.md` dosyasındadır (özet: Bölüm 9.8). Bu üç eski tablonun altındaki "T = 1,0 / 18,0 varsayılan başlangıç" ifadeleri A formu içindir.

Sütunlar: sıra aralığı = ±%20 ağırlık oynatmada p5–p95 sırası; en büyük üç katkı = ağırlık × normalize bileşen (rakip için ağırlık × (1 − yüzdelik)). `kısmi` = ilçe analiz dikdörtgeninde kısmen kapsanıyor (karar 17). Endeks ve sıra göreli; hücre = H3 çözünürlük 9.

### Market, indirim formatı

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–5 | 100,00 | Bağcılar | 41,03800 | 28,86103 | nufus 0,349; cekim 0,244; isik 0,139 | hayır |
| 2 | 1–4 | 99,99 | Bağcılar | 41,03835 | 28,85663 | nufus 0,346; cekim 0,244; isik 0,142 | hayır |
| 3 | 1–6 | 99,99 | Esenler | 41,05418 | 28,87179 | nufus 0,348; cekim 0,248; isik 0,145 | hayır |
| 4 | 2–6 | 99,98 | Bağcılar | 41,03536 | 28,85850 | nufus 0,345; cekim 0,242; isik 0,144 | hayır |
| 5 | 2–8 | 99,98 | Esenler | 41,05453 | 28,86739 | nufus 0,349; cekim 0,249; isik 0,145 | hayır |
| 6 | 3–10 | 99,97 | Zeytinburnu | 40,99782 | 28,90300 | nufus 0,341; cekim 0,242; isik 0,148 | hayır |
| 7 | 4–12 | 99,97 | Esenyurt | 41,03510 | 28,67850 | nufus 0,344; cekim 0,250; isik 0,136 | hayır |
| 8 | 6–13 | 99,96 | Esenler | 41,04822 | 28,87554 | nufus 0,350; cekim 0,247; isik 0,139 | hayır |
| 9 | 7–22 | 99,96 | Zeytinburnu | 41,00046 | 28,90553 | nufus 0,341; cekim 0,240; isik 0,147 | evet |
| 10 | 8–18 | 99,95 | Bağcılar | 41,03502 | 28,86290 | nufus 0,345; cekim 0,240; isik 0,142 | hayır |
| 11 | 7–25 | 99,94 | Zeytinburnu | 40,99484 | 28,90487 | nufus 0,338; cekim 0,242; isik 0,148 | evet |
| 12 | 8–20 | 99,94 | Esenler | 41,05120 | 28,87367 | nufus 0,349; cekim 0,248; isik 0,139 | hayır |
| 13 | 10–26 | 99,93 | Zeytinburnu | 41,00081 | 28,90113 | nufus 0,341; cekim 0,241; isik 0,145 | evet |
| 14 | 9–24 | 99,93 | Esenler | 41,05751 | 28,86552 | nufus 0,349; cekim 0,248; isik 0,139 | evet |
| 15 | 11–24 | 99,92 | Bahçelievler | 41,00000 | 28,83886 | nufus 0,348; cekim 0,243; isik 0,137 | evet |
| 16 | 12–30 | 99,92 | Bağcılar | 41,03238 | 28,86038 | nufus 0,345; cekim 0,238; isik 0,144 | evet |
| 17 | 9–27 | 99,91 | Esenyurt | 41,03212 | 28,68039 | nufus 0,341; cekim 0,250; isik 0,136 | evet |
| 18 | 11–27 | 99,91 | Esenler | 41,05154 | 28,86927 | nufus 0,349; cekim 0,249; isik 0,140 | evet |
| 19 | 12–24 | 99,90 | Bahçelievler | 41,01228 | 28,82695 | nufus 0,346; cekim 0,249; isik 0,137 | evet |
| 20 | 13–28 | 99,89 | Bahçelievler | 41,01263 | 28,82255 | nufus 0,340; cekim 0,249; isik 0,142 | evet |

İlk 20 ilçe dağılımı: Esenler 6, Bağcılar 5, Zeytinburnu 4, Bahçelievler 3, Esenyurt 2.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar onaylıdır ancak kalibre edilmemiş ve doğrulanmamıştır; (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) market profilinde kümeleşme bileşeni yoktur; (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

### Market, süpermarket formatı

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–2 | 100,00 | Kağıthane | 41,07134 | 28,97823 | nufus 0,341; cekim 0,249; isik 0,149 | hayır |
| 2 | 1–5 | 99,99 | Esenler | 41,03628 | 28,88304 | nufus 0,350; cekim 0,247; isik 0,142 | hayır |
| 3 | 2–7 | 99,99 | Kağıthane | 41,07099 | 28,98264 | nufus 0,339; cekim 0,248; isik 0,149 | hayır |
| 4 | 3–6 | 99,98 | Kağıthane | 41,07994 | 28,97702 | nufus 0,341; cekim 0,250; isik 0,146 | hayır |
| 5 | 3–6 | 99,98 | Esenler | 41,03593 | 28,88745 | nufus 0,348; cekim 0,246; isik 0,145 | hayır |
| 6 | 3–9 | 99,97 | Kağıthane | 41,07168 | 28,97383 | nufus 0,339; cekim 0,250; isik 0,147 | hayır |
| 7 | 5–8 | 99,97 | Esenler | 41,03892 | 28,88557 | nufus 0,347; cekim 0,245; isik 0,145 | hayır |
| 8 | 5–13 | 99,96 | Kağıthane | 41,07661 | 28,98330 | nufus 0,349; cekim 0,249; isik 0,137 | hayır |
| 9 | 8–13 | 99,96 | Bahçelievler | 41,00621 | 28,86844 | nufus 0,346; cekim 0,243; isik 0,146 | hayır |
| 10 | 8–17 | 99,95 | Esenler | 41,03662 | 28,87864 | nufus 0,350; cekim 0,247; isik 0,137 | hayır |
| 11 | 9–15 | 99,94 | Güngören | 41,00885 | 28,87097 | nufus 0,345; cekim 0,244; isik 0,145 | hayır |
| 12 | 9–20 | 99,94 | Kağıthane | 41,07397 | 28,98076 | nufus 0,346; cekim 0,250; isik 0,137 | hayır |
| 13 | 8–29 | 99,93 | Kağıthane | 41,06870 | 28,97570 | nufus 0,336; cekim 0,248; isik 0,149 | evet |
| 14 | 9–26 | 99,93 | Kağıthane | 41,07730 | 28,97449 | nufus 0,338; cekim 0,250; isik 0,146 | evet |
| 15 | 11–25 | 99,92 | Esenler | 41,03364 | 28,88052 | nufus 0,350; cekim 0,247; isik 0,138 | evet |
| 16 | 13–22 | 99,92 | Güngören | 41,01975 | 28,87668 | nufus 0,345; cekim 0,244; isik 0,143 | evet |
| 17 | 12–27 | 99,91 | Esenler | 41,03926 | 28,88117 | nufus 0,350; cekim 0,247; isik 0,137 | evet |
| 18 | 13–24 | 99,91 | Güngören | 41,01447 | 28,87162 | nufus 0,348; cekim 0,245; isik 0,139 | evet |
| 19 | 11–27 | 99,90 | Bahçelievler | 41,00357 | 28,86592 | nufus 0,346; cekim 0,241; isik 0,146 | evet |
| 20 | 15–24 | 99,89 | Güngören | 41,01711 | 28,87415 | nufus 0,347; cekim 0,244; isik 0,140 | evet |

İlk 20 ilçe dağılımı: Kağıthane 8, Esenler 6, Güngören 4, Bahçelievler 2.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar onaylıdır ancak kalibre edilmemiş ve doğrulanmamıştır; (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) market profilinde kümeleşme bileşeni yoktur; (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

### Market, mahalle market formatı

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–13 | 100,00 | Esenyurt | 41,04673 | 28,63761 | nufus 0,309; cekim 0,249; isik 0,122 | hayır |
| 2 | 1–6 | 99,99 | Güngören | 41,01045 | 28,88670 | nufus 0,339; cekim 0,245; isik 0,141 | hayır |
| 3 | 2–6 | 99,99 | Güngören | 41,01080 | 28,88230 | nufus 0,335; cekim 0,244; isik 0,143 | hayır |
| 4 | 3–9 | 99,98 | Güngören | 41,01344 | 28,88483 | nufus 0,336; cekim 0,245; isik 0,143 | hayır |
| 5 | 4–13 | 99,98 | Güngören | 41,01309 | 28,88923 | nufus 0,336; cekim 0,245; isik 0,141 | hayır |
| 6 | 6–19 | 99,97 | Güngören | 41,01642 | 28,88296 | nufus 0,338; cekim 0,243; isik 0,139 | hayır |
| 7 | 5–21 | 99,97 | Güngören | 41,01941 | 28,88108 | nufus 0,341; cekim 0,245; isik 0,139 | evet |
| 8 | 6–15 | 99,96 | Bağcılar | 41,05039 | 28,81136 | nufus 0,329; cekim 0,242; isik 0,141 | hayır |
| 9 | 7–18 | 99,96 | Bayrampaşa | 41,03088 | 28,91573 | nufus 0,333; cekim 0,246; isik 0,140 | hayır |
| 10 | 7–18 | 99,95 | Bağcılar | 41,04740 | 28,81324 | nufus 0,330; cekim 0,236; isik 0,143 | hayır |
| 11 | 6–32 | 99,94 | Güngören | 41,01413 | 28,87603 | nufus 0,343; cekim 0,243; isik 0,143 | evet |
| 12 | 11–21 | 99,94 | Bağcılar | 41,02720 | 28,81757 | nufus 0,335; cekim 0,244; isik 0,143 | evet |
| 13 | 10–25 | 99,93 | Güngören | 41,00781 | 28,88418 | nufus 0,336; cekim 0,246; isik 0,135 | evet |
| 14 | 9–26 | 99,93 | Bahçelievler | 41,01378 | 28,88043 | nufus 0,338; cekim 0,235; isik 0,144 | evet |
| 15 | 10–29 | 99,92 | Zeytinburnu | 41,00643 | 28,90178 | nufus 0,334; cekim 0,241; isik 0,147 | evet |
| 16 | 14–27 | 99,92 | Bayrampaşa | 41,02789 | 28,91761 | nufus 0,320; cekim 0,242; isik 0,140 | evet |
| 17 | 15–33 | 99,91 | Güngören | 41,01011 | 28,89111 | nufus 0,335; cekim 0,241; isik 0,141 | evet |
| 18 | 10–44 | 99,91 | Güngören | 41,01975 | 28,87668 | nufus 0,345; cekim 0,243; isik 0,143 | evet |
| 19 | 15–34 | 99,90 | Zeytinburnu | 41,02824 | 28,91321 | nufus 0,334; cekim 0,246; isik 0,125 | evet |
| 20 | 12–58 | 99,89 | Bahçelievler | 41,01894 | 28,81439 | nufus 0,308; cekim 0,246; isik 0,136 | evet |

İlk 20 ilçe dağılımı: Güngören 10, Bağcılar 3, Bahçelievler 2, Bayrampaşa 2, Zeytinburnu 2, Esenyurt 1.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar onaylıdır ancak kalibre edilmemiş ve doğrulanmamıştır; (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) market profilinde kümeleşme bileşeni yoktur; (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

### Kafe-restoran (kümeleşme T = 18,0, p75 varsayılan başlangıç; kesin değil)

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–1 | 100,00 | Esenler | 41,06313 | 28,86617 | kumelesme 0,239; ofis_okul_yogunlugu 0,237; nufus 0,195 | hayır |
| 2 | 2–2 | 99,99 | Güngören | 41,01240 | 28,89803 | ofis_okul_yogunlugu 0,240; kumelesme 0,235; nufus 0,183 | hayır |
| 3 | 3–5 | 99,99 | Eyüpsultan (kısmi) | 41,06586 | 28,93982 | ofis_okul_yogunlugu 0,242; kumelesme 0,239; nufus 0,179 | hayır |
| 4 | 3–6 | 99,98 | Maltepe | 40,92425 | 29,14953 | ofis_okul_yogunlugu 0,244; kumelesme 0,223; nufus 0,188 | hayır |
| 5 | 5–8 | 99,98 | Küçükçekmece | 41,04246 | 28,80378 | kumelesme 0,235; ofis_okul_yogunlugu 0,232; nufus 0,189 | hayır |
| 6 | 3–8 | 99,97 | Güngören | 41,00976 | 28,89551 | ofis_okul_yogunlugu 0,238; kumelesme 0,206; nufus 0,188 | hayır |
| 7 | 4–10 | 99,97 | Bağcılar | 41,06026 | 28,83028 | kumelesme 0,249; ofis_okul_yogunlugu 0,226; nufus 0,182 | hayır |
| 8 | 5–10 | 99,96 | Bayrampaşa | 41,04454 | 28,88623 | kumelesme 0,235; ofis_okul_yogunlugu 0,212; nufus 0,188 | hayır |
| 9 | 6–11 | 99,96 | Zeytinburnu | 41,00942 | 28,89991 | ofis_okul_yogunlugu 0,242; kumelesme 0,206; nufus 0,186 | hayır |
| 10 | 8–14 | 99,95 | Güngören | 41,01275 | 28,89363 | ofis_okul_yogunlugu 0,240; kumelesme 0,206; nufus 0,189 | hayır |
| 11 | 9–17 | 99,94 | Bağcılar | 41,04833 | 28,83779 | kumelesme 0,243; ofis_okul_yogunlugu 0,212; nufus 0,198 | hayır |
| 12 | 10–25 | 99,94 | Üsküdar | 41,02006 | 29,05216 | kumelesme 0,239; ofis_okul_yogunlugu 0,237; nufus 0,154 | evet |
| 13 | 11–21 | 99,93 | Bağcılar | 41,04672 | 28,82205 | kumelesme 0,243; ofis_okul_yogunlugu 0,212; nufus 0,194 | evet |
| 14 | 12–20 | 99,93 | Eyüpsultan (kısmi) | 41,06288 | 28,94169 | kumelesme 0,239; ofis_okul_yogunlugu 0,235; nufus 0,170 | hayır |
| 15 | 11–26 | 99,92 | Maltepe | 40,91898 | 29,14447 | ofis_okul_yogunlugu 0,243; kumelesme 0,219; nufus 0,186 | evet |
| 16 | 13–25 | 99,92 | Bahçelievler | 41,02490 | 28,81064 | ofis_okul_yogunlugu 0,232; kumelesme 0,215; nufus 0,183 | evet |
| 17 | 13–23 | 99,91 | Güngören | 41,03135 | 28,87358 | ofis_okul_yogunlugu 0,222; kumelesme 0,219; nufus 0,197 | evet |
| 18 | 11–36 | 99,91 | Zeytinburnu | 41,00678 | 28,89738 | ofis_okul_yogunlugu 0,235; kumelesme 0,195; nufus 0,188 | evet |
| 19 | 12–29 | 99,90 | Eyüpsultan (kısmi) | 41,02949 | 28,93334 | kumelesme 0,249; ofis_okul_yogunlugu 0,217; nufus 0,164 | evet |
| 20 | 14–29 | 99,89 | Kağıthane | 41,07238 | 28,96502 | kumelesme 0,249; ofis_okul_yogunlugu 0,212; nufus 0,181 | evet |

İlk 20 ilçe dağılımı: Güngören 4, Bağcılar 3, Eyüpsultan 3, Maltepe 2, Zeytinburnu 2, Bahçelievler 1, Bayrampaşa 1, Esenler 1, Kağıthane 1, Küçükçekmece 1, Üsküdar 1.

**Not:** Sıra aralığı yalnızca ağırlık belirsizliğini içerir; kümeleşme eşiği/formu belirsizliğini içermez (T değişince ilk 20 tamamen değişebilir: Bölüm 2.1 ve 2.3). Bu tabloda dar görünen aralıklar (ör. 1–1), T ve form sabitken ağırlık oynatmasına dayanıklılığı gösterir.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar yalnızca geçici onaylıdır (varsayılan, kalibre edilmemiş); (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) kümeleşme eşiği T kullanıcı seçene kadar varsayılandır, T seçimine göre ilk 20 listesi değişmektedir (Bölüm 2); (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

### Ticari ofis (kümeleşme T = 1,0, p75 varsayılan başlangıç; kesin değil)

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–1 | 100,00 | Bağcılar | 41,03238 | 28,86038 | ofis_yogunlugu 0,285; ulasim 0,196; nufus 0,148 | hayır |
| 2 | 2–3 | 99,99 | Esenler | 41,03628 | 28,88304 | ofis_yogunlugu 0,285; ulasim 0,199; nufus 0,150 | hayır |
| 3 | 2–4 | 99,99 | Esenler | 41,03559 | 28,89185 | ofis_yogunlugu 0,285; ulasim 0,200; nufus 0,147 | hayır |
| 4 | 3–5 | 99,98 | Esenler | 41,03892 | 28,88557 | ofis_yogunlugu 0,285; ulasim 0,199; nufus 0,149 | hayır |
| 5 | 5–7 | 99,98 | Bağcılar | 41,03536 | 28,85850 | ofis_yogunlugu 0,285; ulasim 0,190; poi 0,148 | hayır |
| 6 | 4–7 | 99,97 | Pendik (kısmi) | 40,88074 | 29,23080 | ofis_yogunlugu 0,285; ulasim 0,198; poi 0,149 | hayır |
| 7 | 6–8 | 99,97 | Küçükçekmece | 40,99780 | 28,79419 | ofis_yogunlugu 0,285; ulasim 0,199; poi 0,144 | hayır |
| 8 | 7–9 | 99,96 | Fatih | 41,01560 | 28,92950 | ofis_yogunlugu 0,285; ulasim 0,190; poi 0,145 | hayır |
| 9 | 8–11 | 99,96 | Esenler | 41,03926 | 28,88117 | ofis_yogunlugu 0,285; ulasim 0,196; nufus 0,150 | hayır |
| 10 | 9–11 | 99,95 | Bağcılar | 41,03272 | 28,85597 | ofis_yogunlugu 0,285; ulasim 0,190; nufus 0,147 | hayır |
| 11 | 10–13 | 99,94 | Esenler | 41,03961 | 28,87677 | ofis_yogunlugu 0,285; ulasim 0,196; nufus 0,150 | hayır |
| 12 | 11–15 | 99,94 | Bağcılar | 41,03571 | 28,85410 | ofis_yogunlugu 0,285; ulasim 0,190; nufus 0,147 | hayır |
| 13 | 9–17 | 99,93 | Pendik (kısmi) | 40,87774 | 29,23266 | ofis_yogunlugu 0,285; ulasim 0,198; poi 0,149 | hayır |
| 14 | 12–16 | 99,93 | Pendik (kısmi) | 40,88373 | 29,22894 | ofis_yogunlugu 0,285; ulasim 0,199; poi 0,144 | hayır |
| 15 | 13–17 | 99,92 | Zeytinburnu | 40,98956 | 28,89982 | ofis_yogunlugu 0,285; ulasim 0,190; poi 0,147 | hayır |
| 16 | 13–18 | 99,92 | Bağcılar | 41,02974 | 28,85785 | ofis_yogunlugu 0,285; ulasim 0,190; nufus 0,148 | hayır |
| 17 | 14–18 | 99,91 | Esenler | 41,03662 | 28,87864 | ofis_yogunlugu 0,285; ulasim 0,190; nufus 0,150 | hayır |
| 18 | 14–18 | 99,91 | Pendik (kısmi) | 40,87810 | 29,22827 | ofis_yogunlugu 0,285; ulasim 0,198; poi 0,148 | hayır |
| 19 | 19–24 | 99,90 | Fatih | 41,01859 | 28,92763 | ofis_yogunlugu 0,285; ulasim 0,190; poi 0,140 | evet |
| 20 | 19–24 | 99,89 | Küçükçekmece | 40,99022 | 28,78221 | ofis_yogunlugu 0,285; ulasim 0,190; nufus 0,145 | evet |

İlk 20 ilçe dağılımı: Esenler 6, Bağcılar 5, Pendik 4, Fatih 2, Küçükçekmece 2, Zeytinburnu 1.

**Not:** Sıra aralığı yalnızca ağırlık belirsizliğini içerir; kümeleşme eşiği/formu belirsizliğini içermez (T değişince ilk 20 tamamen değişebilir: Bölüm 2.1 ve 2.3). Bu tabloda dar görünen aralıklar (ör. 1–1), T ve form sabitken ağırlık oynatmasına dayanıklılığı gösterir.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar yalnızca geçici onaylıdır (varsayılan, kalibre edilmemiş); (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) kümeleşme eşiği T kullanıcı seçene kadar varsayılandır, T seçimine göre ilk 20 listesi değişmektedir (Bölüm 2); (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

### Yazılım ofisi (kümeleşme T = 1,0, p75 varsayılan başlangıç; kesin değil)

| Sıra | Aralık (p5–p95) | Endeks | İlçe | lat | lng | En büyük üç katkı | Ayırt edilemez |
|---|---|---|---|---|---|---|---|
| 1 | 1–1 | 100,00 | Zeytinburnu | 41,01734 | 28,90749 | sektor_kumesi 0,239; ulasim 0,148; universite 0,146 | hayır |
| 2 | 2–3 | 99,99 | Fatih | 41,01616 | 28,95843 | sektor_kumesi 0,239; universite 0,150; diger_ofisler 0,143 | hayır |
| 3 | 2–3 | 99,99 | Zeytinburnu | 41,01470 | 28,90496 | sektor_kumesi 0,239; ulasim 0,148; universite 0,147 | hayır |
| 4 | 4–7 | 99,98 | Fatih | 41,01914 | 28,95656 | sektor_kumesi 0,239; universite 0,147; diger_ofisler 0,139 | hayır |
| 5 | 4–5 | 99,98 | Zeytinburnu | 41,02032 | 28,90562 | sektor_kumesi 0,239; ulasim 0,147; diger_ofisler 0,145 | hayır |
| 6 | 5–7 | 99,97 | Bayrampaşa | 41,03719 | 28,90759 | sektor_kumesi 0,239; ulasim 0,143; universite 0,140 | hayır |
| 7 | 5–7 | 99,97 | Bayrampaşa | 41,04018 | 28,90571 | sektor_kumesi 0,239; ulasim 0,143; universite 0,140 | hayır |
| 8 | 8–9 | 99,96 | Pendik (kısmi) | 40,87787 | 29,26592 | sektor_kumesi 0,239; ulasim 0,143; universite 0,143 | hayır |
| 9 | 8–10 | 99,96 | Pendik (kısmi) | 40,87823 | 29,26153 | sektor_kumesi 0,239; ulasim 0,143; universite 0,143 | hayır |
| 10 | 9–12 | 99,95 | Fatih | 41,00401 | 28,93259 | sektor_kumesi 0,239; universite 0,145; diger_ofisler 0,139 | hayır |
| 11 | 10–13 | 99,94 | Zeytinburnu | 41,01664 | 28,91630 | sektor_kumesi 0,239; ulasim 0,149; universite 0,146 | hayır |
| 12 | 10–13 | 99,94 | Eyüpsultan (kısmi) | 41,04407 | 28,92838 | sektor_kumesi 0,239; ulasim 0,143; universite 0,140 | hayır |
| 13 | 11–16 | 99,93 | Beyoğlu | 41,03795 | 28,96987 | sektor_kumesi 0,239; diger_ofisler 0,145; universite 0,136 | hayır |
| 14 | 12–18 | 99,93 | Fatih | 41,00332 | 28,94139 | sektor_kumesi 0,239; ulasim 0,147; universite 0,146 | hayır |
| 15 | 13–18 | 99,92 | Fatih | 41,00366 | 28,93699 | sektor_kumesi 0,239; universite 0,146; diger_ofisler 0,139 | hayır |
| 16 | 14–18 | 99,92 | Güngören | 41,00483 | 28,88605 | sektor_kumesi 0,239; ulasim 0,147; diger_ofisler 0,139 | hayır |
| 17 | 13–18 | 99,91 | Bahçelievler | 41,00000 | 28,83886 | sektor_kumesi 0,239; ulasim 0,143; universite 0,143 | hayır |
| 18 | 16–23 | 99,91 | Fatih | 41,00137 | 28,93006 | sektor_kumesi 0,239; universite 0,145; diger_ofisler 0,139 | evet |
| 19 | 18–21 | 99,90 | Pendik (kısmi) | 40,87559 | 29,25900 | sektor_kumesi 0,239; ulasim 0,143; universite 0,143 | evet |
| 20 | 17–23 | 99,89 | Bayrampaşa | 41,03754 | 28,90318 | sektor_kumesi 0,239; ulasim 0,148; diger_ofisler 0,136 | evet |

İlk 20 ilçe dağılımı: Fatih 6, Zeytinburnu 4, Bayrampaşa 3, Pendik 3, Bahçelievler 1, Beyoğlu 1, Eyüpsultan 1, Güngören 1.

**Not:** Sıra aralığı yalnızca ağırlık belirsizliğini içerir; kümeleşme eşiği/formu belirsizliğini içermez (T değişince ilk 20 tamamen değişebilir: Bölüm 2.1 ve 2.3). Bu tabloda dar görünen aralıklar (ör. 1–1), T ve form sabitken ağırlık oynatmasına dayanıklılığı gösterir.

Sınırlılık: (1) vekil zayıflığı: nüfus yerleşik nüfus vekilidir, gündüz nüfusu/hane/gelir verisi yoktur; ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; (2) ağırlıklar yalnızca geçici onaylıdır (varsayılan, kalibre edilmemiş); (3) sayımlar ve Huff kuş uçuşu mesafe ve 10 dk yürüme eşiğidir, yol ağı yoktur; (4) Overture kapsamı eksik olabilir (taxonomy'si boş POI'ler kategorilere girmez); (5) kümeleşme eşiği T kullanıcı seçene kadar varsayılandır, T seçimine göre ilk 20 listesi değişmektedir (Bölüm 2); (6) bu bir sıralama aralığı içeren göreli endekstir; ciro veya yaya sayısı değildir; kira ve bütçe bilgisi içermez.

## 9. Seçilen formlar (karar 28)

Kullanıcı kararı (2026-12-10, `tasks/kararlar-faz5.md` karar 28; karar 12'yi kapatır): ticari ofis ve yazılım ofisi için **D: g(x) = log(1 + x)**; kafe-restoran için **C: plato g(x) = min(x, T)**, T = sayımı sıfırdan büyük aday hücrelerde 75. yüzdelik ("varsayılan eşik"). A (tepe) ve B formları kullanılmaz. Görev: `tasks/faz5-endeks-form.md`. **Ağırlıklar, işaretler, kategoriler ve onay alanları değişmedi.** Bölüm 2.1-2.3 karar öncesi tanıdır (A formu); Bölüm 3, 4, 5 ve 8'deki kafe-restoran, ticari ofis ve yazılım ofisi satırları/tabloları **A formu (karar 28 öncesi)** sonuçlarıdır ve bu bölümle yer değiştirmiştir. Market satırları güncel ve değişmemiştir. Karar 29 ve 30 (Adım 5.3d): iş türüne özgü fark ayrıca gösterilir, profil metinleri temizlendi (Bölüm 9.10).

### 9.1 Profil kaydı: önce / sonra

Profil JSON'larında yalnızca aşağıdaki alanlar eklendi veya güncellendi (satır satır `diff`; market profili değişmedi). Kümeleşme bileşenine ve `rakip_kumelesme` bölümüne `kumelesme_form` / `esik_tanimi` eklendi; `tanim` ve `rakip_kumelesme.kural` metinlerindeki eski "eşiğe kadar artı, sonra eksi" form tarifi karar 28'e göre yeniden yazıldı. `esik_durumu` kafe bileşenine `varsayilan` olarak eklendi (`rakip_kumelesme.esik_durumu` zaten `varsayilan` idi).

| Profil | Alan | Önce | Sonra |
|---|---|---|---|
| kafe_restoran | `bilesenler[5].tanim` | eşiğe kadar doğrusal artı, eşikten sonra doğrusal eksi (form tarifi; hesaplanmadı) | plato dönüşümü g(x) = min(x, T), T = sayımı > 0 olan aday hücrelerde 75. yüzdelik (karar 28; eşiğe kadar artar, eşikten sonra artış durur, düşmez) |
| kafe_restoran | `bilesenler[5].kumelesme_form` | (yok) | `"C_plato"` |
| kafe_restoran | `bilesenler[5].esik_tanimi` | (yok) | `"sayımı > 0 olan aday hücrelerde 75. yüzdelik"` |
| kafe_restoran | `bilesenler[5].esik_durumu` | (yok) | `"varsayilan"` |
| kafe_restoran | `rakip_kumelesme.kumelesme_form` | (yok) | `"C_plato"` |
| kafe_restoran | `rakip_kumelesme.esik_tanimi` | (yok) | `"sayımı > 0 olan aday hücrelerde 75. yüzdelik"` |
| kafe_restoran | `rakip_kumelesme.kural` | Aynı kategori sayısı eşiğe kadar artı, eşikten sonra eksi; doygunluk etkisi eşik sonrası eksi koldadır (ayrı Huff rakip bileşeni yok, karar 10). | Aynı kategori sayısı plato dönüşümüyle eşiğe kadar artar, eşikten sonra sabit kalır (karar 28); doygunluğa ceza uygulanmaz; doygunluk etkisi ayrı Huff rakip bileşeni olarak da yoktur (karar 10). |
| ticari_ofis | `bilesenler[0].tanim` | eşiğe kadar doğrusal artı, sonra doğrusal eksi (form tarifi; hesaplanmadı) | g(x) = log(1 + x), monoton artan, doygunluk ve eşik yok (karar 28) |
| ticari_ofis | `bilesenler[0].kumelesme_form` | (yok) | `"D_log1p"` |
| ticari_ofis | `bilesenler[0].esik_tanimi` | (yok) | `null` |
| ticari_ofis | `rakip_kumelesme.kumelesme_form` | (yok) | `"D_log1p"` |
| ticari_ofis | `rakip_kumelesme.esik_tanimi` | (yok) | `null` |
| ticari_ofis | `rakip_kumelesme.kural` | Ofis sayısı eşiğe kadar artı, eşikten sonra eksi. | Ofis sayısı g(x) = log(1 + x) ile monoton artar; doygunluk ve eşik yoktur (karar 28). |
| yazilim_ofisi | `bilesenler[0].tanim` | eşiğe kadar doğrusal artı, sonra doğrusal eksi (form tarifi; hesaplanmadı) | g(x) = log(1 + x), monoton artan, doygunluk ve eşik yok (karar 28) |
| yazilim_ofisi | `bilesenler[0].kumelesme_form` | (yok) | `"D_log1p"` |
| yazilim_ofisi | `bilesenler[0].esik_tanimi` | (yok) | `null` |
| yazilim_ofisi | `rakip_kumelesme.kumelesme_form` | (yok) | `"D_log1p"` |
| yazilim_ofisi | `rakip_kumelesme.esik_tanimi` | (yok) | `null` |
| yazilim_ofisi | `rakip_kumelesme.kural` | Sektör sayısı eşiğe kadar artı, eşikten sonra eksi. | Sektör sayısı g(x) = log(1 + x) ile monoton artar; doygunluk ve eşik yoktur (karar 28). |

Kodla denetlendi (`models/profiller/<is_turu>.json` önce/sonra): bileşen ve üst düzey alanlardan değişen yalnızca yukarıdaki satırlardır; `agirlik`, `isaret`, `agirlik_durumu`, `durum`, `onay_*`, `kategoriler` aynıdır; ağırlık toplamı 1'dir. Market profili birebir aynıdır (SHA-256 aşağıda).

Profillerde tam eski form tarifi dışında kalan ve **güncellenmemiş** metinler (görev kapsamı gereği dokunulmadı): kümeleşme bileşenlerinin `gerekce` alanları ("eşik için kaynak yok...", kafede "eşik sonrası eksi kol"), `onay_notu` ("eşik 5.3'te aday eşiklerle denenir") ve `rakip_kumelesme.esik`/`esik_durumu`. Bunlar karar 28 öncesi durumu anlatır; güncelleme kullanıcı onayı gerektiren onay alanlarına yakın olduğundan ayrı bir adımda yapılmalıdır. **(Adım 5.3d'de, karar 30 ile giderildi: Bölüm 9.10; bu paragraf o adımdan önceki durumu anlatır.)**

### 9.2 Kod

- `tools/endeks.py`: `kumelesme_ayari(profil)` kümeleşme bileşeninin `kumelesme_form` alanını okur (`C_plato`, `D_log1p`; karşılaştırma için `A_tepe` de tanımlıdır ama hiçbir profil kullanmaz). **Alan yoksa, form bilinmiyorsa, `esik_tanimi` formla uyumsuzsa veya bileşen ile `rakip_kumelesme` formu çelişiyorsa `EndeksHatasi`** verir; varsayılan form atanmaz. `kumelesme_esik` T'yi `esik_tanimi`'ndaki yüzdelikten üretir (C_plato: yalnızca sayımı > 0 olan hücrelerde; D_log1p: T yok). `bilesen_matrisi_formlu` kümeleşme sütununu profil formuyla dönüştürür.
- `tools/endeks_calistir.py`: `calistir_profil` formu profilden okur; kümeleşme bileşenli ama formsuz profilde durur. Eski A davranışı (`kumelesme_donusum`, `bilesen_matrisi`, `form_karsilastir`) yalnızca karşılaştırma için kalır; ana çalıştırma kullanmaz. T duyarlılığı eşikli formda pozitif sayımlarda p60/p75/p90 olarak özet JSON'a yazılır (`T_adaylari`; ana = profildeki yüzdelik).
- `tools/endeks_rapor.py` (yeni): `reports/endeks-kafe-esik-duyarlilik-istanbul.md` ve `reports/endeks-ilk20-ilceler-istanbul.md` dosyalarını çıktı dosyalarından üretir (elle sayı yok).
- Testler: `tests/test_endeks.py` 44 test (önceki 30 + yeni 14: formun profilden okunması, formsuz/bilinmeyen/uyumsuz form hataları, eşik yüzdeliği, C/D normalizasyonu, gerçek profillerin form ve ağırlık denetimi, `main` ile uçtan uca sentetik çalıştırma ve form alanı yoksa hata, rapor yardımcıları). Tam paket: 322 geçti.

### 9.3 Yeniden üretim: market birebir aynı, kafe / ofis / yazılım yeni

Komut: `python tools/endeks_calistir.py --sehir istanbul` (seed 20261208, 1000 deneme, çarpan U(0,8; 1,2); geniş oynatma U(0,5; 1,5)). Dört iş türü aynı çalıştırmada yeniden üretildi; önceki çıktılar çalıştırmadan önce yedeklendi ve karşılaştırıldı.

| Dosya | SHA-256 önce (ilk 16 hane) | SHA-256 sonra | `DataFrame.equals` | Durum |
|---|---|---|---|---|
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | True | birebir aynı |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | True | birebir aynı |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | True | birebir aynı |
| `features/endeks_istanbul_kafe_restoran.parquet` | 82f77f8d26079b28 | 3a7dfc2612367ff6 | False | değişti (beklenen) |
| `features/endeks_istanbul_ticari_ofis.parquet` | fee2bfc37f0be0e5 | 4b680f9aeeadb28a | False | değişti (beklenen) |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | d2a7f7f2534f738c | ba1b3869cb7aa093 | False | değişti (beklenen) |

Market için `models/endeks_ozet_istanbul.json` girdileri de önceki dosyayla eşittir (üç market formatında tek fark yeni `kumelesme: null` anahtarıdır). `models/agirliklar.json` SHA-256 563d9a0167231121 (önce) / 563d9a0167231121 (sonra); `models/profiller/market.json` 0da5f982b1050c84 / 0da5f982b1050c84. Üç iş türünün özet JSON'daki `agirliklar` ve `agirlik_durumu` alanları eski ve yeni özette birebir eşittir.

Kafe / ofis / yazılım: eski (A) çıktıya göre değişim. Yalnızca kümeleşme bileşeni değişti; diğer bileşenlerin ham ve normalize sütunları birebir aynıdır (kodla kontrol edildi). Aşağıdaki Spearman tüm 18.071 aday üzerindedir ve `models/endeks_form_karsilastirma_istanbul.json` içindeki C ve D satırlarıyla birebir uyuşur.

| Profil | Form (önce → sonra) | Spearman (ham skor, eski vs yeni) | İlk 20 örtüşmesi (eski vs yeni) | Kümeleşme normalize sütunu: en büyük mutlak fark |
|---|---|---|---|---|
| Kafe-restoran | A (tepe, T aday p75) → C_plato | 0,9486 | 0,00 (0/20) | 0,9214 |
| Ticari ofis | A (tepe, T aday p75) → D_log1p | 0,9554 | 0,00 (0/20) | 1,0000 |
| Yazılım ofisi | A (tepe, T aday p75) → D_log1p | 0,9682 | 0,00 (0/20) | 1,0000 |

### 9.4 Dağılım, histogram ve yoğunlaşma (yeni formlar)

Histogramlar aynı adlarla yeniden üretildi (`reports/endeks_hist_istanbul_kafe_restoran.png`, `reports/endeks_hist_istanbul_ticari_ofis.png`, `reports/endeks_hist_istanbul_yazilim_ofisi.png`; market PNG'leri de aynı çalıştırmada yeniden yazıldı; `git status` yalnızca bu üç PNG'nin değiştiğini gösterir, yani market PNG'leri bayt düzeyinde aynıdır). Ölçüler yorumsuzdur (ham toplam 0-1 ölçeğinde); parantez içi önceki (A) değerdir.

| Profil | Ham toplam p5 | p50 | p95 | p95 − p5 | İlk 20 aralığı (1. − 20. sıra) | İlk 20 aralığı / (p95 − p5) | 20. − 200. sıra farkı | Benzersiz ham değer | En büyük bağ grubu |
|---|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | 0,2078 (0,2466) | 0,4372 (0,4765) | 0,9018 (0,8117) | 0,6940 (0,5650) | 0,0028 (0,0362) | 0,0041 (0,0641) | 0,0194 (0,0397) | 17.599 (17.553) | 3 (3) |
| Ticari ofis | 0,2571 (0,2960) | 0,4371 (0,4732) | 0,9001 (0,7891) | 0,6430 (0,4931) | 0,0061 (0,0235) | 0,0095 (0,0477) | 0,0286 (0,0503) | 17.818 (17.782) | 3 (3) |
| Yazılım ofisi | 0,2979 (0,3405) | 0,4163 (0,4567) | 0,8927 (0,7474) | 0,5948 (0,4069) | 0,0066 (0,0273) | 0,0111 (0,0671) | 0,0309 (0,0927) | 17.148 (17.112) | 5 (5) |

Kümeleşme sayımının sıraya yansıması ("en yoğun %1" = kümeleşme sayımı en yüksek 181 hücre; sıra = yeni endeks sırası; toplam 18.071):

| Profil (form) | En yoğun %1: sıra ortancası (en iyi sıra) | Önceki (A): sıra ortancası (en iyi) | İlk 20'de sayım ortanca (min–maks) | En yüksek sayımlı 10 hücrenin sırası (min–maks) | Sayımı > 0 olan hücre |
|---|---|---|---|---|---|
| Kafe-restoran (C_plato) | 208 (1) | 3.001 (2244) | 310,5 (190–751) | 5–471 | 11.126 |
| Ticari ofis (D_log1p) | 193 (1) | 3.367 (2344) | 26,5 (10–43) | 4–1.286 | 4.569 |
| Yazılım ofisi (D_log1p) | 396 (1) | 2.403 (965) | 54,0 (22–108) | 1–816 | 5.159 |

Sayım → normalize kümeleşme bileşeni (yeni form; sütun başlığı = sayım; hücre sayısı parantezde):

**Kafe-restoran (C_plato)**

| Sayım | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 204 | 873 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hücre | 6.945 | 1.802 | 984 | 626 | 452 | 301 | 317 | 239 | 252 | 234 | 2 | 2 |
| Normalize | 0,192 | 0,434 | 0,511 | 0,556 | 0,586 | 0,606 | 0,624 | 0,639 | 0,653 | 0,666 | 0,921 | 0,921 |

**Ticari ofis (D_log1p)**

| Sayım | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 15 | 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hücre | 13.502 | 1.814 | 830 | 476 | 337 | 210 | 185 | 163 | 91 | 71 | 23 | 1 |
| Normalize | 0,374 | 0,797 | 0,871 | 0,907 | 0,929 | 0,944 | 0,955 | 0,965 | 0,972 | 0,976 | 0,990 | 1,000 |

**Yazılım ofisi (D_log1p)**

| Sayım | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 28 | 108 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Hücre | 12.912 | 1.639 | 889 | 580 | 396 | 264 | 182 | 135 | 118 | 97 | 20 | 1 |
| Normalize | 0,357 | 0,760 | 0,830 | 0,870 | 0,897 | 0,916 | 0,928 | 0,937 | 0,944 | 0,950 | 0,990 | 1,000 |

Gözlem (seçim değil): C ve D'de sayım arttıkça normalize değer azalmaz; kafede sayımı ≥ 36 olan 2.839 hücre aynı değeri (0,921) alır (bağ grubu), D'de bağ grubu yoktur. Önceki A formunda en yoğun %1 hücrelerin sıra ortancası 2.403-3.367 iken yeni formlarda 193-396'dır; en yüksek sayımlı 10 hücrenin sıraları yukarıdaki tablodadır.

### 9.5 Sıra aralığı (yeni formlar; ağırlık U(0,8; 1,2), 1000 deneme, seed 20261208)

| Profil | Aday | Ayırt edilemez hücre (önceki) | İlk 20'den p_ilk20 ≥ 0,5 olan (önceki) | İlk 20'de sıra aralığı (p95 − p5) ortanca / maks (önceki) |
|---|---|---|---|---|
| Kafe-restoran | 18.071 | 11 (19) | 20/20 (20/20) | 5,50 / 14,00 (7,00 / 25,00) |
| Ticari ofis | 18.071 | 6 (6) | 19/20 (20/20) | 4,50 / 6,00 (3,00 / 8,00) |
| Yazılım ofisi | 18.071 | 5 (6) | 20/20 (20/20) | 3,00 / 6,00 (3,00 / 7,00) |

Bu aralıklar yalnızca ±%20 ağırlık belirsizliğini içerir; kümeleşme formu/eşiği (karar 28 ile sabitlendi) ve onaysız ağırlıkların kesinleşmesi aralığa dahil değildir.

### 9.6 Duyarlılık taraması (yeni formlar; karar 11: geçici onaylı üç profil için zorunlu)

**(a) Geniş oynatma** (U(0,5; 1,5), 1000 deneme, seed 20261208; ana ham skorla Spearman ve ilk 20 örtüşmesi; parantez içi önceki A sonucu)

| Profil | Spearman min | p5 | ortanca | İlk 20 korunan hücre min | p5 | ortanca | ortalama | maks |
|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | 0,9954 (0,9463) | 0,9969 (0,9808) | 0,9986 (0,9951) | 8 (10) | 13 (12) | 17 (15) | 16,85 (15,18) | 20 (20) |
| Ticari ofis | 0,9955 (0,9534) | 0,9972 (0,9864) | 0,9988 (0,9961) | 14 (15) | 16 (17) | 18 (18) | 18,02 (18,32) | 20 (20) |
| Yazılım ofisi | 0,9959 (0,9584) | 0,9970 (0,9865) | 0,9984 (0,9953) | 17 (14) | 18 (16) | 19 (18) | 18,96 (18,04) | 20 (20) |

**(b) Bileşen-çıkar** (hücre: Spearman / ilk 20 örtüşmesi; parantez içi önceki A sonucu)

Kafe-restoran

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| ofis_okul_yogunlugu | 0,9928 (0,9736) | 0,55 (0,30) |
| nufus | 0,9902 (0,9854) | 0,30 (0,50) |
| isik | 0,9967 (0,9954) | 0,75 (0,70) |
| ulasim | 0,9984 (0,9959) | 0,40 (0,40) |
| cekim_noktalari | 0,9978 (0,9952) | 0,70 (0,70) |
| kumelesme | 0,9875 (0,9440) | 1,00 (0,00) |

Ticari ofis

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| ofis_yogunlugu | 0,9886 (0,9618) | 0,65 (0,00) |
| ulasim | 0,9955 (0,9859) | 0,45 (0,70) |
| nufus | 0,9950 (0,9915) | 0,50 (0,70) |
| poi | 0,9943 (0,9886) | 1,00 (0,90) |
| isik | 0,9961 (0,9944) | 0,90 (0,80) |
| okul_universite | 0,9978 (0,9947) | 0,90 (0,85) |

Yazılım ofisi

| Çıkarılan bileşen | Spearman | İlk 20 örtüşmesi |
|---|---|---|
| sektor_kumesi | 0,9928 (0,9731) | 0,70 (0,00) |
| universite | 0,9946 (0,9874) | 0,95 (0,75) |
| diger_ofisler | 0,9970 (0,9891) | 0,95 (0,75) |
| ulasim | 0,9974 (0,9926) | 0,70 (0,70) |
| kafe_ortak_calisma | 0,9947 (0,9923) | 1,00 (0,90) |
| nufus | 0,9929 (0,9909) | 0,65 (0,90) |
| isik | 0,9904 (0,9879) | 0,95 (0,85) |

Bileşenler arası Spearman matrisi (Bölüm 6) ham sütunlardan hesaplanır; ham sütunlar değişmediği için Bölüm 6 olduğu gibi geçerlidir.

### 9.7 Kafe-restoran eşik duyarlılığı (T = sayımı > 0 olan aday hücrelerde p60 / p75 / p90)

Ayrıntı ve sade açıklama: `reports/endeks-kafe-esik-duyarlilik-istanbul.md`. **p75 = "varsayılan eşik"**.

| Yüzdelik | T | İlk 20 örtüşmesi (75'e göre) | Spearman (75'e göre) | Eşik üstü bağ grubu (sayım ≥ T) | İlk 20 ilçe dağılımı |
|---|---|---|---|---|---|
| p60 | 18 | 1,00 | 0,9996 | 4.573 | Fatih 8, Şişli 8, Beyoğlu 4 |
| p75 (varsayılan eşik) | 36 | 1,00 | 1,0000 | 2.839 | Fatih 8, Şişli 8, Beyoğlu 4 |
| p90 | 77 | 1,00 | 0,9999 | 1.120 | Fatih 8, Şişli 8, Beyoğlu 4 |

Üç eşikte de ilk 20 aynı hücrelerdir; bu hücrelerin sayımı 190-751'dir, yani üç eşiğin de çok üstündedir. Eşik, ilk 20'yi değil daha alttaki sıraları değiştirir (p90'da ilk 500 örtüşmesi 0,88). Bu, eşiğin doğru seçildiği anlamına gelmez; yalnızca ilk 20'nin bu aralıkta eşiğe duyarsız olduğunu gösterir.

### 9.8 İlk 20 ilçe dağılımı (sıra aralığı ve sınırlılıkla birlikte: `reports/endeks-ilk20-ilceler-istanbul.md`)

| İş türü | İlk 20 ilçe dağılımı (yeni) | Önceki (A) |
|---|---|---|
| Market, indirim formatı | Esenler 6, Bağcılar 5, Zeytinburnu 4, Bahçelievler 3, Esenyurt 2 | (değişmedi) |
| Market, süpermarket formatı | Kağıthane 8, Esenler 6, Güngören 4, Bahçelievler 2 | (değişmedi) |
| Market, mahalle market formatı | Güngören 10, Bağcılar 3, Bahçelievler 2, Bayrampaşa 2, Zeytinburnu 2, Esenyurt 1 | (değişmedi) |
| Kafe-restoran | Fatih 8, Şişli 8, Beyoğlu 4 | Güngören 4, Bağcılar 3, Eyüpsultan 3, Maltepe 2, Zeytinburnu 2, Bahçelievler 1, Bayrampaşa 1, Esenler 1, Kağıthane 1, Küçükçekmece 1, Üsküdar 1 |
| Ticari ofis | Beyoğlu 8, Şişli 8, Fatih 4 | Esenler 6, Bağcılar 5, Pendik 4, Fatih 2, Küçükçekmece 2, Zeytinburnu 1 |
| Yazılım ofisi | Şişli 12, Beyoğlu 7, Beşiktaş 1 | Fatih 6, Zeytinburnu 4, Bayrampaşa 3, Pendik 3, Bahçelievler 1, Beyoğlu 1, Eyüpsultan 1, Güngören 1 |

Üç iş türü arası (yeni): Kafe-restoran – Ticari ofis: ilk 20'de ortak hücre 13/20, ham skor Spearman 0,980; Kafe-restoran – Yazılım ofisi: ilk 20'de ortak hücre 11/20, ham skor Spearman 0,976; Ticari ofis – Yazılım ofisi: ilk 20'de ortak hücre 15/20, ham skor Spearman 0,982. Üç listenin hücreleri Fatih, Beyoğlu ve Şişli'de toplanır (yazılım ofisi listesinde 1 hücre Beşiktaş'tadır).

### 9.9 Bilinmeyenler ve riskler (karar 28 sonrası güncelleme)

- **Form artık seçildi, doğrulanmadı.** C ve D, kullanıcı kararıdır; formun amaca uyduğuna dair etiket, ciro veya saha doğrulaması yoktur. Adım 5.4 vekil doğrulaması yalnızca makullük testi sağlar.
- **Kafede "doygunlukta olumsuz" gerekçesi uygulanmıyor** (karar 28 sınırlılığı): sayımı ≥ T olan 2.839 hücre aynı değeri alır (bağ grubu); bu grup içindeki sıra diğer bileşenlerle belirlenir.
- **İş türlerinin ayrışması zayıf (karar 29 sınırlılık cümlesi; metni 2026-12-16'da karar 48 ile güncellendi).** Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir. Yeni formlarda kafe, ofis ve yazılım ilk 20 listeleri büyük ölçüde ortaktır (ikişerli ortak hücre 11-15/20; ham skor Spearman 0,976-0,982) ve Fatih-Beyoğlu-Şişli'de toplanır. Nedenler `reports/degerlendirme-faz5-endeks-form.md` yöntem gözleminde ölçülmüştür (kümeleşme bileşeni çıkarılsa da ortaklık 13-14/20 kalır; birebir aynı ham sütunlar ve profil içinde tek baskın eksen); özgü fark gösterimi Bölüm 9.10 ve `reports/endeks-ozgu-fark-istanbul.md` dosyasındadır.
- **Overture kapsamı:** ofis ve yazılım sayımlarının merkezi iş bölgelerinde (Maslak, Levent, Kozyatağı vb.) tamlığı doğrulanmadı; ilk 20'nin Maslak/Levent yerine Fatih-Beyoğlu-Şişli'ye düşmesi POI kapsamından, kategori tanımından veya gerçek yoğunluktan kaynaklanabilir; ayrım yapılamadı. Yerel bilgiyle harita karşılaştırması gerekir.
- **Sıra aralığı** yalnızca ağırlık belirsizliğini içerir; form, T ve onaysız ağırlıklar dahil değildir. İlk 20'nin ham skor aralığı çok dar (kafe 0,0028; Bölüm 9.4); bu nedenle ilk 20 içindeki sıra farkları ağırlık değişimine açıktır (p95 − p5 ortanca 3-5,5).
- **Zaman sızıntısı ve döngüsellik** değişmedi: endeks etiket kullanmaz; vekil doğrulamada (5.4) kendi kategori sayımı özellikten çıkarılmalıdır (Bilinmeyenler bölümü).
- **Profil metinleri:** eski form/eşik anlatımı Adım 5.3d'de karar 30 ile temizlendi (Bölüm 9.10); ağırlık, işaret, kategori ve onay alanları değişmedi.

### 9.10 Adım 5.3d: profil metin temizliği (karar 30) ve iş türüne özgü fark (karar 29)

Görev: `tasks/faz5-endeks-ozgu-fark.md`. Endeks, ağırlıklar, sıralar ve market çıktıları değişmedi.

**Karar 29 sınırlılık cümlesi (metni 2026-12-16'da karar 48 ile güncellendi):** Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir.

#### Profil alan farkı (önce = önceki commit, sonra = çalışma kopyası; kodla çıkarıldı)

| Profil | Alan | Önce | Sonra |
|---|---|---|---|
| kafe_restoran | `bilesenler[5].gerekce` | Kümeleşme bir noktaya kadar olumlu, doygunlukta olumsuz (rapor4.md:83). Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlen… | Kümeleşme bir noktaya kadar olumlu (rapor4.md:83). Karar 28 ile plato formu seçildi: sayım T'ye kadar artar, sonra artış durur ve düşmez; doygunluğa ceza uygulanmaz (bili… |
| kafe_restoran | `dislanan_ozellikler[5].neden` | karar 10: aynı kategoriler kümeleşme bileşeninde ters işaretle de kullanılıyordu; doygunluk etkisi kümeleşmenin eşik sonrası eksi kolunda; 0,10 ağırlık kümeleşmeye aktarı… | karar 10: aynı kategoriler kümeleşme bileşeninde ters işaretle de kullanılıyordu; ayrı Huff rakip bileşeni kaldırıldı, doygunluk etkisi ayrı bileşen değildir (kümeleşme f… |
| kafe_restoran | `onay_notu` | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme eşiği 5.3'te aday eşiklerle denenir; kullanıcı seçene kadar varsayilan (task… | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme formu karar 28 ile seçildi (C_plato; T = sayımı > 0 olan aday hücrelerde 75.… |
| kafe_restoran | `rakip_kumelesme.gerekce` | Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlenecek. | T sabit sayı olarak profilde tutulmaz; esik_tanimi ile aday hücrelerdeki pozitif sayımların 75. yüzdeliğinden hesaplanır (karar 28). Yüzdelik kalibre edilmedi; esik_durum… |
| kafe_restoran | `rakip_kumelesme.tur` | kumelesme_esikli | kumelesme_plato |
| ticari_ofis | `bilesenler[0].gerekce` | Ofis yoğunluğu kümeleşme olarak olumlu (rapor4.md:84). Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlenecek. | Ofis yoğunluğu kümeleşme olarak olumlu (rapor4.md:84). Karar 28 ile D formu (g(x) = log(1 + x); monoton artan, doygunluk ve eşik yok) seçildi; ağırlık kalibre edilmedi. |
| ticari_ofis | `onay_notu` | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme eşiği 5.3'te aday eşiklerle denenir; kullanıcı seçene kadar varsayilan (task… | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme formu karar 28 ile seçildi (D_log1p; eşik yok; tasks/kararlar-faz5.md karar … |
| ticari_ofis | `rakip_kumelesme.esik_durumu` | varsayilan | esik_yok |
| ticari_ofis | `rakip_kumelesme.gerekce` | Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlenecek. | D_log1p formu eşik kullanmaz (karar 28); esik_tanimi null. |
| ticari_ofis | `rakip_kumelesme.tur` | kumelesme_esikli | kumelesme_log1p |
| yazilim_ofisi | `bilesenler[0].gerekce` | Sektör kümesi olumlu (rapor4.md:85). Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlenecek. | Sektör kümesi olumlu (rapor4.md:85). Karar 28 ile D formu (g(x) = log(1 + x); monoton artan, doygunluk ve eşik yok) seçildi; ağırlık kalibre edilmedi. |
| yazilim_ofisi | `onay_notu` | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme eşiği 5.3'te aday eşiklerle denenir; kullanıcı seçene kadar varsayilan (task… | Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme formu karar 28 ile seçildi (D_log1p; eşik yok; tasks/kararlar-faz5.md karar … |
| yazilim_ofisi | `rakip_kumelesme.esik_durumu` | varsayilan | esik_yok |
| yazilim_ofisi | `rakip_kumelesme.gerekce` | Eşik için kaynak veya gerekçe yok; sayı uydurulmadı, değer onay ve kalibrasyon aşamasında belirlenecek. | D_log1p formu eşik kullanmaz (karar 28); esik_tanimi null. |
| yazilim_ofisi | `rakip_kumelesme.tur` | kumelesme_esikli | kumelesme_log1p |

Kodla denetlendi: değişen alanların tamamı yukarıdaki metin/tür alanlarıdır. `agirlik`, `isaret`, `agirlik_durumu`, `aile`, `veri_*`, `vekil*`, kategori listeleri, `durum`, `onay_tarihi`, `onaylayan`, `kumelesme_form`, `esik_tanimi` ve `agirlik_toplami` birebir aynıdır. `rakip_kumelesme.tur` forma uygun hale getirildi (kafe `kumelesme_plato`, ofis ve yazılım `kumelesme_log1p`); kod bu alanı yalnızca `kumelesme_ayari` içinde form uyumu için okur (uyumsuzsa `EndeksHatasi`; testli). Ofis ve yazılımda `rakip_kumelesme.esik_durumu` `esik_yok` oldu (D formunda eşik yok); kafede `varsayilan` kaldı.

Eski form anlatımı taraması (üç profil dosyasında, büyük/küçük harf duyarsız): `kumelesme_esikli`, `eşikten sonra eksi`, `eşiğe kadar doğrusal`, `sayı uydurulmadı`, `aday eşiklerle`, `eşik sonrası eksi`, `doygunlukta olumsuz` için eşleşme: **0** (ayrıca `grep -i tepe` de 0) (`tests/test_endeks.py::test_gercek_profillerde_eski_form_anlatimi_yok`). Kalan "eşiğe kadar artar, eşikten sonra sabit kalır" cümlesi yalnızca kafedeki güncel plato tarifidir.

Bu bölüm profil metnini temizler; 9.1'deki "güncellenmemiş metinler" notu bu adımda giderildi.

#### Endeksin birebir aynı kaldığı (yeniden çalıştırma sonrası)

Profil temizliğinden sonra `python tools/endeks_calistir.py --sehir istanbul` yeniden çalıştırıldı (seed 20261208, 1000 deneme).

| Dosya | SHA-256 önce (ilk 16 hane) | SHA-256 sonra | `DataFrame.equals` |
|---|---|---|---|
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | True |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | True |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | True |
| `features/endeks_istanbul_kafe_restoran.parquet` | 3a7dfc2612367ff6 | 3a7dfc2612367ff6 | True |
| `features/endeks_istanbul_ticari_ofis.parquet` | 4b680f9aeeadb28a | 4b680f9aeeadb28a | True |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | ba1b3869cb7aa093 | ba1b3869cb7aa093 | True |
| `models/endeks_ozet_istanbul.json` | 051d670b87210923 | 051d670b87210923 | (JSON eşit) |

`reports/endeks_hist_istanbul_*.png` dosyaları da değişmedi (`git status` farkı yok).

#### İş türüne özgü fark (ek gösterim; endeksin yerine geçmez)

Ayrıntı: `reports/endeks-ozgu-fark-istanbul.md` (araçla üretildi: `tools/endeks_ozgu.py`, `tools/endeks_rapor.py`; veri `models/endeks_ozgu_fark_istanbul.json`). Ortak/özgü bileşen ayrımı ham sütun değeri eşitliğiyle kodla yapıldı. Özgü alt skor = yalnızca özgü bileşenler, profil ağırlıkları alt kümede 1'e normalize; göreli fark = endeks_i − diğer ikisinin ortalaması. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir.

| Profil | Özgü bileşenler (ağırlık payı) | Ortak bileşenler |
|---|---|---|
| Kafe-restoran | ofis_okul_yogunlugu, cekim_noktalari, kumelesme (0,60) | nufus, isik, ulasim |
| Ticari ofis | poi, okul_universite (0,25) | ofis_yogunlugu, ulasim, nufus, isik |
| Yazılım ofisi | sektor_kumesi, universite, kafe_ortak_calisma (0,50) | diger_ofisler, ulasim, nufus, isik |

| Liste türü | Kafe–Ofis ortak ilk 20 | Kafe–Yazılım | Ofis–Yazılım | Üçünde ortak | Birleşim |
|---|---|---|---|---|---|
| Endeks ilk 20 | 13/20 | 11/20 | 15/20 | 10 | 31 |
| Özgü alt skor ilk 20 | 7/20 | 7/20 | 10/20 | 3 | 39 |
| Göreli fark ilk 20 | 0/20 | 0/20 | 0/20 | 0 | 60 |

| Profil | Özgü ilk 20 ilçe | Özgü ilk 20 ∩ endeks ilk 20 | Fark ilk 20: endeksteki sıra ortanca (min–maks) |
|---|---|---|---|
| Kafe-restoran | Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1 | 6/20 | 11.264 (8.677–12.980) |
| Ticari ofis | Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4 | 6/20 | 4.415 (1.780–12.469) |
| Yazılım ofisi | Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1 | 12/20 | 7.908 (7.180–8.782) |

Testler: Adım 5.3d'de 6 test eklendi (`rakip_kumelesme.tur` form uyumu, profillerde eski anlatımın olmaması, ortak/özgü ayrımı, özgü alt skor normalizasyonu, göreli fark ve örtüşme, gerçek dosyalarla özgü fark ve rapor; endeks parquet'lerinin okuma sırasında değişmediği bayt düzeyinde denetlenir). Tam paket: 328 geçti.

Gözlem (ölçü, seçim değil): ortak bileşenler çıkarılınca profiller arası ilk 20 ortaklığı düşer (ikişerli 7–10/20; endekste 11–15/20), özgü alt skor listeleri kendi ilçelerinde toplanır. Göreli fark listeleri ise endekste üst sırada olmayan, çevre ve çoğunlukla kısmi kapsamlı ilçelerdeki hücrelere yönelir (endeksteki sıra ortancaları yukarıdaki tabloda; kısmi kapsamlı ilçe hücresi sayısı rapor Sınırlılık bölümünde); nedeni incelenmedi, bu liste tek başına aday göstermek için kullanılmamalıdır. Sıra aralıkları yalnızca ±%20 ağırlık belirsizliğini içerir.

**Düzeltme 1 (2026-12-10, kullanıcı kararı):** Göreli fark hücre tabloları (`reports/endeks-ozgu-fark-istanbul.md` eski Bölüm 3.2, 4.2, 5.2) kaldırıldı; yukarıdaki göreli fark ve hücre listesi atıfları artık yalnızca özet ölçülere (Bölüm 2 özet tablosu, profiller arası örtüşme, sınırlılık maddesi) ve özgü alt skor listelerine (3.1, 4.1, 5.1) dayanır: özet ölçüler; hücre tablosu kullanıcı kararıyla (2026-12-10) kaldırıldı. Raporun Bölüm 2'sine eklenen cümle (sayılar `tools/endeks_ozgu.py` içindeki `tek_poi_sicramasi` fonksiyonundan gelir): "Göreli fark ilk 20 listeleri, tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler içerir (örnek: 20 → 52); bu yüzden hücre tablosu verilmedi ve tablo yer önerisi değildir." Örnek: yazılım ofisi profilinde `sektor_kumesi` sayımı 0 → 1 olan bir hücrenin endeksi, ham skor dağılımının 20. yüzdeliğinde 20 → 52, 90. yüzdeliğinde 90 → 97 olarak ölçülür. Endeks, profil, ağırlık ve sıralar değişmedi. Ayrıntı: `reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`. Tam paket bu düzeltmeden sonra 332 geçti (tur 1: 331 geçti, +3 test; tur 2'de +2, tur 3'te ek yardımcısı testi kaldırıldığından −1).

Karar 29 sınırlılığı (metni 2026-12-16'da karar 48 ile güncellendi): Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir.

## Bilinmeyenler ve riskler

- **Ağırlıklar kalibre edilmedi.** Market ağırlıkları onaylı, diğer üç profilin ağırlıkları yalnızca geçici onaylıdır; duyarlılık sonuçları Bölüm 5'tedir. Onaylanmamış ağırlıklar kesin sayılmamalıdır.
- **Kümeleşme formu ve T karar 28 ile seçildi (Bölüm 9.9'a bakın); aşağıdaki madde karar öncesi tanıyı korur.** Karar öncesi tanı: Seyrek tam sayı sayımlarında p50/p75 yüzdelikleri küçük tam sayılara çöker (ticari ofis ve yazılım ofisinde p50 = 0, p75 = 1). Bölüm 2.2 tanı tablosu bunun sonucunu sayılarla gösterir: T = 1 iken 2 sayımlı hücre ile 0 sayımlı hücre aynı bileşen değerini alır, en yoğun kümeler binlerce sıra aşağıdadır ve (ticari ofis ile yazılım ofisinde) ilk 20 hücrenin tamamı tam T sayımlıdır; T büyütüldüğünde çelişki kaybolmaz, kayar. Bölüm 2.3 dört form için (A mevcut, B pozitif sayımlarda p75, C plato, D log) ilk 20'nin, tüm sıranın ve en yoğun %1'in nasıl değiştiğini verir. Hangi T/formun amaca uyduğunu belirleyen bir ölçüt (etiket, doğrulama) yoktur; Adım 5.4 vekil doğrulaması yalnızca makullük testi sağlar. Karar kullanıcıdadır.
- **Vekil doğrulaması henüz yok.** Endeks etiket kullanmaz; vekil etiketli yerleşim modeli ve ablasyon Adım 5.4'tedir. Endeksin gerçek ilgili-insan yoğunluğunu yansıttığına dair kanıt bu raporda yoktur.
- **Kendi hücre POI sızıntısı (Adım 5.4'e not).** Kategori sayımları hücrenin kendi POI'lerini içerir; vekil etiket aynı kategoriden üretilirse etiket özelliğin içinde sayılır. 5.4'te kendi hücre çıkarılmalı veya halka sayımı kullanılmalı ve ablasyonla raporlanmalıdır. Aday kuralı "POI > 0" içerdiğinden POI'ye dayalı etiketin pozitifleri otomatik aday olur (seçim etkisi).
- **Bileşenler arası bilgi tekrarı.** Bölüm 6'da `nufus_10dk` ile `isik` (0,90) ile; market profillerinde `nufus_10dk` – `poi_10dk` (0,94) ve indirim ile süpermarket formatlarında `nufus_10dk` – `cekim_*` (0,93-0,94) ile ticari ofiste `nufus_10dk` – `poi_10dk` (0,94) 0,9'u aşıyor; bu bileşenler büyük ölçüde aynı sıralamayı taşıyor ve pratikte tek bileşenin ağırlığı bu ağırlıkların toplamına yakın davranabilir. Yazılım profilinde `coworking_space` hem `diger_ofisler` hem `kafe_ortak_calisma` bileşeninde sayılır (kısmi örtüşme).
- **Profiller arası özdeş sütunlar.** Üç ulaşım sütunu özdeştir; iki ofis sütunu özdeştir; `kat10_kafe_restoran_ofis_okul_yogunlugu` = `kat10_ticari_ofis_ofis_yogunlugu` + `kat10_ticari_ofis_okul_universite` (5.3a değerlendirmesi). Profiller arasında endeks karşılaştırması bağımsız bilgi içermez.
- **Ham skor aralığı dar olabilir.** Endeks yüzdelik olduğu için ham toplamdaki küçük farkları 0-100 ölçeğine yayar; ilk 20'nin ham aralığı p95 − p5 aralığının küçük bir bölümüdür (Bölüm 3). Bu nedenle ilk 20 içindeki sıra farklarına anlam yüklenmemelidir; sıra aralıkları ve `ayirt_edilemez` bayrağı birlikte okunmalıdır.
- **Kapsam ve veri.** Overture ofis ve yazılım kategorilerinin kapsamı doğrulanmadı (Maslak, Levent gibi bilinen iş bölgelerinde sayılar kontrol edilmedi); 14.048 POI taxonomy'siz; `metro_station` kaydı az (27); sayımlar kuş uçuşu ve 10 dk hız varsayımı kalibre edilmemiştir. İBB raylı sistem verisi henüz bileşen değil.
- **Kısmi kapsamlı ilçeler.** İstanbul analiz dikdörtgeni bazı ilçeleri kısmen kapsar (karar 6, 17); ilk 20 tablolarında "kısmi" ile işaretlendi. Silivri kapsam dışıdır.
- **Aday kuralı.** Aday kuralı karar 24'e göredir; tek POI'li nüfussuz hücreler adaydır. Bu seçimin sıralamaya etkisi ölçülmedi.
- **Zaman sızıntısı.** Endeks etiket ve geçmiş/gelecek ayrımı kullanmaz; WorldPop 2025, VIIRS 2025, Overture 2026-11-18 sürümlerinin tarihleri ayrı ve doğrulama için henüz sınanmadı.
- **Döngüsellik.** Kümeleşme, ofis ve ulaşım bileşenleri kategori sayımlarıdır; ilerideki vekil etiket aynı kategorilerden türerse özellik ve etiket döngüsel olur (5.4'te özellik ailesi çıkarılacak).
- **Faz 2 farkı.** Faz 2 ile ham skor Spearman'ı 0,9999 düzeyindedir; fark aday kümesinin değişmesinden ve yüzdelik normalizasyonun aday içinde yapılmasından kaynaklanır (mahalle market için hücre düzeyinde açıklama Bölüm 7'de). Faz 2-4 çıktılarında il dışı hücrelerin yer aldığı sınırlılık olarak kalır.
- **Mutlak Spearman değerleri hücre bazında yorumlanmamalıdır.** Tüm hücrelerde 0,90-1,00 arası Spearman, ilk 20 listesinin sabit olduğu anlamına gelmez.

## Kullanıcıdan beklenen kararlar

Ajan seçim yapmaz. Madde 1 ve 2 karar 28 ile kapandı (kafe C_plato, p75 "varsayılan eşik"; ofis ve yazılım D_log1p); kalan açık kararlar madde 3-4 ve aşağıdaki "Karar 28 sonrası" notudur. Karar öncesi seçenek metni korunmuştur.

Karar 28 sonrası kullanıcıya bırakılanlar: (i) kafe eşik yüzdeliği (p75) kesinleştirilsin mi ("varsayilan" durumu duruyor; `reports/endeks-kafe-esik-duyarlilik-istanbul.md`); (ii) ilk 20 listelerinin yerel bilgiyle harita karşılaştırması (Bölüm 9.8-9.9: üç iş türünde liste Fatih-Beyoğlu-Şişli'de toplanıyor, listeler arası ortak hücre 11-15/20); (iii) profil metin temizliği karar 30 ile yapıldı (Bölüm 9.10).

1. **(Karar 28 ile kapandı) Kümeleşme formu** (ticari ofis, yazılım ofisi, kafe-restoran için ayrı ayrı verilebilir): A (mevcut tepe, doygunlukta düşen kol), B (tepe, T pozitif sayımlarda), C (plato; doygunlukta düz), D (log(1 + x), doygunluk yok). Profilin olumlu kümeleşme tarifi A/B'nin düşen koluyla, kafe-restoranın doygunluk olumsuzluğu C/D ile çelişir (Bölüm 2.2-2.3). Ek seçenekler (denenmedi): eşikten sonra yavaş azalan kol; ofis/yazılımda kümeleşmeyi monoton artı yapıp doygunluğu ayrı bileşen yapmak (profil değişikliği, kullanıcı onayı gerekir).
2. **(Karar 28 ile kapandı) T tanımı** (A/B/C için): aday hücrelerde yüzdelik (p50/p75/p90/p95), yalnızca sayımı > 0 olan hücrelerde yüzdelik, ya da elle değer; ilk 20 listesi seçime göre değişir.
3. Geçici onaylı ağırlıkların (Bölüm 5) kesinleştirilip kesinleştirilmeyeceği.
4. `nufus` / `isik` / `poi` / `cekim` bilgi tekrarı (Bölüm 6) için ağırlık değişikliği isteği olup olmadığı (bu adımda değiştirilmedi).

## Değişmezlik kanıtı (SHA-256, düzeltme 1 öncesi / sonrası)

> Not: Bu tablo tarihsel olup yalnızca **Adım 5.3b düzeltme 1** (karar 28 öncesi, A formu) için geçerlidir. Karar 28 (Adım 5.3c) kafe, ofis, yazılım parquet'lerini ve özet JSON'u bilerek değiştirmiştir; Adım 5.3d profil metin temizliği sonrası güncel SHA-256 ve eşitlik kanıtı Bölüm 9.3 ve 9.10'dadır. Aşağıdaki "Aynı" sütunu bu nedenle güncel durumu göstermez.

Ana endeks parquet'leri, profiller, `models/agirliklar.json`, Faz 2 skor dosyaları ve `features/firsat_skoru.parquet` bu düzeltmede değiştirilmedi.

| Dosya | Önce (ilk 16 hane) | Sonra (ilk 16 hane) | Aynı |
|---|---|---|---|
| `features/endeks_istanbul_kafe_restoran.parquet` | 82f77f8d26079b28 | 82f77f8d26079b28 | evet |
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | evet |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | evet |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | evet |
| `features/endeks_istanbul_ticari_ofis.parquet` | fee2bfc37f0be0e5 | fee2bfc37f0be0e5 | evet |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | d2a7f7f2534f738c | d2a7f7f2534f738c | evet |
| `models/profiller/kafe_restoran.json` | 59831a5e56cb8fe3 | 59831a5e56cb8fe3 | evet |
| `models/profiller/market.json` | 0da5f982b1050c84 | 0da5f982b1050c84 | evet |
| `models/profiller/ticari_ofis.json` | 577ed13dc03e0ad5 | 577ed13dc03e0ad5 | evet |
| `models/profiller/yazilim_ofisi.json` | 631b7270ce3b7453 | 631b7270ce3b7453 | evet |
| `models/agirliklar.json` | 563d9a0167231121 | 563d9a0167231121 | evet |
| `models/endeks_ozet_istanbul.json` | 1ff4a7af7f96e68a | 1ff4a7af7f96e68a | evet |
| `models/skor_indirim.parquet` | 359b8f08c757b754 | 359b8f08c757b754 | evet |
| `models/skor_mahalle_market.parquet` | a6d3fae9e9ad7062 | a6d3fae9e9ad7062 | evet |
| `models/skor_supermarket.parquet` | 5266178b8f1aa215 | 5266178b8f1aa215 | evet |
| `features/firsat_skoru.parquet` | 92a22c1b5f9df515 | 92a22c1b5f9df515 | evet |

Durum: değerlendirici denetimi bekliyor; "başarılı" kararı değerlendirici ve kullanıcıya aittir.
