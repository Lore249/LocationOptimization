Karar: KABUL

# Değerlendirme: Faz 6.4-D (rakip süzgeci incelemesi ve kart çelişkisi düzeltmesi)

Tarih: 2026-12-22. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz6-rakip-suzgeci.md` (sonundaki yönetici kararı dahil). Kullanıcı kararı: `tasks/kararlar-faz5.md` karar 61. Ajan raporu: `reports/model-faz6-rakip-suzgeci.md`; geçerli bölüm "İstanbul düzeltmesi".
Ajanın anlatımı esas alınmadı. Bütün sayılar kendi betiklerimle yeniden üretildi. Betikler ve çıktılar `gecici/degerlendirme-rakip-suzgeci/` altında (liste en sonda). Hiçbir proje dosyası düzenlenmedi; mutasyonlar yalnızca test oturumunun belleğinde yapıldı.

## 1. A incelemesi

**A.1, bağımsız yeniden hesap** (`denetim_a.py`: `bolge_birlestir.sorgu` doğrudan çağrıldı; eşik ayrıca `numpy.percentile` ile hesaplandı ve elenen sayısı `rakip_degeri > eşik` ile sayıldı):

| şehir / iş türü / seçenek | eşik (numpy = araç) | elenen (araç = numpy) | ilk 3 / 10 / 20'den değişen | rapor |
|---|---|---|---|---|
| İstanbul market Orta | 18 | 240 | 0 / 1 / 4 | aynı |
| İstanbul market Az | 7 | 630 | 3 / 8 / 18 | aynı |
| İstanbul spor Orta | 7 | 257 | 0 / 2 / 4 | aynı |
| İstanbul spor Az | 3 | 558 | 1 / 5 / 15 | aynı |
| Sakarya market Orta = Az | 0 | 328 | 0 / 0 / 0 | aynı |
| Sakarya spor Orta = Az | 0 | 116 | 0 / 1 / 3 | aynı |

Sıfır payları da raporla aynı çıktı: İstanbul market %48,65, spor %58,38; Sakarya market %90,0, spor %96,46.

**A.3, yeniden üretilen ilçe satırları (14 satır):** İstanbul market Kadıköy 1 (14/30) / 3 (29/30); Beşiktaş 0 (2/22) / 2 (14/22); Fatih 1 (10/19) / 3 (18/19); Pendik 0 (6/143) / 1 (36/143). İstanbul spor Kadıköy 3 (29/30) / boş (30/30); Beşiktaş 3 (16/22) / 3 (21/22); Fatih 2 (11/19) / 2 (16/19); Pendik 0 (10/143) / 0 (28/143). Sakarya market Adapazarı 0 (57/294), Serdivan 0 (36/123). Sakarya spor Adapazarı 1 (30/294), Serdivan 0 (20/123). Hepsi raporla aynı.

**"Kod hatası yok" sonucunun dayanağı:**
- **Seçenek-anahtar eşlemesi:** `app/uygulama.py` satır 25'te `RAKIP_ANAHTAR`, `RAKIP_SECENEKLERI`'nin tersi. Radyo düğmesi etiketi anahtara çevrilip `sorgula`'ya veriliyor (satır 189-193). Eşleme doğru.
- **Önbellek:** `functools.lru_cache` yalnızca `_yukle` işlevinde var (katman okuma). `bb.sorgu` katmanı değiştirmiyor (`katman[...]` kopyası). Uygulamada `st.cache` yok. Seçime bağlı sonuç önbelleğe alınmıyor.
- **"listelenmedi" sayısı:** `sorgula` ekran metni İstanbul market Orta için 240, Kadıköy seçiliyken 14, Sakarya spor Az için 116 diyor. Bu sayılar numpy sayımıyla aynı.
- **Süzgeç tanımı değişmedi (karar 61):** `git diff HEAD -- tools/bolge_birlestir.py app/uygulama.py` boş. `RAKIP_YUZDELIK = {"yuksek": None, "orta": 90, "dusuk": 75}` yerinde.
- Ajanın AppTest ile yaptığı uçtan uca denemeyi (20/20) yeniden çalıştırmadım. Yukarıdaki kod okuması ve sayım bu sonucu tek başına destekliyor.

Sonuç: (b) savunulabilir. Kod tanıma uygun çalışıyor. İlk 3'ün çoğu zaman değişmemesi tanımdan geliyor ("Orta" seçeneği her iki şehirde; Sakarya'da iki seçenek de).

## 2. B düzeltmesi

**Kod incelemesi (`app/sorgu.py`):**
- `rakip_yok_mu(v)` yalnızca v sayısal ve 0 ise True döner; None ve NaN için False.
- `gerekce_cumlesi`: bayrak açıksa rakip etkeni "çevrede veri kaynağında kayıtlı {rakip} yok" olarak yazılır ve olumlu sayılır. Diğer etkenlerin ifadesi değişmez.
- `etken_metni`: düzey metni aynen kalır; düzey "düşük" değilse sona açıklama eklenir.
- Kartta iki alan da `rakip_yok_mu(b["rakip_degeri"])` ile beslenir. Bu, kartın rakip satırının kullandığı değerin aynısıdır.

**Gerçek katmanlarda karşılaştırma** (`denetim_b.py`). HEAD sürümü `git show HEAD:app/sorgu.py` ile `gecici/.../sorgu_head.py`'ye çıkarıldı ve oradan içe aktarıldı (`git stash` kullanılmadı). İki şehir, beş iş türü ve rakip bileşenli türlerde üç seçenek karşılaştırıldı. "Çelişki" ölçütü: rakip değeri 0 olan kartta "orta sayıda / çok <rakip> var" ifadesi.

| şehir / iş türü | değişen kart (3 seçenekte de) | rakip değeri 0 olmayan kartta değişen | değişen alanlar | çelişki önce, sonra | CSV, sade CSV, KML farklı satır |
|---|---|---|---|---|---|
| İstanbul market | 1.231 | 0 | gerekce, etkenler | 123, 0 | 1.231 / 1.231 / 1.231 |
| İstanbul spor salonu | 1.518 | 0 | gerekce, etkenler | 249, 0 | 1.518 / 1.518 / 1.518 |
| İstanbul kafe, ofis, yazılım | 0 | 0 | - | 0, 0 | 0 |
| Sakarya market | 1.790 | 0 | gerekce, etkenler | 1.790, 0 | 1.790 (her biri) |
| Sakarya spor salonu | 3.152 | 0 | gerekce, etkenler | 3.152, 0 | 3.152 (her biri) |
| Sakarya kafe, ofis, yazılım | 0 | 0 | - | 0, 0 | 0 |

- Bölge sırası ve kart dışı bütün ekran alanları HEAD ile aynı.
- İstanbul'da beklenen değişen kart sayıları (market 1.231, spor 1.518) birebir tuttu.
- Kapsam (rakip değeri 0 olan bütün kartlar) doğru uygulanmış. Değişen her kartın rakip değeri 0. Rakip değeri 0 olup değişmeyen kartlar (İstanbul market 34, Sakarya market 1.163, Sakarya spor 13) rakip etkeni kartın ilk üç etkeni arasında olmayan kartlar; bu kartlarda gerekçede rakip ifadesi yok.

**Açıklamanın doğruluğu** (`denetim_mekanizma.py`, hücre düzeyi). İstanbul'da düzeyi "orta" olan, rakip değeri 0 olan bölgelerin (market 123, spor 249) hiçbirinde bütün hücreler 0 değil. Sakarya market'te 1.775 bölgede bütün hücreler 0, 15 bölgede değil. Sakarya spor'da 3.078 bölgede bütün hücreler 0, 74 bölgede değil (57 orta, 17 yüksek). Sayıların hepsi raporla aynı. Metin iki nedeni de kapsıyor.
- **Küçük bulgu (engel değil):** açıklama "düzey ortada çıkabilir" diyor. Ama Sakarya spor salonunda 17 kartın düzeyi "yüksek" ve bu kartlara da aynı açıklama ekleniyor. Bu kartların en iyisi şehir genelinde 215. sırada, yani şehir geneli ilk 20'de görünmüyor. İlçe süzgecinde, CSV'de ve KML'de görünebilirler. "orta ya da yüksek çıkabilir" demek daha doğru olur.
- **Küçük bulgu (engel değil):** `tests/test_rakip_gerekce.py` modül açıklaması ilk sürümden kalmış: "(şehirde bölgelerin çoğunda kayıtlı rakip yoksa)" ve "İstanbul metinleri değişmez" ifadeleri artık geçersiz. Testlerin kendisi güncel.

**Diğer dosyalar:**
- `tools/market_tek_sehir.py`: tek satır değişti; "Rakipsiz görünen hücreler" yerine "Veri kaynağında kayıtlı rakibi olmayan hücreler" yazıyor.
- `reports/model-faz6-market-tek-sakarya.md`: yalnızca aynı satır değişti.
- `tools/market_tek.py`: HEAD ile aynı (`git diff --quiet` başarılı).
- Uygulama metinlerinde, bu iki dosyada ve `reports/uygulama-ornekleri.md`'de "rakipsiz" kalmadı.
- `reports/uygulama-ornekleri.md` diff'i yalnızca 3 satır: Örnek 3 kart 1, Örnek 6 kart 2 ve 3. Bu kartların sıra aralıkları yerinde. Teknik ayrıntılar bu dosyada tekrarlanmadığından (satır 5) açıklamanın burada görünmemesi doğru.

**Mutasyonlar** (kaynağa dokunmadan, pytest eklentisiyle bellekte; `mut1.py`, `mut2.py`, `mut3.py`):
- M1, `rakip_yok_mu` hep False (eski davranış): 12 testten 7'si kaldı (Sakarya, İstanbul ve uydurma veri testleri dahil).
- M2, `rakip_yok_mu` aşırı geniş (değer ≤ 1): 3 test kaldı. Bunlar koşul testi ve İstanbul "rakip değeri 0 olmayan kart değişmez" testleri.
- M3, `gerekce_cumlesi` bayrağı yok sayıyor: 7 test kaldı.
- `app/sorgu.py` SHA-256 değeri `a0a3f253…de91b` (değişiklik zamanı 16:15:38, ajanın düzeltmesi). Mutasyonlar dosyaya yazılmadığından denetim sonunda da aynı değer.

## 3. Genel kontroller

- **Tam pytest:** 1251 geçti, 1 uyarı (kategori_ozellik.py içinde zaten var olan UserWarning), 568,9 sn. Çıktı `gecici/degerlendirme-rakip-suzgeci/pytest_tam2.txt` içinde. Testten önce ve sonra `app/sorgu.py` SHA-256 değeri aynı (a0a3f253…de91b) ve `data/uygulama/kullanim/` boş.
- **Ad taraması:** `tools/ad_taramasi.py` "AD TARAMASI: TEMİZ (bulgu yok)" dedi.
- **İki kayıt doğrulaması (`--sehir istanbul --dogrula`):** `ileriye_kayit` 14 dosyada "DOĞRULAMA: TAMAM", `market_tek` 3 dosyada "DOĞRULAMA: TAMAM". İkisinde de UYARI yok.
- **SHA kontrolü:**
  - Kapsam: `data/islenmis`, `features`, `models` ve `data/uygulama` altındaki İstanbul ve Sakarya veri dosyaları, toplam 105 dosya.
  - Şu anki değerler ajanın 15:40 tarihli başlangıç listesiyle (`gecici/rakip-suzgeci/sha_once.txt`) birebir aynı. HEAD commit'i 15:25'te.
  - Ajan raporu yeniden üretirken Sakarya market_tek çıktılarını 15:59'da yeniden yazmış; içerikleri bayt bayt aynı kalmış.
  - Bu çıktılardan git'te izlenen `models/endeks_ozet_market_tek_sakarya.json` ve `reports/endeks_hist_market_tek_sakarya.png` dosyalarının HEAD'e göre diff'i boş.
  - `data/islenmis/yerlesim_ara_istanbul_market/` (9 dosya) bugün değişmemiş.
- **Kullanım kaydı:** `data/uygulama/kullanim/` boş (0 dosya). Kendi betiklerim öncesinde ve sonrasında da boştu.
- **Yasak ifadeler:** raporda, testte ve diff'te eklenen satırlarda "doğrulandı", "güven", "olasılı", "doğruluk yüzdesi" ve "model destekli" geçmiyor. Yeni ekran metinlerinde HEAD'e göre yeni yasak kök yok (`tum_metin` taraması, bütün kombinasyonlar).
- **Kural 8, ciro ve siyasi veri:**
  - Ciro yalnızca raporun "içermez" cümlesinde geçiyor. Siyasi veri yok.
  - Rapordaki sıra sayıları süzgeç mekaniğini anlatıyor. Raporda genel bir sınırlılık notu var: 1.000 denemelik aralık kartlarda yazılı; tablolar ilk 3'ün kesin olduğunu göstermiyor.
  - Örnek kartlarda sıra aralıkları yerinde.
- **Yazma kuralları:** proje dışına yazılmadı, commit yapılmadı, dosya silinmedi, `data/firma/` açılmadı.

## Gerekçe

A'daki bütün sayılar ve B'deki kart sayıları bağımsız olarak tuttu. Rakip değeri 0 olan hiçbir gerçek kartta çelişki kalmadı. İstanbul'da rakip değeri 0 olmayan kartlar ile rakip bileşeni olmayan iş türleri HEAD ile birebir aynı. Veri SHA'ları değişmedi. Testler hatayı yakalıyor. Bulunan iki küçük metin kusuru (açıklamadaki "ortada" sözcüğü, test modülünün eski açıklaması) sonucu ve kuralları etkilemiyor. Bir sonraki dokunuşta düzeltilmeleri önerilir.

## Geçici dosyalar (`gecici/degerlendirme-rakip-suzgeci/`)

`sorgu_head.py`, `denetim_a.py`, `denetim_a_cikti.json`, `denetim_b.py`, `denetim_b_cikti.json`, `denetim_mekanizma.py`, `mut1.py`, `mut2.py`, `mut3.py`, `kapsam_listesi.txt`, `ajan_listesi.txt`, `sha_simdi.txt`, `pytest_tam.txt` (yarıda kalan ilk koşu, kullanılmadı), `pytest_tam2.txt`.

## Kullanıcıya bakılacaklar

1. Tarayıcıda Sakarya, Spor salonu ve bir ilçe seçin (ör. Arifiye ya da Adapazarı). Kartta "Öne çıkanlar: ... kayıtlı spor salonu yok" yazmalı. "Teknik ayrıntılar"daki açıklama da okunur olmalı.
2. İstanbul, Market ve "Az olsun" seçin. İlk 3 değişmeli (A.1: 3/3). Değişmiyorsa hangi şehir ve seçenekle denediğinizi not edin.
3. Süzgeç tanımı karar 61 ile olduğu gibi kaldı. "Orta" seçeneğinin ilk 3'ü değiştirmemesi bilinçli bir tercih olarak kabul edilebilir mi, bakın.

KABUL
