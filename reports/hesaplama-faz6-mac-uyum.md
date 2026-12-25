# Faz 6 — Mac/Windows uyumu, Bölüm A (sayısal uyum)

Tarih: 2026-12-25. Görev: `tasks/faz6-mac-uyum.md` Bölüm A.

## Durum
Düzeltme 1 uygulandı (ilk denetim: RED, `reports/degerlendirme-faz6-mac-uyum.md`); yeniden denetim bekliyor. Dur kuralı tetiklenmedi: kayıtlı `ham_skor` sütunları bit düzeyinde üretildi. Kapı 6 geçmiş sayılmaz.

## Girdi
`features/`, `models/`, `config/`, `data/islenmis/`, `data/uygulama/` (yalnızca okundu). `data/firma/` açılmadı. Parametre seçilmedi; ağırlıklar, seed ve deneme sayısı araçlardaki değerlerdir.

## Çıktı
| Dosya | Değişiklik |
|---|---|
| `tools/skor.py` | `agirlikli_toplam` BLAS'sız ve sırası tanımlı; `alt_skor` onu kullanır; `agirlik_oynat` `rng.uniform` yerine açık işlem sırası |
| `tools/endeks_ozgu.py` | 4 `@` yerine `agirlikli_toplam` |
| `tools/endeks_rapor.py` | 1 `@` yerine `agirlikli_toplam` (görevde adı geçmiyordu; eşit skor sırası rapora girdiği için eklendi) |
| `tests/test_skor.py` | yeni testler: kesirli aritmetik referansı, sabit bitler, bellek düzeni, boyut hatası |
| `tests/test_endeks.py` | uydurma verili test: ikili kesirli değerler, eşitlik açıkça sınanır |
| `tests/test_ileriye_kayit.py` | `core.autocrlf` testin geçici deposuna yazılır |

## Ne yapıldı
Bulunan toplam (k = bileşen sayısı, her satır ayrı; "FMA" = `math.fma`, tek yuvarlama):
- k < 4: soldan sağa, her çarpım ve toplama ayrı yuvarlanır.
- k >= 4: dört şerit, `s = (p0 + p2) + (p1 + p3)`. Kalan 1 ise `fma(a, s)`; 2 ise `t = fma(a, yuvarla(b))`, `s + t`; 3 ise `t = fma(c, fma(a, yuvarla(b)))`, `s + t`.

Bu kural kayıtlı 13 endeks parquet'inin (k = 5, 6, 7) `ham_skor` sütununda 0 bit farkı veriyor. Aynı girdide bu Mac'in `@` sonucu dosya başına 6.558-11.855 satırda farklıydı. Özgü alt skorlar (k = 2, 3) Windows'ta sütun düzenli diziyle hesaplanmıştı; soldan sağa toplam `models/endeks_ozgu_fark_istanbul.json` ile 0 fark veriyor, FMA'lı adaylar vermiyor.

**Düzeltme 1: `rng.uniform` platforma bağlıydı.** numpy'nin Mac derlemesi `alt + (ust - alt) * r` adımını tek yuvarlamayla (FMA) yapıyor; denetimde Windows numpy dosyasında FMA komutu bulunmadı. Bu iki yerde etki ediyordu:
- İlk sürümdeki sabit bit testinin ağırlık girdisi (Windows benzetiminde 4 durumun 2'si kalıyordu). Ağırlıklar artık tam sayıdan bölmeyle üretiliyor; beklenen bitler yeniden hesaplandı, kesirli referans testi aynı girdiyle geçiyor.
- `agirlik_oynat`: artık `rng.random` sonrası çıkarma, çarpma ve toplama ayrı numpy işlemleri (ayrı yuvarlama; yönetici kararı). Bu Mac'te ana aralıkta 5.000 ağırlığın 483'ü eski `uniform` sonucundan son bitte farklı. Koşul sağlandı: hücre `sira_p5/p50/p95`, `p_ilk10/20`, `ayirt_edilemez` (13 parquet'te 0 fark), 10 `*_deneme.npy` (bayt aynı), geniş oynatma özetleri, `endeks_ozgu` JSON'u, `duyarlilik.json` ve market araçları aynı. Geri alma gerekmedi. İşlev için kesirli referanslı sabit bit testi eklendi.

**Değişen uç durumlar** (`agirlikli_toplam`): FMA adımında `inf x 0` ya da `inf - inf` artık NaN yerine `ValueError`; FMA adımında taşma inf yerine `OverflowError`; tek boyutlu B ya da iki boyutlu w artık `ValueError`. Bugünkü girdiler 0-1 arasında olduğu için kullanım etkilenmiyor.

## Doğrulama
**10 bölge katmanı** (`tools/bolge_birlestir.py`, bugünkü toleranslar):

| Şehir | İş türü (5) | Sağlama | Bölge / sıralanan | `*_deneme.npy` | meta ve özet JSON |
|---|---|---|---|---|---|
| İstanbul | market, kafe-restoran, ticari ofis, yazılım ofisi, spor salonu | 5/5 tuttu | 3.395 / 2.600 | 5/5 bayt aynı | değer aynı |
| Sakarya | aynı beşi | 5/5 tuttu | 5.104 / 3.281 | 5/5 bayt aynı | değer aynı |

Katman parquet'lerinde `lat` ve `lng` dışındaki bütün sütunlar (`skor`, `sira`, `sira_p5/p50/p95` dahil) aynı. `lat`/`lng` en çok 2,2e-14 derece farklı (İstanbul 1.062/1.012, Sakarya 1.598/1.794 satır): `h3.cell_to_latlng` platform matematik kütüphanesinden geliyor; ağırlıklı toplamla ilgisi yok, sıraya girmiyor.

**Araçların yeniden çalıştırılması** (proje içi kopya `gecici/mac-uyum/kopya/`; gerçek dosyalara yazılmadı):
- `skor_calistir`: `firsat_skoru.parquet`, `models/skor_*`, `duyarlilik.json`, `agirliklar.json` aynı; `siralama_h3.csv` satır sonu dışında aynı.
- `endeks_calistir` (iki şehir): kayıtlı endeks parquet'leri ve özet JSON'lardaki ortak bölümler aynı (`sira_p5/p50/p95`, geniş oynatma, bileşen çıkarma dahil). Sakarya'da kayıtlı olmayan üç market biçimi dosyası da üretildi; karşılaştırılacak karşılığı yok.
- `spor_salonu_endeks --hesapla` (iki şehir): aynı; `--dogrula` iki şehirde tuttu.
- `market_tek` (İstanbul; dondurulmuş, kopyada kayıt dosyası kaldırılarak) ve `market_tek_sehir` (Sakarya): `ham_skor`, `endeks`, sıra ve aralıklar aynı. Yalnızca Huff sütunu (`ham_cekim` / `cekim_market_a18`) son bitlerde farklı (özet JSON'da en çok 1,8e-12); `p_cekim` aynı. Bu fark ağırlıklı toplamdan değil, platformun matematik/BLAS işlemlerinden.
- `endeks_rapor` (İstanbul): özgü fark JSON'u ve raporu, kafe eşik raporu aynı. `endeks-ilk20-ilceler` raporundaki fark sonradan eklenmiş karar 50 notudur; `model-faz5-market-tek.md` farkı sonradan eklenen dış kontrol/kayıt satırları ve elle metin düzeltmeleridir.

**Kontroller**
- Hücre sayısı: İstanbul 18.071, Sakarya 22.849 (girdiyle aynı). Ağırlık toplamı denetimi araçların içinde geçti. Toplam, negatif olmayan bileşen ve ağırlıklarla çalışır; olasılık ve birim dönüşümü yok.
- `git diff tools/` içinde tolerans satırı değişikliği yok.
- SHA-256: `data/uygulama`, `data/islenmis`, `features`, `models`, `config` altındaki 146 dosya iş öncesi ve sonrası aynı.
- `ileriye_kayit.py --dogrula`: TAMAM (14 dosya). `market_tek.py --dogrula`: TAMAM (3 dosya). Ad taraması: TEMİZ.
- Testler (ilk turda 15 ilgili dosya; Düzeltme 1 sonrası skor, endeks, ileriye_kayit, bolge, bolge_spor_salonu, market_tek, market_tek_karsilastirmasiz, geriye_test, geriye_test_market_tek, spor_salonu_endeks yinelendi): skor 24, endeks 54, ileriye_kayit 40, bolge 29, bolge_spor_salonu 12, spor_salonu_endeks 16, market_tek 23, market_tek_karsilastirmasiz 12, geriye_test 75, geriye_test_market_tek 14, dogrulama 16, sehir_calistiricilar 30, siralama 5, merkezilik 25, uzman 11; hepsi geçti. Dört `test_ozgu_*` geçti. `test_git_kod_durumu_crlf_ve_degisiklik` 20/20. Tam takım bu görevde çalıştırılmadı (denetimde).
- Süre: bir bölge katmanı (1.000 deneme) 5-8 sn; `endeks_calistir` şehir başına 57-75 sn.

## Platforma bağlı kalan işlemler (tarama; değiştirilmedi)
| İşlem | Yer | Sıraya etkisi |
|---|---|---|
| `yuzdelik_sira`, `sira_min`, `sirala`, `1 - p`, kümeleşme C | skor yolu | yok: karşılaştırma, sıralama ve tek IEEE işlemleri |
| `np.percentile`, `np.bincount`, toplamlar | skor yolu | bağımlılık bulunmadı (ayrı işlemler / yalnızca toplama); kayıtlı çıktılar aynı |
| `np.log1p` (D_log1p; ticari ofis, yazılım ofisi) | `endeks.py` | platform matematik kütüphanesi; hemen ardından yüzdelik sıra geldiği ve girdiler tam sayım olduğu için sıra değişmiyor. Kanıt: yeniden üretilen `p_` sütunları aynı |
| `np.corrcoef` (BLAS) | `siralama.spearman` | yalnızca özet istatistik; sıraya girmiyor |
| Huff (`**`), mesafe (`sin`, `cos`) | `huff.py`, `mesafe.py`, market araçları | **açık nokta:** `ham_cekim` Mac'te son bitte farklı. `p_cekim` bu veride aynı çıktı; Windows'ta eşit olan iki çekim Mac'te ayrışırsa (ya da tersi) yüzdelik değişebilir. Özellik dosyaları yeniden üretilecekse ayrıca ele alınmalı |
| `h3.cell_to_latlng` | `bolge_birlestir.py` | yalnızca `lat`/`lng`; sıraya girmiyor |

## Bilinmeyenler
- Windows'ta çalıştırılamadı. "Windows'ta da aynı" sonucu şuna dayanır: işlem yalnızca IEEE çarpma, toplama ve `math.fma` kullanır; Windows'ta üretilmiş kayıtlı dosyalarla bit düzeyinde eşleşir. Windows'taki `math.fma`'nın doğru yuvarladığı orada sınanmadı (`tests/test_skor.py` sabit bit testleri bunu sınar).
- k = 4 ve k >= 8 için kayıtlı Windows çıktısı yok; kural orada tanımlı ve platformdan bağımsız, ama eski `@` ile aynı olduğu kanıtlanmadı. Bugünkü profillerde bu k değerleri yok.
- k < 4 kuralı yalnızca özgü fark JSON'una karşı sınandı; `alt_skor` (Faz 2 `talep_skoru`, `arz_skoru`) `firsat_skoru.parquet` eşleşmesiyle sınandı.
- `lat`/`lng` ve Huff sütunlarındaki son bit farkları giderilmedi (kapsam dışı). Katmanlar Mac'te `--yeniden` ile yazılırsa dosya SHA'ları bu yüzden değişir.
- `tools/spor_salonu_endeks.py` doğrulamasındaki `P @ w` bırakıldı: yalnızca 1e-9 sapma denetimi, çıktı üretmez.
- Siralama ölçütlerindeki BLAS kullanan istatistikler (ör. korelasyon) ayrıca incelenmedi; karşılaştırılan JSON'larda fark çıkmadı.

## Geçici dosyalar
`gecici/mac-uyum/` (git dışı; pytest bu klasörü taramaz): `sha-once.txt`, `sha-sonra.txt`, `ara.py`, `aday.py`, `ozgu.py`, `duzenle.py`, `duzenle2.py`, `duzelt1.py`, `rapor1.py`, `kosul.py`, `aralik.py`, `dogrula_katman.py`, `karsilastir.py`, `*.log`, `kopya/` (girdilerin APFS klonu; işletme adı içeren veri de var, silinebilir).
