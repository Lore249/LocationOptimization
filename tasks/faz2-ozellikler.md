# Görev: faz2-ozellikler — skor özellik tablosu ve harita aracı

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Önkoşullar (KABUL): faz2-huff-izokron, faz2-izokron-piksel. Kararlar: tasks/faz2-kararlar.md (ONAYLI; K2, K3, K4, K5, K9).
Not: Bu dosya 2026-11-29'da güncel kararlara göre yeniden yazıldı; önceki sürümün Huff/yürüme kısımları faz2-huff-izokron ve faz2-izokron-piksel ile tamamlandı. tasks/faz2-hesap-araclari.md'den kalan tek parça (tools/harita.py) bu göreve alındı.

## Girdi (YALNIZCA OKU)
- data/islenmis/h3_istanbul.parquet (40.132 hücre; nufus, isik, lat, lng)
- features/izokron_nufus.parquet (nufus_5dk, nufus_10dk — PİKSEL tabanlı temel; *_hucre sütunları yalnızca izlenebilirlik, KULLANMA)
- features/huff.parquet (cekim_<format>_a15/a18/a20, pay_*, rakip_*)
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (432.226 POI noktası)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (9.615 nokta; format; nokta_turu)

## Yapılacak (mevcut testli araçlarla: tools/mesafe.py, tools/izokron.py yaricap_toplami; yeni fonksiyon gerekirse önce test)
1. Aday bayrağı (K2): `aday` = nufus > 0.
2. `poi_10dk`: hücre merkezinden 615,4 m kuş uçuşu içindeki POI NOKTASI sayısı (places dosyası; hareketlilik vekili).
3. `rakip_10dk_<format>` (indirim, supermarket, mahalle_market): aynı yarıçapta, o formattaki market noktası sayısı; toptan (nokta_turu = toptan) HARİÇ (K4).
4. Birleştir: features/h3_ozellikler.parquet — h3, lat, lng, aday, nufus_10dk, nufus_5dk, isik, poi_10dk, rakip_10dk_* (3), cekim_<format>_a18 (3, temel), cekim_<format>_a15 ve _a20 (duyarlılık). 40.132 satır; anahtar h3 ile birleştirme (satır sırasına güvenme).
5. Sağlama (kodla, rapora komut + gerçek çıktı): satır sayısı; h3 benzersiz; NaN/negatif yok; Σ rakip_10dk_* ≤ magaza sayısı × (makul üst sınır yok — yalnızca negatif/NaN değil); büyük r'de poi sayımı = 432.226 ve rakip sayımı = format başına mağaza sayısı (126 / 248 / 9.186) — 3 hücrede; aday sayısı; birleştirilen sütunların kaynak dosyalarla birebir aynı olduğu (rastgele 20 hücre).
6. tools/harita.py — `hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False)`: H3 poligonlarını değerle renklendirip PNG yazar (matplotlib; yeni paket kurma). Opsiyonel etiket (sıra numarası veya A–O harfi). + tests/test_harita.py (dosya oluşur, boş değil, etiketli çağrı çalışır). Bu görevde gerçek harita ÜRETME (veri-ajani yapacak).

## Çıktı
- features/h3_ozellikler.parquet; (varsa) tools/ozellik_calistir.py çalıştırıcısı
- tools/harita.py, tests/test_harita.py (+ gerekirse yeni testler)
- reports/hesaplama-faz2-ozellikler.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler). Bilinmeyenler: kuş uçuşu yarıçap (Boğaz/köprü/otoyol yok); kenar hücrelerinde değerler alt sınır; POI yoğunluğu hareketlilik vekili (doğrulanmadı); ışık refah vekili (doğrulanmadı); kapalı mağazalar ayırt edilemiyor; rakip ve POI aynı kaynak (Overture) — Faz 3 döngüsellik riski; hane verisi yok.

## Sınırlar
- Skor/sıralama üretme (model-ajani). Ciro yok. data/ dosyalarını değiştirme; data/firma/ dokunma. Siyasi değişken yok. Yeni paket kurma.
