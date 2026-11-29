# Rapor: model-araclar (Faz 1 — nüfus ve POI araçları)

## Okuma rehberi (güncel / geçmiş)
- EN GÜNCEL (tüm güncel sayılar): "Değişiklik 4" bölümü (hemen aşağıda) ve ondan sonra gelen "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümü. Çakışmada Değişiklik 4 ve Girdi/Çıktı/pytest/Bilinmeyenler bölümlerinin güncellenmiş satırları geçerlidir: places 432.226, market 9.615. Değişiklik 4 notu (seçenek b, 2026-11-28): tutulan "partisi" kayıtlarındaki listede olmayan örgütsel kelimeler yalnızca Bilinmeyenler bölümünde sayılarla belgelidir; süzgeç değişmedi.
- KURALLAR kümülatiftir ve şu anki güncel kural kümesi: Değişiklik 1 (brand önceliği, isim kuralı, süpermarket) + Değişiklik 2 (mağaza dışı süzgeç, nokta_turu) + Revizyon A ("group"/"depo" çıkarıldı) + Düzeltme 1 ("genel merkezi", "holding", "e ticaret" eklendi) + Değişiklik 3 (siyasi kategori süzgeci) + Değişiklik 4 (ad tabanlı siyasi teşkilat süzgeci).
- GEÇMİŞ (yalnızca iz amaçlı; SAYILARINI KULLANMAYIN): "Değişiklik 2" bölümü ve altındaki "Revizyon A" alt bölümü (market 9.623 / 9.602, eski kural listeleri), "Geçmiş: Değişiklik 1", "Geçmiş: Düzeltme 1", "POI" bölümünün GEÇMİŞ etiketli parçaları, Bilinmeyenler içindeki GEÇMİŞ alt bölümü. "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümündeki places 432.251 sayısı Değişiklik 4 ile 432.226 olmuştur.

## Değişiklik 4 (EN GÜNCEL; kullanıcı kararı 2026-11-28, tasks/faz1-araclar-degisiklik4.md): ad tabanlı siyasi teşkilat süzgeci
Durum bildirimi; kabul kararı değerlendirici ve kullanıcıdadır. BU RAPORA HİÇBİR "partisi" KAYDININ ADI YAZILMAMIŞTIR (ne çıkarılan ne tutulan); yalnızca sayılar ve kategori dağılımları verilir. Çıkarılan kayıtlar hiçbir dosyaya yazılmadı. Betik çıktıları ad içermez.

### Kural (tools/poi_cek.py)
Normalize ad (küçük harf, Türkçe karakter -> ASCII, noktalama -> boşluk) TAM KELİME olarak "partisi" içeriyor VE `SIYASI_AD_IFADELERI` sabit kümesindeki ifadelerden birini (tam kelime/ifade) içeriyorsa kayıt places dosyasından çıkarılır. "partisi" içerip teşkilat ifadesi içermeyen kayıtlar TUTULUR. Süzgeç, Değişiklik 3'teki kategori süzgeciyle BİRLİKTE çalışır (`siyasi_maske` = kategori VEYA ad); `places_suz` dosyayı yerinde yeniden yazar.
`SIYASI_AD_IFADELERI` (normalize biçim, tam liste): il baskanligi, ilce baskanligi, belde baskanligi, genel merkezi, genel merkez, teskilati, genclik kollari, kadin kollari, secim irtibat burosu, irtibat burosu.
Testler (kurgusal ad): "Örnek Partisi İlçe Başkanlığı", "Örnek Partisi Gençlik Kolları", "ÖRNEK PARTİSİ GENEL MERKEZİ", "Örnek Partisi Seçim İrtibat Bürosu" -> çıkarılır; "Doğum Günü Partisi Organizasyon" (teşkilat ifadesi yok) ve "Partisiz Kafe" (tam kelime) -> tutulur; "Genel Merkez Ofisi" (partisi yok) -> tutulur; `places_suz` sentetik dosyada yerinde yazar ve ayrı dosya üretmez.

### Sonuçlar (kodla üretildi; süzgeç öncesi ve sonrası)
| Ölçü | Sayı |
|---|---|
| aday (adında "partisi" tam kelime) | 58 |
| çıkarılan (partisi + teşkilat ifadesi) | 25 |
| tutulan (partisi, teşkilat ifadesi yok) | 33 |
| kategori süzgeciyle (Değişiklik 3) zaten çıkarılmış olan aday | 0 |
| market kategorili 9.646 kayıttan ad-siyasi eşleşen | 0 |

Çıkarılan 25'in taxonomy.primary dağılımı: social_or_community_service 7, printing_service 5, real_estate_service 4, non_governmental_association 2, party_and_event_planning 2, event_venue 1, real_estate_agent 1.
Tutulan 33'ün taxonomy.primary dağılımı: social_or_community_service 9, printing_service 5, real_estate_service 3, charity_organization 3, party_and_event_planning 2, non_governmental_association 2, professional_service 2, auditorium 1, public_plaza 1, public_utility 1, party_supply_store 1, flowers_and_gifts_store 1.
Eşleşen teşkilat ifadesi başına çıkarılan sayısı (bir kayıt birden fazla ifade eşleştirebilir): ilce baskanligi 15, teskilati 5, genclik kollari 2, il baskanligi 2, irtibat burosu 1, secim irtibat burosu 1.
Gözlem (yalnızca ölçülen): çıkarılanlar arasında party_and_event_planning (2) ve event_venue (1) kategorili kayıtlar var; bunların gerçekten siyasi teşkilat olup olmadığı adlar rapora yazılmadığı için burada doğrulanamaz, değerlendirici ve kullanıcı kendi erişimiyle bakabilir. Kural olduğu gibi uygulandı.

### Eski -> yeni
| Ölçü | Eski (Değişiklik 3 sonrası) | Yeni |
|---|---|---|
| places satırı | 432.251 | 432.226 (25 çıkarıldı) |
| places dosya baytı | 74.351.785 | 74.306.437 |
| market satırı | 9.615 | 9.615 (değişmedi) |
| market parquet bayt | 1.660.184 | 1.660.183 (sayımlar ve içerik aynı; 1 baytlık fark: pandas index sütunu `__index_level_0__` places satır numaralarını tutuyor ve places'ten 25 satır çıkarılınca bu değerler kaydı, değerlendirici doğruladı) |
| zincir bilinmiyor / format / nokta_turu | 3.620 / 9.223-264-128 / 9.560-55 | aynı (s4.py çıktısı aşağıda) |
Ham başlangıç: places 432.711 -> 432.251 (Değişiklik 3, 460 kategori) -> 432.226 (Değişiklik 4, 25 ad).
Lisans (places, kayıt bazlı, kodla; güncel): Overture 432.226, meta 393.627, Foursquare 18.390, AllThePlaces 13.055, Microsoft 6.421, Uberall 821, PinMeTo 50, OpenTravel 39, DAC 11, Overture-signals 1. Market lisansları değişmedi (Overture 9.615, AllThePlaces 4.752, meta 4.434, Foursquare 260, Microsoft 169).

### Komut ve çıktı
Üretim: `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` (ham dosya var, indirme yok); ilk satırlar:
```
Ham dosya var, tekrar indirilmiyor: data\ham\overture\places_istanbul_bbox_2026-11-18.parquet
Siyasi kategori süzgeci: places 432251 -> 432226 (çıkarılan 25)
```
Betik s5.py (ad ASLA yazdırmaz):
```python
import sys
sys.path.insert(0, "tools")
import pandas as pd
from collections import Counter
from poi_cek import (normalize_isim, partisi_iceriyor, eslesen_teskilat_ifadeleri, siyasi_ad_mi, siyasi_mi,
                     taxonomy_primary, _ad, MARKET_KATEGORILERI, SIYASI_AD_IFADELERI)
h = pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["id", "names", "basic_category", "taxonomy"])
ad = h.names.map(_ad)
tp = h.taxonomy.map(taxonomy_primary)
aday = ad.map(partisi_iceriyor)
cik = ad.map(siyasi_ad_mi)
print("places satir:", len(h))
print("SIYASI_AD_IFADELERI:", sorted(SIYASI_AD_IFADELERI))
print("aday ('partisi' tam kelime):", int(aday.sum()), "| cikarilacak (partisi + teskilat ifadesi):", int(cik.sum()), "| tutulacak:", int((aday & ~cik).sum()))
print("aday icinde kategori siyasi (Degisiklik 3 ile zaten cikarilmis olmali):", int((aday & h.apply(lambda r: siyasi_mi(r.basic_category, r.taxonomy), axis=1)).sum()))
print("cikarilacak taxonomy.primary dagilimi:", tp[cik].value_counts().to_dict())
print("tutulacak taxonomy.primary dagilimi:", tp[aday & ~cik].value_counts().to_dict())
c = Counter()
for a in ad[cik]:
    for i in eslesen_teskilat_ifadeleri(a): c[i] += 1
print("eslesen teskilat ifadesi basina sayi (bir kayit birden fazla ifade eslestirebilir):", dict(c))
print("market kategorili (5 kategori) kayit:", int(tp.isin(MARKET_KATEGORILERI).sum()), "| bunlardan cikarilacak ad-siyasi:", int((tp.isin(MARKET_KATEGORILERI) & cik).sum()))
print("not: ad listesi bilerek yazdirilmaz")
```
Çıktı, süzgeç ÖNCESİ (aynen):
```
places satir: 432251
SIYASI_AD_IFADELERI: ['belde baskanligi', 'genclik kollari', 'genel merkez', 'genel merkezi', 'il baskanligi', 'ilce baskanligi', 'irtibat burosu', 'kadin kollari', 'secim irtibat burosu', 'teskilati']
aday ('partisi' tam kelime): 58 | cikarilacak (partisi + teskilat ifadesi): 25 | tutulacak: 33
aday icinde kategori siyasi (Degisiklik 3 ile zaten cikarilmis olmali): 0
cikarilacak taxonomy.primary dagilimi: {'social_or_community_service': 7, 'printing_service': 5, 'real_estate_service': 4, 'non_governmental_association': 2, 'party_and_event_planning': 2, 'event_venue': 1, 'real_estate_agent': 1}
tutulacak taxonomy.primary dagilimi: {'social_or_community_service': 9, 'printing_service': 5, 'real_estate_service': 3, 'charity_organization': 3, 'party_and_event_planning': 2, 'non_governmental_association': 2, 'professional_service': 2, 'auditorium': 1, 'public_plaza': 1, 'public_utility': 1, 'party_supply_store': 1, 'flowers_and_gifts_store': 1}
eslesen teskilat ifadesi basina sayi (bir kayit birden fazla ifade eslestirebilir): {'ilce baskanligi': 15, 'teskilati': 5, 'genclik kollari': 2, 'il baskanligi': 2, 'irtibat burosu': 1, 'secim irtibat burosu': 1}
market kategorili (5 kategori) kayit: 9646 | bunlardan cikarilacak ad-siyasi: 0
not: ad listesi bilerek yazdirilmaz
```
Çıktı, süzgeç SONRASI (aynı betik, ilk satırlar, aynen):
```
places satir: 432226
aday ('partisi' tam kelime): 33 | cikarilacak (partisi + teskilat ifadesi): 0 | tutulacak: 33
aday icinde kategori siyasi (Degisiklik 3 ile zaten cikarilmis olmali): 0
cikarilacak taxonomy.primary dagilimi: {}
tutulacak taxonomy.primary dagilimi: {'social_or_community_service': 9, 'printing_service': 5, 'real_estate_service': 3, 'charity_organization': 3, 'party_and_event_planning': 2, 'non_governmental_association': 2, 'professional_service': 2, 'auditorium': 1, 'public_plaza': 1, 'public_utility': 1, 'party_supply_store': 1, 'flowers_and_gifts_store': 1}
```
Süzgeç sonrası market kontrolü (s4.py): market 9.615, zincir bilinmiyor 3.620, format mahalle market 9.223 / süpermarket 264 / indirim 128, nokta_turu magaza 9.560 / toptan 55, zincir_kaynak brand 5.502 / bilinmiyor 3.620 / isim_kurali 493, BİM 75, Metro 17 (Değişiklik 3 sonrasıyla aynı).
Süzgeci tekrar çalıştırmak zararsız: ikinci koşuda `places 432226 -> 432226 (çıkarılan 0)`.
pytest: bkz. "pytest" bölümü.

### Kullanıcıya bakılacaklar ve sınırlar
- Süzgeç sınırı (Bilinmeyenler'e de yazıldı; tutulan 33 kaydın 15'inde listede olmayan örgütsel kelime var, bkz. Bilinmeyenler > "Tutulan partisi kayıtlarında listede olmayan örgütsel kelimeler"; kullanıcı kararı seçenek b, ek ifade yok): adında "partisi" geçmeyen parti birimleri (yalnızca kısaltma kullananlar, farklı yazımlar vb.) yakalanmaz. "partisi" içeren ama listede teşkilat ifadesi bulunmayan 33 kayıt tutuldu; bunların bir kısmı siyasi olabilir ya da olmayabilir, adlar yazılmadığı için raporda ayrım yapılmadı.
- Çıkarılan 25 kayıt içinde etkinlik/mekân kategorili 3 kayıt var (yukarıda); kural değiştirilmedi.

## Değişiklik 3 ve Değişiklik 2 Düzeltme 1 (Değişiklik 3 sonrası hâli; places sayısı Değişiklik 4 ile güncellendi; tasks/faz1-araclar-degisiklik3.md ve faz1-araclar-degisiklik2-duzeltme1.md)
Durum bildirimi; kabul kararı değerlendirici ve kullanıcıdadır. Kullanıcı kararıyla bu işler "Faz 1" olarak adlandırılır (önceki "Faz 2" etiketleri düzeltildi).

### A. Değişiklik 2 Düzeltme 1 (RED tur 1/2; kod/veri doğru bulunmuştu, düzeltme rapor metni + yönetici kararı)
1. Yönetici kararı: `MAGAZA_DISI_IFADELER` listesine tam kelime olarak "genel merkezi", "holding", "e ticaret" eklendi ("E-Ticaret" normalize sonrası "e ticaret"). "group" ve "depo" geri EKLENMEDİ. Güncel tam liste (16 ifade): genel mudurluk, genel merkez, bolge mudurlugu, mudurlugu, merkez ofis, ofis, marketing, gmbh, online, sanal market, sanalmarket, dagitim merkezi, lojistik, genel merkezi, holding, e ticaret (önceki 13 ifade + 3). Testler: "Migros E-Ticaret", "X Holding", "Y Genel Merkezi" çıkarılır; "Holdingstore Market" (tam kelime), "Aydınlı Group Marketleri", "Depo Market" çıkarılmaz (`test_guvenli_ek_ifadeler`).
2. Market parquet'i yeniden üretildi (aşağıdaki Değişiklik 3 koşusuyla birlikte).
3. Rapordaki eski ifadeler düzeltildi: "44 kayıt / 3'ü brand" ve "group gerçek marketleri çıkarmış olabilir" satırları GEÇMİŞ olarak işaretlendi; lisans sayımları güncel kümeyle kodla yeniden sayıldı; eski kural listeleri güncellendi veya geçmiş etiketlendi.

Güncel çıkarılan mağaza dışı: 31 kayıt (Revizyon A: 23); +8 kayıt: Hakmar Magazacilik Genel Merkezi (brand Hakmar), Migros E-Ticaret (brand Migros), E-ticaret (2), Ağam Holding, Kutlu Holding, Istanbul Meyve Sebze Komisyonculari Ve Tuccarlari Dernegi Genel Merkezi (2). Çıkarılan 31 = 21 zincir bilinmiyor + 8 isim kuralı + 2 brand (Hakmar, Migros). Tam liste ve kırılım: Çıktı 3 (aşağıda).

Bilinçli takas, sayı + kod + çıktı: "group"/"depo" tam kelime içerip kümede KALAN kayıtlar = 21 (group 15, depo 6). Depolar kümede kalmıştır. Elle sınıflandırma (benim okumam; mutlak değil): 10 market gibi (Al-Os Kervan Group Market, Aydınlı Group Marketleri, Depo Market x2, Sevmiş Group Market 1, Yılmazlar Group Marketleri, Onur Group x4; bunların 3'ünün brand'i Onur Market), 5 açık mağaza dışı (Dogus Group, Sofra Compass Group Türkiye, Gaziosmanpasa Depo A101 Yassi Oren, Hadımköy Onur Market Depo, Istanbul Torku Panogra Anadolu Bolge Depo), 6 belirsiz (Adanur Group, Elvan Group, Çil Group, Onur Group Finanskent x2, Süt Depo). Değerlendiricinin ayrışmasıyla aynı (10/5/6). Bu 11 gürültü kaydı (5 açık + 6 belirsiz) kural değişmediği için kümede kalıyor.
Kod ve çıktı (Çıktı 4): betik s3.py aşağıda.

### B. Değişiklik 3 (kullanıcı kararı: siyasi kategorili kayıtlar çıkarılsın, diskte tutulmasın)
Kural (tools/poi_cek.py): `taxonomy.primary`, `taxonomy.hierarchy` (herhangi düzey), `taxonomy.alternates` veya `basic_category` alanlarından biri `SIYASI_KATEGORILER` = {political_organization, political_party_office} kümesinden değer içeriyorsa kayıt places çıktısından çıkarılır (`places_suz`, dosya YERİNDE yeniden yazılır; çıkarılanlar başka dosyaya YAZILMAZ, yalnızca sayıları raporlanır). `market_sureci` da savunma amaçlı aynı süzgeci uygular.
Kategori taraması ("politic", "party", "campaign", "election" alt dizgisini içeren TÜM kategori değerleri, kodla; Çıktı 1): political_organization (basic_category 460; hierarchy 460), political_party_office (primary 238; hierarchy 238, political_organization altında), ayrıca siyasi OLMAYAN ve TUTULAN: event_or_party_service (11.407), party_and_event_planning (10.697), party_supply_store (126), kids_recreation_and_party (1), party_equipment_rental (1). "campaign" ve "election" içeren değer yok; alternates alanında eşleşen değer yok. Siyasi kümeye alınanlar yalnızca açıkça siyasi olan iki değerdir; party_* kategorileri etkinlik/parti malzemesidir, siyasi değil.
Belirsiz/tutulan kamu-sivil kategorileri (siyasi DEĞİL sayıldı, çıkarılmadı; Çıktı 2): social_or_community_service 3.378, government_office 2.195, community_and_government 942, non_governmental_association 674, community_center 642, religious_organization 522, student_union 86, labor_union 58, civic_organization 5, private_association 9, homeowner_association 1, government_department 1 vb. (tam liste Çıktı 2'de). Bunlar "değerlendirilip tutuldu"; çıkarma kararı kullanıcıda.
Sonuç: places 432.711 -> 432.251 (460 çıkarıldı: basic_category political_organization 460 = taxonomy.primary political_party_office 238 + political_organization 222). Market kategorili 9.646 kaydın hiçbiri siyasi değil (0), yani market kümesi bu süzgeçle değişmedi. Süzgeç sonrası tekrar tarama: places içinde siyasi kategorili kayıt 0 (Çıktı 3); süzgeci tekrar çalıştırmak zararsız (çıkarılan 0).

### C. Eski -> yeni sayılar
Düzeltme 1 + Değişiklik 3 birlikte; eski = Revizyon A sonrası (Değişiklik 3 öncesi) hâli.
| Ölçü | Eski | Yeni |
|---|---|---|
| places satırı (ham dosya) | 432.711 | 432.251 |
| places dosya baytı | 74.463.837 | 74.351.785 |
| çıkarılan siyasi kategorili kayıt | - | 460 |
| market satırı | 9.623 | 9.615 |
| çıkarılan mağaza dışı | 23 | 31 |
| çıkarılanlar (brand / isim_kurali / bilinmiyor) | 0 / 8 / 15 | 2 / 8 / 21 |
| zincir bilinmiyor | 3.626 (%37,68) | 3.620 (%37,65) |
| zincir_kaynak brand / isim_kurali / bilinmiyor | 5.504 / 493 / 3.626 | 5.502 / 493 / 3.620 |
| brand boş / bilinmiyor & brand boş / brand dolu tabloda yok | 3.890 / 3.397 / 229 | 3.884 / 3.391 / 229 |
| Migros / Hakmar | 613 / 28 | 612 / 27 |
| BİM / Metro / Bizim Toptan / Onur Market | 75 / 17 / 17 / 62 | 75 / 17 / 17 / 62 |
| format mahalle market / süpermarket / indirim | 9.228 / 264 / 131 | 9.223 / 264 / 128 |
| nokta_turu magaza / toptan | 9.568 / 55 | 9.560 / 55 |
| market parquet bayt | 1.660.529 | 1.660.184 |
| tests/test_poi_cek.py | 13 test | 16 test |
Market 9.623 -> 9.615 farkı yalnızca Düzeltme 1'den (3 yeni ifade; 8 kayıt) gelir; siyasi süzgeç market'i değiştirmedi.

### D. Komut ve çıktı (tümü kodla üretildi)
Üretim: `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` (ham dosya var, indirme yok; ilk koşuda places süzüldü). Koşunun ilk satırları:
```
Ham dosya var, tekrar indirilmiyor: data\ham\overture\places_istanbul_bbox_2026-11-18.parquet
Siyasi kategori süzgeci: places 432711 -> 432251 (çıkarılan 460)
{
```
Betik s1.py (kategori taraması; places süzgeç ÖNCESİNDE koşuldu):
```python
import pandas as pd
from collections import Counter
h = pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["basic_category", "taxonomy"])
print("places satir:", len(h))
KEYS = ("politic", "party", "campaign", "election")
c = Counter()
for bc, t in zip(h.basic_category, h.taxonomy):
    vals = []
    if isinstance(bc, str): vals.append(("basic_category", bc))
    if isinstance(t, dict):
        if t.get("primary"): vals.append(("taxonomy.primary", t["primary"]))
        for x in (t.get("hierarchy") if t.get("hierarchy") is not None else []): vals.append(("taxonomy.hierarchy", x))
        for x in (t.get("alternates") if t.get("alternates") is not None else []): vals.append(("taxonomy.alternates", x))
    for alan, v in vals:
        if not isinstance(v, str): continue
        if any(k in v.lower() for k in KEYS): c[(alan, v)] += 1
for (alan, v), n in sorted(c.items()): print(f"{alan:22s} {v:40s} {n}")
```
Çıktı 1 (aynen):
```
places satir: 432711
basic_category         event_or_party_service                   11407
basic_category         political_organization                   460
taxonomy.hierarchy     event_or_party_service                   11407
taxonomy.hierarchy     kids_recreation_and_party                1
taxonomy.hierarchy     party_and_event_planning                 10697
taxonomy.hierarchy     party_equipment_rental                   1
taxonomy.hierarchy     party_supply_store                       126
taxonomy.hierarchy     political_organization                   460
taxonomy.hierarchy     political_party_office                   238
taxonomy.primary       kids_recreation_and_party                1
taxonomy.primary       party_and_event_planning                 10697
taxonomy.primary       party_equipment_rental                   1
taxonomy.primary       party_supply_store                       126
taxonomy.primary       political_organization                   222
taxonomy.primary       political_party_office                   238
```
Betik s2.py (siyasi sayım, market kontrolü, belirsiz kategoriler; süzgeç öncesi koşu):
```python
import sys
sys.path.insert(0, "tools")
import pandas as pd
from poi_cek import siyasi_maske, MARKET_KATEGORILERI, taxonomy_primary
h = pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["id", "basic_category", "taxonomy"])
m = siyasi_maske(h)
print("places satir (suzgec oncesi):", len(h), "| siyasi kategorili:", int(m.sum()))
print("siyasi dagilim basic_category:", h[m].basic_category.value_counts().to_dict())
print("siyasi dagilim taxonomy.primary:", h[m].taxonomy.map(taxonomy_primary).value_counts().to_dict())
tp = h.taxonomy.map(taxonomy_primary)
print("market kategorili kayit (5 kategori):", int(tp.isin(MARKET_KATEGORILERI).sum()), "| bunlardan siyasi:", int((tp.isin(MARKET_KATEGORILERI) & m).sum()))
# belirsiz: kamu / sivil / dernek benzeri kategori degerleri (tutulan)
KEYS = ("government", "civic", "advocacy", "union", "association", "non_profit", "religious", "community")
from collections import Counter
c = Counter()
for t in h.taxonomy:
    if isinstance(t, dict) and isinstance(t.get("primary"), str) and any(k in t["primary"] for k in KEYS): c[t["primary"]] += 1
print("belirsiz/tutulan taxonomy.primary (government|civic|advocacy|union|association|non_profit|religious|community):")
for k, v in sorted(c.items(), key=lambda x: -x[1]): print(f"  {k}: {v}")
```
Çıktı 2 (aynen, süzgeç öncesi):
```
places satir (suzgec oncesi): 432711 | siyasi kategorili: 460
siyasi dagilim basic_category: {'political_organization': 460}
siyasi dagilim taxonomy.primary: {'political_party_office': 238, 'political_organization': 222}
market kategorili kayit (5 kategori): 9646 | bunlardan siyasi: 0
belirsiz/tutulan taxonomy.primary (government|civic|advocacy|union|association|non_profit|religious|community):
  social_or_community_service: 3378
  bank_or_credit_union: 2368
  government_office: 2195
  community_and_government: 942
  non_governmental_association: 674
  community_center: 642
  religious_organization: 522
  student_union: 86
  religious_school: 66
  labor_union: 58
  credit_union: 19
  private_association: 9
  civic_organization: 5
  community_health_center: 3
  community_museum: 2
  government_department: 1
  homeowner_association: 1
```
Çıktı 3 = aynı s2.py süzgeç SONRASI koşusunun ilk satırları (aynen):
```
places satir (suzgec oncesi): 432251 | siyasi kategorili: 0
siyasi dagilim basic_category: {}
siyasi dagilim taxonomy.primary: {}
market kategorili kayit (5 kategori): 9646 | bunlardan siyasi: 0
belirsiz/tutulan taxonomy.primary (government|civic|advocacy|union|association|non_profit|religious|community):
  social_or_community_service: 3378
```
Çıkarılan mağaza dışı 31 kayıt ve güncel sayımlar: betik k4.py (metni "Değişiklik 2 > Revizyon A öncesi > Komut ve çıktı" bölümündeki ile aynı, değişmedi) ve k5.py (aynı); güncel çıktıları:
```
cikarilan magaza disi: 31
zincir_kaynak  bilinmiyor  brand  isim_kurali  All
zincir                                            
A101                    0      0            1    1
Hakmar                  0      1            2    3
Happy Center            0      0            1    1
Metro                   0      0            3    3
Migros                  0      1            1    2
bilinmiyor             21      0            0   21
All                    21      2            8   31
  A101 | isim_kurali | A101 Istanbul Avrupa Bolge Mudurlugu
  Hakmar | brand | Hakmar Magazacilik Genel Merkezi
  Hakmar | isim_kurali | Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü
  Hakmar | isim_kurali | Hakmar Mağazacılık Sancaktepe Genel Müdürlüğü
  Happy Center | isim_kurali | Happy Center Online Süpermarket
  Metro | isim_kurali | Metro Grosmarket Genel Merkez
  Metro | isim_kurali | Metro Group Int. GMBH
  Metro | isim_kurali | Metro Marketing
  Migros | brand | Migros E-Ticaret
  Migros | isim_kurali | Migros Sanalmarket
  bilinmiyor | bilinmiyor | Altıparmak Gıda Lojistik
  bilinmiyor | bilinmiyor | Ağam Holding
  bilinmiyor | bilinmiyor | E-ticaret
  bilinmiyor | bilinmiyor | E-ticaret
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Etik Market Genel Merkez
  bilinmiyor | bilinmiyor | Gökkuşağı Ofis
  bilinmiyor | bilinmiyor | Herbalife Türkiye - Genel Müdürlük
  bilinmiyor | bilinmiyor | Istanbul Meyve Sebze Komisyonculari Ve Tuccarlari Dernegi Genel Merkezi
  bilinmiyor | bilinmiyor | Istanbul Meyve Sebze Komisyonculari Ve Tuccarlari Dernegi Genel Merkezi
  bilinmiyor | bilinmiyor | Kutlu Holding
  bilinmiyor | bilinmiyor | Migros Genel Mudurluk
  bilinmiyor | bilinmiyor | Mily Espresso Genel Merkez
  bilinmiyor | bilinmiyor | Nasri Market Online
  bilinmiyor | bilinmiyor | Rammar Genel Mudurluk
  bilinmiyor | bilinmiyor | Sarıyer Sanal Market
  bilinmiyor | bilinmiyor | Uyum Genel Müdürlük
  bilinmiyor | bilinmiyor | lojistik destek merkezi yemekhanesi
  bilinmiyor | bilinmiyor | skyend global marketing
  bilinmiyor | bilinmiyor | İkiel Lojistik
market satir: 9615 | bayt: 1660184
nokta_turu
magaza    9560
toptan      55
nokta_turu    magaza  toptan   All
zincir                            
A101            2395       0  2395
Bizim Toptan       2      15    17
BİM               75       0    75
CarrefourSA      332       0   332
Ekomini          183       0   183
File              47       0    47
Hakmar            26       1    27
Happy Center      97       0    97
Kim Market        11       0    11
Macrocenter       80       0    80
Metro              7      10    17
Migros           610       2   612
Onur Market       62       0    62
bilinmiyor      3593      27  3620
ŞOK             2040       0  2040
All             9560      55  9615
                                                                 ad        zincir zincir_kaynak          format
5094                                                   Bizim Toptan  Bizim Toptan         brand     süpermarket
25934                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
77994                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
139611                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
142006                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
166669                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
197757                           Bizim Toptan Satiş Mağazalari A.ş.  Bizim Toptan         brand     süpermarket
282150                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
285025                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325145                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325163                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
388015                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
389536               Bizim Toptan Satış Mağazaları Küçükyalı Şubesi  Bizim Toptan   isim_kurali  mahalle market
409131                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
424253                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
336782              Hakmar Toptan Fiyatına Perakende Satış Mağazası        Hakmar   isim_kurali  mahalle market
65230                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
95924                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
320762                                        Metro Toptancı Market         Metro   isim_kurali     süpermarket
320763                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
326859                                    Metro Cash & Carry Market         Metro   isim_kurali  mahalle market
355033                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
355038                                           Metro Gross Market         Metro   isim_kurali  mahalle market
396561                                             Metro Cash&Carry         Metro   isim_kurali  mahalle market
403892                                           Metro Gross Market         Metro   isim_kurali  mahalle market
418603                                           METRO Cash & Carry         Metro   isim_kurali     süpermarket
20754                                           Migros Kıraç Toptan        Migros   isim_kurali  mahalle market
418173                                                Migros Toptan        Migros   isim_kurali  mahalle market
9832                                     Gezer Avcilar Toptan Satis    bilinmiyor    bilinmiyor         indirim
10588                                              Içel Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
47508              Özgür ticaret   toptan  sebze meyve  alım satım.    bilinmiyor    bilinmiyor  mahalle market
49474                                            Aklar Cash & Carry    bilinmiyor    bilinmiyor  mahalle market
53896                               Merkez Yufka Toptan Ve Prekende    bilinmiyor    bilinmiyor  mahalle market
63855                                    Ozan Kuruyemiş Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
73010                                          Yarar Cash and Carry    bilinmiyor    bilinmiyor  mahalle market
92372                             Güngören Ticaret Toptan Perakende    bilinmiyor    bilinmiyor  mahalle market
98259                                             Anpa Gross Market    bilinmiyor    bilinmiyor  mahalle market
112291                                          Kar Et Tavuk Toptan    bilinmiyor    bilinmiyor  mahalle market
112643  Hasat 'tan Kuruyemis Yas Yemis Toptan Alış Satış Hizmetleri    bilinmiyor    bilinmiyor  mahalle market
118450                                    Toptan ve perakende satış    bilinmiyor    bilinmiyor  mahalle market
129632                                            Denge gıda toptan    bilinmiyor    bilinmiyor  mahalle market
167635                                            Ecem Gross Market    bilinmiyor    bilinmiyor  mahalle market
201396  Atabağ Çiftliği Ezine Peynircilik Toptan Ve Perakende Satış    bilinmiyor    bilinmiyor  mahalle market
207550                                              Toptan.midyecim    bilinmiyor    bilinmiyor  mahalle market
207709                                                  Emek Toptan    bilinmiyor    bilinmiyor  mahalle market
237702                                          Serenli Toptan Gıda    bilinmiyor    bilinmiyor         indirim
252182                                         Organik gross market    bilinmiyor    bilinmiyor  mahalle market
271745                   Oskaylar Gida Toptan ve Perakende Magazasi    bilinmiyor    bilinmiyor  mahalle market
309570                                        Kardeşler Toptan Gıda    bilinmiyor    bilinmiyor  mahalle market
310014                               Berka Gross Toptan & Perakende    bilinmiyor    bilinmiyor  mahalle market
315253                                      Zırhlıoğlu Toptan Satış    bilinmiyor    bilinmiyor  mahalle market
350611                                           Ünalan Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
383342                                      Altınbaşak Helal Toptan    bilinmiyor    bilinmiyor  mahalle market
390492                          Apaks Toptan Gıda Temizlik Kozmetik    bilinmiyor    bilinmiyor  mahalle market
430855              Bereket Toptan Gida Ve OtomatİV San TİC Ltd ŞTİ    bilinmiyor    bilinmiyor  mahalle market
zincir_kaynak
brand          5502
bilinmiyor     3620
isim_kurali     493
zincir bilinmiyor: 3620 0.3764950598023921
zincir
bilinmiyor      3620
A101            2395
ŞOK             2040
Migros           612
CarrefourSA      332
Ekomini          183
Happy Center      97
Macrocenter       80
BİM               75
Onur Market       62
File              47
Hakmar            27
Bizim Toptan      17
Metro             17
Kim Market        11
format
mahalle market    9223
süpermarket        264
indirim            128
zincir_kaynak  bilinmiyor  brand  isim_kurali   All
zincir                                             
A101                    0   2341           54  2395
Bizim Toptan            0     16            1    17
BİM                     0      1           74    75
CarrefourSA             0    149          183   332
Ekomini                 0    153           30   183
File                    0     25           22    47
Hakmar                  0     14           13    27
Happy Center            0     89            8    97
Kim Market              0      7            4    11
Macrocenter             0     79            1    80
Metro                   0      2           15    17
Migros                  0    558           54   612
Onur Market             0     53            9    62
bilinmiyor           3620      0            0  3620
ŞOK                     0   2015           25  2040
All                  3620   5502          493  9615
BIM: 75
```
k5.py çıktısı (aynen):
```
Bizim Toptan nokta_turu: {'toptan': 15, 'magaza': 2}
Bizim Toptan magaza adlari: ['BİLGİ Bankasi', 'Bizim Gross - Ümraniye Şubesi']
Hakmar toptan: ['Hakmar Toptan Fiyatına Perakende Satış Mağazası']
ifade 'genel mudurluk': cikarilan 4
ifade 'genel merkez': cikarilan 3
ifade 'bolge mudurlugu': cikarilan 2
ifade 'mudurlugu': cikarilan 3
ifade 'merkez ofis': cikarilan 0
ifade 'ofis': cikarilan 1
ifade 'marketing': cikarilan 2
ifade 'gmbh': cikarilan 1
ifade 'online': cikarilan 2
ifade 'sanal market': cikarilan 1
ifade 'sanalmarket': cikarilan 1
ifade 'dagitim merkezi': cikarilan 0
ifade 'lojistik': cikarilan 5
ifade 'genel merkezi': cikarilan 3
ifade 'holding': cikarilan 2
ifade 'e ticaret': cikarilan 3
kayit basina ilk eslesme degil; bir kayit birden fazla ifade icerebilir
```
Betik s3.py (group/depo bilinçli takas ve lisans sayımları, güncel küme):
```python
import sys
sys.path.insert(0, "tools")
import pandas as pd, geopandas as gpd, os
from collections import Counter
from poi_cek import normalize_isim, market_sureci
m = gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
print("market satir:", len(m), "| bayt:", os.path.getsize("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"))
n = " " + m.ad.map(normalize_isim) + " "
g = m[n.str.contains(" group ") | n.str.contains(" depo ")]
print("group/depo tam kelime iceren ve kumede kalan:", len(g), "(group:", int(n.str.contains(" group ").sum()), "| depo:", int(n.str.contains(" depo ").sum()), ")")
print(g[["ad", "zincir", "zincir_kaynak"]].sort_values("ad").to_string())
# lisans
h = pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["id", "sources"])
hm = h[h.id.isin(m.id)]
c1 = Counter()
for s in hm.sources: c1[tuple(sorted({(x["dataset"], x["license"]) for x in s}))] += 1
print("market (", len(hm), ") kaynak kumesi:", dict(c1))
c = Counter()
for s in hm.sources:
    for d in {(x["dataset"], x["license"]) for x in s}: c[d] += 1
print("market kayit sayisi kaynak/lisans bazli:", dict(c))
c2 = Counter()
for s in h.sources:
    for d in {(x["dataset"], x["license"]) for x in s}: c2[d] += 1
print("places (", len(h), ") kaynak/lisans bazli:", dict(c2))
```
Çıktı 4 (aynen):
```
market satir: 9615 | bayt: 1660184
group/depo tam kelime iceren ve kumede kalan: 21 (group: 15 | depo: 6 )
                                               ad       zincir zincir_kaynak
373676                               Adanur Group   bilinmiyor    bilinmiyor
381986                  Al-Os Kervan Group Market   bilinmiyor    bilinmiyor
341112                   Aydınlı Group Marketleri   bilinmiyor    bilinmiyor
165654                                Depo Market   bilinmiyor    bilinmiyor
419871                                Depo Market   bilinmiyor    bilinmiyor
26711                                 Dogus Group   bilinmiyor    bilinmiyor
77256                                 Elvan Group   bilinmiyor    bilinmiyor
102162         Gaziosmanpasa Depo A101 Yassi Oren   bilinmiyor    bilinmiyor
102297                  Hadımköy Onur Market Depo   bilinmiyor    bilinmiyor
406221  Istanbul Torku Panogra Anadolu Bolge Depo   bilinmiyor    bilinmiyor
29802                                  Onur Group  Onur Market         brand
52522                                  Onur Group  Onur Market         brand
113153                                 Onur Group  Onur Market         brand
352501                                 Onur Group   bilinmiyor    bilinmiyor
237396                      Onur Group Finanskent   bilinmiyor    bilinmiyor
237399                      Onur Group Finanskent   bilinmiyor    bilinmiyor
102391                      Sevmiş Group Market 1   bilinmiyor    bilinmiyor
363139                Sofra Compass Group Türkiye   bilinmiyor    bilinmiyor
19842                                    Süt Depo   bilinmiyor    bilinmiyor
110851                 Yılmazlar Group Marketleri   bilinmiyor    bilinmiyor
34821                                   Çil Group   bilinmiyor    bilinmiyor
market ( 9615 ) kaynak kumesi: {(('AllThePlaces', 'CC0-1.0'), ('Overture', 'CDLA-Permissive-2.0')): 4752, (('Overture', 'CDLA-Permissive-2.0'), ('meta', 'CDLA-Permissive-2.0')): 4434, (('Foursquare', 'Apache-2.0'), ('Overture', 'CDLA-Permissive-2.0')): 260, (('Microsoft', 'CDLA-Permissive-2.0'), ('Overture', 'CDLA-Permissive-2.0')): 169}
market kayit sayisi kaynak/lisans bazli: {('AllThePlaces', 'CC0-1.0'): 4752, ('Overture', 'CDLA-Permissive-2.0'): 9615, ('meta', 'CDLA-Permissive-2.0'): 4434, ('Foursquare', 'Apache-2.0'): 260, ('Microsoft', 'CDLA-Permissive-2.0'): 169}
places ( 432251 ) kaynak/lisans bazli: {('Overture', 'CDLA-Permissive-2.0'): 432251, ('meta', 'CDLA-Permissive-2.0'): 393650, ('AllThePlaces', 'CC0-1.0'): 13055, ('Microsoft', 'CDLA-Permissive-2.0'): 6421, ('Foursquare', 'Apache-2.0'): 18392, ('Uberall', 'CDLA-Permissive-2.0'): 821, ('PinMeTo', 'CDLA-Permissive-2.0'): 50, ('OpenTravel', 'CDLA-Permissive-2.0'): 39, ('DAC', 'CDLA-Permissive-2.0'): 11, ('Overture-signals', 'CDLA-Permissive-2.0'): 1}
```
Betik s4.py (güncel özet) ve çıktısı:
```python
import geopandas as gpd, pandas as pd
m = gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
u = m[m.zincir == "bilinmiyor"]
print("market:", len(m), "| zincir bilinmiyor:", len(u), f"({len(u)/len(m):.4%})")
print("brand bos toplam:", int(m.brand_ad.isna().sum()), "| bilinmiyor & brand bos:", int(u.brand_ad.isna().sum()), "| brand dolu tabloda yok:", int(u.brand_ad.notna().sum()))
print("format:", m.format.value_counts().to_dict())
print("nokta_turu:", m.nokta_turu.value_counts().to_dict())
print("zincir_kaynak:", m.zincir_kaynak.value_counts().to_dict())
print("BIM:", int((m.zincir == "BİM").sum()), "Metro:", int((m.zincir == "Metro").sum()))
```
```
market: 9615 | zincir bilinmiyor: 3620 (37.6495%)
brand bos toplam: 3884 | bilinmiyor & brand bos: 3391 | brand dolu tabloda yok: 229
format: {'mahalle market': 9223, 'süpermarket': 264, 'indirim': 128}
nokta_turu: {'magaza': 9560, 'toptan': 55}
zincir_kaynak: {'brand': 5502, 'bilinmiyor': 3620, 'isim_kurali': 493}
BIM: 75 Metro: 17
```
pytest (gerçek çıktı, düzenlenmedi): bkz. "pytest" bölümü.

### E. Kullanıcıya bakılacaklar (kural değişmedi)
1. Belirsiz kamu-sivil kategoriler (yukarıda B) siyasi sayılmadı; sınır kullanıcıda.
2. Kümede kalan 11 gürültü kaydı (5 açık mağaza dışı + 6 belirsiz, "group"/"depo") ve 10 market-gibi kayıt. "group"/"depo" kararı kullanıcıda.
3. Hakmar Toptan..., Bizim Toptan (15/17 toptan) uç durumları değişmedi (k5 çıktısı).

## Değişiklik 2 (kullanıcı kararı, tasks/faz1-araclar-degisiklik2.md) — KURALLAR geçerli; SAYILAR GEÇMİŞ (Revizyon A / Düzeltme 1 / Değişiklik 3 öncesi)
Durum bildirimi; kabul kararı değerlendirici ve kullanıcıdadır.

### Revizyon A (yönetici, 2026-11-28) — Revizyon A sonrası sayılar; Değişiklik 3 öncesi, GÜNCEL DEĞİL (güncel: yukarıdaki bölüm)
Değişiklik: `MAGAZA_DISI_IFADELER` listesinden "group" ve "depo" ÇIKARILDI (gerçek marketleri yakalıyorlardı). "Metro Group Int. GMBH" yine "gmbh" ile çıkarılır. Başka hiçbir kural değişmedi. Market parquet'i places dosyasından yeniden üretildi (indirme yok). Revizyon A sonrası liste (GEÇMİŞ, 13 ifade; güncel liste 16 ifadedir: bu 13 + genel merkezi, holding, e ticaret): genel mudurluk, genel merkez, bolge mudurlugu, mudurlugu, merkez ofis, ofis, marketing, gmbh, online, sanal market, sanalmarket, dagitim merkezi, lojistik.
Testler: "Aydınlı Group Marketleri" -> çıkarılmaz ve nokta_turu magaza; "Depo Market" -> çıkarılmaz; "Metro Group GmbH" ve "Metro Group Int. GMBH" -> çıkarılır (test_revizyon_a_group_ve_depo_cikarilmaz).

Eski (Revizyon A öncesi, Değişiklik 2 ilk hâli) -> yeni:
| Ölçü | Eski | Yeni |
|---|---|---|
| market satır sayısı | 9.602 | 9.623 |
| çıkarılan mağaza dışı | 44 | 23 |
| çıkarılanların zincir_kaynak (brand / isim_kurali / bilinmiyor) | 3 / 8 / 33 | 0 / 8 / 15 |
| zincir bilinmiyor | 3.608 (%37,576) | 3.626 (%37,681) |
| zincir_kaynak brand / isim_kurali / bilinmiyor | 5.501 / 493 / 3.608 | 5.504 / 493 / 3.626 |
| Onur Market | 59 | 62 |
| BİM / Metro / Bizim Toptan | 75 / 17 / 17 | 75 / 17 / 17 |
| format mahalle market / süpermarket / indirim | 9.209 / 262 / 131 | 9.228 / 264 / 131 |
| nokta_turu magaza / toptan | 9.547 / 55 | 9.568 / 55 |
| market parquet bayt | 1.657.587 | 1.660.529 |
Değişiklik 1 sonrası (Değişiklik 2 öncesi) karşılaştırma için: market 9.646, zincir bilinmiyor 3.641.

Güncel çıkarılan 23 kaydın tamamı (zincir | kaynak | ad): A101 | isim_kurali | A101 Istanbul Avrupa Bolge Mudurlugu; Hakmar | isim_kurali | Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü; Hakmar | isim_kurali | Hakmar Mağazacılık Sancaktepe Genel Müdürlüğü; Happy Center | isim_kurali | Happy Center Online Süpermarket; Metro | isim_kurali | Metro Grosmarket Genel Merkez; Metro | isim_kurali | Metro Group Int. GMBH; Metro | isim_kurali | Metro Marketing; Migros | isim_kurali | Migros Sanalmarket; ve 15 zincir-bilinmiyor kaydı: Altıparmak Gıda Lojistik, Ertugrul Yıkım Lojistik (2), Etik Market Genel Merkez, Gökkuşağı Ofis, Herbalife Türkiye - Genel Müdürlük, Migros Genel Mudurluk, Mily Espresso Genel Merkez, Nasri Market Online, Rammar Genel Mudurluk, Sarıyer Sanal Market, Uyum Genel Müdürlük, lojistik destek merkezi yemekhanesi, skyend global marketing, İkiel Lojistik. (Aynı liste aşağıdaki Çıktı 1'de kodla üretilmiş.)

Komut ve çıktı: aynı iki betik (aşağıdaki "Revizyon A öncesi" bölümündeki k4.py ve k5.py metinleri DEĞİŞMEDİ; `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` sonrası yeniden koşuldu).
Çıktı 1, Revizyon A sonrası (aynen):
```
cikarilan magaza disi: 23
zincir_kaynak  bilinmiyor  isim_kurali  All
zincir                                     
A101                    0            1    1
Hakmar                  0            2    2
Happy Center            0            1    1
Metro                   0            3    3
Migros                  0            1    1
bilinmiyor             15            0   15
All                    15            8   23
  A101 | isim_kurali | A101 Istanbul Avrupa Bolge Mudurlugu
  Hakmar | isim_kurali | Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü
  Hakmar | isim_kurali | Hakmar Mağazacılık Sancaktepe Genel Müdürlüğü
  Happy Center | isim_kurali | Happy Center Online Süpermarket
  Metro | isim_kurali | Metro Grosmarket Genel Merkez
  Metro | isim_kurali | Metro Group Int. GMBH
  Metro | isim_kurali | Metro Marketing
  Migros | isim_kurali | Migros Sanalmarket
  bilinmiyor | bilinmiyor | Altıparmak Gıda Lojistik
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Etik Market Genel Merkez
  bilinmiyor | bilinmiyor | Gökkuşağı Ofis
  bilinmiyor | bilinmiyor | Herbalife Türkiye - Genel Müdürlük
  bilinmiyor | bilinmiyor | Migros Genel Mudurluk
  bilinmiyor | bilinmiyor | Mily Espresso Genel Merkez
  bilinmiyor | bilinmiyor | Nasri Market Online
  bilinmiyor | bilinmiyor | Rammar Genel Mudurluk
  bilinmiyor | bilinmiyor | Sarıyer Sanal Market
  bilinmiyor | bilinmiyor | Uyum Genel Müdürlük
  bilinmiyor | bilinmiyor | lojistik destek merkezi yemekhanesi
  bilinmiyor | bilinmiyor | skyend global marketing
  bilinmiyor | bilinmiyor | İkiel Lojistik
market satir: 9623 | bayt: 1660529
nokta_turu
magaza    9568
toptan      55
nokta_turu    magaza  toptan   All
zincir                            
A101            2395       0  2395
Bizim Toptan       2      15    17
BİM               75       0    75
CarrefourSA      332       0   332
Ekomini          183       0   183
File              47       0    47
Hakmar            27       1    28
Happy Center      97       0    97
Kim Market        11       0    11
Macrocenter       80       0    80
Metro              7      10    17
Migros           611       2   613
Onur Market       62       0    62
bilinmiyor      3599      27  3626
ŞOK             2040       0  2040
All             9568      55  9623
                                                                 ad        zincir zincir_kaynak          format
5096                                                   Bizim Toptan  Bizim Toptan         brand     süpermarket
25959                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
78078                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
139743                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
142139                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
166820                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
197935                           Bizim Toptan Satiş Mağazalari A.ş.  Bizim Toptan         brand     süpermarket
282411                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
285287                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325461                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325479                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
388407                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
389928               Bizim Toptan Satış Mağazaları Küçükyalı Şubesi  Bizim Toptan   isim_kurali  mahalle market
409550                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
424706                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
337112              Hakmar Toptan Fiyatına Perakende Satış Mağazası        Hakmar   isim_kurali  mahalle market
65299                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
96014                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
321076                                        Metro Toptancı Market         Metro   isim_kurali     süpermarket
321077                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
327180                                    Metro Cash & Carry Market         Metro   isim_kurali  mahalle market
355373                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
355378                                           Metro Gross Market         Metro   isim_kurali  mahalle market
396971                                             Metro Cash&Carry         Metro   isim_kurali  mahalle market
404305                                           Metro Gross Market         Metro   isim_kurali  mahalle market
419047                                           METRO Cash & Carry         Metro   isim_kurali     süpermarket
20771                                           Migros Kıraç Toptan        Migros   isim_kurali  mahalle market
418617                                                Migros Toptan        Migros   isim_kurali  mahalle market
9838                                     Gezer Avcilar Toptan Satis    bilinmiyor    bilinmiyor         indirim
10595                                              Içel Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
47551              Özgür ticaret   toptan  sebze meyve  alım satım.    bilinmiyor    bilinmiyor  mahalle market
49519                                            Aklar Cash & Carry    bilinmiyor    bilinmiyor  mahalle market
53943                               Merkez Yufka Toptan Ve Prekende    bilinmiyor    bilinmiyor  mahalle market
63923                                    Ozan Kuruyemiş Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
73091                                          Yarar Cash and Carry    bilinmiyor    bilinmiyor  mahalle market
92462                             Güngören Ticaret Toptan Perakende    bilinmiyor    bilinmiyor  mahalle market
98351                                             Anpa Gross Market    bilinmiyor    bilinmiyor  mahalle market
112396                                          Kar Et Tavuk Toptan    bilinmiyor    bilinmiyor  mahalle market
112749  Hasat 'tan Kuruyemis Yas Yemis Toptan Alış Satış Hizmetleri    bilinmiyor    bilinmiyor  mahalle market
118561                                    Toptan ve perakende satış    bilinmiyor    bilinmiyor  mahalle market
129753                                            Denge gıda toptan    bilinmiyor    bilinmiyor  mahalle market
167786                                            Ecem Gross Market    bilinmiyor    bilinmiyor  mahalle market
201583  Atabağ Çiftliği Ezine Peynircilik Toptan Ve Perakende Satış    bilinmiyor    bilinmiyor  mahalle market
207748                                              Toptan.midyecim    bilinmiyor    bilinmiyor  mahalle market
207907                                                  Emek Toptan    bilinmiyor    bilinmiyor  mahalle market
237930                                          Serenli Toptan Gıda    bilinmiyor    bilinmiyor         indirim
252426                                         Organik gross market    bilinmiyor    bilinmiyor  mahalle market
272005                   Oskaylar Gida Toptan ve Perakende Magazasi    bilinmiyor    bilinmiyor  mahalle market
309864                                        Kardeşler Toptan Gıda    bilinmiyor    bilinmiyor  mahalle market
310308                               Berka Gross Toptan & Perakende    bilinmiyor    bilinmiyor  mahalle market
315557                                      Zırhlıoğlu Toptan Satış    bilinmiyor    bilinmiyor  mahalle market
350946                                           Ünalan Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
383726                                      Altınbaşak Helal Toptan    bilinmiyor    bilinmiyor  mahalle market
390888                          Apaks Toptan Gıda Temizlik Kozmetik    bilinmiyor    bilinmiyor  mahalle market
431314              Bereket Toptan Gida Ve OtomatİV San TİC Ltd ŞTİ    bilinmiyor    bilinmiyor  mahalle market
zincir_kaynak
brand          5504
bilinmiyor     3626
isim_kurali     493
zincir bilinmiyor: 3626 0.37680556998856907
zincir
bilinmiyor      3626
A101            2395
ŞOK             2040
Migros           613
CarrefourSA      332
Ekomini          183
Happy Center      97
Macrocenter       80
BİM               75
Onur Market       62
File              47
Hakmar            28
Bizim Toptan      17
Metro             17
Kim Market        11
format
mahalle market    9228
süpermarket        264
indirim            131
zincir_kaynak  bilinmiyor  brand  isim_kurali   All
zincir                                             
A101                    0   2341           54  2395
Bizim Toptan            0     16            1    17
BİM                     0      1           74    75
CarrefourSA             0    149          183   332
Ekomini                 0    153           30   183
File                    0     25           22    47
Hakmar                  0     15           13    28
Happy Center            0     89            8    97
Kim Market              0      7            4    11
Macrocenter             0     79            1    80
Metro                   0      2           15    17
Migros                  0    559           54   613
Onur Market             0     53            9    62
bilinmiyor           3626      0            0  3626
ŞOK                     0   2015           25  2040
All                  3626   5504          493  9623
BIM: 75
```
Çıktı 2, Revizyon A sonrası (aynen; "group" ve "depo" artık listede olmadığından satırları yok):
```
Bizim Toptan nokta_turu: {'toptan': 15, 'magaza': 2}
Bizim Toptan magaza adlari: ['BİLGİ Bankasi', 'Bizim Gross - Ümraniye Şubesi']
Hakmar toptan: ['Hakmar Toptan Fiyatına Perakende Satış Mağazası']
ifade 'genel mudurluk': cikarilan 4
ifade 'genel merkez': cikarilan 3
ifade 'bolge mudurlugu': cikarilan 2
ifade 'mudurlugu': cikarilan 3
ifade 'merkez ofis': cikarilan 0
ifade 'ofis': cikarilan 1
ifade 'marketing': cikarilan 2
ifade 'gmbh': cikarilan 1
ifade 'online': cikarilan 2
ifade 'sanal market': cikarilan 1
ifade 'sanalmarket': cikarilan 1
ifade 'dagitim merkezi': cikarilan 0
ifade 'lojistik': cikarilan 5
kayit basina ilk eslesme degil; bir kayit birden fazla ifade icerebilir
```
pytest, Revizyon A sonrası (aynen): bkz. "pytest" bölümü.
Uç durumlar (kural değişmedi): "Hakmar Toptan Fiyatına Perakende Satış Mağazası" hâlâ "toptan"; Bizim Toptan 17 kaydın 15'i toptan, 2'si magaza (Çıktı 2).
Bilinmeyen: "group"/"depo" çıkarıldığı için "Onur Group Finanskent", "Dogus Group", "Sofra Compass Group Türkiye", "Süt Depo", "Istanbul Torku Panogra Anadolu Bolge Depo" gibi mağaza olmayan kayıtlar artık market kümesinde kalıyor (Revizyon A öncesi listede çıkarılmışlardı); bu bilinçli bir takas.

### Kurallar (tools/poi_cek.py, sabit tablolar)
Normalize ad = Değişiklik 1'deki `normalize_isim` (küçük harf, Türkçe karakter -> ASCII, noktalama -> boşluk). İfade, normalize ad içinde TAM KELİME dizisi olarak geçmelidir ("ofis" eşleşir, "ofisim" eşleşmez).
1. Mağaza dışı süzgeç (TÜM market kayıtlarına, zincir_kaynak ne olursa olsun; brand dolu olsa bile): `MAGAZA_DISI_IFADELER` GÜNCEL listesi = genel mudurluk, genel merkez, bolge mudurlugu, mudurlugu, merkez ofis, ofis, marketing, gmbh, online, sanal market, sanalmarket, dagitim merkezi, lojistik, genel merkezi, holding, e ticaret (ilk Değişiklik 2 listesi "group" ve "depo" da içeriyordu; Revizyon A çıkardı, Düzeltme 1 son üç ifadeyi ekledi). Eşleşen kayıt market alt kümesinden ÇIKARILIR.
2. `nokta_turu` (yeni sütun): `TOPTAN_IFADELER` = toptan, toptanci, cash carry, cash and carry, gross market, grossmarket, grosmarket. Biri tam kelime olarak geçerse "toptan", aksi halde "magaza". Format DEĞİŞMEZ (yalnızca kategori).
3. Çakışmada (örn. "Metro Grosmarket Genel Merkez") mağaza dışı kazanır, kayıt çıkarılır.
4. Liste doğrulaması: değerlendiricinin Değişiklik 1 raporundaki 8 mağaza dışı örneğin hepsi süzgeçle çıkarıldı (aşağıdaki listede: A101 Bölge Müdürlüğü, 2 Hakmar müdürlük, Happy Center Online, Metro Grosmarket Genel Merkez, Metro Group GmbH, Metro Marketing, Migros Sanalmarket). [O günkü not, GEÇMİŞ: listeye o zaman ek yapılmamıştı; sonra Revizyon A "group"/"depo"yu çıkardı ve Düzeltme 1 "genel merkezi", "holding", "e ticaret" ekledi.] Önerilen ek ifade (o günkü): "genel mudurluk" yalnızca ğ'siz biçimi yakalar; yazım varyantları ("genel müdürlük" ve "genel mudurlugu") için ayrıca "genel mudurlugu" önerilir (bu bbox'ta "mudurlugu" zaten yakaladı).

### Eski -> yeni sayılar (Revizyon A ÖNCESİ, geçmiş; güncel için yukarıdaki Revizyon A tablosu)
| Ölçü | Eski (Değişiklik 1 sonrası) | Yeni |
|---|---|---|
| market satır sayısı | 9.646 | 9.602 |
| çıkarılan mağaza dışı | - | 44 |
| zincir bilinmiyor | 3.641 (%37,746) | 3.608 (%37,576) |
| zincir_kaynak brand / isim_kurali / bilinmiyor | 5.504 / 501 / 3.641 | 5.501 / 493 / 3.608 |
| BİM | 75 | 75 |
| Metro | 20 | 17 |
| Bizim Toptan | 17 | 17 |
| format mahalle market / süpermarket / indirim | 9.247 / 267 / 132 | 9.209 / 262 / 131 |
| nokta_turu magaza / toptan | - | 9.547 / 55 |
| market parquet bayt | 1.664.859 | 1.657.587 |
| pytest (hepsi) | 26 passed | 37 passed (poi testleri 9 -> 12; kalan artış başka ajanların testleri) |

### Komut ve çıktı (Revizyon A ÖNCESİ, geçmiş; betik metinleri değişmedi, çıktıları güncel değil)
Üretim: `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` (ham dosya mevcut, indirme yok). Sayımlar: `python -I <betik>`; betik 1 (scratchpad k4.py; ham places'ten `market_sureci` çağırıp çıkarılanları, güncel market dosyasından sayımları üretir):
```python
import sys, os
sys.path.insert(0, "tools")
import pandas as pd, geopandas as gpd
from poi_cek import market_sureci
h = pd.DataFrame(gpd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"))
_, o = market_sureci(h)
c = pd.DataFrame(o["magaza_disi_kayitlar"])
print("cikarilan magaza disi:", len(c))
print(pd.crosstab(c.zincir, c.zincir_kaynak, margins=True).to_string())
for _, r in c.sort_values(["zincir", "ad"]).iterrows():
    print(f"  {r.zincir} | {r.zincir_kaynak} | {r.ad}")
f = "data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"
m = gpd.read_parquet(f)
print("market satir:", len(m), "| bayt:", os.path.getsize(f))
print(m.nokta_turu.value_counts().to_string())
print(pd.crosstab(m.zincir, m.nokta_turu, margins=True).to_string())
print(m[m.nokta_turu == "toptan"][["ad", "zincir", "zincir_kaynak", "format"]].sort_values("zincir").to_string())
print(m.zincir_kaynak.value_counts().to_string())
print("zincir bilinmiyor:", (m.zincir == "bilinmiyor").sum(), (m.zincir == "bilinmiyor").mean())
print(m.zincir.value_counts().to_string())
print(m.format.value_counts().to_string())
print(pd.crosstab(m.zincir, m.zincir_kaynak, margins=True).to_string())
print("BIM:", (m.zincir == "BİM").sum())
```
Çıktı 1 (aynen):
```
cikarilan magaza disi: 44
zincir_kaynak  bilinmiyor  brand  isim_kurali  All
zincir                                            
A101                    0      0            1    1
Hakmar                  0      0            2    2
Happy Center            0      0            1    1
Metro                   0      0            3    3
Migros                  0      0            1    1
Onur Market             0      3            0    3
bilinmiyor             33      0            0   33
All                    33      3            8   44
  A101 | isim_kurali | A101 Istanbul Avrupa Bolge Mudurlugu
  Hakmar | isim_kurali | Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü
  Hakmar | isim_kurali | Hakmar Mağazacılık Sancaktepe Genel Müdürlüğü
  Happy Center | isim_kurali | Happy Center Online Süpermarket
  Metro | isim_kurali | Metro Grosmarket Genel Merkez
  Metro | isim_kurali | Metro Group Int. GMBH
  Metro | isim_kurali | Metro Marketing
  Migros | isim_kurali | Migros Sanalmarket
  Onur Market | brand | Onur Group
  Onur Market | brand | Onur Group
  Onur Market | brand | Onur Group
  bilinmiyor | bilinmiyor | Adanur Group
  bilinmiyor | bilinmiyor | Al-Os Kervan Group Market
  bilinmiyor | bilinmiyor | Altıparmak Gıda Lojistik
  bilinmiyor | bilinmiyor | Aydınlı Group Marketleri
  bilinmiyor | bilinmiyor | Depo Market
  bilinmiyor | bilinmiyor | Depo Market
  bilinmiyor | bilinmiyor | Dogus Group
  bilinmiyor | bilinmiyor | Elvan Group
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Ertugrul Yıkım Lojistik
  bilinmiyor | bilinmiyor | Etik Market Genel Merkez
  bilinmiyor | bilinmiyor | Gaziosmanpasa Depo A101 Yassi Oren
  bilinmiyor | bilinmiyor | Gökkuşağı Ofis
  bilinmiyor | bilinmiyor | Hadımköy Onur Market Depo
  bilinmiyor | bilinmiyor | Herbalife Türkiye - Genel Müdürlük
  bilinmiyor | bilinmiyor | Istanbul Torku Panogra Anadolu Bolge Depo
  bilinmiyor | bilinmiyor | Migros Genel Mudurluk
  bilinmiyor | bilinmiyor | Mily Espresso Genel Merkez
  bilinmiyor | bilinmiyor | Nasri Market Online
  bilinmiyor | bilinmiyor | Onur Group
  bilinmiyor | bilinmiyor | Onur Group Finanskent
  bilinmiyor | bilinmiyor | Onur Group Finanskent
  bilinmiyor | bilinmiyor | Rammar Genel Mudurluk
  bilinmiyor | bilinmiyor | Sarıyer Sanal Market
  bilinmiyor | bilinmiyor | Sevmiş Group Market 1
  bilinmiyor | bilinmiyor | Sofra Compass Group Türkiye
  bilinmiyor | bilinmiyor | Süt Depo
  bilinmiyor | bilinmiyor | Uyum Genel Müdürlük
  bilinmiyor | bilinmiyor | Yılmazlar Group Marketleri
  bilinmiyor | bilinmiyor | lojistik destek merkezi yemekhanesi
  bilinmiyor | bilinmiyor | skyend global marketing
  bilinmiyor | bilinmiyor | Çil Group
  bilinmiyor | bilinmiyor | İkiel Lojistik
market satir: 9602 | bayt: 1657587
nokta_turu
magaza    9547
toptan      55
nokta_turu    magaza  toptan   All
zincir                            
A101            2395       0  2395
Bizim Toptan       2      15    17
BİM               75       0    75
CarrefourSA      332       0   332
Ekomini          183       0   183
File              47       0    47
Hakmar            27       1    28
Happy Center      97       0    97
Kim Market        11       0    11
Macrocenter       80       0    80
Metro              7      10    17
Migros           611       2   613
Onur Market       59       0    59
bilinmiyor      3581      27  3608
ŞOK             2040       0  2040
All             9547      55  9602
                                                                 ad        zincir zincir_kaynak          format
5096                                                   Bizim Toptan  Bizim Toptan         brand     süpermarket
25959                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
78078                                                  Bizim Toptan  Bizim Toptan         brand     süpermarket
139743                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
142139                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
166820                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
197935                           Bizim Toptan Satiş Mağazalari A.ş.  Bizim Toptan         brand     süpermarket
282411                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
285287                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325461                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
325479                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
388407                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
389928               Bizim Toptan Satış Mağazaları Küçükyalı Şubesi  Bizim Toptan   isim_kurali  mahalle market
409550                                                 Bizim Toptan  Bizim Toptan         brand     süpermarket
424706                                                 Bizim Toptan  Bizim Toptan         brand  mahalle market
337112              Hakmar Toptan Fiyatına Perakende Satış Mağazası        Hakmar   isim_kurali  mahalle market
65299                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
96014                                            METRO Cash & Carry         Metro   isim_kurali     süpermarket
321076                                        Metro Toptancı Market         Metro   isim_kurali     süpermarket
321077                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
327180                                    Metro Cash & Carry Market         Metro   isim_kurali  mahalle market
355373                                           METRO Cash & Carry         Metro   isim_kurali  mahalle market
355378                                           Metro Gross Market         Metro   isim_kurali  mahalle market
396971                                             Metro Cash&Carry         Metro   isim_kurali  mahalle market
404305                                           Metro Gross Market         Metro   isim_kurali  mahalle market
419047                                           METRO Cash & Carry         Metro   isim_kurali     süpermarket
20771                                           Migros Kıraç Toptan        Migros   isim_kurali  mahalle market
418617                                                Migros Toptan        Migros   isim_kurali  mahalle market
9838                                     Gezer Avcilar Toptan Satis    bilinmiyor    bilinmiyor         indirim
10595                                              Içel Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
47551              Özgür ticaret   toptan  sebze meyve  alım satım.    bilinmiyor    bilinmiyor  mahalle market
49519                                            Aklar Cash & Carry    bilinmiyor    bilinmiyor  mahalle market
53943                               Merkez Yufka Toptan Ve Prekende    bilinmiyor    bilinmiyor  mahalle market
63923                                    Ozan Kuruyemiş Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
73091                                          Yarar Cash and Carry    bilinmiyor    bilinmiyor  mahalle market
92462                             Güngören Ticaret Toptan Perakende    bilinmiyor    bilinmiyor  mahalle market
98351                                             Anpa Gross Market    bilinmiyor    bilinmiyor  mahalle market
112396                                          Kar Et Tavuk Toptan    bilinmiyor    bilinmiyor  mahalle market
112749  Hasat 'tan Kuruyemis Yas Yemis Toptan Alış Satış Hizmetleri    bilinmiyor    bilinmiyor  mahalle market
118561                                    Toptan ve perakende satış    bilinmiyor    bilinmiyor  mahalle market
129753                                            Denge gıda toptan    bilinmiyor    bilinmiyor  mahalle market
167786                                            Ecem Gross Market    bilinmiyor    bilinmiyor  mahalle market
201583  Atabağ Çiftliği Ezine Peynircilik Toptan Ve Perakende Satış    bilinmiyor    bilinmiyor  mahalle market
207748                                              Toptan.midyecim    bilinmiyor    bilinmiyor  mahalle market
207907                                                  Emek Toptan    bilinmiyor    bilinmiyor  mahalle market
237930                                          Serenli Toptan Gıda    bilinmiyor    bilinmiyor         indirim
252426                                         Organik gross market    bilinmiyor    bilinmiyor  mahalle market
272005                   Oskaylar Gida Toptan ve Perakende Magazasi    bilinmiyor    bilinmiyor  mahalle market
309864                                        Kardeşler Toptan Gıda    bilinmiyor    bilinmiyor  mahalle market
310308                               Berka Gross Toptan & Perakende    bilinmiyor    bilinmiyor  mahalle market
315557                                      Zırhlıoğlu Toptan Satış    bilinmiyor    bilinmiyor  mahalle market
350946                                           Ünalan Toptan Gida    bilinmiyor    bilinmiyor  mahalle market
383726                                      Altınbaşak Helal Toptan    bilinmiyor    bilinmiyor  mahalle market
390888                          Apaks Toptan Gıda Temizlik Kozmetik    bilinmiyor    bilinmiyor  mahalle market
431314              Bereket Toptan Gida Ve OtomatİV San TİC Ltd ŞTİ    bilinmiyor    bilinmiyor  mahalle market
zincir_kaynak
brand          5501
bilinmiyor     3608
isim_kurali     493
zincir bilinmiyor: 3608 0.3757550510310352
zincir
bilinmiyor      3608
A101            2395
ŞOK             2040
Migros           613
CarrefourSA      332
Ekomini          183
Happy Center      97
Macrocenter       80
BİM               75
Onur Market       59
File              47
Hakmar            28
Bizim Toptan      17
Metro             17
Kim Market        11
format
mahalle market    9209
süpermarket        262
indirim            131
zincir_kaynak  bilinmiyor  brand  isim_kurali   All
zincir                                             
A101                    0   2341           54  2395
Bizim Toptan            0     16            1    17
BİM                     0      1           74    75
CarrefourSA             0    149          183   332
Ekomini                 0    153           30   183
File                    0     25           22    47
Hakmar                  0     15           13    28
Happy Center            0     89            8    97
Kim Market              0      7            4    11
Macrocenter             0     79            1    80
Metro                   0      2           15    17
Migros                  0    559           54   613
Onur Market             0     50            9    59
bilinmiyor           3608      0            0  3608
ŞOK                     0   2015           25  2040
All                  3608   5501          493  9602
BIM: 75
```
Betik 2 (k5.py; uç durumlar ve ifade başına çıkarılan sayısı):
```python
import sys
sys.path.insert(0, "tools")
import pandas as pd, geopandas as gpd
from poi_cek import market_sureci, normalize_isim, MAGAZA_DISI_IFADELER
m = gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
print("Bizim Toptan nokta_turu:", m[m.zincir == "Bizim Toptan"].nokta_turu.value_counts().to_dict())
print("Bizim Toptan magaza adlari:", m[(m.zincir == "Bizim Toptan") & (m.nokta_turu == "magaza")].ad.tolist())
print("Hakmar toptan:", m[(m.zincir == "Hakmar") & (m.nokta_turu == "toptan")].ad.tolist())
h = pd.DataFrame(gpd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet"))
_, o = market_sureci(h)
c = pd.DataFrame(o["magaza_disi_kayitlar"])
n = c.ad.map(normalize_isim)
for k in MAGAZA_DISI_IFADELER:
    print(f"ifade '{k}': cikarilan {(' '+n+' ').str.contains(' '+k+' ', regex=False).sum()}")
print("kayit basina ilk eslesme degil; bir kayit birden fazla ifade icerebilir")
```
Çıktı 2 (aynen):
```
Bizim Toptan nokta_turu: {'toptan': 15, 'magaza': 2}
Bizim Toptan magaza adlari: ['BİLGİ Bankasi', 'Bizim Gross - Ümraniye Şubesi']
Hakmar toptan: ['Hakmar Toptan Fiyatına Perakende Satış Mağazası']
ifade 'genel mudurluk': cikarilan 4
ifade 'genel merkez': cikarilan 3
ifade 'bolge mudurlugu': cikarilan 2
ifade 'mudurlugu': cikarilan 3
ifade 'merkez ofis': cikarilan 0
ifade 'ofis': cikarilan 1
ifade 'marketing': cikarilan 2
ifade 'group': cikarilan 16
ifade 'gmbh': cikarilan 1
ifade 'online': cikarilan 2
ifade 'sanal market': cikarilan 1
ifade 'sanalmarket': cikarilan 1
ifade 'dagitim merkezi': cikarilan 0
ifade 'depo': cikarilan 6
ifade 'lojistik': cikarilan 5
kayit basina ilk eslesme degil; bir kayit birden fazla ifade icerebilir
```

### Kullanıcıya bakılacaklar (kuralı değiştirmeden gösterilen uç durumlar)
1. "Hakmar Toptan Fiyatına Perakende Satış Mağazası" (1 kayıt) adı gereği nokta_turu = "toptan" aldı, ama adı perakende satış mağazası diyor. Aynı biçimde isim kuralından toptan olanlar arasında perakende de satan bağımsız işletmeler var (örn. "Toptan ve perakende satış", "Güngören Ticaret Toptan Perakende", "Oskaylar Gıda Toptan ve Perakende Magazasi").
2. "Bizim Toptan" zincirinin 17 kaydının 15'i toptan, 2'si "magaza": "BİLGİ Bankasi" (brand Bizim Toptan olan, kaynaktaki tuhaf bir ad) ve "Bizim Gross - Ümraniye Şubesi" ("gross" tek başına listede yok, "gross market" var). Yani zincirin tüm kayıtları değil, 15/17'si toptan sayılıyor. Toptan nokta sayısı toplamı 55: Bizim Toptan 15, Metro 10, Migros 2, Hakmar 1, zincir bilinmiyor 27.
3. (Revizyon A ile giderildi) Revizyon A öncesi "group" 16 ve "depo" 6 kaydı çıkarıyordu ve bunların bir kısmı gerçek market gibiydi (Aydınlı/Yılmazlar Group Marketleri, Depo Market vb.); iki ifade listeden çıkarıldı. Kalan risk: "Etik Market Genel Merkez", "Sarıyer Sanal Market" gibi adlar listede kaldı ve çıkarılıyor; bunların gerçekten mağaza dışı olup olmadığı elle doğrulanmadı.
4. [GEÇMİŞ, Revizyon A öncesi: 44 kayıt = 33 bilinmiyor + 8 isim kuralı + 3 brand (Onur Market)] Güncel: 31 kayıt = 21 bilinmiyor + 8 isim kuralı + 2 brand (Hakmar, Migros); bkz. EN GÜNCEL bölüm. Metro 3 isim-kuralı kaydını kaybetti (güncelde de 3).

### Bilinmeyenler (Değişiklik 2'ye özgü; GEÇMİŞ sayılar, güncel Bilinmeyenler en alttaki "Bilinmeyenler" bölümüdür)
- Anahtar kelime listesinin kapsamı sınırlı: listede olmayan mağaza dışı adlar (örn. "genel mudurlugu" dışındaki yazımlar, "yönetim", "idari", "kariyer", "iletişim", "ofisi") hâlâ markette kalmış olabilir; taranmadı. [Revizyon A ile "group"/"depo" listeden çıkarıldı; artık tersi risk: mağaza olmayan 11 "group"/"depo" kaydı (5 açık + 6 belirsiz) markette kalıyor, sayı+kod+çıktı EN GÜNCEL bölüm A'da.]
- `nokta_turu` yalnızca ad üzerinden; "gross" tek başına veya "toptan" geçmeyen toptan noktalar "magaza" kalır. Toptan noktalar market kümesinde ve format sütununda "mahalle market / süpermarket / indirim" etiketi taşıyor (format yalnızca kategoriden).
- Sonraki H3 tablosunda `market_toplam` toptan noktaları da içerecektir (nokta_turu = toptan, 55 kayıt). Ayrı sütun (örn. yalnızca magaza) gerekirse tools/h3_indirge.py'de araç değişikliği gerekir; ben dokunmadım.
- Rapordaki "Bilinmeyenler" bölümünün diğer maddeleri (kapalı çıkarımı etkisiz, kırpma kenarı, lisans, döngüsellik) geçerli.

## Geçmiş: Değişiklik 1 (kullanıcı kararları, tasks/faz1-araclar-degisiklik1.md; kurallar geçerli, sayılar Değişiklik 2 öncesi)
Not: bu bölüm Değişiklik 2 ile kısmen aşıldı. Buradaki KURALLAR (zincir/isim kuralı, format, kategori listesi) geçerlidir; SAYILAR ve market satır sayısı (9.646) Değişiklik 2 öncesidir.

### Kurallar
1. Zincir: brand alanı DOLUYSA yalnızca brand (tabloda yoksa "bilinmiyor"; isim kuralı uygulanmaz, örn. A101İletisim, Migros Sanal Market, Migros Bayrampaşa Dağıtım Merkezi "bilinmiyor" kalır). brand BOŞSA açık isim kuralı: ad normalize edilir (küçük harf, Türkçe karakter -> ASCII, noktalama -> boşluk, fazla boşluk tek); normalize ad bir takma adla tam kelime sınırında BAŞLIYORSA (ad takma adla biter veya takma addan sonra boşluk gelir) o zincir atanır. "Bimar Ltd" eşleşmez, "Yeni A101" eşleşmez (başlamıyor). Kural tablodaki TÜM zincirlere eşit uygulanır.
2. `zincir_kaynak` sütunu: brand | isim_kurali | bilinmiyor. `zincir` iki kaynağın birleşimidir.
3. İsim kuralı takma ad listesi (betikte sabit `ZINCIR_ADLARI`, normalize biçim -> zincir): bim, bim turkiye -> BİM; a101 -> A101; sok, sok marketler -> ŞOK; migros, migros turkiye -> Migros; macrocenter -> Macrocenter; carrefoursa, gurme carrefoursa, carrefour -> CarrefourSA; ekomini -> Ekomini; happy center -> Happy Center; onur market, onur hipermarketleri -> Onur Market; file, file marketleri -> File; hakmar, hakmar express -> Hakmar; kim market -> Kim Market; bizim toptan -> Bizim Toptan; metro, metro turkiye, metro market -> Metro. (Brand eşlemesiyle aynı tablo.)
4. Format kuralı değişmedi (yalnızca taxonomy.primary). superstore -> "süpermarket" (eski "süperstore"). Format tablosu: discount_store -> indirim; supermarket, superstore -> süpermarket; convenience_store, grocery_store -> mahalle market; diğer -> bilinmiyor.
5. Market kategori listesi değişmedi: grocery_store, convenience_store, discount_store, superstore (supermarket şemada tutulur).
6. `_deneme.parquet` kullanıcı onayıyla yönetici tarafından silindi (`ls data/ham/overture` yalnızca places ve marketler dosyalarını gösteriyor; aşağıda).

### Eski -> yeni sayılar (market 9.646 sabit; ham places dosyası yeniden indirilmedi, mevcut dosyadan üretildi)
| Ölçü | Eski | Yeni |
|---|---|---|
| zincir bilinmiyor | 4.142 (%42,940) | 3.641 (%37,746) |
| zincir_kaynak brand | (sütun yoktu; 5.504 zincirli) | 5.504 |
| zincir_kaynak isim_kurali | - | 501 |
| BİM | 1 | 75 (1 brand + 74 isim kuralı) |
| format süpermarket | (süperstore 267) | 267 |
| format mahalle market / indirim | 9.247 / 132 | 9.247 / 132 |
| market parquet bayt | 1.661.777 | 1.664.859 |

### Komut ve çıktı
Komutlar: `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` (mevcut ham dosyadan market parquet'i yeniden üretildi), sonra `python -I <betik>`; betik (seed sabit: random_state=42):
```python
import pandas as pd, geopandas as gpd
m = gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
print("market:", len(m), "| bayt:", __import__("os").path.getsize("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet"))
print(m.zincir_kaynak.value_counts().to_string())
print("zincir bilinmiyor:", (m.zincir == "bilinmiyor").sum(), (m.zincir == "bilinmiyor").mean())
print(m.zincir.value_counts().to_string())
print(pd.crosstab(m.zincir, m.zincir_kaynak, margins=True).to_string())
print(m.format.value_counts().to_string())
print(pd.crosstab(m.zincir, m.format, margins=True).to_string())
r = m[m.zincir_kaynak == "isim_kurali"]
for z, g in r.groupby("zincir"):
    print(z, len(g), g.ad.sample(min(5, len(g)), random_state=42).tolist())
```
Çıktı (aynen):
```
market: 9646 | bayt: 1664859
zincir_kaynak
brand          5504
bilinmiyor     3641
isim_kurali     501
zincir bilinmiyor: 3641 0.37746216048102843
zincir
bilinmiyor      3641
A101            2396
ŞOK             2040
Migros           614
CarrefourSA      332
Ekomini          183
Happy Center      98
Macrocenter       80
BİM               75
Onur Market       62
File              47
Hakmar            30
Metro             20
Bizim Toptan      17
Kim Market        11
zincir_kaynak  bilinmiyor  brand  isim_kurali   All
zincir                                             
A101                    0   2341           55  2396
Bizim Toptan            0     16            1    17
BİM                     0      1           74    75
CarrefourSA             0    149          183   332
Ekomini                 0    153           30   183
File                    0     25           22    47
Hakmar                  0     15           15    30
Happy Center            0     89            9    98
Kim Market              0      7            4    11
Macrocenter             0     79            1    80
Metro                   0      2           18    20
Migros                  0    559           55   614
Onur Market             0     53            9    62
bilinmiyor           3641      0            0  3641
ŞOK                     0   2015           25  2040
All                  3641   5504          501  9646
format
mahalle market    9247
süpermarket        267
indirim            132
format        indirim  mahalle market  süpermarket   All
zincir                                                  
A101                0            2394            2  2396
Bizim Toptan        0               4           13    17
BİM                 0              73            2    75
CarrefourSA         0             329            3   332
Ekomini             0             183            0   183
File                0              42            5    47
Hakmar              2              28            0    30
Happy Center        0              95            3    98
Kim Market          0              11            0    11
Macrocenter         0              80            0    80
Metro               0              15            5    20
Migros              0             611            3   614
Onur Market         0              60            2    62
bilinmiyor        130            3283          228  3641
ŞOK                 0            2039            1  2040
All               132            9247          267  9646
A101 55 ['A101', 'A101', 'A101', 'A101', 'A101']
Bizim Toptan 1 ['Bizim Toptan Satış Mağazaları Küçükyalı Şubesi']
BİM 74 ['Bim', 'BİM', 'BIM', 'Bim', 'BIM']
CarrefourSA 183 ['CarrefourSA Mini', 'CarrefourSA', 'CarrefourSA Süper', 'CarrefourSA Hiper', 'CarrefourSA']
Ekomini 30 ['Ekomini', 'Ekomini', 'Ekomini TEKEL Market', 'Ekomini', 'Ekomini']
File 22 ['File Market', 'File Market', 'File Market', 'File', 'File Market']
Hakmar 15 ['Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü', 'Hakmar', 'Hakmar Yeniçeşme', 'Hakmar', 'Hakmar Velibaba']
Happy Center 9 ['Happy Center', 'Happy Center Beylikdüzü', 'happy center Yesilpinar', 'Happy Center Online Süpermarket', 'Happy Center']
Kim Market 4 ['Kim Market', 'Kim Market', 'Kim Market Esenyurt', 'Kim Market']
Macrocenter 1 ['Macrocenter Kanyon']
Metro 18 ['Metro Grosmarket Genel Merkez', 'METRO Cash & Carry', 'METRO Cash & Carry', 'Metro Marketing', 'Metro']
Migros 55 ['Migros', 'Migros Kıraç Toptan', 'Migros', 'MİGROS jet (istanbul Caddesi)', 'Migros']
Onur Market 9 ['Onur Market & Kuruyemiş', 'Onur Hipermarketleri Boğazköy', 'Onur Market Bomonti', 'Onur Market', 'Onur Market & Kuruyemiş']
ŞOK 25 ['Şok Market', 'Şok Market', 'Şok Market Tüyap', 'Şok Market', 'Şok Market']
```
`ls data/ham/overture` çıktısı: marketler_istanbul_bbox_2026-11-18.parquet, places_istanbul_bbox_2026-11-18.parquet.

Gözlem (yalnızca ölçülen): isim kuralı 501 kayda zincir atadı; en çok CarrefourSA 183, BİM 74, A101 55, Migros 55. Örneklerde kuralın tam kelime sınırıyla eşleştirdiği ama zincirin kendisi olmayabilecek adlar görülüyor: "Metro Marketing", "Metro Grosmarket Genel Merkez", "Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü", "Migros Kıraç Toptan". Bunlar elle kontrol edilmeli.

## Geçmiş: Düzeltme 1 (değerlendirici RED tur 1; Değişiklik 1 öncesi durum, sayılar GÜNCEL DEĞİL)
Değiştirilenler:
1. tools/poi_cek.py zincir tablosuna brand alanı normalizasyonu olarak eklendi: "bim turkiye" -> BİM, "metro turkiye" ve "metro market" -> Metro. Bunlar brand.names.primary değerleridir, işletme adından çıkarım değildir. tests/test_poi_cek.py içine `test_bim_ve_metro_turkiye_brand_esleme` eklendi.
2. Betik yeniden çalıştırıldı (ham dosya mevcut, yeniden indirilmedi), market parquet'i güncellendi.
3. Rapordaki üç yanlış BİM ifadesi düzeltildi. Doğru durum: adı BİM ile başlayan 73 market kaydından 1'inde brand dolu ("BİM Türkiye"); 72'sinde brand boş ve tahmin yasağı gereği "bilinmiyor".
4. Kırpma kenar kuralı, lisans eksikleri ve komut+çıktılar eklendi.

Eski -> yeni sayılar (market 9.646 sabit):
| Ölçü | Eski | Yeni |
|---|---|---|
| zincir bilinmiyor | 4.145 (%42,971) | 4.142 (%42,940) |
| BİM | (satır yok) | 1 |
| Metro | (satır yok) | 2 |
| brand dolu ama tabloda yok | 233 | 230 |
| brand boş | 3.912 | 3.912 |
| format sayımı | 9247 / 267 / 132 | değişmedi |
| pytest | 22 passed | 24 passed (+1 BİM/Metro testim; +1 tests/test_h3_indirge.py'de başka ajanın eklediği, şimdi 9 test) |
Beklenti (BİM 1, bilinmiyor 4.142) ile birebir uyuştu.

O günkü bekleyen kararlar (sonradan karara bağlandı, bkz. Değişiklik 1): superstore eşlemesi -> kullanıcı "süpermarket" dedi; market kategori listesi -> kullanıcı kararıyla değişmedi; tabloda olmayan brand değerleri (A101İletisim 10, Migros Sanal Market 4, Migros Bayrampaşa Dağıtım Merkezi 1) -> brand dolu olduğu için "bilinmiyor" kalır; _deneme.parquet -> silindi.

## Durum
Betikler yazıldı, birim testleri geçti, gerçek bbox için veri indirildi. Bu bir durum bildirimidir; kabul/ret kararı değerlendirici ve kullanıcıya aittir.

## Girdi
- Görev: tasks/faz1-araclar.md. bbox (batı güney doğu kuzey): 28.5 40.8 29.5 41.3.
- Nüfus: WorldPop Global2 R2025A v1, yıl 2025, constrained, 100 m, Türkiye. URL: https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/2025/TUR/v1/100m/constrained/tur_pop_2025_CN_100m_R2025A_v1.tif
- POI: Overture Maps Places, sürüm 2026-11-18.0 (paketin `core.record_batch_reader(..., release="2026-11-18.0")` çağrısıyla sürüm sabitlendi).

## Çıktı
- tools/nufus_cek.py, tools/poi_cek.py
- tests/test_nufus_cek.py (4 test), tests/test_poi_cek.py (18 test)
- data/ham/worldpop/tur_pop_2025_CN_100m_R2025A_v1.tif (77.387.739 bayt, tüm Türkiye)
- data/ham/worldpop/tur_pop_2025_100m_istanbul_bbox.tif (1.006.989 bayt)
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (74.306.437 bayt, 432.226 satır; siyasi kategorili 460 kayıt (Değişiklik 3) ve adı parti teşkilatı olan 25 kayıt (Değişiklik 4) çıkarılıp dosya yerinde yeniden yazıldı; ham 74.463.837 bayt / 432.711 satır)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet (1.660.183 bayt, 9.615 satır; Düzeltme 1 sonrası güncel. Geçmiş: Revizyon A 1.660.529 / 9.623; öncesi 1.657.587 / 9.602; Değişiklik 1 sonrası 1.664.859; ilk teslim 1.661.777)
- data/KUNYE.md: iki kaynak satırı (Overture satırı güncel sayılarla ve "siyasi kategoriler çıkarıldı" notuyla güncellendi; başlık "Faz 1")
- _deneme.parquet: şema keşfi için indirdiğim geçici kopya idi; kullanıcı onayıyla yönetici tarafından silindi.

## Ne yapıldı
1. `overturemaps` 2.1.1 API'si incelendi; `--release` destekleniyor. Şemada `categories` yok; `basic_category`, `taxonomy`, `brand`, `operating_status` var.
2. Kategori değer sayımları (ham veriden) incelendi. `taxonomy.primary` içinde "supermarket" değeri bu bbox/sürümde YOK. Bulunan market ilişkili değerler: grocery_store, convenience_store, discount_store, superstore.
3. Betikler ve testler yazıldı; ağ çağrıları ayrı fonksiyonlarda (`indir`, `indir_ham`).
4. Testler geçti, sonra betikler gerçek bbox ile çalıştırıldı (komutlar aşağıda).

### Market süzgeci (betikte sabit liste `MARKET_KATEGORILERI`, alan taxonomy.primary)
supermarket (veride yok, şema için tutuldu), grocery_store, convenience_store, discount_store, superstore.
Kapsam dışı bırakılanlar (bilinçli): warehouse_club_store (1569 kayıt), department_store, butcher_shop, organic_grocery_store, produce_store, health_food_store, farmers_market vb. Bu seçim bir yargıdır; değerlendirici/kullanıcı onaylamalı.
Çıkarım: operating_status = permanently_closed.

### Zincir eşleme tablosu (brand.names.primary normalize edilmiş veya brand.wikidata; aynı tablo brand boşken isim kuralının takma ad listesidir)
Normalize: küçük harf, Türkçe karakter/aksan sadeleştirme.
| brand.names.primary (normalize) | zincir |
|---|---|
| bim, bim turkiye | BİM |
| a101 | A101 |
| sok, sok marketler | ŞOK |
| migros, migros turkiye | Migros |
| macrocenter | Macrocenter |
| carrefoursa, gurme carrefoursa, carrefour | CarrefourSA |
| ekomini | Ekomini |
| happy center | Happy Center |
| onur market, onur hipermarketleri | Onur Market |
| file, file marketleri | File |
| hakmar, hakmar express | Hakmar |
| kim market | Kim Market |
| bizim toptan | Bizim Toptan |
| metro, metro turkiye, metro market | Metro |

Wikidata (yalnızca veride brand alanında görülenler): Q6034496 → A101, Q19613992 → ŞOK, Q1754510 → Migros.
Güncel kural (Değişiklik 1): brand DOLUYSA yalnızca brand kullanılır (tabloda yoksa "bilinmiyor"; ad kullanılmaz). brand BOŞSA işletme adı (names.primary) açık isim kuralıyla (normalize ad, tablodaki bir takma adla tam kelime sınırında başlıyorsa) değerlendirilir ve `zincir_kaynak` = isim_kurali olur; eşleşmezse "bilinmiyor". Kuralın ayrıntısı ve örnekleri "Değişiklik 1" bölümündedir.
Not: "Ekomini", "Macrocenter", "Happy Center" vb. bağlı oldukları üst şirketlere birleştirilmedi (bu bilgi veride yok; tahmin olurdu). "Migros Sanal Market" (4 kayıt) tabloda olmadığı için "bilinmiyor" kaldı. Market kümesinde brand alanı "BİM Türkiye" olan 1 kayıt var (Düzeltme 1 ile BİM etiketi aldı).

### Format eşleme tablosu (yalnızca taxonomy.primary; güncel)
| taxonomy.primary | format |
|---|---|
| discount_store | indirim |
| supermarket | süpermarket |
| convenience_store | mahalle market |
| grocery_store | mahalle market |
| superstore | süpermarket (kullanıcı kararı, 2026-11-28; eski etiket süperstore) |
| diğer | bilinmiyor |

## Doğrulama

### pytest
Komut: `python -m pytest -q` (Değişiklik 4 sonrası, gerçek çıktı, düzenlenmedi)
```
...............................................                          [100%]
47 passed in 2.70s
```
Poi testleri ayrıca: `python -m pytest tests/test_poi_cek.py -q`
```
..................                                                       [100%]
18 passed in 0.92s
```
Toplam test sayısı diğer ajanların dosyalarını da içerir (h3, viirs vb.; ben yazmadım); kendi dosyalarım tests/test_nufus_cek.py (4) ve tests/test_poi_cek.py (18). Testler sentetik girdilerle yalnızca mantığı sınar.

### Nüfus
Komut: `python tools/nufus_cek.py --bbox 28.5 40.8 29.5 41.3 --yil 2025`
```
boyut_satir_sutun: [600, 1200]   hucre_toplam: 720000
nodata_disi_hucre: 262345        nodata_degeri: -99999.0
toplam_nufus: 16423820.922176229
min: 0.0   maks: 506.16400146484375   negatif_hucre: 0
```
Toplam, nodata (-99999) hariç hücre değerlerinin toplamıdır. 100 m dosyası BM toplamına göre DÜZELTİLMEMİŞTİR. Tam Türkiye dosyası 77.387.739 bayt (görevde ≈73.8 MB denmişti; 73.8 MiB'a denk).

### POI (ham sayılar GEÇMİŞ: places 432.711 siyasi süzgeç öncesi, güncel 432.226; kapalı çıkarımı geçerli; zincir ve format sayımları GEÇMİŞ, güncel sayılar yukarıdaki "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümünde)
Komut: `python tools/poi_cek.py --bbox 28.5 40.8 29.5 41.3` (≈26 sn). Dosyalar çalıştırma sonrası sürüm son ekindeki ".0" atılacak şekilde yeniden adlandırıldı (`mv`); sonra betik değiştirilip tekrar çalıştırıldı (ham dosya varsa yeniden indirmez), aynı sayılar çıktı.
```
toplam_poi: 432711
market_kategorili_kayit: 9646
kapali_diye_cikarilan: 0
market_poi: 9646
zincir_bilinmiyor_oran: 0.42940078789135394   (4142 / 9646)  [GEÇMİŞ: Düzeltme 1 sonrası, isim kuralı öncesi; güncel 3641 / 9646 = 0.37746]
format_bilinmiyor_oran: 0.0
```
Koordinat aralığı (market): lon 28.5028–29.4961, lat 40.8001–41.2709; boş geometri 0. confidence: ortalama 0.758, min 0.037, maks 0.9995.

Kapalı çıkarımı: `permanently_closed` ham veride toplam 4 kayıt, hiçbiri market kategorisinde; bu yüzden çıkarılan = 0. operating_status dağılımı (ham): boş 431800, open 886, temporarily_closed 21, permanently_closed 4. Market kategorili 9646 kaydın HEPSİNDE operating_status boş. Yani "kapalı değil" bilgisi kaynakta fiilen yok; 0 çıkarım, kapalı market olmadığı anlamına gelmez.

GEÇMİŞ (Değişiklik 1 öncesi, kullanmayın; güncel sayım "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümünde, Çıktı k4.py): zincir sayımı (market, 9646):
| zincir | sayı |
|---|---|
| bilinmiyor | 4142 |
| A101 | 2341 |
| ŞOK | 2015 |
| Migros | 559 |
| Ekomini | 153 |
| CarrefourSA | 149 |
| Happy Center | 89 |
| Macrocenter | 79 |
| Onur Market | 53 |
| File | 25 |
| Bizim Toptan | 16 |
| Hakmar | 15 |
| Kim Market | 7 |
| Metro | 2 |
| BİM | 1 |

GEÇMİŞ format sayımı (güncelde süperstore yerine süpermarket 267):
| format | sayı |
|---|---|
| mahalle market | 9247 |
| süperstore (şimdi süpermarket) | 267 |
| indirim | 132 |
| bilinmiyor | 0 |

taxonomy.primary sayımı: grocery_store 8023, convenience_store 1224, superstore 267, discount_store 132.

"bilinmiyor" zincirin ayrışması, BİM kayıtları ve zincir x format çapraz tablosu (GEÇMİŞ: Düzeltme 1 sonrası, isim kuralı öncesi; sayılar güncel değil, yalnızca lisans satırları ve brand-boş/dolu ayrışması izlenebilirlik için duruyor). Komut: `python -I <betik>` (betik metni aşağıda):
```python
import sys; sys.path.insert(0,"tools")
import pandas as pd, geopandas as gpd
m=gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
u=m[m.zincir=="bilinmiyor"]
print("bilinmiyor toplam:",len(u),"| brand_ad bos:",u.brand_ad.isna().sum(),"| brand_ad dolu ama tabloda yok:",u.brand_ad.notna().sum())
print("brand_ad bos ama brand_wikidata dolu:",(u.brand_ad.isna()&u.brand_wikidata.notna()).sum())
b=m[m.ad.fillna("").str.match(r"^(?:BİM|BIM|Bim)")]
print("adi BIM ile baslayan:",len(b),"| brand dolu:",b.brand_ad.notna().sum(),"| zincir dagilimi:",b.zincir.value_counts().to_dict())
print(b[b.brand_ad.notna()][["ad","brand_ad","zincir"]].to_string())
print(pd.crosstab(m.zincir,m.format,margins=True).to_string())
for k in ["A101İletisim","Migros Sanal Market","Migros Bayrampaşa Dağıtım Merkezi"]:
    print(k,(u.brand_ad==k).sum())
print(u.brand_ad.value_counts().head(10).to_string())
h=pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet",columns=["id","sources"])
def ds(s): return sorted({(x["dataset"],x["license"]) for x in s}) if s is not None else []
hm=h[h.id.isin(m.id)]
from collections import Counter
c=Counter(); 
for s in hm.sources:
    for x in s: c[(x["dataset"],x["license"])]+=1
print("market sources (kayit-bazli, property satirlari dahil):",dict(c))
c1=Counter(); 
for s in hm.sources:
    c1[tuple(sorted({(x["dataset"],x["license"]) for x in s}))]+=1
print("market, kaydin kaynak kumesi:",dict(c1))
c2=Counter()
for s in h.sources:
    for d_ in {(x["dataset"],x["license"]) for x in s}: c2[d_]+=1
print("ham places, kaynak/lisans icin kayit sayisi:",dict(c2))
```
Çıktı:
```
bilinmiyor toplam: 4142 | brand_ad bos: 3912 | brand_ad dolu ama tabloda yok: 230
brand_ad bos ama brand_wikidata dolu: 0
adi BIM ile baslayan: 73 | brand dolu: 1 | zincir dagilimi: {'bilinmiyor': 72, 'BİM': 1}
                ad     brand_ad zincir
65884  BİM Türkiye  BİM Türkiye    BİM
format        indirim  mahalle market  süperstore   All
zincir
A101                0            2341           0  2341
Bizim Toptan        0               3          13    16
BİM                 0               1           0     1
CarrefourSA         0             149           0   149
Ekomini             0             153           0   153
File                0              25           0    25
Hakmar              1              14           0    15
Happy Center        0              88           1    89
Kim Market          0               7           0     7
Macrocenter         0              79           0    79
Metro               0               2           0     2
Migros              0             558           1   559
Onur Market         0              53           0    53
bilinmiyor        131            3759         252  4142
ŞOK                 0            2015           0  2015
All               132            9247         267  9646
A101İletisim 10
Migros Sanal Market 4
Migros Bayrampaşa Dağıtım Merkezi 1
(brand_ad value_counts ilk 10, market sources ve ham sources satırları da aynı çıktıda; lisans bölümünde kullanıldı)
```
Yorum (GEÇMİŞ, isim kuralı öncesi; güncel durumda BİM 75 = 1 brand + 74 isim kuralı): adı BİM ile başlayan 73 market kaydından 1'inde brand dolu ("BİM Türkiye", BİM etiketi aldı); 72'sinde brand boş, "bilinmiyor". Format yalnızca kategoriden geldiği için çapraz tablodan zincir-format bağı çıkmaz (örn. Bizim Toptan 3 mahalle market + 13 süperstore [güncel etiket: süpermarket]). Tabloda olmayan ama zincir adı içeren brand'ler (A101İletisim 10, Migros Sanal Market 4, Migros Bayrampaşa Dağıtım Merkezi 1) eşlenmedi; karar kullanıcıda.

### Lisans ve atıf
- WorldPop: CC-BY-4.0. Atıf: WorldPop (www.worldpop.org), Global2 R2025A, DOI 10.5258/SOTON/WP00840. Katalog: https://api.stac.worldpop.org/collections/TUR. Ticari kullanım atıfla mümkün; proje şimdilik ticari değil.
- Overture Maps Places. Güncel sayımlar (kodla; siyasi kategori ve ad süzgeci SONRASI places 432.226 kayıt, market 9.615 kayıt; kayıt bazlı): places: Overture CDLA-Permissive-2.0 432.226, meta CDLA-Permissive-2.0 393.627, Foursquare Apache-2.0 18.390, AllThePlaces CC0-1.0 13.055, Microsoft CDLA-Permissive-2.0 6.421, Uberall CDLA-Permissive-2.0 821, PinMeTo CDLA-Permissive-2.0 50, OpenTravel CDLA-Permissive-2.0 39, DAC CDLA-Permissive-2.0 11, Overture-signals CDLA-Permissive-2.0 1; OpenStreetMap yok. MARKET alt kümesi (9.615): her kayıt Overture (CDLA-Permissive-2.0) + tam bir ek kaynak: AllThePlaces CC0-1.0 4.752, meta CDLA-Permissive-2.0 4.434, Foursquare Apache-2.0 260 (NOTICE gerekir), Microsoft CDLA-Permissive-2.0 169; Uberall/PinMeTo/OpenTravel/DAC market kümesinde yok. (Değerlendirici `sources` satırı bazında saydığı için Uberall 1.503 gibi farklı sayılar verir; burada kayıt bazlı. Eski sayımlar: places meta 394.110, market meta 4.464, Foursquare 261 — GEÇMİŞ.) Genel: çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0. Atıf: "Overture Maps Foundation, overturemaps.org". Ticari kullanımda kayıt bazında `sources` alanındaki lisanslar ayrıca doğrulanmalıdır. OSM verisi kullanılmadı.

## Bilinmeyenler
- `permanently_closed` süzgeci fiilen etkisiz (0 çıkarım): market kayıtlarında operating_status boş. Kapalı/yeni açılmış işletmeler veride ayırt edilemiyor.
- Zincir "bilinmiyor" oranı hâlâ yüksek: 3.620 / 9.615 (%37,6; Revizyon A sonrası 3.626, Değişiklik 1 sonrası 3.641, ilk teslimde 4.142, %42,9). Bunların 3.391'i brand'i boş ve isim kuralıyla da eşleşmeyen kayıt (gerçekte zincir olabilir, bilinmiyor), 229'u brand dolu ama tabloda yok. BİM 75 kayıt = 1 brand + 74 isim kuralı (brand ile doğrulanabilen yalnızca 1). Brand boş 3.884 kaydın 3.391'i hâlâ "bilinmiyor".
- Raster kırpma kenar kuralı: kırpılmış raster (600x1200), bbox'a yalnızca kısmen (~0,001 ve ~0,0002 piksel) giren son sütun ve son satırı dışarıda bırakır. Değerlendirici ölçümü: 340 geçerli hücre, ~10.811 kişi, %0,066.
- İsim kuralının yanlış pozitif riski: Değişiklik 1 öncesi ölçüm aşağıdaki GEÇMİŞ alt bölümde; mağaza dışı ve toptan adların güncel işlenişi "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümünün A kısmındadır (Değişiklik 2 bölümü GEÇMİŞTİR). Kural tablodaki zincirlere simetrik uygulanır ama kayıt kalitesi zincire göre değişir (brand'i dolu oranı BİM'de çok düşük: 1/75, A101'de yüksek: 2.341/2.396).
- BİM brand alanında yalnızca 1 kayıtla temsil ediliyor; BİM sayısının (75) 74'ü isim kuralından gelir, brand ile doğrulanamaz. Brand boş 3.884 kaydın 493'ü isim kuralıyla etiketlendi, 3.391 kayıt hâlâ gerçekte zincir olabilir ama bilinmiyor.
- Market kategori listesi kullanıcı kararıyla değişmedi (2026-11-28); warehouse_club_store, department_store, butcher_shop vb. dışarıda.
- Market kategorisi tanımı bir yargıdır (warehouse_club_store, butcher_shop, organic_grocery_store vb. dışarıda). "superstore" artık "süpermarket" (kullanıcı kararı); ölçek farkı (hipermarket vs süpermarket) ayırt edilmiyor.
- `grocery_store` (8023) çok geniş bir sınıf; büyük zincir şubeleri, bakkal ve küçük marketler aynı sınıfta. Format ayrımı bu nedenle kaba.
- Overture, tek bir zaman damgalı sürüm; kayıtların hangi tarihte güncel olduğu kaynak bazında değişir (`sources.update_time` kullanılmadı). Zaman sızıntısı/güncellik: POI 2026-11-18 sürümü, nüfus 2025 yılı modeli; iki katman farklı zamanları temsil eder.
- WorldPop constrained 100 m BM toplamına göre ayarlanmamıştır; bbox toplamı (16,42 milyon) resmî nüfusla karşılaştırılmadı. Constrained ürün yalnızca yerleşik hücrelere nüfus dağıtır (nodata hücreler = 457.655 / 720.000).
- Overture bbox filtresi paketin bbox sütunu üzerinden çalışır; bbox kenarındaki kayıtların dahil olma kuralı ayrıca doğrulanmadı (koordinat aralığı bbox içinde).
- Overture POI sayısı (432.226; siyasi kategori ve ad süzgeci sonrası, ham 432.711) ve yoğunluğunun kapsama kalitesi (hangi mahallede eksik) bilinmiyor. POI kaynağı ile "vekil doğrulama" için kullanılacak mevcut zincir konumları döngüsel olabilir; zincir konumları da aynı kaynaktan geliyor.
- Ek paket kurulmadı. Python sürümü/ortamı: mevcut kurulu paketler yeterli oldu.
- tests/ altında tests/test_h3_indirge.py ve tools/h3_indirge.py başka bir ajan tarafından eklenmiş; bu görevin kapsamında değil.

### Tutulan "partisi" kayıtlarında listede olmayan örgütsel kelimeler (sınırlılık; kullanıcı kararı)
Kullanıcı kararı (seçenek b, 2026-11-28): ad süzgecine "temsilciliği" ve "seçim" EKLENMEYECEK; tutulan kayıtlar sınırlılık olarak belgelenir. Kod, test ve veri değişmedi. AD YAZILMAZ; yalnızca sayılar. Komut: `python -I <betik>` (s6.py, metni aşağıda):
```python
import sys
sys.path.insert(0, "tools")
import pandas as pd
from poi_cek import normalize_isim, partisi_iceriyor, siyasi_ad_mi, _ad
h = pd.read_parquet("data/ham/overture/places_istanbul_bbox_2026-11-18.parquet", columns=["id", "names", "taxonomy"])
n = h.names.map(_ad)
tutulan = h[n.map(partisi_iceriyor) & ~n.map(siyasi_ad_mi)]
toks = tutulan.names.map(lambda x: set(normalize_isim(_ad(x)).split()))
print("places satir:", len(h), "| 'partisi' icerip tutulan:", len(tutulan))
KEL = ["temsilciligi", "temsilcilik", "il", "ilce", "secim", "buro", "burosu", "merkez", "baskanligi", "baskani", "teskilat", "koordinatorlugu", "sube", "subesi"]
uni = pd.Series(False, index=tutulan.index)
for k in KEL:
    m = toks.map(lambda t: k in t)
    uni |= m
    print(f"  tam kelime '{k}': {int(m.sum())}")
print("bu kelimelerden en az birini iceren tutulan kayit (birlesim, UST SINIR):", int(uni.sum()), "/", len(tutulan))
print("market kategorili kayitlar icinde bu tutulan kayitlardan:", int(tutulan.taxonomy.map(lambda t: isinstance(t, dict) and t.get("primary") in ("supermarket", "grocery_store", "convenience_store", "discount_store", "superstore")).sum()))
print("not: adlar bilerek yazdirilmaz")
# Ikinci olcum: kelime ONEKI (token, listedeki kelimeyle baslar; ornek 'ilcesi', 'secimi', 'burolari' da sayilir)
print("--- onek eslesmesi (token listedeki kelimeyle BASLIYORSA) ---")
uni2 = pd.Series(False, index=tutulan.index)
for k in ["temsilcilig", "il", "ilce", "secim", "buro"]:
    m = toks.map(lambda t: any(x.startswith(k) and (k != "il" or x == "il") for x in t))
    uni2 |= m
    print(f"  onek '{k}': {int(m.sum())}")
print("birlesim (onek eslesmesi, UST SINIR):", int(uni2.sum()), "/", len(tutulan))
```
Çıktı (aynen):
```
places satir: 432226 | 'partisi' icerip tutulan: 33
  tam kelime 'temsilciligi': 4
  tam kelime 'temsilcilik': 0
  tam kelime 'il': 4
  tam kelime 'ilce': 5
  tam kelime 'secim': 2
  tam kelime 'buro': 0
  tam kelime 'burosu': 1
  tam kelime 'merkez': 0
  tam kelime 'baskanligi': 0
  tam kelime 'baskani': 0
  tam kelime 'teskilat': 0
  tam kelime 'koordinatorlugu': 0
  tam kelime 'sube': 0
  tam kelime 'subesi': 0
bu kelimelerden en az birini iceren tutulan kayit (birlesim, UST SINIR): 15 / 33
market kategorili kayitlar icinde bu tutulan kayitlardan: 0
not: adlar bilerek yazdirilmaz
--- onek eslesmesi (token listedeki kelimeyle BASLIYORSA) ---
  onek 'temsilcilig': 4
  onek 'il': 4
  onek 'ilce': 5
  onek 'secim': 2
  onek 'buro': 1
birlesim (onek eslesmesi, UST SINIR): 15 / 33
```
Yorum (yalnızca ölçülen): adında "partisi" geçip teşkilat ifadesi olmadığı için TUTULAN 33 kaydın 15'i listede olmayan örgütsel bir kelimeyi tam kelime olarak içeriyor (birleşim): temsilciligi 4, il 4, ilce 5, secim 2, burosu 1. Kelime başına sayıların toplamı 16'dır (4+4+5+2+1; il+ilçe 9); bir kayıt iki kelime içerdiği için birleşim 15'tir (değerlendiricinin 16'sı kelime başına toplamdır). Bu bir ÜST SINIRDIR: "il" ve "ilce" adres parçası olabilir, bu yüzden bu kayıtların hepsi parti birimi olmayabilir; önek eşleşmesiyle de birleşim 15. Market kategorili kayıtlar arasında bu tutulan kayıtlardan 0 var (market kümesi 9.615 etkilenmez); bu kayıtlar places'te kalır ve H3 tablosunda `poi_toplam`a girer (places 432.226 içindedir).

- Ad tabanlı siyasi süzgeç sınırı (Değişiklik 4): adında "partisi" geçmeyen parti birimleri (yalnızca kısaltma kullananlar, farklı yazımlar vb.) yakalanmaz; "partisi" geçip listede teşkilat ifadesi bulunmayan 33 kayıt tutuldu; çıkarılan 25 kayıt arasında etkinlik/mekân kategorili 3 kayıt var.

### GEÇMİŞ (Değişiklik 2 öncesi, sayılar güncel değil): İsim kuralı: mağaza dışı ve toptan adlar (Değişiklik 1 öncesi ölçüm; Değişiklik 2 bu kayıtlardan mağaza dışı olanları çıkardı, toptanları nokta_turu ile etiketledi)
Anahtar kelime listeleri (normalize ad üzerinde, `poi_cek.normalize_isim`, kelime sınırlı regex):
- Mağaza dışı (GEÇMİŞ, Değişiklik 1 öncesi ölçüm regex'i; güncel liste EN GÜNCEL bölüm A'dadır): genel merkez, merkez ofis, genel müdürlüğü, bölge müdürlüğü, müdürlüğü, marketing, group, gmbh, online, sanal market / sanalmarket, ofis, idari.
- Toptan / cash & carry: toptan, toptancı, cash, carry, gross market, grosmarket, gross.
Komut: `python -I <betik>` (scratchpad'deki k3.py; metni aşağıda; UserWarning satırları çıktıdan çıkarıldı, başka düzenleme yok):
```python
import re, sys
sys.path.insert(0, "tools")
import pandas as pd, geopandas as gpd
from poi_cek import normalize_isim
m = gpd.read_parquet("data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet")
r = m[m.zincir_kaynak == "isim_kurali"].copy()
r["n"] = r.ad.map(normalize_isim)
MAGAZA_DISI = r"\b(genel merkez|merkez ofis|genel mudurlugu?|bolge mudurlugu?|mudurlugu?|marketing|group|gmbh|online|sanal ?market|ofis|idari)\b"
TOPTAN = r"\b(toptan|toptanci|cash|carry|gross ?market|grosmarket|gross)\b"
r["dis"] = r.n.str.contains(MAGAZA_DISI, regex=True)
r["toptan"] = r.n.str.contains(TOPTAN, regex=True)
print("isim_kurali:", len(r), "| magaza disi:", r.dis.sum(), f"({r.dis.mean():.1%})", "| toptan/cash&carry:", r.toptan.sum(), f"({r.toptan.mean():.1%})", "| ikisi birden:", (r.dis & r.toptan).sum(), "| birlesim:", (r.dis | r.toptan).sum(), f"({(r.dis | r.toptan).mean():.1%})")
t = r.groupby("zincir").agg(isim_kurali=("ad", "size"), magaza_disi=("dis", "sum"), toptan=("toptan", "sum"))
t["ikisinden_biri"] = r.assign(x=r.dis | r.toptan).groupby("zincir").x.sum()
print(t.to_string())
print("MAGAZA DISI adlar:", r[r.dis].ad.tolist())
print("TOPTAN adlar:", r[r.toptan & ~r.dis].ad.tolist())
print("Metro isim_kurali adlari:", r[r.zincir == "Metro"].ad.tolist())
print("Migros sanal tutarsizlik:")
print(" brand dolu 'Migros Sanal Market':", ((m.brand_ad == "Migros Sanal Market")).sum(), "-> zincir", m[m.brand_ad == "Migros Sanal Market"].zincir.value_counts().to_dict())
print(" brand bos, ad normalize 'migros sanalmarket' veya 'migros sanal market':", m[(m.brand_ad.isna()) & m.ad.map(normalize_isim).str.contains(r"^migros sanal ?market")][["ad", "zincir", "zincir_kaynak"]].to_string())
```
Çıktı:
```
isim_kurali: 501 | magaza disi: 8 (1.6%) | toptan/cash&carry: 15 (3.0%) | ikisi birden: 1 | birlesim: 22 (4.4%)
              isim_kurali  magaza_disi  toptan  ikisinden_biri
zincir                                                        
A101                   55            1       0               1
Bizim Toptan            1            0       1               1
BİM                    74            0       0               0
CarrefourSA           183            0       0               0
Ekomini                30            0       0               0
File                   22            0       0               0
Hakmar                 15            2       1               3
Happy Center            9            1       0               1
Kim Market              4            0       0               0
Macrocenter             1            0       0               0
Metro                  18            3      11              13
Migros                 55            1       2               3
Onur Market             9            0       0               0
ŞOK                    25            0       0               0
MAGAZA DISI adlar: ['A101 Istanbul Avrupa Bolge Mudurlugu', 'Happy Center Online Süpermarket', 'Metro Grosmarket Genel Merkez', 'Metro Marketing', 'Migros Sanalmarket', 'Hakmar Mağazacılık Kurtköy Bölge Müdürlüğü', 'Metro Group Int. GMBH', 'Hakmar Mağazacılık Sancaktepe Genel Müdürlüğü']
TOPTAN adlar: ['Migros Kıraç Toptan', 'METRO Cash & Carry', 'METRO Cash & Carry', 'Metro Toptancı Market', 'METRO Cash & Carry', 'Metro Cash & Carry Market', 'Hakmar Toptan Fiyatına Perakende Satış Mağazası', 'METRO Cash & Carry', 'Metro Gross Market', 'Bizim Toptan Satış Mağazaları Küçükyalı Şubesi', 'Metro Cash&Carry', 'Metro Gross Market', 'Migros Toptan', 'METRO Cash & Carry']
Metro isim_kurali adlari: ['Metro Grosmarket Genel Merkez', 'METRO Cash & Carry', 'METRO Cash & Carry', 'Metro', 'Metro Bayrampasa Kasa', 'Metro Marketing', 'Metro Market', 'Metro Toptancı Market', 'METRO Cash & Carry', 'Metro Cash & Carry Market', 'METRO Cash & Carry', 'Metro Gross Market', 'Metro Cash&Carry', 'Metro Gross Market', 'Metro Group Int. GMBH', 'METRO Cash & Carry', 'Metro Ümraniye', 'Metro Ümraniye']
Migros sanal tutarsizlik:
 brand dolu 'Migros Sanal Market': 4 -> zincir {'bilinmiyor': 4}
 brand bos, ad normalize 'migros sanalmarket' veya 'migros sanal market':                         ad  zincir zincir_kaynak
299580  Migros Sanalmarket  Migros   isim_kurali
```
Yorum (yalnızca ölçülen): 501 isim-kuralı kaydında mağaza dışı ad 8 (%1,6), toptan/cash&carry ad 15 (%3,0; 1 kayıt "Metro Grosmarket Genel Merkez" iki listede de), birleşim 22 (%4,4). Metro: 18 isim kaydının 13'ü bu sınıflarda (3 mağaza dışı + 11 toptan, 1 çakışma düşülünce 13). Hakmar 3/15.
Değerlendiricinin ölçümüyle fark: mağaza dışı 8 aynı. Toptan benim listemde 15, değerlendiricide 12; fark 3 kayıttan gelir: "Hakmar Toptan Fiyatına Perakende Satış Mağazası", "Bizim Toptan Satış Mağazaları Küçükyalı Şubesi" (adı zincirin kendi adı) ve çakışan "Metro Grosmarket Genel Merkez" (mağaza dışında da sayıldığı için tekrar). Çakışmasız toptan-yalnızca 14, değerlendirici sınıflamasında 12; tek tek karar elle verilmeli.
Tutarsızlık: brand alanı "Migros Sanal Market" olan 4 kayıt brand tabloda olmadığı için "bilinmiyor"; brand boş ve adı "Migros Sanalmarket" olan 1 kayıt isim kuralıyla Migros etiketi aldı (çıktının son satırları). Kural brand önceliğinin doğal sonucudur; değiştirilmedi, karar kullanıcıda.
Ek not: bu 22 kaydın market sayımına dahil kalıp kalmayacağı ve Metro'nun perakende rakip sayılıp sayılmayacağı kullanıcı kararıdır. "File" takma adı Türkçede yaygın bir kelimedir; bu bbox'ta 22 eşleşme var, başka bbox'ta bağımsız işletme yakalayabilir.
