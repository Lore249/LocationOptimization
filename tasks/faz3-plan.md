# Faz 3 (Vekil doğrulama) — plan ve Kapı 3 eşlemesi

Durum: Kapı 2 kullanıcı tarafından 2026-11-29'da onaylandı (commit 7cb0458). Faz 3 başladı.
Kaynak: kullanıcının 2026-11-29 tarihli doğrudan talebi ("vekil doğrulama: … zincir market konumlarını (pozitif) diğer hücrelerden (etiketsiz) ayırmada talep skorunun başarısını ölçmek; rakip ve market yoğunluğu özelliklerini ÇIKAR; coğrafi bloklu CV; rastgele ve yalnızca-nüfus karşılaştırması; ablasyon").

## Sıra
| Adım | Görev | Ajan | Önkoşul |
|---|---|---|---|
| 1 | faz3-poi-market-haric.md — market noktaları hariç POI yoğunluğu (döngüselliği kırmak için) | hesaplama-ajani | — |
| 2 | faz3-dogrulama.md — vekil doğrulama, temel çizgiler, ablasyon | model-ajani | 1 KABUL |
| 3 | Kapı 3 denetimi (tasks/kapi-kontrol-listesi.md "Kapı 3") | degerlendirici | 2 KABUL |

## Kapı 3 maddeleri → kanıt
| Kapı 3 maddesi | Karşılayan |
|---|---|
| Mekânsal bloklu CV (rastgele değil) | faz3-dogrulama (H3 üst hücre blokları) |
| Rakip ve market yoğunluğu doğrulamadan çıkarılmış | faz3-poi-market-haric + faz3-dogrulama (rakip ve Huff çekimi kullanılmaz; POI market hariç) |
| Seed sabit; aynı komut aynı metrikler | faz3-dogrulama (iki çalıştırma, JSON özet karşılaştırması) |
| Rastgele ve yalnızca-nüfus temel çizgileri | faz3-dogrulama |
| Ablasyon tablosu | faz3-dogrulama |
| models/dogrulama.json ↔ rapor sayıları | faz3-dogrulama + degerlendirici |
| Sınırlılıklar (döngüsellik; mevcut mağaza ≠ başarılı mağaza) | reports/model-dogrulama.md |
| Kullanıcının gözle bakacakları | kullanıcı |

## Kullanıcı kararı (2026-11-30)
Vekil doğrulama sonucu (reports/model-dogrulama.md, reports/degerlendirme-faz3-dogrulama.md: talep skoru yalnızca nüfusu geçmiyor — AUC farkı −0,0013; ışık çıkarılınca AUC +0,0038; arz tarafı doğrulanamadı) üzerine kullanıcı seçenek (a)'yı seçti: Faz 2 ağırlıkları AYNEN KALIR; Faz 4 raporunda (1) sıralama gücünün ağırlıklı olarak nüfustan geldiği, (2) ışık ve POI'nin bu testte ek katkı göstermediği, (3) arz tarafının (rakip, Huff; skorun %40'ı) vekil doğrulamayla sınanamadığı açıkça yazılır.
