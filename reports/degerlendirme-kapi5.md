Görsel paket: KABUL (Tur 2)
Kapı 5 ön değerlendirmesi: KULLANICIYA SUNULMAYA HAZIR (bu belge öneridir; kapıyı yalnızca kullanıcı geçirir)

# Tur 2: görsel paketin yeniden denetimi ve güncel madde tablosu

Tarih: 2026-12-16. HEAD 11c0724. Denetlenen: görsel paketin 6 dosyası (commit edilmemiş). Tur 1 metni aşağıda değiştirilmeden duruyor.

**Özet:** Tur 1'deki iki RED nedeni giderildi. Engelleyen bulgu yok. Ayrışma haritasında A8 hücresi yalnızca siyah bir nokta olarak görünüyor; yeri belli olduğu için not olarak yazıldı.

## Tur 1 maddeleri

| Madde | Durum | Kanıt |
|---|---|---|
| 1. Haritada örtülen hücreler | GİDERİLDİ | İki PNG'yi açtım. Mahalle market 2-7 artık yakın planda tek tek seçiliyor. 80 hücrenin her birinin etiketi ve çizgi ucu tablodaki hücreye gidiyor (çizim sırasında koddan yakalayıp kendi listemle eşleştirdim) |
| 2. Karar 29 cümlesi | GİDERİLDİ | `reports/kapi5-ilk10-istanbul.md` Notlar: önerilen metin birebir var, eski cümle yok. `tasks/kararlar-faz5.md` değişmedi |

## Doğrulananlar

| Kontrol | Sonuç |
|---|---|
| Tablolar (60 + 20 satır) | Sıra, ilçe, koordinat, aralık, bileşen adı ve değeri, yüzdelikler, kapsam uyarısı, uydu bağlantısı: 0 fark. Tur 1'deki sayılarla aynı |
| Rakip sayısı sütunu | 30 market satırı ve A/B'nin 20 satırı `features/h3_ozellikler_istanbul.parquet` ile aynı: 0 fark. "Gerçekten mi yok, veri mi eksik, bilinmiyor" notu her tabloda var |
| Özetler | 60 giriş, 49 hücre, 41 / 5 / 3; ayrışma 2.557 ve 1.060 |
| İlçe adları | Türkçe yazım; aksansız hâlleri ilçe koduyla eşleşiyor |
| Yeniden üretim | Aracı geçici klasörde çalıştırdım: rapor ve iki PNG bayt bayt aynı |
| Çakışma denetimi | Testte kasıtlı örnekler var: hücre içindeki, hücreyi saran ve kısmen binen kutu yakalanıyor; yer yoksa RuntimeError. Ayrıca yerleştiriciyi bozup etiketleri hücre üstüne koydum: çizim sonrası denetim RuntimeError verdi, PNG yazılmadı |
| pytest | **761 passed**, 161,41 sn |
| Ad taraması | TEMİZ |
| Korunan dosyalar | `git diff HEAD` boş. Git dışı endeks, model ve özellik dosyaları dahil 14 dosya dondurulmuş SHA-256 değerleriyle aynı (`tools/ileriye_kayit.py --dogrula`: TAMAM) |

## Tek kalan hücreler (genel görünüm, büyüterek baktım)
- **Mahalle market 1 ve 9, indirim 7, süpermarket 9:** küçük ama turuncu dolgusu görünüyor, etiketi bitişik. Yeterli.
- **A8 (Maltepe):** hücre yaklaşık 2 piksel. Çerçevesi ve çizgisi mavi dolguyu kapatıyor; ilçe sınırının üstünde siyah bir nokta gibi duruyor. Engel saymadım:
  - Etiket hücreyi örtmüyor ve çizginin ucu doğru yeri gösteriyor.
  - Başka hücreyle karışmıyor; Tur 1'deki sorun hangi numaranın hangi hücre olduğunun okunmamasıydı.
  - Hücrenin kendisi zaten uydu bağlantısından incelenecek; tabloda koordinatı var.

## Engellemeyen notlar
1. `reports/veri-kapi5-gorsel.md` "her numaralı hücre tek tek görüldü" diyor; A8 için bu fazla iddialı. Tek kalan hücrelere de yakın plan eklenirse sorun tümüyle kalkar.
2. Aynı raporun "Girdi dosyaları" bölümünde `features/h3_ozellikler_istanbul.parquet` ve ilçe adlarının alındığı sınır dosyası yok; ikisi de yalnızca sonraki bölümlerde geçiyor.
3. "Çizim sonrası çakışmada PNG yazılmaz" yolunun kendi testi yok; çalıştığını ben elle doğruladım.

## Güncel Kapı 5 madde tablosu

| # | Madde | Durum | Tur 1'den fark |
|---|---|---|---|
| 1 | pytest geçiyor | GEÇTİ | 761 passed |
| 2 | Dört profil, "varsayılan" işareti | GEÇTİ | - |
| 3 | Mekânsal blok doğrulama, sızıntı | KISMEN (yalnızca market) | - |
| 4 | Rastgele, yalnızca-nüfus, ablasyon | KISMEN (yalnızca market) | - |
| 5 | Zamansal test ya da gerekçe ve başlamış ileriye dönük kayıt | **GEÇTİ** | Test "yapılamadı", gerekçesi `reports/geriye-test.md` Bölüm 5.2. Kayıt KABUL aldı ve 11c0724 ile commit edildi; 14 dosya doğrulandı |
| 6 | Eşikler sonuçlardan önce | GEÇTİ | - |
| 7 | Histogram, dar aralık | KISMEN | Şehir genelinde yayılıyor; ilk 10'un ham farkı çok küçük |
| 8 | Kararlar yazılı, 174 test | GEÇTİ | - |
| 9 | Ciro, siyasi veri, data/firma yok | GEÇTİ | - |
| 10 | İlk 10 ve ayrışan hücreler | KULLANICI (açık) | Paket bakılmaya hazır |

3, 4 ve 7 için yapılacak yeni bir iş yok; bunlar kullanıcının bilerek kabul edeceği sınırlardır. Kapı sorusu Tur 1'deki "Kullanıcıya dürüstçe söylenmesi gerekenler" metniyle sorulmalı: testler yapıldı, ama endeksin işe yaradığını göstermedi.

## Kapıdan önce kalanlar
1. Görsel paketin commit edilmesi (yönetici).
2. Kullanıcının hücrelere bakması (madde 10).
3. Kullanıcının madde 3 ve 4'ün yalnızca market için karşılandığını açıkça kabul etmesi.

## Kullanıcıya bakılacaklar
1. Uydu bağlantılarından hücreler; özellikle mahalle market 1 (Esenyurt, aralık 1-13), A8 (Maltepe) ve B grubu (Kadıköy, Beşiktaş, Bakırköy; 20-49 rakip). Endeksin bu yoğun yerleri rakip çokluğu nedeniyle geriye itmesi istediğiniz davranış mı?
2. Endeksi "doğrulanmamış, göreli bir ön eleme aracı" olarak uygulamaya taşımayı ve 3-4. maddelerin yalnızca market için karşılanmasını kabul ediyor musunuz?
3. Uygulamaya girecek karar 29 cümlesi de paketteki yeni metinle güncellensin mi? Öneri: evet.

---

# Tur 1 (2026-12-16): önceki denetim, değiştirilmeden korunmuştur

Görsel paket: RED
Kapı 5 ön değerlendirmesi: HENÜZ GEÇMEYE HAZIR DEĞİL (bu belge öneridir; kapıyı yalnızca kullanıcı geçirir)

# Kapı 5 ön denetimi, Tur 1

Tarih: 2026-12-16. HEAD 9a8c938. Denetlenen: görsel paket (6 dosya, commit edilmemiş) ve `tasks/kapi-kontrol-listesi.md` "Kapı 5".
Yöntem: sayıları `tools/kapi5_gorsel.py` kullanmadan, kendi kodumla parquet dosyalarından yeniden ürettim. Hiçbir proje dosyası değişmedi. `data/firma/` yalnızca listelendi (boş); 2026-10-21 arşivi açılmadı.

**Özet:** Paketteki bütün sayılar doğru. RED'in iki nedeni haritanın bir panelinde hücrelerin görünmemesi ve bir cümlenin artık yanlış olmasıdır. Kapıyı bugün durduran ikinci konu, ileriye dönük kaydın henüz KABUL almamış ve commit edilmemiş olmasıdır.

# A. Görsel paket

## Düzeltilecekler (RED nedenleri)
1. **Mahalle market panelinde ilk 10'un altı hücresi görünmüyor** (`reports/kapi5-ilk10-istanbul.png`, sağ üst).
   - Güngören'deki 2-7. sıraların hücreleri "4" etiketinin altında kalıyor; yalnızca 5'in küçük bir kenarı seçiliyor.
   - "6" ve "7" etiketleri hücrelerinden kilometrelerce uzakta. 7'nin çizgisi 6 etiketinin arkasından geçtiği için hangi çizginin hangi hücreye gittiği okunmuyor.
   - Kapı maddesi "harita üzerinde mantığı" olduğundan bu panel işini görmüyor. `reports/veri-kapi5-gorsel.md` içindeki "etiketler okunur, çakışma yok" cümlesi bu panel için yanlış.
   - İstenen: etiketler hiçbir hedef hücreyi örtmesin. Dağınık listelerde küme için ek yakın plan paneli de olur. Rapordaki cümle düzeltilsin.
2. **"İş türüne özgü ayrışma Adım 5.4 yerleşim modelinden gelecek (karar 29)" cümlesi bugün yanıltıcı** (`reports/kapi5-ilk10-istanbul.md` satır 21).
   - 5.4 bitti; kafe, ofis ve yazılım için model kurulmadı (karar 35, 37, 40). Aynı dosyanın ayrışma bölümü de bunu söylüyor; dosya kendisiyle çelişiyor.
   - Market modeli de bu soruyu sınayamadı (`reports/model-faz5-yerlesim.md`, zorunlu ifade 3).
   - Pakette şöyle yazılmalı: "Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın (karar 29). Bu üç tür için yerleşim modeli kurulmadı (karar 35, 37, 40); iş türüne özgü ayrışma Faz 5'te sınanamadı."
   - `tasks/kararlar-faz5.md` değiştirilmesin. Karar 29 aynı cümleyi uygulamaya da koyduğu için güncelleme kullanıcıya sorulmalı.

## Doğrulananlar

| Kontrol | Sonuç |
|---|---|
| İlk 10 (6 liste, 60 satır) | Sıra, ilçe, koordinat, p5-p95 aralığı, üç bileşen değeri ve bağlantı: 0 fark. `endeks` azalan sırası `sira` ile aynı listeyi veriyor |
| İlçe dağılımı | 6 satırın 6'sı aynı; ilçe kodu `hucre_ilce_istanbul.parquet` ile de aynı |
| Ortak hücreler | 60 giriş, 49 hücre; 41 / 5 / 3 |
| Ayrışma | 2.557 aday, ikisinde de ilk %10'da 1.060; A1-A10 ve B1-B10 satırlarında 0 fark |
| Uydu bağlantıları | 80 bağlantının hepsinde merkez, hücrenin H3 merkeziyle aynı (4 ondalık); biçim doğru; site açılmadı |
| Diğer paneller ve ayrışma haritası | Numaralar tabloyla uyumlu. A panelinde hücreler küçük, ama çizgiler ayırt ediliyor |
| Yön iddiası | Pakette yok |
| Yasaklar | Ciro yalnızca "değildir" bağlamında; işletme adı, mutlak yol, OSM verisi ve siyasi veri yok; ad taraması TEMİZ |

## Engelleyici olmayan öneri
Ayrışmanın nedeni büyük ölçüde rakip bileşeninde görünüyor; pakete rakip sayısı sütunu eklenirse kullanıcı neye baktığını anlar (`ham_rakip` dosyada hazır):
- A grubunun 10 hücresinde 10 dakikalık yürüme alanında mahalle market rakibi **0**.
- B grubunda (Kadıköy, Beşiktaş, Bakırköy) bu sayı **20-49**.
- Bu bir gözlemdir. A grubunda rakibin gerçekten mi olmadığı, yoksa verinin mi eksik olduğu bilinmiyor.

# B. Kapı 5 maddeleri

Liste **kanıt ölçütüdür, başarı ölçütü değildir**: "kullanılmış, var, yazılı" der. Hiçbir madde modelin nüfusu geçmesini ya da yaya akışında 0,4'e ulaşılmasını istemez. Kapının geçilmesi endeksin doğrulandığı anlamına gelmez.

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | pytest geçiyor | GEÇTİ | `.venv/Scripts/python.exe -I -m pytest -q`: **746 passed**, 166,84 sn |
| 2 | Dört profil; gerekçesiz ağırlıklar "varsayılan" | GEÇTİ | `models/profiller/` altında 4 dosya. Market: 5 bileşen `gerekceli`, durum `onayli`. Kafe 6, ofis 6, yazılım 7 bileşenin hepsi `varsayilan`, durum `gecici_onay`. "Gerekçeli" ağırlıklar da kalibre edilmedi |
| 3 | Mekânsal blok doğrulama; kendi işletmesi özelliklerde yok | KISMEN (yalnızca market) | 105 blok, 5 katlama; birden çok katlamaya düşen blok 0 (kendi sayımım). `rakip` ve `cekim` modelden çıkarıldı, `poi` sayımından kendi kategorisi düşüldü (`reports/model-faz5-yerlesim.md` Bölüm 3; hücrenin bütün kendi POI'leri çıkarılmış hâli Bölüm 8.3). Kafe, ofis, yazılım: model yok |
| 4 | Rastgele, yalnızca-nüfus ve ablasyon | KISMEN (yalnızca market) | Aynı rapor Bölüm 5.1 ve 6. Kendi hesabım: model 0,3695; yalnızca-nüfus 0,3658; yalnızca-merkezilik 0,341; PR-AUC model 0,7655, nüfus 0,7674. Raporla aynı |
| 5 | Zamansal test ya da "yapılamadı" gerekçesi ve başlamış ileriye dönük kayıt | KISMEN, **denetimde** | Gerekçe yazılı: `reports/geriye-test.md` Bölüm 5.2. Kayıt dosyası diskte, 14 dosya, `--dogrula` TAMAM; ama ilk denetimi RED, düzeltmesi ayrı denetimde ve commit edilmedi |
| 6 | Eşikler sonuçlardan önce | GEÇTİ | `git log`: eşikler 2fbe531 (10 Aralık 18:36) ve 7ac7d2e (18:45), sonra değişmedi. Model sonucu 4c97882 (15 Aralık 13:16), yaya akışı sonucu 9a8c938 (16 Aralık 07:05). Not: endeksin kendisi (2c0f5c4, 039c3d1) eşiklerden önce üretildi; eşikler endeks üretimine değil, 5.4 ve 5.6 testlerine ait |
| 7 | Histogram var; skorlar dar aralıkta toplanmıyor | KISMEN | Histogram: 6 endeks ve 1 model PNG'si var. Dağılım aşağıda; listede sayısal sınır yok |
| 8 | Kararlar yazılı; 174 test geçiyor | GEÇTİ | OSM karar 1, sınır 2, çözünürlük 3, ücretli kaynak 4, ağırlık 5 ve 11. Faz 5 öncesi testlerin hiçbiri silinmedi: 158 test işlevinin hepsi duruyor; `tests/` farkı 5.224 ekleme, 0 silme |
| 9 | Ciro, siyasi veri, data/firma yok | GEÇTİ | 2026-11-18 POI dosyasında siyasi kategori 0; profil ve model dosyalarında siyasi değişken yok; `data/firma/` boş ve git dışı, kodda yalnızca yasak yol olarak geçiyor |
| 10 | İlk 10 ve ayrışan hücreler | KULLANICI | Paket düzeltilince bakılacak (Bölüm A) |

## Madde 7: dağılım (kendi hesabım)
`endeks` sütunu yüzdeliktir, histogramı tanım gereği düzdür ve bu maddeye kanıt olmaz. Bilgi ham skordadır.

| Endeks | Ham skor p5 - p95 | p95 - p5'in tüm aralığa oranı | En dolu 1/20 kutu | İlk 10'un ham farkı |
|---|---|---|---|---|
| Market, indirim | 0,139 - 0,852 | 0,87 | %6,5 | 0,0038 |
| Market, süpermarket | 0,144 - 0,845 | 0,84 | %6,9 | 0,0065 |
| Market, mahalle market | 0,174 - 0,779 | 0,78 | %8,8 | 0,0150 |
| Kafe-restoran | 0,208 - 0,902 | 0,89 | %11,1 | 0,0018 |
| Ticari ofis | 0,257 - 0,900 | 0,85 | %10,9 | 0,0033 |
| Yazılım ofisi | 0,298 - 0,893 | 0,84 | %16,6 | 0,0026 |

- **Bütün şehirde:** endeks skorları yayılıyor, dar değil.
- **Listenin tepesinde:** ilk 10'un farkı binde 2 ile binde 15. Birinci ile onuncu arasındaki fark kesin sıra gibi okunmamalı; sıra aralığıyla verilmeli.
- **Market modeli:** hücrelerin yaklaşık yarısı (%51) 0,05'in altında toplanıyor. Uygulamada kullanılmıyor (karar 39).

## Kullanıcıya dürüstçe söylenmesi gerekenler
Kapı sorusu şu metinle sorulmalı:

> "Faz 5'in istenen testleri yapıldı ya da neden yapılamadığı yazıldı. Testler endeksin işe yaradığını göstermedi. Altı endeksin hiçbiri yaya akışı eşiğini (0,4) geçmedi. Market modeli yalnızca nüfusa bakan sıralamadan ayırt edilemedi. Kafe, ofis ve yazılım için model yok; yalnızca ağırlıkları varsayılan endeks var. Kapıyı geçirmek, endeksi doğrulanmamış, göreli bir ön eleme aracı olarak uygulamaya taşımak demektir."

Dayanak sayılar (yaya akışı ve nüfus değerlerini kendim yeniden hesapladım):
- **Yaya akışı (244 istasyon birimi):** indirim 0,1652; süpermarket 0,1133; mahalle market 0,0873; kafe 0,3926; ofis 0,3642; yazılım 0,3524. Yalnızca nüfus 0,2622; toplam POI sayısı 0,4096. Hiçbir endeks bu iki basit ölçüden ayırt edilebilir biçimde yüksek değil; süpermarket ve mahalle market nüfustan da düşük (`reports/geriye-test.md`). Kafe, ofis ve yazılımda belirsizlik aralığı 0,4'ü içeriyor.
- **Nüfusa yakınlık:** 18.071 hücrede altı endeksin nüfusla sıra uyumu 0,94-0,98. İlk %10'da ortaklık daha düşük: %45-71.
- **Yeni bilgi, raporlarda bulamadım:** uygulamada kullanılacak market endeksi mevcut marketleri yalnızca nüfustan daha az yakalıyor. İlk %10 isabeti indirim 0,348; süpermarket 0,338; mahalle market 0,286; yalnızca nüfus 0,366. Endeks rakip yoğunluğunu bilerek cezalandırdığı ve etiket bütün biçimleri birlikte saydığı için bu tek başına hata kanıtı değildir; üstünlük kanıtı olmadığını gösterir.
- Not: market sonuçları kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## Kapıdan önce bitmesi gerekenler (engelleyici)
1. İleriye dönük kayıt KABUL almalı ve commit edilmeli (madde 5).
2. Görsel paket iki düzeltmeyle yeniden denetlenmeli, commit edilmeli ve kullanıcı hücrelere bakmalı (madde 10).
3. Kullanıcı madde 3 ve 4'ün yalnızca market için karşılandığını açıkça kabul etmeli. Dayanak karar 35, 37 ve 40; ama kapı listesi bu istisnayı yazmıyor.

## Kapı 5'ten sonraya kalan işler (engelleyici değil)
| İş | Durum |
|---|---|
| Spor salonu (karar 45) | Başlamadı; önce yalnızca endeks, ağırlıklar kullanıcı onayına gelecek (`tasks/faz6-gorevler.md` 6.2b) |
| Yaş katmanı 20-34 (karar 45) | Başlamadı; önce ilçe içi ölçüm (6.2c) |
| Overture Aralık 2026 arşivi (karar 41) | `data/KUNYE.md`'de kaydı yok; sürüm yayımlanınca indirilecek |
| `CLAUDE.md` kapsam satırı | Hâlâ "dört iş türü"; karar 45 beşincisini ekliyor. Yalnızca kullanıcı onayıyla değişir |
| `README.md` | Durum tablosu Faz 4'te bitiyor. Ayrıca "denetimli makine öğrenmesi yapmaz" cümlesi 5.4b'den sonra yanlış; kapsam yalnızca İstanbul marketi diyor |
| Üç profilin ağırlıkları | Hâlâ geçici onaylı (karar 11) |

## Kullanıcıya bakılacaklar
1. Düzeltilmiş paketteki hücreler, özellikle mahalle market 1. sıra (Esenyurt; aralık 1-13) ve B grubu (Kadıköy, Beşiktaş çarşıları): endeksin bu yoğun yerleri rakip çokluğu nedeniyle geriye itmesi istediğiniz davranış mı?
2. Yukarıdaki sonuçlarla endeksi "doğrulanmamış ön eleme aracı" olarak uygulamaya taşımayı ve madde 3-4'ün yalnızca market için karşılanmasını kabul ediyor musunuz?
3. Karar 29'daki cümle "bu üç tür için model kurulmadı, ayrışma sınanamadı" biçiminde güncellensin mi? Öneri: evet; mevcut cümle uygulamada da yanlış beklenti verir.
