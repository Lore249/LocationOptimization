Karar: KABUL

(Tur 2, 2026-12-22. Tur 1 kararı RED idi; Tur 1 bölümü aşağıda tarihsel kayıttır, Tur 2 bölümü en sondadır.)

# Değerlendirme: Faz 6.2d "Sade arayüz" (model-ajanı işi)

Tarih: 2026-12-22. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz6-sade-arayuz.md`. Ajan raporu: `reports/model-faz6-sade-arayuz.md`. Dayanak: karar 50, 51, 52, 55, 56, 57 (`tasks/kararlar-faz5.md`); Kapı 6 listesi (`tasks/kapi-kontrol-listesi.md`).
Kapsam: `app/uygulama.py`, `app/sorgu.py`, `app/harita.py`, `tests/conftest.py`, `tests/test_sorgu.py`, `tests/test_uygulama_metin.py`, `reports/uygulama-ornekleri.md`. Aynı ağaçtaki 6.3 Sakarya dosyaları bu denetimin konusu değil.
Hiçbir proje dosyası düzeltilmedi. Geçici dosyalarım yalnızca git dışı `gecici/degerlendirme-sade-arayuz/` altında (liste en sonda).

## Özet
İşin büyük bölümü sağlam: tam test takımı geçiyor, ad taraması temiz, iki kayıt doğrulaması TAMAM, hazır katmanlar ve `tools/bolge_birlestir.py` değişmemiş. Jargon testi gerçekten genişletici dışındaki metni topluyor; sokulan 4 farklı jargon bozukluğunu yakalıyor. Kalite düzeyi dosyadan okunuyor. Karar 56 ve 51 metinleri aynen kullanılmış. Kullanım kaydına test yazmıyor.
RED'in nedeni üç gerçek hata. (1) Varsayılan ekranda, seçilen ilçenin verisi eksik olduğu halde "Seçilen yerin verisi tam." yazabiliyor. (2) "Bütün İstanbul'da N. sırada" cümlesi sıra aralığı olmadan gösteriliyor (CLAUDE.md kural 8). (3) Sade CSV'deki kapsam notu yalnızca ekrandaki ilk 3 bölgeye bakıyor, ama dosya bütün bölgeleri içeriyor. Üçü de küçük düzeltme gerektirir.

## A) Kod ve test kontrolleri

| # | Madde | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Tam pytest | GEÇTİ | `.venv/Scripts/python.exe -I -m pytest -q` sonucu: **1095 passed, 1 warning, 372 sn**, çıkış kodu 0. Uyarı 6.3'e ait (`tools/kategori_ozellik.py`, spor salonu testinde eksik kategori). Çıktı: `gecici/degerlendirme-sade-arayuz/pytest_tam.txt` |
| 2 | Ad taraması | TEMİZ | `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)", taranan tekil ad 474 |
| 3 | İki kayıt doğrulaması | TAMAM | `tools/ileriye_kayit.py --sehir istanbul --dogrula`: "DOĞRULAMA: TAMAM" (14 dosya). `tools/market_tek.py --sehir istanbul --dogrula`: "DOĞRULAMA: TAMAM" (3 dosya) |
| 4 | Katman SHA-256 ve bölge aracı | DEĞİŞMEDİ | `data/uygulama/istanbul/` 15 dosyanın SHA-256 değerini yeniden hesapladım; ajanın `gecici/sade-arayuz/sha_once.txt` listesiyle 15/15 aynı. Dosya tarihleri 2026-12-19 ve 2026-12-21, yani bu işten önce. `git diff --quiet -- tools/bolge_birlestir.py` boş döndü (son commit 1e80f5f) |
| 5a | Jargon testi gerçek mi | EVET | `_metin()` genişletici içine inmiyor, yalnızca etiketini alıyor. Ayrıca her senaryoda "Varsayımlar değişirse" var mı diye bakıyor, böylece boş metinle geçemiyor. **Mutasyon denemeleri** (yalnızca monkeypatch ile; `gecici/degerlendirme-sade-arayuz/test_mutasyon2.py`): kalite açıklamasına "Spearman", kenar çubuğuna "H3", kart gerekçesine "endeks", rakip seçeneğine "ortanca" ekledim. Proje testi dördünde de doğru iddiadan kırıldı (`['spearman']`, `['h3']`, `['endeks']`, `['ortanca']`). Bozulmamış hali geçiyor. Teknik ayrıntılar bölümünde "Spearman" olduğu halde test geçiyor; bu da genişletici içinin taranmadığını gösteriyor |
| 5b | Üç madde her sonuçta | EVET (bir içerik hatası var, bkz. RED 1) | `test_uc_madde_her_sonuc_ekraninda_gorunur` 5 iş türü × 2 senaryoda koşuyor. Kapsam satırını silen mutasyon testi kırdı (M5). Boş sonuç ekranında kalite kutusu ve sade not var, kart ve kapsam satırı yok (bölge olmadığı için yerinde) |
| 5c | Kalite düzeyi dosyadan mı | EVET | Bağımsız okuma: market_tek iki çizgide de "temel çizgiden düşük" → Zayıf. Kafe, ofis ve yazılımda iki çizgi "ayırt edilemiyor" → Sınırlı. Spor salonu dosyası ornek 50, esik 40, uygun null, uygun_en_cok 37 → Zayıf. **Mutasyon M7:** sonuç dosyasının bir kopyasında kafe çizgilerini "temel çizgiden düşük" yaptım; ekranda Kafe/Restoran kırmızı "Zayıf" çıktı, yani düzey koda yazılı değil. **M6:** Zayıf kutusunu turuncu çizdirdim; test kırıldı (Zayıf `st.error`, Sınırlı `st.warning`) |
| 5d | Karar 56 sade metni ve karar 51 tam metni | AYNEN | Test metni `kararlar-faz5.md`'den okuyor. M8 denemesinde sade not değişince test kırıldı. Karar 51 metni ekranda yalnızca "Ayrıntılar ve sınırlılıklar"da duruyor. Ayrıntılı CSV, sade CSV ve KML'de de bulunuyor (`test_yasak_ifade_ekran_csv_kml_yok_ve_notlar_var`, `test_sade_csv_*`) |
| 5e | Spor salonu ek satırları | DOĞRU | "Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın." ve "Spor salonu bu sınamaya girmedi." yalnızca spor salonunda var. Test diğer dört türde yokluğunu da sınıyor |
| 5f | Yasak ifadeler | YOK | Ekranın tamamı (genişleticiler dahil), iki CSV, KML ve `uygulama-ornekleri.md` testlerle taranıyor. `uygulama-ornekleri.md` üzerinde benim grep'im de bulgu vermedi |
| 5g | İndirmeler | EVET, bir not hatasıyla (RED 3) | Bağımsız: Market İstanbul sade CSV'de 2.600 satır var. Kafe "Şile+Kadıköy" seçiminde 129 satır var. Başlık 5 sütun, ayraç `;`. Uygulama `encode("utf-8-sig")` ile indiriyor (`app/uygulama.py` 236). Dosyalarda ad sütunu yok |
| 5h | 3 tık | EVET | Açılış ekranında başlık, indirme düğmesi ve kayıt yok, yönlendirme var. Yalnızca iş türü seçilince sonuç geliyor. "Göster" düğmesi yok (`test_acilista_*`, `test_uc_tik_*`) |
| 5i | İlk 3/10/20 = bölge aracı | EVET | `test_en_iyi_uc_bolge_birlestir_sorgusuyla_birebir`: 4 iş türü × 4 süzgeç × (3, 10, 20, tümü). Benim bağımsız okumam: katmanın ilk 3'ü (Güngören 11, Güngören 10, Küçükçekmece 12 rakip; aralıklar 1-2, 2-3, 3-6) kartlarla ve örnek raporla aynı |
| 5j | "Ne yapabilirsiniz:" | VAR | Altı hata sabitinin hepsinde var (`test_hata_sade_eslemesi_ve_ne_yapabilirsiniz`). Silivri seçilemiyor |
| 5k | Karar 57, kullanım kaydı | BOŞ, YAZILMADI | `data/uygulama/kullanim/` tam takımdan önce boştu (0 dosya), tam takım ve mutasyon denemelerimden sonra da boş. `tests/conftest.py` kök verilmeyen çağrıları geçici klasöre yönlendiriyor; oturum sonunda gerçek klasörü denetliyor |
| 6 | Gerekçe ifade tablosu yönü | DOĞRU (sadelik önerileri aşağıda) | Kart düzeyi `bolge_birlestir.en_etkili_uc` içinde "ham düzey" olarak hesaplanıyor: ters işaretli bileşende değer `1 - duzey` alınıyor. Bu yüzden rakipte "düşük" az rakip demek, yön doğru. Kafe kümelenmesi (C_plato, min(x,T)) ve ofis ve yazılım kümelenmesi (log1p) monoton artan dönüşümler; "yüksek = çok kafe ve restoran / çok ofis" doğru. Bütün bölgelerde "az market/spor salonu" yazıp 8 ya da daha çok kayıtlı rakip gösteren kart: 0. Neden-sonuç kuran ifade yok. Huff ifadesinin içeriği tam değil (aşağıda, okunabilirlik 1) |
| 7 | Yuvarlama | DOĞRU | Rakip: 2.600 market ve bütün spor salonu bölgelerinde ",5 yukarı" yuvarlama ve "yaklaşık" yazılıp yazılmaması sorunsuz (0 hata). Kapsam: Şile 0,2946 → "%29'u", Çatalca 0,120 → %12, Pendik 0,995 → %99 (1-99 arasına sıkıştırılıyor). Kesin oran ("%29,5") ve rakip ortancası Teknik ayrıntılarda duruyor |

## Kapı 6 kontrol listesi (bu adımla ilgili maddeler)
- pytest geçiyor: **evet** (1095 geçti).
- Uygulama çalışıyor; örnek sorgular `reports/uygulama-ornekleri.md`'de: **başsız olarak evet** (4 örnek; metinler test aracıyla ekrandan okunmuş). Tarayıcıda açılış denetlenmedi; bu kullanıcıya kalıyor.
- Hatalı girdide açık mesaj var, kapsanmayan ilçe seçilemiyor: **evet**.
- Üç bilgi her sonuç ekranında görünüyor ve testi var: **kısmen**. Üç bilginin yeri ve testi var, ama kapsam satırının içeriği yanlış olabiliyor (RED 1).
- Yasak ifadeler yok ve testi var: **evet**.
- Market kalite etiketi daha zayıf ve dosyadan okunuyor: **evet**.
- Sade sınırlılık notu görünüyor; karar 51 tam metni, veri sürümü ve atıflar kapalı bölümlerde; CSV ve KML'de tam metin var: **evet**. Veri sürümü karar 56'ya uygun olarak "Teknik ayrıntılar"da. Ciro yalnızca karar 56'nın "ciro bilgisi içermez" cümlesinde geçiyor; siyasi veri yok.
- Sade arayüz: varsayılan ekranda teknik terim yok ve testi var: **evet**. Ancak bir sıralama iddiası aralıksız (RED 2).
- `data/firma` uygulamaya girmiyor: **evet** (`test_uygulama_dosyalari_hesap_yapmaz_ve_egitim_yok`; bu denetimde `data/firma` açılmadı).

## RED: düzeltilecek maddeler
1. **"Seçilen yerin verisi tam." yanlış olabiliyor.** `_kapsam_sade_satirlari` (`app/sorgu.py` 734-746) yalnızca ekrandaki kartların ilçelerine bakıyor. Seçilen ilçelerden biri kısmi kapsamlı olsa bile, ilk 3 kart tam kapsamlı ilçedeyse "Seçilen yerin verisi tam." yazıyor.
   Kanıt: `reports/uygulama-ornekleri.md` Örnek 3'te (Esenyurt + Pendik) mavi kutuda "Seçilen yerin verisi tam." yazıyor. Oysa Pendik kısmi kapsamlı (kapsama 0,995, açılır listede "(verisi eksik)" etiketli). Bağımsız denemede Kafe/Restoran "Şile + Kadıköy" seçimi de "Seçilen yerin verisi tam." verdi; Şile %29 kapsanıyor.
   Düzeltme: ilçe süzgeci varsa kısmi kapsamlı seçili ilçeler de uyarıya girsin. "Tam" cümlesi yalnızca gerçekten tamsa yazılsın. Bu durumu sınayan bir test eklensin.
2. **Bütün şehirdeki sıra aralıksız yazılıyor** (CLAUDE.md kural 8: her sıralama iddiasının yanında aralığı olmalı). Varsayılan ekranda ve kısa listede "Bütün İstanbul'da 7. sırada (2.600 bölge arasında)." görünüyor, ama gerçek aralık 1-47. Diğer örnekler: 52. (36-72), 66. (32-124), Şile kafe 1.146. (1.123-1.177). Aralık yalnızca Teknik ayrıntılarda var. `reports/uygulama-ornekleri.md` Örnek 2, 3 ve 4'te de aynı aralıksız cümleler bulunuyor.
   Düzeltme: örneğin "Bütün İstanbul'da 7. sırada (2.600 bölge arasında); varsayımlar değişirse 1.-47. arasında oynar." Örnek rapor yeniden üretilsin, test eklensin. Not: bu cümle görev dosyasında böyle tarif edilmiş (3. madde, "Sıra (ilçe ya da rakip süzgeci varsa)"). Ajan tarife uymuş; görev dosyasının da düzeltilmesi gerekiyor.
3. **Sade CSV'nin kapsam notu dosyanın içeriğiyle uyuşmuyor.** `sade_csv_olustur` (`app/sorgu.py` 917-918) ekrandaki ilk N karttan üretilen `kapsam_sade` satırlarını yazıyor, ama dosyada süzgece uyan bütün bölgeler var. Sade CSV'de satır başına kapsam bilgisi de yok.
   Kanıt: Market İstanbul geneli sade CSV'sinin başında "Gösterilen bölgelerin verisi tam." yazıyor. Oysa 2.600 satırın 995'i kısmi kapsamlı ilçelerde (Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik, Şile). "Şile + Kadıköy" sade CSV'sinde "Seçilen yerin verisi tam." yazıyor, 129 satırın 99'u Şile'de.
   Düzeltme: sade CSV'de kapsam notu dışa aktarılan bütün bölgelerden üretilsin, örneğin "Bu dosyadaki şu ilçelerin verisi eksik: Şile (yaklaşık %29'u kapsanıyor), …". Ya da 5 sütun korunarak bu bilgi not satırına yazılsın. Test eklensin.

## B) Okunabilirlik ("sıradan bir insan anlar mı"); RED'e ek, zorunlu değil, öneri
Kaynak: `reports/uygulama-ornekleri.md` varsayılan ekran metinleri.
1. **"çevredeki insanların buraya gelme payı yüksek"** (Huff). "Pay" sözcüğü belirsiz. Üstelik profildeki değer pay değil, beklenen çekim, yani kişi sayısı. Cümle bir müşteri tahmini gibi de okunabilir. Öneri: yüksek için "çevredeki market başına düşen nüfus fazla", orta için "… orta düzeyde", düşük için "… az".
2. **"geceleri çok ışık var"**: doğru ve anlaşılır, ama neden önemli olduğu belli değil; kart "Öne çıkanlar" altında garip duruyor. Öneri: "uydudan bakıldığında geceleri çok ışıklı" (yorum eklemeden, kaynağı belli).
3. **Kafe "çevrede çok kafe ve restoran var"**: "Öne çıkanlar" altında okuyucu bunu rekabet, yani olumsuz bir şey sanabilir. Öneri: "kafe ve restoranların toplandığı bir yer". Ayrıca "… var ve gezi ve alışveriş yerlerine yakın" cümlesinde iki "ve" art arda geliyor. Öneri: "park, sahil ya da AVM'ye yakın" (ifade tablosundaki virgül yasağına uyar).
4. **Kalite kutuları**: Sınırlı açıklaması tek ve uzun bir cümle. Öneri: "Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. Kaba bir ön eleme olarak kullanın." Spor salonu: "en az 13'ü … olmayabilir" yerine "en az 13'ü spor salonu değil gibi görünüyor". "Bu kontrolü bir insan yapmadı" yerine "Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir" (karar 55'teki duruma uyar, okuyucunun "kim yaptı" sorusunu yanıtlar). Not: "gerçek yaya yoğunluğu" ifadesi aslında istasyon yolcu sayısıyla yapılan sınamayı anlatıyor. Bu, karar 56'da kullanıcının seçtiği dil; gerçeği hafifçe genişletiyor (bkz. Kullanıcıya bakılacaklar).
5. **Sıra cümleleri**: "Seçtiğiniz bölgeler arasında 1. (99 bölge arasında)" cümlesinde "arasında" iki kez geçiyor, ayrıca kullanıcı bölge değil ilçe seçti. Öneri: "Seçtiğiniz ilçedeki 99 bölge arasında 1." "Varsayımlar değişirse de bu sırada kalır" yerine daha doğal olan "Varsayımlar değişse de sırası değişmiyor."
6. **Rakip 0 cümlesi**: anlaşılır, ama sıfırdan büyük cümlede geçen "(10 dakika yürüme)" burada yok. Öneri: "10 dakika yürüme çevresinde kullandığımız listede kayıtlı market yok (bu, hiç market olmadığı anlamına gelmez)."
7. **Hata mesajları**: `HATA_VERI_YOK` ("Bu şehir için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir şehir seçin.") yalnızca bir iş türünün katmanı okunamadığında da çıkıyor, oysa listede tek şehir var. Öneri: "Bu seçim için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir iş türü seçin; sorun sürerse bu ekranı proje sorumlusuna gösterin." `HATA_KLASOR` içindeki komut sıradan kullanıcıya bir şey anlatmaz. Öneri: sona "ya da bu ekranı proje sorumlusuna gösterin" eklenmeli.
8. **Başlık "en uygun 3 bölge"**, hemen altındaki kırmızı "Zayıf … çok temkinli bakın" kutusuyla çelişiyor. Öneri: "İstanbul'da Market için sıralamada ilk 3 bölge".
9. **"Bölge" tanımsız**: kullanıcı "2.600 bölge"nin ne olduğunu bilmiyor. Öneri: haritanın altına tek cümle, "Her bölge haritada yaklaşık 0,7 km²'lik bir altıgendir."
10. Sade notun hemen ardından gelen "Spor salonu bu sınamaya girmedi." satırı, nottaki "yaptığımız sınamada yeterli uyum çıkmadı" cümlesiyle çelişir gibi okunuyor. Öneri: "Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir."

**Sade metin gerçeği bozuyor mu (madde 9):** Kalite açıklamaları dosyalarla tutarlı. Market'te iki çizgi de "düşük", bu yüzden "ya da … kadar bile" doğru. Spor salonunda ornek 50 − en_cok 37 = 13 ve uygun null olduğu için "en az 13" doğru. Gerekçe ile rakip satırı tutarlı (Örnek 3'te "az market" yazan kartta "kayıtlı rakip yok"). Gerçeği bozan iki yer var: RED 1 (kapsam "tam") ve RED 2 (aralıksız şehir sırası).

## Başsız testlerin kapsamı (ajan beyanı, doğrulandı)
Ajanın "Kapsar / Kapsamaz" listesi gerçekle uyumlu. Testler metni, öğe türünü (hata, uyarı, başarı, bilgi kutusu) ve indirme verisini sınıyor. Görsel ton, harita karoları, `st_folium` çizimi, tarayıcıya özgü davranış ve Excel'de açılış sınanmıyor. Sade CSV'nin BOM testi yalnızca Python kodlayıcısını sınıyor; uygulamanın `utf-8-sig` kullandığını kod okuyarak doğruladım.

## Geçici dosyalarım (git dışı, proje içinde)
`gecici/degerlendirme-sade-arayuz/`: `pytest_tam.txt`, `kontrol.py` ve `kontrol_cikti.txt` (bağımsız sayılar), `test_mutasyon.py` ve `test_mutasyon2.py` ile `mutasyon_cikti.txt` (9 deneme; hepsi beklenen yerde kırıldı ya da geçti), `sha_simdi.txt`, `m7_kok/models/` (M7 için sonuç dosyasının değiştirilmiş kopyası), `__pycache__/`. Proje dışına yazılmadı.

## Kullanıcıya bakılacaklar
1. Tarayıcıda Market için "Esenyurt + Pendik" seçin. Mavi kutuda "Seçilen yerin verisi tam." yazıyor mu, buna bakın (Pendik "verisi eksik" etiketli). Ayrıca kartlardaki "Bütün İstanbul'da N. sırada" cümlesinde oynama aralığı olmadığını gözle görün.
2. "Gerçek yaya yoğunluğuyla yaptığımız sınama" ifadesi (karar 56) aslında istasyon yolcu sayısıyla yapılan sınamayı anlatıyor. Bu sadeleştirmeyi kabul edip etmediğinize karar verin.
3. Veri kaynağı atıfları (WorldPop CC BY, Overture, İBB) artık yalnızca kapalı "Ayrıntılar ve sınırlılıklar" bölümünde. Lisans açısından bunun yeterli olup olmadığına karar verin.

---

## Tur 2 (2026-12-22): Karar KABUL

Denetlenen: `tasks/faz6-sade-arayuz.md`'nin "Düzeltme turu 1" ve "Kullanıcı eki (karar 58)" bölümleri, `tasks/kararlar-faz5.md`'deki karar 58 ve `reports/model-faz6-sade-arayuz.md`'nin "Düzeltme turu 1 ve karar 58" bölümü. Çalışma ağacında yalnızca 6.2d değişiklikleri ve karar dosyaları var (6.3 işi ac5c13d ile commit edilmiş). Tur 1 bölümü yukarıda tarihsel kayıt olarak duruyor.

### 1. Tur 1'deki RED maddeleri
| Madde | Durum | Kanıt |
|---|---|---|
| RED 1: kapsam satırı | KAPANDI | Satırı artık `kismi_ilceler` üretiyor; hem seçili ilçelere hem gösterilen bölgelerin ilçelerine bakıyor. Esenyurt + Pendik için örnek raporda turuncu kutuda "Pendik ilçesinin verisi eksik: yaklaşık %99'u kapsanıyor." yazıyor. Şile + Kadıköy için de ekran testi yalnızca Şile uyarısını buluyor, "verisi tam" demiyor. Adalar gerçekten tam olduğu için "Seçilen yerin verisi tam." yazılıyor. Testler: `test_kapsam_satiri_secilen_kismi_ilceyi_uyarir_ve_tam_demez` (ekran), `test_gercek_kapsam_satiri_secilen_kismi_ilceyi_yazar`, `test_kapsam_secili_kismi_ilce_*`. **Mutasyon:** seçili ilçeleri yok sayan eski davranışı geri koydum; ekran testi de gerçek veri testi de kırıldı. |
| RED 2: şehir sırası aralıksız | KAPANDI | Kartta ve kısa listede artık şöyle yazıyor: "Bütün İstanbul'da 7. sırada (2.600 bölge arasında); varsayımlar değişirse 1.-47. arasında oynar." Örnek rapordaki 9 cümlenin hepsi aralıklı. KML yer imlerinde aralıklı cümleler var; ayrıntılı CSV'de `sehir_sira_alt` ve `sehir_sira_ust` dolu. Sade CSV'de şehir sırası iddiası hiç yok; yalnızca süzgeç içi sıra ve aralığı var. Ayrıca `ucmadde_denetle` aralıksız şehir sırası gelirse sonucu göstermiyor (`EksikMaddeHatasi("şehir sırası aralığıyla yazılmalı")`). **Mutasyon:** aralığı kesip attım. Ekran testi kırıldı (sonuç gösterilmediği için 0 ≠ 3). Gerçek veri testi `EksikMaddeHatasi` ile hata verdi; kodun kendi koruması devreye girdi, test yine kırmızı. |
| RED 3: sade CSV kapsam notu | KAPANDI | Notu artık `dosya_kapsam_notu` üretiyor; `tum_kartlar` ve seçili ilçelerden hesaplıyor. Market İstanbul geneli dosyasında 6 kısmi ilçe yüzdeleriyle yazılıyor (Şile %29 dahil); ekrandaki ilk 3 bölge ise doğru biçimde "tam". Test, beklenen listeyi katman üst verisinden bağımsız olarak kuruyor (`test_gercek_sade_csv_kapsam_notu_dosyadaki_butun_bolgelerden`, 5 durum). **Mutasyon:** notu yalnızca ilk karttan üretecek biçimde bozdum; test kırıldı. |

### 2. Karar 58
- **Kaynak satırı:** `KAYNAK_SATIRI`, sade notun altında `st.caption` olarak, genişleticinin dışında duruyor. Satırda Overture Maps Foundation, WorldPop (CC BY 4.0), NOAA/EOG VIIRS, İBB Açık Veri ve "© OpenStreetMap contributors" var. Test `ATTRIBUTION.md`'deki dört veri kaynağı bölümünü (Nüfus, Mekânlar, Gece ışığı, Raylı sistem) okuyor ve satırda arıyor; satırın sade nottan sonra geldiğini, jargon ve yasak ifade içermediğini de sınıyor. **Mutasyon:** WorldPop'u satırdan çıkardım; test kırıldı. Bir not: satır kodda sabit metin; `ATTRIBUTION.md` ile uyumu testle sağlanıyor. Dosyaya yeni bir kaynak bölümü eklenirse `len(adlar) == 4` kırılır ve güncelleme zorunlu hale gelir. Bunu yeterli buluyorum.
- **Sade notun ikinci cümlesi:** Kodda "Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin." yazıyor. Test bu metni karar dosyasından kuruyor: karar 56'nın görünen metnine karar 58'in tırnak içindeki cümlesini yerleştiriyor. Harfiyen aynı.
- **"gerçek yaya yoğunluğu":** Ekranın genişletici dışı metninde, 5 iş türünün sade CSV'sinde ve örnek raporun varsayılan ekran bölümlerinde yok (`test_gorunen_metinlerde_gercek_yaya_yogunlugu_gecmez`). **Mutasyon:** eski cümleyi geri koydum; test kırıldı. `app/*.py` ve örnek rapor üzerinde benim grep'im de yalnızca `KIRA_BUTCE_NOTU`'yu buldu (aşağıda 5. madde). Tek başına "tren" sözcüğü hiçbir yerde yok.
- **Karar 51 tam metni:** "Ayrıntılar ve sınırlılıklar"da aynen duruyor (aynı test ve `test_sade_not_*`).
- **Veriyle uyum (bağımsız):** `models/geriye_test_birimler_istanbul.csv` 257 birim içeriyor; `cikarma_nedeni` boş olan 244 birim sınamaya giriyor. Hatlar: M1-M9, T1, T4, T5, F1, F4, TF1, TF2, IETT Tünel, "TCDD - Gayrettepe-İstanbul Yeni Havalimanı" (9), "TCDD Sirkeci-Kazlıçeşme" (8) ve "TCDD Taşımacılık A.Ş." (37). Son grubun istasyonları Halkalı, Ataköy, Yenikapı, Sirkeci, Üsküdar, Ayrılık Çeşmesi, Söğütlüçeşme, Pendik, Tuzla gibi Marmaray (Halkalı-Gebze) istasyonları. `reports/degerlendirme-faz5-ibb-indir.md` 52. satır da "TCDD ... (Marmaray/banliyö)" diyor. "Metro, tramvay, Marmaray ve diğer hatlar" ifadesi veriye uyuyor.

### 3. Okunabilirlik değişiklikleri
Hepsi uygulanmış (örnek rapor ve `test_okunabilirlik_*` testleri).
- **Huff, "çevredeki market başına düşen nüfus fazla":** Ajan raporunda "rakip başına" geçiyor. Kodda bu `{rakip}` yer tutucusu; Huff bileşeni yalnızca market profilinde olduğu için ekranda "market başına" çıkıyor. Yön doğru: Huff beklenen çekimi, yakında çok nüfus ve az rakip mağaza olduğunda yüksek çıkar. Bu tam bir oran değil, yaklaşık bir anlatım. Ama sıradan okuyucu için doğru yönde, anlaşılır ve tahmin gibi okunmuyor.
- **"uydudan bakıldığında geceleri çok ışıklı":** Doğru ve kaynağı belli; yorum eklemiyor.
- **Kalite ve sıra cümleleri:**
  - Zayıf: "raylı sistem yolcu sayılarıyla yapılan sınamada … kadar bile iyi sonuç vermedi."
  - Sınırlı: "Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı."
  - Spor salonu: "en az 13'ü spor salonu değil gibi görünüyor. Bu kontrolü bir insan değil, yapay zekâ yaptı". Karar 55 ile tutarlı.
  - Sıra: "Seçtiğiniz ilçedeki 99 bölge arasında 1." ve "Varsayımlar değişse de sırası değişmiyor."
  - Hepsi doğru ve kısa. Yeni bir jargon girmedi (jargon testi geçti, Tur 1'in M1 mutasyonu hâlâ yakalanıyor).
- **Küçük, bağlayıcı olmayan öneriler:**
  - (a) Gerekçe artık yalnızca virgülle birleşiyor. "park, sahil ya da AVM'ye yakın" kendi içinde virgül taşıdığı için listede maddelerin sınırı belirsizleşiyor (Örnek 2, kart 3). Maddeler noktalı virgülle ayrılabilir, ya da ifade "parka, sahile ya da AVM'ye yakın" yerine "park, sahil ve AVM gibi yerlere yakın" gibi tek parçaya çevrilebilir.
  - (b) Seçilen ama gösterilmeyen ilçe uyarısındaki "Buradaki sıralama eksik veriye dayanır." cümlesi, Pendik örneğinde gösterilen Esenyurt kartlarını da kapsıyor gibi okunabilir. "Bu ilçedeki sıralama…" daha açık.
  - (c) Gerekçede ifade biçimleri karışık: "… var" ile "… olduğu bir yer" yan yana geliyor. Anlamı bozmuyor.

### 4. Kontroller
| Kontrol | Sonuç |
|---|---|
| Tam pytest | **1124 passed, 1 warning, 412 sn**, çıkış 0 (`gecici/degerlendirme-sade-arayuz/pytest_tam_tur2.txt`). Uyarı Tur 1'dekiyle aynı (spor salonu eksik kategori). Sakarya kaynaklı hata yok. |
| Ad taraması | TEMİZ (bulgu yok) |
| İki kayıt doğrulaması | `ileriye_kayit` TAMAM (14 dosya); `market_tek` TAMAM (3 dosya) |
| `data/uygulama/istanbul` SHA-256 | 15/15, ajanın başlangıç listesiyle aynı (`sha_tur2.txt`) |
| `tools/bolge_birlestir.py` | `git diff HEAD` boş; `tools/` altında değişiklik yok |
| `data/uygulama/kullanim/` | Tam takımdan önce 0 dosya, sonra 0 dosya; mutasyon denemelerinden sonra da 0 |
| Yasak ifadeler | Testler geçti; benim grep'im `app/*.py` ve örnek raporda bulgu vermedi |
| Jargon testi | Geçti. Tur 1 mutasyonu M1 (kalite açıklamasına "Spearman") ve M6 (Zayıf'ı turuncu çizmek) yeniden denendi; ikisi de hâlâ yakalanıyor. |
| Mutasyonlar | 8 deneme (`gecici/degerlendirme-sade-arayuz/test_mutasyon_tur2.py`, çıktı `mutasyon_tur2_cikti.txt`). 7'si beklenen `AssertionError` ile kırıldı. Şehir sırası denemesinde gerçek veri testi `EksikMaddeHatasi` ile kırıldı. Bu da testin kırılabildiğini gösteriyor; üstelik kodda ek bir koruma olduğunu da. |

### 5. Kira-bütçe notundaki "gerçek yaya sayısı" ifadesi
**Sorun saymıyorum.** `KIRA_BUTCE_NOTU`: "Göreli endekstir; gerçek yaya sayısı ya da satış tahmini değildir." Bu cümle sınamanın ne ile yapıldığını söylemiyor; çıktının ne olmadığını söyleyen bir sınırlılık cümlesi ve doğru. Karar 58'in yasağı sınamayı "gerçek yaya yoğunluğu" diye anlatan görünen metinler içindi. Bu not yalnızca kapalı "Ayrıntılar ve sınırlılıklar"da ve CSV/KML notlarında duruyor; test kapsamı da genişletici dışı metin, yani doğru yere bakıyor.

### Karar
**KABUL.** Tur 1'deki üç RED maddesi kapandı ve her biri kırılabilir testle korunuyor. Karar 58 veriye uygun biçimde uygulanmış ve testli. Tam takım, ad taraması, kayıt doğrulamaları, SHA ve kullanım kaydı kontrolleri temiz. Okunabilirlik önerileri (a)-(c) bağlayıcı değil.

### Kullanıcıya bakılacaklar (Tur 2)
1. Tarayıcıda Market için Esenyurt + Pendik seçin. Turuncu "Pendik ilçesinin verisi eksik" kutusunun ve kartlardaki "Bütün İstanbul'da … oynar" satırının okunaklı olup olmadığına bakın.
2. Sade notun altındaki tek satırlık "Veri kaynakları: …" satırının görünür ve yeterli olup olmadığına bakın (karar 58).
3. Kafe/Restoran Şile 3. kartındaki "…, park, sahil ya da AVM'ye yakın." gerekçesinin karışık okunup okunmadığına bakın (öneri a).

### Tur 2 geçici dosyalarım (git dışı)
`gecici/degerlendirme-sade-arayuz/`: `pytest_tam_tur2.txt`, `test_mutasyon_tur2.py`, `mutasyon_tur2_cikti.txt`, `sha_tur2.txt`, `tur2_bolum.md` (bu bölümün taslağı). Proje dışına yazılmadı.
