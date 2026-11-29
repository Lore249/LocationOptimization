# Değişiklik 1: faz1-araclar — kullanıcı kararları (2026-11-28)

Sorumlu: model-ajani. Denetim: degerlendirici.
Bu bir RED düzeltmesi değil; kullanıcının yazılı kararlarıyla kapsam değişikliği.

## Kullanıcı kararları
1. **İsimden zincir kuralı (açık kural, ayrı gösterilir):** brand alanı BOŞ olan market kayıtlarında, işletme adı (names.primary) açıkça tanımlı bir kurala uyarsa zincir atanır.
   - Kural: adı normalize et (büyük/küçük harf, Türkçe karakter → ASCII, noktalama → boşluk, fazla boşluk tek). Normalize ad, eşleme tablosundaki bir zincir takma adıyla BAŞLIYORSA ve takma addan sonra ad bitiyor ya da boşluk geliyorsa (tam kelime sınırı) eşleşir. Örn. "BİM", "BİM Kadıköy" → BİM; "Bimar Ltd" → eşleşmez; "A101 Market" → A101; "Şok Market" → ŞOK.
   - Kural tablodaki TÜM zincirlere uygulanır (yalnızca BİM'e değil). Gerekçe: yalnızca BİM'e uygulanırsa zincirler arasında taraflı bir kayıt farkı oluşur.
   - brand alanı DOLU ise isim kuralı uygulanmaz (brand önceliklidir); brand dolu ama tabloda olmayan kayıtlar "bilinmiyor" kalır (örn. A101İletisim, Migros Sanal Market, Migros Bayrampaşa Dağıtım Merkezi).
   - Yeni sütun `zincir_kaynak`: "brand" | "isim_kurali" | "bilinmiyor". `zincir` sütunu iki kaynağın birleşimidir.
   - İsim kuralının takma ad listesini betikte sabit bir tablo olarak tut ve raporda tam yaz.
2. **Format:** değişmiyor (seçenek a) — yalnızca kategori alanından (taxonomy.primary). Zincirden format çıkarılmaz.
3. **superstore → "süpermarket"** (eski: "süperstore").
4. **Market kategori listesi değişmiyor:** grocery_store, convenience_store, discount_store, superstore (supermarket şemada tutulur). warehouse_club_store, department_store, butcher_shop, health_food_store, farmers_market, produce_store, organic_grocery_store, wholesale_grocer, market dışarıda.
5. data/ham/overture/_deneme.parquet kullanıcı onayıyla yönetici tarafından silindi; rapordaki ilgili notu güncelle.

## Testler (tests/test_poi_cek.py)
- İsim kuralı: "BİM" → BİM (isim_kurali); "BİM Kadıköy" → BİM; "Bimar Ltd" → bilinmiyor; brand dolu + isim "BİM" → brand kazanır; brand dolu ama tabloda yok + isim "A101 ..." → bilinmiyor; "Şok Market" → ŞOK.
- `zincir_kaynak` değerleri doğru.
- superstore → "süpermarket".
- `python -m pytest -q` tamamen geçer.

## Çalıştırma ve çıktı
- poi_cek.py'yi yeniden çalıştır; market parquet'ini güncelle (dosya yolu aynı). Ham places dosyasını yeniden indirmek gerekmiyorsa indirme; mevcut dosyadan üret.
- reports/model-araclar.md başına "Değişiklik 1" bölümü: kurallar, eski → yeni sayılar. Kodla üretilmiş (komut + çıktı):
  - zincir_kaynak dağılımı (brand / isim_kurali / bilinmiyor)
  - zincir sayım tablosu, ayrıca zincir × zincir_kaynak çapraz tablosu (her zincirin kaç kaydı brand'den, kaç kaydı isim kuralından)
  - zincir "bilinmiyor" oranı (eski 4.142 / 9.646)
  - format sayım tablosu (süpermarket = eski süperstore 267)
  - isim kuralının eşleştiği kayıtlardan zincir başına 5'er rastgele örnek ad (seed sabit) — elle kontrol için
- Bilinmeyenler: isim kuralının yanlış pozitif riski (aynı adla başlayan bağımsız işletme), BİM'in brand alanında yalnızca 1 kayıtla temsil edilmesi.

## Rapor tutarlılığı (değerlendirici tur 2 notları)
- reports/model-araclar.md "Çıktı" bölümünü güncelle: test sayıları, market parquet bayt boyutu (yeniden üretim sonrası güncel değer).
- pytest çıktısını rapora ELLE DÜZENLEMEDEN, komutun gerçek çıktısını kopyalayarak koy.

## Sınırlar
- data/firma/ dokunma; tools/h3_indirge.py ve tests/test_h3_indirge.py'ye dokunma.
- Silme yok, paket kurma yok.
