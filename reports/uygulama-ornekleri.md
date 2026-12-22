# Uygulama örnek sorguları (Faz 6.2, İstanbul)

Tarih: 2026-12-22. Kaynak: `app/sorgu.py` `sorgula` çıktısı (uygulamanın ekran verisi), `data/uygulama/istanbul/` katmanları (git dışı). Bölge kimliği ve işletme adı yazılmaz; bölgeler ilçe adı ve sayılarla anlatılır. Bu dosya ekran metnini aynen aktarır; yeni sayı üretmez.

## Uygulamayı açma

Uygulama **proje klasöründen (depo kökünden)** başlatılır; `.streamlit/config.toml` (adres localhost, kullanım istatistiği kapalı) yalnızca oradan okunur:

```
.venv/Scripts/python.exe -I -m streamlit run app/uygulama.py
```

Başka klasörden başlatılırsa uygulama ekranda uyarı verir ve sonuç göstermez.

Uygulama, açıklanabilir ön eleme ve sıralama aracıdır: göreli bir endeks gösterir. Her örnekte aynı üç madde ve aynı notlar ekranda bulunur (sıra aralığı kartı, kapsam bilgisi, iş türü kalite etiketi; notlar en altta bir kez verilmiştir).

## Örnek 1: Market, İstanbul geneli, rakip toleransı yüksek

- Seçim: İstanbul / Market. İlçe süzgeci yok (bütün şehir); Rakip toleransı yüksek (süzgeç yok).
- Süzgeçten sonra sıralanan bölge sayısı: 2.600 (şehirde 2.600).
- **İş türü kalite etiketi: Zayıf.** Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerin altında kaldı: yalnızca nüfus ve yalnızca toplam mekân (POI) sayısı.
  - İstasyon yolcu sayısıyla yaya akışı uyumu (Spearman katsayısı): 0,0797 (yüzde 95 aralığı: -0,062 ile 0,240); 0,4 eşiği: geçmedi.
  - Bilgi (düzeyi belirlemez): yalnızca merkezilik temel çizgisinin Spearman katsayısı 0,4065; sonradan eklenen bilgi amaçlı karşılaştırma (yaya sonuçları bilindikten sonra hesaplandı).
  - Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi. (fark aralığı: -0,006 ile 0,016)
- Ağırlıklar: Varsayılan ağırlıklar (kalibre edilmedi).
  - yürüme mesafesindeki nüfus: 0,35 (yüksek olması skoru artırır)
  - gece ışığı (ekonomik faaliyet göstergesi): 0,15 (yüksek olması skoru artırır)
  - yakındaki iş yeri ve hizmet noktası sayısı: 0,10 (yüksek olması skoru artırır)
  - çevredeki market mağazası sayısı: 0,15 (düşük olması skoru artırır)
  - beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): 0,25 (yüksek olması skoru artırır)

### 1. öneri: Güngören

- **Sıra 1 (ağırlıklar değişince 1-2)**
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 99,8 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Güngören (bölge birden çok ilçeye uzanıyor: Güngören 6 hücre, Bahçelievler 1 hücre)
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Güngören: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Kapsam: Bahçelievler: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı market mağazası: 11 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

### 2. öneri: Güngören

- **Sıra 2 (ağırlıklar değişince 2-3)**
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 99,7 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Güngören (bölge birden çok ilçeye uzanıyor: Güngören 5 hücre, Bahçelievler 2 hücre)
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Güngören: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Kapsam: Bahçelievler: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı market mağazası: 10 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

### 3. öneri: Küçükçekmece

- **Sıra 3 (ağırlıklar değişince 3-6)**
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 99,4 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Küçükçekmece (bölge birden çok ilçeye uzanıyor: Küçükçekmece 4 hücre, Bağcılar 3 hücre)
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Küçükçekmece: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Kapsam: Bağcılar: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı market mağazası: 12 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

Rakip notu (karar 50): Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.

## Örnek 2: Kafe-restoran, ilçe süzgeci Şile (kısmi kapsamlı ilçe)

- Seçim: İstanbul / Kafe-restoran. İlçe süzgeci: Şile (99 sıralanan bölge); Rakip toleransı bu iş türünde uygulanmaz.
- Süzgeçten sonra sıralanan bölge sayısı: 99 (şehirde 2.600).
- **İş türü kalite etiketi: Sınırlı.** Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerden ayırt edilemedi: yalnızca nüfus ve yalnızca toplam mekân (POI) sayısı.
  - İstasyon yolcu sayısıyla yaya akışı uyumu (Spearman katsayısı): 0,3926 (yüzde 95 aralığı: 0,268 ile 0,499); 0,4 eşiği: geçmedi.
  - Bilgi (düzeyi belirlemez): yalnızca merkezilik temel çizgisinin Spearman katsayısı 0,4066; sonradan eklenen bilgi amaçlı karşılaştırma (yaya sonuçları bilindikten sonra hesaplandı).
- Ağırlıklar: Varsayılan ağırlıklar (kalibre edilmedi).
  - çevredeki ofis, okul ve üniversite yoğunluğu: 0,25 (yüksek olması skoru artırır)
  - yürüme mesafesindeki nüfus: 0,20 (yüksek olması skoru artırır)
  - gece ışığı (ekonomik faaliyet göstergesi): 0,10 (yüksek olması skoru artırır)
  - toplu taşıma durakları (otobüs, tren, metro): 0,10 (yüksek olması skoru artırır)
  - park, sahil ve alışveriş merkezi yakınlığı: 0,10 (yüksek olması skoru artırır)
  - çevredeki kafe ve restoran kümelenmesi: 0,25 (yüksek olması skoru artırır)

### 1. öneri: Şile

- **Sıra 1 (99 bölge içinde; ağırlıklar değişince 1-1)**
- Şehir genelinde sıra 1.146 (2.600 bölge içinde; ağırlıklar değişince 1.123-1.177)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 55,0 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Şile
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Şile: kısmi kapsam (kapsama oranı %29,5; ilçe alanının yalnızca bu kadarı analiz alanında). Bu ilçedeki sıralama eksik veriye dayanır.
- Rakip: uygulanmaz
- Neden önerildi (skora en çok katkı veren üç etken):
  - Çevredeki ofis, okul ve üniversite yoğunluğu: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.
  - Çevredeki kafe ve restoran kümelenmesi: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.

### 2. öneri: Şile

- **Sıra 2 (99 bölge içinde; ağırlıklar değişince 2-3)**
- Şehir genelinde sıra 1.459 (2.600 bölge içinde; ağırlıklar değişince 1.445-1.477)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 43,0 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Şile
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Şile: kısmi kapsam (kapsama oranı %29,5; ilçe alanının yalnızca bu kadarı analiz alanında). Bu ilçedeki sıralama eksik veriye dayanır.
- Rakip: uygulanmaz
- Neden önerildi (skora en çok katkı veren üç etken):
  - Çevredeki kafe ve restoran kümelenmesi: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.
  - Çevredeki ofis, okul ve üniversite yoğunluğu: bu bölgede düzeyi düşük. Genel olarak yüksek olması skoru artırır.

### 3. öneri: Şile

- **Sıra 3 (99 bölge içinde; ağırlıklar değişince 2-3)**
- Şehir genelinde sıra 1.469 (2.600 bölge içinde; ağırlıklar değişince 1.410-1.534)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 42,7 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Şile
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Şile: kısmi kapsam (kapsama oranı %29,5; ilçe alanının yalnızca bu kadarı analiz alanında). Bu ilçedeki sıralama eksik veriye dayanır.
- Rakip: uygulanmaz
- Neden önerildi (skora en çok katkı veren üç etken):
  - Çevredeki kafe ve restoran kümelenmesi: bu bölgede düzeyi orta. Genel olarak yüksek olması skoru artırır.
  - Çevredeki ofis, okul ve üniversite yoğunluğu: bu bölgede düzeyi düşük. Genel olarak yüksek olması skoru artırır.
  - Park, sahil ve alışveriş merkezi yakınlığı: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

## Örnek 3: Market, ilçe süzgeci Esenyurt ve Pendik, rakip toleransı düşük

- Seçim: İstanbul / Market. İlçe süzgeci: Esenyurt, Pendik (196 sıralanan bölge); Rakip toleransı düşük: 71 bölge listelenmedi (aday hücrelerin ortanca market mağazası sayısı 7,0 değerini aşan bölgeler).
- Süzgeçten sonra sıralanan bölge sayısı: 125 (şehirde 2.600).
- **İş türü kalite etiketi: Zayıf.** Yalnızca endeks. İstasyon yolcu sayısıyla uyumu şu basit temel çizgilerin altında kaldı: yalnızca nüfus ve yalnızca toplam mekân (POI) sayısı.
  - İstasyon yolcu sayısıyla yaya akışı uyumu (Spearman katsayısı): 0,0797 (yüzde 95 aralığı: -0,062 ile 0,240); 0,4 eşiği: geçmedi.
  - Bilgi (düzeyi belirlemez): yalnızca merkezilik temel çizgisinin Spearman katsayısı 0,4065; sonradan eklenen bilgi amaçlı karşılaştırma (yaya sonuçları bilindikten sonra hesaplandı).
  - Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi. (fark aralığı: -0,006 ile 0,016)
- Ağırlıklar: Varsayılan ağırlıklar (kalibre edilmedi).
  - yürüme mesafesindeki nüfus: 0,35 (yüksek olması skoru artırır)
  - gece ışığı (ekonomik faaliyet göstergesi): 0,15 (yüksek olması skoru artırır)
  - yakındaki iş yeri ve hizmet noktası sayısı: 0,10 (yüksek olması skoru artırır)
  - çevredeki market mağazası sayısı: 0,15 (düşük olması skoru artırır)
  - beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): 0,25 (yüksek olması skoru artırır)

### 1. öneri: Esenyurt

- **Sıra 1 (125 bölge içinde; ağırlıklar değişince 1-1)**
- Şehir genelinde sıra 7 (2.600 bölge içinde; ağırlıklar değişince 1-47)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 99,3 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Esenyurt
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Esenyurt: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı rakip yok (0, çevrede market mağazası olmadığı anlamına gelmez)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Çevredeki market mağazası sayısı: bu bölgede düzeyi düşük. Genel olarak düşük olması skoru artırır.

### 2. öneri: Esenyurt

- **Sıra 2 (125 bölge içinde; ağırlıklar değişince 2-3)**
- Şehir genelinde sıra 52 (2.600 bölge içinde; ağırlıklar değişince 36-72)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 97,3 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Esenyurt
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Esenyurt: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı market mağazası: 3 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

### 3. öneri: Esenyurt

- **Sıra 3 (125 bölge içinde; ağırlıklar değişince 2-3)**
- Şehir genelinde sıra 66 (2.600 bölge içinde; ağırlıklar değişince 32-124)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 96,7 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Esenyurt
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Esenyurt: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı rakip yok (0, çevrede market mağazası olmadığı anlamına gelmez)
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Beklenen çekim (nüfusun, uzaklığa göre mağazalara dağılımı; Huff yöntemi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

Rakip notu (karar 50): Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor.

## Örnek 4: Spor salonu, İstanbul geneli, rakip toleransı düşük

- Seçim: İstanbul / Spor salonu. İlçe süzgeci yok (bütün şehir); Rakip toleransı düşük: 558 bölge listelenmedi (aday hücrelerin ortanca spor salonu sayısı 3,0 değerini aşan bölgeler).
- Süzgeçten sonra sıralanan bölge sayısı: 2.042 (şehirde 2.600).
- **İş türü kalite etiketi: Zayıf.** Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde 40/50 eşiğini geçmedi (en çok 37/50).
  - Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı.
  - Bu kontrol bir makullük testidir; sonuç ileride insan kontrolüyle değişebilir.
  - Yaya akışı testi: henüz sınanmadı.
- Ağırlıklar: Varsayılan ağırlıklar (kalibre edilmedi).
  - yürüme mesafesindeki nüfus: 0,35 (yüksek olması skoru artırır)
  - çevredeki ofis ve ortak çalışma alanı yoğunluğu: 0,15 (yüksek olması skoru artırır)
  - toplu taşıma durakları (otobüs, tren, metro): 0,10 (yüksek olması skoru artırır)
  - gece ışığı (ekonomik faaliyet göstergesi): 0,15 (yüksek olması skoru artırır)
  - çevredeki spor salonu sayısı: 0,25 (düşük olması skoru artırır)

### 1. öneri: Küçükçekmece

- **Sıra 1 (2.042 bölge içinde; ağırlıklar değişince 1-2)**
- Şehir genelinde sıra 1 (2.600 bölge içinde; ağırlıklar değişince 1-2)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 99,2 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Küçükçekmece (bölge birden çok ilçeye uzanıyor: Küçükçekmece 4 hücre, Bağcılar 3 hücre)
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Küçükçekmece: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Kapsam: Bağcılar: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı spor salonu: 3 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).
- Spearman: iki sıralamanın benzerliği; 1'e yakınsa iki sıralama neredeyse aynıdır.
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Çevredeki ofis ve ortak çalışma alanı yoğunluğu: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

### 2. öneri: Zeytinburnu

- **Sıra 2 (2.042 bölge içinde; ağırlıklar değişince 2-3)**
- Şehir genelinde sıra 2 (2.600 bölge içinde; ağırlıklar değişince 2-3)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 98,9 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Zeytinburnu
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Zeytinburnu: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı spor salonu: 1 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).
- Spearman: iki sıralamanın benzerliği; 1'e yakınsa iki sıralama neredeyse aynıdır.
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Çevredeki ofis ve ortak çalışma alanı yoğunluğu: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

### 3. öneri: Bahçelievler

- **Sıra 3 (2.042 bölge içinde; ağırlıklar değişince 3-5)**
- Şehir genelinde sıra 4 (2.600 bölge içinde; ağırlıklar değişince 3-7)
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Bölge endeksi: 98,6 (0-100, göreli). Yüzde ya da başarı puanı değildir; yalnızca bölgeleri birbirine göre sıralamaya yarar.
- İlçe: Bahçelievler
- Bölge 7 aday hücreden oluşuyor (sıralanması için en az 4 gerekir).
- Kapsam: Bahçelievler: ilçe analiz alanında tam kapsanıyor (kapsama oranı %100,0).
- Rakip: veri kaynağında kayıtlı spor salonu: 3 (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)
- Bu endeks nüfus sıralamasına çok yakın (Spearman 0,939).
- Spearman: iki sıralamanın benzerliği; 1'e yakınsa iki sıralama neredeyse aynıdır.
- Neden önerildi (skora en çok katkı veren üç etken):
  - Yürüme mesafesindeki nüfus: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Çevredeki ofis ve ortak çalışma alanı yoğunluğu: bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.
  - Gece ışığı (ekonomik faaliyet göstergesi): bu bölgede düzeyi yüksek. Genel olarak yüksek olması skoru artırır.

## Her sonuç ekranında bulunan notlar

- Sınırlılık notu (karar 51, aynen): Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.
  - Yaya akışı testine girmeyen iş türünde yanına eklenir: "Spor salonu bu teste girmedi."
- Endeks göreli bir "ilgili insan yoğunluğu" göstergesidir; market yerleşim modeli yalnızca nüfusa göre sıralamadan ayırt edilememiştir.
- Kira ve bütçe bilgisi içermez. Göreli endekstir; gerçek yaya sayısı ya da satış tahmini değildir.
- Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez.
- Veri sürümü: Overture Places 2026-11-18.0; WorldPop R2025A (2025); VIIRS gece ışığı Annual VNL V2.2 (2025); ilçe sınırları HDX COD-AB v01 (2022-01-01); bölge katmanı: 1.000 ağırlık denemesi (ağırlıklar 0,8-1,2 katı arasında rastgele değiştirildi; tohum 20261208); endeks dosyası özeti (SHA-256, ilk 12 hane): ff1f048c1f57.
- Atıflar:
  - Nüfus: WorldPop (www.worldpop.org), University of Southampton; Global2 R2025A v1, Türkiye 2025, 100 m; CC BY 4.0; DOI 10.5258/SOTON/WP00839. Bbox kırpma ve H3 hücrelerine indirgeme yapıldı.
  - Mekânlar: Overture Maps Foundation, Places (overturemaps.org). Data from Meta, Microsoft, PinMeTo, Krick, RenderSEO, DAC, BrightQuery, Birdeye, Uberall, OpenTravel Alliance (CDLA Permissive 2.0); Foursquare (Copyright 2024 Foursquare Labs, Inc.; Apache 2.0; Overture şemasına dönüştürüldü); AllThePlaces (CC0 1.0). Ayrıntı: ATTRIBUTION.md ve NOTICE-Foursquare.txt.
  - Gece ışığı: VIIRS Annual VNL V2.2 (2025), NOAA/EOG, Earth Observation Group, Payne Institute for Public Policy, Colorado School of Mines (Elvidge ve ark., 2021, Remote Sensing 13(5), 922). Lisans koşulları künyede (data/KUNYE.md) "doğrulanmadı" olarak kayıtlıdır.
  - İlçe sınırları: HDX "Türkiye - Subnational Administrative Boundaries" (COD-AB; kaynak Harita Genel Komutanlığı, yayıncı OCHA), sürüm v01 (geçerlilik 2022-01-01). Lisans: künyede (data/KUNYE.md) belirsiz olarak kayıtlı (HDX sayfasında "Other"); kullanım ticari değil.
  - Raylı sistem yolcu verisi (yalnızca kalite etiketi için): Bu çalışmada İstanbul Büyükşehir Belediyesi (İBB) Açık Veri Portalı'ndan alınan 'Raylı Sistemler İstasyon Bazlı Yolcu ve Yolculuk Sayıları' (2025) ve 'Raylı Sistem İstasyon Noktaları Verisi' veri setleri, İBB Açık Veri Lisansı kapsamında kullanılmıştır.
  - Hücre sistemi: H3 (Uber Technologies, Apache 2.0).
  - Harita zemini: © OpenStreetMap contributors (yalnızca görüntü karosu; veri olarak kullanılmadı).
- Harita zemini: © OpenStreetMap contributors

## Terimler (ekranda "Terimler" bölümü)

- Aday hücre: yeni işletme için değerlendirilen, yaklaşık 0,1 km²'lik altıgen alan (H3 çözünürlük 9). Bölge, bu hücrelerden oluşan yaklaşık 0,7 km²'lik altıgen bir gruptur (çözünürlük 8); en az 4 aday hücresi olan bölge sıralanır.
- Düzey (düşük, orta, yüksek): bölgenin bir etkendeki değerinin, aday hücreler arasındaki sıraya göre üçte birlik dilimi.
- Temel çizgi: yalnızca nüfusa ya da yalnızca toplam mekân (POI: işyeri ve hizmet noktası) sayısına bakan basit bir sıralama; endeks bunlarla karşılaştırıldı.
- Spearman katsayısı: iki sıralamanın benzerliği; 1 aynı sıra, 0 ilişkisiz demektir.
- Huff yöntemi: nüfusun, uzaklığa ve mağaza çekiciliğine göre mağazalara nasıl dağılacağını gösteren hesap.
- Tohum: ağırlık denemelerinin her seferinde aynı biçimde yeniden üretilmesi için sabit tutulan rastgele sayı başlangıcı. Dosya özeti (SHA-256): bir dosyanın değişip değişmediğini denetlemeye yarayan kısa kimlik.
