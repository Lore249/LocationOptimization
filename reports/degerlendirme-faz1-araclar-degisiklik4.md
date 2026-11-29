Karar: KABUL

# Değerlendirme: faz1-araclar-degisiklik4 (tur 1/2): ad tabanlı siyasi teşkilat süzgeci

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Görev: tasks/faz1-araclar-degisiklik4.md (kullanıcı kararı).
Denetlenenler:
- tools/poi_cek.py (`SIYASI_AD_IFADELERI`, `partisi_iceriyor`, `siyasi_ad_mi`, `siyasi_maske`, `places_suz`)
- tests/test_poi_cek.py
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (yerinde yeniden yazıldı)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet
- data/KUNYE.md
- reports/model-araclar.md ("Değişiklik 4")

Bağımsız betikler (scratchpad): denetle_d4.py ve denetle_d2d1_d3.py, ayrıca iki kısa satır içi sayım. Proje betikleri çağrılmadı. Kural kendi normalizasyonum ve regex'imle yeniden kodlandı. Bu değerlendirmede ve betik çıktılarımda hiçbir "partisi" kaydının adı yer almıyor; yalnızca sayı ve kategori var.

## Özet gerekçe
Kural görev dosyasına birebir uygun kodlanmış ve testlerle sınanmış. Güncel places dosyasında "partisi" ile bir teşkilat ifadesini birlikte taşıyan kayıt kalmamış. Tutulan 33 kayıt kurala uygun tutulmuş.

Sayılar kendi içinde ve Değişiklik 3 ölçümümle tutarlı:
- aday 58 = çıkarılan 25 + tutulan 33
- places 432.251 → 432.226

Ek kontroller:
- Market kümesi değişmemiş. 1 baytlık farkın nedeni pandas index sütunu; içerik aynı.
- `.tmp` artığı yok.
- Raporda siyasi kayıt adı yok.
- Metin kalıntıları temizlenmiş.

## 1. pytest
- `python -m pytest -q` sonucu: `47 passed in 2.79s`.
- `--collect-only` dağılımı: tests/test_poi_cek.py 18, tests/test_viirs_cek.py 11, tests/test_h3_indirge.py 10, tests/test_nufus_cek.py 4, tools/test_huff.py 4.
- Yeni testler `test_siyasi_ad_suzgeci` ve `test_siyasi_ad_maske_ve_places_suz`. Kurgusal adlar kullanılmış ("Örnek Partisi ..."):
  - İlçe Başkanlığı, Gençlik Kolları, Genel Merkezi ve Seçim İrtibat Bürosu içeren adlar çıkarılıyor.
  - "Doğum Günü Partisi Organizasyon", "Partisiz Kafe" ve "Genel Merkez Ofisi" tutuluyor.
  - `places_suz` sentetik dosyayı yerinde yazıyor.
- Gerçek parti adı kullanılmamış. Rapordaki pytest bloğunda 47 nokta ve "47 passed" var; poi bloğunda 18 test.

## 2. Bağımsız kural denetimi (güncel places, 432.251 → 432.226)
| Kontrol | Sonuç |
|---|---|
| places satırı / metadata | 432.226; `geo` ve `schema_versions` korunmuş |
| Kategori siyasi (Değişiklik 3 kümesi) kalan | 0 |
| Adında "partisi" (tam kelime) geçen kayıt | 33 |
| "partisi" + 10 teşkilat ifadesinden biri (tam kelime) kalan | 0 |
| Tutulan 33'ün taxonomy.primary dağılımı | social_or_community_service 9, printing_service 5, real_estate_service 3, charity_organization 3, party_and_event_planning 2, non_governmental_association 2, professional_service 2, auditorium 1, public_plaza 1, public_utility 1, party_supply_store 1, flowers_and_gifts_store 1. Rapor satır 26 ile birebir aynı |
| Çıkarılan 25'in dağılımı (Değişiklik 3 ölçümümdeki 58 adayın dağılımı eksi tutulan 33) | social_or_community_service 7, printing_service 5, real_estate_service 4, non_governmental_association 2, party_and_event_planning 2, event_venue 1, real_estate_agent 1. Rapor satır 25 ile tutarlı |
| Market kümesinde "partisi" adayı | 0 |

Kural kodu (`siyasi_ad_mi` = `partisi_iceriyor` VE `eslesen_teskilat_ifadeleri`) görevdeki 10 ifadelik listeyle aynı ve tam kelime eşleşmesi kullanıyor (" ifade " biçimi). `siyasi_maske` kategori süzgeciyle VEYA bağlantısı kuruyor. `places_suz` artık `names` sütununu da okuyor.

## 3. Yanlış pozitif olasılığı (çıkarılan 25; 3'ü etkinlik/mekân kategorili)
Süzgeç öncesi kayıtlar saklanmadığı için (bu görevin gereği) çıkarılan 25 kayda doğrudan bakamadım. Değerlendirmem kural mantığına ve tutulan kayıtlara dayanıyor:
- Çıkarma için hem "partisi" hem de güçlü bir teşkilat ifadesi gerekiyor. Ajanın ifade başına sayımına göre çıkarılanlar yalnızca şu ifadelerle eşleşmiş: ilçe başkanlığı 15, teşkilatı 5, gençlik kolları 2, il başkanlığı 2, irtibat bürosu 1, seçim irtibat bürosu 1 (bir kayıt iki ifadeyle). Listenin en zayıf ifadeleri olan "genel merkez" ve "genel merkezi" hiçbir çıkarımda kullanılmamış.
- "Partisi" ile ilçe/il başkanlığı, teşkilatı ya da gençlik kolları birlikte, etkinlik işletmesi adında olağan değil. Overture'un "party" kelimesi nedeniyle parti birimlerini party_and_event_planning ya da event_venue olarak sınıflaması beklenen bir hata türü.
- Tutulan 33 kaydın hiçbiri etkinlik veya hizmet kelimesi içermiyor (doğum, günü, organizasyon, kutlama, davet, kına, nişan, matbaa, baskı, emlak vb.: 0 kayıt). Bu bbox'ta "partisi" adlı etkinlik işletmesi nüfusu çok küçük görünüyor.
- Sonuç: 3 etkinlik/mekân kategorili çıkarımın yanlış pozitif olma olasılığı düşük. Bu doğrudan doğrulama değil, çıkarımdır. Rapor (satır 28 ve 99) durumu dürüstçe "doğrulanamaz" diye yazıyor.

Tur 1 notumu düzeltiyorum: Değişiklik 3 değerlendirmesinde 58 aday için "bir kısmı etkinlik ya da baskı hizmetidir" yazmıştım. Tutulan 33'te etkinlik kelimesi 0 çıktı. printing_service ve real_estate_service kategorileri yalnızca kaynağın kategori etiketi; ad düzeyinde etkinlik ya da hizmet olduklarına dair bir kanıt yok.

## 4. Yanlış negatif olasılığı (tutulan 33; bilgi amaçlı, kural kullanıcı kararı)
Tutulan 33 kayıtta listede olmayan teşkilat benzeri kelimeleri saydım (yalnızca sayı, ad yok):

| Kelime | Sayı |
|---|---|
| temsilciliği | 4 |
| il / ilçe (tek kelime) | 9 |
| seçim | 2 |
| bürosu | 1 |
| merkez* | 3 |
| başkanlığı (tek başına), teşkilat (eksiz), irtibat, kolları | 0 |

Daha geniş bir örgütsel kelime kümesiyle (temsilcilik, il/ilçe/belde/mahalle, seçim, büro, merkez, kurulu, yönetim, birimi, şube, koordinatörlüğü, başkan, ocağı, derneği) 33 kaydın 16'sında en az biri geçiyor, 17'sinde hiçbiri geçmiyor. Bu 16 kaydın kategorileri: social_or_community_service 7, real_estate_service 3, printing_service 2, auditorium 1, public_utility 1, party_and_event_planning 1. "il" ve "merkez" gibi kelimeler adres parçası da olabilir; bu sayı bir üst sınır göstergesidir.

Rapor (satır 98) "33 kaydın bir kısmı siyasi olabilir" diyor ama sayı vermiyor. Görev yalnızca aday/çıkarılan/tutulan sayılarını ve kategori dağılımlarını istiyordu; bunlar verilmiş. Bu yüzden RED nedeni değil.

## 5. `.tmp` dosyası
- Şu anda data/ham/overture/ altında yalnızca iki dosya var: marketler parquet (1.660.183 bayt) ve places parquet (74.306.437 bayt).
- Projede (`find . -name '*.tmp'`, .venv hariç) ve oturumun geçici dizin ağacında `.tmp` dosyası yok.
- `places_suz` önce `places_...parquet.tmp` yazıyor, sonra `os.replace` ile yerine koyuyor. Dizinin değişiklik zamanı (14:28:21) places dosyasınınkiyle (14:28:21.23) aynı.
- VIIRS değerlendiricisinin 14:28'de gördüğü dosya büyük olasılıkla bu yazma sırasındaki geçici dosyaydı; artık yok. Kalıcı bir artık yok. İçeriği incelenemedi, çünkü dosya mevcut değil.

## 6. Market parquet 1 bayt farkı
- İçerik aynı. Güncel places'ten baştan ürettiğim market kümesi dosyayla birebir aynı: 9.615 satır, id kümesi aynı, `zincir`, `zincir_kaynak`, `format` ve `nokta_turu` 4 sütunda fark 0.
- Bütün sayımlar Değişiklik 3 sonrasıyla aynı: bilinmiyor 3.620; brand/isim/bilinmiyor 5.502/493/3.620; format 9.223/264/128; magaza/toptan 9.560/55; lisans Overture 9.615, ATP 4.752, meta 4.434, Foursquare 260, Microsoft 169.
- `geo` bbox değişmemiş: [28.5028, 40.80012, 29.496071, 41.270914].
- Nedeni: dosya 23 sütun içeriyor; bunlardan biri `__index_level_0__` (pandas index_columns). Bu sütun market kaydının places dosyasındaki satır numarasını saklıyor. 25 kayıt çıkarıldığı için sonraki satır numaraları kaydı.
  - Örnek: "Migros Kıraç Toptan" 20.754 → 20.753; "Migros Toptan" 418.173 → 418.148 (25 kayma); "Bereket Toptan ..." 430.855 → 430.830.
  - Değişiklik 3 çıktısındaki numarayla karşılaştırıldı; çıkarılan kayıtlardan önce gelen "Gezer Avcılar Toptan Satış" 9.832'de sabit kalmış.
  - Sıkıştırılmış index sütunu 1 bayt farklı çıkıyor. Fark yalnızca index sütununda; veri sütunları aynı.
- Rapor "nedeni incelenmedi" diyor (satır 36). Bu, önerilen ek madde 2'de.

## 7. Metin kalıntıları, KUNYE ve rapor
| Kontrol | Sonuç |
|---|---|
| "Listeye ek yapmadım" (eski satır ~636) | Kaldırılmış (grep 0) |
| Geçmiş bölümde "Güncel liste" (eski satır ~428) | Kaldırılmış (grep 0) |
| Bilinmeyenler yönlendirmesi (eski satır ~1268) | Düzeltilmiş: satır 1350 "Değişiklik 3 ve Değişiklik 2 Düzeltme 1 bölümünün A kısmı" |
| Okuma rehberi | Güncellenmiş: places 432.226, market 9.615; Değişiklik 4 eklenmiş |
| Bilinmeyenler'de ad tabanlı süzgeç sınırı | Var (satır 1362) |
| Raporda "partisi" kaydı adı | Yok. Satır 9, 12, 19-21, 53-88 ve 98'deki geçişler yalnızca kural ve sayı. Testlerdeki adlar kurgusal |
| KUNYE Overture satırı | places 432.226; "siyasi kategoriler ve parti teşkilatı adları çıkarıldı: ... 460 + ... 25 kayıt, diskte tutulmaz"; market 9.615 |
| KUNYE WorldPop satırı | Önceki metinle birebir aynı |
| KUNYE diğer satırlar | "Faz 1 VIIRS satırı (veri-ajani)" bölümü eklenmiş. Bu veri-ajani'nın işi; model-ajani'nın görevine ait değil, Overture/WorldPop satırlarını etkilemiyor |
| Places lisans sayımı (rapor satır 39) | Overture 432.226; meta 393.627 (−23); Foursquare 18.390 (−2). Toplam 25 kayıtla tutarlı |

## 8. Gerileme ve sınırlar
- Nüfus dosyaları değişmemiş.
- places bilerek yeniden yazılmış: SHA-256 ilk 16 hane e0217f7f4cdc44d4, 432.226 satır.
- data/firma/ boş ve dokunulmamış.
- h3 ve viirs dosyaları bu görevin dosyası değil (viirs testleri 11'e çıkmış; ayrı görev).
- Çıkarılan kayıtlar hiçbir dosyada saklanmıyor.
- Ciro tahmini, sıralama iddiası ve siyasi değişken kullanımı yok.

## Önerilen ek (engelleyici değil; bir sonraki rapor güncellemesinde)
1. Satır 98'deki "33 kaydın bir kısmı siyasi olabilir" ifadesine sayı eklensin: 33 kaydın 16'sı örgütsel kelime içeriyor (temsilciliği 4, il/ilçe 9, seçim 2 vb.) ve hiçbiri etkinlik kelimesi içermiyor.
2. Satır 36'daki "1 baytlık farkın nedeni incelenmedi" ifadesi şöyle güncellensin: fark pandas index sütunundan geliyor (places satır numaraları 25 kaydın çıkarılmasıyla kaydı), veri sütunları aynı.

## Kullanıcıya bakılacaklar
1. Tutulan 33 "partisi" kaydının 16'sı listede olmayan örgütsel kelimeler içeriyor (temsilciliği, il/ilçe, seçim, büro vb.). Bunlar parti birimi olabilir ve `poi_toplam`'a giriyor (market kümesinde 0). Listeye "temsilciligi" gibi ifadeler eklenip eklenmeyeceğine karar verin.
2. Çıkarılan 25 kaydın 3'ü etkinlik/mekân kategorili. Kural mantığına göre yanlış pozitif olasılığı düşük, ama adlar saklanmadığı için doğrudan doğrulanamaz.
3. Market kümesi bu değişiklikten etkilenmedi (9.615). Faz 4 için sayılar raporun "Değişiklik 4" ve "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümlerinden alınmalı.
