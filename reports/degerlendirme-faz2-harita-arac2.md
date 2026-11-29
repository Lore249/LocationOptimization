Karar: KABUL

# Değerlendirme: faz2-harita-arac2, Tur 2 (2/2)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-29.
Denetlenen: tasks/faz2-harita-arac2-duzeltme1.md; tools/harita.py, tests/test_harita.py ve reports/hesaplama-harita-arac.md'nin "Düzeltme 1" bölümü.
Geçici kod ve PNG'ler (proje dışında): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\harita_denetim\ (tur2.py, png2\, mut\mutate.py). Proje dosyalarında değişiklik yapılmadı; reports/ altına PNG yazılmadı.

## Tur 2 özeti
Tur 1'deki iki hata düzeltilmiş. Gerçek veriyle yeniden ürettiğim PNG'ler normal boyutta, pencere dışında etiket ya da vurgu yok. Dışarıda kalan vurgular hem dönüş değerinde hem `warnings.warn` ile bildiriliyor. Yeni testler hatayı gerçekten yakalıyor: hatayı geri getiren her kopyada test düştü. Dört düzeltme maddesinin dördü de karşılandı.

## T2-1. pytest (gerçek çıktı)
- `python -m pytest -q` → `98 passed in 7.21s`
- `python -m pytest -q tests/test_harita.py` → `15 passed in 3.25s`

İkisi de ajanın yazdığı sayılarla aynı (98 / 15).

## T2-2. Tur 1'de hata veren iki çağrı, aynı gerçek veriyle
Veri: models/skor_mahalle_market.parquet, 19.405 hücre, yalnızca okundu (md5 9c81560a…, değişmedi).

| çağrı | tur 1 | tur 2 |
|---|---|---|
| `vurgulu_harita(..., ilk 5 hücre A–E, kapsam=(28,84; 40,99; 28,90; 41,03))` | PNG 4104×1204, boşlukta "A" | PNG 929×726. Dönüş `{'disarida_kalan': ['A'], 'cizilen': ['B','C','D','E']}`. Uyarı: "kapsam dışında kalan vurgu hücreleri çizilmedi: A". 4 metin var, hepsi eksen sınırları içinde ve clip_on=True. Koleksiyon sayısı 5 (1 arka plan + 4 vurgu), yani A'nın poligonu da çizilmemiş. |
| `hucre_haritasi(..., etiketler=sira, kapsam=(28,85; 40,99; 28,92; 41,04))` | 62 etiket başlığın ve renk çubuğunun üstüne taşıyor | PNG 900×765. 280 etiket var; bu, merkezi pencerenin tam içinde kalan hücre sayısıyla (280) aynı. Pencere dışında ya da kırpılmamış metin 0. `disarida_kalan` 19.125 eleman (= 19.405 − 280). Kenar 0. |

Görsel kontrol (Read ile; png2\vurgulu_kapsam.png ve png2\etiket_kapsam.png): başlık temiz, taşan etiket yok. Kenardaki etiketler çerçevede kırpılıyor.

## T2-3. Renk çubuğu, etiket metni, çok panel
- vurgulu_harita: gri renk çubuğu ekli, etiketi "nüfus (10 dk yürüme)" (varsayılan); `arka_etiket` parametresi testte çalışıyor.
- cok_panel_yakin, 15 panel (ilk 5 / orta 5 / son 5, A–O):
  - dönüş `{'panel': 15}`
  - renk çubuğu tek ve ortak (etiketi "nüfus (10 dk yürüme)"); aralığı arka plan değerlerinin min–max'ı (0–1)
  - 15 panelin 15'inde başlık yalnızca harf; eksen merkezi h3 merkeziyle aynı (fark 0); pencere 4.000 × 4.000 m; tek metin, o panelin harfi
  - hatalı panel 0
- Görsel (png2\panel.png, 2209×1263): 3×5 düzen, sağda tek ortak gri renk çubuğu, harfler okunuyor.

## T2-4. Dönüş değeri değişikliği
`grep -rn "hucre_haritasi|vurgulu_harita|cok_panel_yakin|from harita|import harita" --include=*.py` tools/harita.py ve tests/test_harita.py dışında sonuç vermiyor (tools/uzman*.py dahil). Kırılan çağıran yok. Testler yeni sözlük dönüşüne göre güncellenmiş.

## T2-5. Yeni testler hatayı yakalıyor mu (mutasyon denemesi, scratchpad kopyası)
| kopya | sonuç |
|---|---|
| orijinal | 15 passed |
| clip_on kaldırıldı | 2 failed (test_vurgulu_pencere_disi_uyari_ve_donus, test_hucre_haritasi_etiketler_pencere_icinde) |
| vurgu pencere filtresi kaldırıldı | 1 failed (test_vurgulu_pencere_disi_uyari_ve_donus) |
| hücre etiket filtresi paylı pencereye döndürüldü (tur 1 davranışı) | 1 failed (test_hucre_haritasi_etiketler_pencere_icinde) |
| tur 1 davranışının tamamı geri getirildi | 2 failed |

Testler hatanın her bileşenini ayrı ayrı yakalıyor.

## T2-6. Rapor
- reports/hesaplama-harita-arac.md başında "Düzeltme 1" var.
- Yanlış ifade düzeltilmiş: "Önceki ... ifadesi ... yanlıştı"; Bilinmeyenler'de "merkezi pencerenin KESİN içinde olan hücreler etiketlenir, clip_on=True, ... disarida_kalan". Benim ölçümümle tutarlı.
- Gerçek pytest çıktısı (98 / 15) var; eski 92 / 10 değerlerinin eski olduğu belirtilmiş.
- Dış servis, karo, requests ya da URL yok (grep). Yeni içe aktarılan yalnızca standart kütüphaneden `warnings`; yeni paket yok.
- Ciro, skor yorumu ya da siyasi veri yok.

## Engelleyici olmayan notlar (Tur 2)
1. Raporun "Ne yapıldı" bölümündeki `vurgulu_harita` ve `cok_panel_yakin` imzalarında `arka_etiket` parametresi yok; yalnızca Düzeltme 1 bölümünde geçiyor. Kozmetik.
2. `hucre_haritasi(..., etiketler, kapsam)` dönüşündeki `disarida_kalan`, şehir ölçeğinde çağrıldığında 19 binden fazla eleman içeriyor. Çağıran bunu yazdırırsa çıktı kalabalıklaşır. İşlev doğru.
3. Varsayılan renk çubuğu etiketi "nüfus (10 dk yürüme)". Veri-ajani arka plana başka bir değişken (örn. yüzdelik) verirse `arka_etiket` parametresini mutlaka buna göre ayarlamalı; yoksa etiket yanıltıcı olur.
4. Kapsam dışı (yalnızca not): reports/degerlendirme-faz2-uzman-secim.md ve tasks/faz2-uzman-secim.md yeni; uzman dosyaları değişmeye devam ediyor. Bu denetimde değerlendirilmedi.

## Kullanıcıya bakılacaklar (Tur 2)
1. Uzman panellerindeki gri skalanın ve renk çubuğu etiketinin, gerçekte çizilen değişkenle (ham nüfus mu, yüzdelik mi) uyumlu olduğunu veri-ajani çıktısında kontrol edin.
2. Taban harita (yol, kıyı, Boğaz) yok; uzmanların panellerde konumu tanıyıp tanıyamayacağına bakın.
3. Gerçek uzman paketi üretildiğinde bir panel PNG'sine göz atın; harflerin okunduğunu ve çerçeve dışına taşma olmadığını görün.

---

# Tur 1 kaydı (değiştirilmedi; o turun kararı RED idi)


# Değerlendirme: faz2-harita-arac2 (tur 1/2)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-29.
Denetlenen: tasks/faz2-harita-arac2.md, reports/hesaplama-harita-arac.md, tools/harita.py, tests/test_harita.py.
Geçici kod ve PNG'ler (proje dışında, scratchpad): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\harita_denetim\ (denetim.py, etiket_kapsam.py, png\). reports/ altına PNG yazılmadı.

## Özet
Temel işlevler doğru çalışıyor:
- Tam haritada kenar kalınlığı 0.
- Kapsam penceresi doğru.
- Vurgu etiketleri doğru hücrede.
- Çok panelde merkezler ve 4 km'lik (yarıçap 2 km) pencereler doğru.
- Testler geçiyor.

Ancak `kapsam` kullanıldığında pencere dışındaki etiketler eksen alanının dışına çiziliyor. Bu iki fonksiyonda görüntüyü bozuyor:
- `vurgulu_harita(..., kapsam=...)`: pencere dışındaki bir vurgu hücresinin etiketi şeklin dışına çiziliyor ve PNG 4104×1204 piksele büyüyor.
- `hucre_haritasi(..., etiketler=..., kapsam=...)`: kenardaki etiketler başlığın ve renk çubuğunun üstüne taşıyor.

Raporda bu durumun tersi yazıyor ("yalnızca pencere içindeki hücrelere etiket yazılır"). Hata uzman paketinin yakın görünümlerinde doğrudan karşılaşılacak türden olduğu için RED.

## 1. pytest (gerçek çıktı)
- `python -m pytest -q` → `93 passed in 6.40s`. Ajan 92 demişti. Fark tests/test_uzman.py'den geliyor: dosya 14:23'te değişmiş, ajanın raporu 14:22'de yazılmış. Toplanan testler dosya bazında sayıldığında test_harita 10, test_uzman 4. Bu denetimin kapsamı dışında.
- `python -m pytest -q tests/test_harita.py` → `10 passed in 1.89s`. İddiayla aynı.

## 2. Geriye uyumluluk
- HEAD'deki eski imza `hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False)`. Yeni parametreler sona, isteğe bağlı olarak eklenmiş.
- Eski konumsal çağrı biçimi çalışıyor:
  - sayısal, 50 hücre: dönüş 0,2, çizgi kalınlığı 0,2 (eski davranış)
  - kategorik ve etiketli, 7 hücre: çalışıyor, dönüş 0,2
- Dönüş değeri None'dan kenar kalınlığına döndü. `grep -rn "hucre_haritasi|vurgulu_harita|cok_panel_yakin|from harita|import harita" --include=*.py` yalnızca tests/test_harita.py'yi buluyor. tools/uzman*.py dahil hiçbir kod harita.py'yi çağırmıyor, yani kırılan çağrı yok.

## 3. Sentetik ve gerçek veriyle davranış
Gerçek veri: models/skor_mahalle_market.parquet, 19.405 hücre. Yalnızca okundu (md5 9c81560a…). Şekiller `_kaydet` sarmalanarak kaydedilmeden önce incelendi.

| kontrol | sonuç | kanıt |
|---|---|---|
| tam harita kenarı | 0 | dönüş 0; PolyCollection çizgi kalınlığı [0]; 19.405 poligon; eksen etiketi "boylam" |
| kapsam penceresi (28,85; 40,99; 28,92; 41,04) | doğru | xlim/ylim pencereye birebir eşit. 342 poligon çizildi, beklenen (pencere + 0,003° pay) 342 (tam içeride 280). Çizilen merkezlerin pencereden en fazla taşması 0,00299° (payın içinde). Kenar poligonları eksende kırpılıyor; görselde pencere dışı hücre yok (kapsam.png). eksen_gizle ile işaretler boş. |
| vurgulu_harita, kapsam yok | etiketler doğru hücrede | Mahalle market ilk 5 hücresi A–E. Metin konumu ile h3 merkezi arasındaki fark 0,0; vurgu poligonu merkez farkı 0,0; çizgi kalınlığı 0,8 |
| vurgulu_harita, kapsam ile | HATALI | Pencere (28,84; 40,99; 28,90; 41,03), A hücresi bu pencerenin dışında (lng ≈ 28,64). A'nın poligonu kırpılıyor ama metni `clip_on` olmadan çiziliyor. `bbox_inches="tight"` yüzünden PNG 4104×1204 piksele çıkıyor; sol üstte boşlukta tek bir "A" kalıyor, harita sağda küçülüyor (vurgulu_kapsam.png). Tüm vurgular pencerenin içindeyken boyut normal (960×883). |
| hucre_haritasi, etiketler + kapsam | HATALI | Pay bandındaki 62 hücrenin (342 − 280) etiketleri eksenin dışına, başlığın ve renk çubuğunun üstüne yazılıyor (etiket_kapsam.png). Rapordaki "yalnızca pencere içindeki hücrelere etiket yazılır" ifadesi yanlış. |
| cok_panel_yakin, 15 hücre (ilk 5 / orta 5 / son 5, A–O) | doğru | 15 panelin 15'inde: başlık yalnızca harf; eksen merkezi ile h3 merkezi arasındaki fark 0,0 (lat ve lng); pencere genişliği ve yüksekliği 4.000,0 m (yarıçap 2.000 m; boylamda cos(enlem) düzeltmesiyle); tek metin, o panelin harfi ve merkezde; işaretler boş; hatalı panel 0 |
| görsel kontrol (Read ile) | — | tam.png: kenarsız, renkler koyulaşmıyor. panel.png: 3×5 düzen, harfler okunuyor, ortak gri skala. Gri alanlarda çok ince beyaz dikiş çizgileri var (kenar yok, kenar yumuşatma kaynaklı, önemsiz). vurgulu.png: şehir ölçeğinde bitişik B–E etiketleri üst üste biniyor, turuncu hücre etiketin altında görünmüyor (engelleyici değil; yakın görünüm panelleri bunu çözüyor). |

Kenar seçimi testleri ve `pencere_m` metre-derece dönüşümü testlerle uyumlu. Kendi ölçümüm: 2 km yarıçap için 4.000 m kenar.

## 4. Dış servis ve paket
- tools/harita.py içinde `http|requests|urllib|urlopen|socket|contextily|folium|tile|karo` araması yalnızca belge satırındaki "dış servis/karo yok" ifadesini buldu.
- İçe aktarılanlar: math, pathlib, h3, matplotlib, numpy. Yeni paket yok (matplotlib 3.11.2, h3 4.5.1 zaten kurulu).

## 5. Rapor (reports/hesaplama-harita-arac.md)
- Rapor sözleşmesi bölümleri var (Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler).
- Gerçek veriyle harita üretilmemiş; reports/ altında yeni PNG yok (yalnızca eski VIIRS PNG'leri).
- pytest sayıları o anki durumla tutarlı.
- Hatalı ifade (Bilinmeyenler): "Etiketli çağrıda `kapsam` ile yalnızca pencere içindeki hücrelere etiket yazılır." Ölçüm bunun tersini gösteriyor (bölüm 3).
- Raporda ciro, skor yorumu ya da siyasi veri yok.

## Düzeltilecek maddeler
1. `vurgulu_harita(..., kapsam=...)`: pencere dışındaki vurgu hücrelerinin etiketi şeklin dışına çizilmesin. İki yoldan biri seçilebilir: etiket metnine `clip_on=True` vermek ya da yalnızca merkezi pencerenin içinde kalan vurguları çizmek. Pencere dışında kalan vurgular sessizce kaybolmamalı; dönüş değerinde ya da uyarıyla bildirilmeli. PNG boyutu, tüm vurgular pencere içindeyken çıkan boyutla aynı ölçekte kalmalı.
2. `hucre_haritasi(..., etiketler=..., kapsam=...)`: pay bandındaki hücrelerin etiketleri eksen dışına taşmasın. Ya `clip_on=True` verilmeli ya da yalnızca merkezi tam pencere içindeki hücreler etiketlenmeli.
3. Test ekle: kapsamlı çağrılarda (a) eksen dışında görünür metin olmamalı, yani metinlerin hepsi xlim/ylim içinde ya da `clip_on` True olmalı; (b) pencere dışında bir vurgu varken PNG boyutu makul kalmalı (ör. pencere dışında vurgu olmayan çağrıyla aynı boyut).
4. reports/hesaplama-harita-arac.md: yanlış ifadeyi düzelt. Pencere dışı vurguların nasıl ele alındığını yaz. Yeni gerçek pytest çıktısını ekle (test_uzman.py nedeniyle toplam sayı değişebilir; harita test sayısını ayrıca yaz).

## Engelleyici olmayan notlar
- Şehir ölçeğindeki vurgulu haritada bitişik vurgu hücrelerinin etiketleri üst üste biniyor. Veri-ajani için not: bitişik vurgular varsa tam harita yerine cok_panel_yakin ya da kapsamlı görünüm kullanılmalı.
- `kapsam` verildiğinde kenar kalınlığı çizilen hücre sayısına göre değil, toplam hücre sayısına göre seçiliyor (19.405 → 0). Pencerede 342 hücre olsa da kenar çizilmiyor. Görselde sorun yaratmadı.
- Kapsam dışı değişiklikler (yalnızca not): denetim sırasında tasks/faz2-harita.md değişmiş (git M). models/uzman-*.json, reports/uzman-paketi/, tools/uzman*.py ve tests/test_uzman.py yeni. Oturum başından beri iki yeni commit var (76209cb, 33d4413). Bunlar değerlendirilmedi.

## Kullanıcıya bakılacaklar
1. Uzman paketi yakın görünümünde (çok panel) gri tonun nüfusu mu, başka bir değişkeni mi gösterdiği ve ortak skalanın anlaşılır olup olmadığı. Örnek panelde alt sıradaki düşük skorlu hücreler neredeyse beyaz.
2. Taban harita (yol, kıyı, Boğaz) yok; uzmanın panelde konumu tanıyıp tanıyamayacağı.
3. Düzeltme sonrası kapsamlı haritalarda etiketlerin pencere içinde kaldığına bir PNG üzerinde göz atılması.
