Karar: KABUL

# Değerlendirme: faz3-dogrulama (tur 1/2)

Denetim 2026-11-29'da başladı, kullanım limiti nedeniyle kesildi ve 2026-11-30 09:07–09:15 (+0300) arasında tamamlandı. Kesintiden sonra yalnızca eksik adımlar yapıldı.

Kesinti sonrasında dosyaların değişmediğini şöyle kontrol ettim:
- Değiştirilme zamanları: models/dogrulama.json 2026-11-29 15:40:24, reports/model-dogrulama.md 15:41:36, tools/dogrulama*.py 15:36–15:41. Hepsi bağımsız hesabımdan önce; sonradan değişmemiş.
- Girdilerin md5'i bağımsız hesap sırasında ve kesintiden sonra aynı çıktı (madde 10).

Görev: tasks/faz3-dogrulama.md. Ajan raporu: reports/model-dogrulama.md.

Bağımsız kod şu klasörde: (proje dışı geçici klasör)
- dogrulama_bagimsiz.py: tools/dogrulama*.py çağrılmaz. AUC'yi Mann-Whitney ile, yüzdeliği scipy rankdata ile, Spearman'ı scipy ile hesaplar.
- rapor_json.py: rapor ile JSON'u karşılaştırır.

Ajanın çalıştırıcısını yalnızca madde 7 için çalıştırdım; çıktıyı scratchpad'e yazdırdım.

## Kontroller

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | pytest | GEÇTİ | `python -m pytest -q` sonucu `122 passed in 19.78s`. `tests/test_dogrulama.py` tek başına `15 passed`. Sentetik testler: AUC 1/0/≈0,5 ve bağ durumu, ilk-k, aynı bloğun aynı katlamaya düşmesi, seed ile tekrarlanabilirlik, katlama dengesi, ablasyon normalizasyonu. |
| 2 | Pozitif tanımı | GEÇTİ | Kendi sayımım: 14 zincir sütunu kullanıldı, `market_zincir_bilinmiyor` hariç. Evren 19.405 aday hücre. Pozitif **3.462**, taban oran 0,1784. Toptan zincirler (metro, bizim_toptan) hariç tutulunca pozitif **3.454**. İkisi de iddiayla aynı. |
| 3 | Talep skoru (doğrulama sürümü); rakip ve Huff yok | GEÇTİ | Kendi hesabımda bileşenler nufus_10dk, isik ve poi_10dk_market_haric; ağırlıklar 0,35/0,15/0,10, toplam 1'e normalize (0,583 / 0,250 / 0,167); yüzdelik aday hücreler içinde alındı. Ajanın sonucuyla en büyük AUC farkı 6,3e-08. Kod grep sonuçları: tools/dogrulama.py ve tools/dogrulama_calistir.py içinde rakip, çekim, Huff ya da pay sütunu okunmuyor. Bu sözcükler yalnızca satır 34'teki yorumda ve satır 101'deki "KULLANILMADI" tanım metninde geçiyor. Çalıştırıcının okuduğu sütunlar (`yukle`): h3, aday, nufus_10dk, isik, poi_10dk, poi_10dk_market_haric, poi_10dk_gida_haric ve market_zincir_* (bilinmiyor hariç). poi_10dk yalnızca ablasyondaki "BILGI_DONGUSEL" satırında kullanılıyor. |
| 4 | Ana metrikler ve rastgele temel çizgi | GEÇTİ | Kendi değerlerim. **Talep:** AUC 0,9142; ilk-100 / ilk-500 / ilk-1.000 isabeti 0,870 / 0,778 / 0,758; lift 4,88 / 4,36 / 4,25; Spearman 0,5522. **Yalnızca nüfus:** AUC 0,9156; isabet 0,860 / 0,820 / 0,779; lift 4,82 / 4,60 / 4,37; Spearman 0,5539. JSON ile en büyük fark 6,9e-08; toptansız sürüm de eşleşiyor. **Rastgele temel çizgi:** 1.000 deneme yaptım, ama ajandan farklı bir yolla (`rng.random` skorları, seed 20261129). Sonuç: AUC 0,500 [0,489; 0,511], Spearman 0,000 [−0,014; 0,014], ilk-100 0,177 [0,100; 0,260], ilk-1.000 0,178 [0,157; 0,201]. JSON'daki değerler: 0,500 [0,489; 0,510], 0,177 [0,10; 0,25], 0,179 [0,156; 0,202]. Dağılımlar tutarlı. |
| 5 | Blok CV | GEÇTİ | 109 res-6 blok var. Her bloktaki hücrelerin hepsi tek bir katlamada; blok başına en fazla 1 katlama. Katlama başına blok sayısı 22/22/22/22/21. Aynı yöntemle (sıralı blok listesi, `default_rng(20261129).permutation`, i mod 5) katlamaları kendim atadım. Katlama büyüklükleri 4.422 / 4.596 / 3.524 / 3.457 / 3.406, pozitif sayıları 1.090 / 1.033 / 310 / 442 / 587; JSON'la birebir. Katlamalarda talep AUC değerleri 0,895 / 0,881 / 0,923 / 0,917 / 0,944; ortalama 0,912, std 0,025, min 0,881, maks 0,944. JSON ile en büyük fark 1,05e-06. Res-5: 23 blok, talep AUC ortalaması 0,892; katlama değerleri birebir aynı. Rastgele CV kullanılmadığını kodda doğruladım: tools/dogrulama.py satır 58'deki `rng.permutation` blok listesine uygulanıyor. Satır 85'teki permütasyon yalnızca rastgele temel çizgide skorları karıştırıyor. Hücre bazında bölme yok; KFold veya train_test_split yok. Duyarlılık olarak farklı bir blok ataması (seed 1) denedim; katlama AUC'leri 0,903–0,932. |
| 6 | Ablasyon | GEÇTİ | 9 satırın 9'unu kendim hesapladım. cikar_nufus AUC 0,8926 (−0,0216), ilk-1.000 0,597. cikar_isik 0,9181 (+0,0038), ilk-1.000 0,790. cikar_poi 0,9125 (−0,0017). tek_nufus 0,9156. tek_isik 0,8687. tek_poi 0,9026. Gıda hariç POI sürümü 0,9142; poi_10dk sürümü 0,9144. JSON ile en büyük fark: AUC 1,3e-07, isabet 0, Spearman 1,9e-07. |
| 7 | Tekrarlanabilirlik | GEÇTİ | `python tools/dogrulama_calistir.py --cikti <scratchpad>/kapi2/dogrulama_denetci.json` komutunu 2026-11-30 09:08:17'de çalıştırdım. Zaman damgası çıkarılınca JSON içeriği models/dogrulama.json ile aynı (True). models/dogrulama_tekrar.json da models/dogrulama.json ile aynı (True). Bu çalıştırmadan sonra models/dogrulama.json'ın md5'i değişmedi (f16832e6…), yani dosya üzerine yazılmadı. |
| 8 | Rapordaki sayılar dogrulama.json ile eşleşiyor | GEÇTİ | JSON'dan rapordaki biçimle 32 satır ve ifade ürettim; 32'sinin 32'si raporda birebir var. Bunlar: ana tablonun talep ve nüfus satırları (8'er sayı), rastgele satırlar, AUC fark satırı, 5 katlama satırı (8'er sayı), katlama ortalaması ve std, res-5 satırı (7 sayı), 9 ablasyon satırı (6'şar sayı), toptansız duyarlılığın 2 satırı, pozitif sayısı, blok sayıları ve 3 md5. Toplam 100'den fazla sayı. Tablolar tools/dogrulama_rapor.py ile JSON'dan üretilmiş. |
| 9 | Sınırlılıklar ve yasaklar | GEÇTİ | Görev dosyasının istediği sınırlılıkların hepsi raporda var: döngüsellik (Overture), zincir stratejisi, "mevcut mağaza başarılı mağaza demek değildir", etiketsiz ≠ negatif, zincir "bilinmiyor" %37,7 (benim ölçümüm 0,3765), zaman anlık görüntüsü ve nedensellik notu, mekânsal otokorelasyon. Ek olarak 2.619 POI notu (satır 119), nüfus baskınlığı (satır 128), arz tarafının doğrulanmadığı ve "katlamalar model doğrulaması değildir" notu da var. Satır 1 ve 3'te "makullük testi; kanıt değildir" yazıyor. Raporda "başarılı" iddiası yok; "başarı kararı degerlendirici ile kullanıcıya aittir" deniyor. Ciro tahmini, siyasi değişken, öğrenilen ya da kalibre edilen ağırlık yok. |
| 10 | Girdiler değişmemiş | GEÇTİ | Kendi md5 sonuçlarım: h3_istanbul 3f3baa92…, h3_ozellikler b68b50c3…, poi_market_haric 1cd901d2…. Bunlar dogrulama.json'daki `girdi_md5` ile ve Faz 3 POI denetimindeki değerlerle aynı. Git'te izlenen girdiler için `git status` temiz. |

## Küçük notlar (RED nedeni değil)
1. Raporda ve JSON tanımında yazım hatası var: "ETİKSİZ" yerine "ETİKETSİZ" olmalı (model-dogrulama.md satır 8).
2. Katlama tablosundaki ilk-k isabetleri farklı büyüklükteki katlamalarda sabit k ile alınmış. Örneğin 2. katlamada 3.524 hücre ve 310 pozitif var; ilk-1.000 isabeti %28,7. Rapor bu sınırı yazıyor. Katlamalar arasında karşılaştırma yapılacaksa lift ya da AUC kullanılmalı.
3. Ölçüm: 775 aday hücrede yalnızca zinciri "bilinmiyor" olan market var ve bu hücreler etiketsiz sayılıyor. Market olan aday hücre sayısı toplam 4.237. Bu sayı "bilinmiyor %37,7" sınırlılığına eklenebilir.

## Kullanıcıya bakılacaklar
1. **Talep skoru yalnızca nüfusu geçmiyor (ölçüm).** AUC talep için 0,914, yalnızca nüfus için 0,916 (fark −0,0013). İlk-1.000 isabeti %75,8'e karşı %77,9. Işık çıkarılınca AUC +0,0038 artıyor ve ilk-1.000 isabeti +3,2 puan yükseliyor. POI çıkarılınca AUC −0,0017 değişiyor. Nüfus çıkarılınca AUC −0,0216 ve ilk-1.000 −16,1 puan düşüyor. Bu vekil testte, Faz 2'nin ışık (0,15) ve POI (0,10) ağırlıklarının zincir market konumlarını ayırt etmeye ek bir katkısı ölçülmüyor; ışık hafifçe ters yönde etkiliyor. Bu ölçüm o ağırlıkların yanlış olduğunu göstermez: vekil, mevcut zincir konumlarıdır ve zincirler kendi stratejileriyle yer seçer. Ağırlıkları değiştirip değiştirmemek kullanıcının kararı.
2. **Arz tarafı bu testte doğrulanamadı.** Fırsat skorunun %40'ı arz tarafından geliyor (rakip −0,15, Huff çekimi +0,25). İkisi de market konumlarından türetildiği için bu testte bilerek kullanılmadı. Rakibin az ve çekimin yüksek olduğu yerlerin gerçekten fırsat olup olmadığına dair hiçbir ölçüm yok. Bu yalnızca uzman değerlendirmesiyle ya da gelecekteki müşteri verisiyle sınanabilir.
3. **Katlamalar arası değişkenlik.** Talep AUC değerleri 0,881–0,944 aralığında (std 0,025); res-5 bloklarla ortalama 0,892. Sonuç "rastgeleden belirgin biçimde iyi, nüfusla aynı düzeyde" diye okunmalı. Rapor dili de böyle: "makullük testi; kanıt değildir".
