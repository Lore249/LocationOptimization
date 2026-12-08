# Faz 5 — Adım 5.2a: şehir parametresi

Ajan: hesaplama-ajani. Denetim: degerlendirici. Tarih: 2026-12-08.
Dayanak: `CLAUDE.md` kural 12 ("Her araç ve veri katmanı şehir parametresi alır; şehre özel sabit kodlama yapma"), `tasks/kararlar-faz5.md` (karar 3, 6), `reports/envanter-faz5.md` Bölüm 3 (sabit yazılı yerlerin listesi), `reports/rapor4.md` Adım 5.2 madde 1.

## Amaç
Veri hattı araçlarındaki İstanbul'a sabit bbox, dosya adı ve yolları kaldırıp şehir parametresine çevirmek; İstanbul için çıktıların değişmediğini kodla göstermek. Sakarya bu adımda ÇALIŞTIRILMAZ.

## Kapsam (değişecek dosyalar)
- Yeni: `config/sehirler.json`, `tools/sehir.py` (yapılandırmayı okuyan ve yol üreten yardımcı), testleri.
- Değişecek: `tools/nufus_cek.py`, `tools/poi_cek.py`, `tools/viirs_cek.py`, `tools/h3_indirge.py`, `tools/izokron_piksel_calistir.py`, `tools/huff_calistir.py`, `tools/ozellik_calistir.py`, `tools/poi_market_haric_calistir.py`.
- Kapsam DIŞI (dokunma): `tools/skor_calistir.py`, `tools/dogrulama_calistir.py`, `tools/dogrulama_rapor.py`, `tools/uzman*.py`, `tools/rapor_sayi_kontrol.py`. Bunlar Faz 2-4'ün market betikleridir; yeni sistemde Adım 5.3/5.4'te yazılacak çalıştırıcılar yerlerini alır. Raporda bu dosyaları "kural 12 istisnası: eski betik, yeni sistemde kullanılmaz" diye listele.

## Tasarım
1. **`config/sehirler.json`** (sayıları buraya yalnızca mevcut koddan/kayıtlardan taşı, uydurma):
   ```json
   {
     "istanbul": {"ad": "İstanbul", "adm1_pcode": "TUR034", "alan_turu": "dikdortgen",
                  "bbox": [28.5, 40.8, 29.5, 41.3], "bbox_kaynagi": "Faz 1 (tools/h3_indirge.py:154, data/KUNYE.md)"},
     "sakarya":  {"ad": "Sakarya", "adm1_pcode": "TUR054", "alan_turu": "ilce_birlesimi",
                  "bbox": null, "bbox_kaynagi": "Adım 5.2b'de sınır dosyasından kodla üretilecek"}
   }
   ```
   bbox sırası: batı güney doğu kuzey.
2. **Komut satırı:** değişen her araç `--sehir` argümanı alır (zorunlu). bbox `--bbox` verilmezse `config/sehirler.json`'dan okunur; şehrin bbox'ı `null` ise açık hata ile durur (çıkış kodu 2). `tools/h3_indirge.py:154`'teki sabit varsayılan bbox kaldırılır.
3. **Dosya adlandırma** (`tools/sehir.py` tek yerde üretir):
   - Ham: `data/ham/worldpop/tur_pop_{yil}_100m_{sehir}_bbox.tif`, `data/ham/overture/places_{sehir}_bbox_{surum_tarih}.parquet`, `data/ham/overture/marketler_{sehir}_bbox_{surum_tarih}.parquet`, `data/ham/viirs/viirs_{yil}_{sehir}_bbox.tif` (mevcut İstanbul adlarıyla aynı kalıp; İstanbul için ad değişmez).
   - İşlenmiş: `data/islenmis/h3_{sehir}.parquet` (İstanbul için mevcut adla aynı).
   - Özellikler: `features/{ad}_{sehir}.parquet` (ör. `features/izokron_nufus_istanbul.parquet`, `features/huff_istanbul.parquet`, `features/h3_ozellikler_istanbul.parquet`, `features/poi_market_haric_istanbul.parquet`).
   - **Mevcut şehirsiz `features/*.parquet` dosyalarına DOKUNMA** (silme, üzerine yazma, taşıma yok): Faz 2-4 raporları bu yollara atıf yapıyor. Yeni çalıştırma şehirli adlara yazar.
4. **Overture sürümü ve WorldPop yılı** argüman olarak kalır; çalıştırıcıların içindeki sabit `2026-11-18` ve `2025` değerleri argümana (varsayılan değer olarak bile olsa) taşınır ve raporda listelenir.

## Eşdeğerlik kontrolü (zorunlu)
1. Değişiklikten ÖNCE: mevcut çıktıların (`data/islenmis/h3_istanbul.parquet`, `features/izokron_nufus.parquet`, `features/huff.parquet`, `features/h3_ozellikler.parquet`, `features/poi_market_haric.parquet`) satır sayısı, sütun listesi ve içerik özetini (ör. sütun başına toplam veya `pandas.util.hash_pandas_object` toplamı) bir JSON'a yaz (proje dışında geçici dizinde veya raporda).
2. Değişiklikten SONRA: İstanbul için yeni hattı çalıştır (`--sehir istanbul`): `h3_indirge` çıktısını geçici bir yola yazıp mevcut `h3_istanbul.parquet` ile karşılaştır (mevcut dosyanın üzerine yazma); ardından izokron, huff, ozellik ve poi_market_haric çalıştırıcılarını çalıştırıp `features/*_istanbul.parquet` üret ve eski şehirsiz dosyalarla karşılaştır.
3. Ölçüt: aynı satırlar, aynı sütunlar, sayısal değerler birebir aynı (float için `numpy.allclose(rtol=0, atol=0)` veya `DataFrame.equals`; fark varsa nedenini açıkla, örn. satır sırası). Fark açıklanamazsa dur ve raporla.
4. Ağ gerektiren indirmeleri (nufus_cek, poi_cek, viirs_cek) YENİDEN ÇALIŞTIRMA; bu araçlarda yalnızca yol/ad üretimini test et (ağ çağrısı olmadan).

## Testler
- `tests/test_sehir.py`: yapılandırma okuma, bilinmeyen şehirde hata, bbox null iken hata, yol üretimi (İstanbul için mevcut adlarla birebir aynı olduğunu gösteren test dahil).
- Her değişen çalıştırıcı için en az bir test (ör. argüman ayrıştırma ve yol üretimi; küçük sahte veriyle uçtan uca çalışma mümkünse onu tercih et).
- Mevcut 174 test geçmeye devam etmeli. Testten önce yaz, sonra kodu değiştir (ajan kuralı).

## Çıktı
- Kod ve testler yukarıdaki kapsamda.
- Yeni dosyalar: `features/izokron_nufus_istanbul.parquet`, `features/huff_istanbul.parquet`, `features/h3_ozellikler_istanbul.parquet`, `features/poi_market_haric_istanbul.parquet`.
- Rapor: `reports/hesaplama-faz5-sehir-parametresi.md` (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama [eşdeğerlik tablosu: dosya / eski satır / yeni satır / eşit mi / not; pytest çıktısı], Bilinmeyenler). Kalan sabit yazılı yerleri (kapsam dışı dosyalar dahil) `grep` çıktısıyla listele.

## Kısıtlar
- `data/firma/` açılmaz. `reports/uzman-anahtar.md`, `models/uzman-*.json` açılmaz. Siyasi veri yok, ciro yok. OSM yok.
- Mevcut veri dosyalarını silme, taşıma veya üzerine yazma. Paket kurma/kaldırma yok.
- Python: `.venv/Scripts/python.exe` (`-m pytest -q` dahil).

## Başarı ölçütü
- Kapsamdaki araçlarda İstanbul'a sabit bbox/ad/yol kalmadı (grep ile gösterilmiş); hepsi `--sehir` alıyor.
- İstanbul için yeni çıktılar eski çıktılarla eşdeğer (tablo ile gösterilmiş).
- Tüm testler geçiyor (eski 174 + yeni).
