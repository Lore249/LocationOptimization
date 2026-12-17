# Faz 6 — Görev taslağı (uygulama ve Sakarya)

Tarih: 2026-12-15; görev düzeyinde genişletildi 2026-12-16. **Durum: TASLAK.** Kapsam onayı: karar 44-46. Yanında karar numarası olmayan her satır yöneticinin önerisidir, onaylı değildir.
**Kapı 5 geçmeden Faz 6 kodu yazılmaz** (karar 49). Her adım başlarken kendi `tasks/faz6-<ad>.md` dosyası yazılır; bu dosya sıra ve kapsam içindir.
Dayanak: `reports/rapor4.md` Bölüm 5 ve Faz 6; çelişen yerde `tasks/kararlar-faz5.md` geçerlidir (kira ve bütçe yok: karar 8; market sıralaması endeksten: karar 39).

## Sıra ve bağımlılık

| Sıra | Adım | Sorumlu | Neye bağlı |
|---|---|---|---|
| 1 | 6.0 Başlangıç kararları | Kullanıcı, yönetici | Kapı 5 |
| 2 | 6.1 Bölge birleştirici | model-ajani | 6.0 |
| 3 | 6.2 Streamlit uygulaması (İstanbul, dört iş türü) | model-ajani | 6.1 |
| 4 | 6.2b Spor salonu | model-ajani | Kapı 5; profil ağırlıklarına kullanıcı onayı |
| 5 | 6.2c Yaş katmanı ölçümü (20-34) | veri-ajani, hesaplama-ajani | Kapı 5; "değişmiyor" ölçütüne kullanıcı onayı |
| 6 | 6.3 Sakarya veri hattı | veri-ajani | Kapı 5 |
| 7 | 6.4 Sakarya endeksi ve testleri | model-ajani | 6.3; kullanıcının yaya sayımı |
| 8 | 6.5 3D altıgen (isteğe bağlı) | veri-ajani | 6.2; en son |

Her adımdan sonra `degerlendirici` çağrılır. 6.2b ve 6.2c, 6.2'yi bekletmez: sonuçları gelince uygulamaya eklenir.

## 6.0 Faz başında kullanıcıya sorulacaklar
En fazla üç soruluk mesajlar hâlinde sorulur (karar 33).
1. **Market biçimi ve rakip tanımı:** karara bağlandı (karar 50): tek "Market" sektörü, bütün market mağazaları rakip. Soru kalmadı.
2. **Bölge toplama kuralı.** Öneri: bölge skoru = çözünürlük 8 hücresinin içindeki aday hücrelerin endeks ortalaması; en az 4 aday hücresi olmayan bölge sıralanmaz ve bu sayı kartta yazılır.
3. **Rakip toleransının anlamı.** Öneri: ağırlıkları değiştirmeyen bir süzgeç; kullanıcı "düşük" seçerse çevresinde rakibi çok olan bölgeler listelenmez ve kaç bölgenin elendiği yazılır. Sınırlar görev dosyasında, sonuçlara bakmadan sabitlenir.
4. **Üç profilin ağırlıkları** (kafe-restoran, ticari ofis, yazılım ofisi) hâlâ geçici onaylı (karar 11). Öneri: değiştirmeden sürdür, uygulamada "varsayılan ağırlıklar" yaz.
5. **`CLAUDE.md` kapsam satırı** "dört iş türü" diyor; karar 45 beşincisini ekliyor. Değişiklik metni kullanıcı onayına gelir.

## 6.1 Bölge birleştirici
- **Girdi:** şehir, iş türü, ilçe listesi (isteğe bağlı), rakip toleransı. Hazır endeks dosyaları (market için yalnızca `features/endeks_market_tek_<sehir>.parquet`; eski üç biçim dosyası kullanılmaz) ve `data/islenmis/hucre_ilce_<sehir>.parquet`.
- **İş:** çözünürlük 9 hücreleri çözünürlük 8 bölgelerine toplanır (karar 3). Toplama kuralı görev dosyasında, sonuçtan önce yazılır. En iyi 3 bölge döner.
- **Sıra aralığı:** her bölge için sıra ve %5-%95 sıra aralığı. Aralık, ağırlık denemelerinin her birinde bölgeler yeniden sıralanarak hesaplanır; hücre aralıklarının ortalaması alınmaz. İlçe ya da rakip süzgeci seçilince sıranın bütün şehirdeki mi, seçilenler içindeki mi olduğu görev dosyasında tanımlanır ve kartta yazılır.
- **İlçe sınırını aşan bölge:** bölge, aday hücrelerinin çoğunun bulunduğu ilçeye yazılır; birden çok ilçe varsa kartta belirtilir (öneri).
- **Çıktı:** `tools/bolge_birlestir.py`, `tests/test_bolge.py`, `data/uygulama/<sehir>/` altında hazır katmanlar (git dışı önerilir), kısa rapor.
- **Başarı ölçütü:** testler boş sonucu, tek hücreli bölgeyi, ilçe süzgecini, eşit skorları ve kısmi kapsamı içerir; İstanbul için elle seçilen 3 bölgenin skoru değerlendirici tarafından bağımsız hesapla doğrulanır; aynı girdi her zaman aynı sonucu verir.

## 6.2 Streamlit uygulaması (yerel)
- **Girdiler:** şehir, ilçe, iş türü, rakip toleransı. Sektör listesi: Market, Kafe-restoran, Ticari ofis, Yazılım ofisi (6.2b'den sonra Spor salonu). Market tek sektördür; indirim, süpermarket ve mahalle market ayrımı yoktur (karar 50). **Çıktılar:** etkileşimli harita, üç bölge kartı, CSV ve KML. Uygulama eğitim ve hesap yapmaz; yalnızca hazır katmanları okur.
- **Harita:** OSM karosu zemin olarak kullanılabilir; veri olarak okunmaz, altında "© OpenStreetMap contributors" yazar (karar 9).
- **Kart:**
  - Sıra ve aralık birlikte, ör. "Sıra 2 (ağırlıklar değişince 1-9)".
  - Altında: "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."
  - "Neden önerildi": en etkili üç etken, sade Türkçe adlarla.
  - Rakip sayısı ve neyin sayıldığı. Sayı 0 ise "rakip yok" yazılmaz, "veri kaynağında kayıtlı rakip yok" yazılır. Market kartında not (karar 50): "Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor." Sayılar şehre göre veri dosyasından okunur.
- **Yasak sözcükler:** sonuç ekranında ve dışa aktarılan dosyalarda "güven", "olasılık", "doğruluk yüzdesi" (karar 44) ve "model destekli" (karar 39) kullanılmaz.
- **Kapsam uyarısı:** kısmi kapsamlı ilçede kapsama oranıyla uyarı; hiç kapsanmayan ilçe seçilemez (karar 6, 17). Bilinen veri eksikleri (BİM: Sakarya'da 3, İstanbul'da 75 kayıt) yazılır.
- **İş türü kalite etiketi** (sonuç dosyasından okunur, koda elle yazılmaz):
  - Market: "Endeks; yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi." Yaya akışı sonucu tek satırdır (karar 50; karar 43'ün üç biçim kuralı yalnızca eski sonuçlar için geçerlidir). Değer, yeni market endeksinin sonuç dosyasından okunur. "Geçti" başarı ya da kanıt anlamına gelmez.
  - Kafe-restoran, ticari ofis, yazılım ofisi: "Yalnızca endeks, yerleşim modeli yok."
  - Yaya akışı sonucu **bütün iş türlerinde** gösterilir (karar 48).
  - Kalite kontrolü henüz yapılmamış iş türü: "Henüz sınanmadı."
- **Sınırlılık notu** her sonuçta görünür (karar 48, aynen): "Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (altı endeksin hiçbiri); göreli, doğrulanmamış bir ön eleme göstergesidir." (Yeni Market sonucundan sonra metin kullanıcı onayıyla güncellenir; o zamana kadar karar 50'deki ek cümleyle kullanılır.) Buna karar 39'daki not, "kira ve bütçe bilgisi içermez" (karar 8), veri sürümü ve atıflar eklenir. Öneri (kullanıcıya sorulacak): Sakarya ekranına "bu test İstanbul'da yapıldı", spor salonuna "bu endeks teste girmedi" eki.
- **Kullanım kaydı:** sorgular yalnızca yerelde, tarih, iş türü ve bölgeyle tutulur (ileriye dönük test için; `reports/rapor4.md` Bölüm 6). Öneri: varsayılan açık, git dışı, kişisel bilgi yok.
- **Hazırlık kontrolü:** `streamlit` ve `streamlit-folium` kurulu değil (`folium` kurulu). Projenin Python sürümüyle (3.15) çalıştıkları kurulumdan önce denenir; çalışmazsa kullanıcıya bildirilir.
- **Çıktı:** `app/uygulama.py`, `app/sorgu.py`, `app/harita.py`, `tests/test_sorgu.py`, `requirements.txt`, `reports/uygulama-ornekleri.md` (üç örnek sorgu).
- **Başarı ölçütü:** uygulama açılıyor; hatalı girdide açık mesaj var; sıra aralığı, kapsam uyarısı, kalite etiketi, sınırlılık notu ve yasak sözcükler için otomatik test var; CSV ve KML aynı notları taşıyor; işletme adı hiçbir çıktıda yok.

## 6.2b Spor salonu: beşinci iş türü (karar 45)
- Önce yalnızca endeks. Tanım: yalnızca Overture `taxonomy.primary = gym`. Pilates ve yoga stüdyoları dışarıda.
- **Sıra:**
  1. Profil taslağı: bileşenler, işaretler ve "varsayılan" ağırlıklar; her biri gerekçeli. Nüfus, ulaşım, ofis ve okul yoğunluğu ile rakip ya da kümeleşme bileşeninin yönü açıkça sorulur.
  2. Kullanıcı onayı.
  3. Endeks, ağırlık duyarlılığı ve diğer endekslerle benzerlik (ilk 20 ortaklığı, Spearman).
  4. Kalite kontrolü: kural ve seed örnekten önce commit edilir; 50 örnek, eşik 40/50. Elle bakış gerekirse satır sayısı ve süre önce bildirilir. Adlı dosyalar git dışı (kural 14).
- 40/50 geçilmezse "yalnızca endeks" etiketiyle kalır. Yerleşim modeli ayrıca onay ister.
- Öneri: istasyon yolcu testi spor salonu için çalıştırılırsa eşik (0,4) ve birim listesi değişmez; sonuç ne olursa olsun yazılır.

## 6.2c Yaş katmanı ölçümü: 20-34 (karar 45)
- **Kaynak:** WorldPop R2025A yaş-cinsiyet, 100 m, 2025, CC BY 4.0. Gruplar: 20-24, 25-29, 30-34. Dosya adları, boyutlar ve yaş oranlarının idari düzeyi indirmeden önce doğrulanır.
- **Bilinen erişim sorunu:** `data.worldpop.org` bağlantıyı zaman zaman kesiyor; indirme yeniden deneyen araçla yapılır, olmazsa kullanıcıya bildirilir.
- **Önce ölçüm:** hücre başına 20-34 payının (20-34 nüfusu / toplam nüfus) ilçe içinde değişip değişmediği.
- **"Değişmiyor" ölçütü** görev dosyasında, veriye bakılmadan yazılır ve kullanıcı onaylar. Öneri: ilçelerin en az yarısında hücre payının %10-%90 aralığı 2 yüzde puandan darsa "değişmiyor" sayılır. 2 puan bir varsayımdır; kaynağı yoktur.
- Sonuç kullanıcıya gösterilir. Değişmiyorsa katman eklenmez ve uygulamada hedef kitle filtresi olmaz.
- Eklenirse uygulamada "20-34" yazılır ("18-35" değil) ve kartta şu ifade yer alır: "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez."

## 6.3 Sakarya veri hattı
- Faz 1 hattı şehir parametresiyle çalışır: sınır, nüfus, POI, H3, gece ışığı, ulaşım POI'leri. OSM kaynaklı yol ve bina verisi yok (karar 1, 19).
- Ham Sakarya POI dosyaları ilçe birleşimiyle zorunlu olarak kırpılır; kontrol değerleri places 29.078, market 931 (`reports/degerlendirme-faz5-sakarya-poi.md`). `h3_indirge` için ilçe birleşimi poligonuyla evren süzgeci bu adımda yazılır.
- POI kapsamının İstanbul'a göre eksikliği (hücre başına POI) ölçülür ve raporlanır. BİM'in 3 kaydı bilinen sınırlılıktır (karar 23).
- **Kullanıcının işi:** 20-30 noktada yaya sayımı, her noktada sabah, öğle ve akşam 15 dakika. Dosya: `data/ham/yaya/sakarya_yaya_sayim.csv`. Nokta seçme kuralı, endekse bakılmadan görev dosyasında yazılır.
- **Başarı ölçütü:** İstanbul çıktılarının SHA-256 değerleri değişmez.

## 6.4 Sakarya endeksi ve testleri
- Market profili `models/profiller_v2/market.json`, araç `tools/market_tek.py` (karar 50); `endeks_calistir.py` eski üç biçimi ürettiği için market için kullanılmaz.
- Endeks, ağırlık duyarlılığı, yaya sayımı Spearman'ı (aralığıyla birlikte; 20-30 nokta az olduğu için belirsizlik geniş olacaktır).
- Öneri: şehirler arası aktarım yalnızca yerleşim modeli olan iş türünde (market) yapılır; diğerlerinde "yapılamadı" ve gerekçesi yazılır.
- **Çıktı:** `data/uygulama/sakarya/`, `reports/sakarya-rapor.md`; uygulamada şehir listesine eklenir.

## 6.5 İsteğe bağlı son iş: 3D altıgen görünümü (karar 46)
- Altıgen yüksekliği endeksi gösterir. Bina modeli yok (karar 19). Yeni bilgi eklemez; Kapı 6'nın koşulu değildir.

## Faz 6 boyunca
- Ciro ve siyasi veri yok; `data/firma/` uygulamaya girmez.
- Öneri: Overture Ekim ve Aralık 2026 arşivleri Faz 6 endeksinde de kullanılmaz; sürüm değişikliği ayrı kullanıcı kararıdır.
- Kapı 6 maddeleri: `tasks/kapi-kontrol-listesi.md`.
