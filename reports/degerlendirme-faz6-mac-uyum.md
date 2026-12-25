Karar: KABUL

# Değerlendirme: Mac/Windows uyumu, Tur 2

Tarih: 2026-12-25. Görev: `tasks/faz6-mac-uyum.md`, "Düzeltme 1". HEAD 2f34359, commit yok. Tur 1 (RED) metni aşağıda değişmeden duruyor. Kapı 6 geçmiş sayılmaz; kapıyı yalnızca kullanıcı geçirir.

**Özet:** RED maddelerinin üçü de giderildi. Yeni `agirlik_oynat` kayıtlı hiçbir çıktıyı değiştirmiyor. Son kodda, karar 62 değişiklikleri dahil, 1290 testin hepsi geçti.

**Kapı 6 pytest maddesi:** bu Mac'te karşılanıyor (1290/1290).

## 1. RED maddeleri

| Madde | Durum | Kanıt |
|---|---|---|
| Test girdisi platforma bağlı | Giderildi | Ağırlıklar tam sayıdan bölmeyle üretiliyor. Windows benzetimi 16/16 geçti (Tur 1'de 2 durum kalmıştı). `rng.uniform` çağrılırsa hata veren sürümle de geçiyor |
| Rapor: 14 dosya | Giderildi | 13 yazıyor; sayım 13 |
| Rapor: `rng.uniform` ve uç durumlar | Giderildi | İkisi de yazılmış. "5.000 ağırlığın 483'ü farklı" sayısını ben de 483 buldum |

## 2. `agirlik_oynat` değişikliği
Çarpma ve toplama artık ayrı adımlar. Kendi kesirli hesabımla 5, 6 ve 7 bileşende, iki aralıkta fark 0.

| Kayıtlı çıktı | Sonuç |
|---|---|
| 13 endeks parquet'i: `ham_skor`, `endeks`, `sira`, `sira_p5/p50/p95`, `p_ilk10`, `p_ilk20` | fark 0 |
| 10 bölge katmanı | 10/10 sağlama 1e-9 ile tuttu; `*_deneme.npy` bayt aynı; meta ve özet aynı; yalnızca `lat`/`lng` farklı (en çok 2,1e-14 derece) |
| `endeks_ozgu_fark_istanbul.json` | fark 0 |
| `skor_*.parquet` aralıkları; `duyarlilik.json` (denemelere bağlı 48 sayı) | fark 0 |
| `market_tek` ve `market_tek_sehir`, bellekte baştan | yalnızca `ham_cekim` son bitte farklı; skor, sıra ve aralıklar aynı |

İşlevi kullanan bütün araçlar bunlar: `endeks.py` (ve onu çağıran çalıştırıcılar), `endeks_ozgu.py`, `skor_calistir.py`, `bolge_birlestir.py`. `endeks_calistir.py` baştan çalıştırılmadı; kayıtlı bileşen sütunlarından yeniden hesap yapıldı. Diff'te tolerans ya da sağlama gevşemesi yok.

## 3. Platform taraması dürüst
- **`log1p`:** girdiler tam sayım ve dönüşüm sırayı koruyor. Bütün `p_` sütunları `ham_` sütunlarından yeniden kuruldu; 13 dosyada fark 0.
- **`corrcoef`:** yalnızca özet istatistikte; sıraya girmiyor.
- **Huff ve mesafe:** açık nokta olarak yazılmış, doğru. Bugünkü veride `p_cekim` aynı, ama özellik dosyaları Mac'te yeniden üretilirse bu garanti değil.
- **`math.fma`:** Windows'ta sınanmadığı yazılı. Sabit bit testi artık bunu orada gerçekten sınayabilir.

## 4. Testler

| Grup | Dosya | Paralel | Geçen |
|---|---|---|---|
| Diğer testler, `tools/test_huff.py` dahil | 50 | 6 | 1.031 |
| Uygulama ekranını açan beş dosya | 5 | 2 | 259 |
| **Toplam** | **55** | | **1290** |

- Toplanan 1290; kalan 0, atlanan 0. Artış: `test_skor.py` +1, yeni `test_uydu_notu.py` +23.
- Zaman aşımı görülmedi, tek başına yineleme gerekmedi. `test_uygulama_metin` 61 test, 32 saniye. Başka ajanın gördüğü 90 saniyelik aşım bu düzende yinelenmedi; yoğun paralel koşuda tekrarlayabilir.
- Karar 62'nin içeriği bu denetimin kapsamında değil; yalnızca testleri çalıştırıldı.

## 5. Diğer kontroller
- `ileriye_kayit` ve `market_tek` `--dogrula`: TAMAM. `spor_salonu_endeks --dogrula` iki şehirde tuttu.
- 146 veri, özellik, model ve ayar dosyasının SHA-256 değeri iş öncesiyle aynı. `market_tek.py` ve `poi_cek.py` değişmedi. Denetim sırasında hiçbir proje dosyası değişmedi.
- Ad taraması TEMİZ. Kullanım kaydı boş. Satır sonları her dosyada tek tip ve önceki biçimde.

## 6. Kalan maddeler (engel değil)
1. Windows'ta hiçbir şey çalıştırılmadı. "Windows'ta da aynı" iddiası, orada üretilmiş kayıtlı dosyalarla eşleşmeye ve işlem tanımına dayanıyor.
2. Huff ve mesafe hesabı platforma bağlı; özellik dosyaları yeniden üretilecekse önce ele alınmalı.

Yeni geçici dosyalar (`gecici/degerlendirme-mac-uyum/`): `bir2.sh`, `liste-a.txt`, `liste-b.txt`, `kodlar2.txt`, `log2/`, `sha-tur2.txt`, `bilesen.py`, `firsat2.py`, `duy.py`, `tur1.md`, `tur2.md`. `bit.py` ve `test_win_benzetim.py` genişletildi.

## Kullanıcıya bakılacaklar
1. Windows bilgisayara erişiminiz olursa orada `tests/test_skor.py` çalıştırılsın; Windows iddiasının tek doğrudan kanıtı bu olur.
2. Uygulamada harita altındaki "yaklaşık 0,8 km²" cümlesi tarayıcıda düzgün görünüyor mu?

---

# Tur 1 metni (değiştirilmedi)

Karar: RED

# Değerlendirme: Mac/Windows uyumu ve küçük metinler (Bölüm A ve B)

Tarih: 2026-12-25. Görev: `tasks/faz6-mac-uyum.md`. HEAD 2f34359, commit yok. Ortam: Mac arm64, Python 3.15.3, numpy 2.5.5. Bu rapor sıralama önerisi içermez; Kapı 6 geçmiş sayılmaz.

**Neden RED:** hesap doğru, veri değişmedi ve bu Mac'te 1266 testin hepsi geçiyor. Ama yeni "sabit bit" testinin girdisi platforma bağlı. Windows benzetiminde bu testin 4 durumundan 2'si kalıyor. Test tam da Windows'ta aynı sonucu göstermek için istenmişti; rapor da `math.fma` güvencesini ona dayandırıyor. Düzeltme küçük: yalnızca test girdisi ve rapor metni; hesap kodu değişmez.

**Kapı 6 pytest maddesi:** bu Mac'te bugünkü kodla karşılanıyor (1266/1266). Test dosyası düzeltilince ilgili dosya yeniden çalıştırılmalı.

## 1. Bulgu: sabit bit testi Windows'ta kalır

`tests/test_skor.py` ağırlıkları `rng.uniform(0.1, 1.0, k)` ile üretiyor. Bu işlev numpy'nin Mac ve Windows derlemelerinde son bitte farklı sonuç veriyor:

| Kanıt | Sonuç |
|---|---|
| Mac: `rng.uniform(0.1, 1.0)`, 100.000 değer | tek yuvarlamalı (FMA) hesaba 100.000'i eşit; ayrı yuvarlamalı hesaptan 24.790'ı farklı |
| Windows numpy 2.5.5 dosyası (`gecici/.venv-windows`, `_generator...pyd`) | FMA komutu 0; Mac dosyasında 60 |
| Test, ayrı yuvarlamalı ağırlıklarla | `test_agirlikli_toplam_sabit_bitler`: k=3 ve k=5 kaldı, k=6 ve k=7 geçti. Diğer 10 durum geçti |

Windows'ta çalıştırılmadı; sonuç ikili dosya incelemesi ve benzetimdir. Hata toplam işlevinde değil, testin girdisinde.

**Aynı neden ağırlık denemelerinde de var:** `agirlik_oynat` 0,8-1,2 aralığında `rng.uniform` kullanıyor. Eşit ağırlıklı denemede 1.000 x 5 ağırlığın 465'i son bitte farklı çıktı. Kayıtlı sonuca etkisi yok: ayrı yuvarlamalı ağırlıklarla 10 katmanın 10'unda sağlama tuttu ve `*_deneme.npy` farkı 0. Rapor bu farkı yazmıyor.

## 2. Testler
- Her dosya ayrı süreç, en çok 6 paralel, `OMP_NUM_THREADS=2`, `tools/test_huff.py` dahil: 54 dosya, toplanan 1266, geçen 1266, kalan 0, atlanan 0.
- `test_git_kod_durumu_crlf_ve_degisiklik`: 20/20. Genel git ayarında `core.autocrlf` yok; ayar testin geçici deposuna yazılıyor, denetlenen işlev değişmedi.

## 3. `agirlikli_toplam`
- **Platform bağımsızlığı:** işlem yalnızca eleman bazında çarpma, toplama ve `math.fma` kullanıyor. BLAS, numpy toplam indirgemesi, uzun double ve üstel/trigonometrik işlev yok. Satır alt kümesi ve bellek düzeni sonucu değiştirmiyor (k=1-12).
- **`math.fma`:** C kitaplığına bağlı tek işlem. Rapor, Windows'ta sınanmadığını açıkça yazıyor. Ancak "sabit bit testleri bunu sınar" cümlesi bölüm 1 yüzünden bugün geçerli değil.
- **Kayıtlı dosyalar:** kuralı kesirli aritmetikle kendim yazdım. `features/` içindeki 13 endeks parquet'inde `ham_skor` farkı 0 bit. Mac'in `@` sonucu 6.558-11.855 satırda farklıydı. `endeks`, `sira`, `sira_p5/p50/p95` farkı 0.
- **Sayı hatası:** rapor "14 endeks parquet'i" diyor; dosya sayısı 13 (8 İstanbul, 5 Sakarya).
- **k = 2 ve 3:** `endeks_ozgu_fark_istanbul.json` farkı 0; `@` ya da FMA ile 7 fark çıkıyor. `firsat_skoru.parquet` ve üç `skor_*.parquet` içinde skor, talep ve arz farkı 0.

| Uç durum | Eski | Yeni |
|---|---|---|
| Boş dizi, k=0, NaN, tek başına inf | aynı | aynı |
| Boyut uyumsuzluğu | `ValueError` | `ValueError` (metin farklı) |
| FMA adımında inf x 0 ya da inf - inf | NaN | `ValueError` |
| FMA adımında taşma | inf | `OverflowError` |
| Tek boyutlu B, iki boyutlu w | hesaplar | `ValueError` |

Son üç satır raporda yok. Girdiler 0-1 arası olduğu için bugünkü kullanımı etkilemiyor; hata sessizleşmiyor, görünür oluyor.

## 4. Bölge katmanları ve kalan farklar
- 10 katmanın 10'unda sağlama 1e-9 toleransla tuttu. `*_deneme.npy` bayt bayt, meta ve özet JSON değer olarak aynı. Sıralanan bölge: İstanbul 2.600, Sakarya 3.281.
- Katmanlarda yalnızca `lat` ve `lng` farklı (en çok 2,1e-14 derece). Eşit skorda sıra bölge kimliğiyle belirleniyor; koordinat sıraya girmiyor.
- Market hesabı bellekte yeniden çalıştırıldı: yalnızca `ham_cekim` farklı (İstanbul 4.409, Sakarya 1.370 hücre; göreli fark en çok 7e-16). `p_cekim`, skor, sıra ve aralıklar aynı. İki fark da raporda yazılı.

## 5. Koşullar

| Koşul | Sonuç |
|---|---|
| Tolerans, sağlama, atlama | Diff'te gevşeme yok; `tools/` içindeki eşikler aynı |
| `test_ozgu_alt_skor...` | Eşitliği tam değerlerle sınıyor (7/16, sıra 3-2-3-1); eskisinden sıkı |
| Üç gerçek verili `test_ozgu_*` | Değişmedi, geçiyor |
| `tools/endeks_rapor.py` | Tek satır; güvenli. Kafe eşik raporu diskteki ile aynı. Eski `@` ile de aynı çıkıyor; değişiklik zorunlu değil, tutarlılık için uygun |
| Veri | `data/uygulama`, `data/islenmis`, `features`, `models`, `config`: 146 dosyanın SHA-256 değeri iş öncesi listeyle aynı; bugün değişen dosya yok |
| `--dogrula` | `ileriye_kayit` TAMAM (14), `market_tek` TAMAM (3) |
| `market_tek.py`, `poi_cek.py` | Değişmedi |
| Ad taraması | TEMİZ |
| Kullanım kaydı | Boş |
| Satır sonları | Değişen 10 dosyada korundu (8 CRLF, 2 LF; önceki halleri de böyleydi) |
| `gecici/` | Git dışı; izlenen dosya 0 |
| Yasak ifade, ciro, siyasi veri | İki raporda yok |

## 6. Bölüm B: sorun yok
- Bölge alanı (h3, sıralananlar): İstanbul 0,8123-0,8170, Sakarya 0,8080-0,8177 km². "Yaklaşık 0,8" doğru.
- `app/sorgu.py` diff'i yalnızca iki hedef metin; hesap satırı değişmedi. Eski metinler `app/`, `tests/` ve örnek dosyasında kalmadı.
- Örnek dosyasında 6 satır değişti (0,7 → 0,8). Altı örneği uygulamada yeniden açtım: ekrandaki bütün metinler dosyada var, sonuçlar aynı.
- Örnek 1-4'te "Nerede?" seçeneği yalnızca İstanbul görünüyor. Açıklama kabul edilebilir: dosya, bu örneklerin Sakarya eklenmeden alındığını kendisi yazıyor.

## 7. Düzeltilecekler
1. `tests/test_skor.py`: `_girdi` ağırlıkları `rng.uniform` ile üretmesin; platformdan bağımsız girdi kullansın (ör. tam sayıdan bölme ya da sabit yazılmış değerler). Beklenen bitler yeniden hesaplanıp bağımsız kesirli referansla da karşılaştırılsın.
2. `reports/hesaplama-faz6-mac-uyum.md`:
   - "14 endeks parquet'i" 13 olsun.
   - `agirlik_oynat` içindeki `rng.uniform` farkı ve kayıtlı çıktıyı değiştirmediği yazılsın.
   - inf, taşma ve boyut davranışındaki değişiklik yazılsın.
3. Sonra `tests/test_skor.py` yeniden çalıştırılsın. `tools/` değişmezse tam takımı yinelemek gerekmez.

## 8. Yapılmayanlar
- Windows'ta hiçbir şey çalıştırılmadı.
- `endeks_calistir` ve `spor_salonu_endeks` baştan çalıştırılmadı; kayıtlı bileşen sütunlarından yeniden hesap yapıldı.
- Tarayıcıda görsel kontrol yapılmadı.
- Sanayi incelemesi dosyaları kapsam dışıydı.

Not: denetim bir kez oturum kapanınca kesildi. Test koşusu tamamlanmıştı; kesilen üç katman ve CRLF denemesi yeniden yapıldı. `gecici/degerlendirme-mac-uyum/head/` git worktree değildir, yalnızca `git show` çıktısıdır; `.git` içinde worktree ya da stash kaydı yok.

Geçici dosyalar (`gecici/degerlendirme-mac-uyum/`): `bir.sh`, `kodlar.txt`, `log/`, `sha-once.txt`, `head/skor_eski.py`, `bit.py`, `uc.py`, `katman.py`, `katman-son.txt`, `ozgu.py`, `alan.py`, `ekran.py`, `huff.py`, `rapor.py`, `firsat.py`, `uniform.py`, `oynat.py`, `test_win_benzetim.py`, `_generator.asm`, `_common.asm`, `mtrand.asm`.

## Kullanıcıya bakılacaklar
1. Windows bilgisayara erişiminiz olursa düzeltmeden sonra orada yalnızca `tests/test_skor.py` çalıştırılsın; Windows iddiasının tek doğrudan kanıtı bu olur.
2. Uygulamada harita altındaki "yaklaşık 0,8 km²" cümlesi tarayıcıda düzgün görünüyor mu?
