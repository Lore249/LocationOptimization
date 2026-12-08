# Veri raporu: Faz 5 Adım 5.2c, Sakarya POI (Overture 2026-11-18.0)

Ajan: veri-ajani. Tarih: 2026-12-08. Görev: `tasks/faz5-sakarya-poi.md`.

## Durum
Tamamlandı, denetime hazır. Araç hatasız çalıştı (çıkış kodu 0). Sürüme erişim sorunu olmadı; başka sürüme geçilmedi. Kapı kararı değildir.

## Girdi dosyaları
- `config/sehirler.json` (`sakarya.bbox` dolu: 29.99231228 40.29240697 31.01080392 41.18428960; kaynak: HDX COD-AB TUR054, 16 ilçe birleşimi, Adım 5.2b). bbox elle verilmedi.
- `data/islenmis/alan_sakarya.gpkg` (yalnızca poligon içi ölçümü için okundu; EPSG:4326, 1 poligon).
- Uzak kaynak: Overture Maps Places, sürüm 2026-11-18.0.

## Çıktı dosyaları
| Dosya | Satır | Sütun | Boyut (bayt) | SHA-256 |
|---|---|---|---|---|
| `data/ham/overture/places_sakarya_bbox_2026-11-18.parquet` | 35067 | 15 | 6289509 | 9145755204b1e5623c260c2687e149af9105168b8c758668e095893ad7365142 |
| `data/ham/overture/marketler_sakarya_bbox_2026-11-18.parquet` | 1159 | 22 | 220384 | 6340a0f474d6157c995139c6fbdd4230d9ddeb62ed332276b95a30d6daaac6ff |

- `data/KUNYE.md` sonuna "Faz 5 Sakarya POI satırı" bölümü eklendi (mevcut bölümler değişmedi). Satır `_bbox` açıklamasını içerir.
- Bu rapor.

## Ne yapıldı
1. `sakarya.bbox` doluluğu doğrulandı.
2. Komut: `.venv/Scripts/python.exe tools/poi_cek.py --sehir sakarya --surum 2026-11-18.0`. Görev dosyasındaki `--overture-surum` adı `--help` ile doğrulandı ve araçta `--surum` olarak bulundu; `--surum` kullanıldı.
3. İstanbul ham dosyalarının SHA-256 değeri önce ve sonra alındı.
4. Çıktılar için kontroller (aşağıda) ayrı bir geçici betikle (proje dışı geçici klasör) salt okunur yapıldı; kırpma yapılmadı, dosyalar değiştirilmedi.

## Doğrulama
**Siyasi süzgeç (aracın çıktısı):** places 35123 -> 35067, çıkarılan 56 kayıt. Aracın özeti kategori ve ad süzgeçlerini ayrı saymıyor; 56 toplamdır. Süzgeç kuralları İstanbul ile aynı araçtandır (kategori kümesi ve "partisi" + teşkilat adı kuralı).

**Satır sayıları:** places 35067; market alt kümesi 1159 (market kategorili kayıt 1162; mağaza dışı adlardan çıkarılan 3; kapalı diye çıkarılan 0). Nokta türü: mağaza 1155, toptan 4.

**Sütunlar:** `categories` sütunu iki dosyada da yok. Places `taxonomy` ve `basic_category` boş oranı 0.0279 (aynı oran, ikisi aynı kayıtlarda boş). Market dosyasında `basic_category` boş oranı 0.0; `tax_primary` değerleri: grocery_store 857, convenience_store 233, superstore 48, discount_store 21.

**Market zincir dağılımı (1159):** bilinmiyor 547 (oran 0.4720), A101 280, ŞOK 195, Migros 55, Ekomini 49, CarrefourSA 18, Hakmar 6, File 3, BİM 3, Macrocenter 2, Metro 1. Zincir kaynağı: brand 579, isim_kurali 33, bilinmiyor 547.

**Market format dağılımı:** mahalle market 1090, süpermarket 48, indirim 21; "bilinmiyor" 0 (oran 0.0). Zincir bilinmeyen 547 kaydın formatı: mahalle market 481, süpermarket 45, indirim 21 (araç bunu `tax_primary` kategorisinden türetiyor; zincir adından değil).

**Koordinat ve bbox:** İki dosyada da null geometri 0; tüm noktalar bbox içinde (places: 35067 içi, 0 dışı; market: 1159 içi, 0 dışı). Places boylam 29.99231-31.01073, enlem 40.29431-41.18409.

**Poligon içi oran (`alan_sakarya.gpkg`, kırpma yapılmadı):**
| Dosya | Poligon içi / toplam | Oran |
|---|---|---|
| places | 29078 / 35067 | 0.8292 |
| market | 931 / 1159 | 0.8033 |

Poligon dışında kalan: places 5989, market 228 (bbox dikdörtgeninin il dışı kısmı; kırpma Faz 6.3'te).

**İstanbul ham dosyaları değişmedi** (SHA-256 önce = sonra; `diff` çıktısı boş):
- `places_istanbul_bbox_2026-11-18.parquet`: e0217f7f4cdc44d49cb9a92b1e54486b38b2ae71b5ba50506fd4303cedf46eb4
- `marketler_istanbul_bbox_2026-11-18.parquet`: b2c8c11323ca1f1d3e2acc57d6aa1f9b5025a1c9e4abb27b533e28f211515918

**Boş/hatalı kontrolü:** İki dosya da boş değil (6.3 MB ve 0.22 MB), koordinat değer aralıkları Sakarya bbox'ıyla uyumlu.

## Bilinmeyenler ve riskler
- Zincir adı bilinmeyen market oranı 0.4720 (547/1159). Etiket tahmin edilmedi; "bilinmiyor" bırakıldı.
- Format sütununda "bilinmiyor" yok, çünkü araç formatı Overture kategorisinden (grocery/convenience -> mahalle market, superstore -> süpermarket, discount -> indirim) türetiyor. Zinciri bilinmeyen 481 kaydın "mahalle market" etiketi kategoriye dayanır; gerçek mağaza formatı doğrulanmadı.
- BİM yalnızca 3 kayıt, A101 280 ve ŞOK 195. Bu, Overture'ün Sakarya kapsamıyla mı, ad eşleme kurallarıyla mı ilgili, bu adımda araştırılmadı. İstanbul ile zincir kapsamı karşılaştırması yapılmadı. Bilmiyorum.
- Overture'ün Sakarya'daki POI tamlığı ve güncelliği ölçülmedi; kayıt sayıları gerçek işletme sayısı değildir.
- Siyasi süzgeç kategori ve ad kısımlarını ayrı raporlamıyor; yalnızca toplam 56. Kural kümesi dışındaki siyasi içerikli kayıtlar süzgeçten kaçmış olabilir; ayrıca denetlenmedi.
- Poligon dışı kayıtlar (places 5989, market 228) ham dosyada duruyor; sonraki adımlarda kırpma yapılmadan kullanılırsa il dışı POI sayıma karışır (kırpma Faz 6.3).
- Görev dosyasındaki `--overture-surum` argüman adı araçta yok (`--surum`); görev dosyası güncellenmeli.
- Lisans: İstanbul satırıyla aynı not; kayıt bazında kaynak lisansı `sources` alanında. Proje şimdilik ticari değil.
- Git: commit yapılmadı; `data/ham/` git dışıdır.
