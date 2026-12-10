Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.3d, profil metin temizliği ve iş türüne özgü fark (İstanbul)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-10.
Görev: `tasks/faz5-endeks-ozgu-fark.md`. Kararlar: `tasks/kararlar-faz5.md` karar 28, 29, 30.
Denetlenen: model-ajani çıktısı (çalışma kopyası, son commit 039c3d1 üzerine). `tasks/kararlar-faz5.md` ve `.claude/agents/*.md` içindeki commit'lenmemiş değişiklikler yöneticiye ait; bulgu sayılmadı.
Yöntem: ajanın anlatımı yerine kendi komutlarım ve proje dışı geçici klasörde yazdığım bağımsız betikler (profil JSON farkı, ortak/özgü ayrımı, özgü alt skor, göreli fark, örtüşme, göreli fark mekanizması). Hiçbir proje dosyası değiştirilmedi; `git status` satır sayısı denetim başında ve sonunda 17.

## 1. Kontrol tablosu

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Test paketi | Geçti | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `328 passed in 26.93s`. `tests/test_endeks.py` test fonksiyonu sayısı HEAD 44 → 50 (+6, ajanın iddiasıyla aynı). |
| 2 | Yeni/değişen kodda ağ, silme, kabuk, null bayt | Yok | `tools/endeks_ozgu.py`, `tools/endeks.py`, `tools/endeks_rapor.py`, `tests/test_endeks.py`: null bayt 0; `requests/urllib/http/socket/subprocess/os.system/shutil/unlink/rmtree/remove/Popen/eval/exec` taraması (yeni dosya ve diff'in eklenen satırları) 0 eşleşme. `firma`, `siyas`, `uzman` taraması 0. |
| 3 | Profil farkı, JSON düzeyinde (HEAD ↔ çalışma kopyası) | Yalnızca izinli alanlar | Düzleştirilmiş JSON karşılaştırması. Kafe-restoran 5 alan: `bilesenler[5].gerekce`, `dislanan_ozellikler[5].neden`, `onay_notu`, `rakip_kumelesme.gerekce` (metin) ve `rakip_kumelesme.tur` kumelesme_esikli → kumelesme_plato. Ticari ofis 5 alan: `bilesenler[0].gerekce`, `onay_notu`, `rakip_kumelesme.gerekce` (metin), `rakip_kumelesme.tur` → kumelesme_log1p, `rakip_kumelesme.esik_durumu` varsayilan → esik_yok. Yazılım ofisi: ofisle aynı 5 alan. Market: 0 değişiklik. Alan sayısı her profilde aynı (109/103/114/85). `agirlik`, `isaret`, kategori, `durum`, `onay_tarihi`, `onaylayan`, `kumelesme_form`, `esik_tanimi` alanlarında değişiklik 0. |
| 4 | Eski form anlatımı | Kalmadı | Üç profilde `tepe`, `eşikten sonra eksi`, `eşik sonrası eksi`, `kumelesme_esikli`, `A_tepe`, `sayı uydurulmadı`, `aday eşiklerle`, `eksi kol`, `doygunlukta olumsuz` için büyük/küçük harf duyarsız grep: 0 eşleşme. Kodda `rakip_kumelesme.tur` yalnızca `kumelesme_ayari` içinde form uyumu için okunuyor (uyumsuzsa `EndeksHatasi`, testli). Profil düzeyindeki `esik_durumu` kodda okunmuyor (bileşen düzeyindeki okunuyor, o değişmedi). |
| 5 | Endeks birebir aynı | Doğrulandı | Kendi `sha256sum` çıktım: kafe `3a7dfc2612367ff6…`, ofis `4b680f9aeeadb28a…`, yazılım `ba1b3869cb7aa093…`, indirim `339a9efcb83840d5…`, süpermarket `b0e9e24d9ca6586b…`, mahalle market `54497aa14fd2a4b0…`; 5.3c denetimindeki değerlerle aynı. Parquet'ler 16:50-16:51'de yeniden yazılmış (yeniden çalıştırma), bayt aynı. `models/endeks_ozet_istanbul.json`: `git hash-object` = HEAD blob (`d8a63d92…`), `git diff HEAD --quiet` temiz; disk SHA-256 `051d670b87210923…` (rapordaki değerle aynı; HEAD çıktısının farklı SHA'sı yalnızca satır sonu dönüşümünden). Histogram PNG'leri `git status`'ta değişmemiş. |
| 6 | Bağımsız yeniden hesap: ortak/özgü ayrımı | Raporla aynı | Kendi kodum (ham sütunlarda `np.array_equal`): kafe özgü = ofis_okul_yogunlugu, cekim_noktalari, kumelesme (pay 0,60); ofis özgü = poi, okul_universite (0,25); yazılım özgü = sektor_kumesi, universite, kafe_ortak_calisma (0,50). Ortak eşleşmeler (ör. ticari_ofis.ofis_yogunlugu = yazilim_ofisi.diger_ofisler) raporun Bölüm 1 tablolarıyla birebir. |
| 7 | Bağımsız yeniden hesap: özgü alt skor (3 profil) | Raporla aynı | İlk 20 hücre listesi ve sırası JSON ile aynı (3/3); ilk 20 skor değerleri maks. fark 0. Spearman özgü-endeks 0,964 / 0,963 / 0,925 (rapor aynı). Özgü ∩ endeks ilk 20: 6 / 6 / 12. |
| 8 | Bağımsız yeniden hesap: göreli fark (3 profil) | Raporla aynı | `E_i − ortalama(E_j)`: ilk 20 listesi ve sırası JSON ile aynı (3/3), değer farkı 0. Spearman fark-endeks 0,146 / 0,123 / 0,100. Fark ∩ endeks ilk 20: 0/0/0. Endeks sıra ortancası 11.264,5 / 4.415 / 7.908,5 (raporda yuvarlanmış 11.264 / 4.415 / 7.908). |
| 9 | Profiller arası örtüşme | Raporla aynı | Endeks 13/11/15, üçünde 10, birleşim 31; özgü 7/7/10, 3, 39; fark 0/0/0, 0, 60. Spearman (tüm aday) endeks 0,980/0,976/0,982, özgü 0,948/0,921/0,900. Fark ilk 20'lerinin 60 hücresinden 38'i kısmi kapsamlı ilçede (kendi sayımım, `ilce_kapsam_istanbul.csv` `durum` alanıyla). |
| 10 | Karar 29 cümlesi birebir | Var | Karar dosyasından düzenli ifadeyle çekilen cümle (176 karakter) görev dosyasındakiyle aynı; `str.count` ile: `reports/model-faz5-endeks.md` 3 (Bölüm 9.9 sınırlılık maddesi ve 9.10'da iki kez), `reports/endeks-ilk20-ilceler-istanbul.md` 1 (Sınırlılık; üretici kodda `KARAR29_CUMLE`), `reports/endeks-ozgu-fark-istanbul.md` 2. Üç dosya da NFC. |
| 11 | İlk 20 tablolarında sıra aralığı ve sınırlılık (kural 8) | Var | Özgü fark raporundaki 6 ilk-20 tablosunun hepsinde "Sıra aralığı (p5–p95)" ve "İlk 20'de kalma" sütunu, raporda "Sınırlılık" bölümü ve yöntem notu var. İlk 20 ilçe raporundaki 6 tabloda sıra aralığı var; Sınırlılık bölümüne karar 29 cümlesi eklendi (diff yalnızca +2 satır). Model raporu 9.10 özet tablosu hücre sırası değil ilçe sayımı veriyor, ayrıntılı rapora ve ±%20 sınırlılığına atıf yapıyor. |
| 12 | Mutlak yerel yol, ciro, siyasi veri, "başarılı" | Yok (aşağıdaki not hariç) | Üç raporda mutlak yol deseni 0; siyasi ifade 0. "ciro" yalnızca "ciro … değildir" olumsuzlamasında. "başarılı" yalnızca model raporunun son satırında ("'başarılı' kararı değerlendirici ve kullanıcıya aittir"), HEAD'de de var; başarı iddiası değil. |
| 13 | Görev maddesi 4 (tarihsel tablo notu) | Yapıldı | Model raporunda "Değişmezlik kanıtı" tablosunun başında Adım 5.3b düzeltme 1'e ait olduğunu belirten not var. |
| 14 | Proje kökünde `C:` klasörü | Yok | `ls -A` ve `od -c` taraması: `C:` veya U+F03A içeren ad yok. |
| 15 | Çıktı dosyaları var ve boş değil | Evet | `reports/endeks-ozgu-fark-istanbul.md` 22.734 bayt, `models/endeks_ozgu_fark_istanbul.json` 58.124 bayt, `reports/endeks-ilk20-ilceler-istanbul.md` 13.461 bayt. |

### Kapı 5 kontrol listesi (bu adıma düşen maddeler)

| Madde | Durum | Kanıt |
|---|---|---|
| `python -m pytest -q` geçiyor | Evet | 328 geçti (satır 1). |
| Dört iş türü için profil var; gerekçesiz ağırlıklar "varsayilan" | Evet, değişmedi | 4 profil dosyası; `agirlik_durumu` "varsayilan" satırı 19; ağırlık alanlarında fark 0. |
| Kararlar `tasks/kararlar-faz5.md` içinde yazılı | Evet | Karar 28-30 dosyada. |
| Skor histogramı | Bu adımda değişmedi | PNG'ler 5.3c'den; `git status` farkı yok. |
| Ciro yok; siyasi veri yok; data/firma kullanılmamış | Evet | Satır 2 ve 12. |
| Blok çapraz doğrulama, temel çizgi/ablasyon, zamansal test, eşik commit sırası | Bu adımın kapsamı dışında | Adım 5.4 ve sonrası; kapı öncesi ayrıca denetlenmeli. |

## 2. Göreli fark incelemesi (madde 5)

Soru: göreli fark ilk 20'leri neden endeksin alt-orta sıralarına ve kısmi kapsamlı ilçelere (Şile, Eyüpsultan, Pendik, Çatalca) kayıyor? Kendi kodumla ölçtüklerim:

**a) Ana mekanizma: yüzdelik ölçeğin orta-alt sıralarda büyütmesi ile sıfır yoğun POI sayımlarının birleşmesi.**
- Özgü bileşenlerin çoğu sıfır yoğun: yazılım `sektor_kumesi` adayların %71,5'inde 0, `universite` %71,0; kafe `ofis_okul_yogunlugu` %58,0; ofis `okul_universite` %62,1. Bileşen yüzdeliğinde sıfır hücreler ortalama sıraya oturuyor (ör. `sektor_kumesi` p = 0,357), tek bir POI hücreyi p = 0,760'a taşıyor.
- Yazılım fark ilk 20'sinin 20 hücresinin hepsinde `sektor_kumesi` ham sayımı tam 1; `universite` 0; `kafe_ortak_calisma` en çok 1. Bu sıçrama ağırlık 0,25 ile ham skora yaklaşık +0,10 ekliyor. Ham skor dağılımının 20. yüzdeliğindeki bir hücrede bu artış endeksi yaklaşık 20 → 52 puana, 40. yüzdelikte 40 → 60'a, 90. yüzdelikte yalnızca 90 → 97'ye taşıyor. Diğer iki profil bu POI'yi saymadığı için fark 25-30 puana çıkıyor. Örnek: yazılım fark 1. hücresinde endeksler kafe 18,3, ofis 23,3, yazılım 51,4.
- |fark| ortalaması ve en büyük değerleri üç endeksin ortalamasına göre ondalıklarda orta-alt bantta (2.-7. ondalık) en yüksek, iki uçta düşük (0-100 tabanı ve tavanı sıkıştırıyor). Yazılımda en büyük fark 30,61 4. ondalıkta, en üst ondalıkta en büyük fark 6,78.
- Kafe tarafında mekanizma kısmen farklı: Şile hücrelerinde ortak bileşenler çok düşük (fark ilk 20 ortancası p_nufus 0,10, p_isik 0,044), özgü bileşenler orta (kümeleşme ham sayım ortancası 4,5). Kafe profilinde özgü pay 0,60 olduğu için kafe endeksi (ortanca 37,7) diğer ikisinden (20,7 ve 6,2) ayrışıyor. Bu, kıyı/turizm türü bir örüntüye benziyor; yine de yerleşik nüfusu düşük hücrelerde birkaç POI'ye dayanıyor.
- Ticari ofis farklı: fark ilk 20'si Esenyurt ve Tuzla'da, yalnızca 4/20 kısmi; `poi` sayımı yüksek (ortanca 107), ofis sayımı görece düşük hücreler. Kenar/kısmi kapsam etkisi burada belirleyici değil.

**b) Kısmi kapsam kendisi neden değil.** Adayların %37,9'u (6.842/18.071) kısmi kapsamlı ilçede. Ortalama |fark| kısmi ilçelerde tam kapsamlılardan **daha yüksek değil** (kafe 3,65 / 4,21; ofis 3,53 / 3,58; yazılım 3,51 / 3,93). Kısmi ilçelerdeki hücreler ortak bileşenlerde düşük (p_nufus ort. 0,33 / 0,60; p_isik 0,35 / 0,59). Bu yüzden endeksin alt-orta bandında yoğunlaşıyorlar ve yukarıdaki büyütmeden en çok onlar etkileniyor. 38/60 oranı (%63) kuyrukta görülen bir aşırı temsil; sistematik bir kapsam hatasına işaret etmiyor.

**c) Analiz dikdörtgeni kenar etkisi desteklenmiyor.** Fark ilk 20 hücrelerinin kenara en yakın uzaklığı kafe 2,2 km, ofis 8,1 km, yazılım 3,4 km (ortanca 7,1 / 12,1 / 7,7 km). Kenara 2 km'den yakın 881 adayda ortalama |fark| uzaktakilerden düşük (kafe 3,30 / 4,04; ofis 3,17 / 3,58; yazılım 3,31 / 3,80).

**d) Tanıma duyarlılık (yalnızca tanı amaçlı).** Fark yüzdelik endeks yerine ham skorun z-değeri üzerinden hesaplanınca ilk 20'deki kısmi hücre sayısı kafe 1, ofis 1, yazılım 11 oluyor. Kafe ve ofiste kısmi yoğunlaşma büyük ölçüde yüzdelik ölçeğinden geliyor; yazılımda tek POI sıçraması bileşen yüzdeliğinin içinde olduğu için sürüyor. Yalnızca endeksi ≥ 90 olan hücrelerde fark ilk 20'si alınırsa kısmi sayısı 6 / 3 / 4.

**Değerlendirme: yanıltıcı mı, engelleyici mi?** Bu bulgu engelleyici değil; rapordaki sınırlılık doğru ama eksik ifade edilmiş.
- Göreli farkın tanımı görev dosyasında yönetici tarafından verilmiş, ajan bu tanımı doğru uygulamış (sayılar birebir yeniden üretildi).
- Raporda gösterimin "bir yer önerisi değildir", "tek başına aday göstermek için kullanılmamalıdır", "doğrudan 'iyi yer' anlamına gelmez" olduğu yazılı. 38/60 kısmi sayısı ve endeks sıra ortancaları da açıkça verilmiş. Okuyucu uyarılmış durumda.
- Eksik olan nedeni. Rapor "nedeni incelenmedi" diyor (dürüst ama eksik). Tablolar endeks ilk 20 tablolarıyla aynı biçimde (Sıra, Sıra aralığı, İlk 20'de kalma) sunulduğu için "yazılım ofisine özgü fırsat kuzey Eyüpsultan'da" gibi yanlış bir okuma kolaylaşıyor. Oysa o 13 hücre tek bir yazılım POI sayımına dayanıyor; mekânsal kümelenmeye bakılırsa muhtemelen birkaç POI'ye. Bu, POI kapsamı doğrulanmadan konum iddiası sayılabilecek bir okuma riski taşıyor.
- Seçenekler (karar yöneticinin ve kullanıcının):
  1. Göreli fark ilk 20 hücre tablolarını kaldırmak; yalnızca özet ölçüleri tutmak (Spearman, endeks ilk 20 ile örtüşme, ilçe ve kısmi dağılımı) ve özgü alt skor listesini ana ek gösterim yapmak.
  2. Göreli farkı yeniden tanımlamak: endeksin üst bandıyla sınırlamak (ör. en az bir profilde endeks ≥ 90) ya da yüzdelik yerine ham skor z-değeriyle hesaplamak. Üst bantla sınırlanınca "iyi sıralanan hücreler içinde hangisi bu iş türüne daha özgü" sorusuna karşılık gelir.
  3. Tabloyu tutmak ama mekanizma cümlesini ("nedeni incelenmedi" yerine) ve özgü bileşenlerin ham sayım sütununu eklemek. Böylece "tek POI" hücreleri görünür olur.

## 3. Bulgular

1. (Bilgi, engelleyici değil) Göreli fark gösterimi Bölüm 2'deki nedenle çevre ve kısmi kapsamlı ilçelere kayıyor; sınırlılık metni yerinde ama nedeni yazmıyor. Öneri seçenekleri Bölüm 2 sonunda.
2. (Bilgi, önceden var olan, bu adımın işi değil) Endeks yeniden kurulumu kayan nokta toplama sırasına duyarlı. `P @ W` sütun öncelikli (Fortran sıralı) dizilerle hesaplanınca bağ çözülmesi değişiyor; 191-755 hücrede endeks en çok 0,011 puan (en çok 2 sıra) farklı çıkıyor. Ajanın kullandığı satır öncelikli (C sıralı) hesap parquet'teki `ham_skor` ve `endeks` ile birebir eşit (fark 0). Uygulama (Faz 6) endeksi başka bir kod yoluyla yeniden hesaplarsa, son basamaktaki bağlarda küçük sıra farkları beklenmeli.
3. (Bilgi) Model raporunda "başarılı" kelimesi yalnızca son satırdaki "'başarılı' kararı değerlendirici ve kullanıcıya aittir" cümlesinde geçiyor. HEAD'de de vardı; başarı iddiası değil.
4. (Bilgi) Karar 29 cümlesi model raporunda Bölüm 9.9 "Bilinmeyenler ve riskler" maddesinde ve 9.10'da yer alıyor. Görevdeki "Bölüm 9 sınırlılıkları" ifadesini karşılıyor.
5. Ajanın iddiaları (328 test, alan farkı, tarama 0, SHA-256 aynı, özgü payları 0,60/0,25/0,50, örtüşmeler 13/11/15, 7/7/10, 0/0/0, 38/60) bağımsız olarak doğrulandı; uyuşmazlık bulunmadı.

## Kullanıcıya bakılacaklar

1. `reports/endeks-ozgu-fark-istanbul.md` Bölüm 5.2 (yazılım göreli fark): 13 Eyüpsultan hücresinin her biri tek bir yazılım POI sayımına dayanıyor. Bu listeyi yer önerisi gibi okumayın; tabloyu kaldırma, üst bantla yeniden tanımlama veya ham sayım sütunu ekleme seçeneklerinden birini seçin (Bölüm 2).
2. Özgü alt skor ilk 20'leri (Şişli, Fatih, Kadıköy, Beyoğlu yoğun) haritada yerel bilgiyle mantıklı mı? Endeksten ayrışma sınırlı (Spearman 0,92-0,96).
3. Ticari ofis göreli fark listesinin Esenyurt ve Tuzla'ya yönelmesi (genel POI çok, ofis az) iş bilginizle örtüşüyor mu? Bu Adım 5.4 ablasyonu için bir ipucu olabilir.
