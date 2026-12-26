# Sanayi alanı ölçütünün sınaması (karar 62, seçenek B'nin ilk adımı)

Tarih: 2026-12-25. Görev ve ölçüt: `tasks/faz6-sanayi-olcut-sinama.md` (commit e354788; sonuçlar görülmeden sabitlendi). Görüntüye bakan yapay zekâdır: **Claude'un vekil kontrolü; insan kontrolü değil.** Uygulama, sıra, skor, ağırlık, eşik ve tanım değişmedi. Kapı 6 geçmiş sayılmaz.

## Özet

1. İki şehirde beş iş türünün ilk 10'larından gelen 63 bölge sınandı (ölçütün türetildiği 2 bölge sayılmadı).
2. Ana sayımda (yalnızca "sanayi"): 7 yakalandı, 6 kaçtı, 2 yanlış alarm, 48 doğru boş.
3. İkinci sayımda ("karışık" da sanayi): 9 yakalandı, 14 kaçtı, 0 yanlış alarm, 40 doğru boş.
4. Yani işaret konan yerlerde çoğunlukla sanayi var, ama sanayi alanlarının büyük bir bölümü işaretsiz kalıyor.
5. Kaçanlar arasında Sakarya market 3. sırası (2-3) ile Sakarya spor salonu 2. (1-2) ve 3. (3-7) sırası var.
6. Sakarya market ilk 10'unun 9'u "sanayi" (ölçütün iki bölgesi dahil); spor salonunda ilk 3'ün üçü de, ama 3. sıra (3-7) 2'ye 1 ve düşük eminlikle etiketlendi, bu sonuç zayıf.
7. Sınırlılık: 10 m çözünürlüklü görüntü, yapay zekâ bakışı, küçük sayılar; başarı eşiği onaylanmadığı için sonuç hükme bağlanmadı.
8. Öneri: bu ölçütle ekrana uyarı eklememek; her ekrandaki genel not kalsın.

## 1. Küme, etiketler, yeterlik

Kurallar görev dosyasının 1-5. bölümlerindeki gibidir: bayrak = sanayi türü kayıt en az 3 ve payı şehir eşiğinde ya da üstünde; sıra 1-10, iki şehir, beş iş türü, tekrar eden bölge bir kez; Sentinel-2 görüntüsünde kör etiket; A ve B uyuşmazsa C ile çoğunluk.

| şehir | pay eşiği | eşiğin hesaplandığı bölge (en az 5 kayıt) | sınanan bölge |
|---|---|---|---|
| İstanbul | 0,1111 | 1.685 | 31 |
| Sakarya | 0,1333 | 482 | 32 |

**Görev dosyasındaki tarihli notlar (1-5. bölümler değişmedi):**

- 2026-12-25, etiketler ve bayrak sonuçları görülmeden: bölüm 2'deki dosya yolu İstanbul için yoktur. İstanbul'da projenin kuralı (`tools/sehir.py`) gereği `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` kullanıldı; bu sürümün tek İstanbul places dosyasıdır. Ölçüt ve eşik kuralı aynıdır.
- 2026-12-25: `basic_category` alanı kayıtların yaklaşık %3'ünde boştur. "Bütün kayıtlar" kuralı gereği bunlar paydada sayılır, sanayi sayılmaz.
- 2026-12-25, etiketler görülmeden: "bulutsuz" tanımı görüntü hazırlanırken konuldu: pencerede Sentinel-2 SCL 3/8/9/10 payı en fazla %0,5 ve boş veri yok. 65 görüntü, 2026-09-05 ile 2026-09-25 arası; en yüksek pay %0,33.
- 2026-12-25, bayraklar görülmeden: iki etiketleyici 65 görüntünün 60'ında uyuştu. Üçüncü kör bakışa uyuşmayan 5 görüntü, hangisinin uyuşmadığı belli olmasın diye 5 başka görüntüyle birlikte verildi; bu 5 ek görüntünün üçüncü etiketi sayıma girmez.

**Yeterlik denemesi (bölüm 4): sağlandı.** A ve B, ölçütün türetildiği iki bölgenin ikisine de "sanayi" dedi.

**Tasarım bölgeleri (sayıma girmez):**

| bölge | iş türü ve sıra (aralık) | sanayi kayıt / bütün kayıt | etiket | bayrak |
|---|---|---|---|---|
| Sakarya, Hendek | market 1 (1-1); spor salonu 1 (1-2) | 11/21 | sanayi | var |
| Sakarya, Akyazı | market 2 (2-3) | 6/15 | sanayi | var |

**Etiketleyici uyumu:** 65 görüntüde 60/65 aynı (Cohen kappa 0,86); sınanan 63'te 58/63 (kappa 0,85).
Uyuşmayan 5 görüntünün hepsi C ile çoğunluğa bağlandı; belirsiz sayısı 0. C'ye verilen 5 ek görüntüde (005, 015, 030, 045, 060) C'nin etiketi A ve B ile 5/5 aynı; bunlar sayıma girmedi, yalnızca tutarlılık bilgisidir.

| A \ B | sanayi | karışık | değil |
|---|---|---|---|
| sanayi | 14 | 0 | 0 |
| karışık | 1 | 8 | 3 |
| değil | 0 | 1 | 38 |

## 2. Sayılar

### Ana sayım (sanayi = sanayi; sanayi değil = karışık ve değil)

| grup | bölge | yakalanan | kaçan | yanlış alarm | doğru boş | belirsiz | sanayilerin yakalanan payı | bayraklıların sanayi olan payı | sanayi olmayanlarda yanlış alarm |
|---|---|---|---|---|---|---|---|---|---|
| Toplam | 63 | 7 | 6 | 2 | 48 | 0 | 7/13 | 7/9 | 2/50 |
| İstanbul | 31 | 1 | 2 | 1 | 27 | 0 | 1/3 | 1/2 | 1/28 |
| Sakarya | 32 | 6 | 4 | 1 | 21 | 0 | 6/10 | 6/7 | 1/22 |
| Toplam, Arifiye'siz | 62 | 7 | 5 | 2 | 48 | 0 | 7/12 | 7/9 | 2/50 |
| Sakarya, Arifiye'siz | 31 | 6 | 3 | 1 | 21 | 0 | 6/9 | 6/7 | 1/22 |

### İkinci sayım (sanayi = sanayi ve karışık)

| grup | bölge | yakalanan | kaçan | yanlış alarm | doğru boş | belirsiz | sanayilerin yakalanan payı | bayraklıların sanayi olan payı | sanayi olmayanlarda yanlış alarm |
|---|---|---|---|---|---|---|---|---|---|
| Toplam | 63 | 9 | 14 | 0 | 40 | 0 | 9/23 | 9/9 | 0/40 |
| İstanbul | 31 | 2 | 6 | 0 | 23 | 0 | 2/8 | 2/2 | 0/23 |
| Sakarya | 32 | 7 | 8 | 0 | 17 | 0 | 7/15 | 7/7 | 0/17 |
| Toplam, Arifiye'siz | 62 | 9 | 13 | 0 | 40 | 0 | 9/22 | 9/9 | 0/40 |
| Sakarya, Arifiye'siz | 31 | 7 | 7 | 0 | 17 | 0 | 7/14 | 7/7 | 0/17 |

Sayılar küçüktür: İstanbul'un ana sayımında 3 sanayi ve 2 bayraklı bölge vardır; tek bir bölgenin etiketi değişse oran çok oynar. "Arifiye" burada Sakarya market 3. sırasındaki (2-3) bölgedir.

### Kaçanların kayıt durumu

| sayım | grup | kaçan | hiç kayıt yok | bütün kayıt < 3 | sanayi türü kayıt 0 | sanayi türü kayıt < 3 (0 dahil) | sanayi kaydı >= 3 ama payı eşiğin altında |
|---|---|---|---|---|---|---|---|
| ana | Toplam | 6 | 0 | 0 | 1 | 2 | 4 |
| ana | İstanbul | 2 | 0 | 0 | 0 | 0 | 2 |
| ana | Sakarya | 4 | 0 | 0 | 1 | 2 | 2 |
| ikinci | Toplam | 14 | 0 | 0 | 1 | 2 | 12 |
| ikinci | İstanbul | 6 | 0 | 0 | 0 | 0 | 6 |
| ikinci | Sakarya | 8 | 0 | 0 | 1 | 2 | 6 |

### İlk 10'daki sanayi bölgesi sayısı (iş türüne göre)

| şehir | iş türü | ana, tasarım dahil | ana, tasarım hariç | ikinci, tasarım dahil | ikinci, tasarım hariç |
|---|---|---|---|---|---|
| İstanbul | market | 1/10 | 1/10 | 5/10 | 5/10 |
| İstanbul | kafe-restoran | 0/10 | 0/10 | 0/10 | 0/10 |
| İstanbul | ticari ofis | 0/10 | 0/10 | 0/10 | 0/10 |
| İstanbul | yazılım ofisi | 0/10 | 0/10 | 0/10 | 0/10 |
| İstanbul | spor salonu | 2/10 | 2/10 | 5/10 | 5/10 |
| Sakarya | market | 9/10 | 7/8 | 9/10 | 7/8 |
| Sakarya | kafe-restoran | 0/10 | 0/10 | 0/10 | 0/10 |
| Sakarya | ticari ofis | 0/10 | 0/10 | 3/10 | 3/10 |
| Sakarya | yazılım ofisi | 0/10 | 0/10 | 3/10 | 3/10 |
| Sakarya | spor salonu | 4/10 | 3/9 | 4/10 | 3/9 |

Aynı bölge birden çok iş türünde sayılabilir. Bu sayılar etikettir, bayrak değildir.

### 8 yerleşim gözlemiyle uyum

`reports/kapi6-bolgeler.md` listesinde sanayi denmeyen 8 bölge (önceki gözlem de Claude'un vekil kontrolüdür):

| bölge (listedeki no) | ilçe | kör etiket | bayrak |
|---|---|---|---|
| İstanbul 1 | Güngören | değil | yok |
| İstanbul 2 | Fatih | değil | yok |
| İstanbul 3 | Kadıköy | değil | yok |
| İstanbul 4 | Küçükçekmece | karışık | yok |
| İstanbul 5 | Güngören | değil | yok |
| Sakarya 2 | Adapazarı | değil | yok |
| Sakarya 4 | Adapazarı | değil | yok |
| Sakarya 5 | Adapazarı | değil | yok |

7/8 "değil", 1/8 "karışık", 0/8 "sanayi"; bayrak 8 bölgenin hiçbirinde yok.

## 3. Bölge listesi

Sanayi ya da karışık etiketli ya da bayraklı bütün sınanan bölgeler (iki sayımın yakalanan, kaçan ve yanlış alarm bölgeleri). Sıra aralığı yalnızca ağırlık belirsizliğini gösterir.

| ana sayımda | ikinci sayımda | ilçe | iş türü ve sıra (aralık) | sanayi kayıt / bütün kayıt | etiket | etiketleyicinin gerekçesi |
|---|---|---|---|---|---|---|
| yakalanan | yakalanan | İstanbul, Esenyurt | market 7 (1-47) | 35/120 | sanayi | Orta-büyük parlak ve mavi çatılı fabrika dokusu |
| yakalanan | yakalanan | Sakarya, Arifiye | market 4 (4-4) | 8/43 | sanayi | Çok büyük fabrika çatıları ve düzenli sanayi parselleri |
| yakalanan | yakalanan | Sakarya, Erenler | market 8 (6-10) | 6/26 | sanayi | Yapıların çoğu büyük depo ve fabrika, kalanı nehir ve yeşil |
| yakalanan | yakalanan | Sakarya, Erenler | market 9 (8-10) | 3/15 | sanayi | Yapıların çoğu büyük beyaz çatılı depo, kalanı tarla |
| yakalanan | yakalanan | Sakarya, Geyve | market 10 (9-10) | 4/18 | sanayi | Doğuda büyük fabrika yerleşkesi, batısı orman |
| yakalanan | yakalanan | Sakarya, Hendek | market 5 (5-5) | 6/10 | sanayi | Büyük fabrika çatıları, doğusu boş tarla |
| yakalanan | yakalanan | Sakarya, Söğütlü | market 6 (6-8) | 8/15 | sanayi | Büyük parlak çatılı fabrika blokları, konut yok |
| kaçan | kaçan | İstanbul, Bayrampaşa | spor salonu 6 (3-12) | 17/377 | sanayi | Batıda büyük çatılı fabrikalar, kalanı kavşak ve yeşil alan |
| kaçan | kaçan | İstanbul, Zeytinburnu | spor salonu 2 (2-3) | 85/814 | sanayi | Bitişik büyük gri ve beyaz çatılar, güneyde az konut bloğu |
| kaçan | kaçan | Sakarya, Adapazarı | spor salonu 10 (8-36) | 12/173 | sanayi | Düzenli sıralı atölye tipi parlak çatılar, kenarda konut ve tarla |
| kaçan | kaçan | Sakarya, Arifiye | market 3 (2-3) | 4/40 | sanayi | Bitişik büyük fabrika ve depo parselleri, güneyi tarla |
| kaçan | kaçan | Sakarya, Arifiye | spor salonu 3 (3-7) | 2/25 | sanayi (çoğunluk) | Çoğu orman, az sayıdaki yapının çoğu büyük çatılı |
| kaçan | kaçan | Sakarya, Arifiye | spor salonu 2 (1-2) | 0/57 | sanayi | Batıda fabrika, güneyde uzun depo çatıları, arada dar konut şeridi |
| yanlış alarm | yakalanan | İstanbul, Zeytinburnu | market 9 (4-12) | 67/378 | karışık | Doğuda atölye sıraları ve büyük çatılar, batıda konut ve bloklar |
| yanlış alarm | yakalanan | Sakarya, Adapazarı | ticari ofis 9 (8-11) | 5/34 | karışık (çoğunluk) | Güneybatıda atölye tipi çatılar, güneyde konut, kuzeyde tarla |
| doğru boş | kaçan | İstanbul, Bahçelievler | spor salonu 4 (3-7) | 52/647 | karışık | Ortada uzun büyük beyaz çatılar, doğuda sık konut |
| doğru boş | kaçan | İstanbul, Bağcılar | market 5 (5-8); spor salonu 5 (4-8) | 40/537 | karışık | Kuzeybatıda büyük depo çatıları, güney ve doğuda konut |
| doğru boş | kaçan | İstanbul, Küçükçekmece | market 6 (5-9); spor salonu 1 (1-2) | 17/365 | karışık | Yol boyunda orta-büyük çatılar, batıda konut, doğuda yüksek bloklar |
| doğru boş | kaçan | İstanbul, Küçükçekmece | market 3 (3-6) | 41/422 | karışık | Yol boyunda büyük çatılar, batı ve doğuda konut |
| doğru boş | kaçan | Sakarya, Erenler | ticari ofis 10 (9-11); yazılım ofisi 6 (6-6) | 20/352 | karışık | Batıda atölye tipi parlak çatılar, doğuda konut ve kamu |
| doğru boş | kaçan | Sakarya, Serdivan | yazılım ofisi 7 (7-10) | 5/579 | karışık | Doğuda parlak çatı kümesi ve geniş beton alan, kuzeyde konut |
| doğru boş | kaçan | Sakarya, Serdivan | yazılım ofisi 8 (7-9) | 8/469 | karışık (çoğunluk) | Güneybatı ve ortada parlak çatı kümeleri, çoğunluk konut |
| doğru boş | kaçan | Sakarya, Serdivan | ticari ofis 8 (8-9) | 15/232 | karışık | Demiryolu yanında depo ve tesis yapıları, çevresi konut |

## 4. Ne görülüyor

- Bayraklı 9 bölgenin hepsinde en az belirgin sanayi etiketi var (ikinci sayım 9/9); ana sayımda 7/9.
- Sanayi alanlarının yakalanan payı ana sayımda 7/13, ikinci sayımda 9/23.
- Ana sayımda kaçan 6 bölgenin 4'ünde sanayi kaydı yeterli ama payı eşiğin altında, 2'sinde sanayi kaydı 3'ten az. Hiçbirinde kayıt sayısı 3'ün altında değil. Bu gözlem eşiği değiştirmek için kullanılmadı; başka eşik denenmedi.

## 5. Sınırlılıklar

- Görüntü 10 m çözünürlüklüdür (Sentinel-2, Eylül 2026); küçük atölye, depo ile büyük mağaza, fabrika ile büyük kamu yapısı karışabilir.
- Bakan yapay zekâdır (Claude'un vekil kontrolü; insan kontrolü değil). İki etiketleyici aynı modelin kopyası olduğu için hataları bağımsız olmayabilir; uyum yüksek olması doğruluk göstermez.
- "Sanayi" tanımı yapılı alanın payına bakar; büyük bölümü orman olan ve az yapısı depo olan bir altıgen de "sanayi" sayılır. Altıgende kaç kişinin oturduğu ölçülmedi.
- Denetçi (yine yapay zekâ) görüntülere sonradan baktı; bakışı kör değildi. Baktığı 35 görüntünün 34'ünde aynı etikete vardı; fark İstanbul Bahçelievler market 4 (3-8) bölgesindedir. Ana sayımda kaçan 6 bölgenin dördünde emin değildi; kaçan sayısı yaklaşık okunmalıdır.
- Küme küçüktür ve yalnızca ilk 10'lardır; bütün şehirdeki sanayi alanları için oran vermez. İstanbul'da sanayi sayısı özellikle azdır.
- Ölçüt iki Sakarya bölgesine bakılarak türetildi; o iki bölge sayılmadı. Arifiye'nin sanayi olduğu sınamadan önce biliniyordu; Arifiye'siz sayılar ayrıca verildi.
- Başarı eşiği kullanıcı tarafından onaylanmadı; sonuç bir hükme bağlanmadı.
- Bayrak Overture kayıtlarına dayanır; aynı kaynak mekân sayısı bileşenine de girer. Kayıtların yaklaşık %3'ünde kategori boştur. İstanbul dosyası dikdörtgene göre kırpılmıştır.
- Kayıt tarihi (2026-11-18) ile görüntü tarihi (Eylül 2026) farklıdır. Bu bir tahmin testi değildir.

## 6. Seçenekler

| seçenek | kazanç | risk | gerekenler |
|---|---|---|---|
| 1. Bayrağa dayalı uyarı eklememek; genel not ve uydu bağlantısı kalır | Yanlış bir "işaretsizse sorun yok" izlenimi doğmaz | Kullanıcı sanayi alanını kendisi görmek zorunda | Yeni onay yok |
| 2. Bu ölçütle bölgeye özel uyarı | Bayraklı yerlerde bilgi verir (7/9 ana, 9/9 ikinci sayımda doğru) | Sanayi alanlarının bir bölümü işaretsiz kalır (6/13 ana, 14/23 ikinci); işaretsiz bölge sorunsuz sanılabilir | Ölçüt ve metin onayı, arayüz ve test |
| 3. Ölçütü geliştirip yeni bölgelerde sınamak | Kaçanlar azalabilir (sonuç bilinmiyor) | Bu 63 bölge artık tasarım verisidir; yeni küme ve yeni kör bakış gerekir | Yeni ölçüt ve başarı eşiği önceden onaylanıp commit edilir; örneğin sıra 11-20 |

**Öneri: 1.** İşaret konan yerlerde çoğunlukla haklı olsa da ana sayımda sanayi alanlarının yaklaşık yarısını, ikinci sayımda yarıdan fazlasını kaçırıyor; kaçanlar listenin en üstünde de var (Sakarya market 3 (2-3), spor salonu 2 (1-2) ve 3 (3-7)). Her ekrandaki genel not bu bölgeleri de kapsıyor. Kapı 6 kararından önce kullanıcının ayrıca bilmesi gereken: Sakarya market ve spor salonu ilk sıralarında sanayi alanı yoğunlaşması bu sınamada da görüldü. Spor salonunda ilk 3'ün üçü de sanayi sonucu zayıf dayanır: 3. sıra (3-7) 2'ye 1 çoğunlukla etiketlendi ve üç etiketleyicinin de eminliği düşüktü. O bölge "karışık" olsaydı ana sayımda kaçan 6 yerine 5, spor salonu ilk 3'ünde sanayi 3 yerine 2 olurdu.

## Dosyalar ve kaynak

Girdiler `gecici/sanayi-sinama/` altında (git dışı); birleştirme öncesi ve sonrası SHA-256 değerleri aynı:

| dosya | SHA-256 |
|---|---|
| etiket/A.csv | 674339eb45d3513398cde490f5da8b0cc3fd7dbb8537aee6cfe830a122edf25d |
| etiket/B.csv | 2cce9b9078cae3b5da7409314688fae86300a966764424ac0b1bb44ec9465f8c |
| etiket/C.csv | fdd229573e540f505f3f8250ae08272c9568df765bf6d6597c9d025261b90b86 |
| anahtar/anahtar.csv | ae0093762da5a6db52d0681ccc0dd0f9033228c683d7b9474f54583ba4afb78e |
| bayrak/kume.csv | da57b1f30ac08f96fdc4627ff57347500c425caa555af9542301166c34e34747 |

Betikler ve ara çıktılar: `gecici/sanayi-sinama/birlesim/` (birlesim.py, rapor.py, sonuc.json, birlesik.csv, girdi_sha256_once.txt). Görüntüler: değiştirilmiş Copernicus Sentinel verisi içerir (2026).
