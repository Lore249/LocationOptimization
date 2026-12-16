Karar: KABUL

# Değerlendirme: Faz 5, Adım 5.6 C1 (bugünkü sıralamanın dondurulması, İstanbul)

Güncel karar Tur 2'ye aittir (en altta). Aşağıdaki ilk bölüm Tur 1 kaydıdır; Tur 1 kararı RED idi.

Tarih: 2026-12-16. HEAD 9a8c938; denetlenen dört dosya commit edilmemiş.

**Özet:** Beyan edilen bütün sayılar doğru ve C1'in saydığı alanların hepsi kayıtta var. RED'in tek nedeni şu: gelecekteki testin zorunlu girdisi olan 2026-11-18 POI dosyası ne arşivde, ne kayıtta, ne `--dogrula` kapsamında, ne de risk listesinde. Kayıt ezilmez tasarlandığı için eksik commit'ten önce giderilmeli. Düzeltme küçüktür; skorlara dokunmaz.

## Düzeltilecekler
1. **2026-11-18 POI dosyası dondurulmamış.** Karar 42 testi, yeni kaydın kimliğini ve 100 m içindeki normalize adını bu sürümle karşılaştırır (`tasks/faz5-overture-arsivi.md`, Kullanım kuralı madde 4 ve 6). Bu dosya olmadan test yapılamaz. Overture sürümleri en fazla 60 gün sakladığından (aynı dosya, "Amaç") yaklaşık 2027-01-17'den sonra yeniden indirilemeyebilir.
   - Dosya bugün yerinde: `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet`, 432.226 kayıt, `id` tekil. SHA-256 değeri (e0217f7f...) git'teki `reports/veri-faz5-sakarya-poi.md` satır 50 ile aynı.
   - Kanıt: `data/ham/` hiç bulunmayan geçici kopyada `--dogrula` yine "TAMAM" ve çıkış kodu 0 verdi. Rapor bu bağımlılığı yazmıyor; "kaybolursa test yapılamaz" uyarısı yalnızca `data/arsiv/` ve `features/` için.
   - İstenen: `places_istanbul` ve `marketler_istanbul` 2026-11-18 dosyaları SHA-256 ve satır sayısıyla kayda girsin ve `--dogrula` onları denetlesin. `data/arsiv/2026-12/` altına kopya önerilir (yaklaşık 76 MB; ad içerir, dizin git dışı). Kopya alınmazsa kayıt, özgün yolu hakem olarak göstersin. Eksik ve bozuk POI dosyası için test eklensin. Rapora risk satırı yazılsın.
2. **"4 profil: gelecekte pozitif kategorileri yeniden üretmek için" ifadesi eksik.**
   - Market için profil yetmez: üç biçim ayrımı ve mağaza dışı ad süzgeci `tools/poi_cek.py` içindedir (`FORMAT_ESLEME`, `market_sureci`). Kod git'te 9a8c938 ile sabittir ve bugün aynı 9.615 kaydı, aynı biçimlerle yeniden üretiyor. Kayıt ve rapor bu dosyaya ve commit'e açıkça atıf yapsın.
   - Ticari ofis ve yazılım ofisinde iki tanım var. Profiller tanım 1'i verir (1.809 ve 3.094 kayıt); karar 34'teki tanım 2 daha dardır (1.402 ve 1.986). Karar 42 hangisinin geçerli olduğunu söylemiyor. Rapora "açık, testten önce kullanıcı kararı" diye yazılsın; ajan kendisi seçmesin.

Düzeltmede var olan kayıt dosyası araç tarafından ezilmez. Commit edilmemiş eski kaydın nasıl kaldırılacağını yönetici belirler; araca ezme seçeneği eklenmesin.

## Doğrulananlar

| Kontrol | Sonuç |
|---|---|
| Kopyalar | 12/12 dosyada kaynak = arşiv = kayıt SHA-256. Aynı değerler daha önce commit edilmiş kayıt ve raporlarda da var: korunan dosyalar değişmemiş |
| Aday kümesi | 18.071; altı endeks ve yerleşim dosyasında aynı küme, `h3` tekil, NaN yok |
| İlk %10 (kendi kodum) | 8 skorun hepsinde kayıtla birebir: 1.807,1 |
| Endeksler (6) | sınır 90,0; kesin üstte 1.807; 1 hücrenin 1/10'u |
| `skor_ana` | sınır 0,73041; kesin üstte 1.805; 4 hücrenin 21/40'ı |
| `nufus_10dk` | aynı 18.071 adayda 27.560,31; 1 hücrenin 1/10'u. Bütün 40.132 hücrede 16.366,5 olurdu: aday süzgeci gerçekten uygulanmış |
| Üzerine yazmama (geçici kopya) | var olan kayıt: hata, çıkış 1. Farklı arşiv dosyası: hata, çıkış 1, dosya değişmedi, kayıt yazılmadı |
| Bozulma (geçici kopya) | değişen profil, tek bit bozulan parquet, silinen dosya ve oynanan sınır skoru: dördü de yakalandı, çıkış 1 |
| Yeniden üretim | geçici kopyada yalnızca commit ve git durumu alanları farklı |
| `--dogrula` (proje) | 12 dosya, TAMAM, çıkış 0 |
| pytest | 731 geçti |
| Ad taraması | TEMİZ |
| Git dışı | `.gitignore` satır 34 `data/arsiv/`; satır 9a8c938'de, dosyalardan önce |
| İzlenen dosyalar | `git diff HEAD` boş |
| Karar 42 | eşik 0,20, ayıklanmış kayıt, ayıklanmamış oran yanında, yalnızca-nüfus, dört iş türü, market üç biçim: doğru aktarılmış |
| Karar 36, 39, 44 | market notu, "nüfustan ayırt edilemedi" ve "arşiv Faz 5'te kullanılmaz" raporda var |
| Yerel arşiv riski | raporda yazılı (POI dosyası hariç, madde 1) |
| Yasaklar | mutlak yol, işletme adı, ciro tahmini, siyasi veri yok. Sıra aralığı notu var |

2026-10-21 dosyaları ve `data/firma/` açılmadı.

## Gelecekteki test için yeterlilik
- **Var:** hücre kimliği (`h3`, çözünürlük 9), skor sütunları, ilçe kodu (`adm2_pcode`, endeks dosyalarında, boş yok), aday kümesi, temel çizgi.
- **Yok:** 2026-11-18 POI dosyası (madde 1).

## Not (RED nedeni değil; test görevi yazılırken)
- **Aday dışı kayıtlar:** yeni kaydın hücresi 18.071 aday içinde değilse paydaya girip girmeyeceği hiçbir yerde yazmıyor. Bugünkü pozitiflerde bu pay: kafe-restoran %3,7, market %2,6, ticari ofis %2,7, yazılım ofisi %2,0 (tanım 1). Sonuçtan önce yazılmalı.
- **`aday` sütunu tuzağı:** arşivdeki `h3_ozellikler` dosyasının `aday` sütunu eski kuraldır (19.405 hücre) ve 18.071 adayla aynı küme değildir. Testte aday kümesi endeks dosyalarından alınmalı; rapora tek cümle eklemek yararlı olur.

## Kapı 5 bağlantısı
"İleriye dönük kayıt başlamış" koşulu, madde 1 giderilip kayıt commit edilince karşılanır. Kapının öteki maddeleri bu denetimin kapsamında değildir.

## Kullanıcıya bakılacaklar
1. Arşivin ve 2026-11-18 POI dosyasının bilgisayar dışında bir yedeği alınacak mı?
2. İleriye dönük testte ticari ofis ve yazılım ofisi için tanım 1 mi, tanım 2 mi geçerli? Testten önce karar gerekir.
3. Aday hücre dışına düşen yeni kayıtlar paydaya girsin mi?

---

# Tur 2 (2026-12-16): KABUL

İki RED maddesi de kapandı. Skorlar, sınırlar ve önceki 12 kopya değişmedi.

| Kontrol | Sonuç |
|---|---|
| Madde 1: POI dosyaları | Kapandı. `places_istanbul` (432.226 satır, e0217f7f...) ve `marketler_istanbul` (9.615 satır, b2c8c113...) kayıtta ve arşivde; kaynak = arşiv = kayıt SHA-256. 60 gün ve tek yer riski raporda |
| Madde 1: eksik ve bozuk POI (proje dışı kopyada kendim denedim) | İki dosyanın her biri için eksik ve tek bit bozuk: dört durumda da doğru "SORUN", çıkış 1. Sağlam kopyada TAMAM, çıkış 0 |
| Madde 2: kod atfı | Kapandı. `tools/poi_cek.py`, commit 9a8c938; çalışma kopyası d16f745d..., git sürümü fc8ea2fa...: ikisini de yeniden hesapladım, aynı. Kod değişirse `--dogrula` uyarı veriyor |
| Madde 2: tanım 1 / tanım 2 | Kapandı. Seçilmeden, "testten önce kullanıcı kararı" diye yazılmış. Aday dışı kayıtlar ve `aday` sütunu da yazılmış |
| Skor özetleri | Tur 1'deki kayıtla fark alındı: aday sayısı, 8 skor özeti ve 12 dosya satırı birebir aynı; fark yalnızca eklenen alanlar ve git durumu |
| Ezme | Ezme seçeneği yok. Var olan kayıt ve farklı arşiv POI dosyası: hata, çıkış 1, kayıt yazılmadı. Kaynak POI yokken kayıt oluşmuyor |
| Şehre özel sabit | Yok; şehir adı yalnızca kullanım örneğinde. POI dosya adı şehir ve KUNYE sürümünden türetiliyor |
| `--dogrula` (proje) | 14 dosya, TAMAM, çıkış 0 |
| Testler | `tests/test_ileriye_kayit.py`: 40 geçti. Toplam 756 test toplanıyor; tam takım bu turda çalıştırılmadı (izlenen dosya değişmedi; Tur 1'de 731 geçti) |
| Ad taraması, git dışı, izlenen dosyalar | TEMİZ; `data/arsiv/` git dışı; `git diff HEAD` boş |
| Mutlak yol | yok |

## Commit'ten önce tek kelimelik düzeltme (kararı etkilemez)
Rapor, Sınırlılıklar, "Arşiv yalnızca yerelde" maddesi: "`git_disi` listesinde **sekiz** parquet" eski sayıdır; kayıtta **on** parquet var (iki POI dosyası eklendi). Kayıt dosyası doğrudur, yalnızca rapor metni düzeltilmeli.

## Kullanıcıya bakılacaklar
1. `data/arsiv/2026-12/` için bilgisayar dışında yedek alınacak mı? POI dosyası yaklaşık 2027-01-17'den sonra yeniden indirilemeyebilir. İşletme adı içerdiği için yedek depoya konmamalı.
2. İleriye dönük testte ticari ofis ve yazılım ofisi için tanım 1 mi, tanım 2 mi?
3. Aday hücre dışına düşen yeni kayıtlar paydaya girsin mi?
