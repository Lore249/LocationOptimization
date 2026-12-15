# Faz 5 Adım 5.4b — ek inceleme: gece ışığı katsayısının işareti (market, İstanbul)

Durum: ONAYLI (kullanıcı, 2026-12-15, karar 39). İkinci kaynak otomatik kısmından sonra yapılır. Ajan: model-ajani. Denetim: degerlendirici.

## Soru
Market modelinde `isik` katsayısı 5/5 katta negatif, profil işareti "+". İşaret tek başına da mı negatif, yoksa yalnızca nüfus (ve POI) hesaba katılınca mı?

**Bu inceleme sonuçtan sonra yapılan, keşifsel bir incelemedir** ve raporda böyle etiketlenir. Ana model, eşik kararları, endeks, ağırlıklar ve profil işaretleri değişmez.

## Yapılacaklar (analizler çalıştırılmadan önce burada sabittir)
Lojistik regresyon, 5.4b'deki dönüşüm (log1p + standartlaştırma), C = 1, 5.4b'nin dış katları (her kat için eğitim verisinde katsayı) ve blok bootstrap %95 aralığı (tüm aday hücreler):
1. Tek değişkenli: yalnızca `isik`.
2. Nüfus kontrollü: `isik` + `nufus`.
3. POI kontrollü: `isik` + düzeltilmiş `poi`.
4. Tam: `isik` + `nufus` + `poi`.
5. 1 ve 2, `isik` log dönüşümsüz (yalnızca standartlaştırılmış).
6. Nüfusa göre 10 eşit büyüklükte grupta: grup içi pozitif oranı ve `isik`'in grup içi AUC'si (0,5'in altı = ters yön); grup başına hücre ve pozitif sayısı.
7. `isik`, `nufus`, `poi` arası Spearman.

## Yorum kuralı
- Bulgular tanımlayıcı yazılır (ör. "işaret nüfus eklenince değişiyor"). Bu bir neden açıklaması değildir.
- Veriyle gösterilemeyen neden için "Neden: bilinmiyor" yazılır. Hipotez yazılırsa satır "**Hipotez (sınanmadı):**" ile başlar. Nedensel dil yok.

## Rapor güncellemesi
- `reports/model-faz5-yerlesim.md` dosyasına yeni bölüm (koddan) ve özete en çok iki cümle; 5.6'daki ihlal notu bu bölüme atıf yapar.
- Bekleyen iki yazım düzeltmesi: "656'i" → "656'sı"; commit kimliği satırının sonuna nokta.
- Karar 39 notu: model yalnızca raporda kalır, uygulamadaki market sıralaması endeksten gelir.

## Başarı ölçütü
- 5.4b parquet SHA-256 aynı; JSON'daki mevcut ölçüt ve eşik değerleri aynı (önceki JSON git'ten alınıp alan alan karşılaştırılır).
- Disk raporu = kod çıktısı; pytest geçer; ad taraması TEMİZ; korunan dosyalar değişmez. Ajan commit yapmaz.
