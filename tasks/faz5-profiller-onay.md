# Faz 5 — Adım 5.1 onay işlemi (profiller)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Dayanak: `tasks/kararlar-faz5.md` karar 10-13 (kullanıcı onayı 2026-12-08). Önceki adım: `tasks/faz5-profiller.md`, `tasks/faz5-profiller-duzeltme1.md` (KABUL: `reports/degerlendirme-faz5-profiller-duzeltme1.md`).

## Yapılacaklar
1. **Kafe-restoran (karar 10):** `models/profiller/kafe_restoran.json` içinden `rakip_huff` bileşenini çıkar; ağırlığını (0,10) kümeleşme bileşenine ekle (0,15 → 0,25). Kümeleşme bileşeninin `agirlik_durumu` "varsayilan" kalır; `gerekce`ye "rakip_huff çıkarıldı, doygunluk etkisi eşik sonrası eksi kolda (karar 10)" ekle. `rakip_kumelesme` bölümünü bu yapıyla tutarlı hale getir (tür `kumelesme_esikli`). Çıkarılan bileşeni `dislanan_ozellikler`e "karar 10" nedeniyle yaz. Ağırlık toplamı 1 kalmalı (kodla göster).
2. **Onay alanları (karar 11):**
   - `market.json`: `"durum": "onayli"`, `"onay_tarihi": "2026-12-08"`, `"onaylayan": "kullanıcı"`, `"onay_notu": "Ağırlıklar Faz 2'de onaylanan models/agirliklar.json ile aynıdır (tasks/kararlar-faz5.md karar 11)."`
   - `kafe_restoran.json`, `ticari_ofis.json`, `yazilim_ofisi.json`: `"durum": "gecici_onay"`, `"onay_tarihi": "2026-12-08"`, `"onaylayan": "kullanıcı"`, `"onay_notu": "Varsayılan ağırlıklar geçici onaylıdır; Adım 5.3'te duyarlılık taramasıyla sınanır. Kümeleşme eşiği 5.3'te aday eşiklerle denenir; kullanıcı seçene kadar varsayilan (tasks/kararlar-faz5.md karar 11-12)."`
3. **Diğer her şey değişmez:** başka bileşen, işaret, ağırlık, kategori veya vekil etiketi değişmez (karar 13: vekil etiketleri olduğu gibi kalır).
4. **Rapor:** `reports/model-faz5-profiller.md` sonuna "Onay işlemi (2026-12-08)" bölümü ekle: yapılan değişiklikler, kafe profili önce/sonra bileşen tablosu, dört profilde ağırlık toplamı ve JSON şema kontrolünün komut parçası ve ham çıktısı, dört dosyanın `durum`/`onay_tarihi` değerleri. Bilinmeyenlerdeki kafe çakışması maddesini "karar 10 ile çözüldü" diye güncelle.

## Kısıtlar
- Yalnızca `models/profiller/*.json` (4 dosya) ve `reports/model-faz5-profiller.md` değişir.
- Hesap/skor yok. `data/firma/` açılmaz; `reports/uzman-anahtar.md`, `models/uzman-*.json` açılmaz. Siyasi veri yok, ciro yok.
- Python: `.venv/Scripts/python.exe -I`; betikler proje dışında geçici dizinde.

## Başarı ölçütü
- `kafe_restoran.json`'da `rakip_huff` yok, kümeleşme 0,25, toplam 1,0; aynı kategori artık iki ters işaretli bileşende geçmiyor.
- Dört dosyada onay alanları yukarıdaki değerlerle dolu; JSON geçerli.
- Market, ticari ofis ve yazılım ofisi profillerinde onay alanları dışında değişiklik yok (kodla, önceki değerlerle karşılaştırılarak gösterilmiş).
