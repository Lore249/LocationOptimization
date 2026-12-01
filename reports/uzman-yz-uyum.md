# YZ uzman paneli — uyum raporu (mahalle_market)

**Bu bir yapay zekâ rol canlandırmasıdır; insan uzman doğrulaması değildir.**

## Durum

Tamamlandı; degerlendirici KABUL (düzeltme 1 sonrası, reports/degerlendirme-faz4-uzman-yz-paneli-duzeltme1.md). Bu rapordaki üç uzman sıralaması yapay zekâ (Claude, "uzman" alt ajanı) tarafından üretilmiştir; uyum hesapları da yapay zekâ ajanları tarafından yapılmış ve denetlenmiştir. Etiket: **YZ uzman paneli**. İnsan uzman değerlendirmesi kullanıcı kararıyla proje sonunda ayrıca beklenmektedir ve bu rapor onun yerine geçmez.

## Özet (YZ uzman paneli)

- Üç YZ rolünün (n = 21, 20, 21) sıralaması sistem sırasıyla anlamlı bir uyum göstermedi: Spearman −0,17 / 0,22 / −0,11; hepsinin %95 bootstrap aralığı sıfırı kapsıyor (n küçük, aralıklar geniş).
- Üç YZ birbirleriyle belirgin biçimde uyumlu: ikili Spearman 0,58 / 0,70 / 0,90 (n = 18). Bu uyum, aynı modelden gelmenin ortak eğilimlerini de yansıtıyor olabilir; sistemle uyum anlamına gelmez.
- Harita sızıntısı: paket haritasında gölgelenen değişken 10 dk yürüme nüfusudur. YZ sırası ile bu değişkenin sırası arasındaki Spearman 0,14 / 0,64 / 0,45; yani saha müdürü ve (sınırda) şehir plancısı sıralamasında haritadaki nüfus izi görünüyor. Sistem sırası ile nüfus arasındaki ilişki alt kümelerde düşük ile orta arasındadır (danışman 0,18; saha müdürü 0,36; plancı 0,18) ve 25 konumun tamamında 0,03'tür; yani "ilişkisiz" denemez, özellikle saha müdürünün alt kümesinde orta düzeydedir. Nüfus sabit tutulunca (kısmi Spearman) YZ–sistem uyumu üç uzmanda da düşüyor: danışman −0,174 → −0,205, saha müdürü 0,224 → −0,002, plancı −0,108 → −0,213. Saha müdürünün 0,224'lük uyumu nüfus ipucu yoluyla açıklanabilir; nüfus ipucu uyumu yukarı çekmiş olabilir. Ana sonuç değişmez: hiçbir uzmanda anlamlı YZ–sistem uyumu yok. Bu bir yorumdur, n küçüktür.
- Sistemin geçerliliği hakkında bu sonuçla kanıt veya çürütme iddiası yoktur; n küçük ve ölçüt YZ rol canlandırmasıdır.

## Girdi

- YZ çıktıları: reports/uzman-yz-perakende-gayrimenkul-danismani.md, reports/uzman-yz-market-zinciri-saha-muduru.md, reports/uzman-yz-sehir-plancisi.md (üçü de "YZ uzman görüşü" etiketli).
- Sistem sırası: reports/uzman-anahtar.md, yalnızca mahalle_market bölümü ("aday evren sırası" ve katman). Anahtar .gitignore'dadır; bu rapora harf→h3 eşleşmesi ve sistem sırası listesi yazılmamıştır.
- Yürüme nüfusu: features/h3_ozellikler.parquet `nufus_10dk` (features/izokron_nufus.parquet ile 25 konumda aynı değerler). Harita değişkeni olarak seçilme gerekçesi: paket haritasının (reports/uzman-paketi/mahalle_market/uzman-haritasi.png) renk çubuğu "nüfus (10 dk yürüme)" etiketli ve üst değeri (~81 000) `nufus_10dk` maksimumuyla (81 653) uyumlu. Haritayı üreten çağrı tools/ altında kayıtlı değil (tools/harita.py yalnızca genel işlev; etiket çağrıda veriliyor), bu yüzden doğrulama görsel etiket ve değer aralığı eşleşmesidir.
- Kör paket (bilgi): reports/uzman-paketi/mahalle_market/uzman-paketi.md.

## Çıktı

Bu dosya. Hesap kodu: tools/uzman_uyum.py (testli: tests/test_uzman_uyum.py), tools/uzman_uyum_calistir.py (çalıştırma betiği).

## Ne yapıldı

1. YZ çıktılarından sıra tablosu ve "Tanımıyorum" listesi okundu; sayılar dosyalardan doğrulandı: 21 sıralı (tanınmayan G, J, L, P), 20 sıralı (A, B, L, P, S), 21 sıralı (B, F, K, L). Görev metnindeki sayılarla birebir tuttu.
2. Her uzman için yalnızca o uzmanın sıraladığı konumlarda tools/siralama.py `spearman` ile sistem sırasına karşı Spearman hesaplandı. Sistem sıraları alt kümede 1..n değildir (aday evren sırası ~1–7000 aralığında); alt kümede 1..n'ye yeniden sıralayınca sonuç aynı (fark 0), çünkü Spearman sıra temellidir.
3. Aynı konumlar için YZ sırası ve sistem sırası, `nufus_10dk` sırasıyla (1 = en yüksek nüfus) karşılaştırıldı. Pozitif değer = yüksek nüfuslu konum daha uygun sıralanıyor.
4. Küçük n için `spearman_ci_p` (tools/uzman_uyum.py): 10 000 örnekli bootstrap %95 aralığı ve permütasyon p değeri, sabit tohumla. Ek bilgi olarak kısmi Spearman (YZ–sistem, nüfus sabit) hesaplandı.
5. Yeniden üretim: `python tools/uzman_uyum_calistir.py <cikti.md>` (anahtar dosyası yerel olarak mevcut olmalı); testler `python -m pytest -q` (174 test geçti).

Parametre notu: bootstrap 10 000 ve %95 aralık, standart varsayılanlardır; kalibre edilmedi. p değerleri çoklu karşılaştırma için düzeltilmedi.

## Sonuçlar

### Tablo 1. YZ sırası ile sistem sırası ve yürüme nüfusu (%95 bootstrap AA; permütasyon p; 10 000 yeniden örnekleme, sabit tohum)

| uzman | n | Spearman (sistem) | Spearman (yürüme nüfusu) | Spearman sistem–nüfus (aynı n konum) | kısmi Spearman YZ–sistem (nüfus sabit) |
|---|---|---|---|---|---|
| Perakende gayrimenkul danışmanı | 21 | −0,174 [−0,65; 0,30] (p=0,4410) | 0,138 [−0,33; 0,60] (p=0,5468) | 0,184 [−0,32; 0,65] (p=0,4272) | −0,205 |
| Market zinciri saha müdürü | 20 | 0,224 [−0,27; 0,66] (p=0,3425) | 0,635 [0,22; 0,89] (p=0,0044) | 0,355 [−0,15; 0,71] (p=0,1268) | −0,002 |
| Şehir plancısı | 21 | −0,108 [−0,53; 0,34] (p=0,6407) | 0,449 [−0,02; 0,78] (p=0,0426) | 0,177 [−0,31; 0,62] (p=0,4387) | −0,213 |

Sistem sırası – yürüme nüfusu, 25 konumun tamamı: n=25, Spearman 0,033 [−0,40; 0,46] (p=0,8767).

İşaret: sıra 1 = en uygun / en yüksek nüfus; pozitif değer = uyum. Nüfus sırası 1 = en yüksek `nufus_10dk` (features/h3_ozellikler.parquet).

### Tablo 2. İkili YZ uyumu (ortak sıralanan konumlar)

| çift | n (ortak) | Spearman |
|---|---|---|
| Perakende gayrimenkul danışmanı – Market zinciri saha müdürü | 18 | 0,581 [0,06; 0,87] (p=0,0137) |
| Perakende gayrimenkul danışmanı – Şehir plancısı | 18 | 0,695 [0,26; 0,92] (p=0,0022) |
| Market zinciri saha müdürü – Şehir plancısı | 18 | 0,903 [0,70; 0,98] (p=0,0001) |

Üçünün de sıraladığı ortak konum sayısı: 16.

### Tablo 3. Katman bazında YZ sırasının ortalaması (düşük sayı = YZ daha uygun bulmuş)

| uzman | katman | k (sıralanan) | ortalama sıra | ortalama sıra / n |
|---|---|---|---|---|
| Perakende gayrimenkul danışmanı | yüksek | 12 | 11,1 | 0,53 |
| Perakende gayrimenkul danışmanı | orta | 4 | 12,5 | 0,60 |
| Perakende gayrimenkul danışmanı | düşük | 5 | 9,6 | 0,46 |
| Market zinciri saha müdürü | yüksek | 11 | 9,0 | 0,45 |
| Market zinciri saha müdürü | orta | 4 | 11,8 | 0,59 |
| Market zinciri saha müdürü | düşük | 5 | 12,8 | 0,64 |
| Şehir plancısı | yüksek | 11 | 10,8 | 0,52 |
| Şehir plancısı | orta | 5 | 11,8 | 0,56 |
| Şehir plancısı | düşük | 5 | 10,6 | 0,50 |


Yorum (sınırlı): Katman ortalamalarında sistemin "yüksek" dediği konumlar YZ sırasında sistematik olarak üstte değil; yalnızca saha müdüründe yüksek katman (0,45) düşük katmandan (0,64) daha iyi sırada. Diğer ikisinde fark yok veya ters. n her katmanda 4–12 olduğundan bu ortalamalar kesin değildir. İkili YZ uyumu yüksektir (özellikle saha müdürü–plancı); üç YZ aynı modelden geldiği için bağımsız üç görüş sayılmamalıdır.

## Doğrulama

- Tüm sıralama tablolarında sıralar 1..n ardışık ve tekil; "Tanımıyorum" ile sıralılar ayrık ve toplamı 25 (anahtardaki konum sayısı); hücre/konum sayısı girdiyle aynı.
- Olasılık toplamı kontrolü bu hesapta uygulanmaz (olasılık değil sıra/korelasyon); korelasyonlar [-1, 1] içinde, NaN yok; nüfus değerlerinde negatif ve NaN yok. Birim: nüfus kişi sayısı (10 dk yürüme), mesafe kullanılmadı.
- Spearman aracı tools/siralama.py testli; tests/test_uzman_uyum.py ve tüm paket `python -m pytest -q`: 174 geçti.
- Anahtar mahalle_market konum sayısı: 25; h3'lerin features/h3_ozellikler içinde bulunması: 25/25.
- nufus_10dk, h3_ozellikler ile izokron_nufus arasında aynı mı (25 konum): True; negatif: 0; NaN: 0.
- Perakende gayrimenkul danışmanı: n_sıralı=21, tanımıyorum=4 (G, J, L, P); sıralar 1..n ardışık ve tekil, harfler tekrarsız ve anahtarla aynı 25'lik küme, sıralı+tanımıyorum=25: True.
- Perakende gayrimenkul danışmanı: Spearman sistem sırası ham vs 1..n yeniden sıralı: −0,174026 vs −0,174026 (fark 0,0e+00); sistem sıraları alt kümede 1..n değil, yeniden sıralama gerekmez (sıra temelli).
- Market zinciri saha müdürü: n_sıralı=20, tanımıyorum=5 (A, B, L, P, S); sıralar 1..n ardışık ve tekil, harfler tekrarsız ve anahtarla aynı 25'lik küme, sıralı+tanımıyorum=25: True.
- Market zinciri saha müdürü: Spearman sistem sırası ham vs 1..n yeniden sıralı: 0,224060 vs 0,224060 (fark 0,0e+00); sistem sıraları alt kümede 1..n değil, yeniden sıralama gerekmez (sıra temelli).
- Şehir plancısı: n_sıralı=21, tanımıyorum=4 (B, F, K, L); sıralar 1..n ardışık ve tekil, harfler tekrarsız ve anahtarla aynı 25'lik küme, sıralı+tanımıyorum=25: True.
- Şehir plancısı: Spearman sistem sırası ham vs 1..n yeniden sıralı: −0,107792 vs −0,107792 (fark 0,0e+00); sistem sıraları alt kümede 1..n değil, yeniden sıralama gerekmez (sıra temelli).
- Sistem–nüfus 25 konum n=25; ayrıca Tablo 1'deki üç alt-küme değerleri ayrı hesaplandı.
- Katman satırlarında k toplamı her uzman için n'ye eşit: True.

## Sınırlılıklar

- Küçük n (18–21): Spearman güven aralıkları çok geniştir (yaklaşık ±0,45). Anlamlılık testleri düşük güçlüdür; "uyum yok" sonucu "uyumsuzluk kanıtı" değildir. p değerleri çoklu karşılaştırma için düzeltilmemiştir.
- YZ koordinattan semt tahmini yapıyor; konum tanıma hataları olabilir. Tanıyamadığı konumlar (4–5 adet) hesaba girmez ve hangilerinin tanındığı rastgele değildir (seçilim yanlılığı olası).
- Üç YZ aynı modelden geliyor; ortak eğilimler (ör. Anadolu yakası doğusu ve batı çeperindeki konumları tanımama; yoğun merkezi semtleri üst sıraya koyma eğilimi) bağımsız üç görüş izlenimi verebilir.
- Körlük teknik değil talimata dayanır: uzman ajanlarının Read aracı vardı, anahtara erişmemeleri talimatla sağlandı. Saha müdürü çağrısına görev dosyası yolu da verildi ve ajan, teslim raporunda bu dosyayı okuduğunu bildirdi; görev dosyası anahtar dosyasının adını ve varlığını içerir, içeriğini içermez. Anahtar içeriğini kullandığına dair işaret bu analizde görülmedi ama teknik olarak dışlanamaz.
- Kısmi bilgi sızıntısı: paket haritaları skor girdisi olan 10 dk yürüme nüfusunu gösteriyor; saha müdürü (0,64) ve şehir plancısı (0,45) sıralamalarında bu izin etkisi görünüyor. Kısmi Spearman'a göre nüfus ipucu YZ–sistem uyumunu yukarı çekmiş olabilir (saha müdüründe 0,224 → −0,002). Uzmanların kendi beyanları da nüfus izini doğruluyor.
- Yalnızca bir format (mahalle_market) ve tek bir aday seçimi; diğer formatlarla genelleme yapılamaz.
- YZ sırası "yeni mahalle marketi için uygunluk" üzerine rol canlandırmasıdır; gerçek pazar sonucu değildir. Ciro/satış verisi yok, tahmini yapılmadı.

## Bilinmeyenler

- Paket haritasını üreten çağrının kodu depoda kayıtlı değil; çizilen değişken renk çubuğu etiketi ve değer aralığından `nufus_10dk` olarak eşlendi (kesin kod kanıtı yok).
- YZ'nin sıralamasında nüfus izinin tam payı bilinmiyor; kısmi Spearman (nüfus sabit) YZ–sistem için −0,213 ile −0,002 aralığındadır (nüfus sabit tutulunca uyum üç uzmanda da düşer), ama n küçük olduğundan belirsizdir. Alt kümelerde sistem–nüfus ilişkisi 0,18–0,36 aralığındadır (25 konumda 0,03); "ilişkisiz" varsayılmamalıdır.
- İnsan uzmanların aynı paketle sonucu bilinmiyor.

## Düzeltme 1

Kaynak: reports/degerlendirme-faz4-uzman-yz-paneli.md (RED, tur 1). Sayılar, kod ve testler değişmedi; yalnızca metin düzeltildi.
- Özet, harita sızıntısı maddesi: "haritadaki nüfus YZ–sistem uyumunu yapay yükseltmemiştir" ve "neredeyse ilişkisiz" ifadeleri kaldırıldı; kısmi Spearman değerleriyle tutarlı olarak "nüfus ipucu uyumu yukarı çekmiş olabilir" yazıldı; alt küme sistem–nüfus değerleri (0,18 / 0,36 / 0,18; 25 konumda 0,03) açıkça verildi.
- Sınırlılıklar (kısmi sızıntı) ve Bilinmeyenler bölümleri aynı yorumla tutarlı hale getirildi.
- Saha müdürü görev dosyası notu: kaynak uzman ajanının teslim raporudur, çıktı dosyası değildir; ifade buna göre yeniden yazıldı.
- Ondalık ayırıcı raporun tamamında virgül yapıldı.
