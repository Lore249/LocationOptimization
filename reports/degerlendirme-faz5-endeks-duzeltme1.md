Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.3b, düzeltme 1 (endeks)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-10. Görev: `tasks/faz5-endeks-duzeltme1.md`. Önceki karar: `reports/degerlendirme-faz5-endeks.md` (RED, 5 madde).
Denetlenen dosyalar: `reports/model-faz5-endeks.md` (yeniden üretildi), `tools/endeks.py`, `tools/endeks_calistir.py`, `tests/test_endeks.py`, `models/endeks_form_karsilastirma_istanbul.json` (yeni).

Özet: RED listesindeki beş maddenin beşi de karşılanmış. Tanı tablosundaki ve A/B/C/D form karşılaştırmasındaki sayıları üç kümeleşme profili için kendi kodumla baştan hesapladım; hepsi raporla birebir aynı çıktı. Ana çıktılar değişmemiş. Form ve T seçilmemiş, yalnızca seçenek olarak sunulmuş. Aşağıda kalan küçük ifade sorunları engelleyici değil.

## 1. Kontrol tablosu

| # | Ölçüt | Rapor / ajan | Benim değerim | Sonuç |
|---|---|---|---|---|
| 1 | pytest | 308 geçti | `308 passed in 29.66s`; `tests/test_endeks.py` içinde 30 test (24 eski + 6 yeni: `t_pozitif`, A/B/C/D formu, g(0) = g(2T), en yoğun %1, sayım tablosu, sentetik `form_karsilastir`) | GEÇTİ |
| 2 | Null bayt, kontrol karakteri, ağ/silme/kabuk komutu | — | 3 dosyada NUL = 0, kontrol karakteri = 0. `requests/urllib/http/socket/remove/unlink/rmtree/subprocess/os.system/shutil/eval/exec/firma/uzman` için eşleşme yok | GEÇTİ |
| 3 | `kaynak_ad_duzelt` kaçışı | `""` | `tools/endeks_calistir.py:40` `gecici = ""`, `:41` `"i̇"`. Kaynakta görünmeyen U+E000 baytı kalmamış. Görev dosyası işlevi `tools/endeks.py` içinde sanıyor; gerçekte `endeks_calistir.py` içinde, doğru yerde düzeltilmiş | GEÇTİ |
| 4 | Ana çıktılar değişmedi (SHA-256) | 16 dosya, önce = sonra | Kendi `sha256sum` sonucum, raporun tablosundaki 16 öneki tutuyor (6 endeks parquet'i, 4 profil, `agirliklar.json`, `endeks_ozet_istanbul.json`, 3 `skor_*`, `firsat_skoru`). Not: ilk denetimde SHA almamıştım. Bu yüzden içeriği bağımsız olarak doğruladım: ilk denetimdeki yeniden hesap betiğimi yeniden çalıştırdım, 6 parquet'te ham, endeks, sıra, p5/p95 ve `ayirt_edilemez` farkı yine 0. Değişiklik zamanları da hâlâ 2026-12-08 10:55-10:56 | GEÇTİ |
| 5 | Ana davranış aynı (yeni kodla) | "ana davranış aynı" | Güncel `calistir_profil` fonksiyonunu dosya yazmadan, bellekte çalıştırdım. `ticari_ofis` ve `market_indirim` için tüm sayısal sütunlarda maks fark 0,0; sütun sırası ve `ayirt_edilemez` aynı | GEÇTİ |
| 6 | Yeni kod yalnızca izinli dosyaya yazıyor | — | `form_karsilastir` yalnızca `models/endeks_form_karsilastirma_<sehir>.json` yazıyor (`:373`); ana yol (`to_parquet`, özet JSON) değişmemiş | GEÇTİ |
| 7 | Tanı, ticari ofis T = 1 | x = 0/1/2/3 → 0,503 / 0,950 / 0,503 / 0,093; x = T grubu 1.814; ilk 20/100/500'de x = T: 20/100/492; en yoğun %1 sıra ortancası 3.367 (en iyi 2.344); en yüksek 10 hücre 2.462–5.781; x = 2T 830; x > 2T 1.925 | Hepsi aynı (en yoğun %1 = ceil(0,01 × 18.071) = 181 hücre, raporun tanımı) | GEÇTİ |
| 8 | Tanı, diğer satırlar | ofis T = 0/3/5; yazılım T = 0/1/4/9; kafe T = 2/18/55/87 | 11 satırın hepsinde x = T grubu, ilk 20/100/500, yoğun %1 ortancası, en iyi sıra, en yüksek 10'un sıra aralığı, x = 2T ve x > 2T eşleşti (ör. yazılım T = 1: 1.639; 20/100/394; 2.403 (965); 1.008–3.296; 889; 2.631) | GEÇTİ |
| 9 | A/B/C/D, ticari ofis | Spearman 1/0,9624/0,9553/0,9554; örtüşme 1/0/0/0; yoğun %1 ortancası 3.367/4.347/285/193; ilk 20 sayım ortancası 1/4/12,5/26,5 | aynı | GEÇTİ |
| 10 | A/B/C/D, yazılım ofisi | 1/0,9694/0,9682/0,9682; 1/0/0/0; 2.403/3.696/494/396 | aynı | GEÇTİ |
| 11 | A/B/C/D, kafe-restoran | 1/0,9700/0,9486/0,9490; 1/0,20/0/0; 3.001/4.012/208/144 | aynı; pozitif sayımlarda p75: kafe 36, ofis 4, yazılım 6 | GEÇTİ |
| 12 | RED 1: tanı tablosu ve profil gerekçesiyle çelişki | Bölüm 2.2 | Üç profilde, her aday T için tablo var: sayım dağılımı (0 payı dahil), en az 10 sayım değeri, x = 2T satırı. "Profil gerekçesiyle çelişki (açıkça)" paragrafı da var | GEÇTİ |
| 13 | RED 2: ilk 20 notu | kafe, ofis, yazılım | Rapor satır 667, 698 ve 729'da şu not var: "Sıra aralığı yalnızca ağırlık belirsizliğini içerir; kümeleşme eşiği/formu belirsizliğini içermez…" | GEÇTİ |
| 14 | RED 3: Bilinmeyenler ve Kullanıcı kararları | — | "Ölçüt yok" cümlesi yeniden yazılmış: tanı ve form bölümlerine atıf yapıyor; kalan belirsizliğin etiket/doğrulama eksikliğinden geldiğini söylüyor. Kullanıcı kararları başında "Ajan seçim yapmaz; aşağıdakiler seçenektir" yazıyor. Form (A/B/C/D) ve T tanımı ayrı seçenekler olarak verilmiş. Bölüm 2.3'teki "Değerlendirme (gözlem; seçim değildir)" paragrafı bir seçeneği önermiyor | GEÇTİ |
| 15 | RED 4: mahalle market hücre düzeyinde | 6 hücre: 17/21, 18/24, 19/22, 21/6, 24/12, 44/20 | Altı hücrenin yeni sırası ve Faz 2 sırası aynı (koordinatörün yazdığı 22→19, 21→17, 24→18, 6→21, 12→24, 20→44 eşleşmeleri doğru). Ham skorlar ve 30 bileşen yüzdeliği (Faz 2 → yeni) 4 ondalıkta aynı. Çıkan hücre 1.582, giren 248; çıkanların en iyi Faz 2 sırası 529, girenlerin en iyi yeni sırası 7.335. Nüfus medyanı: çıkan 2.227, giren 14, yeni aday 1.808. Ortalama kaymalar (ör. cekim 0,0086) aynı. 16.-24. sıra ham aralığı 0,0025; 20. ile 21. sıra farkı 0,00008; rakip = 0 payı %49,8. Altında kalan çıkan/giren sayısı (`891ec911a8bffff`): nufus 1.582/248, cekim 1.289/248 | GEÇTİ |
| 16 | RED 5: "sıfıra yakın" | 0,00 | Raporda "sıfıra yakın" ifadesi kalmamış | GEÇTİ |
| 17 | Mutlak yerel yol | — | Rapor ve yeni JSON'da sürücü yolu, `Users`, `Desktop` ya da `AppData` eşleşmesi yok | GEÇTİ |
| 18 | Ciro, siyasi veri, OSM, "başarılı" | — | "Ciro" ve "satış" yalnızca olumsuzlama bağlamında geçiyor; siyasi ifade yok; "başarılı" yalnızca "kararı değerlendiriciye aittir" cümlesinde geçiyor | GEÇTİ |
| 19 | Form ve T seçilmedi; ağırlıklar ve profiller değişmedi | — | Profil SHA'ları aynı; ana T hâlâ p75 "varsayılan başlangıç"; JSON `meta.uyari` "form ve T seçilmedi" diyor | GEÇTİ |

## 2. Bulgular (engelleyici değil)

1. Bölüm 7'de çıkan 1.582 hücre için "hepsi ilçesiz" deniyor. Bu hücrelerin hepsinde kategori dosyasında `adm2_pcode` boş, yani hiçbiri bir İstanbul ilçesine düşmüyor. Ancak karar 16'ya göre bu grup hem il dışı (Kocaeli) hücreleri hem de ilçesiz kıyı hücrelerini kapsıyor. Doğru ifade "il dışı veya ilçesiz" olmalı.
2. Bölüm 7'nin son paragrafında hücreler "(16283)", "(7305)" gibi açıklamasız sayılarla anılıyor; bunlar büyük olasılıkla satır indeksi. Tablolarda h3 kimliği kullanılmış; bu sayılar okuru şaşırtabilir.
3. Bölüm 2.3'teki "Değerlendirme" paragrafı, verileri yukarıda olduğu hâlde "aşağıdaki tablolarda" diyor. Küçük bir ifade hatası.
4. Önceki denetimde engelleyici olmayan bir not olarak yazdığım "Kapı 5 listesi `tasks/kapi-kontrol-listesi.md` dosyasında yok" durumu sürüyor. Bu adımın kapsamı dışında, kapıdan önce eklenmesi gerekiyor.

## 3. Yöntemle ilgili not

Yeni sayılar önceki tespitimi doğruluyor ve genişletiyor:
- **A ve B formları:** en yoğun kümeleri binlerce sıra aşağı itiyor. B ile T'yi pozitif sayımlardan seçmek de bunu düzeltmiyor (ofiste yoğun %1 sıra ortancası 4.347).
- **C ve D formları:** yoğun kümeleri üst yüzlere taşıyor (sıra ortancası 144-494). İlk 20 Fatih, Şişli ve Beyoğlu'na kayıyor, ama kafe-restoran profilindeki "doygunlukta olumsuz" gerekçesini uygulamıyorlar.
- **Spearman yanıltabilir:** tüm adaylarda Spearman 0,95-0,97 olmasına karşın A dışındaki formların ilk 20 örtüşmesi 0 (kafe B'de 0,20). İlk 20 listesini fiilen form ve T seçimi belirliyor.

Rapor bu durumu doğru ve seçim yapmadan aktarıyor. Karar kullanıcıda (karar 12).

## Kullanıcı kararı gereken noktalar (Kullanıcıya bakılacaklar)

1. Kümeleşme formu (A/B/C/D) ve T tanımı; ticari ofis, yazılım ofisi ve kafe-restoran için ayrı ayrı verilebilir. Önce Bölüm 2.2 ile 2.3'ü okuyun. Ofis ve yazılımda A/B, profilin "kümeleşme olumlu" gerekçesiyle çelişiyor; kafede C/D, "doygunlukta olumsuz" gerekçesini uygulamıyor.
2. C ve D altında ilk 20'nin Fatih, Şişli ve Beyoğlu'na kaymasını haritada yerel bilgiyle karşılaştırın. Maslak ve Levent gibi bilinen iş bölgelerinde Overture ofis ve yazılım sayımları henüz doğrulanmadı.
3. Kapı 5 kontrol listesinin `tasks/kapi-kontrol-listesi.md` dosyasına eklenmesi (şu an yalnızca rapor4'te öneri olarak duruyor).
