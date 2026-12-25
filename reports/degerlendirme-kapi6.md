Karar: RED

# Değerlendirme: Kapı 6 ön denetimi

Tarih: 2026-12-25. Görev: `tasks/faz6-kapi6-on-denetim.md`. HEAD 2f34359. Ortam: Mac, Python 3.15.3, numpy 2.5.5. Kapıyı yalnızca kullanıcı geçirir; bu rapor öneridir.

**Neden RED:** "python -m pytest -q geçiyor" maddesi bu bilgisayarda karşılanmıyor (5 test kalıyor). Uygulamayla ilgili denetlenebilen diğer maddelerin hepsi karşılandı. Kalan 5 testin uygulamanın gösterdiği sonuca etkisi bulunmadı.

## 1. Kapı 6 maddeleri

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | pytest geçiyor | **Karşılanmadı** | 1251 test; 4'ü her seferinde, 1'i neredeyse her seferinde kalıyor (bölüm 2) |
| 2 | Uygulama çalışıyor; üç örnek sorgu var | Karşılandı | Ayrı portta (8617) açıldı: ana sayfa 200, sağlık 200, yalnızca 127.0.0.1; sonra kapatıldı. `reports/uygulama-ornekleri.md` içinde 6 örnek var; 6'sının da kart metinleri, kalite açıklaması ve sınırlılık notu bugünkü çıktıyla aynı |
| 3 | Hatalı girdide açık mesaj; kapsanmayan ilçe seçilemiyor | Karşılandı | Silivri 38 seçenek arasında yok, zorla verilince reddediliyor. Bilinmeyen ilçe, katmanı olmayan şehir ve boş sonuç (Beyoğlu, "Az olsun") "Ne yapabilirsiniz" içeren mesaj veriyor |
| 4 | Sıra aralığı, kapsam uyarısı, kalite etiketi | Karşılandı | 2 şehir x 5 iş türü = 10 ekran: her birinde 3 kartta aralık, kapsam satırı ve etiket var. Biri eksikse sonuç gösterilmiyor. Testler: `test_uc_madde_her_sonuc_ekraninda_gorunur`, `test_ucmadde_biri_eksikse_sonuc_gosterilmez` |
| 5 | Yasak ifadeler yok | Karşılandı | 10 ekran (kapalı bölümler dahil) ve 30 dışa aktarım dosyasında 0 bulgu. Kullanıcıya dönük `uygulama-ornekleri.md` ve `sakarya-rapor.md` temiz; test var |
| 6 | Market etiketi daha zayıf, dosyadan okunuyor | Karşılandı | İstanbul: Market Zayıf (kırmızı kutu); Kafe, Ofis, Yazılım Sınırlı (turuncu). `test_kalite_dosya_degisince_etiket_degisir` geçiyor |
| 7 | Sınırlılık notu, tam metin, sürüm, atıf; ciro ve siyasi veri yok | Karşılandı | Sade not 10 ekranda görünür. Karar 51 metni kapalı bölümde ve İstanbul CSV/KML'de tam. "Ciro" yalnızca "içermez" cümlesinde geçiyor; siyasi veri yok. Sakarya CSV/KML'de karar 51 metni bilerek yok, yerine karar 59 ve 60 notları var |
| 8 | Sade arayüz | Karşılandı | 10 varsayılan ekranda kendi 12 terimlik taramamda bulgu 0; `test_varsayilan_ekranda_jargon_yok` geçiyor |
| 9 | Spor salonu ve yaş katmanı | Karşılandı | Ağırlıklar karar 54 ile aynı (0,35 / 0,15 / 0,10 / 0,15 / 0,25). Kalite kontrolü en çok 37/50, etiket iki şehirde de Zayıf. Yaş ölçümü "değişmiyor": İstanbul 38/38, Sakarya 16/16 ilçe; uygulamada yaş katmanı ya da süzgeci yok |
| 10 | Sakarya | Karşılandı | Dört iş türü "Henüz sınanmadı", spor salonu Zayıf. Karar 59 notu ekranda ve üç dosya türünde. İstanbul'un dört Spearman değeri Sakarya ekranında ve dosyalarında yok; karar 51 metni yalnızca kapalı bölümde "Sakarya için geçerli değildir" başlığı altında. Kapsam eksikliği (%32,2 / %9,0) ile iki "yapılamadı" gerekçesi `reports/sakarya-rapor.md` bölüm 6 ve 7'de |
| 11 | `data/firma` uygulamaya girmiyor | Karşılandı | `app/` içinde hiç geçmiyor; klasör boş ve git dışı |
| 12 | Uydu görünümü ve yerel bilgi kontrolü | **Kullanıcı bakacak** | Bu denetimin yapabileceği bir kontrol değil |

## 2. Testler

Komut: her test dosyası ayrı süreçte, en çok 6 paralel, `OMP_NUM_THREADS=2`. Tek parça `pytest -q` çalıştırılmadı. Toplanan test 1251, atlanan yok. Bu turda 1247 geçti, 4 kaldı. Beşinci test bu turda geçti, ayrıca yapılan 12 çalıştırmanın 12'sinde kaldı; yani sonucu kararsız.

**Dört `test_ozgu_*` testi (`tests/test_endeks.py`): eşit skorların kayan nokta yuvarlaması.** Yöneticinin iddiası doğrulandı.
- Uydurma verili testte iki satırın skoru kesirle tam olarak eşit (2/5). Test, yuvarlama gürültüsünün bu eşitliği bozmasını bekliyor; Mac'te bozulmuyor. Burada hatalı olan testin beklentisi.
- Gerçek verili üç test `tools/endeks_ozgu.py` içindeki 1e-9 tutarlılık denetiminde duruyor. Ham skor farkı en çok 3,3e-16. Endeksi farklı çıkan 494, 456 ve 378 hücrenin hepsi eşit skorlu gruplarda; fark en çok 0,011 puan.
- Denetim yalnızca bellekte gevşetilince JSON'da 7 sayı (en çok 0,0028), `reports/endeks-ozgu-fark-istanbul.md` içinde 2 satır (üçüncü ondalık) değişiyor.

**`test_git_kod_durumu_crlf_ve_degisiklik`: git ayarı.** Test, dosyayı `core.autocrlf=true` ile kaydediyor; denetlenen işlev git'i bu ayar olmadan çağırıyor. Ayar yalnızca bu deponun içinde açık, testin geçici deposunda yok. Bir kez geçmesi büyük olasılıkla git'in dosya zamanına bakan kısayolundan; bu kanıtlanmadı. Gerçek depoda işlev doğru çalışıyor: denenen 3 CRLF dosyanın 3'ü "HEAD ile aynı".

**Hüküm:** beş test de ürün sonucunu etkilemiyor. Uygulama `endeks_ozgu.py`'yi kullanmıyor ve hazır katmanları okuyor. Yine de madde "geçiyor" diyor ve bu bilgisayarda geçmiyor. Windows'taki 1251 sonucu (`reports/degerlendirme-faz6-yas-katmani-sakarya.md`) burada yeniden üretilemez.

**Ek bulgu, aynı neden:** `tools/bolge_birlestir.py` hesabı bellekte denendi; Mac'te 10 katmanın 10'unda "sağlama tutmadı" deyip duruyor. Dosyaya yazmıyor, bu yüzden bugünkü uygulama etkilenmiyor. Ama katmanlar bu bilgisayarda şu an yeniden üretilemez.

## 3. Bağımsız hesap

`tools/` kullanılmadan, ham sütunlardan yeniden hesaplandı. "Aralık", ağırlıklar 0,8-1,2 katı oynatılınca %5-%95 sıradır; veri hatasını ve işletme başarısını göstermez.

| Şehir, iş türü | Bölge | Hesap: sıra, skor, aralık | Dosya |
|---|---|---|---|
| Sakarya, market | Hendek | 1; 99,886830; 1-1 | aynı |
| Sakarya, market | Akyazı | 2; 99,800233; 2-3 | aynı |
| Sakarya, market | Serdivan | 57; 96,716186; 34-98 | aynı |
| Sakarya, spor salonu | Arifiye | 3; 99,385379; 3-7 | aynı |
| İstanbul, market | Güngören | 1; 99,845047; 1-2 | aynı |
| İstanbul, market | Kağıthane | 57; 97,191082; 42-69 | aynı |

- **Bütün katmanlar:** İstanbul 2.600, Sakarya 3.281 sıralanan bölge. Eşit skorlar yüzünden katman başına 2-44 bölge en çok 1 sıra oynuyor; en üstte etkilenen sıra 204. İlk 20 hiçbir katmanda değişmiyor.
- **Aralıklar:** İstanbul market, Sakarya market ve Sakarya spor salonunda bütün bölgelerde birebir aynı.
- **Rakip sayısı:** Sakarya marketten 5 bölgenin 35 hücresi doğrudan mağaza dosyasından sayıldı; 35'i de aynı.
- **Sakarya raporu:** ilk 10 aralıkları (1-10, 1-10, 1-11, 1-12, 1-72) ve ilçe dağılımları katmanlarla aynı.

## 4. Diğer kontroller
- `ileriye_kayit.py --dogrula`: TAMAM (14 dosya). `market_tek.py --dogrula`: TAMAM (3 dosya). Ad taraması: TEMİZ. `pip check`: sorun yok.
- Denetim öncesi ve sonrası 461 dosyanın SHA-256 değeri aynı. `data/uygulama/kullanim/` boş; ekran denetimi kayıt kapalıyken yapıldı.

## 5. Düzeltilecekler
1. `tests/test_endeks.py`, uydurma verili test: eşit skor üretmeyen değerler kullanılsın ya da eşitlik açıkça beklensin.
2. `tools/endeks_ozgu.py` tutarlılık denetimi ve ona bağlı üç test: eşit skorlardaki yuvarlama farkına dayanıklı olsun. Diskteki raporla birebir karşılaştıran test küçük sayısal farkı kabul etsin.
3. `tests/test_ileriye_kayit.py`: test `core.autocrlf` ayarını kendi geçici deposuna yazsın. Bilgisayarın genel git ayarına dokunmak gerekmez.
4. Düzeltmeden sonra 1251 test bu bilgisayarda yeniden çalıştırılsın. Dondurulan kayda bağlı dosyalar değişmesin; iki `--dogrula` yeniden TAMAM versin.

Seçenek: kullanıcı, Windows'taki 1251 sonucunu bu madde için yeterli sayabilir. Bu bir kapı kararıdır; yazılı verilmesi gerekir.

## 6. Engel olmayan notlar
- Katmanlar Mac'te yeniden üretilecekse `tools/bolge_birlestir.py` sağlaması için de 2. maddedeki düzeltme gerekir. Kullanıcı şimdilik yeniden üretim istemedi.
- Ertelenmiş iki küçük düzeltme duruyor (`tasks/faz6-rakip-suzgeci.md`): "düzey ortada çıkabilir" açıklaması ve `tests/test_rakip_gerekce.py` üst yazısı.
- Sakarya marketin ilk 3 kartında hem "çevredeki market başına düşen nüfus fazla" hem "kayıtlı rakip yok" yazıyor. Hesap hatası değil: ilki 1.500 m'ye, ikincisi 10 dakikalık yürümeye bakıyor. Okuyanı şaşırtabilir.

## 7. Yapılmayanlar
- Tarayıcıda görsel düzen, harita karoları ve Excel'de açılış denenmedi.
- Nüfus, gece ışığı ve Huff değerleri ham kaynaktan yeniden üretilmedi; özellik dosyalarındaki değerler esas alındı.
- `reports/kapi6-bolgeler.md` kapsam dışıydı, okunmadı.

Geçici dosyalar (`gecici/degerlendirme-kapi6/`): `bir.sh`, `kodlar.txt`, `log/`, `hesap.py`, `ozgu.py`, `ekran.py`, `ek.py`, `son.py`, `ekran_istanbul_market.txt`, `ekran_sakarya_market.txt`, `sha-once.txt`, `sha-sonra.txt`, `streamlit.txt`, `pid.txt`.

## Kullanıcıya bakılacaklar
1. Her şehirde en az 5 bölgeye uydu görünümünde bakın; Sakarya'da yerel bilginizle çelişen bölge var mı?
2. İndirilen CSV Excel'de düzgün açılıyor mu, harita ve kartlar tarayıcıda düzgün görünüyor mu?
3. Kalan 5 test düzeltilsin mi, yoksa Windows'taki sonuç bu madde için yeterli mi?
