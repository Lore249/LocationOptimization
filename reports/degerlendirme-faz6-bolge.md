Karar: KABUL

# Değerlendirme: Faz 6.1 bölge birleştirici (İstanbul, dört iş türü)

Tarih: 2026-12-19. Değerlendirici bağımsız denetimi. Görev: `tasks/faz6-bolge-birlestir.md` (b06f079). Denetlenenler: `tools/bolge_birlestir.py`, `tests/test_bolge.py`, `models/bolge_ozet_istanbul.json`, `reports/model-faz6-bolge.md`, git dışı `data/uygulama/istanbul/` (4 x parquet, `_deneme.npy`, `_meta.json`; hepsi var ve boş değil, katmanlar 0,43-0,56 MB, deneme matrisleri 20,8 MB, meta 10,3-10,6 KB).
Bağımsız hesap `tools/bolge_birlestir.py` içe aktarılmadan yazıldı (`gecici/degerlendirme-bolge/bagimsiz.py`, `bagimsiz2.py`). Ağırlık örneklemesi profil JSON'undan ve `numpy.default_rng(20261208)`, U(0,8-1,2), 1.000 deneme ile yeniden kuruldu; hücre yüzdeliği `pandas.rank(average)`, bölge ortalaması `groupby`, bölge sıralaması `lexsort` (skor azalan, h3 sözlük sırası) ile yapıldı.

## 1. Kod kontrolleri

| kontrol | sonuç |
|---|---|
| `.venv/Scripts/python.exe -I -m pytest -q` (tam) | 901 passed (230 sn) |
| `.venv/Scripts/python.exe -I -m pytest -q tests/test_bolge.py` | 29 passed |
| `.venv/Scripts/python.exe -I tools/ad_taramasi.py` | AD TARAMASI: TEMİZ (bulgu yok) |
| `tools/ileriye_kayit.py --sehir istanbul --dogrula` | DOĞRULAMA: TAMAM (14 dosya) |
| `tools/market_tek.py --sehir istanbul --dogrula` | DOĞRULAMA: TAMAM (3 dosya) |
| `git check-ignore -v data/uygulama/istanbul/*` | `.gitignore:40:data/uygulama/` (üç dosya türü için) |
| korunan dosyalar (`tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt) | `git status` temiz (değişiklik yok) |
| endeks dosyaları (git dışı) | dört dosyanın SHA-256'sı meta JSON'daki `endeks_sha256` ve kayıtlardaki değerle aynı; iki kayıt doğrulaması TAMAM |
| `data/firma`, siyasi veri | araçta geçmiyor (grep boş) |

## 2. Kritik sayıların bağımsız yeniden hesabı

Hepsi ajanın iddiasıyla aynı:
- Aday hücre 18.071; bölge 3.395; sıralanan 2.600; sıralanmayan 795 (1/2/3 hücreli 270/285/240), dört iş türünde aynı.
- Aralık genişliği (p95-p5) ortanca / en geniş / >100: market 53 / 335 / 468; kafe 35 / 243,1 / 77; ofis 33 / 177 / 51; yazılım 36 / 213 / 78.
- Şehir geneli, dört iş türü, 2.600 bölgenin hepsi: nokta sıra farkı 0 bölge; p5 ve p95 en büyük fark 0; bölge skoru en büyük fark 5e-10 (9 ondalık yuvarlamadan); deneme matrisi `.npy` ile en büyük fark 5e-10.
- Nokta hücre endeksi ile dosyadaki `endeks`: 1,4e-14 (benim formülümdeki işlem sırası; ajanın 0 değeri ile tutarlı).
- Market rakip: bölge değeri (aday hücre `ham_rakip` ortancası) 3.395 bölgede uyumsuz 0; eşik orta 18 (90. yüzdelik), düşük 7 (75. yüzdelik); şehir genelinde elenen 240 / 630. BİM 75, zinciri bilinmeyen 3.593, mağaza 9.560.

## 3. Üç (+2) bölgenin bağımsız skoru ve %5-%95 sıra aralığı

| sorgu | bağımsız hesap | araç (`sorgu`) / katman |
|---|---|---|
| Market, bütün İstanbul, sıra 1 (Güngören, 7 hücre) | skor 99,845047; sıra 1; p5 1, p95 2 | aynı (1-2) |
| Market, bütün İstanbul, sıra 1300 | skor 49,784173; p5 1247, p95 1376 | aynı |
| Kafe-restoran, Kadıköy süzgeci (30 bölge) sıra 1/2/3 | 98,946162 / 97,684402 / 96,579967; ilçe içi aralık 1-1, 2-2, 3-3; şehir sırası 12 (9-16), 36 (28-45), 56 (52-66) | aynı; tolerans "uygulanmaz", elenen 0 |
| Market, Pendik+Tuzla, rakip orta (süzgeçli) | ilçe kümesi 284, elenen 7, küme 277; sıra 1: 94,783777, 1-5; sıra 2: 93,256384, 2-4; sıra 3: 93,204206, 1-5 | aynı; şehir sırası 105 (57-183), 138 (119-166), 139 (136-148) |
| Market, Şile, rakip düşük | küme 99, elenen 0; sıra 1: 33,6161, 1-1; şehir 1731 (1717-1747) | aynı; kısmi kapsam uyarısı %29,5 |

Silivri seçiminde araç "bu ilçe hiç kapsanmıyor; seçilemez" hatası veriyor (kapsama 0, durum "yok").

## 4. 13 kural (kod okuması + bağımsız sınama)

1. Bölge = `h3.cell_to_parent(h, 8)`: kodda var; bölge sayısı bağımsız 3.395. UYGUN.
2. Bölge skoru aday hücre `endeks` ortalaması: bağımsız groupby farkı 4,3e-14. UYGUN.
3. ≥4 aday: `say >= 4`; sıralanmayanda `sira` boş, durum metni "sıralanmadı (aday hücre < 4)" ve `aday_hucre` var. UYGUN.
4. Büyük skor = 1, eşitlikte h3 sözlük sırası: `sirala` sütunları sözlük sıralı tutar ve kararlı argsort kullanır. UYGUN (yuvarlama için Bölüm 5).
5. Aralık her denemede bölgeler yeniden sıralanarak: `S_tum` her denemede yeniden ortalanıyor, `sirala(S)` satır satır sıralıyor, hücre aralığı ortalanmıyor; sağlama tutmazsa `BolgeHatasi` ve yazma yok. Bağımsız p5/p95 farkı 0. UYGUN.
6. Süzgeçli sıra seçilenler içinde: `sorgu` deneme matrisinin seçili sütunlarını yeniden sıralıyor; kartta "N bölge içinde" ve şehir sırası birlikte. Pendik+Tuzla ve Kadıköy bağımsız sonuçla aynı. UYGUN.
7. Çoğunluk ilçesi, eşitlikte `adm2_pcode` sözlük sırası, `ilce_coklu`: bağımsız hesapla uyumsuz 0 (377 çok ilçeli bölge). UYGUN.
8. Kapsama: oran ve durum 3.395 bölgede uyumsuz 0; kısmi işareti var; "yok" durumundaki ilçe seçilemez. UYGUN.
9. Rakip toleransı: eşikler sıralanan bölgelerden, kesin büyüktür ile eleme; yalnızca profilde `rakip` olan markette; diğerlerinde "uygulanmaz" ve elenen 0. UYGUN.
10. Üç etken: ağırlık x bileşen ortalaması, mutlak değerce ilk üç; bağımsız hesapla uyumsuz 0 / 3.395 (market ve kafe); tek sözlük `ETKEN_AD`, eksik adda hata. UYGUN.
11. Market rakip sayısı ortanca + "veri kaynağında kayıtlı"; 0'da "rakip yok" tek başına yazılmıyor; BİM/bilinmeyen sayıları veriden. Diğerlerinde "uygulanmaz". UYGUN.
12. Sorgu en iyi 3 bölgeyi gerekli alanlarla döndürüyor. UYGUN.
13. Yasak ifadeler: rapor, özet JSON, dört meta JSON ve dört katmanın metin sütunlarında beş kök (doğrulandı, güven, olasılı, doğruluk yüzdesi, model destekli) 0 kez. "ciro", "kira", "bütçe" yalnızca olumsuz uyarı cümlelerinde ("... değildir", "... içermez"). UYGUN.

## 5. Ajanın yorum kararları

- **9 ondalık yuvarlama:** gerekli ve kuralla uyumlu. Yuvarlamasız hesapta noktada 6 eşit bölge çiftini 1,8e-15'lik toplama gürültüsü ayırıyor ve 12 bölgenin sırası kural 4'e aykırı biçimde (h3 yerine gürültüye göre) değişiyordu. Yuvarlamayla 14-21 gerçek eşit çift h3 sırasıyla çözülüyor. Gerçek farkları birleştirme riski yok: bölge skorları 100/(n-1) x (yarım tam sayı / hücre sayısı) biçiminde, sıfır olmayan en küçük fark yaklaşık 5,6e-5 (ölçülen en küçük fark 6,6e-5 - 9,9e-5); bu, 1e-9'un çok üstünde.
- **taban(p5)/tavan(p95) gösterimi:** görünen aralık p5-p95'i kapsıyor. Kesirli değerler katmanda saklanıyor; kuralla çelişmiyor. Nokta sıranın aralık dışında kaldığı 1-2 bölge raporda açıkça yazılmış.
- **"seviye" alanı:** kural 10'a ek bilgi. Yanlış okumayı ("yüksek olması skoru artırır" = "yüksek") önlüyor; çelişmiyor.
- **Elenen sayının seçili ilçe içinde sayılması, eşiklerin şehir genelinden alınması:** kural 9 ile uyumlu ("her sorguda döner").
- **`--yeniden` seçeneği:** varsayılanda araç çıktının üzerine yazmıyor; ezme yalnızca açık bayrakla ve yalnızca bu aracın kendi çıktılarında. Kabul edilebilir.

## 6. Bellek düzeni uyarısının değerlendirmesi (bağımsız hesap)

C ve Fortran düzeninde `B @ w` karşılaştırması: ham skor farkı en çok 2,2e-16 (1-2 ULP). Endeks farkı yalnızca bağlı ham skorlu hücrelerde, yarım sıra biriminin katları olarak çıkıyor: en çok 0,005534 = 100/18.070 (1 sıra birimi; yazılımda 0,011068 = 2 birim). Bir düzende bağlı olup ötekinde ayrılan hücreler bunlar (kafe 286, yazılım 755, market 110 hücre). Bölge skoru farkı en çok 0,001384 (= 0,005534/4) ve 0,002214 (= 0,011068/5). Nokta sırası 1 kayan bölge sayısı kafe 4, yazılım 16, market 0. Bu sayılar ajanın verdikleriyle aynı.
Sonuç: Fark 9 ondalık yuvarlamadan doğmuyor (yuvarlama bölge düzeyinde ve 1e-9 ölçeğinde). Başka bir hata da değil. Kayan nokta toplama sırasının 1 ULP'lik farkı, `rank(average)` yüzünden bağlı hücrelerde sıra biriminin yarısı kadar sıçrama yaratıyor. Olağan bir durum ve doğru açıklanmış. Aracın endeks dosyasını birebir üretmesi (kural 5'in şartı) bu yüzden aynı bitişik düzene bağlı. Etkisi aralık genişliklerinin (ortanca 33-53) çok altında.

## 7. Rapor denetimi

- Karar 51 sınırlılık notu raporda, araç sabitinde ve özet JSON'da aynen var (`tasks/kararlar-faz5.md` satır 129 ile karakter karakter aynı).
- Sıralama iddialarının yanında aralık var: örnek sorgular (1-2, 2-3, 3-6; 1-1 ve 9-16; 1-1 ve 1717-1747), Kadıköy üç bölge şehir sırası (9-16, 28-45, 52-66). Aralığın yalnızca ağırlık belirsizliğini gösterdiği yazılmış.
- Ciro tahmini, kira, bütçe ve siyasi veri yok. İşletme adı yok; yalnızca ilçe adı, serbest zincir adı (BİM) ve sayılar var. Mutlak yerel yol yok.
- `models/bolge_ozet_istanbul.json` içinde h3 benzeri kimlik 0 (raporda da 0). Anahtarlar yalnızca sayı ve dağılım.
- Kapı 6 listesinden bu bileşene düşenler: pytest geçiyor; hatalı girdide açık mesaj var (Silivri, boş küme); sıra aralığı ve kapsam uyarısı sorgu çıktısında var; yasak ifade yok; sınırlılık notu var; data/firma yok. İş türü kalite etiketi (market daha zayıf; karar 52) bu katmanda yok. 6.1 görevi bunu istemiyor, 6.2'de sonuç dosyasından okunmalı.

## 8. Engel olmayan düzeltmeler (KABUL'ü etkilemez; commit öncesi yapılabilir)

1. `reports/model-faz6-bolge.md` satır 56: "hiçbir dosya yazılırdı" ifadesi anlamı tersine çeviriyor. "hiçbir dosya yazılmazdı" olmalı.
2. 6.2 için not: market kalite etiketi (karar 52) bölge katmanında yok. Uygulama bunu sonuç dosyasından okumalı; 6.2 görev dosyasında açıkça yer almalı.

## Geçici dosyalar (git dışı, `gecici/degerlendirme-bolge/`)

`bagimsiz.py`, `bagimsiz2.py`, `sorgu_ve_fdizi.py`, `pytest_tam.txt`, `S_market_C.npy`, `S_kafe_restoran_C.npy`, `S_ticari_ofis_C.npy`, `S_yazilim_ofisi_C.npy` (bağımsız deneme matrisleri, her biri 20,8 MB), `__pycache__/`. Proje dışına dosya yazılmadı; commit yapılmadı.

## Kullanıcıya bakılacaklar

1. Örnek 3 (Şile, ilçe içinde sıra 1, şehir genelinde 1731 (1717-1747)): kartta iki sıranın birlikte gösterilmesi yanlış anlamayı önlemeye yetiyor mu?
2. Market aralıkları diğerlerinden belirgin biçimde geniş (ortanca 53, 468 bölgede genişlik > 100). Bu belirsizlik uygulamada nasıl gösterilecek?
3. İlk sıradaki birkaç bölgeyi (ör. market Güngören, kafe Kadıköy) uydu görünümünde gözle kontrol edin.
