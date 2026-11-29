# Düzeltme 1: faz2-harita-arac2

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz2-harita-arac2.md (Karar: RED, tur 1/2). Diğer işlevler doğru bulundu; yalnızca aşağıdakiler.

## Zorunlu
1. `vurgulu_harita(..., kapsam=...)`: pencere dışındaki vurgu hücreleri ve etiketleri çizilmesin; dışarıda kalan vurgular sessizce kaybolmasın — dönüş değerinde (ör. `{"kenar": ..., "disarida_kalan": [etiketler]}` ya da ayrı bir liste) bildirilsin ve `warnings.warn` ile uyarılsın.
2. `hucre_haritasi(..., etiketler=..., kapsam=...)`: etiketler haritanın dışına taşmasın — yalnızca merkezi pencere içinde olan hücreler etiketlensin VE metinler `clip_on=True` ile çizim alanına kırpılsın.
3. Test (tests/test_harita.py): pencere dışında bir vurgu/etiketli hücre içeren sentetik çağrıda (a) PNG piksel boyutu pencere içi çağrıyla aynı/makul sınırda (bbox_inches kullanılıyorsa çıktı boyutunun taşmayla büyümediğini göster), (b) dışarıda kalan etiket dönüş değerinde raporlanıyor, (c) çizilen metin nesnelerinin hepsinin konumu pencere içinde (matplotlib figure/axes'ten okunarak). Geriye uyumluluk: dönüş değeri değişirse projedeki çağıranları (grep) güncelle ve raporla.
4. Okunabilirlik (uzman paketi için): `vurgulu_harita` ve `cok_panel_yakin` arka plan gri tonuna lejant/renk çubuğu ekle; etiket metni parametreyle verilsin (varsayılan "nüfus (10 dk yürüme)"). Panellerde ortak skala korunur.
5. reports/hesaplama-harita-arac.md: "yalnızca pencere içindeki hücrelere etiket yazılır" ifadesini düzeltilmiş davranışa göre güncelle; başa "Düzeltme 1"; yeni gerçek pytest çıktısı.

## Sınırlar
- Dış servis/karo yok; yeni paket yok; gerçek veriyle reports/'a harita ÜRETME (denemeler scratchpad'e). reports/uzman-paketi/, models/ altına dokunma.
