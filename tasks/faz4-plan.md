# Faz 4 (Rapor ve teslim) — plan ve Kapı 4 eşlemesi

Durum: Kapı 3 kullanıcı tarafından 2026-11-30'da onaylandı (commit c8d70a3). Faz 4 başladı.
CLAUDE.md: rapor taslağını yönetici yazar; sayılar yalnızca reports/ ve features/ içindeki dosyalardan alınır; ciro ve siyasi veri yok; her sıralama iddiasının yanında sıralama aralığı ve sınırlılık.

## Sıra
| Adım | Görev | Sorumlu | Önkoşul |
|---|---|---|---|
| 1 | faz4-rapor-sayi-araci.md — tools/rapor_sayi_kontrol.py | hesaplama-ajani | — |
| 2 | tasks/rapor-sablonu.md — rapor şablonu (kullanıcı talebi) | yönetici | — |
| 3 | reports/rapor-taslak.md — şablona göre taslak | yönetici | 2 |
| 4 | `python tools/rapor_sayi_kontrol.py` — taslak sayı kontrolü; eşleşmeyenler düzeltilir | yönetici | 1 KABUL, 3 |
| 5 | faz4-kucuk-duzeltmeler.md — Kapı 3 bulgularından kalan küçük kod/metin düzeltmeleri | model-ajani | — |
| 6 | Taslak denetimi ve Kapı 4 denetimi | degerlendirici | 4, 5 |

## Kapı 4 maddeleri → kanıt
| Kapı 4 maddesi | Karşılayan |
|---|---|
| tools/rapor_sayi_kontrol.py eşleşmeyen sayı göstermiyor | adım 1 + 4 |
| Her sıralama iddiasında sıralama aralığı | rapor-taslak (bölüm 3 tabloları p5–p95) |
| Ciro tahmini yok; siyasi veri yok | rapor-taslak + degerlendirici taraması |
| Sınırlılıklar bölümü; kaynaklar ve veri künyesi ekte | rapor-taslak bölüm 6–7 |
| Müşteri verisi (varsa) raporlara sızmıyor | data/firma/ boş — degerlendirici kontrolü |
| Kullanıcının gözle bakacakları | kullanıcı |

## Bilinen kısıtlar
- İlçe/mahalle sınır verisi yok (kullanıcı kararı B): bölüm 3 H3 konum düzeyinde verilir; ilçe/mahalle adı uydurulmaz.
- Uzman değerlendirmesi proje sonunda (kullanıcı kararı); bölüm 5'te "paket hazır, sonuç bekleniyor".
- Faz 3 kullanıcı kararı: nüfus baskınlığı, ışık/POI'nin ek katkı göstermemesi, arz tarafının (%40) sınanamaması raporda açıkça yazılır.
