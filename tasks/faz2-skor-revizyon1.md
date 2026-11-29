# Revizyon 1: faz2-skor — kullanıcının skor talebiyle uyum (2026-11-29)

Sorumlu: model-ajani. Denetim: degerlendirici (faz2-skor ile birlikte, tek denetim).
Kaynak: kullanıcının 2026-11-29 tarihli doğrudan talebi ("fırsat skoru kur ..."). faz2-skor çıktıları üretildi ama henüz denetlenmedi; bu revizyon onların üzerine uygulanır.

## Kullanıcı talebinden gelen değişiklikler
1. Ağırlık oynatma aralığı: ±%20 → her ağırlık × U(0,8; 1,2), sonra toplam 1'e normalize. Seed 20261129, 1.000 deneme (değişmez). ±%50 sonuçları "eski duyarlılık" olarak raporda kalabilir; temel sıralama aralığı ±%20'dir.
2. Ağırlıklar: tasks/ dosyasında verildiği için (tasks/faz2-kararlar.md K9) onlar kullanılır; eşit ağırlık KULLANILMAZ. Raporda bunu açıkça belirt.
3. Talep ve arz alt skorları (ayrı sütunlar):
   - talep_skoru = nufus_10dk (0,35) + isik (0,15) + poi_10dk (0,10) ağırlıklı yüzdelik toplamı (kendi içinde ağırlıklar 0,60'a bölünerek 0–1).
   - arz_skoru = rakip_10dk_<format> (0,15) ve Huff (0,25) — arz yüksekliği = rakip yüksek ve Huff çekimi düşük; kendi içinde 0–1. (Raporda: fırsat = yüksek talep, düşük arz; fırsat skoru K9 formülüyle aynıdır: Σ ağırlık × bileşen, rakip negatif.)
   - hane sayısı: veri YOK → kullanılmadı (raporda belirt). Işık verisi VAR → kullanıldı.
   - Huff bileşeni: tasks/faz2-kararlar.md K9 revizyonuna göre beklenen ÇEKİM (pay değil; gerekçe: payda rakipsiz hücreler 1'e bağlanıyor). Kullanıcı talebinde "Huff beklenen payı" yazdığı için raporda bu sapmayı ve gerekçesini açıkça yaz; pay ile yapılan sürümü duyarlılık olarak ekle (cekim yerine pay_<format>_a18; features/huff.parquet'ten h3 ile birleştir).
4. Bileşen katkıları: her hücre ve format için katki_<bileşen> = ağırlık × normalize bileşen (rakip için ağırlık × (1 − yüzdelik)); Σ katkı = skor.
5. Başarı ölçütü: ağırlık oynatmada ilk-20 listesinden ORTALAMA kaç hücrenin korunduğu (ve dağılımı: min/p5/ortanca/ortalama) — format başına, ±%20 için.
6. Çıktılar:
   - features/firsat_skoru.parquet: tüm formatlar tek dosyada (uzun ya da geniş biçim; h3, format, skor, sira, sira_p5, sira_p50, sira_p95, p_ilk10, p_ilk20, ayirt_edilemez, talep_skoru, arz_skoru, katki_*). models/skor_<format>.parquet dosyaları da güncel (±%20) değerlerle yeniden üretilsin.
   - reports/siralama_h3.csv: format, sira, h3, lat, lng, sira_p5–p95, p_ilk10, ayirt_edilemez, talep_skoru, arz_skoru, katki_* (aday hücreler).
   - reports/model-skor.md güncellemesi (başa "Revizyon 1").
7. İlçe / mahalle düzeyi: PROJEDE SINIR VERİSİ YOK. Bu revizyonda üretilmez; raporda "kullanıcı kararı bekliyor" olarak yaz. Uydurma ilçe/mahalle adı YAZMA. reports/siralama_mahalle.csv bu revizyonda ÜRETİLMEZ.
8. Harita bu revizyonda üretilmez (veri-ajani, tasks/faz2-harita.md).

## Sınırlar
- Siyasi veri yok; ML yok; ciro yok. data/ ve features/ girdilerini değiştirme (features/firsat_skoru.parquet yeni çıktı). Yeni paket kurma. Gerçek pytest çıktısı.
