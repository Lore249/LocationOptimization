# Hesaplama raporu: Faz 5, Adım 5.2a şehir parametresi

Ajan: hesaplama-ajani. Tarih: 2026-12-08. Görev dosyası: `tasks/faz5-sehir-parametresi.md`. Denetim: degerlendirici (bekliyor).

## Durum
Tamamlandı, denetim bekliyor. Kapsamdaki 8 araç `--sehir` zorunlu alıyor; İstanbul için yeni hat eski çıktılarla birebir aynı sonuç verdi (5 dosya, fark 0). Sakarya çalıştırılmadı. Kapı geçilmedi (kapıyı yalnızca kullanıcı geçirir).

## Girdi
- `tasks/faz5-sehir-parametresi.md`, `CLAUDE.md` kural 12, `tasks/kararlar-faz5.md`, `reports/envanter-faz5.md` Bölüm 3.
- Eşdeğerlik için mevcut çıktılar (yalnızca okundu): `data/islenmis/h3_istanbul.parquet`, `features/izokron_nufus.parquet`, `features/huff.parquet`, `features/h3_ozellikler.parquet`, `features/poi_market_haric.parquet`; ham girdiler `data/ham/{worldpop,overture,viirs}` İstanbul dosyaları. `data/firma/` açılmadı.

## Çıktı
Yeni dosyalar:
- `config/sehirler.json` (istanbul, sakarya)
- `tools/sehir.py` (yapılandırma okuma, bbox çözme, yol/ad üretimi, ortak `--sehir` argümanı, hata çıkışı)
- `tests/test_sehir.py` (15 test), `tests/test_sehir_calistiricilar.py` (30 test)
- `features/izokron_nufus_istanbul.parquet`, `features/huff_istanbul.parquet`, `features/h3_ozellikler_istanbul.parquet`, `features/poi_market_haric_istanbul.parquet`

Değişen dosyalar: `tools/nufus_cek.py`, `tools/poi_cek.py`, `tools/viirs_cek.py`, `tools/h3_indirge.py`, `tools/izokron_piksel_calistir.py`, `tools/huff_calistir.py`, `tools/ozellik_calistir.py`, `tools/poi_market_haric_calistir.py`.

Mevcut şehirsiz `features/*.parquet` ve `data/` altındaki hiçbir dosya silinmedi, taşınmadı, üzerine yazılmadı (aşağıda SHA-256 kanıtı).

## Ne yapıldı
Sıra: önce testler yazıldı (arayüzü tanımlayacak şekilde, kod yokken), sonra `sehir.py` ve araçlar; testler geçti.

1. **`config/sehirler.json`**: istanbul (adm1 TUR034, dikdortgen, bbox [28.5, 40.8, 29.5, 41.3], kaynak notu Faz 1 / `tools/h3_indirge.py:154`) ve sakarya (TUR054, ilce_birlesimi, bbox null). Sayılar yalnızca eski koddan taşındı. bbox sırası: batı güney doğu kuzey.
2. **`tools/sehir.py`**: adlar ve yollar tek yerde üretilir (`nufus_tif`, `places_parquet`, `marketler_parquet`, `viirs_tif`, `h3_tablo`, `ozellik`). Şehir anahtarı `^[a-z0-9_]+$` olmak zorunda (dosya adına girdiği için). Bilinmeyen şehir, geçersiz ad, null bbox, geçersiz bbox sırası `SehirHatasi` verir; CLI bunu `HATA: ...` ile çıkış kodu 2'ye çevirir. `--sehir` eksikse argparse da kod 2 verir.
3. **Veri çekme araçları** (`nufus_cek`, `poi_cek`, `viirs_cek`): `cli(argv)` eklendi; `--sehir` zorunlu, `--bbox` verilmezse yapılandırmadan okunur, null ise ağ çağrısından önce kod 2 ile durur. Çıktı adları `sehir.py`'den (`nufus_cek.hedef_yolu`, `poi_cek.cikti_yollari`, `viirs_cek.tif_yolu` ağsız test edilebilir). `viirs_cek`'e `--tif-otomatik` eklendi (GeoTIFF'i şehirli standart yola yazar).
4. **`h3_indirge`**: sabit bbox varsayılanı (eski `:154`) kaldırıldı. `--nufus/--poi/--market` verilmezse standart şehirli adlardan gelir; `--cikti` verilmezse `data/islenmis/h3_<sehir>.parquet`. Davranış eklemesi: varsayılan çıktı yolu zaten varsa `--ustune-yaz` olmadan kod 2 ile durur (mevcut `h3_istanbul.parquet` kazara ezilmesin). Açıkça verilen `--cikti` eskisi gibi yazılır.
5. **Çalıştırıcılar** (`izokron_piksel`, `huff`, `ozellik`, `poi_market_haric`): `main(..., sehir, ...)` + `cli(argv)`; girdi yolları ve çıktı yolları `sehir.py`'den; girdi eksikse eksiklerin tamamını sayan `FileNotFoundError`. Çıktılar `features/<ad>_<sehir>.parquet`. Zincir sırası: `huff_calistir` (izokron_nufus_<sehir> hücre tabanlı + huff_<sehir>) → `izokron_piksel_calistir` (izokron_nufus_<sehir>'i piksel tabanlıyla günceller, eski sütunları `*_hucre` olarak saklar) → `ozellik_calistir` → `poi_market_haric_calistir`. Bu çalıştırıcılar bbox kullanmaz; yalnızca şehrin tanımlı olduğunu denetler (Sakarya bbox'ı null olsa da şehir bilinir; bbox gerektiren araçlar yukarıdaki üç veri çekme aracı ve h3_indirge).
6. **Sabit sürüm/yıl argümana taşındı** (varsayılan olarak bile argüman):

| Eski sabit | Eski yer | Yeni |
|---|---|---|
| `2026-11-18` (Overture) | `huff_calistir.py:24`, `ozellik_calistir.py:23-24`, `poi_market_haric_calistir.py:19,21` dosya adlarında | `--overture-surum` (varsayılan `sehir.VARSAYILAN_OVERTURE_SURUM = "2026-11-18.0"`) |
| `2026-11-18.0` | `poi_cek.py:335` | `--surum` varsayılanı artık `sehir.VARSAYILAN_OVERTURE_SURUM` |
| `2025` (WorldPop) | `izokron_piksel_calistir.py:19` dosya adında | `--worldpop-yil` (varsayılan `sehir.VARSAYILAN_WORLDPOP_YIL = 2025`) |
| `2025` | `nufus_cek.url_olustur(yil=2025)`, `--yil` varsayılanı | `sehir.VARSAYILAN_WORLDPOP_YIL` |

Parametre seçimi: yeni bir model parametresi (Huff alfa, izokron süresi, d_max vb.) seçilmedi veya değiştirilmedi; hepsi eski kodla aynı (alfa 1,5/1,8/2,0; 5 ve 10 dk; hız 80 m/dk, dolaşım 1,3: **kalibre edilmedi**, eski kayıtlardaki durum aynen sürüyor). Overture sürümü ve WorldPop yılı varsayılanları Faz 1'de indirilen İstanbul verisinin sürümüdür; başka şehir için ayrıca doğrulanmadı.

Ağ gerektiren indirmeler (nufus_cek, poi_cek, viirs_cek) çalıştırılmadı; yalnızca yol/ad üretimi ve hata yolu test edildi.

## Doğrulama

### Eşdeğerlik tablosu (İstanbul; `--sehir istanbul`)
Değişiklikten önce 5 çıktının özeti (satır, sütun, dtype, `hash_pandas_object` toplamı, sütun toplamları) alındı; sonra yeni hat çalıştırıldı. `h3_indirge` çıktısı geçici yola yazıldı (mevcut dosya ezilmedi). Ölçüt: aynı satırlar, sütunlar, dtype, h3 sırası; sayısal değerler `numpy.array_equal` ile birebir; `DataFrame.equals`; ayrıca yeni çıktının hash toplamı önceden alınan özetle eşit.

| Dosya (eski) | Yeni dosya | Eski satır | Yeni satır | Sütun/dtype/h3 sırası | DataFrame.equals | Birebir (maks. fark) | Hash = önceki özet | Eşit mi / not |
|---|---|---|---|---|---|---|---|---|
| `data/islenmis/h3_istanbul.parquet` (25 sütun) | geçici yol (scratchpad) `h3_istanbul_yeni.parquet` | 40132 | 40132 | aynı | evet | evet (0,0) | evet | EŞİT; ışık dahil (`--isik viirs_2025_istanbul_bbox.tif`) |
| `features/izokron_nufus.parquet` (7 sütun) | `features/izokron_nufus_istanbul.parquet` | 40132 | 40132 | aynı | evet | evet (0,0) | evet | EŞİT; huff_calistir sonra piksel_calistir zinciriyle |
| `features/huff.parquet` (24 sütun) | `features/huff_istanbul.parquet` | 40132 | 40132 | aynı | evet | evet (0,0) | evet | EŞİT |
| `features/h3_ozellikler.parquet` (20 sütun) | `features/h3_ozellikler_istanbul.parquet` | 40132 | 40132 | aynı | evet | evet (0,0) | evet | EŞİT |
| `features/poi_market_haric.parquet` (6 sütun) | `features/poi_market_haric_istanbul.parquet` | 40132 | 40132 | aynı | evet | evet (0,0) | evet | EŞİT |

Açıklanamayan fark yok; satır sırası farkı da yok. h3_indirge özeti: nüfus kaynak = tablo toplamı 16.423.820,92 (göreli fark %0), POI 432.226 = 432.226, market 9.615 = 9.615, ışık NaN hücre 0.

Hat sağlamaları (çalıştırıcı çıktılarından): hücre sayısı girdiyle aynı (40.132); `h3` benzersiz ve sırası girdiyle aynı; NaN 0; negatif 0; `poi_market_haric <= poi_10dk` ihlali 0, `gida_haric <= market_haric` ihlali 0; büyük yarıçap kontrolü beklenen toplamları verdi (422.580 ve 419.168). Birim: yarıçaplar metre (615,38 m = 10 dk), kilometre kullanılmadı. Huff olasılık kontrolü (eski kodun kendi sağlaması, özet JSON'u geçici dizinde): satır olasılık toplamı sapması en çok 8,9e-16 (1'e eşit sayılır), `pay_` ve `cekim_` sütunlarında negatif 0, NaN 0, 1'in üstünde pay 0; izokron monotonluk ihlali (10 dk < 5 dk) 0, negatif 0, NaN 0. Yeni test de payları [0,1] aralığında doğrular.

### Eski dosyalara dokunulmadığının kanıtı
Değişiklikten önce ve sonra `features/*.parquet`, `data/islenmis/*.parquet`, `data/ham/overture/*`, `data/ham/viirs/*`, `data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif` (10 dosya) SHA-256 ile karşılaştırıldı: değişen veya silinen dosya 0; yeni dosya yalnızca 4 `*_istanbul.parquet`.

### pytest
`.venv/Scripts/python.exe -m pytest -q` sonucu: **219 passed** (önceki 174 + 45 yeni; 15 test_sehir, 30 test_sehir_calistiricilar). Başarısız 0, atlanan 0.
Yeni testlerin kapsadığı: yapılandırma okuma, bilinmeyen/geçersiz şehir, null bbox hatası, bbox sıra denetimi, İstanbul için mevcut ad ve yollarla birebir aynılık (dosyaların diskte var olması dahil), her 8 araç için `--sehir` zorunluluğu (kod 2), bilinmeyen şehirde kod 2, null bbox'ta kod 2 ve "bbox" mesajı (ağ çağrısı olmadan), `h3_indirge` uçtan uca (yapılandırmadan bbox) ve mevcut çıktıyı ezmeme, sahte küçük veriyle huff, izokron_piksel, ozellik, poi_market_haric zincirinin şehirli adlara yazması (yalnızca şehirli adlar oluşur, şehirsiz ad oluşmaz), sürüm/yıl argümanının dosya adına yansıması.

### Kalan sabit yazılı yerler (grep)
Kapsamdaki 8 araç ve `sehir.py` için `grep -n -i "istanbul\|28\.5\|2026-11-18\|2025"`: kod satırlarında İstanbul bbox, ad veya yol kalmadı. Kalanlar:
- Yalnızca docstring kullanım örnekleri: `nufus_cek.py:4`, `poi_cek.py:9`, `viirs_cek.py:3`, `h3_indirge.py:4-6`, `izokron_piksel_calistir.py:2`, `huff_calistir.py:2`, `ozellik_calistir.py:2`, `poi_market_haric_calistir.py:2` (örnek komutlar).
- `tools/nufus_cek.py:16-17` WorldPop URL şablonu: ülke kodu `TUR` sabit (İstanbul değil, Türkiye; iki hedef şehir de Türkiye'de). Başka ülke için ayrı iş.
- `tools/nufus_cek.py:1-2`, `poi_cek.py:2`: veri kaynağı sürüm açıklaması (yorum).
- `tools/sehir.py:17-18` varsayılan sürüm ve yıl (bilinçli, tek yer), `:4-5` docstring.

**Kural 12 istisnası: eski betik, yeni sistemde kullanılmaz** (görev gereği dokunulmadı):
- `tools/skor_calistir.py:40,59,135` (`features/h3_ozellikler.parquet`, `huff.parquet`, `firsat_skoru.parquet`; şehirsiz)
- `tools/dogrulama_calistir.py:30-32,51,56` (`h3_istanbul.parquet`, şehirsiz features)
- `tools/dogrulama_rapor.py` (`models/dogrulama.json` girdisi; şehir adı yok)
- `tools/uzman_calistir.py:88`, `uzman_duzeltme2_tani.py:34`, `uzman_uyum_calistir.py:20-21` (şehirsiz `features/*.parquet`; `uzman*.py` ailesi markete özgü)
- `tools/rapor_sayi_kontrol.py:24,430` (`reports/` ve `features/` dizinlerini tarar)

Şehir adı içermeyen saf kitaplıklar (`mesafe`, `izokron`, `huff`, `huff_aday`, `siralama`, `skor`, `dogrulama`, `harita`, `poi_market_haric`) için `grep -i istanbul` sonucu boş.

## Bilinmeyenler
1. **Sakarya hiç çalıştırılmadı.** bbox null; Adım 5.2b'de sınır dosyasından üretilecek. Üretilen bbox `config/sehirler.json`'a yazıldığında Sakarya için sahte veri dışında gerçek uçtan uca deneme yapılmadı. `alan_turu: ilce_birlesimi` alanı şu an yalnızca doğrulanıyor, kodda başka işlevi yok.
2. **Dosya adındaki "_bbox" soneki** Sakarya (ilçe birleşimi) için yanıltıcı olabilir; ad kalıbı görev tasarımına uygun olarak korundu. Karar sizde/yöneticide.
3. **`viirs_cek.py` hâlâ iskelet** (Earth Engine hesabı gerekir); gerçek çalıştırma denenmedi. `--tif-otomatik` yalnızca ağsız test edildi. İstanbul'daki mevcut ışık dosyası bu araçla mı üretildi, bilinmiyor.
4. **`features/` içinde artık hem şehirsiz hem `_istanbul` kopyalar var** (içerik birebir aynı). `tools/rapor_sayi_kontrol.py` varsayılan olarak `features/` dizinini taradığı için ileride aynı sayıyı iki dosyada bulabilir; mevcut 174 test etkilenmedi, ama bu aracın yeni sistemde kullanımı Adım 5.3/5.4'te ele alınmalı. Yeni `*_istanbul.parquet` dosyaları git'te izlenmeyen (untracked) durumda; eklenip eklenmeyeceği kullanıcı/yönetici kararı (commit yapılmadı).
5. **Varsayılan overture sürümü/WorldPop yılı** hâlâ İstanbul indirmesinin değerleri; başka şehir için bu sürümün uygun olup olmadığı doğrulanmadı.
6. `h3_indirge` için eklenen "varsayılan çıktı mevcutsa durur" kuralı eski davranışa göre yeni bir kısıt (yalnızca `--cikti` verilmediğinde). Eski komut satırları (`--cikti` açık) çalışmaya devam eder, ancak `--sehir` artık zorunlu olduğundan eski çağrılar eksiksiz bu argümanı eklemelidir.
7. Eski özet JSON'ları (huff, izokron, ozellik) ve eşdeğerlik karşılaştırma betikleri proje dışındaki geçici dizinde (scratchpad) tutuldu, projeye eklenmedi; tablodaki sonuçlar bu çalıştırmanın çıktısıdır. Yeniden üretmek için yukarıdaki zincir komutları yeterlidir.
