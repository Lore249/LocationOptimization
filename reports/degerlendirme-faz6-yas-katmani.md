Karar: KABUL

# Değerlendirme: Faz 6.2c yaş katmanı ölçümü (20-34), İstanbul

> Tur 2 (2026-12-19): RED maddeleri 1-2 düzeltildi, isteğe bağlı madde 3 de eklendi. Güncel karar KABUL (ayrıntı en sondaki "Tur 2" bölümünde). Aşağıdaki Tur 1 metni kayıt için değiştirilmeden bırakıldı.

Tarih: 2026-12-19. Değerlendirici (bağımsız). Görev: `tasks/faz6-yas-katmani.md` (b06f079). Denetlenen: `tools/yas_katmani.py`, `tests/test_yas_katmani.py`, `models/yas_katmani_istanbul.json`, `reports/veri-faz6-yas-katmani.md`, `data/KUNYE.md` (git diff, +8 satır), `data/islenmis/yas_2034_istanbul.parquet` ve `data/ham/worldpop_yas/` (git dışı).

**Özet:** Ölçüm doğru ve ham rasterlardan birebir yeniden üretildi; sonuç ("değişmiyor", 38/38) sağlam. RED'in tek nedeni, commit'e girecek kaynak kaydında (`data/KUNYE.md`) ve raporda **yanlış yazılmış toplam indirme boyutu**. Düzeltme mekaniktir; içerik yeniden hesap gerektirmez.

## Bulgular (madde madde, kanıtla)

### 1) Kurallar görev dosyasıyla aynı mı — EVET
- Aday kümesi: `features/endeks_market_tek_istanbul.parquet` (`h3`, `adm2_pcode`), 18.071 hücre; yinelenen hücre denetimi var (`tools/yas_katmani.py`, `calistir`).
- Pay: (f_20+f_25+f_30+m_20+m_25+m_30) / (T_F+T_M) × 100; aynı ürün sürümü (R2025A v1, CN, 100 m).
- 0 nüfus: `toplam > 0` olmayan hücre dışarıda, sayısı raporlanıyor (248).
- ≥10 aday hücre: `n < min_hucre` sayılmıyor (`MIN_HUCRE = 10`); 9/10 sınırı testli.
- Eşik: `gen < esik_puan` (kesin küçük, `ESIK_PUAN = 2.0`); 2,0 sınırı testli.
- "En az yarısı": `dar * 2 >= sayilan` (eşitlik dahil); testli.
- Duyarlılık: `min_toplam=50` ayrı çağrı; JSON'da "yalnızca bilgi; karar değişmez" notuyla, kararı etkilemiyor.
- Yüzdelik: `numpy.percentile` doğrusal; piksel-hücre kuralı `h3_indirge.nufus_hucre` (piksel merkezi).

### 2) Bağımsız yeniden hesap — EŞLEŞTİ
Betik `gecici/degerlendirme-yas/bagimsiz.py`: 8 **ham** Türkiye rasterını bbox penceresiyle doğrudan okur (ajanın kırpık rasterları, parquet'i ve `yas_katmani.py` kullanılmadı), piksel merkezini `h3.latlng_to_cell(…, 9)` ile atar.

| İlçe | n | p10 (yeniden) | p90 (yeniden) | Genişlik | JSON p10 / p90 / n |
|---|---|---|---|---|---|
| Zeytinburnu (TUR034039) | 99 | 26,446564 | 27,185755 | 0,739191 | 26,446564 / 27,185755 / 99 |
| Güngören (TUR034022, en küçük ilçe) | 60 | 25,211715 | 25,270071 | 0,058356 | 25,211715 / 25,270071 / 60 |
| Beyoğlu (TUR034013) | 74 | 25,497899 | 25,586166 | 0,088267 | aynı |
| Esenler (TUR034017) | 149 | 25,681350 | 26,230365 | 0,549015 | aynı |

- 38 ilçenin tümü için JSON ile en büyük fark (p10, p90, hücre sayısı): **0,0**. Sayılan 38, dar 38 → "değişmiyor".
- Aday 18.071; toplamı 0 olan 248; mevcut `nufus` sütunu 0 olan 248; ikisi birden 248. Kullanılan 17.823.
- Toplam nüfus: aday hücrelerde yaş dosyaları T_F+T_M 15.951.863,3; mevcut `nufus` 15.951.863,3; göreli fark −3,4e−7 % (eşik %2). Bbox: 16.423.820,9 her ikisinde.
- Duyarlılık (<50 çıkarılınca): 10.195 hücre, 38/38 dar. Genişlik özeti (JSON): en küçük 5,0e−7, medyan 1,28e−4, en büyük 0,7392 — raporla aynı.
- Bbox 20-34 toplamı 4.042.469 (T_F+T_M'nin %24,6'sı), raporla aynı.

### 3) SHA-256, boyut, lisans — SHA ve tek tek boyutlar TAMAM; **toplam boyut YANLIŞ**
- `sha256sum` (liste `gecici/degerlendirme-yas/sha256.txt`): 8 dosyanın 8'i KUNYE'deki değerle aynı.
- Disk boyutları (bayt) KUNYE ile birebir aynı (77.282.524 – 77.385.138).
- **Toplam: 618.536.602 bayt = 618,5 MB (ondalık) / 589,9 MiB.** KUNYE (yeni satır) ve rapor "618,1 MB" yazıyor; bu iki birimden hiçbirine uymuyor. 3 GB sınırı kararını etkilemez, ama kaynak kaydında yanlış sayıdır.
- Lisans CC BY 4.0 ve tam atıf metni (DOI 10.5258/SOTON/WP00841) KUNYE'de var. WP00841 DOI sayfası (herkese açık, yalnızca okundu) başlığı ve "Creative Commons Attribution 4" ifadesini teyit ediyor. Not: DOI sayfası başlığı "constrained" demiyor; constrained türü dizin yolundan (`…/100m/constrained/`) ve dosya adındaki `CN`'den geliyor. Ayrıca T_F+T_M'nin hücre başına mevcut nüfus rasterıyla aynı değeri vermesi (en büyük mutlak fark 0,00016 kişi) aynı ürün türü olduğuyla tutarlı.
- `data/ham/` ve `data/islenmis/` `.gitignore` ile dışarıda (`git check-ignore`: satır 4 ve 14).

### 4) Rapor metni — TAMAM
- "2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur." aynen var (1 eşleşme).
- Sınırlılık yazılı (Bilinmeyenler): "değişmiyor" sonucu bu ürünün hücre düzeyinde ilçe içi yaş bilgisi taşımadığını gösterir, gerçek dağılımın sabit olduğu anlamına gelmez.
- Kart ifadesi "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez." aynen var; "18-35" yalnızca "yazılmaz" bağlamında geçiyor.
- Yasak kökler: "doğrulayan" (satır 88) olumsuz bağlamda ("doğrulayan bir ifade bulunamadı"); "Doğrulama" (satır 91) yalnızca kontrol bölümü başlığı; "olası" (satır 88) çekince bildiriyor, olasılık iddiası değil; "güven", "doğruluk yüzdesi", "model destekli" yok. Rapor kullanıcıya dönük belge değil, iç rapor. Ciro, sıralama iddiası, siyasi veri yok.

### 5) KUNYE satır 5 DOI uyarısı — AJANIN UYARISI HAKLI
Herkese açık DOI sayfaları (yalnızca okundu, dosya yazılmadı):
- WP00839: "Constrained estimates of 2015-2030 total number of people per grid square at a resolution of 3 arc (approximately 100m at the equator) R2025A version v1".
- WP00840: "Constrained estimates … at a resolution of 30 arc (approximately 1km at the equator) R2025A version v1".
- Projede kullanılan dosya `tur_pop_2025_CN_100m_R2025A_v1.tif` (100 m). DOI sayfa başlıklarına göre 100 m constrained toplam ürünün DOI'si **WP00839**'dur; WP00840 1 km ürünüdür.
- **Düzeltme önerisi (yöneticiye; bu denetimde dosya değiştirilmedi):** WP00840 şu yerlerde geçiyor: `data/KUNYE.md` satır 5, `ATTRIBUTION.md` satır 10, `tools/nufus_cek.py` satır 2, `tasks/faz1-araclar.md` satır 18 (geçmiş raporlar `reports/degerlendirme-kapi1.md`, `reports/model-araclar.md` tarihsel kayıt olarak kalabilir). Bu düzeltme bu görevin RED nedeni değildir (önceden var olan hata).

### 6) Gizlilik ve korunan dosyalar — TAMAM
- `models/yas_katmani_istanbul.json`: tırnaklı H3 kimliği 0 (`"8[0-9a-f]{14}"` eşleşmesi 0); ilçe satırı alanları yalnızca `adm2_pcode, hucre, p10, p90, genislik_puan, dar, ilce`. İşletme adı yok; siyasi terim taraması boş.
- `git status --porcelain -- tools/market_tek.py tools/geriye_test_market_tek.py features/ …`: çıktı yok. `features/endeks_market_tek_istanbul.parquet` (git dışı) değişiklik zamanı 2026-12-17, yani bu görevden önce.
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (14 dosya, 9a8c938). `tools/market_tek.py --sehir istanbul --dogrula`: DOĞRULAMA: TAMAM (3 dosya, c47808b).

### 7) Testler ve ad taraması — TAMAM
- `.venv/Scripts/python.exe -I -m pytest -q tests/test_yas_katmani.py`: 12 passed.
- `.venv/Scripts/python.exe -I -m pytest -q` (tam): 901 passed, 0 skipped (272 sn). Ajanın "897 geçti, 4 atlandı" sayısından farkı, çalışma ağacındaki diğer ajanların commit edilmemiş testlerinden (`test_bolge.py`, `test_spor_salonu.py`) ve ortamdan geliyor; başarısız test yok.
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py`: AD TARAMASI: TEMİZ (bulgu yok).

### Kapı 6 listesiyle ilgili maddeler (`tasks/kapi-kontrol-listesi.md` satır 59-71)
- Satır 61 (pytest geçiyor): 901 passed.
- Satır 68 (yaş katmanı: ilçe içi ölçüm raporlanmış, karar 45 uygulanmış): İstanbul için ölçüm raporlandı; sonuç "değişmiyor", yani katman ve filtre eklenmez. Sakarya ölçümü 6.3'ten sonra yapılacak; kapı için hâlâ açık.
- Satır 67 (atıflar): kaynak kaydı ve atıf metni KUNYE'de var. Katman eklenmediği için uygulamada gösterilmesi gerekmiyor.
- Satır 65 (yasak ifadeler): bu iç raporda olumlu kullanım yok (madde 4).

## Düzeltilecek maddeler (RED)
1. `data/KUNYE.md` Faz 6 WorldPop yaş-cinsiyet satırında "toplam 618.1 MB" → "toplam 618.536.602 bayt (618,5 MB)".
2. `reports/veri-faz6-yas-katmani.md` "Ne yapıldı" 1. maddesinde "618,1 MB" → aynı düzeltme (bayt sayısını da yaz). Gerekiyorsa `gecici/yas_katmani/rapor_yaz.py` içindeki kaynağı da düzelt, raporu yeniden üretmeden önce diğer hiçbir sayının değişmediğini kontrol et.
3. (İsteğe bağlı, RED nedeni değil) Rapor ve KUNYE'de constrained türünün kaynağını açık yaz: "WP00841 DOI başlığı türü belirtmiyor; constrained, dizin yolu ve dosya adındaki `CN`'den." Bu bir sonraki turda kolayca eklenebilir.

Ayrı öneri (yöneticiye, bu görevin dışında): madde 5'teki WP00840 → WP00839 düzeltmesi kaynak kaydı değişikliğidir; yönetici kararıyla ayrı bir commit'te yapılmalı.

## Geçici dosyalar (proje içi, git dışı)
- `gecici/degerlendirme-yas/bagimsiz.py` (bağımsız yeniden hesap betiği)
- `gecici/degerlendirme-yas/sha256.txt` (8 ham dosyanın SHA-256 listesi)
DOI sayfaları yalnızca okundu (curl, standart çıktı); proje dışına dosya yazılmadı.

## Kullanıcıya bakılacaklar
1. "Değişmiyor" sonucu: ilçe içinde pay neredeyse sabit, ilçeler arasında ise %18,8 ile %27,1 arasında değişiyor. Bu, WorldPop yaş oranlarının ilçe gibi idari bir düzeyde uygulandığıyla tutarlı. Ölçüt gereği katman eklenmiyor; ilçe düzeyinde bir gösterim isteyip istemediğiniz ayrı bir ürün kararı olur.
2. Mevcut nüfus rasterının DOI kaydı (WP00840, 1 km ürünü) WP00839 (100 m) olarak düzeltilsin mi? Değişiklik `ATTRIBUTION.md` dosyasını da etkiliyor.
3. Ölçüm şimdilik yalnızca İstanbul için yapıldı; Sakarya ölçümü 6.3'ten sonra yapılacak ve Kapı 6'dan önce bitmesi gerekiyor.

---

## Tur 2 (2026-12-19) — Karar: KABUL

Denetlenen: veri-ajani düzeltmeleri (commit edilmemiş). Ek geçici betik: `gecici/degerlendirme-yas/tur2_tablo.py`.

1. **`data/KUNYE.md` yalnızca beklenen yerlerde değişti.** `git diff --ignore-cr-at-eol` yalnızca yeni Faz 6 bölümünü ekliyor; satır 5 ve diğer eski satırlar değişmemiş. Tur 1'deki metne göre Faz 6 satırında (satır 52) iki değişiklik var:
   - "toplam 618.1 MB" → "toplam 618.536.602 bayt (618,5 MB)". Bayt sayısı benim hesabımla aynı.
   - Constrained türünün kaynağı yazılmış: DOI sayfası (WP00841) türü belirtmiyor; tür dizin yolundan (`.../100m/constrained/`) ve dosya adındaki `CN` ekinden geliyor.
   - Değişmeyenler: 8 dosyanın boyut ve SHA-256 değerleri `gecici/degerlendirme-yas/sha256.txt` ile 8/8 aynı. Atıf metni (WP00841) yerinde. Türetilmiş tablo satırı (53) aynı.
   - `ATTRIBUTION.md` değişmedi (`git status` boş).
2. **Raporda (`reports/veri-faz6-yas-katmani.md`) yalnızca satır 30 değişti.** Satır 30'a aynı boyut düzeltmesi ve tür kaynağı eklendi. Diğer sayılar değişmedi:
   - İlçe tablosunun 38 satırının 38'i JSON ile eşleşiyor: hücre, p10, p90, genişlik, dar ve duyarlılık sütunları.
   - Şu sayılar yerinde: 18.071 aday hücre, 248 dışarıda, 17.823 kullanılan, 38/38, 0,7392, 10.195, 15.951.863, 4.042.469.
   - "Gözlem" bölümündeki 16.681 (%93,6) değerini parquet'ten yeniden hesapladım, aynı çıktı.
   - `models/yas_katmani_istanbul.json` ve parquet'in değişiklik zamanı 11:49 (Tur 1 ile aynı); rapor 12:05'te yeniden üretilmiş.
3. **Yasak kökler:** Durum Tur 1 ile aynı. "doğrulayan" (satır 88) olumsuz bağlamda, "Doğrulama" (satır 91) bölüm başlığı, "olası" (satır 88) çekince bildiriyor. "güven", "doğruluk yüzdesi", "model destekli" geçmiyor. "18-35" yalnızca "yazılmaz" bağlamında. KUNYE'deki "doğrulanmadı" ifadeleri eski satırlarda ve olumsuz anlamda.
4. **Testler:** `tests/test_yas_katmani.py` 12 test geçti; `tools/ad_taramasi.py` TEMİZ. Korunan `tools/market_tek.py` ve `tools/geriye_test_market_tek.py` değişmedi.
5. **Raporun git dışı bir betikle (`gecici/yas_katmani/rapor_yaz.py`) üretilmesi engelleyici değil.** Raporda kullanılan ölçüm sayıları, git'teki araç `tools/yas_katmani.py` tarafından üretilen `models/yas_katmani_istanbul.json` dosyasından geliyor. Tablonun 38/38 eşleştiğini bağımsız olarak kontrol ettim; rapor git'e kendi metniyle girecek. Zayıf nokta: "Gözlem" bölümündeki bilgi amaçlı sayılar (16.681, ilçe başına ayrı değer sayısı) yalnızca git dışı `kontrol.py` ile üretiliyor. Bunlar kararın parçası değil. Öneri (engelleyici değil): Sakarya ölçümünde (6.3) rapor üretimi ve bu gözlem sayıları `tools/yas_katmani.py` içine alınsın, ya da raporda "gecici betikle üretildi, yeniden üretim için araç gerekmez, sayılar JSON'dan" notu yer alsın.

**Karar: KABUL.** Tur 1'in RED nedeni olan toplam boyut kaydı düzeltildi. Diğer bulgular Tur 1'deki gibi geçerli. WP00840 → WP00839 önerisi yöneticide açık kalıyor; bu görevin parçası değil.
