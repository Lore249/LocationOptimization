# Faz 5 — Adım 5.3d düzeltme 1: göreli fark hücre tablolarının kaldırılması (İstanbul)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: kullanıcı kararı 2026-12-10 (seçenek a); `reports/degerlendirme-faz5-endeks-ozgu-fark.md` (Bölüm c-d: tek POI sıçraması, yüzdelik ölçeği); önceki görev `tasks/faz5-endeks-ozgu-fark.md` (KABUL).

## Amaç
`reports/endeks-ozgu-fark-istanbul.md` içindeki **göreli fark hücre tablolarını** (Bölüm 3.2, 4.2, 5.2: "Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20") kaldırmak; **özet ölçüleri** (Bölüm 2 özet tablosundaki fark sütunları, profiller arası örtüşme satırı, sınırlılık maddesi) ve **özgü alt skor listelerini** (3.1, 4.1, 5.1) olduğu gibi bırakmak; özet ölçülere tek POI sıçramasını anlatan cümleyi eklemek.

## Yapılacaklar
1. **Üretici kodu değiştir** (`tools/endeks_ozgu.py` rapor bölümü; elle rapor düzenleme yok): göreli fark hücre tablosu (`### {n}.2 Göreli fark ...`) ve ona bağlı ilçe sayım özeti artık rapora yazılmasın. Özgü alt skor bölümleri, Bölüm 1 ve Bölüm 2 özet tabloları, sıra aralığı yöntemi paragrafı ve Sınırlılık bölümü kalsın. Sıra aralığı yöntemi paragrafındaki göreli fark cümlesi, fark özet ölçülerinde (örtüşme, sıra ortancası) hâlâ kullanılıyorsa kalsın; kullanılmıyorsa sadeleştir.
2. **Özet ölçülere kullanıcının cümlesini ekle** (Bölüm 2, özet tablolarının altına, ayrı paragraf). Kullanıcı metni:
   > "tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler (örnek: 20'den 52'ye), bu yüzden tablo yer önerisi değildir."
   Cümleyi anlamlı bir Türkçe cümle içine yerleştir (ör. "Göreli fark ilk 20 listeleri ağırlıkla … tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücrelerdir (örnek: 20'den 52'ye); bu yüzden hücre tablosu verilmedi ve fark listesi yer önerisi değildir."). **Örnekteki sayılar kodla üretilsin:** yazılım ofisi profilinde, ham skor dağılımının 20. yüzdeliğindeki bir aday hücrede `sektor_kumesi` sayımı 0'dan 1'e çıktığında endeksin önceki ve sonraki değeri (tam sayıya yuvarlanmış). Ayrıca aynı hesapla 90. yüzdelikteki hücre için önce/sonra değerini (değerlendirici ölçümü yaklaşık 90 → 97) parantez içinde ver. Kod 20 → 52'den farklı bir değer verirse kod değerini yaz ve raporunda farkı açıkça belirt; kullanıcının sayısını elle yazma. Bu hesabı fonksiyon olarak ekle ve testle.
3. Raporu yeniden üret. `models/endeks_ozgu_fark_istanbul.json` içindeki veri kalabilir (rapor değildir); değişirse yalnızca örnek sayılarının eklenmesi kabul.
4. `reports/model-faz5-endeks.md` içindeki 5.3d bölümünde göreli fark hücre tablosuna atıf varsa "özet ölçüler; hücre tablosu kullanıcı kararıyla (2026-12-10) kaldırıldı" biçiminde güncelle. Bu bölüme de aynı örnek cümleyi (kod sayılarıyla) ekle.
5. Endeks dosyaları (`features/endeks_istanbul_*.parquet`), profiller, ağırlıklar ve `reports/endeks-ilk20-ilceler-istanbul.md` DEĞİŞMEZ; SHA-256 ile önce/sonra göster.

## Kısıtlar
- Endeks değerleri, sıralar, ağırlıklar, profiller değişmez. Market çıktıları değişmez.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (328 + yeni).
- Ciro yok; siyasi veri yok; "başarılı" yok; raporlarda mutlak yerel yol yok; karar 29 sınırlılık cümlesi raporda birebir kalır.
- Git Bash'te Windows yolunu `C:\...` biçiminde yazma (ajan tanımındaki "Yollar" kuralı). `data/firma/` ve uzman anahtarları açılmaz. Git commit yok. Paket kurma yok.

## Çıktılar
- `tools/endeks_ozgu.py` (+ test), yeniden üretilmiş `reports/endeks-ozgu-fark-istanbul.md`, güncellenmiş `reports/model-faz5-endeks.md` (5.3d bölümü).
- Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme1.md` (Durum, Ne yapıldı, örnek sayılarının kodla üretimi, SHA-256 önce/sonra, test sayısı, Bilinmeyenler).

## Başarı ölçütü
- Raporda "Göreli fark (endeks − diğer ikisinin ortalaması), ilk 20" başlıklı hücre tablosu yok (grep ile gösterilmiş); özgü alt skor listeleri ve özet ölçüler var.
- Örnek cümle Bölüm 2'de, sayıları kodla üretilmiş ve testli.
- Endeks, profil ve ilk 20 ilçe raporu birebir aynı.
