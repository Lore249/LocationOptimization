# Uygulama örnek sorguları (Faz 6.2d, sade arayüz, İstanbul)

Tarih: 2026-12-22. Kaynak: `app/uygulama.py` varsayılan ekranı; metinler uygulamanın test aracıyla (başsız) açılıp ekrandan okunarak aktarılmıştır, elle yazılmamıştır
(üretici: git dışı `gecici/sade-arayuz/ornek_uret.py`). Bölge kimliği ve işletme adı yazılmaz; bölgeler ilçe adı ve numarayla anlatılır. Bu dosya yeni sayı üretmez.
Kapalı bölümlerin (Ayrıntılar ve sınırlılıklar, Teknik ayrıntılar) içeriği burada tekrarlanmaz; her örneğin sonunda yalnızca ne içerdiği yazılmıştır.

## Uygulamayı açma

Uygulama **proje klasöründen (depo kökünden)** başlatılır:

```
.venv/Scripts/python.exe -I -m streamlit run app/uygulama.py
```

Başka klasörden başlatılırsa uygulama düz bir uyarı verir ve sonuç göstermez.

Uygulama kesin bir öneri vermez; bölgeleri karşılaştırmak için kaba bir ön elemedir. Her sonuç ekranında şu üç şey görünür: her bölgenin sırası ve oynama aralığı,
verinin eksik olup olmadığı ve iş türü için "sonuçların sağlamlığı" kutusu. Sınırlılık notu her sonuçta görünür.

## Örnek 1: Market, İstanbul geneli, rakip fark etmez

Yapılan seçimler: Ne açmak istiyorsunuz? Market; Nerede? İstanbul; İlçe: seçilmedi (bütün İstanbul); Çevrede ne kadar rakip olabilir? Fark etmez.

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:

- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)

Ana alan:

- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- Soru: Ne açmak istiyorsunuz? Seçili: Market (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- Soru: Nerede? Seçili: İstanbul (seçenekler: İstanbul)
- Soru: İsterseniz ilçe seçin (seçmezseniz bütün İstanbul) Seçili: boş
- (küçük yazı) Verisi olmadığı için seçilemeyen ilçe: Silivri.
- Soru: Çevrede ne kadar rakip olabilir? Seçili: Fark etmez (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
- (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- **İstanbul'da Market için sıralamada ilk 3 bölge**
- [Kırmızı kutu] **Sonuçların sağlamlığı: Zayıf** / Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada yalnızca nüfusa bakmak ya da yalnızca iş yeri sayısına bakmak kadar bile iyi sonuç vermedi. Sonuçlara çok temkinli bakın.
- [Mavi kutu] Gösterilen bölgelerin verisi tam.
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin. Kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Güngören (Bahçelievler sınırında)
  - (küçük yazı) Haritada 1 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 1. Varsayımlar değişirse 1.-2. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 11 market mağazası var.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Güngören (Bahçelievler sınırında)
  - (küçük yazı) Haritada 2 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 2. Varsayımlar değişirse 2.-3. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 10 market mağazası var.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Küçükçekmece (Bağcılar sınırında)
  - (küçük yazı) Haritada 3 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 3. Varsayımlar değişirse 3.-6. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 12 market mağazası var.
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri (raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (2.600 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

- **Ayrıntılar ve sınırlılıklar:** kararlaştırılmış tam sınırlılık metni (aynen), "bu sınamaya/teste girmedi" notu (varsa), kira ve bütçe notu, sıra aralığının neyi göstermediği, market için veri kaynağı notu ve veri kaynaklarının atıfları.
- **Teknik ayrıntılar:** terimlerin açıklamaları, kalite etiketinin teknik metni ve ölçüm değerleri, varsayılan ağırlıklar ve yönleri, her bölgenin sayısal puanı, kesin kapsama oranları, rakip sayısının kesin değeri ve veri sürümü.

## Örnek 2: Kafe/Restoran, Şile (verisi eksik ilçe)

Yapılan seçimler: Ne açmak istiyorsunuz? Kafe/Restoran; Nerede? İstanbul; İlçe: Şile; Çevrede ne kadar rakip olabilir? (bu iş türünde sorulmaz).

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:

- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)

Ana alan:

- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- Soru: Ne açmak istiyorsunuz? Seçili: Kafe/Restoran (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- Soru: Nerede? Seçili: İstanbul (seçenekler: İstanbul)
- Soru: İsterseniz ilçe seçin (seçmezseniz bütün İstanbul) Seçili: Şile
- (küçük yazı) Verisi olmadığı için seçilemeyen ilçe: Silivri.
- (küçük yazı) Bu iş türünde rakip sayısı hesaba katılmıyor.
- **İstanbul'da Kafe/Restoran için sıralamada ilk 3 bölge**
- (küçük yazı) Yalnızca şu ilçelere bakıldı: Şile.
- [Turuncu kutu] **Sonuçların sağlamlığı: Sınırlı** / Bu sıralama, sınamada yalnızca nüfusa ya da iş yeri sayısına bakan basit bir sıralamadan belirgin biçimde iyi çıkmadı. Kaba bir ön eleme olarak kullanın.
- [Turuncu kutu] Şile ilçesinin verisi eksik: yaklaşık %29'u kapsanıyor. Buradaki sıralama eksik veriye dayanır.
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Şile
  - (küçük yazı) Haritada 1 numaralı alan.
  - Başlıca özellikleri: çevresinde orta sayıda ofis ve eğitim kurumu var, kafe ve restoranların orta sayıda olduğu bir yer, çevresinde nüfus orta düzeyde.
  - Seçtiğiniz ilçedeki 99 bölge arasında 1. Varsayımlar değişse de sırası değişmiyor.
  - Bütün İstanbul'da 1.146. sırada (2.600 bölge arasında); varsayımlar değişirse 1.123.-1.177. arasında oynar.
  - Rakip sayısı bu iş türünde hesaba katılmıyor.
  - [Turuncu kutu] Bu ilçenin verisi eksik: yaklaşık %29'u kapsanıyor. Buradaki sıralama eksik veriye dayanır.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Şile
  - (küçük yazı) Haritada 2 numaralı alan.
  - Başlıca özellikleri: kafe ve restoranların orta sayıda olduğu bir yer, çevresinde nüfus orta düzeyde, çevresinde az ofis ve eğitim kurumu var.
  - Seçtiğiniz ilçedeki 99 bölge arasında 2. Varsayımlar değişirse 2.-3. arasında oynar.
  - Bütün İstanbul'da 1.459. sırada (2.600 bölge arasında); varsayımlar değişirse 1.445.-1.477. arasında oynar.
  - Rakip sayısı bu iş türünde hesaba katılmıyor.
  - [Turuncu kutu] Bu ilçenin verisi eksik: yaklaşık %29'u kapsanıyor. Buradaki sıralama eksik veriye dayanır.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Şile
  - (küçük yazı) Haritada 3 numaralı alan.
  - Başlıca özellikleri: kafe ve restoranların orta sayıda olduğu bir yer, çevresinde az ofis ve eğitim kurumu var, park, sahil ya da AVM'ye yakın.
  - Seçtiğiniz ilçedeki 99 bölge arasında 3. Varsayımlar değişirse 2.-3. arasında oynar.
  - Bütün İstanbul'da 1.469. sırada (2.600 bölge arasında); varsayımlar değişirse 1.410.-1.534. arasında oynar.
  - Rakip sayısı bu iş türünde hesaba katılmıyor.
  - [Turuncu kutu] Bu ilçenin verisi eksik: yaklaşık %29'u kapsanıyor. Buradaki sıralama eksik veriye dayanır.
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri (raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (99 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

- **Ayrıntılar ve sınırlılıklar:** kararlaştırılmış tam sınırlılık metni (aynen), "bu sınamaya/teste girmedi" notu (varsa), kira ve bütçe notu, sıra aralığının neyi göstermediği, market için veri kaynağı notu ve veri kaynaklarının atıfları.
- **Teknik ayrıntılar:** terimlerin açıklamaları, kalite etiketinin teknik metni ve ölçüm değerleri, varsayılan ağırlıklar ve yönleri, her bölgenin sayısal puanı, kesin kapsama oranları, rakip sayısının kesin değeri ve veri sürümü.

## Örnek 3: Market, Esenyurt ve Pendik, rakip "Az olsun"

Yapılan seçimler: Ne açmak istiyorsunuz? Market; Nerede? İstanbul; İlçe: Esenyurt, Pendik; Çevrede ne kadar rakip olabilir? Az olsun.

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:

- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)

Ana alan:

- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- Soru: Ne açmak istiyorsunuz? Seçili: Market (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- Soru: Nerede? Seçili: İstanbul (seçenekler: İstanbul)
- Soru: İsterseniz ilçe seçin (seçmezseniz bütün İstanbul) Seçili: Esenyurt, Pendik
- (küçük yazı) Verisi olmadığı için seçilemeyen ilçe: Silivri.
- Soru: Çevrede ne kadar rakip olabilir? Seçili: Az olsun (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
- (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- **İstanbul'da Market için sıralamada ilk 3 bölge**
- (küçük yazı) Yalnızca şu ilçelere bakıldı: Esenyurt ve Pendik.
- (küçük yazı) Çevresinde çok market mağazası bulunan 71 bölge listelenmedi.
- [Kırmızı kutu] **Sonuçların sağlamlığı: Zayıf** / Bu iş türünün sıralaması, raylı sistem yolcu sayılarıyla yapılan sınamada yalnızca nüfusa bakmak ya da yalnızca iş yeri sayısına bakmak kadar bile iyi sonuç vermedi. Sonuçlara çok temkinli bakın.
- [Turuncu kutu] Pendik ilçesinin verisi eksik: yaklaşık %99'u kapsanıyor. Buradaki sıralama eksik veriye dayanır.
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin. Kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Esenyurt
  - (küçük yazı) Haritada 1 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, çevrede veri kaynağında kayıtlı market yok.
  - Seçimlerinize uyan 125 bölge arasında 1. Varsayımlar değişse de sırası değişmiyor.
  - Bütün İstanbul'da 7. sırada (2.600 bölge arasında); varsayımlar değişirse 1.-47. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Esenyurt
  - (küçük yazı) Haritada 2 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Seçimlerinize uyan 125 bölge arasında 2. Varsayımlar değişirse 2.-3. arasında oynar.
  - Bütün İstanbul'da 52. sırada (2.600 bölge arasında); varsayımlar değişirse 36.-72. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 3 market mağazası var.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Esenyurt
  - (küçük yazı) Haritada 3 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Seçimlerinize uyan 125 bölge arasında 3. Varsayımlar değişirse 2.-3. arasında oynar.
  - Bütün İstanbul'da 66. sırada (2.600 bölge arasında); varsayımlar değişirse 32.-124. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri (raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (125 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

- **Ayrıntılar ve sınırlılıklar:** kararlaştırılmış tam sınırlılık metni (aynen), "bu sınamaya/teste girmedi" notu (varsa), kira ve bütçe notu, sıra aralığının neyi göstermediği, market için veri kaynağı notu ve veri kaynaklarının atıfları.
- **Teknik ayrıntılar:** terimlerin açıklamaları, kalite etiketinin teknik metni ve ölçüm değerleri, varsayılan ağırlıklar ve yönleri, her bölgenin sayısal puanı, kesin kapsama oranları, rakip sayısının kesin değeri ve veri sürümü.

## Örnek 4: Spor salonu, İstanbul geneli, rakip "Az olsun"

Yapılan seçimler: Ne açmak istiyorsunuz? Spor salonu; Nerede? İstanbul; İlçe: seçilmedi (bütün İstanbul); Çevrede ne kadar rakip olabilir? Az olsun.

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:

- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)

Ana alan:

- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- Soru: Ne açmak istiyorsunuz? Seçili: Spor salonu (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- Soru: Nerede? Seçili: İstanbul (seçenekler: İstanbul)
- Soru: İsterseniz ilçe seçin (seçmezseniz bütün İstanbul) Seçili: boş
- (küçük yazı) Verisi olmadığı için seçilemeyen ilçe: Silivri.
- Soru: Çevrede ne kadar rakip olabilir? Seçili: Az olsun (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
- (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- **İstanbul'da Spor salonu için sıralamada ilk 3 bölge**
- (küçük yazı) Çevresinde çok spor salonu bulunan 558 bölge listelenmedi.
- [Kırmızı kutu] **Sonuçların sağlamlığı: Zayıf** / Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın en az 13'ü spor salonu değil gibi görünüyor. Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir. Sonuçlara çok temkinli bakın.
- [Mavi kutu] Gösterilen bölgelerin verisi tam.
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin. Kayıtlı spor salonu görünmemesi puanı yükseltir; bu, orada spor salonu olmadığı anlamına gelmez.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Küçükçekmece (Bağcılar sınırında)
  - (küçük yazı) Haritada 1 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevresinde çok ofis ve ortak çalışma alanı var, uydudan bakıldığında geceleri çok ışıklı.
  - Rakip seçiminize uyan 2.042 bölge arasında 1. Varsayımlar değişirse 1.-2. arasında oynar.
  - Bütün İstanbul'da 1. sırada (2.600 bölge arasında); varsayımlar değişirse 1.-2. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 3 spor salonu var.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Zeytinburnu
  - (küçük yazı) Haritada 2 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevresinde çok ofis ve ortak çalışma alanı var, uydudan bakıldığında geceleri çok ışıklı.
  - Rakip seçiminize uyan 2.042 bölge arasında 2. Varsayımlar değişirse 2.-3. arasında oynar.
  - Bütün İstanbul'da 2. sırada (2.600 bölge arasında); varsayımlar değişirse 2.-3. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 1 spor salonu var.
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Bahçelievler
  - (küçük yazı) Haritada 3 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevresinde çok ofis ve ortak çalışma alanı var, uydudan bakıldığında geceleri çok ışıklı.
  - Rakip seçiminize uyan 2.042 bölge arasında 3. Varsayımlar değişirse 3.-5. arasında oynar.
  - Bütün İstanbul'da 4. sırada (2.600 bölge arasında); varsayımlar değişirse 3.-7. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı 3 spor salonu var.
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Raylı sistem (metro, tramvay, Marmaray ve diğer hatlar) yolcu sayılarıyla yaptığımız sınamada yeterli uyum çıkmadı; son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın.
- (küçük yazı) Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı), İBB Açık Veri (raylı sistem yolcu sayıları); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (2.042 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

- **Ayrıntılar ve sınırlılıklar:** kararlaştırılmış tam sınırlılık metni (aynen), "bu sınamaya/teste girmedi" notu (varsa), kira ve bütçe notu, sıra aralığının neyi göstermediği, market için veri kaynağı notu ve veri kaynaklarının atıfları.
- **Teknik ayrıntılar:** terimlerin açıklamaları, kalite etiketinin teknik metni ve ölçüm değerleri, varsayılan ağırlıklar ve yönleri, her bölgenin sayısal puanı, kesin kapsama oranları, rakip sayısının kesin değeri ve veri sürümü.

---

# Sakarya örnekleri (Faz 6.4-C)

Tarih: 2026-12-22. Yukarıdaki dört örnek uygulamada yalnızca İstanbul varken alındı (o zaman "Nerede?" sorusunun tek seçeneği İstanbul'du); aşağıdaki iki örnek Sakarya
eklendikten sonra, aynı yöntemle (uygulamanın başsız test aracıyla açılıp ekrandan okunarak; üretici git dışı `gecici/sakarya-endeks/ornek_uret.py`) alındı. Yalnızca
varsayılan ekran metinleri yazılmıştır; bölge kimliği ve işletme adı yoktur. Bu dosya yeni sayı üretmez. Kullanım kaydı bu örneklerde yazılmadı.

Sakarya'da dikkat edilecekler: etiket "Henüz sınanmadı" (spor salonunda "Zayıf"); uyarı notu (karar 59) ekranda görünür; yaya akışı sınaması ve şehirler arası aktarım sınaması
yapılmadığı, kapalı "Ayrıntılar ve sınırlılıklar" bölümünde tek cümleyle yazılır; ekranda İstanbul'a özgü raylı sistem ya da İBB ifadesi yoktur.

## Örnek 5: Market, bütün Sakarya, rakip fark etmez

**Not (2026-12-25, karar 64): bu ekran artık gösterilmiyor.** Sakarya + Market seçilince sonuç, harita, kartlar, kalite kutusu, indirme düğmeleri, "Ayrıntılar ve sınırlılıklar" ve "Teknik ayrıntılar" bölümleri gösterilmez, arama kaydı yazılmaz. Güncel ekran bu örneğin sonundaki "Yeni ekran" başlığı altındadır; aradaki metin 2026-12-22 tarihli eski ekrandır ve kayıt olarak durur.

Yapılan seçimler: Ne açmak istiyorsunuz? Market; Nerede? Sakarya; İlçe: seçilmedi (bütün Sakarya); Çevrede ne kadar rakip olabilir? Fark etmez.

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:
- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)
Ana alan:
- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- (sütun)
  - Soru: Ne açmak istiyorsunuz? Seçili: Market (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- (sütun)
  - Soru: Nerede? Seçili: Sakarya (seçenekler: İstanbul, Sakarya)
  - Soru: İsterseniz ilçe seçin (seçmezseniz bütün Sakarya) Seçili: boş
- (sütun)
  - Soru: Çevrede ne kadar rakip olabilir? Seçili: Fark etmez (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
  - (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- **Sakarya'da Market için sıralamada ilk 3 bölge**
- [Mavi kutu] **Sonuçların sağlamlığı: Henüz sınanmadı** / Bu şehirde yaya akışı testi yapılamadı; sonuçlar yalnızca kaba bir ön elemedir.
- [Mavi kutu] Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın).
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin. Kayıtlı market görünmemesi puanı yükseltir; bu, orada market olmadığı anlamına gelmez.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Hendek
  - (küçük yazı) Haritada 1 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 1. Varsayımlar değişse de sırası değişmiyor.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Akyazı (Karapürçek sınırında)
  - (küçük yazı) Haritada 2 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 2. Varsayımlar değişirse 2.-3. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Arifiye
  - (küçük yazı) Haritada 3 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevredeki market başına düşen nüfus fazla, uydudan bakıldığında geceleri çok ışıklı.
  - Genel sıralamada 3. Varsayımlar değişirse 2.-3. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç market mağazası olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik. Son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (3.281 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

- **Ayrıntılar ve sınırlılıklar:** Sakarya notu (karar 59), yaya akışı ve şehirler arası aktarım sınamalarının yapılmadığını söyleyen tek cümle (karar 60), kayıtlı mekân verisinin İstanbul'dan daha eksik olduğunu gösteren iki satır (sayılar veri dosyasından okunur), "İstanbul'da yapılan sınama; Sakarya için geçerli değildir" başlığı altında İstanbul sınamasının tam metni (karar 51), kira ve bütçe notu, sıra aralığının neyi göstermediği, market rakip notu (Sakarya sayılarıyla) ve veri kaynaklarının atıfları (İBB yok).
- **Teknik ayrıntılar:** terimlerin açıklamaları, kalite etiketinin teknik metni, varsayılan ağırlıklar ve yönleri, her bölgenin sayısal puanı, kesin kapsama oranları, rakip sayısının kesin değeri ve veri sürümü.

### Yeni ekran (2026-12-25, karar 64)

Uygulamanın başsız test aracıyla açılıp ekrandan okundu (git dışı `gecici/gizleme/ekran.py`). İlçe ve rakip seçimi ne olursa olsun aynıdır.

Kenar çubuğu:
- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)
Ana alan:
- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- (sütun)
  - Soru: Ne açmak istiyorsunuz? Seçili: Market (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- (sütun)
  - Soru: Nerede? Seçili: Sakarya (seçenekler: İstanbul, Sakarya)
  - Soru: İsterseniz ilçe seçin (seçmezseniz bütün Sakarya) Seçili: boş
- (sütun)
  - Soru: Çevrede ne kadar rakip olabilir? Seçili: Fark etmez (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
  - (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- [Turuncu kutu] Sakarya'da market için bölge sıralaması şu an gösterilmiyor. Uydu görüntüsüne bakıldığında ilk 10 bölgenin 9'u sanayi alanı gibi görünüyor (yapay zekâ kontrolü, insan kontrolü değil). Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.

## Örnek 6: Spor salonu, bütün Sakarya, rakip "Az olsun"

**Not (2026-12-26, karar 65): bu ekran artık gösterilmiyor.** Sakarya + Spor salonu seçilince sonuç, harita, kartlar, kalite kutusu, indirme düğmeleri, "Ayrıntılar ve sınırlılıklar" ve "Teknik ayrıntılar" bölümleri gösterilmez, arama kaydı yazılmaz. Güncel ekran bu örneğin sonundaki "Yeni ekran" başlığı altındadır; aradaki metin 2026-12-22 tarihli eski ekrandır ve kayıt olarak durur.

Yapılan seçimler: Ne açmak istiyorsunuz? Spor salonu; Nerede? Sakarya; İlçe: seçilmedi; Çevrede ne kadar rakip olabilir? Az olsun.

Bu örnek ayrıca şunu gösterir: Sakarya'da bölgelerin çoğunda kayıtlı spor salonu olmadığı için "Orta düzeyde olabilir" ve "Az olsun" aynı bölgeleri eler; ekran bunu açıkça yazar.

### Varsayılan ekran metni (baştan sona)

Kenar çubuğu:
- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)
Ana alan:
- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- (sütun)
  - Soru: Ne açmak istiyorsunuz? Seçili: Spor salonu (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- (sütun)
  - Soru: Nerede? Seçili: Sakarya (seçenekler: İstanbul, Sakarya)
  - Soru: İsterseniz ilçe seçin (seçmezseniz bütün Sakarya) Seçili: boş
- (sütun)
  - Soru: Çevrede ne kadar rakip olabilir? Seçili: Az olsun (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
  - (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- **Sakarya'da Spor salonu için sıralamada ilk 3 bölge**
- (küçük yazı) Çevresinde kayıtlı spor salonu bulunan 116 bölge listelenmedi (bu şehirde bölgelerin çoğunda hiç kayıtlı rakip yok; bu yüzden 'Orta düzeyde olabilir' ile 'Az olsun' aynı sonucu verir).
- [Kırmızı kutu] **Sonuçların sağlamlığı: Zayıf** / Veri kaynağındaki spor salonu kayıtlarından kontrol edilen 50 kaydın en az 13'ü spor salonu değil gibi görünüyor. Bu kontrolü bir insan değil, yapay zekâ yaptı; ileride değişebilir. Bu kontrol İstanbul örneğinde yapıldı; Sakarya için yeniden yapılmadı. Sonuçlara çok temkinli bakın.
- [Mavi kutu] Gösterilen bölgelerde nüfus ve uydu verisi tam; kayıtlı mekân verisi eksik olabilir (aşağıdaki nota bakın).
- [Turuncu kutu] Bu liste tahmini nüfus verisine dayanır. Tahmin, fabrika ve depo alanlarında da insan yaşıyor gibi gösterebilir. Karar vermeden önce yeri uydu görünümünden ya da yerinde kontrol edin. Kayıtlı spor salonu görünmemesi puanı yükseltir; bu, orada spor salonu olmadığı anlamına gelmez.
- Onay kutusu: Diğer sıralanan bölgeleri de göster (kapalı)
- [Harita]
- (küçük yazı) © OpenStreetMap contributors
- (küçük yazı) Her bölge haritada yaklaşık 0,8 km²'lik bir altıgendir.
- (sütun)
  - ### 1. Hendek
  - (küçük yazı) Haritada 1 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, çevresinde çok ofis ve ortak çalışma alanı var, uydudan bakıldığında geceleri çok ışıklı.
  - Rakip seçiminize uyan 3.165 bölge arasında 1. Varsayımlar değişirse 1.-2. arasında oynar.
  - Bütün Sakarya'da 1. sırada (3.281 bölge arasında); varsayımlar değişirse 1.-2. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç spor salonu olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 2. Arifiye
  - (küçük yazı) Haritada 2 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, uydudan bakıldığında geceleri çok ışıklı, çevrede veri kaynağında kayıtlı spor salonu yok.
  - Rakip seçiminize uyan 3.165 bölge arasında 2. Varsayımlar değişirse 1.-2. arasında oynar.
  - Bütün Sakarya'da 2. sırada (3.281 bölge arasında); varsayımlar değişirse 1.-2. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç spor salonu olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- (sütun)
  - ### 3. Arifiye
  - (küçük yazı) Haritada 3 numaralı alan.
  - Öne çıkanlar: çevresinde nüfus yoğun, uydudan bakıldığında geceleri çok ışıklı, çevrede veri kaynağında kayıtlı spor salonu yok.
  - Rakip seçiminize uyan 3.165 bölge arasında 3. Varsayımlar değişirse 3.-6. arasında oynar.
  - Bütün Sakarya'da 3. sırada (3.281 bölge arasında); varsayımlar değişirse 3.-7. arasında oynar.
  - Çevrede (10 dakika yürüme) veri kaynağında kayıtlı rakip yok (bu, hiç spor salonu olmadığı anlamına gelmez).
  - [Bağlantı] Uydu görünümünde bak
- Soru: Daha fazla bölge göster Seçili: 3 bölge (seçenekler: 3 bölge, 10 bölge, 20 bölge)
- ---
- [Turuncu kutu] Bu sonuçlar kesin bir öneri değil, bölgeleri karşılaştırmak için kaba bir ön elemedir. Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı. Bu şehirde kayıtlı mekân verisi de İstanbul'dan daha eksik. Son kararı sahada bakarak verin. Kira, bütçe ve ciro bilgisi içermez.
- (küçük yazı) Bu iş türünün sıralaması büyük ölçüde nüfus sıralamasına yakın.
- (küçük yazı) Veri kaynakları: Overture Maps Foundation (mekânlar), WorldPop (nüfus, CC BY 4.0), NOAA/EOG VIIRS (gece ışığı); harita © OpenStreetMap contributors. Ayrıntı aşağıda.
- **İsterseniz sonuçları indirin**
- (küçük yazı) Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir (3.165 bölge).
- (sütun)
  - Düğme (indirme): Özet (sade CSV)
- (sütun)
  - Düğme (indirme): Ayrıntılı CSV
- (sütun)
  - Düğme (indirme): KML (Google Earth için)
- [Kapalı bölüm: Ayrıntılar ve sınırlılıklar]
- [Kapalı bölüm: Teknik ayrıntılar]

### Kapalı bölümlerde ne var

Örnek 5 ile aynı türden içerik; spor salonu için kalite etiketi "Zayıf"tır ve kontrolün İstanbul örneğinde yapıldığı, Sakarya için yeniden yapılmadığı yazılır.

### Yeni ekran (2026-12-26, karar 65)

Uygulamanın başsız test aracıyla açılıp ekrandan okundu (git dışı `gecici/gizleme/ekran.py`). İlçe ve rakip seçimi ne olursa olsun aynıdır.

Kenar çubuğu:
- (küçük yazı) Aramalarınız yalnızca bu bilgisayarda kaydedilir; kişisel bilgi tutulmaz.
- Aç-kapa: Aramaları kaydet (açık)
Ana alan:
- **Yeni işletme için bölge karşılaştırma**
- (küçük yazı) Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.
- (sütun)
  - Soru: Ne açmak istiyorsunuz? Seçili: Spor salonu (seçenekler: Market, Kafe/Restoran, Ofis, Yazılım ofisi, Spor salonu)
- (sütun)
  - Soru: Nerede? Seçili: Sakarya (seçenekler: İstanbul, Sakarya)
  - Soru: İsterseniz ilçe seçin (seçmezseniz bütün Sakarya) Seçili: boş
- (sütun)
  - Soru: Çevrede ne kadar rakip olabilir? Seçili: Az olsun (seçenekler: Fark etmez, Orta düzeyde olabilir, Az olsun)
  - (küçük yazı) Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için "Az olsun" ya da "Orta düzeyde olabilir" seçeneğini seçin.
- [Turuncu kutu] Sakarya'da spor salonu için bölge sıralaması şu an gösterilmiyor. Listenin başındaki bölgeler uydu görüntüsünde sanayi alanı gibi görünüyor. Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.
