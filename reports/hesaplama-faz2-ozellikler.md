# hesaplama-faz2-ozellikler

## Durum
Tamamlandı (denetim bekliyor). features/h3_ozellikler.parquet üretildi; tools/harita.py testli, gerçek harita ÜRETİLMEDİ (veri-ajani yapacak). Skor/sıralama üretilmedi; ciro yok.

## Girdi (yalnızca okundu)
- data/islenmis/h3_istanbul.parquet (h3, lat, lng, nufus, isik sütunları).
- features/izokron_nufus.parquet (yalnızca PİKSEL tabanlı `nufus_5dk`, `nufus_10dk`; `*_hucre` sütunları kullanılmadı).
- features/huff.parquet (yalnızca `cekim_<format>_a18/a15/a20`).
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (yalnızca geometry; 432226 POI noktası).
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (yalnızca format, nokta_turu, lat, lon).

## Çıktı
- features/h3_ozellikler.parquet (40132 satır; sütunlar: h3, lat, lng, aday, nufus_5dk, nufus_10dk, isik, poi_10dk, rakip_10dk_indirim, rakip_10dk_supermarket, rakip_10dk_mahalle_market, cekim_indirim_a18, cekim_supermarket_a18, cekim_mahalle_market_a18, cekim_indirim_a15, cekim_supermarket_a15, cekim_mahalle_market_a15, cekim_indirim_a20, cekim_supermarket_a20, cekim_mahalle_market_a20).
- tools/ozellik_calistir.py (üretici + sağlamalar; `cd tools && python ozellik_calistir.py --ozet <ozet.json>`).
- tools/harita.py (`hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False)`), tests/test_harita.py.

## Ne yapıldı
- `aday` = nufus > 0 (19405 hücre aday; hücre nüfusuyla birebir tutarlı: True).
- `poi_10dk`: hücre merkezinden 615.4 m (10 dk = 10 x 80 / 1,3) kuş uçuşu içindeki POI noktası sayısı (`izokron.yaricap_toplami`, BallTree haversine; mevcut testli araç). Hareketlilik vekili, doğrulanmadı.
- `rakip_10dk_<format>`: aynı yarıçapta, o formatta nokta_turu = magaza market noktası sayısı; toptan hariç (K4).
- `cekim_<format>_a18` (temel), `_a15`, `_a20` (duyarlılık): features/huff.parquet'ten h3 anahtarıyla (merge, validate=1:1; satır sırasına güvenilmedi). Birim: nüfus (kişi); ciro/satış değildir; hücreler arası toplanmaz.
- `isik`: data/islenmis/h3_istanbul.parquet'ten (hücre merkezi örneklemesi, VIIRS pikseli ≈ 1,4 kat hücre; bloklu).
- tools/harita.py: H3 poligonlarını PolyCollection ile değerle renklendirir (NaN gri, kategorik seçenek, opsiyonel etiket), Agg ile PNG yazar.

## Doğrulama
- Gerçek pytest çıktısı (`python -m pytest -q`): `74 passed in 5.01s`. Harita testleri ayrıca (`python -m pytest -q tests/test_harita.py`): `4 passed in 1.12s`.
- Satır sayısı 40132 (girdiyle aynı); h3 benzersiz: True; NaN olan sütun: yok; negatif değer olan sütun: yok.
- Büyük yarıçapta (r = 1e7 m, ilk 3 hücre): poi_10dk mantığı [432226, 432226, 432226] (kaynak 432226); rakip: {'indirim': [126, 126, 126], 'supermarket': [248, 248, 248], 'mahalle_market': [9186, 9186, 9186]} (kaynak {'indirim': 126, 'supermarket': 248, 'mahalle_market': 9186}).
- Rastgele 20 hücre (tohum 0), bağımsız doğrulama: `poi_10dk` ve `rakip_10dk_*` doğrudan haversine ile yeniden sayıldı, uyumsuz hücre-sütun sayısı poi 0, rakip 0. nufus_5dk, nufus_10dk, isik ve 9 çekim sütunu kaynak dosyalarla birebir (tam eşitlik) karşılaştırıldı: uyumsuz 0. Örnek hücreler (ilk 3): 891ec9ccc2fffff, 891ec9188dbffff, 891ec915cb7ffff.
- Birim: mesafe metre, nüfus kişi, sayımlar adet.

Dağılımlar (tüm hücreler):

| sütun | ortalama | ortanca | %95 | maks |
|---|---|---|---|---|
| nufus_5dk | 1044.45 | 1.36 | 6825.03 | 22038.92 |
| nufus_10dk | 4178.12 | 26.15 | 26401.24 | 81652.97 |
| isik | 19.15 | 4.27 | 79.4 | 289.12 |
| poi_10dk | 110.0 | 1.0 | 665.45 | 7276.0 |
| rakip_10dk_indirim | 0.03 | 0.0 | 0.0 | 7.0 |
| rakip_10dk_supermarket | 0.06 | 0.0 | 1.0 | 4.0 |
| rakip_10dk_mahalle_market | 2.34 | 0.0 | 16.0 | 77.0 |

## Bilinmeyenler
- Kuş uçuşu yarıçap: Boğaz, köprü, otoyol, demiryolu, eğim yok; hız (80 m/dk) ve dolaşım katsayısı (1,3) kalibre edilmedi.
- Kenar hücrelerinde (bbox sınırına yarıçaptan yakın) değerler alt sınırdır: daire bbox dışına taşar ve dışarıdaki POI/market/nüfus sayılamaz.
- POI yoğunluğu hareketlilik vekilidir; doğrulanmadı. Işık refah/aktivite vekilidir; doğrulanmadı ve VIIRS pikseli hücreden büyüktür (bloklu).
- Kapalı mağazalar ayırt edilemiyor (Overture kaynaklı veri).
- Rakip ve POI aynı kaynaktan (Overture) geliyor: Faz 3 vekil doğrulamada döngüsellik riski.
- Hane/gelir verisi yok. Huff alfa kalibre edilmedi; çekim sütunları hücre nüfusuna (talep), izokron nüfusu piksellere dayanır; iki çözünürlük farklıdır.
- tools/harita.py yalnızca sentetik veriyle test edildi; gerçek 40 bin hücrelik harita süresi/okunabilirliği denenmedi.
