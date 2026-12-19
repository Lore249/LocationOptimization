# Faz 6.2c — Yaş katmanı ölçümü (20-34), İstanbul

Tarih: 2026-12-19. Sorumlu: veri-ajani (indirme, H3 indirgeme, KUNYE), hesaplama-ajani gerekmez (ölçüm basit oran ve yüzdelik; `tools/` içindeki fonksiyonlar ve testlerle). Dayanak: karar 45, karar 53 (`tasks/kararlar-faz5.md`), `tasks/faz6-gorevler.md` 6.2c.

**Bu dosya veriye bakılmadan, yaş verisi indirilmeden önce commit edilir.** Ölçüt ve hesap kuralları sonradan değiştirilmez; değişiklik kullanıcı kararı ister.

## Amaç
Aday hücrelerde 20-34 yaş payının ilçe içinde değişip değişmediğini ölçmek. Değişmiyorsa uygulamaya yaş katmanı ve hedef kitle filtresi eklenmez (karar 45).

## Karar ölçütü (kullanıcı onayı, karar 53; değişmez)
- Her ilçe için, o ilçedeki **aday hücrelerin** 20-34 payının 10. ve 90. yüzdeliği hesaplanır; genişlik = p90 − p10 (yüzde puanı).
- Genişliği **2 yüzde puandan dar** (p90 − p10 < 2,0 puan) olan ilçeler "dar" sayılır.
- Sayılan ilçelerin **en az yarısı** "dar" ise sonuç **"değişmiyor"**: katman ve filtre eklenmez. Değilse **"değişiyor"**: sonuç kullanıcıya gösterilir; katman ancak kullanıcı kararıyla eklenir.
- **2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur.** Raporda bu cümle aynen yer alır.

## Hesap kuralları (yönetici kararı, veriden önce)
- **Aday hücreler:** Faz 5 aday kümesi (`aday_f5`, İstanbul'da 18.071 hücre), market endeksinin kullandığı küme (`features/endeks_market_tek_istanbul.parquet` içindeki hücreler). Aday dışı hücre ölçüme girmez.
- **Pay:** hücre payı = hücredeki 20-34 nüfusu / hücredeki toplam nüfus. 20-34 nüfusu = WorldPop R2025A yaş-cinsiyet rasterlarında 20-24, 25-29, 30-34 gruplarının kadın + erkek toplamı. Pay ve toplam aynı ürün sürümünden alınır (aşağıdaki kaynak kontrolü).
- **Toplam nüfusu 0 olan hücre** pay tanımsız olduğu için dışarıda kalır; sayısı raporlanır.
- **Sayılan ilçe:** en az 10 aday hücresi olan ilçe. Daha az aday hücresi olan ilçeler sayıma girmez, ayrı listelenir (sayıları ve hücre adetleri).
- **H3 indirgeme:** 100 m pikseller H3 çözünürlük 9 hücresine mevcut `tools/h3_indirge.py` yöntemiyle (aynı piksel-hücre atama kuralı) toplanır. Ayrı bir yöntem yazılırsa toplam nüfus mevcut `nufus` sütunuyla karşılaştırılır.
- **Duyarlılık (bilgi, karar değil):** toplam nüfusu 50'den az olan aday hücreler çıkarılınca sonuç değişiyor mu; yalnızca raporlanır, kararı değiştirmez.
- Şehir parametresi alınır (CLAUDE.md kural 12); Sakarya ölçümü 6.3'ten sonra aynı araçla yapılır.

## Kaynak ve lisans
- WorldPop R2025A, yaş-cinsiyet yapısı, 100 m, 2025, Türkiye; lisans CC BY 4.0 (atıf zorunlu). `data/KUNYE.md`'ye satır eklenir: kaynak, ürün adı, sürüm, DOI ya da URL, indirme tarihi, dosya adları, boyutlar, SHA-256, kırpma kutusu, lisans ve atıf metni.
- **İndirmeden önce** doğrula ve raporla: dosya adları, her dosyanın boyutu, toplam boyut, ürünün constrained/unconstrained türü ve mevcut nüfus rasterıyla (R2025A v1 constrained, `data/KUNYE.md` satır 5) aynı tür olup olmadığı; yaş oranlarının hangi idari düzeyden geldiği (belgede yazıyorsa).
- Toplam indirme 3 GB'ı aşarsa ya da ürün türü mevcut nüfus rasterıyla uyuşmuyorsa **indirme yapma**, durumu raporla ve dur.
- `data.worldpop.org` bağlantıyı zaman zaman kesiyor: yeniden deneyen indirme kullan; olmazsa raporla.
- Ham dosyalar `data/ham/worldpop_yas/` altına (git dışı). Ücretli kaynak yok.

## Çıktılar
- `tools/yas_katmani.py` (şehir parametreli; ölçüm ve rapor), `tests/test_yas_katmani.py` (uydurma veri: yüzdelik, 0 nüfus, 10 hücre sınırı, "en az yarısı" eşitlik durumu, 2,0 puan sınırı).
- `data/islenmis/yas_2034_istanbul.parquet` (hücre başına 20-34 nüfusu, toplam, pay; git dışı).
- `models/yas_katmani_istanbul.json` (yalnızca özet: ilçe başına p10, p90, genişlik, hücre sayısı; dar ilçe sayısı; karar). Hücre kimliği içermez.
- `reports/veri-faz6-yas-katmani.md`: kaynak kontrolü, ölçüt (2 puan cümlesi aynen), ilçe tablosu, sonuç ("değişmiyor"/"değişiyor"), duyarlılık, bilinmeyenler. Kartta kullanılacak ifade: "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez." Uygulamada "20-34" yazılır, "18-35" yazılmaz.

## Başarı ölçütü
- Aday hücre sayısı 18.071 ile tutarlı (dışarıda kalanlar gerekçeli).
- Hücre toplam nüfusunun aday hücrelerdeki toplamı mevcut `nufus` sütunuyla karşılaştırılmış; fark %2'yi aşarsa nedeni yazılmış.
- Bir ilçenin p10/p90 değeri bağımsız olarak (değerlendirici) yeniden hesaplanıp eşleşiyor.
- `pytest -q` geçiyor; `tools/ad_taramasi.py` TEMİZ; iki kayıt doğrulaması (`tools/ileriye_kayit.py --sehir istanbul --dogrula`, `tools/market_tek.py --sehir istanbul --dogrula`) TAMAM.
- Proje dışına dosya yazılmaz; geçici dosyalar `gecici/yas_katmani/`. Siyasi veri yok; `data/firma/` açılmaz. Commit yapılmaz.
