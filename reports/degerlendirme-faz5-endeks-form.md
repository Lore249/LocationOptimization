Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.3c — seçilen kümeleşme formlarıyla endeksin yeniden üretimi (İstanbul)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-10. Görev: `tasks/faz5-endeks-form.md` (bağlayıcı), karar 28 (`tasks/kararlar-faz5.md`). Denetlenen rapor: `reports/model-faz5-endeks.md` Bölüm 9 ve iki yeni kullanıcı raporu. Son commit 3bf3f77; denetim çalışma kopyası üzerinde yapıldı. Hiçbir proje dosyası değiştirilmedi; bağımsız hesap betikleri proje dışındaki geçici klasörde çalıştırıldı ve proje kodunu içe aktarmadı (scipy `rankdata` ile kendi yüzdelik/sıra hesabı). Tek istisna: rapor metninin yeniden üretilebilirliğini sınamak için `tools/endeks_rapor.py` fonksiyonları dosyaya yazdırılmadan, bellekte çağrıldı.

Kapı bağlamı: bu iş Kapı 5'in (Model) bir ara adımıdır. Kapıyı yalnızca kullanıcı geçirir; bu KABUL kapı onayı değildir.

## Kontrol tablosu

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Test paketi | Geçti | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `322 passed in 30.33s` (ajanın iddiası 322; görev 308 + yeni bekliyordu, +14). |
| 1b | Yeni/değişen kodda ağ, silme, kabuk, null bayt | Yok | `tools/endeks.py`, `tools/endeks_calistir.py`, `tools/endeks_rapor.py`, `tests/test_endeks.py`: null bayt 0; `requests/urllib/http/socket/subprocess/os.system/shutil/unlink/rmtree/os.remove/Popen/eval/exec` eşleşmesi yok. |
| 2 | Profil farkı yalnızca izinli alanlarda | Uygun | HEAD ile çalışma kopyası JSON düzleştirilerek karşılaştırıldı. Kafe 7, ofis 6, yazılım 6 farklı yol; hepsi `kumelesme_form`, `esik_tanimi`, `esik_durumu`, `tanim`, `kural` alanlarında. İzinsiz alan değişimi: 0. Market profili: 0 fark. Ağırlık toplamı dördünde de 1,0; `durum` aynı (gecici_onay / onayli). |
| 2b | Form ve eşik tanımı karar 28'e uygun | Uygun | Kafe: `C_plato`, `esik_tanimi` = "sayımı > 0 olan aday hücrelerde 75. yüzdelik", `esik_durumu` = `varsayilan`. Ofis ve yazılım: `D_log1p`, `esik_tanimi` = null. Bileşen ve `rakip_kumelesme` formları tutarlı. |
| 2c | Kod formu profilden okuyor, varsayılan atamıyor, testli | Uygun | `kumelesme_ayari`: alan yoksa, form bilinmiyorsa, eşik tanımı formla uyumsuzsa veya bileşen/rakip_kumelesme formu çelişiyorsa `EndeksHatasi`. `calistir_profil` eski `ANA_YUZDELIK`/`bilesen_matrisi` yerine `kumelesme_ayari` + `bilesen_matrisi_formlu` kullanıyor. Testler: `test_kumelesme_ayari_form_alani_yok_acik_hata`, `..._bilinmeyen_form_hata`, `..._tutarsizliklar_hata`, `test_main_formu_profilden_okur_ve_yazar`, `test_main_form_alani_yoksa_hata`, `test_gercek_profillerde_form_alanlari_ve_agirlik_toplami`. |
| 3 | Bağımsız yeniden hesap: kafe (C, T = pozitiflerde p75) | Birebir | Ham girdilerden (`h3_ozellikler_istanbul`, `kategori_10dk_istanbul`, `aday_f5`) 18.071 aday; ham skor en büyük mutlak fark 0,0; endeks farkı 0,0; sıra 18.071/18.071 eşit; T = 36,0. Tüm `ham_*` ve `p_*` sütunları eşit. |
| 3b | Bağımsız yeniden hesap: ticari ofis (D) | Birebir | Ham skor farkı 0,0; endeks farkı 0,0; sıra 18.071/18.071 eşit. Yazılım ofisi de aynı biçimde birebir. |
| 3c | Kafe T değerleri ve ilk 20 örtüşmesi | Birebir | Pozitif sayımlı 11.126 hücre. p60: T = 18, ilk 20 ortak 20/20, ilk 100 100/100, ilk 500 490/500, Spearman 0,9996, bağ grubu (sayım ≥ T) 4.573. p75: T = 36, bağ 2.839. p90: T = 77, ilk 500 439/500, Spearman 0,9999, bağ 1.120. İlk 20'de sayım 190–751. Rapordaki tabloyla aynı. |
| 3d | Market değişmedi | Doğrulandı | SHA-256 önekleri: indirim 339a9efcb83840d5, süpermarket b0e9e24d9ca6586b, mahalle market 54497aa14fd2a4b0. Bu önekler commit'li HEAD raporunda (`git show HEAD:reports/model-faz5-endeks.md`, "Değişmezlik kanıtı" tablosu) önceki değer olarak kayıtlı; yani "önce" değeri ajandan bağımsız olarak doğrulandı. Ayrıca üç market formatı ham girdiden bağımsız hesapla birebir; özet JSON'da market bölümlerinin HEAD'e göre tek farkı yeni `kumelesme: null` anahtarı. Market PNG'leri `git status`'ta değişmiş görünmüyor (bayt aynı). |
| 3e | Sıra aralığı (seed 20261208, 1000 deneme, U(0,8; 1,2)) | Birebir | Kafe ve ticari ofis için tüm aday hücrelerde `sira_p5`, `sira_p95`, `p_ilk20` kendi oynatmamla `np.allclose` = True. İlk 20 p5–p95 değerleri rapor tablolarıyla aynı (ör. kafe 1. sıra 1–3, ofis 1. sıra 1–1, ofis 20. sıra 18–24, p_ilk20 0,47). |
| 3f | En yoğun %1 sıra ortancası | Birebir | Kafe 208, ofis 193, yazılım 396 (en iyi sıra her üçünde 1). |
| 4 | `reports/endeks-ilk20-ilceler-istanbul.md` hücre hücre | 6/6 liste, 120/120 satır hatasız | Her satır parquet'te (sıra, lat/lng ±6e-6) tekil hücreyle eşleşti; p5 aşağı / p95 yukarı yuvarlama, `İlk 20'de kalma`, ilçe adı (`adm2_pcode` → `ilce_kapsam_istanbul.csv` adı) ve "kısmi" işareti (csv `durum`) altı listenin hepsinde tutarlı; toplam hata 0. İlçe dağılımları (kafe Fatih 8/Şişli 8/Beyoğlu 4; ofis Beyoğlu 8/Şişli 8/Fatih 4; yazılım Şişli 12/Beyoğlu 7/Beşiktaş 1) doğru. Sınırlılık notu var (sıra aralığı form/eşik belirsizliğini içermez; vekil; kalibrasyon yok; ciro değildir). |
| 4b | Aynı dosyanın üreticiyle yeniden üretilebilirliği | Küçük sapma (bulgu B1) | `kafe_esik_rapor` çıktısı diskteki dosyayla bayt düzeyinde aynı. `ilk20_rapor` çıktısı bir cümle farklı: diskteki dosyada "ham skoru eşit hücreler aynı sırayı alır (bağlarda en küçük sıra)" cümlesi yok. `tools/endeks_rapor.py` dosyası rapordan 5 saniye sonra değiştirilmiş (15:37:25 → 15:37:30). |
| 5 | `reports/endeks-kafe-esik-duyarlilik-istanbul.md` | Uygun | p75 satırı "(varsayılan eşik)" işaretli, metinde de kalın. Tablo bağımsız hesapla tutarlı (3c). 3-5 cümlelik sade açıklama ve sınırlılık bölümü var. |
| 6 | Ana rapor Bölüm 9 ve A formu uyarıları | Uygun | Bölüm 9.1–9.9 var (önce/sonra tablosu, kod, SHA tablosu, dağılım, sıra aralığı, duyarlılık, eşik, ilçe, bilinmeyenler). Başa (satır 7), Bölüm 2 (satır 88), Bölüm 3 (321), 4 (343), 5 (356) ve 8 (561) başlarına "A formudur (karar 28 öncesi)" notları eklenmiş. |
| 6b | Önceki değerlendirmenin üç küçük bulgusu | Düzeltilmiş | Bölüm 7: "hepsi il dışı veya ilçesiz, yani `adm2_pcode` boş". Satır indeksleri (16283, 7305, 16281) h3 kimlikleriyle değiştirilmiş. Bölüm 2.3: "aşağıdaki tablolarda" → "yukarıdaki form tablolarında ve Bölüm 2.2 tanı tablosunda". |
| 7 | Histogram | Var, dar değil | Üç PNG yeniden üretilmiş; kafe ham toplam yaklaşık 0,19–0,96 arasında iki tepeli yayılıyor. Rapordaki p95 − p5 değerleri 0,59–0,69. |
| 8 | Mutlak yerel yol, ciro, siyasi veri, "başarılı" | Yok / uygun | Raporlarda ve yeni kodda yerel yol yok. "ciro" yalnızca olumsuzlama bağlamında ("ciro değildir"). Siyasi veri yok. "başarılı" tek yerde, "kararı değerlendirici ve kullanıcıya aittir" bağlamında; bu cümle HEAD'de de vardı. |
| 8b | Proje kökündeki boş "C:" klasörü | Bu adımla ilgisiz | Değişiklik zamanı 2026-12-08 10:19:40; bu, commit d460a28'den ("data/islenmis/ depodan çıkarıldı ve git dışı yapıldı", 10:18:59) 41 saniye sonrası. Tahmin (kanıtlanmadı): o sırada bir araç veya komut Windows yolunu ("C:..." biçiminde) mutlak değil göreli yol olarak yorumlayıp proje kökünde "C:" adlı klasör açtı. Klasör boş; dokunulmadı. |

## Yöntem gözlemi (madde 7): iş türleri arası ilk 20 ortaklığı

Bağımsız ölçüm (18.071 aday, ham skor):

| Durum | Kafe–ofis ilk 20 ortak | Kafe–yazılım | Ofis–yazılım | Spearman kafe–ofis / ofis–yazılım |
|---|---|---|---|---|
| Seçilen formlar (C / D) | 13 | 11 | 15 | 0,980 / 0,982 |
| Eski A formu | 0 | 0 | 0 | 0,933 / 0,947 |
| Kümeleşme bileşeni tamamen çıkarılmış (kalan ağırlıklar 1'e normalize) | 14 | 13 | 14 | 0,988 / 0,982 |

Üç listede ortak hücre 10; birleşim 31 hücre. Ajanın iddiası (11–15/20) doğru.

Olası nedenler (kodla incelendi):
1. **Asıl neden kümeleşme formu değil, ortak ve yüksek ilişkili diğer bileşenler.** Kümeleşme bileşeni tamamen çıkarıldığında da ortaklık 13–14/20 kalıyor. C/D formları ortaklığı yaratmıyor; A formunun yoğun hücreleri cezalandırarak yarattığı yapay ayrışmayı (0/20) kaldırıyor. Ajanın Bölüm 9.9'daki "C/D formlarının yoğun POI bölgelerini üste taşıması" açıklaması bu nedenle eksik kalıyor.
2. **Birebir aynı ham sütunlar.** Kafe–ofis: nüfus, ışık ve ulaşım ortak; ağırlık payı kafede 0,40, ofiste 0,45. Ofis–yazılım: ofis sayımı (`ofis_yogunlugu` = `diger_ofisler`), ulaşım, nüfus ve ışık ortak; ağırlık payı ofiste 0,75, yazılımda 0,50.
3. **Özdeş olmayan sütunlar da yüksek ilişkili** (ham Spearman): kafe kümeleşme ~ yazılım `kafe_ortak_calisma` 0,948; kafe kümeleşme ~ ofis `poi` 0,924; kafe `ofis_okul_yogunlugu` ~ ofis `okul_universite` 0,945.
4. **Profil içinde tek eksen baskın.** Normalize bileşenler arası ortalama korelasyon 0,63–0,70; ilk temel bileşenin varyans payı yüzde 69–76. Endeks büyük ölçüde tek bir "kentsel yoğunluk ve merkezîlik" eksenini ölçüyor. Yüzdelik normalizasyon ile doğrusal toplam birleşince, bütün bileşenlerde en üst yüzdelikte olan merkez hücreler kazanıyor: ilk 20'nin bileşen yüzdelik ortalamaları üç profilde de 0,92–0,998.
5. Market listeleri farklı (kafe/ofis/yazılım ile ilk 20 ortak 0), çünkü market profilinde eksi işaretli rakip ve Huff çekim bileşenleri var. Yine de ham skor Spearman'ı 0,95 civarında.

Engelleyici mi? **Hayır.** Görevin başarı ölçütleri (form kaydı, profilden okuma ve test, C/D ile yeniden üretim, marketin aynı kalması, iki rapor, ana rapor güncellemesi) iş türleri arası ayrışma istemiyor; ağırlıklar ve bileşenler bu adımda değiştirilemezdi. Bu durum bir **yöntem sınırlılığı** ve kullanıcıya açıkça bildirilmeli: kafe, ticari ofis ve yazılım ofisi için üç ayrı "ilk 20" listesi pratikte büyük ölçüde aynı merkez hücreleri veriyor. Bu da "iş türüne göre farklı yer" yorumunu şu an desteklemiyor. Ajan bunu Bölüm 9.9'da sınırlılık olarak yazmış ("İş türlerinin ayrışması zayıf"), ancak nedeni "test edilmedi" diye bırakmış. Yukarıdaki ablasyon nedeni gösteriyor.

Kullanıcı kararına bırakılacak seçenekler (değerlendirici seçmez): ortak yoğunluk eksenini profillerde bir kez saymak (ortak taban + iş türüne özgü sapma); özgü bileşenlerin ağırlığını artırmak; ya da raporlamada iş türüne özgü farkı (ör. profil skoru eksi ortak taban) ayrıca göstermek. Adım 5.4'te (vekil doğrulama, ablasyon) iş türüne özgü bileşenlerin katkısı ayrıca ölçülmeli.

## Bulgular (engelleyici olmayan)

- **B1. İlk 20 raporu üreticiyle birebir değil.** `reports/endeks-ilk20-ilceler-istanbul.md`, güncel `tools/endeks_rapor.py` çıktısından bir cümle eksik: bağ açıklaması ("ham skoru eşit hücreler aynı sırayı alır"). Kafe tablosunda iki hücre 13. sırada (bağ). Diskteki dosyada bu bağın açıklaması yok. Sayılar etkilenmiyor. Commit'ten önce `python tools/endeks_rapor.py --sehir istanbul` yeniden çalıştırılmalı.
- **B2. Bölüm 9.9'daki neden açıklaması eksik.** Yakınsamanın ana nedeni ortak ve ilişkili kümeleşme dışı bileşenler; C/D formu değil (yukarıdaki ablasyon). Metin bu ölçümle güncellenebilir.
- **B3. Eski profil metinleri duruyor.** Profillerde karar 28 öncesi metinler kaldı: kafe bileşen `gerekce` ("doygunlukta olumsuz", "eşik sonrası eksi kol"); ofis ve yazılımda eşik yokken "eşik için kaynak yok" gerekçesi, `rakip_kumelesme.tur` = "kumelesme_esikli" ve `esik_durumu` = "varsayilan". Ajan bunları Bölüm 9.1'de açıkça yazmış; görev de başka alanlara dokunmayı yasaklıyordu. Kullanıcı onayıyla ayrı bir adımda temizlenmeli.
- **B4. "Değişmezlik kanıtı" tablosu tarihsel.** Ana raporun sonundaki tablo (düzeltme 1) artık tarihsel; kafe/ofis/yazılım ve profil SHA'ları güncel değil. Başlığı "düzeltme 1" diye işaretli, ama okuyucu karıştırabilir. Bölüm 9.3'e atıf eklenebilir.

## Kullanıcıya bakılacaklar

1. Haritada kafe, ofis ve yazılım ilk 20 hücrelerine (Fatih–Beyoğlu–Şişli; üç listede 10 ortak hücre) birlikte bakın. Üç iş türü için büyük ölçüde aynı merkezin çıkması size mantıklı geliyor mu? Ayrıca Maslak, Levent ve Kozyatağı gibi iş bölgelerinin listede olmaması sizce POI kapsamından mı kaynaklanıyor?
2. İş türleri arası ayrışmanın zayıf kalmasının nedeni ortak yoğunluk bileşenleri. Bunun için ağırlık veya profil değişikliği isteyip istemediğinize karar verin (bu adımda değiştirilmedi; geçici onaylı ağırlıklar duruyor).
3. Kafe eşiği p75 (T = 36) hâlâ "varsayılan" durumunda. p60 ile p90 arasında ilk 20 değişmiyor, ilk 500 en fazla yüzde 12 değişiyor; eşiği kesinleştirip kesinleştirmeyeceğinize karar verin.
