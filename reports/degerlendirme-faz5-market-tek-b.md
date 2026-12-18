Karar: KABUL

# Değerlendirme: faz5-market-tek, B bölümü (yaya akışı, ikinci çalıştırma, tek "Market" endeksi)

Tarih: 2026-12-18. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz5-market-tek.md` B; yöntem `tasks/faz5-geriye-test.md` B; karar 50 (`tasks/kararlar-faz5.md`). C bölümü (kapi5 -2 dosyaları) bu değerlendirmenin kapsamı dışındadır.

Denetlenen dosyalar: `tools/geriye_test_market_tek.py`, `tests/test_geriye_test_market_tek.py`, `models/geriye_test_market_tek_istanbul.json`, `reports/geriye-test-market-tek.md`, `reports/geriye-test.md` (EK bloğu), `reports/model-faz5-yerlesim.md` (EK bloğu), `tests/test_geriye_test.py`, `tests/test_yerlesim.py`, `tests/test_yerlesim_isik.py`.

## 1. Kod kontrolü

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Tam pytest | `python -m pytest -q`: **816 passed** (258 s); ilgili dört dosya ayrıca: 158 passed | tamam |
| Çıktı dosyaları var ve boş değil | `models/geriye_test_market_tek_istanbul.json` 42.990 bayt; `reports/geriye-test-market-tek.md` 20.396 bayt; `tools/geriye_test_market_tek.py` 560 satır; `tests/test_geriye_test_market_tek.py` 214 satır | tamam |
| `ileriye_kayit --sehir istanbul --dogrula` | "kontrol edilen dosya: 14 ... DOĞRULAMA: TAMAM"; UYARI satırı sayısı 0 | tamam |
| `market_tek --sehir istanbul --dogrula` | "kontrol edilen dosya: 3 ... DOĞRULAMA: TAMAM"; UYARI satırı sayısı 0 | tamam |
| Ad taraması | `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)", 424 tekil ad | tamam |

## 2. Bağımsız yeniden hesap

Proje araçlarını içe aktarmayan ayrı bir betik yazıldı (scipy `spearmanr`, pandas, h3). Birimler `models/geriye_test_birimler_istanbul.csv` içinden çıkarma nedeni boş olanlar, ada göre sıralı; endeks `features/endeks_market_tek_istanbul.parquet`; temel çizgiler `features/h3_ozellikler_istanbul.parquet` (`nufus_10dk`, `poi_10dk`); blok = çözünürlük 6 ebeveyn (sıralı); `numpy.random.default_rng(20261220)`, 1.000 çekim, her çekimde blok sayısı kadar blok yerine koymayla; yüzdelik p2,5-p97,5.

| Büyüklük | Bağımsız hesap | Rapor / JSON | Eşleşme |
|---|---|---|---|
| Birim / farklı hücre / blok | 244 / 242 / 30 | 244 / 242 / 30 | aynı |
| Market Spearman | 0,079667 | 0,07966704 (rapor 0,0797) | aynı |
| Market %95 aralık | [-0,062390; 0,239552] | [-0,0623899; 0,2395521] | aynı |
| Fark, yalnızca-nüfus | -0,182496 [-0,273148; -0,089182] | -0,1825 [-0,2731; -0,0892] | aynı |
| Fark, toplam POI | -0,329894 [-0,471321; -0,152057] | -0,3299 [-0,4713; -0,1521] | aynı |
| Nüfus / POI çizgisi Spearman | 0,262163 / 0,409561 | 0,2622 / 0,4096 | aynı |
| NaN çekim | 0 | 0 (1000/0) | aynı |

Kararlılık denetimi: başka bir seed (1) ile Market aralığı [-0,0605; 0,2384]; sonuç seed'e duyarlı değil. Karar "geçmedi" (0,0797 < 0,4, aralık 0,4'ü içermiyor) doğru.

**Eski altı satır:** JSON'daki `yaya_akisi.endeks` altındaki altı eski endeks kaydı `models/geriye_test_istanbul.json` ile Python `==` ile birebir eşit (fark 0); `market`, `skor_ana`, `temel_cizgi_nokta`, `bootstrap` alanları eşit; üç duyarlılık (`hafta_ici`, `passanger_cnt`, `birlestirmesiz`) altı endeks için eşit. `saglama_b3.fark_sayisi = 0`.

## 3. EK blokları ve test değişiklikleri

- `reports/geriye-test.md` ve `reports/model-faz5-yerlesim.md`: her birinde tek `<!-- EK: karar 50 -->` ... `<!-- /EK -->` bloğu, başlık satırının hemen altında. Blok çıkarılıp satır sonları normalleştirilince (çalışma ağacı CRLF, `core.autocrlf=true`) dosya `git show HEAD:<dosya>` ile **bayt bayt aynı** (iki dosyada da `True`). `git diff --stat`: her dosyada yalnızca 4 ekleme, 0 silme.
- `tests/test_geriye_test.py`: yalnızca `import re` ve diskteki metinden EK bloğunu çıkaran tek satır; karşılaştırma (`_ic(disk) == _ic(metin)`) ve zorunlu cümle denetimleri aynen kaldı.
- `tests/test_yerlesim.py`: `_ek_cikar` yardımcı işlevi eklendi, yalnızca `disk = _ek_cikar(...)`; `yr.rapor_uret(s) == disk` eşitlik denetimi korunuyor. `tests/test_yerlesim_isik.py`: içe aktarma ve aynı tek satır. Hiçbir assert silinmedi ya da gevşetilmedi; test gücü azalmadı (bkz. öneri 3 küçük not).

## 4. Rapor içeriği (`reports/geriye-test-market-tek.md`)

| İstenen | Kanıt (satır) | Sonuç |
|---|---|---|
| Yedi satırlı ilk tablo (Market + eski altı) | Bölüm 1, satır 20-28; test `test_disk_ilk_tablo_yedi_satir...` | tamam |
| Eski üç satırda yanıltıcı notu | tam ifade raporda 8 kez; ilk tabloda yalnızca üç eski biçim satırında | tamam |
| Zorunlu cümle | satır 12 ve 37, birebir | tamam |
| "Önceden bilinenler" | satır 36; karar 50 metniyle sayılar aynı (%49,6; %6,2; 0,957 / 0,956 / 0,9997; 0,1652 / 0,1133 / 0,0873) | tamam |
| İkinci çalıştırma olduğu | satır 3, 11, 35, 112 | tamam |
| Sınırlılıklar (rakip notu dahil) | Bölüm 7; karar 50 rakip notu birebir | tamam |
| Commit sırası | Bölüm 8; `git log` ile doğrulandı: eşik 2fbe531/7ac7d2e (12-10) < görev 7208190 < birim listesi ae55db0 (12-15) < karar 50 c47808b (12-17 18:21) < yeni endeks 3531c0b (12-18 15:10) < hesap 15:17:11 (JSON `commitler.head` = 3531c0b) | tamam |
| Yeni sonuç eskisinin yerine geçmiyor | satır 3, 10, 35, 112 ("iki sonuç birlikte okunur") | tamam |
| "Geçti" kanıt diye anlatılmıyor | satır 13, 117 | tamam |
| Ciro / siyasi veri / işletme adı | "kazanç" yalnızca olumsuz cümlede (satır 3, 9: "içermez", "tahmin etmez"); siyasi yok; ad taraması TEMİZ; yalnızca serbest zincir adları (A101, ŞOK, BİM) | tamam |

## 5. Korunan dosyalar

- `git status`: `models/`, `config/`, `tasks/`, `data/arsiv` altında değişen izlenen dosya yok; tek yeni dosya `models/geriye_test_market_tek_istanbul.json`. `models/geriye_test_istanbul.json`, birim listesi, `config/ibb_*`, `tasks/faz5-geriye-test.md`, `tasks/faz5-esikler.md` değişmedi.
- İlk kayıt (14 dosya) ve ikinci kayıt (3 dosya) çalışma ağacındaki SHA-256 ile kendim karşılaştırdım: 14/14 ve 3/3 eşit. JSON'daki 25 girdi SHA-256 değeri bugünkü dosyalarla eşit.
- Git dışı endeks dosyası `.gitignore:16` (`features/*.parquet`) kapsamında.

## 6. Kapı kontrol listesi (Kapı 5, bu bölüme uyan maddeler)

| Madde | Kanıt | Sonuç |
|---|---|---|
| pytest geçiyor | 816 passed | tamam |
| Yalnızca-nüfus temel çizgisi | 0,2622; fark -0,1825 [-0,2731; -0,0892], bağımsız hesapla aynı | tamam (rastgele temel çizgi ve ablasyon bu bölümün kapsamı değil; A bölümünde) |
| Eşikler sonuçlardan önce commit | 2fbe531, 7ac7d2e (2026-12-10) < sonuç (2026-12-18 15:17) | tamam |
| Kararlar yazılı | karar 50 `tasks/kararlar-faz5.md` satır 116 | tamam |
| Ciro yok, siyasi veri yok, data/firma kullanılmadı | rapor taraması; kodda `data/firma` yok | tamam |
| Profil, blok çapraz doğrulama, histogram, kullanıcı gözle kontrolü | A ve C bölümlerinin konusu | kapsam dışı |

## 7. Karar

**KABUL.** Zorunlu düzeltme yok.

## 8. İsteğe bağlı öneriler (karar etkilemez)

1. `reports/geriye-test-market-tek.md:113` (üreten: `tools/geriye_test_market_tek.py:496`): "Market sonucunun geçtiği her yerde" ifadesi, hiçbir satırın geçmediği bir raporda "geçti" ile karışabilir; "Market sonucunun anıldığı her yerde" daha açık olur.
2. `reports/geriye-test-market-tek.md:36` (üreten: `tools/geriye_test_market_tek.py:404` civarı): "biliniyordu 0,1652 / 0,1133 / 0,0873" ifadesinde ayraç ya da iki nokta eksik; "biliniyordu (0,1652 / 0,1133 / 0,0873)".
3. `tests/test_yerlesim.py:445`: `_rapor_yasaklari` artık EK bloğu çıkarılmış metne uygulanıyor; EK bloğunun kendisi yasak sözcük denetiminden geçmiyor. Ayrıca desen birden çok EK bloğunu sessizce çıkarabilir. Yasak denetimini tam metne de uygulamak ve "en fazla bir EK bloğu, başlığın hemen altında" assert'i eklemek testi güçlendirir. (EK bloklarını elle okudum; yasak içerik yok.)
4. `reports/geriye-test-market-tek.md` Bölüm 6'daki dış denetim satırları (pytest, ad taraması, `--dogrula`, korunan SHA) koddan üretilen metin karşılaştırmasının dışında tutuluyor; bu turda hepsini bağımsız olarak doğruladım, ancak commit öncesi yeniden çalıştırılırsa sayılar güncellenmeli.

## 9. Karar 48 sınırlılık cümlesi için öneri

Yalnızca "(altı endeksin hiçbiri)" kısmı değişir:

> Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.

Gerekçe: Market 0,0797; Kafe-restoran 0,3926; Ticari ofis 0,3642; Yazılım ofisi 0,3524; hepsi < 0,4. Uygulama ekranında (Faz 6) market tek sektör olduğundan eski biçimleri anmaya gerek yok. Raporlarda eski üç biçimi de kapsamak istenirse parantez şöyle olabilir: "(dört iş türünün hiçbiri; market için eski üç biçim de geçemedi)". Metni seçmek kullanıcınındır.

## Kullanıcıya bakılacaklar

1. `reports/geriye-test-market-tek.md` Bölüm 1 tablosu: yeni Market (0,0797) ile eski üç biçimin yan yana ve "yanıltıcı" notuyla okunuşu size açık geliyor mu?
2. Bölüm 2 "Önceden bilinenler": eski mahalle market sonucu (0,0873) bilindiği için yeni sonucun beklenen bir değer olduğu açıkça yazılı; bu açıklık düzeyi yeterli mi?
3. Karar 48 metni için yukarıdaki iki seçenekten (kısa ya da eski biçimleri anan) hangisinin kullanılacağı.
