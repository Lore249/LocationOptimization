# Faz 5 kararları (kullanıcı, 2026-12-02)

Kaynak: kullanıcının 2 Aralık 2026 tarihli yazılı kararları. Bu dosya `reports/rapor4.md` planının belirsiz noktalarını kapatır. Kararlar, değiştirilmedikçe bağlayıcıdır; değişiklik yalnızca kullanıcıdan gelir.

## Kararlar

1. **OSM verisi kullanılmaz.** OSMnx, OSM binaları, ohsome (OSM geçmişi) ve OSM kaynaklı sınır dosyaları dahil hiçbir OSM türevi veri girdi olarak alınmaz. Önceki karar korunuyor (`tasks/faz1-araclar.md:29`, `ATTRIBUTION.md:31`, `tools/poi_cek.py:4`).
   - Sonuç: `rapor4.md`'de OSM'e dayanan işler (yol ağı, bina/arazi kullanımı, OSM geçmişiyle zamansal test) bu karar altında yeniden düşünülmelidir; alternatif kaynak bu dosyada belirlenmedi.
2. **İlçe sınırı kaynağı:** HDX "Türkiye - Subnational Administrative Boundaries" (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA). Dosya `data/ham/sinir/` altında (`tur_admin_boundaries.shp.zip`).
   - Lisans alanı belirsiz ("Other"; bir ayna sayfa CC BY-IGO gösteriyor). `data/KUNYE.md`'ye "lisans belirsiz, kullanım ticari değil" diye yazıldı (kullanıcı onayı 2026-12-02; sürüm v01, 2022-01-01; indirme 2026-12-02).
   - Yedek kaynak: GADM (yalnızca ticari olmayan kullanım, yeniden dağıtım yok).
3. **Çözünürlük:** hesap H3 çözünürlük 9; bölge = çözünürlük 8 ebeveyn hücresi.
4. **Ücretli kaynak:** ilk sürümde yok; yalnızca ücretsiz ve herkese açık kaynaklar.
5. **Ağırlıklar:** ajan önerir, kullanıcı onaylar.
6. **Analiz alanı.** Mevcut İstanbul dikdörtgeni (28,5 40,8 29,5 41,3) 39 ilçeden 32'sini tamamen kapsıyor; Silivri hiç kesişmiyor; Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik ve Şile kısmen dışarıda (`reports/sinir-kontrol.md`).
   - İlk sürümde alan genişletilmez.
   - Adım 5.2'de her ilçe için kapsama oranı hesaplanır.
   - Uygulama kısmi kapsamlı ilçelerde "kısmi kapsam" uyarısı verir; hiç kapsanmayan ilçeyi seçtirmez.
   - Sakarya ve sonraki şehirlerde analiz alanı dikdörtgen yerine ilçe poligonlarının birleşiminden türetilir.
7. **İlçe eşleştirme anahtarı:** eşleştirmede ilçe adı değil `adm2_pcode` kullanılır (ad yazımları tutarsız: `reports/sinir-kontrol.md` "Dikkat edilecekler" 1).
8. **Bütçe ve kira ilk sürümde yok.** Sonuçları:
   - Kira modeli (eski Adım 5.5), `tools/kira_dogrula.py`, kira ilanı toplama ve geriye dönük test 6 (kira testi) ilk sürümde yapılmaz.
   - Uygulama girdileri: şehir, ilçe (isteğe bağlı), iş türü, rakip toleransı. Bütçe ve alan girdisi yok.
   - Bölge birleştirici bütçe filtresi uygulamaz ve "bütçe aşımı" bayrağı üretmez; bölgeleri endeks ve yerleşim skoruna göre sıralar.
   - Çıktı kartlarında kira bandı ve bütçe durumu yok; sınırlılık notuna "kira ve bütçe bilgisi içermez" eklenir.
   - Sonraki Kapı 5 ve Kapı 6 kontrol listelerine kira ve bütçe maddeleri yazılmaz.
   - Kira verisi ikinci sürüme ertelendi; `data/ham/kira/` yapısı korunur (not: bu klasör şu an diskte yok; yol `reports/rapor4.md`'deki planlanan yoldur).

## Ek kararlar (kullanıcı, 2026-12-08)
Kaynak: kullanıcının 2026-12-08 yazılı onayı ("hepsinde önerilerini uygulayıp devam edebilirsin"); yöneticinin önerileri olduğu gibi kabul edildi.

9. **Harita zemini:** Uygulama haritasındaki OSM karoları (zemin görüntüsü) karar 1'in kapsamı dışındadır; veri olarak okunmaz, hücreye indirgenmez, modele girmez. Kullanılırsa harita altında "© OpenStreetMap contributors" atfı yazılır.
10. **Kafe-restoran profili:** kümeleşme bileşeni kalır, `rakip_huff` bileşeni çıkarılır (aynı kategoriler iki bileşende ters işaretle kullanılıyordu; doygunluk etkisi kümeleşmenin eşik sonrası eksi kolunda). `rakip_huff`'ın 0,10 ağırlığı kümeleşme bileşenine aktarılır (0,15 → 0,25; "varsayilan").
11. **Profil ağırlıklarının onayı:** Market profili (Faz 2'de onaylı ağırlıklar) onaylıdır. Kafe-restoran, ticari ofis ve yazılım ofisi profillerindeki "varsayilan" ağırlıklar **geçici onaylıdır**: Adım 5.3'e geçilebilir, ancak 5.3'te bu ağırlıklar duyarlılık taramasıyla sınanır ve sonuç kullanıcıya gösterilir.
12. **Kümeleşme eşiği:** Adım 5.3'te birkaç aday eşik denenir, sıralamaya etkisi raporlanır; eşik kullanıcı seçene kadar "varsayilan" kalır.
13. **Vekil etiketleri:** "nitelikli işgücü havuzu" ve "işgücü havuzu" etiketleri olduğu gibi kalır.
14. **Kira modeli notu:** `model-ajani.md:18`'e "kira modeli ilk sürümde kurulmaz (karar 8)" notu eklenir. `CLAUDE.md:9` değiştirilmez (kullanıcı talimatı).
15. **`CLAUDE.md` amaç ve faz satırları (4-5):** yeni kapsama (dört iş türü, iki şehir, Faz 5-6, Kapı 5-6) göre güncellenir.

## Ek kararlar (kullanıcı, 2026-12-08, ikinci tur)
Kaynak: kullanıcının 2026-12-08 yazılı onayı ("Önerilerini uygula, devam et"); yöneticinin önerileri olduğu gibi kabul edildi. Sayısal dayanak: `reports/hesaplama-faz5-ilce-esle.md` (Adım 5.2b), `reports/veri-faz5-ibb-ve-lisans.md` (Adım 5.2d).

16. **İl dışı ve ilçesiz hücreler:** Faz 5'te bir şehrin endeksi, yerleşim modeli ve bölgeleri yalnızca o ilin ilçelerine (`adm1_pcode` eşleşen `adm2_pcode`) düşen H3 hücrelerinden hesaplanır. İstanbul dikdörtgenindeki Kocaeli hücreleri (Gebze, Çayırova, Darıca) ve hiçbir ilçeye düşmeyen nüfuslu kıyı hücreleri dışarıda bırakılır; en yakın ilçeye atama yapılmaz. Karar 6'daki "alan genişletilmez" kuralı korunur. Faz 2-4 çıktıları ve raporları değiştirilmez; bu hücrelerin o çıktılarda yer aldığı sınırlılık olarak kaydedilir (README ve Faz 5 raporları).
17. **Kısmi kapsamlı ilçeler:** Eşik konmaz. Uygulama kısmi kapsamlı her ilçede "kısmi kapsam" uyarısını kapsama oranıyla birlikte gösterir (ör. Çatalca, Şile); hiç kapsanmayan ilçe (Silivri) seçtirilmez (karar 6).
18. **İBB raylı sistem verisi:** Yalnızca 2025 yılı yolcu dosyası ve "rayli-sistem-istasyon-noktalari-verisi" istasyon konum veri seti (GeoJSON) alınır. Yolcu dosyasındaki bozuk koordinatlar kullanılmaz; konum istasyon veri setinden, istasyon numarası (veya eşdeğer kimlik) ile eşleştirilerek alınır. Yavaş ve kesintili sunucu için yeniden deneyen, boyut ve özet (SHA-256) doğrulayan bir indirme aracını hesaplama-ajani yazar. Lisans: İBB Açık Veri Lisansı (atıf zorunlu).
19. **Overture bina ve ulaşım temaları:** ODbL lisanslı ve OSM içeriği barındırdıkları için karar 1 kapsamında kullanılmaz.

## Ek kararlar (kullanıcı, 2026-12-08, üçüncü tur)
Kaynak: kullanıcının 2026-12-08 yazılı onayı ("Önerilerini uygula, devam et"). Dayanak: `reports/degerlendirme-faz5-ilce-esle.md`, `reports/degerlendirme-faz5-ibb-ve-lisans.md`.

20. **İBB veri seti (karar 18'i günceller):** yaş kırılımlı veri seti yerine **toplam yolcu** veri seti (`rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari`) kullanılır; yaş kırılımlı veri seti yalnızca kişiye kayıtlı İstanbulkart yolcularını kapsar. Yıl ve istasyon konumu kuralı karar 18'deki gibidir (yalnızca 2025; konum `rayli-sistem-istasyon-noktalari-verisi`'nden).
21. **Karar 16'nın kapsamı:** il dışı ve ilçesiz hücreler yalnızca **aday** (sıralanan, bölge oluşturan) hücrelerden çıkarılır. Bu hücrelerdeki nüfus, POI ve rakipler komşu il içi hücrelerin talep, erişim (izokron), Huff ve rekabet hesaplarında **kalır** (sınırın öbür yanındaki insanlar ve işletmeler gerçek etkidir).
23. **Sakarya BİM kapsamı (kullanıcı, 2026-12-08, dördüncü tur):** Overture 2026-11-18'de Sakarya'da BİM'in yalnızca 3 kaydı olması bilinen sınırlılık olarak kabul edilir; ücretli veya OSM kaynaklı ek veri aranmaz. Sakarya market rakip ve pozitif tanımlarında ve raporlarda sınırlılık olarak yazılır.
24. **Faz 5 aday kuralı (kullanıcı, 2026-12-08, dördüncü tur):** aday hücre = il içi (bir `adm2_pcode`'a düşen) ve (nüfus > 0 veya POI > 0). Faz 2'nin "nüfus > 0" kuralından genişletildi; ofis ve yazılım ofisi yerleşik nüfusu az iş bölgelerinde de bulunabilir. Boş arazi ve deniz hücreleri aday değildir.
25. **İBB istasyon eşlemesi (kullanıcı, 2026-12-08, beşinci tur):** istasyon konum verisinde kimlik alanı olmadığından yolcu verisi ile konum verisi **istasyon adı + hat kodu** ile eşlenir; ad normalizasyonu (Türkçe karakter, büyük/küçük harf, giriş/yön ekleri) ve **elle tutulan bir eşleme tablosu** kullanılır (hat kodu farkları: `M1` ↔ `M1A`/`M1B`, `IETT TUNEL` ↔ `F2`, Marmaray/TCDD). Eşleşmeyen istasyonlar raporlanır; tahminle konum atanmaz. Gereken yer: Adım 5.6 yaya akışı testi.
26. **İnşaat aşamasındaki istasyonlar:** konum verisindeki "İnşaat Aşamasında" istasyonlar (49) dışarıda bırakılır; yalnızca "Mevcut Hattaki İstasyon" kullanılır.
27. **İBB aracı varsayılan yöntemi:** biçime de bakarak GeoJSON kaynağını doğrudan dosya olarak indiren varsayılan yöntem (datastore toplamı 0 olduğu için) kabul edilir (`reports/degerlendirme-faz5-ibb-indir.md`).
28. **Kümeleşme dönüşümü (kullanıcı, 2026-12-10; karar 12'yi kapatır):** ticari ofis ve yazılım ofisi için **D: g(x) = log(1+x)** (monoton, doygunluk yok); kafe-restoran için **C: plato g(x) = min(x, T)**, T = sayımı sıfırdan büyük aday hücrelerde 75. yüzdelik ("varsayılan eşik"). A (tepe) ve B formları kullanılmaz.
   - Gerekçe: A/B, sayımların büyük kısmı sıfır olduğu için eşiği 0-1'e düşürüyor ve yoğun kümeleri binlerce sıra aşağı itiyordu (en yoğun %1'in sıra ortancası ofiste 3.367, yazılımda 2.403); profillerdeki "kümeleşme olumlu" gerekçesiyle çelişiyordu (`reports/model-faz5-endeks.md` Bölüm 2.2-2.3, `reports/degerlendirme-faz5-endeks-duzeltme1.md`). `rapor4.md` profil tablosu ofis ve yazılım için kümeleşmeyi olumlu sayar → D; kafe için "bir noktaya kadar olumlu, doygunlukta olumsuz" der → C doygunlukta artışı durdurur ama cezalandırmaz.
   - Sınırlılık: kafede "doygunlukta olumsuz" kısmı güvenilir bir formla uygulanamadı; C'de eşiği aşan hücreler aynı değeri alır (bağ grubu). Ağırlıklar değişmez.
   - Kafe eşiği için 60., 75. ve 90. yüzdelikte ilk 20 duyarlılık tablosu raporlanır (Adım 5.3c).
29. **İş türleri arası ayrışma (kullanıcı, 2026-12-10):** seçenek (c). Endeks ve ağırlıklar olduğu gibi kalır; raporlarda iş türüne özgü fark ayrıca gösterilir. Rapor ve uygulama sınırlılık notuna şu cümle girer: "Kafe, ofis ve yazılım endeksleri şu an büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma Adım 5.4 yerleşim modelinden gelecek." Adım 5.4'te iş türüne özgü bileşenlerin katkısı ablasyonla ölçülür. Dayanak: `reports/degerlendirme-faz5-endeks-form.md` (ilk 20 ortaklığı 11-15/20; ilk temel bileşen varyansın %69-76'sı). **Tırnak içindeki cümlenin yerine karar 48'deki metin geçer.**
30. **Profil metin temizliği (kullanıcı, 2026-12-10):** profillerdeki eski kümeleşme formu anlatımları (`gerekce`, `onay_notu` içindeki eski form cümleleri, ofis ve yazılımdaki `rakip_kumelesme.tur`/`esik`/`esik_durumu`) karar 28'e göre güncellenir; ağırlık, işaret, kategori ve onay alanlarına dokunulmaz.
31. **Proje kökündeki `C:` klasörü (kullanıcı, 2026-12-10):** boş ve git dışı olduğu gösterildikten sonra silinir; tekrarını önlemek için ajan tanımlarına Git Bash'te Windows yolu yazma kuralı eklenir.
22. **Yerel yollar:** raporlarda bilgisayarın mutlak yerel yolları (`C:\Users\...`) yazılmaz; mevcut raporlardaki yollar "proje dışı geçici klasör" ifadesiyle değiştirilir (git geçmişinde önceki hâlleri kalır).

## Ek kararlar (kullanıcı, 2026-12-11)
32. **İşletme adları (CLAUDE.md kural 14):** işletme adı içeren dosya depoya girmez, yalnızca sayı özeti girer; zincir marka adları serbesttir. Commit öncesi `tools/ad_taramasi.py`, push öncesi ayrıca `--aralik origin/main..HEAD` çalıştırılır. **Commit'e girecek dosyalarda** (araç çıktısında `[index]` satırları) bulgu varsa commit yapılmaz, kullanıcıya sorulur; commit dışı dosyalardaki bulgular commit'i durdurmaz, yanıtta belirtilir. Kural ve araç: commit a258492.
33. **Çalışma düzeni (bundan sonra geçerli):**
    - **A) Yönetici sormadan karar verir ve ilerler:** teknik ayrıntılar (dosya adları, rapor düzeni, test kapsamı, kod yapısı, küçük düzeltmeler); değerlendirici KABUL verdikten sonra yerel commit (ad taraması TEMİZ, git dışı kontroller temiz ve kapsam onaylı görev içindeyse; push yok); değerlendirici RED verirse ve 2. tur sınırı dolmadıysa düzeltme turu; önceden onaylanmış kararların doğal uzantıları. Bunlar işin sonunda "Aldığım kararlar" başlığı altında en fazla 5 satırla, gerekçesiyle bildirilir.
    - **B) Yalnızca şu durumlarda kullanıcıya sorulur:** push (kontrollerle birlikte, tek mesajda); kapı geçişi; ürün tanımına dokunan kararlar (pozitif/negatif tanımı, etiket kararları, iş türü kapsamı, ağırlıklar, eşikler); veri, lisans, gizlilik riski ya da geri alınamaz işlem (geçmişi yeniden yazma, silme); değerlendirici 2. turda da RED verirse; ciro, kira veya bütçe kapsamına kayan bir şey.
    - **C) Soru biçimi:** tek mesaj, en fazla 3 soru, her birinde öneri ve tek cümle gerekçe; "Sizden beklenen karar" listesi yalnızca B maddelerinden oluşur.
    - **D) Yanıt biçimi:** kısa; yapılan iş, üretilen dosyalar, değerlendirici kararı, sıradaki adım; uzun tablo ve tekrar yok.
34. **5.4a tanım ve kontrol kararları (kullanıcı, 2026-12-11; Claude önerisiyle, kullanıcı onaylı):** market M4 satırları → uygun, kafe satır 9 → uygun; ticari ofis tanım 2 = yalnızca `corporate_or_business_office`, yazılım ofisi tanım 2 = yalnızca `software_development` (yeni 50 örnek, seed 20261212/20261213; `tasks/faz5-yerlesim-a-tanim2.md`, commit 980d579). Eşik 40/50 değişmez.
35. **Kafe-restoran yerleşim modeli ertelendi (kullanıcı, 2026-12-11):** 36/50 < 40/50; 5.4b'de kafe modeli kurulmaz. Kafe için endeks kalır; uygulama (Faz 6) ve raporlarda "yalnızca endeks, yerleşim modeli yok" yazılır. Yeniden değerlendirme protokolü `tasks/faz5-kafe-yeniden-degerlendirme.md` (5.4b sonuçlarından önce commit edildi); 5.4b'den sonra ayrı görev olarak çalıştırılır.
36. **Market notu (kullanıcı, 2026-12-11):** market 5.4b'de modellenebilir; market sonucunun geçtiği tüm raporlarda "kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı" notu taşınır.
37. **Ofis ve yazılım ertelendi; 5.4b yalnızca market (kullanıcı, 2026-12-12):** ticari ofis (tanım 2, 12/50) ve yazılım ofisi (tanım 2, 19/50) eşik altında; 5.4b'de modellenmez, "yalnızca endeks, yerleşim modeli yok". 5.4b kodu `--is-turu` parametreli yazılır. Kafe, ofis ve yazılım için ikinci kaynak protokolü `tasks/faz5-yeniden-degerlendirme.md` (5.4b sonuçlarından önce commit edildi; Overture alanları öncelikli; elle kontrol süre maliyeti önceden kullanıcıya bildirilir). 5.4b raporu: sonuçlar yalnızca market için, diğer iş türlerine genellenemez; market kalite eşiğinde ve M4 marka alanı kanıtına dayanır; iş türleri arası ayrışma bu adımda sınanamadı.
38. **5.4b onayı (kullanıcı, 2026-12-15):** `tasks/faz5-yerlesim-b.md` onaylandı. Genişletilmiş model yalnızca duyarlılık analizidir; eşik kararına ve final model seçimine girmez. Ana model eşiği geçmezken genişletilmiş model geçerse "eşik geçildi" değil "duyarlılık analizinde fark var" yazılır. İkinci kaynak protokolünde OpenStreetMap kullanılmaz; elle kontrol gerekirse satır sayısı ve süre önce kullanıcıya bildirilir.
39. **5.4b sonrası (kullanıcı, 2026-12-15):**
    - Uygulamada (Faz 6) market sıralaması **endeksten** gelir; yerleşim modeli yalnızca raporda kalır. Uygulamada "model destekli" ifadesi kullanılmaz. Uygulamada şu not yer alır: endeks göreli bir "ilgili insan yoğunluğu" göstergesidir; market yerleşim modeli yalnızca nüfusa göre sıralamadan ayırt edilememiştir.
    - İkinci kaynak protokolünün otomatik kısmı (yalnızca Overture alanları) başlar: `tasks/faz5-ikinci-kaynak-a.md`. Elle kontrol gerekirse satır sayısı ve süre önce kullanıcıya bildirilir.
    - Market modelinde gece ışığının ters işareti tek değişkenli ve nüfus kontrollü incelenir: `tasks/faz5-yerlesim-b-isik.md`. Neden bulunamazsa "bilinmiyor" kalır; hipotez "hipotez" diye işaretlenir.
40. **İkinci kaynak: elle kontrol kuralı ve ad tarama istisnası (kullanıcı, 2026-12-15):**
    - **Elle kontrol kuralı (iş türü başına):** 40/50'ye ulaşmak için çözülmemiş satırların **en fazla yarısının** uygun çıkması gerekiyorsa o türün çözülmemiş **bütün** satırlarına elle kontrol uygulanır (süre önce bildirilir, kullanıcı onaylamadan başlamaz). Yarıdan fazlası gerekiyorsa uygulanmaz; tür "yalnızca endeks, yerleşim modeli yok" kalır.
    - **Uygulama tanımı (yönetici):** çözülmemiş satır = ikinci kaynakta "bilgi yok" kalan satır. Gereken uygun = 40 − (çözülmüş satırlardaki uygun). Oran = gereken / çözülmemiş. Yalnızca 1. aşamada uygun olmayan çözülmemiş satırlar üzerinden hesaplanan oran da bilgi için verilir.
    - **Zamanlama notu:** kural, elle kontrolün sonuçlarından önce yazıldı; otomatik kısmın sayıları (27 / 17 / 22 uygun; 43 / 48 / 42 bilgi yok) yazıldığı sırada biliniyordu. Raporda bu böyle yazılır.
    - İkinci kaynak raporu için 3. düzeltme turuna izin verildi; sayılar ve sonuç değişmez.
    - **Ad tarama aracı:** tamamı "İstanbul" ya da "Sakarya" olan adlar taranmaz (büyük/küçük harf ve aksan duyarsız, tam eşleşme); atlanan sayı her çalışmada yazılır. Şehir adını yalnızca içeren adlar taranır.
41. **Adım 5.6 onayı (kullanıcı, 2026-12-15):**
    - `tasks/faz5-geriye-test.md` şartlı onaylandı: değerlendirici dosyayı KABUL edip dosya commit edilmeden yolcu verisi indirilmez (eşik 0,4; "yapılamadı" sınırı 50 birim / yolculuğun %80'i).
    - Raporda şu yazılır: istasyon yolcu sayısı nüfus ve yoğunlukla zaten ilişkilidir; testi geçmek endeksin nüfusa ek bir şey bildiğini kanıtlamaz.
    - Overture'ın 16 Aralık 2026 sürümü yayımlandıktan sonra İstanbul ve Sakarya için arşive indirilir; `data/ham/` git dışı kalır, `data/KUNYE.md`'ye yazılır. Faz 5 sonuçlarında kullanılmaz.
42. Kullanıcının metni (aynen):
    > Karar 42 (kullanıcı, 2026-12-15): ileriye dönük testin geçme ölçütü. 2026-11-18 sürümünde olmayıp yeni sürümde bulunan pozitif kategorili kayıtların ilk %10'da olma oranı ≥ 0,20 olmalıdır (rastgele beklenti 0,10 × 2, eşik 1 ile aynı). Aynı ölçü yalnızca-nüfus temel çizgisi için de hesaplanır. 'Yeni kayıt = yeni açılış' ayrımı için kural (kaynak ekleme ve kimlik değişimi nasıl ayıklanır) test sonucundan önce yazılır. Bu karar, Overture arşivi indirilmeden önce commit'li olmalıdır. Kafe, ofis ve yazılım için de aynı kural geçerlidir.

    - **Sıra notu (yönetici):** 2026-10-21 sürümü 2026-12-15 20:51-20:52'de indirildi; bu metin yöneticiye indirme başladıktan sonra ulaştı ve bu yüzden Ekim sürümünden **sonra** commit edildi. O ana kadar commit'li olan kural `tasks/faz5-overture-arsivi.md` idi (67045ba; içinde geçme eşiği yoktu). Aralık 2026 sürümü ve test edilecek yeni sürüm bu karar commit'li olduktan sonra indirilir.
    - **Yorum onayı (kullanıcı, 2026-12-15):** 0,20 ölçütü, kaynak ekleme ve kimlik değişimi ayıklandıktan sonra kalan kayıtlara uygulanır; ayıklanmamış oran yanında gösterilir (`tasks/faz5-overture-arsivi.md` madde 6).
43. **Yaya akışında market kuralı (kullanıcı, 2026-12-15):** market "geçti" yalnızca üç biçimin (indirim, süpermarket, mahalle market) üçü de ≥ 0,4 ise yazılır. Her biçimin sonucu her zaman ayrı yazılır; raporun ilk tablosunda ve uygulamadaki kalite etiketinde tek bir "market" satırı olmaz: üç satır ya da "kısmen geçti (2/3)" biçimi. "Geçti" başarı ya da kanıt anlamına gelmez. Yolcu verisi indirilmeden önce commit edilir. (Yeni tek market endeksi için karar 50 geçerlidir.)
44. **Overture arşivi ve Faz 6 gösterim maddeleri (kullanıcı, 2026-12-15):**
    - 2026-10-21 sürümü İstanbul ve Sakarya için 20 Aralık'tan önce arşive indirilir; hiçbir Faz 5 sonucunda kullanılmaz. Amaç ve kural veriye bakılmadan önce: `tasks/faz5-overture-arsivi.md`.
    - Sıra aralığı, kart metni, kapsam uyarısı ve iş türü kalite etiketi Faz 6 görev listesine yazıldı (`tasks/faz6-gorevler.md`); Kapı 6 üç bilgiyi ve testini arar. "Güven", "olasılık" ve "doğruluk yüzdesi" sözcükleri sonuç ekranında kullanılmaz.
45. **Spor salonu ve yaş katmanı (kullanıcı, 2026-12-15):**
    - Spor salonu beşinci iş türüdür; Kapı 5'ten sonra, önce yalnızca endeks. Tanım: yalnızca `gym` (pilates ve yoga dışarıda). Ağırlıklar "varsayılan", kullanıcı onayına gelir. Kalite kontrolü 40/50'yi geçmezse "yalnızca endeks" kalır. Bu karar `CLAUDE.md`'deki "dört iş türü" kapsamını genişletir.
    - Yaş katmanı 20-34 (WorldPop beş yıllık grupları; uygulamada "18-35" yazılmaz). Önce ilçe içinde değişip değişmediği ölçülür ve kullanıcıya gösterilir. Değişmiyorsa katman ve hedef kitle filtresi eklenmez. Kartta "bölgede oturanları gösterir" ifadesi yer alır.
46. **3D altıgen görünümü (kullanıcı, 2026-12-15):** Faz 6'nın isteğe bağlı son işi; bina modeli yok (karar 19).
    - Numara notu: 44-46 sayılı kararlar 67045ba commit'inde 43-45 numarasıyla yazılmıştı; kullanıcı isteğiyle yeniden numaralandı.
47. **İstasyon eşleme kararı (kullanıcı, 2026-12-15; yolcu sayısı endeksle yan yana getirilmeden önce):**
    - Eşlenir: T1 Atatürk Öğrenci Yurdu → Cevizlibağ; M1 Kartaltepe → Kocatepe; T4 Kiptaş Venezia (iki yazım) → Metris; T4 Baştabya → 50.Yıl; M3 Bakırköy İdo → Bakırköy Sahil. Kaynak: Vikipedi ve rota siteleri; durak adı eşleşmesidir, veriyle kanıtlanmış değildir.
    - Dışarıda kalır: T1 Cami, T1 Keresteciler, T5 Alibeyköy (önceki taslakta eşleşmişti; T5'te üç Alibeyköy durağı var), T4 Topkapı, M11 Terminal 1.
    - 50 istasyon / %80 sınırı değişmez. Eşleme yeniden denetlenir, KABUL gelince commit edilir ve donar.
48. **Sınırlılık notu güncellendi (kullanıcı, 2026-12-16; karar 29'daki cümlenin yerine geçer):** uygulama notunda ve raporlarda şu metin kullanılır, sonuç **bütün iş türlerinde** gösterilir:
    > Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir.

    - Uygulandığı yerler: `tools/endeks_ozgu.py` (tek kaynak), `models/endeks_ozgu_fark_istanbul.json`, `reports/endeks-ilk20-ilceler-istanbul.md`, `reports/endeks-ozgu-fark-istanbul.md`, `reports/model-faz5-endeks.md`, `tasks/faz6-gorevler.md`. Eski görev dosyaları ve değerlendirme raporlarındaki alıntılar tarihsel kayıt olarak kalır.
49. **Kapı 5 beklemede (kullanıcı, 2026-12-16):** kullanıcı Kapı 5'i henüz geçirmedi. Önce market biçimi incelemesinin sonucu (`tasks/faz5-market-bicim-inceleme.md`: A101, ŞOK ve BİM hangi biçimde, rakip = 0 oranı) raporlanır; kullanıcı ardından hücrelere uydudan bakıp kararını ayrıca yazar. Haritalarda ilçe düzeyinde belirgin bir sorun görmediğini bildirdi. Kapı geçmeden Faz 6 kodu yazılmaz; yalnızca görev taslağı hazırlanır.
50. **Tek "market" endeksi (kullanıcı, 2026-12-16):** indirim, süpermarket ve mahalle market ayrımı kaldırılır; dört market kategorisindeki bütün mağazalar (`grocery_store`, `convenience_store`, `discount_store`, `superstore`) rakip sayılır.
    - **Gerekçe:** (a) rakip = 0 incelemesi: indirim ve süpermarket ilk 10'undaki 20 hücrenin çevresinde 18-52 market varken rakip 0 görünüyor (`reports/hesaplama-faz5-market-bicim.md`); (b) biçim tanımı hatası: A101, ŞOK ve BİM "mahalle market" etiketli; (c) zincirden biçim çıkarmak 3.593 zinciri bilinmeyen mağaza yüzünden gürültülü; (d) uyarı metni adları düzeltmiyor; (e) market yerleşim modeli zaten dört kategoriyi tek pozitif küme olarak kullanıyor. Karar yaya akışı sonucuna dayanmaz.
    - **Değişmeyenler:** ağırlıklar, Huff alfa 1,8, 615,4 m yarıçap, aday hücreler, toptan noktaların rakip dışı olması (K4), yaya akışı eşiği 0,4, 50 istasyon / %80 sınırı ve dondurulan birim listesi. **Yeni eşik dosyası gerekmez:** `tasks/faz5-esikler.md` eşiği iş türü başına koyar, market biçimine bağlamaz; değişen eşik değil, sınanan endeksin tanımıdır.
    - **Karar 43 ile ilişkisi:** 3/3 kuralı yalnızca eski üç biçimin sonucu için geçerli kalır. Yeni endekste tek "Market" satırı vardır: Spearman ≥ 0,4 ise "geçti", değilse "geçmedi".
    - **Eski sonuçlar silinmez.** Üç biçimin sonuçları ve ilk dondurulan kayıt kalır; raporlarda yeni sonuçla birlikte ve şu notla gösterilir: "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)". Faz 2-4 raporları değişmez; ayrı not belgesi yazılır. K5'in ("üç format da kalsın") yerini Faz 5 ve sonrası için bu karar alır.
    - **İleriye dönük test:** market için esas sıralama yeni endekstir (ikinci kayıt); eski üç biçim yanında bilgi olarak verilir. Ölçüt karar 42'dir.
    - **Rakip notu (uygulama ve raporlar):** "Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor." Başka şehirde sayılar o şehrin verisinden yazılır.
    - **Uygulama:** sektör listesinde "Market" tek sektördür.
    - **Önceden bilinenler (yönetici, açıklık için):** bu karar yazılırken yeni tanım, inceleme sırasında bellekte hesaplanmıştı (S2; hem inceleme aracı hem değerlendirici). İlk 10 ilçeleri ve rakip sayıları, rakip = 0 oranları (adaylarda %49,6, ilk %10'da %6,2), eski üç biçimle sıra uyumu (0,957 / 0,956 / 0,9997) ve ilk 10, ilk 20, ilk %10 ortaklıkları biliniyordu. Üç eski biçimin yaya akışı sonuçları da (0,1652 / 0,1133 / 0,0873) biliniyordu. Yeni tanımın yaya akışı sonucu hesaplanmadı; ancak eski "mahalle market" sonucu (0,0873) bilindiği için yeni değerin ona yakın çıkması beklenir. Commit sırası kuralın sonuçtan önce yazıldığını gösterir, sonucun tahmin edilemez olduğunu göstermez.
    - **Karar 48 metniyle ilişkisi:** "altı endeksin hiçbiri" ifadesi ilk çalıştırmanın altı endeksini anlatır. Yeni sonuç gelene kadar metnin yanına şu yazılır: "Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir." Sonuçtan sonra güncel metin kullanıcıya önerilir.
    - Tanım dosyası: `models/profiller_v2/market.json`; görev: `tasks/faz5-market-tek.md`.
51. **Sınırlılık notu güncellendi ve proje dışı yazma yasağı (kullanıcı, 2026-12-18):**
    - Karar 48 metninin yerine geçer; uygulama notunda ve bundan sonraki raporlarda kullanılır:
    > Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.

    - Dayanak: `reports/geriye-test-market-tek.md` (Market 0,0797; Kafe-restoran 0,3926; Ticari ofis 0,3642; Yazılım ofisi 0,3524).
    - Uygulandığı yerler: `tasks/faz6-gorevler.md`, `tools/endeks_ozgu.py` (ve ürettiği dosyalar), `tools/kapi5_gorsel_2.py` (ve Kapı 5 paketi 2). Dondurulan kayda bağlı `tools/market_tek.py` ve `tools/geriye_test_market_tek.py` ile ürettikleri raporlar değişmez (kod SHA-256'sı kayıtta); onlardaki eski metin tarihsel kayıttır. Eski raporlardaki karar 48 alıntıları da tarihsel kayıt olarak kalır. **Görev tanımı (bu madde, CLAUDE.md kural 1 yerine geçer; yönetici, 2026-12-18):** `tools/endeks_ozgu.py` içindeki sabit bu metne çevrilir ve `tools/endeks_rapor.py` çıktıları yeniden üretilir; `tools/kapi5_gorsel_2.py` bu metni aynı sabitten okur, ardından "Market satırı yeni tek Market endeksinin sonucudur" cümlesini ekler ve `reports/kapi5-ilk10-istanbul-2.md`'yi yeniden üretir; aynı araçta EK bloğu ayıklaması CRLF satır sonunu da tanır. Başarı ölçütü: metin dışında hiçbir sayı, hücre ya da PNG değişmez; iki kayıt doğrulaması TAMAM. Rapor: `reports/model-faz5-karar51-metin.md`.
    - İkinci kaydın ilk taslağı git dışı `data/arsiv/2026-12-market-tek-taslak/` altında saklanır.
    - Ajanlar proje klasörü dışına hiçbir dosya yazmaz, kopyalamaz ya da taşımaz; geçici dosyalar proje içinde git dışı `gecici/` altına yazılır (`.claude/agents/` tanımlarına eklendi; `uzman.md` değiştirilmedi). İstisna: pytest'in kendi açıp sildiği geçici dosyalar (yalnızca uydurma test verisi) sistem geçici klasöründe kalabilir. `tools/ad_taramasi.py` ad listesini proje içinde `gecici/ad_taramasi/` altına yazar. Proje kökündeki `pytest.ini` pytest'in `gecici`, `.venv`, `data` ve `.git` klasörlerine inmesini engeller.

52. **Kapı 5 GEÇTİ, sınırlı kapsamla (kullanıcı, 2026-12-19; seçenek 1):**
    - **Kapsam:** endeks "açıklanabilir ön eleme ve sıralama aracı" olarak geçti; doğrulanmış tahmin ya da yaya akışı doğrulaması olarak geçmedi.
    - **Dayanak:** yaya akışı uyumu dört iş türünde de 0,4'ü geçmedi (Market 0,0797; Kafe-restoran 0,3926; Ticari ofis 0,3642; Yazılım ofisi 0,3524; `reports/geriye-test-market-tek.md`). Endeks yalnızca toplam POI ve yalnızca merkezilik çizgilerinden ayrışmıyor; Market bu çizgilerin açıkça altında (`reports/merkezilik-temel-cizgi.md`, sonradan eklenen bilgi amaçlı karşılaştırma). Merkezilik çizgisinin 0,4'ün üstünde olması bir geçme sonucu değildir. Model "yalnızca endeks" etiketiyle kalır; karar 40, 48 ve 51 değişmez.
    - **Uygulama:** Market için kalite etiketi diğer iş türlerinden daha zayıf gösterilir; etiket sonuç dosyasından okunur, elle yazılmaz (`tasks/faz6-gorevler.md` 6.2).
    - **Yasak ifadeler:** "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli". Kapsam (yönetici kararı): sonuç ekranı, dışa aktarım ve Faz 6'da yeni yazılan kullanıcıya dönük belgeler; eski raporlar tarihsel kayıttır. Test kuralı `tasks/faz6-gorevler.md` 6.2'de.
    - Faz 6 başlar; karar 49'daki "Kapı 5 geçmeden Faz 6 kodu yazılmaz" koşulu kalkar.

53. **Faz 6 başlangıç kararları (kullanıcı, 2026-12-19):**
    - **Spor salonu (6.2b):** profil taslağı hazırlanır; tanım yalnızca `gym`. Ağırlıklar ayrıca kullanıcı onayına gelir. Kalite kontrolü 40/50'yi geçmezse iş türü "yalnızca endeks" ve **Zayıf** etiketle çıkar ve bu raporlanır.
    - **Yaş katmanı ölçütü (6.2c), veriye bakılmadan sabitlendi:** ilçelerin en az yarısında, **yalnızca aday hücrelerde** 20-34 yaş payının %10-%90 aralığı 2 yüzde puandan darsa "değişmiyor" sayılır; katman ve hedef kitle filtresi eklenmez. **2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur.** Kaynak: WorldPop R2025A yaş-cinsiyet, 100 m, 2025, CC BY 4.0 (atıf zorunlu); `data/KUNYE.md`'ye kaydedilir. Uygulama ayrıntısı: `tasks/faz6-yas-katmani.md`.
    - **gecici/scratchpad-tasinan/** silinmez; proje içinde git dışı kalır. Proje bitiminde kullanıcıya yeniden sorulur.

54. **Spor salonu ağırlıkları ve DOI düzeltmesi (kullanıcı, 2026-12-19):**
    - Spor salonu ağırlıkları onaylandı: nüfus 0,35 (+), ofis yoğunluğu 0,15 (+), ulaşım 0,10 (+), gece ışığı 0,15 (+), çevredeki spor salonu sayısı 0,25 (−). **Varsayılan, kaynaksız; ev yakınlığı varsayımı.** Uygulamada ağırlık etiketi "varsayılan" kalır. Okul yoğunluğu profilde yok. Yaş katmanı eklenmez (6.2c sonucu "değişmiyor", karar 53).
    - Mevcut nüfus rasterının DOI kaydı WP00840 (1 km ürünü) yerine WP00839 (100 m ürünü) olarak düzeltildi: `data/KUNYE.md`, `ATTRIBUTION.md`, `tools/nufus_cek.py` (yorum), `tasks/faz1-araclar.md`. Eski raporlardaki WP00840 geçişleri tarihsel kayıttır. Veri ve sonuçlar değişmez.

55. **Spor salonu kalite kontrolü geçmedi (kullanıcı, 2026-12-21):**
    - Kontrol tablosunun 13 satırı (1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49) "uygun değil" etiketlendi. **Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı.** Etiketleri kullanıcı adına Claude (sohbet asistanı) verdi; yalnızca tablodaki ad, kategori ve confidence alanlarına baktı, web araması yapmadı. İnsan kontrolü gibi sunulmaz.
    - Kalan 37 satır etiketlenmedi: en çok 37/50 uygun çıkabileceği için 40/50 eşiği geçilemez. Kural dosyasındaki "kullanıcı kontrolünden sonra kesinleşir" koşulu, kullanıcının bu yazılı kararıyla karşılandı sayılır.
    - Sonuç: iş türü "yalnızca endeks" ve **Zayıf** etiketle çıkar (karar 53); metin sonuç dosyasından (`models/kalite_kontrol_spor_salonu_istanbul.json`) okunur.
    - Kalite kontrolü bir makullük testidir, kanıt değildir; sonuç ileride insan kontrolüyle değişebilir.
    - Spor salonu kartına not: "Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939)." Değer sonuç dosyasından okunur.
    - Görev: `tasks/faz6-spor-salonu-bolge.md`.

56. **Sade arayüz ve sınırlılık notunun görünen metni (kullanıcı, 2026-12-22):**
    - Uygulama, teknik bilgisi olmayan bir kullanıcının anlayacağı biçimde sadeleşir (adım 6.2d, `tasks/faz6-sade-arayuz.md`). Karar 51'in metni değişmez; değişen, ekranda nerede ve nasıl gösterildiğidir.
    - **Görünen metin** (her sonuç ekranında): "Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Gerçek yaya yoğunluğuyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez." Spor salonu için ek satır: "Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın."
    - **Tam metin:** karar 51 notu "Ayrıntılar ve sınırlılıklar" bölümünde (kapalı genişletici) aynen kalır. Karar 39 notu ve atıflar da orada bulunur. CSV ve KML'deki not tam metindir.
    - **Teknik içerik** (endeks, Spearman ve aralıkları, bootstrap, H3, aday hücre, temel çizgi, ağırlık, özgü/ortak bileşen, istasyon sayıları, veri sürümü) varsayılan ekranda yer almaz; yalnızca kapalı "Teknik ayrıntılar" bölümünde bulunur.
    - **Değişmeyenler:** Kapı 6'nın üç maddesi (sıra aralığı, kapsam uyarısı, iş türü kalite etiketi) her sonuç ekranında görünür kalır, ama düz dille ve kısa yazılır. Kalite düzeyi sonuç dosyasından okunmaya devam eder ve Zayıf görsel olarak ayrı kalır. Yasak ifadeler (karar 52) ve işletme adı kuralı aynen sürer.
    - Bu karar, `tasks/faz6-gorevler.md` 6.2'deki "sınırlılık notu her sonuçta görünür (aynen)" kuralının ve Kapı 6 listesindeki ilgili satırın yerine geçer.

57. **Kullanım kaydında yalnızca gerçek kullanım (kullanıcı, 2026-12-22):**
    - İleriye dönük test yalnızca gerçek kullanımı sayar. Deneme ve kontrol satırları kullanım kaydından (`data/uygulama/kullanim/`) çıkarılır, silinmez; git dışı `gecici/kullanim-deneme/` altında açıklama notuyla (`NOT.md`) tutulur.
    - Çıkarılanlar (2026-12-22): ajan denemesi 2 satır (2026-12-19, 2026-12-21); **kullanıcı tarayıcı kontrolü, gerçek kullanım değil**, 12 satır (2026-12-22 09:40-09:44). Bu tarihten sonra kullanım kaydı boş başlar.

58. **Görünür kaynak satırı, sınama ifadesi ve Sakarya veri eksikliği notu (kullanıcı, 2026-12-22):**
    - **Kaynak satırı:** sonuç ekranının altında, görünür ve tek satırlık, düz dilli bir veri kaynağı satırı bulunur. İçeriği `ATTRIBUTION.md`'den alınır ve atıf gerektiren bütün kaynakları kapsar: Overture Maps Foundation, WorldPop (CC BY 4.0), NOAA/EOG VIIRS gece ışığı, İBB Açık Veri. Harita zemini için "© OpenStreetMap contributors" da yer alır. Tam atıflar "Ayrıntılar ve sınırlılıklar" bölümünde kalır.
    - **Sınama ifadesi:** karar 56'daki görünen metinde "Gerçek yaya yoğunluğuyla yaptığımız sınamada" yerine veriye uygun bir ifade kullanılır. Sınama, İBB raylı sistem istasyon yolcu sayılarıyla yapıldı. Sınamaya giren birimlerin hatları (`models/geriye_test_birimler_istanbul.csv`) metro ve tramvayın yanında Marmaray (TCDD), füniküler, teleferik ve Tünel'i de içerir. Bu yüzden yönetici, kullanıcının "veri setindeki hatlara göre eşdeğer doğru ifade" koşuluna göre şu metni seçti: "Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı". Görünen hiçbir metinde "gerçek yaya yoğunluğu" ifadesi kalmaz; bu testle sınanır. Karar 51 tam metni ayrıntıda aynen kalır.
    - **Sakarya (6.4 için; görünen metni karar 59 ile değişti):** Sakarya sonuç ekranında veri eksikliği düz dille ve görünür biçimde yazılır: "Bu şehirde kayıtlı mekân verisi İstanbul'dan daha eksik; sonuçlar daha az bilgiye dayanıyor." Dayanak sayılar (kayıtlı mekânı olmayan nüfuslu hücre payı; 50 kişiden kalabalık hücrelerde Sakarya %32,2, İstanbul %9,0) veri dosyasından okunur, koda elle yazılmaz. Sakarya'nın sınama ifadesi 6.4 sonucuna göre ayrıca belirlenir (İstanbul raylı sistem sınaması Sakarya'yı kapsamaz).

59. **Sakarya yaya sayımı yapılmayacak (kullanıcı, 2026-12-22):**
    - Kullanıcı sahaya inemiyor. Nokta listesi ve saha planı hazırlanmaz. Nokta sayısı, ilçe dağılımı ve çıkış noktası soruları düştü.
    - **Sakarya yaya akışı testi: yapılamadı.** Gerekçe: saha sayımı yapılmadı. Yerine vekil ya da uydurma veri konmaz. Başka bir ölçüm (ör. yerleşim modeli, POI kapsamı) yaya akışı sınaması ya da doğrulama gibi sunulmaz.
    - **Sakarya ekranı:**
      - Kalite etiketi "Henüz sınanmadı" olur. Daha zayıf etiket gerektiren bir kalite kontrolü varsa o etiket korunur: spor salonunun veri tanımı kontrolü (karar 55) aynı Overture kategorisini sınadığı için Sakarya'da da Zayıf kalır ve "kontrol İstanbul örneğinde yapıldı" notu eklenir.
      - Düz dille görünür not: "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik." CSV ve KML aynı notu taşır.
      - İstanbul'daki sınama sonuçları (raylı sistem yolcu sayısı sınaması, kalite düzeyleri, Spearman değerleri) Sakarya için geçerliymiş gibi gösterilmez. Karar 51 tam metni Sakarya ekranında yalnızca "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" başlığı altında, Ayrıntılar bölümünde durur.
      - Karar 58'deki Sakarya veri eksikliği notunun görünen metni bu notla birleşir; dayanak sayılar veri dosyasından okunur ve Ayrıntılar'da kalır.
    - **6.3b:** yazılan kural, araç ve form (`reports/sakarya-yaya-sayim-kurali.md`, `reports/sakarya-yaya-sayim-formu.md`, `config/sakarya_yaya_sayim_sablon.csv`, `config/yaya_sayim_kural.json`, `tools/yaya_nokta_sec.py`, `tools/yaya_sayim_plan.py` ve testleri) "uygulanmadı (kullanıcı kararı)" notuyla saklanır. Değerlendirici denetimi bu kararla kapatıldı (karar verilmedi, yeni tur açılmadı); bu dosyalar denetlenmemiştir. Araç gerçek veriyle hiç çalıştırılmadı.
    - Kapı 6'daki yaya sayımına bağlı madde bu karara göre değişti (`tasks/kapi-kontrol-listesi.md`). Kapı 6 geçmiş sayılmaz; kapıyı yalnızca kullanıcı geçirir.

60. **Şehirler arası aktarım yapılmayacak (kullanıcı, 2026-12-22):**
    - İstanbul'da kurulan market yerleşim modeli Sakarya'ya uygulanmaz. Sonuç: **yapılamadı**.
    - **Gerekçe:** Test teknik olarak çalıştırılabilirdi, ancak şu üç nedenle sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı:
      - Sakarya'da market zincir bilgisi %48,7 oranında eksik.
      - BİM'in yalnızca 2 kaydı var.
      - Model İstanbul'da da nüfus sıralamasından ayırt edilemedi (`models/yerlesim_istanbul_market.json`, `bootstrap.fark.ana_eksi_nufus`).
      Sayıların kaynağı: `reports/sakarya-veri.md`.
    - Sakarya raporunda (`reports/sakarya-rapor.md`) ve Sakarya ekranının Ayrıntılar bölümünde tek cümle görünür: "Sakarya'da ne yaya akışı sınaması (saha sayımı yapılmadı) ne de İstanbul modelinin Sakarya'ya aktarım sınaması (sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı) yapıldı."
    - Kapı 6'daki "şehirler arası aktarım sonucu ya da 'yapılamadı' gerekçesi yazılı" maddesi, bu gerekçe `reports/sakarya-rapor.md`'ye yazıldığında karşılanır. Kapı 6 geçmiş sayılmaz.
61. **Rakip sorusunun tanımı olduğu gibi kalır (kullanıcı, 2026-12-22):**
    - Seçenekler değişmez:
      - "Orta düzeyde olabilir": şehirdeki sıralanan bölgelerin rakip değerinin 90. yüzdeliğini aşanlar elenir.
      - "Az olsun": 75. yüzdeliği aşanlar elenir.
    - Eşik, ilçe seçiliyken de şehir dağılımından gelir. Ağırlıklar değişmez; süzgeç yalnızca eler.
    - Ekrana "bu seçim ilk 3'ü değiştirmedi" türü ek metin konmaz.
    - Dayanak: `reports/model-faz6-rakip-suzgeci.md`.
      - Kod hatası yok.
      - İlk 3'ün çoğu zaman değişmemesi tanımdan gelir: İstanbul "Orta" seçeneği ilk 3'ü değiştirmez, "Az" market ilk 3'ünü değiştirir.
      - Sakarya'da market ilk 20'sinin hepsinde kayıtlı rakip yok.
      - İncelenen diğer seçenekler (A.6 bölümünde 2-4) uygulanmadı.

62. **Sanayi alanı sınırlılığı: ekran notu ve uydu bağlantısı (kullanıcı, 2026-12-25; seçenek A):**
    - Sıralama, skor, ağırlık, eşik ve tanım değişmez. Dayanak: `reports/model-faz6-sanayi-inceleme.md`.
    - **Görünür not** (sonuç ekranında, kapalı bölümde değil, iki şehirde ve bütün iş türlerinde), aynen: "Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin."
      - Market'te ek cümle: "Kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez."
      - Spor salonunda ek cümle: "Kayıtlı spor salonu görünmemesi puanı yükseltir; bu, orada spor salonu olmadığı anlamına gelmez."
      - Diğer iş türlerinde ek cümle yok.
    - **Uydu bağlantısı:** her sonuç kartında bölge merkezini açan "Uydu görünümünde bak" bağlantısı bulunur. Yalnızca dış bağlantıdır; Google'dan veri okunmaz. Ayrıntılı CSV'de de bağlantı sütunu vardır.
    - **Sakarya raporu:** inceleme özeti ve bilinen sorun yazılır: Sakarya market 1. ve 2. sırası sanayi alanında görünüyor (Claude'un vekil kontrolü; insan kontrolü değil); nedeni kanıtlanmadı.
    - **Gelecek iş (yapılmadı, başlamak için kullanıcı onayı ister):** seçenek B, yani sanayi alanı ölçütünün sonuçlara bakmadan sabitlenmesi, sınanması ve uyarı işareti.
    - Kapı 6 geçmiş sayılmaz.

    - **Ek (kullanıcı, 2026-12-25):** Sakarya market 3. sırası da (Arifiye, 40.719895, 30.398454; sıra aralığı 2-3) ağırlıklı sanayi alanı görünüyor (Claude'un vekil kontrolü; insan kontrolü değil). Yani Sakarya market ilk 3'ünün üçü de sanayi alanında görünüyor.
    - **Ek (kullanıcı, 2026-12-25):** seçenek B'nin sınaması Kapı 6'dan önce yapılır. Ölçüt ve kural sonuçlara bakılmadan commit edildi (e354788, `tasks/faz6-sanayi-olcut-sinama.md`). Uygulamaya hiçbir şey eklenmez; yakalanan, kaçan ve yanlış alarm sayıları kullanıcıya getirilir. **Sonuç (63 bölge):** yakalanan 7, kaçan 6, yanlış alarm 2, doğru boş 48; Sakarya market ilk 10'unun 9'u sanayi alanı görünüyor (`reports/model-faz6-sanayi-sinama.md`; Claude'un vekil kontrolü). Uygulamada ne yapılacağı karar 64'tedir.

63. **Ayrıntılı CSV Türkçe Excel'e uyumlu (kullanıcı, 2026-12-25):**
    - Ayraç ";" olur (sade CSV ile aynı). Ondalık sayılar (enlem, boylam, bölge endeksi) virgüllüdür. "#" ile başlayan not satırları tek hücrede kalır. Uydu bağlantısındaki koordinat noktalı kalır.
    - Sütun adları, sırası, değerler ve sıralama değişmez; sade CSV ve KML değişmez. Görev: `tasks/faz6-csv-excel.md`.
    - **CSV kontrolü (2026-12-26, push'tan sonra yazıldı).** Kullanıcının sözü: "Ayrıntılı CSV'yi (İstanbul / Market) indirip ______ (Excel / Numbers) ile açtım; her şey düzgün görünüyor." Boş kalan program adı sorulunca kullanıcının yanıtı (2026-12-26): "ikisiyle de açtım", yani Excel ve Numbers. Bu bir insan kontrolüdür ve yalnızca bu dosya içindir; Excel'in sürümü ve dil ayarı yazılmadı.
    - Kullanıcının ilettiği yapay zekâ kontrolü (insan kontrolü değil): UTF-8 BOM'lu, ayraç ";", 27 not satırının hiçbiri bölünmüyor, 22 sütun, 2600 veri satırında bozuk satır ve boş hücre yok, ondalıklar virgüllü, şehir sırası 1-2600 kesintisiz. Bu, Excel'de açılış sınaması değildir.

64. **Sakarya market sonucu gösterilmez; bölgelere uyarı işareti eklenmez (kullanıcı, 2026-12-25):**
    - Seçenek B'nin sınamasından sonra bölgeye özel uyarı işareti eklenmez; ölçüt geliştirilmez. Sıralama, skor, ağırlık, eşik, tanım ve veri dosyaları değişmez.
    - **Sakarya + Market:** sonuç, harita ve indirme gösterilmez. Yerine aynen: "Sakarya'da market için bölge sıralaması şu an gösterilmiyor. Uydu görüntüsüne bakıldığında ilk 10 bölgenin 9'u sanayi alanı gibi görünüyor (yapay zekâ kontrolü, insan kontrolü değil). Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin."
    - **Sakarya + Spor salonu (2026-12-26'da karar 65 ile değişti, uygulanmıyor):** sonuç ekranına ek cümle, aynen: "Sakarya'da spor salonu için ilk 10 bölgenin 4'ü sanayi alanı gibi görünüyor (yapay zekâ kontrolü)."
    - Gizleme kuralı ve sayılar bir dosyadan okunur, koda elle yazılmaz. Sayıların kaynağı: `reports/model-faz6-sanayi-sinama.md` (ana sayım, tasarım bölgeleri dahil).
    - Sakarya market endeksi dosyalarda ve raporda kalır; yalnızca uygulamada gösterilmez.
    - **Ek (kullanıcı, 2026-12-25):** Kapı 6 gözle kontrol listesinde Akyazı'nın yerine market dışından bir bölge konur. Listenin seçim kuralı market olmadan uygulandı: Arifiye, spor salonu 2. sıra (aralık 1-2).
    - Görev: `tasks/faz6-sakarya-market-gizleme.md`. Kapı 6 geçmiş sayılmaz.

65. **Sakarya spor salonu sonucu da gösterilmez (kullanıcı, 2026-12-26; karar 64'ün spor salonu maddesinin yerine):**
    - Dayanak: kullanıcının gözle kontrolü (insan kontrolü, `reports/kapi6-bolgeler.md`). Sakarya'da sanayi görülen iki bölge spor salonu 1. (aralık 1-2) ve 2. (aralık 1-2) sırasıdır; İstanbul'daki 5 bölgede sanayi görülmedi.
    - **Sakarya + Spor salonu:** Market gibi sonuç, harita ve indirme gösterilmez. Yerine aynen: "Sakarya'da spor salonu için bölge sıralaması şu an gösterilmiyor. Listenin başındaki bölgeler uydu görüntüsünde sanayi alanı gibi görünüyor. Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin."
    - Karar 64'teki ek cümle kullanılmaz. Sakarya market metni değişmez. Sıralama ve veri dosyaları değişmez.
    - Görev: `tasks/faz6-sakarya-market-gizleme.md`, "Ek (karar 65)". Kapı 6 geçmiş sayılmaz.

66. **Kapı 6 GEÇTİ (kullanıcı, 2026-12-26; sözü: "geçiriyorum"):**
    - Dayanak: `reports/degerlendirme-kapi6-2.md` (yayımlanan kod a375350; 13 maddenin 13'ü karşılandı, 1412 test geçti; KABUL).
    - Kapsam karar 52'deki gibi kalır: açıklanabilir ön eleme ve sıralama aracı; yaya akışı sınamasını geçmiş bir tahmin değildir.
    - **Karardan önce bildirilen sınırlar:** İstanbul'da dört iş türü yaya akışı sınamasında 0,4'ü geçmedi, spor salonu bu sınamaya girmedi; Sakarya sınanmadı; Sakarya'da görünen üç iş türünün ilk 3'ü aynı üç bölge (sıra aralıkları 1-1 ile 3-3 arasında); yeni kod Windows'ta çalıştırılmadı.
    - **İstanbul'da sanayi:** kullanıcıya üç bölgenin uydu bağlantısı verildi: Zeytinburnu (spor salonu 2. sıra, aralık 2-3), Bayrampaşa (spor salonu 6. sıra, 3-12), Esenyurt (market 7. sıra, 1-47). Üçü de önceki sınamada "sanayi" etiketi almıştı (yapay zekâ kontrolü). Soru: "Üç bölgede, en azından Zeytinburnu'nda ne görüyorsunuz?" Kullanıcının yanıtı (insan kontrolü), aynen: "genel oalrak sanayi böglesi görüyorum daha çok üretime dayalı iş yerleri". Üçüne de bakıp bakmadığı sorulunca yanıtı, aynen: "hepsine baktım hepsi okay". Gözlem bölge bölge ayrılmadı.
    - Kullanıcı kapıyı ilk yanıtıyla aynı mesajda geçirdi. "Bu İstanbul bölgeleri uygulamada görünmeye devam etsin mi?" sorusuna yanıtı, aynen: "etsin". Uygulama değişmedi; genel sanayi notu ve uydu bağlantısı ekrandadır.

67. **İnsan uzman değerlendirmesi kapatıldı (kullanıcı, 2026-12-26; sözü: "tamamen kapat"):**
    - Proje sonuna bırakılmış olan insan uzman değerlendirmesi yapılmayacak. Sonuç "yapılmadı" diye yazılır; yerine başka bir sonuç konmaz.
    - Yapay zekâ uzman paneli (`reports/uzman-yz-uyum.md`) insan uzman değerlendirmesinin yerine geçmez; bu değişmez.
    - Hazır form paketleri ve eski raporlardaki "beklenmektedir" ifadeleri silinmez; yazıldıkları güne aittir.

## Değişmeyenler (hatırlatma)
- Ciro tahmini yok; siyasi değişken kapalı; kapıları yalnızca kullanıcı geçirir; `data/firma/` kullanılmaz.
- Faz 5 başladı (Adım 5.1, 2026-12-02); bu dosya karar kaydıdır.

## Bu kararlardan doğan açık işler (karar değil, kayıt)
- Karar 62: seçenek B sınandı (`reports/model-faz6-sanayi-sinama.md`) ve uyarı işareti eklenmemesine karar verildi (karar 64); açık iş değildir.
- Karar 1: OSM'siz yol/bina/zaman verisi için kaynak seçilmedi (bilmiyorum).
- Karar 2: sınır dosyası okundu ve kontrol edildi: `reports/sinir-kontrol.md`.
- Karar 3: res 9 → res 8 toplama kuralı (ör. ebeveyn hücre içinde toplama/ortalama) henüz tanımlı değil.
- `CLAUDE.md` (satır 8, 9, kural 12-13) ve ajan tanımlarındaki değişiklikler (`model-ajani.md` satır 13, 15, 18; `veri-ajani.md` satır 14) kullanıcı onayıyla 2026-12-02'de uygulandı. `uzman.md` değiştirilmedi.
- Karar 6: ilçe kapsama oranı Adım 5.2b'de hesaplandı (`reports/hesaplama-faz5-ilce-esle.md`, KABUL).
- Faz 6.3 (Sakarya hattı): ham Sakarya POI dosyaları ilçe birleşimiyle (`data/islenmis/alan_sakarya.gpkg`) **zorunlu olarak** kırpılacak; kontrol değerleri places 29.078, market 931 (`reports/degerlendirme-faz5-sakarya-poi.md`). `h3_indirge` için ilçe birleşimi poligonuyla evren süzgeci de bu adımda yazılacak.
- Bilinen veri sınırlılığı (Sakarya, Overture 2026-11-18): BİM yalnızca 3 market kaydı; zinciri bilinmeyen market oranı %47,2 (İstanbul %37,7). Overture kapsam eksikliği; ad eşleme kuralı kaynaklı değil (`reports/degerlendirme-faz5-sakarya-poi.md`). Sakarya market rakip ve pozitif tanımlarında sınırlılık olarak yazılacak.
