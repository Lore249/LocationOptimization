# Düzeltme 1: faz1-araclar

Sorumlu: model-ajani. Kaynak: reports/degerlendirme-faz1-araclar.md (Karar: RED, tur 1/2).

## Zorunlu
1. Zincir eşleme tablosuna brand alanı normalizasyonu olarak ekle (bunlar brand alanındaki değerlerdir, tahmin değildir):
   - "bim turkiye" → BİM
   - "metro turkiye" ve "metro market" → Metro (Metro Türkiye'nin brand değerleri; kayıtların market sayılıp sayılmadığını yine kategori belirler, eşleme bunu değiştirmez)
   - Eşlemenin testini tests/test_poi_cek.py'ye ekle ("BİM Türkiye" brand'i → BİM).
   - Betiği yeniden çalıştır, market parquet'ini ve tüm sayımları güncelle. Değerlendiricinin beklentisi: BİM 1, zincir "bilinmiyor" 4.142 (Metro dahil). Farklıysa nedenini yaz.
2. reports/model-araclar.md içindeki üç yanlış BİM ifadesini düzelt ("brand alanında BİM yok", "73 kaydın hepsinde brand yok", "BİM için sıfır"). Doğru durum: adı BİM ile başlayan 73 market kaydından 1'inde brand dolu ("BİM Türkiye"); diğerlerinde brand boş ve bunlar tahmin yasağı gereği "bilinmiyor".
3. Raporda "kodla üretildi" denen ama komutu/çıktısı olmayan sayılar için komut + çıktı ekle: brand boş (3.912) / brand dolu ama tabloda yok (233) ayrışması, adı BİM ile başlayan 73 kayıt sayımı, zincir × format çapraz tablosu. (Sayılar düzeltme 1 sonrası değişecekse güncel olanları yaz.)
4. Bilinmeyenler bölümüne kırpma kenar kuralını yaz: kırpılmış raster bbox'a yalnızca kısmen giren son sütun/satırı dışarıda bırakır (değerlendirici: 340 hücre, ~10.811 kişi, %0,066).
5. Lisans bölümünü düzelt: ham places verisinde bulunan ama listede olmayan kaynakları (Uberall, PinMeTo, OpenTravel, DAC ve diğerleri) ekle; market alt kümesinde hangi lisansların bulunduğunu (kodla) yaz.

## Yapma (kullanıcı kararı bekleniyor)
- superstore → "süperstore" eşlemesini, market kategori listesini (warehouse_club_store vb.) DEĞİŞTİRME. Raporda "kullanıcı kararı bekleniyor" diye işaretle.
- Brand değeri zincir adı içeren ama tabloda olmayan kayıtları (A101İletisim, Migros Sanal Market, Migros Bayrampaşa Dağıtım Merkezi) eşleme tablosuna EKLEME; raporda sayılarıyla listele, karar kullanıcıda.
- _deneme.parquet'e dokunma (silme yok).
- data/firma/ dokunma; tools/h3_indirge.py ve tests/test_h3_indirge.py'ye dokunma.

## Başarı ölçütü
- `python -m pytest -q` geçer (çıktı rapora).
- Güncellenen sayımlar kodla üretilmiş; komut + çıktı raporda.
- Raporun başına "Düzeltme 1" bölümü: ne değişti, eski → yeni sayılar.
