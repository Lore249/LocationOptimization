# Sakarya yaya sayımı: nokta seçme kuralı ve sayım protokolü

> **UYGULANMADI (kullanıcı kararı, 2026-12-22, karar 59):** Sakarya yaya sayımı yapılmayacak. Bu belge yalnızca kayıt için saklanır; değerlendirici denetimi karar verilmeden kapatıldı, içerik denetlenmemiştir. Araç gerçek veriyle hiç çalıştırılmadı.

Tarih: 2026-12-22. Durum: **taslak, kullanıcı onayına gider.** Bu kural Sakarya endeksi hesaplanmadan ve hiçbir nokta seçilmeden önce yazıldı. Sonuçlar görüldükten sonra değiştirilmez; değişiklik gerekirse yeni bir sürüm ve gerekçe yazılır. Dayanak: `tasks/faz6-sakarya-yaya-kural.md`, `tasks/faz6-gorevler.md` 6.3 ve 6.4, `reports/rapor4.md` satır 338 ve 379. Eşik: `tasks/faz5-esikler.md` (Spearman en az 0,4; karar 50 ile aynı).

## 1. Önce bunu bilin: 20-30 noktayla ölçüm çok belirsizdir

Sayım sonunda endeks ile sayılan yaya sayısı arasındaki sıra uyumunu (Spearman) ölçeceğiz. 20-30 noktayla bu ölçümün istatistiksel gücü düşüktür; sonuç **geniş bir belirsizlikle** çıkar. Bir tek sayıya ("0,43 çıktı, geçti") değil, aralığına bakılmalıdır.

Aşağıdaki sayılar bir benzetimle üretildi (`tools/yaya_sayim_plan.py`, `benzetim` komutu; kural `config/yaya_sayim_kural.json`). Benzetimde gerçek sıra uyumu bilinen iki değişkenden n nokta çekilir ve örnekteki Spearman hesaplanır; bu 20.000 kez tekrarlanır (tohum 20261225). Bootstrap sütunları için 400 yapay veri setinin her birinde 1.000 yeniden çekim yapılır, yüzde 95 aralığın genişliği ortalanır.

| Gerçek uyum | Nokta (n) | Tahminin ortalaması | Tahminlerin %95'i bu aralıkta | Aralık genişliği | Tahmin 0,4 ve üstü çıkan benzetim payı | Bootstrap aralığının ortalama genişliği | Bootstrap aralığı 0,4'ü içeren veri payı |
|---|---|---|---|---|---|---|---|
| 0,20 | 20 | 0,19 | -0,26 ile 0,60 | 0,86 | %18 | 0,87 | %90 |
| 0,20 | 25 | 0,19 | -0,21 ile 0,56 | 0,77 | %15 | 0,77 | %87 |
| 0,20 | 30 | 0,20 | -0,17 ile 0,53 | 0,70 | %12 | 0,71 | %83 |
| **0,40** | **20** | 0,38 | **-0,05 ile 0,72** | **0,77** | %49 | 0,79 | %94 |
| **0,40** | **25** | 0,39 | 0,01 ile 0,70 | 0,69 | %50 | 0,70 | %96 |
| **0,40** | **30** | 0,39 | **0,04 ile 0,67** | **0,63** | %50 | 0,64 | %96 |
| 0,60 | 20 | 0,57 | 0,20 ile 0,83 | 0,63 | %86 | 0,65 | %84 |
| 0,60 | 25 | 0,58 | 0,26 ile 0,81 | 0,55 | %89 | 0,58 | %81 |
| 0,60 | 30 | 0,58 | 0,30 ile 0,80 | 0,50 | %91 | 0,53 | %79 |

Nasıl okunur:
- Gerçek uyum tam 0,4 iken 20 noktada tahminlerin %95'i -0,05 ile 0,72 arasına, 30 noktada 0,04 ile 0,67 arasına düşer. Yani aynı gerçeğe sahip iki ayrı sayımda bir tahmin sıfıra yakın, diğeri 0,7 civarı çıkabilir.
- Tahminin 0,4'ün üstünde çıkması gerçek uyumun 0,4 olduğunu göstermez: gerçek uyum 0,2 iken 20 noktada benzetimlerin %18'inde tahmin 0,4 ve üstü çıktı. Tersine, gerçek uyum 0,6 iken benzetimlerin %14'ünde (20 nokta) tahmin 0,4'ün altında kaldı.
- Bu yüzden sonuç "geçti / geçmedi" diye değil **aralığıyla** okunacaktır (bölüm 7). 0,4 eşiği İstanbul'daki ile aynı kalır; fakat eşik, bu belirsizlikle kesin bir karar için kullanılamaz.
- Benzetim yalnızca nokta sayısından gelen belirsizliği gösterir. Sayım sırasındaki rastgele dalgalanma, sayım hatası, noktaların seçimi ve endeksin kendi hatası modele katılmadı; gerçek yayılım bu tablodakinden daha geniştir.

## 2. Seçilen değerler (özet)

| Parametre | Değer | Nerede |
|---|---|---|
| Başlangıç nokta sayısı | 20 (en çok 25-30) | `varsayilan_n` |
| Nokta seçme tohumu | 20261223 | `tohum` |
| Bootstrap tohumu (6.4) | 20261224 | `bootstrap_tohum` |
| Benzetim tohumu | 20261225 | `benzetim_tohum` |
| Evren eşiği | hücre nüfusu 50'den büyük (rapordaki "50 kişiden kalabalık hücre") | `nufus_esik` |
| Ön koşul | hücrede ya da komşu halkada (k=1) en az bir durak kaydı | `komsu_halka_k` |
| Durak kategorileri | Overture `taxonomy.primary` = `bus_station` ya da `train_station` | `durak_kategorileri` |
| Yoğunluk dilimleri | aday evrende hücre nüfusunun üçte biri: sakin, orta, yogun | `dilim_adlari` |
| Noktalar arası en az mesafe | 500 m | `en_az_mesafe_m` |
| Yedek | her kullanılan katman için 1 | araç |
| İlçe dağılımı seçenekleri | "tam dağılım" (varsayılan) ve "merkez ağırlıklı" | `varsayilan_secenek` |
| Merkez ilçeler | Adapazarı, Serdivan, Erenler, Arifiye | `merkez_ilceler` |
| Saat pencereleri (başlangıç) | sabah 07:45-09:45; öğle 11:45-13:45; akşam 15:00-16:15 | bölüm 5 |
| Günler | hafta içi; hafta sonu ve özel günler ana analize girmez | bölüm 5 |

## 3. Nokta seçme kuralı (endekse bakmadan)

Seçim aracı `tools/yaya_nokta_sec.py`'dir. Araç yalnızca üç girdi okur: H3 tablosunun dört sütunu (`h3`, `nufus`, `lat`, `lng`), kırpılmış places dosyasının `id`, `geometry`, `taxonomy` (ve ad için `names`) sütunları ve ilçe sınırı. Özellik, skor, endeks, model ve uygulama dosyalarını okumaz; bu bir testle sınanır (`tests/test_yaya_nokta_sec.py`). H3 tablosundaki gece ışığı sütunu bile okunmaz.

1. **Evren.** `data/islenmis/h3_sakarya.parquet` içinde nüfusu 50'den büyük (kesin büyük) çözünürlük 9 hücreler. Eşik araçta parametredir.
2. **Ön koşul (erişilebilirlik ve kamusallık).** Hücrede ya da komşu halkasında (k=1, yani bitişik 6 hücre) Overture places'te `taxonomy.primary` değeri `bus_station` veya `train_station` olan en az bir kayıt bulunur. Kategori listesi, kırpılmış Sakarya places dosyasındaki gerçek kategori adlarından seçildi: dosyada 63 `bus_station` (üst kategori `public_transit_facility_or_service`) ve 21 `train_station` kaydı vardır (yalnızca bu iki adın sayısı okundu; konum ya da ad okunmadı). Taksi hizmeti, havalimanı, yakıt istasyonu gibi kategoriler durak sayılmaz. OSM kullanılmaz. Bu ön koşul, durağın tehlikesiz ve herkese açık olduğunu garanti etmez; yalnızca veriyle sınanabilen kısmıdır. Tehlikesizlik kontrolü bölüm 5'te ve kullanıcı onayındadır.
3. **Katmanlama: ilçe ve yoğunluk.** Katman = ilçe x yoğunluk dilimi. Yoğunluk **tek değişkendir:** hücre nüfusu. Aday evren içinde nüfusun 1/3 ve 2/3 niceliklerine göre üç dilim: sakin (en alt üçte bir), orta, yogun. POI sayısı, gece ışığı ya da endeks bileşenleri katman ölçütü yapılmaz. Gerekçe: bunlar endeksin kendisinin girdileridir; örneği onlara göre seçmek sayımla endeks arasında yapay bir uyum ya da uyumsuzluk yaratır. Nüfus da endeksin girdilerinden biridir; ancak seçimde yalnızca yayılımı genişletmek için (sakin, orta, yoğun yerleri birlikte almak için) kullanılır, noktaların endeks değerine bakılmaz. Bu, sınırlılık olarak raporlanır (bölüm 9).
4. **İlçe dağılımı.** Hangi ilçeden kaç nokta alınacağı iki seçenekle yapılır; ikisi de sayısı toplamı n olan bir paylaştırma kuralıdır (büyük kalan yöntemi; eşitlikte nüfusu büyük, sonra ilçe kodu küçük olan önce). Pay, aday hücresi olan ilçeler arasında, ilçenin aday hücrelerinin nüfus toplamına göre hesaplanır. Aday hücresi olmayan ilçe atlanır, payı kalan ilçelere dağıtılır ve bu durum listede yazılır.
   - **Tam dağılım (varsayılan):** her ilçeye en az 1 nokta; kalan noktalar nüfusa orantılı. 16 ilçenin hepsi temsil edilir. Kullanıcının "ilçelere dengeli dağılsın" ilkesine en yakın seçenektir.
   - **Merkez ağırlıklı:** noktaların yaklaşık %60'ı (n=20 için 12) merkez ilçelere (Adapazarı, Serdivan, Erenler, Arifiye), her birine en az 2 olmak üzere nüfusa orantılı; kalan nokta çevre ilçelere, nüfusu en büyük ilçeden başlayarak 1'er nokta. n=20'de nüfusu en küçük dört çevre ilçe (Karapürçek, Kocaali, Söğütlü, Taraklı) nokta almaz.
   - İlçe başına nokta sayıları (ilçe toplam nüfusuna göre; gerçek listede aday evren nüfusuna göre hesaplandığı için bir-iki nokta değişebilir):

| İlçe | 20 tam | 20 merkez | 25 tam | 25 merkez | 30 tam | 30 merkez |
|---|---|---|---|---|---|---|
| Adapazarı | 2 | 4 | 3 | 5 | 5 | 7 |
| Akyazı | 2 | 1 | 2 | 1 | 2 | 1 |
| Arifiye | 1 | 2 | 2 | 3 | 2 | 3 |
| Erenler | 2 | 3 | 2 | 3 | 2 | 3 |
| Ferizli | 1 | 1 | 1 | 1 | 2 | 1 |
| Geyve | 1 | 1 | 2 | 1 | 2 | 1 |
| Hendek | 1 | 1 | 2 | 1 | 2 | 1 |
| Karapürçek | 1 | 0 | 1 | 0 | 1 | 1 |
| Karasu | 1 | 1 | 2 | 1 | 2 | 1 |
| Kaynarca | 1 | 1 | 1 | 1 | 1 | 1 |
| Kocaali | 1 | 0 | 1 | 1 | 1 | 1 |
| Pamukova | 1 | 1 | 1 | 1 | 1 | 1 |
| Sapanca | 1 | 1 | 1 | 1 | 2 | 1 |
| Serdivan | 2 | 3 | 2 | 4 | 3 | 5 |
| Söğütlü | 1 | 0 | 1 | 1 | 1 | 1 |
| Taraklı | 1 | 0 | 1 | 0 | 1 | 1 |

5. **Dilim (yoğunluk) atama.** İlçenin payı olan her nokta için hangi yoğunluk diliminden seçileceği deterministik atanır: ilçe içinde dilimler sırayla (önce hiç kullanılmamış dilim), eşitlikte tüm şehirde en az kullanılan dilim, sonra sırayla yogun, orta, sakin. İlçeler pay büyükten küçüğe, eşitlikte nüfus büyükten küçüğe işlenir. Sonuç, noktaların yaklaşık üçte birinin her dilimden gelmesidir.
6. **Seçim.** Her katmanın aday hücreleri hücre kimliğine göre sıralanır; sabit tohumla (20261223) tek bir rastgele sayı üreticisinden sırayla karıştırılır (tüm katmanlar, sabit sırayla). Katmanlar ilçe koduna ve dilime göre sıralı işlenir. Katmanın karıştırılmış sırasındaki ilk uygun hücre alınır. **Uygun:** seçilmiş hiçbir noktaya 500 m'den yakın değil. Aynı hücre iki kez seçilmez. Katmanın kotası dolmazsa nokta aynı ilçenin başka diliminden alınır (`kaydirma_mi` = 1); o da olmazsa eksik noktalar listede açıkça yazılır ve kullanıcı karar verir. Aynı tohum ve aynı girdiyle liste birebir aynıdır (testli).
   - **500 m gerekçesi:** hücre kenarı yaklaşık 174 m'dir; 500 m, yaklaşık 6 dakikalık yürüyüştür ve aynı yaya akışının iki kez sayılmasını önlemek için varsayımdır, kalibre edilmiş bir değer değildir.
7. **Nokta konumu.** Seçilen hücredeki durak kaydı; hücrede yoksa komşu halkadaki durak. Birden çok durak varsa hücre merkezine en yakın olan, eşitlikte küçük kayıt kimliği. Listede ve ekranda durağın **koordinatı** verilir (durak adı yalnızca git dışı onay listesindedir). Durak komşu hücreye düşebilir; analizde hücre, koordinatın düştüğü hücredir (`h3_nokta`).
8. **Yedek noktalar.** Her kullanılan katman için, aynı katmandan aynı kuralla (mesafe koşulu bütün ana ve yedek noktalara karşı) 1 yedek seçilir. Kullanıcı bir noktayı tehlikeli, erişilemez ya da kamusal olmayan bulursa **önce o katmanın yedeği** kullanılır; değişiklik ve gerekçesi kayda geçer (listede `yedek_icin` sütunu yedeğin hangi ana noktanın yedeği olduğunu söyler).
9. **Çıktı.** `data/ham/yaya/sakarya_yaya_noktalar.csv` (git dışı, adsız; sütunlar: nokta_id, ilce, katman, enlem, boylam, yedek_mi, yedek_icin, durak_kategorisi, konum_kaynagi, kaydirma_mi, h3_nokta, hucre_nufus, ilce_kodu) ve `reports/sakarya-yaya-noktalar.md` (git dışı; durak adı içerir). Araç var olan dosyanın üzerine yazmaz ve proje dışına yazmaz.

## 4. İlçe dağılımı seçenekleri ve süre farkı (kısa)

| Nokta | Seçenek | Yolculuk (saat) | Toplam sayım + yolculuk (saat) | Saha günü |
|---|---|---|---|---|
| 20 | tam dağılım | 51,7 | 66,7 | 12 |
| 20 | merkez ağırlıklı | 41,1 | 56,1 | 12 |

Merkez ağırlıklı seçenek 20 noktada yolculuğu yaklaşık 10,6 saat kısaltır, saha günü sayısı aynı kalır; karşılığında dört çevre ilçede (Karapürçek, Kocaali, Söğütlü, Taraklı) hiç nokta olmaz. Tüm sayılar bölüm 6'dadır ve bir tahmindir. Önerilen: tam dağılım; karar kullanıcınındır.

## 5. Sayım protokolü (sabit)

**Saat dilimleri (sayımın başlangıç saati; sayım 15 dakika sürer).**

| Dilim | Başlangıç penceresi | Gerekçe |
|---|---|---|
| sabah | 07:45 - 09:45 | Aralık-Ocak'ta gün doğumundan (yaklaşık 07:30, tahmin) sonra; sabah hareketliliği |
| öğle | 11:45 - 13:45 | öğle arası |
| akşam | 15:00 - 16:15 | Aralık-Ocak'ta gün batımı yaklaşık 17:00 (tahmin; sayım günü yerel gün batımı saatine bakılır). Sayım gün batımından en az 30 dakika önce biter (en geç 16:30). |

Sınırlılık: akşam dilimi bu mevsimde tipik akşam yoğun saatinden (iş çıkışı) önce kalır. Pencereler Şubat'tan sonra da değiştirilmez (karşılaştırılabilirlik için tüm noktalarda aynı pencereler). Aynı noktanın iki sayımı arasında en az 2 saat olur. Aynı gün birden çok noktada çalışırken noktaların sırası dilimler arasında dönüşümlü (sabah A, B; öğle B, A; akşam A, B) alınır.

**Günler.**
- Ana analiz yalnızca **hafta içi** (Pazartesi-Cuma) sayımlarını kullanır; mümkünse Salı-Perşembe tercih edilir (`gun_turu` = `hafta_ici`).
- Hafta sonu sayımı (`hafta_sonu`) yapılırsa ayrı işaretlenir ve ana analize girmez; yalnızca duyarlılık olarak raporlanır.
- Resmî tatil günleri, arife günleri, yılbaşı haftası (28 Aralık-3 Ocak) ve okulların yarıyıl tatili haftası `ozel_gun` sayılır; sayım yapılmaz, yapılırsa ana analize girmez. Yarıyıl tatilinin tarihi MEB takviminden bakılır; bu belgede yazılı değildir.
- Aynı noktanın üç dilimi mümkünse aynı gün, değilse en çok 7 gün içinde, ikisi de `hafta_ici` olacak biçimde yapılır.

**Hava notu.** `hava` alanı sabit dört değerden biridir:

| Kod | Anlamı |
|---|---|
| `acik` | yağışsız, açık ya da az bulutlu |
| `bulutlu` | yağışsız, kapalı |
| `yagmurlu` | hafif yağmur ya da çisenti (şemsiyeyle sayılabilir) |
| `karli_soguk` | kar yağıyor ya da yerde kar, ya da hissedilen soğuk nedeniyle sokaktaki kişi sayısı belirgin azalmış |

Şiddetli yağmur, sağanak, dolu, fırtına, buzlanma ya da görüşü sınırlayan yoğun sis varsa sayım yapılmaz, ertelenir (yağışta şemsiye açmadan duramıyorsanız ya da sayım çizgisini göremiyorsanız ertelenir). Yarıda kalan sayım geçersizdir; baştan yapılır.

**Sayım çizgisi ve yönü.**
- Çizgi: durağın koordinatına en yakın kaldırımda, durağa en çok 30 m uzakta, görüşün açık olduğu bir yerde, kaldırıma dik hayalî bir çizgi. Durakta bekleyen kalabalık çizginin içinde kalmaz. Çizgi ilk sayımda bir işaretle (direk, kapı, ağaç) belirlenir, `not` alanına tarif edilir ve noktanın bütün sayımlarında aynı çizgi kullanılır.
- Yön: çizgiyi **iki yönde** geçenlerin toplamı tek sayı (`sayi`) olarak yazılır.
- Karşı kaldırım **sayılmaz**; yalnızca sayan kişinin bulunduğu kaldırım sayılır.
- Süre: 15 dakika, telefon saatiyle; başlangıç saati `saat` alanına yazılır.

**Kimler sayılır.**
- Sayılır: çizgiyi yürüyerek geçen herkes (çocuk, yaşlı, tekerlekli sandalyedeki kişi dahil). Aynı kişi çizgiyi geri dönüp iki kez geçerse iki kez sayılır. Grup halinde geçenler tek tek sayılır.
- Sayılmaz: bisiklet, scooter, motosiklet kullananlar; araç içindekiler (otobüs yolcuları dahil, araçtan inip çizgiyi yürüyerek geçene kadar); durup bekleyen, çizgiyi geçmeyen kişiler; bebek arabasındaki ya da kucaktaki bebek ayrıca sayılmaz (taşıyan sayılır); hayvanlar.
- Sayamayacak kadar yoğun akış olursa saymaya devam edin ve `not` alanına "kalabalik" yazın; bu sayımlar duyarlılık analizinde ayrıca ele alınır.

**Araç.** El sayacı ya da telefonda yalnızca sayaç işlevi olan, kamera, mikrofon, rehber ya da konum izni istemeyen bir uygulama. Süre için telefon saati.

**Gizlilik.** Fotoğraf, video ve ses kaydı yok. Kişisel bilgi toplanmaz: sayan kişinin adı formda yok; `not` alanına kişiye ilişkin hiçbir bilgi (görünüm, kıyafet, konuşma) yazılmaz. Yalnızca sayı kaydedilir.

**Tehlikesizlik (sayan kişinin korunması).**
- Kamusal, aydınlık, çevrede başka insanların bulunduğu bir yerde sayım yapılır. Tenha, karanlık ya da kendinizi rahatsız hissettiğiniz yerde sayım yapılmaz; o katmanın yedek noktasına geçilir ve gerekçe kayda yazılır.
- Kaldırımda durulur; yola ya da araç yoluna çıkılmaz. Durak girişi, kapı, rampa ve yaya geçidi kapatılmaz.
- Mümkünse yanınıza bir kişi alın (ikinci kişi saymaz, yalnızca eşlik eder); birine nerede olduğunuzu söyleyin; telefonunuz şarjlı olsun.

## 6. Saha süresi tahmini (20, 25, 30 nokta)

**Bunlar tahmindir, ölçüm değildir.** Gerçek nokta konumları henüz yoktur; her ilçedeki noktalar için aşağıdaki varsayımlar kullanıldı. Liste çıkınca `tools/yaya_sayim_plan.py` aynı hesabı gerçek koordinatlarla (`koordinat_mesafe` işleviyle) yeniden yapacaktır.

Varsayımlar (hepsi `config/yaya_sayim_kural.json` içinde):
- Sayım süresi: nokta x 3 dilim x 15 dk.
- Üs (günün başladığı ve bittiği yer): Adapazarı ilçe merkezi. Gerçek üssünüz farklıysa yolculuk süresi değişir.
- Yolculuk (toplu taşıma ya da yürüyüş, kapıdan kapıya): her bacak için 10 dk bekleme/yürüme + kuş uçuşu mesafe x 1,4 (dolambaç) / 30 km/sa. İyimser: 40 km/sa ve 5 dk bekleme; kötümser: 20 km/sa ve 15 dk bekleme.
- Mesafeler: farklı ilçelerdeki noktalar için ilçe merkezlerinin kuş uçuşu mesafesi (en az 2 km); aynı ilçedeki noktalar arası, ilçe alanının karekökünün yarısı (en az 1,5, en çok 5 km). Aday hücreler durak çevresinde, yani yerleşik alanda olacağından bu sınır varsayımdır.
- Gün planı: bir gün, bir grup noktanın üç dilimde (sabah, öğle, akşam) sırayla (yön dönüşümlü) gezilmesidir. Bir gruba nokta eklenebilmesi için ilk ve son sayımın başlangıçları arası süre, en dar pencerenin (akşam, 75 dk) içinde kalmalıdır. Gruplama: tabana en uzak nokta tohum, sonra son noktaya en yakın nokta eklenir (basit açgözlü yöntem; en iyi plan değildir). Her gün yaklaşık 07:45 ile 16:30 arasını kapsar; aradaki boşluklar bekleme ve yolculuktur.
- Dahil olmayanlar: hava ertelemesi, yedek nokta kullanımı, sayım çizgisini bulma süresi, mola, tatil ve izin günleri.
- Pay: ilçe toplam nüfusuna göre (bölüm 3, madde 4).

| Nokta | İlçe dağılımı | Sayım (saat) | Yolculuk, saat (iyimser - kötümser) | Toplam, saat (iyimser - kötümser) | Saha günü (iyimser - kötümser) |
|---|---|---|---|---|---|
| 20 | tam | 15,0 | 51,7 (35,8 - 75,7) | 66,7 (50,8 - 90,7) | 12 (10 - 15) |
| 20 | merkez | 15,0 | 41,1 (30,4 - 63,3) | 56,1 (45,4 - 78,3) | 12 (9 - 15) |
| 25 | tam | 18,8 | 59,1 (42,6 - 83,9) | 77,8 (61,3 - 102,7) | 14 (12 - 16) |
| 25 | merkez | 18,8 | 52,1 (35,1 - 76,7) | 70,9 (53,8 - 95,5) | 15 (10 - 17) |
| 30 | tam | 22,5 | 65,5 (45,5 - 93,5) | 88,0 (68,0 - 116,0) | 17 (13 - 18) |
| 30 | merkez | 22,5 | 61,9 (42,6 - 93,9) | 84,4 (65,1 - 116,4) | 17 (12 - 21) |

Not: toplam "saha günü" bir günde sabahtan akşama kadar kalmayı gerektirir; tablodaki saat toplamı günlük çalışma süresi değildir, sayım ve yolculuğun toplamıdır. Günlük en çok 2-3 nokta gezilebildiği için gün sayısı nokta sayısından belirgin biçimde azalmaz; yolculuğun büyük kısmı ilçeler arasındaki mesafedir.

## 7. Analizde nasıl kullanılacak (6.4'e not; sonuçtan önce sabitlendi)

1. **Nokta değeri** = o noktanın sabah, öğle ve akşam sayılarının toplamı. Üç dilimin hepsi tamamlanmamış nokta ana analize girmez. (Duyarlılık: iki dilimi tamam olan noktalar için dilim ortalaması x 3 ile ayrıca hesaplanır.)
2. **Hangi satırlar:** yalnızca `gun_turu` = `hafta_ici`, `sure_dk` = 15 ve tamamlanmış sayımlar. Hafta sonu ve özel gün sayımları ana analize girmez; duyarlılık olarak dahil edilip ayrıca raporlanır.
3. **Yedek:** yedek noktası kullanılan katmanda yedek, ana noktanın yerine geçer (ana analiz). Kaç yedek kullanıldığı ve gerekçeleri raporlanır. Duyarlılık: yedek kullanılan noktalar çıkarılarak yeniden hesap.
4. **Endeks değeri** = noktanın koordinatının düştüğü çözünürlük 9 hücrenin (`h3_nokta`) endeksi. Hücre endeks tablosunda yoksa nokta çıkarılır ve sayısı yazılır. Her iş türünün endeksi ayrı ölçülür (İstanbul'daki yaya akışı testinde olduğu gibi); biri diğerinin sonucuna aktarılmaz. Ulaşım bileşeni olan endeks için ulaşımsız sürümle de hesap yapılır, ikisi yan yana verilir (seçimde durak ön koşulu olduğundan).
5. **Ölçü:** Spearman sıra korelasyonu (yuvarlanmadan 0,4 ile karşılaştırılır) ve yüzde 95 bootstrap aralığı (yüzdelik yöntemi, p2,5 - p97,5; 1.000 çekim; tohum 20261224). Yeniden çekilen birim, en az bir analiz noktası içeren çözünürlük 6 bloklarıdır (İstanbul testindeki gibi); nokta ve blok sayısı raporlanır.
6. **Yazım biçimi:** "Spearman x, yüzde 95 aralık [a, b], n nokta". Aralık 0,4'ü içeriyorsa "eşik ayırt edilemiyor" yazılır. İstanbul tablosuyla aynı biçim için "geçti / geçmedi" etiketi yan bilgi olarak verilebilir (nokta değer ile), ama başarı kanıtı sayılmaz; bölüm 1'deki belirsizlik uyarısı sonucun yanında tekrarlanır.
7. **Yapılamadı koşulu (öneri, kullanıcı değiştirebilir):** analize giren nokta 15'ten azsa sonuç "yapılamadı" yazılır ve nedeni belirtilir; yerine başka test konmaz. 15-19 nokta hesaplanır, ama hedef olan 20'nin altında olduğu yazılır.
8. **Zaman sızıntısı (kural 13):** endeks girdileri sayım başlangıcından önceki sürümlerle (Overture 2026-11-18, WorldPop 2025, gece ışığı 2025) kurulur; sayımdan sonra yeni sürüm eklenmez.
9. **Sıra:** nokta listesi endekse bakılmadan seçilir ve onaylanır. Sayım tamamlanınca CSV'nin SHA-256 değeri kayda geçer; Sakarya endeks değerleri noktalara ondan sonra eşlenir.

## 8. Sıra ve onay

1. Bu kural, araç, testler, form ve şablon commit edilir (ön kayıt). Bu adımda Sakarya endeksi yoktur; hiçbir gerçek nokta seçilmedi.
2. Commit'ten sonra araç bir kez, sabit tohumla gerçek veriyle çalıştırılır: `.venv/Scripts/python.exe -I tools/yaya_nokta_sec.py --sehir sakarya`. İsteğe bağlı: `--n 25`, `--secenek merkez`.
3. **Nokta listesi sizin onayınıza gelir.** Noktaları değiştirebilirsiniz; her değişiklik ve gerekçesi kayda geçer ve (değişiklik varsa) liste yeni bir sürüm olarak saklanır. Önce o katmanın yedeği kullanılır; yedek yoksa ya da uygun değilse yönetici bilgilendirilir.
4. Sayım yapılır (form: `reports/sakarya-yaya-sayim-formu.md`; boş şablon: `config/sakarya_yaya_sayim_sablon.csv`; sayım dosyası: `data/ham/yaya/sakarya_yaya_sayim.csv`).
5. 6.4'te endeks kurulur ve bölüm 7'deki kuralla Spearman hesaplanır.

## 9. Bilinmeyenler ve riskler

- **Durak kaydı sayısı az:** kırpılmış Sakarya places'te 63 otobüs durağı/terminali ve 21 tren durağı kaydı var (toplam 84). Aday hücre sayısı ve ilçe dağılımı araç çalıştırılana kadar bilinmiyor; bazı ilçelerde aday çıkmayabilir (bu durumda ilçe atlanır ve pay yeniden dağıtılır; listede yazılır). Overture'daki durak kayıtlarının eksiksiz olup olmadığı bilinmiyor.
- **Seçim yanlılığı (sınırlılık):** örnek, durağı olmayan hücreleri içermez; sayım durak çevresinde yapılır. Durak, yaya akışını kendisi artıran bir yerdir. Sonuç, durağı olmayan bölgelere genellenemez. Ulaşım bileşeni olan endekslerde ön koşul bu bileşenin değişkenliğini azaltır.
- **Nüfus katmanı:** nüfus endeksin girdilerinden biri olduğu için, nüfusa göre seçilen örnekte sayımla endeks arasındaki uyum kısmen bu ortak girdiden gelebilir.
- **Süre tahmini kaba:** ilçe merkezleri ve varsayılan hızlarla yapıldı; gerçek liste çıkınca yeniden hesaplanır. Gün planı en iyi plan değildir.
- **Akşam penceresi** mevsim nedeniyle erken (en geç 16:30'da biter); iş çıkışı yoğunluğunu yakalamaz.
- **Sayım çizgisi seçimi** sayıma bırakılmıştır; sayanlar arası farkı ölçmeyiz (tek kişi sayar).
- **Eşik 0,4** kalibre edilmiş bir standart değildir; kullanıcı önerisidir (`tasks/faz5-esikler.md`). Benzetim modeli ortak normal dağılım varsayar.
- **Yapılamadı sınırı (15 nokta)** benim önerimdir; kullanıcı sonuçtan önce değiştirebilir.
- **Yarıyıl tatili ve gün batımı saatleri** bu belgede tahmin olarak yazıldı; sayım günü resmî kaynaktan bakılmalı.

## 10. Yeniden üretme

```
.venv/Scripts/python.exe -I tools/yaya_sayim_plan.py benzetim --sehir sakarya --cikti-json gecici/sakarya-yaya/benzetim.json
.venv/Scripts/python.exe -I tools/yaya_sayim_plan.py sure --sehir sakarya --cikti-json gecici/sakarya-yaya/sure.json
.venv/Scripts/python.exe -I -m pytest -q tests/test_yaya_nokta_sec.py tests/test_yaya_sayim_plan.py
```
