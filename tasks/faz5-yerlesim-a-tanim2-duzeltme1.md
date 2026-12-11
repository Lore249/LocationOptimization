# Faz 5 Adım 5.4a — Kesinleştirme + tanım 2, düzeltme 1

Kaynak: reports/degerlendirme-faz5-yerlesim-pozitif.md, Tur 3 (RED). Ajan: model-ajani. Kapsam yalnızca aşağıdaki üç madde.

1. `tools/yerlesim_pozitif_rapor.py::kontrol_tablosu_tanim2`: etiketi ne olursa olsun ajan notu dolu her satır tabloda gösterilir (şüpheli + uygun değil + seed 20261213 ile 10 uygun + notlu diğer uygun satırlar). Tablo başındaki satır sayısı açıklaması buna göre güncellenir. Test: seçilen 10 uygunun dışında kalan notlu bir uygun satır tabloda görünür. `reports/yerlesim-pozitif-kontrol-tanim2-istanbul.md` yeniden üretilir.
2. Model raporu Bölüm 7'deki ajan notu cümlesi ve 11.3'teki "Ajan notu yazılan satır" sütunu tablodaki görünürlükle tutarlı olur; rapor koddan yeniden üretilir, disk = kod çıktısı.
3. Sonuç özetinde kafe-restoran "ertele önerilenler için kullanıcıya sorulur" listesinden ayrılır; "ertelendi (karar 35, kullanıcı kararı 2026-12-11) — yalnızca endeks, yerleşim modeli yok" olarak ayrı yazılır.

Değişmez: etiketler, eşik, seed'ler, kural tablosu, kontrol kararı katmanı; tanım 1 kontrol tablosu ve yedeği (SHA-256 bac9fd3c…1635) yeniden üretilmez; korunan dosyalar; reports/degerlendirme-faz5-yerlesim-pozitif.md'ye dokunulmaz. Testler uydurma ad kullanır. Bitince pytest ve `.venv/Scripts/python.exe -I tools/ad_taramasi.py` (TEMİZ olmalı). Ajan commit yapmaz.
