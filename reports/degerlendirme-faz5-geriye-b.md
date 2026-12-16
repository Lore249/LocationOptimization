Karar: KABUL

# Değerlendirme: Faz 5, Adım 5.6, B bölümü (yaya akışı uyumu ve `reports/geriye-test.md`)

Tarih: 2026-12-16. Bağlayıcı: `tasks/faz5-geriye-test.md` (7208190), `tasks/faz5-esikler.md` (2fbe531, 7ac7d2e), `tasks/kararlar-faz5.md`. Kapı: Kapı 5.

**Geçerli karar: Tur 2 (en alttaki bölüm).** Aşağıdaki "Özet", "Engelleyici bulgular" ve Bölüm 1-5, RED verilen Tur 1 kaydıdır; satır numaraları o sürüme aittir.

**Özet:** Hesap doğru; bütün sayılar kendi kodumla aynı çıktı. Düşük sonuç bir hata ürünü değil. RED yalnızca rapor metni içindir: ilk tablo, görev dosyasının ve karar 43'ün istediği biçimde değil. Yeniden hesap gerekmez; JSON'daki sonuçlar değişmemelidir.

Denetlenen sürüm (SHA-256, ilk 12 hane): `models/geriye_test_istanbul.json` a42c2fd53874; `reports/geriye-test.md` 42d4d7cbbda6; `tools/geriye_test.py` dfc641e4006a; `tools/geriye_test_b.py` 8cbec3e57bd7; `tools/geriye_test_rapor.py` 9750a6afcc55; `tests/test_geriye_test.py` 45a61877c753.

## Engelleyici bulgular
1. **İlk tabloda Test 4'ün sonucu yok** (rapor satır 13-14; `tools/geriye_test_rapor.py`, `ust_tablo`). Görev "Çıktılar": en üstte her testin "geçti / geçmedi / yapılamadı" tablosu. Karar 43: ilk tabloda market üç satır ya da "kısmen geçti" biçimi. Şu an market tek satır ve sonucu "aşağıdaki tablo". Sonuç: ilk tabloda markete ait tek karar, Test 1'in kalın "geçti"si; altı "geçmedi" orada görünmüyor. Ayrıntı tablosunun hemen altta olması bunu hafifletir, gidermez. Satır 13-14 yerine (değerler JSON'dan üretilerek):

   ```
   | 4. Yaya akışı, market indirim | **geçmedi** | Spearman 0,1652 (eşik 0,4); market notları tablonun altında |
   | 4. Yaya akışı, market süpermarket | **geçmedi** | Spearman 0,1133 (eşik 0,4); aynı not |
   | 4. Yaya akışı, market mahalle market | **geçmedi** | Spearman 0,0873 (eşik 0,4); aynı not |
   | 4. Yaya akışı, kafe-restoran | **geçmedi** | Spearman 0,3926 (eşik 0,4) |
   | 4. Yaya akışı, ticari ofis | **geçmedi** | Spearman 0,3642 (eşik 0,4) |
   | 4. Yaya akışı, yazılım ofisi | **geçmedi** | Spearman 0,3524 (eşik 0,4) |
   ```
2. **Özet, temel çizgi sonucunu açık söylemiyor** (satır 38-40). "Temel çizgiden yüksek" grubu boş olunca kod onu hiç yazmıyor; okuyucu sonucu eksik gruptan çıkarmak zorunda. Koşullu cümle olarak eklenmeli: "Hiçbir endeks, yalnızca-nüfus ya da toplam POI yoğunluğu çizgisinden ayırt edilebilir biçimde yüksek değil. Market üç biçimde toplam POI yoğunluğundan, iki biçimde (süpermarket, mahalle market) yalnızca-nüfustan da düşük."
3. **Yanlış bölüm atfı** (satır 12): Test 3 için "Bölüm 5.3" yazıyor; ayrıntı Bölüm 5.2'de, 5.3 duyarlılıktır.

Madde 1 ve 2 için `test_diskteki_rapor_kod_ciktisi_ve_zorunlu_icerik` genişletilmeli. Mevcut test yalnızca "## 2. Özet" öncesini tarıyor; bu yüzden ikinci tablo koşulu sağlıyor ve eksik yakalanmıyor.

## 1. Bağımsız yeniden hesap
Kendi betiğim: kendi birleştirmem, scipy Spearman, kendi bootstrap kodum; proje işlevleri kullanılmadı.

| Seri | Rapor | Benim | Rapor aralığı | Benim aralığım (10.000 çekim, başka seed) |
|---|---|---|---|---|
| Market indirim | 0,1652 | 0,1652 | [0,0317; 0,3186] | [0,0321; 0,3233] |
| Market süpermarket | 0,1133 | 0,1133 | [0,0163; 0,2529] | [0,0178; 0,2609] |
| Market mahalle market | 0,0873 | 0,0873 | [-0,0568; 0,2465] | [-0,0502; 0,2499] |
| Kafe-restoran | 0,3926 | 0,3926 | [0,2677; 0,4985] | [0,2691; 0,5046] |
| Ticari ofis | 0,3642 | 0,3642 | [0,1985; 0,4752] | [0,2025; 0,4812] |
| Yazılım ofisi | 0,3524 | 0,3524 | [0,1915; 0,4802] | [0,1915; 0,4833] |
| Ulaşımsız kafe / ofis / yazılım | 0,3797 / 0,3487 / 0,3460 | aynı | | yakın |
| `nufus_10dk` / `poi_10dk` / `skor_ana` | 0,2622 / 0,4096 / 0,3670 | aynı | | yakın |

Nokta değerlerde fark en çok 6e-17. On iki fark etiketinin hepsi 10.000 çekimde aynı.

**Düşük sonuç hata ürünü mü? Hayır:**
- 244 birim, 242 hücre, 30 blok; birleştirmede kayıp 0, NaN 0, birim sırası aynı. Kafe için her birimin değeri hücresinden tek tek okunup doğrulandı.
- Yön doğru: altı dosyada `endeks` ile `-sira` ve `ham_skor` arasında Spearman 1. `sira` kullanılmamış.
- `h3` ile `lat` uyumlu; endeksteki `ham_nufus` ile `nufus_10dk` farkı 0 (endeks güncel özelliklerden).
- Birimleri ham yolcu ve konum dosyasından kendi bağlama kodumla yeniden kurdum: 257 / 244, hücre ve günlük ortalama donmuş CSV ile aynı, kapsama 0,9444925843916806.
- Üç duyarlılığın 18 değeri dört ondalıkta aynı (birleştirmesiz: 280 / 267 birim, 3 belirsiz anahtar). Karar değişmiyor.

**Sınırdaki etiket:** kafe − nüfus farkının alt sınırı 0'a çok yakın. Rapor -0,0156; benim 1.000 çekimlik bir çalıştırmam +0,0020, 10.000 çekim -0,0136, 20.000 çekim -0,0118. Etiket doğru ("ayırt edilemiyor"), ama sınırda.

## 2. Kurallar ve tanım yorumları
- Eşik yuvarlanmadan uygulanmış; kafe 0,3926 "geçmedi". Market 0/3 "geçmedi"; "kısmen geçti" kullanılmamış. Ortalama yok. Ulaşımsız formül ve karar dalları göreve uygun.
- "Tümü 0'ın üstünde": görev cümlesinin öznesi "farkın aralığı"dır; %95 aralık yorumu metne uygun. Öteki okuma iki satırda endeks lehine olurdu; seçilen yorum endeksi kayırmıyor.
- Birleştirmesiz = 0 m ve 3 anahtarın dışarıda kalması: "tahminle konum atanmaz" kuralıyla uyumlu; karara girmiyor.
- "Sonuca bakmadan seçildi" ifadesi ajan beyanıdır. Dosya zamanları (kod 21:41-21:45, çalıştırma 21:47) çelişmiyor, ama kod commit'li olmadığı için kanıtlanamaz. Sonuca göre seçildiğine dair iz görmedim.

## 3. Rapor içeriği
- Zorunlu cümle özet bölümünde aynen var. "Altı satırın hiçbiri eşiği geçmedi", kafe/ofis/yazılım aralıklarının 0,4'ü içermesi ve POI çizgisinin altı satırdan da yüksek nokta değeri özette yazılı.
- Nedenler "hipotez, sınanmadı" işaretli. "Geçmedi" sonucu ilişkisizlik diye yorumlanmamış; testin sınırı Bölüm 7'de.
- Test 1 sayıları 5.4b ile aynı (0,3695; 0,3658; 0,3410; aralıklar). "Eşik 3 geçti"nin yanında nüfustan ayırt edilememe yazılı.
- Test 2 gerekçesi görev dosyasıyla aynı. Test 3: kendi sayımım 432.226 kayıtta 4 `permanently_closed`; kategorileri nakliye ve ambalaj, pozitif kümelerle ilgisiz.
- Market notları (karar 36, 39) özette, tablo altında, Test 1'de ve `skor_ana` satırında var.
- Görevde olmayan sonuç analizi yok. Ciro tahmini, kesin sıralama iddiası, işletme adı, mutlak yol, siyasi veri ve `data/firma` yok.

## 4. Test, güvenlik, sıra
- `pytest`: 697 geçti. Ad taraması: TEMİZ.
- B kurallarını bozan 15 küçük değişiklik denedim (proje dışında kopya): 15'i de yakalandı.
- Dondurulan dört dosya ae55db0 ile aynı; özet JSON'da yalnızca satır sonu farkı var (CRLF/LF). Görev ve eşik dosyaları 7208190 ve 7ac7d2e ile aynı.
- JSON'daki 20 girdi SHA-256 değeri diskle aynı. `features/`, `models/`, `config/`, `tasks/` altında izlenen dosyalarda değişiklik yok.
- Sıra: eşik (10 Aralık) < görev 20:54:59 < indirme 20:55:40 < eşleme commit'i 21:36:49 < sonuç 21:47:33. Sonuç zamanı dosyanın kendi kaydıdır.

## 5. Kapı 5 maddeleri
| Madde | Durum |
|---|---|
| pytest geçiyor (eski 174 test dahil) | karşılandı (697) |
| Eşikler sonuçtan önce commit edilmiş | karşılandı |
| Ciro, siyasi veri, `data/firma` yok | karşılandı (bu adımın dosyaları) |
| Mekânsal blok doğrulama, temel çizgi ve ablasyon | yalnızca market; kanıt 5.4b raporunda, burada özet |
| Zamansal test | **yarım:** "yapılamadı" gerekçesi var; ileriye dönük kayıt (`models/ileriye_kayit_istanbul.json`) henüz yok |
| Dört profil; skor histogramı; kararların yazılı olması | bu raporun konusu değil; önceki adımların kanıtıyla kapıda gösterilmeli |
| Kullanıcının gözle bakacakları (ilk 10 hücre, ayrışan hücreler) | eksik; kullanıcı yapacak |

## Engelleyici olmayan öneriler
1. Karar 29'un sınırlılık cümlesi raporda yok. Bölüm 7'ye: "Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanır ve birbirine yakındır; benzer üç Spearman değeri üç bağımsız kanıt sayılmaz."
2. Kafe − nüfus etiketinin sınırda olduğu bir cümleyle yazılabilir.
3. Bölüm 5.4 başlığındaki "sonuca bakmadan seçilen" ifadesi "(ajan beyanı; commit ile kanıtlanamaz)" ile tamamlanmalı.
4. Satır 38-41: ad listesi virgüllü adlar yüzünden zor okunuyor; ayraç ";" olabilir. Satır 153: "%4,31'sini" yerine "%4,31'ini".
5. `fark_cekim_pozitif_pay` JSON'da var, görevde ve raporda yok; kullanılmayacaksa çıkarılabilir ya da "raporlanmadı" notu yeter.

## Kullanıcıya bakılacaklar
1. Altı endeks satırının hiçbiri yaya akışı eşiğini geçmedi; basit POI sayısı bu testte altısından da yüksek nokta değer verdi (market için fark belirgin, diğer üçünde ayırt edilemiyor).
2. Market sonucu çok düşük. Neden bilinmiyor; market profilinin hangi soruya cevap verdiğine (kalabalık mı, boşluk mu) siz bakmalısınız. Eşik ve ağırlık bu sonuca göre değiştirilmemeli.
3. Kadıköy, Kabataş, Bostancı (Marmaray/M8) ve Haliç gibi yoğun kıyı istasyonları kural gereği testin dışında.

# Tur 2 (2026-12-16): KABUL

KABUL şu sürüme verilmiştir (SHA-256, ilk 12 hane): `models/geriye_test_istanbul.json` a42c2fd53874; `reports/geriye-test.md` 1e700cf7cc1c; `tools/geriye_test.py` dfc641e4006a (Tur 1 ile aynı); `tools/geriye_test_b.py` ebb9ada2c104; `tools/geriye_test_rapor.py` dda0461d846b; `tests/test_geriye_test.py` bd96a6ddf4f8.

## 1. Engelleyici bulgular
| Bulgu | Durum | Kanıt |
|---|---|---|
| İlk tabloda Test 4 sonucu yok | kapandı | altı satır, hepsi "geçmedi"; değer ve karar JSON'dan. Test 1 market satırında da "markete genel bir karar değildir" yazıyor |
| Temel çizgi cümlesi açık değil | kapandı | cümle özette; "yüksek" etiketi çıkarsa kendiliğinden kalkıyor, biçim sayıları JSON'dan |
| Test 3 atfı | kapandı | Bölüm 5.2 |

Üreticide 6 bozma denedim (proje dışında kopya): satır eksiltme, kararı sabit yazma, eski atıf, koşulsuz cümle, cümleyi silme, Test 1 notunu silme. Her seferinde rapor da bozuk kodla yeniden üretildi; 6'sını da içerik testleri yakaladı.

## 2. JSON bozulup yeniden yazıldı mı, aynı mı?
Aynı. Tur 1'de proje dışına aldığım kopya ile şimdiki dosya bayt bayt eşit (`cmp`); SHA-256 Tur 1 kaydımdakiyle aynı. Tur 1'deki yeniden hesabım bu içeriğe karşı yapıldığı için geçerliliğini koruyor. JSON'daki 20 girdi SHA-256 değeri de diskle aynı. `--sadece-rapor` kopyada çalıştırıldı: JSON değişmedi.

## 3. JSON'da 697, raporda 701
Kabul edilebilir. JSON sonuç üretildiği andaki kaydı, rapor düzeltme sonrasını gösteriyor; ikisi de kendi anında doğru. Testin hariç tuttuğu üç satır elle verilen dış denetim özetidir, sonuç sayısı içermez; kalan bütün satırlar karşılaştırılıyor. Raporda yalnızca "önceki 697 + 4 yeni; düzeltme turu 1" yazıyor, JSON'un eski sayıyı taşıdığı açık değil (öneri 1).

## 4. Özetin kısalması
- Tur 1'deki 12 maddenin içeriği 7 maddede duruyor; kaybolan olumsuz sonuç ya da sınırlılık yok. Zorunlu cümle ayrı madde ve aynen.
- Karar 29 cümlesi özette ve Bölüm 7'de var.
- Kafe-nüfus sınır notu etiketi değiştirmiyor. Lehte deneme (+0,0020) ile aleyhte ikisi (-0,0136; -0,0118) birlikte verilmiş; ne yumuşatıyor ne sertleştiriyor. Ek ölçümüm: 1.000 çekimlik 20 bağımsız tekrarın hiçbirinde alt uç 0'ın üstüne çıkmadı (-0,021 ile -0,002 arası), yani "ayırt edilemiyor" ağır basan sonuç.
- Bölüm 3-5.3 metni Tur 1 ile aynı.

## 5. Genel kontroller
`pytest` 701 geçti. Ad taraması TEMİZ. `features/`, `models/`, `config/`, `tasks/` altında izlenen dosyalar ae55db0 ile aynı; `features/` altında yeni yazılmış dosya yok. Ciro tahmini, işletme adı, mutlak yol, siyasi veri, `data/firma` yok.

## Engelleyici olmayan öneriler
1. Bölüm 6'ya bir cümle: "JSON'daki dış denetim kaydı ilk çalıştırmaya aittir (697 test); bu satır düzeltme sonrasıdır."
2. Bölüm 7'deki "başka seed" yerine "başka rastgele üreteç ya da seed": +0,0020 veren denememde seed numarası aynı, üreteç farklıydı. Bunu Tur 1'de yazmamıştım.
3. Özetin 4. maddesi uzun; ikiye bölünebilir.

## Kapı 5
Tur 1 tablosu geçerli (pytest 701). Kapıdan önce eksik: C bölümü (ileriye dönük kayıt) ve kullanıcının gözle kontrolü.

## Kullanıcıya bakılacaklar (geçerli liste)
Tur 1 sonundaki üç madde aynen geçerlidir.
