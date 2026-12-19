# Görev: faz5-merkezilik-temel-cizgi (yaya akışı testine ek temel çizgi)

Tarih: 2026-12-18. İsteyen: kullanıcı (Kapı 5 öncesi bilgi). Sorumlu: hesaplama-ajani. Denetim: degerlendirici.

## Neden
Yaya akışı testinde (`tasks/faz5-geriye-test.md` B.3) temel çizgi olarak "yalnızca nüfus" ve "toplam POI yoğunluğu" kullanıldı. Eşik dosyasındaki "yalnızca-merkezilik" tanımı (`tasks/faz5-esikler.md`: 615,4 m içindeki toplam Overture POI sayısı, **değerlendirilen iş türünün kendi pozitif kategorileri çıkarılarak**) bu testte hesaplanmadı. Kullanıcı dört iş türü için bu değeri istiyor.

## Durum notu (sonuçtan önce yazıldı)
Bu hesap, yaya akışı sonuçları bilindikten **sonra** istenen bilgi amaçlı bir ektir. Eşik kararını değiştirmez (dört iş türünün hiçbiri 0,4'ü geçmedi; karar 51). Yeni bir eşik ya da karar kuralı yoktur.

## Tanım (sabit)
- Birimler, yolcu ölçüsü, Spearman, bootstrap (1.000 çekim, seed 20261220, çözünürlük 6 blok, %95 yüzdelik aralık) ve fark yorumu `tasks/faz5-geriye-test.md` B bölümündekinin aynısıdır; dondurulan birim listesi `models/geriye_test_birimler_istanbul.csv` (244 analiz birimi).
- Merkezilik(i, t) = birimin hücresinde, hücre merkezinden 615,4 m içindeki Overture 2026-11-18 POI sayısı eksi aynı yarıçaptaki iş türü t'nin pozitif kategorilerindeki POI sayısı. Pozitif kategoriler 5.4a'da kesinleşen tanımlardır (market: dört market kategorisi; kafe-restoran: endeks profilindeki küme; ticari ofis ve yazılım ofisi: tanım 2, karar 34). Ajan kategori listelerini dosyalardan alır ve rapora yazar; tahmin etmez.
- Market için endeks = yeni tek Market endeksi (`features/endeks_market_tek_istanbul.parquet`); diğerleri `features/endeks_istanbul_<tur>.parquet`.
- Her iş türü için: merkezilik Spearman ve aralığı; endeks − merkezilik farkı ve aralığı (eşleştirilmiş, aynı çekimler).
- Sağlama: aynı kodla yalnızca nüfus ve toplam POI çizgilerinin ve dört endeksin değerleri `models/geriye_test_market_tek_istanbul.json` ile birebir.

## Çıktı
`tools/merkezilik_temel_cizgi.py` (`--sehir`), `tests/test_merkezilik_temel_cizgi.py`, `models/merkezilik_temel_cizgi_istanbul.json`, `reports/merkezilik-temel-cizgi.md` (ilk tabloda dört iş türü: endeks, yalnızca nüfus, yalnızca merkezilik, toplam POI; Spearman, aralık, farklar; istasyon ve blok sayısı; durum notu).

## Kurallar
Korunan dosyalar ve iki kayıt değişmez (`--dogrula` TAMAM). Proje dışına yazma yok (pytest istisnası hariç); geçici dosyalar `gecici/merkezilik/`. Ciro, siyasi veri, işletme adı yok. Commit yok.
