# Görev: faz2-harita-arac2 — harita aracı geliştirmesi

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Kaynak: reports/degerlendirme-faz2-ozellikler.md notları (40 bin hücrede siyah kenarlar renkleri koyulaştırıyor; dar alanda eksen etiketleri üst üste biniyor) ve uzman paketinin yakın görünüm ihtiyacı (tasks/faz2-uzman-paketi.md).

## Yapılacak (tools/harita.py; mevcut imza geriye uyumlu kalsın; önce test)
1. `hucre_haritasi(..., kenar_kalinligi=None, kapsam=None, eksen_gizle=False)`:
   - kenar_kalinligi: None ise hücre sayısı > 2.000 iken 0, değilse mevcut davranış.
   - kapsam: (bati, guney, dogu, kuzey) verilirse çizim bu pencereyle sınırlanır.
   - eksen_gizle: True ise eksen etiketleri gizlenir.
2. `vurgulu_harita(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, baslik, kapsam=None)`: arka plan hücreleri gri tonlu (ör. nüfus), vurgulanan hücreler belirgin renk ve harf/sayı etiketiyle.
3. `cok_panel_yakin(arka_h3, arka_deger, vurgu_h3, vurgu_etiket, cikti_png, yaricap_m=2000, sutun=5)`: her vurgu hücresi için merkezi çevresinde yaricap_m pencereli ayrı panel; panel başlığı yalnızca etiket (harf).
4. Testler (tests/test_harita.py): yeni parametreler; kapsam penceresi; çok panel dosyası oluşur ve boş değil; büyük hücre sayısında kenar 0 (fonksiyonun döndürdüğü veya içsel parametre üzerinden test edilebilir bir yolla).
5. Dış servis / harita karosu indirme YOK; yeni paket kurma.

## Çıktı
- tools/harita.py, tests/test_harita.py; reports/hesaplama-harita-arac.md (rapor sözleşmesi). Gerçek veriyle harita ÜRETME (veri-ajani yapacak).
