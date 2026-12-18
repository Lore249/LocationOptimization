Karar: KABUL

(Tur 2 sonucu. Tur 1 kararı RED idi; gerekçe aşağıda, "Zorunlu düzeltmeler" bölümünde. Tur 2 bölümü dosyanın sonunda.)

# Değerlendirme: faz5-market-tek, C bölümü (Kapı 5 görselleri, ikinci sürüm) ve D ek blokları

Tarih: 2026-12-18. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz5-market-tek.md` C ve D (yalnızca `model-faz5-endeks.md`, `endeks-ilk20-ilceler-istanbul.md`, `model-faz5-ileriye-kayit.md` blokları). Ajan raporu: `reports/veri-kapi5-gorsel-2.md`. HEAD: `3531c0b`.
Kapsam dışı (başka ajan, B bölümü): `tools/geriye_test_market_tek.py`, `reports/geriye-test*.md`, `tests/test_geriye_test*.py`, `reports/model-faz5-yerlesim.md`, `tests/test_yerlesim*.py`. Bunlar denetlenmedi.

**Özet:** C bölümü (veri-ajani) eksiksiz ve doğru: bildirilen her sayıyı bağımsız kodla yeniden ürettim, hepsi birebir tuttu. RED kararının tek nedeni D bölümünde: karar 48 metnini içeren iki raporun EK bloğunda karar 50'nin istediği ek cümle yok (madde 1). Düzeltme küçük, yalnızca EK bloğunun içinde yapılır.

## 1. Kod kontrolü

| Kontrol | Komut / kanıt | Sonuç |
|---|---|---|
| Tam pytest | `.venv/Scripts/python.exe -I -m pytest -q -p no:cacheprovider` | **816 passed** (265,7 sn). B ajanının dosyaları o anda vardı ve geçti; bu sayı B'nin yarım dosyalarından bağımsız bir C kanıtı değildir. C'ye ait 7 test (`tests/test_kapi5_gorsel_2.py`) bu sayının içinde. |
| İlk kayıt doğrulaması | `tools/ileriye_kayit.py --sehir istanbul --dogrula` | kontrol edilen dosya 14; DOĞRULAMA: TAMAM; `UYARI` satırı 0 |
| İkinci kayıt doğrulaması | `tools/market_tek.py --sehir istanbul --dogrula` | kontrol edilen dosya 3; DOĞRULAMA: TAMAM; `UYARI` satırı 0 |
| Ad taraması | `tools/ad_taramasi.py` | AD TARAMASI: TEMİZ (bulgu yok) |
| Çıktılar var ve boş değil | `ls -la` | `kapi5-ilk10-istanbul-2.png` 610.489 bayt, `kapi5-ayrisma-istanbul-2.png` 373.776 bayt, `kapi5-ilk10-istanbul-2.md` 173 satır, `veri-kapi5-gorsel-2.md` 60 satır, `tools/kapi5_gorsel_2.py` 354 satır |
| Girdiler dondurulan kayıtla aynı | `sha256sum` ve `models/ileriye_kayit_market_tek_istanbul.json` | `features/endeks_market_tek_istanbul.parquet`, `features/market_tek_ozellik_istanbul.parquet` ve `models/profiller_v2/market.json` SHA-256 değerleri kayıttakiyle birebir aynı |

## 2. Bağımsız yeniden hesap (kendi betiğimle, araç işlevleri kullanılmadan)

Parquet dosyalarından doğrudan okudum; ilçe `data/islenmis/hucre_ilce_istanbul.parquet` dosyasından, merkez `h3.cell_to_latlng` ile, yüzdelik `rank(method="average", pct=True)` ile hesaplandı.

| Bildirilen | Bağımsız sonuç | Durum |
|---|---|---|
| Market ilk 10 ilçe: Güngören 7, Bağcılar 1, Esenyurt 1, Zeytinburnu 1 | aynı | tuttu |
| Kafe: Fatih 5, Şişli 3, Beyoğlu 2; Ofis: Beyoğlu 6, Şişli 4; Yazılım: Şişli 6, Beyoğlu 4 | aynı | tuttu |
| Eski biçimler: indirim Bağcılar 4, Esenler 3, Zeytinburnu 2, Esenyurt 1; süpermarket Kağıthane 5, Esenler 4, Bahçelievler 1; mahalle Güngören 6, Bağcılar 2, Bayrampaşa 1, Esenyurt 1 | aynı | tuttu |
| Market ilk 10 rakip: 0, 10, 9, 11, 7, 11, 11, 10, 13, 10 | aynı (`rakip_10dk_market`; ayrıca `ham_rakip` sütunuyla 18.071 hücrede birebir eşit) | tuttu |
| Market ilk 10 sıra aralıkları (1-9, 1-9, 2-9, 3-14, 5-13, 5-18, 4-19, 6-22, 6-26, 8-23) | aynı; `sira` sırası ile ham skor sırası ilk 10'da aynı | tuttu |
| Market ilk 10 koordinatları | H3 merkezinden hesaplanan değerler 4 ondalıkta tablo ve uydu bağlantısıyla aynı | tuttu |
| Kafe, ofis, yazılım ilk 10 sıra aralıkları | 30 satırın hepsi aynı | tuttu |
| Ortak hücreler: 40 giriş, 29 ayrı; 21 / 5 / 3; Market başka türle ortak hücre yok | aynı | tuttu |
| Ayrışma adayı 2.564; ikisinde de ilk %10 1.053 | aynı (n-1 paydalı yüzdelikle 2.563 çıkar; araç ilk sürümle aynı tanımı kullanıyor, sonuç tanımla tutarlı) | tuttu |
| A grubu: Beylikdüzü 6, Arnavutköy 3, Maltepe 1; 10 hücrede rakip 0 | aynı; A1-A10 ilçe, koordinat, yüzdelik, fark ve rakip satır satır aynı | tuttu |
| B grubu: Kadıköy 4, Bakırköy 4, Beşiktaş 2; rakip 21-51 | aynı; B1-B10 rakip 35, 42, 35, 40, 51, 42, 31, 39, 44, 21 | tuttu |
| A/B endeks sırası aralıkları | aynı; örnek A1 p5 = 959,80 → "960", p95 = 2.874,25 → "2.874" (yuvarlama ilk sürümdeki `tr_sayi` ile tutarlı) | tuttu |
| Market ilk 10'un A raporuyla (`reports/model-faz5-market-tek.md` bölüm 2) tutarlılığı | ilçe, sıra aralığı ve rakip sütunları aynı | tuttu |

Uydu bağlantıları: incelediğim bütün satırlarda `center=` değeri satırdaki hücre merkezine eşit (60 bağlantı: 40 ilk 10 + 20 ayrışma; test de 60 sayıyor).

## 3. PNG denetimi (Read ile açıldı)

- `kapi5-ilk10-istanbul-2.png`: dört satır (Market, Kafe-restoran, Ticari ofis, Yazılım ofisi). Yakın plan panellerindeki numaraların göreli konumunu tablo koordinatlarıyla karşılaştırdım: Market K1 (2, 3, 4, 6, 7, 8, 9, 10; 7 Zeytinburnu doğuda, 9 kuzeybatıda), Kafe K1-K3, Ofis K1-K2 ve Yazılım K1-K2 tutarlı. Etiket kutuları hücrelerin dışında; hiçbir hedef hücre örtülmüyor. Market genel görünümünde Güngören hücreleri çok küçük, ama K1 yakın planında okunuyor.
- `kapi5-ayrisma-istanbul-2.png`: başlık "Market endeksi (tek endeks)"; A: K1 = A1, A2, A3, A4, A6, A9 (Beylikdüzü), K2 = A5, A7, A10 (Arnavutköy), A8 tek (Maltepe, doğuda, yalnızca çizgiyle belli küçük nokta); B: K1 Kadıköy (B1, B2, B5, B6), K2 Beşiktaş (B3, B4), K3 Bakırköy (B7-B10). Konumlar koordinatlarla tutarlı; etiketler hücreyi örtmüyor.
- Zemin yalnızca aday hücrelerin gri tonu; alt yazı "Zemin görüntüsü yok". Kodda `contextily`, karo, ağ isteği ya da OSM okuması yok (`grep` boş).

## 4. Metin denetimi (`reports/kapi5-ilk10-istanbul-2.md`)

- Karar 48 notu, `tasks/kararlar-faz5.md` satır 112'deki metinle aynı; hemen arkasından karar 50 ek cümlesi (satır 19) var.
- Karar 50 rakip notu (satır 21) karar metniyle aynı (75 BİM kaydı, 3.593 zinciri bilinmeyen mağaza).
- Eski üç biçimin ilk 10 ilçe dağılımı, "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)" notu ve eski dosyaya bağlantı var (satır 44-52); ayrışma bölümünde de not var.
- Yeni Market için yaya akışı sonucu yok (Spearman ya da geçti/geçmedi ifadesi yok; satır 20: "ayrı raporda verilir").
- "ciro" yalnızca olumsuzlama olarak geçiyor (satır 18, 139; PNG başlığı "ciro değil"). Siyasi veri yok. İşletme adı yok (ad taraması TEMİZ; metinde yalnızca serbest zincir adları A101, ŞOK, BİM).
- Her sıralama satırında sıra aralığı (p5-p95) var.

## 5. EK blokları ve korunan dosyalar

`git diff -- <dosya>` dört dosyada da yalnızca 4 satır ekleme ve 0 silme gösteriyor; işaretler birer kez var. Blok çıkarıldığında, satır sonları (CRLF/LF, `core.autocrlf=true`) normalleştirilince alttaki metin HEAD ile birebir aynı.

| Dosya | Blok yeri | Blok dışı = HEAD | İçerik |
|---|---|---|---|
| `reports/kapi5-ilk10-istanbul.md` (C) | en başta | evet | yanıltıcı notu, `-2` dosyasına bağlantı, karar 50 ek cümlesi: doğru |
| `reports/model-faz5-endeks.md` (D) | başlıktan sonra | evet | yanıltıcı notu ve `model-faz5-market-tek.md` bağlantısı doğru; **karar 50 ek cümlesi yok** (madde 1) |
| `reports/endeks-ilk20-ilceler-istanbul.md` (D) | başlıktan sonra | evet | yanıltıcı notu doğru, yeniden üretme uyarısı yararlı; **karar 50 ek cümlesi yok** (madde 1) |
| `reports/model-faz5-ileriye-kayit.md` (D) | başlıktan sonra | evet | "market için esas sıralama ikinci kayıttadır" karar 50 ile uyumlu; ikinci kayıt dosyası ve A raporunun 7. bölümü var: doğru |

Korunan dosyalar: `git status --porcelain -- models/ tasks/ reports/*.png config/ features/ data/` yalnızca yeni (`??`) dosyaları gösteriyor; izlenen korunan dosyalarda değişiklik yok. Eski `kapi5-ilk10-istanbul.png` (977.309 bayt) ve `kapi5-ayrisma-istanbul.png` (370.475 bayt) 2026-12-16 tarihli ve git'e göre değişmemiş. İlk kayıttaki 14 dosya `--dogrula` ile TAMAM.

## 6. Kapı 5 kontrol listesi (`tasks/kapi-kontrol-listesi.md` satır 45-56; bu görevle ilgili maddeler)

| Madde | Kanıt | Durum |
|---|---|---|
| pytest geçiyor | 816 passed | sağlandı |
| Dört iş türü için profil | `models/profiller/` içinde dört dosya; market için ayrıca `models/profiller_v2/market.json` (kayıttaki SHA-256 ile aynı) | sağlandı (ağırlık "varsayılan" işaretleri bu görevde değişmedi, yeniden denetlenmedi) |
| Eşik ve tanım sonuçlardan önce | `tasks/faz5-esikler.md` `7ac7d2e` (2026-12-10); karar 50 ve tanım `c47808b` (2026-12-17 18:21), yeni endeks ve kayıt `3531c0b` (2026-12-18 15:10); C çıktıları henüz commit edilmedi (2026-12-18 15:14) | sıra doğru |
| Histogram | `reports/endeks_hist_market_tek_istanbul.png` (37.043 bayt), A bölümünde | var (A değerlendirmesinde denetlendi) |
| Zamansal test ya da ileriye dönük kayıt | iki kayıt, ikisi de `--dogrula` TAMAM | sağlandı |
| Ciro yok, siyasi veri yok, `data/firma` yok | §4; kodda `firma` ya da Overture 2026-10-21 okuması yok | sağlandı |
| Kullanıcının gözle bakacakları: her iş türünde ilk 10, ayrışan hücreler | iki PNG ve tablo, 60 uydu bağlantısı, boş "Kullanıcı notu" sütunu | hazır; kapı kararı kullanıcınındır |
| Blok çapraz doğrulama, temel çizgi, ablasyon, karar kaydı | önceki adımların değerlendirmelerine ait; bu görev değiştirmedi | bu denetimin kapsamı dışında |

## 7. Açık soru: kafe, ofis ve yazılım satırlarında rakip sütununun "-" olması

Görüşüm: **kabul edilebilir.** Bu üç endekste rakip bileşeni yok; oraya bir sayı yazmak, endeksin kullanmadığı yeni bir hesap olurdu ve kapsam dışında kalırdı. Metin bunu açıkça yazıyor (satır 22). Ancak "-" işareti "veri eksik" diye de okunabilir. İsteğe bağlı öneri: hücreye "uygulanmaz" yazmak ya da sütun başlığını yalnızca Market tablosunda tutmak. Kafe, ofis ve yazılım için de bir rakip sayısı gösterilip gösterilmeyeceği ürün tanımı sorusudur (Faz 6); bunu kullanıcı karar verir.

## Zorunlu düzeltmeler (RED gerekçesi)

1. **Karar 50 ek cümlesi D bloklarında eksik.** Karar 50 (`tasks/kararlar-faz5.md` satır 125) şunu istiyor: "Yeni sonuç gelene kadar [karar 48] metninin yanına şu yazılır: 'Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir.'" Karar 48'in "uygulandığı yerler" (satır 114) bu iki dosyayı sayıyor ve iki dosyada da "altı endeksin hiçbiri" metni geçiyor. Ama EK bloklarında bu cümle yok:
   - `reports/model-faz5-endeks.md` satır 3-5 (EK bloğu); karar 48 metni satır 943, 953 ve 1025'te.
   - `reports/endeks-ilk20-ilceler-istanbul.md` satır 3-5 (EK bloğu); karar 48 metni satır 206'da.
   Düzeltme: cümleyi yalnızca bu iki EK bloğunun içine ekle (örneğin "Dosyadaki karar 48 sınırlılık cümlesi için: Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir."). Blok dışındaki metin değişmez. `reports/model-faz5-ileriye-kayit.md` satır 58'deki ifade karar 48 metni değil, ilk çalıştırmayla ilgili doğru bir olgu; orada ekleme isteğe bağlı.

## İsteğe bağlı öneriler

- `reports/endeks-ozgu-fark-istanbul.md` ve `tasks/faz6-gorevler.md` de karar 48 metnini içeriyor ama ek cümleyi taşımıyor. Bu görevin kapsamı dışında; yönetici karar 50 madde 125'in kapsamına bakmalı.
- `reports/kapi5-ilk10-istanbul.md` çalışma kopyasında satır sonları karışık: EK bloğu LF, alttaki metin CRLF. Git commit sırasında normalleştiriyor, yani zararsız. Ancak `ek_blogunu_cikar` (`tools/kapi5_gorsel_2.py` satır 117-130) blok sonrasında yalnızca `\n` arıyor. CRLF ile çekilmiş bir kopyada `--yeniden` çalışırsa her çalıştırmada bir boş satır birikir (blok yinelenmez). Satır sonunu `\r?\n` ile tanımak yeterli.
- Kafe, ofis ve yazılım rakip hücresine "-" yerine "uygulanmaz" yazmak (§7).
- Eski `tools/kapi5_gorsel.py` yeniden çalıştırılırsa EK bloğu silinir ve eski PNG'lerin üzerine yazılır (ajan raporunda belirtilmiş). Bu aracın İstanbul için çalıştırılmaması görev dosyasında da yazılı; koda koruma eklemek düşünülebilir.

## Kullanıcıya bakılacaklar

1. `reports/kapi5-ilk10-istanbul-2.md` Market tablosu: sıra 1 (Esenyurt, "veri kaynağında kayıtlı rakip yok") ve Güngören kümesi. Uydu bağlantısından hücrenin gerçekten konut/çarşı olup olmadığına ve çevrede market olup olmadığına bakın (rakip 0, market yok demek değildir).
2. `reports/kapi5-ayrisma-istanbul-2.png` A grubu: Beylikdüzü ve Arnavutköy hücrelerinin hepsinde rakip 0. Endeksin bu hücreleri yüksek görmesi gerçek bir boşluk mu, yoksa veri kaynağının eksikliği mi, uydudan ve yerel bilgiyle bakın.
3. Kafe, ofis ve yazılım ilk 10'ları Şişli, Beyoğlu ve Fatih'te büyük ölçüde aynı hücrelerde (3 hücre üç türde ortak). Bunun Kapı 5 için yeterli olup olmadığına karar verin (karar 48 sınırlılığı).

## Tur 2 (2026-12-18): zorunlu düzeltme 1 denetimi

Kapsam yalnızca düzeltme 1. Kararım: **KABUL.**

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Ek cümle var | `reports/model-faz5-endeks.md` satır 4 ve `reports/endeks-ilk20-ilceler-istanbul.md` satır 4 (EK bloğunun içinde): "Bu dosyadaki karar 48 sınırlılık cümlesi ("altı endeksin hiçbiri") eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir (`reports/geriye-test-market-tek.md`)." | Karar 50'deki cümlenin anlamını birebir taşıyor. Blok dosyanın başında olduğu için "Bu cümle" yerine hangi cümle olduğu belirtilmiş; bu uyarlama yerinde. |
| Blok tek ve doğru işaretli | `<!-- EK` iki dosyada da 1 kez | sağlandı |
| Blok dışı metin HEAD ile aynı | `git diff --stat`: iki dosyada da 4 ekleme, 0 silme. Blok ve ardındaki boş satır çıkarıldığında, satır sonları normalleştirilince metin `git show HEAD:` ile birebir eşit (iki dosyada `True`) | sağlandı |
| İlgili testler | `pytest -q tests/test_endeks.py tests/test_kapi5_gorsel_2.py tests/test_ileriye_kayit.py`: 101 passed. Bu iki raporu koddan karşılaştıran bir test yok (`grep` ile `tests/` içinde yalnızca `test_endeks.py` satır 624'te `endeks-ozgu-fark-istanbul.md` var) | sağlandı |
| `endeks-ozgu-fark-istanbul.md` değişmedi | `git diff --quiet HEAD`: değişiklik yok | Yöneticinin gerekçesi doğrulandı: `tests/test_endeks.py:624` bu dosyayı karşılaştırıyor. Dosyaya ek cümle girmemesi bilinen bir açık; kullanıcıya bildirilmesi yeterli. Bu görevin D kapsamında değildi. |
| `tasks/faz6-gorevler.md` | satır 24, 39, 45'te karar 50 notu var | Tur 1'deki öneri karşılandı |

Notlar (zorunlu değil):
- Ek cümle `reports/geriye-test-market-tek.md` dosyasına bağlantı veriyor. Bu dosya B ajanının işi; şu an var ama git dışı ve denetimi sürüyor. Commit sırasında bu iki rapor B'nin raporundan önce girerse bağlantı bir süre boşa çıkar. B ile aynı commit'e girmeleri önerilir.
- "-" yerine "uygulanmaz" yazılmasının Faz 6'ya taşınması kabul edilebilir (bkz. §7).

