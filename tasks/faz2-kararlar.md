# Faz 2 (Skorlama) — kullanıcı kararları

Durum: ONAYLANDI (kullanıcı, 2026-11-29): "üç format da kalsın, varsayılanlar uygun; K kararlarında yöneticinin önerileri uygulanır."
Onaylanan değerler görev dosyalarına ve models/agirliklar.json'a aynen geçer; ajanlar bunları değiştirmez. Ağırlıklar (K9) bir uzman görüşü değil, yöneticinin kullanıcı tarafından onaylanmış önerisidir — raporlarda böyle yazılır ve uzman değerlendirmesiyle (K12) sınanır.

Girdi: data/islenmis/h3_istanbul.parquet (Kapı 1 onaylı; 40.132 hücre, res 9), data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (9.615 nokta; zincir, format, nokta_turu), features/izokron_nufus.parquet ve features/huff.parquet (tasks/faz2-huff-izokron.md).

| # | Karar | Onaylanan değer | Gerekçe / not |
|---|---|---|---|
| K1 | Birim | H3 res 9 hücresi (kullanıcı 2026-11-29: "şimdilik B") | Mahalle sınırı verisi projede yok; Kapı 2'deki "mahalle" = H3 hücresi. İleride sınır verisiyle ilçe (A+B) veya mahalle (A) düzeyine geçilebilir. |
| K2 | Aday hücre evreni | nufus > 0 olan hücreler | Deniz, orman ve boş hücreler sıralamaya girmez. |
| K3 | Yürüme erişimi | 10 dk temel, 5 dk duyarlılık; kuş uçuşu, 80 m/dk, dolaşım 1,3 (≈615 / ≈308 m) | Kullanıcının faz2-huff-izokron talebiyle güncellendi. Kalibre edilmedi; yol ağı yok. |
| K4 | Toptan noktalar (55) | Rakip ve Huff'tan çıkar | Kullanıcı onayladı (varsayılan). Toptan dahil sürüm gerekirse duyarlılık. |
| K5 | Huff çekiciliği ve format | Üç format AYRI (indirim / süpermarket / mahalle market); her format yalnızca kendi formatındaki rakiplerle; tüm çekicilikler 1,0 | Kullanıcı: "üç format da kalsın". |
| K6 | Huff alfa | 1,8 temel; duyarlılık 1,5 / 2,0 | Kullanıcının talebiyle güncellendi. KALİBRE EDİLMEDİ uyarısı zorunlu. |
| K7 | Huff etki mesafesi | d_max 1.500 m; d_min 50 m | Kullanıcı onayladı (varsayılan). |
| K8 | Normalizasyon | Aday evren içinde yüzdelik sıra (0–1) | Uç değerlere dayanıklı. |
| K9 | Fırsat skoru (FORMAT BAŞINA ayrı skor ve sıralama) | 10 dk yürüme nüfusu +0,35; ışık (refah vekili) +0,15; 10 dk POI yoğunluğu (hareketlilik vekili) +0,10; 10 dk içindeki AYNI FORMAT rakip sayısı −0,15; aynı format Huff beklenen ÇEKİM (nüfus birimi, alfa 1,8) +0,25 | Revizyon (yönetici, 2026-11-29, kullanıcının teknik yetki devriyle): pay yerine çekim — payda rakipsiz hücreler 1'e bağlanıyor (indirim 20.391, süpermarket 16.372, mahalle 5.510 hücre; reports/degerlendirme-faz2-huff-izokron.md), sıralama ayırt edemiyor. Not: çekim 1,5 km içindeki nüfusu da içerir, yürüme nüfusuyla kısmen örtüşür (Faz 3 ablasyonunda ölçülecek); çekim hücreler arasında toplanmaz. Toplam mutlak ağırlık 1. Hane verisi yok. Zincir "bilinmiyor" arzı etkilemez (tüm marketler formatına göre sayılır). Sonuç: üç ayrı sıralama. |
| K10 | Sıralama aralığı | 1.000 deneme, seed 20261129; her ağırlık U(0,8; 1,2) (±%20, kullanıcı talebi 2026-11-29) ile çarpılıp yeniden normalize; sıra p5/p50/p95, ilk-10 / ilk-20 olasılığı, ilk-20'den ortalama korunan hücre (format başına). ±%50 "eski duyarlılık" olarak raporda | Alfa, yürüme süresi ve Huff pay/çekim ayrı duyarlılık. |
| K11 | Ayırt edilemezlik | İlk-20 sınırında p5–p95 sıra aralıkları kesişen hücreler işaretlenir | Kapı 2 maddesi. |
| K12 | Uzman paketi | Kullanıcı kararı (2026-11-29): her format için AYRI paket; 25 konum (yüksek 15 / orta 5 / düşük 5; seed sabit), karışık A–Y harfleri, skor/sıra/katman YOK; 3-5 uzman için 5 boş form; anahtar reports/uzman-anahtar.md (paket ve zip dışında). Ayrıntı: tasks/faz2-uzman-paketi.md | Uzmanın kim olduğu ve gönderim kullanıcı kararıdır. |

## Kesin kurallar (değişmez)
- Ciro / satış tahmini yok. "Huff beklenen çekim" nüfus birimidir; "beklenen pay" orandır.
- Siyasi değişken yok.
- Her sıralama iddiasının yanında sıralama aralığı ve sınırlılık.
- Denetimli ML yok.
