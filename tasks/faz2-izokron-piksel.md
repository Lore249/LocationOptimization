# Görev: faz2-izokron-piksel — yürüme nüfusunu 100 m nüfus piksellerinden hesaplama

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Kullanıcı kararı (2026-11-29): seçenek A. Kaynak: reports/degerlendirme-faz2-huff-izokron.md (KABUL; "kullanıcıya bakılacaklar" 1).

## Sorun
features/izokron_nufus.parquet hücre merkezlerinden hesaplandı. H3 res-9 komşu merkez mesafesi ≈ 361–372 m; 5 dk eşiği (307,7 m) bundan küçük → nufus_5dk = hücrenin kendi nüfusu; 10 dk (615,4 m) her zaman "hücre + 6 komşu" (ikinci halka en az 625,8 m). 5/10 dk karşılaştırması bu yüzden bilgi taşımıyor.

## Yöntem
- Kaynak: data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif (YALNIZCA OKU). Nodata hariç her pikselin merkezi (lat, lng) ve değeri (kişi).
- Hedef: data/islenmis/h3_istanbul.parquet'teki 40.132 hücrenin merkezi (lat, lng).
- Her hedef için 5 dk (307,7 m) ve 10 dk (615,4 m) kuş uçuşu yarıçap içindeki piksel değerlerinin toplamı — mevcut tools/izokron.py `yaricap_toplami` (testli) kullanılsın; gerekirse yalnızca test ekle.
- Eşikler değişmez (80 m/dk, dolaşım 1,3; kalibre edilmedi).

## Yapılacak
1. Gerekirse tools/izokron.py'ye raster pikselini nokta listesine çeviren saf bir yardımcı (`raster_noktalari(yol)` → lat, lng, deger; nodata hariç) + test (sentetik GeoTIFF; nodata hariç; toplam korunur).
2. features/izokron_nufus.parquet'i yeniden yaz: sütunlar h3, lat, lng, nufus_5dk, nufus_10dk (PİKSEL tabanlı, yeni temel), nufus_5dk_hucre, nufus_10dk_hucre (eski hücre merkezli değerler, izlenebilirlik için). 40.132 satır.
3. Sağlama (kodla, rapora komut + çıktı): negatif/NaN yok; nufus_10dk ≥ nufus_5dk her hücrede; r çok büyükken toplam = raster toplamı (16.423.820,92 float64); 5 dk dairesine düşen piksel sayısı dağılımı (beklenen ≈ 46); bbox kenarındaki hücrelerde dairenin bbox dışına taşan kısmı için nüfus eksik kalır — etkilenen hücre sayısını (daire bbox'tan taşan) say ve raporla.
4. Karşılaştırma (tools/siralama.py): piksel 5 dk vs 10 dk (Spearman, ilk-20 örtüşmesi, oran dağılımı); piksel vs eski hücre merkezli 10 dk (Spearman, ilk-20).
5. features/huff.parquet DEĞİŞMEZ (Huff talebi hücre nüfusuyla kalır; bunu raporda belirt).

## Rapor (reports/hesaplama-huff.md güncellemesi)
- Başa "Değişiklik: piksel tabanlı izokron" bölümü (yöntem, sonuçlar, sınır).
- Değerlendirici notları: satır ~9 ve ~75'teki "onay bekliyor" ifadelerini "kullanıcı onayladı (2026-11-29; tasks/faz2-kararlar.md)" yap; "ikinci halka yaklaşık 627 m ve üstü" → "en az 625,8 m"; çekimin hücreler arasında toplanmaması gerektiği notu.
- Zorunlu uyarılar korunur: "alfa kalibre edilmedi"; izokron yöntemi sınırı (kuş uçuşu; Boğaz, köprü, otoyol, demiryolu, eğim yok; hız/katsayı kalibre edilmedi); gerçek pytest çıktısı.

## Sınırlar
- data/ham, data/islenmis, data/firma DEĞİŞTİRME. Yeni paket kurma. Ciro yok. Skor üretme.
