Karar: KABUL

# Değerlendirme: faz1-araclar-degisiklik2 (Revizyon A dahil)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-28.
Görev: tasks/faz1-araclar-degisiklik2.md. Düzeltme görevi: tasks/faz1-araclar-degisiklik2-duzeltme1.md (4 RED maddesi; ayrıca yönetici kararıyla eklenen "genel merkezi", "holding", "e ticaret").
Tur 1 kararı RED'di (aşağıda özet olarak duruyor). Tur 2 kararı KABUL.
Bu düzeltme Değişiklik 3 ile aynı koşuda yapıldı. Değişiklik 3'ün kararı ayrı dosyada: reports/degerlendirme-faz1-araclar-degisiklik3.md.

## Tur 2

### T2-1. pytest
- `python -m pytest -q` sonucu: `44 passed in 2.76s`.
- `--collect-only` dağılımı: tests/test_poi_cek.py 16, tests/test_h3_indirge.py 10, tests/test_viirs_cek.py 10, tests/test_nufus_cek.py 4, tools/test_huff.py 4.
- Rapordaki pytest bloğunda 44 nokta ve "44 passed" var; poi bloğunda 16 nokta ve "16 passed". Elle düzenlenmiş olduğuna dair bir iz yok.
- Yeni test `test_guvenli_ek_ifadeler` şunları sınıyor: "Migros E-Ticaret", "X Holding" ve "Y Genel Merkezi" çıkarılır; "Holdingstore Market", "Aydınlı Group Marketleri" ve "Depo Market" çıkarılmaz.

### T2-2. Bağımsız yeniden üretim
Betik: scratchpad/denetle_d2d1_d3.py. Proje betikleri çağrılmadı. Market alt kümesini güncel places dosyasından (432.251 satır) baştan ürettim; mağaza dışı listesi olarak 16 ifadeyi tam kelime eşleşmesiyle kullandım.

| Ölçü | Ajan | Benim hesabım | Sonuç |
|---|---|---|---|
| Kategori + kapalı süzgeci sonrası | 9.646 | 9.646 | Tamam (siyasi süzgeç market adaylarını değiştirmemiş) |
| Çıkarılan mağaza dışı | 31 (bilinmiyor 21, isim kuralı 8, brand 2) | 31 (bilinmiyor 21, isim kuralı 8, brand 2) | Tamam |
| Yeni 3 ifadeyle gelen kayıtlar | 8 | 8: E-ticaret 2, İstanbul Meyve Sebze ... Derneği Genel Merkezi 2, Kutlu Holding, Ağam Holding, Migros E-Ticaret (brand), Hakmar Mağazacılık Genel Merkezi (brand) | Tamam |
| Market satırı | 9.615 | 9.615; id benzersiz; id kümesi aynı | Tamam |
| `zincir`, `zincir_kaynak`, `format`, `nokta_turu` | - | 9.615 kayıtta fark 0 (dört sütunda da) | Tamam |
| zincir bilinmiyor | 3.620 | 3.620 (0,376495) | Tamam |
| zincir_kaynak brand / isim_kurali / bilinmiyor | 5.502 / 493 / 3.620 | 5.502 / 493 / 3.620 | Tamam |
| format mahalle market / süpermarket / indirim | 9.223 / 264 / 128 | 9.223 / 264 / 128 | Tamam |
| nokta_turu magaza / toptan | 9.560 / 55 | 9.560 / 55 | Tamam |
| Market lisansı (kayıt bazlı) | Overture 9.615, ATP 4.752, meta 4.434, Foursquare 260, Microsoft 169 | aynı | Tamam |
| Kümede kalan "group" / "depo" kaydı | 21 (15 / 6) | 21 (15 / 6) | Tamam |
| Market kümesinde siyasi kategorili kayıt | 0 | 0 | Tamam |

### T2-3. RED maddeleri
| No | Madde | Sonuç | Kanıt (reports/model-araclar.md) |
|---|---|---|---|
| 1 | Eski "44 kayıt / 3 brand" ifadesi ve "group gerçek marketleri çıkarmış olabilir" ifadesi | Yapıldı | Satır 905: "[GEÇMİŞ, Revizyon A öncesi ...] Güncel: 31 = 21 + 8 + 2". Satır 908: Revizyon A sonrası ters risk sayıyla yazılmış (11 kayıt = 5 açık + 6 belirsiz). |
| 2 | Lisans sayımları güncel kümeyle | Yapıldı | Satır 1251'de 9.615 kayıtlık sayımlar var; s3.py çıktısı satır 393-395'te. Benim sayımımla birebir aynı. |
| 3 | "Kurallar" listesi ve "Değişiklik 1'e bak" yönlendirmeleri | Yapıldı | Satır 633: güncel 16 ifade ve değişikliklerin tarihçesi. Satır 1142 ve 1155 artık "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümünü gösteriyor. |
| 4 | Bilinçli takas, sayı, kod ve çıktıyla | Yapıldı | Satır 18-19 ve 367-392 (Çıktı 4): 21 kayıt = 10 market gibi + 5 açık mağaza dışı + 6 belirsiz. Depoların kaldığı açıkça yazılmış. Sınıflama benimkiyle aynı. |
| Y | Yönetici kararı: 3 ek ifade ve testleri | Yapıldı | tools/poi_cek.py `MAGAZA_DISI_IFADELER` 16 ifade içeriyor; "group" ve "depo" geri eklenmemiş. Test mevcut. Eski → yeni sayılar satır 27-46'da. |

### T2-4. Engelleyici olmayan küçük metin kalıntıları
1. Satır 636 ("Kurallar" 4. madde): "Listeye ek yapmadım" ifadesi kalmış. Düzeltme 1'de 3 ifade eklendiği için artık geçerli değil.
2. Satır 428: GEÇMİŞ etiketli Revizyon A bölümünde 13 ifadelik liste "Güncel liste" diye anılıyor. Başlık geçmiş olduğunu söylediği için yanıltıcı değil, ama "o zamanki liste" demek daha temiz olur.
3. Satır 1268 (Bilinmeyenler): "güncel işlenişi Değişiklik 2 bölümündedir" diyor. Doğru yer: "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümü.

Bu üçü sayı içermiyor ve okuma rehberi (satır 3-6) güncel sayıların yerini açıkça gösteriyor. Bu yüzden RED nedeni değil.

### T2-5. Gerileme
- Nüfus dosyaları değişmemiş (13:35:08).
- places dosyası Değişiklik 3 kapsamında bilerek yeniden yazılmış: yeni SHA-256 ilk 16 hane 0f646cb9be45f45b, 74.351.785 bayt. Ayrıntı Değişiklik 3 dosyasında.
- Market parquet: 1.660.184 bayt (14:18:44).
- h3 dosyaları: 13:53:23. viirs dosyaları: tools 14:13:03, tests 14:12:54. Bunlar ayrı görevlere ait (faz1-h3-arac-duzeltme2, faz1-viirs-arac-duzeltme1/2). poi_cek.py'nin bu koşudaki değişiklik zamanı 14:17:58, yani hepsi bundan önce değişmiş. model-ajani'nın bu dosyalara dokunduğuna dair bir kanıt yok.
- data/firma/ boş ve dokunulmamış.
- Format kuralı ve kategori listesi değişmemiş.

### Tur 2 gerekçesi
Dört RED maddesi ve yönetici kararı uygulanmış. Kod ve veri bağımsız yeniden üretimle birebir doğrulandı. Rapordaki güncel sayılar doğru ve geçmiş/güncel ayrımı korunuyor. Kalan üç kalıntı sayı içermeyen metin ayrıntıları.

## Tur 1 (geçmiş; Karar: RED)
- Kod ve veri doğruydu: 9.623 kayıtta fark 0; çıkarılan 23 kayıt = 15 bilinmiyor + 8 isim kuralı.
- RED nedenleri: güncel bölümlerde işaretsiz eski sayılar vardı (satır 489 "44 / 3 brand", satır 830 lisans 9.646, satır 217 eski liste, satır 721/735 yönlendirmeler). Ayrıca "bilinçli takas" sayıyla verilmemişti.
- Hepsi Tur 2'de giderildi.

## Kullanıcıya bakılacaklar
1. Kümede 11 mağaza dışı ya da belirsiz kayıt kalıyor ("group" / "depo"; 5 açık, 6 belirsiz). Hepsi zincirsiz, ama H3 market toplamına giriyorlar.
2. 55 toptan / cash & carry noktası market kümesinde etiketli duruyor (Bizim Toptan 15, Metro 10, Migros 2, Hakmar 1, zincirsiz 27). Rakip sayımına girip girmeyeceğine karar verin.
3. Faz 4 için sayıları yalnızca raporun "Değişiklik 3 ve Değişiklik 2 Düzeltme 1" bölümünden alın. Güncel değerler: market 9.615, bilinmiyor 3.620, BİM 75 (74'ü isim kuralından).
