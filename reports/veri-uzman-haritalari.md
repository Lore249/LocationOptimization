# Veri raporu: uzman paketi haritaları (faz2-harita madde 4-5)

## Durum
Tamamlandı. 3 format x 2 PNG = 6 PNG. Her formatta çizilen vurgu sayısı 25; `disarida_kalan` boş; vurgulu_harita uyarısı yok; cok_panel_yakin dönüşü panel = 25.

## Girdi dosyaları
- models/uzman-secim.json (format -> [{harf, h3, lat, lng}]; skor/sıra/katman okunmadı, haritaya konmadı)
- features/h3_ozellikler.parquet (aday == True, 19405 hücre; arka plan değeri nufus_10dk)
- tools/harita.py (vurgulu_harita, cok_panel_yakin; değiştirilmedi)

## Çıktı dosyaları
reports/uzman-paketi/<format>/uzman-haritasi.png ve reports/uzman-paketi/<format>/uzman-yakin-gorunum.png (format: indirim, supermarket, mahalle_market). Klasördeki paket .md/.csv dosyalarına dokunulmadı; zip yapılmadı; skor dosyalarına dokunulmadı.

## Ne yapıldı
- Madde 4: vurgulu_harita, arka plan nufus_10dk (gri), arka_etiket "nüfus (10 dk yürüme)", 25 harf etiketi.
- Madde 5: cok_panel_yakin, 25 panel, sutun 5, yaricap_m 2000, panel başlığı yalnızca harf, aynı arka plan ve renk çubuğu etiketi.

Metinler aynen:
| PNG | başlık | renk çubuğu etiketi |
|---|---|---|
| indirim/uzman-haritasi.png | "İndirim — konumlar" | "nüfus (10 dk yürüme)" |
| supermarket/uzman-haritasi.png | "Süpermarket — konumlar" | "nüfus (10 dk yürüme)" |
| mahalle_market/uzman-haritasi.png | "Mahalle market — konumlar" | "nüfus (10 dk yürüme)" |
| her uzman-yakin-gorunum.png | yok (genel başlık yok); panel başlıkları A ... Y | "nüfus (10 dk yürüme)" |

## Doğrulama (python; PIL; imza hepsinde doğru)
| PNG | piksel | bayt | benzersiz renk |
|---|---|---|---|
| indirim/uzman-haritasi.png | 961 x 676 | 170756 | 342 |
| indirim/uzman-yakin-gorunum.png | 2218 x 2093 | 762599 | 1113 |
| supermarket/uzman-haritasi.png | 961 x 676 | 172488 | 343 |
| supermarket/uzman-yakin-gorunum.png | 2218 x 2093 | 758880 | 1107 |
| mahalle_market/uzman-haritasi.png | 961 x 676 | 173125 | 355 |
| mahalle_market/uzman-yakin-gorunum.png | 2218 x 2093 | 732980 | 1136 |

Görsel kontrol (6 PNG, Read ile):
- Yakın görünüm PNG'lerinde A-Y 25 harfin hepsi okunur (panel başlığı ve hücre içi etiket), üç formatta da.
- Başlık/lejant/panel metinlerinde yalnızca format adı, "konumlar", harfler ve "nüfus (10 dk yürüme)" ile sayısal renk çubuğu değerleri var; skor, sıra, katman, yüksek/orta/düşük ifadesi yok.
- Şehir ölçeğindeki uzman-haritasi PNG'lerinde bazı harfler kısmen örtüşüyor (gözle): indirim: C/H, E/I/S/K, W/Y, A/U, D/X çevresi; supermarket: M/O/U/A, C/F/J/E/H/K/Q, R/P, D; mahalle_market: C/R/E/F/K/Q/N/V/X ve J/M çevresi. Kesin okuma için yakın görünüm PNG'si kullanılmalı.

## Bilinmeyenler ve riskler
- Şehir ölçeğinde harf örtüşmesi (yukarıda); araç etiket çakışmasını raporlamıyor, liste gözle hazırlandı.
- Arka plan renk ölçeği nufus_10dk min-maks (üç formatta aynı veri, yaklaşık 0-81000).
- Yakın görünümler panel başına 2 km yarıçap; panel dışındaki diğer konumlar gösterilmez.
