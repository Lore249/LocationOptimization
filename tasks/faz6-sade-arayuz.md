# Faz 6.2d — Sade arayüz

Tarih: 2026-12-22. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: karar 56 (`tasks/kararlar-faz5.md`), kullanıcının 2026-12-22 ilkeleri (aşağıda a-h), önceki görev `tasks/faz6-uygulama.md` ve `tasks/faz6-gorevler.md` 6.2 (karar 56'nın değiştirmediği kurallar aynen sürer), Kapı 6 maddeleri `tasks/kapi-kontrol-listesi.md`.
Uygulama açıklanabilir bir ön eleme ve sıralama aracıdır (karar 52). Bu adım **hesap, veri ve kalite kuralı değiştirmez**; yalnızca ekranın dilini, düzenini ve dışa aktarımı değiştirir.

## Amaç
Teknik bilgisi olmayan sıradan bir kişi uygulamayı açıp üç soruyu yanıtlayarak en iyi üç bölgeyi görsün ve ne gördüğünü anlasın. Teknik içerik silinmez, kapalı bölümlere taşınır.

## Mevcut ekranda sade okuyucuyu karıştıran ilk üç sorun (yönetici incelemesi; kullanıcı liste vermedi)
1. **Sonuçtan önce bir sayfa teknik yazı var.** "Terimler" açık geliyor (H3, Spearman, tohum, SHA-256); kalite kutusunda Spearman değeri ve yüzde 95 aralığı, "temel çizgi", "yalnızca endeks" yazıyor. Kullanıcı haritaya ve kartlara ulaşmadan önce anlamadığı metni okumak zorunda kalıyor.
2. **Kartta çok fazla sayı var ve hangisinin önemli olduğu belli değil.** Bir kartta "Sıra 1 (99 bölge içinde; ağırlıklar değişince 1-3)", "Şehir genelinde sıra 1.146 (…)", "Bölge endeksi 63,2 (0-100, göreli)", "4 aday hücre", kapsama oranı ve ortanca rakip sayısı birlikte duruyor. Aynı ilçe iki kartta çıkınca (ör. Güngören, Güngören) kartlar birbirinden ayırt edilemiyor.
3. **Rakip seçeneği ters okunuyor ve gerekçe mekanik.** "Rakip toleransı: Yüksek (süzgeç yok) / Orta / Düşük" seçeneklerinde "Düşük", "az rakip istiyorum" anlamına geliyor; sıradan okuyucu tersini anlıyor. "Neden önerildi" satırları "…: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır." biçiminde, her satırda aynı kalıp ve teknik sözcük ("skor", "kümelenme") kullanıyor.

## Kullanıcının ilkeleri (2026-12-22, özet; bağlayıcı)
a) Varsayılan ekran basit olsun: üç soru (Ne açmak istiyorsunuz? / Nerede? / Çevrede ne kadar rakip olabilir?), düz Türkçe, kısa cümleler, jargon yok. İş türü adları: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu.
b) Sonuçta yalnızca en iyi 3 bölge gösterilsin, her biri bir kartta: bölge adı (ilçesiyle), tek cümlelik gerekçe, sıra ve oynama aralığı düz dille ("Genel sıralamada 2. Varsayımlar değişirse 1.-9. arasında oynar."), rakip sayısı ("Çevrede veri kaynağında kayıtlı N market var"; 0 ise "kayıtlı rakip yok"). Harita varsayılan olarak yalnızca bu 3 bölgeyi numaralı göstersin; "Diğer sıralanan bölgeleri de göster" ayrı bir seçenek olsun. "Daha fazla bölge göster" ile 10 ve 20'ye çıkılabilsin.
c) Kapı 6'nın üç maddesi her sonuç ekranında GÖRÜNÜR kalsın, düz dille ve kısa: sıra aralığı; kapsam uyarısı ("Bu ilçenin verisi eksik: yaklaşık %X'i kapsanıyor"); iş türü kalite etiketi. Etiket değeri (Zayıf/Sınırlı/Orta/Henüz sınanmadı) sonuç dosyasından okunur, yanında tek cümlelik düz açıklama olur; Zayıf görsel olarak ayrı kalır.
d) Sınırlılık notu: karar 56 (görünen sade metin, tam metin kapalı "Ayrıntılar ve sınırlılıklar"da aynen; CSV ve KML'de tam metin).
e) Teknik içerik (endeks, Spearman ve aralıkları, bootstrap, H3, aday hücre, temel çizgi, ağırlık, özgü/ortak bileşen, istasyon sayıları, veri sürümü) varsayılan ekranda yer almasın; yalnızca kapalı "Teknik ayrıntılar" bölümünde bulunsun.
f) İndirme isteğe bağlı olsun ve iki seçenek sunsun: "Özet (sade CSV)" ve "Ayrıntılı CSV" + KML (ayrıntı aşağıda).
g) Hatalı girdi ve eksik veri mesajları düz dille yazılsın ve "Ne yapabilirsiniz:" kısmı içersin. Kenar çubuğunda kullanım kaydının yalnızca bu bilgisayarda tutulduğu tek cümleyle yazılsın.
h) Başarı ölçütü: aşağıda.

## Ekran düzeni (yönetici kararları, karar 33 A)
1. **Üç soru ana alanın en üstünde** (kenar çubuğunda değil), tek tıkla seçilebilen düğmelerle (radio ya da pills):
   - **"Ne açmak istiyorsunuz?"** Başlangıçta seçili değil. Seçim yapılmadıkça sonuç gösterilmez; yerine kısa bir yönlendirme gösterilir ("Başlamak için yukarıdan ne açmak istediğinizi seçin."). İş türü listesi yine mevcut katmanlardan kurulur (kod değişmeden yeni iş türü eklenebilir); görünen adlar a) maddesindeki gibidir (ticari ofis → "Ofis").
   - **"Nerede?"** Şehir seçimi (bugün yalnızca İstanbul; tek şehir varsa seçili gelir). Altında isteğe bağlı ilçe seçimi: "İsterseniz ilçe seçin (seçmezseniz bütün İstanbul)". Kısmi kapsamlı ilçe listede "(verisi eksik)" ekiyle görünür. Hiç kapsanmayan ilçe seçilemez; altında tek cümle: "Verisi olmadığı için seçilemeyen ilçe: Silivri."
   - **"Çevrede ne kadar rakip olabilir?"** Seçenekler: "Fark etmez" (varsayılan; süzgeç yok), "Orta düzeyde olabilir", "Az olsun". Eşleme: yüksek, orta, düşük tolerans. Rakip bileşeni olmayan iş türünde soru gösterilmez; yerine tek cümle: "Bu iş türünde rakip sayısı hesaba katılmıyor."
   - Sonuç her seçimde kendiliğinden yenilenir; ayrı bir "Göster" düğmesi yoktur.
2. **Sonuç ekranı sırası:** başlık ("İstanbul'da Market için en uygun 3 bölge") → kalite etiketi kutusu → kapsam satırı → harita → 3 kart → "Daha fazla bölge göster" (3 / 10 / 20; 4. bölgeden sonrası kart değil, aynı sade alanlarla kısa liste) → sade sınırlılık notu → indirme → kapalı "Ayrıntılar ve sınırlılıklar" → kapalı "Teknik ayrıntılar".
3. **Kart** (her kartta bu sıra; başka sayı yok):
   - Başlık: "1. Güngören". Bölge birden çok ilçeye uzanıyorsa "1. Güngören (Bağcılar sınırında)". Altında: "Haritada 1 numaralı alan." Mahalle sınırı verisi yoktur (OSM kullanılmaz), bu yüzden bölge adı ilçe ve numaradır.
   - Gerekçe, tek cümle: "Öne çıkanlar: çevresinde nüfus yoğun, toplu taşımaya yakın, çevrede az market var." Kartın üç etkeninden (`etkenler`: bileşen, düzey, işaret) üretilir. Her bileşen ve her düzey (düşük, orta, yüksek) için sade bir ifade tablosu `app/sorgu.py` içinde tek sözlükte tutulur. İfade yalnızca düzeyi anlatır, neden-sonuç kurmaz. Bütün profillerdeki (`models/profiller_v2/*.json` ve uygulamada kullanılan diğer profiller) her bileşen için üç düzeyin de ifadesi bulunduğu testle sınanır. "Skor", "endeks", "kümelenme" gibi sözcükler kullanılmaz; örneğin kafe için "çevrede çok kafe ve restoran var" yazılır.
   - Sıra (süzgeç yoksa): "Genel sıralamada 2. Varsayımlar değişirse 1.-9. arasında oynar."
   - Sıra (ilçe ya da rakip süzgeci varsa): "Seçtiğiniz bölgeler arasında 1. (99 bölge arasında). Varsayımlar değişirse 1.-3. arasında oynar." ve altında "Bütün İstanbul'da 1.146. sırada (2.600 bölge arasında); varsayımlar değişirse 1.123.-1.177. arasında oynar." (Düzeltme 2026-12-22: şehir sırası da aralığıyla yazılır, CLAUDE.md kural 8; ilk tarifte aralık eksikti.) Sayılar mevcut alanlardan gelir (`sira`, `sira_alt`, `sira_ust`, `kume_bolge_sayisi`, `sehir_sira`, `sehir_bolge_sayisi`); Türkçe binlik ayracı kullanılır.
   - Rakip (rakip bileşeni varsa): "Çevrede (10 dakika yürüme) veri kaynağında kayıtlı yaklaşık N market var." N, mevcut değerin (aday hücrelerin ortancası) en yakın tam sayıya yuvarlanmış halidir (,5 yukarı). Değer zaten tam sayıysa "yaklaşık" yazılmaz. Tam değer "Teknik ayrıntılar"da kalır. Değer 0 ise "Çevrede veri kaynağında kayıtlı rakip yok (bu, hiç market olmadığı anlamına gelmez)." Market yerine iş türünün rakip adı kullanılır (`RAKIP_AD`). Rakip bileşeni yoksa satır "Rakip sayısı bu iş türünde hesaba katılmıyor." olur.
   - Kapsam (yalnızca kısmi kapsamlı ilçede, kartın içinde uyarı kutusu olarak): "Bu ilçenin verisi eksik: yaklaşık %30'u kapsanıyor. Buradaki sıralama eksik veriye dayanır." Oran mevcut kapsama oranının tam sayıya yuvarlanmış halidir; kesin değer "Teknik ayrıntılar"dadır.
4. **Kalite etiketi kutusu** (her sonuç ekranında; düzey dosyadan okunur, `kalite_etiketi` mantığı değişmez). Başlık: "Sonuçların sağlamlığı: Zayıf". Zayıf kırmızı, Sınırlı turuncu, Orta yeşil, Henüz sınanmadı gri kalır. Düz açıklama, düzeye ve nedene göre şablondan üretilir:
   - Zayıf (temel çizgiden düşük): "Bu iş türünün sıralaması, gerçek yaya yoğunluğuyla yapılan sınamada {yalnızca nüfusa bakmak} kadar bile iyi sonuç vermedi. Sonuçlara çok temkinli bakın." Süslü parantezin içi dosyadaki çizgi adlarından gelir: nüfus → "yalnızca nüfusa bakmak", toplam POI → "yalnızca iş yeri sayısına bakmak", ikisi birden → "… ya da …".
   - Zayıf (veri tanımı kontrolü geçmedi): "Veri kaynağındaki {spor salonu} kayıtlarından kontrol edilen {50} kaydın en az {13}'ü gerçekte {spor salonu} olmayabilir. Sonuçlara çok temkinli bakın." Sayılar kalite kontrolü dosyasından gelir (en az = ornek − en_cok; tam sayı biliniyorsa "en az" yazılmaz). Dosyada etiket kaynağı varsa ikinci cümle eklenir: "Bu kontrolü bir insan yapmadı; ileride değişebilir."
   - Sınırlı: "Bu iş türünün sıralaması, gerçek yaya yoğunluğuyla yapılan sınamada {yalnızca nüfusa bakmaktan} belirgin biçimde daha iyi çıkmadı. Kaba bir ön eleme olarak kullanın."
   - Orta: "Bu iş türünün sıralaması sınamada basit yöntemlerden daha iyi çıktı, ama kesin değildir."
   - Henüz sınanmadı: "Bu iş türü gerçek yaya yoğunluğuyla henüz sınanmadı; sonuçlar yalnızca kaba bir ön elemedir."
   - Teknik metin (bugünkü `metin` ve `ek_satirlar`: Spearman, aralık, temel çizgi, merkezilik bilgisi, yerleşim modeli, vekil etiketi tam cümlesi, makullük notu) "Teknik ayrıntılar"a taşınır, aynen.
5. **Kapsam satırı** (her sonuç ekranında, kartlardan önce): kısmi kapsamlı ilçe varsa uyarı ("Bu ilçenin verisi eksik: …"); yoksa tek satır bilgi: "Seçilen yerin verisi tam." (ilçe süzgeci yoksa "Gösterilen bölgelerin verisi tam."). Kapı 6 maddesi olarak hep bulunur.
6. **Sade sınırlılık notu** (karar 56, aynen, her sonuçta görünür): "Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Gerçek yaya yoğunluğuyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez."
   - Ek satır, nüfus yakınlığı dosyadan okunduğunda ve değer `YAKIN_ESIK` değerine eşit ya da büyük olduğunda: "Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın." (karar 56; bugün yalnızca spor salonu). Spearman değeri "Teknik ayrıntılar"da kalır.
   - Yaya akışı sınamasına girmemiş iş türünde ikinci ek satır (yönetici kararı; tam metindeki "bu teste girmedi" ekinin sade karşılığı): "Spor salonu bu sınamaya girmedi." Bu satır, görünen metindeki "yaptığımız sınama" ifadesinin bu iş türünü kapsadığı izlenimini önler.
7. **"Ayrıntılar ve sınırlılıklar"** (kapalı genişletici): karar 51 tam metni aynen, "bu teste girmedi" eki, karar 39 notu, kira-bütçe notu, sıra aralığı notu (`ARALIK_NOTU`), market rakip notu (karar 50, BİM), atıflar.
8. **"Teknik ayrıntılar"** (kapalı genişletici): terimler, kalite etiketinin teknik metni ve ek satırları, ağırlıklar ve yönleri ("varsayılan ağırlıklar" etiketiyle), her kartın bölge endeksi (skor notuyla), aday hücre sayısı, kesin kapsama oranları, rakip ortancası, eski "neden önerildi" etken satırları, nüfus yakınlığı notu (Spearman), veri sürümü. Bugünkü metinler korunur (yeni teknik metin yazılmaz).
9. **Harita:** varsayılan olarak yalnızca gösterilen bölgeler (3, 10 ya da 20), numaralı. "Diğer sıralanan bölgeleri de göster" onay kutusu (varsayılan kapalı) süzgece uyan bütün sıralanan bölgeleri numarasız, soluk gösterir. Altında "© OpenStreetMap contributors" görünür kalır (karar 9).
10. **İndirme** (sade notun altında, isteğe bağlı): üç düğme.
    - "Özet (sade CSV)": sütunlar sıra, ilçe, gerekçe (tek cümle), rakip (sade metin), sıra aralığı ("1-9"). Türkçe Excel'de doğru açılması için ayraç `;`, kodlama UTF-8 BOM'ludur. Notlar dosyanın başında tek hücreli satırlardır: sade not, karar 51 tam metni, kalite etiketi (düzey ve düz açıklama), sıra aralığı notu.
    - "Ayrıntılı CSV": bugünkü sütunlar ve bugünkü bütün notlar (biçim değişmez), ayrıca gerekçe sütunu.
    - "KML": bugünkü içerik (gerekçe ve sade sıra metni eklenebilir).
    - Üçü de ilçe ve rakip süzgecine uyan **bütün sıralanan bölgeleri** içerir (yalnızca ilk 3'ü değil). İşletme adı yoktur.
11. **Hata ve boş sonuç mesajları**, hepsi düz dille ve "Ne yapabilirsiniz:" kısmıyla:
    - Boş sonuç: "Bu seçimlere uyan bölge bulunamadı. Ne yapabilirsiniz: rakip sorusunda 'Fark etmez'i seçin ya da başka bir ilçe ekleyin."
    - Katman ya da şehir verisi yok: "Bu şehir için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir şehir seçin."
    - Kalite, eksik madde ya da dosya hatası: "Sonuç şu anda gösterilemiyor, çünkü gerekli bir açıklama dosyası okunamadı. Ne yapabilirsiniz: uygulamayı kapatıp yeniden açın; sorun sürerse bu ekranı proje sorumlusuna gösterin." Teknik hata metni "Teknik ayrıntılar" içinde. Kural aynen sürer: biri eksikse sonuç gösterilmez.
    - Yanlış klasörden başlatma: "Uygulama doğru klasörden başlatılmadı; bu yüzden sonuç gösterilmiyor. Ne yapabilirsiniz: uygulamayı kapatın ve proje klasöründe şu komutla yeniden açın: …" Sonuç gösterilmez.
12. **Kenar çubuğu:** yalnızca kullanım kaydı. Tek cümle: "Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz." Altında aç-kapa düğmesi ("Aramaları kaydet"; varsayılan açık, davranış değişmez).
13. **Değişmeyenler:** `tools/bolge_birlestir.py`'nin mevcut davranışı ve sonucu (yalnızca geriye uyumlu ekleme yapılabilir; eski çağrılarda çıktı birebir aynı kalır). Hazır katmanlar (`data/uygulama/istanbul/`, SHA-256 öncesi ve sonrası aynı), kalite düzeyi kuralı, `YAKIN_ESIK`, yasak ifade kökleri, kullanım kaydının içeriği ve yeri, yerel çalışma denetimi.

## Düzeltme turu 1 (değerlendirici RED, 2026-12-22; `reports/degerlendirme-faz6-sade-arayuz.md`)
Zorunlu:
1. **Kapsam satırı seçime bakar.** Kısmi kapsamlı bir ilçe seçiliyse (ilçe süzgecinde) ya da gösterilen bölgelerden biri kısmi kapsamlı bir ilçedeyse uyarı verilir. "Verisi tam" cümlesi yalnızca gerçekten tamsa yazılır. Test eklenir (Esenyurt + Pendik, Şile + Kadıköy).
2. **Şehir sırası her yerde aralığıyla yazılır:** kartta, kısa listede, CSV'lerde ve örnek raporda. Test eklenir.
3. **Sade CSV'nin kapsam notu dosyadaki bütün bölgelerden üretilir.** Kısmi kapsamlı ilçeler oranlarıyla yazılır. Test eklenir.

Okunabilirlik (yönetici kararı; değerlendiricinin önerilerinden):
- Huff çekim: "çevredeki market başına düşen nüfus fazla / orta düzeyde / az"; market yerine iş türünün rakip adı kullanılır.
- Gece ışığı: "uydudan bakıldığında geceleri çok ışıklı" (düzeye göre).
- Kümelenme: "kafe ve restoranların toplandığı bir yer". Çekim noktaları: "park, sahil ya da AVM'ye yakın". Bir cümlede iki "ve" art arda gelmez.
- Sınırlı açıklaması: "Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. Kaba bir ön eleme olarak kullanın." Hangi çizgiler olduğu yine dosyadan gelir.
- Spor salonu Zayıf: "… en az 13'ü spor salonu değil gibi görünüyor." Etiket kaynağı varsa: "Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir."
- Sıra cümleleri: "Seçtiğiniz ilçelerdeki 99 bölge arasında 1." (tek ilçede "ilçedeki"). Aralık tek değerse "Varsayımlar değişse de sırası değişmiyor."
- Rakip 0 cümlesine de "(10 dakika yürüme)" eklenir. "Veri kaynağında kayıtlı" ifadesi kalır (kullanıcının metni).
- Veri yok hatası: "Bu seçim için veriler henüz hazır değil. Ne yapabilirsiniz: başka bir iş türü seçin; sorun sürerse bu ekranı proje sorumlusuna gösterin." Klasör hatasının sonuna şu eklenir: "ya da bu ekranı proje sorumlusuna gösterin".
- Başlık: "İstanbul'da Market için sıralamada ilk 3 bölge" (10 ya da 20 seçilince sayı ona göre).
- Haritanın altına tek cümle: "Her bölge haritada yaklaşık 0,7 km²'lik bir altıgendir." Değer mevcut terim metninden alınır.
- Spor salonu ek satırı: "Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir." İş türü adı koddan gelir.

## Kullanıcı eki (karar 58, 2026-12-22; düzeltme turu 1 ile birlikte uygulanır)
- **Görünür kaynak satırı:** sade sınırlılık notunun altında tek satır olur, örneğin: "Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri (raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda." İçerik `ATTRIBUTION.md`'den alınır. Test şunları sınar: `ATTRIBUTION.md`'deki her veri kaynağı bölümünün (Nüfus, Mekânlar, Gece ışığı, Raylı sistem) adı satırda geçer; OSM atfı satırda bulunur; satır genişletici dışındadır; jargon testi geçer.
- **Sınama ifadesi:** karar 56 sade notundaki ikinci cümle şöyle olur: "Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin." Kalite kutusu şablonlarındaki "gerçek yaya yoğunluğuyla yapılan sınamada" ifadesi de "raylı sistem yolcu sayılarıyla yapılan sınamada" olur. Test, sade not metnini karar 58 ile karşılaştırır. Ayrıca görünen hiçbir metinde (ekran, sade CSV ve örnek rapordaki varsayılan ekran) "gerçek yaya yoğunluğu" ifadesinin geçmediğini sınar. Karar 51 tam metni ayrıntıda aynen kalır.

## Testler (güncellenir ya da eklenir; hepsi başsız)
- **Varsayılan ekranda jargon yok:** AppTest ile, genişleticilerin (`expander`) dışında kalan bütün metinler (ana alan ve kenar çubuğu) toplanır. Beş iş türü için, ilçesiz ve süzgeçli (Şile, kısmi kapsam; Esenyurt+Pendik, "Az olsun") durumlarda, ayrıca boş sonuç ve hata ekranlarında bu metinlerde şu kökler (Türkçe küçük harfe çevrilerek) bulunmaz: `endeks`, `spearman`, `bootstrap`, `h3`, `hücre`, `temel çizgi`, `ağırlık`, `özgü`, `bileşen`, `istasyon`, `veri sürümü`, `huff`, `tohum`, `sha-256`, `ortanca`, `yüzdelik`, `katsayı`, `çözünürlük`, `poi`, `skor`, `kalibre`, `kümelen`. Başlatma komutunun dosya yolu bu testin dışında tutulabilir; bu istisna raporda yazılır.
- **Üç madde her sonuç ekranında görünür** (genişletici dışında): sıra aralığı cümlesi ("Varsayımlar değişirse"), kapsam satırı ya da uyarısı, kalite kutusu ve düzey adı. `ucmadde_denetle` yeni metinlere göre güncellenir; biri eksikse sonuç gösterilmez.
- **Kalite etiketi:** bugünkü dosyalarla Market Zayıf, Spor salonu Zayıf, diğer üçü Sınırlı. Uydurma dosyalarla dört düzeyin, iki Zayıf nedeninin ve hata durumunun düz açıklaması doğru seçilir. Zayıf kutusu Sınırlı'dan farklı türde çizilir.
- **Sade sınırlılık notu** karar 56 metniyle aynen eşleşir (test metni `tasks/kararlar-faz5.md`'den okur). Karar 51 tam metni "Ayrıntılar ve sınırlılıklar"da, CSV'lerde ve KML'de aynen bulunur. Spor salonunda iki ek satır var, diğerlerinde yok.
- **3 tık:** AppTest'te yeni açılan ekranda sonuç yok ve yönlendirme var. Yalnızca iş türü seçilince sonuç geliyor. İş türü, ilçe ve rakip seçimi (en fazla üç etkileşim) sonucu değiştiriyor ve ek bir düğme gerekmiyor.
- **Kart:** en çok 3 kart. Sıra cümlesi, oynama aralığı ve şehir sırası sayıları ekran verisindeki alanlarla aynı. Gerekçe tek cümle ve ifade tablosundan. Rakip 0 cümlesi doğru. Aynı ilçe iki kartta olsa da "Haritada N numaralı alan" satırı kartları ayırıyor.
- **Daha fazla bölge:** 10 ve 20 seçilince liste ve haritadaki numaralı bölge sayısı 10 ve 20 (ya da süzgeçteki sıralanan bölge sayısı, hangisi küçükse). Her satırda oynama aralığı var.
- **Bölge aracıyla birebir:** ilk 3 (ve 10, 20) bölge `tools/bolge_birlestir.py` sorgusuyla aynı.
- **İndirme:** iki CSV ve KML süzgece uyan bütün sıralanan bölgeleri içeriyor (satır ve yer imi sayısı = sıralanan bölge sayısı). Sade CSV beş sütun, `;` ayraçlı, BOM'lu. Notlar ve kalite etiketi üçünde de var. İşletme adı yok.
- **Yasak ifadeler** (karar 52 kökleri): ekranın tamamında (genişleticiler dahil), iki CSV'de, KML'de ve güncellenen `reports/uygulama-ornekleri.md`'de yok. "Doğrulanmamış" izinli.
- **Hata mesajları** "Ne yapabilirsiniz:" içeriyor. Silivri seçilemiyor.
- Mevcut testlerin geri kalanı (kullanım kaydı, yerel olmayan çalıştırma, ağırlık yönü, spor salonu rakip metni) yeni yerlerine göre güncellenip geçer.

## Çıktılar
- `app/uygulama.py`, `app/sorgu.py`, `app/harita.py` (gerekirse), `tests/test_sorgu.py`, `tests/test_uygulama_metin.py`.
- `reports/uygulama-ornekleri.md`: dört örnek sorgunun (Market İstanbul geneli; Kafe/Restoran Şile; Market Esenyurt+Pendik "Az olsun"; Spor salonu İstanbul "Az olsun") **varsayılan ekran metni** baştan sona, sonra kısaca kapalı bölümlerde ne olduğu. Bölge kimliği ve işletme adı yazılmaz.
- `reports/model-faz6-sade-arayuz.md` (ajan raporu): ne değişti; aldığın teknik kararlar; jargon testinin kök listesi ve istisnaları; başsız testlerin neyi kapsadığı ve neyi kapsamadığı (görsel düzen, renk ayrımı, harita karoları, tarayıcıya özgü davranış, Excel'de açılış kapsanmaz); katman SHA-256 karşılaştırması; pytest, ad taraması ve iki kayıt doğrulamasının sonuçları.

## Başarı ölçütü
- Yeni bir kullanıcı en fazla 3 tıkla (yalnızca iş türü seçerek de) sonuca ulaşır.
- Yukarıdaki testler eklenir ya da güncellenir. `.venv/Scripts/python.exe -I -m pytest -q` geçer. `.venv/Scripts/python.exe -I tools/ad_taramasi.py` TEMİZ çıkar. İki kayıt doğrulaması TAMAM çıkar.
- Değerlendirici ekran metinlerini ayrıca "sıradan bir insan anlar mı" ölçütüyle okur. Bunun için `reports/uygulama-ornekleri.md`'deki varsayılan ekran metinlerini kullanır.
- Tarayıcı görünümünü kullanıcı kontrol eder.

## Sınırlar
- Yalnızca proje klasörünün içine yaz. Geçici dosyalar `gecici/sade-arayuz/` altına konur. Pytest'in kendi geçici klasörü yalnızca uydurma veri içindir.
- Yeni paket kurma. Gerekli olursa dur ve raporla.
- Hesap, veri, profil, ağırlık ve kalite kuralı değişmez. Ciro, kira ve siyasi veri yok. `data/firma/` açılmaz. OSM yalnızca harita zeminidir.
- Yasak ifadeler: "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli". "Güvenilir", "güvenle" gibi türevleri de kullanma.
- `tasks/` altındaki karar ve kapı dosyalarına dokunma. Commit yapma; commit'i yönetici atar.
