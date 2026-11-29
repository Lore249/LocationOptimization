# Görev: faz2-skor — format başına fırsat skoru, ağırlıklar, sıralama aralığı

Sorumlu: model-ajani. Denetim: degerlendirici.
Önkoşullar (KABUL): faz2-huff-izokron, faz2-izokron-piksel, faz2-ozellikler. Kararlar: tasks/faz2-kararlar.md (ONAYLI, 2026-11-29).
Not: Bu dosya 2026-11-29'da güncel kararlara göre yeniden yazıldı.

## Girdi (YALNIZCA OKU)
- features/h3_ozellikler.parquet (40.132 satır): h3, lat, lng, aday, nufus_5dk, nufus_10dk, isik, poi_10dk, rakip_10dk_indirim / _supermarket / _mahalle_market, cekim_indirim_a18 / _supermarket_a18 / _mahalle_market_a18 (temel), cekim_*_a15 / _a20 (duyarlılık). Sütun adlarını dosyadan doğrula.

## Kararlar (aynen uygula; DEĞİŞTİRME)
- Birim: H3 res 9. Aday evren: aday == True (nufus > 0; 19.405 hücre).
- ÜÇ AYRI SKOR ve SIRALAMA: indirim, süpermarket, mahalle market.
- Bileşenler ve ağırlıklar (her format için aynı ağırlıklar; rakip ve çekim o formatın sütunu):
  | bileşen | sütun | yön | ağırlık |
  |---|---|---|---|
  | yürüme nüfusu | nufus_10dk | + | 0,35 |
  | refah vekili | isik | + | 0,15 |
  | hareketlilik vekili | poi_10dk | + | 0,10 |
  | aynı format rakip | rakip_10dk_<format> | − | 0,15 |
  | Huff beklenen çekim | cekim_<format>_a18 | + | 0,25 |
- Normalizasyon: aday evren içinde yüzdelik sıra (0–1; bağlar ortalama sıra) — tools/siralama.py `yuzdelik_sira` varsa onu kullan; yoksa önce testli fonksiyon yaz. Negatif yönlü bileşen için 1 − yüzdelik.
- Skor = Σ ağırlık × normalize bileşen. Sıra 1 = en yüksek skor.
- Sıralama aralığı: 1.000 deneme, seed 20261129; her denemede her ağırlık U(0,5; 1,5) ile çarpılıp toplam 1'e normalize edilir; her hücre için sira_p5, sira_p50, sira_p95, p_ilk10, p_ilk20 (format başına).
- Ayırt edilemezlik: temel ilk-20 sınırında, p5–p95 aralığı 20. sırayı kapsayan (ilk-20'de olup p95 > 20 olan ya da ilk-20 dışında olup p5 ≤ 20 olan) hücreler `ayirt_edilemez = True`; sayısını yaz.

## Yapılacak
1. models/agirliklar.json: yukarıdaki ağırlıklar, yönler, sütunlar, normalizasyon, ve her ağırlık için gerekçe; "kaynak": "yönetici önerisi, kullanıcı onayı 2026-11-29 (tasks/faz2-kararlar.md); uzman görüşü değildir".
2. models/skor_<format>.parquet (3 dosya; indirim, supermarket, mahalle_market): h3, lat, lng, normalize bileşenler, skor, sira, sira_p5, sira_p50, sira_p95, p_ilk10, p_ilk20, ayirt_edilemez. Yalnızca aday hücreler.
3. Duyarlılık (models/duyarlilik.json + rapor tablosu), format başına temel sıralamayla Spearman ve ilk-20 örtüşmesi (tools/siralama.py):
   - nufus_5dk ile (nufus_10dk yerine)
   - cekim alfa 1,5 ve 2,0 ile
   - her bileşen tek tek çıkarıldığında (ağırlıklar yeniden normalize) — ön ablasyon (Faz 3 ablasyonunun yerini tutmaz)
   - denemeler arası Spearman dağılımı (min/p5/ortanca)
4. Bağ analizi: her bileşende benzersiz değer sayısı ve en büyük bağ grubunun büyüklüğü (değerlendirici notu: indirim ve süpermarket rakip sütunları çok seyrek — ortalama 0,03 / 0,06 — rakip bileşeni pratikte "var/yok"a dönüşür; poi_10dk çok çarpık).
5. İlk-20 tablosu (format başına): sira, h3, lat, lng, sira_p5–p95, p_ilk20, ayirt_edilemez, bileşen yüzdelikleri. Yorum yok (neden üstte olduğu yalnızca sayıyla).

## Çıktı
- models/agirliklar.json, models/skor_indirim.parquet, models/skor_supermarket.parquet, models/skor_mahalle_market.parquet, models/duyarlilik.json
- (gerekirse) tools/skor.py çalıştırıcısı ve testleri; `python -m pytest -q` geçmeli
- reports/model-skor.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler). ZORUNLU: "alfa kalibre edilmedi" uyarısı; "ağırlıklar uzman görüşü değildir, kalibre edilmedi"; her sıralama iddiasının yanında sıra aralığı; ilk-20 tabloları; duyarlılık tablosu; ayırt edilemez hücre sayısı. Bilinmeyenler: kuş uçuşu yürüme (Boğaz/köprü yok); kenar hücrelerinde değerler alt sınır; ışık ve POI vekilleri doğrulanmadı; rakip ve POI aynı kaynak (Overture) — döngüsellik riski; zincir "bilinmiyor" %37,7 (format etiketi kategori kaynaklı); kapalı mağazalar ayırt edilemiyor; hane verisi yok; Huff talebi hücre nüfusu, izokron piksel (çözünürlük farkı); çekim yürüme nüfusuyla kısmen örtüşür.

## Sınırlar
- Ciro / satış YOK; çekim nüfus birimidir. "Başarılı" deme; karar değerlendirici ve kullanıcının.
- Denetimli model kurma. Siyasi değişken yok. data/ ve features/ dosyalarını değiştirme; data/firma/ dokunma. Yeni paket kurma.
- Harita üretme (bkz. tasks/faz2-harita.md).
