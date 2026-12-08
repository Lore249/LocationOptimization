# Faz 5 — Adım 5.3a: kategori özellikleri ve aday kümesi (İstanbul)

Ajan: hesaplama-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Dayanak: `models/profiller/*.json` (bileşenlerin `tanim` alanları), `tasks/kararlar-faz5.md` (karar 3, 16, 21), `CLAUDE.md` kural 12.

## Amaç
Adım 5.3b'deki endeks hesabının ihtiyaç duyduğu, şu an olmayan ("uretilecek") özellikleri hücre başına üretmek ve aday kümesini işaretlemek. Endeks/skor HESAPLANMAZ.

## Girdiler
- `data/islenmis/h3_istanbul.parquet` (`h3`, `lat`, `lng`, `nufus`, `poi_toplam`).
- `data/islenmis/hucre_ilce_istanbul.parquet` (`h3`, `adm2_pcode`, `ilcesiz`).
- `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` (`taxonomy.primary`, `geometry`).
- `models/profiller/*.json`.
- Araçlar: `tools/izokron.py` (`yurume_esigi_m`, `yaricap_toplami`), `tools/sehir.py`.

## Yapılacaklar
1. **Kategori grupları:** dört profilin `bilesenler` listesinde `veri_durumu == "uretilecek"` olan her bileşenin `tanim`ındaki `taxonomy.primary` kümesini kodla çıkar (elle kopyalama yok; JSON'dan oku). Aynı küme birden çok profilde geçiyorsa bir kez üret. Sütun adı: `kat10_<is_turu>_<bilesen_ad>` (ör. `kat10_kafe_restoran_kumelesme`). Kümeleri ve sütun adlarını rapora tablo olarak yaz.
2. **Sayım:** her H3 res 9 hücre merkezinin 10 dk yürüme eşiği (`yurume_esigi_m(10)`; Faz 2 ile aynı hız ve dolaşım katsayısı) içindeki ilgili POI sayısı (`yaricap_toplami`, kuş uçuşu). Hücrenin kendi POI'leri dahildir (mevcut `poi_10dk` ile tutarlı; yerleşim modelinde sızıntı ayrı ele alınacak). **Kocaeli ve ilçesiz hücreler de dahil** tüm 40.132 hücre için hesapla ve tüm POI'leri say (karar 21: talep/rakip tarafında kalır).
3. **Aday işareti (karar 16, 21):** `aday_f5 = (adm2_pcode il içi, yani ilcesiz == False) ve (nufus > 0 veya poi_toplam > 0)`. Gerekçe (yönetici tercihi): market dışı türler (ofis, yazılım) yerleşik nüfusu az hücrelerde de olabilir; boş arazi ve deniz hücreleri dışarıda kalır. Faz 2'deki `aday` (nüfus > 0) ile farkı (sayı ve ilçe dağılımı) rapora yaz.
4. **Araç:** `tools/kategori_ozellik.py` (saf fonksiyonlar: profilden küme çıkarma, sayım) ve `tools/kategori_ozellik_calistir.py` (`--sehir` zorunlu; yollar `tools/sehir.py`'den). Testler önce: `tests/test_kategori_ozellik.py` (profil ayrıştırma, küçük sahte noktalarla yarıçap sayımı, aday kuralı, bilinmeyen kategori uyarısı).
5. **Çıktı:** `features/kategori_10dk_istanbul.parquet`: `h3`, `lat`, `lng`, `adm2_pcode`, `aday_f5`, tüm `kat10_*` sütunları. (`features/*.parquet` git dışıdır.)

## Doğrulama (rapora komut ve çıktı)
- Satır = 40.132; `aday_f5` sayısı; Faz 2 `aday` ile çapraz tablo.
- Her `kat10_*` sütunu için: toplam, sıfır oranı, min/ortalama/maks; sağlama: bir sütunun hücre toplamı / (o kategorideki POI sayısı) oranı makul mü (her POI yaklaşık eşik dairesindeki hücre sayısı kadar sayılır) — yalnızca gözlem olarak yaz.
- Bir kategori grubunu bağımsız yöntemle (ör. sklearn BallTree haversine ile doğrudan sorgu) 100 rastgele hücrede yeniden say ve eşleşmeyi göster (seed sabit).
- `pytest -q` (önceki testler + yeni).

## Kısıtlar
- Mevcut veri ve özellik dosyalarını değiştirme. Endeks/skor hesaplama yok. OSM yok, siyasi veri yok, ciro yok. `data/firma/` açılmaz; uzman anahtarları açılmaz.
- Raporda mutlak yerel yol yazma. Git commit yok. Paket kurma yok.

## Çıktı raporu
`reports/hesaplama-faz5-kategori-ozellik.md` (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler).

## Başarı ölçütü
- Profillerdeki tüm "uretilecek" kategori bileşenleri için sütun var; kümeler JSON'dan okunmuş.
- Bağımsız yeniden sayım eşleşiyor; testler geçiyor.
- Aday kuralı karar 16/21'e uygun, Faz 2 adayıyla farkı raporlanmış.
