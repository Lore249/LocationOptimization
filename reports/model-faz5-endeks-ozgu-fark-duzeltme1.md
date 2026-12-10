# Model ajanı raporu: Faz 5 Adım 5.3d düzeltme 1 (göreli fark hücre tablolarının kaldırılması, İstanbul)

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1.md`. Ajan: model-ajani. Tarih: 2026-12-10. Dayanak: kullanıcı kararı (2026-12-10). Değerlendirici denetimi bekliyor; bu rapor bir başarı iddiası taşımaz.

## Durum
İstenen değişiklikler yapıldı ve test edildi; denetim kararı degerlendirici ve kullanıcıdadır. Endeks, profil, ağırlık ve ilk 20 ilçe raporu bayt düzeyinde aynıdır (aşağıdaki SHA-256 tablosu). Ciro, satış veya yaya sayısı üretilmedi; siyasi veri kullanılmadı.

## Ne yapıldı
1. `tools/endeks_ozgu.py` (üretici kod; rapor elle düzenlenmedi):
   - Rapor bölümünden göreli fark hücre tablosu (`### n.2 Göreli fark ...`) ve ona bağlı ilçe sayım özeti çıkarıldı. Bölüm 1, Bölüm 2 özet tabloları (fark sütunları dahil), profiller arası örtüşme, Spearman satırı, özgü alt skor listeleri (3.1, 4.1, 5.1) ve Sınırlılık bölümü (karar 29 cümlesi birebir) kaldı.
   - "Sıra aralığı yöntemi" paragrafındaki göreli fark cümlesi sadeleştirildi: özet ölçüler (Spearman, örtüşme, sıra ortancası) sıra aralığı kullanmadığı için yalnızca özgü alt skor yöntemi anlatılıyor; fark sıra aralıklarının hücre tablosuyla birlikte raporda gösterilmediği ve ham değerlerin `models/endeks_ozgu_fark_istanbul.json` içinde durduğu belirtildi.
   - Yeni fonksiyonlar: `tek_poi_sicramasi` (bileşen sayımı 0'dan 1'e çıkınca endeksin önce/sonra değeri), `yuvarla_tam`, `tek_poi_cumle`. `hesapla` sonucuna `tek_poi_ornek` anahtarı eklendi.
2. Raporun Bölüm 2'sine (özet tablolarının ve örtüşme/Gözlem paragrafının altına, ayrı paragraf) kullanıcının cümlesi eklendi.
3. Rapor ve JSON, yalnızca özgü fark üretici zinciriyle yeniden üretildi (`endeks_ozgu.hesapla` + `endeks_ozgu.rapor`); `endeks_rapor.main`'in diğer çıktıları (kafe eşik duyarlılığı, ilk 20 ilçe raporu) yeniden yazılmadı.
4. `reports/model-faz5-endeks.md` Bölüm 9.10'a "Düzeltme 1" paragrafı eklendi ("özet ölçüler; hücre tablosu kullanıcı kararıyla (2026-12-10) kaldırıldı" ve aynı örnek cümle). Bu bölümdeki mevcut atıflar zaten özet ölçülere ve ilçe/sıra ortancalarına yönelikti; silinen hücre tablosuna doğrudan sayı atfı yoktu.

## Örnek sayılarının kodla üretimi
Yöntem (`tek_poi_sicramasi`): yazılım ofisi, bileşen `sektor_kumesi` (log(1+x) formu, ağırlık 0,25). Sayımı 0 ve sayımı 1 olan hücrelerin normalize değerleri (`p`) tektir (0,3572 ve 0,7599); ham skor artışı = 0,25 × (0,7599 − 0,3572) = 0,10066. Referans hücre, ham skor dağılımının q. yüzdeliğine (`np.percentile`) eşit ham skorlu, dağılıma eklenmiş bir hücredir; önce/sonra endeks `100 × yuzdelik_sira` ile bu dağılımda hesaplanır. Çapraz kontrol: sayımı 0 olan gerçek hücrelerden endeksi q'ya en yakın olan, ham skoru aynı artışla yükseltilerek.

| Yüzdelik | Referans hücre önce → sonra (ham değer) | Yuvarlı | Gerçek hücre çapraz kontrol önce → sonra | Yuvarlı |
|---|---|---|---|---|
| 20. | 20,00 → 52,18 | 20 → 52 | 20,00 → 52,18 | 20 → 52 |
| 90. | 90,00 → 97,44 | 90 → 97 | 88,75 → 96,49 | 89 → 96 |

Kullanıcının örneği (20'den 52'ye) ve değerlendiricinin yaklaşık ölçümü (90 → 97) referans hücre için aynen çıktı; kod farklı bir değer vermedi. Fark yalnızca gerçek hücre çapraz kontrolündedir: sayımı 0 olan hiçbir hücrenin endeksi tam 90 değildir (en yakını 88,75), bu yüzden gerçek hücre için 89 → 96 çıkar. Bu fark raporun Bölüm 2 paragrafında da açıkça yazılıdır. Basitleştirme: tek hücre değiştiğinde diğer hücrelerin normalize değerlerindeki kayma (18.071 aday içinde bir hücre) yok sayılır; ayrı bir betikle tam yeniden hesap (sayım 1'e çekilip tüm yüzdeliklerin yeniden kurulması) gerçek hücreler için 52,18 ve 96,49 verdi, yani fark ihmal edilebilir.

Raporda eklenen paragraf (kodla üretildi): "Göreli fark ilk 20 listeleri, tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler içerebilir (örnek: 20'den 52'ye); bu yüzden hücre tablosu verilmedi ve tablo yer önerisi değildir." Ardından örnek hesabın ayrıntısı gelir. Cümleyi "içerebilir" diye yumuşattım: kullanıcının metni "hücreler ... bu yüzden tablo yer önerisi değildir" biçimindeydi ve görev dosyası cümleyi anlamlı bir Türkçe cümleye yerleştirmemi istiyordu. "Ağırlıkla bu hücrelerdir" demedim, çünkü bu yalnızca yazılım listesi için ölçüldü (değerlendirici: 20 hücrenin hepsinde sayım 1); kafe ve ofis listeleri için bu iddia bu görevde ölçülmedi.

## Doğrulama (grep ve testler)
- `grep "Göreli fark (endeks" reports/endeks-ozgu-fark-istanbul.md`: eşleşme yok. Başlıklar: 1, 2, 3 (yalnızca 3.1), 4 (yalnızca 4.1), 5 (yalnızca 5.1), Sınırlılık.
- Karar 29 cümlesi raporda 2 kez birebir geçiyor (üst bölüm ve Sınırlılık); "ciro" yalnızca olumsuz biçimde, "başarılı" yok, mutlak yerel yol yok.
- `.venv/Scripts/python.exe -m pytest -q`: 331 geçti (328 + 3 yeni). Yeni testler (`tests/test_endeks.py`): `test_tek_poi_sicramasi_sentetik` (sentetik veriyle el hesabı, hata durumları), `test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok` (cümle biçimi, sayısız yedek cümle), `test_ozgu_rapor_gercek_dosyalarla_fark_hucre_tablosu_kaldirildi` (gerçek dosyalarda 20 → 52 ve 90 → 97, hücre tablosu başlıklarının yokluğu, 3.1/4.1/5.1 ve Bölüm 2 varlığı).

## SHA-256 önce / sonra (ilk 16 karakter)
| Dosya | Önce | Sonra | Aynı |
|---|---|---|---|
| `features/endeks_istanbul_kafe_restoran.parquet` | 3a7dfc2612367ff6 | 3a7dfc2612367ff6 | evet |
| `features/endeks_istanbul_ticari_ofis.parquet` | 4b680f9aeeadb28a | 4b680f9aeeadb28a | evet |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | ba1b3869cb7aa093 | ba1b3869cb7aa093 | evet |
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | evet |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | evet |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | evet |
| `models/profiller/kafe_restoran.json` | 3f2ffc2dd769eded | 3f2ffc2dd769eded | evet |
| `models/profiller/ticari_ofis.json` | 13749014c7c0ad22 | 13749014c7c0ad22 | evet |
| `models/profiller/yazilim_ofisi.json` | 49253dab99948758 | 49253dab99948758 | evet |
| `models/profiller/market.json` | 0da5f982b1050c84 | 0da5f982b1050c84 | evet |
| `models/agirliklar.json` | 563d9a0167231121 | 563d9a0167231121 | evet |
| `reports/endeks-ilk20-ilceler-istanbul.md` | fbccc6f20b952fa8 | fbccc6f20b952fa8 | evet |
| `reports/endeks-ozgu-fark-istanbul.md` | 0e3ce48f685d3987 | c2023a2db739e8cd (tur 1; tur 2'de yeniden üretildi, aşağıya bakın) | hayır (beklenen) |
| `models/endeks_ozgu_fark_istanbul.json` | 41d6554a5e689122 | 3dbe70dc4329b599 | hayır (yalnızca `tek_poi_ornek` eklendi; git diff: 23 ekleme, 0 silme) |
| `reports/model-faz5-endeks.md` | effb3c146eb61130 | ced16253631cffce | hayır (beklenen; Bölüm 9.10 paragrafı) |

Bu tablo tur 1 durumudur. Karşılaştırma `diff` ile tam 64 karakterlik özetler üzerinden yapıldı; yalnızca son üç satır farklıdır.

## Değişen dosyalar
`tools/endeks_ozgu.py`, `tests/test_endeks.py`, `reports/endeks-ozgu-fark-istanbul.md` (yeniden üretildi), `models/endeks_ozgu_fark_istanbul.json` (yalnızca `tek_poi_ornek` eklendi), `reports/model-faz5-endeks.md` (Bölüm 9.10), bu rapor.

## Bilinmeyenler ve riskler
- Bölüm 2 özet tablosunda "Fark ilk 20 ilçe özeti" sütunu (ilçe adı ve hücre sayısı) duruyor, çünkü görev dosyası özet tablo fark sütunlarının kalmasını istiyor. Bu sütun, kaldırılan hücre listelerinden türeyen ilçe sayımlarıdır; kullanıcının kararı yalnızca hücre tablolarını kapsıyorsa uygundur, ilçe sayımlarını da kapsıyorsa sütun ayrıca kaldırılmalıdır. Karar kullanıcı/yöneticidedir.
- Göreli fark ilk 20 listelerinin tek POI sıçramalarına dayandığı yalnızca yazılım ofisi için ölçüldü (değerlendirici raporu); kafe ve ofis listeleri için aynı mekanizma bu görevde yeniden ölçülmedi. Eklenen cümle bu yüzden "içerebilir" biçimindedir.
- Örnek sayılar bir ham skor yüzdeliğindeki sanal/gerçek hücre için tek bileşenli bir duyarlılık hesabıdır; gerçek bir yer önerisi, doğrulanmış bir etki veya kanıt değildir. Sıçrama büyüklüğü `log(1+x)` formuna, bileşen ağırlığına (0,25, geçici onaylı) ve normalize değerlerin yüzdelik yapısına bağlıdır.
- Fark sıra aralıkları (p5–p95, ilk 20'de kalma) JSON'da duruyor ama raporda artık görünmüyor; başka bir belge bu aralıklara atıf yapıyorsa güncellenmesi gerekebilir (bu görevde taranmadı, yalnızca `reports/model-faz5-endeks.md` kontrol edildi).
- Başka raporlarda (ör. değerlendirici raporu, görev dosyaları) eski 3.2/4.2/5.2 bölümlerine atıf kalmış olabilir; tarihsel belgeler olduğu için değiştirilmedi.

## Tur 2 (değerlendirici RED sonrası; görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1-tur2.md`)

Değerlendirici bulguları doğruydu: (1) tur 1'de disk raporu, kod son değiştirildikten önce üretilmişti ("yuvarlandır" yazımı kodda "yuvarlanmıştır" olarak düzeltilmiş ama rapor yeniden üretilmemişti); mevcut testler raporu bellekte ürettiği için bu kaymayı yakalamıyordu. (2) `tek_poi_cumle` içinde sabit `'den`/`'ye` ekleri vardı ve "90'den" yanlıştı.

**Yapılanlar**
- `tools/endeks_ozgu.py`: sabit ekler kaldırıldı. Ekleri sayının okunuşunun son sözcüğüne göre (art/ön ünlü, ünlüyle/ünsüzle bitiş) üreten `tr_den` ve `tr_e` yardımcıları eklendi (0-999; dışı `ValueError`). Cümlede kullanılır: "20'den 52'ye", "90'dan 97'ye". Çapraz kontrol kısmı ek gerektirmeyen "89 → 96" biçimindedir. Kullanıcı cümlesindeki "(örnek: 20'den 52'ye)" doğru ekle korundu.
- Rapor yalnızca özgü fark zinciriyle (`endeks_ozgu.hesapla` + `endeks_ozgu.rapor`) güncel kodla yeniden üretildi. Üretim sonrası ayrı bir denetimde diskteki dosya, kod çıktısıyla karakter karakter aynı bulundu (`rapor_birebir True`). Diskte "yuvarlandır" ve "90'den" için eşleşme sayısı 0.
- `tests/test_endeks.py`: iki yeni test, bir düzeltme.
  - `test_turkce_ek_yardimcisi`: 25 sayı için çıkma/yönelme eki (0-9, onlar, 52, 89, 96, 97, 100, 106) ve aralık dışı hata.
  - `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni`: diskteki `reports/endeks-ozgu-fark-istanbul.md` ve `models/endeks_ozgu_fark_istanbul.json` dosyalarını varsayılan parametrelerle üretilen kod çıktısıyla karşılaştırır. Atlanma koşulu: endeks parquet dosyaları (git dışı) veya diskteki rapor/JSON yoksa `pytest.skip`; neden mesajda yazılıdır (girdi olmadan eşleşme denetlenemez). Bu test, rapor yeniden üretilmeden önce çalıştırıldığında beklendiği gibi başarısız oldu (disk raporu eski "yuvarlandır" / "90'den" metnini taşıyordu); yeniden üretimden sonra geçiyor.
  - Mevcut test beklentisi "90. yüzdeliğinde 90'dan 97'ye" olarak düzeltildi.
- "Fark ilk 20 ilçe özeti" sütununa dokunulmadı (kapsam dışı; ayrı düzeltme).

**Yeni SHA-256 (üretilen dosyalar, tam)**
| Dosya | Tur 1 | Tur 2 |
|---|---|---|
| `reports/endeks-ozgu-fark-istanbul.md` | c2023a2db739e8cd3676cc3e74ba668ae965fe9482714e8775112ca8c59db825 | 9d69f1777aab37ac96d176fc19bcd68ee3bc38d0f32c4438d82bb5b15763f6ba |
| `models/endeks_ozgu_fark_istanbul.json` | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 (aynı) |
| `reports/model-faz5-endeks.md` | ced16253631cffce57e9e2265b71d707f6342aace178af5180636070197f3583 | ced16253631cffce57e9e2265b71d707f6342aace178af5180636070197f3583 (aynı; bu turda dokunulmadı) |

**Korunan dosyalar, tur 2 öncesi / sonrası SHA-256 (ilk 16 karakter; `diff` ile tam özetler de aynı)**
| Dosya | Önce | Sonra | Aynı |
|---|---|---|---|
| `features/endeks_istanbul_kafe_restoran.parquet` | 3a7dfc2612367ff6 | 3a7dfc2612367ff6 | evet |
| `features/endeks_istanbul_ticari_ofis.parquet` | 4b680f9aeeadb28a | 4b680f9aeeadb28a | evet |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | ba1b3869cb7aa093 | ba1b3869cb7aa093 | evet |
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | evet |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | evet |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | evet |
| `models/profiller/kafe_restoran.json` | 3f2ffc2dd769eded | 3f2ffc2dd769eded | evet |
| `models/profiller/ticari_ofis.json` | 13749014c7c0ad22 | 13749014c7c0ad22 | evet |
| `models/profiller/yazilim_ofisi.json` | 49253dab99948758 | 49253dab99948758 | evet |
| `models/profiller/market.json` | 0da5f982b1050c84 | 0da5f982b1050c84 | evet |
| `models/agirliklar.json` | 563d9a0167231121 | 563d9a0167231121 | evet |
| `reports/endeks-ilk20-ilceler-istanbul.md` | fbccc6f20b952fa8 | fbccc6f20b952fa8 | evet |

**pytest:** `.venv/Scripts/python.exe -m pytest -q` → 333 geçti (tur 1'de 331; +2 yeni test). Skip yok.

**Bilinmeyenler (tur 2):** Diskteki rapor-kod eşleşme testi, parquet dosyaları olmayan bir makinede (örneğin temiz bir klon) atlanır; orada eşleşme denetlenmez. Ek yardımcısı yalnızca 0-999 tam sayıları destekler. "Fark ilk 20 ilçe özeti" sütunu ve değerlendiricinin kullanıcıya bıraktığı sorular bu turda ele alınmadı.

## Tur 3 (kullanıcı izniyle; görev: `tasks/faz5-endeks-ozgu-fark-duzeltme1-tur3.md`)

Tur 2 denetiminde `tr_den` sert ünsüzlerde (3'den, 40'dan, 70'den gibi) hatalı bulundu. Kullanıcı yöntemi seçti: ek üretimi bırakıldı, sayı çiftleri "a → b" biçiminde kodla üretilir. Tur 2 bölümündeki `tr_den`/`tr_e` anlatımı bu turla geçersizdir.

**Yapılanlar**
- `tools/endeks_ozgu.py`: `tr_den`, `tr_e`, `_okunus_son` ve yardımcı sözlükleri kaldırıldı. `grep` ile kullanım denetimi: yardımcılar yalnızca `tek_poi_cumle` ve kendi testinde kullanılıyordu, başka yerde yoktu. `tek_poi_cumle` sayı çiftlerini `{once} → {sonra}` biçiminde üretir (sayılar `tek_poi_sicramasi` çıktısından, `yuvarla_tam` ile).
- Paragraftaki "hücreler içerebilir" ifadesi "hücreler içerir" oldu (kullanıcı kararı). Ölçülmüş örnek olmayan yedek cümle (`ornek` yok) "içerebilir" olarak kaldı, çünkü o durumda sayı hesaplanmamıştır; gerçek raporda kullanılmaz.
- Testler: ek yardımcısı testi (`test_turkce_ek_yardimcisi`) kaldırıldı. `test_tek_poi_cumle_ve_rapor_hucre_tablosu_yok` ve `test_ozgu_rapor_gercek_dosyalarla_fark_hucre_tablosu_kaldirildi` "a → b" biçimini, "içerir" ifadesini ve "içerebilir" ile "'den" eklerinin Bölüm 2 paragrafında olmadığını denetler. `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni` korundu.
- Rapor yalnızca `hesapla` + `rapor` zinciriyle yeniden üretildi. `models/endeks_ozgu_fark_istanbul.json` ve diğer çıktılar bu turda yeniden yazılan dosyalar dışında dokunulmadı; JSON SHA-256 aynı kaldı.
- `reports/model-faz5-endeks.md` Bölüm 9.10 "Düzeltme 1" paragrafı raporun cümlesini alıntıladığı için aynı değişiklikle ("içerir", "a → b") ve test sayısıyla güncellendi (yalnızca bu alıntı; başka metin değişmedi). Görev kapsamı yalnızca üreticiyi, testleri ve raporu saydığı için bu küçük tutarlılık düzeltmesini ayrıca bildiriyorum.
- "Fark ilk 20 ilçe özeti" sütununa dokunulmadı.

**Değişen cümlenin önce / sonra hali (Bölüm 2 örnek paragrafı)**

Önce (tur 2): "Göreli fark ilk 20 listeleri, tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler içerebilir (örnek: 20'den 52'ye); bu yüzden hücre tablosu verilmedi ve tablo yer önerisi değildir. Örnek hesabı: yazılım ofisi profilinde `sektor_kumesi` sayımı 0'dan 1'e çıkan bir hücrenin endeksi, ham skor dağılımının 20. yüzdeliğinde 20'den 52'ye (90. yüzdeliğinde 90'dan 97'ye) çıkar (ağırlık 0,25; ham skor artışı yaklaşık 0,101). Sayılar tam sayıya yuvarlanmıştır; yüzdelik referans hücresi dağılıma eklenmiş sanal bir hücredir, sayımı 0 olan en yakın gerçek hücreyle çapraz kontrol (önce → sonra, o hücrenin kendi endeksi): 20. yüzdelikte 20 → 52, 90. yüzdelikte 89 → 96."

Sonra (tur 3): "Göreli fark ilk 20 listeleri, tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler içerir (örnek: 20 → 52); bu yüzden hücre tablosu verilmedi ve tablo yer önerisi değildir. Örnek hesabı: yazılım ofisi profilinde `sektor_kumesi` sayımı 0 → 1 olan bir hücrenin endeksi (önce → sonra), ham skor dağılımının 20. yüzdeliğinde 20 → 52 (90. yüzdeliğinde 90 → 97) olarak ölçülür (ağırlık 0,25; ham skor artışı yaklaşık 0,101). Sayılar tam sayıya yuvarlanmıştır; yüzdelik referans hücresi dağılıma eklenmiş sanal bir hücredir, sayımı 0 olan en yakın gerçek hücreyle çapraz kontrol (önce → sonra, o hücrenin kendi endeksi): 20. yüzdelikte 20 → 52, 90. yüzdelikte 89 → 96."

Sayılar değişmedi (kod aynı hesabı yapıyor); yalnızca ek ve "içerebilir"/"içerir" ifadesi değişti.

**Rapor ile kod çıktısının birebir eşleşmesi:** Yeniden üretimden sonra ayrı bir denetimde `endeks_ozgu.hesapla` + `endeks_ozgu.rapor` çıktısı ile diskteki `reports/endeks-ozgu-fark-istanbul.md` karakter karakter karşılaştırıldı: `rapor_birebir True`. Aynı eşleşmeyi tam pytest paketindeki `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni` de denetler (ve rapor yeniden üretilmeden önce, eski metin yüzünden başarısız oldu).

**Üretilen dosyaların SHA-256'sı (tam)**
| Dosya | Tur 2 | Tur 3 |
|---|---|---|
| `reports/endeks-ozgu-fark-istanbul.md` | 9d69f1777aab37ac96d176fc19bcd68ee3bc38d0f32c4438d82bb5b15763f6ba | c03c2a121bfa52c7578b4abd36e7fafab6c657841d641e958ff39e06839f95b7 |
| `models/endeks_ozgu_fark_istanbul.json` | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 (aynı) |
| `reports/model-faz5-endeks.md` | ced16253631cffce57e9e2265b71d707f6342aace178af5180636070197f3583 | 826450f66d9213b27af8aeb8f20c424bcbe8ea20f88182e59663cb967553751e (yalnızca Düzeltme 1 alıntısı) |

**Korunan 12 dosya, tur 3 öncesi / sonrası SHA-256 (ilk 16 karakter; `diff` ile tam özetler de aynı)**
| Dosya | Önce | Sonra | Aynı |
|---|---|---|---|
| `features/endeks_istanbul_kafe_restoran.parquet` | 3a7dfc2612367ff6 | 3a7dfc2612367ff6 | evet |
| `features/endeks_istanbul_ticari_ofis.parquet` | 4b680f9aeeadb28a | 4b680f9aeeadb28a | evet |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | ba1b3869cb7aa093 | ba1b3869cb7aa093 | evet |
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | evet |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | evet |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | evet |
| `models/profiller/kafe_restoran.json` | 3f2ffc2dd769eded | 3f2ffc2dd769eded | evet |
| `models/profiller/ticari_ofis.json` | 13749014c7c0ad22 | 13749014c7c0ad22 | evet |
| `models/profiller/yazilim_ofisi.json` | 49253dab99948758 | 49253dab99948758 | evet |
| `models/profiller/market.json` | 0da5f982b1050c84 | 0da5f982b1050c84 | evet |
| `models/agirliklar.json` | 563d9a0167231121 | 563d9a0167231121 | evet |
| `reports/endeks-ilk20-ilceler-istanbul.md` | fbccc6f20b952fa8 | fbccc6f20b952fa8 | evet |

**pytest:** `.venv/Scripts/python.exe -m pytest -q` → 332 geçti (tur 2'de 333; ek yardımcısı testi kaldırıldı, −1). Skip yok.

**Bilinmeyenler (tur 3):** Diskteki rapor-kod eşleşme testi, parquet dosyaları olmayan makinede atlanır. "Fark ilk 20 ilçe özeti" sütunu hâlâ yerinde (düzeltme 2'ye bırakıldı). "İçerir" ifadesi kullanıcı kararıdır; ölçüm kapsamı yazılım listesiyle sınırlı kalmıştır (kafe ve ofis listeleri için tek POI mekanizması bu görevlerde yeniden ölçülmedi; değerlendirici ölçümü ayrı bir belgede).
