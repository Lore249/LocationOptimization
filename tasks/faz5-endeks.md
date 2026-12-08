# Faz 5 — Adım 5.3b: ilgili-insan endeksi (İstanbul)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Dayanak: `reports/rapor4.md` Adım 5.3; `tasks/kararlar-faz5.md` (karar 3, 5, 10-12, 16, 21, 24); `models/profiller/*.json`; `CLAUDE.md` kural 8 (sıralama iddiası + aralık + sınırlılık), kural 12.

## Amaç
Dört iş türü için hücre başına göreli ilgili-insan endeksini (0-100, şehir içi yüzdelik) hesaplamak; ağırlık oynatma ile sıralama aralığı üretmek; geçici onaylı ağırlıklar için duyarlılık taraması ve kümeleşme eşiği adaylarını kullanıcıya sunulacak biçimde raporlamak. Ciro/satış değildir; gerçek yaya sayısı değildir. Sakarya bu adımda yok (Faz 6.4).

## Girdiler
- `models/profiller/*.json` (yalnızca `durum` ∈ {`onayli`, `gecici_onay`} olan profiller; başka durumda dur).
- `features/h3_ozellikler_istanbul.parquet` (`nufus_10dk`, `isik`, `poi_10dk`, `rakip_10dk_<format>`, `cekim_<format>_a18`).
- `features/kategori_10dk_istanbul.parquet` (`kat10_*`, `aday_f5`, `adm2_pcode`).
- `data/islenmis/ilce_kapsam_istanbul.csv` (ilçe adı ve kapsama durumu, yalnızca raporlama için).
- Araçlar: `tools/skor.py` (`bilesen_normalize`, `agirlikli_toplam`, `agirlik_oynat`, `sira_min`, `ayirt_edilemez_bayrak`, `katkilar`), `tools/siralama.py` (`spearman`, `ilk_k_ortusme`, `yuzdelik_sira`), `tools/sehir.py`.

## Yöntem
1. **Aday:** yalnızca `aday_f5 == True` hücreler sıralanır (18.071). Normalizasyon (yüzdelik) aday kümesi içinde yapılır. Özellik değerleri il dışı hücreleri de içerebilir (karar 21); bu doğrudur.
2. **Bileşen eşlemesi:** profilin her bileşeni için sütun profilin `tanim`ından kodla çözülür: `veri_durumu == "mevcut"` ise `h3_ozellikler` sütunu; `"uretilecek"` ise `kat10_<is_turu>_<bilesen_ad>`. Eşleme tablosunu rapora yaz. Elle sütun listesi yazma.
3. **İşaret:** `+` → yüzdelik; `-` → 1 − yüzdelik; `kumelesme` → önce dönüşüm `g(x) = x` (x ≤ T), `g(x) = 2T − x` (x > T) (eşikte tepe yapan doğrusal artı/eksi; profildeki form tarifi), sonra yüzdelik. Profil tarifinden farklı bir form seçmen gerekirse dur ve gerekçeyle raporla.
4. **Kümeleşme eşiği (karar 12):** T adayları = ilgili `kat10_*` sütununun aday hücrelerdeki 50., 75., 90. ve 95. yüzdelikleri (kodla). Ana çalıştırmada **75. yüzdelik "varsayilan başlangıç"** olarak kullanılır ve raporda öyle işaretlenir. Her aday T için: ilk 20'nin ana çalıştırmayla örtüşmesi, Spearman (aday hücrelerde), ilk 20'nin ilçe dağılımı. Kullanıcı seçene kadar eşik kesinleşmez.
5. **Endeks:** `endeks = 100 × yuzdelik(agirlikli_toplam)` (aday içinde; 0-100). Sıra 1 = en yüksek endeks.
6. **Market:** profil format bazlıdır; üç format (indirim, supermarket, mahalle_market) için ayrı endeks üret. Sağlama: Faz 2 `models/skor_<format>.parquet` ile ortak hücrelerde Spearman (aday kümesi değiştiği için birebir aynı olması beklenmez; farkın nedeni rapora).
7. **Sıralama aralığı:** `agirlik_oynat` ile 1000 deneme, çarpan U(0,8; 1,2), seed 20261208 (Faz 2 ile aynı aralık); her hücre için sıra p5/p50/p95, `p_ilk10`, `p_ilk20`, `ayirt_edilemez` (ilk 20 için, `ayirt_edilemez_bayrak`).
8. **Duyarlılık (karar 11; geçici onaylı üç profil için zorunlu, market için bilgi):** (a) geniş oynatma U(0,5; 1,5), 1000 deneme; (b) bileşen-çıkar (her bileşen tek tek çıkarılıp kalan ağırlıklar 1'e normalize). Her biri için ana sıralamayla Spearman ve ilk 20 örtüşmesi.
9. **Bileşenler arası bilgi tekrarı:** her profil içinde bileşen sütunlarının aday hücrelerde Spearman matrisi (ör. yazılım profilinde `coworking_space` iki bileşende). 0,9'u aşan çiftleri rapora yaz; ağırlık değiştirme (kullanıcı kararı).
10. **Dağılım:** her endeks için histogram PNG (`reports/endeks_hist_istanbul_<is_turu>[_<format>].png`) ve skor yoğunlaşması ölçüsü (ör. ilk 20'nin ham ağırlıklı toplam aralığı, p95−p5); "dar aralıkta toplanma" var mı yorumsuz ölç (Kapı 5 maddesi).
11. **Sızıntı notu:** endeks etiket kullanmaz, bu adımda sızıntı yoktur. Kendi hücre POI'lerinin sayıma dahil olması Adım 5.4'te (yerleşim modeli) ele alınacak; rapora not düş.

## Araçlar ve testler
- `tools/endeks.py` (saf: profil→sütun çözümü, kümeleşme dönüşümü, endeks, duyarlılık yardımcıları) ve `tools/endeks_calistir.py` (`--sehir` zorunlu, `--is-turu` isteğe bağlı/hepsi). Mevcut `tools/skor.py` ve `tools/siralama.py` fonksiyonlarını yeniden kullan; kopyalama.
- Testler önce: `tests/test_endeks.py` (sütun çözümü, kümeleşme dönüşümü tepe noktası, eksi işaret, ağırlık toplamı ≠ 1'de hata, durum "öneri" olan profilde hata, küçük sahte veriyle endeks 0-100 aralığı, seed tekrar üretilebilirliği).
- `.venv/Scripts/python.exe -m pytest -q`: önceki 278 + yeni.

## Çıktılar
- `features/endeks_istanbul_<is_turu>.parquet` (market için `endeks_istanbul_market_<format>.parquet`): `h3`, `lat`, `lng`, `adm2_pcode`, normalize bileşenler, `endeks`, `sira`, `sira_p5`, `sira_p50`, `sira_p95`, `p_ilk10`, `p_ilk20`, `ayirt_edilemez`, `katki_*`. (git dışı)
- `models/endeks_ozet_istanbul.json`: kullanılan profil durumları, seed, deneme sayısı, T adayları ve seçilen başlangıç T, duyarlılık metrikleri.
- `reports/model-faz5-endeks.md` (rapor sözleşmesi) + histogram PNG'leri. Rapor her iş türü için ilk 20 tablosu içerir: sıra, sıra aralığı (p5–p95), ilçe adı (Türkçe yazımı `adm2_pcode`'dan, ASCII kaynak adı yanında olabilir), lat/lng, en büyük üç katkı. Her tablonun altına sınırlılık (vekil zayıflığı, kalibre edilmemiş ağırlıklar, kuş uçuşu mesafe, Overture kapsamı, varsayılan T).

## Kısıtlar
- Ağırlıkları DEĞİŞTİRME (karar 5, 11); yalnızca duyarlılıkla sına. Eşik T'yi kesinleştirme.
- Ciro/satış ifadesi yok; siyasi veri yok; OSM yok. `data/firma/` açılmaz; uzman anahtarları açılmaz.
- Mevcut veri/özellik/model dosyalarının üzerine yazma (Faz 2 `models/skor_*`, `features/firsat_skoru.parquet` dahil).
- Raporda mutlak yerel yol yazma. Git commit yok. Paket kurma yok.

## Başarı ölçütü
- Dört iş türü (market 3 format) için endeks dosyaları var; endeks aday kümesinde 0-100; sıra aralıkları ve `ayirt_edilemez` dolu.
- Bileşen-sütun eşlemesi kodla yapılmış ve raporda; kümeleşme dönüşümü testli.
- T adayları tablosu, geniş oynatma ve bileşen-çıkar duyarlılığı raporda.
- Histogramlar ve yoğunlaşma ölçüsü raporda; her ilk-20 tablosunda aralık ve sınırlılık var; "başarılı" denmiyor.
