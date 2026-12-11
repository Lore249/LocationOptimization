Karar: KABUL

**En son karar: Tur 4 KABUL (2026-12-11; kesinleştirme + tanım 2, düzeltme 1).** Aşağıdaki "Tur 1" bölümü ilk denetimdir (o turun kararı RED idi). Tur 2 (KABUL), Tur 3 (RED) ve Tur 4 (KABUL) bölümleri dosyanın sonundadır. İşletme adları bu dosyada satır numarasıyla değiştirildi (CLAUDE.md kural 14).

# Değerlendirme: Faz 5 Adım 5.4a, yerleşim modeli için pozitif tanımı ve kalite kontrolü (İstanbul)

## Tur 1 (karar: RED)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-11.
Denetlenen: `tasks/faz5-yerlesim-a.md`, `reports/model-faz5-yerlesim-pozitif.md`, `reports/yerlesim-pozitif-kontrol-istanbul.md`, `tools/yerlesim_pozitif.py`, `tools/yerlesim_pozitif_calistir.py`, `tools/yerlesim_pozitif_rapor.py`, `tests/test_yerlesim_pozitif.py`, `models/yerlesim_pozitif_{ornek,etiket,ham_,}istanbul.*`.
Yöntem: Geçici betikler proje dışındaki geçici klasörde çalıştırıldı. Çıktılar proje dışındaki bir kopya köke yeniden üretildi. Proje dosyalarının hiçbiri değiştirilmedi. Yalnızca bu dosya yazıldı.

## Özet

Sayıların hepsi bağımsız hesapla birebir tuttu. Kod çıktıları yeniden üretildiğinde dosyalar byte düzeyinde aynı çıktı. Kapsam temiz, pytest 357 geçti, eşik değiştirilmemiş ve "ertele" önerisi eşiğe göre doğru. RED'in nedeni dar: görevde açıkça sorulan etiket tutarlılığı birkaç satırda bozuk, güven tablosunda bir sütun başlıkta yazandan farklı bir kümeyle sayılmış ve özet cümlesi koda sabit yazılmış. Bunların hiçbiri dört iş türünün "ertele" önerisini değiştirmez. Düzeltmeler küçük (aşağıda 1-4).

## Bulgular (kanıtlı)

### A. Kapsam
1. **Model, eğitim, skor veya tahmin yok.** Üç araçta `fit`, `predict`, sklearn, lightgbm, xgboost araması sonuç vermedi. Yalnızca `rng.choice` var. Çıktılar: sayım JSON'u, örnek ve etiket CSV'leri, iki rapor.
2. **İzlenen dosyalar değişmemiş.** `git diff HEAD --stat` boş. `git status` yalnızca görevde adı geçen 11 izlenmeyen dosyayı gösteriyor. HEAD `acf2a13`. Profiller izleniyor ve diff yok. Endeks parquet'leri git dışı ama değişiklik zamanları 2026-12-10 16:50-16:51. Bu, 5.4 görev commit'inden (dc4b18f, 20:33) ve 5.4a çıktılarından (21:14) önce. Ağırlık dosyası 2026-11-29 tarihli.
3. **Proje kökünde beklenmedik klasör yok.** `ls -a` yalnızca bilinen klasörleri gösteriyor. `C:` adlı bir klasör yok.

### B. Pozitif kümeleri
4. **Kümeler profillerle aynı.** Market, kafe-restoran, ticari ofis ve yazılım ofisi kümeleri `models/profiller/*.json` içindeki `rakip_kumelesme.kategoriler` alanıyla birebir aynı. Kümeleşme bileşeni olan profillerde (kafe, ofis, yazılım) bileşenin tanımındaki kümeyle de aynı. Her kategori adı veride gerçekten var: places sayımları sıfırdan büyük, örneğin cafe 10.629, coworking_space 407, software_development 1.986.
5. **`permanently_closed` dışlaması kodda var ama hiçbir kaydı düşürmüyor.** Places içinde 4 kalıcı kapalı kayıt var. Bunların hiçbiri pozitif kategorilerde değil (ham JSON'da `kalici_kapali_cikarilan` = 0). Marketler dosyasının hepsinde `operating_status` boş. Raporda "0 kayıt çıkarıldı" bilgisi yazmıyor. Küçük bir eksik.
6. **Toptan dışlaması doğru.** Marketler dosyasında 9.615 kayıt var: 9.560 mağaza ve 55 toptan. Pozitif kümeye yalnızca `nokta_turu == "magaza"` olanlar alındı. Rakip ve çekim sayımları da yalnızca mağazaları kullanıyor (`ozellik_calistir.py:41`, `huff_calistir.py:63`). Bu yüzden "toptan rakip sayımına girmez" iddiası doğru.
7. **"supermarket kategorisinde kayıt yok" iddiası doğru.** Hem `taxonomy.primary == supermarket` hem `basic_category == supermarket` için sonuç 0.

### C. Sayıların bağımsız yeniden hesabı
8. **Aday hücreler.** Kuralı bağımsız uyguladım: il içi ve (nüfus > 0 veya POI > 0). Sonuç 18.071 hücre ve `aday_f5` sütunuyla 0 fark. Kısmi kapsamlı ilçelerde 6.842 hücre var (%37,86). Rapordaki sayılar tuttu.
9. **Pozitif POI, aday hücredeki POI, pozitif hücre, π_lab, kısmi ilçe payı, ortanca/p90/maks ve tek POI'li hücre.** Dört iş türünde de raporla aynı çıktı:

   | İş türü | Pozitif POI | Aday hücredeki POI | Pozitif hücre | π_lab | Kısmi ilçe payı |
   |---|---|---|---|---|---|
   | Market | 9.560 | 9.309 | 4.085 | %22,61 | 563/4.085 |
   | Kafe-restoran | 35.562 | 34.264 | 5.574 | %30,85 | 792/5.574 |
   | Ticari ofis | 1.809 | 1.761 | 1.081 | %5,98 | 74/1.081 |
   | Yazılım ofisi | 3.094 | 3.033 | 1.370 | %7,58 | 104/1.370 |

   Kategori başına sayılar, güven ortancası ve 0,5 altı oranı da tuttu.
10. **Market format kırılımı tuttu.** Mahalle market 9.186/8.944/4.022, süpermarket 248/241/234, indirim 126/124/114.
11. **"A101 semt adı" kalıbı.** Bağımsız bir normalleştirmeyle (NFKD) hesapladım: marka alanı dolu olup adda geçmeyen kayıt 2.380 (%24,9). Markalar A101 2.341, Migros 21, Onur Market 10, Kim Market 5, Bizim Toptan 2. Market örneğindeki zincir dağılımı ŞOK 13, A101 11, Migros 3, CarrefourSA 2, Onur 1, bilinmiyor 20. A101'li 11 kaydın 1'inin adı "A101", kalan 10'u semt kalıbında ve `marka_kaniti` sütunuyla işaretli; 10'unun etiketi de "şüpheli". 29 + 10 = 39/50 iddiası doğru.
12. **Güven tablosunda sütun tutarsızlığı (düzeltilecek).** Başlık tabloyu "aday hücrelerdeki pozitif POI'ler" diye tanımlıyor. Ama "Güven ≥ 0,5 pozitif POI" sütunu tüm pozitif POI'lerle sayılmış (kod: `d["guven"] >= 0.5`, `a` değil). Market için bu sütun 8.698 gösteriyor; aday hücrelerle sayınca 8.457 çıkıyor. Aynı tabloda ortanca, oran ve pozitif hücre sütunları ise aday kümesiyle hesaplanmış.

### D. 50 örnek
13. **Seçim yeniden üretilebiliyor.** Kimlikleri sıralayıp tekilleştirdikten sonra `default_rng(20261210).choice(n, 50, replace=False)` uyguladım. Dört iş türünde de örnek dosyasıyla aynı kimlik listesi çıktı. Ad, kategori ve güven sütunları kaynakla aynı. Not: seçim görevdeki gibi "pozitif POI'lerden" değil, "aday hücrelerdeki pozitif POI'lerden" yapılmış. Bu, raporun 4. bölümünde açıkça yazılı ve makul (etiket yalnızca aday hücrede üretiliyor). RED gerekçesi değil.
14. **Etiket dosyası tam.** 200 satır, her türde 50. Kimlikler ve `no` değerleri örnek dosyasıyla birebir. Kimlikler tekil. Boş gerekçe 0. Sayımlar: market 29/17/4, kafe 36/13/1, ofis 21/27/2, yazılım 21/22/7. Rapordaki sayılarla aynı.
15. **Etiketleme tutarlılığı: aynı kalıba farklı etiket verilen satırlar var (düzeltilecek).** Yaklaşık 15 satırı örnekledim:
    - Ticari ofis no 34 (adında "Technology" geçen satır) **uygun** ("'Technology' şirket adı"). Aynı kalıptaki no 30 ve no 36 (adında "Teknoloji" geçen satırlar) **şüpheli** ("ofis mi perakende mi belirsiz").
    - Kafe-restoran no 9 (muhallebici) **uygun**. Aynı türden tatlıcı/pastane satırları no 17 (baklavacı) ve no 41 (pastane) **şüpheli** ("kümede yok/belirsiz"). Satır 9 kontrol tablosunda görünmüyor (rastgele 10 uygun satırın dışında kaldı), bu yüzden kullanıcı bu tutarsızlığı göremez.
    - Market no 31 (kasap) **uygun değil**. Aynı türden özel gıda satıcıları no 35 (kuruyemiş) ve no 41 (peynirci) **şüpheli**.
    - Ticari ofis no 10 (inşaat adı; kategori coworking, ek yok) **uygun**. Benzer sektör/esnaf adları no 4 (metal), no 19 (kompozit), no 38 (tekstil) ve no 28 (elektrik) **şüpheli** ("ofis mi atölye/mağaza mı").
    - Küçük bir yazım farkı: ticari ofis no 11 gerekçesinde güven "0,37" yazıyor, tabloda 0,36 (gerçek değer 0,365).

    Tutarlı olanlar: zincir adları (Şok, Migros, CarrefourSA) her yerde uygun. 10 semt kalıbı satırının hepsi aynı gerekçeyle şüpheli. Semt pazarları (42, 44) ikisi de uygun değil. Yazılımda "Yazılım/Bilişim" içeren adlar uygun. Banka ve kargo şubesi uygun değil.

    Etkisi: bu satırlar hangi yöne düzeltilse de hiçbir iş türü 40 eşiğine yaklaşmaz (ofis en çok 23 olur, kafe 35-36). Ama bu sayımlar kullanıcıya "ajan etiketi" diye sunuluyor ve görevde tutarlılık açıkça soruluyor.
16. **Coworking iddiası doğru.** "coworking_space 14 kaydın 9'u uygun almadı" sayımını satır satır sayarak doğruladım.

### E. Kullanıcı kontrol tablosu
17. **İçerik doğru.** Her iş türünde tüm şüpheli ve uygun değil satırlar ile `default_rng(20261211)` ile seçilen 10 uygun satır var. Bunu bağımsız yeniden üretip satır numaralarıyla karşılaştırdım: market 31 = 21 + 10, kafe 24 = 14 + 10, ofis 39 = 29 + 10, yazılım 39 = 29 + 10. Hepsi birebir.
18. **Biçim doğru.** Her satırda 7 sütun var, başlıklar no / İşletme adı / Overture kategorisi / Güven / Ajan etiketi / Kısa gerekçe / Kullanıcı. Kullanıcı sütunu her satırda boş. Koordinat deseni ve mutlak yol taraması sonuç vermedi. Satırlar kısa ve okunabilir. Market bölümünde marka alanı notu kullanıcıya açık bir seçenek olarak sunulmuş.

### F. Sızıntı ön listesi
19. **Ortak/özgü ayrımını bağımsız kontrol ettim.** Endeks parquet'lerindeki `ham_*` sütunlarını ikili `array_equal` ile karşılaştırdım. Eşit çıkan çiftler raporun "birebir aynı sütun" listesiyle aynı:
    - nüfus ve ışık dört profilde ortak;
    - market.poi = ticari_ofis.poi;
    - ulaşım kafe, ofis ve yazılımda ortak;
    - ticari_ofis.ofis_yogunlugu = yazilim_ofisi.diger_ofisler.

    Market `ham_poi` sütunu `poi_10dk` (tüm POI) ile aynı; `poi_10dk_market_haric` ile aynı değil. Bu yüzden "kısmi sızıntı" sınıfı doğru. Market biçimleri arasında nüfus, ışık ve poi aynı.
20. **"Market için özgü bileşen kalmıyor" iddiası mevcut sütunlar için doğru.** Rakip ve çekim pozitif kümeden türüyor (TAM). Nüfus, ışık ve poi ortak. Diğer türlerdeki çıkacak bileşenler de doğru sınıflanmış: kafe kumelesme, ofis ofis_yogunlugu, yazılım sektor_kumesi.
21. **Planla uyum (RED gerekçesi değil, not).** Onaylı plan 5.4b madde 2b, `poi_10dk` yerine "`poi_10dk` eksi iş türünün kendi kategorisi"ni zaten seçiyor. Raporun "ya çıkarılır ya da düşülmüş sürümle değiştirilir" seçeneklerinden ikincisi bu kararla uyumlu. Yöneticinin dikkatine: bu değişiklikten sonra market ve ticari ofisin `poi` sütunları artık birebir eşit olmaz (her biri kendi kategorisini düşer). Sütun eşitliği kuralına göre ikisi de "özgü" olur. "Market için özgü bileşen kalmıyor" cümlesi 5.4b'de bu nedenle güncellenmeli.

### G. Kalite eşiği
22. **Eşik değiştirilmemiş.** dc4b18f'deki plan metni "en az 40/50 uygun" diyor. Kodda `ESIK_UYGUN = 40` ve `kalite_karari` `>=` kullanıyor. Uygun sayıları 29, 36, 21 ve 21; hepsi 40'ın altında, yani "ertele" önerisi doğru. Marka alanı kanıt sayılsa bile market 39 olur ve yine altında kalır. ±%14 belirsizlik ifadesini kontrol ettim: 1,96·√(0,25/50) = 0,139.
23. **Özet cümlesi koda sabit yazılmış (düzeltilecek).** `model_raporu` içindeki "Sonuç özeti" ("dört iş türünün hiçbiri ... ulaşmadı; her iş türü için öneri 'ertele'") ve "en az 40/50" ifadeleri koda gömülü; karar sözlüğünden ve `ESIK_UYGUN` sabitinden üretilmiyor. Kullanıcı kontrolünden sonra etiketlerle yeniden çalıştırılırsa özet bayat kalabilir. Görevin "sayılar elle yazılmaz, rapor veri dosyasından üretilir" ilkesine aykırı.

### H. Test ve yeniden üretim
24. **pytest geçiyor.** `.venv/Scripts/python.exe -m pytest -q`: 357 passed. Yeni dosya tek başına 25 passed (332 + 25 = 357).
25. **Çıktılar birebir yeniden üretiliyor.** Girdileri proje dışında bir kopya köke aldım ve `hazirla`, ardından `rapor --test-sayisi "357 geçti"` çalıştırdım. Sonuçlar:
    - ham JSON, örnek CSV, özet JSON ve kontrol tablosu byte düzeyinde aynı;
    - model raporunda tek fark 176. satırdaki test cümlesi (" (önceki 332 + 25 yeni)" eki). Bu fark yalnızca `--test-sayisi` argümanının metninden geliyor.

    Yarıda kesilip devam edilmiş olmanın bir tutarsızlık bıraktığına dair iz bulmadım. Rapor ve JSON 08:58'de, ham veri 21:14'te üretilmiş ve bugünkü kodla yeniden üretilince aynı çıkıyor.

### I. Yasaklar
26. **Yasak içerik yok.** Taramada mutlak yerel yol ve koordinat çıkmadı. "başarılı" ve siyasi terimler 0. "ciro" kelimesi yalnızca "ciro, satış veya talep tahmini değildir" olumsuzlamasında geçiyor; ciro tahmini yok. Araçlar `data/firma` ya da uzman dosyalarını açmıyor (grep 0). Sıralama iddiası yok.

### J. Dil ve sınırlılıklar
27. **Sınırlılıklar yeterli.** Raporda şunlar açıkça yazılı: örnek küçüklüğü (±%14); etiketlerin yalnızca ad, kategori ve güvene dayanması ve gerçeğin doğrulanmaması; yazılım güveninin düşük olması (ortanca 0,49, %51,4'ü 0,5'in altında); PU (etiketsiz ≠ negatif); tek POI'li hücre riski; kısmi ilçe payının düşük olması; zaman sızıntısı ve döngüsellik; dışarıda kalan yakın kategoriler. Dil ölçülü, "vekil etiket" uyarısı başta yer alıyor.
28. **Görev dosyası hakkında not (ajanın sorumluluğunda değil).** `tasks/faz5-yerlesim-a.md` madde 6, dc4b18f metniyle "birebir" değil. 5.4b-2a sızıntı kuralını satır içine almış ve "özgü bileşen kalmıyorsa açıkça yaz" ekini içeriyor. Anlam aynı.

## Kapı 5 kontrol listesi (bu adıma uygulanabilen maddeler)
- **pytest geçiyor:** GEÇTİ (357 passed).
- **Dört iş türü için profil var:** GEÇTİ (`models/profiller/` altında 4 JSON, değişmemiş).
- **Sızıntı kontrolü yazılı:** Ön liste GEÇTİ (bulgu 19-21). Mekânsal blok çapraz doğrulama 5.4b'ye ait, burada uygulanmaz.
- **Eşikler sonuçlardan önce:** GEÇTİ. 40/50 eşiği dc4b18f'de (2026-12-10 20:33); sonuç dosyaları 21:14 ve sonrasında üretilmiş. `tasks/faz5-esikler.md` commit'leri 18:36 ve 18:45.
- **Ciro yok, siyasi veri yok, data/firma kullanılmamış:** GEÇTİ (bulgu 26).
- **Temel çizgi, ablasyon, zamansal test, skor histogramı:** 5.4b'ye ait; bu adımda uygulanmaz.

## Düzeltilecekler (RED)
1. **Etiket tutarlılığı (bulgu 15).** Şu satır gruplarına tek bir kural uygulayın: ticari ofis 34 ile 30 ve 36; kafe-restoran 9 ile 17 ve 41; market 31 ile 35 ve 41; ticari ofis 10 ile 4, 19, 28 ve 38. Ya etiketleri aynı kurala göre düzeltin ya da raporda ayrımı açıklayan kuralı yazın (ör. "yasal ek veya hizmet sözcüğü varsa uygun"). Ticari ofis 11'deki "0,37" yazımını 0,36 yapın. Etiket dosyasını güncelleyip raporları yeniden üretin.
2. **Güven tablosu (bulgu 12).** "Güven ≥ 0,5 pozitif POI" sütununu aday hücrelerdeki pozitiflerle sayın (market 8.457) ya da başlıkta bu sütunun tüm pozitifleri saydığını açıkça yazın.
3. **Sabit özet (bulgu 23).** "Sonuç özeti" cümlesini ve eşik metnini `karar` sözlüğünden ve `ESIK_UYGUN` sabitinden üretin. Bunu bir testle sabitleyin (ör. etiketler eşiği geçerse özetin "ertele" demediğini kontrol eden test).
4. **Kapalı kayıt sayısı (bulgu 5).** Bölüm 1'e `permanently_closed` süzgecinin bu sürümde pozitif kümelerden 0 kayıt düşürdüğünü yazın (sayı ham JSON'da zaten var).

Düzeltme sonrası `pytest -q` yeniden çalıştırılmalı. Yeniden üretilen raporlar araç çıktısıyla birebir olmalı.

## Kullanıcıya bakılacaklar
1. Kontrol tablosundaki şüpheli satırlar, özellikle market'teki 10 "semt adı + marka alanı A101" satırı. Marka alanını kanıt sayıp saymama kararı market sonucunu 29'dan 39'a taşır (eşik yine 40).
2. Ticari ofisteki coworking_space kayıtları (14 kayıttan 9'u uygun değil veya şüpheli). Bu kategorinin pozitif kümede kalıp kalmayacağı.
3. Yazılım ofisinde güven düşüklüğü (pozitiflerin yarısı 0,5 altında) ve 7 "uygun değil" satırı (otel, inşaat, yıkama gibi). Pozitif tanımı güven eşiğiyle daraltılmalı mı?

---

# Tur 2 (düzeltme 1 denetimi): Karar KABUL

Denetlenen: `tasks/faz5-yerlesim-a-duzeltme1.md`; ajan raporunun Bölüm 4.1, 5, 6 ve 9'u; `reports/yerlesim-pozitif-kontrol-istanbul.md`; `models/yerlesim_pozitif_kural_istanbul.json`; `models/yerlesim_pozitif_etiket_tur1_istanbul.csv`; güncellenmiş araçlar ve testler.
Yöntem tur 1 ile aynı: geçici betikler proje dışında çalıştırıldı, çıktılar proje dışındaki bir kopya köke yeniden üretildi, hiçbir proje dosyası değiştirilmedi.

## Tur 1'in bir bulgusunun düzeltilmesi (değerlendirici hatası)

Tur 1 bulgu 11'de "A101'li 11 kaydın 10'u semt kalıbında; marka kanıtıyla 39/50 doğru" yazmıştım. Bu yanlıştı. O turda yalnızca `marka_kaniti` işaretli 10 satırı denetledim, işaretlenmemiş bir satır kalıp kalmadığına bakmadım.

Bu turda ham `zincir` alanından bağımsız hesap yaptım. "Marka alanı dolu ama adda geçmiyor" koşulunu sağlayan örnek satır sayısı **11**. Market no 18 de bu satırlardan biri ve marka alanı A101. Satır 3 ("A101") bu kümede değil, çünkü onun zincir alanı "bilinmiyor".

Sonuç olarak tur 1'deki 39, ajanın el ile işaretlemesindeki bir eksikten geliyordu ve ben de bu eksiği gözden kaçırmışım. Doğru sayı 40.

## Bulgular (kanıtlı)

### 1. Tur 1'in 4 düzeltmesi
1. **Etiket tutarlılığı: yapıldı.** Kural tablosu tur 1'de bulduğum kalıpları açık kurallara bağlıyor:
   - Technology/Teknoloji: ofiste O7, yazılımda Y4.
   - Tatlıcı, muhallebici, pastane, fırın: kafede K2.
   - Kasap, kuruyemiş, peynirci: markette M5.
   - İnşaat ve sektör/esnaf adları: ofiste O8, yazılımda Y2.
   - Coworking: kategori tek başına etiketi değiştirmiyor; gerekçeye not düşülüyor.

   Kendi yazdığım bağımsız kural uygulayıcısı (kendi NFKD normalleştirmem, JSON'daki sıra, ilk eşleşen kural) **200/200 satırda aynı kural kimliğini ve aynı etiketi** verdi. Yani aynı kalıba aynı etiket koddan geliyor. Ticari ofis 11'in gerekçesi artık "güven düşük (0,36)", tablodaki değerle aynı (gerçek değer 0,365).
2. **Güven tablosu: yapıldı.** Aday hücreler sütununda market 8.457 (tur 1'deki bağımsız hesabımla aynı). Tüm pozitifler ayrı sütunda (8.698). Başlıklar açık.
3. **Sabit özet: yapıldı.** Özet `sonuc_ozeti(karar, ESIK_UYGUN, ORNEK_N)` ile üretiliyor. Bunu iki test sabitliyor:
   - `test_sonuc_ozeti_karardan_uretilir`: üç durumu (hepsi devam, hepsi ertele, karışık) ve eşik metnini kontrol ediyor.
   - `test_ozet_etiketler_esigi_gecince_ertele_demez`: 50/50 uygun girdisinde özetin "ertele" demediğini kontrol ediyor.
4. **Kalıcı kapalı süzgeci: yapıldı.** Bölüm 1'de dört türde de 0 yazıyor; sayı ham JSON'dan geliyor. Bağımsız sayımım da 0 (places içinde 4 kalıcı kapalı kayıt var, hiçbiri pozitif kategoride değil).

### 2. Etiketlerin koddan üretilmesi
5. **Etiket dosyası kural tablosundan birebir yeniden üretiliyor.** Kopya kökte `hazirla`, `etiketle` ve `rapor` adımlarını çalıştırdım. Etiket CSV'si, örnek CSV'si, ham JSON, özet JSON ve kontrol tablosu byte düzeyinde aynı çıktı. Model raporundaki tek fark `--test-sayisi` argümanının ek metni ("(ilk tur 357; düzeltme 1 ile +14 test)").
6. **İlk tur dosyası özgün.** `etiket_tur1` dosyası, tur 1'de geçici kopyaya aldığım özgün etiket dosyasıyla byte düzeyinde aynı (`cmp`). Örnek kimlikleri değişmemiş.
7. **Tur 1 → tur 2 farkı.** Bağımsız karşılaştırmada etiketi değişen satır sayısı **7**: market 31, kafe 9/13/19, ofis 10/34, yazılım 10. Bu liste raporun Bölüm 9 tablosuyla aynı. Kalan 193 satırın etiketi değişmemiş. `marka_kaniti` yalnızca market 18'de değişmiş (yanlış → doğru) ve raporda ayrıca yazılı.
8. **Yeni sayımlar doğru.** Market 29/18/3, kafe 35/14/1, ofis 19/29/2, yazılım 20/23/7. Coworking: 14 kaydın 10'u uygun değil.

### 3. Sonuca yönelik ayar riski
9. **Değişikliklerin yönü.** Yedi etiket değişikliğinin altısı uygunu azaltıyor (5 tanesi uygun → şüpheli) ya da nötr (market 31: uygun değil → şüpheli). Yalnızca kafe 19 ("... Cafe ...") genel K1 kalıbıyla uygun sayısını artırıyor. Net uygun değişimi: market 0, kafe −1, ofis −2, yazılım −1. Hiçbir iş türünün önerisi değişmedi; dördü de ertele.
10. **Market 18 ve "39 → 40".** M4 kuralı satıra özel değil:
    - Koşul (`marka_adda_yok`) koddan hesaplanıyor.
    - Bölüm 5'teki 2.380 kayıtlık sayımla aynı işlevi kullanıyor.
    - Bağımsız hesabım da tam olarak aynı 11 satırı buldu.
    - 11 satırın hepsi M4 kuralıyla "şüpheli"; hiçbiri ayrıca uygun sayılmıyor, yani çift sayım yok.

    "Marka alanı kanıt sayılırsa 40" sonucu bu yüzden genel bir kuralın doğru uygulanmasından geliyor; tur 1'deki 39 bir eksik işaretlemeydi (yukarıdaki not). Rapor bunu "bu ajanın etiketi değildir, kullanıcı karar verir" diye sunuyor ve ajan etiketine dayalı öneri "ertele" olarak kalıyor. Bu doğru.
11. **Yazılım no 10 (kural tablosunda listelenmeyen bir marka adı).** Uygun → şüpheli değişikliği genel not 3'ün sonucu: "Bilinen marka yalnızca tabloda listelenmişse uygun sayılır". Yazılım için bir marka listesi yok, bu yüzden varsayılan şüpheli uygulanıyor. Değişiklik eşiğe karşı yönde, ayar şüphesi yok.
12. **Kuralların genelliği (sınırlılık, RED gerekçesi değil).** Kurallar çoğunlukla genel ve önceden tanımlanabilir: sektör sözcükleri, tüzel ek, semt pazarı, marka uyumsuzluğu. Ama bazı kalıp sözcükleri örnek satırlardan alınmış:
    - yazılımda "piksel", "bayt", "interaktif", "devhouse";
    - ofiste "dergi", "management", "kompozit", "ahsap", "sound";
    - kafede "starbucks", "mado", "tadim";
    - yazılımda "hilton", "yikama", "belgelendirme".

    Bunların çoğu ilk tur etiketini koruyor. Örnek: yazılım no 26, "piksel/bayt" sözcükleri olmasa Y4 kuralıyla şüpheli olurdu; yazılımda uygun sayısı 20 yerine 19 olurdu. Hiçbiri bir eşik kararını değiştirmiyor. Ajan, tablonun ilk tur ve değerlendirici bulguları görüldükten sonra yazıldığını Bilinmeyenler bölümüne açıkça yazmış. Görev dosyasının "bilinen satırlara bakmadan" koşulu bu turda zaten karşılanamazdı.
13. **Eşik ve seed değişmemiş.** `ESIK_UYGUN = 40`, `ORNEK_N = 50`, `SEED_ORNEK = 20261210`, `SEED_UYGUN = 20261211`.

### 4. Kontrol tablosu
14. **Satır seçimi birebir.** Seed 20261211 ile bağımsız yeniden seçim ve tüm şüpheli/uygun değil satırlar tablodaki satır numaralarıyla aynı:
    - market 31 satır;
    - kafe 25 satır;
    - ofis 41 satır;
    - yazılım 40 satır.

    Raporda yazan eski ve yeni seçim listeleri de bağımsız hesapla aynı (tur 1 etiketleriyle aynı seed). Market'te seçim değişmedi; kafe, ofis ve yazılımda değişti, bu da raporda belirtilmiş. Her satırda 7 sütun var, Kullanıcı sütunu boş. Koordinat ve mutlak yol taraması sonuç vermedi. Kural özeti, tabloda görünmeyen satırları da listeliyor (ör. kafe 9 artık K2 kuralıyla şüpheli olduğu için tabloda görünüyor).

### 5. Sızıntı listesi ve düzeltilmiş poi
15. **Düzeltilmiş `poi` bağımsız hesapla doğrulandı.** Kendi haversine sayımımı kullandım (yarıçap 615,38 m; market için pozitif mağazalar, ofis için kalıcı kapalı olmayan corporate_or_business_office ve coworking_space kayıtları). Sonuçlar:
    - `poi_10dk` toplamı 4.203.401;
    - market kendi sayımı 93.834 (%2,23);
    - ofis kendi sayımı 17.701 (%0,42);
    - en küçük değer ikisinde de 0.

    Raporla aynı. Düzeltilmiş market ve ofis `poi` sütunları birbirine eşit değil (9.131 hücrede farklı). İkisinin de diğer `ham_*` sütunlarıyla birebir eşi yok, yani sütun eşitliği kuralına göre "özgü". Raporun bu özgülüğün "biçimsel" olduğu uyarısı yerinde. Planla (5.4b-2b) uyumlu.
16. **5.4b için not (RED gerekçesi değil).** Market düzeltmesi yalnızca pozitif mağazaları (9.560) düşüyor. `poi_10dk` ise places içindeki market kategorili 9.646 kaydın tamamını sayıyor. Toptan (55) ve ad süzgecinden çıkan (31) kayıtlar düzeltilmiş sütunda kalıyor. Etkisi çok küçük, ama 5.4b'de "kendi kategorisi" tanımı (mağaza mı, kategorinin tamamı mı) tek cümleyle sabitlenmeli.

### 6. Test, kapsam ve yasaklar
17. **pytest geçiyor.** `pytest -q`: 371 passed (357 + 14).
18. **Kapsam temiz.**
    - `git diff HEAD` boş, HEAD `acf2a13`.
    - İzlenmeyen dosyalar yalnızca bu adımın dosyaları ve bu değerlendirme dosyası.
    - fit/predict/sklearn/lightgbm/xgboost araması 0, data/firma ve uzman araması 0.
    - Proje kökünde beklenmedik klasör yok.
19. **Yasak içerik yok.** Mutlak yol ve koordinat yok. "başarılı" ve siyasi terim 0. "ciro" yalnızca "ciro, satış veya talep tahmini değildir" olumsuzlamasında geçiyor.

### Küçük notlar (engelleyici değil; 5.4b'de veya bir sonraki dokunuşta)
- Rapor kodu "marka kanıtı sayılırsa" sayısını `uygun + marka_kaniti` olarak hesaplıyor. Marka uyumsuz bir satır "market" sözcüğü nedeniyle M3 kuralıyla uygun olsaydı çift sayılırdı. Şu an böyle bir satır yok (11 satırın hepsi M4/şüpheli), ama sayım `etiket != uygun` koşuluyla sınırlanmalı.
- `sonuc_ozeti` içinde "dört iş türünün" sözcüğü ve Bölüm 9'daki "ilk tur etiketi aynı" ifadesi koda sabit yazılmış.
- Market 26'nın güveni 0,499; gerekçede "güven düşük (0,50)" olarak görünüyor (yuvarlama).

## Karar: KABUL
Tur 1'deki dört düzeltmenin hepsi yapılmış ve koddan bağımsız olarak doğrulanmış. Etiketler artık kural tablosundan koddan üretiliyor ve birebir yeniden üretilebiliyor. Değişiklikler genel kurallardan tutarlı biçimde çıkıyor. Ajan etiketine göre dört iş türünün önerisi "ertele"; kesin karar kullanıcının kontrol tablosundaki incelemesinden sonra verilir.

## Kullanıcıya bakılacaklar (Tur 2)
1. **Market'te marka alanı kararı tam eşikte.** 11 "semt adı + marka alanı A101" satırını uygun sayarsanız market 40/50 olur ve eşiğe tam ulaşır. Tek satırlık bir pay var ve 50 örnekte yaklaşık ±%14 belirsizlik var. Kontrol tablosundaki bu 11 satıra (no 10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46) sizin kararınız belirleyici.
2. **Kural tablosundaki yargılar.** Bölüm 4.1'deki bazı yargılara katılıp katılmadığınıza bakın: "Technology/Teknoloji" ve inşaat adlarının ofiste şüpheli sayılması, pastane/muhallebicinin kafede şüpheli sayılması, kasabın markette şüpheli sayılması. Farklı karar verirseniz Kullanıcı sütunu geçerli olur.
3. **Coworking ve yazılım kalitesi.** Ticari ofiste coworking_space kayıtlarının çoğu (14'ün 10'u) ve yazılım ofisinde düşük güvenli kayıtlar pozitif tanımının daraltılması gerekip gerekmediğini belirler.

---

# Tur 3 (kesinleştirme + tanım 2): Karar RED

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-11.
Denetlenen: `tasks/faz5-yerlesim-a-kesinlestirme.md` ve `tasks/faz5-yerlesim-a-tanim2.md` (ikisi de commit 980d579); `tasks/kararlar-faz5.md` karar 32-36; `reports/model-faz5-yerlesim-pozitif.md` (Bölüm 7, 10, 11); `models/yerlesim_pozitif_kontrol_karari_istanbul.json`; `models/yerlesim_pozitif_istanbul.json`; `models/yerlesim_pozitif_ham_istanbul.json`; git dışı örnek, etiket ve kontrol dosyaları (yalnızca makineyle okundu, ad yazdırılmadı); araçlar ve testler.
Yöntem: geçici betikler proje dışındaki geçici klasörde çalıştırıldı. Pozitif kümeler, H3 ataması, örnek seçimi ve 10 dk sayımı ajanın `pozitif_tablolari`, `tur_ozeti`, `ornek_sec` ve `kendi_pay` işlevleri kullanılmadan yeniden yazıldı. Proje dosyalarından yalnızca bu dosya değişti (adlar satır numarasıyla değiştirildi ve bu bölüm eklendi).

## Özet

Sayıların hepsi bağımsız hesapla birebir tuttu. Örnekler seed'lerle yeniden üretilebiliyor. Kontrol kararı katmanı doğru. Kural tablosunun değişmediği dolaylı olarak sınandı. Model raporu kod çıktısıyla birebir aynı. Korunan dosyalar değişmemiş, pytest 390 geçti, ad taraması ajan dosyalarında temiz.

RED'in nedeni dar ama görevin açık bir koşuluyla ilgili. Görev dosyası "ajan notu ... kontrol tablosunda kullanıcı görür" diyor. Yazılım ofisi no 39 "uygun" etiketli ve ajan notu taşıyor, ama seed 20261213 ile seçilen 10 uygun satır arasında değil. Bu yüzden notu tanım 2 kontrol tablosunda görünmüyor. Model raporu ise "22 satıra git dışı kontrol tablosunda 'ajan notu' yazdı" diyor; tabloda 21 not var. Bu durum eşik önerisini değiştirmez (yazılım en kötü 18/50 olur, zaten eşik altı), ama kullanıcının kontrolünü eksik bırakır.

## Bulgular (kanıtlı)

### 1. Sonuca göre ayar riski (görev, seed, kural tablosu)
1. **Görev dosyaları sonuçlardan önce sabit.** 980d579 commit zamanı 12:05:22. Tanım 2 örnek dosyası 12:09:45'te, etiket dosyası 12:10:28'de, tanım 2 kontrol tablosu 12:17'de oluşmuş. İki görev dosyası commit'teki hâliyle birebir aynı (`git show 980d579:<dosya> | diff -` boş). Kafe yeniden değerlendirme protokolü fb534e5'te (12:09:54).
2. **Seed'ler görevle aynı.** Kodda `SEED_ORNEK_T2 = 20261212`, `SEED_UYGUN_T2 = 20261213`, `ESIK_UYGUN = 40`, `ORNEK_N = 50`. Tanım 1 seed'leri (20261210, 20261211) değişmemiş.
3. **Kural tablosu değişmemiş (dolaylı sınama).** Kural JSON'u git dışı. Değişiklik zamanı 09:11:50; bu, Tur 2 KABUL'den (09:21) ve görev commit'inden önce. Bu turdaki SHA-256 değeri `8f7a3920…72bac`. Önceki turda SHA kaydı yoktu, bu yüzden iki dolaylı sınama yaptım:
   - Mevcut kural tablosuyla tanım 1'in 200 satırını yeniden etiketledim. Sonuç market 29/18/3, kafe 35/14/1, ofis 19/29/2, yazılım 20/23/7. Bu, Tur 2'de doğruladığım sayılarla aynı.
   - Tanım 1 kontrol tablosundaki (SHA `bac9fd3c…1635`, 09:15) 137 satırın "Ajan etiketi" sütunu, bugünkü etiket dosyasıyla 0 fark veriyor.

### 2. Kesinleştirme (market, kafe-restoran)
4. **Kontrol kararı katmanını elle yeniden uyguladım** (öncelik: satır > kural > ajan). `son_etiket` sütunuyla 200 satırda 0 fark var.
   - Market 40/7/3. Değişen 11 satır: 10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46 (hepsi M4, şüpheli → uygun).
   - Kafe-restoran 36/13/1. Değişen tek satır 9 (K2, şüpheli → uygun).
   - Ticari ofis ve yazılım ofisinde değişen satır 0 (19/29/2 ve 20/23/7).
5. **M4 listesi koddan çıkıyor.** Kural uygulamasının M4'e bağladığı satırlar, karar dosyasındaki listeyle aynı. Kod bu eşitliği ayrıca denetliyor. Kural JSON'u değişmemiş, kararlar ayrı dosyada duruyor.
6. **Eşik sonucu doğru yazılmış.** Market 40/50 için "eşiğe ulaştı; kural gereği devam önerisi; kesin karar kullanıcıda" yazıyor. Kafe 36/50 için "eşik altı ... ertele önerisi" ve karar 35 metni ("ertelendi — yalnızca endeks, yerleşim modeli yok") var. Ajan kendi başına karar vermemiş.

### 3. Tanım 2 sayıları (bağımsız yeniden hesap)
7. Places dosyasından kategori süzgeci, `permanently_closed` dışlaması ve H3 çözünürlük 9 ile kendi hesabımı yaptım. `aday_f5` ile 18.071 aday hücre ve 6.842 kısmi hücre çıktı.

   | İş türü | Pozitif POI | Aday hücredeki | Pozitif hücre | π_lab | Kısmi ilçe payı | Ortanca/p90/maks | Tek POI'li | Güven ortanca / <0,5 | Güven ≥ 0,5 POI / hücre |
   |---|---|---|---|---|---|---|---|---|---|
   | Ticari ofis (t2) | 1.402 | 1.365 | 885 | %4,90 | 56/885 (%6,33) | 1/3/12 | 625 | 0,77 / %7,4 | 1.264 / 829 |
   | Yazılım ofisi (t2) | 1.986 | 1.951 | 946 | %5,23 | 74/946 (%7,82) | 1/4/39 | 598 | 0,42 / %60,9 | 763 / 513 |

   Raporla birebir aynı. Tanım 1 satırları da yeniden tuttu (1.809/1.081/%5,98 ve 3.094/1.370/%7,58). Çıkan kategoriler: coworking_space 407, information_technology_company 1.108. Kalıcı kapalı süzgecinin düşürdüğü kayıt 0.
8. **Kendi kategorisinin `poi_10dk` payı.** Kendi BallTree sayımımla (`count_only`, yarıçap 615,38 m) hesapladım:
   - ofis: 13.776 / 4.203.401 = %0,33; sıfırdan büyük hücre 4.120;
   - yazılım: 19.772 / 4.203.401 = %0,47; sıfırdan büyük hücre 4.204.

   Raporla aynı.
9. **Sızıntı ön listesi tanım 2'de tutarlı.** Ofiste `ofis_yogunlugu` (coworking'i de saydığı için) "KISMİ (çıkar)", yazılımda `sektor_kumesi` "KISMİ (çıkar)" olarak yazılmış. Kalan özgü ve ortak bileşenler tanım 1 ile aynı. Bunun nedeni Bölüm 7'de açıklanmış.

### 4. Yeni 50 örnek
10. **Seçim yeniden üretilebiliyor.** Kimlikleri sıralayıp tekilleştirdim ve `default_rng(20261212).choice(n, 50, replace=False)` uyguladım. İki iş türünde de 50/50 kimlik dosyayla aynı sırada çıktı, `no` değerleri 1-50. Eski örnekle örtüşme ofiste 1, yazılımda 0; tanım 1 örneği de seed 20261210 ile yeniden üretildi (dosyayla aynı).
11. **Etiketler kural tablosundan birebir.** Kural tablosu 100/100 satırda aynı kural kimliğini ve aynı etiketi verdi. Sonuçlar ofis 12/37/1, yazılım 19/31/0. Tur 2'de bağımsız kural uygulayıcım bu işlevle 200/200 aynı çıkmıştı.
12. **10 uygun satır doğru seçilmiş.** Seed 20261213 ile seçilen satırlar ofiste 1, 3, 11, 12, 22, 24, 30, 37, 44, 48; yazılımda 6, 14, 17, 20, 25, 26, 29, 32, 36, 37. Raporla ve tabloyla aynı.
13. **Ajan notları.** Not sayısı 22: ofiste 10, yazılımda 12. Ajan hiçbir etiketi değiştirmemiş, çünkü notlu satırların etiketi kural çıktısıyla aynı. Notlu satırların üçü "uygun" etiketli: ofis 3, yazılım 20 ve yazılım 39.
14. **BULGU (düzeltilecek): bir ajan notu kullanıcıdan gizli kalıyor.** Tanım 2 kontrol tablosunda ofiste 48 satır ve 10 not var. Yazılımda 41 satır var ama **11 not** görünüyor. Yazılım no 39 "uygun" etiketli, ajan notu taşıyor (yazılım mı dijital pazarlama mı belirsiz) ve rastgele 10 uygun satırın dışında kalmış. `kontrol_tablosu_tanim2` satırları yalnızca etikete göre seçiyor, not taşıyan satırları ayrıca eklemiyor. `test_kontrol_tablosu_tanim2_biçim_ve_ajan_notu` testi de bu durumu sınamıyor. Bu yüzden model raporunun Bölüm 7'deki "ajan etikete katılmadığı 22 satıra git dışı kontrol tablosunda 'ajan notu' yazdı" cümlesi bir satır için doğru değil. Görev dosyası notların kontrol tablosunda kullanıcıya görünmesini istiyor.

### 5. Rapor, korunan dosyalar, testler
15. **Model raporu kod çıktısıyla birebir.** `model_raporu(...)` işlevini "390 geçti" metniyle bellekte çalıştırdım (dosya yazmadan). Model raporu, git dışı örnek listesi ve tanım 2 kontrol tablosu diskteki dosyalarla birebir aynı çıktı. `models/yerlesim_pozitif_istanbul.json` içinde tanım 1 sayıları duruyor; `kesinlestirme` ve `tanim2` ayrı anahtarlarda.
16. **Korunan dosyalar değişmemiş.**
    - Kontrol tablosu ve yedeği: SHA-256 değerinin ikisi de `bac9fd3c67de9f0f763cff74dc62edd8397d8b4efa4edbf8b3666df764f21635`.
    - 4 profil, `models/agirliklar.json` ve `reports/endeks-ilk20-ilceler-istanbul.md`: `git hash-object` değerleri HEAD ile aynı.
    - 6 endeks parquet'i git dışı. SHA-256 değerleri, commit edilmiş raporlarda (ör. `reports/model-faz5-endeks-ozgu-fark-duzeltme2.md`) kayıtlı değerlerle aynı; değişiklik zamanları 2026-12-10 16:50-16:51.
    - Rapor aracı tanım 1 kontrol tablosuna yazmayı reddediyor (`yaz` işlevi ve testi).
17. **pytest geçiyor.** `.venv/Scripts/python.exe -m pytest -q`: 390 passed.
18. **Rapor dili ve zorunlu ifadeler.**
    - "Claude önerisiyle, kullanıcı onaylı" ifadesi özette, Bölüm 7'de ve Bölüm 10'da var. Bölüm 7'de "bağımsız insan doğrulaması değildir" açıkça yazıyor.
    - Görevdeki üç sınırlılık cümlesi Bölüm 7'de birebir yer alıyor.
    - Kafe notu (karar 35) ve market notu (karar 36) özette, Bölüm 5, 9 ve 10'da var.
    - Tanım 1 sonuçları (ofis 19/50, yazılım 20/50) "tanım 1 (iz için)" etiketiyle kalmış.
    - Mutlak yerel yol, "başarılı" ve siyasi terim 0. "ciro" yalnızca "ciro, satış veya talep tahmini değildir" olumsuzlamasında geçiyor.
19. **Kapsam temiz.**
    - Araçlarda ve testlerde fit/predict/sklearn/lightgbm/xgboost araması 0 sonuç verdi; model kurulmamış.
    - `data/firma` ve uzman araması 0 sonuç verdi.
    - Proje kökünde beklenmedik klasör yok.
    - İzlenen dosyalarda diff yok.
    - Adlı dosyaların dokuzu da `git check-ignore` ile git dışı.
20. **Ad temizliği.** Testlerde yalnızca uydurma adlar var ("Ornek ...", "Deneme ...", "Kurgu ..."). Ad taraması model raporu, kod, testler, `models/*.json` ve görev dosyalarında bulgu vermedi. Başlangıçtaki 17 bulgunun hepsi bu değerlendirme dosyasındaydı. Bu turda satır numarasıyla değiştirildiler. Tam ad olmadığı için araca yakalanmayan bir kısmi ad da (kafe no 9) değiştirildi. Son tarama: "AD TARAMASI: TEMİZ".

### Küçük not (engelleyici değil)
- Model raporu özetinde "ulaşmayan ve ertelenmesi önerilenler: Kafe-restoran, Ticari ofis, Yazılım ofisi; ertele önerilenler için kullanıcıya sorulur" yazıyor. Kafe karar 35 ile zaten ertelendiği için kafeye yeniden sorulmaz. Aynı paragrafta "Kafe-restoran: ertelendi" cümlesi olduğu için yanlış anlam doğmuyor, ama ifade sadeleştirilebilir.

## Kapı 5 kontrol listesi (bu adıma uygulanabilen maddeler)
- **pytest geçiyor:** GEÇTİ (390 passed).
- **Dört iş türü için profil var ve değişmemiş:** GEÇTİ (bulgu 16).
- **Sızıntı kontrolü yazılı:** Ön liste GEÇTİ (bulgu 9, tanım 1 ve tanım 2). Mekânsal blok çapraz doğrulama 5.4b'ye ait.
- **Eşikler sonuçlardan önce:** GEÇTİ (bulgu 1-3; 40/50 değişmemiş, seed'ler 980d579'da).
- **Ciro yok, siyasi veri yok, data/firma kullanılmamış:** GEÇTİ (bulgu 18-19).
- **Temel çizgi, ablasyon, zamansal test, skor histogramı:** 5.4b'ye ait; bu adımda uygulanmaz.

## Karar: RED

## Düzeltilecekler (Tur 3)
1. **Ajan notlu satırların hepsi tanım 2 kontrol tablosunda görünmeli.** `kontrol_tablosu_tanim2`, etiketi ne olursa olsun ajan notu dolu her satırı tabloya eklemeli (şu an yazılım no 39 eksik). Tablo başlığındaki satır sayısı açıklaması da buna göre güncellenmeli. Bunu sınayan bir test eklenmeli: notlu bir "uygun" satır, seçilen 10 satırın dışında kalsa bile tabloda görünmeli. Ardından tanım 2 kontrol tablosu yeniden üretilmeli.
2. **Model raporundaki not cümlesi tabloyla tutarlı olmalı.** Bölüm 7'deki "22 satıra ... kontrol tablosunda" cümlesi ve 11.3'teki "Ajan notu yazılan satır" sütunu, düzeltme 1'den sonra tablodaki görünürlükle tutarlı olmalı. Rapor koddan yeniden üretilmeli ve diskteki dosya kod çıktısıyla birebir olmalı.
3. **(Küçük)** Sonuç özetinde kafe-restoran, "ertele önerilenler için kullanıcıya sorulur" listesinden ayrılmalı ("kullanıcı kararıyla ertelendi"). Etiket, eşik, seed ve kural tablosu değişmez. Tanım 1 kontrol tablosu ve yedeği yeniden üretilmez.

## Kullanıcıya bakılacaklar (Tur 3)
1. **Tanım 2 sonuçları eşiğin çok altında:** ticari ofis 12/50, yazılım ofisi 19/50. Kontrol tablosunda 22 ajan notu var (düzeltmeden sonra hepsi görünecek). Bu iki iş türünün ertelenmesi ya da başka bir tanım kararı sizde.
2. **Market tam eşikte (40/50).** Sonuç M4 kontrol kararına, yani Overture marka alanının doğru olduğu varsayımına dayanıyor. Tek bir satır değişirse eşik altına düşer; marka alanı doğrulanmadı.
3. **Yazılım ofisinde güven çok düşük.** Tanım 2'de güven ortancası 0,42, kayıtların %60,9'u 0,5'in altında. Yalnızca güveni 0,5 ve üzeri olan kayıtlar sayılırsa π_lab %2,8'e iner. Kategori gürültüsü yüksek olabilir.

---

# Tur 4 (kesinleştirme + tanım 2, düzeltme 1): Karar KABUL

Denetlenen: `tasks/faz5-yerlesim-a-tanim2-duzeltme1.md` (Tur 3'ün üç maddesi) ve yan etkiler. Kapsam bilerek dar tutuldu: tüm sayılar yeniden hesaplanmadı, yalnızca etiketlerin ve korunan dosyaların değişmediği sınandı.

## Bulgular (kanıtlı)
1. **Madde 1 yapıldı: ajan notlu her satır tabloda.** Tanım 2 kontrol tablosunu makineyle okudum (ad yazdırılmadı):
   - ticari ofis: 48 satır, 10 not, eksik notlu satır yok;
   - yazılım ofisi: 42 satır, 12 not, eksik notlu satır yok. Yazılım no 39 artık tabloda.

   Kullanıcı sütunu her satırda boş. Bölüm açıklamaları dökümü veriyor: "31 şüpheli/uygun değil + 10 seed'li uygun + 1 yalnızca ajan notu nedeniyle gösterilen uygun satır". Ayrıca ek satırın numarası (39) ve "Ajan notu yazılan satır: 12 (hepsi tabloda)" ifadesi yazılı. Yeni test `test_kontrol_tablosu_tanim2_notlu_uygun_satir_seed_disinda_da_gorunur`, uydurma adlarla seed'li 10 satırın dışında kalan notlu bir uygun satırın tabloda göründüğünü ve tüm notların sayıldığını sınıyor; tek başına çalıştırıldığında da geçti.
2. **Madde 2 yapıldı: model raporu tutarlı.** Bölüm 7, 22 notun hepsinin tabloda göründüğünü ve 1 satırın yalnızca notu nedeniyle eklendiğini yazıyor. 11.3 tablosunda iki sütun var: "Ajan notu yazılan satır (hepsi kontrol tablosunda)" 10/12 ve "Kontrol tablosundaki toplam satır" 48/42. Yazılım bölümünde "Yalnızca ajan notu nedeniyle eklenen 'uygun' satırlar (no): 39" yazıyor. Raporu "391 geçti" metniyle bellekte yeniden ürettim. Model raporu, tanım 2 kontrol tablosu ve adlı örnek listesi diskteki dosyalarla birebir aynı.
3. **Madde 3 yapıldı: kafe özet listesinden ayrıldı.** "Ertele önerilenler için kullanıcıya sorulur" listesinde artık yalnızca ticari ofis ve yazılım ofisi var. Kafe için ayrı cümle var: "Kafe-restoran bu listeden ayrıdır ve kullanıcıya sorulmaz: Kafe-restoran ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok". Market notu (karar 36) yerinde duruyor.
4. **Yan etki yok.**
   - Girdi dosyalarının değişiklik zamanları Tur 3'teki gibi; yalnızca üç rapor dosyası ve özet JSON 12:28'de yeniden yazılmış. Değişmeyen girdiler: örnek ve etiket CSV'leri, `etiket_tur1`, kural JSON'u (SHA-256 `8f7a3920…72bac`, Tur 3 ile aynı), kontrol kararı JSON'u, ham JSON.
   - Etiketler kural tablosundan yine birebir üretiliyor; tanım 1 ve tanım 2'de etiket ve kural farkı 0.
   - Son etiketler aynı: market 40/7/3, kafe 36/13/1. Tanım 2'de ofis 12/37/1, yazılım 19/31/0.
   - Seed 20261213 ile seçilen 10 uygun satır aynı.
5. **Korunan dosyalar değişmemiş.**
   - Tanım 1 kontrol tablosu ve yedeği: SHA-256 değerinin ikisi de `bac9fd3c67de9f0f763cff74dc62edd8397d8b4efa4edbf8b3666df764f21635`.
   - 6 endeks parquet'i: SHA-256 değerleri Tur 3 ile aynı.
   - 4 profil, `models/agirliklar.json` ve `reports/endeks-ilk20-ilceler-istanbul.md`: `git hash-object` HEAD ile aynı.
6. **pytest geçiyor:** 391 passed (390 + 1 yeni test).
7. **Ad taraması:** "AD TARAMASI: TEMİZ (bulgu yok)". Commit yapılmamış, HEAD hâlâ fb534e5.

## Karar: KABUL
Tur 3'ün üç düzeltmesi yapılmış ve doğrulanmış. Etiketlerde, seed'lerde, kural tablosunda, kontrol kararlarında ve korunan dosyalarda değişiklik yok.

## Kullanıcıya bakılacaklar (Tur 4)
1. Tanım 2 kontrol tablosu (git dışı): ticari ofis 12/50, yazılım ofisi 19/50 eşiğin çok altında. 22 ajan notunun hepsi artık tabloda; bu iki iş türü için ertele mi, başka tanım mı kararı sizde.
2. Market tam eşikte (40/50). Sonuç, doğrulanmamış Overture marka alanına (M4) dayanıyor.
3. Yazılım ofisinde güven düşük (ortanca 0,42). Yalnızca güveni 0,5 ve üzeri olan kayıtlarla π_lab %2,8'e iner.
