# Faz 5, Adım 5.4a: yerleşim modeli için pozitif tanımı ve kalite kontrolü (İstanbul)

Üretici: `tools/yerlesim_pozitif.py`, `tools/yerlesim_pozitif_calistir.py`, `tools/yerlesim_pozitif_rapor.py`. Görev: `tasks/faz5-yerlesim-a.md`, düzeltme: `tasks/faz5-yerlesim-a-duzeltme1.md`, kesinleştirme: `tasks/faz5-yerlesim-a-kesinlestirme.md`, tanım 2: `tasks/faz5-yerlesim-a-tanim2.md`. Overture sürümü 2026-11-18.0; hücre = H3 çözünürlük 9; sayılar kodla üretildi (`models/yerlesim_pozitif_ham_istanbul.json`).

**Ne değildir:** Bu adımda model kurulmadı, skor veya tahmin üretilmedi. Yalnızca pozitif (mevcut işletme) tanımı, kalitesi ve sızıntı listesi var. Pozitif etiket bir vekil etikettir; ciro, satış veya talep tahmini değildir. Etiketsiz hücre negatif değildir (pozitif-etiketsiz öğrenme). Endeks dosyaları, profiller ve ağırlıklar değişmedi.

**Sonuç özeti (kesinleştirme ve tanım 2 sonrası):** Market ve kafe-restoran için son etiket (kontrol kararlarıyla: Claude önerisiyle, kullanıcı onaylı; Bölüm 10), ticari ofis ve yazılım ofisi için tanım 2'nin yeni 50 örneği (ajan etiketi; Bölüm 11) kullanıldı. 50 örnek etiketinde sabit eşiğe (en az 40/50 'uygun') ulaşan iş türleri: Market; ulaşmayan ve ertelenmesi önerilenler: Ticari ofis, Yazılım ofisi; ertele önerilenler için kullanıcıya sorulur. Market: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı. Kafe-restoran bu listeden ayrıdır ve kullanıcıya sorulmaz: Kafe-restoran ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok (son etiket 36/50 'uygun', eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda). Ticari ofis ve yazılım ofisi: ticari ofis 12/50 uygun, eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda; yazılım ofisi 19/50 uygun, eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda. Etiketler yalnızca ad, kategori ve güvene dayanır; 'şüpheli' çoğunlukla 'addan anlaşılmıyor' demektir. Kesin karar kullanıcıdadır; tanım 1 kontrol tablosu `reports/yerlesim-pozitif-kontrol-istanbul.md`, tanım 2 kontrol tablosu `reports/yerlesim-pozitif-kontrol-tanim2-istanbul.md` (ikisi de git dışı).

## 1. Pozitif kategori kümesi (tanım 1)

Küme, profilin `rakip_kumelesme.kategoriler` alanıdır (`models/profiller/*.json`); market için endeksin rakip saydığı kategoriler. Pozitif POI = kümedeki kategoriye sahip ve `permanently_closed` olmayan kayıt (market: marketler dosyasındaki mağaza noktaları; toptan ve mağaza dışı adlar zaten dışarıda). Kümeleşme bileşeni olan profillerde küme, bileşenin kümesiyle birebir aynı olduğu kodla doğrulandı.

**Kalıcı kapalı süzgeci:** bu Overture sürümünde (2026-11-18.0) `permanently_closed` süzgecinin pozitif kümelerden düşürdüğü kayıt sayısı: market 0, kafe-restoran 0, ticari ofis 0, yazılım ofisi 0 (Overture'daki kategorili kayıtlar üzerinden sayıldı; geçici kapalı kayıtlar pozitifte kalır: market 0, kafe-restoran 0, ticari ofis 0, yazılım ofisi 0).

| İş türü | Pozitif kategori kümesi (taxonomy.primary) | Kategori başına pozitif POI |
|---|---|---|
| Market | convenience_store, discount_store, grocery_store, superstore | grocery_store: 7.980, convenience_store: 1.206, superstore: 248, discount_store: 126 |
| Kafe-restoran | cafe, coffee_shop, fast_food_restaurant, restaurant, turkish_restaurant | restaurant: 11.009, cafe: 10.629, coffee_shop: 5.548, turkish_restaurant: 4.972, fast_food_restaurant: 3.404 |
| Ticari ofis | corporate_or_business_office, coworking_space | corporate_or_business_office: 1.402, coworking_space: 407 |
| Yazılım ofisi | information_technology_company, software_development | software_development: 1.986, information_technology_company: 1.108 |

Market kaynağı: Overture'da market kategorili kayıt 9.646; marketler dosyası 9.615 (kapalı ve mağaza dışı ad süzgeciyle), bunlardan mağaza 9.560, toptan 55 (rakip sayımına girmez, pozitife de alınmadı). `supermarket` kategorisinde bu sürümde kayıt yoktur; süpermarket formatı `superstore` ile beslenir. Format kırılımı Bölüm 3'tedir.

**Pozitife alınmayan, veride görülen yakın kategoriler** (yalnızca bilgi; kümeye eklenmedi; ekleme kararı kullanıcıdadır; eklenirse profildeki kümeleşme/sızıntı eşlemesi de değişir):

| İş türü | Alınmayan yakın kategori: Overture'daki kayıt sayısı |
|---|---|
| Market | warehouse_club_store: 1.569, health_food_store: 572, liquor_store: 329, candy_store: 315, farmers_market: 246, food_and_beverage_store: 164, produce_store: 144, organic_grocery_store: 132, specialty_foods_store: 50 |
| Kafe-restoran | bakery: 4.209, bar: 1.717, dessert_shop: 1.398, tea_room: 750, pub: 673, diner: 432, smoothie_juice_bar: 180, internet_cafe: 111, bubble_tea_shop: 34, food_court: 31 |
| Ticari ofis | bank_or_credit_union: 2.368, government_office: 2.195, office_supply_store: 668, b2b_business_management_service: 78, business_consulting: 21 |
| Yazılım ofisi | it_service_and_computer_repair: 781, web_designer: 534, computer_store: 278, b2b_science_and_technology_service: 255, computer_hardware_company: 189, web_hosting_service: 6, it_consultant: 4 |

Kafe-restoran için kümenin dışında kalan çok sayıda restoran alt türü (ör. kebap, pizza, deniz ürünleri, kahvaltı) ve pastane/fırın vardır; küme profildeki beş kategoriyle sınırlı tutuldu. Bu, pozitifleri eksik sayar (etiketsiz hücreler arasında gerçekte kafe-restoran olanlar vardır); etkisi ölçülmedi.

## 2. Etiket kuralı

Aday hücre (karar 24: il içi ve nüfus > 0 veya POI > 0) içinde en az bir pozitif POI varsa pozitiftir; diğer aday hücreler etiketsizdir. Pozitif POI'nin hücresi H3 çözünürlük 9 ile atanır; hücre tablosundaki `poi_toplam` ile tüm POI sayımı bire bir uyuştu (uyumsuz hücre 0). Aday olmayan hücrelerdeki (il dışı veya ilçesiz) pozitif POI'ler etiket üretmez.

## 3. Pozitif POI, pozitif hücre ve etiketli oran (pi_lab), tanım 1

Aday hücre sayısı 18.071; bunların 6.842'i (%37,9) kısmi kapsamlı ilçelerdedir.

| İş türü | Pozitif POI | Aday hücredeki pozitif POI | Aday dışı pozitif POI | Pozitif hücre | Etiketsiz aday hücre | pi_lab | Pozitif hücrelerin kısmi kapsamlı ilçe payı | Pozitif hücrede POI ortanca / p90 / maks | Tek POI'li pozitif hücre |
|---|---|---|---|---|---|---|---|---|---|
| Market | 9.560 | 9.309 | 251 | 4.085 | 13.986 | %22,6 | %13,8 (563/4.085) | 2 / 4 / 23 | 1.758 (%43,0) |
| Kafe-restoran | 35.562 | 34.264 | 1.298 | 5.574 | 12.497 | %30,8 | %14,2 (792/5.574) | 3 / 14 / 216 | 1.701 (%30,5) |
| Ticari ofis | 1.809 | 1.761 | 48 | 1.081 | 16.990 | %6,0 | %6,8 (74/1.081) | 1 / 3 / 13 | 730 (%67,5) |
| Yazılım ofisi | 3.094 | 3.033 | 61 | 1.370 | 16.701 | %7,6 | %7,6 (104/1.370) | 1 / 4 / 45 | 844 (%61,6) |

Karşılaştırma için: tüm aday hücrelerin kısmi kapsamlı ilçe payı %37,9. Pozitif hücrelerin payı bu paydan düşüktür; kısmi kapsamlı ilçelerde (analiz dikdörtgeninin kenarı) pozitifler görece az görünür: bu ilçelerde etiketsiz hücreler arasında kapsam dışı kalan veya Overture'da eksik işletmeler olabilir; nedeni incelenmedi.

**Market format kırılımı** (formatlar birleşik pozitiftir; kırılım yalnızca raporlanır):

| Format | Pozitif POI | Aday hücredeki pozitif POI | Pozitif hücre |
|---|---|---|---|
| mahalle market | 9.186 | 8.944 | 4.022 |
| süpermarket | 248 | 241 | 234 |
| indirim | 126 | 124 | 114 |

**Güven (Overture `confidence`) dağılımı** (bilgi amaçlı, süzgeç uygulanmadı). 'Aday hücrelerdeki' sütunlar yalnızca aday hücrelerdeki pozitif POI'lerle, 'tüm pozitif' sütunu bölgedeki tüm pozitif POI'lerle sayılmıştır:

| İş türü | Güven ortanca (aday hücrelerdeki pozitif POI) | Güven 0,5 altı oranı (aday hücrelerdeki) | Güven ≥ 0,5 pozitif POI (aday hücrelerdeki) | Güven ≥ 0,5 pozitif POI (tüm pozitif) | Yalnızca güven ≥ 0,5 POI'lerle pozitif aday hücre (pi_lab) |
|---|---|---|---|---|---|
| Market | 0,80 | %9,2 | 8.457 | 8.698 | 3.949 (%21,9) |
| Kafe-restoran | 0,79 | %16,0 | 28.790 | 29.911 | 5.266 (%29,1) |
| Ticari ofis | 0,77 | %5,7 | 1.660 | 1.706 | 1.032 (%5,7) |
| Yazılım ofisi | 0,49 | %51,4 | 1.473 | 1.509 | 890 (%4,9) |

## 4. 50 örnek kalite kontrolü: yöntem (tanım 1)

Her iş türünün aday hücrelerdeki pozitif POI'lerinden (kimlik sırasına dizilip) seed 20261210 ile 50 kayıt seçildi (yerine koymasız). Ajan her kaydı yalnızca ad, Overture kategorisi ve güven değerine bakarak, aşağıdaki iş türü başına yazılı **kural tablosuna** göre etiketledi; kural tablosu bir veri dosyasındadır (`models/yerlesim_pozitif_kural_istanbul.json`) ve etiket dosyası (`models/yerlesim_pozitif_etiket_istanbul.csv`) bu kural tablosunun koddan uygulanmasıyla üretilir; böylece aynı kalıba aynı etiket verilir. Kalite eşiği sonuçlardan önce sabitlendi: en az 40/50 'uygun' ise iş türü devam eder, altındaysa ertelenir ve kullanıcıya sorulur. Eşik ve seed'ler düzeltmede değişmedi; amaç tutarlılıktır.

### 4.1 Etiketleme kural tablosu

Adım 5.4a düzeltme 1: iş türü başına etiketleme kural tablosu. Etiket yalnızca AD, Overture kategorisi ve güven değerinden verilir (güven etiketi değiştirmez; yalnızca gerekçeye not düşülür). Kurallar sırayla denenir, ilk eşleşen geçerlidir; hiçbiri eşleşmezse 'varsayilan' uygulanır. Kalıplar ASCII'ye katlanmış küçük harfli ad üzerinde (ı->i, ş->s, ğ->g, ü->u, ö->o, ç->c, noktalama boşluk) düzenli ifadeyle aranır; 'ham:' ile başlayan kalıplar özgün adda aranır. Bu tablo ilk tur etiketleri ve değerlendirici bulguları görüldükten sonra yazıldı; bilinen satırlardan bağımsız değildir, amacı aynı kalıba aynı etiketi vermektir. Kod: tools/yerlesim_pozitif.py::kural_uygula.

- Kategori coworking_space olup ad ortak çalışma alanı sözcüğü içermiyorsa etiket ad kurallarıyla verilir; kategori uyumsuzluğu gerekçeye otomatik not düşülür (ticari ofis).
- Güven 0,5'in altındaysa gerekçeye 'güven düşük (değer)' notu koddan eklenir; etiketi değiştirmez.
- Bilinen marka/zincir adı yalnızca kural tablosunda listelenmişse uygun sayılır; tabloda olmayan markalar için bilgi kullanılmaz (varsayılan: şüpheli).

**Market** (varsayılan: şüpheli)

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| M1 | uygun değil | Semt pazarı / haftalık açık hava pazarı adı | 42, 44 | - |
| M2 | uygun değil | Ad açıkça başka bir sektörü gösteriyor | 36 | - |
| M3 | uygun | Adda 'market' sözcüğü veya listedeki zincir adı | 1, 2, 3, 4, 5, 7, 8, 9, 12, 13, 15, 16, 20, 21, 23, 25, 26, 28, 29, 30, 32, 34, 38, 39, 40, 45, 47, 48, 50 | 1, 4, 5, 7, 12, 13, 15, 16, 20, 21, 23, 25, 26, 28, 29, 30, 32, 48, 50 |
| M4 | şüpheli | Marka alanı dolu ama marka adda geçmiyor (ör. 'semt + ilçe + İstanbul' kalıbı) | 10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46 | - |
| M5 | şüpheli | Market dışı tek ürün grubu satıcısı (kasap, kuruyemiş, peynirci, manav ...) | 11, 31, 35, 41 | - |
| M6 | şüpheli | Konut sitesi adı | 6 | - |
| M7 | şüpheli | Üretim/ticaret unvanı | - | - |
| M8 | şüpheli | Büfe, pazar veya çarşı sözcüğü (semt pazarı hariç) | 37, 49 | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad işletme türünü göstermiyor | - | - |

**Kafe-restoran** (varsayılan: şüpheli)

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| K1 | uygun | Adda kafe/kahve/restoran/lokanta veya yemek türü sözcüğü (veya listedeki zincir); pastane/fırın sözcüğüyle birlikte olsa da bu kural önce gelir | 2, 3, 4, 5, 6, 8, 11, 14, 16, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 37, 40, 42, 44, 46, 47, 48, 49, 50 | 2, 4, 6, 8, 11, 14, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 44, 49, 50 |
| K2 | şüpheli | Tatlıcı, muhallebici, baklavacı, pastane, fırın (kafe/restoran sözcüğü yok) | 1, 9, 17, 41 | - |
| K3 | şüpheli | Genel yiyecek sözcüğü veya 'Gıda' unvanı, tür belirtmiyor | 10, 13, 45 | - |
| K4 | şüpheli | Site lokali veya blok adı | 15, 29 | - |
| K5 | uygun değil | Ad başka bir sektörü gösteriyor ve yemek sözcüğü yok | 12 | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad yiyecek-içecek olduğunu göstermiyor | 7, 36, 38, 39, 43 | - |

**Ticari ofis** (varsayılan: şüpheli)

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| O0 | uygun | Kategori coworking_space ve ad ortak çalışma alanı sözcüğü içeriyor | - | - |
| O1 | şüpheli | Ad bir web adresi | 15, 25 | - |
| O2 | uygun değil | Banka veya kargo ŞUBESİ | 21, 23 | - |
| O3 | uygun | Çağrı merkezi | 20 | 20 |
| O4 | uygun | Tüzel kişilik eki (Ltd, Şti, A.Ş., Limited, Holding, Group) veya 'Genel Merkez' | 1, 12, 17, 18, 40, 42 | 1, 12, 17, 18, 42 |
| O5 | uygun | Adda hizmet/büro sözcüğü (danışmanlık, hukuk, mühendislik, proje, ajans, medya, yönetim, bilişim, ofis ...) | 5, 6, 8, 9, 24, 26, 27, 31, 32, 33, 41, 49 | 6, 24, 26 |
| O6 | şüpheli | Kargo/kurye/lojistik firması (şube sözcüğü yok, tüzel ek yok) | 3, 13 | - |
| O7 | şüpheli | 'Teknoloji' / 'Technology' var ama tüzel ek ve hizmet sözcüğü yok | 30, 34, 36 | - |
| O8 | şüpheli | Sektör/esnaf adı (inşaat, tekstil, metal, elektrik, klima, stüdyo, müzik, sağlık ...) ve tüzel ek/hizmet sözcüğü yok | 2, 4, 10, 14, 19, 28, 37, 38, 43, 47 | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad ofis olduğunu göstermiyor | 7, 11, 16, 22, 29, 35, 39, 44, 45, 46, 48, 50 | - |

**Yazılım ofisi** (varsayılan: şüpheli)

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| Y1 | uygun | Adda yazılım/BT sözcüğü (yazılım, soft, bilişim, bilgi sistemleri/teknolojileri, dijital, app, AI, siber, bayt ...) | 3, 4, 5, 9, 14, 16, 18, 20, 23, 24, 26, 29, 32, 34, 39, 41, 42, 45, 46, 49 | 3, 5, 14, 18, 20, 23, 24, 26, 29, 46 |
| Y2 | uygun değil | Ad açıkça başka bir sektör (inşaat, otel, yıkama, etkinlik, belgelendirme/muayene, müşteri servis merkezi ...) | 6, 7, 11, 28, 36, 38, 50 | - |
| Y3 | şüpheli | BT eğitim/destek/servis/satış sözcüğü (yazılım sözcüğü yok) | 22 | - |
| Y4 | şüpheli | 'Teknoloji' / 'Technology' / 'Solutions' var ama yazılım/BT sözcüğü yok (tüzel ek olsa da) | 1, 21, 25, 31, 33, 44 | - |
| Y5 | şüpheli | Teknopark adı | 30 | - |
| Y6 | şüpheli | Genel danışmanlık/proje adı, BT sözcüğü yok | 37, 43 | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad yazılım/BT olduğunu göstermiyor | 2, 8, 10, 12, 13, 15, 17, 19, 27, 35, 40, 47, 48 | - |

## 5. 50 örnek sonucu (tanım 1, ajan etiketi)

Bu bölümdeki sayılar tanım 1 örneğinin AJAN etiketidir (kontrol kararlarından önce). Kontrol kararlarından sonraki son durum Bölüm 10'da (market, kafe-restoran), ticari ofis ve yazılım ofisi için daraltılmış tanımın (tanım 2) sonucu Bölüm 11'dedir.

| İş türü | Uygun | Şüpheli | Uygun değil | Eşik (≥ 40 uygun) | Ajan etiketine göre öneri (kesinleşmemiş) | Uygun + şüpheli | Not |
|---|---|---|---|---|---|---|---|
| Market | 29 | 18 | 3 | altında | **ertele** | 47 | son etiket sonucu Bölüm 10; kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı |
| Kafe-restoran | 35 | 14 | 1 | altında | **ertele** | 49 | Bölüm 10: ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok |
| Ticari ofis | 19 | 29 | 2 | altında | **ertele** | 48 | tanım 1 (iz için); tanım 2 sonucu Bölüm 11 |
| Yazılım ofisi | 20 | 23 | 7 | altında | **ertele** | 43 | tanım 1 (iz için); tanım 2 sonucu Bölüm 11 |

Okuma notları (yorum değil, ölçü ve kısıtlar):

- 'Şüpheli' çoğunlukla 'ad işletme türünü göstermiyor' demektir; açık yanlış etiket sayısı 'uygun değil' sütunudur (market 3, kafe-restoran 1, ticari ofis 2, yazılım ofisi 7). 50 kayıtlık örnek küçüktür; oranlar en kötü durumda yaklaşık ±%14 (%95 aralık) belirsizdir.
- Market: şüpheli satırların 11 tanesi kural M4'e bağlıdır (marka alanı dolu ama adda geçmeyen marka). Bu kalıp (marka alanı dolu ama adda geçmeyen) pozitif marketlerde 2.380 kayıtta (%24,9 pozitif POI) görülüyor; markalar: A101 2.341, Migros 21, Onur Market 10, Kim Market 5, Bizim Toptan 2. Marka alanı kanıtına dayanan kontrol kararıyla (Bölüm 10; Claude önerisiyle, kullanıcı onaylı) bu satırlar 'uygun' sayıldı ve market son etiket 'uygun' sayısı 40 oldu (eşiğe ulaştı); bu ajanın etiketi değildir. Market: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.
- Ticari ofis (tanım 1): 'coworking_space' kategorili 14 örnek kaydın 10 tanesi 'uygun' etiketi almadı (şüpheli veya uygun değil); kategori tek başına etiketi değiştirmez, ad kuralları uygulanır ve gerekçeye kategori uyumsuzluğu notu düşülür (kategori hatası olabilir, doğrulanmadı).
- Yazılım ofisi (tanım 1): aday hücrelerdeki pozitif POI'lerin güven ortancası 0,49, 0,5 altı oranı %51,4 (Bölüm 3); güven etiketi değiştirmez, yalnızca gerekçeye not düşülür.
- Eşik kararı değiştirilmedi; öneri eşiğin sabit uygulanmasıdır. Seçenekler (ajan uygulamadı; kullanıcı seçer): (a) pozitif tanımı daraltmak (ör. güven eşiği veya market için ad/marka koşulu), (b) kümeye kategori eklemek/çıkarmak, (c) kontrol tablosundaki kullanıcı etiketleriyle eşiği yeniden değerlendirmek, (d) iş türünü ertelemek. Sonraki adımlar: kullanıcı kararlarıyla market kontrol kararı (Bölüm 10) ve ticari ofis/yazılım ofisi tanım 2 (Bölüm 11) uygulandı.

Kullanıcı kontrol tablosu (tanım 1): `reports/yerlesim-pozitif-kontrol-istanbul.md` (git dışı, yalnızca okunur; şüpheli ve uygun değil satırların hepsi + 10 uygun satır, boş Kullanıcı sütunuyla, kural özetiyle). Örneklerin tamamı git dışı `reports/yerlesim-pozitif-ornek-istanbul.md` dosyasındadır; bu rapor yalnızca sayıları ve satır numaralarını içerir.

## 6. Sızıntı ön listesi (tanım 1)

Kural: değerlendirilen iş türünün kendi pozitif kategorisinden türeyen özellikler (rakip, kümeleşme, sektör sayımı, Huff çekim) modelden tamamen çıkarılır. Bir bileşen, türediği kategori kümesi pozitif kümeyle kesişiyorsa 'çıkacak' sayılır (`tools/yerlesim_pozitif.py::sizinti_listesi`). `poi_10dk` tüm POI'leri saydığı için pozitifleri de içerir; **karar verildi:** modelde `poi_10dk` yerine "`poi_10dk` eksi iş türünün kendi pozitif POI sayımı" (aynı 10 dk eşiği) kullanılacak (bu bölümde 'poi düzeltilmiş' diye anılır; sütunun üretimi 5.4b'dedir, burada yalnızca ortak/özgü sınıfı için hesaplandı). Ortak/özgü ayrımı `tools/endeks_ozgu.py::ortak_ozgu_ayrimi` ile (ham sütun değerleri birebir eşitse ortak) üç farklı sütun kümesiyle yapıldı: **mevcut sütunlar, 4 profil** (market de karşılaştırmaya katılır), **mevcut sütunlar, 3 profil** (5.3d raporundaki gibi yalnızca kafe/ofis/yazılım) ve **düzeltilmiş sütunlar, 4 profil** (`poi` yerine düzeltilmiş `poi`). Düzeltilmiş sütunlarla 3 ve 4 profilli ayrım aynı çıktı (kodla doğrulandı).

Düzeltilmiş `poi` (yalnızca `poi` bileşeni olan iş türleri):

| İş türü | `poi_10dk` toplamı (aday hücreler) | Kendi pozitif POI sayımı toplamı | Düzeltilmiş `poi` toplamı | Kendi sayımın payı | Düzeltilmiş `poi` en küçük değer |
|---|---|---|---|---|---|
| Market | 4.203.401 | 93.834 | 4.109.567 | %2,2 | 0 |
| Ticari ofis | 4.203.401 | 17.701 | 4.185.700 | %0,4 | 0 |

Düzeltilmiş `poi` sütunları iş türleri arasında artık birebir eşit değildir (her biri kendi kategorisini düşer); sütun eşitliği kuralına göre özgü olurlar. Ama düzeltme `poi_10dk` toplamının yalnızca küçük bir kısmını düşürdüğü için (yukarıdaki pay), özgü sınıfı **biçimseldir**: düzeltilmiş `poi` büyük ölçüde ortak kentsel yoğunluk bilgisi taşımaya devam eder (yakınlık ölçülmedi). Bu yüzden 'özgü' ifadesi iş türüne özgü ayrışma kanıtı değildir.

### Market

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| nufus | 0,35 | - | yok | ortak | ortak | ortak | kafe_restoran.nufus, ticari_ofis.nufus, yazilim_ofisi.nufus | kafe_restoran.nufus, ticari_ofis.nufus, yazilim_ofisi.nufus |
| isik | 0,15 | - | yok | ortak | ortak | ortak | kafe_restoran.isik, ticari_ofis.isik, yazilim_ofisi.isik | kafe_restoran.isik, ticari_ofis.isik, yazilim_ofisi.isik |
| poi | 0,10 | tüm POI (`poi_10dk`) | KISMİ: tüm POI'yi sayar (değiştirilecek) | ortak | ortak | özgü | ticari_ofis.poi | - |
| rakip | 0,15 | convenience_store, discount_store, grocery_store, superstore | TAM (çıkar) | özgü | özgü | özgü | - | - |
| cekim | 0,25 | convenience_store, discount_store, grocery_store, superstore | TAM (çıkar) | özgü | özgü | özgü | - | - |

- **Modelden çıkacak bileşenler (tam sızıntı):** rakip, cekim (profil ağırlığı 0,40).
- **Değiştirilecek bileşen (karar verildi):** poi (profil ağırlığı 0,10): modelde `poi_10dk` yerine `poi_10dk` eksi iş türünün kendi kategorisi kullanılacak.
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** YOK (özgü bileşen kalmıyor).
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** poi.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): nufus, isik.
- **Mevcut sütunlarla bu iş türünde hiç özgü bileşen kalmıyor:** kalan bileşenler diğer iş türleriyle aynı sütunlardır; düzeltilmiş `poi` ile yalnızca `poi` özgü hâle gelir (biçimsel, yukarıdaki açıklama). Ayrışma kaynağı kalan ortak bileşenlerden gelemez.

### Kafe-restoran

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| ofis_okul_yogunlugu | 0,25 | college_university, corporate_or_business_office, coworking_space, high_school | yok | özgü | özgü | özgü | - | - |
| nufus | 0,20 | - | yok | ortak | ortak | ortak | market.nufus, ticari_ofis.nufus, yazilim_ofisi.nufus | market.nufus, ticari_ofis.nufus, yazilim_ofisi.nufus |
| isik | 0,10 | - | yok | ortak | ortak | ortak | market.isik, ticari_ofis.isik, yazilim_ofisi.isik | market.isik, ticari_ofis.isik, yazilim_ofisi.isik |
| ulasim | 0,10 | bus_station, metro_station, train_station | yok | ortak | ortak | ortak | ticari_ofis.ulasim, yazilim_ofisi.ulasim | ticari_ofis.ulasim, yazilim_ofisi.ulasim |
| cekim_noktalari | 0,10 | beach, park, shopping_mall | yok | özgü | özgü | özgü | - | - |
| kumelesme | 0,25 | cafe, coffee_shop, fast_food_restaurant, restaurant, turkish_restaurant | TAM (çıkar) | özgü | özgü | özgü | - | - |

- **Modelden çıkacak bileşenler (tam sızıntı):** kumelesme (profil ağırlığı 0,25).
- Değiştirilecek bileşen: yok (profilde `poi` bileşeni yok).
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** ofis_okul_yogunlugu, cekim_noktalari.
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** ofis_okul_yogunlugu, cekim_noktalari.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): nufus, isik, ulasim.

### Ticari ofis

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| ofis_yogunlugu | 0,30 | corporate_or_business_office, coworking_space | TAM (çıkar) | ortak | ortak | ortak | yazilim_ofisi.diger_ofisler | yazilim_ofisi.diger_ofisler |
| ulasim | 0,20 | bus_station, metro_station, train_station | yok | ortak | ortak | ortak | kafe_restoran.ulasim, yazilim_ofisi.ulasim | kafe_restoran.ulasim, yazilim_ofisi.ulasim |
| nufus | 0,15 | - | yok | ortak | ortak | ortak | market.nufus, kafe_restoran.nufus, yazilim_ofisi.nufus | market.nufus, kafe_restoran.nufus, yazilim_ofisi.nufus |
| poi | 0,15 | tüm POI (`poi_10dk`) | KISMİ: tüm POI'yi sayar (değiştirilecek) | ortak | özgü | özgü | market.poi | - |
| isik | 0,10 | - | yok | ortak | ortak | ortak | market.isik, kafe_restoran.isik, yazilim_ofisi.isik | market.isik, kafe_restoran.isik, yazilim_ofisi.isik |
| okul_universite | 0,10 | college_university, high_school | yok | özgü | özgü | özgü | - | - |

- **Modelden çıkacak bileşenler (tam sızıntı):** ofis_yogunlugu (profil ağırlığı 0,30).
- **Değiştirilecek bileşen (karar verildi):** poi (profil ağırlığı 0,15): modelde `poi_10dk` yerine `poi_10dk` eksi iş türünün kendi kategorisi kullanılacak.
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** okul_universite.
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** poi, okul_universite.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): ulasim, nufus, isik.
- Not: mevcut sütunlarda 3 profilli ayrımda `poi` özgü sayılır (kalacak özgü, `poi` dahil: okul_universite ve `poi`); 4 profilli ayrımda `poi` marketin `poi` sütunuyla birebir aynı olduğu için ortaktır. Düzeltilmiş sütunlarla iki ayrım aynıdır.

### Yazılım ofisi

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| sektor_kumesi | 0,25 | information_technology_company, software_development | TAM (çıkar) | özgü | özgü | özgü | - | - |
| universite | 0,15 | college_university | yok | özgü | özgü | özgü | - | - |
| diger_ofisler | 0,15 | corporate_or_business_office, coworking_space | yok | ortak | ortak | ortak | ticari_ofis.ofis_yogunlugu | ticari_ofis.ofis_yogunlugu |
| ulasim | 0,15 | bus_station, metro_station, train_station | yok | ortak | ortak | ortak | kafe_restoran.ulasim, ticari_ofis.ulasim | kafe_restoran.ulasim, ticari_ofis.ulasim |
| kafe_ortak_calisma | 0,10 | cafe, coffee_shop, coworking_space | yok | özgü | özgü | özgü | - | - |
| nufus | 0,10 | - | yok | ortak | ortak | ortak | market.nufus, kafe_restoran.nufus, ticari_ofis.nufus | market.nufus, kafe_restoran.nufus, ticari_ofis.nufus |
| isik | 0,10 | - | yok | ortak | ortak | ortak | market.isik, kafe_restoran.isik, ticari_ofis.isik | market.isik, kafe_restoran.isik, ticari_ofis.isik |

- **Modelden çıkacak bileşenler (tam sızıntı):** sektor_kumesi (profil ağırlığı 0,25).
- Değiştirilecek bileşen: yok (profilde `poi` bileşeni yok).
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** universite, kafe_ortak_calisma.
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** universite, kafe_ortak_calisma.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): diger_ofisler, ulasim, nufus, isik.

Dolaylı sızıntı uyarısı: liste yalnızca bileşen düzeyinde kategori kesişimine bakar. Kategori kesişimi olmasa da pozitiflerle birlikte bulunan kategoriler (ör. kafe için `shopping_mall` içeren `cekim_noktalari`; ofis ve yazılım ofisi için komşu ofis sayımları) dolaylı ipucu taşıyabilir; bu düzey ölçülmedi. Ayrıca özellikler 10 dk yürüme eşiğinde sayılır ve hücrenin kendisini de kapsar; kendi kategorisinden sayım çıkarılsa bile ortak yoğunluk bileşenleri (nüfus, ışık, ulaşım) pozitiflerle ilişkili kalır.

## 7. Bilinmeyenler ve riskler

- Etiketler ajanın yazılı kural tablosuyla verdiği değerlendirmedir ve yalnızca ad, kategori, güvene dayanır; işletmenin gerçekte ne olduğu doğrulanmadı. Kural tablosu ilk tur etiketleri ve değerlendirici bulguları görüldükten sonra yazıldı (bilinen satırlardan bağımsız değil); kalıp seçimleri (ör. 'Technology' ve 'inşaat' için şüpheli, pastane/fırın için şüpheli) bir yargıdır ve kullanıcı kontrolüyle değişebilir. Kullanıcı kontrolü yapılana kadar kalite kararı kesin değildir. Örnek 50 kayıttır; oranların belirsizliği büyüktür.
- Pozitif etiket yalnızca Overture'da kayıtlı işletmeleri görür; kapsam eksikliği (özellikle Sakarya ve kısmi kapsamlı ilçelerde) ve kategori hataları etiketsiz hücreleri 'gerçekte pozitif' bırakabilir. Etiketsiz hücre negatif değildir.
- Pozitif kategori kümeleri profildeki kümelerle sınırlı; dışarıda kalan yakın kategoriler (Bölüm 1) pozitifleri eksik sayar. Kümeye ekleme sızıntı listesini de değiştirir.
- Hücre içinde en az bir pozitif POI kuralı tek POI'li hücreleri de pozitif yapar (tek POI'li pozitif hücre oranı Bölüm 3 tablosundadır); tek bir yanlış kayıt hücreyi pozitif yapar.
- Zaman sızıntısı: Overture tek sürüm (2026-11-18); pozitifler ve özellikler aynı anın görüntüsüdür, 'önce özellik, sonra açılış' ayrımı yoktur. Zamansal test için OSM dışı bir geçmiş kaynağı seçilmedi (karar 1).
- Döngüsellik: kendi kategorisinden türeyen özelliklerin çıkarılması ve `poi` düzeltmesi (Bölüm 6) döngüselliği azaltır, kaldırmaz; ortak yoğunluk bileşenleri pozitiflerle ilişkili kalır. Dolaylı ipuçları ölçülmedi.
- Sızıntı listesi ön listedir: ortak/özgü ayrımı yalnızca ham sütun değeri eşitliğine dayanır; özdeş olmayan ama yüksek ilişkili sütunlar özgü sayılır (5.3d sınırlılığı). Düzeltilmiş `poi` bu nedenle biçimsel olarak özgüdür.
- Kısmi kapsamlı ilçelerde (analiz dikdörtgeni kenarı) pozitif oranı farklı olabilir; ilçe başına etiket yoğunluğu incelenmedi.
- Market: marka alanı ile ad uyumsuzluğu (Bölüm 5) pozitiflerin kalite ölçümünü ada bağlı kılar; Sakarya'da BİM yalnızca 3 kayıt (karar 23), bu Sakarya için ayrıca sınırlılıktır (bu adım yalnızca İstanbul).
- Market sonucu kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı: market son etiket 'uygun' sayısı (40) eşikle (40) eşit; tek bir satırın etiketi değişirse sonuç değişir. M4 kontrol kararı Overture marka alanının doğru olduğunu varsayar; marka alanı doğrulanmadı.
- Bu rapordaki satır numaraları git dışı dosyalara (kontrol tablosu ve 50 örnek listesi) atıf yapar; işletme adları depoda olmadığı için rapor tek başına yeniden doğrulanamaz.
- Depoya ad girmediğini denetleyen tools/ad_taramasi.py 4 karakterden kısa adları taramaz, yalnızca birebir yazımı yakalar ve ikili dosyaları taramaz.
- Kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması değildir.
- Tanım 2 etiketleri, değiştirilmemiş kural tablosuyla verildi; kural tablosu tanım 1 örneğine bakılarak yazılmıştı ve tanım 2 örneğine bakılarak değiştirilmedi. Etiketler yalnızca ad, kategori ve güvene dayanır; ajan etikete katılmadığı 22 satıra 'ajan notu' yazdı (etiketi değiştirmedi); not yazılan satırların hepsi git dışı tanım 2 kontrol tablosunda görünür (1 tanesi etiketi 'uygun' olup seed'li 10 uygunun dışında kaldığı hâlde yalnızca notu nedeniyle eklendi). Tanım 2 örnekleri de 50 kayıttır; oranların belirsizliği büyüktür (en kötü durumda yaklaşık ±%14).
- Tanım 2 pozitif kümeyi daraltır: coworking_space ve information_technology_company kayıtları artık pozitif sayılmaz; yalnızca bu kayıtların bulunduğu hücreler etiketsiz sayılır ve etiketsiz hücre negatif değildir. Daraltmanın etiketli oran (π_lab) üzerindeki etkisi Bölüm 11.2'dedir.
- Tanım 2'de ticari ofis `ofis_yogunlugu` bileşeni, coworking_space'i de içerdiği için (pozitif küme corporate_or_business_office ile kategori kesişimi) tamamen çıkar; coworking_space'ten ayrı türetilmiş bir bileşen bu adımda kurulmadı. Yazılım ofisinde `sektor_kumesi` aynı nedenle çıkar.
- Yazılım ofisi tanım 2: aday hücrelerdeki software_development kayıtlarının güven ortancası 0,42, 0,5 altı oranı %60,9; güven etiketi değiştirmez, yalnızca gerekçeye not düşer. Yazılım kategorisi Overture'da gürültülü olabilir (kategori hataları doğrulanmadı).
- Zaman sızıntısı ve döngüsellik tanım 2'de de geçerlidir: tek Overture sürümü, pozitifler ve özellikler aynı anın görüntüsüdür; kendi kategorisinden türeyen bileşenler çıkarılsa bile ortak yoğunluk bileşenleri pozitiflerle ilişkili kalır.

## 8. Testler ve dosyalar

- Test: `pytest -q` 391 geçti.

- Depoya girecek: `tools/yerlesim_pozitif.py`, `tools/yerlesim_pozitif_calistir.py`, `tools/yerlesim_pozitif_rapor.py`, `tests/test_yerlesim_pozitif.py`, `models/yerlesim_pozitif_istanbul.json`, `models/yerlesim_pozitif_ham_istanbul.json`, `models/yerlesim_pozitif_kural_istanbul.json`, `models/yerlesim_pozitif_kontrol_karari_istanbul.json` (kontrol kararı katmanı), `reports/model-faz5-yerlesim-pozitif.md`.
- Git dışı (işletme adı içerir): `models/yerlesim_pozitif_ornek_istanbul.csv`, `models/yerlesim_pozitif_etiket_istanbul.csv` (sütunlar: ... `kontrol_karari`, `son_etiket`), `models/yerlesim_pozitif_etiket_tur1_istanbul.csv`, `models/yerlesim_pozitif_ornek_tanim2_istanbul.csv`, `models/yerlesim_pozitif_etiket_tanim2_istanbul.csv` (ek sütun `ajan_notu`), `reports/yerlesim-pozitif-ornek-istanbul.md` (eski Ek A), `reports/yerlesim-pozitif-kontrol-istanbul.md` (yalnızca okunur) ve yedeği, `reports/yerlesim-pozitif-kontrol-tanim2-istanbul.md`.
- Değişmeyenler: endeks dosyaları, profiller, ağırlıklar, kural tablosu, tanım 1 kontrol tablosu ve yedeği. Bu adım git commit yapmaz; model kurmaz.

Çalıştırma: `python tools/yerlesim_pozitif_calistir.py hazirla --sehir istanbul`, `... etiketle --sehir istanbul` (kural tablosu + kontrol kararı katmanı), `... hazirla-tanim2 --sehir istanbul`, `... etiketle-tanim2 --sehir istanbul` (kural tablosunu değiştirmeden), `... rapor --sehir istanbul`.

## 9. Düzeltme 1

Dayanak: `reports/degerlendirme-faz5-yerlesim-pozitif.md` (RED, tur 1) ve `tasks/faz5-yerlesim-a-duzeltme1.md`. Yapılanlar:

1. İş türü başına etiketleme kural tablosu yazıldı (Bölüm 4.1) ve 200 satıra koddan aynı biçimde uygulandı. Değerlendiricinin bulduğu kalıplar açıkça kurala bağlandı: 'Technology/Teknoloji' (ticari ofiste O7, yazılımda Y4), tatlıcı/muhallebici/baklavacı/pastane/fırın (kafede K2), kasap/kuruyemiş/peynirci (markette M5), inşaat ve sektör/esnaf adları (ticari ofiste O8, yazılımda Y2), coworking kategorisi (ticari ofiste kategori tek başına etiketi değiştirmez; gerekçeye not düşülür).
2. Güven tablosu: 'Güven ≥ 0,5' sütunu aday hücrelerdeki pozitiflerle sayıldı (market 8.457); tüm pozitiflerle sayım ayrı sütunda.
3. Sonuç özeti ve eşik ifadesi karar sözlüğünden ve eşik sabitinden üretilir; testle sabitlendi.
4. Bölüm 1'e kalıcı kapalı süzgecinin düşürdüğü kayıt sayısı (kodla) eklendi.
5. Sızıntı listesinde `poi_10dk` için karar verilmiş değişiklik (`poi_10dk` eksi iş türünün kendi kategorisi) yazıldı; ortak/özgü ayrımı mevcut ve düzeltilmiş sütunlarla verildi (Bölüm 6).
6. Ticari ofis 11'in gerekçesindeki güven değeri artık koddan gelir (tablodaki değerle aynı biçimde). Gerekçe metinleri kural tablosundan üretildiği için tüm satırların gerekçe sözcükleri yenilendi; aşağıdaki tablo yalnızca **etiketi değişen** satırları gösterir.

**Etiketi değişen satırlar: 7** (değişikliğin yönü fark etmez; eşik 40/50, değişmedi).

| İş türü | no | Önce | Sonra | Uygulanan kural | Yeni gerekçe |
|---|---|---|---|---|---|
| Market | 31 | uygun değil | şüpheli | M5 | Tek ürün grubu satıcısı (kasap, kuruyemiş, peynirci vb.); market formatı olduğu addan anlaşılmıyor. |
| Kafe-restoran | 9 | uygun | şüpheli | K2 | Pastane/fırın/tatlıcı/muhallebici/baklavacı sınıfı (bakery, dessert_shop) pozitif kümede yok; kafe/restoran olduğu belirsiz. |
| Kafe-restoran | 13 | uygun | şüpheli | K3 | Genel yiyecek sözcüğü veya unvan; kafe/restoran olduğu addan anlaşılmıyor. |
| Kafe-restoran | 19 | şüpheli | uygun | K1 | Ad kafe/restoran veya yemek türü sözcüğü içeriyor. |
| Ticari ofis | 10 | uygun | şüpheli | O8 | Sektör/esnaf adı, tüzel ek veya hizmet sözcüğü yok; ofis mi atölye/mağaza/stüdyo mu belirsiz; kategori coworking_space ama ad ortak çalışma alanı göstermiyor. |
| Ticari ofis | 34 | uygun | şüpheli | O7 | 'Teknoloji/Technology' sözcüğü tek başına; ofis mi perakende/servis mi belirsiz (tüzel ek ve hizmet sözcüğü yok). |
| Yazılım ofisi | 10 | uygun | şüpheli | V | Ad yazılım/BT olduğunu göstermiyor; güven düşük (0,40). |

Etiketi değişmediği hâlde kuralı/gerekçesi değişen satır: kural M4'e (marka alanı adda geçmeyen marka) bağlı market satırı 10 idi, şimdi 11; eklenen satır: 18 (etiket şüpheli, ilk tur etiketi aynı). Bu satırın ilk turdaki gerekçesi ad temelliydi; marka alanı bilgisi kural M4 uygulanırken işlendi.

| İş türü | İlk tur: uygun / şüpheli / uygun değil | Düzeltme 1: uygun / şüpheli / uygun değil | Öneri (ajan etiketi) | Not |
|---|---|---|---|---|
| Market | 29 / 17 / 4 | 29 / 18 / 3 | ertele | kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı |
| Kafe-restoran | 36 / 13 / 1 | 35 / 14 / 1 | ertele | ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok |
| Ticari ofis | 21 / 27 / 2 | 19 / 29 / 2 | ertele | - |
| Yazılım ofisi | 21 / 22 / 7 | 20 / 23 / 7 | ertele | - |

Düzeltme 1'de tanım 1 kontrol tablosu yeniden üretildi; seed 20261211 ile seçilen 'uygun' satırlar 'uygun' kümesi değiştiği için bazı iş türlerinde farklıdır (her iş türünün bölümünde yazılı). Kesinleştirme turunda (Bölüm 10) bu tablo ve yedeği yeniden üretilmedi.

## 10. Kesinleştirme: kontrol kararları (market, kafe-restoran)

Dayanak: `tasks/faz5-yerlesim-a-kesinlestirme.md`. Kontrol tablosu kararları **Claude önerisiyle, kullanıcı onaylı** (2026-12-11); bağımsız insan doğrulaması değildir. Kararlar ayrı bir katmandır (`models/yerlesim_pozitif_kontrol_karari_istanbul.json`): öncelik satır kararı > kural kararı > ajan etiketi; kural tablosu (`models/yerlesim_pozitif_kural_istanbul.json`) değişmedi. Etiket dosyasına `kontrol_karari` ve `son_etiket` sütunları eklendi; `etiket` sütunu ajan etiketi olarak kalır. Tanım 1 kontrol tablosu (`reports/yerlesim-pozitif-kontrol-istanbul.md`) ve yedeği yeniden üretilmedi, üzerine yazılmadı.

Kararlar (satır numaraları 50 örneğin `no` sütunudur):

- Market: kural M4: 10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46 → uygun.
- Kafe-restoran: satır 9 → uygun.
- Ticari ofis: kontrol kararı yok (tanım 1 satır etiketlerinde değişiklik yok; sonuç Bölüm 11'de, tanım 2).
- Yazılım ofisi: kontrol kararı yok (tanım 1 satır etiketlerinde değişiklik yok; sonuç Bölüm 11'de, tanım 2).

| İş türü | Ajan etiketi: uygun / şüpheli / uygun değil | Kontrol kararı verilen satır | Ajan etiketinden değişen satır | Son etiket: uygun / şüpheli / uygun değil | Eşik sonucu (≥ 40 uygun) | Not |
|---|---|---|---|---|---|---|
| Market | 29 / 18 / 3 | 11 | 11 | 40 / 7 / 3 | 40/50: eşiğe ulaştı (en az 40/50); kural gereği devam önerisi; kesin karar kullanıcıda | kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı |
| Kafe-restoran | 35 / 14 / 1 | 1 | 1 | 36 / 13 / 1 | 36/50: eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda | ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok |

Ajan etiketinden değişen satırlar (no, kural, önce → sonra):

- Market: 10 (M4, şüpheli → uygun), 14 (M4, şüpheli → uygun), 17 (M4, şüpheli → uygun), 18 (M4, şüpheli → uygun), 19 (M4, şüpheli → uygun), 22 (M4, şüpheli → uygun), 24 (M4, şüpheli → uygun), 27 (M4, şüpheli → uygun), 33 (M4, şüpheli → uygun), 43 (M4, şüpheli → uygun), 46 (M4, şüpheli → uygun).
- Kafe-restoran: 9 (K2, şüpheli → uygun).

- **Market:** son etiketle 40/50 'uygun'; eşiğe ulaştı (en az 40/50); kural gereği devam önerisi; kesin karar kullanıcıda. Market 5.4b'de modellenebilir (kullanıcı kararı 2026-12-11). Sonuç: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.
- **Kafe-restoran:** son etiketle 36/50 'uygun'; eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda. **Kafe-restoran: ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok.** Kafe için endeks kalır; eşik (40/50) değişmedi. Kafe yeniden değerlendirmesi 5.4b'den sonra ayrı görevle yapılacak (`tasks/faz5-kafe-yeniden-degerlendirme.md`); bu adımda kafe için başka iş yapılmadı.
- **Ticari ofis, yazılım ofisi:** tanım 1 satır etiketlerinde değişiklik yok (kontrol kararı 0). Bu iki iş türünün kalite kararı tanım 2'nin yeni 50 örneğiyle verilir (Bölüm 11); tanım 1 sonuçları iz için Bölüm 5'te kalır.
- Ad temizliği: eski Ek A, git dışı `reports/yerlesim-pozitif-ornek-istanbul.md` dosyasına taşındı; bu rapor adsızdır.

## 11. Tanım 2 (ticari ofis, yazılım ofisi)

Dayanak: `tasks/faz5-yerlesim-a-tanim2.md` (sonuçlardan önce sabit; kullanıcı kararı 2026-12-11). Ticari ofis pozitif kümesi yalnızca `corporate_or_business_office` (`coworking_space` çıkarıldı); yazılım ofisi yalnızca `software_development` (`information_technology_company` çıkarıldı). Market ve kafe-restoran tanımları değişmedi. Etiket kuralı, aday hücre evreni ve kalıcı kapalı süzgeci tanım 1 ile aynıdır. Bu bir vekil etikettir; ciro, satış veya talep tahmini değildir. Model kurulmadı.

### 11.1 Tanım ve sabitler

| İş türü | Tanım 1 kümesi | Tanım 2 kümesi | Tanım 1'den çıkan kategori: Overture'daki kayıt |
|---|---|---|---|
| Ticari ofis | corporate_or_business_office, coworking_space | corporate_or_business_office | coworking_space: 407 |
| Yazılım ofisi | information_technology_company, software_development | software_development | information_technology_company: 1.108 |

Yeni örnek seed'i 20261212 (kimlikler sıralanıp tekilleştirilir, yerine koymasız basit rastgele örnek; evren: tanım 2 pozitif kümesindeki, aday hücrelere düşen POI'ler); kontrol tablosunda gösterilecek 10 'uygun' satırın seed'i 20261213. Yeni örnek eski örnekten bağımsız çekildi; örtüşme dışlanmadı.

### 11.2 Pozitif POI, pozitif hücre ve etiketli oran (π_lab), tanım 2

Aday hücre sayısı 18.071; bunların 6.842'i (%37,9) kısmi kapsamlı ilçelerdedir.

| İş türü | Tanım | Pozitif POI | Aday hücredeki pozitif POI | Aday dışı pozitif POI | Pozitif hücre | Etiketsiz aday hücre | π_lab | Pozitif hücrelerin kısmi kapsamlı ilçe payı | Pozitif hücrede POI ortanca / p90 / maks | Tek POI'li pozitif hücre |
|---|---|---|---|---|---|---|---|---|---|---|
| Ticari ofis | tanım 2 | 1.402 | 1.365 | 37 | 885 | 17.186 | %4,9 | %6,3 (56/885) | 1 / 3 / 12 | 625 (%70,6) |
| Ticari ofis | tanım 1 (iz için) | 1.809 | 1.761 | 48 | 1.081 | 16.990 | %6,0 | %6,8 (74/1.081) | 1 / 3 / 13 | 730 (%67,5) |
| Yazılım ofisi | tanım 2 | 1.986 | 1.951 | 35 | 946 | 17.125 | %5,2 | %7,8 (74/946) | 1 / 4 / 39 | 598 (%63,2) |
| Yazılım ofisi | tanım 1 (iz için) | 3.094 | 3.033 | 61 | 1.370 | 16.701 | %7,6 | %7,6 (104/1.370) | 1 / 4 / 45 | 844 (%61,6) |

Karşılaştırma için: tüm aday hücrelerin kısmi kapsamlı ilçe payı %37,9. Güven (Overture `confidence`) dağılımı, aday hücrelerdeki tanım 2 pozitif POI'ler (bilgi amaçlı, süzgeç uygulanmadı):

| İş türü | Güven ortanca | Güven 0,5 altı oranı | Güven ≥ 0,5 pozitif POI (aday hücrelerdeki) | Yalnızca güven ≥ 0,5 POI'lerle pozitif aday hücre (π_lab) |
|---|---|---|---|---|
| Ticari ofis | 0,77 | %7,4 | 1.264 | 829 (%4,6) |
| Yazılım ofisi | 0,42 | %60,9 | 763 | 513 (%2,8) |

### 11.3 Yeni 50 örnek kalite kontrolü ve eşiğe göre öneri

Etiketler değiştirilmemiş kural tablosuyla (Bölüm 4.1) verildi; eşik değişmedi (en az 40/50 'uygun'). Aşağıdaki sayılar ajan etiketidir; kullanıcı kontrol tablosundan sonra kesinleşir (`reports/yerlesim-pozitif-kontrol-tanim2-istanbul.md`, git dışı).

| İş türü | Tanım 2: uygun | şüpheli | uygun değil | Eşik sonucu | Tanım 1 (ajan etiketi; iz için): uygun / şüpheli / uygun değil | Eski örnekle örtüşen kayıt | Ajan notu yazılan satır (hepsi kontrol tablosunda) | Kontrol tablosundaki toplam satır |
|---|---|---|---|---|---|---|---|---|
| Ticari ofis | 12 | 37 | 1 | eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda | 19 / 29 / 2 | 1/50 | 10 | 48 |
| Yazılım ofisi | 19 | 31 | 0 | eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda | 20 / 23 / 7 | 0/50 | 12 | 42 |

Tanım 2 satır numaralarına göre uygulanan kural kimlikleri (kural tablosu değişmedi; numaralar yeni örneğin `no` sütunudur):

**Ticari ofis**

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| O0 | uygun | Kategori coworking_space ve ad ortak çalışma alanı sözcüğü içeriyor | - | - |
| O1 | şüpheli | Ad bir web adresi | - | - |
| O2 | uygun değil | Banka veya kargo ŞUBESİ | 46 | - |
| O3 | uygun | Çağrı merkezi | - | - |
| O4 | uygun | Tüzel kişilik eki (Ltd, Şti, A.Ş., Limited, Holding, Group) veya 'Genel Merkez' | 1, 3, 11, 24, 30, 32, 37, 44, 48 | 32 |
| O5 | uygun | Adda hizmet/büro sözcüğü (danışmanlık, hukuk, mühendislik, proje, ajans, medya, yönetim, bilişim, ofis ...) | 12, 22, 40 | 40 |
| O6 | şüpheli | Kargo/kurye/lojistik firması (şube sözcüğü yok, tüzel ek yok) | - | - |
| O7 | şüpheli | 'Teknoloji' / 'Technology' var ama tüzel ek ve hizmet sözcüğü yok | 31 | - |
| O8 | şüpheli | Sektör/esnaf adı (inşaat, tekstil, metal, elektrik, klima, stüdyo, müzik, sağlık ...) ve tüzel ek/hizmet sözcüğü yok | - | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad ofis olduğunu göstermiyor | 2, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16, 17, 18, 19, 20, 21, 23, 25, 26, 27, 28, 29, 33, 34, 35, 36, 38, 39, 41, 42, 43, 45, 47, 49, 50 | - |

Seed 20261213 ile kontrol tablosuna alınan 'uygun' satırlar (no): 1, 3, 11, 12, 22, 24, 30, 37, 44, 48.

**Yazılım ofisi**

| Kural | Etiket | Ne zaman | Uygulanan satırlar (no) | Kontrol tablosunda görünmeyen satırlar |
|---|---|---|---|---|
| Y1 | uygun | Adda yazılım/BT sözcüğü (yazılım, soft, bilişim, bilgi sistemleri/teknolojileri, dijital, app, AI, siber, bayt ...) | 6, 7, 8, 14, 17, 20, 23, 25, 26, 27, 28, 29, 32, 36, 37, 39, 42, 46, 48 | 7, 8, 23, 27, 28, 42, 46, 48 |
| Y2 | uygun değil | Ad açıkça başka bir sektör (inşaat, otel, yıkama, etkinlik, belgelendirme/muayene, müşteri servis merkezi ...) | - | - |
| Y3 | şüpheli | BT eğitim/destek/servis/satış sözcüğü (yazılım sözcüğü yok) | 33 | - |
| Y4 | şüpheli | 'Teknoloji' / 'Technology' / 'Solutions' var ama yazılım/BT sözcüğü yok (tüzel ek olsa da) | 11, 22, 34, 38 | - |
| Y5 | şüpheli | Teknopark adı | - | - |
| Y6 | şüpheli | Genel danışmanlık/proje adı, BT sözcüğü yok | 2, 41 | - |
| V | şüpheli | Hiçbir kural eşleşmedi: Ad yazılım/BT olduğunu göstermiyor | 1, 3, 4, 5, 9, 10, 12, 13, 15, 16, 18, 19, 21, 24, 30, 31, 35, 40, 43, 44, 45, 47, 49, 50 | - |

Seed 20261213 ile kontrol tablosuna alınan 'uygun' satırlar (no): 6, 14, 17, 20, 25, 26, 29, 32, 36, 37. Yalnızca ajan notu nedeniyle eklenen 'uygun' satırlar (no): 39.

### 11.4 Sızıntı ön listesi (tanım 2)

Kural tanım 1 ile aynıdır: değerlendirilen iş türünün kendi pozitif kategorisiyle kesişen kategorilerden türeyen bileşenler modelden tamamen çıkarılır. Çıkarılan kategori (coworking_space, information_technology_company) artık pozitif olmasa da bileşen kümesi kalan pozitif kategoriyle kesiştiği için bileşen tümüyle çıkar. Ortak/özgü ayrımı `tools/endeks_ozgu.py::ortak_ozgu_ayrimi` ile (ham sütun değeri eşitliği) yapıldı; düzeltilmiş `poi`, tanım 2 kendi pozitif sayımıyla hesaplandı.

#### Ticari ofis

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| ofis_yogunlugu | 0,30 | corporate_or_business_office, coworking_space | KISMİ (çıkar) | ortak | ortak | ortak | yazilim_ofisi.diger_ofisler | yazilim_ofisi.diger_ofisler |
| ulasim | 0,20 | bus_station, metro_station, train_station | yok | ortak | ortak | ortak | kafe_restoran.ulasim, yazilim_ofisi.ulasim | kafe_restoran.ulasim, yazilim_ofisi.ulasim |
| nufus | 0,15 | - | yok | ortak | ortak | ortak | market.nufus, kafe_restoran.nufus, yazilim_ofisi.nufus | market.nufus, kafe_restoran.nufus, yazilim_ofisi.nufus |
| poi | 0,15 | tüm POI (`poi_10dk`) | KISMİ: tüm POI'yi sayar (değiştirilecek) | ortak | özgü | özgü | market.poi | - |
| isik | 0,10 | - | yok | ortak | ortak | ortak | market.isik, kafe_restoran.isik, yazilim_ofisi.isik | market.isik, kafe_restoran.isik, yazilim_ofisi.isik |
| okul_universite | 0,10 | college_university, high_school | yok | özgü | özgü | özgü | - | - |

- **Modelden çıkacak bileşenler (kendi kategorisiyle kesişen):** ofis_yogunlugu (profil ağırlığı 0,30).
- **Değiştirilecek bileşen (karar verildi):** poi (profil ağırlığı 0,15): modelde `poi_10dk` yerine `poi_10dk` eksi iş türünün kendi kategorisi kullanılacak.
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** okul_universite.
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** poi, okul_universite.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): ulasim, nufus, isik.
- Not: mevcut sütunlarda 3 profilli ayrımda `poi` özgü sayılır (kalacak özgü, `poi` dahil: okul_universite ve `poi`); 4 profilli ayrımda `poi` marketin `poi` sütunuyla birebir aynı olduğu için ortaktır. Düzeltilmiş sütunlarla iki ayrım aynıdır.

#### Yazılım ofisi

| Bileşen | Profil ağırlığı | Türediği kategori kümesi | Sızıntı | Sınıf (mevcut, 4 profil) | Sınıf (mevcut, 3 profil) | Sınıf (düzeltilmiş, 4 profil) | Birebir aynı sütun (mevcut, 4 profil) | Birebir aynı sütun (düzeltilmiş, 4 profil) |
|---|---|---|---|---|---|---|---|---|
| sektor_kumesi | 0,25 | information_technology_company, software_development | KISMİ (çıkar) | özgü | özgü | özgü | - | - |
| universite | 0,15 | college_university | yok | özgü | özgü | özgü | - | - |
| diger_ofisler | 0,15 | corporate_or_business_office, coworking_space | yok | ortak | ortak | ortak | ticari_ofis.ofis_yogunlugu | ticari_ofis.ofis_yogunlugu |
| ulasim | 0,15 | bus_station, metro_station, train_station | yok | ortak | ortak | ortak | kafe_restoran.ulasim, ticari_ofis.ulasim | kafe_restoran.ulasim, ticari_ofis.ulasim |
| kafe_ortak_calisma | 0,10 | cafe, coffee_shop, coworking_space | yok | özgü | özgü | özgü | - | - |
| nufus | 0,10 | - | yok | ortak | ortak | ortak | market.nufus, kafe_restoran.nufus, ticari_ofis.nufus | market.nufus, kafe_restoran.nufus, ticari_ofis.nufus |
| isik | 0,10 | - | yok | ortak | ortak | ortak | market.isik, kafe_restoran.isik, ticari_ofis.isik | market.isik, kafe_restoran.isik, ticari_ofis.isik |

- **Modelden çıkacak bileşenler (kendi kategorisiyle kesişen):** sektor_kumesi (profil ağırlığı 0,25).
- Değiştirilecek bileşen: yok (profilde `poi` bileşeni yok).
- **Modelde kalacak özgü bileşenler, mevcut sütunlarla (4 profil; değiştirilecek `poi` hariç):** universite, kafe_ortak_calisma.
- **Modelde kalacak özgü bileşenler, düzeltilmiş sütunlarla (4 profil; düzeltilmiş `poi` dahil):** universite, kafe_ortak_calisma.
- Modelde kalacak ortak bileşenler (mevcut sütunlarla): diger_ofisler, ulasim, nufus, isik.

Kendi kategorisinin `poi_10dk` içindeki payı (10 dk yürüme yarıçapı, aday hücreler; tanım 2):

| İş türü | `poi_10dk` toplamı | Kendi pozitif POI sayımı toplamı (tanım 2) | Kendi sayımın payı (tanım 2) | Kendi sayımın payı (tanım 1) | Düzeltilmiş `poi` toplamı (tanım 2) | Kendi sayımı sıfırdan büyük hücre |
|---|---|---|---|---|---|---|
| Ticari ofis | 4.203.401 | 13.776 | %0,33 | %0,42 | 4.189.625 | 4.120 |
| Yazılım ofisi | 4.203.401 | 19.772 | %0,47 | - (profilde `poi` bileşeni yok; tanım 1 için hesaplanmadı) | - (profilde `poi` bileşeni yok) | 4.204 |

Pay küçük olduğu için düzeltilmiş `poi` büyük ölçüde ortak kentsel yoğunluk bilgisi taşımaya devam eder; 'özgü' sınıfı biçimseldir (tanım 1 ile aynı sınırlılık). Dolaylı sızıntı (komşu ofis sayımları, ortak yoğunluk) ölçülmedi.

### 11.5 Sonuç

- Ticari ofis: 12/50 'uygun'; eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda.
- Yazılım ofisi: 19/50 'uygun'; eşik altı (en az 40/50 gerekir); kural gereği ertele önerisi; kesin karar kullanıcıda.
- Eşik ve seed'ler değişmedi; kesin karar kullanıcı kontrol tablosunu inceledikten sonra verilir.

## Ek A. 50 örneğin adlı listesi

İşletme adları depoya girmez (CLAUDE.md kural 14). Tanım 1'in 200 örneği ve tanım 2'nin 100 örneği, kodla üretilen git dışı `reports/yerlesim-pozitif-ornek-istanbul.md` dosyasındadır; bu raporda yalnızca sayılar ve satır numaraları vardır.
