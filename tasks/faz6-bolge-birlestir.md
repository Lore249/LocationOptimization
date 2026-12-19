# Faz 6.1 — Bölge birleştirici (İstanbul, dört iş türü)

Tarih: 2026-12-19. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: `tasks/faz6-gorevler.md` 6.0 ve 6.1; `tasks/kararlar-faz5.md` karar 3, 6, 17, 39, 44, 50, 51, 52, 53.
Kapı 5 geçti (karar 52): endeks açıklanabilir ön eleme ve sıralama aracıdır; doğrulanmış tahmin değildir.

**Bu dosyadaki kurallar sonuçlara bakılmadan yazıldı ve sonuçtan önce commit edilir.** Kural değişikliği yöneticiye bildirilir; sonuca bakarak kural değiştirilmez.

## Amaç
Çözünürlük 9 aday hücrelerinin endeksini çözünürlük 8 bölgelerine toplamak; her bölge için sıra ve %5-%95 sıra aralığını, en etkili üç etkeni, kapsama ve rakip bilgisini üretmek. Uygulama (6.2) yalnızca bu hazır katmanları okur, hesap yapmaz.

## Girdiler
- Şehir (parametre; CLAUDE.md kural 12), iş türü, isteğe bağlı ilçe listesi, rakip toleransı.
- Endeks dosyaları (yalnızca okunur):
  - Market: `features/endeks_market_tek_istanbul.parquet` (karar 50). Eski üç biçim dosyası (`features/endeks_istanbul_market_*.parquet`) **kullanılmaz**.
  - Kafe-restoran, ticari ofis, yazılım ofisi: `features/endeks_istanbul_<iş türü>.parquet`.
- Profil ve ağırlık örneklemesi: market `models/profiller_v2/market.json`; diğerleri `models/profiller/<iş türü>.json`. Ağırlık denemeleri endeksi üreten araçların aynı örnekleme kuralı ve seed'iyle yeniden üretilir.
- İlçe: `data/islenmis/hucre_ilce_istanbul.parquet`; kapsama: `data/islenmis/ilce_kapsam_istanbul.csv`.
- **Dokunulmaz dosyalar:** `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt (`models/ileriye_kayit_istanbul.json`, `models/ileriye_kayit_market_tek_istanbul.json`) ve endeks dosyaları. Fonksiyonları içe aktarılabilir, değiştirilmez.

## Kurallar (yönetici kararı, 2026-12-19; sonuçlardan önce)
1. **Bölge:** her aday hücre `h3.cell_to_parent(h, 8)` bölgesine atanır.
2. **Bölge skoru** = bölgedeki aday hücrelerin `endeks` değerlerinin aritmetik ortalaması.
3. **En az 4 aday hücresi** olmayan bölge sıralanmaz; katmanda "sıralanmadı (aday hücre < 4)" ve hücre sayısıyla kalır. Sıralanan ve sıralanmayan bölge sayıları raporlanır.
4. **Sıra:** büyük skor = 1. Eşit skorlarda sıra `h3` kimliğine göre sözlük sırasıyla belirlenir (belirlenimci).
5. **Sıra aralığı:** her ağırlık denemesinde hücre skorları yeniden hesaplanır, bölge skorları yeniden ortalanır ve **bölgeler yeniden sıralanır**; bölgenin %5 ve %95 sıra yüzdeliği alınır. Hücre aralıklarının ortalaması **alınmaz**. Deneme sayısı ve seed endeksi üreten araçla aynıdır. Denemeler yeniden üretilemiyorsa (nokta değerler endeks dosyasıyla eşleşmiyorsa) çalışma durur ve raporlanır.
6. **Süzgeçli sıra:** ilçe ya da rakip süzgeci seçilince sıra ve aralık **seçilen bölgeler içinde** hesaplanır (her denemede süzgeçli küme yeniden sıralanır). Kartta "N bölge içinde" yazılır; aynı kartta şehir genelindeki sıra da verilir.
7. **İlçe ataması:** bölge, aday hücrelerinin çoğunun bulunduğu ilçeye yazılır. Eşitlikte `adm2_pcode` sözlük sırası. Birden çok ilçede aday hücresi varsa `ilce_coklu = true` ve ilçe listesi tutulur. İlçe süzgecinde bölge, atandığı ilçeye göre seçilir.
8. **Kapsama:** bölgenin ilçesinin kapsama oranı (`ilce_kapsam_istanbul.csv`) katmana yazılır; kısmi kapsamlı ilçe işaretlenir; hiç kapsanmayan ilçe seçilemez (karar 6, 17).
9. **Rakip toleransı** (ağırlıkları değiştirmeyen süzgeç): bölgenin rakip değeri = aday hücrelerinin `ham_rakip` ortancası. Eşikler şehirdeki **sıralanan** bölgelerin rakip değeri dağılımından alınır: "yüksek" = süzgeç yok; "orta" = rakip değeri 90. yüzdeliğin üstündeki bölgeler elenir; "düşük" = 75. yüzdeliğin üstündekiler elenir. Elenen bölge sayısı her sorguda döner. Profilinde rakip bileşeni olmayan iş türünde (kafe-restoran, ticari ofis, yazılım ofisi; bunlarda kümeleşme pozitiftir) tolerans **uygulanmaz** ve bu açıkça döner.
10. **En etkili üç etken:** bölgedeki aday hücrelerin bileşen katkılarının (ağırlık × bileşen değeri; endeks dosyasındaki `katki_*` sütunları ya da profil ağırlıklarıyla aynı formül) ortalaması alınır; mutlak değerce en büyük üç bileşen, yönü ve sade Türkçe adıyla döner. Ad eşlemesi tek bir sözlükte tutulur.
11. **Rakip sayısı:** market için bölgedeki aday hücrelerin `ham_rakip` ortancası ve "veri kaynağında kayıtlı" ifadesi; 0 ise "rakip yok" yazılmaz. Market rakip notunun sayıları (BİM kayıt sayısı, zinciri bilinmeyen mağaza sayısı) şehrin verisinden hesaplanıp meta bilgisine yazılır (karar 50). Diğer iş türlerinde "uygulanmaz".
12. **Sorgu sonucu:** en iyi 3 bölge (süzgeçlerden sonra); her biri için sıra, aralık, skor, aday hücre sayısı, ilçe(ler), kapsama, rakip, üç etken.
13. Yasak ifadeler (karar 52) katman ve rapor metinlerinde kullanılmaz: "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli". Ciro, kira, bütçe yok.

## Çıktılar
- `tools/bolge_birlestir.py` (şehir ve iş türü parametreli; var olan çıktının üzerine yazmaz), `tests/test_bolge.py`.
- `data/uygulama/istanbul/bolge_<iş türü>.parquet` ve meta JSON (git dışı; `.gitignore`'da).
- `models/bolge_ozet_istanbul.json`: yalnızca özet (iş türü başına bölge sayıları, sıralanan/sıralanmayan, aralık genişliği dağılımı, süzgeç eşikleri, sağlama sonuçları). Hücre ya da bölge kimliği listesi içermez.
- `reports/model-faz6-bolge.md`: kurallar, sayılar, sağlama, örnek üç sorgu (yalnızca ilçe adı ve sayılarla), bilinmeyenler ve sınırlılık (karar 51 notu aynen).

## Başarı ölçütü
- Testler (uydurma veri): boş sonuç, tek hücreli bölge, 3 ve 4 hücre sınırı, ilçe süzgeci, rakip süzgeci ve "uygulanmaz" durumu, eşit skorlar, kısmi kapsam, çok ilçeli bölge, aynı girdi → aynı sonuç.
- Sağlama: ağırlık denemelerinin nokta (varsayılan ağırlık) hücre skoru endeks dosyasındaki `endeks` ile eşleşir; bölge skoru bağımsız bir `groupby` ile eşleşir.
- Değerlendirici İstanbul için 3 bölgenin skorunu ve sıra aralığını bağımsız hesaplar.
- `pytest -q` geçer; `tools/ad_taramasi.py` TEMİZ; iki kayıt doğrulaması TAMAM.
- Proje dışına dosya yazılmaz; geçici dosyalar `gecici/bolge/`. Commit yapılmaz.
