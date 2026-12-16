Karar: KABUL

# Değerlendirme: market biçimi incelemesi, karar 48 metni, Faz 6 taslağı

Tarih: 2026-12-16. Temel commit 3fcef78; denetlenen işler commit edilmemiş hâldedir.

| Paket | Karar |
|---|---|
| 1. Market biçimi incelemesi | **KABUL** (kullanıcı özetine üç not taşınmalı, aşağıda) |
| 2. Karar 48 sınırlılık cümlesi | **KABUL** |
| 3. Faz 6 görev taslağı | **KABUL** (taslak olarak; altı düzeltme Adım 6.0'dan önce yapılmalı) |

Engelleyen bulgu yok. Kapı 5 kararı kullanıcınındır; bu belge kapı onayı değildir.

## Paket 1: market biçimi incelemesi

Sayıları projenin araçlarını kullanmadan, kendi kodumla yeniden ürettim: rakip sayımı, Huff çekimi, yüzdelik ve sıra dahil. Yalnızca nüfus (10 dk), ışık ve POI sütunlarını hazır aldım; bunlar senaryolarda değişmiyor.

| Kontrol | Rapor | Kendi hesabım | Sonuç |
|---|---|---|---|
| Mağaza / toptan | 9.560 / 55 | 9.560 / 55 | aynı |
| A101, ŞOK, BİM mahalle market | 2.393 / 2.039 / 73 | 2.393 / 2.039 / 73 | aynı |
| İndirim etiketli; zinciri bilinen | 126; 0 | 126; 0 | aynı |
| Zincir × biçim ve toptan tabloları | 15 + 5 satır | hepsi | aynı |
| Rakip = 0, aday (indirim / süper / mahalle) | 17.112 / 16.099 / 9.005 | aynı | aynı |
| Rakip = 0, ilk %10 | 1.788 / 1.682 / 113 | aynı | aynı |
| Rakip = 0, ilk 10 | 10 / 10 / 1 | 10 / 10 / 1 | aynı |
| 20 hücrede toplam mağaza | 18-52, ortanca 31, toplam 658 | aynı | aynı |
| 20 hücrede A101 / ŞOK / BİM / Migros / CarrefourSA / bilinmiyor | 178 / 149 / 4 / 16 / 4 / 289 | aynı | aynı |
| S0 sağlaması | fark 0 | rakip farkı 0; çekim farkı en çok 2,8e-8; skor farkı 2,2e-16 | aynı |
| S1 mağaza sayısı | 4.636 / 1.259 / 3.665 (5.526 değişen) | aynı | aynı |
| S1 Spearman | 0,957 / 0,972 / 0,981 | 0,9573 / 0,9723 / 0,9812 | aynı |
| S1 ilk 10, ilk 20, ilk %10 ortaklığı | 0-0-0,512; 3-5-0,532; 0-4-0,755 | aynı | aynı |
| S2 Spearman | 0,957 / 0,956 / 1,000 | 0,9565 / 0,9558 / 0,9997 | aynı |
| S2 ilk 10, ilk 20, ilk %10 ortaklığı | 0-0-0,558; 0-0-0,529; 7-15-0,972 | aynı | aynı |
| Yeni ilk 10 ilçeleri (9 satır) | | hepsi | aynı |
| S0 ilk 10'un yeni sıraları | | bir değer 2.639, raporda 2.640 (eşit skorda yuvarlama) | önemsiz |

Aracı proje dışı geçici bir kopyada da çalıştırdım. Rapor ve JSON aynı çıktı; fark yalnızca git bilgisinde ve dışarıdan verilen test özetlerinde.

**Karar izi.** Dosya:satır atıflarını tek tek açtım; hepsi doğru satırı gösteriyor. "A101, ŞOK, BİM mahalle markete düşüyor" cümlesini izlenen bütün metin dosyalarında (README dahil) ve görev, rapor, README dosyalarının git geçmişinde aradım; ben de bulamadım. Biçimin yalnızca kategoriden gelmesi kullanıcının yazılı kararıdır (`tasks/faz1-araclar-degisiklik1.md:13`); bu kararın sonucu yazılmamış.

**Dil ve sınırlar.** Hüküm ve öneri yok. Yaya akışı ya da yerleşim modeliyle karşılaştırma yok. Ciro yok. Sade ilk bölüm doğru.

### Kullanıcı özetine taşınması gereken üç not (engellemez)

1. **Zincire göre biçim (S1) "rakip 0" görüntüsünü süpermarkette gidermiyor.** S1 süpermarket ilk 10'unun onunda da rakip 0, ama çevrelerinde 18-50 mağaza var (kendi hesabım: 38, 29, 50, 44, 48, 18, 39, 35, 25, 25). Rapor 0'ları tabloda veriyor, çevredeki mağaza sayısını vermiyor. S1 indirim ilk 10'unda ise çevrede 1-13 mağaza var.
   - Yani iki neden birlikte çalışıyor: etiket ve endeksin yapısı. Endeks, aynı biçimde rakibi olmayan hücreyi öne alıyor.
   - İndirimde tek bir etiketli mağaza rakip bileşenini 0,527'den 0,031'e düşürüyor (skorda yaklaşık 0,074).
2. **BİM veride neredeyse yok: İstanbul'da 75 kayıt** (ŞOK 2.040, A101 2.395). Rapor sayıyı veriyor ama "Bilinmeyenler"de sınırlılık olarak yazmıyor. Bu bir kapsam eksiği gibi görünüyor: zinciri bilinmeyenlerde adında BİM geçen yalnızca 12 kayıt var. S1 ve S2 de bu mağazaları göremez. Aynı eksik Sakarya için karar 23'te yazılı.
3. **Aynı yerin çift kaydı olabilir; raporda yazılmamış.** 25 m içinde 788 mağaza çifti var: 96'sı aynı zincir, 262'sinde bir taraf bilinmiyor, 264'ünde iki taraf da bilinmiyor. Hepsi çift kayıt demek değildir. Sonuç buna dayanıklı: 50 m içindeki bütün kayıtları tek sayınca 20 hücrede 15-43 (ortanca 23,5), yalnızca zinciri bilinenleri sayınca 10-29 (ortanca 17) mağaza kalıyor.

Küçük ek: karar izi yalnızca eski tabloya (`reports/model-araclar.md:1340`) atıf veriyor. Aynı dosyanın 1091-1106. satırlarında daha güncel bir tablo var (A101 0 / 2.394 / 2; ŞOK 0 / 2.039 / 1; BİM 0 / 73 / 2). Sonucu değiştirmez, "veri görünürdü, yorum yoktu" tespitini güçlendirir.

### Görüş: endeks adları ve etkilenen işler

**Adlar ölçtüğünü anlatmıyor.**
- "İndirim" endeksinde rakip, zinciri bilinmeyen 126 `discount_store` kaydıdır. A101, ŞOK ve BİM rakip sayılmaz. Bu endeks pratikte nüfus sırasına çok yakındır (10 dk nüfusla Spearman 0,983).
- "Süpermarket" yalnızca `superstore` etiketidir: 248 kayıt, 227'sinin zinciri bilinmiyor. Migros'un 610 mağazasının 607'si bu biçimin dışındadır. Nüfusla Spearman 0,977.
- "Mahalle market" endeksi fiilen "bütün marketler" endeksidir: S2 ile Spearman 0,9997, ilk 10'un 7'si ortak. Üçü içinde adından bağımsız olarak en anlamlı rakip sayımı bundadır.
- Bugünkü tanım kalırsa "indirim" ve "süpermarket" adları kullanıcıya bu açıklama olmadan gösterilmemeli.

| Önceki sonuç | Etki |
|---|---|
| Kapı 5 ilk 10: indirim ve süpermarket | **Doğrudan.** S2'de iki liste de tümüyle değişir (0/10); S1'de indirim 0/10, süpermarket 3/10 |
| Kapı 5 ilk 10: mahalle market; ayrışma haritası | Seçime bağlı: S2'de az (7/10), S1'de tümüyle (0/10). Ayrışma haritası bu endeksi kullanıyor |
| Yaya akışı testi, üç market satırı | Sayılar bugünkü tanım için geçerli kalır; "indirim marketi" ve "süpermarket" diye yorumlanamaz. Tanım değişirse yeniden hesap gerekir. Yeni değerleri hesaplamadım: tanım bu sonuca bakılarak seçilmemeli |
| İleriye dönük kayıt | Dondurulmuş hâliyle geçerli. Tanım değişirse eski kayıt silinmeden, yeni sürüme bakılmadan ikinci bir kayıt gerekir |
| Faz 2-4 raporu: fırsat skorları, haritalar, ilk 20 tabloları | **Doğrudan** (indirim, süpermarket). `reports/rapor-taslak.md:10` "indirim marketi" diyor, nedeni yazılı değil |
| Faz 2 uzman paketi (mahalle market) | Seçime bağlı; S2'de az |
| Faz 3 vekil doğrulama | Etkilenmez: rakip ve Huff kullanılmadı |
| 5.4 etiketleri ve market yerleşim modeli | Etkilenmez: bütün market kategorileri birlikte, rakip ve çekim modelde yok. Yalnızca endeksle karşılaştırma satırları etkilenir |
| Kafe, ofis, yazılım endeksleri ve testleri | Etkilenmez |

## Paket 2: karar 48 cümlesi

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Yalnızca cümle ve notlar değişmiş | `git diff`: JSON 1 satır; ilk 20 raporu 1; özgü fark raporu 2; `model-faz5-endeks.md` 3; araçta sabit ve bir yorum; kararlarda karar 29 notu, 48 ve 49 | GEÇTİ |
| Yeni cümle birebir aynı | Araçtaki sabitle karşılaştırma: JSON 1, raporlar 1 + 2 + 3, Faz 6 taslağı 1, kararlar 1 | GEÇTİ |
| Eski cümle | Yalnızca `tasks/faz5-endeks-ozgu-fark.md`, `reports/degerlendirme-kapi5.md` (tarihsel) ve karar 29'un alıntısında; alıntının yanında "yerine karar 48 geçer" notu var | GEÇTİ |
| `reports/geriye-test.md` ile tutarlılık | Altı değer 0,0873-0,3926; hepsi 0,4'ün altında. Kafe, ofis ve yazılım için yerleşim modeli kurulmadı | GEÇTİ |
| Araç aynı metni üretiyor | Geçici kopyada çalıştırdım: JSON ve üç rapor aynı | GEÇTİ |

Notlar (engellemez):
1. Aynı "Sınırlılık" bölümlerinde eskimiş bir ifade duruyor: "vekil doğrulaması (Adım 5.4) henüz yapılmadı" (`reports/endeks-ilk20-ilceler-istanbul.md:206`, `reports/endeks-ozgu-fark-istanbul.md:170`). Market için 5.4b yapıldı. Öneri: "yalnızca market için yapıldı".
2. `reports/kapi5-ilk10-istanbul.md:21` aynı anlamda ama başka sözcükler kullanıyor ve yaya akışı sonucunu içermiyor. Paket yeniden üretilirse karar 48 metni konmalı.

## Paket 3: Faz 6 taslağı

| Kontrol | Sonuç |
|---|---|
| Karar 6, 8, 9, 17, 39, 43, 44, 45, 46, 48 | Çelişki bulmadım |
| Spor salonu, yaş katmanı, gösterim maddeleri, 3D | Hepsi var (6.2b, 6.2c, 6.2, 6.5) |
| Önceki sürümden düşen onaylı koşul | Yok; satır satır karşılaştırdım |
| Kapı 6 listesi | Her maddenin karşılığı var |
| Kapı 5'ten önce kod yazılmaması | Yazılı; `app/` yok |

Adım 6.0'dan önce düzeltilmesi önerilenler (engellemez; kod bu dosyaya dayanarak yazılmıyor):
1. **"Öneri" işareti eksik.** Başlık, işaretsiz satırları onaylı gibi gösteriyor. Şunlar karar dosyasında yok: "Ekim ve Aralık 2026 arşivleri Faz 6 endeksinde de kullanılmaz" (satır 94; karar 41 ve 44 yalnızca Faz 5 için), spor salonunda istasyon testinin aynı eşikle yapılması (satır 67), aktarımın yalnızca markette yapılması (satır 86). Bu satırlara "öneri" yazılmalı ya da başlık "kararı gösterilmeyen satır öneridir" olmalı.
2. **Sınırlılık notu (satır 53) Sakarya'da ve spor salonunda yanlış anlaşılır.** İstasyon testi İstanbul'da, altı endeksle yapıldı. Sakarya ekranında "bu test İstanbul'da yapıldı", spor salonunda "bu endeks teste girmedi" eki gerekir. Karar 48 metni aynen kaldığı için ek cümle kullanıcıya sorulmalı.
3. **Süzgeçten sonra sıra belirsiz.** İlçe ya da rakip toleransı seçilince "Sıra 2 (1-9)" bütün şehirde mi, seçilenler içinde mi? Uygulama hesap yapmayacağı için (hazır katman) bu 6.1 görev dosyasında tanımlanmalı.
4. **"Kısmen geçti (2/3)" örneği (satır 49) yanıltabilir.** Gerçek sonuç 0/3. Yanına "bugünkü sonuç: üçü de geçmedi" yazılmalı.
5. **Bilinen veri eksikleri örneğine (satır 47) İstanbul BİM de girmeli** (75 kayıt), yalnızca Sakarya değil.
6. **Market biçimi adları** 6.0'ın birinci sorusuna eklenmeli: tanım değişmezse uygulamada "indirim" ve "süpermarket" nasıl adlandırılacak?

## Genel kontroller

| Kontrol | Çıktı |
|---|---|
| `python -m pytest -q` | 772 passed (3 dk 14 sn) |
| `tools/ad_taramasi.py` | TEMİZ; 424 tekil ad |
| `tools/ileriye_kayit.py --sehir istanbul --dogrula` | TAMAM; 14 dosya, kayıt commit 9a8c938 |
| Çıktı dosyaları | Dört dosya var ve dolu |
| `data/firma/`, Overture 2026-10-21 | Açmadım; kod da açmıyor |
| Ciro, siyasi veri, mutlak yol | Yok |

Sıra aralığı: S0 ilk 10 hücrelerinin %5-%95 aralığı indirimde 1-22, süpermarkette 1-17 arasındadır. S1 ve S2 için aralık hesaplanmadı; o listeler kesin sıra gibi okunmamalı.

## Kullanıcıya bakılacaklar

1. İndirim ve süpermarket ilk 10 hücrelerine uydudan bakarken çevredeki A101, ŞOK ve BİM'lere de bakın: bu hücrelerde rakip "0" yazıyor ama 18-52 market kaydı var.
2. Bildiğiniz birkaç mahallede BİM'lerin haritada eksik olup olmadığına bakın; biçim tanımı değişse de bu eksik kalır.
3. "İndirim" ve "süpermarket" ayrı kalacak mı, kalacaksa hangi mağazalar rakip sayılacak? Bu ürün tanımı kararıdır; yaya akışı sonucuna bakarak seçilmemeli.
