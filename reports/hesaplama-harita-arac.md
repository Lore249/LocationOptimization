# hesaplama-harita-arac

## Düzeltme 1
Değerlendirici RED verdi (tur 1/2): `kapsam` (pencere) kullanıldığında pencere dışındaki etiketler haritanın dışına çiziliyordu (vurgulu_harita PNG 4104 x 1204'e büyüyor; hucre_haritasi'nda 62 kenar etiketi başlık/renk çubuğunun üstüne taşıyordu). Yapılanlar:
- `vurgulu_harita(..., kapsam=...)`: pencere dışındaki vurgu hücreleri ve etiketleri çizilmez; `warnings.warn` ile uyarılır ve dönüş değerinde bildirilir (`{"disarida_kalan": [...], "cizilen": [...]}`).
- `hucre_haritasi(..., etiketler=..., kapsam=...)`: yalnızca merkezi pencerenin kesin içinde olan hücreler etiketlenir; tüm metinler `clip_on=True`; dışarıda kalanlar dönüş değerinde (`disarida_kalan`). Önceki "yalnızca pencere içindeki hücrelere etiket yazılır" ifadesi, pay (+0,003 derece) ile pencerenin hemen dışındaki hücreleri de çizdiği için yanlıştı; çizim hızı için o pay hâlâ hücre POLİGONLARI için kullanılır, etiketler için kullanılmaz.
- `vurgulu_harita` ve `cok_panel_yakin`: gri arka plana renk çubuğu; etiket parametresi `arka_etiket` (varsayılan "nüfus (10 dk yürüme)"). Panellerde ortak skala ve tek ortak renk çubuğu.
- Yeni testler (5): pencere dışı vurgu uyarısı ve dönüş değeri; çizilen metinlerin hepsinin konumu pencere içinde ve clip_on; PNG boyutunun taşmayla büyümemesi (pencere içi çağrıyla aynı boyut, < 2000 px; eski hata 4104 px); hucre_haritasi etiket dışı raporlama; renk çubuğu etiketi ve çok panel ortak renk çubuğu. Dönüş değeri değiştiği için tests güncellendi.
- Denemeler yalnızca sentetik hücrelerle yapıldı; reports/ altına harita üretilmedi.

## Durum
Tamamlandı (denetim bekliyor). tools/harita.py geriye uyumlu geliştirildi; gerçek veriyle harita ÜRETİLMEDİ (veri-ajani yapacak). Skor/sıralama üretilmedi; ciro yok.

## Girdi
tasks/faz2-harita-arac2.md. Kaynak notlar: 40 bin hücrede siyah kenarlar renkleri koyulaştırıyor; dar alanda eksen etiketleri üst üste biniyor; uzman paketinin yakın görünüm ihtiyacı. Veri dosyası okunmadı (yalnızca sentetik H3 hücreleri).

## Çıktı
- tools/harita.py (değişti), tests/test_harita.py (genişledi).
- Bu rapor.

## Ne yapıldı
Önce testler, sonra kod.
- `hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None, kategorik=False, kenar_kalinligi=None, kapsam=None, eksen_gizle=False)`: eski imza geriye uyumlu (yeni parametreler isteğe bağlı sona eklendi).
  - `kenar_kalinligi=None` ise hücre sayısı > 2.000 iken 0 (kenar çizilmez), değilse eski davranış (0,2). Seçim saf fonksiyon `kenar_secimi(n, kenar_kalinligi)` ile yapılır (testli); açık değer aynen korunur. Fonksiyon kullanılan kalınlığı ve pencere dışı kalan etiketleri sözlük olarak döndürür (bkz. Düzeltme 1).
  - `kapsam=(batı, güney, doğu, kuzey)`: eksen sınırları bu pencereye ayarlanır ve yalnızca pencere (+0,003 derece pay) içindeki hücreler çizilir (hız).
  - `eksen_gizle=True`: eksen işaretleri ve etiketleri gizlenir.
- `vurgulu_harita(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, baslik, kapsam=None)`: arka plan gri tonlu (Greys; NaN açık gri), vurgulanan hücreler turuncu (#e8590c), siyah kenarlı ve beyaz/siyah kutulu harf-sayı etiketiyle. Eksenler gizli.
- `cok_panel_yakin(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, yaricap_m=2000, sutun=5)`: her vurgu hücresi için merkezi çevresinde yaricap_m (varsayılan 2.000 m; pencere `pencere_m`: dlat = r / 111.320, dlng = r / (111.320 x cos enlem)) pencereli ayrı panel; panel başlığı yalnızca etiket; tüm panellerde ortak gri skala (paneller birbiriyle karşılaştırılabilir). Panelde yalnızca o panelin hücresi vurgulanır; pencereye giren diğer vurgu hücreleri gri arka planda kalır. Eksenler gizli. Boş vurgu listesi ValueError.
- Dış servis / harita karosu yok; yeni paket kurulmadı (matplotlib 3.11.2, mevcut).

## Doğrulama
- Gerçek pytest çıktısı (Düzeltme 1 sonrası): `python -m pytest -q` -> `98 passed in 7.15s`; `python -m pytest -q tests/test_harita.py` -> `15 passed in 3.27s`. (İlk teslimdeki 92 / 10 passed eski değerlerdir.)
- Testler (sentetik H3 hücreleri, ağ yok): dosya oluşur ve boş değil (PNG imzası); etiketli ve kategorik çağrı; NaN değer; uzunluk uyumsuzluğu ValueError; kenar seçimi (2.001 ve 40.000 hücre -> 0; 2.000 ve 10 hücre -> 0,2; açık değer korunur); hucre_haritasi kullanılan kalınlığı döndürür; `kapsam` pencerenin eksen sınırlarını ayarlar; vurgulu_harita (kapsamlı/kapsamsız, uyumsuz etiket sayısı hatası); cok_panel_yakin (7 panel, 3 sütun; hatalı girdi hataları); pencere_m metre-derece dönüşümü.
- Süre (yalnızca zamanlama, sentetik ~37.300 hücre, çıktı scratchpad'de, teslim edilmedi): tam harita 4,1 s, vurgulu 4,1 s, 15 panel 3,7 s.
- Birim: kapsam derece (batı, güney, doğu, kuzey); yaricap_m metre.

## Bilinmeyenler
- Gerçek veriyle görsel okunabilirlik (renk skalası, etiket çakışması, panel boyutu) denenmedi; veri-ajani üretince kontrol edilmeli.
- Harita kuş bakışı, taban harita (yol/Boğaz) yok; yalnızca hücreler çizilir. Dış servis/karo kullanılmadığı için konum bağlamı sınırlıdır.
- Dönüş değerleri (Düzeltme 1): `hucre_haritasi` önceden None, ilk teslimde kenar kalınlığı (float) döndürüyordu; artık sözlük döndürür: {"kenar": ..., "disarida_kalan": [...]}. `vurgulu_harita` {"disarida_kalan": [...], "cizilen": [...]}, `cok_panel_yakin` {"panel": n} döndürür. Projede bu üç işlevi çağıran yalnızca tests/test_harita.py var (grep, .py dosyaları); test güncellendi, başka çağıran yok.
- Kategorik modda `kapsam` kullanılırsa gösterge tüm kategorileri listeler (pencerede olmayanlar dahil).
- Etiketli çağrıda `kapsam` verilirse merkezi pencerenin KESİN içinde olan hücreler etiketlenir, metinler clip_on=True ile çizim alanına kırpılır; pencere dışında kalanların etiketleri çizilmez ve dönüş değerindeki `disarida_kalan` listesinde bildirilir (sessizce kaybolmaz; hucre_haritasi uyarı vermez, vurgulu_harita warnings.warn de verir).
- 2.000 hücre eşiği ve panel yarıçapı (2 km) görev dosyasındaki varsayılanlardır; kalibre edilmedi.
