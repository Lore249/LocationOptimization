# Faz 5 Adım 5.1: iş türü profilleri (model-ajani)

Tarih: 2026-12-02. Görev: tasks/faz5-profiller.md.

## Durum
Dört profil dosyası yazıldı. Güncel durum (2026-12-08, kullanıcı onayı): market `onayli`; kafe_restoran, ticari_ofis ve yazilim_ofisi `gecici_onay`. Geçici onaylı ağırlıklar Adım 5.3'te duyarlılık taramasıyla sınanacak; kümeleşme eşiği 5.3'te seçilecek (o zamana kadar null/varsayilan). Ayrıntı: "Onay işlemi (2026-12-08)" bölümü. İlk sürüm (2026-12-02): hepsi `öneri`. Skor, endeks veya ciro hesaplanmadı; "başarılı" denmiyor.

## Girdi dosyaları
tasks/faz5-profiller.md, tasks/kararlar-faz5.md, models/agirliklar.json, reports/rapor4.md (78-89), reports/envanter-faz5.md (Bölüm 4, 6), features/h3_ozellikler.parquet (yalnızca sütun adları), data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (yalnızca `taxonomy.primary` sayımı).

## Çıktı dosyaları
- models/profiller/market.json
- models/profiller/kafe_restoran.json
- models/profiller/ticari_ofis.json
- models/profiller/yazilim_ofisi.json
- reports/model-faz5-profiller.md (bu rapor)

## Ne yapıldı
- Market: models/agirliklar.json'dan birebir (nufus 0,35 +; isik 0,15 +; poi 0,10 +; rakip 0,15 -; cekim 0,25 +), gerekçeler aynı, `agirlik_durumu: gerekceli`. Format bazlı sütun adları korundu (`rakip_10dk_<format>`, `cekim_<format>_a18`). Yeni bileşen önerisi (durak yakınlığı) ağırlıksız `bekleyen_bilesenler`e yazıldı.
- Kafe-restoran, ticari ofis, yazılım ofisi: rapor4.md:83-85 tablosundan başlandı. Bu üç türün ağırlıklarının hiçbiri için kaynak veya gerekçe yok; hepsi `varsayilan` (benim yönlendirmeli tahminim, kalibre değil). Kümeleşme bileşeni (`isaret: kumelesme`) üçünde de tanımlı: eşiğe kadar doğrusal artı, sonra doğrusal eksi (yalnızca form tarifi). Eşik `null`, `esik_durumu: varsayilan`; sayı uydurulmadı.
- Gündüz nüfusu ve hane verisi yok: ofis, okul, üniversite POI sayıları ve nüfus `"vekil": true` ile işaretli.
- OSM'e dayanan özellikler (yaya yolu yoğunluğu, yol ağı, bina/arazi) ve kira, bütçe/alan `dislanan_ozellikler`de.
- Bileşenlerde "uretilecek" olanlar (10 dk eşiğinde kategori sayıları) henüz hesaplanmadı; mevcut sütunlar yalnızca nufus_10dk, isik, poi_10dk, rakip_10dk_*, cekim_*.

### Bileşen listesi (ad, işaret, ağırlık, ağırlık durumu)
Market: nufus + 0,35 gerekceli (vekil: hane); isik + 0,15 gerekceli; poi + 0,10 gerekceli; rakip - 0,15 gerekceli; cekim + 0,25 gerekceli.
Kafe-restoran: ofis_okul_yogunlugu + 0,25 varsayilan (vekil); nufus + 0,20 varsayilan (vekil); isik + 0,10 varsayilan; ulasim + 0,10 varsayilan; cekim_noktalari + 0,10 varsayilan; kumelesme 0,15 varsayilan; rakip_huff - 0,10 varsayilan.
Ticari ofis: ofis_yogunlugu kumelesme 0,30 varsayilan (vekil); ulasim + 0,20; nufus + 0,15 (vekil); poi + 0,15; isik + 0,10; okul_universite + 0,10 (vekil); hepsi varsayilan.
Yazılım ofisi: sektor_kumesi kumelesme 0,25; universite + 0,15 (vekil); diger_ofisler + 0,15 (vekil); ulasim + 0,15; kafe_ortak_calisma + 0,10; nufus + 0,10 (vekil); isik + 0,10; hepsi varsayilan.

### Bekleyen bileşenler
- Market: durak_yakinligi.
- Kafe: gunduz_nufusu_istihdam, ibb_rayli_sistem_yakinligi, alt_format_eslemesi.
- Ticari ofis: gunduz_nufusu_istihdam, ibb_rayli_sistem_yakinligi, ofis_arz_doluluk.
- Yazılım: teknopark_yakinligi, ibb_rayli_sistem_yakinligi, gunduz_nufusu_istihdam.
Hepsinin ağırlığı null.

### Dışlananlar (dört dosyada da)
yaya_yolu_yogunlugu, yol_agi_ozellikleri, osm_bina_arazi_kullanimi (karar 1, OSM); kira, butce_alan (karar 8).

## Doğrulama
Kategori sayımı (komut: `.venv/Scripts/python.exe -I <geçici dizin>/yaz.py`; `pc.equal(taxonomy.primary, k)` toplamı, parquet 432.226 satır; sıfır olan için assert vardı, geçti):

| taxonomy.primary | kayıt | kullanıldığı profil |
|---|---|---|
| restaurant | 11.009 | kafe |
| cafe | 10.629 | kafe, yazılım |
| coffee_shop | 5.548 | kafe, yazılım |
| turkish_restaurant | 4.972 | kafe |
| fast_food_restaurant | 3.404 | kafe |
| park | 2.966 | kafe |
| shopping_mall | 1.933 | kafe |
| beach | 535 | kafe |
| bus_station | 483 | kafe, ofis, yazılım |
| train_station | 112 | aynı |
| metro_station | 27 | aynı |
| college_university | 1.855 | kafe, ofis, yazılım |
| high_school | 1.132 | kafe, ofis |
| corporate_or_business_office | 1.402 | kafe, ofis, yazılım |
| coworking_space | 407 | kafe, ofis, yazılım |
| software_development | 1.986 | yazılım |
| information_technology_company | 1.108 | yazılım |

Market kategorileri (düzeltme 1: tools/poi_cek.py:23-29 `MARKET_KATEGORILERI`, aynı parquet, kodla sayıldı):

| taxonomy.primary | kayıt | market.json'da |
|---|---|---|
| supermarket | 0 | ÇIKARILDI |
| grocery_store | 8.023 | var (mahalle_market) |
| convenience_store | 1.224 | var (mahalle_market) |
| discount_store | 132 | var (indirim) |
| superstore | 267 | var (süpermarket formatı) |

Not: Bu Overture sürümünde (2026-11-18) `supermarket` kategorisinde kayıt yoktur; süpermarket formatı yalnızca `superstore` ile beslenir (sayı: 267). Aynı not market.json `rakip_kumelesme.not` alanındadır. Bileşen, işaret ve ağırlık değişmedi. tools/ değişmedi.

Sayım komutu parçası (betik proje dışında; çalıştırma `.venv/Scripts/python.exe -I <geçici dizin>/duz1.py`, proje kökünden):
```python
t=pq.read_table('data/ham/overture/places_istanbul_bbox_2026-11-18.parquet',columns=['taxonomy'])
p=pc.struct_field(t['taxonomy'],'primary')
sayim={k:int(pc.sum(pc.equal(p,k)).as_py() or 0) for k in K}   # K = MARKET_KATEGORILERI
```
Ham çıktı:
```
supermarket	0
grocery_store	8023
convenience_store	1224
discount_store	132
superstore	267
kategoriler: ['grocery_store', 'convenience_store', 'discount_store', 'superstore']
```
Diğer kategori sayımı (yukarıdaki 17 satırlık tablo) aynı yöntemle, `assert v>0` ile üretildi; assert geçti.

Ağırlık toplamı, JSON geçerliliği, zorunlu alanlar, market uyumu için betik parçası (`kontrol_p.py`):
```python
Z=["is_turu","durum","onay_tarihi","onaylayan","ilgili_kitle","bilesenler","agirlik_toplami","rakip_kumelesme","bekleyen_bilesenler","dislanan_ozellikler"]
BZ=["ad","aile","tanim","veri_kaynagi","veri_durumu","isaret","agirlik","agirlik_durumu","gerekce","vekil","vekil_neyin_yerine"]
d=json.load(open(f'models/profiller/{ad}.json',encoding='utf-8'))
assert all(k in d for k in Z)
assert all(all(k in b for k in BZ) for b in d['bilesenler'])
s=sum(b['agirlik'] for b in d['bilesenler']); assert d['durum']=="öneri" and d['onay_tarihi'] is None
# market: assert b['agirlik']==agirliklar[b['ad']]['agirlik'] and b['isaret']==agirliklar[b['ad']]['yon']
```
Ham çıktı (düzeltme sonrası yeniden çalıştırıldı):
```
market json_ok zorunlu_alan_ok toplam= 1.0 True n= 5
kafe_restoran json_ok zorunlu_alan_ok toplam= 1.0 True n= 7
ticari_ofis json_ok zorunlu_alan_ok toplam= 1.0 True n= 6
yazilim_ofisi json_ok zorunlu_alan_ok toplam= 1.0 True n= 7
market == agirliklar.json: ok
```
(Betiğin bileşen bazlı satırları da basıldı; ağırlıklar yukarıdaki listeyle aynıdır.)
Betikler proje dışında geçici dizinde; projeye betik bırakılmadı. `git status` yalnızca models/profiller/ ve bu rapor eklendi; models/agirliklar.json, tools/, tests/, features/ değişmedi.

## Bilinmeyenler ve riskler
- Kafe, ofis ve yazılım ağırlıkları dayanaksızdır (varsayilan); kalibrasyon veya uzman girdisi yok. Sıralamayı güçlü etkiler; ağırlık oynatma aralığı Adım 5.3'te ele alınmalı.
- Kümeleşme eşiği bilinmiyor (null); eşiksiz bileşen hesaplanamaz. Eşik kaynağı yoksa kullanıcı kararı veya duyarlılık taraması gerekir. Doğrusal artı-azalan form da varsayımdır.
- Vekiller zayıf: ofis, okul, üniversite POI sayıları gerçek gündüz nüfusu değildir; Overture kapsamı düzensizdir (ör. metro_station yalnızca 27, otobüs durağı yok sayılabilir; metrobüs ayrı kategori olarak doğrulanmadı). Vekillerin gerçek talep ile ilişkisi doğrulanmadı.
- Kafe profilinde kümeleşme ve rakip_huff aynı kategorileri kullanıyordu (çift sayım ve ters işaret riski); karar 10 ile çözüldü: rakip_huff çıkarıldı, kümeleşme 0,25 (bkz. "Onay işlemi" bölümü).
- Kafe/restoran kategori listesi dar (5 kategori; bakery, tea_room, dessert_shop vb. alınmadı); alt format ayrımı yok.
- Ofis kategorileri Overture'da eksik kayıtlı olabilir; real_estate_service gibi kategoriler bilinçli dışarıda bırakıldı.
- Döngüsellik: rakip/kümeleşme ve talep özellikleri aynı Overture kaynağından geliyor; vekil doğrulamada özellikten çıkarma gerekecek.
- Market için durak_yakinligi bekliyor; İBB raylı sistem verisi doğrulanmadı. Teknopark için kategori/kaynak yok.
- Overture `taxonomy.primary` değerleri sürüm 2026-11-18'e aittir; şema değişirse sayımlar değişir. 14.048 boş kategorili kayıt hiçbir bileşene girmez.
- Düzeltme 1 ekleri (bileşenler değişmedi):
  - yazilim_ofisi: `coworking_space` hem `diger_ofisler` hem `kafe_ortak_calisma` bileşeninde geçiyor (örtüşme, çift sayım).
  - ticari_ofis: `ofis_yogunlugu` hem gündüz nüfusu vekili hem kümeleşme bileşeni (çift rol); ağırlığı 0,30.
  - kafe_restoran: aynı kategoriler hem `kumelesme` hem `rakip_huff` bileşeninde; çakışma karar 10 ile çözüldü (rakip_huff çıkarıldı, kümeleşme 0,25); bkz. "Onay işlemi" bölümü.
  - Vekil etiketleri "nitelikli işgücü havuzu" ve "işgücü havuzu" görev kural 2'deki etiketlerin ("gündüz nüfusu", "hane sayısı") dışındadır; karar 13: etiketler olduğu gibi kalır. (Kafe profilindeki nufus etiketi "hane sayısı" kullanıyor.)
  - Market: `supermarket` kategorisi bu Overture sürümünde 0 kayıt; süpermarket formatı yalnızca `superstore` (267) ile beslenir, format başına örneklem küçüktür.
- Res 9 → res 8 toplama kuralı henüz tanımlı değil (kararlar-faz5, açık iş).

## Onay işlemi (2026-12-08)

Dayanak: tasks/faz5-profiller-onay.md; tasks/kararlar-faz5.md karar 10-13 (kullanıcı onayı 2026-12-08).

### Yapılan değişiklikler
- kafe_restoran.json: `rakip_huff` bileşeni çıkarıldı (karar 10); 0,10 ağırlık `kumelesme`ye eklendi (0,15 -> 0,25, `agirlik_durumu: varsayilan`). `kumelesme.gerekce`ye "rakip_huff çıkarıldı, doygunluk etkisi eşik sonrası eksi kolda (karar 10)." eklendi. `rakip_kumelesme` tür `kumelesme_esikli`, kural metni tutarlı hale getirildi. `rakip_huff` `dislanan_ozellikler`e "karar 10" nedeniyle yazıldı. Aynı kategori artık iki ters işaretli bileşende geçmiyor.
- Onay alanları: market `durum: onayli`; kafe_restoran, ticari_ofis, yazilim_ofisi `durum: gecici_onay`. Dördünde `onay_tarihi: 2026-12-08`, `onaylayan: kullanıcı`, `onay_notu` görev dosyasındaki metinle.
- Başka bileşen, işaret, ağırlık, kategori veya vekil etiketi değişmedi (karar 13). Kümeleşme eşikleri null/varsayilan kaldı (karar 12).

### Kafe-restoran bileşenleri, önce / sonra
| bileşen | işaret | önce | sonra |
|---|---|---|---|
| ofis_okul_yogunlugu | + | 0,25 | 0,25 |
| nufus | + | 0,20 | 0,20 |
| isik | + | 0,10 | 0,10 |
| ulasim | + | 0,10 | 0,10 |
| cekim_noktalari | + | 0,10 | 0,10 |
| kumelesme | kumelesme | 0,15 | 0,25 |
| rakip_huff | - | 0,10 | (çıkarıldı) |
| toplam | | 1,00 | 1,00 |

### Kontrol: komut parçası
Betik proje dışında; çalıştırma `.venv/Scripts/python.exe -I <geçici dizin>/onay.py` (proje kökünden). Parça:
```python
eski={a:json.load(open(yol(a))) for a in AD}; yeni=copy.deepcopy(eski)
# kafe: rakip_huff çıkar, kumelesme.agirlik += 0.10; onay alanları 4 dosyada
fark=[x for x in set(eski[a])|set(yeni[a]) if eski[a].get(x)!=yeni[a].get(x)]   # market, ticari_ofis, yazilim_ofisi
s=sum(b['agirlik'] for b in d['bilesenler']); assert all(x in d for x in Z)      # Z: zorunlu üst alanlar + onay_notu
```
### Ham çıktı
```
--- kafe önce/sonra
once [('ofis_okul_yogunlugu', '+', 0.25), ('nufus', '+', 0.2), ('isik', '+', 0.1), ('ulasim', '+', 0.1), ('cekim_noktalari', '+', 0.1), ('kumelesme', 'kumelesme', 0.15), ('rakip_huff', '-', 0.1)] toplam= 1.0
sonra [('ofis_okul_yogunlugu', '+', 0.25), ('nufus', '+', 0.2), ('isik', '+', 0.1), ('ulasim', '+', 0.1), ('cekim_noktalari', '+', 0.1), ('kumelesme', 'kumelesme', 0.25)] toplam= 1.0
--- diff (onay alanları dışında değişen anahtar) market/ofis/yazilim
market degisen: ['durum', 'onay_notu', 'onay_tarihi', 'onaylayan'] onay_disi: []
ticari_ofis degisen: ['durum', 'onay_notu', 'onay_tarihi', 'onaylayan'] onay_disi: []
yazilim_ofisi degisen: ['durum', 'onay_notu', 'onay_tarihi', 'onaylayan'] onay_disi: []
--- sema/toplam
market json_ok sema_ok toplam= 1.0 True durum= onayli onay_tarihi= 2026-12-08 onaylayan= kullanıcı
kafe_restoran json_ok sema_ok toplam= 1.0 True durum= gecici_onay onay_tarihi= 2026-12-08 onaylayan= kullanıcı
ticari_ofis json_ok sema_ok toplam= 1.0 True durum= gecici_onay onay_tarihi= 2026-12-08 onaylayan= kullanıcı
yazilim_ofisi json_ok sema_ok toplam= 1.0 True durum= gecici_onay onay_tarihi= 2026-12-08 onaylayan= kullanıcı
```

### Kalan sınırlılıklar
- Üç profilin ağırlıkları yalnızca geçici onaylı; Adım 5.3'te duyarlılık taramasıyla sınanacak. Kümeleşme eşikleri null/varsayilan; seçim kullanıcıda.
- Bu rapordaki önceki bölümlerde (Ne yapıldı, bileşen listesi) kafe profilinin eski hali (7 bileşen, `rakip_huff` ile) tarihsel kayıt olarak durur; güncel hali yukarıdaki tablodur.
