Karar: RED

# Değerlendirme: Faz 5 Adım 5.3b, ilgili-insan endeksi (İstanbul)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-10. Denetlenen: `tasks/faz5-endeks.md`, `reports/model-faz5-endeks.md`, `tools/endeks.py`, `tools/endeks_calistir.py`, `tests/test_endeks.py`, `features/endeks_istanbul_*.parquet` (6), `models/endeks_ozet_istanbul.json`, `reports/endeks_hist_istanbul_*.png` (6).

Özet: Hesap doğru. Altı endeksin hepsini kendi kodumla baştan hesapladım ve sonuçlar birebir aynı çıktı: ham skor, endeks ve sırada fark 0; sıra aralığı, `p_ilk20` ve `ayirt_edilemez` değerleri de aynı. RED'in nedeni hesap hatası değil. Ticari ofis ve yazılım ofisinde varsayılan T = 1 iken kümeleşme bileşeni fiilen "10 dk içinde tam 1 ofis/yazılım POI'si var mı" göstergesine dönüşüyor. Bu durumda en yoğun ofis ve yazılım kümeleri sıralamanın binlerce sıra aşağısına itiliyor. Raporda bu sonuç sayılarla gösterilmemiş. İlk 20 tablolarındaki dar sıra aralıkları (ör. 1–1) da T belirsizliğini içermediği hâlde bu açıkça yazılmamış. Kullanıcıdan T seçimi istenirken bu bilgi verilmemiş (ayrıntı aşağıda, Bölüm 2).

## 1. Kontrol tablosu

| # | Ölçüt | Rapor | Benim değerim | Sonuç |
|---|---|---|---|---|
| 1 | `pytest -q -p no:cacheprovider` | 302 geçti (278 + 24) | `302 passed in 28.40s`; `tests/test_endeks.py` içinde 24 test fonksiyonu | GEÇTİ |
| 2 | Null bayt / kontrol karakteri | (kesinti öncesi sorun) | 3 dosyada NUL = 0, kontrol karakteri satırı = 0. `kaynak_ad_duzelt` içindeki yer tutucu U+E000 (özel kullanım alanı) ve U+0307 birleşik nokta; ikisi de kontrol karakteri değil, işlev doğru | GEÇTİ |
| 3 | Ağ, silme, kabuk komutu | — | `requests/urllib/http/socket/remove/unlink/rmtree/subprocess/os.system/shutil/eval/exec` için eşleşme yok | GEÇTİ |
| 4 | Bileşen→sütun eşlemesi kodla | Bölüm 1 | `sutun_coz`: `mevcut` → tanımın ilk simgesi (regex), `<format>` profildeki `formatlar` listesinden; `uretilecek` → `kat10_<is_turu>_<ad>`. Elle liste yok | GEÇTİ |
| 5 | Ağırlıklar profille aynı, değiştirilmemiş | Bölüm 1 | 6 profil/formatta ağırlık ve işaretler profil JSON'larıyla birebir aynı. Profil dosyaları git'te değişmemiş (`git diff HEAD` boş), mtime 2026-12-08 10:07 (çıktılardan önce) | GEÇTİ |
| 6 | Aday sayısı | 18.071 | 6 parquet'in her birinde 18.071 satır; `h3` sırası `aday_f5` süzgeciyle birebir aynı | GEÇTİ |
| 7 | Endeks 0-100 | 0-100 | 6 dosyada min 0,0 / maks 100,0 | GEÇTİ |
| 8 | Bağımsız yeniden hesap (sütunları elle yazdım; yüzdelik scipy `rankdata` ortalama sıra; g(x); p75 T; ağırlıklı toplam; 100 × yüzdelik) | — | 6 profilin hepsinde ham skor maks fark 0,0, endeks maks fark 0,0, sıra (min yöntemi) tamamen eşit | GEÇTİ |
| 9 | T adayları p50/p75/p90/p95 | kafe 2/18/55/87; ofis 0/1/3/5; yazılım 0/1/4/9 | kafe 2/18/55/87; ofis 0/1/3/5; yazılım 0/1/4/9 | GEÇTİ |
| 10 | T tablosu (örtüşme, Spearman, sayım = T, x ≤ T oranı) | Bölüm 2 | Tüm hücreler eşleşti. Ör. ticari ofis p50: 0,00 / 0,9074 / 20 / 0,747; yazılım p95: 0,00 / 0,9684 / 3 / 0,952; kafe p50: 0,10 / 0,9214 / 9 / 0,538 | GEÇTİ |
| 11 | Sıra aralığı (seed 20261208, 1000 deneme, U(0,8; 1,2)) | Bölüm 4, 8 | Kendi üretimim: ilk 20'de p5 ve p95 maks fark 0; tüm hücrelerde p5/p95 maks fark 0; `p_ilk20` maks fark 0; `ayirt_edilemez` tamamen eşit (19/18/26/19/6/6) | GEÇTİ |
| 12 | Geniş oynatma U(0,5; 1,5) | Spearman ortanca 0,9951-0,9991 | Ortanca: kafe 0,9951, indirim 0,9991, süpermarket 0,9988, mahalle 0,9976, ofis 0,9961, yazılım 0,9953; min değerler eşleşti; ilk 20 korunan ortanca 15/15/16/14/18/18 | GEÇTİ |
| 13 | Bileşen-çıkar | kümeleşme çıkınca örtüşme 0 | kafe 0,9440 / 0,00; ofis 0,9618 / 0,00; yazılım 0,9731 / 0,00; diğer satırlar da eşleşti | GEÇTİ |
| 14 | Faz 2 sağlaması | Spearman 0,99999 / 0,99998 / 0,99993; ilk 20: 1,00 / 1,00 / 0,85 | 0,999985 / 0,999979 / 0,999925; ilk 20: 1,00 / 1,00 / 0,85; ortak hücre 17.823 | GEÇTİ (sayı). Mahalle market farkının nedeni yazılmamış, bkz. Düzeltme 4 |
| 15 | Yoğunlaşma ölçüsü | ör. indirim p95−p5 0,7128; ilk 20 aralığı 0,0055 | 0,7128 / 0,0055 / oran 0,0078; ticari ofis 0,4931 / 0,0235 / 0,0477 | GEÇTİ |
| 16 | Bileşen Spearman matrisi, > 0,9 çiftleri | nufus–poi 0,935, nufus–cekim 0,937 (indirim) | 0,935 / 0,937 | GEÇTİ |
| 17 | Histogramlar | 6 PNG | 6 PNG var (34-37 KB); ticari ofis PNG'sine baktım: iki panel, 20. sıra çizgisi var, boş değil | GEÇTİ |
| 18 | Parquet sütun sözleşmesi | — | `h3, lat, lng, adm2_pcode, ham_*, p_*` (normalize), `ham_skor, endeks, sira, sira_p5/p50/p95, p_ilk10, p_ilk20, ayirt_edilemez, katki_*` var; aralık sütunlarında NaN = 0 | GEÇTİ |
| 19 | İlçe adı `adm2_pcode` ile | Bölüm 8 | `ilce_adlari` sözlüğün anahtarı `adm2_pcode`; ad eşleştirmesi yapılmıyor (karar 7 uyumlu) | GEÇTİ |
| 20 | Her ilk 20 tablosunda aralık + sınırlılık (kural 8) | 6 tablo | Hepsinde p5–p95 sütunu ve sınırlılık paragrafı var. Ancak ofis ve yazılımda aralığın T belirsizliğini içermediği yazılmamış | KISMEN (Düzeltme 2) |
| 21 | T tablosu, duyarlılık, Spearman matrisi, Bilinmeyenler | var | var | GEÇTİ |
| 22 | Mutlak yerel yol | — | Rapor ve özet JSON'da sürücü yolu, `Users`, `Desktop` ya da `AppData` eşleşmesi yok | GEÇTİ |
| 23 | Ciro / siyasi veri / OSM / "başarılı" | — | "ciro", "satış" ve "OSM" yalnızca olumsuzlama ya da dışlama bağlamında geçiyor; siyasi ifade yok; "başarılı" yalnızca "kararı değerlendiriciye aittir" cümlesinde geçiyor | GEÇTİ |
| 24 | data/firma, uzman anahtarı | — | Kodda `firma` veya `uzman` geçmiyor; ben de bu dosyaları açmadım | GEÇTİ |
| 25 | Mevcut dosyalar değişmemiş | üzerine yazılmadı | `git diff HEAD` boş (izlenen `models/skor_*.parquet`, `features/firsat_skoru.parquet`, `features/h3_ozellikler.parquet` vb., profiller). Git dışı `features/*_istanbul.parquet` mtime 10:16 ve 10:45, endeks çıktıları 10:55-10:56. `models/` içinde yeni dosya olarak yalnızca `endeks_ozet_istanbul.json` var | GEÇTİ |
| 26 | Kümeleşme dönüşümü testli | — | `test_kumelesme_tepe_ve_form`, `_esik_ustu_azalir`, `_normalize_simetrik_baglar`, `_T_gerekli` | GEÇTİ |

Kapı listesi notu: `tasks/kapi-kontrol-listesi.md` dosyasında yalnızca Kapı 1-4 var. Kapı 5 maddeleri `reports/rapor4.md` içinde önerilmiş ama listeye eklenmemiş. Bu adıma uyan maddeleri (pytest; profil ve ağırlık durumu; skor histogramı ve "dar aralıkta toplanma"; ciro, siyasi veri, data/firma) yukarıda uyguladım. "Skorlar dar bir aralıkta toplanmıyor" maddesine gelince: ilk 20'nin ham aralığı p95−p5 aralığının 0,008-0,067'si kadar. Rapor bunu görevin istediği gibi yorumsuz ölçmüş; geçip geçmediği kapıda kullanıcının kararıdır.

## 2. Yöntem değerlendirmesi (kümeleşme dönüşümü, kesikli küçük sayımlar)

Ölçtüklerim (aday 18.071; sayım → kümeleşme bileşeninin normalize değeri):

| Profil (T = p75) | x = 0 | x = T | x = 2T | x = 3 | x = T olan hücre | İlk 100'de x = T | En yoğun %1 hücrenin sıra ortancası (en iyi) |
|---|---|---|---|---|---|---|---|
| Ticari ofis (T = 1) | 0,503 (13.502 hücre) | 0,950 | 0,503 (830 hücre) | 0,093 | 1.814 | 100/100 (ilk 500'de 492) | 3.378 (2.344); en yüksek sayımlı 10 hücre 2.462-5.781. sırada |
| Yazılım ofisi (T = 1) | 0,527 (12.912) | 0,955 | 0,527 (889) | 0,130 | 1.639 | 100/100 (ilk 500'de 394) | 2.411 (965) |
| Kafe-restoran (T = 18) | 0,347 (6.945) | en yüksek | 0,347'ye yakın (x = 36) | 0,722 | küçük grup | 8/100 | 2.995 (2.244) |

Mekanizma:
1. **Bağ yığılması.** Sayımlar tam sayıdır. T küçük olduğunda x = T olan hücreler büyük bir bağ grubu oluşturur (ofiste 1.814 hücre). Yüzdelik normalizasyon bu grubun hepsine aynı en yüksek değeri (0,95) verir. Grubun hemen altındaki değer ise 0,50'dir. Ofiste bu sıçrama ağırlıkla çarpılınca 0,3 × 0,447 ≈ 0,134 eder. Diğer beş bileşenin toplam ağırlığı 0,7 olsa da ilk 100'e yalnızca x = T hücreleri girebiliyor. Sonuçta sıralama fiilen iki aşamalı bir süzgeç oluyor: önce "tam olarak 1 ofis" koşulu, sonra ulaşım ve nüfus.
2. **Simetrik doğrusal kol.** g(2T) = g(0). Ofiste 2 ofisli hücre ile hiç ofis olmayan hücre eşit puan alıyor, 3 ve üstü ise hiç ofis olmayandan daha düşük puan alıyor. Büyük sayımlarda 2T − x çok negatif olduğu için en yoğun iş kümeleri bileşende sıfıra yakın değer alıyor ve sıralamanın binlerce sıra aşağısına iniyor. Profil gerekçesi "ofis yoğunluğu kümeleşme olarak olumlu" (rapor4) diyor; T = 1 iken bu amaç fiilen tersine dönüyor.
3. **T'nin aday dağılımından seçilmesi.** Aday hücrelerin %72-75'inde sayım 0'dır. Bu yüzden p50 = 0 ve p75 = 1 çıkıyor. Yani T, "iyi bir kümenin büyüklüğü"nü değil, sıfırların payını yansıtıyor.
4. **Sıra aralığı yanıltıcı derecede dar.** Ofis ve yazılımda ilk 20'nin p95 − p5 ortancası 3. Bunun nedeni, ağırlık oynatmanın x = T süzgecini hiç bozamaması. Oysa T değişince ilk 20 örtüşmesi 0 oluyor.

Kendi denediğim alternatif (öneri amaçlı, karar değil): T'yi yalnızca sıfırdan büyük sayımların yüzdeliği olarak almak sorunu çözmüyor. Ofiste T = 2 ya da 4, yazılımda T = 3 ya da 6 alındığında ilk 20 örtüşmesi 0. İlk 20'de x = T olan hücre sayısı 10-20 arası. En yoğun %1'in sıra ortancası 3.447-4.353. Yani sorun yalnızca T'nin seçiminde değil; tepe dönüşümü ile yüzdelik normalizasyonun birleşiminde.

**Hüküm:** Bu bir uygulama hatası değil. Ajan, görev dosyasındaki formu (g(x) = x / 2T − x, aday p75 T) birebir uygulamış ve sonuç bağımsız hesapla aynı çıkmış. Rapor yığılmanın belirtilerini de yazmış: "20/20 sayım = T" ve "T = 0 tarife uymayabilir". Ancak ticari ofis ve yazılım ofisi endeksinin şu anki hâli, profilin tarif ettiği ilgili-insan kavramını ölçmüyor. Raporda bu durumun sonucu sayılarla gösterilmemiş: 0 ile 2T'nin eşitlenmesi, en yoğun kümelerin binlerce sıra aşağı inmesi, aralığın T belirsizliğini içermemesi. Rapor üstelik "hangi T'nin makul olduğuna dair bir ölçüt bu veride yoktur" diyor; oysa yukarıdaki tablo kolayca üretilebilecek bir tanı ölçütüdür. Kullanıcı T'yi bu bilgi olmadan seçerse ofis ve yazılım ilk 20'si yanlış yorumlanır. Bu nedenle sorunu yalnızca "doğru ifade edilmiş bir sınırlılık" olarak kabul etmiyorum. RED, raporlama ve karar paketinin eksikliği içindir; yöntemi değiştirmek kullanıcı kararıdır (karar 12).

Öneriler (karar değil; seçim kullanıcıda):
- T'yi sıfırdan büyük sayımların yüzdeliği olarak tanımlamak. Tek başına yetmediğini yukarıda ölçtüm.
- Eşikten sonra düz kalan (plato) ya da yavaş azalan bir kol; ör. g(x) = min(x, T), ya da T − c·(x − T) ile c < 1.
- Sürekli/yumuşatılmış form: log(1 + x) ya da x·exp(−x/T) gibi tek tepeli bir fonksiyon. Normalizasyonda yüzdelik yerine min-max ya da rankit kullanmak, bağ yığılmasının yarattığı sıçramayı azaltır.
- Ofis ve yazılımda kümeleşmeyi monoton artı (+) kabul edip doygunluğu ayrı bir bileşen olarak ele almak. Bu profil değişikliği olduğu için kullanıcı onayı gerekir.
- Her seçenek için aynı tanı tablosunu (sayım → normalize değer, en yoğun %1'in sırası, ilk 20 örtüşmesi) üretip kullanıcıya göstermek.

## 3. Diğer bulgular

- Mahalle market Faz 2 sağlamasında 3 hücre farklı. Yeni sıra / Faz 2 sırası: 17/21, 18/24, 19/22 (yalnızca yeni listede) ve 21/6, 24/12, 44/20 (yalnızca Faz 2 listesinde). Faz 2'de 6. ve 12. sıradaki hücreler 21. ve 24. sıraya inmiş. Görev madde 6 "farkın nedeni rapora" diyor; raporda "nedeni ayrıca incelenmedi" yazıyor.
- Raporda "kümeleşme bileşeni çıkarılınca ilk 20 örtüşmesi de sıfıra yakındır" deniyor; değer üç profilde de tam 0,00. Küçük bir ifade düzeltmesi.
- Mahalle market geniş oynatmada ilk 20 korunan hücre sayısının p5 değeri 1 (ortanca 14). Raporda sayı var ama yorum yok. Bu, görevin "yorumsuz ölç" kuralına uygun; bilgi olarak not ediyorum.
- `kaynak_ad_duzelt` görünmeyen bir yer tutucu (U+E000) kullanıyor. Kaynak dosyada "" gibi göründüğü için okuyan kişiyi yanıltabilir; `""` biçiminde yazılması önerilir (işlevsel hata değil).

## 4. Düzeltme listesi (RED)

1. Rapora (Bölüm 2'ye) üç kümeleşme profili ve her aday T için bir tanı tablosu ekleyin: sayım → normalize bileşen değeri (en az x = 0, T, 2T ve p99), x = T bağ grubunun büyüklüğü, ilk 100'de x = T payı, en yoğun %1 hücrenin sıra ortancası. Rapor şunu açıkça yazmalı: ticari ofis ve yazılım ofisinde T = 1 iken 2 sayımlı hücre ile 0 sayımlı hücre eşit puan alıyor ve en yoğun ofis/yazılım kümeleri 2.000-6.000. sıralara iniyor. Bu, profilin "kümeleşme olumlu" gerekçesiyle çelişiyor.
2. Ticari ofis, yazılım ofisi ve kafe-restoran ilk 20 tablolarının başlığına ya da sınırlılık paragrafına şunu ekleyin: "Sıra aralığı yalnızca ağırlık belirsizliğini içerir; T belirsizliği dahil değildir; T değişince ilk 20 örtüşmesi 0'a düşer (Bölüm 2)."
3. "Bilinmeyenler" bölümündeki "Hangi T'nin makul olduğuna dair bir ölçüt bu veride yoktur" cümlesini, 1. maddedeki tanıya göre düzeltin. "Kullanıcıdan beklenen kararlar" bölümüne T değerine ek olarak dönüşüm formu ve T tanımı seçeneklerini (yukarıdaki öneriler) yalnızca seçenek olarak ekleyin; seçmeyin, ağırlık ve formu değiştirmeyin (karar 5, 11, 12).
4. Mahalle market Faz 2 ilk 20 farkının (0,85) nedenini hücre düzeyinde yazın: hangi hücreler hangi sıralara kaydı ve hangi bileşenin yüzdeliği aday kümesi değişince en çok değişti.
5. (Küçük) "sıfıra yakındır" ifadesini "0,00" olarak düzeltin.

## Kullanıcıya bakılacaklar

1. Ticari ofis ve yazılım ofisi ilk 20 hücrelerini haritada bilinen iş bölgeleriyle karşılaştırın. T = 1 iken bu hücrelerin hepsinde 10 dk içinde tam 1 ofis veya yazılım POI'si var; en yoğun kümeler listenin çok altında kalıyor.
2. Kümeleşme için yalnızca T değerini mi, yoksa dönüşüm formunu da mı (plato, yumuşak azalma, monoton artı) seçmek istediğinize karar verin. Bu kararı düzeltilmiş tanı tablosunu gördükten sonra verin.
3. Kapı 5 kontrol listesi `tasks/kapi-kontrol-listesi.md` dosyasına henüz eklenmemiş (yalnızca rapor4'te öneri olarak duruyor); kapıdan önce eklenmesi gerekir.
