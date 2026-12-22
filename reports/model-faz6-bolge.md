# Model raporu: faz6-bolge (6.1 bölge birleştirici, İstanbul, dört iş türü)

Tarih: 2026-12-19. Görev: `tasks/faz6-bolge-birlestir.md` (kurallar sonuçlardan önce commit edildi, b06f079). Bu raporda başarı ya da kalite hükmü verilmez; değerlendirmeyi değerlendirici ve kullanıcı yapar.

## Sade özet

- Çözünürlük 9 aday hücreler (18.071) çözünürlük 8 bölgelerine toplandı: 3.395 bölge. En az 4 aday hücresi olan 2.600 bölge sıralandı; 795 bölge (1 hücreli 270, 2 hücreli 285, 3 hücreli 240) sıralanmadı ve katmanda "sıralanmadı (aday hücre < 4)" ile hücre sayısıyla duruyor. Bölge ve hücre sayıları dört iş türünde aynıdır (aday hücre kümesi aynı).
- Bölge skoru, bölgedeki aday hücrelerin `endeks` ortalamasıdır. Sıra aralığı her ağırlık denemesinde (1.000 deneme, seed 20261208, ağırlıklar 0,8-1,2 katı) hücre endeksi yeniden hesaplanıp bölgeler yeniden sıralanarak bulundu (%5 ve %95 yüzdeliği); hücre aralıklarının ortalaması alınmadı.
- Sıra aralığı genişliği (p95 - p5, sıralanan 2.600 bölge): market ortanca 53 (en geniş 335), kafe-restoran 35 (243), ticari ofis 33 (177), yazılım ofisi 36 (213). İlk 10 bölgede ortanca genişlik market 4,5; kafe-restoran 1; ticari ofis 3; yazılım ofisi 3. Aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Sağlama dört iş türünde tuttu: nokta hücre endeksi endeks dosyasıyla birebir aynı (en büyük fark 0), denemeler yeniden üretildi (hücre sıra aralığı p5 ve p95 dosyayla birebir aynı), bölge skoru bağımsız bir `groupby` ile eşleşti (en büyük fark 4,3e-14).
- Bu bir göreli ön eleme ve sıralama çıktısıdır; ciro, satış veya yaya sayısı tahmini değildir.

## Durum

Hesap ve testler tamamlandı; değerlendirici denetimi bekliyor. Commit yapılmadı.

## Üretilen dosyalar

- `tools/bolge_birlestir.py` (şehir ve iş türü parametreli; var olan çıktının üzerine yazmaz, `--yeniden` yalnızca kendi çıktılarını üretir), `tests/test_bolge.py` (29 test: 25 uydurma veriyle, 4 gerçek katman değişmezi).
- `data/uygulama/istanbul/bolge_<iş türü>.parquet`, `bolge_<iş türü>_deneme.npy` (deneme x sıralanan bölge skor matrisi, süzgeçli yeniden sıralama için), `bolge_<iş türü>_meta.json` (git dışı; `.gitignore` içinde `data/uygulama/`).
- `models/bolge_ozet_istanbul.json` (yalnızca özet; bölge ya da hücre kimliği listesi yok).
- Geçici (git dışı): `gecici/bolge/bagimsiz_kontrol.py`, `gecici/bolge/bagimsiz_nokta.py` (bağımsız yeniden hesap betikleri).

## Uygulanan kurallar (görev dosyasıyla aynı; sapma yok, yorum gerektiren yerler Bölüm 5'te)

1. Bölge = `h3.cell_to_parent(h, 8)`. 2. Bölge skoru = aday hücre `endeks` ortalaması. 3. Aday hücre < 4: sıralanmaz. 4. Büyük skor = 1; eşitlikte bölge kimliği sözlük sırası. 5. Aralık: her denemede bölgeler yeniden sıralanır, p5-p95. 6. Süzgeçli sıra seçilenler içinde, her denemede yeniden sıralanarak; şehir sırası da döner. 7. Çoğunluk ilçesi (eşitlikte `adm2_pcode` sözlük sırası), çok ilçeli bölgede `ilce_coklu` ve liste. 8. Kapsama oranı ve durumu; hiç kapsanmayan ilçe seçilemez. 9. Rakip toleransı yalnızca rakip bileşeni olan profilde (market); diğerlerinde "uygulanmaz". 10. En etkili üç etken tek sözlükle adlandırılır. 11. Market rakip notu sayıları şehrin verisinden. 12. Sorgu en iyi 3 bölgeyi döndürür.

## Sayılar (`models/bolge_ozet_istanbul.json`)

| iş türü | bölge | sıralanan | sıralanmayan | aralık genişliği ortanca (en geniş) | ilk 10 genişlik ortanca (en geniş) | genişlik > 100 olan bölge | nokta sıra aralık içinde |
|---|---|---|---|---|---|---|---|
| market | 3.395 | 2.600 | 795 | 53 (335) | 4,5 (46) | 468 | 2.600 / 2.600 |
| kafe-restoran | 3.395 | 2.600 | 795 | 35 (243) | 1 (4) | 77 | 2.599 / 2.600 |
| ticari ofis | 3.395 | 2.600 | 795 | 33 (177) | 3 (4) | 51 | 2.598 / 2.600 |
| yazılım ofisi | 3.395 | 2.600 | 795 | 36 (213) | 3 (4) | 78 | 2.600 / 2.600 |

- Sıralanan bölgelerde aday hücre sayısı: 4 hücreli 251, 5 hücreli 304, 6 hücreli 328, 7 hücreli 1.717 (ortalama 6,35).
- Birden çok ilçede aday hücresi olan bölge: 377 (sıralanan 355, sıralanmayan 22). Sıralanan bölgelerin bulunduğu ilçe sayısı 38 (Silivri'nin aday hücresi yok).
- Kısmi kapsamlı ilçelere (Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik, Şile) atanmış sıralanan bölge: 995.
- Market rakip değeri (bölge aday hücrelerinin `ham_rakip` ortancası; sıralanan bölgeler): ortanca 1, %95'i 24, en büyük 57. Tolerans eşikleri (sıralanan bölgelerin dağılımından): orta = 18 (90. yüzdelik), düşük = 7 (75. yüzdelik). Elenen bölge sayısı şehir genelinde: orta 240, düşük 630 (2.600 bölgeden). Diğer üç iş türünde tolerans "uygulanmaz".
- Market rakip notu sayıları (2026-11-18.0 veri dosyasından hesaplandı): BİM kayıt 75; zinciri bilinmeyen mağaza 3.593 (toplam 9.560 mağaza). Karar 50'deki sayılarla aynıdır.
- İlk etken (en büyük ortalama katkı) dağılımı, sıralanan bölgelerde: market nüfus 1.577, rakip 710, çekim 305, ışık 8; kafe-restoran ofis-okul yoğunluğu 1.307, kümelenme 1.022, nüfus 261, ışık 9, ulaşım 1; ticari ofis ofis yoğunluğu 2.401, ulaşım 119, nüfus 61, POI 19; yazılım ofisi sektör kümesi 2.366, üniversite 104, ulaşım 67, diğer ofisler 56, ışık 6, nüfus 1.

## Sağlama (dört iş türünde de tuttu)

| ölçüt | sonuç |
|---|---|
| nokta (varsayılan ağırlık) hücre endeksi, endeks dosyasındaki `endeks` ile en büyük mutlak fark | 0 |
| nokta ham skor (B x w) dosyadaki `ham_skor` ile | 2e-16 altı (0) |
| yeniden üretilen denemelerden hücre sıra p5 ve p95, dosyadaki `sira_p5` ve `sira_p95` ile | 0 ve 0 (1.000 deneme, aynı seed ve kural) |
| `katki_*` sütunları, ağırlık x bileşen ile | 0 |
| bölge skoru, bağımsız `pandas.groupby().mean()` ile | 4,3e-14 |
| hücre ilçesi (`hucre_ilce`), endeks dosyasındaki `adm2_pcode` ile uyumsuz hücre | 0 |
| bölge ilçe hücre toplamı = aday hücre toplamı | evet |

Tolerans 1e-9; tutmasaydı çalışma durur ve hiçbir dosya yazılmazdı (testle sınandı). Ayrıca `gecici/bolge/bagimsiz_kontrol.py` hücre-sıra denemelerini bağımsız bir pandas koduyla bölge düzeyinde yeniden üretti: dört iş türünde bölge sıra p5 ve p95 katmanla birebir aynı (fark 0).

## Örnek üç sorgu (yalnızca ilçe adı ve sayılarla)

Her sorgu en iyi 3 bölgeyi döndürür; burada yalnızca ilk bölgenin satırı gösterilir. Bölge kimliği yazılmadı.

1. **Market, bütün İstanbul, rakip toleransı yüksek (süzgeç yok).** Küme 2.600 bölge. Sıra 1: ağırlıklar değişince 1-2; skor 99,85; 7 aday hücre; çoğunluk ilçesi Güngören (6 hücre; 1 hücre Bahçelievler, `ilce_coklu`); kapsama tam; veri kaynağında kayıtlı market mağazası 11 (ortanca). Sıra 2: 2-3, Sıra 3: 3-6. En etkili üç etken: yürüme mesafesindeki nüfus, Huff beklenen çekim, gece ışığı; üçü de aday hücreler arasında yüksek düzeyde.
2. **Kafe-restoran, Kadıköy.** Küme 30 bölge (Kadıköy'e atanmış sıralanan). Sıra 1 (30 bölge içinde; ağırlıklar değişince 1-1); şehir genelinde sıra 12 (2.600 bölge içinde; 9-16). Üç bölgenin şehir sırası 12, 36, 56 (aralıklar 9-16, 28-45, 52-66). Rakip toleransı: "uygulanmaz" (profilde rakip bileşeni yok), elenen bölge 0. Etkenler: ofis-okul yoğunluğu, kafe-restoran kümelenmesi, nüfus.
3. **Market, Şile, rakip toleransı düşük.** Şile kısmi kapsamlı (kapsama oranı %29,5): kartta uyarı çıkar. Küme 99 bölge; eşik 7; elenen bölge 0. Sıra 1 (99 bölge içinde; 1-1), şehir genelinde sıra 1731 (2.600 bölge içinde; 1717-1747); skor 33,62. Bölgenin veri kaynağında kayıtlı rakibi yok (0, çevrede market olmadığı anlamına gelmez). Bu örnek, ilçe içindeki 1. sıranın şehir genelinde çok aşağıda olabileceğini gösterir; iki sıra birlikte okunmalıdır.

Ek kontrol: Silivri seçilince "bu ilçe hiç kapsanmıyor; seçilemez" hatası döner. Pendik ve Tuzla birlikte, rakip toleransı orta seçilince 284 bölgeden 7'si elenir, küme 277 olur.

## Sınırlılık

Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.

Bu rapordaki her sıralama, yanında verilen sıra aralığıyla ve bu sınırlılıkla birlikte okunmalıdır. Kira ve bütçe bilgisi içermez. Ağırlıklar kalibre edilmedi: market profili onaylı, diğer üç profil geçici onaylıdır (karar 11); varsayılan ağırlıklar kullanıldı.

## Bölüm 5. Yorum gerektiren noktalar (görev dosyasıyla çelişmeyen kararlar)

- **Denemelerde hücre skoru:** her denemede hücre `endeks` değeri (ham skorun aday içi yüzdeliği x 100) yeniden hesaplanır; bölge skoru bunların ortalamasıdır (kural 2 ile aynı tanım).
- **Skorun yuvarlanması:** sıralamadan önce skor 9 ondalığa yuvarlanır; toplama sırasından doğan 1e-14'lük gürültü eşitliği bozmasın diye. Eşitlikte bölge kimliği sözlük sırası.
- **Aralığın gösterimi:** katmanda p5, p50, p95 kesirli (doğrusal aradeğer, hücre aracıyla aynı yöntem) saklanır; kartta gösterilen aralık `sira_alt = taban(p5)`, `sira_ust = tavan(p95)` tam sayılarıdır (görünen aralık p5-p95'i kapsar). Nokta sıra kimi bölgede aralığın dışına düşebilir (kafe-restoran 1, ticari ofis 2 bölge).
- **Kural 10 ("mutlak değerce"):** katkı = ağırlık x bileşen değeri, ters işaretli bileşende değer 1 - yüzdelik olduğundan her katkı sıfır veya pozitiftir; "mutlak değer" fiilen katkının kendisidir. "Yön" olarak profil işareti verilir (hangi değerin skoru artırdığı: nüfus için yüksek, rakip için düşük). Bunun yanında ham değişkenin aday hücreler içindeki düzeyi (düşük, orta, yüksek) ayrıca döner; çünkü büyük ağırlıklı bileşen, bölgede düşük düzeyde bile en büyük katkıyı verebilir (örnek 3'te nüfus orta düzeyde). Kartta "yüksek olması skoru artırır" tek başına, değişkenin o bölgede yüksek olduğu anlamına gelmez; `seviye` alanı birlikte gösterilmelidir.
- **Elenen bölge sayısı:** seçilen ilçe kümesindeki sıralanan bölgelerden, rakip değeri eşiğin (kesin) üstünde olanlar; tolerans yüksek ya da uygulanmaz ise 0 ve durum metni ("süzgeç yok", "uygulanmaz") ayrıca döner. Eşikler şehirdeki bütün sıralanan bölgelerden hesaplanır, ilçe seçimine göre değişmez.
- **Rakip değeri 0 olan bölge:** "veri kaynağında kayıtlı rakip yok (0, çevrede market olmadığı anlamına gelmez)" yazılır; "rakip yok" tek başına yazılmaz.

## Bilinmeyenler ve riskler

- **Döngüsellik:** market için rakip, çekim ve POI bileşenleri aynı kaynaktan (Overture); kafe, ofis ve yazılım profillerinde kümelenme bileşenleri ve POI sayımları da Overture kategorilerine dayanır. Bölge toplaması bu bağımlılığı değiştirmez, yalnızca yoğunlaştırır.
- **Zaman sızıntısı:** girdiler Overture 2026-11-18, WorldPop 2025 ve VIIRS ile kurulmuş mevcut endeks dosyalarıdır; yeni veri okunmadı, 2026-10-21 ve 2026-12-16 arşivleri açılmadı, `data/firma/` açılmadı. Bölge katmanı endeksin işlenmiş hâlidir; endeksin ileriye dönük testi (en erken 2027-06) bu katmanı ayrıca sınamaz.
- **Bölge toplamasının anlamı:** bölge skoru, yalnızca aday hücrelerin (aday_f5 kuralı) ortalamasıdır; bölgenin aday olmayan hücreleri (su, boş alan, kapsam dışı) hesapta yoktur. 4-7 hücreli bölgeler aynı ağırlıkla karşılaştırılır; 4 hücreli bölgenin ortalaması 7 hücreliden daha gürültülü olabilir (etkisi sınanmadı).
- **Sıra aralığı yalnızca ağırlık belirsizliğidir:** hücre özellikleri (Overture kapsamı, WorldPop vekili, ışık vekili) ve işaret kararlarının belirsizliğini içermez. Market aralıkları diğer üç iş türünden geniştir (ortanca 53 ve 33-36; genişliği 100'ün üstünde olan bölge 468 ve 51-78); nedeni sınanmadı.
- **En etkili etken ağırlıktan etkilenir:** ticari ofiste 2.600 bölgenin 2.401'inde, yazılım ofisinde 2.366'sında ilk etken en büyük ağırlıklı bileşendir. Bu, "bölgeyi ayıran etken" yerine "skora en çok katan bileşen" olarak okunmalıdır; bölgeler arası ayrım için ayrı bir ölçü kurulmadı.
- **Sayısal gürültü ve eşitlikler:** hücre `endeks` değeri yüzdelik sıradır ve bağlı hücrelerde (aynı ham skor) ortalama sıra kullanılır. Ham skorda benzersiz değer sayısı market 17.844, kafe-restoran 17.599, ticari ofis 17.818, yazılım ofisi 17.148 (18.071 hücrede). Endeksi üreten aracın matris çarpımı bellek düzenine duyarlıdır: aynı sütunları `DataFrame.to_numpy()` ile (sütun ağırlıklı düzen) çarpıp bağımsız hesaplayan biri, bağlı hücrelerde bölge skorunda 0,0014-0,0022'ye kadar fark ve 0-16 bölgede 1 sıralık fark bulur (kafe-restoran 4, ticari ofis 6, yazılım ofisi 16 bölge; market 0). Bu araç endeksi üreten aracın düzenini (`np.ascontiguousarray`) kullanır ve dosyayla birebir eşleşir; bağımsız hesapta endeks dosyasındaki `endeks` sütunu esas alınmalı ya da aynı düzen kullanılmalıdır. Bu bir hata değil, bağlı hücrelerde kayan nokta toplama sırasının sonucudur; etkisi yukarıdaki sınırla ölçüldü.
- **Kısmi kapsam:** kısmi kapsamlı ilçelerde sıralanan 995 bölge, ilçenin yalnızca kapsanan parçasını temsil eder; kapsam dışı kısmın ne kadar farklı olduğu bilinmiyor. Çatalca (%12) ve Şile (%29,5) bu açıdan en zayıf iki ilçedir.
- **İlçe süzgecinde şehir sırası:** seçilen ilçede 1. sıra, şehir genelinde çok aşağıda olabilir (örnek 3); kartta iki sıra birlikte gösterilmelidir.
- **Çok ilçeli bölge:** bölge çoğunluk ilçesine yazılır; 377 bölge birden çok ilçede aday hücre içerir. İlçe süzgecinde yalnızca atanan ilçeden seçilir; diğer ilçedeki hücreler o ilçenin sorgusunda görünmez.
- **Rakip değeri:** `ham_rakip`, 10 dk yürüme yarıçapındaki (kuş uçuşu) veri kaynağı mağaza sayısıdır; kaynakta eksik kayıt ve çift kayıt vardır (karar 50). Toleransın "düşük" seçilmesi, çevresinde kaynakta çok mağaza kayıtlı bölgeleri eler; kaydı eksik bölgeler elenmez.
- **Katmanın kimlik içermeyen özeti:** `models/bolge_ozet_istanbul.json` bölge ya da hücre kimliği içermez; bölge kimliği ve koordinatı yalnızca git dışı katmanda bulunur.
- **Spor salonu** bu görevde yoktur (6.2b ayrı görev); araç iş türü listesine eklendiğinde aynı sağlama uygulanır.

## Kontroller

- **Tam pytest:** 901 geçti, 0 hata (258 sn; `tests/test_bolge.py` 29 test (25 uydurma veri, 4 gerçek katman)).
- **Ad taraması (`tools/ad_taramasi.py`):** TEMİZ (bulgu yok); çalışma ağacı ve index tarandı.
- **İlk kayıt (`tools/ileriye_kayit.py --sehir istanbul --dogrula`):** DOĞRULAMA: TAMAM (14 dosya).
- **İkinci kayıt (`tools/market_tek.py --sehir istanbul --dogrula`):** DOĞRULAMA: TAMAM (3 dosya).
- **Dokunulmayan dosyalar:** `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt ve `features/` endeks dosyaları değişmedi (kayıt kontrolleri TAMAM; bu araç yalnızca okur).
- **Yasak ifadeler (karar 52):** testte katman metinleri, sorgu çıktısı, uyarı ve aralık notu ile özet JSON, görev dosyasındaki beş yasak kökün küçük harfe çevrilmiş metinde aranmasıyla tarandı (bulgu yok); kökler bu raporda yazılmadı. Karar 51'in zorunlu "doğrulanmamış" ifadesi bu köklerle eşleşmez ve izinlidir.
- Proje dışına dosya yazılmadı; geçici dosyalar `gecici/bolge/` altında.

## Ek: spor salonu (Faz 6.2b 3. adım, karar 55; görev: `tasks/faz6-spor-salonu-bolge.md`)

Bu ek, 6.1'in dört iş türüne spor salonunu beşinci iş türü olarak ekler. Yukarıdaki "Spor salonu bu görevde yoktur" satırı 6.1 anındaki durumdur; bu ek onu günceller. Spor salonu endeksi yaya akışı testine girmedi; göreli, doğrulanmamış bir ön eleme göstergesidir. Kalite kontrolü geçmedi: iş türü "yalnızca endeks" ve Zayıf etiketlidir (en çok 37/50; etiketler kullanıcı adına vekil etiketi, insan elle kontrolü yapılmadı; `reports/model-faz6-spor-salonu-endeks.md`).

**Araç değişikliği (en küçük):** `tools/bolge_birlestir.py` içinde `EK_IS_TURLERI = ("spor_salonu",)` ve `TUM_IS_TURLERI` eklendi; `IS_TURLERI` (varsayılan dört iş türü) değişmedi. Profil yolu `models/profiller_v2/spor_salonu.json`, endeks `features/endeks_istanbul_spor_salonu.parquet`. 13 kural değişmedi. İş türüne özgü yalnızca iki şey var: etken adı ("çevredeki spor salonu sayısı"; `ETKEN_AD_IS_TURU`) ve rakip metni ("spor salonu"; market ve mağaza demez, BİM notu çıkmaz). Spor salonu katmanında ek `rakip_birimi` sütunu var; eski dört katmanda bu sütun yoktur ve `sorgu` o durumda eski market metnini aynen üretir. `--is-turu spor_salonu` yalnızca spor salonu katmanını yazar ve `models/bolge_ozet_istanbul.json` dosyasına bölüm ekler; dört eski bölümün içeriği değişmez.

**Sayılar (`models/bolge_ozet_istanbul.json`, spor salonu bölümü):**

| ölçü | değer |
|---|---|
| bölge / sıralanan / sıralanmayan | 3.395 / 2.600 / 795 (1 hücreli 270, 2 hücreli 285, 3 hücreli 240; dört iş türüyle aynı küme) |
| aralık genişliği (p95 - p5) ortanca (p5-p95; en geniş) | 89 (11-259; 466); genişliği 100'ün üstünde olan bölge 1.154 |
| ilk 10 bölgede aralık genişliği ortanca (en geniş) | 7 (26) |
| nokta sıra aralık içinde | 2.600 / 2.600 |
| çok ilçeli bölge / kısmi kapsamlı ilçede sıralanan bölge / ilçe sayısı | 377 / 995 / 38 |
| ilk etken dağılımı (sıralanan bölgeler) | nüfus 1.377, rakip 1.223 |
| rakip değeri (bölge aday hücrelerinin `ham_rakip` ortancası) | ortanca 0, p95 12, en çok 58; sıralanan bölgelerin %58,4'ünde 0 |
| **tolerans eşikleri** (sıralanan bölgelerin rakip dağılımı) | orta = 7 (90. yüzdelik), düşük = 3 (75. yüzdelik) |
| elenen bölge sayısı (şehir genelinde, 2.600 bölgeden) | orta 257, düşük 558 |

Aralıklar dört iş türünden belirgin geniştir (market ortanca 53, diğerleri 33-36; spor salonu 89). Nedeni sınanmadı; rakip bileşeninin ağırlığı (0,25) ve rakip sayısının 0 olduğu çok sayıda bölgede küçük ağırlık değişimlerinin sıralamayı kaydırması olası açıklamalardır, ölçülmedi. Aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.

**İlk 10 bölge:** ilçe dağılımı Zeytinburnu 2, Fatih 2, Küçükçekmece, Bahçelievler, Bağcılar, Bayrampaşa, Şişli ve Ümraniye 1'er. Bu 10 bölgenin rakip değeri (ortanca) 0 ile 17 arasındadır; yalnızca 1'inde 0'dır. Bu, hücre düzeyindeki "ilk 10 hücrenin hepsinde rakip 0" bulgusundan farklıdır: bölge değeri bölgedeki aday hücrelerin ortancasıdır ve bölge toplaması hücre düzeyindeki üst uç özelliğini taşımaz.

**Örnek sorgu (bütün İstanbul, rakip toleransı yüksek):** küme 2.600 bölge. Sıra 1: ağırlıklar değişince 1-2, çoğunluk ilçesi Küçükçekmece, veri kaynağında kayıtlı spor salonu 3 (ortanca); Sıra 2: 2-3, Zeytinburnu, 1; Sıra 3: 1-6, Zeytinburnu, 6. En etkili üç etken: yürüme mesafesindeki nüfus, ofis ve ortak çalışma alanı yoğunluğu, gece ışığı (üçü de aday hücreler arasında yüksek düzeyde). Rakip toleransı orta seçilince küme 2.343 bölge (257 elenir), ilk üç bölge aynı kalır. Rakip değeri 0 olan bölgede metin "veri kaynağında kayıtlı rakip yok (0, çevrede spor salonu olmadığı anlamına gelmez)" der.

**Sağlama (6.1 ile aynı; tuttu):** nokta hücre endeksi endeks dosyasıyla fark 0; ham skor fark 0; denemelerden hücre sıra p5 ve p95 dosyayla fark 0; `katki_*` fark 0; bölge skoru bağımsız `groupby` ile fark 4,3e-14; hücre ilçesi uyumsuzluğu 0; ilçe hücre toplamı = aday hücre toplamı. Tolerans 1e-9. Bağımsız betik (`gecici/spor_salonu/bagimsiz_bolge_kontrol.py`, endeksi üreten aracın bellek düzeniyle): bölge skoru farkı 4,3e-14, sıra birebir aynı, bölge sıra p5 ve p95 farkı 0. (Yukarıdaki "Sayısal gürültü ve eşitlikler" bellek düzeni notu burada da geçerlidir.)

**Dört eski katmanın değişmediği (SHA-256):** 12 dosyanın (dört iş türü x parquet, deneme matrisi, meta) SHA-256 değerleri bu görevden önce ve sonra alındı ve aynı kümedir; dosya tarihleri 2026-12-19 11:55'tir (yeniden yazılmadı). Katman parquet dosyaları: market `a8b00624...2192cc`, kafe-restoran `b072c5b7...c846dd`, ticari ofis `3f2e95d6...39c25d`, yazılım ofisi `e1c17f33...797c84`; tam değerler `tests/test_bolge_spor_salonu.py` içindedir ve test onları denetler. Dört iş türü için 3'er sabit sorgunun (şehir geneli; ilk ilçe, orta tolerans; ilk üç ilçe, düşük tolerans) kanonik JSON SHA-256 değeri de testte sabittir; ayrıca eski araç sürümü (git HEAD) ile yeni sürüm 96 sorguda (4 iş türü x 8 ilçe seçimi x 3 tolerans) birebir aynı çıktı verdi. `models/bolge_ozet_istanbul.json` içinde dört eski bölüm ve `meta` bölümü git HEAD'deki dosyayla birebir aynıdır (yalnızca `spor_salonu` bölümü eklendi). Meta dosyalarındaki endeks ve profil SHA-256 değerleri disktekilerle eşleşir (beş iş türü).

**Bilinmeyenler (ek):** spor salonu bölge sıralaması da rakip kapsamı eksikliğine (kaynakta kayıt yok, salon yok demek değildir) ve vekil nüfus, ışık ve ofis bileşenlerine bağlıdır; ağırlıklar varsayılan ve kaynaksızdır. Spor salonu endeksi nüfus sıralamasına çok yakındır (Spearman 0,939).
