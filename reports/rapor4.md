# Rapor 4 — Konum Uygulaması: çok sektörlü model, ilan verisi ve geriye dönük test

Dec 2, 2026 · @Kerem

## 1. Özet ve kararlar

Mevcut proje boşa gitmiyor: aynı H3 hattı, Huff aracı, doğrulama altyapısı ve harita çıktısı üzerine, iş türü, bütçe ve şehir girdisi alan basit bir uygulama kuruyoruz. Uygulama yaklaşık 1 km²'lik bölgeler önerir; ciro tahmini yapmaz.

| Konu | Karar (2 Aralık 2026) |
| --- | --- |
| İş türleri | Market, kafe-restoran, ticari ofis, yazılım ofisi |
| Şehirler | İstanbul önce, Sakarya sonra |
| Ürün biçimi | Basit ama gerçekten girdi alan Streamlit uygulaması; ilk aşamada yerelde çalışır |
| Kira verisi | Sahibinden'den otomatik çekme önerilmiyor; kamuya açık özet fiyatlar, elle ilan toplama ve resmi birim değerler birlikte kullanılır (Bölüm 4) |
| Geriye dönük test | Mekânsal, zamansal, şehirler arası ve yaya akışı testleri (Bölüm 6) |

**Değişmeyenler:** ciro tahmini yok, siyasi değişken kapalı, kapıları yalnızca siz geçirirsiniz, değerlendirici bağımsız denetler.

**Değişen kurallar:** `CLAUDE.md` içinde dört yer güncellenir: "Denetimli ML kurma" satırı ("yalnızca vekil etiketli yerleşim modeli ve kira modeli kurulabilir; ciro modeli kurulmaz"), yeni kapsamla çelişen "Sektör market, pilot şehir İstanbul" satırı ve iki yeni çalışma kuralı (12 ve 13). Ayrıca iki ajan tanımı (`model-ajani`, `veri-ajani`) güncellenir. Ayrıntı: Adım 5.0.

**Önemli sınır:** Uygulamanın verdiği değer, ilgili insanın göreli yoğunluk endeksidir (0–100). Gerçek yaya sayısı değildir ve bölge başarısını garanti etmez.

### Verilen kararlar (2 Aralık 2026)

Mevcut kod incelemesi (`reports/rapor4-karsilastirma.md`) beş konuda karar gerektirdi. Kararlar aşağıda; Adım 5.0'da `tasks/kararlar-faz5.md` dosyasına yazılır.

| Konu | Karar | Neden ve ne değişti |
| --- | --- | --- |
| 1. OSM verisi | Kullanılmaz; önceki karar korunuyor | OSMnx, ohsome ve OSM binaları rapordan çıktı. OSM'den üretilen sınır dosyaları da elendi: Overpass sorgusu, `cihadturhan/tr-geojson` (kendi sayfası OSM ile üretildiğini ve ODbL olduğunu söylüyor) ve geoBoundaries (HDX sayfası kaynağı OpenStreetMap gösteriyor). |
| 2. İlçe sınırı | HDX'teki Türkiye idari sınırları (COD-AB, OCHA). Yedek: GADM | Kaynağı Harita Genel Komutanlığı, OSM değil; 81 il ve 973 ilçe içeriyor. Lisans alanı "Other" yazıyor ve ayrıntı vermiyor, bu yüzden `data/KUNYE.md`'ye "belirsiz, ticari olmayan kullanım" diye kaydedilir. GADM yalnızca ticari olmayan kullanıma izin veriyor, yeniden dağıtım yasak; bu yüzden yedek. |
| 3. Çözünürlük | Hesap H3 çözünürlük 9'da, bölge çözünürlük 8 ebeveyn hücresi (yaklaşık 0,74 km²) | Mevcut hat bozulmaz; birleştirici 9'dan 8'e toplar. |
| 4. Ücretli kaynaklar | İlk sürümde yok | Öğrenci e-postasıyla daha iyi bir kaynak arıyordum, bulamadım (Bölüm 4). |
| 5. Ağırlıkları kim yazar | Ajan önerir, siz onaylarsınız | Profil dosyasında onay alanı olur; onay yoksa Adım 5.3'e geçilmez. |

İlçe sınırında tek açık iş var: dosyayı indirmek ve lisans kaydını `data/KUNYE.md`'ye yazmak (Adım 5.0). Dosya gelmeden Adım 5.2'nin 3. maddesine geçilmez.

## 2. Mevcut işi yeniden kullanma

Bu tablo ilk hâlinde kodunuz görülmeden yazılmıştı. Ajanınız mevcut kodu raporla karşılaştırdı (`reports/rapor4-karsilastirma.md`) ve bulguları buraya işledim: 10 satırdan 3'ü doğru, 6'sı kısmen doğru, 1'i yanlış çıktı. Dosya ve satır atıfları sizin deponuzdan geliyor; ben onları doğrulayamıyorum.

| Mevcut parça | Durum | Gerçek durum ve gereken değişiklik |
| --- | --- | --- |
| H3 hücre hattı | Kısmen | Katmanlar çözünürlük 9'da (`tools/h3_indirge.py`); çözünürlük 8 katmanı yok, birleştirici 9'dan 8'e toplar (Bölüm 1, karar 3). `--bbox` argüman, ama dosya adları ve `*_calistir.py` yolları İstanbul'a sabit; şehir parametresi yok (Adım 5.2). |
| Nüfus ve POI araçları | Kısmen | Kod yalnızca market kategorilerini tanıyor (`tools/poi_cek.py:23-38`); dört iş türüne genişletilecek. `categories` uyarısı kod için gereksizdi: kod zaten `taxonomy` ve `basic_category` kullanıyor, ham dosyada `categories` sütunu yok. Overture alanın Eylül 2026 sürümünde kaldırılacağını 19 Ağustos sürüm notunda duyurmuştu. |
| `tools/huff.py` ve testleri | Doğru | Çekim parametresi zaten argüman; alfa listesi ve formatlar çalıştırıcıya gömülü (`huff_calistir.py:16`). Huff yalnızca azalan etkiyi modelliyor; kafe, ofis ve yazılım için kümeleşme etkisi yok, yeni bileşen gerekir. |
| VIIRS aracı | Kısmen | `--bbox` ve `--yil` argüman. Araç kendini "iskelet" olarak tanımlıyor, Earth Engine hesabı gerektiriyor, ağ tarafı testte yok; Sakarya çalıştırması denenmedi. |
| Skor ve ağırlık oynatma | Kısmen | `agirlik_oynat` genel (`tools/skor.py:18`), ama ağırlıklar `skor_calistir.py` içine gömülü ve tek dosyaya yazılıyor (`models/agirliklar.json`, yalnızca marketin 5 bileşeni). `models/profiller/` yok. `model-ajani` ağırlığı kendisi değiştiremez (Bölüm 1, karar 5). |
| Vekil doğrulama (Faz 3) | Doğru | `blok_ata` ve `katlama_ata` (`tools/dogrulama.py`) yeniden kullanılır (çözünürlük 5-6 blokları). Zamansal test kodu yok. Pozitifler yalnızca market zinciri konumları; diğer üç sektör için pozitif tanımı yok. |
| Harita çıktısı | Yanlış | Mevcut harita PNG'dir (matplotlib, `tools/harita.py`). HTML ve KML üreten kod yok; `folium` kurulu ama kullanılmıyor. Rapor 3 Bölüm 7.6a istemi çalıştırılmamış görünüyor; Adım 6.2 bu kodu yazar. CSV mevcut (`reports/siralama_h3.csv`). |
| Değerlendirici ve kapı dosyası | Doğru | `degerlendirici.md` var; kapı listesinde Kapı 1-4 var, Kapı 5 ve 6 eklenecek. |
| `uzman` ajanı | Kısmen | İsteğe bağlı olması doğru, ama ajan ve `tools/uzman*.py` İstanbul ve markete sabit. Yeni sektör ve şehir için yeniden yazılmadan kullanılamaz; gerekli değil, güncellemeyi atlayabilirsiniz. |
| `CLAUDE.md` | Kısmen | ML satırı mevcut (satır 9). Satır 8 "Sektör market, pilot şehir İstanbul" yeni kapsamla çelişir, değişmeli. Kural numaraları 11'de bitiyor; 12 ve 13 uyumlu. |

**Envanterden çıkan diğer bulgular**

- Şehir sınırı poligonu hiç kullanılmadı; analiz alanı deniz dahil dikdörtgendir. İlçe ve mahalle sınırı da yok (Bölüm 1, karar 2).
- Geçmiş (T0) verisi yok: Overture tek sürüm (2026-11-18), WorldPop yalnızca 2025, VIIRS GeoTIFF yalnızca 2025. Zamansal test bu yüzden şimdi yapılamaz (Bölüm 6).
- Kurulu olmayan paketler: LightGBM, SHAP, OSMnx, Streamlit, streamlit-folium. scikit-learn kurulu; bağımlılık dosyası (`requirements.txt`) yok. LightGBM'in Python 3.15.2'de kurulup kurulmadığı denenmedi.
- 174 test geçiyor, ama `*_calistir.py` betikleri için test yok ve yeniden çalıştırıldıklarında aynı çıktıyı verdikleri doğrulanmadı.
- Kafe, ofis ve yazılım profilleri gündüz nüfusu ve hane verisine dayanıyordu; ikisi de yok. Vekil olarak ofis, okul ve üniversite POI sayıları kullanılır ve profilde "vekil" diye işaretlenir.
- Kodda `operating_status` okunuyor, ama README kapalı işletmelerin ayırt edilemediğini söylüyor; kapalı kayıt sayısı ölçülmedi. Kapanış testi buna bağlı.
- Korunacaklar: `data/ham/overture/` altındaki 2026-11-18 dosyası ilk arşiv anıdır ve ham veri git dışıdır, yedekleyin. Türkiye geneli WorldPop dosyası Sakarya için yeniden indirmeyi gereksiz kılar, silmeyin.
- README'ye göre depo herkese açık ve kod lisansı belirsiz; `data/firma/`, lisansı belirsiz veri ve kira ilanları depoya girmemeli.

## 3. Sistem tasarımı

Sistem tek bir model değil, dört parçadır: ilgili insan endeksi, iş türü başına yerleşim modeli, kira modeli ve bölge birleştirici. Ağır hesaplar önceden yapılır; uygulama yalnızca hazır katmanları süzüp birleştirir, bu yüzden sorgu saniyeler içinde döner.

| Parça | Ne yapar | Öğreniliyor mu? |
| --- | --- | --- |
| 1. İlgili insan endeksi | Hücre başına, iş türüne göre göreli yoğunluk (0–100). Ağırlıklar profil dosyasındadır; ağırlık oynatarak sıralama aralığı üretilir | Hayır, profil ağırlığı kararla belirlenir |
| 2. Yerleşim modeli | Aynı kategorideki mevcut işletmelerin konumlarından öğrenir (pozitif-etiketsiz öğrenme). "Bu hücre, bu kategorinin seçtiği yerlere ne kadar benziyor?" sorusunu yanıtlar | Evet, lojistik regresyon ve gradyan artırmalı ağaç |
| 3. Kira modeli | Hücre başına ₺/m² bandı (alt, orta, üst) verir | Evet, basit regresyon ve kantil bandı |
| 4. Bölge birleştirici | Bütçeye uymayan hücreleri eler, kalanları yaklaşık 1 km²'lik bölgelere (H3 çözünürlük 8 ebeveyn hücresi) toplar, sıralar, gerekçe yazar | Hayır |

Nihai fırsat endeksi, 1. ve 2. parçanın sıra ortalamasıdır (başlangıçta yarı yarıya). Bu ağırlık görev dosyasında yazılır, değerlendirici gerekçe ister. İki skor karşıt düşüyorsa bölge "işaretli" gösterilir.

**Dört iş türünün profilleri**

| İş türü | İlgili kitle | Ana özellikler | Rakip veya kümeleşme |
| --- | --- | --- | --- |
| Market | Yerleşik nüfus ve yoldan geçenler | Gece nüfusu (hane verisi yok, nüfus vekil), yaya yolu yoğunluğu, durak yakınlığı | Aynı formattaki marketler olumsuz (Huff) |
| Kafe-restoran | Gündüz çalışanlar, öğrenciler, akşam yayası | Ofis ve okul yoğunluğu (gündüz nüfusu verisi yok; ofis, okul, üniversite POI sayısı vekil), ulaşım, park, sahil ve alışveriş merkezi yakınlığı | Kümeleşme bir noktaya kadar olumlu, doygunlukta olumsuz |
| Ticari ofis | Çalışanlar ve ziyaretçiler | İş merkezi kümeleri, metro ve metrobüs erişimi, yol ağı | Ofis binası yoğunluğu kümeleşme olarak olumlu |
| Yazılım ofisi | Nitelikli işgücü, öğrenciler, teknoloji kümesi | Üniversite ve teknopark, diğer ofisler, raylı sistem, kafe ve ortak çalışma alanları | Sektör kümesi olumlu |

Kafe ve ofis türlerinde kümeleşme olumlu olabileceğinden modelin her özellik için işaret (artı veya eksi) kısıtı kategori başına dosyada tutulur; model bunu tersine çeviremez.

Mevcut Huff aracı yalnızca azalan etkiyi modelliyor (yeni rakip çekimi düşürür). Kümeleşmenin olumlu olduğu türler için bu davranış kodda yok; Adım 5.1 bunu yeni bir bileşen olarak tanımlar (aynı kategorinin sayısı bir eşiğe kadar artı, sonra eksi). Gündüz nüfusu ve hane verisi de yok; profillerde bunların yerine ofis, okul ve üniversite POI sayıları vekil olarak kullanılır ve "vekil" diye işaretlenir.

**Kullanıcı girdileri**

| Girdi | Açıklama |
| --- | --- |
| Şehir | İstanbul veya Sakarya |
| İlçeler | İsteğe bağlı; boşsa tüm şehir. İlçe sınır verisi gelene kadar pasif (Bölüm 1, karar 2) |
| İş türü | Dört türden biri |
| Bütçe | Aylık kira üst sınırı (₺) ve istenen alan (m²); uygulama ₺/m² tavanını bütçe÷alan olarak hesaplar |
| Rakip toleransı | Düşük, orta, yüksek (isteğe bağlı) |

**Çıktılar:** en iyi üç bölge (her biri yaklaşık 1 km²); her bölge için endeks, sıralama aralığı, kira bandı, bütçe durumu (uygun, sınırda, aşıyor), rakip sayısı ve "neden" olarak üç ana etken; harita; CSV ve KML indirme. Bütçeye uyan bölge yoksa uygulama en yakın bölgeyi bütçe aşımıyla gösterir.

&#91;embedded content: mimari · veri katmanlarından çıktıya\]

Soldaki iki sütun önceden hazırlanır; sağdaki iki sütun her sorguda saniyeler içinde çalışır ve yalnızca hazır katmanları okur.

## 4. İlan verisi araştırması

Sahibinden'den otomatik veri çekmenizi önermiyorum. Aynı işi daha düşük riskle üç kaynağın birleşimi görür: kamuya açık özet kira fiyatları, elle toplanan 200–500 ilan ve resmi birim değerler.

**Sahibinden'de durum.** Bulabildiğim kadarıyla açık bir veri API'si yok; yalnızca üçüncü taraf kazıma hizmetleri var ([örnek](https://apify.com/studio-amba/sahibinden-scraper)). Platform otomatik erişime karşı aktif: bir fiyat geçmişi tarayıcı eklentisi kullanım koşullarına aykırı bulunup eklentiyi kullananların girişi engellendi ([Webtekno](https://www.webtekno.com/sahibinden-com-fiyat-gecmisi-eklentisi-engelledi-h145720.html)) ve kullanıcılar "otomatik erişim uyarısı" ile hesap kısıtlaması şikayet ediyor ([Şikayetvar](https://www.sikayetvar.com/sahibinden/otomatik-erisim-uyarisi-nedeniyle-hesabim-kisitlandi)). Kullanım koşulları sayfasını araçlarımla açamadım, bu yüzden otomatik toplamaya ilişkin hükmün tam ifadesini görmedim. Rapor satıyorsanız çekmeden önce hukuki görüş alın. Ayrıca ilan fiyatı istenen kirayı gösterir, gerçekleşen kirayı değil; satıcı telefonu ve adı kişisel veridir ve hiçbir koşulda kaydedilmemelidir.

**Kullanabileceğiniz kaynaklar**

| Kaynak | Ne verir | Ayrıntı düzeyi | Dikkat |
| --- | --- | --- | --- |
| [Emlakjet piyasa sayfaları](https://www.emlakjet.com/emlak-piyasasi/kiralik-dukkan/istanbul) (Endeksa verisiyle) | Dükkan, ofis, plaza için ₺/m² kira, yıllık değişim | İstanbul dükkan sayfasında 33 ilçe (Ekim 2026); bazı ilçelerde mahalle tablosu ([örnek: Başakşehir](https://www.emlakjet.com/emlak-piyasasi/kiralik-ticari/istanbul-basaksehir)) | Yeniden kullanım şartı sayfada belirtilmemiş; ticari kullanım için Endeksa'dan izin veya lisans isteyin. Sakarya sayfasını açamadım, kapsamını siz kontrol edin |
| Endeksa kurumsal erişim | Aynı veriler, daha ince çözünürlük | Bilmiyorum | API belgesi bulamadım; fiyat ve kapsam için iletişime geçmek gerekir. Ücretli olduğu için ilk sürümde kullanılmaz (Bölüm 1, karar 4) |
| Elle ilan toplama | Tek tek ilan: ₺, m², mahalle, yaklaşık konum | Nokta | Zaman alır; fiyat pazarlık payı içerir |
| [Asgari m² birim değerleri](https://www.gib.gov.tr/yardim-ve-kaynaklar/yayinlar/arsa-ve-arazi-asgari-metrekare-birim-degerleri) (emlak vergisi) | Arsa değeri; cadde, sokak veya bölge bazında; dört yılda bir belirlenir, 2026 değerleri 2025'te belirlendi ([Dünya](https://www.dunya.com/sektorler/emlak-vergi-degerleri-katlandi-haberi-786453)) | Cadde veya sokak | Kira değil arsa değeri; yalnızca konum değer eğrisi için yardımcı |
| Kullanıcı girdisi | Uygulamada "bildiğim kira" alanı | Kullanıcının bildiği yer | İsteğe bağlı |

Bir de düzenleme etkisi var: Ticaret Bakanlığının e-Devlet üzerinden ilan doğrulama sistemi (EİDS) kiralık taşınmazları ve satılık işyerlerini kapsadı ve satılık konutlara 1 Şubat 2026'dan itibaren genişletildi ([Bigpara](https://bigpara.hurriyet.com.tr/haberleri/sahte-ilan)). İlan sayısı ve kalitesi değişmiş olabilir; eski ilan verisiyle bugünkü veriyi doğrudan karşılaştırmayın.

**Öğrenci e-postasıyla daha iyi kaynak var mı?** Aradım, bulamadım. Endeksa ve REIDIN için öğrenci veya akademik erişim programı gösteren bir sayfa çıkmadı; bu yokluğu kanıtlamaz, yalnızca arama sonucunda görmediğimi söyler. REIDIN'in verisi çoğunlukla ücretli ve şirkete ait. İsterseniz Endeksa'ya üniversite e-postanızla akademik kullanım için yazabilirsiniz, ama olumlu yanıt varsaymayın. Ücretsiz ve resmi bir tamamlayıcı var: TCMB'nin EVDS'te yayımladığı [Konut Fiyat Endeksi](https://www.tcmb.gov.tr/wps/wcm/connect/tr/tcmb%2Btr/main%2Bmenu/istatistikler/reel%2Bsektor%2Bistatistikleri/konut%2Bfiyat%2Bendeksi) (Yeni Kiracı Kira Endeksi dahil), "Değerlemesi Yapılan Konutların Birim Kiraları" (şehir düzeyinde) ve [Ticari Gayrimenkul Fiyat Endeksi](https://www.tcmb.gov.tr/wps/wcm/connect/en/tcmb%2Ben/main%2Bmenu/statistics/real%2Bsector%2Bstatistics/commercial%2Bproperty%2Bprice%2Bindex) (içeriğine bakmadım). Bunlar ilçe düzeyinde dükkan kirası vermez; İstanbul ile Sakarya arasında kira düzeyini karşılaştırmak ve zaman içindeki değişimi düzeltmek için yardımcı olur. Esri'nin [ArcGIS for Student Use](https://www.esri.com/en-us/industries/higher-education/licensing) programı yazılım ve harita verisi sağlar, kira verisi sağlamaz; adı üzere öğrenci kullanımı içindir, müşteriye verilecek bir ürünün temeli yapılmamalı (bu son cümle benim yorumum, koşullarını okumadım).

**Önerilen yol**

1. Hafta 1: her iki şehir için Emlakjet piyasa sayfalarından ilçe (ve varsa mahalle) ₺/m² değerlerini, türüne göre (dükkan, ofis, plaza) tarih ve bağlantıyla kaydedin. Kopyalamadan önce sayfanın kullanım koşullarını okuyun.
2. Aynı hafta: her şehir ve iş türü için en az 30, toplam 200–500 ilanı elle kaydedin (protokol aşağıda). Tahminim: ilan başına 3–5 dakikayla 300 ilan 15–25 saat tutar; işi iki ya da üç kişiye bölün.
3. Kira modeli (hücreyi ilçeye eşlemek için ilçe sınır verisi gerekir; Bölüm 1, karar 2), ilçe ve mahalle tabanını hücre özelliklerinden (ulaşım, POI yoğunluğu, birim değer) düzeltir ve band olarak verir. Veri az olan yerde band geniş gösterilir.
4. Endeksa gibi ücretli kaynaklar ilk sürümde yok (Bölüm 1, karar 4); ileride alınırsa aynı şema ile içeri girer.

**Elle toplama protokolü.** Her satıra şunlar yazılır; ad, telefon, fotoğraf ve açıklama metni yazılmaz. `ilan_no` yalnızca aynı ilanın tekrar kaydedilmesini önlemek içindir. Koordinat ilan haritasındaki yaklaşık nokta, yoksa mahalle merkezidir.

```csv
tarih,kaynak,ilan_no,sehir,ilce,mahalle,tur,alan_m2,kira_tl_ay,enlem,boylam,not
2026-12-03,emlakjet,000000,Sakarya,Adapazari,Ornek,dukkan,60,30000,40.78,30.40,ornek satir
```

## 5. Uygulama ve arayüz

İlk sürüm, Streamlit ile yazılmış tek sayfalık yerel bir uygulamadır: solda girdiler, ortada harita, altta en iyi üç bölgenin kartları. Streamlit Python ile çalıştığı için mevcut kodunuzla aynı dilde kalırsınız ve ayrı bir web ekibi gerekmez.

**Ekran düzeni**

```text
+--------------------+------------------------------------------+
| GIRDILER           |  HARITA                                  |
| Sehir              |  H3 hucreleri endekse gore renkli        |
| Ilceler (opsiyonel)|  1, 2, 3 numarali bolge cizgileri        |
| Is turu            |                                          |
| Butce (TL/ay)      +------------------------------------------+
| Alan (m2)          |  BOLGE KARTLARI (3 adet)                 |
| Rakip toleransi    |  endeks, aralik, kira bandi, butce durumu|
| [Bolgeleri bul]    |  rakip sayisi, neden: 3 ana etken        |
|                    |  [CSV indir] [KML indir] [Haritada ac]   |
+--------------------+------------------------------------------+
| Uyari: goreli endekstir; ciro tahmini degildir; kira bandi      |
| tahmindir; veri surumu ve tarihi: ...                           |
+-----------------------------------------------------------------+
```

**Klasör yapısı (mevcut projeye eklenir)**

```text
app/
  uygulama.py          Streamlit girişi (arayüz)
  sorgu.py             girdi, filtre, sıralama, bölge seçimi
  harita.py            folium haritası (yeni yazılır; mevcut tools/harita.py PNG üretir)
data/uygulama/{sehir}/
  skor_{is_turu}.parquet   hücre başına endeks, model skoru, aralık, bileşenler
  kira.parquet             hücre başına ₺/m² alt, orta, üst
models/profiller/{is_turu}.json   profil ağırlıkları, işaret kısıtları, onay alanı
tools/bolge_birlestir.py
tests/test_sorgu.py, tests/test_bolge.py
requirements.txt       yeni (şu an yok)
```

**Çalıştırma** (PowerShell, `(.venv)` aktifken). Tarayıcıda yerel bir adres açılır.

```powershell
pip install streamlit streamlit-folium
streamlit run app/uygulama.py
```

**Uygulama kuralları**

- Uygulama eğitim yapmaz; yalnızca `data/uygulama/` altındaki hazır katmanları okur. Katmanlar önceden üretilir ve `data/KUNYE.md` içinde sürüm ve tarihle kayıtlıdır.
- Her sonuç ekranında sınırlılık notu görünür: göreli endeks, ciro tahmini değil, kira bandı tahmindir.
- `data/firma/` uygulamaya hiçbir biçimde girmez. Siyasi değişken yoktur.
- Hatalı girdiler açık mesajla karşılanır: bütçe sıfır, alan sıfır, seçili ilçede veri yok.
- Harita altında harita zemini ve veri kaynağı atıfları yazılıdır. OpenStreetMap karoları kullanılırsa atıf "OpenStreetMap contributors" olur; OSM verisi kullanmama kararı (Bölüm 1, karar 1) harita zeminini de kapsıyorsa lisansı uygun başka bir zemin seçilir (bunu ben bilmiyorum, kararı siz verin).

**Paylaşma.** İlk aşamada uygulama kendi bilgisayarınızda çalışır; müşteriye ekran paylaşımıyla gösterirsiniz. İnternete açmak istediğinizde önce veri lisansları (Overture, OpenStreetMap atıfı, İBB açık veri lisansı, Endeksa) ve erişim koruması çözülmelidir.

## 6. Geriye dönük test planı

Etiketimiz gerçek başarı değil, mevcut işletmelerin konumudur; bu yüzden tek bir başarı sayısı yoktur. Altı testin birlikte "makul mu?" sorusuna verdiği cevap vardır. Rastgele çapraz doğrulama tek başına yanıltır.

**Literatür ne diyor**

- Mekânsal özelliklerde rastgele çapraz doğrulama başarımı şişirir; mekânsal bloklu doğrulama önerilir ([Roberts ve ark. 2017](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf), [Evaluation Challenges for Geospatial ML](https://arxiv.org/pdf/2303.18087)).
- Etiketsiz hücreleri negatif sayarsanız AUC aşağıya yanlı çıkar. Düzeltme formülü pozitif oranını (π) bilmenizi gerektirir ([PULasso](https://arxiv.org/pdf/1711.08129)); biz bilmediğimiz için tek AUC yerine üst-k isabeti ve π için bir aralıkla duyarlılık raporlarız.
- Seçilmiş konumlardan öğrenen perakende modellerinde seçim yanlılığı bilinen bir sorundur ([Glaeser, Fisher, Su 2018](https://pubsonline.informs.org/doi/suppl/10.1287/msom.2018.0759/suppl_file/msom.2018.0759.sm1.pdf)). Bir sektör blogu aynı uyarıyı yapar: skor zeminin özelliğini puanlar, işletmenin başarısını değil; skor dağılımı dar bir aralıkta toplanıyorsa model ayırt etmiyor demektir ([GrowthFactor](https://www.growthfactor.ai/resources/blog/site-scoring-highest-score-worst-store)).
- Kapanan mağazaları tutarak yapılan testlere örnek, Tokyo'daki mini market kapanışları çalışmasıdır; gerçek veride yalnız 102 kapanış olduğu için örneklem dışı test yapılamamıştır ([arXiv](https://arxiv.org/pdf/2607.14860)). Kapanış testinin geçerli olması için yeterince örnek gerekir.

**Test paketi**

| # | Test | Sorusu | Veri | Ölçüt | Zorluk |
| --- | --- | --- | --- | --- | --- |
| 1 | Mekânsal blok çapraz doğrulama | Model hiç görmediği bölgede mevcut işletmeleri ayırt ediyor mu? | Mevcut POI | Üst-k isabeti, lift, PR-AUC, π aralığıyla düzeltilmiş AUC | Düşük |
| 2 | Zamansal test (ileri yürüyüş) | T0'daki bilgiyle eğit, sonradan açılanları tahmin et | Overture sürüm arşivi (ileriye dönük); OSM geçmişi yalnızca OSM kararı açılırsa | Yeni açılanların ilk %10'da olma oranı | Orta |
| 3 | Kapanış testi | Kapananlar düşük skorlu muydu? | Kapanış geçmişi (zor) | PR eğrisi, skor dağılımı | Yüksek |
| 4 | Yaya akışı doğrulaması | Endeks gerçek insan hareketiyle sıra uyumlu mu? | İstanbul: istasyon bazlı ray yolcu sayıları; Sakarya: elle yaya sayımı | Spearman | Orta |
| 5 | Şehirler arası aktarım | İstanbul'da eğitilen model Sakarya'da işe yarıyor mu? | Sakarya POI | AUC ve lift farkı | Orta |
| 6 | Kira modeli testi | Hiç görmediği ilçe veya mahallede hata ve band kapsama oranı | Elle ilanlar | MAPE, %80 band kapsama | Düşük |

Her testin yanında iki kontrol çalıştırılır: rastgele ve yalnızca nüfus temel çizgisi; özellik ailesi çıkarma (ablasyon). Ayrıca skor dağılımının histogramı raporlanır.

**Veri notları**

- **Açılış geçmişi.** OSM'in tüm geçmişi [ohsome API](https://wiki.openstreetmap.org/wiki/Ohsome_API) ile sorgulanabilir; fakat bir işletmenin OSM'e eklendiği tarih açılış tarihi değildir, geriden gelebilir. Bu sınırlılık testin raporuna yazılır.
- **Overture arşivi.** Overture açık sürümleri en fazla 60 gün, yani iki aylık sürüm saklar ([sürüm takvimi](https://docs.overturemaps.org/release-calendar/)). Geçmiş görüntü istiyorsanız her ay yayınlanan sürümü (sıradaki: 16 Aralık 2026) İstanbul ve Sakarya için indirip kendi arşivinize alın. Bir yıl sonra 12 anı olur.
- **Zaman sızıntısı.** 2024'te açılan mekanı bugünkü nüfus ve rakip verisiyle test etmek sızıntıdır. Özellikler T0 anındaki veriyle kurulmalı: yıllık VIIRS, o yılın nüfusu, o tarihli POI görüntüsü.
- **Yaya akışı verisi.** İBB'nin saatlik toplu ulaşım verisi yalnızca hat düzeyinde, konumsuz ([veri seti](https://data.ibb.gov.tr/en/dataset/hourly-public-transport-data-set/resource/de831d1d-85a3-478e-8167-72223ee7ffaa)); doğrulama için uygun değil. İstasyon bazlı, koordinatlı ray yolcu sayıları daha elverişlidir ([veri seti](https://data.ibb.gov.tr/dataset/yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari/resource/7aec630d-2757-4da0-97f1-71b140abd818)). Sakarya Belediyesi bir [açık veri portalı](https://www.ekonomigazetesi.com/sehirler/sakarya-buyuksehir-belediyesi-acik-veri-portali-uygulamasini-hizmete-sundu-59009) açtı; ulaşım verilerinin ayrıntısını kontrol edin. Sakarya'da 20–30 noktada, üç zaman diliminde (sabah, öğle, akşam) 15 dakikalık elle yaya sayımı ucuz ve değerli bir referanstır.

**Şu anki durum (envanterden).** Bugün T0 verisi yok: Overture tek sürüm (2026-11-18), WorldPop yalnızca 2025, VIIRS GeoTIFF yalnızca 2025. Geriye dönük zamansal test bu yüzden şimdi yapılamaz; yapılabilecek olan, 16 Aralık sürümünden başlayarak arşiv biriktirmek ve eski yıl nüfus ve VIIRS indirmesini denemektir (araçlar `--yil` alıyor; eski yılların indirilebildiğini bilmiyorum). OSM geçmişi (ohsome) ancak OSM kararı açılırsa kullanılır (Bölüm 1, karar 1). Kapanış testi için kodda `operating_status` okunuyor, ama README kapalı işletmelerin ayırt edilemediğini söylüyor; önce kapalı kayıt sayısı ölçülmeli. İBB ray istasyon verisi indirilmedi; varlığı ve lisansı doğrulanmadı.

**İleriye dönük kayıt.** Her sorgu çıktısı tarih, iş türü ve bölgeyle kaydedilir. 6–12 ay sonra önerilen bölgelerde yeni açılan işletmeler sayılır; bu, geleceğe dönük gerçek bir test olur.

**Eşikler.** Sonuçları görmeden yazın. Önerim, başlangıç için: mekânsal blok testinde ilk %10'un pozitifleri yakalama oranı rastgele beklentinin en az 2 katı; yaya akışı uyumunda Spearman en az 0,4. Bunlar literatürden alınmış değil, benim başlangıç önerimdir; değerlendirici ile birlikte belirleyin.

## 7. Yol haritası

Yeni iş iki fazdadır ve Faz 1–4'ün üzerine biner: Faz 5 modeli kurar ve test eder (Hafta 10–14), Faz 6 uygulamayı yapar ve Sakarya'yı ekler (Hafta 15–18). Her fazdan sonra bir kapı vardır; kapıyı yalnızca siz geçirirsiniz. Aşağıdaki istemlerin hepsi Claude Code penceresine yazılır. Karşılaştırma raporuna göre 5.0 ve 5.1 küçük, 5.2–5.6 büyük işlerdir (veri ve karar bağımlı); bu yüzden hafta numaraları iyimser olabilir. Kapılar tarihe değil, işin bitişine bağlıdır.

&#91;embedded content: yol haritası · iki faz, iki kapı\]

Faz 5 modeli kurup test eder, Faz 6 uygulamayı yapar ve Sakarya'yı ekler; her faz bir kapıyla biter ve kapıyı yalnızca siz geçirirsiniz.

### Faz 5 — Model (Hafta 10–14)

**Adım 5.0: hazırlık ve karar kaydı (1 gün).** Envanter ve karşılaştırma yapıldı; envanter istemi yeniden çalıştırılmaz. Önce ilçe sınır dosyasını siz indirin: [HDX Türkiye idari sınırları](https://data.humdata.org/dataset/cod-ab-tur) sayfasındaki 0-1-2 düzeyli shapefile zip dosyasını (tur\_admin\_boundaries.shp.zip, yaklaşık 20 MB) `data/ham/sinir/` klasörüne koyun; zip'i açmayabilirsiniz. İndirdiğiniz sayfanın metaveri veya lisans notu varsa onu da aynı klasöre kaydedin. Sonra aşağıdaki istemi yöneticiye verin; yönetici değişiklikleri diff olarak gösterir ve onayınızı bekler.

```text
Önce tasks/kararlar-faz5.md dosyasını yaz. Kararlar:
1) OSM verisi: kullanılmaz (OSMnx, OSM binaları, ohsome ve OSM kaynaklı sınır dosyaları dahil). Önceki karar korunuyor.
2) İlçe sınırı kaynağı: HDX 'Türkiye - Subnational Administrative Boundaries' (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA), dosya data/ham/sinir/ altında. Lisans alanı belirsiz ('Other'; bir ayna sayfa CC BY-IGO gösteriyor): data/KUNYE.md'ye 'lisans belirsiz, kullanım ticari değil' diye yaz. Yedek: GADM (yalnızca ticari olmayan kullanım, yeniden dağıtım yok).
3) Çözünürlük: hesap H3 çözünürlük 9; bölge = çözünürlük 8 ebeveyn hücresi.
4) Ücretli kaynak: ilk sürümde yok; yalnızca ücretsiz ve herkese açık kaynaklar.
5) Ağırlıklar: ajan önerir, kullanıcı onaylar.
Sonra data/ham/sinir/ altındaki dosyaları yalnızca OKU ve raporla: dosya adları, katmanlar, koordinat sistemi, ilçe katmanındaki kayıt sayısı, İstanbul ve Sakarya için ilçe sayısı (beklenen: 39 ve 16), metaveri veya lisans dosyası var mı. Sayılar tutmuyorsa dur ve bildir. Raporu reports/sinir-kontrol.md dosyasına yaz.
Sonra yalnızca şu değişiklikleri yap; her birini diff olarak göster ve onayımı bekle:
- CLAUDE.md, şu an 8. satır ("Sektör market, pilot şehir İstanbul."): "Kapsam: dört iş türü (market, kafe-restoran, ticari ofis, yazılım ofisi), iki şehir (İstanbul, Sakarya). Çıktı göreli ilgili-insan endeksidir; gerçek yaya sayısı veya ciro değildir."
- CLAUDE.md, şu an 9. satır ("Denetimli ML kurma."): "Yalnızca vekil etiketli yerleşim modeli ve kira modeli kurulabilir; ciro modeli kurulmaz."
- CLAUDE.md çalışma kuralları: "12. Her araç ve veri katmanı şehir parametresi alır; şehre özel sabit kodlama yapma. 13. Bir testte yalnızca test tarihinden önceki veriyle özellik kur (zaman sızıntısı)."
- .claude/agents/model-ajani.md (satır 13, 15, 18): ağırlıkları ajan önerir ve kullanıcı onaylar; pozitifler yalnızca market zinciri değil, iş türüne göre belirlenir; denetimli model yalnızca vekil etiketli yerleşim ve kira modelidir.
- .claude/agents/veri-ajani.md (satır 14): etiketler yalnızca market için değil, dört iş türü içindir.
- .claude/agents/uzman.md: dokunma.
Başka hiçbir dosyaya dokunma.
```

**Adım 5.1: iş türü profilleri (Hafta 10).**

```text
tasks/faz5-profiller.md yaz ve model-ajani'na ver: dört iş türü için models/profiller/{is_turu}.json üret (market, kafe_restoran, ticari_ofis, yazilim_ofisi). Market profilini mevcut models/agirliklar.json'dan türet. Her dosyada: ilgili kitle tanımı; özellik aileleri ve başlangıç ağırlıkları (toplam 1); her özellik için işaret kısıtı (artı veya eksi) ve gerekçe; rakip veya kümeleşme kuralı (Huff yalnızca azalan etkiyi modelliyor; kafe, ofis ve yazılım için kümeleşmeyi yeni bir bileşen olarak tanımla). Gündüz nüfusu ve hane verisi yok: vekillerini (ofis, okul, üniversite POI sayısı) "vekil" diye işaretle. Ağırlıkları ajan ÖNERİR: her dosyada "onay_tarihi": null alanı olsun; ben onaylayana kadar Adım 5.3'e geçme. Gerekçesi olmayan ağırlığı "varsayılan" diye işaretle; uydurma. Bitince degerlendirici'yi çağır.
```

**Adım 5.2: şehir parametresi ve veri tamamlama (Hafta 10–11).** Paralelde siz elle ilan toplamaya başlayın (Bölüm 4 protokolü); dosya `data/ham/kira/kira_ilanlari.csv` olsun. Bu adımın ilk işi, İstanbul'a sabit yolları kaldırmaktır: kural 12 bunu şart koşuyor ve Sakarya aynı hatla gelecek.

```text
tasks/faz5-veri.md yaz ve veri-ajani'na ver.
1) Şehir parametresi: tools/*_calistir.py, tools/nufus_cek.py ve tools/poi_cek.py içindeki İstanbul'a sabit dosya adlarını ve yolları (ör. *_istanbul_bbox_*, h3_istanbul) {sehir} parametresine çevir. Değişiklikten önce mevcut çıktıların özetini al; sonra İstanbul çıktıları aynı kalmalı (karşılaştır). Her çalıştırıcı için en az bir test yaz; mevcut 174 test geçmeye devam etsin.
2) tools/overture_arsiv.py yaz: tools/poi_cek.py'deki indir_ham işlevini yeniden kullan; her ay yayımlanan places sürümünü İstanbul ve Sakarya sınırlayıcı kutusu için data/ham/overture/{sürüm}/ altına indirsin; basic_category ve taxonomy kullansın. Mevcut 2026-11-18 dosyasını silme veya üzerine yazma; arşiv düzenine kopyala.
3) İlçe sınırı: data/ham/sinir/ altındaki HDX COD-AB ilçe katmanını oku (zip açılmamışsa aç), koordinat sistemini EPSG:4326'ya çevir. H3 hücre merkezlerini ilçe poligonlarına eşle (nokta-poligon) ve her hücre için ilçe adını veren data/islenmis/hucre_ilce_{sehir}.parquet üret; hiçbir ilçede olmayan hücreleri (deniz) 'ilçesiz' işaretle ve sayısını yaz. Dosya yoksa bu maddeyi atla ve nedenini yaz.
4) İBB'nin istasyon bazlı, koordinatlı raylı sistem yolcu verisinin varlığını, kapsamını ve lisansını önce doğrula. Doğrulanırsa indir ve H3 hücresine indirge; doğrulanamazsa 'bulunamadı' yaz.
5) Sakarya nüfusu: mevcut Türkiye geneli WorldPop dosyasını Sakarya sınırlayıcı kutusuna kırp; yeniden indirme.
6) tools/kira_dogrula.py yaz: data/ham/kira/kira_ilanlari.csv şemasını (tarih,kaynak,ilan_no,sehir,ilce,mahalle,tur,alan_m2,kira_tl_ay,enlem,boylam,not) doğrulasın; ad, telefon veya açıklama gibi kişisel veri sütunu varsa reddetsin.
Kurallar: tasks/kararlar-faz5.md'deki OSM kararı değişmedikçe OSM verisi kullanma (OSMnx ve OSM binaları dahil). Yol ağı ve bina özelliklerini ilk sürümde üretme; yalnızca Overture'un bina ve ulaşım temalarının lisansını raporla. Her kaynağı lisansıyla data/KUNYE.md'ye ekle. Bitince degerlendirici'yi çağır.
```

**Adım 5.3: ilgili insan endeksi (Hafta 11).**

```text
tasks/faz5-endeks.md yaz ve model-ajani'na ver: onaylı models/profiller/ dosyalarına göre dört iş türü için hücre başına ilgili insan endeksini hesapla (0-100, şehir içi yüzdelik; mevcut 0-1 yüzdelik ölçeğinden dönüştür). tools/skor.py fonksiyonlarını yeniden kullan. Markete sabit skor_calistir.py ve ozellik_calistir.py yerine, şehir ve iş türü parametreli yeni bir çalıştırıcı yaz (tools/endeks_calistir.py) ve test et. Her iş türü için gereken özellikleri hücre başına üret (kategori başına yürüme eşiği POI sayımı için izokron.yaricap_toplami kullanılabilir). Ağırlık oynatma ile sıralama aralığını üret (seed sabit). Çıktı: features/endeks_{sehir}_{is_turu}.parquet ve reports/endeks-{is_turu}.md. Uygulamanın okuyacağı data/uygulama/{sehir}/skor_{is_turu}.parquet dosyası Adım 6.1'de bu çıktılardan türetilir. Sayısal hesapları tools/ fonksiyonlarıyla yap; kafadan hesap yok. Bitince degerlendirici'yi çağır.
```

**Adım 5.4: yerleşim modeli (Hafta 12).**

```text
tasks/faz5-yerlesim.md yaz ve model-ajani'na ver. Önce her iş türü için pozitif tanımını yaz: ilgili Overture kategorilerini listele (ör. yazılım için software_development, ofis için corporate_or_business_office ve coworking_space) ve her pozitif kümeden 50 örnek kaydı kontrol edip kaliteyi raporla; kalitesi düşük iş türünü ertele. Mevcut işletme konumlarını pozitif, kalan hücreleri etiketsiz say (pozitif-etiketsiz öğrenme). Önce lojistik regresyon kur (scikit-learn kurulu). LightGBM kurulu değil: önce kurulabildiğini dene; olmazsa scikit-learn HistGradientBoosting kullan. İşaret kısıtlarına uy: lojistikte katsayı işaretini kontrol et ve ihlali raporla, ağaç modelinde monoton kısıt kullan. Hücrenin kendi işletmesi özelliklerine girmesin: mevcut poi_10dk kendi hücresini içerir, bunu çıkar (features/poi_market_haric.parquet yaklaşımı emsaldir). Mekânsal blok çapraz doğrulama için mevcut blok_ata ve katlama_ata'yı kullan (çözünürlük 5-6 blokları; ilçe bloğu ancak ilçe sınırı varsa). Ölçütler: ilk %10 isabeti, lift ve PR-AUC (PR-AUC ve pozitif oranı π düzeltmesi kodda yok: tools/dogrulama.py'ye yaz ve test et); AUC'yi π için görev dosyasında gerekçeli bir aralıkla düzelterek raporla. Rastgele ve yalnızca-nüfus temel çizgilerini ve model özelliği ablasyon tablosunu ekle (mevcut ablasyon_agirliklari skor ağırlığı içindir, özellik ablasyonu değildir). Hücre başına en etkili üç özelliği kaydet (SHAP kurulu değil; kurulamazsa mevcut permutasyon önemini kullan). Çıktı: models/yerlesim_{is_turu}.* ve reports/yerlesim-{is_turu}.md. "Başarılı" deme. Bitince degerlendirici'yi çağır.
```

**Adım 5.5: kira modeli (Hafta 12–13).** Elle toplanan ilanlar hazır olmalı. Mevcut kodda kira için hiçbir karşılık yok, bu adım sıfırdan yazılır. İlçe sınırı olmadan ilçe tabanı ve ilçe dışlama testi yapılamaz (Bölüm 1, karar 2).

```text
tasks/faz5-kira.md yaz ve model-ajani'na ver: data/ham/kira/ altındaki doğrulanmış ilanlar ve varsa ilçe veya mahalle ₺/m² tablolarıyla hücre başına ₺/m² alt-orta-üst (kantil) bandı tahmin et. Taban ilçe veya mahalle değeri; düzeltme ulaşım, POI yoğunluğu ve endeks (scikit-learn QuantileRegressor veya GradientBoostingRegressor, loss='quantile'). Verisi az yerde band geniş olsun. Test: bir ilçeyi dışarıda bırak (leave-one-district-out; ilçe sınırı yoksa mekânsal blok); MAPE ve %80 band kapsama oranını yaz. Kira 'istenen kira'dır, gerçekleşen değil; raporda belirt. Ücretli kaynak kullanma. Çıktı: data/uygulama/{sehir}/kira.parquet ve reports/kira-modeli.md. Bitince degerlendirici'yi çağır.
```

**Adım 5.6: geriye dönük test paketi (Hafta 13–14).**

```text
tasks/faz5-esikler.md dosyasını önce yaz ve git'e commit et (eşikler sonuçlardan önce: mekânsal blok testinde ilk %10 isabeti rastgelenin en az 2 katı; yaya akışı Spearman en az 0,4; sonra değiştirme). Sonra tasks/faz5-geriye-test.md yaz ve hesaplama-ajani ile model-ajani'na ver: Rapor 4 Bölüm 6'daki testleri sırayla uygula. 1) mekânsal blok CV. 2) zamansal test: önce T0 tarihli veri olup olmadığını kontrol et (şu an Overture tek sürüm, WorldPop ve VIIRS yalnızca 2025); yoksa 'yapılamadı, nedeni' yaz ve ileriye dönük kaydı başlat. 3) kapanış testi: önce operating_status ile kapalı kayıt sayısını ölç; yetersizse 'yapılamadı, nedeni' yaz. 4) yaya akışı: İBB ray istasyon verisi doğrulandıysa endeksle Spearman. 6) kira testi. Çıktı: reports/geriye-test.md. Sonuç kötüyse sakla değil, raporla. Bitince degerlendirici'yi çağır.
```

**Kapı 5: Model.** `tasks/kapi-kontrol-listesi.md` dosyasına şunu ekleyin (Kapı 4'ün altına):

```text
## Kapı 5 — Model (Faz 5)
- python -m pytest -q geçiyor.
- Dört iş türü için profil dosyası var; gerekçesiz ağırlıklar "varsayılan" işaretli.
- Mekânsal blok çapraz doğrulama kullanılmış; hücrenin kendi işletmesi özelliklerde yok (sızıntı kontrolü yazılı).
- Rastgele ve yalnızca-nüfus temel çizgisi ve ablasyon tablosu var.
- Zamansal test ya T0 tarihli özelliklerle yapılmış ve açılış tarihi vekilinin sınırlılığı yazılı, ya da T0 verisi olmadığı için "yapılamadı" diye gerekçelendirilmiş ve ileriye dönük kayıt başlamış.
- Eşikler (tasks/faz5-esikler.md) sonuçlardan önce yazılmış; eşik dosyasının git commit'i sonuç dosyalarından önce (git log ile gösterilir).
- Kira modeli: ilçe dışlama hatası ve band kapsama oranı yazılı; "istenen kira" notu var.
- Skor histogramı raporlanmış; skorlar dar bir aralıkta toplanmıyor.
- Kararlar tasks/kararlar-faz5.md içinde yazılı (OSM, ilçe sınırı, çözünürlük, ücretli kaynak, ağırlık onayı); mevcut 174 test geçmeye devam ediyor.
- Ciro tahmini yok; siyasi veri yok; data/firma kullanılmamış.
- Kullanıcının gözle bakacakları: her iş türünde ilk 10 hücrenin harita üzerinde mantığı; iki skorun ayrıştığı hücreler.
```

### Faz 6 — Uygulama ve Sakarya (Hafta 15–18)

**Adım 6.1: bölge birleştirici (Hafta 15).**

```text
tools/bolge_birlestir.py yaz. Girdi: şehir, iş türü, bütçe (₺/ay), alan (m²), ilçe listesi (boş olabilir), rakip toleransı. Adımlar: kira bandı bütçeden (₺/m² tavanı = bütçe / alan) düşük hücreleri seç; çözünürlük 9 hücrelerini çözünürlük 8 ebeveyn hücrelerine topla (yaklaşık 0,74 km²; toplama kuralını görev dosyasında yaz); bir ebeveyn hücresi bir bölgedir; bölge skorunu hücre skorlarının ortalaması, sıralama aralığını alt-üst sınırla ver; en iyi 3 bölgeyi döndür. Bütçeye uyan bölge yoksa en yakın bölgeyi 'bütçe aşımı' bayrağıyla ver. tests/test_bolge.py ile test et: boş sonuç, tek hücre, bütçe sıfır, ilçe filtresi. Bitince degerlendirici'yi çağır.
```

**Adım 6.2: Streamlit uygulaması (Hafta 15–16).**

```text
app/ altında Streamlit uygulaması yaz (Rapor 4 Bölüm 5'teki düzen). Sol panelde şehir, ilçe (çoklu seçim), iş türü, bütçe, alan, rakip toleransı ve 'Bölgeleri bul' düğmesi; ortada folium haritası (yeni yaz: mevcut tools/harita.py yalnızca PNG üretir, HTML ve KML kodu depoda yok; Rapor 3 Bölüm 7.6a istemini ayrıca çalıştırma, bu adım onu kapsar). streamlit, streamlit-folium ve simplekml için requirements.txt oluştur; altta üç bölge kartı: endeks, sıralama aralığı, kira bandı, bütçe durumu, rakip sayısı, en etkili üç etken; CSV ve KML indirme; sınırlılık notu, veri sürümü ve atıflar. Eğitim yapma, yalnızca data/uygulama/ oku. tests/test_sorgu.py yaz. 'streamlit run app/uygulama.py' ile çalıştığını doğrula ve üç örnek sorgunun çıktısını reports/uygulama-ornekleri.md dosyasına yaz. Bitince degerlendirici'yi çağır.
```

**Adım 6.3: Sakarya veri hattı (Hafta 16–17).** Paralelde siz Sakarya'da yaya sayımı yapın: 20–30 nokta, her nokta için sabah, öğle ve akşam 15 dakika. Dosya `data/ham/yaya/sakarya_yaya_sayim.csv`, sütunlar: `nokta_id,enlem,boylam,tarih,saat,sayi,hava`.

```text
tasks/faz6-sakarya.md yaz ve veri-ajani'na ver: Faz 1'deki hattı şehir parametresiyle Sakarya için yeniden çalıştır (sınır, nüfus, POI, H3, VIIRS, ulaşım; yol ve bina ancak OSM ve lisans kararına göre). Önce Adım 5.2'deki şehir parametreli çalıştırıcıları kullan; İstanbul çıktısı değişmemeli. Sakarya Büyükşehir açık veri portalındaki ulaşım ve nüfus veri setlerini listele ve kullanılabilir olanları data/KUNYE.md'ye ekle. Overture POI kapsamının İstanbul'a göre eksikliğini (hücre başına POI sayısı) ölçüp raporla. Bitince degerlendirici'yi çağır.
```

**Adım 6.4: Sakarya modeli ve testleri (Hafta 17–18).**

```text
Sakarya için 5.3-5.6 adımlarını çalıştır. Ek olarak iki kıyas yap: 1) 'İstanbul'da eğit, Sakarya'da test et' (şehirler arası aktarım), 2) 'Sakarya'nın kendi POI'leriyle eğit'. Özellikleri şehir içi yüzdelik olarak ölç. data/ham/yaya/sakarya_yaya_sayim.csv ile endeksin Spearman'ını hesapla. Sonuçları data/uygulama/sakarya/ altına yaz, uygulamada şehir listesine ekle ve reports/sakarya-rapor.md yaz. Bitince degerlendirici'yi çağır.
```

**Kapı 6: Uygulama ve Sakarya.** Kapı listesine şunu ekleyin:

```text
## Kapı 6 — Uygulama ve Sakarya (Faz 6)
- python -m pytest -q geçiyor.
- streamlit run app/uygulama.py çalışıyor; üç örnek sorgu reports/uygulama-ornekleri.md içinde.
- Hatalı girdilerde (bütçe sıfır, ilçede veri yok) açık mesaj var.
- Her sonuçta sınırlılık notu, veri sürümü ve atıflar görünüyor; ciro ve siyasi veri yok.
- Bütçeye uyan bölge yoksa "bütçe aşımı" bayrağı çıkıyor.
- Sakarya: POI kapsam eksikliği raporlanmış; yaya sayımı Spearman'ı var; şehirler arası aktarım sonucu yazılı.
- data/firma uygulamaya girmiyor.
- Kullanıcının gözle bakacakları: her şehirde en az 5 bölgeyi Google Haritalar uydu görünümünde kontrol; Sakarya'da yerel bilgiyle çelişen bölge var mı.
```

**Öneri: sıra.** Dört iş türünü aynı anda bitirmeye çalışmak süreyi uzatır. Mevcut projeniz market için hazır olduğundan, Faz 5'i önce market ve ticari ofisle bitirip Kapı 5'i geçirin; kafe-restoran ve yazılım ofisini aynı hatla ekleyin.

Ajanınızın saymasına göre market en hazır sektördür. Ticari ofiste pozitif kategori sayısı küçük (yaklaşık 1.400 `corporate_or_business_office`, 400 `coworking_space`) ve kümeleşme kuralı henüz yok; ticari ofisi, Adım 5.4'teki pozitif kalite kontrolü yeterli çıkarsa alın.

## 8. Riskler, sınırlılıklar ve kaynaklar

| Risk | Etkisi | Önlem |
| --- | --- | --- |
| Etiket yanlılığı: mevcut işletme başarılı işletme demek değildir | Model "seçilmiş yere benzerliği" ölçer, başarıyı değil | Dil: "yerleşim benzerliği"; doğrulama bir makülülük testi olarak raporlanır |
| Kira: ilan fiyatı istenen kiradadır | Band gerçek kiranın üstüne kayabilir | Raporda belirtilir; kullanıcı "bildiğim kira" girebilir |
| İlan sitesi ve veri hukuku | Hesap engeli, hukuki ihtilaf, KVKK | Otomatik çekme yok; kişisel veri kaydedilmez; Endeksa için lisans sorulur; hukuk görüşü alın |
| Sakarya veri kapsamı | Overture POI sayısı İstanbul'dan daha eksik olabilir | Kapsam ölçülüp raporlanır; yaya sayımıyla kalibre edilir; band geniş gösterilir |
| Açılış tarihi vekili gecikmeli | Zamansal test iyimser veya kötümser olabilir | Sınırlılık testin raporuna yazılır; Overture arşivi başlatılır |
| Overture lisansı kaynağa göre değişir: Foursquare kaynaklı yerler Apache 2.0, diğerleri başka lisanslı ([sürüm notları](https://docs.overturemaps.org/blog/tags/releases/page/2/)) | Ticari raporda kullanım sınırı | `data/KUNYE.md` içinde kaynak ve lisans izlenir; OSM için "© OpenStreetMap contributors" atıfı yazılır |
| Kapsam şişmesi: dört iş türü ve iki şehir | Süre uzar | Sıra önerisi (Bölüm 7): önce market ve ticari ofis |
| Çok az yaya sayımı noktası | Spearman gürültülü olur | En az 20 nokta; her noktada üç zaman dilimi; belirsizliği raporla |

**Envanterden eklenen riskler**

| Risk | Etkisi | Önlem |
| --- | --- | --- |
| Önceki OSM kararıyla çelişki (raporun ilk hâli OSM varsayıyordu) | Lisans karışması | Karar 1; OSMnx ve ohsome çıkarıldı; harita zemini ve ilçe sınırı kaynağı da bu karara göre seçilir |
| İlçe sınırı yok | İlçe filtresi, ilçe bloklu doğrulama ve kira tabanı yapılamaz | Karar 2 verildi (HDX COD-AB); lisans alanı belirsiz, KUNYE'ye kaydedilir; dosya indirilene kadar ilçe filtresi pasif |
| Çözünürlük uyumsuzluğu (katmanlar 9, bölge 8) | Bölge boyutu yanlış olur | Karar 3: 9'dan 8'e toplama kuralı görev dosyasında yazılır |
| Geçmiş (T0) verisi yok | Zamansal test şimdi yapılamaz | İleriye dönük kayıt ve Overture arşivi; eski yıl nüfus ve VIIRS indirmesi denenir |
| Yeni paketler kurulamayabilir (LightGBM, SHAP; Python 3.15.2) | Plan gecikir | scikit-learn ile başla; kurulamazsa HistGradientBoosting ve permutasyon önemi |
| Çalıştırıcılar şehre sabit ve testsiz | Sakarya'ya geçerken İstanbul çıktısı bozulabilir | Adım 5.2: önce çıktı özeti alınır, değişiklikten sonra karşılaştırılır |
| Depo herkese açık, kod lisansı belirsiz (README'ye göre) | `data/firma/`, lisanslı veri veya ilanlar yanlışlıkla yayımlanabilir | Ham veri ve `data/firma/` git dışı kalır; uygulamayı paylaşmadan önce depo ve lisans kontrolü |
| Kapalı işletme verisi belirsiz | Kapanış testi yapılamayabilir | Adım 5.6'da önce kapalı kayıt sayısı ölçülür |

**Kaynaklar.** Aşağıdakilerden ilk beşini sayfasını açıp okudum; diğerlerinde yalnızca arama sonucu özetini gördüm, bağlantı tam metin kontrolü için verilmiştir.

Açıp okunanlar:

- [Overture sürüm takvimi ve veri saklama politikası](https://docs.overturemaps.org/release-calendar/)
- [Overture 2026-08-19 sürüm notları (categories alanının kaldırılması)](https://docs.overturemaps.org/blog/2026/08/19/release-notes/)
- [İBB saatlik toplu ulaşım veri seti](https://data.ibb.gov.tr/en/dataset/hourly-public-transport-data-set/resource/de831d1d-85a3-478e-8167-72223ee7ffaa)
- [PULasso: düzeltilmiş AUC (arXiv 1711.08129)](https://arxiv.org/pdf/1711.08129)
- [Emlakjet İstanbul kiralık dükkan piyasası (Endeksa verisi)](https://www.emlakjet.com/emlak-piyasasi/kiralik-dukkan/istanbul)

Yalnızca arama özetinden okunanlar:

- [Roberts ve ark. 2017, blok çapraz doğrulama](https://www.biometrie.uni-freiburg.de/mitarbeiter/dormann/roberts-et-al-2017-ecography.pdf) ve [Evaluation Challenges for Geospatial ML](https://arxiv.org/pdf/2303.18087)
- [Glaeser, Fisher, Su: Optimizing Retail Locations Using an Empirical Model](https://pubsonline.informs.org/doi/suppl/10.1287/msom.2018.0759/suppl_file/msom.2018.0759.sm1.pdf)
- [GrowthFactor: site skorlarının geriye dönük testi](https://www.growthfactor.ai/resources/blog/site-scoring-highest-score-worst-store)
- [Tokyo mini market kapanışı çalışması (arXiv 2607.14860)](https://arxiv.org/pdf/2607.14860)
- [ohsome API (OSM geçmişi)](https://wiki.openstreetmap.org/wiki/Ohsome_API)
- [Webtekno: Sahibinden eklenti engeli](https://www.webtekno.com/sahibinden-com-fiyat-gecmisi-eklentisi-engelledi-h145720.html), [Şikayetvar: otomatik erişim uyarısı](https://www.sikayetvar.com/sahibinden/otomatik-erisim-uyarisi-nedeniyle-hesabim-kisitlandi), [Apify Sahibinden kazıyıcı](https://apify.com/studio-amba/sahibinden-scraper)
- [Bigpara: EİDS](https://bigpara.hurriyet.com.tr/haberleri/sahte-ilan), [Dünya: emlak vergi değerleri](https://www.dunya.com/sektorler/emlak-vergi-degerleri-katlandi-haberi-786453), [GİB asgari birim değerler](https://www.gib.gov.tr/yardim-ve-kaynaklar/yayinlar/arsa-ve-arazi-asgari-metrekare-birim-degerleri)
- [İBB ray istasyon yolcu veri seti](https://data.ibb.gov.tr/dataset/yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari/resource/7aec630d-2757-4da0-97f1-71b140abd818), [Sakarya Açık Veri Portalı haberi](https://www.ekonomigazetesi.com/sehirler/sakarya-buyuksehir-belediyesi-acik-veri-portali-uygulamasini-hizmete-sundu-59009)

Lisans notu için (yalnızca arama özetinden okundu): [Overture sürüm notları, yer başına lisans](https://docs.overturemaps.org/blog/tags/releases/page/2/).

İlçe sınırı kaynakları. Seçilen [HDX Türkiye idari sınırları (COD-AB)](https://data.humdata.org/dataset/cod-ab-tur) sayfasını açıp okudum: kaynağı Harita Genel Komutanlığı, lisans alanı "Other" ve başka ayrıntı yok. Bir [ayna sayfa](https://data.amerigeoss.org/dataset/cod-ab-tur) aynı veri kümesinde 81 il ve 973 ilçe olduğunu söylüyor; lisansını cc-by-igo gösteriyor, iki sayfa uyuşmuyor. Elenenler: [geoBoundaries Türkiye](https://data.humdata.org/dataset/beee0065-9b4e-4f09-9515-f29317364c9a) (HDX kaynağı OpenStreetMap gösteriyor), [cihadturhan/tr-geojson](https://github.com/cihadturhan/tr-geojson) (OSM ile üretildiğini ve ODbL olduğunu söylüyor) ve Overpass API (OSM). Yedek: [GADM](https://gadm.org/license.html) (lisansı: akademik ve ticari olmayan kullanım serbest, yeniden dağıtım ve ticari kullanım izinsiz yasak; kaynağını doğrulamadım). `ttezer/turkiye-harita-verisi` deposunun sayfasını bulamadım, kaynağı bilinmediği için kullanılmıyor. API KAPI, TurkiyeAPI ve Beterali poligon vermiyor, yalnızca ilçe adları ve merkez koordinat veriyor; bu iş için uygun değil. Kararı verirken hâlâ doğrulanması gereken tek şey lisanstır. Karşılaştırma raporundaki dosya ve satır atıfları sizin deponuzdan geliyor; ben doğrulayamadım.

Sahibinden kullanım koşullarını ve Sakarya'ya ait Emlakjet sayfasını araçlarım açamadı; bu iki konuda kendiniz doğrulayın.
