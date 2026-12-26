# Faz 6 — Görev taslağı (uygulama ve Sakarya)

Tarih: 2026-12-15; görev düzeyinde genişletildi 2026-12-16; Kapı 5 sonrası güncellendi 2026-12-19. **Durum: Kapı 5 GEÇTİ, sınırlı kapsamla (karar 52); Faz 6 başladı. Kapı 6 GEÇTİ (kullanıcı, 2026-12-26; karar 66).** Kapsam onayı: karar 44-46, 52. "Yönetici kararı" diye işaretli satırlar teknik ayrıntıdır (karar 33 A); yanında karar numarası ya da bu işaret olmayan satır önerdir.
Endeks, açıklanabilir ön eleme ve sıralama aracıdır; doğrulanmış tahmin ya da yaya akışı doğrulaması değildir (karar 52). Her adım başlarken kendi `tasks/faz6-<ad>.md` dosyası yazılır; bu dosya sıra ve kapsam içindir.
Dayanak: `reports/rapor4.md` Bölüm 5 ve Faz 6; çelişen yerde `tasks/kararlar-faz5.md` geçerlidir (kira ve bütçe yok: karar 8; market sıralaması endeksten: karar 39).

## Sıra ve bağımlılık

| Sıra | Adım | Sorumlu | Neye bağlı |
|---|---|---|---|
| 1 | 6.0 Başlangıç kararları | Kullanıcı, yönetici | Kapı 5 |
| 2 | 6.1 Bölge birleştirici | model-ajani | 6.0 |
| 3 | 6.2 Streamlit uygulaması (İstanbul, dört iş türü) | model-ajani | 6.1 |
| 4 | 6.2b Spor salonu | model-ajani | Kapı 5; profil ağırlıklarına kullanıcı onayı |
| 5 | 6.2c Yaş katmanı ölçümü (20-34) | veri-ajani, hesaplama-ajani | Kapı 5; "değişmiyor" ölçütüne kullanıcı onayı |
| 5b | 6.2d Sade arayüz (karar 56; `tasks/faz6-sade-arayuz.md`) | model-ajani | 6.2; 6.3'ten önce biter, kota sıkışırsa önceliklidir |
| 6 | 6.3 Sakarya veri hattı | veri-ajani | Kapı 5; 6.2d'ye paralel başlayabilir |
| 7 | 6.4 Sakarya endeksi, ağırlık duyarlılığı ve uygulamaya ekleme (`tasks/faz6-sakarya-endeks.md`) | hesaplama-ajani (özellikler), model-ajani | 6.3 (yaya sayımı yok, karar 59) |
| 8 | 6.5 3D altıgen (isteğe bağlı) | veri-ajani | 6.2; en son |

Her adımdan sonra `degerlendirici` çağrılır. 6.2b ve 6.2c, 6.2'yi bekletmez: sonuçları gelince uygulamaya eklenir.

## 6.0 Faz başında kullanıcıya sorulacaklar
En fazla üç soruluk mesajlar hâlinde sorulur (karar 33).
1. **Market biçimi ve rakip tanımı:** karara bağlandı (karar 50): tek "Market" sektörü, bütün market mağazaları rakip. Soru kalmadı.
2. **Bölge toplama kuralı.** Yönetici kararı (2026-12-19): bölge skoru = çözünürlük 8 hücresinin içindeki aday hücrelerin endeks ortalaması; en az 4 aday hücresi olmayan bölge sıralanmaz ve bu sayı kartta yazılır.
3. **Rakip toleransının anlamı.** Yönetici kararı (2026-12-19): ağırlıkları değiştirmeyen bir süzgeç; kullanıcı "düşük" seçerse çevresinde rakibi çok olan bölgeler listelenmez ve kaç bölgenin elendiği yazılır. Sınırlar görev dosyasında, sonuçlara bakmadan sabitlenir.
4. **Üç profilin ağırlıkları** (kafe-restoran, ticari ofis, yazılım ofisi) hâlâ geçici onaylı (karar 11). Yönetici kararı (2026-12-19): değiştirmeden sürdürülür, uygulamada "varsayılan ağırlıklar" yazılır.
5. **`CLAUDE.md` kapsam satırı** "dört iş türü" diyor; karar 45 beşincisini ekliyor. Değişiklik metni kullanıcı onayına gelir.
6. **Teknik yığın.** Yönetici kararı (2026-12-19): Streamlit + folium (`streamlit-folium` ile). Kurulumdan önce Python 3.15 uyumu denenir (6.2 Hazırlık kontrolü).
7. **Kullanıcıya sorulan ürün tanımı kararları:** spor salonu ağırlıkları ve kalite eşiği (6.2b), yaş katmanı "değişmiyor" ölçütü (6.2c).

## 6.1 Bölge birleştirici
- **Girdi:** şehir, iş türü, ilçe listesi (isteğe bağlı), rakip toleransı. Hazır endeks dosyaları (market için yalnızca `features/endeks_market_tek_<sehir>.parquet`; eski üç biçim dosyası kullanılmaz) ve `data/islenmis/hucre_ilce_<sehir>.parquet`.
- **İş:** çözünürlük 9 hücreleri çözünürlük 8 bölgelerine toplanır (karar 3). Toplama kuralı görev dosyasında, sonuçtan önce yazılır. En iyi 3 bölge döner.
- **Sıra aralığı:** her bölge için sıra ve %5-%95 sıra aralığı. Aralık, ağırlık denemelerinin her birinde bölgeler yeniden sıralanarak hesaplanır; hücre aralıklarının ortalaması alınmaz. İlçe ya da rakip süzgeci seçilince sıranın bütün şehirdeki mi, seçilenler içindeki mi olduğu görev dosyasında tanımlanır ve kartta yazılır.
- **İlçe sınırını aşan bölge:** bölge, aday hücrelerinin çoğunun bulunduğu ilçeye yazılır; birden çok ilçe varsa kartta belirtilir (öneri).
- **Çıktı:** `tools/bolge_birlestir.py`, `tests/test_bolge.py`, `data/uygulama/<sehir>/` altında hazır katmanlar (git dışı), kısa rapor. Görev: `tasks/faz6-bolge-birlestir.md`.
- **Başarı ölçütü:** testler boş sonucu, tek hücreli bölgeyi, ilçe süzgecini, eşit skorları ve kısmi kapsamı içerir; İstanbul için elle seçilen 3 bölgenin skoru değerlendirici tarafından bağımsız hesapla doğrulanır; aynı girdi her zaman aynı sonucu verir.

## 6.2 Streamlit uygulaması (yerel)
- **Girdiler:** şehir, ilçe, iş türü, rakip toleransı. Sektör listesi: Market, Kafe-restoran, Ticari ofis, Yazılım ofisi (6.2b'den sonra Spor salonu). Market tek sektördür; indirim, süpermarket ve mahalle market ayrımı yoktur (karar 50). **Çıktılar:** etkileşimli harita, üç bölge kartı, CSV ve KML. Uygulama eğitim ve hesap yapmaz; yalnızca hazır katmanları okur.
- **Harita:** OSM karosu zemin olarak kullanılabilir; veri olarak okunmaz, altında "© OpenStreetMap contributors" yazar (karar 9).
- **Kart:**
  - Sıra ve aralık birlikte, ör. "Sıra 2 (ağırlıklar değişince 1-9)".
  - Altında: "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."
  - "Neden önerildi": en etkili üç etken, sade Türkçe adlarla.
  - Rakip sayısı ve neyin sayıldığı. Sayı 0 ise "rakip yok" yazılmaz, "veri kaynağında kayıtlı rakip yok" yazılır. Market kartında not (karar 50): "Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor." Sayılar şehre göre veri dosyasından okunur.
- **Yasak ifadeler:** sonuç ekranında, dışa aktarılan dosyalarda (CSV, KML) ve Faz 6'da yeni yazılan kullanıcıya dönük belgelerde (ör. `reports/uygulama-ornekleri.md`) "doğrulandı" (karar 52), "güven", "olasılık", "doğruluk yüzdesi" (karar 44) ve "model destekli" (karar 39) kullanılmaz. Eski raporlar tarihsel kayıttır, değiştirilmez (yönetici kararı, 2026-12-19). Otomatik test, metni küçük harfe çevirip (Türkçe İ/ı dahil) şu kökleri arar: `doğrulandı`, `güven`, `olasılı`, `doğruluk yüzdesi`, `model destekli`. "Doğrulanmamış" (karar 51'in zorunlu notu) bu köklerle eşleşmez ve izinlidir; test bunu da sınar.
- **Kapsam uyarısı:** kısmi kapsamlı ilçede kapsama oranıyla uyarı; hiç kapsanmayan ilçe seçilemez (karar 6, 17). Bilinen veri eksikleri (BİM: Sakarya'da 3, İstanbul'da 75 kayıt) yazılır.
- **İş türü kalite etiketi** (karar 52; sonuç dosyasından okunur, koda elle yazılmaz). Bütün iş türleri "yalnızca endeks" etiketlidir. Yönetici kararı (2026-12-19):
  - **Kaynak ve anahtarlar:** düzey yalnızca `models/geriye_test_market_tek_istanbul.json` içindeki, sonuçlardan önce kayıtlı temel çizgilere (yalnızca nüfus, yalnızca toplam POI) göre fark etiketlerinden çıkarılır (yol: `yaya_akisi.endeks.<anahtar>.temel_cizgi.{nufus_10dk,poi_10dk}.fark_yorumu`). Anahtarlar: Market = `market_tek`; kafe-restoran, ticari ofis, yazılım ofisi kendi anahtarlarıyla. Eski üç biçimin anahtarları (`market_indirim` vb.) okunmaz. `models/merkezilik_temel_cizgi_istanbul.json` düzeyi belirlemez; yalnızca bilgi olarak gösterilir (sonradan eklenen bilgi amaçlı karşılaştırma).
  - **Zayıf** (en az bir fark "temel çizgiden düşük"; bugünkü sonuçla Market; ayrıca 6.2b kalite kontrolü 40/50'yi geçmeyen iş türü, karar 53): "Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerin altında kaldı: {çizgi adları}." Çizgi adları dosyadan üretilir.
  - **Zayıf, kalite kontrolü nedeniyle** (6.2b kalite kontrolü 40/50'yi geçmeyen iş türü; karar 53): "Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde 40/50 eşiğini geçmedi ({sonuç}/50)." Sonuç kalite kontrolü sonuç dosyasından okunur (`models/kalite_kontrol_<iş türü>_<şehir>.json`). Kesin sayı yoksa üst sınır yazılır ("en çok 37/50"); etiketin kaynağı da gösterilir: "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı." (karar 55). Spor salonu kartında ek not (değer dosyadan): "Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939)."
  - **Sınırlı** (hiçbir fark "temel çizgiden düşük" değil ve en az biri "ayırt edilemiyor"; bugünkü sonuçla kafe-restoran, ticari ofis, yazılım ofisi): "Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerden ayırt edilemedi: {çizgi adları}."
  - **Orta** (bütün farklar "temel çizgiden yüksek"; bugün hiçbir iş türü): "Yalnızca endeks. İstasyon yolcu sayısıyla uyumu basit temel çizgilerden yüksek." Spearman 0,4'ün altındaysa "0,4 eşiğini geçmedi" eki zorunludur.
  - **Henüz sınanmadı** (sonuç dosyasında anahtarı olmayan iş türü, ör. spor salonu; Sakarya ekranında bütün iş türleri "Henüz sınanmadı"dır, yalnızca daha zayıf etiket gerektiren kontrol varsa (spor salonu, Zayıf) o korunur; karar 59). Tanınmayan bir `fark_yorumu` değeri gelirse uygulama etiket göstermez, açık hata verir.
  - Yaya akışı Spearman değeri ve aralığı **bütün iş türlerinde** etiketin yanında gösterilir (karar 48); Market tek satırdır (karar 50; karar 43'ün üç biçim kuralı yalnızca eski sonuçlar için geçerlidir). Market kartında ek satır: "Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi." Kaynak: `models/yerlesim_istanbul_market.json` → `bootstrap.fark.ana_eksi_nufus` (aralık 0'ı içeriyorsa bu metin; içermiyorsa metin dosyadan üretilir).
  - Zayıf etiket görsel olarak da Sınırlı'dan ayrılır (ör. farklı renk); test, bugünkü dosyalarla Market'in Zayıf, diğer üçünün Sınırlı çıktığını, uydurma dosyalarla dört düzeyin ve hata durumunun doğru seçildiğini sınar.
- **"Çok yakın" cümlesi:** `app/sorgu.py` içindeki `YAKIN_ESIK = 0,9` ajanın koyduğu, kaynaksız bir sabittir; yalnızca kartta "nüfus sıralamasına çok yakın" cümlesinin seçilip seçilmeyeceğini belirler, ölçüt ya da karar değildir (yönetici notu, 2026-12-22).
- **Kalite etiketinin kaynağı:** bölge katmanları (6.1, `data/uygulama/<sehir>/`) kalite etiketini içermez; uygulama etiketi her açılışta yukarıdaki sonuç dosyalarından okur.
- **Sınırlılık notu** (2026-12-22'den beri karar 56 geçerli: ekranda sade metin, tam metin "Ayrıntılar ve sınırlılıklar" bölümünde ve CSV/KML'de; aşağıdaki ilk kural tarihsel kayıttır) her sonuçta görünür (karar 51, aynen): "Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir." Buna karar 39'daki not, "kira ve bütçe bilgisi içermez" (karar 8), veri sürümü ve atıflar eklenir. Sakarya ekranı için karar 59 geçerlidir (İstanbul sınaması Sakarya için geçerli gösterilmez); spor salonu eki karar 56-58 ile uygulandı.
- **Kullanım kaydı:** sorgular yalnızca yerelde, tarih, iş türü ve bölgeyle tutulur (ileriye dönük test için; `reports/rapor4.md` Bölüm 6). Öneri: varsayılan açık, git dışı, kişisel bilgi yok.
- **Hazırlık kontrolü:** `streamlit` ve `streamlit-folium` kurulu değil (`folium` kurulu). Projenin Python sürümüyle (3.15) çalıştıkları kurulumdan önce denenir; çalışmazsa kullanıcıya bildirilir.
- **Çıktı:** `app/uygulama.py`, `app/sorgu.py`, `app/harita.py`, `tests/test_sorgu.py`, `requirements.txt`, `reports/uygulama-ornekleri.md` (üç örnek sorgu).
- **Her sonuç ekranında üç madde** (Kapı 6): sıra aralığı kartı, kapsam uyarısı (kısmi kapsamda), iş türü kalite etiketi. Her biri için ekran düzeyinde otomatik test vardır; biri eksikse ekran sonuç göstermez.
- **Başarı ölçütü:** uygulama açılıyor; hatalı girdide açık mesaj var; sıra aralığı, kapsam uyarısı, kalite etiketi, sınırlılık notu ve yasak ifadeler için otomatik test var; CSV ve KML aynı notları taşıyor; işletme adı hiçbir çıktıda yok.

## 6.2b Spor salonu: beşinci iş türü (karar 45)
- Önce yalnızca endeks. Tanım: yalnızca Overture `taxonomy.primary = gym` (yalnızca spor salonu). Pilates ve yoga stüdyoları dışarıda. Ağırlıklar ve kalite kontrolü eşiği kullanıcı onayıyla kesinleşir.
- **Sıra:**
  1. Profil taslağı: bileşenler, işaretler ve "varsayılan" ağırlıklar; her biri gerekçeli. Nüfus, ulaşım, ofis ve okul yoğunluğu ile rakip ya da kümeleşme bileşeninin yönü açıkça sorulur.
  2. Kullanıcı onayı.
  3. Endeks, ağırlık duyarlılığı ve diğer endekslerle benzerlik (ilk 20 ortaklığı, Spearman).
  4. Kalite kontrolü: kural ve seed örnekten önce commit edilir; 50 örnek, eşik 40/50. Elle bakış gerekirse satır sayısı ve süre önce bildirilir. Adlı dosyalar git dışı (kural 14).
- 40/50 geçilmezse "yalnızca endeks" ve **Zayıf** etiketle çıkar ve bu raporlanır (karar 53). Yerleşim modeli ayrıca onay ister. Taslak görevi: `tasks/faz6-spor-salonu-profil.md`.
- Öneri: istasyon yolcu testi spor salonu için çalıştırılırsa eşik (0,4) ve birim listesi değişmez; sonuç ne olursa olsun yazılır.

## 6.2c Yaş katmanı ölçümü: 20-34 (karar 45)
- **Kaynak:** WorldPop R2025A yaş-cinsiyet, 100 m, 2025, CC BY 4.0. Gruplar: 20-24, 25-29, 30-34. Dosya adları, boyutlar ve yaş oranlarının idari düzeyi indirmeden önce doğrulanır.
- **Bilinen erişim sorunu:** `data.worldpop.org` bağlantıyı zaman zaman kesiyor; indirme yeniden deneyen araçla yapılır, olmazsa kullanıcıya bildirilir.
- **Önce ölçüm:** hücre başına 20-34 payının (20-34 nüfusu / toplam nüfus) ilçe içinde değişip değişmediği.
- **"Değişmiyor" ölçütü (kullanıcı onayı, karar 53):** ilçelerin en az yarısında, yalnızca aday hücrelerde, 20-34 payının %10-%90 aralığı 2 yüzde puandan darsa "değişmiyor" sayılır. 2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur. Görev: `tasks/faz6-yas-katmani.md`.
- Sonuç kullanıcıya gösterilir. Değişmiyorsa katman eklenmez ve uygulamada hedef kitle filtresi olmaz.
- Eklenirse uygulamada "20-34" yazılır ("18-35" değil) ve kartta şu ifade yer alır: "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez."

## 6.3 Sakarya veri hattı
- Faz 1 hattı şehir parametresiyle çalışır: sınır, nüfus, POI, H3, gece ışığı, ulaşım POI'leri. OSM kaynaklı yol ve bina verisi yok (karar 1, 19).
- Ham Sakarya POI dosyaları ilçe birleşimiyle zorunlu olarak kırpılır; kontrol değerleri places 29.078, market 931 (`reports/degerlendirme-faz5-sakarya-poi.md`). `h3_indirge` için ilçe birleşimi poligonuyla evren süzgeci bu adımda yazılır.
- POI kapsamının İstanbul'a göre eksikliği (hücre başına POI) ölçülür ve raporlanır. BİM'in 3 kaydı bilinen sınırlılıktır (karar 23).
- **Kullanıcının işi (karar 59 ile kalktı, 2026-12-22):** Sakarya yaya sayımı yapılmayacak; kullanıcı sahaya inemiyor. Sakarya yaya akışı testi "yapılamadı" (gerekçe: saha sayımı yapılmadı); yerine vekil ya da uydurma veri konmaz. 6.3b'de yazılan kural, araç ve form "uygulanmadı (kullanıcı kararı)" notuyla saklanır, denetlenmemiştir (`tasks/faz6-sakarya-yaya-kural.md`). Eski metin: "20-30 noktada yaya sayımı, her noktada sabah, öğle ve akşam 15 dakika. Dosya: `data/ham/yaya/sakarya_yaya_sayim.csv`."
- **Başarı ölçütü:** İstanbul çıktılarının SHA-256 değerleri değişmez.

## 6.4 Sakarya endeksi ve testleri
- Market profili `models/profiller_v2/market.json`, araç `tools/market_tek.py` (karar 50); `endeks_calistir.py` eski üç biçimi ürettiği için market için kullanılmaz.
- Endeks ve ağırlık duyarlılığı. Yaya sayımı Spearman'ı yok: Sakarya yaya akışı testi "yapılamadı" (karar 59). Başka bir ölçüm yaya akışı sınaması ya da doğrulama gibi sunulmaz.
- Şehirler arası aktarım: **yapılamadı** (karar 60). Test teknik olarak çalıştırılabilirdi; zincir bilgisi %48,7 eksik, BİM 2 kayıt ve model İstanbul'da da nüfus sıralamasından ayırt edilemediği için sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı. Gerekçe `reports/sakarya-rapor.md`'ye yazılır.
- **Çıktı:** `data/uygulama/sakarya/`, `reports/sakarya-rapor.md`; uygulamada şehir listesine eklenir.
- **Ekran notu (karar 58, görünen metni karar 59):** Sakarya sonuç ekranında görünür ve düz dilli not: "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik." CSV ve KML aynı notu taşır. Dayanak sayılar (6.3 kapsam çıktısı, `tools/poi_kapsam.py`) veri dosyasından okunur ve Ayrıntılar'da yer alır. İstanbul'daki sınama sonuçları Sakarya için geçerliymiş gibi gösterilmez.

## 6.5 İsteğe bağlı son iş: 3D altıgen görünümü (karar 46)
- En sonda yapılır; diğer adımların hiçbiri buna bağlı değildir. Altıgen yüksekliği endeksi gösterir. Bina modeli yok (karar 19). Yeni bilgi eklemez; Kapı 6'nın koşulu değildir.

## Faz 6 boyunca
- Ciro ve siyasi veri yok; `data/firma/` uygulamaya girmez.
- Öneri: Overture Ekim ve Aralık 2026 arşivleri Faz 6 endeksinde de kullanılmaz; sürüm değişikliği ayrı kullanıcı kararıdır.
- Kapı 6 maddeleri: `tasks/kapi-kontrol-listesi.md`.
