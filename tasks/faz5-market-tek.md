# Görev: faz5-market-tek (tek "market" endeksi)

Tarih: 2026-12-16. Dayanak: karar 50 (`tasks/kararlar-faz5.md`); tanım `models/profiller_v2/market.json`. Bu dosya, karar ve tanım dosyası, aşağıdaki hesaplardan **önce** commit edilir ve sonra değişmez.

## Tanım (sabit)
- **Rakip kümesi:** `marketler_<sehir>_bbox_2026-11-18.parquet` içindeki `nokta_turu` mağaza olan bütün kayıtlar (dört kategori; toptan hariç). Zincir ve biçim kullanılmaz. Çift kayıt ayıklanmaz (sınırlılık olarak yazılır).
- `rakip_10dk_market`: hücre merkezinden 615,4 m içindeki mağaza sayısı. `cekim_market_a18`: aynı kümeyle Huff, alfa 1,8, d_max 1.500 m, d_min 50 m. Hesap, `tools/market_bicim_inceleme.py` S2 ile aynı işlevlerle yapılır.
- Ağırlıklar, normalizasyon, aday hücreler, sıra aralığı (1.000 deneme, seed 20261208, 0,8-1,2) endeksin bugünkü yöntemiyle aynıdır.
- **Sonuç ne olursa olsun tanım değişmez ve sonuç yazılır.**

## Dokunulmayacaklar
`models/ileriye_kayit_istanbul.json` içindeki 14 dosya, `data/arsiv/2026-12/`, `models/profiller/`, `models/agirliklar.json`, `models/endeks_ozet_istanbul.json`, `models/geriye_test_istanbul.json`, `models/geriye_test_a_ozet_istanbul.json`, `models/geriye_test_birimler_istanbul.csv`, `models/market_bicim_inceleme_istanbul.json`, `models/yerlesim_*`, `reports/hesaplama-faz5-market-bicim.md`, eski `reports/kapi5-*.png`, eski `reports/endeks_hist_*`, `config/ibb_*`, Faz 2-4 raporları, `tasks/faz5-esikler.md`, `tasks/faz5-geriye-test.md`. Overture 2026-10-21 ve `data/firma/` açılmaz. Commit yok (yönetici yapar).

`endeks_calistir`, `geriye_test_b`, `market_bicim_inceleme`, `kapi5_gorsel` ve `ileriye_kayit` araçlarının eski dosyalara yazan `main` / `calistir` / `kaydet` yolları İstanbul için çalıştırılmaz (`ileriye_kayit --dogrula` hariç); yalnızca işlevleri içe aktarılır. Ajan tanımlarındaki "aynı format" ifadeleri yerine karar 50 geçerlidir.

## A. Endeks ve ikinci kayıt (model-ajani)
1. `tools/market_tek.py` (`--sehir` parametreli): `features/market_tek_ozellik_<sehir>.parquet` (h3, `rakip_10dk_market`, `cekim_market_a18`), `features/endeks_market_tek_<sehir>.parquet` (eski endeks dosyalarıyla aynı sütun düzeni; ad, eski araçların `endeks_<sehir>_*` desenine bilerek uymaz), `models/endeks_ozet_market_tek_<sehir>.json`, `reports/endeks_hist_market_tek_<sehir>.png`. `tools/endeks_calistir.py` işlevleri içe aktarılır; eski dosyaların üzerine yazılmaz.
2. Sağlama: ham skor, inceleme aracının S2 sonucuyla birebir aynı olmalı (S2 `senaryo_kumeleri`, `ozellik_uret`, `endeks_bellek` ile bellekte yeniden kurulur). Ayrıca `models/market_bicim_inceleme_istanbul.json` içindeki kayıtlı S2 değerleriyle (rakip = 0 sayıları, Spearman, ilk 10 ilçe dağılımı) aynı olmalı. Değilse dur, raporla.
3. Rapor `reports/model-faz5-market-tek.md`: ilk 10 ve ilk 20 (sıra aralığıyla), ilçe dağılımı, ağırlık duyarlılığı, bileşen çıkarma, histogram, rakip = 0 oranı (aday, ilk %10, ilk 10), her eski biçimle Spearman ve ilk 10 / ilk 20 / ilk %10 ortaklığı (ilk %10 = ham skora göre ilk 1.807 hücre, incelemedeki kural), `nufus_10dk` ile Spearman, 5.4b `skor_ana` ile Spearman (bilgi). Yaya akışı **hesaplanmaz**.
4. İkinci ileriye dönük kayıt: `models/ileriye_kayit_market_tek_<sehir>.json` ve `data/arsiv/2026-12-market-tek/`. İçerik: yeni endeks, yeni özellik dosyası, yeni profil, SHA-256, ilk %10 özeti, "market için esas sıralama (karar 50)" notu, ilk kayda atıf. İlk kayıt değişmez. Var olan kayıt ya da arşiv dosyası ezilmez. İlk %10 kuralı ilk kayıttakiyle (kesirli) aynıdır. Test kuralı karar 42'dir; temel çizgi ve POI dosyaları için ilk kaydın SHA-256 değerlerine atıf yapılır. Denetim: `tools/market_tek.py --dogrula` (arşiv SHA-256, satır sayısı, ilk %10 özetinin arşivden yeniden türetilmesi).
5. Denetim ve commit; B ve C bundan sonra başlar.

## B. Yaya akışı, ikinci çalıştırma (hesaplama-ajani)
1. Yöntem `tasks/faz5-geriye-test.md` B bölümünün aynısıdır: dondurulan birim listesi, günlük ortalama `passage_cnt`, Spearman ≥ 0,4 (yuvarlanmadan), "yapılamadı" sınırı 50 birim / %80, aynı blok bootstrap (1.000 çekim, seed 20261220), aynı iki temel çizgi, aynı duyarlılıklar. `ulasim` bileşeni olmadığı için ulaşımsız sürüm yoktur. **İstisna:** o bölümün 1. maddesindeki market kuralı (karar 43, 3/3) yeni endekse uygulanmaz; karar 50 geçerlidir. `tasks/faz5-geriye-test.md` değişmez.
2. Yeni kod `tools/geriye_test_market_tek.py`, `tools/geriye_test.py` işlevlerini kullanır. Çıktı `models/geriye_test_market_tek_<sehir>.json`.
3. Sağlama: aynı kod eski altı endeksin değerlerini `models/geriye_test_istanbul.json` ile birebir üretmeli.
4. Rapor `reports/geriye-test-market-tek.md`: ilk tabloda yedi satır: yeni "Market" ve eski altı endeks. Eski üç biçim satırında not: "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)". Yeni sonuç eskisinin yerine geçmiş gibi sunulmaz; ikinci çalıştırma olduğu, karar 50'deki "önceden bilinenler" ve `tasks/faz5-geriye-test.md` B.7 cümlesi yazılır.
5. `reports/geriye-test.md` en başına kısa bir ek blok: yeni sonuç, not ve bağlantı. Blok `<!-- EK: karar 50 -->` ve `<!-- /EK -->` arasına yazılır; `tests/test_geriye_test.py` karşılaştırmadan önce yalnızca bu bloğu çıkarır. Alttaki eski metin değişmez ve koddan üretilenle aynı olduğu denetimi korunur.

## C. Kapı 5 görselleri (veri-ajani)
1. `reports/kapi5-ilk10-istanbul-2.md`, `.png` ve `reports/kapi5-ayrisma-istanbul-2.png`: dört iş türü (Market, Kafe-restoran, Ticari ofis, Yazılım ofisi). `tools/kapi5_gorsel.py` yeniden kullanılır; eski dosyalar silinmez. Ayrışma haritasında endeks tarafı yeni market endeksidir.
2. Okunabilirlik eski paketteki kuralla (küme çerçevesi, yakın plan panel, etiket hücreyi örtmez). Her hücrede uydu bağlantısı, sıra aralığı, rakip sayısı, boş "Kullanıcı notu" sütunu.
3. Metinde karar 48 sınırlılık notu (karar 50'deki ek cümleyle), karar 50 rakip notu ve eski üç biçimin ilk 10 ilçe dağılımı (yanıltıcı notuyla, eski dosyaya bağlantıyla) bulunur.
4. `reports/kapi5-ilk10-istanbul.md` başına ek blok: market biçimi bölümleri için yanıltıcı notu ve yeni dosyaya bağlantı.

## D. Belgeler (yönetici)
- `reports/not-faz2-4-market-bicim.md`: Faz 2-4 raporlarının market bölümlerini okuyana not. Faz 2-4 dosyaları değişmez.
- `reports/model-faz5-endeks.md`, `reports/endeks-ilk20-ilceler-istanbul.md`, `reports/model-faz5-yerlesim.md` ve `reports/model-faz5-ileriye-kayit.md` başına aynı ek blok. Blok B.5'teki `<!-- EK: karar 50 -->` ve `<!-- /EK -->` işaretleri arasına yazılır. `model-faz5-yerlesim.md` için `tests/test_yerlesim.py` ve `tests/test_yerlesim_isik.py` karşılaştırmadan önce yalnızca bu bloğu çıkarır; alttaki metnin koddan üretilenle aynı olduğu denetimi korunur.

## Başarı ölçütü
Sağlamalar birebir; `tools/ileriye_kayit.py --sehir istanbul --dogrula` TAMAM ve UYARI satırı yok; korunan dosyaların SHA-256 değerleri iş öncesi ve sonrası aynı; tam pytest geçer; ad taraması TEMİZ; bu dosyanın commit'i sonuç dosyalarından önce; ciro, siyasi veri, OSM verisi yok. `degerlendirici` A'dan sonra ve B, C, D'den sonra çalışır. Kapı 5'i yalnızca kullanıcı geçirir.
