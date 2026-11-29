Karar: KABUL

# Değerlendirme: faz1-araclar-degisiklik3 (tur 1/2): siyasi kategorili kayıtların çıkarılması

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Görev: tasks/faz1-araclar-degisiklik3.md. Kullanıcı kararı: siyasi kategoriler çıkarılsın; kayıtlar diskte tutulmasın.
Denetlenenler:
- tools/poi_cek.py (`SIYASI_KATEGORILER`, `siyasi_mi`, `places_suz`, `market_sureci`)
- tests/test_poi_cek.py
- data/ham/overture/places_istanbul_bbox_2026-11-18.parquet (yerinde yeniden yazılmış)
- data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet
- data/KUNYE.md
- reports/model-araclar.md

Bağımsız betikler (scratchpad): denetle_d2d1_d3.py, ayrıca iki kısa satır içi sayım. Proje betikleri çağrılmadı. Bu değerlendirmede yalnızca kategori adları ve sayılar yer alıyor; siyasi kayıtlara ait ad, adres ya da konum yazılmadı.

## Özet gerekçe
- Güncel places dosyasında dört kategori alanının hiçbirinde siyasi kategori kalmamış.
- Siyasi küme açıkça siyasi olan iki değerle sınırlı ve gerekçesi yazılmış. Belirsiz kamu/sivil kategoriler tutulmuş ve raporda listelenmiş.
- Market kümesi bu süzgeçten etkilenmemiş.
- Çıkarılan kayıtlar projede ya da scratchpad'de hiçbir dosyada saklanmıyor. Raporda bu kayıtlara ait ham satır yok.
- Testler geçiyor. KUNYE ve "Faz 1" düzeltmeleri yapılmış.

## 1. Places dosyasında siyasi kategori taraması (bağımsız)
- Dosya: 432.251 satır, id benzersiz. Parquet metadata'sında `geo` ve `schema_versions` korunmuş. Sütunlar (id, geometry, ..., taxonomy, version, bbox) değişmemiş.
- Dört alanın benzersiz değerlerini taradım: basic_category 250, taxonomy.primary 1.165, taxonomy.hierarchy 1.274, taxonomy.alternates 35. Tarama kalıbı: `politic|party|parti|campaign|election|vote|voting|siyas|secim`.

| Alan | Eşleşen değerler (kayıt sayısı) | Sınıf |
|---|---|---|
| basic_category | event_or_party_service 11.407 | Etkinlik hizmeti; siyasi değil |
| taxonomy.primary | party_and_event_planning 10.697, party_supply_store 126, party_equipment_rental 1, kids_recreation_and_party 1 | Etkinlik ve parti malzemesi; siyasi değil |
| taxonomy.hierarchy | Yukarıdakilerin aynısı (event_or_party_service 11.407 dahil) | Siyasi değil |
| taxonomy.alternates | yok | - |

- Sonuç: "politic", "campaign", "election", "vote" ve "siyas" içeren değer kalmamış. `SIYASI_KATEGORILER` = {political_organization, political_party_office} kümesinden herhangi bir alanda değer taşıyan kayıt sayısı 0.
- Çıkarılan 460 kayıt: places 432.711 → 432.251, fark 460. Bu toplam Kapı 1 denetiminin bağımsız ölçümüyle tutarlı (reports/degerlendirme-kapi1.md madde 7 ve 10: basic_category political_organization 460).
- Ajanın 222 + 238 ayrışmasını (taxonomy.primary political_organization 222, political_party_office 238) yeniden üretemedim, çünkü özgün dosya yerinde yeniden yazıldı ve kayıtlar bilinçli olarak saklanmadı. Ajanın süzgeç öncesi çıktısı (rapor satır 77-92 ve 118-120) kendi içinde tutarlı: hierarchy'de political_organization 460, primary toplamı 222 + 238 = 460.
- Küme seçimi makul: iki değer de açıkça siyasi. party_* değerleri etkinlik kategorileri ve doğru biçimde tutulmuş.

## 2. Çıkarılan kayıtlar diskte tutulmuyor mu
- Projede (venv ve .git hariç) parquet, csv, json, geojson, tmp, pkl, feather, gpkg, xlsx ya da txt uzantılı dosya olarak yalnızca iki dosya var: marketler ve places parquet. `.tmp` artığı yok (`places_suz` geçici dosyayı `os.replace` ile yerine koyuyor).
- Görev dosyasından sonra değişen proje dosyaları: market ve places parquet, KUNYE.md, poi_cek.py, test_poi_cek.py, rapor ve değerlendirme md'leri ile başka görevlere ait viirs/h3 rapor ve görev dosyaları. Ek bir veri dosyası yok.
- Ortak scratchpad:
  - Görev sonrası oluşan veri dosyaları yalnızca h3 denetimine ait `denetim/i3_isik.parquet` ve `i3_noisik.parquet`. Her biri 86 satır; sütunlar h3, nufus, poi_toplam, market_*. POI satırı değiller.
  - `denetim/poi.parquet` (37 satır) sentetik test verisi (adlar p0, p1, ...).
  - Ajanın s1-s4.py ve duzelt6.py betikleri yalnızca ekrana yazıyor ya da rapor metnini düzenliyor. Kayıt dışa aktarımı yok.
- "political" kelimesi geçen metin dosyaları: poi_cek.py, test_poi_cek.py, rapor, KUNYE, görev dosyaları, kapı 1 değerlendirmesi ve scratchpad betikleri. Hepsinde yalnızca kategori adları ya da sentetik test değerleri var.
- Raporun Değişiklik 3 bölümünde (satır 21-25 ve 55-149) yalnızca kategori adları ve sayılar var. Siyasi kayıtlara ait ad, adres ya da koordinat yok. Rapordaki ad listeleri market kayıtlarına ait, siyasi kayıtlara değil.

## 3. Belirsiz kategoriler
- Rapor satır 24 ve 122-140'ta (Çıktı 2) tutulan kategoriler sayılarıyla listelenmiş: social_or_community_service 3.378, government_office 2.195, community_and_government 942, non_governmental_association 674, community_center 642, religious_organization 522, student_union 86, labor_union 58, civic_organization 5, private_association 9, homeowner_association 1, government_department 1 ve diğerleri. Rapor bunları "değerlendirilip tutuldu, çıkarma kararı kullanıcıda" diye işaretlemiş.
- Kendi taramam aynı değerleri buldu: primary'de government_office 2.195, non_governmental_association 674, labor_union 58, student_union 86 vb.
- Karar görev dosyasındaki kurala uygun ("government_office siyasi DEĞİLDİR").

## 4. Market kümesi
- Kategori ve kapalı süzgeci sonrası aday kayıt sayısı süzgeçten önce ve sonra 9.646.
- Market kümesinde (9.615) siyasi kategorili kayıt 0.
- Market 9.623 → 9.615 farkının tamamı Değişiklik 2 Düzeltme 1'deki 3 yeni ifadeden geliyor (8 kayıt). Bunu bağımsız olarak yeniden ürettim; ayrıntı degisiklik2 dosyasında.
- `market_sureci` aynı süzgeci savunma amaçlı yeniden uyguluyor; bu zararsız.

## 5. Testler
- `python -m pytest -q` sonucu: `44 passed`. tests/test_poi_cek.py 16 test içeriyor.
- `test_siyasi_kategori_suzgeci` şunları sınıyor: primary, hierarchy ve alternates'te siyasi değer → çıkarılır; government_office → tutulur.
- `test_places_suz_yerinde_yeniden_yazar` şunları sınıyor: dosya yerinde yeniden yazılır (3 → 1, 2 çıkarılır); ikinci koşu zararsız (1 → 1, 0 çıkarılır).

## 6. KUNYE ve rapor etiketleri
- data/KUNYE.md başlığı "Faz 1 kaynak satırları".
- Overture satırı: "places 432251 kayıt (ham 432711; siyasi kategoriler çıkarıldı: political_organization ve political_party_office, 460 kayıt, diskte tutulmaz); market alt kümesi 9615".
- WorldPop satırı önceki metinle birebir aynı. VIIRS satırı eklenmemiş; bu veri-ajani'nın işi.
- reports/model-araclar.md başlığı "Faz 1". "Faz 2" yalnızca satır 9'daki "önceki 'Faz 2' etiketleri düzeltildi" açıklamasında geçiyor; başka etiket kalmamış.
- Raporun Çıktı bölümündeki places (74.351.785 bayt, 432.251 satır) ve market (1.660.184 bayt, 9.615 satır) değerleri `ls` ile doğrulandı.

## 7. Gerileme
- Nüfus dosyaları değişmemiş (13:35:08).
- places dosyası bilerek yeniden yazılmış: yeni SHA-256 ilk 16 hane 0f646cb9be45f45b (eski b685d1b03cd8738d). Değişen tek şey siyasi kayıtların çıkarılması: satır farkı 460; şema ve metadata korunmuş. Places lisans sayımında yalnızca meta 394.110 → 393.650 değişmiş (fark 460).
- h3 ve viirs dosyaları bu görevin değişikliğinden (14:17:58) önce, ayrı görevlerde değişmiş.
- data/firma/ boş ve dokunulmamış.
- Ciro tahmini ve sıralama iddiası yok.

## Engelleyici olmayan not (karar kullanıcının)
Kategori süzgeci yalnızca Overture'un kategori alanlarına bakıyor. Bir siyasi birim başka bir kategoriyle kaydedilmişse yakalanmıyor. Yalnızca sayım yaptım (ad listelemedim): places dosyasında adında "partisi" kelimesi geçen 58 kayıt var. Kategori dağılımı: social_or_community_service 16, printing_service 10, real_estate_service 7, non_governmental_association 4, party_and_event_planning 4, charity_organization 3 ve diğerleri. Bunların bir kısmı etkinlik ya da baskı hizmetidir; kaçının siyasi parti birimi olduğunu ölçmedim. Market kümesinde 0 kayıt. Bu kayıtlar `poi_toplam` sayımına girer. Siyasi değişken olarak kullanılmıyorlar, ama kapalı değişken kuralına daha sıkı uyum isteniyorsa ad tabanlı ek bir süzgeç kullanıcı kararıyla eklenebilir. Rapor bu sınırı yazmıyor; bir sonraki rapor güncellemesinde Bilinmeyenler'e eklenmesi önerilir.

## Kullanıcıya bakılacaklar
1. Siyasi süzgeç yalnızca kategori tabanlı. Adında "partisi" geçen ama başka kategoride kayıtlı 58 POI places dosyasında ve dolayısıyla `poi_toplam`'da kalıyor (market kümesinde 0). Ad tabanlı ek bir süzgeç isteyip istemediğinize karar verin.
2. Belirsiz kamu/sivil kategoriler (government_office 2.195, non_governmental_association 674, labor_union 58 vb.) tutuldu. Sınır sizin kararınız.
3. Özgün places dosyası yerinde yeniden yazıldı. 460 kaydın 222/238 ayrışması artık doğrulanamaz; toplam 460, Kapı 1 ölçümüyle tutarlı.
