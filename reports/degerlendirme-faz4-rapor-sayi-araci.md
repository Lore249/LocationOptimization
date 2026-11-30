Karar: KABUL

# Değerlendirme: faz4-rapor-sayi-araci — Tur 3 (kullanıcı izniyle 3. tur)

Denetim zamanı: 2026-11-30 09:51–09:54 (+0300).

- Düzeltme görevi: tasks/faz4-rapor-sayi-araci-duzeltme2.md.
- Ajan raporu: reports/hesaplama-rapor-araci.md ("Düzeltme 2").
- Ürünler: tools/rapor_sayi_kontrol.py, tests/test_rapor_sayi_kontrol_duzeltme2.py (9 test fonksiyonu, parametreyle 17 test).
- Denetçi dosyaları (taslaklar, sentetik kök, audit betiği, git karşılaştırması): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\faz4\tur3.
- Önceki turların taslakları: scratchpad\faz4\taslak3.md ve scratchpad\faz4\tur2\ (taslak4.md, tr.md).
- Bütün `--json` çıktıları scratchpad'e yazıldı. reports/ altına yalnızca bu değerlendirme yazıldı.

## Özet

Tur 2'deki iki açık kapandı:

- Dizin yorumu artık hariç tutulan ve yasaklı dosyaları getirmiyor.
- Kör değerlendirme dosyalarının hepsi reddediliyor. data/firma, data/ham ve .gitignore'daki yollar da açıkça verildiğinde kod 3 ile reddediliyor.

Ana testlerde gerileme yok. Uydurma sayıların 21'de 20'si yakalanıyor; yakalanmayan tek sayı kaynakta gerçekten bulunuyor. .gitignore okuması 21 örnek yolda `git check-ignore` ile birebir aynı sonucu verdi. data/firma dosyalarının hiç açılmadığı bir audit kancasıyla doğrulandı.

## Kontroller

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | pytest | GEÇTİ | `python -m pytest -q` → `169 passed in 8.82s`. Üç araç test dosyası birlikte → `47 passed`. tests/test_rapor_sayi_kontrol_duzeltme2.py → `17 tests collected`. |
| 2a | Dizin yorumları (`reports`, `models`) | GEÇTİ | `yorum_dosyalari(['reports'])` 14 dosya döndürüyor; tur 2'de 59'du. siralama_h3.csv, degerlendirme-*, uzman-paketi/**, uzman-anahtar.md ve hesaplama-rapor-araci.md içinde **yok**. `models` 4 dosya döndürüyor: agirliklar.json, dogrulama.json, dogrulama_tekrar.json, duyarlilik.json. uzman-*.json **yok**. `data` yalnızca 1 dosya döndürüyor; firma/ham yok. `.` 69 dosya döndürüyor; içinde yasak ya da hariç dosya yok. Ad süzgecime takılan model-uzman-paketi.md, veri-uzman-haritalari.md ve tasks/faz2-uzman-paketi.md yasak listede değil; bunlar yasal ajan ve görev dosyaları. |
| 2b | Tur 1 raporundan alıntılı uydurmalar (`<!-- kaynak: reports -->`, tr.md) | GEÇTİ | **0/10 eşleşen, 10/10 yakalandı.** Tur 2'de 5 tanesi degerlendirme-faz4 dosyasından eşleşiyordu. |
| 2c | Açık yasak yollar | GEÇTİ | **Kod 3:** models/uzman-anahtar.json, uzman-secim.json, uzman-sizinti.json, uzman-duzeltme2-tani.json; reports/uzman-anahtar.md; data/firma/x.csv; data/firma; data/ham; data/ham/overture/x.csv; .pytest_cache/v/cache/lastfailed; .venv/x.json; tools/__pycache__/x.json; .env. Ek kaçış denemelerinde de kod 3: `reports/../data/firma/x.csv`, `Models/Uzman-Anahtar.JSON`, `DATA/FIRMA`. **Kabul ve uyarı:** açıkça verilen reports/siralama_h3.csv, reports/degerlendirme-kapi3.md ve reports/hesaplama-rapor-araci.md kod 0 ile kabul ediliyor, her biri için "UYARI açık hariç dosya kullanıldı: …" çıkıyor. |
| 3 | Gerileme (tur 2 ana testleri) | GEÇTİ | **taslak3.md (yorumsuz):** varsayılan küme 14 dosya; 21 uydurmanın 20'si yakalandı. Eşleşen tek sayı 0,923; reports/model-dogrulama.md'de gerçekten var (tur 2 ile aynı). **taslak4.md (yorumlu):** 20/21 uydurma yakalandı; doğru sayıların 12'si de 12'si atanan dosyada eşleşti. Kaynaksız bölümdeki 0,914 artık hesaplama-rapor-araci.md'den değil reports/model-dogrulama.md'den eşleşiyor, çünkü araç belgesi hariç tutuldu. Kapanış iki taslakta da tutarlı (38 ve 61). |
| 4 | .gitignore desen okuması | GEÇTİ (sınırlılıkla) | Araç .gitignore'dan 11 deseni okuyor: `.venv/`, `.env`, `data/firma/`, `data/ham/`, `__pycache__/`, `.pytest_cache/` ve 5 uzman dosyası. Her desen için en az bir örnek yol, ayrıca negatif örnekler (data/hamx/a.csv, data/islenmis/a.csv, reports/model-skor.md, models/agirliklar.json, alt/data/firma/x.csv) `git check-ignore --no-index` ile karşılaştırıldı: **21 yolda 0 uyuşmazlık.** Kökten bağlama doğru: alt/data/firma ignore değil. `.env` ve `__pycache__` her düzeyde eşleşiyor. **Mekanizma ad kuralından bağımsız mı:** sentetik kök (`--kok`) ve sentetik .gitignore ile sınandı (`gizli/`, `*.secret.json`, `/kokdosya.md`). Bu üç desene uyan yollar açıkça verilince kod 3; `.` dizin yorumunda dışarıda kaldılar, sayıları eşleşmedi. **Sınırlılık:** `!reports/istisna.secret.json` istisnasını git ignore saymıyor, araç yasak sayıyor (kod 3). Bu ihtiyatlı yönde bir fark ve raporda yazılı ("`!` istisnaları ve iç içe .gitignore yok sayılır"). |
| 5a | data/firma içeriği okunmuyor | GEÇTİ | Kodda dosya okuma yalnızca üç yerde: .gitignore (satır 256), `Kaynak` dosyası (satır 366) ve taslak (satır 428 ve 516-518). `Kaynak` yalnızca yasak süzgecinden geçmiş dosyalar için kuruluyor. Audit kancasıyla (`sys.addaudithook`, "open" olayı) sentetik kökte `.` dizin yorumu çalıştırıldı. Kök altında açılan dosyalar yalnızca **.gitignore** ve **reports/a.md**. data/firma/x.csv, data/ham/h.json, gizli/, *.secret.json ve models/uzman-secim.json **açılmadı**; o dosyalardaki gözcü sayılar eşleşmedi. Gerçek data/firma şu an 0 dosya. |
| 5b | `__main__` koruması; taslak | GEÇTİ | Satır 535-536. İçe aktarma çalışıyor ("import ok"). Denetimin başında ve sonunda 192 dosyanın md5'i aynı ("192 DOSYA DEGISMEDI"). `reports/rapor-taslak.md` yok. `--help` YASAK LISTE ve HARIC_VARSAYILAN listelerini ve çıkış kodlarını yazıyor. |

## Sınırlılıklar (kabulü engellemez, ajan raporunda büyük ölçüde yazılı)

1. Yorumsuz bölümde ayırt etme gücü sınırlı. Tur 2 ölçümüm: 2 haneli [0,1] değerlerin 94/101'i kaynakta bulunuyordu. Varsayılan küme şimdi 15 değil 14 dosya, ölçüm yeniden yapılmadı. Kapı 4'te "kaynaksız bölüm" uyarısı 0 olmalı.
2. Eşleşme, sayının doğru bağlamda (sütun, satır) geçtiğini denetlemez. Örneğin 0,923 başka bir anlamda geçtiği için uydurma olarak yakalanmadı.
3. .gitignore okuması tam git semantiği değil: `!` istisnaları ve iç içe .gitignore dosyaları yok sayılıyor. Fark ihtiyatlı yönde (fazla yasaklama).
4. "10dk" ve "100m" gibi bitişik yazımlar belirsiz sınıfına düşüyor ve çıkış kodunu 1 yapıyor.

## Yönetici için: kaynak yorumlarını kullanma (tur 2 önerisi geçerli)

- Her sayısal bölüm başlığının altına dosya yolu yorumu yazın. Örnekler:
  - Fırsat skoru, ilk-N ve sıralama aralığı: `reports/model-skor.md`
  - Veri ve künye: `reports/veri-h3-ozet.md; reports/veri-viirs-istanbul.md; reports/hesaplama-faz2-ozellikler.md`
  - Yöntem parametreleri: `reports/hesaplama-huff.md; reports/model-araclar.md`
  - Vekil doğrulama ve sınırlılıklar: `reports/model-dogrulama.md; reports/hesaplama-poi-market-haric.md`
  - Uzman süreci: `reports/model-uzman-paketi.md`
- Dizin yorumu artık güvenli, ama dosya yolu daha güçlü bir sınama sağlar.
- degerlendirme-* dosyalarını kaynak göstermeyin; araç açık verilince kabul edip yalnızca uyarı veriyor. reports/siralama_h3.csv'yi yalnızca kaçınılmazsa açıkça yazın; o bölümdeki ondalıklar neredeyse hiç sınanmaz.
- Sayıları Türkçe biçimde yazın ("19.405", "0,914"); sayı ile birim arasında boşluk bırakın.
- Hedef çıktı: eşleşmeyen 0, belirsiz 0, kaynaksız bölüm 0, açık hariç dosya uyarısı 0 (ya da gerekçeli), kapanış "tutarli".

## Kullanıcıya bakılacaklar

1. Gerçek taslak yazıldıktan sonra aracı çalıştırın. Eşleşmeyen ve belirsiz listesinde yanlış alarm (aralıklar, bitişik birimler) olup olmadığına gözle bakın.
2. Sıralama aralığı bölümünde reports/siralama_h3.csv'nin açık kaynak gösterilmesine izin verilsin mi? İzin verilirse araç "açık hariç dosya" uyarısı verir ve o bölümün ondalıkları zayıf sınanır.
3. JSON çıktısındaki `eslesenler[].dosya` alanına bakarak, her önemli sayının beklenen dosyadan eşleştiğini birkaç örnekte kontrol edin.
