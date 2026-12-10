Karar: KABUL

(Bu satırdaki karar en son tur olan Tur 3 kararıdır. Tur 1 ve Tur 2 RED idi. Tur 2 ve Tur 3 bölümleri dosyanın sonundadır.)

# Değerlendirme: Faz 5 Adım 5.3d düzeltme 1 (göreli fark hücre tablolarının kaldırılması, İstanbul)

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1.md`. Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`. Önceki denetim: `reports/degerlendirme-faz5-endeks-ozgu-fark.md` (KABUL). Tarih: 2026-12-10. HEAD = 2fbe531; değişiklikler commit edilmemiş (`git diff HEAD` ile incelendi). Bu denetimde yalnızca bu dosya yazıldı; diğer bütün kontroller geçici klasörde çalıştırıldı.

## Gerekçe (kısa)
İçerik doğru: hücre tabloları kaldırılmış, örnek sayılar bağımsız hesapla doğrulandı, endeks/profil/ağırlık dosyaları aynı, 331 test geçiyor. Ama teslim edilen rapor **şu anki üretici kodun çıktısıyla birebir aynı değil**. Kod, rapor üretildikten 24 saniye sonra değiştirilmiş ve rapor yeniden üretilmemiş. Görev "rapor kodla üretilir, elle düzenleme yok" şartı koyuyor, ajan raporu da yeniden üretilebilirlik iddia ediyor; bu şart sağlanmıyor. Buna ek olarak, kullanıcıya görünen cümlede kod içine sabit yazılmış bir Türkçe ek hatası var ("90'den") ve test bu hatalı biçimi bekleyecek şekilde yazılmış. İkisi de küçük ve kolay düzeltilir, ama bu durumda KABUL vermek için rapor ile kodun uyuşması gerekiyor.

## Bulgular (madde madde, kanıtla)

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1a | 3.2/4.2/5.2 hücre tabloları ve onlara bağlı ilçe sayım alt özetleri kaldırılmış mı | GEÇTİ | Rapordaki başlıklar: 1, 2, 3 + 3.1, 4 + 4.1, 5 + 5.1, Sınırlılık. "Göreli fark (endeks" ve "### n.2" için 0 eşleşme var. `git diff`'te `### {n}.2` tablosu ve fark ilçe özeti satırları üreticiden silinmiş. |
| 1b | 3.1/4.1/5.1, Bölüm 1, Bölüm 2 özet tabloları ve Sınırlılık yerinde mi | GEÇTİ | Hepsi raporda var. Özgü listelerde sıra aralığı (p5–p95) ve ilk 20'de kalma sütunları duruyor. |
| 1c | Rapor kodla yeniden üretilince birebir aynı mı | **KALDI** | Geçici klasörde `endeks_ozgu.hesapla(kok, "istanbul")` + `endeks_ozgu.rapor(...)` çalıştırıldı. JSON birebir aynı (`True`), rapor **aynı değil** (`False`). Tek fark satır 73'te: kod "Sayılar tam sayıya **yuvarlanmıştır**" üretiyor, raporda "Sayılar tam sayıya **yuvarlandır**" yazıyor. Dosya zamanları: rapor 18:38:34, `tools/endeks_ozgu.py` 18:38:58. Kod rapordan sonra değişmiş, rapor yeniden üretilmemiş. Testler bu farkı yakalamıyor, çünkü test raporu bellekte üretiyor ve diskteki dosyayla karşılaştırmıyor. |
| 2a | 20. yüzdelik: 20 → 52 | GEÇTİ | Ajanın yardımcı fonksiyonunu kullanmadan kendi betiğimle hesapladım (yazılım parquet'i, `scipy.stats.rankdata` ortalama sıra). `p_sektor_kumesi` = yüzdelik sıra(log1p(sayım)) doğrulandı. Sayımı 0 olan 12.912 hücre (p0 = 0,35725), sayımı 1 olan 1.639 hücre (p1 = 0,75988) var. Artış = 0,25 × 0,40263 = 0,10066. Sanal hücrede 20,00 → 52,18 çıkıyor. |
| 2b | 90. yüzdelik: 90 → 97 | GEÇTİ | Sanal hücrede 90,00 → 97,44 çıkıyor. |
| 2c | Gerçek hücre çapraz kontrolü (88,75 → 96,49, yuvarlanınca 89 → 96) | GEÇTİ | Tam yeniden hesap yaptım: hücrenin sayımını 1'e çektim, `p_sektor_kumesi`'ni tüm dağılımda yeniden kurdum, endeksi yeniden hesapladım. 20. yüzdelikte 20,00 → 52,18; 90. yüzdelikte 88,75 → 96,49. Ajanın JSON değerleriyle aynı (52,1804; 96,4859). |
| 2d | Cümle kullanıcının anlamını taşıyor mu; "içerebilir" doğru mu | GEÇTİ (bir dil hatasıyla) | Anlam korunmuş: tek POI'nin puanı ne kadar oynatabildiği örnekle veriliyor ("20'den 52'ye") ve "tablo yer önerisi değildir" deniyor. "İçerebilir" ifadesini ölçerek doğruladım (yalnızca denetim amaçlı). Her fark ilk 20 hücresinden özgü tamsayı bileşenlerin birinden 1 POI çıkardım ve endeksi tam olarak yeniden kurdum. **Yazılım:** 20 hücrenin 20'sinde `sektor_kumesi` = 1. Bir POI çıkınca endeks 18–34 puan düşüyor ve hücrelerin 20'si de fark ilk 20'sinden çıkıyor. **Kafe:** en az 9/20 hücre çıkıyor (ofis_okul_yogunlugu / cekim_noktalari; `kumelesme` monoton olmadığı için test edilmedi, yani bu bir alt sınır). Düşüş en fazla yaklaşık 10 puan. **Ofis:** 5/20 hücre çıkıyor (çoğu okul_universite 1 → 0). `poi` sayımları 24–617 arasında olduğu için 1 POI'nin etkisi ~0. Sonuç: mekanizma kafe ve ofiste kısmen geçerli, büyüklüğü de 20 → 52'nin altında. Bu yüzden "içerebilir" doğru ve dürüst bir ifade. Dil hatası: "90. yüzdeliğinde **90'den** 97'ye" yazıyor, doğrusu "90'dan". Ek `'den`/`'ye` kodda sabit yazılmış (`tek_poi_cumle`) ve `test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok` hatalı biçimi (`"90'den 97'ye"`) doğruluyor. `reports/model-faz5-endeks.md` 9.10'da elle doğru yazılmış ("90'dan"). |
| 3a | Parquet'ler aynı mı | GEÇTİ | Kendi `sha256sum` çıktım (ilk 16): kafe 3a7dfc2612367ff6, ofis 4b680f9aeeadb28a, yazılım ba1b3869cb7aa093, indirim 339a9efcb83840d5, mahalle 54497aa14fd2a4b0, süpermarket b0e9e24d9ca6586b. Önceki denetimdeki değerlerle aynı. Parquet'ler git dışında (`.gitignore:16`), mtime 16:50–16:51, yani bu görevden önce. |
| 3b | Profiller, ağırlıklar, ilk 20 ilçe raporu aynı mı | GEÇTİ | `git diff HEAD --quiet -- reports/endeks-ilk20-ilceler-istanbul.md models/profiller models/agirliklar.json` temiz. SHA-256 değerleri ajan tablosuyla aynı (kafe 3f2ffc2d…, ofis 13749014…, yazılım 49253dab…, market 0da5f982…, ağırlıklar 563d9a01…, ilk 20 fbccc6f2…). |
| 3c | JSON'da yalnızca `tek_poi_ornek` eki mi var | GEÇTİ | `git diff`: dosya sonunda 23 ekleme, 0 silme, hepsi `tek_poi_ornek` içinde. Benim yeniden ürettiğim JSON disktekiyle birebir aynı. |
| 4 | pytest | GEÇTİ | `.venv/Scripts/python.exe -m pytest -q` → `331 passed in 30.94s`. |
| 5 | Karar 29 cümlesi birebir | GEÇTİ | `grep -c -F` raporda 2 eşleşme buldu (üst bölüm ve Sınırlılık). |
| 6 | Kaldırılan bölümlere kırık atıf | GEÇTİ (not) | Tek tarihsel atıf `reports/degerlendirme-faz5-endeks-ozgu-fark.md:77` ("Bölüm 5.2 ..."). Önceki denetimin kaydı olduğu için değiştirilmemesi uygun. `reports/model-faz5-endeks.md` 9.10'da artık "eski Bölüm 3.2, 4.2, 5.2" deniyor. Bu bölümdeki özet tabloları fark ilçe sütunu içermiyor; ilçe adına atıf yok. `reports/endeks-ilk20-ilceler-istanbul.md` yalnızca rapora genel atıf yapıyor. tasks/ içindeki atıflar görev dosyalarında. |
| 7 | Bölüm 2 "Fark ilk 20 ilçe özeti" sütunu | Görüş aşağıda | Görevle uyumlu, ama risk taşıyor (aşağıdaki "Açık nokta"). |
| 8 | Ciro / siyasi / "başarılı" / mutlak yol | GEÇTİ | Üç dosyada (özgü fark raporu, ajan raporu, model raporu) "ciro" geçtiği her yerde olumsuz kullanılıyor. Siyasi veri yok. `model-faz5-endeks.md:1076`'daki "başarılı" bu değişiklikten önce de vardı ve olumsuz bağlamda. sürücü harfli ve kullanıcı klasörlü mutlak yol desenleri için 0 eşleşme. |

### Kapı 5 kontrol listesi (bu adıma uyan maddeler)
- pytest geçiyor: 331 passed (yukarıda).
- Dört iş türü için profil dosyası var: `models/profiller/` içinde kafe_restoran, market, ticari_ofis, yazilim_ofisi var ve hepsinde "varsayılan" işareti bulunuyor (grep sayıları 14/1/9/9). Bu adımda değişmediler (3b).
- Eşikler sonuçlardan önce yazılmış: `tasks/faz5-esikler.md` HEAD'deki 2fbe531 commit'inde. Bu adım yeni bir sonuç commit'i üretmedi.
- Ciro yok, siyasi veri yok, data/firma kullanılmamış (madde 8). data/firma ve uzman anahtarları bu denetimde açılmadı.
- Mekânsal blok CV, temel çizgi/ablasyon, zamansal test, histogram: Adım 5.4'ün kapsamında, bu düzeltmede kontrol edilmedi.

### Açık nokta (madde 7): "Fark ilk 20 ilçe özeti" sütunu
Biçim olarak görevle uyumlu: görev dosyası "Bölüm 2 özet tablosundaki fark sütunlarını olduğu gibi bırak" diyor, kullanıcı kararı da "özet ölçüler kalsın" diyor. Yine de bu sütunun diğer fark sütunlarından (Spearman, örtüşme, sıra ortancası) bir farkı var. O sütunlar listenin **endeksle ilişkisini** ölçüyor. Bu sütun ise kaldırılan hücre listesinin **nerede** olduğunu ilçe adı ve hücre sayısıyla veriyor ("Şile (kısmi) 15, Beykoz 5", "Eyüpsultan (kısmi) 13 ..."). Bu yüzden kaldırılan tablonun yerine geçip "bu ilçeler öne çıkıyor" diye okunma riski taşıyor. Riski artıran üç durum var:
- Önceki denetimde Eyüpsultan'daki 13 hücrenin her biri tek bir yazılım POI sayımına dayanıyordu.
- Benim ölçümüme göre yazılım fark listesinin 20 hücresinin 20'si, 1 POI çıkarılınca listeden düşüyor.
- Fark listesinin sıra aralıkları artık raporda gösterilmiyor. Ajan bunu açıkça yazıyor. Bu sütun ise aralığı olmayan bir ilk 20 listesinin ilçe dağılımını veriyor. Kesin bir sıralama iddiası sayılmaz, ama yer önerisi gibi okunmaya en açık kalan kısım bu.

Görüşüm: sütunun kaldırılması ya da ilçe adları yerine yalnızca "kısmi kapsamlı ilçe hücresi oranı" (ör. 38/60; zaten Sınırlılık'ta var) verilmesi kullanıcının amacına daha uygun olur. Bu bir kullanıcı kararıdır. Bu RED'in gerekçesi değildir; görev dosyası sütunun kalmasını açıkça istiyor.

## Düzeltilecek maddeler (RED)
1. Raporu güncel üretici kodla yeniden üretin (yalnızca özgü fark zinciri: `endeks_ozgu.hesapla` + `endeks_ozgu.rapor`). Ardından `reports/endeks-ozgu-fark-istanbul.md` ile kod çıktısının birebir aynı olduğunu gösterin. Ajan raporundaki SHA-256 satırını (`c2023a2db739e8cd`) yeni değerle güncelleyin. İsteğe bağlı ama önerilir: diskteki raporu kod çıktısıyla karşılaştıran bir test ekleyin; bu tür bir kaymayı şu anki testler yakalamıyor.
2. `tek_poi_cumle` içindeki sabit `'den`/`'ye` eklerini sayıya göre doğru üretin (ör. 90 → "90'dan", 20 → "20'den", 52 → "52'ye", 97 → "97'ye"). Ünlü uyumuna göre ek seçen küçük bir yardımcı yazılabilir ya da ek gerektirmeyen bir biçim kullanılabilir ("20 → 52"). `test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok` içindeki `"90'den 97'ye"` beklentisini doğru biçime çevirin. Bundan sonra raporu yeniden üretin (madde 1 ile aynı adım).
3. Endeks, profil, ağırlık ve ilk 20 ilçe raporu yine değişmemeli. Önce/sonra SHA-256 değerlerini ve pytest sayısını yeniden gösterin.

## Kullanıcıya bakılacaklar
1. Bölüm 2 özet tablosundaki "Fark ilk 20 ilçe özeti" sütunu (Şile, Beykoz, Esenyurt, Eyüpsultan vb.) kalsın mı? Kaldırılan hücre tablosunun ilçe düzeyindeki izi bu sütun ve yer önerisi gibi okunabilir (yukarıdaki açık nokta).
2. Bölüm 2'deki örnek paragrafı bir kez okuyun. Kafe ve ofiste tek POI etkisi daha küçük olduğu için "içerebilir" ifadesi seçildi; bu ifade sizin anlatmak istediğinizi yeterince güçlü veriyor mu?
3. Düzeltmeden sonra raporun 73. satırındaki dil ("90'dan", "yuvarlanmıştır") gözle kontrol edilmeli.

---

## Tur 2 (RED sonrası son tur)

Karar (Tur 2): RED

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1-tur2.md`. Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`, "Tur 2" bölümü. Kontrolleri kendim çalıştırdım; yeniden üretim ve ek denetim geçici klasörde yapıldı, hiçbir proje dosyası değiştirilmedi.

### Gerekçe (kısa)
Tur 1'in iki maddesinden rapor ile kodun eşleşmesi tam olarak giderildi. Raporda yanlış ek de kalmadı. Ancak yeni ek yardımcısı `tr_den` 0-999 aralığında 330 sayı için yanlış ek üretiyor. Ünsüz sertleşmesini (ünsüz benzeşmesi) hiç ele almıyor: okunuşu sert ünsüzle biten sayılarda "-ten/-tan" gerekirken "-den/-dan" veriyor. Yeni test `test_turkce_ek_yardimcisi` de bu yanlış biçimleri doğru diye bekliyor ("3'den", "4'den", "5'den", "40'dan", "60'dan", "70'den"). Görev "ekleri sayının okunuşuna göre doğru üreten ve testli küçük bir yardımcı" istiyordu; yardımcı 0-999 için doğru olduğunu iddia ediyor. Bugünkü rapordaki sayılar (20, 90, 0) bu hatadan etkilenmiyor. Ama aynı kod başka bir yüzdelikte veya başka bir şehirde (ör. Sakarya, Faz 6) çalıştığında "40'dan" gibi hatalı metin üretir ve test bunu doğru sayar.

### Bulgular

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1a | Rapor ve JSON güncel kodla birebir aynı mı | GEÇTİ | Geçici klasörde `hesapla` + `rapor` çalıştırdım: `md bayt ayni: True`, `json bayt ayni: True`, `diff` çıktısı boş. Rapor SHA-256 `9d69f1777aab37ac…` (ajan tablosuyla aynı). JSON `3dbe70dc4329b599…` (Tur 1 ile aynı). |
| 1b | Yeni test diskteki dosyayı karşılaştırıyor mu, kaymayı yakalıyor mu | GEÇTİ | `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni`, `reports/endeks-ozgu-fark-istanbul.md` dosyasını diskten okuyup `o.rapor(s, "İstanbul")` ile birebir karşılaştırıyor. JSON'u ayrıştırılmış nesne olarak karşılaştırıyor (yalnızca biçim farkını yakalamaz, içerik farkını yakalar). Kaymayı yakalayıp yakalamadığını denedim: test fonksiyonunu, disk okuması "yuvarlanmıştır"→"yuvarlandır" olarak değiştirilmiş biçimde çalıştırdım. Sonuç `AssertionError: disk raporu güncel koddan farklı; yeniden üretin`. Değiştirilmemiş haliyle test geçiyor. Parquet dosyaları yoksa test atlanıyor ve atlama nedeni mesajda yazıyor. |
| 2a | `tr_e` (yönelme) doğru mu | GEÇTİ | Sayıların okunuşunun son sözcüğünden (ünlü uyumu, ünlü/ünsüz bitişi) kendi tablomu kurdum. 0-999'un tamamında 0 hata çıktı. Örnekler: 6'ya, 9'a, 10'a, 20'ye, 40'a, 50'ye, 60'a, 70'e, 90'a, 97'ye, 100'e. |
| 2b | `tr_den` (çıkma) doğru mu | **KALDI** | Aynı bağımsız tabloya sertleşme (f, s, t, k, ç, ş, h, p ile biten sözcükte "t") eklendiğinde 0-999 içinde **330 hata** çıkıyor. Okunuşu üç, dört, beş, kırk, altmış, yetmiş ile biten bütün sayılar yanlış. Kod çıktısı → doğrusu: 3'den → 3'ten; 4'den → 4'ten; 5'den → 5'ten; 13'den → 13'ten; 40'dan → 40'tan; 60'dan → 60'tan; 70'den → 70'ten; 145'den → 145'ten; 960'dan → 960'tan. Doğru çıkan istenen değerler: 6'dan, 9'dan, 10'dan, 20'den, 50'den, 90'dan, 97'den, 100'den. `test_turkce_ek_yardimcisi` 3, 4, 5, 40, 60, 70 için yanlış biçimi bekliyor. |
| 2c | Raporda yanlış ek kaldı mı; kullanıcı ifadesi duruyor mu | GEÇTİ | Rapordaki ekli sayı çiftleri "0'dan 1'e" (1), "20'den 52'ye" (2), "90'dan 97'ye" (1); hepsi doğru. "(örnek: 20'den 52'ye)" 1 kez geçiyor. "yuvarlandır" ve "90'den" için 0 eşleşme var. Çapraz kontrol ek kullanmayan "89 → 96" biçiminde. |
| 3 | Korunan 12 dosyanın SHA-256'sı | GEÇTİ | Kendi `sha256sum` çıktım, Tur 1 ile aynı: parquet'ler 3a7dfc26…, 4b680f9a…, ba1b3869…, 339a9efc…, 54497aa1…, b0e9e24d…; profiller 3f2ffc2d…, 13749014…, 49253dab…, 0da5f982…; ağırlıklar 563d9a01…; ilk 20 ilçe raporu fbccc6f2…. Ayrıca `git diff HEAD --quiet` (profiller, ağırlıklar, ilk 20 raporu) temiz. |
| 4 | pytest | GEÇTİ (not) | `333 passed in 51.89s`. Geçen testlerden biri yukarıdaki yanlış ek beklentisini içeriyor. |
| 5a | Kaldırılan tablolar hâlâ yok mu | GEÇTİ | "Göreli fark (endeks" ve `### [345].2` için 0 eşleşme var. Başlıklar 1, 2, 3/3.1, 4/4.1, 5/5.1, Sınırlılık. |
| 5b | Karar 29 cümlesi birebir | GEÇTİ | `grep -c -F` sonucu 2. |
| 5c | Ciro, siyasi veri, "başarılı", mutlak yol | GEÇTİ | Raporda ve ajan raporunda "ciro" geçtiği yerlerde yalnızca olumsuz kullanılıyor. Siyasi veri yok. "başarılı" yalnızca ajan raporunda, "yok" denetim ifadesi içinde geçiyor. Mutlak yol aramasında iki dosyada da 0 eşleşme var. |
| - | "Fark ilk 20 ilçe özeti" sütunu | Kapsam dışı | Bu turda değerlendirilmedi. Düzeltme 2'ye bırakıldı ve RED gerekçesi değil. |

### Düzeltilecek maddeler (Tur 2 RED)
1. `tr_den` sertleşmeyi ele almalı: okunuşun son sözcüğü sert ünsüzle bitiyorsa (üç, dört, beş, kırk, altmış, yetmiş) "-ten/-tan" kullanılmalı. Örnek: `_UNLU_SON` ve `_ONLAR_SON` tablolarına üçüncü bir "sert ünsüzle biter" alanı eklenebilir. Bunun yerine çıkma eki tamamen kaldırılıp ek gerektirmeyen "20 → 52" biçimine de geçilebilir. Ancak kullanıcının "(örnek: 20'den 52'ye)" ifadesi korunmalı.
2. `test_turkce_ek_yardimcisi` beklentileri düzeltilmeli: "3'ten", "4'ten", "5'ten", "40'tan", "60'tan", "70'ten". En az bir iki/üç basamaklı örnek de eklenmeli (ör. 13'ten, 145'ten). İsteğe bağlı: 0-999'un tamamını okunuştan türeten bir tabloyla karşılaştıran bir test.
3. Bundan sonra rapor yeniden üretilmeli. Bugünkü rapor metni değişmemeli; `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni` geçmeli. Korunan 12 dosyanın SHA-256 değerleri ve pytest sonucu yeniden gösterilmeli.

Not: Bu, yönetici talimatındaki 2 turluk sınıra ulaşan bir RED'dir. Hata yalnızca kodda ve testte. Teslim edilen raporun metni doğru. Düzeltme birkaç satırlık bir iş, ama devam kararı kullanıcınındır.

### Kullanıcıya bakılacaklar (Tur 2)
1. Ek yardımcısındaki sertleşme hatası düzeltilsin mi (önerilir; birkaç satır), yoksa ek kullanmayan "20 → 52" biçimine mi geçilsin?
2. "Fark ilk 20 ilçe özeti" sütunu düzeltme 2'de ele alınacak; Tur 1'deki görüş geçerliliğini koruyor.
3. Bölüm 2'deki örnek paragrafını bir kez okuyun ("içerebilir" ifadesi ve "Sayılar tam sayıya yuvarlanmıştır" cümlesi).

---

## Tur 3 (kullanıcı izniyle)

Karar (Tur 3): KABUL

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1-tur3.md`. Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme1.md`, "Tur 3" bölümü. Kullanıcı talimatı gereği yalnızca aşağıdaki dört madde ve tek bir ek kontrol denetlendi. Yeniden üretim geçici klasörde yapıldı; hiçbir proje dosyası değiştirilmedi.

### Bulgular

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1a | Bölüm 2 örnek paragrafı "a → b" biçiminde ve "hücreler içerir" ifadesiyle mi | GEÇTİ | Rapor satır 73 şu ifadeleri içeriyor: "hücreler içerir (örnek: 20 → 52)", "sayımı 0 → 1", "20. yüzdeliğinde 20 → 52 (90. yüzdeliğinde 90 → 97)", "90. yüzdelikte 89 → 96". Raporda "içerebilir" için 0 eşleşme var. Rapordaki tek ekli sayı "1'e normalize" (satır 9 ve 169). Bu ifade bu görevden önce de vardı, sabit metin ve dilbilgisi olarak doğru. |
| 1b | Sayılar tur 2 ile aynı mı | GEÇTİ | Kod çıktısı: 20. yüzdelik 20,00 → 52,18 (gerçek hücre 20,00 → 52,18); 90. yüzdelik 90,00 → 97,44 (gerçek hücre 88,75 → 96,49). Tur 1'deki bağımsız hesabımla da aynı. JSON SHA-256 `3dbe70dc4329b599…` tur 1 ve tur 2 ile aynı. |
| 1c | Kodda ek üreten yardımcı kaldı mı | GEÇTİ | `endeks_ozgu` modülünde `tr_den`, `tr_e`, `_okunus_son`, `_UNLU_SON`, `_ONLAR_SON` yok (`hasattr` sonucu boş liste). `tools/*.py` ve `tests/*.py` içinde `tr_den`/`tr_e(` için 0 eşleşme var. Tek eşleşme bayatlamış bir `__pycache__` .pyc dosyası; bu kaynak kod değil. |
| 2 | Testler güncellenmiş mi | GEÇTİ | `test_turkce_ek_yardimcisi` kaldırılmış. `test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok` "(örnek: 20 → 52)", "90 → 97", "0 → 1", " içerir (" ve "89 → 96" ifadelerini doğruluyor; ölçüm olmayan yedek cümlede ok işareti olmadığını da denetliyor. `test_ozgu_rapor_gercek_dosyalarla_fark_hucre_tablosu_kaldirildi` gerçek dosyalarla şunları doğruluyor: 20 → 52 ve 90 → 97 sayıları, "içerir" ifadesinin olması, "içerebilir" ifadesinin olmaması ve Bölüm 2 paragrafında "'den" eki olmaması. `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni` korunmuş (Tur 2'de bu testin kaymayı yakaladığını göstermiştim). |
| 3 | Korunan 12 dosyanın SHA-256'sı | GEÇTİ | Kendi `sha256sum` çıktım (ilk 16), Tur 1 ve Tur 2 ile aynı. Parquet'ler: kafe 3a7dfc2612367ff6, ofis 4b680f9aeeadb28a, yazılım ba1b3869cb7aa093, indirim 339a9efcb83840d5, mahalle 54497aa14fd2a4b0, süpermarket b0e9e24d9ca6586b. Profiller: kafe 3f2ffc2dd769eded, ofis 13749014c7c0ad22, yazılım 49253dab99948758, market 0da5f982b1050c84. Ağırlıklar 563d9a0167231121; ilk 20 ilçe raporu fbccc6f20b952fa8. Ayrıca profiller, ağırlıklar ve ilk 20 raporu için `git diff HEAD --quiet` temiz. |
| 4a | Diskteki rapor kod çıktısıyla bayt bayt aynı mı | GEÇTİ | `hesapla` + `rapor` çıktısını üreticinin kullandığı yazma biçimiyle (`write_text(..., encoding="utf-8")`) geçici klasöre yazdım. Rapor için `bayt ayni: True` (SHA-256 `c03c2a121bfa52c7…`, ajan tablosuyla aynı), JSON için `bayt ayni: True`. Not: Windows'ta metin modu satır sonunu CRLF'ye çeviriyor. Bu yüzden bellekteki metni (LF) disk baytlarıyla doğrudan karşılaştırınca sonuç "farklı" çıkıyor. Metin düzeyinde ve üretici yazma biçimiyle karşılaştırmada iki dosya da aynı. |
| 4b | pytest | GEÇTİ | `.venv/Scripts/python.exe -m pytest -q` → `332 passed in 45.80s`. |
| Ek | `reports/model-faz5-endeks.md` Bölüm 9.10 "Düzeltme 1" paragrafı | Bilgi (karara etkisi yok) | `git diff HEAD`: dosyada yalnızca bu paragraf eklenmiş (+2 satır, 0 silme). Paragrafı Tur 1 metniyle sözcük düzeyinde karşılaştırdım (difflib). Değişenler yalnızca şunlar: "içerebilir" → "içerir"; "20'den 52'ye" → "20 → 52" (2 yerde); "0'dan 1'e çıkan" → "0 → 1 olan"; "90'dan 97'ye çıkar" → "90 → 97 olarak ölçülür"; test sayısı cümlesi ("331 geçti (+3 test)" → "332 geçti (tur 1: 331 geçti, +3 test; tur 2'de +2, tur 3'te … −1)"). Başka metin değişmemiş. |

Kapsam dışı, karara etkisi yok: "Fark ilk 20 ilçe özeti" sütunu yerinde duruyor (düzeltme 2). Ajan raporundaki "kafe ve ofis listeleri için tek POI mekanizması yeniden ölçülmedi" notuyla ilgili: Tur 1'deki denetim ölçümümde yazılım listesinde 20/20 hücre, kafede en az 9/20 hücre, ofiste 5/20 hücre tek POI ile listeden düşüyordu. "İçerir" ifadesi bu ölçümle de tutarlı: üç listenin her biri bu tür hücreler içeriyor.

### Kullanıcıya bakılacaklar (Tur 3)
1. Bölüm 2 örnek paragrafını (rapor satır 73) bir kez okuyun: "a → b" biçimi ve "içerir" ifadesi istediğiniz anlamı veriyor mu?
2. "Fark ilk 20 ilçe özeti" sütunu düzeltme 2'de ele alınacak; Tur 1'deki görüş geçerliliğini koruyor.
3. Değişiklikler henüz commit edilmedi. Commit öncesinde `git status` ile yalnızca beklenen dosyaların (`tools/endeks_ozgu.py`, `tests/test_endeks.py`, iki rapor, JSON, görev ve değerlendirme dosyaları) değiştiğini kontrol edin.
