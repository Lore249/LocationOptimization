# Faz 2 (Skorlama) — plan ve Kapı 2 eşlemesi

Durum: Kapı 1 kullanıcı tarafından 2026-11-29'da onaylandı (commit a6b484a). Faz 2 görevleri, tasks/faz2-kararlar.md kullanıcı tarafından onaylanana kadar BAŞLATILMAZ.

## Sıra
| Adım | Görev dosyası | Ajan | Önkoşul |
|---|---|---|---|
| 0 | faz2-kararlar.md | kullanıcı | — |
| 1 | faz2-hesap-araclari.md | hesaplama-ajani | 0 |
| 2 | faz2-ozellikler.md | hesaplama-ajani | 1 KABUL |
| 3 | faz2-skor.md | model-ajani | 2 KABUL |
| 4a | faz2-harita.md | veri-ajani | 3 KABUL |
| 4b | faz2-uzman-paketi.md | model-ajani + veri-ajani | 3 KABUL |
| 5 | Kapı 2 denetimi (degerlendirici; tasks/kapi-kontrol-listesi.md "Kapı 2") | degerlendirici | 4a, 4b KABUL |

Her adımdan sonra degerlendirici (CLAUDE.md kural 2; RED → en fazla 2 düzeltme turu, sonra kullanıcıya sor).

## Kapı 2 maddeleri → kanıt nerede
| Kapı 2 maddesi | Karşılayan görev / dosya |
|---|---|
| python -m pytest -q geçiyor | tüm adımlar |
| Huff olasılıklarının satır toplamları 1 | faz2-hesap-araclari (test) + faz2-ozellikler (gerçek veri doğrulaması) |
| Ağırlıklar models/agirliklar.json içinde ve gerekçeli | faz2-skor |
| Sıralama aralığı; ayırt edilemeyen birimler işaretli | faz2-skor (K10, K11); birim H3 hücresi (K1) |
| "alfa kalibre edilmedi" uyarısı | faz2-ozellikler + faz2-skor raporları |
| En az bir sayı bağımsız yeniden hesaplanmış | her degerlendirici denetimi + Kapı 2 denetimi |
| Uzman paketi puansız; anahtar ayrı dosyada | faz2-uzman-paketi |
| Kullanıcının gözle bakacakları (uzman uyumu, ilk 20 harita mantığı, yerel bilgi) | faz2-harita, faz2-uzman-paketi; kullanıcı |

## Bilinen açık konular (Faz 1'den devralınan)
- Zincir "bilinmiyor" %37,7; BİM 75 kaydın 74'ü isim kuralından.
- 55 toptan nokta (K4).
- Hücrelerin %50,9'u boş (K2).
- Kapalı mağazalar ayırt edilemiyor; WorldPop BM toplamına göre düzeltilmemiş; VIIRS lisansı doğrulanmadı.
- Faz 3 döngüsellik riski: rakip/zincir konumları ve POI aynı kaynak (Overture).
- Adında "partisi" geçen 33 kayıt POI sayımında (kullanıcı kararı b).
