Karar: KABUL

Bu karar "Ek inceleme: gece ışığı (Tur 2)" içindir (dosyanın son bölümü). 5.4b yerleşim modelinin Tur 2 KABUL kararı da geçerlidir (commit 4c97882). Önceki turların metinleri (5.4b Tur 1 RED, Tur 2 KABUL; ek inceleme Tur 1 RED) kayıt olarak duruyor.

# Değerlendirme: Faz 5 Adım 5.4b, yerleşim modeli (İstanbul, yalnızca market), Tur 1

Tarih: 2026-12-15. Denetlenen: `reports/model-faz5-yerlesim.md` ve bağlı kod, JSON, parquet, test dosyaları. Dayanak: `tasks/faz5-yerlesim-b.md` (38b633a), `tasks/faz5-yerlesim.md` (dc4b18f), `tasks/faz5-esikler.md` (2fbe531, 7ac7d2e).

**Özet:** Denetlenen hesaplar doğru ve yeniden üretildi; sızıntı bulunmadı. RED nedeni hesap değil, raporun eksik yazdığı üç noktadır. Düzeltmeler yalnızca rapor metni ve rapor üretici koddadır; model yeniden eğitilmez, sayılar ve eşik kararları değişmez.

Market sonuçlarının hepsi için not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## Düzeltilecek maddeler

### Zorunlu
1. **Özet (Bölüm 1) karşılaştırmayı eksik veriyor.** İsabet farkının nüfustan ayırt edilemediği yazılı (aralık uyarısı); şunlar yazılı değil:
   - Yalnızca-nüfusun PR-AUC'si modelden yüksek (0,767 ve 0,765). Özet yalnızca modelin 0,765 değerini veriyor; nüfus değeri yalnızca Bölüm 5.1 tablosunda, yorumsuz duruyor.
   - 5 dış katlamanın 2'sinde (kat 2 ve 4) nüfusun katlama içi isabeti modelden yüksek (0,391 > 0,383; 0,364 > 0,362).
   - Özet "eşik 3 geçilmezse özgü katkı kanıtlanmamış sayılır" diyor. Eşik geçildiği için okur tersini çıkarabilir. "Eşik 3'ün geçilmesi iş türüne özgü katkının kanıtlandığı anlamına gelmez; kalan özgü bileşen (`poi`) biçimseldir, tam − ortak farkı isabette +0,002, PR-AUC'de −0,002" cümlesi özete eklenmeli.
2. **Eşik dosyasının commit kimliği raporda yok.** `tasks/faz5-esikler.md` "Raporlama" bölümü commit kimliklerinin verilmesini ve sıranın `git log` ile gösterilmesini istiyor. Raporda 2fbe531, 7ac7d2e, dc4b18f, 38b633a geçmiyor. Neden: `tools/yerlesim_calistir.py` `--git-notu` seçeneğini okuyor ama `cli()` içindeki `rapor(...)` çağrısına aktarmıyor; değer sessizce kayboluyor. Seçenek aktarılmalı, satır rapora girmeli, aktarım için bir test eklenmeli. Sonuç dosyalarının commit kimliği commit'ten sonra oluşacağı için "commit sonrası" diye yazılmalı.
3. **"Model (seçilen tür; final)" satırı karma bir skordur ve bu yazılı değil.**
   - 0,370 değeri kat 0, 1, 2, 4'te lojistik, kat 3'te ağaç skorunun birleşimidir. Final tür olan lojistiğin kendi değeri 0,376'dır. İç içe CV için karma skor doğrudur ve eşik kararı bu satırda kalmalıdır; satır adı ve bir cümle bunu açıklamalı.
   - Bölüm 5.8 ve parquet'teki `katki_*` sütunları her katta lojistikten gelir. Kat 3'te (3.875 hücre; ilk %10'daki 1.808 hücrenin 656'sı) bu katkılar `skor_ana` değerini değil `skor_ana_lojistik` değerini açıklar. Bu yazılmalı; tablo ya lojistik skorun ilk %10'uyla verilmeli ya da sınırlılık açıkça belirtilmeli.

### Küçük
4. Market notu Bölüm 5.3-5.9, 8.1 ve 8.2'de yok; görev "geçtiği her yerde" diyor.
5. `tools/yerlesim_rapor.py` başka iş türünde yanlış metin üretir: "Bu çalıştırma yalnızca market içindir" sabit yazılı, iş türü hem "modellendi" hem "ertelendi" satırında çıkar ve aynı rapor dosyasının üzerine yazılır. Model kodu genel; rapor kodu değil. Düzeltilmeli ya da raporda sınırlılık olarak yazılmalı.
6. Bölüm 5.1'deki fark tablosuna nokta fark (+0,004; +0,029) eklenmeli. "yalnızca-merkezilik göre" yazımı düzeltilmeli.

## Kanıtlar

### 1. Etiket, özellik ve temel çizgiler (kendi betiğim; ajanın işlevleri kullanılmadı)
| Kontrol | Sonuç |
|---|---|
| Aday küme | 18.071; `aday_f5` ile aynı küme |
| Pozitif POI / hücre | 9.560 / 4.085; parquet etiketiyle birebir aynı; π_lab %22,6 |
| Düzeltilmiş `poi` toplamı | 4.109.567 (aynı); kendi payı %2,2 |
| `poi_10dk` | tüm places kayıtlarının 615,4 m sayımıyla fark 0 |
| Blok ve katlama | 105 ve 22 blok; kat atamaları aynı; hiçbir blok iki kata bölünmemiş |

| Skor | İsabet | PR-AUC | AUC | Katlama içi isabet (0-4) |
|---|---|---|---|---|
| Ana (karma) | 0,3695 | 0,7655 | 0,9254 | 0,408 0,351 0,383 0,336 0,362 |
| Lojistik | 0,3755 | 0,7763 | 0,9266 | 0,408 0,351 0,383 0,335 0,362 |
| Ağaç | 0,3709 | 0,7715 | 0,9257 | 0,408 0,344 0,388 0,336 0,373 |
| Yalnızca-nüfus | 0,3658 | 0,7674 | 0,9233 | 0,402 0,343 0,391 0,333 0,364 |
| Yalnızca-merkezilik | 0,3410 | 0,7148 | 0,9155 | 0,354 0,308 0,345 0,324 0,324 |

Ajanın bütün değerleriyle uyuşuyor. İsabet, model ve temel çizgiler için aynı yöntemle (bölme dışı skorlar birleştirilip tek sıralama) hesaplanmış; bu, eşik dosyasının tanımıdır. Ek bilgi: pozitif sayısıyla ağırlıklı katlama içi isabet model 0,365, nüfus 0,363; yön aynı, fark daha küçük.

### 2. Sızıntı
- Standartlaştırma, ayar ve tür seçimi yalnızca eğitim bloklarında (kod okuması ve bağımsız yeniden eğitim). `test_cv_dis_test_etiketleri_secime_ve_modele_girmez` bunu sınıyor.
- `rakip` ve `cekim` hiçbir modelde yok. Genişletilmiş modelin kategori sayımına dayanan 9 sütunundan 8'ini places dosyasından yeniden saydım; hepsi birebir aynı (`universite` sayılmadı, yalnızca tanımı okundu). `okul`, `üniversite` gibi alt kümeler dahil hiçbir kategori kümesi market pozitif kümesiyle kesişmiyor. 12 sütun arasında yinelenen yok.
- Pozitif kategoride olup pozitif sayılmayan 86 kayıt (55'i toptan) düzeltilmiş `poi` içinde kalıyor; payı %0,02. Kuralın kendisi raporda yazılı.

### 3. Bağımsız yeniden eğitim (iç seçim dahil, 5 dış katın hepsi)
Kendi katlama, standartlaştırma ve seçim kodumla ana, res 5, kendi hücresi çıkarılmış ve genişletilmiş modellerin skorları parquet ile aynı (en büyük fark 0). Seçilen tür ve ayarlar ile katsayılar da aynı. Ablasyon isabetleri: talep 0,337; refah 0,369; hareketlilik (= ortak) 0,368; özgü 0,341; hepsi raporla aynı.

### 4. Bootstrap
Çekim blok düzeyinde ve eşleştirilmiş. Farklı tohum ve 2.000 çekimle: model [0,310; 0,457]; model − nüfus [-0,006; 0,015], çekimlerin %24'ünde fark sıfır ya da altında; model − merkezilik [0,013; 0,047]. Model − nüfus PR-AUC farkı [-0,011; 0,014].

### 5. Eşik kararları
Nokta değer kuralına göre doğru uygulanmış: eşik 1 geçti (0,370 ≥ 0,20), eşik 2 yapılamadı (Adım 5.6), eşik 3 geçti (kesin büyük). Ablasyon farkı Bölüm 6.1'de iş türü farkı diye sunulmuyor; eksik olan özettir (madde 1).

### 6. π düzeltmesi ve işaretler
- Formül SCAR altında doğru. c = 0,5 için 1,101; c = 0,75 için 0,971. c = 0,5'te gözlenen AUC en fazla 0,854 olabilir, gözlenen 0,925; "bu c SCAR ile uyumsuz" yorumu doğru. Hesabıma göre AUC'nin 1'i aşmadığı en küçük c yaklaşık 0,66.
- `isik` katsayısı 5/5 katta negatif (−0,49 ile −0,72 arası). Raporda ihlal olarak yazılı, yorumlanmıyor, nedensel dil yok. Ağaçta monoton kısıt var. İşaret kısıtları maddesine uygun.

### 7. Duyarlılık
Duyarlılık modelleri eşik tablosunda yok ve final seçime girmiyor. "Duyarlılık analizinde fark var" ifade kuralı testli. Endeks uyumu yeniden hesaplandı: Spearman 0,969 / 0,932 / 0,966, Jaccard 0,481 / 0,414 / 0,427 (indirim / mahalle market / süpermarket); aynı.

### 8. Zorunlu ifadeler
Altı ifade, ertelenen üç iş türü ve görevdeki sınırlılık maddelerinin hepsi var. Market notu kısmen eksik (madde 4). Önce/sonra beyanı ve deneme çalıştırması notu içerik olarak yeterli.

### 9. Diğer kontroller
| Kontrol | Sonuç |
|---|---|
| `python -m pytest -q` | 444 geçti |
| `tools/ad_taramasi.py` | TEMİZ (278 ad) |
| Disk raporu = kod çıktısı | aynı |
| Korunan dosyalar | 6 endeks parquet'inin SHA-256 ön ekleri önceki raporlardakiyle aynı; profiller, ağırlıklar ve ilk 20 raporu git'te değişmemiş; `yerlesim_pozitif_*` dosyaları 11 Aralık tarihli |
| Commit sırası | eşikler 10 Aralık, görev 15 Aralık 12:31; ilk ara sonuç 12:41 |
| LightGBM | 4.7.0; `pip freeze` 69 satır; 11 Aralık'tan sonra eklenen tek paket |
| `--is-turu` | ofis, yazılım ve kafe için yalnızca girdi yükleme denendi (model kurulmadı), çalıştı; rapor kodu genel değil (madde 5) |
| Kapsam | kafe, ofis, yazılım modeli yok; yeni kodda `data/firma` erişimi yok; ciro ve siyasi veri yok |
| Parquet ve ara dosyalar | git dışı |

### Kapı 5 listesinden bu adımı ilgilendirenler
Blok doğrulama ve sızıntı kontrolü: var. Rastgele ve yalnızca-nüfus temel çizgisi, ablasyon: var. Zamansal test: "yapılamadı" gerekçesi var; ileriye dönük kayıt bu adımın konusu değil. Eşik commit'i sonuçlardan önce: doğru, ama raporda gösterilmemiş (madde 2). Histogram: var; skorlar 0-0,99 arasında yayılıyor, hücrelerin yaklaşık yarısı ilk aralıkta (0-0,05). Bu bir kapı kararı değildir.

## Doğrulanamayanlar
- Deneme çalıştırmasında neyin görüldüğü yalnızca ajanın beyanıdır. `tools/yerlesim.py` son kez 12:44'te, ilk sonuç dosyasından (12:43) sonra değişmiş; neyin değiştiği görülemiyor. Sonuçlar görevdeki sabit ayarlarla bağımsız olarak birebir üretildiği için ana sayılara yansıyan bir sapma yok.
- Korunan 23 dosyanın tamamının önceki SHA-256 değerleri elimde yok; yukarıdaki dolaylı kanıtlara dayandım.
- Permutation importance ve rastgele temel çizgi yeniden hesaplanmadı.

## Kullanıcıya bakılacaklar
1. Eşik 3 kurala göre geçti, ama model yalnızca-nüfus sıralamasından ayırt edilemiyor; bu sonucun uygulamada nasıl kullanılacağı ürün kararıdır.
2. Modelin ve endeksin ilk %10 kümeleri yalnızca kısmen örtüşüyor (Jaccard 0,41-0,48); ayrıştıkları hücrelere haritada bakılmalı.
3. Işık özelliğinin katsayısı beklenen işaretin tersinde; market için bu bileşenin mantığı gözle değerlendirilmeli.

---

# Tur 2 (düzeltme 1 denetimi), 2026-12-15: KABUL

Görev: `tasks/faz5-yerlesim-b-duzeltme1.md`. Modeller yeniden eğitilmedi. Yedi madde yapılmış; sayılar ve eşik kararları değişmemiş. Market sonuçları için not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## Ölçütlerin değişmediğinin kanıtı (ajanın gösteremediği boşluk)
- **Parquet Tur 1'deki dosyayla aynı içerikte.** Tur 1'de ayrı dosyaya kaydettiğim ana, lojistik ve genişletilmiş skorlar, etiket ve bloklar bugünkü parquet ile birebir eşit. SHA-256 değeri ajanın bildirdiğiyle aynı (f7036dea...); dosyanın son değişikliği 12:48, Tur 1 denetiminden önce. Res 5, kendi hücresi çıkarılmış ve ağaç skorlarının ölçütleri de Tur 1'dekilerle aynı.
- **JSON değerleri parquet'ten yeniden hesaplandı:** 226 değer karşılaştırıldı, uyuşmayan 0. Kapsam: ana, lojistik, ağaç, iki temel çizgi ve üç duyarlılık modelinin isabet, lift, PR-AUC, AUC, katlama içi isabet ve π düzeltmeleri; eşik değerleri; aynı tohumla kendi bootstrap kodumun verdiği bütün aralıklar ve fark aralıkları; endeks uyumu; ablasyon (Tur 1'deki bağımsız eğitim değerleriyle, 4 hane).
- **Fark aralıkları** Tur 1'de JSON'dan okuduğum değerlerle son haneye kadar aynı (model − nüfus, model − merkezilik, genişletilmiş − nüfus).
- **Rapor farkı:** Tur 1'de okuduğum rapor metni elimdeydi; yeni raporla satır satır karşılaştırıldı. Değişen satırlar yalnızca düzeltme maddelerine ait; permutation importance dahil diğer tabloların hiçbir sayısı değişmemiş.

## Maddeler
| Madde | Sonuç | Kanıt |
|---|---|---|
| 1. Özet | yapıldı | Eşik tablosunun hemen altında. Fark +0,004 (yuvarlanmamış 0,00379), aralık [-0,006; 0,016]; PR-AUC 0,767 ve 0,765; kat 2: 0,391 > 0,383, kat 4: 0,364 > 0,362; tam − ortak +0,0018 ve −0,0023; hepsi doğru. "Ayırt edilemiyor" ve "özgü katkıyı kanıtlamaz" açıkça yazılı |
| 2. Commit kimlikleri | yapıldı | Dört kimlik ve tarihleri raporda, `git log` ile uyumlu; `--git-notu` aktarılıyor, testi var |
| 3. Karma skor | yapıldı | Satır adı ve açıklama doğru; kat 3: 3.875 hücre, ilk %10'daki 1.808 hücrenin 656'sı; kendi hesabımla aynı |
| 4. Market notu | yapıldı | 5.1-5.9, 6, 6.1, 7, 8.1-8.3 ve özette var |
| 5. Rapor kodu | yapıldı | Diğer iş türleri listesi veri dosyasından geliyor. Ofis parametresiyle rapor yolu `model-faz5-yerlesim-istanbul-ticari_ofis.md` oluyor, market raporunun üzerine yazmıyor. Bellekte üretilen ofis metninde market'e özgü sabit cümle kalmamış |
| 6. Nokta farklar | yapıldı | +0,004 ve +0,029 (yuvarlanmamış 0,02852); yazım düzeltilmiş |
| 7. 12:44 beyanı | yapıldı | Hatırlanan tek değişiklik (ablasyon "tam" satırına `final_tur`) ile kanıtlanamayan (başka değişiklik olmadığı, iki çalıştırmanın bayt düzeyinde aynılığı) ayrı yazılmış. Ara dosya saatleri (12:41-12:42) beyanla uyumlu |

## Yan etki kontrolü
- pytest 452 geçti; ad taraması TEMİZ; disk raporu = kod çıktısı.
- Altı endeks parquet'inin SHA-256 ön ekleri Tur 1 ile aynı; git'te izlenen dosyalardan yalnızca `tools/dogrulama.py` değişik (Tur 1'deki ekleme, 137 satır); 5.4a dosyaları 11 Aralık tarihli.
- `tools/yerlesim.py` içindeki sabitler (tohumlar, ızgaralar, katlar) Tur 1'dekiyle aynı; eklenen kısım `karma_skor` bilgisi.

## Engel olmayan notlar
- Bölüm 5.8'de "656'i" yazımı "656'sı" olmalı; iç içe parantez sadeleşebilir. Commit kimliği satırının sonunda nokta eksik.

## Kalan doğrulanamayanlar
- `tools/yerlesim.py` dosyasının 12:44 öncesi hâli ve deneme çalıştırmasında neyin görüldüğü yalnızca ajanın beyanıdır. Sonuçlar Tur 1'de sabit ayarlarla bağımsız olarak birebir üretildiği için ana sayılara yansıyan bir sapma yok.
- Permutation importance ve rastgele temel çizgi bağımsız hesaplanmadı; yalnızca Tur 1 raporuyla aynı oldukları görüldü.

## Kullanıcıya bakılacaklar
Tur 1'deki üç madde geçerli: model yalnızca-nüfustan ayırt edilemiyor; model ile endeksin ayrıştığı hücrelere haritada bakılmalı; ışık katsayısının işareti beklenenin tersi.

---

# Ek inceleme: gece ışığı (Tur 1), 2026-12-15: RED

Görev: `tasks/faz5-yerlesim-b-isik.md` (commit 015354c, 13:35; analiz kodu 14:12'de oluşturulmuş, yani görevden sonra). 5.4b'nin Tur 2 KABUL kararı geçerlidir.

**Özet:** Yedi analiz doğru hesaplanmış ve ana model değişmemiş. RED nedeni hesap değil: raporda artık yanlış olan bir kaynak cümlesi var ve raporda yazılı komut Bölüm 13'ü siliyor. Analizlerin yeniden çalıştırılması gerekmez.

Market sonuçları için not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## Düzeltilecek maddeler

### Zorunlu
1. **Commit satırı güncel değil ve yanıltıcı.** Rapor "sonuç dosyaları bu rapor yazılırken commit edilmemişti ... commit kimliği bu raporda yoktur" diyor. Sonuçlar 4c97882 ile commit edildi; bu sürüm ondan sonra yazıldı. `tasks/faz5-esikler.md` "Raporlama" bölümü sonuç dosyalarının commit kimliğini istiyor. `git_notu` 4c97882'yi vermeli; Bölüm 13'teki "analizlerden önce sabitlendi" ifadesinin yanına 015354c yazılmalı. Ek incelemenin kendi sonuçları için "commit sonrası" denebilir.
2. **Raporda yazılı komut raporu yeniden üretmiyor.** Üstteki komut (`--asama` verilmeden, yani "hepsi") `hesapla()` işlevini çalıştırır; bu işlev JSON'u baştan yazar ve eskisinden yalnızca `dis_kontrol` alanını korur. `isik_inceleme` alanı, Bölüm 13 ve özet cümleleri sessizce kaybolur. Diskteki rapor testi de bu durumda hata vermez, atlanır. `isik` aşaması "hepsi" içine alınmalı ya da alan korunmalı; ek incelemenin komutu (`--asama isik`) raporda yazılmalı; test eklenmeli. Bu bulgu kod okumasına dayanır; komutu çalıştırmadım.

### Küçük
3. Bölüm 13.4'teki "10 grubun 10'inde 0,5'in üstünde (en büyük 0,742)" satırına iki sınırlılık eklenmeli: 0,742 yalnızca 3 pozitifli gruptan geliyor; aralıklar hesaplanmadığı için grupların 0,5'ten ayrıldığı söylenemez. Benim blok bootstrap hesabımda 10 grubun 8'inde aralık 0,5'i içeriyor (yalnızca grup 7 ve 9 içermiyor).
4. Katsayıların üçüncü ondalığı çözücü toleransına bağlı: sıkı toleransla tam modelde −0,594 (rapor −0,600), nüfus kontrollüde 0,160 (rapor 0,157). İşaretler ve sonuçlar değişmiyor. Bir cümleyle yazılmalı ya da iki ondalık verilmeli.
5. "10'inde" yazımı "10'unda" olmalı.

## Kanıtlar

### 1. Yeniden hesap (kendi Newton çözücüm ve kendi bootstrap kodum)
| Model | Rapor: tüm veri | Benim | Rapor aralığı | Başka tohum (1.000 çekim) | Negatif kat |
|---|---|---|---|---|---|
| 1. yalnızca `isik` | 2,608 | 2,609 | [2,349; 2,872] | [2,355; 2,863] | 0/5 |
| 2. + `nufus` | 0,157 | 0,160 | [-0,146; 0,447] | [-0,133; 0,441] | 0/5 |
| 3. + `poi` | 0,324 | 0,326 | [0,039; 0,590] | [0,063; 0,623] | 0/5 |
| 4. + `nufus` + `poi` | -0,600 | -0,594 | [-0,916; -0,246] | [-0,940; -0,230] | 5/5 |
| 5a. `isik` logsuz | 1,642 | 1,642 | [1,472; 1,797] | [1,463; 1,793] | 0/5 |
| 5b. logsuz + `nufus` | 0,156 | 0,157 | [0,029; 0,286] | [0,035; 0,286] | 0/5 |

- Katsayılarda en büyük fark 0,008; aynı tohumla aralıklarda en büyük fark 0,011. Nedeni çözücü toleransıdır: scikit-learn varsayılan toleransıyla tüm veri katsayıları JSON ile birebir aynı çıkıyor.
- Analiz 6: on grubun hücre ve pozitif sayıları ile AUC'leri birebir aynı (en küçük 0,504, ortanca 0,545, en büyük 0,742).
- Analiz 7: 0,900 / 0,890 / 0,934; aynı.

### 2. Kapsam
Görevdeki yedi analizin hepsi var; tabloya eklenen 5.6 satırı ve diğer özelliklerin katsayıları aynı modellerin çıktısıdır, yeni analiz değildir. Analiz 5'te yalnızca `isik`'in logsuz bırakılması görev metnine ("`isik` log dönüşümsüz") uygundur ve raporda Bölüm 9, 13 ve tabloda açıkça yazılıdır.

### 3. Dil
- "Keşifsel, sonuçtan sonra" etiketi özette, 5.6'da ve Bölüm 13'te var. "Neden: bilinmiyor" yazılı. İki hipotez de "Hipotez (sınanmadı):" ile başlıyor. Nedensel ifade bulmadım.
- "`nufus` eklenince pozitif" ifadesinin geçtiği her yerde (özet ve 13.4) aralığın 0'ı içerdiği yanında yazılı; kesin gibi sunulmuyor. Benim hesabımda çekimlerin %14'ünde katsayı negatif.
- Düşük pozitifli grupların sınırlılığı 13.2'de var, bulgu satırında yok (madde 3).

### 4. Yan etki
| Kontrol | Sonuç |
|---|---|
| JSON, HEAD ile alan alan | yeni: `isik_inceleme`; değişen: `dis_kontrol` altında üç metin; başka fark yok, ölçüt ve eşikler aynı |
| Parquet SHA-256 | f7036dea617e..., aynı |
| Rapor farkı | yalnızca beklenen satırlar; 5.4b tablolarında değişiklik yok |
| Disk raporu = kod çıktısı | aynı |
| pytest | 594 geçti |
| Yazım düzeltmeleri | "656'sı" ve satır sonu nokta yapılmış |
| Karar 39 notu | özette var, karar metniyle uyumlu |
| Market notu | Bölüm 13 sonunda var |
| Korunan dosyalar | altı endeks dosyasının özet ön ekleri aynı; profiller, ağırlıklar, `tools/yerlesim.py`, `tools/dogrulama.py` HEAD ile aynı |

### 5. Ad taraması
20 bulgu, 10 eski dosya, hepsi şehir adının noktasız büyük harfli yazımı; bu işin dosyalarında bulgu yok. Kaynak, ikinci kaynak örneğinin ad listesidir. Araç sonucu TEMİZ değildir ve bulguların yarısı `[index]` satırıdır; kural 14 ve karar 32 uyarınca commit öncesinde bu durumun çözülmesi ya da kullanıcıya sorulması gerekir.

## Kullanıcıya bakılacaklar
1. Işık katsayısı tek başına pozitif; nüfus eklenince sıfırdan ayırt edilemiyor; nüfus ve POI birlikteyken negatif. Nedeni bilinmiyor.
2. Ad taramasındaki şehir adı yanlış pozitifi için araçta istisna yapılıp yapılmayacağı.

---

# Ek inceleme: gece ışığı (Tur 2), 2026-12-15: KABUL

Görev: `tasks/faz5-yerlesim-b-isik-duzeltme1.md`. Beş madde yapılmış; yedi analizin değerleri, ana model ve eşik kararları değişmemiş. Market sonuçları için not: kalite eşiğinde (40/50), M4 marka alanı kanıtına dayalı.

## Maddeler
| Madde | Sonuç | Kanıt |
|---|---|---|
| 1. Commit satırı | yapıldı | 4c97882 ve 015354c başlıkta ve Bölüm 13'te; "commit edilmemişti" ifadesi 5.4b sonuçları için kalkmış. Güncel sürüm için tahmini kimlik yazılmamış (kalıcılık notu aşağıda) |
| 2. Alanın korunması | yapıldı | Aşağıdaki kendi denemem; ek incelemenin komutu Bölüm 13'te; alan yoksa disk testi artık atlanmıyor, hata veriyor |
| 3. Grup AUC aralıkları | yapıldı | 8/10 grubun aralığı 0,5'i içeriyor; içermeyenler 7 ve 9. "Sonradan eklendi" etiketi ve 3 pozitifli grup bilgisi var |
| 4. Çözücü toleransı | yapıldı | Tam modelde −0,600 ve −0,594; nüfus kontrollüde 0,157 ve 0,160; en büyük fark 0,006. Tur 1'deki sıkı tolerans değerlerimle aynı |
| 5. Yazım | yapıldı | "10'unda" |

## Koruma denemesi (geçici klasör, uydurma veri)
| Durum | Davranış |
|---|---|
| Girdi aynı | alan birebir korundu; alana eklediğim deneme işareti de duruyor |
| `isik`, `nufus`, `poi`, etiket ya da blokta tek hücre değişti (beş ayrı deneme) | her birinde uyarı verdi, eski alanı taşımadı, yeniden hesapladı |
| Gerçek market girdisi (yalnızca okuma) | parmak izi uyuyor; yani raporda yazılı komut Bölüm 13'ü koruyacak |

Gerçek JSON, rapor ve parquet'in SHA-256 değerleri denemeden önce ve sonra aynı. Gerçek modeli yeniden eğitmedim.

## Grup aralıkları: Tur 1 hesabımla karşılaştırma
Tohumlar farklı. Grup 7: rapor [0,511; 0,607], benim [0,516; 0,607]. Grup 9: rapor [0,506; 0,618], benim [0,504; 0,615]. Diğer sekiz grupta da sonuç aynı (0,5 içeride). En büyük fark 0,021, yalnızca 6 pozitifli grup 1'de.

"10 grubun hepsi 0,5 üstünde" bilgisi iki yerde geçiyor (13.2 ve 13.4); ikisinde de aralık bilgisi aynı paragrafta ya da maddede. Özette bu bilgi hiç geçmiyor.

## Yan etki
- Tüm veri katsayıları, `isik` aralıkları, grup AUC'leri ve Spearman değerleri Tur 1'de okuduklarımla aynı.
- JSON, HEAD ile alan alan: yeni `isik_inceleme`, değişen yalnızca dört `dis_kontrol` metni.
- Parquet SHA-256 aynı (f7036dea...). Disk raporu = kod çıktısı. pytest 601 geçti.
- Altı endeks dosyasının özet ön ekleri aynı; profiller, ağırlıklar, `tools/yerlesim.py` ve `tools/dogrulama.py` HEAD ile aynı.
- Ad taraması: önceki 20 yanlış pozitif; bu işin dosyalarında bulgu yok. Araç sonucu TEMİZ olmadığı için commit öncesi kural 14 ve karar 32 durumu sürüyor.

## Engel olmayan notlar
1. **Commit cümlesi kalıcı değil.** Başlıktaki "güncel sürümü ... henüz commit edilmedi" ifadesi bugün doğru, ama bu dosyalar commit edildiği anda yanlış olur; bir dosya kendi commit kimliğini içeremez. Commit'ten önce `--git-notu` ile şu kalıcı ifadeye çevrilmesi önerilir: "Bu sürümün commit kimliği dosyanın içinde yer alamaz; `git log -- reports/model-faz5-yerlesim.md` ile görülür." Bölüm 13'teki "bu rapor yazılırken commit edilmemişti" ifadesi geçmiş zamanlı olduğu için yanlış hâle gelmez; yalnızca "commit sonrası eklenir" sözü yerine getirilmeli ya da kaldırılmalı. Bu metin değişikliği için yeni denetim turu gerekmez.
2. Parmak izi yalnızca girdiyi kapsar; analiz ayarı (C, çekim sayısı, tohum) ya da kod değişirse eski alan korunur. O durumda `--asama isik` elle çalıştırılmalı.
3. Bölüm 9'da düzeltme (23) ek incelemenin kendisinden (24) önce sıralanmış.

## Kullanıcıya bakılacaklar
1. Işık katsayısı tek başına pozitif; nüfus eklenince sıfırdan ayırt edilemiyor; nüfus ve POI birlikteyken negatif. Nedeni bilinmiyor.
2. Ad taramasındaki şehir adı yanlış pozitifi için araçta istisna yapılıp yapılmayacağı.
