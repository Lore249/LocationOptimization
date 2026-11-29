# Görev: faz2-huff-izokron — yürüme izokronu nüfusu ve aynı format Huff beklenen payı

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Kaynak: kullanıcı talebi (2026-11-29). Bu görev tasks/faz2-kararlar.md'deki K3 (yürüme) ve K6 (alfa) önerilerinin yerini alır; tasks/faz2-hesap-araclari.md ve tasks/faz2-ozellikler.md'nin Huff/yürüme kısımları bu görevle karşılanır.

## Girdi
- data/islenmis/h3_istanbul.parquet (Kapı 1 onaylı; 40.132 hücre; h3, nufus, lat, lng, ...)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (9.615 nokta; format ∈ {indirim, süpermarket, mahalle market}; nokta_turu ∈ {magaza, toptan})
- tools/huff.py `huff_olasiliklari(cekicilik, mesafe, alfa)` (testli; DEĞİŞTİRME)

## Parametreler
- Yürüme: 5 ve 10 dakika. Yöntem: KUŞ UÇUŞU (düz) mesafe; yürüme hızı 80 m/dk; dolaşım katsayısı 1,3 → eşik = dakika × 80 / 1,3 m (5 dk ≈ 307,7 m; 10 dk ≈ 615,4 m). Eşikleri KODLA hesapla ve rapora yaz. Yol ağı kullanılmaz (projede ağ verisi yok; OSM ODbL lisansı ve ek veri gerektirir) — sınırı raporda açıkça yaz: köprü, otoyol, Boğaz, demiryolu, eğim gibi engeller hesaba katılmaz; hız ve katsayı kalibre edilmedi.
- Huff alfa: temel 1,8; duyarlılık 1,5 / 1,8 / 2,0. "alfa kalibre edilmedi" uyarısı zorunlu.
- Format: ÜÇ FORMAT AYRI AYRI (yönetici yorumu: kullanıcı talebindeki "<indirim / süpermarket / mahalle market>" yer tutucusu üç formatın her biri olarak okundu). Her format F için: hücre merkezine F formatında yeni bir mağaza konduğunda, yalnızca F formatındaki mevcut marketlerle rekabet.
- Varsayılanlar (kullanıcı tarafından henüz onaylanmadı; raporda "varsayılan, onay bekliyor" diye işaretle): Huff etki mesafesi d_max = 1.500 m (talep hücresi ↔ mağaza); en küçük mesafe d_min = 50 m (alttan kırpma); tüm mağazaların ve yeni mağazanın çekiciliği 1,0; toptan noktalar (nokta_turu = toptan, 55) rakip SAYILMAZ.
- Talep hücreleri: nufus > 0 olan hücreler. Aday (yeni mağaza konumu): tablodaki TÜM hücreler.
- Mesafe: hücre merkezleri (lat, lng) ve market noktaları arası haversine, metre.

## Yapılacak (önce test, sonra kod; `python -m pytest -q` geçmeli)
1. tools/mesafe.py — `haversine_m(...)` (vektörel, metre) + tests/test_mesafe.py (bilinen mesafe, simetri, sıfır, dizi).
2. tools/izokron.py — `yurume_esigi_m(dakika, hiz_m_dk=80, dolasim=1.3)` ve `yaricap_toplami(hedef_lat, hedef_lng, kaynak_lat, kaynak_lng, deger, r_m)` (BallTree haversine — sklearn .venv'de varsa; yoksa saf numpy parça parça; yeni paket KURMA) + tests/test_izokron.py (eşik formülü; elle hesaplanabilen örnek; sınır içi/dışı; r çok büyükken toplam korunur; monotonluk).
3. tools/huff_aday.py — `aday_huff(...)`: her aday hücre için, d_max içindeki talep hücrelerinde {d_max içindeki F formatlı mevcut mağazalar + aday mağaza} üzerinde `huff_olasiliklari` ile olasılık; çıktı: `beklenen_cekim` = Σ nüfus × P(aday) (NÜFUS BİRİMİ) ve `beklenen_pay` = beklenen_cekim / Σ nüfus (d_max içindeki talep). Her talep hücresinde olasılık satır toplamının 1 olduğunu doğrulayan kontrol döndür (en büyük |toplam − 1|). + tests/test_huff_aday.py (rakipsiz → pay 1; eşit mesafede bir eşit rakip → 0,5; uzak rakip etkisi azalır; d_min kırpması; satır toplamı 1).
4. Gerçek veri:
   - features/izokron_nufus.parquet: h3, lat, lng, nufus_5dk, nufus_10dk (tüm hücreler). Sağlama: nufus_10dk ≥ nufus_5dk ≥ ... (monotonluk), negatif yok, hücre sayısı 40.132.
   - features/huff.parquet: h3, lat, lng ve her format × alfa için beklenen_cekim ve beklenen_pay sütunları (ör. `pay_indirim_a18`, `cekim_indirim_a18`, ... 3 format × 3 alfa), ayrıca her format için d_max içindeki rakip sayısı. Hücre sayısı 40.132.
   - Satır toplamı doğrulaması: tüm format × alfa çalıştırmalarında en büyük |olasılık satır toplamı − 1| değerini rapora yaz.
5. Duyarlılık tablosu (rapor): her format için alfa 1,5 / 1,8 / 2,0 arasında beklenen_pay dağılımı (min/ortalama/maks) ve hücre sıralamaları arası Spearman ile ilk-20 örtüşmesi (alfa 1,8 temel). Spearman ve ilk-k için testli fonksiyon yoksa tools/siralama.py + test yaz. Ayrıca 5 dk vs 10 dk nüfus karşılaştırması (dağılım, Spearman, ilk-20 örtüşmesi).

## Çıktı
- tools/mesafe.py, tools/izokron.py, tools/huff_aday.py, (gerekirse) tools/siralama.py ve testleri
- features/izokron_nufus.parquet, features/huff.parquet
- reports/hesaplama-huff.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler). ZORUNLU: "alfa kalibre edilmedi" uyarısı; izokron yöntemi sınırı uyarısı (kuş uçuşu, engeller yok, hız/katsayı kalibre edilmedi); varsayılanların "onay bekliyor" listesi; gerçek pytest çıktısı.

## Sınırlar
- Ciro/satış yok: beklenen_cekim nüfus birimidir, beklenen_pay orandır.
- Skor/sıralama önerisi üretme (model-ajani'nin işi); yalnızca duyarlılık için Spearman/ilk-k.
- data/ham/, data/islenmis/ dosyalarını DEĞİŞTİRME. data/firma/ dokunma. Siyasi değişken yok. Yeni paket kurma.
