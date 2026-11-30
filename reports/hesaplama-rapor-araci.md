# Hesaplama raporu: rapor sayı kontrol aracı

## Düzeltme 2 (tur 3, kullanıcı onayıyla)
Kaynak: tasks/faz4-rapor-sayi-araci-duzeltme2.md (değerlendirici tur 2 RED). Önce test (tests/test_rapor_sayi_kontrol_duzeltme2.py, 17 test), sonra kod.

1. **Hariç listesi her yolda:** `<!-- kaynak: reports -->` gibi DİZİN yorumu özyinelemeli açılırken HARIC_VARSAYILAN ve yasak liste uygulanır (hariç/yasak dosyalar sessizce dışarıda). Açıkça DOSYA verilirse: yasak listedeyse hata (kod 3); HARIC_VARSAYILAN'daysa (ör. siralama_h3.csv, degerlendirme-*.md) kabul edilir ve sonuçta/JSON `uyarilar` içinde "açık hariç dosya kullanıldı: yol" uyarısı çıkar.
2. **Yasak liste** (koddaki tek sabit: `YASAK_AD_PARCALARI`, `YASAK_YOLLAR` + .gitignore okuma; `--help`'te yazılı; açık verilirse kod 3, dizin açılırken sessizce dışarıda):
   - `.gitignore`'un yok saydığı tüm yollar. Desenler dosyadan okunur (git çağrılmaz); `!` ile başlayan istisna satırları dikkate alınmaz (basitleştirme); desen `/` içermiyorsa herhangi bir yol bileşeniyle, içeriyorsa kökten başlayan yol önekiyle fnmatch edilir.
   - adında `uzman-anahtar`, `uzman-secim`, `uzman-sizinti`, `uzman-duzeltme2-tani` geçen her dosya (reports/ ve models/ dahil).
   - `data/firma/` ve `data/ham/` altındaki her şey (yalnızca yol kontrolü; içerik okunmaz, test de içerik okunmadığını doğrular).
   `--kaynak` ile verilen yollara da yasak liste uygulanır.
3. **HARIC_VARSAYILAN'a eklendi:** reports/hesaplama-rapor-araci.md (örnek sayılar içeriyor). Liste artık: reports/siralama_h3.csv, reports/degerlendirme-*.md, reports/uzman-anahtar.md, reports/uzman-paketi/*, reports/hesaplama-rapor-araci.md.
4. **Testler:** dizin yorumları (reports, models) ile hariç ve yasak dosyaların gelmediği; models/uzman-anahtar.json, uzman-secim.json, uzman-sizinti.json, uzman-duzeltme2-tani.json, reports/uzman-anahtar.md, data/firma/x.csv, data/ham/y.csv, data/firma dizini ve .gitignore'daki bir yol açıkça verilince kod 3; açık verilen siralama_h3.csv / degerlendirme-*.md / hesaplama-rapor-araci.md için uyarı; gerçek .gitignore ile yasak_mi kontrolü; `--help` metni.
Doğrulama: `python -m pytest -q` → `169 passed in 9.16s` (önceki 152 + 17 yeni).
Ek bilinmeyen: .gitignore okuması tam git semantiği değildir (`!` istisnaları ve iç içe .gitignore dosyaları yok sayılır); yasak liste ad ve yol kurallarıyla birlikte çalıştığı için kör anahtar dosyaları bunlardan bağımsız korunur.

## Düzeltme 1 (tur 1/2, değerlendirici RED sonrası)
Kaynak: tasks/faz4-rapor-sayi-araci-duzeltme1.md, reports/degerlendirme-faz4-rapor-sayi-araci.md. Ana sorun: reports/siralama_h3.csv tek başına ~193 bin farklı değer içerdiği için uydurma sayıların çoğu "kaynakta var" çıkıyordu. Yapılanlar (önce test: tests/test_rapor_sayi_kontrol_duzeltme1.py, sonra kod):

1. **Bölüm bazında kaynak.** Başlığın (`#`..`######`) altına yorum yazılır; o bölümdeki ve alt başlıklarındaki sayılar (sonraki aynı/üst düzey başlığa kadar) yalnızca bu dosyalarda aranır:
   ```
   ## 4. Talep göstergeleri
   <!-- kaynak: reports/ozellik-ozet.md; features/talep.csv -->
   ```
   Yollar proje köküne göredir, `;` ile ayrılır, dizin de olabilir (özyinelemeli). Yol yoksa, proje dışındaysa ya da uzantısı csv/json/md değilse hata (çıkış kodu 3). Yorum yoksa varsayılan küme kullanılır ve çıktıda/JSON'da "kaynaksız bölüm" uyarısı listelenir. JSON'da her eşleşen sayı için `dosya` (ilk eşleşen dosya), `dosya_sayisi`, `bolum`, `kaynak_modu` yazılır.
2. **Varsayılan küme hariçleri** (koddaki tek sabit `HARIC_VARSAYILAN`, `--help`'te de yazılı): reports/siralama_h3.csv, reports/degerlendirme-*.md, reports/uzman-anahtar.md, reports/uzman-paketi/* ve taslağın kendisi. `uzman-anahtar.md` ve Düzeltme 2'deki yasak liste kaynak yorumunda verilse bile REDDEDİLİR (kod 3). Bir sayının büyük CSV'ye karşı denenmesi gerekirse yorumda açıkça yazılır (örn. `reports/siralama_h3.csv`).
3. **Taslakta Türkçe biçim kesin:** nokta + tam 3 rakam = binlik (19.405 = 19405; 1.234.567), virgül = ondalık (0,914), "1.234,5" geçerli. Taslakta İngilizce ondalık nokta (0.914, 1.2341) "biçim uyarısı" sınıfında raporlanır ve yine o değer olarak aranır. Kaynaklarda CSV/JSON nokta ondalık; MD'de her iki biçim.
4. **Tamsayı tam eşleşme:** ondalıksız yazılan sayı kaynakta tam eşit olmalı (88 ≠ 87,6; 1 ≠ 0,73). Ondalıklı sayıda yazılı-hane yuvarlama (ROUND_HALF_UP) kalır. Tamsayı yüzde (%50): 50 tam eşit ya da kesir olarak 2 haneye yuvarlanmış 0,50 (yüzdenin tamsayıya yuvarlanmasına denk).
5. **Tanımlayıcılarda kelime sınırı:** `(?<!\w)...(?!\w|[.,]\d)`, Python Unicode `\w` (Türkçe harfler dahil). "H3 res 1" ≠ "H3 res 10", "v2" ≠ "v20" ≠ "v2.2".
6. **Sessiz kaçırma yok:** "belirsiz" sınıfı: Türkçe harfe bitişik rakam (ışık2), harf+virgüllü sayı (AUC0,914), harfe bitişik rakam (12abc), Türkçe kurala uymayan ayırıcı düzeni (1,234,567; 1.2.3), bağlamdan çözümlenemeyen artık rakam dizileri. JSON'daki `kapanis` bölümü sayım kapanışıdır: taslaktaki tüm rakam dizileri = sayısal + tanımlayıcı + belirsiz + atlanan (URL, liste/başlık numarası, kaynak yorumu); ekrana da yazılır, tutarsızsa "TUTARSIZ". Belirsiz kayıt da çıkış kodu 1 verir (elle bakılmalı; bu bir tasarım seçimi, gerekirse sadece uyarıya çevrilebilir).
7. **Sağlamlık:** sayıya çevrilemeyen ya da aşırı büyük/küçük kaynak değerleri (örn. 9e6820, 1e999999) atlanır, sayısı `atlanan_kaynak_deger` olarak raporlanır; okunamayan dosya atlanır. Çıkış kodları: 0 = eşleşmeyen ve belirsiz yok; 1 = eşleşmeyen veya belirsiz var; 2 = taslak yok; 3 = kaynak/argüman hatası (beklenmeyen istisna dahil, "eşleşmeyen var" ile karışmaz).
8. **Gerçekçi test:** 6000 satırlık rastgele ondalıklı siralama_h3.csv; (a) varsayılan hariç listesiyle ve (b) bölüm yorumuyla (yalnızca küçük MD) uydurma ondalık yakalanıyor; yorum CSV'yi açıkça gösterirse eşleşiyor (nedenin CSV olduğunu kanıtlar). Değerlendiricinin somut örnekleri test edildi: 1.234 / 1.2341; 19.405 / 19.4049; 88 / 87,6; 1 / 0,73; "H3 res 1"; "v2"; "ışık2"; "AUC0,914"; 9e6820.

## Durum
Düzeltme 1 ve 2 tamamlandı, değerlendirici denetimi bekleniyor. Gerçek taslakla çalıştırılmadı; reports/rapor-taslak.md oluşturulmadı/değiştirilmedi.

## Girdi
- tasks/faz4-rapor-sayi-araci.md, tasks/faz4-rapor-sayi-araci-duzeltme1.md
- Çalışma zamanı: taslak (varsayılan reports/rapor-taslak.md), kaynaklar (bölüm yorumu ya da varsayılan reports/ ve features/ *.csv, *.json, *.md, yukarıdaki hariçlerle).

## Çıktı
- tools/rapor_sayi_kontrol.py
- tests/test_rapor_sayi_kontrol.py (12 test), tests/test_rapor_sayi_kontrol_duzeltme1.py (18 test), tests/test_rapor_sayi_kontrol_duzeltme2.py (17 test)
- reports/hesaplama-rapor-araci.md (bu dosya)

Kullanım: `python tools/rapor_sayi_kontrol.py [--taslak YOL] [--kaynak YOL ...] [--kok DİZİN] [--json ÇIKTI.json]`. `--kaynak` varsayılan kümeyi değiştirir (haric listesi yine uygulanır); bölüm yorumu varsa o bölüm için yorum geçerlidir.

## Ne yapıldı
İlk sürüm: sayı çıkarma (Türkçe/İngilizce), yazılı-hane yuvarlama (ROUND_HALF_UP, Decimal), yüzdenin iki biçimde aranması (%17,8 → 17.8 ve 0.178), tarih/sürüm tanımlayıcılarının ayrı sınıfta metin olarak aranması, taslağın kaynak sayılmaması, URL ve liste/başlık numaralarının atlanması, `--json`, `__main__` koruması. Düzeltme 1 yukarıda.

Tanımlayıcı desenleri (sırayla; bulunanlar sayı aramasından maskelenir):
- tarih: `(?<!\w)\d{4}-\d{2}-\d{2}(?!\w)`
- h3_cozunurluk: `(?<!\w)H3\s+res(olution)?\s*\d+(?!\w)`
- harfli_kod_surum: `(?<!\w)[A-Za-z]+\d+(\.\d+)*[A-Za-z0-9]*(?!\w)` (R2025A, V2.2, H3, km2, Q4)
Belirsiz desenleri tanımlayıcıdan önce uygulanır: Türkçe harf içeren ve rakam taşıyan sözcük; ASCII harf + rakam + virgül + rakam (AUC0,914).

Parametreler: yuvarlama modu yarı yukarı ve bağlam payı 30 karakter araç tasarımı seçimleridir; kalibre edilmedi (kalibrasyon gerektirmez).

## Doğrulama
- `python -m pytest -q` (tüm proje): `169 passed in 9.16s` (Düzeltme 2 sonrası; Düzeltme 1 sonrası 152).
- Sentetik başarı ölçütü ve yukarıdaki gerçekçi testler geçiyor; bilerek yanlış sayılar (varsayılan hariçle ve bölüm yorumuyla) yakalanıyor.
- Sağlama: sayım kapanışı testle doğrulandı (rakam dizisi toplamı = sınıfların toplamı); negatif sayılar işaretiyle karşılaştırılır; birim dönüşümü yok (değerler olduğu gibi karşılaştırılır); olasılık/hücre sayısı kavramı bu araca uygulanmaz. Taslak dosyası bayt olarak değişmedi (test). `__main__` koruması var. data/firma/ okunmadı. Gerçek taslak ve gerçek kaynaklarla çalıştırma yapılmadı.

## Bilinmeyenler
- Küçük sayılar (ör. 1, 5, 20) kaynaklarda tesadüfen eşleşebilir; eşleşme doğruluğu kanıtlamaz, yalnızca uydurma sayıyı yakalar. Bölüm bazlı kaynak yorumu bu riski azaltır ama sayının doğru bağlamda geçtiğini (hangi sütun/satır) denetlemez.
- Varsayılan kümede (yorumsuz bölüm) ayırt etme gücü hâlâ sınırlıdır; değerlendirici ölçümüne göre hariçlerden sonra bile 3 haneli [0,1] değerlerin yaklaşık %30'u ve 1.000-50.000 tamsayıların yaklaşık %1'i kaynakta bulunabiliyordu. Bu yüzden her sayısal bölümde kaynak yorumu önerilir; "kaynaksız bölüm" uyarısı bunu gösterir. Bu oranlar değerlendiricinin ölçümüdür, bu çalışmada yeniden ölçülmedi.
- Taslakta Türkçe biçim kesin varsayıldığı için nokta+3 rakamlı bir ondalık ("1.234" ondalık olarak yazılmışsa) binlik okunur; bu yanlış ret verebilir (kullanıcı kararı: Türkçe kesin).
- Belirsiz sınıf elle kontrol gerektirir ve çıkış kodunu 1 yapar; gerçek taslakta yanlış alarm (ör. "2020-2025" aralıkları: iki ayrı sayı olarak aranır; "100m" gibi bitişik birimler: belirsiz) çıkabilir.
- Sayı sözcüklerle yazılmışsa ("üç yüz") yakalanmaz; parçalı biçimli kaynak sayıları ("1 234") tek sayı okunmaz; Parquet/başka biçimler okunmaz.
- Gerçek taslakla henüz çalıştırılmadı.
