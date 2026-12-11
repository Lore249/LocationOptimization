# Faz 5 Adım 5.4a — Kesinleştirme: kontrol kararları, kesin sayılar, ad temizliği

Durum: ONAYLI (kullanıcı, 2026-12-11). Ajan: model-ajani. Denetim: degerlendirici.
Kapsam yalnızca 5.4a'dır. Model kurulmaz, 5.4b'ye geçilmez, data/firma/ açılmaz, siyasi veri yok, ciro/kira/bütçe yok.
Bu görev `tasks/faz5-yerlesim-a-tanim2.md` ile birlikte aynı ajan turunda yapılır.

## Kontrol tablosu kararları (kullanıcı, 2026-12-11)
Kararlar Claude (yönetici) önerisiyle, kullanıcı onaylıdır. Raporda tam olarak **"Claude önerisiyle, kullanıcı onaylı"** diye yazılır; bağımsız insan doğrulaması diye sunulmaz.
- **Market:** M4 kuralının satırları (no 10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46) → **uygun**. Diğer satırlarda ajan etiketi geçerli.
- **Kafe-restoran:** satır 9 → **uygun**. Diğer satırlarda ajan etiketi geçerli.
- **Ticari ofis, yazılım ofisi:** tanım 1 satır etiketlerinde değişiklik yok. Bu iki iş türünün tanımı daraltıldı; kalite kararı tanım 2'nin yeni 50 örneğiyle verilir (`tasks/faz5-yerlesim-a-tanim2.md`).
- Kural tablosu (`models/yerlesim_pozitif_kural_istanbul.json`) değişmez; kararlar ayrı bir "kontrol kararı" katmanı olarak uygulanır.

## Girdiler
- `models/yerlesim_pozitif_ornek_istanbul.csv`, `models/yerlesim_pozitif_etiket_istanbul.csv` (git dışı), `models/yerlesim_pozitif_kural_istanbul.json`.
- Kontrol tablosu ve yedeği yalnızca okunur: `reports/yerlesim-pozitif-kontrol-istanbul.md`, `reports/yerlesim-pozitif-kontrol-istanbul-yedek-20261211.md` (SHA-256 `bac9fd3c…1635`, ikisi aynı). Yeniden üretilmez, üzerine yazılmaz.

## Yapılacaklar
1. **Kontrol kararı katmanı:** etiket CSV'sine `kontrol_karari` ve `son_etiket` sütunları (son_etiket = kontrol kararı varsa o, yoksa ajan etiketi). Kararlar kodda bir sabit/veri dosyası olarak tutulur (kural → satır listesi + tek satır kararları); öncelik: satır kararı > kural kararı > ajan etiketi. Test eklenir.
2. **Kesin sayılar (market, kafe-restoran):** son_etiket sayıları, ajan etiketinden değişen satır sayısı ve eşiğe göre kalite sonucu (≥40 → devam; <40 → "eşik altı, kural gereği ertele önerisi; kesin karar kullanıcıda"). Ajan kendi başına karar vermez.
3. **Ad temizliği (CLAUDE.md kural 14):**
   - Model raporunun Ek A'sı git dışı `reports/yerlesim-pozitif-ornek-istanbul.md` dosyasına taşınır (kod üretir); model raporunda yalnızca sayılar ve satır numaraları kalır. Tanım 2 örnekleri için de aynı: adlar yalnızca git dışı dosyalarda.
   - `tests/test_yerlesim_pozitif.py` içindeki gerçek adlar aynı kalıbı taşıyan uydurma adlarla değiştirilir (ör. "Örnek Kuruyemiş"); testlerin sınadığı kural aynı kalır. Zincir marka adları (tools/poi_cek.py::ZINCIR_ADLARI) kalabilir.
   - Değerlendirme raporuna ajan dokunmaz (degerlendirici kendi raporundaki adları satır numarasıyla değiştirir).
4. **Sınırlılık cümleleri (model raporu, Bilinmeyenler ve riskler):**
   - "Bu rapordaki satır numaraları git dışı dosyalara (kontrol tablosu ve 50 örnek listesi) atıf yapar; işletme adları depoda olmadığı için rapor tek başına yeniden doğrulanamaz."
   - "Depoya ad girmediğini denetleyen tools/ad_taramasi.py 4 karakterden kısa adları taramaz, yalnızca birebir yazımı yakalar ve ikili dosyaları taramaz."
   - "Kontrol kararları Claude önerisiyle, kullanıcı onaylıdır; bağımsız insan doğrulaması değildir."
5. **Ad taraması:** `.venv/Scripts/python.exe -I tools/ad_taramasi.py` çalıştırılır; commit'e girecek dosyalarda (kod, testler, model raporu, `models/yerlesim_pozitif_{istanbul,ham_istanbul,kural_istanbul}.json`, görev dosyaları) bulgu olmamalı. Değerlendirme raporundaki bulgular degerlendirici turunda temizlenir. Çıktı (adlar olmadan, yalnızca dosya başına sayı) rapora yazılır.

## Başarı ölçütü
- Tüm testler geçer; diskteki model raporu kod çıktısıyla birebir aynıdır.
- Kontrol tablosu ve yedeğinin SHA-256'sı değişmemiştir; korunan dosyalar (6 endeks parquet, 4 profil, agirliklar.json, endeks-ilk20-ilceler-istanbul.md) değişmemiştir.
- Ad taraması: commit'e girecek ajan dosyalarında bulgu yok.
