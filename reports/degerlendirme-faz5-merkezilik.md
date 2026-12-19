Karar: KABUL

# Değerlendirme: Faz 5, yalnızca-merkezilik temel çizgisi (yaya akışı testi, İstanbul)

Tarih: 2026-12-19. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz5-merkezilik-temel-cizgi.md`. Ajan raporu: `reports/merkezilik-temel-cizgi.md`.
Denetlenen (commit edilmemiş): `tools/merkezilik_temel_cizgi.py`, `tests/test_merkezilik_temel_cizgi.py`, `models/merkezilik_temel_cizgi_istanbul.json`, `reports/merkezilik-temel-cizgi.md`.

## Gerekçe (kısa)

Bütün sayılar, ajanın aracı kullanılmadan ham Overture parquet'inden yeniden sayıldı. Spearman ve bootstrap aralıkları hem `tools/geriye_test.py` işlevleriyle hem de ayrı yazılmış bir bootstrap döngüsüyle (scipy spearmanr) yeniden hesaplandı. Sonuçlar JSON ile 6 basamakta aynı. Sağlama (nüfus, toplam POI, dört endeks) eski sonuç dosyasıyla birebir tuttu. Korunan dosyalar değişmedi, pytest geçiyor, ad taraması TEMİZ. Kullanıcının üç koşulu karşılanıyor. Engelleyici bulgu yok. Aşağıda engelleyici olmayan 3 not var.

## 1. Kod kontrolü

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| pytest (tam) | `.venv/Scripts/python.exe -I -m pytest -q` → `845 passed in 217.07s` | tamam (ajanın iddiası 845) |
| Çıktı dosyaları var ve dolu | JSON 26.181 bayt; rapor 14.408 bayt; araç 38.448 bayt; test 12.990 bayt | tamam |
| Ad taraması | `tools/ad_taramasi.py` → `AD TARAMASI: TEMİZ (bulgu yok)` (424 tekil ad tarandı) | tamam |
| `tools/ileriye_kayit.py --sehir istanbul --dogrula` | `kontrol edilen dosya: 14 ... DOĞRULAMA: TAMAM` | tamam |
| `tools/market_tek.py --sehir istanbul --dogrula` | `kontrol edilen dosya: 3 ... DOĞRULAMA: TAMAM` | tamam |
| Korunan dosyalar | `git diff --stat HEAD` boş; `git diff --quiet HEAD -- tools/market_tek.py tools/geriye_test_market_tek.py models/ileriye_kayit_istanbul.json models/ileriye_kayit_market_tek_istanbul.json models/geriye_test_market_tek_istanbul.json models/geriye_test_birimler_istanbul.csv` → değişiklik yok | tamam |
| Eski kopya git dışı mı | `git check-ignore -v gecici/merkezilik/onceki_sonuc.json` → `.gitignore:36:gecici/` | tamam |
| Proje kökünde beklenmeyen `C:` klasörü | `ls -d C:` → yok | tamam |
| `git status` | yalnızca 5 izlenmeyen dosya (4 çıktı ve görev dosyası); izlenen dosyada değişiklik yok | tamam |

## 2. Bağımsız yeniden hesap

Betik: `gecici/degerlendirme-merkezilik/bagimsiz.py`. Çıktı: `gecici/degerlendirme-merkezilik/cikti.txt`. Betik ham `places` (432.226 kayıt) ve `marketler` parquet dosyalarından okur. Kendi haversine sayımını yapar (r = 10 × 80 / 1,3 = 615,38 m, sınır dahil). Kategori kümeleri karar 34'e göre elle yazıldı (ofis ve yazılım için tanım 2).

- Birimler: 244 analiz birimi, 242 farklı hücre, 30 çözünürlük-6 blok. İddiayla aynı.
- Hücre merkezi: endeks parquet'indeki lat/lng ile `h3.cell_to_latlng` arasındaki fark 0,0.
- Toplam POI: 244 birim hücresinde kendi sayımım `poi_10dk` ile aynı (uyumsuz 0).
- Pozitif POI: market 9.560, kafe-restoran 35.562, ticari ofis 1.402, yazılım ofisi 1.986. İddiayla ve 5.4a kaydıyla (`models/yerlesim_pozitif_istanbul.json`; tanim2 ofis 1.402 / yazılım 1.986) aynı.
- Birimlerdeki ortanca kendi sayım ve ortanca merkezilik değerleri rapordaki tabloyla aynı: 14,0/765,5; 58,5/730,0; 2,0/776,5; 2,0/776,0. En küçük merkezilik 5, negatif değer yok.

| Seri | scipy Spearman (benim) | JSON | %95 aralık (tools işlevi, benim serilerimle) | JSON aralığı |
|---|---|---|---|---|
| Merkezilik, market | 0,406518 | 0,406518 | [0,255673; 0,517884] | aynı |
| Merkezilik, kafe-restoran | 0,406550 | 0,406550 | [0,255587; 0,518735] | aynı |
| Merkezilik, ticari ofis | 0,410184 | 0,410184 | [0,263786; 0,519006] | aynı |
| Merkezilik, yazılım ofisi | 0,408497 | 0,408497 | [0,260762; 0,517980] | aynı |

- Eşleştirilmiş fark aralıkları (endeks − merkezilik) dört tür için JSON ile aynı: market [−0,468467; −0,147951] "temel çizgiden düşük"; kafe [−0,056911; 0,048994], ofis [−0,105533; 0,005914], yazılım [−0,113047; 0,009889] "ayırt edilemiyor".
- Kendi yazdığım bootstrap döngüsü (aynı RNG kuralı, scipy spearmanr) da aynı sonucu verdi: merkezilik/market [0,255673; 0,517884], fark market [−0,468467; −0,147951], fark kafe [−0,056911; 0,048994]. NaN çekim 0.
- Sağlama: nüfus, toplam POI ve dört endeks için nokta değeri ve aralık uçları `models/geriye_test_market_tek_istanbul.json` ile tam eşit (`==`, 6/6 seri). Endeks − nüfus ve endeks − toplam POI farkları, aralıkları ve etiketleri de eski dosyayla aynı (8/8). JSON'daki `saglama.fark_sayisi` = 0; girdi SHA-256 değerleri başta ve sonda eşit.

## 3. Kapı 5 kontrol listesiyle ilgili maddeler (bu iş için geçerli olanlar)

- **pytest geçiyor:** 845 geçti (yukarıda).
- **Temel çizgi tablosu:** yalnızca-merkezilik çizgisi dört iş türü için eklendi. Tanım `tasks/faz5-esikler.md` satır 23 ile uyumlu; bu tanım commit 2fbe531'de (2026-12-10, "sonuçlardan önce sabitlendi") girdi. Yaya akışı sonuç dosyası ise 2026-12-18'de commit edildi (8fb4b61). Yani tanım sonuçlardan önce yazılmış; hesap sonradan yapıldı ve bu açıkça belirtiliyor.
- **Eşikler değişmedi:** JSON `meta.esik` = 0,4, seed 20261220, boot_n 1000, blok_res 6. Kararlar (`geçmedi`) eski dosyayla birebir. Rapor yeni bir karar kuralı getirmiyor ve karar 51'i değiştirmediğini yazıyor.
- **Ciro tahmini yok, siyasi veri yok, data/firma kullanılmamış:** Raporda "ciro", "satış", "siyasi", "güven", "doğruluk" ve "model destekli" geçmiyor. "gelir" yalnızca "gelir ya da talep tahmini içermez" olumsuzlamasında geçiyor. "Olasılık" yalnızca doğrulama satırındaki "Olasılık değeri yoktur (toplamı 1 denetimi uygulanmaz)" olumsuzlamasında geçiyor; aynı kalıp daha önce KABUL alan `reports/geriye-test.md` ve `reports/geriye-test-market-tek.md` dosyalarında da var. Kod `data/firma/` okumuyor.
- **İşletme adı yok:** Araç `ad` sütununu `ypc.yukle` üzerinden belleğe alıyor ama JSON'a ya da rapora yazmıyor. Ad taraması TEMİZ.
- **Sıralama iddiası ve sınırlılık:** Hücre sıralaması yok. Her Spearman ve fark aralığıyla veriliyor. Sınırlılıklar "Bilinmeyenler" bölümünde yazılı: istasyon alt kümesi, 30 blok, turnike yaya sayısı değildir, sonradan yapılan hesap. Zorunlu cümle de raporda var.

## 4. Kullanıcı koşulları

1. Eşikler ve kalite kapısı değişmedi; yeni karar kuralı yok; karar 51 korunuyor. Karşılanıyor (bkz. 3).
2. "Sonradan eklenen bilgi amaçlı karşılaştırma" ifadesi raporda 3 yerde geçiyor (Durum paragrafı, tablo öncesi cümle, Bilinmeyenler). JSON'da da `meta.bilgi_amacli` = "Sonradan eklenen bilgi amaçlı karşılaştırma; yaya akışı sonuçları bilindikten sonra hesaplandı; ...". Testi var (`test_rapor_sonradan_eklenen_bilgi_amacli_ifadesini_tasir`). Karşılanıyor.
3. İlk tabloda dört iş türü yer alıyor: endeks, yalnızca nüfus, yalnızca merkezilik ve toplam POI Spearman değerleri aralıklarıyla, üç fark da aralık ve etiketleriyle. 244 istasyon ve 30 blok tablonun hemen önündeki paragrafta yazılı. Karşılanıyor.

## 5. Bulgular (engelleyici değil; düzeltme önerisi)

1. **Mantık hatalı cümle** (`reports/merkezilik-temel-cizgi.md`, "Çizginin kendisi eşik 0,4 ile karşılaştırıldığında" maddesi; koddaki `_yorum_cumleleri`): Cümle "...yalnızca çizginin yaya akışıyla uyumunun endeksinkinden yüksek ya da düşük olduğunu gösterir" diye bitiyor. Çizgiyi 0,4 ile karşılaştırmak, onu endeksle karşılaştırmak demek değildir; endeksle karşılaştırma fark sütunlarında yapılıyor. Önerilen metin: "yalnızca çizginin kendi düzeyini gösterir; endeksle karşılaştırma fark sütunlarındadır." Sayıları etkilemiyor.
2. **Yazma sırası** (`tools/merkezilik_temel_cizgi.py::main`): JSON, rapor dosyasının var olup olmadığı denetlenmeden yazılıyor. Rapor zaten varsa JSON yazıldıktan sonra hata veriyor ve iki dosya birbirini tutmayabiliyor. Bu çalışmanın sonucunu etkilemedi (JSON ve rapor birbiriyle tutarlı); ileride ezme denetimi yazmadan önce ikisi için birlikte yapılmalı.
3. **Yorum notu:** Dört iş türünün merkezilik çizgisi neredeyse aynı (0,4065–0,4102) ve toplam POI çizgisine (0,4096) çok yakın. Bu nedenle "endeks − merkezilik" ile "endeks − toplam POI" farkları neredeyse aynı çıkıyor. Bunun sebebi, iş türünün kendi pozitif sayımının toplam POI'nin küçük bir payı olması (birimlerde ortanca 2–58,5'e karşı ortanca toplam yaklaşık 780). Raporda bu ayrıca söylenmiyor; okuyucu iki çizgiyi bağımsız iki kanıt gibi okumamalı.

## Geçici dosyalar (proje içinde, git dışı)

- `gecici/degerlendirme-merkezilik/bagimsiz.py` (bağımsız yeniden hesap betiği)
- `gecici/degerlendirme-merkezilik/cikti.txt` (betik çıktısı; yalnızca sayılar)

Proje dışına dosya yazılmadı. pytest'in kendi geçici dosyaları istisna kapsamında.

## Kullanıcıya bakılacaklar

1. Dört iş türünde de yalnızca-merkezilik çizgisi 0,4'ün üstünde (0,4065–0,4102), endeksler ise altında. Bu bir eşik sonucu değil, sonradan eklenen bilgi amaçlı karşılaştırma; çizgilerin aralıkları da 0,4'ü içeriyor. Kapı 5 kararında bu farkın nasıl okunacağı sizin kararınız.
2. Market endeksi merkezilik çizgisinden açıkça düşük (fark −0,3269 [−0,4685; −0,1480]). Kafe-restoran, ticari ofis ve yazılım ofisinde fark ayırt edilemiyor. Ofis ve yazılım aralıklarının üst ucu 0'a çok yakın (0,0059; 0,0099), yani etiket sınırda.
3. Rapordaki "0,4 ile karşılaştırıldığında" maddesinin son cümlesi (bulgu 1) yanlış okunmaya açık. Tabloyu size iletmeden önce bu cümlenin düzeltilip düzeltilmeyeceğine bakın.

## Düzeltme denetimi (Tur 2)

Tarih: 2026-12-19. Kapsam: 469ea1a üzerine yapılan ve commit edilmemiş düzeltmeler (yukarıdaki bulgu 1 ve 2). Karar: **KABUL**.

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Değişen dosyalar | `git diff --numstat`: JSON 1/1, rapor 3/3, test +36/−0, araç +7/−4; başka değişiklik yok | tamam |
| Bulgu 1 (hatalı cümle) | Rapordaki ve `_yorum_cumleleri` içindeki cümle "…yalnızca çizginin kendi düzeyini gösterir; endeksle karşılaştırma fark sütunlarındadır." oldu. Arkasına "Dört merkezilik çizgisi toplam POI çizgisine çok yakın olduğundan endeks − merkezilik ve endeks − toplam POI farkları iki bağımsız kanıt sayılmamalıdır." eklendi (bulgu 3 de karşılandı). Eski ifade raporda yok. | tamam |
| Bulgu 2 (yazma sırası) | `main()`: ezme denetimi artık `calistir` çağrısından ve her yazmadan önce yapılıyor; JSON ya da rapordan biri varsa hata verip hiçbir şey yazmıyor. `--sadece-rapor` davranışı değişmedi. | tamam |
| Yeni testler | 5 test: cümle testi 1, ezme denetimi 3 (json / rapor / ikisi; `calistir` hiç çağrılmıyor, eski içerik korunuyor), ikisi de yoksa iki dosyanın da yazıldığını gösteren test 1. Hepsi `tmp_path` ve uydurma şehir adıyla çalışıyor. | tamam |
| Sayısal satırlar | JSON'u HEAD sürümüyle karşılaştırdım (`git show HEAD:...`): `calisma_zamani` dışındaki bütün içerik tam eşit (`True`). Raporda değişen 3 satır: çalışma zamanı, düzeltilen madde, pytest satırı (845/20 → 850/25). Tablo ve sayı satırları değişmedi. Tur 1'deki bağımsız yeniden hesap bu yüzden hâlâ geçerli. | tamam |
| pytest | `.venv/Scripts/python.exe -I -m pytest -q` → `850 passed in 247.40s` | tamam |
| Ad taraması | `AD TARAMASI: TEMİZ (bulgu yok)` | tamam |
| `--dogrula` | `ileriye_kayit` → `DOĞRULAMA: TAMAM`; `market_tek` → `DOĞRULAMA: TAMAM` | tamam |
| Korunan dosyalar | `git diff --quiet HEAD -- tools/market_tek.py tools/geriye_test_market_tek.py models/ileriye_kayit_istanbul.json models/ileriye_kayit_market_tek_istanbul.json models/geriye_test_market_tek_istanbul.json models/geriye_test_birimler_istanbul.csv` → değişiklik yok | tamam |
| Proje dışı yazma | Bu turda proje dışına dosya yazılmadı. Proje kökünde `C:` klasörü yok. Testlerin `tmp_path` dosyaları pytest istisnası kapsamında ve yalnızca uydurma veri içeriyor. | tamam |

Engelleyici bulgu yok. Ciro, siyasi veri ya da işletme adı eklenmedi; eşik, seed ve kararlar aynı.

### Kullanıcıya bakılacaklar (Tur 2)

1. Düzeltilmiş "0,4 ile karşılaştırıldığında" maddesini gözle okuyun; ayrıca "iki bağımsız kanıt sayılmamalıdır" cümlesinin istediğiniz anlamı verip vermediğine bakın.
