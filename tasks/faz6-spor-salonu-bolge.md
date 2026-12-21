# Faz 6.2b (3. adım) — Spor salonu kalite sonucu ve bölge katmanı, İstanbul

Tarih: 2026-12-21. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: karar 53, 54, 55 (`tasks/kararlar-faz5.md`); kalite kuralı `tasks/faz6-spor-salonu-kalite-kurali.md`; bölge kuralları `tasks/faz6-bolge-birlestir.md`.

## Amaç
Kalite kontrolü sonucunu sonuç dosyasına ve rapora yazmak; spor salonunun bölge katmanını üretmek. Uygulama (6.2) bu iki çıktıyı okuyarak spor salonunu listeye alır.

## Yapılacaklar
1. **Kontrol tablosu (git dışı, `reports/spor-salonu-kontrol-istanbul.md`):** 1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49 numaralı satırların son sütununa "uygun değil (vekil)" yazılır; diğer 37 satır boş kalır. Dosya başına etiketin kaynağı yazılır (madde 3'teki cümle).
2. **Sonuç dosyası `models/kalite_kontrol_spor_salonu_istanbul.json`** (ad ve kayıt kimliği yok): `ornek` 50, `esik` 40, `uygun` null, `uygun_en_cok` 37, `uygun_degil` 13, `etiketlenmeyen` 37, `gecti` false, `etiket_kaynagi` "kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı", kural dosyası, seed'ler, 50 kimliğin SHA-256'sı, tarih, karar 55. `uygun` sayısı uydurulmaz: 37 satır etiketlenmedi, yalnızca üst sınır biliniyor.
3. **Rapor `reports/model-faz6-spor-salonu-endeks.md`:** kalite bölümü güncellenir ("kullanıcı kontrolü bekliyor" kalkar) ve şunlar yazılır:
   - "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı." 13 satırı kullanıcı adına Claude (sohbet asistanı) etiketledi; yalnızca ad, kategori ve confidence alanlarına baktı; web araması yapılmadı. İnsan kontrolü gibi sunulmaz.
   - Sonuç: geçmedi (en çok 37/50, eşik 40/50); iş türü "yalnızca endeks" ve Zayıf.
   - Kontrol bir makullük testidir, kanıt değildir; sonuç ileride insan kontrolüyle değişebilir.
   - Ön etiketleri de bir yapay zekâ ajanı verdi; vekil etiketi bundan bağımsız bir insan görüşü değildir.
4. **Bölge katmanı:** `tools/bolge_birlestir.py` spor salonunu da kabul edecek biçimde **en küçük değişiklikle** genişletilir (profil `models/profiller_v2/spor_salonu.json`, endeks `features/endeks_istanbul_spor_salonu.parquet`, gerekiyorsa etken adları). 13 kural değişmez. Rakip toleransı uygulanır (profilde negatif rakip var): eşikler sıralanan bölgelerin rakip dağılımının 90. ve 75. yüzdeliği. Rakip metni "spor salonu" der, "market" ya da "mağaza" demez; BİM notu spor salonunda çıkmaz; 0 için "veri kaynağında kayıtlı rakip yok" kuralı aynıdır.
   - Yalnızca spor salonu katmanı üretilir: `data/uygulama/istanbul/bolge_spor_salonu.*`. Mevcut dört iş türünün katmanları yeniden yazılmaz; önce ve sonra SHA-256 ile gösterilir.
   - `models/bolge_ozet_istanbul.json`: spor salonu bölümü eklenir, diğer dört bölümün içeriği değişmez.
   - `reports/model-faz6-bolge.md` sonuna "Ek: spor salonu" bölümü (bölge sayıları, aralık genişliği, tolerans eşikleri, sağlama).
5. Testler: yeni iş türü, spor salonu rakip metni, sonuç dosyası alanları, dört iş türünün sorgu sonuçlarının değişmediği.

## Kesin kurallar
- Ağırlıklar, seed'ler, eşik, örnek ve ön etiketler değişmez. Korunan dosyalar (`tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt, endeks dosyaları) değişmez.
- İşletme adı commit'e girecek dosyada yok; yasak ifadeler (karar 52), ciro, kira, siyasi veri yok; `data/firma/` açılmaz. Proje dışına yazma yok; geçici dosyalar `gecici/spor_salonu/`. Commit yapılmaz.

## Başarı ölçütü
- Sağlama 6.1 ile aynı: nokta endeksi farkı 0, bölge skoru bağımsız `groupby` ile eşleşir; dört eski katmanın SHA-256'sı aynı.
- `pytest -q` geçer; ad taraması TEMİZ; iki `--dogrula` TAMAM.
