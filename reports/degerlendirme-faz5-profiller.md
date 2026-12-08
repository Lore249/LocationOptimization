Karar: RED

# Değerlendirme: Faz 5 Adım 5.1 (iş türü profilleri), model-ajani

Tarih: 2026-12-02. Denetleyen: degerlendirici (bağımsız). Görev: `tasks/faz5-profiller.md`. Bağlayıcı kararlar: `tasks/kararlar-faz5.md`.
Denetlenen çıktılar: `models/profiller/{market,kafe_restoran,ticari_ofis,yazilim_ofisi}.json`, `reports/model-faz5-profiller.md`.

RED gerekçesi tek ve dar bir konu: market profilinde places dosyasında **0 kaydı olan** `supermarket` kategorisi kullanılıyor ve market kategorileri kodla sayılmamış. Görev kuralı 6 ve başarı ölçütü bunu açıkça yasaklıyor. Diğer bütün ölçütler sağlandı.

## Yöntem
- Doğrulama betiğini proje dışındaki geçici dizinde yazdım: `.../scratchpad/denetim.py`. `.venv/Scripts/python.exe -I` ile çalıştırdım. Projeye dosya bırakmadım.
- Test paketi: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `174 passed in 25.64s`.
- Kapı: görev dosyasında kapı yok. `tasks/kapi-kontrol-listesi.md` içinde "Kapı 5" ya da "Faz 5" geçmiyor (grep sonucu boş). Bu yüzden kontrol listesi olarak görev dosyasındaki kurallar 1-10 ve başarı ölçütü (`tasks/faz5-profiller.md:65-83`) kullanıldı.
- `data/firma/`, `reports/uzman-anahtar.md` ve `models/uzman-*.json` dosyalarını açmadım. `reports/rapor4.md` dosyasında yalnızca 70-99. satırları okudum.

## Kontrol tablosu

| # | Ölçüt | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Dört JSON `json.load` ile açılıyor; zorunlu alanlar tam | GEÇTİ | Betik çıktısında dört dosya için `eksik_ust=[] eksik_bilesen_alan=[] eksik_rk=[] bekl_eks=[] disl_eks=[]` |
| 2 | `durum="öneri"`, `onay_tarihi=null`, `onaylayan=null` | GEÇTİ | Dört dosyada da `durum='öneri' onay_tarihi=None onaylayan=None` (market.json:3-5, kafe_restoran.json:3-5, ticari_ofis.json:3-5, yazilim_ofisi.json:3-5) |
| 3 | `bilesenler` ağırlık toplamı 1 (bağımsız hesap) | GEÇTİ | market 1.0 (n=5), kafe 1.0 (n=7), ticari_ofis 1.0 (n=6), yazilim 1.0 (n=7); `agirlik_toplami` beyanı 1.0 |
| 4 | Bekleyen bileşenlerin ağırlığı null | GEÇTİ | Dört dosyada `bekleyen_null=True` |
| 5 | Market ↔ `models/agirliklar.json` birebir (bileşen, yön, ağırlık, gerekçe, sütun) | GEÇTİ | Bileşen kümesi eşit; 5 bileşenin hepsinde yön, ağırlık ve sütun adı eşleşiyor, gerekçe metni içeriliyor; kaynak notu var (market.json:12,17 vb.; agirliklar.json:7-36) |
| 6 | Format bazlı sütun adları korunmuş ve features'ta var | GEÇTİ | `rakip_10dk_{indirim,mahalle_market,supermarket}` ve `cekim_{...}_a18` `features/h3_ozellikler.parquet` içinde var (market.json:50,63) |
| 7 | "mevcut" denen her sütun features'ta var | GEÇTİ | Tüm `mevcut` bileşenler (`nufus_10dk`, `isik`, `poi_10dk`, `rakip_10dk_*`, `cekim_*_a18`) 20 sütunluk listede var; diğerleri `uretilecek` |
| 8 | Profillerde kullanılan her `taxonomy.primary` kodla sayılmış ve sıfırdan büyük | **KALDI** | Kendi sayımım (432.226 satır): `supermarket` = **0**. market.json:78 bu kategoriyi kullanıyor. Rapor market kategorilerini saymadığını kendisi yazıyor (model-faz5-profiller.md:64). Kural: tasks/faz5-profiller.md:71, :82 |
| 9 | Raporun kategori tablosu bağımsız sayımla aynı | GEÇTİ | 17 kategorinin 17'si birebir eşleşiyor (ör. restaurant 11.009, cafe 10.629, metro_station 27, software_development 1.986). Boş primary 14.048 (rapor :85 ile aynı) |
| 10 | `categories` alanı kullanılmamış | GEÇTİ | Places şemasında `categories` yok; profiller yalnızca `taxonomy.primary` kullanıyor |
| 11 | OSM, kira, bütçe, ₺ veya ücretli kaynağa dayanan bileşen yok | GEÇTİ | `bilesenler` ve `bekleyen_bilesenler` üzerinde OSM/kira/bütçe/₺/ciro/siyasi/ücretli taraması sıfır eşleşme verdi. Bunlar yalnızca `dislanan_ozellikler` altında ve doğru gerekçeyle duruyor (ör. market.json:96-116) |
| 12 | Siyasi değişken ve ciro ifadesi yok | GEÇTİ | JSON'larda eşleşme yok. Raporda "ciro" yalnızca "hesaplanmadı" bağlamında geçiyor (model-faz5-profiller.md:6) |
| 13 | Gerekçesiz ağırlık `varsayilan`; her bileşende işaret ve gerekçe var | GEÇTİ | Kafe, ticari ofis ve yazılımdaki 20 bileşenin hepsi `varsayilan`; market bileşenleri `gerekceli` (kaynak agirliklar.json). Hepsinde gerekçe dolu |
| 14 | Vekiller `vekil: true` ve `vekil_neyin_yerine` dolu | GEÇTİ | Ofis/okul/üniversite ve nüfus vekilleri işaretli. `vekil` ile `vekil_neyin_yerine` hiçbir bileşende çelişmiyor |
| 15 | Kafe, ticari ofis ve yazılımda kümeleşme bileşeni var; eşik uydurulmamış | GEÇTİ | `isaret: kumelesme` kafe_restoran.json:79, ticari_ofis.json:14, yazilim_ofisi.json:14. `esik: null`, `esik_durumu: varsayilan` (kafe :111-112, ofis :95-96, yazılım :108-109). Form tarifi var, hesap yok |
| 16 | Ulaşım bileşenleri Overture kategorisiyle tanımlı ve varlığı kodla gösterilmiş, ya da bekleyende | GEÇTİ | bus_station 483, train_station 112, metro_station 27 (>0). İBB raylı sistem bekleyende (ör. kafe_restoran.json:122-124) |
| 17 | Rapor sözleşmesindeki bölümler var | GEÇTİ | Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler (model-faz5-profiller.md:5-86) |
| 18 | Raporda "başarılı" iddiası, uydurma kaynak ya da literatür yok | GEÇTİ | "başarılı" yalnızca "denmiyor" bağlamında (:6). Atıf veya literatür yok |
| 19 | Bilinmeyenler bölümü vekil zayıflığını ve bekleyen bileşenleri yazıyor | GEÇTİ | Vekil zayıflığı :79; bekleyenler :84 ve :31-36; eşik bilinmiyor :78; çift sayım riski :80 |
| 20 | Git: yalnızca 5 yeni dosya; önceden bilinen değişiklikler dışında değişiklik yok; betik bırakılmamış | GEÇTİ | `git status --porcelain` 13 satır, oturum başındaki durumla aynı. `tasks/faz5-profiller.md` dosyasından daha yeni olan dosyalar yalnızca 4 JSON ve rapor (`find -newer`). Göz ardı edilen dosyalarda yeni betik yok |
| 21 | Test paketi | GEÇTİ | 174 passed |

## Bulgular

### Engelleyici
1. **Sıfır kayıtlı kategori kullanılmış ve sayılmamış.** `models/profiller/market.json:78` dosyasında `rakip_kumelesme.kategoriler` içinde `supermarket` var. Places dosyasında bu kategorinin kaydı **0**. Diğer market kategorileri için kendi sayımım: grocery_store 8.023, convenience_store 1.224, superstore 267, discount_store 132. Kök neden mevcut araçta: `tools/poi_cek.py:21-22` "supermarket bu sürümde veride yok" diye yazıyor ve listeyi bilerek tutuyor. Ancak görev kuralı 6 ("Sıfır kayıtlı kategoriyi kullanma", tasks/faz5-profiller.md:71) ve başarı ölçütü (:82) profil için kesin. Rapor da market kategorilerini saymadığını açıkça yazıyor (model-faz5-profiller.md:64).
   Sonuç: profil okuyucusu "süpermarket" formatının `supermarket` kategorisinden beslendiğini sanabilir. Gerçekte bu format yalnızca `superstore` (267 kayıt) ile besleniyor (`FORMAT_ESLEME`, tools/poi_cek.py:32-38). Bu bilgi ne profilde ne raporda yazıyor.

### Engelleyici değil (iç tutarlılık ve kayıt)
2. **Kafe-restoranda çift kullanım ve işaret çelişkisi.** Aynı beş kategori (cafe, coffee_shop, restaurant, turkish_restaurant, fast_food_restaurant) hem `kumelesme` bileşeninde (kafe_restoran.json:76-79, ağırlık 0,15) hem `rakip_huff` bileşeninde `-` işaretiyle (kafe_restoran.json:89-93, ağırlık 0,10) kullanılıyor. Kümeleşme formu doygunluktan sonra zaten eksiye dönüyor. Bu durumda aynı arz iki kez cezalandırılıyor ve eşik öncesi bölgede iki bileşen birbirine ters işaret veriyor. Rapor bunu risk olarak yazmış (:80) ama çözmemiş. Bu bir kullanıcı kararı.
3. **Yazılım ofisinde `coworking_space` iki artı bileşende geçiyor:** `diger_ofisler` (yazilim_ofisi.json:37) ve `kafe_ortak_calisma` (:63). Küçük bir örtüşme (407 kayıt). Raporda bu örtüşme yazılmamış.
4. **Ticari ofiste `ofis_yogunlugu` iki rol taşıyor:** hem gündüz nüfusu vekili (`vekil: true`, ticari_ofis.json:18-19) hem kümeleşme bileşeni (`isaret: kumelesme`, :14). Talep vekili ile arz/kümeleşme ölçüsü aynı sayıya bağlanmış. Bu, raporun döngüsellik notunu (:83) somutlaştırıyor ama açıkça yazılmamış.
5. **rapor4 tablosundan sapmalar, hepsi gerekçeli:** yaya yolu yoğunluğu (market) ve yol ağı (ticari ofis) karar 1 (OSM) nedeniyle dışlanmış. Durak yakınlığı ve teknopark bekleyende. "Metrobüs erişimi" için Overture'da ayrı kategori yok. Ulaşım `bus_station` + `train_station` + `metro_station` ile tanımlı ve bunu rapor kabul ediyor (:79). Ticari ofise `nufus`, `poi`, `isik`, `okul_universite` eklenmiş; bunlar rapor4 tablosunda yok, ama tablo yalnızca başlangıç noktası (kural 2).
6. **Vekil etiketleri:** `vekil_neyin_yerine` değerleri kural 2'deki iki etiketin ("gündüz nüfusu", "hane sayısı") dışında da kullanılıyor: "nitelikli işgücü havuzu" (yazilim_ofisi.json:32) ve "işgücü havuzu" (:84). Anlamca makul, şema dışı değil. Adım 5.3'te gruplama yapılacaksa etiketler tekleştirilmeli.
7. **Doğrulama komutu yeniden üretilemiyor:** kategori sayımı ve kontrol betikleri yalnızca `<geçici dizin>/yaz.py` ve `kontrol_p.py` adıyla anılıyor (model-faz5-profiller.md:42,66). Betik içeriği ya da ham çıktı rapora konmamış. Sayılar bağımsız sayımla birebir tuttu, ama kural 6-7 "komut ve çıktı" istiyor. Sayım kodunun kısa bir parçası rapora eklenmeli.
8. Raporun "otobüs durağı yok sayılabilir" ifadesi (:79) belirsiz. `bus_station` 483 kayıt; muhtemelen terminal ve istasyon, durak değil. Bu doğrulanmadı.

## Düzeltme listesi (RED için)
1. `models/profiller/market.json` dosyasındaki `rakip_kumelesme.kategoriler` için market kategorilerini (supermarket, grocery_store, convenience_store, discount_store, superstore) places dosyasında kodla sayın; komutu ve çıktıyı `reports/model-faz5-profiller.md` içindeki kategori tablosuna ekleyin.
2. `supermarket` (0 kayıt) için kural 6'ya uyun: profil listesinden çıkarın. `tools/poi_cek.py` değişmez; bu yalnızca profil kaydını etkiler, mevcut sütunlar değişmez. Çıkarırken `kural` ya da `gerekce` alanına "süpermarket formatı bu sürümde yalnızca superstore (267) ile beslenir; tools/poi_cek.py listesi supermarket'i şema için tutar" notunu yazın. Kategoriyi tutmak isteniyorsa bu, kullanıcının yazılı istisna kararı olmalı; ajan kendisi tutamaz.
3. Rapordaki Doğrulama bölümüne kategori sayımı için çalıştırılabilir komut parçasını ve ham çıktıyı ekleyin (bulgu 7).
4. (Önerilir, engelleyici değil) Bilinmeyenler bölümüne bulgu 3 ve 4'teki örtüşmeleri (yazılımda coworking_space, ticari ofiste ofis_yogunlugu'nun çift rolü) birer satırla ekleyin.

Ağırlık değerleri bu denetimin konusu değildir; düzeltme turunda değiştirilmemelidir.

## Kullanıcının karar vermesi gereken noktalar
- Kafe-restoranda `kumelesme` (0,15) ile `rakip_huff` (−, 0,10) aynı kategorileri kullanıyor. Hangisi kalsın, ya da ikisi de kalsın mı? (bulgu 2)
- Üç yeni türdeki ağırlıkların tamamı ve kümeleşme eşikleri dayanaksız (`varsayilan`, `esik: null`). Onay, değişiklik veya Adım 5.3'te duyarlılık taraması gerekiyor.
- `supermarket` kategorisi profilden çıkarılsın mı, yoksa yazılı istisnayla tutulsun mu? (düzeltme 2)

## Kullanıcıya bakılacaklar
1. `models/profiller/kafe_restoran.json:76-93`: kümeleşme ile Huff rakip bileşeninin aynı kategorileri ters işaretle kullanması.
2. `models/profiller/market.json:76-87`: `supermarket` kategorisi ve süpermarket formatının yalnızca `superstore` (267 kayıt) ile beslendiği bilgisi.
3. Üç yeni profildeki ulaşım bileşeninin dayanağı. `metro_station` yalnızca 27 kayıt ve metrobüs kategorisi yok. Bu zayıflık ticari ofiste 0,20 ağırlıkla sıralamayı güçlü etkileyebilir.
