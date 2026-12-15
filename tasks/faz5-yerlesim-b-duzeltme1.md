# Faz 5 Adım 5.4b — düzeltme 1 (rapor metni ve rapor üretici kod)

Kaynak: `reports/degerlendirme-faz5-yerlesim.md`, Tur 1 (RED). Ajan: model-ajani. Denetim: degerlendirici (Tur 2).
**Model yeniden eğitilmez; skorlar, ölçütler, eşik kararları, özellikler, seed'ler ve ızgaralar değişmez.** Yalnızca aşağıdaki maddeler yapılır.

## Zorunlu
1. **Özet (Bölüm 1)** şunları açıkça yazar (sayılar koddan):
   - Model, yalnızca-nüfus sıralamasından ayırt edilemiyor: isabet farkı ve sıfırı içeren aralığı.
   - Yalnızca-nüfusun PR-AUC'si modelden yüksek; hangi katlarda nüfusun katlama içi isabetinin de yüksek olduğu.
   - Eşik 3'ün nokta değerle geçilmesi iş türüne özgü katkıyı **kanıtlamaz**. `poi` özgülüğü biçimseldir; tam − ortak farkı (isabet ve PR-AUC) verilir.
   Bu bilgi eşik tablosunun hemen yanında yer alır; "geçti" tek başına öne çıkmaz.
2. **Commit kimlikleri:** 2fbe531, 7ac7d2e (eşikler), dc4b18f, 38b633a (görevler) raporda yer alır. `tools/yerlesim_calistir.py` `--git-notu` değerini `rapor()` çağrısına aktarır; test eklenir.
3. **Karma skor açıklaması:** "Model (seçilen tür; final)" satırı, her dış katta iç döngünün seçtiği türün skorlarının birleşimidir (dört kat lojistik, kat 3 ağaç). Final tür lojistiğin kendi değeri ayrıca yazılır; eşik kararı karma skordadır ve bu kural sonuçtan önce konmuştur. `katki_*` sütunlarının ve Bölüm 5.8'in kat 3 hücrelerinde `skor_ana` değerini açıklamadığı, etkilenen hücre sayılarıyla yazılır.

## Küçük
4. Market notu ("kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı") market sonucu veren Bölüm 5.3-5.9, 8.1 ve 8.2'ye de eklenir.
5. `tools/yerlesim_rapor.py` genelleştirilir: "yalnızca … içindir" cümlesi ve ertelenen iş türleri listesi parametreden/veri dosyasından gelir; başka bir iş türünün çalıştırılması market raporunun üzerine yazmaz (market raporunun yolu `reports/model-faz5-yerlesim.md` kalır). Test eklenir.
6. 5.1 fark tablosuna nokta farklar eklenir (yuvarlanmamış değerlerden koddan); "yalnızca-merkezilik göre" yazımı düzeltilir.
7. **Kod değişikliği beyanı:** `tools/yerlesim.py` ilk sonuç dosyasından yaklaşık bir dakika sonra (12:44) değişmiş. Ne değiştiği ve sonuçları etkileyip etkilemediği "Alınan teknik kararlar" bölümüne yazılır. Hatırlanmıyor ya da gösterilemiyorsa öyle yazılır, tahmin edilmez.

## Başarı ölçütü
- `features/yerlesim_istanbul_market.parquet` SHA-256 önce/sonra aynı; `models/yerlesim_istanbul_market.json` içindeki ölçüt ve eşik değerleri aynı (eklenen alan varsa listelenir).
- Disk raporu = kod çıktısı; pytest geçer; ad taraması TEMİZ; korunan dosyalar değişmez.
- `reports/degerlendirme-faz5-yerlesim.md` dosyasına dokunulmaz. Ajan commit yapmaz.
