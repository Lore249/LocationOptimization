# Faz 6.4 — Sakarya endeksi, ağırlık duyarlılığı ve uygulamaya ekleme

Tarih: 2026-12-22. Sorumlu: A bölümü hesaplama-ajani, B ve C bölümleri model-ajani. Denetim: degerlendirici (A'dan sonra ve B+C'den sonra). Dayanak: `tasks/faz6-gorevler.md` 6.4; karar 50, 52-59 (`tasks/kararlar-faz5.md`); 6.3 çıktıları (`reports/sakarya-veri.md`); `reports/rapor4.md` satır 347 (şehir içi yüzdelik).

**Değişmeyenler:**
- Sakarya yaya akışı testi "yapılamadı" (karar 59). Yerine vekil ya da uydurma veri konmaz; başka bir ölçüm sınama ya da doğrulama gibi sunulmaz.
- Şehirler arası aktarım yapılmaz: "yapılamadı" (karar 60).
- İstanbul çıktıları değişmez (SHA-256 öncesi ve sonrası aynı).

## Ortak çerçeve (yönetici kararları, karar 33 A)
- **Aynı tanımlar, şehir parametresiyle:** İstanbul'daki profiller (`models/profiller_v2/*.json`; market için `market.json`, karar 50), varsayılan ağırlıklar, 615,4 m yürüme yarıçapı, Huff parametreleri, aday hücre kuralı ve bölge kuralı (res 8, en az 4 aday hücre) değişmeden kullanılır. Profil ya da ağırlık değiştirilmez. Bir tanım İstanbul'a sabit kodlanmışsa (ör. İBB verisi, bbox), bunu raporla. Yerine şehir parametreli çözüm yaz, ama tanımın anlamını değiştirme.
- **Yüzdelikler Sakarya içinde hesaplanır** (rapor4). İstanbul değerleriyle karıştırılmaz.
- **Veri sürümleri:** Overture 2026-11-18 (kırpılmış dosyalar, `tools/sehir.py` yolları), WorldPop R2025A 2025, VIIRS V22 2025.
- **Ağırlık duyarlılığı:** İstanbul ile aynı. 1.000 ağırlık denemesi, tohum 20261208, çarpan 0,8-1,2; geniş aralık 0,5-1,5 ek bilgi olarak raporlanır.
- **Market:** `tools/market_tek.py` kullanılır. `endeks_calistir.py` eski üç biçimi ürettiği için market için kullanılmaz.
- **Spor salonu:** `--hesapla`. `--ornek` çalıştırılmaz; Sakarya için yeni kalite kontrolü yapılmaz (karar 59).
- **Siyasi veri yok. OSM yok. `data/firma/` açılmaz.**

## A. Sakarya özellikleri (hesaplama-ajani)
İstanbul'daki sırayla ve aynı araçlarla, `--sehir sakarya`:
- `ozellik_calistir`
- `izokron_piksel_calistir`
- `huff_calistir`
- `kategori_ozellik_calistir` (aday hücre kuralı ve 10 dakikalık kategori toplamları; ulaşım bileşeni dahil)
- `poi_market_haric_calistir`
- `ilce_calistir`: ilçe eşlemesi ve kapsam. Sakarya'da 16 ilçe beklenir; analiz alanı ilçe birleşimidir.
- Gerekli başka hazırlık adımları; İstanbul'daki komut geçmişinden ve `data/KUNYE.md`'den çıkar.

Her adımın çıktı yolunu, satır ve sütun sayısını ve Sakarya aday hücre sayısını raporla. İstanbul aday hücre sayısı 18.071'dir; Sakarya'da aynı kural uygulanınca kaç çıktığını yaz.
Ayrıca yalnızca İstanbul'a özgü olan ya da Sakarya'da boş kalan sütunları listele (ör. ulaşım kategorilerinde kayıt sayısı). Rapor: `reports/hesaplama-faz6-sakarya-ozellik.md`.

## B. Sakarya endeksleri ve bölge katmanı (model-ajani; A KABUL aldıktan sonra)
1. **Endeksler (5 iş türü):**
   - market: `market_tek.py --sehir sakarya`;
   - kafe-restoran, ticari ofis, yazılım ofisi: `endeks_calistir.py --sehir sakarya --is-turu ...`;
   - spor salonu: `spor_salonu_endeks.py --sehir sakarya --hesapla`.
   Var olan çıktının üzerine yazılmaz.
2. **Ağırlık duyarlılığı ve bölge katmanı:** `bolge_birlestir.py --sehir sakarya` (beş iş türü) → `data/uygulama/sakarya/`.
3. **Betimleyici ölçümler** (sınama değil; raporda "betimleme" diye etiketlenir):
   - her endeksin yalnızca nüfus sıralamasıyla Spearman benzerliği;
   - iş türleri arası benzerlik;
   - sıra aralığı genişliği (ortanca);
   - ilk 10 bölgenin ilçe dağılımı;
   - ilçe başına sıralanan bölge sayısı;
   - rakip = 0 oranı (market ve spor salonu).
   Rakip notu sayıları (BİM kaydı, zinciri bilinmeyen mağaza) Sakarya verisinden üretilir.
4. **Rapor** `reports/sakarya-rapor.md`. Kullanıcıya dönük, sade; yasak ifadeler yok. Bölümler:
   - ne yapıldı;
   - aday hücre ve bölge sayıları;
   - endeks özetleri ve duyarlılık;
   - betimleyici ölçümler;
   - "Yaya akışı testi: yapılamadı (saha sayımı yapılmadı, karar 59)";
   - "Şehirler arası aktarım: yapılamadı". Gerekçe karar 60'taki gibi açık yazılır: test teknik olarak çalıştırılabilirdi; zincir bilgisi %48,7 eksik, BİM yalnızca 2 kayıt ve model İstanbul'da da nüfus sıralamasından ayırt edilemedi; bu yüzden sonuca bakılmadan kullanıcı kararıyla çalıştırılmadı. Sayılar `reports/sakarya-veri.md` ve `models/yerlesim_istanbul_market.json` dosyalarından alınır.
   - Karar 60'taki tek cümle raporda aynen yer alır;
   - POI eksikliği (6.3 sayıları, dosyadan);
   - bilinmeyenler ve riskler.
   Her sıralama iddiasının yanında sıra aralığı ve sınırlılık yazılır. Ciro yazılmaz.

### B için yönetici kararları (A raporundan sonra, 2026-12-22; karar 33 A)
1. **`tools/market_tek.py` girdi denetimi (satır 243-248):** Sakarya'da eski üç market biçimi, yerleşim modeli ve biçim inceleme dosyası yoktur. Bunlar üretilmez: yerleşim modeli için karar 60, eski biçimler için karar 50. Karşılaştırma bölümü, açık bir bayrakla (ör. `--karsilastirma-yok`) ya da şehir kaydındaki açık bir alanla atlanır; dosya eksik diye sessizce atlanmaz. Özet JSON'da "karşılaştırma yapılmadı" ve gerekçesi yazılır. İstanbul çıktısı ve `market_tek --sehir istanbul --dogrula` aynen kalır; testle gösterilir.
2. **`RAKIP_NOTU` (market_tek.py satır 50-51):** şehir parametreli olur; sayılar o şehrin verisinden üretilir (`bolge_birlestir.py`'deki gibi). İstanbul metni birebir aynı kalır; testle gösterilir.
3. **`models/profiller_v2/spor_salonu.json` `ozellik_dosyasi` üst verisi:** profile dokunulmaz (karar 54, onaylı profil). Kodda okunmadığı raporda yazılır.
4. **Sınırlılıklar** `reports/sakarya-rapor.md`'ye yazılır: A raporundaki seyreklik oranları, kenar etkisi (827 aday hücre), raster kenarı, "kayıt yok" ile "mekân yok" ayrımı, İstanbul'dan alınan kalibrasyon (615,4 m, alfa 1,8, d_max 1.500 m), ilçe kapsamının tanım gereği "tam" olması, Sakarya'da metro kaydının olmaması ve Huff'ta rakipsiz hücre payının yüksekliği.

5. **Karar 48 metni (`market_tek.py` satır 46-48, rapora satır 499'da yazılıyor):** bu metin İstanbul'un istasyon yolcu sınaması cümlesini içeriyor. Sakarya çıktısına (özet JSON, rapor) girmez; yerine karar 59 ve 60 ifadesi kullanılır. İstanbul çıktısı birebir aynı kalır, bu testle gösterilir.
6. Kenar etkisi sayısı raporda tanımıyla birlikte yazılır: nüfuslu adaylarda 827, `aday_f5` tanımıyla 830.

## C. Uygulamaya Sakarya'yı ekle (model-ajani; B ile birlikte)
1. **Şehir listesi:** Sakarya `data/uygulama/sakarya/` katmanlarından kod değişmeden listeye girer. "Nerede?" sorusunda İstanbul ve Sakarya görünür. İlçe listesi şehre göre değişir.
2. **Kalite etiketi (karar 59):**
   - Yaya akışı sonuç dosyası olmayan şehirde bütün iş türleri "Henüz sınanmadı" olur, kapsamı görünür bir notla açıklanır.
   - Bunun için şehir bazında açık bir kayıt tutulur; örneğin `config/sehirler.json` içinde `"yaya_testi": "yapilamadi"` ve gerekçe alanı. Dosya eksik olduğu için etiket sessizce düşmez; kayıt yoksa açık hata verilir.
   - İstanbul sonuç dosyaları Sakarya ekranında okunmaz. İstisna, veri tanımı kalite kontrolüdür.
   - Daha zayıf etiket gerektiren veri tanımı kalite kontrolü korunur. Spor salonu kontrolü aynı Overture kategorisini sınadığı için Sakarya'da da Zayıf kalır ve "kontrol İstanbul örneğinde yapıldı" notu eklenir. Bu kontrolün hangi şehir dosyasından okunacağı açık bir kayıtla belirtilir; kod içinde sessiz geri düşme olmaz.
   - Düz açıklama, karar 59'a uygun yeni bir şablondur. İstanbul'un "raylı sistem yolcu sayılarıyla yapılan sınamada" cümlesi Sakarya'da hiçbir görünen metinde, CSV'de ya da KML'de geçmez.
3. **Görünür not (karar 59, aynen):** "Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik." CSV'ler ve KML aynı notu taşır.
   - Sakarya sade not metni: "Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir." + karar 59 notu + "Son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez."
   - Sakarya Ayrıntılar bölümünde karar 60'taki tek cümle aynen yer alır: "Sakarya'da ne yaya akışı sınaması (saha sayımı yapılmadı) ne de İstanbul modelinin Sakarya'ya aktarım sınaması (sonuca bakılmadan, kullanıcı kararıyla çalıştırılmadı) yapıldı." Testi yazılır.
   - Karar 51 tam metni Sakarya'da Ayrıntılar bölümünde, "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" başlığı altında durur.
   - POI eksikliği dayanak sayıları (kayıtlı mekânı olmayan nüfuslu hücre payı, 50 kişi eşiğiyle Sakarya ve İstanbul) 6.3 kapsam çıktısından okunur ve Ayrıntılar'da gösterilir. Koda elle yazılmaz.
4. **Kaynak satırı (karar 58) şehre göre:** yalnızca o şehrin ekranında kullanılan kaynaklar yazılır. Sakarya'da İBB yolcu verisi kullanılmadığı için İBB yazılmaz. Test, şehir başına kaynak listesini `ATTRIBUTION.md` ile karşılaştırır.
5. **Rakip notu (karar 50):** Sakarya'da sayılar Sakarya verisinden gelir (BİM kaydı, zinciri bilinmeyen mağaza).
6. **Kapsam:** Sakarya ilçeleri ilçe birleşiminden geldiği için tam kapsamlı olmalı. Değilse veriden okunan oranla uyarı verilir.
7. **Testler** (İstanbul testleri aynen geçer, ayrıca):
   - Sakarya'da beş iş türünün etiketi: dört iş türü "Henüz sınanmadı", spor salonu Zayıf ve İstanbul örneği notu.
   - Karar 59 notu ekranda (genişletici dışında), sade CSV'de, ayrıntılı CSV'de ve KML'de var.
   - Sakarya'nın görünen metinlerinde, CSV'lerinde ve KML'sinde "raylı sistem", "metro", "Marmaray", "istasyon" ve İstanbul Spearman değerleri geçmez.
   - Kaynak satırı şehre göre doğru.
   - Jargon, yasak ifade, üç madde ve 3 tık testleri Sakarya için de geçer.
   - İlk 3, 10 ve 20 bölge, bölge aracıyla birebir aynı.
   - Kullanım kaydı testleri gerçek kayda yazmaz (karar 57).
8. `reports/uygulama-ornekleri.md`'ye iki Sakarya örneği eklenir: Market Sakarya geneli ile spor salonu ya da kafe/restoran. Varsayılan ekran metinleri yazılır; bölge kimliği ve işletme adı yazılmaz.

## Başarı ölçütü
- İstanbul SHA-256 listesi değişmez: `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*`.
- İki kayıt doğrulaması (`ileriye_kayit --sehir istanbul --dogrula`, `market_tek --sehir istanbul --dogrula`) TAMAM.
- `.venv/Scripts/python.exe -I -m pytest -q` geçer.
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py` TEMİZ.
- `data/uygulama/kullanim/` boş kalır.
- Git'e girecek model JSON'larında hücre kimliği listesi yok.
- Proje dışına yazılmaz. Geçici dosyalar `gecici/sakarya-endeks/` altına konur. Commit yapılmaz.

## B/C sonrası yönetici kararları (2026-12-22, düzeltme turu öncesi)
Ajan raporundaki açık konular için kararlar:
1. **Dondurulmuş kod (karar 51):** `tools/market_tek.py` HEAD sürümüne geri döner. Hedef: `market_tek --sehir istanbul --dogrula` UYARI vermeden TAMAM.
   - Karşılaştırmasız şehir modu ayrı bir araca taşınır: `tools/market_tek_sehir.py`. Bu araç `market_tek` fonksiyonlarını içe aktarır; gerekirse küçük kopyalarla çalışır. `market_tek.py` dosyasına tek bayt yazılmaz.
   - Bayrak açık kalır: eksik dosya yüzünden karşılaştırma sessizce atlanmaz.
   - Sakarya çıktıları yeni araçla yeniden üretilir. Parquet SHA'ları önceki çalıştırmayla aynı olmalıdır.
   - `tests/test_market_tek_karsilastirmasiz.py` yeni araca göre uyarlanır.
2. **Sakarya'da rakip eşiklerinin 0 çıkması:** seçenekler aynı kalır. Ekrandaki açık not yeterli. Yönetici kararı olarak raporlanır.
3. **"Gösterilen bölgelerin verisi tam" cümlesi:** Sakarya'da kayıtlı mekân eksikliğiyle çelişir gibi okunmaması için cümle Sakarya'ya özel olarak daraltılır. Önerilen metin: "Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (yukarıdaki nota bakın)." İstanbul metni değişmez; testle gösterilir.
4. **"'da" eki:** sabit ek kaldırılır. Bulunma eki şehir kaydından okunur (`config/sehirler.json`, ör. `"bulunma_eki"`). Kayıt eksikse açık hata verilir. İstanbul metni birebir aynı kalır.
5. **Git:** yeni `models/*sakarya*.json` ve `reports/endeks_hist_*sakarya*.png` dosyaları İstanbul'daki gibi git'e girer. Koşullar: ad taraması TEMİZ, JSON'larda hücre kimliği yok.
6. Ajan raporundaki 6. madde (Sakarya market_tek `--yeniden`) kabul edildi. 1. madde gereği yeni araçla yeniden üretim yapılır.

## Ertelenmiş küçük düzeltmeler (2026-12-22)
1. **Kullanıcı kararı:** `tools/market_tek_sehir.py` satır 191'deki "Rakipsiz görünen hücreler" ifadesi şimdi düzeltilmez ve bunun için ayrı tur açılmaz. Araç bir sonraki değişiklikte "veri kaynağında kayıtlı rakibi olmayan hücreler" olarak değiştirilir ve `reports/model-faz6-market-tek-sakarya.md` yeniden üretilir; parquet dosyaları değişmez. Dondurulmuş `tools/market_tek.py` dosyasına dokunulmaz.
2. **Yönetici gözlemi:** `reports/uygulama-ornekleri.md` Örnek 6'da (spor salonu, Sakarya) 2. ve 3. kartın "Başlıca özellikleri" satırında "çevrede orta sayıda spor salonu var" yazıyor. Aynı kartın rakip satırında ise "veri kaynağında kayıtlı rakip yok" yazıyor; ekranda çelişki görünüyor. Olası neden: Sakarya'da hücrelerin %96,5'inde rakip 0 olduğu için yüzdelik dilim sıfırı "orta" sayıyor olabilir. Kullanıcının tarayıcı kontrolünden sonra düzeltme görevi açılır ve değerlendirici denetler. İstanbul metinleri değişmemelidir.
