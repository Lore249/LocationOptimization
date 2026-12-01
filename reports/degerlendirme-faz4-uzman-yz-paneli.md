Karar: RED

# Değerlendirme — faz4-uzman-yz-paneli (YZ uzman paneli, mahalle_market)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-01.
Görev dosyası: tasks/faz4-uzman-yz-paneli.md (Adım 3). Bu iş Kapı 4 sonrası ek bir "YZ uzman paneli"dir; insan uzman doğrulaması değildir.

## Kısa gerekçe

Sayılar, biçim, körlük ve etiketleme doğru; bağımsız yeniden hesap tüm bildirilen değerlerle birebir tuttu. RED'in tek esaslı nedeni şu: uyum raporunun özetindeki yorum, raporun kendi sayılarıyla çelişiyor. Özette "haritadaki nüfus, YZ–sistem uyumunu yapay yükseltmemiştir" yazıyor. Oysa aynı raporun Tablo 1'deki kısmi Spearman (nüfus sabit tutulunca) değerleri, üç uzmanda da YZ–sistem uyumunun nüfus ipucu sayesinde yukarı çekildiğini gösteriyor. Görev bu yorumun sayılarla desteklenip desteklenmediğini ve aşırı iddia olup olmadığını açıkça sordu (kontrol listesi madde 1). Yorum desteklenmiyor.

## Kontrol listesi ve kanıt

### 1. Körlük

- Paket: reports/uzman-paketi/mahalle_market/uzman-paketi.md'de yalnızca harf, enlem, boylam ve Google Maps bağlantısı var. `grep -i "skor|katman|891e"` eşleşme döndürmedi. uzman-formu-1.csv yalnızca `harf,uzman_sirasi,not` sütunlarını içeriyor. GEÇTİ.
- PNG'ler (uzman-haritasi.png, uzman-yakin-gorunum.png): gözle bakıldı. Harf etiketleri ve gri gölgeleme var, renk çubuğu "nüfus (10 dk yürüme)" etiketli (0 ile yaklaşık 81 000 arası). Skor, sıra ya da katman görünmüyor. Gölgeleme, skor girdilerinden birinin kısmi sızıntısıdır. GEÇTİ (sızıntı aşağıda ayrıca ele alındı).
- YZ çıktılarında anahtara erişim izi: üç YZ dosyasında `grep -i "skor|katman|anahtar|aday evren|p_ilk20|891e|sira_p|yüzdelik"` eşleşme döndürmedi. Bağımsız ölçüm (sistem sırası her uzmanın alt kümesinde 1..n'ye indirgendi):
  - YZ sırasının sistem sırasıyla birebir aynı olduğu konum sayısı: danışman 0/21, saha müdürü 2/20, plancı 1/21. Bu, şansla beklenen düzeyde (yaklaşık 1).
  - İlk 5 örtüşmesi: 1, 2, 0.
  - YZ–sistem Spearman değerleri −0,17, 0,22 ve −0,11.
  Anahtara erişimi düşündüren bir örüntü yok. GEÇTİ.
- Harita sızıntısının raporda yazılması: uyum raporunun "Sınırlılıklar" ve "Özet" bölümlerinde açıkça yazılmış. GEÇTİ.
- Sızıntı yorumu sayılarla destekleniyor mu: HAYIR (GEÇMEDİ). Raporun kendi Tablo 1'inden:

  | uzman | ham YZ–sistem | kısmi (nüfus sabit) | fark (nüfus kanalının katkısı) |
  |---|---|---|---|
  | Danışman | −0,174 | −0,205 | +0,03 |
  | Saha müdürü | 0,224 | −0,002 | +0,23 |
  | Plancı | −0,108 | −0,213 | +0,10 |

  Üç uzmanda da nüfus kanalı YZ–sistem uyumunu yukarı itiyor. Saha müdüründeki 0,22'lik pozitif uyumun tamamı nüfus yoluyla açıklanıyor; nüfus sabit tutulunca 0'a düşüyor. Bu yüzden "yapay yükseltmemiştir" ifadesi yanlış yönde bir iddiadır. Ayrıca saha müdürü alt kümesinde sistem ile nüfus arasındaki Spearman 0,355; bunu "neredeyse ilişkisiz" diye nitelemek abartılı. Değerlerin hiçbiri anlamlı değil (bütün güven aralıkları sıfırı kapsıyor). Bu nedenle "anlamlı uyum yok" ana sonucu değişmiyor; düzeltilmesi gereken yorumdur.
- Uyum raporu, saha müdürü için "anahtarın varlığından söz ediyor" diyor. Saha müdürünün çıktı dosyasında (reports/uzman-yz-market-zinciri-saha-muduru.md) böyle bir ifade yok; dosyada `anahtar` kelimesi geçmiyor. Bu kaynağı gösterilmemiş bir iddia (küçük bulgu).

### 2. YZ çıktı biçimi

Üç dosya bağımsız betikle ayrıştırıldı (scipy ve kendi regex'im; tools/ kodu kullanılmadı).
- İlk satır tam olarak "YZ uzman görüşü — insan uzman doğrulaması değildir.": üçünde de True.
- Sıralar 1..n ardışık ve tekil; sıralı ve "Tanımıyorum" listeleri ayrık; birleşimleri anahtardaki 25 harfle aynı:
  - danışman: n=21, Tanımıyorum G, J, L, P
  - saha müdürü: n=20, Tanımıyorum A, B, L, P, S
  - plancı: n=21, Tanımıyorum B, F, K, L
  - Toplamlar 25/25/25.
- Rakam, nüfus değeri, ciro ya da satış tahmini yok. `grep -E "[0-9]{2,}|ciro|satış|nüfus|siyas|seçim|parti"` (tablo sıra sütunu hariç) yalnızca 3. satırdaki "ciro/satış tahmini içermez" ve "nüfus gölgeli harita" ifadelerini buldu. Bunlar sayı ya da tahmin değil.
- Siyasi gerekçe yok. Gerekçelerde konut dokusu, ulaşım, yaya, gelir ve rekabet geçiyor.
- GEÇTİ.

### 3. Sayılar (bağımsız yeniden hesap)

Betik: scipy.stats.spearmanr. Sistem sırası anahtarın mahalle_market bölümündeki "aday evren sırası" sütunundan alındı; ayrıca skor sütunuyla da denendi ve aynı sonuç çıktı. Nüfus için features/h3_ozellikler.parquet `nufus_10dk` kullanıldı.

| ölçü | bildirilen | yeniden hesap | sonuç |
|---|---|---|---|
| YZ–sistem danışman (n=21) | −0,174 | −0,174 | eşleşti |
| YZ–sistem saha müdürü (n=20) | 0,224 | 0,224 | eşleşti |
| YZ–sistem plancı (n=21) | −0,108 | −0,108 | eşleşti |
| YZ–nüfus | 0,138 / 0,635 / 0,449 | 0,138 / 0,635 / 0,449 | eşleşti |
| sistem–nüfus (alt kümeler) | 0,184 / 0,355 / 0,177 | 0,184 / 0,355 / 0,177 | eşleşti |
| sistem–nüfus (25 konum) | 0,033 | 0,033 | eşleşti |
| ikili YZ (n=18) | 0,581 / 0,695 / 0,903 | 0,581 / 0,695 / 0,903 | eşleşti |
| üçünün ortak konumu | 16 | 16 | eşleşti |
| katman ortalamaları (Tablo 3) | 9 satır | 9 satır | eşleşti |

- Kısmi Spearman elle kontrol edildi (saha müdürü): (0,224 − 0,635·0,355) / √((1−0,635²)(1−0,355²)) = −0,002. Eşleşti.
- Yeniden üretim: `python tools/uzman_uyum_calistir.py <scratchpad>` çıktısındaki Tablo 1–3 ile rapordaki tablolar `diff` ile karşılaştırıldı; sonuç AYNI. Bootstrap aralıkları ve p değerleri de birebir tuttu, yani sabit tohum çalışıyor.
- `.venv/Scripts/python.exe -m pytest -q` sonucu: 174 passed in 26.56s.
- GEÇTİ.

### 4. Uyum raporu (reports/uzman-yz-uyum.md)

- "YZ uzman paneli" etiketi başlıkta, Durum ve Özet bölümlerinde var. "insan uzman doğrulaması değildir" uyarısı 3. satırda. GEÇTİ.
- n'ler (21/20/21, ikili 18, ortak 16) yazılı. GEÇTİ.
- Sınırlılıklar:
  - semt tahmini ve tanıma hataları: var
  - aynı modelin ortak eğilimi: var
  - körlüğün talimata dayanması: var
  - harita sızıntısı: var
  - saha müdürünün görev dosyasını okuması: var
  - tek format: var
  - küçük n: var
  - çoklu karşılaştırma düzeltmesi yapılmadığı: var

  GEÇTİ.
- Yasak içerik:
  - Raporda harf→h3 eşleşmesi yok; `grep "891e"` eşleşme döndürmedi.
  - Harf bazında sistem sırası ya da skor yok.
  - Sistem sırası listesi yok.
  - Raporda harf olarak yalnızca "Tanımıyorum" harfleri geçiyor. Sistem bilgisi yalnızca toplu olarak veriliyor: katman ortalamaları ve sistem sırasının "~1–7000" aralığı (gerçek değer 1–6668).

  GEÇTİ.
- Kapı 4 listesi (ilgili maddeler): bu raporda sıralama iddiası yok (yalnızca uyum ölçüleri var); ciro ve siyasi veri yok; Sınırlılıklar bölümü var. reports/rapor-taslak.md ve README YZ çıktılarına atıf yapmıyor; `grep "uzman-yz"` eşleşme döndürmedi, yani ana rapora henüz girmemiş.

### 5. Siyasi veri, ciro, data/firma/

- Üç YZ dosyasında ve uyum raporunda siyasi içerik yok. "Ciro" yalnızca "yok / yapılmadı" uyarısı olarak geçiyor.
- data/firma/ boş. `git status --short data/` temiz.
- reports/uzman-anahtar.md .gitignore'da (`git check-ignore`: .gitignore:8).
- GEÇTİ.

## Düzeltilecek maddeler (hesaplama-ajani, reports/uzman-yz-uyum.md)

1. Özet maddesindeki "yani haritadaki nüfus, YZ–sistem uyumunu yapay yükseltmemiştir" cümlesini kaldır. Yerine raporun kendi sayılarına dayanan bir ifade yaz. Örnek: "Nüfus sabit tutulduğunda YZ–sistem uyumu −0,21 ile 0,00 arasına iniyor (ham değerlerden +0,03 / +0,23 / +0,10 daha düşük). Yani haritadaki nüfus ipucu uyumu yukarı yönde etkilemiş olabilir; saha müdüründeki 0,22'lik pozitif uyum tamamen bu kanalla açıklanıyor. Hiçbir değer anlamlı değil, n küçük."
2. "Bu seçilmiş konumlarda sistem sırası ile nüfus neredeyse ilişkisiz" ifadesini düzelt. Saha müdürü alt kümesinde değer 0,355; "zayıf ile orta arası, anlamlı değil" gibi sayıyla uyumlu bir nitelik kullan. "Sınırlılıklar" ve "Bilinmeyenler" bölümlerindeki kısmi Spearman cümlesini de özetle tutarlı hale getir.
3. Saha müdürü için yazılan "anahtarın varlığından söz ediyor" iddiasının kaynağını göster (ör. ajanın dönüş mesajı). Kaynak yoksa bu iddiayı kaldırıp yalnızca "görev dosyasını okudu" diye yaz. Çıktı dosyasında böyle bir ifade yok.

İsteğe bağlı, RED nedeni değil: tablolarda ondalık nokta (0.581), özette virgül (0,58) kullanılmış. Rapor taslağına taşınırsa tools/rapor_sayi_kontrol.py biçim uyarısı verir; Türkçe biçime çevirmek iyi olur.

Not: Hesap kodu, testler, sayılar ve YZ çıktıları yeniden üretilmeye gerek kalmadan doğru. Düzeltme yalnızca uyum raporundaki yorum metnini kapsıyor.

## Kullanıcıya bakılacaklar

1. Paket haritalarındaki 10 dk yürüme nüfusu gölgelemesi, ileride insan uzmanlara verilecek pakette de kalsın mı? Kalırsa insan uzman sonucu da aynı sızıntıyı taşır.
2. Üç YZ birbiriyle çok uyumlu (saha müdürü ile plancı 0,90), sistemle ise uyumsuz. Bunun "aynı modelin ortak eğilimi" olduğunu ve sistem hakkında bir kanıt olmadığını, panel herhangi bir yerde anılırsa açıkça yazmak gerekir.
3. YZ çıktılarındaki semt tahminlerinin (ör. aynı harfe farklı semtler verilmesi: D için Acıbadem/Hasanpaşa, Moda/Caferağa, Altıyol/Fikirtepe) yerel bilgiyle tutarlılığını gözle kontrol edin.
