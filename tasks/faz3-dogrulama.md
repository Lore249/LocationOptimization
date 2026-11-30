# Görev: faz3-dogrulama — vekil doğrulama (talep skoru vs zincir market konumları)

Sorumlu: model-ajani. Denetim: degerlendirici.
Önkoşul: faz3-poi-market-haric KABUL.
Kaynak: kullanıcı talebi (2026-11-29). Yöntem kararları yöneticinin (kullanıcının teknik yetki devriyle); kullanıcı talebindeki her şart korunur.

## Amaç
data/islenmis/h3_istanbul.parquet'teki zincir market konumlarını (pozitif) diğer hücrelerden (etiketsiz) ayırmada TALEP skorunun başarısını ölçmek. Bu bir "makullük testi"dir, kanıt değildir.

## Girdi (YALNIZCA OKU)
- data/islenmis/h3_istanbul.parquet (market_zincir_* sütunları)
- features/h3_ozellikler.parquet (aday, nufus_10dk, isik)
- features/poi_market_haric.parquet (poi_10dk_market_haric, poi_10dk_gida_haric)

## Tanımlar
- **Evren:** aday hücreler (nufus > 0; 19.405).
- **Pozitif:** hücrede zinciri BİLİNEN en az bir market var: Σ market_zincir_* (market_zincir_bilinmiyor HARİÇ) ≥ 1. Etiketsiz = diğer aday hücreler (negatif DEĞİL; raporda "etiketsiz" de).
  - Duyarlılık: toptan zincirleri (market_zincir_metro, market_zincir_bizim_toptan) hariç pozitif tanımı.
- **Talep skoru (doğrulama sürümü):** bileşenler nufus_10dk (0,35), isik (0,15), poi_10dk_market_haric (0,10); ağırlıklar toplamı 1'e normalize (0,35/0,60, 0,15/0,60, 0,10/0,60); aday evren içinde yüzdelik sıra (tools/siralama.py yuzdelik_sira). RAKİP ve HUFF ÇEKİMİ KULLANILMAZ (ikisi de market konumlarından türetilir).
- **Temel çizgiler:** (a) rastgele sıralama — 1.000 permütasyon, seed 20261129; metriklerin dağılımı (ortalama, p2,5, p97,5); (b) yalnızca nüfus — nufus_10dk.
- **Metrikler** (her skor için): AUC (pozitif vs etiketsiz); ilk-k isabeti — k ∈ {100, 500, 1.000}: ilk k hücrede pozitif oranı ve taban orana göre kaldıraç (lift); Spearman — skor ile hücredeki bilinen zincir market sayısı (aday evrende).
- **Coğrafi bloklu çapraz doğrulama:** bloklar = H3 res-6 üst hücreleri (h3.cell_to_parent). Bloklar seed 20261129 ile 5 katlamaya atanır (rastgele CV YOK: hücre değil BLOK atanır). Model eğitilmediği için (ağırlıklar sabit; denetimli ML yok) katlamalar mekânsal olarak bağımsız alt örneklerde metriğin değişkenliğini ölçer: her katlamada metrikler + 5 katlamanın ortalama, std, min, maks. Bunu raporda açıkça yaz. Ayrıca res-5 bloklarla duyarlılık (yalnızca AUC).
- **Ablasyon:** her özellik ailesi çıkarılarak (nüfus / ışık / POI; kalan ağırlıklar yeniden normalize) ve her aile TEK BAŞINA: AUC, ilk-1.000 isabeti, Spearman; tam talep skoruna göre fark. Ayrıca POI için poi_10dk_market_haric yerine poi_10dk_gida_haric ve (yalnızca bilgi, döngüsel) poi_10dk sürümü.

## Yapılacak
1. tools/dogrulama.py: saf fonksiyonlar (AUC — sklearn varsa roc_auc_score, yoksa Mann-Whitney ile; ilk-k isabeti ve lift; blok atama; permütasyon temel çizgisi) + tests/test_dogrulama.py (sentetik: mükemmel skor AUC 1, ters 0, rastgele ≈ 0,5; ilk-k doğru; blok atamada aynı bloktaki hücreler aynı katlamada; seed ile tekrarlanabilirlik). Önce test.
2. tools/dogrulama_calistir.py: tüm hesap; çıktı models/dogrulama.json (tüm metrikler, temel çizgiler, katlamalar, ablasyon, duyarlılıklar, seed, tanımlar, girdi dosyalarının md5'i).
3. Tekrarlanabilirlik: aynı komutu iki kez çalıştır; iki JSON'un (zaman damgası hariç) birebir aynı olduğunu göster (md5 veya karşılaştırma) — rapora komut + çıktı.
4. reports/model-dogrulama.md (rapor sözleşmesi): metrik tablosu (talep skoru, yalnızca nüfus, rastgele: değer ve %95 aralığı); temel çizgilere göre fark; katlama tablosu; ablasyon tablosu; duyarlılıklar; tüm sayılar dogrulama.json'dan (kodla üretilmiş tablolar).
   - Sınırlılıklar (zorunlu): döngüsellik (pozitif etiket ve POI aynı kaynak, Overture; market hariç tutulsa da POI yoğunluğu ticari yoğunluğu ölçer); zincir stratejisi (zincirler kendi stratejilerine göre — ör. indirim zincirleri yoğun mahalle ağı — konum seçer; zincirin orada olması o konumun yeni mağaza için iyi olduğu anlamına gelmez); "mevcut mağaza başarılı mağaza demek değildir" (kapanan mağazalar görünmez, operating_status boş); etiketsiz ≠ negatif; zincir "bilinmiyor" %37,7 (pozitiflerin bir kısmı etiketsiz kalır); zaman: tüm veriler aynı dönem anlık görüntüsü (Overture 2026-11, WorldPop 2025, VIIRS 2025) — gelecekten bilgi kullanılmadı, ama bu nedensellik de göstermez; mekânsal otokorelasyon.
   - "Başarılı" deme; sonuç "makullük testi".

## Sınırlar
- Siyasi özellik YOK; ciro YOK; denetimli ML YOK (ağırlık öğrenme/kalibrasyon yapılmaz). data/ ve features/ girdilerini değiştirme. Yeni paket kurma. Gerçek pytest.
