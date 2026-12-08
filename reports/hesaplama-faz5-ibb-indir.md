# Hesaplama raporu: Faz 5, Adım 5.2d-2 — İBB indirme aracı

Tarih: 2026-12-08. Ajan: hesaplama-ajani. Görev dosyası: `tasks/faz5-ibb-indir.md`. Dayanak: `tasks/kararlar-faz5.md` karar 18; `reports/veri-faz5-ibb-ve-lisans.md`.

## Durum
- Araç yazıldı ve testleri geçti: `tools/ibb_indir.py` (30 yeni test, ağ yok, sahte HTTP). Tüm paket: 266 geçti, 0 kaldı (önceki 236 + 30).
- Canlı duman testi yapıldı (yalnızca `package_show` + tek `datastore_search limit=5` çağrısı); üç veri seti için sonuçlar aşağıda.
- TAM İNDİRME YAPILMADI; `data/ham/ibb/` boş (bu görevde dosya yazılmadı). Hangi yaş/toplam veri setinin ve hangi yılların indirileceği hâlâ kullanıcı kararı bekliyor.
- Araç henüz bir kapı çıktısı değildir; `data/KUNYE.md` değiştirilmedi.

## Girdi
- Yerel girdi yok. Uzak: İBB Açık Veri Portalı CKAN API'si (`package_show`, `datastore_search`).
- Duman testi çıktıları proje dışı geçici klasöre yazıldı (aşağıda "Çıktı").

## Çıktı
- `tools/ibb_indir.py`: araç.
- `tests/test_ibb_indir.py`: testler (30).
- `reports/hesaplama-faz5-ibb-indir.md`: bu rapor.
- Duman testi çıktıları (`package_show_*.json`, `datastore_limit5_*.json`, `ozet.json`): proje dışı geçici klasörde; projeye alınmadı. 5 örnek kayıt yalnızca orada durur ve bu rapora yazılmadı.

## Ne yapıldı
### Araç tasarımı
- Meta veri: CKAN `package_show` ile kaynak kimliği, ad, URL, biçim, boyut, `datastore_active`, lisans kimliği/adı/URL'si.
- Argümanlar: `--veri-seti`, `--kaynak-filtre`, `--yontem {datastore,dosya}`, `--cikti-dizin` (varsayılan `data/ham/ibb`), `--sayfa-boyutu` (varsayılan 10000), `--deneme` (5), `--zaman-asimi` (60 sn). Ek olarak `--taban-url` ve `--duman <dizin>` (indirme yapmaz; yalnızca meta + limit=5).
- Kaynak filtresi: boşlukla ayrılmış sözcüklerin hepsi kaynak adında veya biçiminde geçmeli; büyük/küçük harf ve Türkçe karakter duyarsız. Eşleşme yoksa hata. Filtre verilmezse veri setinin TÜM kaynakları indirilir (dikkat).
- `datastore` yöntemi:
  1. `limit=0` ile güncel `total` ve alan listesi alınır.
  2. Sayfalar `limit/offset` ile istenir, `sort=_id asc` ile kararlı sıra. Her sayfa ayrı dosya olarak `<cikti>/.parcalar/<kaynak_id>/s<sayfaboyutu>_<offset>.json` altına yazılır (önce `.tmp`, sonra yeniden adlandırma).
  3. Yeniden çalıştırmada bir sayfa dosyası yalnızca şu koşullarla atlanır: JSON geçerli, offset ve alan listesi aynı, kayıt sayısı beklenen kadar ve içindeki `total` güncel API `total` değeriyle aynı. Veri seti güncellenmişse eski sayfalar atlanmaz, yeniden indirilir.
  4. Sayfa kayıt sayısı beklenenden farklıysa (kısa sayfa) geçici hata sayılıp yeniden denenir; denemeler tükenirse hata. Sayfalar arasında API `total` değişirse hata (baştan çalıştırın).
  5. Birleştirme: tek CSV (UTF-8, `\n`, API alan sırası, hiçbir sütun dönüştürülmez), `_id` yinelenirse hata, satır sayısı API `total` ile aynı olmalı, değilse hata ve birleşik dosya bırakılmaz.
- `dosya` yöntemi: kaynak URL'sinden akışla indirme; her deneme baştan (byte range yok varsayımı); zaman aşımı + üstel bekleme (2, 4, 8 … en çok 60 sn). Bitişte alınan bayt = meta veri boyutu ve (varsa) Content-Length olmalı; uyuşmazlık geçici hata sayılır, denemeler tükenirse hata. Meta veride boyut yoksa uyarı üretilir ve MANIFEST'e yazılır. Yarım `.part` dosyası hatada silinir (yalnızca aracın kendi geçici dosyası).
- Yeniden deneme kuralı: bağlantı/zaman aşımı/kesilme, HTTP 5xx ve 429, bozuk JSON, kısa sayfa, boyut uyuşmazlığı geçicidir; diğer HTTP 4xx ve CKAN `success=false` kalıcıdır (yeniden denenmez).
- Varsayılan yöntem: `datastore_active` doğru VE biçim tablosal (CSV/TSV/XLS/XLSX) ise `datastore`, aksi halde `dosya`. Görev dosyasındaki kuraldan sapma: yalnızca `datastore_active` değil, biçim de bakılır. Gerekçe: duman testinde GeoJSON kaynağının `datastore_active` değeri doğru ama datastore toplamı 0 çıktı; datastore'dan alınsaydı boş dosya üretilecekti. GeoJSON (146 KB) `dosya` yöntemine düşer.
- Dosya adı kaynak adından üretilir (`<ad-slug>_<kaynak_id ilk 8>.<uzantı>`); sabit ad yok.
- `MANIFEST.json` (`<cikti>/`): her kayıtta veri seti, kaynak id/ad, yöntem, kullanılan URL, kaynak dosya URL'si, indirme zamanı (UTC), dosya adı (göreli), `boyut_bayt`, `sha256`, meta boyut, lisans kimliği/adı/URL'si; `datastore` için `satir_sayisi`, `api_total`, sayfa sayıları; `dosya` için uyarılar. Aynı (veri seti, kaynak) yeniden indirilirse kayıt güncellenir, diğerleri korunur. Mutlak yerel yol yazılmaz.
- HTTP istemcisi: genel ad "ibb-indir/1.0", `Accept-Encoding: identity`; kişisel veya kuruma ait bilgi gönderilmez.
- Kişisel veri: araç sütunları değiştirmez, yalnızca ham kaydı yazar. Duman testindeki alan listelerini kontrol ettim: yalnızca tarih, hat, istasyon, ilçe, koordinat ve sayaç alanları var; kişi tanımlayıcı alan görülmedi. (Yalnızca alan adlarına ve 5 örnek kaydın yapısına baktım; tüm veri incelenmedi.)

### Canlı duman testi (2026-12-08; yalnızca `package_show` + `datastore_search limit=5`)
Üç veri seti için lisans hepsinde: `ibb-license`, "Istanbul Metropolitan Municipality Open Data License", https://data.ibb.gov.tr/license (atıf şartlı, ticari kullanıma açık; ayrıntı `reports/veri-faz5-ibb-ve-lisans.md`).

| Veri seti | Kaynak sayısı | 2025 kaynağı (kimlik) | Biçim / meta boyut (bayt) | Datastore toplamı | Seçilen yöntem |
|---|---|---|---|---|---|
| `yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari` | 5 (2021 XLSX, 2022-2025 CSV) | `0307304a-458a-4a8c-8454-6946ad75a9d3` | CSV / 73.605.423 | 678.010 | datastore |
| `rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari` (toplam yolcu) | 5 (2021-2025, hepsi CSV) | `cce8e138-686a-4b8d-bac0-c2a0ab294a6e` | CSV / 14.214.417 | 135.783 | datastore |
| `rayli-sistem-istasyon-noktalari-verisi` (istasyon konumları) | 1 | `3dc8203f-3613-48a8-85e9-24fffb7821ad` | GeoJSON / 146.274 | 0 (datastore boş) | dosya |

Sütunlar (hepsi `text`; `_id` `int`):
- Yaş kırılımlı 2025 (13): `_id, transaction_year, transaction_month, transaction_day, line, station_name, station_number, age, town, longitude, latitude, passage_cnt, passanger_cnt`.
- Toplam yolcu 2025 (12): aynısı, `age` yok.
- İstasyon noktaları datastore tablosu (8, yalnızca öznitelik tablosu; geometri GeoJSON dosyasında): `_id, ISTASYON, PROJE_ADI, PROJE_ASAMA, HAT_TURU, MUDURLUK, X, Y`. Bu veri setinde `station_number` benzeri bir sütun görünmüyor; yolcu verisiyle eşleştirme anahtarı ayrı bir inceleme gerektirir.

Toplam yolcu veri setinin 2021-2024 boyutları (API): 79.472.289 / 11.399.980 / 11.111.744 / 100.664.164 bayt (2021-2024); 2024 dosyası 100,7 MB. Not: 2025 toplam kaynağı yaş kırılımlı olandan çok daha küçük (14,2 MB, 135.783 satır). Satır sayısının yaş kırılımlı sürümden kat kat az olması beklenir (yaş grubu satırları çoğaltıyor); yine de bu benim çıkarımımdır, doğrulamadım.

Yanıt süreleri (tek istek, limit=5): 0,15-0,45 sn; yanıt gövdesi ~2,6 KB.

### Tahmini indirme süresi (TAHMİN; tam indirme yapılmadı, ölçüm değil)
Dayanaklar: duman testinde 5 kaydın JSON gövdesinden kayıt başına ~334 bayt (CSV'de ~108 bayt/satır; JSON yaklaşık 3 kat şişirir). Hız için tek ölçüm benim değil, önceki raporun `datastore/dump` ölçümü: ~130 KB/s; dosya adresi için ~24 KB/s. `datastore_search` sayfa hızını ölçmedim (yalnızca limit=5 istendi), yukarıdaki 130 KB/s'in aynen geçerli olduğu varsayılmıştır.

| Kaynak | Kayıt | Tahmini JSON hacmi | Süre @130 KB/s | Süre @24 KB/s (kötü durum) | Sayfa (10000) |
|---|---|---|---|---|---|
| Yaş kırılımlı 2025 | 678.010 | ~226 MB | ~29 dk | ~157 dk | 68 |
| Toplam yolcu 2025 | 135.783 | ~45 MB | ~6 dk | ~31 dk | 14 |
| İstasyon GeoJSON (`dosya`) | - | 0,146 MB | saniyeler | ~6 sn | - |

Üstüne kesintilerde yeniden denemeler gelir; araç kaldığı yerden devam eder (sayfa dosyaları sayesinde). `.parcalar/` dizini JSON olarak yaklaşık aynı hacmi (yaş kırılımlı için ~226 MB) diskte tutar; araç bunları silmez (yıkıcı işlem yapmaz), birleştirme sonrası temizlik kullanıcı/yönetici kararıdır.

## Doğrulama
- pytest: `.venv/Scripts/python.exe -m pytest -q` sonuç: 266 geçti, 0 kaldı (236 mevcut + 30 yeni). Yeni testler önce yazıldı ve araç yokken toplama hatası verdi (kırmızı), araç yazıldıktan sonra geçti. Bir testin ilk sürümünde ham meta yerine ayrıştırılmış kaynak verilmediği için hata vardı; test düzeltildi (araç değişmedi).
- Kapsanan davranışlar: ayrıştırma ve lisans; filtre (Türkçe karakter katlama, AND, eşleşmeme hatası); varsayılan yöntem (CSV datastore, GeoJSON dosya, datastore kapalı dosya); üç sayfalı datastore indirme ve birleştirme (sütun sırası, satır sayısı, `sort`/`offset` parametreleri); geçici hata (bağlantı, 503) ve üstel bekleme artışı; kalıcı geçici hatada deneme sonunda hata; 4xx'in yeniden denenmemesi; devam (var olan sayfanın atlanması), bozuk sayfa dosyasının yeniden indirilmesi, veri güncellenince (`total` değişince) eski sayfaların atlanmaması; toplam uyuşmazlığı, kısa sayfa, sıfır kayıt hatası ve eksik birleşik dosya bırakılmaması; dosya yönteminde kesilen bağlantıda yeniden deneme, sessiz eksik gövde, boyut uyuşmazlığı hatası (`.part` kalmaz), meta boyutu yokken uyarı; SHA-256; MANIFEST yazımı/güncellemesi ve mutlak yol içermemesi; duman fonksiyonunun yalnızca tek limit=5 isteği yapması; komut satırı (sabit dosya adı yok, hata kodu).
- Sağlama (araç içi): her indirmede satır sayısı = API `total`, `_id` tekilliği, boyut = meta boyut/Content-Length, SHA-256 MANIFEST'te. Birim: boyutlar bayt, süre saniye; kilometre/metre kullanılmadı. Negatif değer üreten hesap yok. Olasılık hesabı yok (uygulanamaz).
- Duman testi: yukarıdaki tabloda; HTTP istekleri başarılı (exit 0), `sort=_id asc` parametresi sunucu tarafından kabul edildi (hata dönmedi). Kaynak sayıları ve 2025 datastore toplamları (678.010) önceki raporla ve değerlendirici denetimiyle aynı.
- `git status`: bu görevden yeni dosyalar yalnızca `tools/ibb_indir.py`, `tests/test_ibb_indir.py` ve bu rapor; `data/ham/ibb/` boş; `data/firma/` açılmadı; commit yapılmadı. (`data/KUNYE.md` ve `reports/veri-faz5-sakarya-poi.md` başka ajanın işi; dokunulmadı.)

## Bilinmeyenler ve riskler
- `datastore_search` için sayfa boyutu üst sınırı: varsayılan 10000 seçildi (CKAN'ın yaygın üst sınırı olan 32000'in altında; kalibre edilmedi). Bu sunucuda 10000'lik bir sayfanın çalıştığını canlı denemedim (görev yalnızca limit=5 izin veriyordu). Sunucu reddederse (4xx) araç kalıcı hata verir; `--sayfa-boyutu 5000` ile denenmeli.
- Gerçek `datastore_search` hızı ölçülmedi; süre tahminleri önceki raporun dump ölçümünden (130 KB/s) ve 5 kayıttan çıkan kayıt boyutundan türetildi. Gerçek süre ve sunucunun kesinti sıklığı bilinmiyor; sayfalama kayıtlar arası `_id` sırasına dayanıyor, indirme sırasında veri güncellenirse araç `total` değişimini yakalar ama aynı `total` ile içerik değişimini yakalayamaz.
- Datastore CSV'si ile resmî dosya (`.csv`) bayt bayt aynı olmayabilir (başlık/ayraç/tırnak/ondalık biçimi, `_id` sütunu). Araç CSV'yi kendisi üretir; `_id` dahil. Meta veri boyutu (ör. 73.605.423 bayt) ile üretilen CSV boyutu karşılaştırılmaz; denetim satır sayısı üzerinden yapılır. Resmî dosyayla içerik eşitliği doğrulanmadı.
- `dosya` yönteminde meta veri boyutu bayatsa (güncellenmemişse) sağlam bir indirme bile boyut hatasıyla reddedilir; bu durumda hata iletisi alınan boyutu gösterir. Boyut denetimini atlama seçeneği bilerek eklenmedi (görev kapsamı dışı).
- Toplam yolcu veri seti ile yaş kırılımlı veri setinin hangisinin kullanılacağı kullanıcı kararı bekliyor (değerlendirici notu). Toplam veri seti 2024 için 100,7 MB; 2025 için yalnızca 14,2 MB ve 135.783 satır. İkisinin kapsam ve günlük satır tanımı karşılaştırılmadı.
- GeoJSON verisinde istasyon kimliği (`station_number` karşılığı) olup olmadığı bilinmiyor: yalnızca datastore tablosunun 8 sütunu görüldü (`ISTASYON`, `X`, `Y` dahil), GeoJSON özellikleri incelenmedi. Eşleştirme anahtarı indirme sonrasında ayrı incelenmeli.
- Duman testinde yalnızca 2025 kaynakları ve sınırlı alan listeleri görüldü; 2021-2024 kaynaklarının datastore toplamları bu görevde sorgulanmadı. Filtresiz çalıştırma tüm yılları indirir (yaş kırılımlı için ~261 MB dosya boyutu, JSON olarak çok daha fazla); `--kaynak-filtre 2025` verilmeli.
- Gerçek ağda uçtan uca (`dosya` yöntemi dahil) çalıştırma denenmedi; ağ davranışı testlerde sahte oturumla taklit edildi.
- İBB lisansı atıf istiyor; `ATTRIBUTION.md` işi yöneticidedir.
