Öneri: KAPI 4 GEÇEBİLİR
(Değerlendirici kararı tur 2: KABUL. Bu belge öneridir; Kapı 4'ü yalnızca kullanıcı geçirir. Kullanıcı onaylayana kadar rapor teslim edilmiş sayılmaz.)

# Tur 2 — yeniden denetim

Zaman damgası: 2026-11-30 10:13 +0300
Denetlenen: reports/rapor-taslak.md (213 satır). md5 denetimden önce ve sonra aynı; taslağı ben değiştirmedim.
Geçici çıktılar (scratchpad, proje dışında): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\kapi4\ (kontrol_tur2.json, tablo_kontrol_tur2b.py, cakisma.py)
Yöntem: Tur 1 kanıtlarını tekrarlamadım. Yalnızca değişen yerleri yeniden denetledim ve tüm araç/test komutlarını yeniden çalıştırdım. Satır numaraları yeni taslağa göredir.

## Madde | durum | kanıt (tur 2)

| # | Kapı 4 maddesi | Durum | Kanıt |
|---|---|---|---|
| 1 | tools/rapor_sayi_kontrol.py eşleşmeyen sayı göstermiyor | GEÇTİ | Komut: `python tools/rapor_sayi_kontrol.py --json <scratchpad>/kontrol_tur2.json`, çıkış kodu 0. Çıktı: "Toplam: 562 \| Eslesen: 562 \| Eslesmeyen: 0 \| Tanimlayici: 25 \| Belirsiz: 0 \| Bicim uyarisi: 4 \| Atlanan kaynak deger: 0"; "toplam 811 = sayisal 750 + tanimlayici 45 + belirsiz 0 + atlanan 16 (tutarli)". JSON: uyarilar [] (kaynaksız bölüm veya hariç dosya uyarısı yok); 25 tanımlayıcının 25'i bulundu. Biçim uyarıları: s.208 "4.0", s.209 "2.0", "2.0", "1.0". Yeni 30 tablo satırı: 11–20. sıralar x 3 format, toplam 60 satırın hepsi kontrol edildi; aşağıda A'ya bakın. 0 fark. |
| 2 | Her sıralama iddiasında sıralama aralığı var | GEÇTİ | Yeni s.63-72, 91-100, 119-128: 30 satırın 30'unda sıra aralığı, ilk 20 olasılığı ve ayırt edilemez sütunu var. s.74 "11. sıra ve 13–20. sıralar": parquet'teki ayırt edilemez sıralar [11, 13–20] ile aynı. s.102 "13–20": parquet [13–20]. s.130: "2–64, 2–93, 3–101" değerleri mahalle 6., 12. ve 20. sıralarla aynı; ham değerler 2,0–64,0, 2,0–93,1, 3,0–101,0. Özet s.13-15 değişmedi. Aralıksız sıra iddiası yok. |
| 3 | Ciro tahmini yok; siyasi veri yok | GEÇTİ | Tarama yeniden yapıldı. Eşleşmeler: s.5, 19, 35, 176 olumsuzlama ("içermez", "söylemez", "ciro değildir", "tahmini vermez"); s.17 "anlama gelir"; s.180 "Huff ölçüsü seçimi"; s.213 siyasi verinin dışlandığını söyleyen beyan. "kar" alt dizesi yalnızca şu kelimelerde geçiyor: karar, kararlar, kararsız, kararıyla, karışık, karşılaştır-, çıkar-. "TL" 0, "oy/oyu/oylar" 0, parti/kişi adı 0. |
| 4 | Sınırlılıklar bölümü var; kaynaklar ve veri künyesi ekte | GEÇTİ | Tur 1'de eksik olan iki nokta giderildi. (a) Analiz alanı: s.10 ve yeni s.185'te "doğu boylamı 28,5–29,5, kuzey enlemi 40,8–41,3". Bu değer data/KUNYE.md s.5, 6, 11, 16'daki bbox ve reports/veri-h3-ozet.md s.20'deki `--bbox 28.5 40.8 29.5 41.3` ile aynı. Kodla ölçtüğüm aday hücre aralığı (enlem 40,7987–41,3013, boylam 28,4984–29,5017) bununla uyumlu. Metinde il sınırının olmadığı, ilin bir kısmının dışarıda ve il dışından alanların içeride kalabileceği, deniz yüzeyi ve toplamların il toplamı olmadığı yazıyor; dil "kalabilir" diye temkinli, uydurma ilçe adı yok. Künye s.208: "dikdörtgen içindeki toplam 16.423.820,92 kişi; İstanbul il nüfusu değildir". (b) Künyeye "Çözünürlük ve kapsam" sütunu eklenmiş (s.206-211). WorldPop 100 m, constrained, R2025A v1 = KUNYE s.5. Overture nokta veri, 2026-11-18, çekim 2026-11-28 = KUNYE s.6. VIIRS "doğal 15 arc-sn" = KUNYE s.11. H3 res 9 ve 40.132 hücre = KUNYE s.16. Lisans adları ATTRIBUTION.md s.17-29 ile aynı yazılmış ("CDLA Permissive 2.0", "Apache 2.0", "CC0 1.0"); WorldPop "CC BY 4.0" = ATTRIBUTION.md s.9. Sürüm veya tarih çelişkisi yok. |
| 5 | Müşteri verisi (varsa) raporlara sızmıyor | GEÇTİ | `ls -la data/firma` yalnızca "." ve ".." gösteriyor, yani BOŞ. Taslakta müşteri, firma veya şube verisi izi yok. Taslaktaki 60 benzersiz koordinatın hepsi skor ilk-20'lerinden. Kör test (yalnızca sayı): 25 konumluk uzman paketleriyle çakışan taslak koordinatı indirimde 5, süpermarkette 4, mahalle marketinde 7 (formatlar arası çakışmalar dahil). s.171'deki yeni not, raporun ve depo erişiminin uzman değerlendirmesi bitene kadar uzmanlarla paylaşılmamasını istiyor; bu riski karşılıyor. Uzman anahtarı ve seçim dosyaları git'te değil (.gitignore s.7-12; `git ls-files` ile kontrol edildi). |
| 6 | Kullanıcının gözle bakacakları | KULLANICIYA BIRAKILDI | Aşağıdaki listeye bakın. |

### A. Tablo satırlarının bağlamlı kontrolü (60 satır)
Her taslak satırını sıra numarasıyla models/skor_<format>.parquet'teki aynı `sira` satırıyla karşılaştırdım: lat, lng, sira_p5–sira_p95 (tamsayıya yuvarlanmış), p_ilk20 (yüzdeye yuvarlanmış) ve ayirt_edilemez. Aynı satırı reports/model-skor.md ilk-20 tablolarıyla da karşılaştırdım. Sonuç: "kontrol edilen tablo satiri: 60 hata: 0".

Not: Betiğin ilk sürümü yuvarlama yerine kesme kullandığı için süpermarket 17. sıra (taslak s.97) için yanlış bir "FARK" verdi. Ham p5 değeri 10,95; taslak ve model-skor.md s.81 bunu 11 yazıyor. Yuvarlamayla yeniden çalıştırınca fark kalmadı. Kaydedilmiş diğer kesirli değerler: mahalle 12. sıra p95 93,1 (taslakta 93), 16. sıra p95 39,05 (taslakta 39). Örnek yeni satırlar: indirim s.63 = model-skor.md s.50 (40.99484 / 28.90487 / 7–23 / 0.92 / True); süpermarket s.100 = s.84 (15–23 / 0.72 / True); mahalle s.120 = s.101 (40.9755 / 28.67838 / 2–93 / 0.64 / True).

### B. Yeni açıklama cümlelerinin teknik doğruluğu
- AUC (s.22, s.160): "0,5 rastgele, 1 kusursuz" doğru. s.160'taki "rastgele bir pozitif hücrenin rastgele bir diğer hücreden yüksek skor alma olasılığı" esasen doğru. Hesap pozitif ile etiketsiz hücreleri karşılaştırıyor (tur 1'de Mann-Whitney ile yeniden ürettim, 0,9142 / 0,9156), bu yüzden "diğer hücre" yerine "pozitif olmayan (etiketsiz) bir hücre" daha kesin olur. Engelleyici değil.
- Taban oran (s.152): "rastgele seçilen bir hücrenin pozitif olma olasılığı" doğru (3.462 / 19.405 = %17,84).
- Taban orana göre kat (s.160): "ilk 1.000 hücredeki pozitif oranının taban orana bölümü" doğru (0,758 / 0,1784 = 4,25; model-dogrulama.md s.18 "ilk-1000 lift").
- Spearman (s.160): "skor sırası ile hücredeki zincir market sayısı sırası arasındaki uyum (0 = ilişkisiz, 1 = aynı sıra)". Bu, model-dogrulama.md s.11'deki tanımla aynı ve doğru. Negatif değerler belirtilmemiş, ama burada önemli değil.
- Seed (s.39): "aynı komutla birebir tekrarlanabilmesini sağlayan sabit başlangıç sayısı" doğru.
- Ablasyon (s.164): işaretler ve değerler model-dogrulama.md s.92-94 ile aynı; çift olumsuzluk giderilmiş.
- 2.619 (s.183): model-dogrulama.md'nin yeni metniyle aynı ("yaklaşık 2.100-2.700 (bağımsız sayımlar 2.074-2.731 arasında). Bir sayımda 2.619").

### C. Biçim uyarısı 4 ve Overture sürüm yazımı — KABUL EDİLEBİLİR
- "CC BY 4.0", "CDLA Permissive 2.0", "Apache 2.0", "CC0 1.0" ondalık sayı değil, lisans adının parçası olan sürüm kimlikleri. Türkçe virgülle ("CC BY 4,0") yazılırsa lisans adı yanlış olur. ATTRIBUTION.md'deki yazımla aynılar. Şablonun hedefi (s.11: eşleşmeyen 0, belirsiz 0, kaynaksız bölüm 0, kapanış tutarlı) biçim uyarısını kapsamıyor. Bu 4 uyarının dördü de s.208-209'daki lisans hücrelerinde, başka biçim uyarısı yok.
- "2026-11-18 sürümü (tam kimlik: data/KUNYE.md)": Overture sürümleri tarihle adlandırılıyor ve ".0" alt sürüm eki. Tarih doğru (reports/veri-h3-ozet.md s.8-9, 20; KUNYE s.6; ATTRIBUTION.md s.14). Tam kimlik için okur doğru dosyaya yönlendiriliyor. Yanıltıcı değil.

### D. Şablona uygunluk (tur 2)
| Kontrol | Durum | Kanıt |
|---|---|---|
| 7 bölüm, sıra | GEÇTİ | s.7, 26, 41, 132, 147 (149, 168), 173, 188 (190, 203). |
| Bölüm 3 ilk-20 tablosu | GEÇTİ | s.48, 76, 104 "(ilk 20)"; 3 x 20 satır; iç dosyaya yönlendirme yalnızca bileşen değerleri için (s.46). |
| Bölüm 3 H3 kararı | GEÇTİ | s.44 değişmedi. |
| Bölüm 5.2 sonuç yok | GEÇTİ | s.171 "sonuç bu taslakta YOKTUR" ve paylaşım notu. |
| Faz 3 kararının üç maddesi | GEÇTİ | s.22, 23, 166, 178 (tur 1 kanıtı geçerli). |
| Terimler ilk geçtiği yerde | GEÇTİ (küçük kalan) | AUC s.22, seed s.39, taban oran s.152, Spearman s.160 açıklanmış. "çözünürlük düzeyi 6 üst hücreleri" (s.162) hâlâ açıklamasız. |
| Ağırlık kaynağı Yöntem'de | GEÇTİ | s.37. |
| Künye çözünürlük | GEÇTİ | s.206-211. |

### E. tasks/faz4-kucuk-duzeltmeler.md doğrulaması — UYGULANDI
1. tools/dogrulama_rapor.py son satırlar artık `if __name__ == "__main__":` ve `main()` (git diff). Yeni test tests/test_dogrulama.py `test_rapor_modulu_iceri_aktarilinca_rapor_yazmaz` mtime'ın değişmediğini sınıyor.
2. tools/dogrulama.py s.3 artık "ETİKETSİZ".
3. reports/model-dogrulama.md: "3.454" (s.9) ve "3.454 (ana tanımda 3.462)" (s.79). Raporu üreten kodda biçimlendirici kullanılmış.
4. 2.619 için aralık ve yöntem eklenmiş (model-dogrulama.md s.119).
5. Metrikler değişmedi. Kodla kontrol ettim: `git show HEAD:models/dogrulama.json` ile çalışma kopyasını alan alan karşılaştırdım. Farklı alanlar: ['/uretim_zamani']. dogrulama_tekrar.json'da da yalnızca zaman damgası değişmiş.
- `python -m pytest -q` (gerçek çıktı): "170 passed in 8.96s".

## Yapılacaklar
Engelleyici madde yok. Tur 1'deki 4 engelleyici madde giderildi. Engelleyici olmayan öneriler (Kapı 4'ü etkilemez):
1. s.10 "İstanbul'u içine alan dikdörtgen": aynı paragraf ilin bir kısmının dışarıda kalabileceğini söylüyor. "İçine alan" ifadesi bununla çelişiyor; "İstanbul'un büyük bölümünü kapsayan" gibi yazılmalı.
2. s.160 AUC tanımında "bir diğer hücre" yerine "pozitif olmayan (etiketsiz) bir hücre" yazılmalı.
3. s.162 "çözünürlük düzeyi 6 üst hücreleri" için bir cümle açıklama eklenmeli (sayı gerekiyorsa kaynak dosyadan alınmalı).
4. s.208: data/KUNYE.md s.5'teki "BM toplamına göre düzeltilmemiş" notu eklenebilir.
5. s.210 / bölüm 6: gece ışığı pikselinin (15 arc-sn, KUNYE'ye göre yaklaşık 463 m) hücreden kaba olduğu sınırlılık olarak eklenebilir (reports/hesaplama-h3-arac.md s.74).
6. s.137-143: panelli ilk-20 haritalarının dosya adı hâlâ yazılmamış (ör. harita_ilk20_indirim_paneller_istanbul_2025.png).

## Kullanıcının gözle bakacakları
1. **Dil ve brife uygunluk:** Özet (s.10-24) ve 5.1 (s.152-166) hâlâ teknik. Terimler artık açıklanmış, ama bir market yöneticisi için yoğunluğu siz değerlendirin. s.13'te 1. sıranın aralığı (1–6) 2. sıranınkinden (1–4) geniş; "1. sıra" ifadesinin kesin birincilik gibi okunup okunmayacağına bakın.
2. **Gerçek mağaza kararında işe yararlık:** Konumları bir harita uygulamasında açıp yerel bilginizle karşılaştırın. Mahalle marketi listesinde batıdaki küme (1., 6., 12. ve 20. sıralar; aralıklar 2–64, 2–93, 3–101) çok kararsız. Ayrıca analiz dikdörtgeninin müşterinin ilgilendiği bölgeyi kapsayıp kapsamadığına bakın.
3. **Kör test ve açık depo:** Sıralama dosyaları (reports/model-skor.md, reports/siralama_h3.csv, models/skor_*.parquet, features/firsat_skoru.parquet) git'te izleniyor. Proje notlarına göre depo herkese açık. Uzmanların depoya erişip erişmeyeceğini ve uzman değerlendirmesinin raporu paylaşmadan önce yapılmasını siz planlayın. Anahtar dosyaları depoda değil.

## Bilgi (tur 2)
- pytest: "170 passed in 8.96s".
- Commit durumu: Faz 4 dosyaları ve küçük düzeltmeler COMMIT EDİLMEDİ. `git status`: 6 izlenen dosya değişmiş (models/dogrulama.json, models/dogrulama_tekrar.json, reports/model-dogrulama.md, tests/test_dogrulama.py, tools/dogrulama.py, tools/dogrulama_rapor.py). 14 dosya izlenmiyor; bu belge de bunlardan biri. Son commit c8d70a3.
- data/firma/ boş; ham satır yazılmadı. Uzman anahtarını bu turda açmadım. Çakışmayı yalnızca puansız paket dosyaları ve skor parquet'leriyle saydım.
- Sayı aracının JSON çıktısı reports/'a değil, scratchpad'e yazıldı.

---

# Tur 1 (2026-11-30 10:04) — önceki denetim, değiştirilmeden korunmuştur

Öneri: KAPI 4 GEÇEMEZ
(Değerlendirici kararı: RED. Kapıyı yalnızca kullanıcı geçirir; bu belge yalnızca öneridir. Rapor teslim edilmiş sayılmaz.)

Zaman damgası: 2026-11-30 10:04 +0300
Denetlenen: reports/rapor-taslak.md (182 satır; md5 denetim öncesi ve sonrası aynı, dosya düzenlenmedi)
Liste: tasks/kapi-kontrol-listesi.md, "Kapı 4 — Rapor (Faz 4)"; şablon tasks/rapor-sablonu.md; plan tasks/faz4-plan.md, tasks/faz3-plan.md (satır 25-26)
Geçici kod ve çıktı (proje dışı, scratchpad): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\kapi4\ (kontrol.json, tablo_kontrol.py, bagimsiz.py, bagimsiz2.py, cakisma.py)

## Madde | durum | kanıt

| # | Kapı 4 maddesi | Durum | Kanıt |
|---|---|---|---|
| 1 | tools/rapor_sayi_kontrol.py eşleşmeyen sayı göstermiyor | GEÇTİ | Komut: `python tools/rapor_sayi_kontrol.py --json <scratchpad>/kontrol.json` (çıkış kodu 0). Çıktı: "Varsayilan kume dosya: 14 \| Toplam: 344 \| Eslesen: 344 \| Eslesmeyen: 0 \| Tanimlayici: 23 \| Belirsiz: 0 \| Bicim uyarisi: 0 \| Atlanan kaynak deger: 0"; "Rakam dizisi kapanisi: toplam 510 = sayisal 452 + tanimlayici 43 + belirsiz 0 + atlanan 15 (tutarli)". JSON: eslesmeyen [], belirsiz [], bicim_uyarisi [], uyarilar [] (kaynaksız bölüm ve açık hariç dosya uyarısı yok), 23 tanımlayıcının 23'ü bulundu, 321 sayısal eşleşmenin hepsi kaynak_modu "bolum" (bölüm kaynak yorumundan). Aracın sınırını telafi eden bağlam kontrolü (aşağıda "Madde 1 ek kanıt"): 30 tablo satırı x 5 alan = 150 değer hem models/skor_*.parquet hem reports/model-skor.md ilk-20 tablolarında AYNI SIRA SATIRIYLA eşleşti (hata 0); 15 sayı ham veriden bağımsız yeniden hesaplandı, hepsi tuttu. |
| 2 | Her sıralama iddiasında sıralama aralığı var | GEÇTİ | Taslaktaki tüm sıra/konum iddiaları tarandı. Satır 13-15 (özet): 6 konumun 6'sında "(aralık a–b)" var ve tablo satırlarıyla aynı (indirim 1–6, 1–4; süpermarket 1–1, 2–5; mahalle 1–4, 1–12). Satır 53-62, 71-80, 89-98: 30 satırın 30'unda "Sıra aralığı" (p5–p95), "İlk 20 olasılığı" ve "Ayırt edilemez" sütunu dolu. Satır 64, 82: belirsizlik ifadesi; parquet'te ilk-20 ayırt edilemez sıraları indirim [11,13–20], süpermarket [13–20] ("11. sıradan itibaren çoğu", "13. sıradan itibaren" doğru). Satır 100: "6. sıradaki hücrenin aralığı 2–64" (parquet 2,0–64,0). Sınırlılık yakınlığı: satır 17, 19, 21-24 (özet), 46 (tablo okuma), 39 (yöntem). Sıra iddiası olup aralığı olmayan satır bulunmadı. |
| 3 | Ciro tahmini yok; siyasi veri yok | GEÇTİ | `grep -i` (ciro, satış, gelir, kâr/kar, parti, seçim, siyasi, politic, ₺) eşleşmeleri ve bağlamları: s.5 "ciro veya satış tahmini içermez" (olumsuzlama); s.17/19 "anlama gelir/gelmez" (fiil); s.19 "kârlı olacağını, ne kadar satış yapacağını ... söylemez" (olumsuzlama); s.35 "nüfus birimi; ciro değildir" (olumsuzlama); s.146 "Ciro tahmini yoktur ... satış, ciro veya kârlılık tahmini vermez ... ciro değildir" (olumsuzlama); s.150 "Huff ölçüsü seçimi" (yöntem seçimi, siyasi değil); s.182 "Siyasi kategoriler ve parti teşkilatı adları mekân verisinden çıkarılmıştır; rapor siyasi veri içermez" (dışlama beyanı); "kar" alt dizesi s.115/122/134/141/155'te yalnızca "karşılaştır-", "çıkarıl-", "karışık". `grep -w TL`: 0 eşleşme. `grep -iw "oy\|oyu\|oylar..."`: 0 eşleşme ("oy" alt dizesi yalnızca boylam, oynatma, otoyol). Parti/kişi adları (AKP, CHP, MHP, HDP, DEM, İYİ Parti, Erdoğan, İmamoğlu, belediye, milletvekili, iktidar, muhalefet): 0 eşleşme (grep çıkış kodu 1). Sayısal tutar, para birimi veya satış adedi yok. |
| 4 | Sınırlılıklar bölümü var; kaynaklar ve veri künyesi ekte | GEÇMEDİ | Var olanlar: "## 6. Sınırlılıklar" s.143; kullanıcının istediği üç alt madde: ciro yok s.146, vekil doğrulama makullük testi s.147, veri kaynakları ve tarihleri s.155. Ek s.157; Ağırlıklar s.159-170; Veri künyesi s.172-182; data/KUNYE.md, ATTRIBUTION.md, NOTICE-Foursquare.txt atfı s.182 (üç dosya da proje kökünde var). Künye ↔ data/KUNYE.md: WorldPop R2025A yıl 2025 çekim 2026-11-28 (KUNYE s.5, "R2025A v1"); Overture 2026-11-18 çekim 2026-11-28, 432.226 / 9.615 (KUNYE s.6, "2026-11-18.0"; reports/veri-h3-ozet.md s.23, 34-35); VIIRS V2.2 2025, V2.1 2019, V2.2 2023, lisans doğrulanmadı, EOG atfı (KUNYE s.11; ATTRIBUTION.md s.33-37); türetilmiş tablo H3 res 9, 40.132 hücre, üretim 2026-11-28 (KUNYE s.16). Sürüm ve tarihlerde çelişki yok. GEÇMEDİ NEDENİ: (a) Analiz alanı sınırlılığı yok. Tüm veriler bbox 28.5 40.8 29.5 41.3 dikdörtgenine kırpılmış (data/KUNYE.md s.5, 6, 11, 16); il sınırı verisi yok. Aday hücreler bu dikdörtgenin içinde (kodla: enlem 40,7987–41,3013, boylam 28,4984–29,5017). Taslak ise s.10'da "İstanbul'u 40.132 küçük altıgen hücreye böldük", s.177'de "toplam 16.423.820,92 kişi" diyor ve dikdörtgeni hiçbir yerde yazmıyor. Genel coğrafi bilgiye göre (projede il sınırı olmadığından kesin değil) Silivri, Çatalca'nın büyük kısmı ve Şile dikdörtgenin dışında, Kocaeli'nin bir kısmı (Gebze çevresi) ise içinde kalıyor olabilir. Kodla: boylam > 29,40 ve enlem < 40,90 bölgesinde 771 aday hücre var (bu bölgedeki en iyi sıra: indirim 4.001, süpermarket 3.093, mahalle 770; ilk-10 tablolarını etkilemiyor). degerlendirme-faz2-izokron-piksel.md s.112 batı ve doğu kenarındaki eksikliği daha önce not etmişti. (b) Şablon 7.2 künyede "çözünürlük" istiyor; taslak tablosunda bu sütun yok, VIIRS çözünürlüğü (15 arc-sn ≈ 463 m, KUNYE s.11) ve kapsam hiç yazılmamış. |
| 5 | Müşteri verisi (varsa) raporlara sızmıyor | GEÇTİ | `ls -la data/firma` → yalnızca "." ve ".." (BOŞ). `git ls-files data/firma` → 0; .gitignore s.3 "data/firma/". Taslakta "müşteri" yalnızca s.35'te Huff tanımında genel anlamda geçiyor; "firma", "şube", "anahtar dosyası/uzman-anahtar/uzman-secim/uzman-sizinti" yolu yok (s.141'deki "anahtar ayrı tutulur" yalnızca yöntem beyanı; harf, sıra, katman bilgisi yok). Taslaktaki 30 benzersiz koordinatın 30'u ilgili formatın skor ilk-10'undan (parquet ile eşleşti). Kör test notu (yalnızca sayı): uzman paketlerindeki 25 konumla çakışan taslak koordinatı indirim 4, süpermarket 4 (3'ü kendi ilk-10'undan), mahalle marketi 5 (3'ü kendi ilk-10'undan); model-skor.md ilk-20 ile 5 / 3 / 5. Rapor, uzmanlar değerlendirmeyi bitirmeden onlara gösterilirse kör test bozulur: uzman bu konumların sistemin üst sıralarında olduğunu görür. Müşteri verisi sızıntısı değil, sıralama riski (aşağıda yapılacak 6). |
| 6 | Kullanıcının gözle bakacakları: dilin müşteri brifine uygunluğu; gerçek bir mağaza kararında işe yarayıp yaramayacağı | KULLANICIYA BIRAKILDI | Bakılacak somut noktalar "Kullanıcının gözle bakacakları" bölümünde. |

### Şablona uygunluk (tasks/rapor-sablonu.md)

| Kontrol | Durum | Kanıt |
|---|---|---|
| 7 bölüm var ve sırası doğru | GEÇTİ | Başlıklar: s.7 "1. Yönetici özeti", s.26 "2. Yöntem", s.41 "3. İstanbul ilçe ve mahalle sıralaması", s.102 "4. Beyaz alan haritası", s.117 "5. Doğrulama" (s.119 Vekil doğrulama, s.138 Uzman değerlendirmesi), s.143 "6. Sınırlılıklar", s.157 "7. Ek" (s.159 Ağırlıklar, s.172 Veri künyesi). |
| Bölüm 3 H3 kararını açıkça yazıyor, ad uydurulmamış | GEÇTİ | s.44 "Projede ilçe ve mahalle sınır verisi yoktur; kullanıcı kararıyla sıralama H3 hücresi düzeyinde verilir ... ilçe veya mahalle adı yazılmamıştır"; ayrıca s.29, s.154. Taslakta ilçe/semt adı yok (Boğaz yalnızca s.152'de coğrafi sınırlılık olarak geçiyor). |
| Bölüm 3 "format başına ilk-20 tablosu" | GEÇMEDİ | Şablon s.16 ilk-20 istiyor; taslak s.46, 48, 66, 84 yalnızca ilk 10'u veriyor ve 11–20 için iç teknik dosyaya (reports/model-skor.md) yönlendiriyor. Müşteri bu dosyayı görmeyecek; ayrıca o dosya h3 kimlikleri ve bileşen ayrıntıları içeriyor. |
| Bölüm 5.2 uzman sonucunun olmadığını söylüyor | GEÇTİ | s.141 "Kullanıcı kararıyla uzman değerlendirmesi projenin sonunda yapılacaktır; sonuç bu taslakta YOKTUR." |
| Faz 3 kararının üç maddesi (tasks/faz3-plan.md s.26) | GEÇTİ | (1) Nüfus baskınlığı: s.22, s.136, s.148. (2) Işık/POI ek katkı göstermedi: s.136 "Işık ve mekân yoğunluğu bu testte nüfusa ek ayırt etme gücü göstermedi", s.134 ablasyon. (3) Arz tarafı (0,40) sınanamadı: s.23, s.148. Ağırlıklar aynen kaldı: s.136. |
| Teknik terimler ilk geçtiği yerde açıklanmış (şablon s.10) | GEÇMEDİ | AUC ilk kez s.22'de geçiyor, açıklaması s.130'da. "Spearman" (s.124) hiç açıklanmamış. "seed" (s.39), "taban oran" (s.122), "çözünürlük düzeyi 6 üst hücreleri" (s.132) açıklamasız. H3 (s.29), Huff (s.35), alfa (s.35), ablasyon (s.134) ve vekil doğrulama (s.122) açıklanmış. |
| Kaynak yorumları | GEÇTİ | Sayı içeren her bölüm başlığının altında `<!-- kaynak: -->` var (s.2, 8, 27, 42, 49, 67, 85, 103, 120, 139, 144, 160, 173); degerlendirme-*, uzman-anahtar ya da models/uzman-* kaynak gösterilmemiş. "5. Doğrulama" (s.117) ve "7. Ek" (s.157) başlıklarının kendi metninde sayı yok. Araç kaynaksız bölüm uyarısı vermedi. |

### Madde 1 ek kanıt: bağlamlı sayı kontrolü (araç yalnızca "bir yerde geçiyor mu"ya baktığı için)

A. Bölüm 3 tabloları (tablo_kontrol.py): taslaktaki her satırın sıra numarası alındı, models/skor_<format>.parquet'te aynı `sira` satırının lat, lng, sira_p5–sira_p95, p_ilk20 ve ayirt_edilemez değerleriyle ve reports/model-skor.md ilk-20 tablosunun aynı sıra satırıyla karşılaştırıldı. Sonuç: "kontrol edilen tablo satiri: 30 hata: 0". Örnekler: indirim s.53 ↔ model-skor.md s.40 (41.038 / 28.86103 / 1–6 / 1.0 / False); süpermarket s.71 ↔ s.65 (1–1); mahalle s.94 ↔ s.95 (41.04938 / 28.64013 / 2–64 / p_ilk20 0,696 → %70 / True); mahalle s.98 ↔ s.99 (6–29 / 0,820 → %82 / True). Ham p95 değerlerinde 13,05 (indirim 8. sıra) ve 12,05, 25,05 (mahalle 2. ve 9. sıra) var; taslakta 13, 12, 25 yazılmış, model-skor.md ile aynı yuvarlama. Özet s.13-15'teki 6 koordinat ve aralık, tabloların 1. ve 2. satırlarıyla aynı.

B. Bölüm 5.1 ↔ reports/model-dogrulama.md, doğru satır ve sütunda: Talep skoru 0,914 / %75,8 / 4,25 / 0,552 = s.18 (AUC, ilk-1000 isabet, ilk-1000 lift, Spearman); Yalnızca nüfus 0,916 / %77,9 / 4,37 / 0,554 = s.19; Rastgele 0,500 / %17,9 / 0,000 = s.20 (ilk-1000 sütunu); 0,489–0,510 = s.21-22 AUC sütunu (p2,5–p97,5); 3.462 ve %17,8 = s.8; 109 blok, 5 katlama = s.40; 0,881 / 0,944 / 0,912 = s.53 / 54 / 51 (talep skoru tablosu, nüfus tablosu değil); ablasyon -0,0216 = s.93 cikar_nufus, 0,0038 ve 0,918 = s.92 cikar_isik, -0,0017 = s.94 cikar_poi.

C. Bölüm 1, 2, 6, 7 ↔ kaynak bağlamı: ağırlıklar 0,35 / 0,15 / 0,10 / 0,15 / 0,25 = model-skor.md s.5 ve s.28 (bileşen sırası doğru); ±%20, 1.000 deneme, seed 20261129 = s.4; 16,17 / 17,42 / 18,13 = s.15 ve s.146/148/150 "ortalama" sütunu; pay–çekim ilk-20 örtüşmesi 0,05 / 0,00 / 0,20 = s.9 ve duyarlılık tablosu pay_yerine_cekim satırları; %94,9 / %89,4 = s.182; alfa 1,8, 1.500 m = hesaplama-huff.md s.20, 22; 615,4 m = hesaplama-huff.md s.39; 2.619 ve 775 ve %37,7 = model-dogrulama.md s.119, 124.

D. Ham veriden bağımsız yeniden hesap (proje tools/ içe aktarılmadı; AUC Mann-Whitney ile elle hesaplandı):

| Taslak (satır) | Taslaktaki değer | Bağımsız hesap |
|---|---|---|
| Hücre sayısı (s.10, 180) | 40.132 | 40132 (data/islenmis/h3_istanbul.parquet) |
| Aday hücre (s.10) | 19.405 | 19405 (features/h3_ozellikler.parquet aday) |
| Pozitif hücre (s.122) | 3.462 | 3462 |
| Taban oran (s.122) | %17,8 | %17,84 |
| Yalnızca nüfus AUC (s.22, 127) | 0,916 | 0,9156 |
| Yalnızca nüfus ilk-1000 isabet / kat (s.127) | %77,9 / 4,37 | %77,9 / 4,366 |
| Talep skoru AUC (s.22, 126) | 0,914 | 0,9142 |
| Talep skoru ilk-1000 isabet / kat (s.126) | %75,8 / 4,25 | %75,8 / 4,249 |
| Ablasyon nüfus / ışık / mekân (s.134) | -0,0216 / 0,0038 (0,918) / -0,0017 | -0,0216 / 0,0039 (0,9181; yuvarlanmış AUC farkı) / -0,0017 |
| Yalnız bilinmeyen zincirli hücre (s.153) | 775 | 775 |
| Zinciri bilinmeyen market oranı (s.153) | %37,7 | %37,65 (3.620 / 9.615) |
| Market sayısı (s.178) | 9.615 | 9615 |
| Rakipsiz hücre indirim / süpermarket (s.151) | %94,9 / %89,4 | %94,90 / %89,42 |
| Ortalama hücre alanı (s.29) | 0,116 km² | 0,1164 km² (h3.cell_area, 40.132 hücre) |
| Nüfus toplamı (s.177) | 16.423.820,92 | 16423820,92 |
| 10 dk eşiği (s.33) | 615,4 m | 80 x 10 / 1,3 = 615,4 |

Toplam: 150 tablo değeri + 6 özet konumu + 30'dan fazla bölüm 1/2/5.1/6/7 sayısı bağlamıyla doğrulandı; 15'i ham veriden yeniden üretildi. Uyuşmazlık yok.

## Yapılacaklar (GEÇMEDİ maddeleri için)

Engelleyici:
1. Analiz alanı (Madde 4a). s.10 "İstanbul'u 40.132 küçük altıgen hücreye böldük" cümlesini analiz alanının bir dikdörtgen olduğunu söyleyecek biçimde düzeltin (boylam 28,5–29,5, enlem 40,8–41,3; kaynak yorumuna örneğin reports/veri-h3-ozet.md ya da reports/veri-viirs-istanbul.md ekleyin). Bölüm 6'ya (s.154'ten sonra) "Analiz alanı" sınırlılığı ekleyin: il sınırı verisi yok; batı ve doğu uçlarındaki ilçeler kısmen ya da tamamen dışarıda olabilir, güneydoğuda il dışı hücreler içeride olabilir; dikdörtgen kenarındaki hücrelerde 10 dk çevre ve 1.500 m etki alanı kesiliyor. Hangi ilçelerin dışarıda kaldığını, il sınırı olmadan kesin dille yazmayın ya da "doğrulanmadı" diye niteleyin. İl dışı hücre sayısı gerekiyorsa veri-ajani/hesaplama-ajani üretmeli; bu denetimdeki 771 hücrelik kaba sayım rapor kaynağı değildir.
2. s.177 "toplam 16.423.820,92 kişi": bunun dikdörtgen alanın toplamı olduğunu, İstanbul il nüfusu olmadığını yazın. data/KUNYE.md s.5'teki "constrained" ve "BM toplamına göre düzeltilmemiş" notunu da ekleyin.
3. Künye tablosu s.175-180 (Madde 4b; şablon s.20): bir "Çözünürlük / kapsam" bilgisi ekleyin: WorldPop 100 m; Overture nokta; VIIRS 15 arc-sn (≈463 m, hücreden kaba; data/KUNYE.md s.11, reports/hesaplama-h3-arac.md s.74); H3 res 9; tümü için bbox. Sürüm adlarını KUNYE'deki gibi yazın: "R2025A v1", "2026-11-18.0", "CC BY 4.0".
4. Bölüm 3 ilk-20 (şablon s.16): s.48, 66, 84'teki tabloları ilk 20'ye genişletin (11–20 satırları reports/model-skor.md s.50-59, 75-84, 100-109'da var) ve s.46'daki iç dosya yönlendirmesini kaldırın. Ya da kullanıcıdan "ilk 10 yeterli" onayını yazılı alıp şablonu güncelleyin.

Engelleyici değil (önerilir):
5. Terimler (şablon s.10): AUC'yi ilk geçtiği s.22'de bir cümleyle açıklayın; s.124'te Spearman'a ("skor ile hücredeki zincir market sayısı arasındaki sıra uyumu", model-dogrulama.md s.11), s.39'da seed'e ("tekrarlanabilirlik için sabit rastgele sayı tohumu"), s.122'de taban orana, s.132'de "çözünürlük düzeyi 6 üst hücreleri"ne bir cümlelik açıklama ekleyin.
6. s.141 (5.2): "Uzmanlar değerlendirmeyi bitirmeden bu rapor onlara gösterilmemelidir" notunu ekleyin. Taslak koordinatlarıyla paketteki 25 konumdan 4 / 4 / 5'i çakışıyor (Madde 5).
7. s.134 ifade: "AUC -0,0216 düşüyor" çift olumsuz okunuyor; "AUC 0,0216 düşüyor (0,893)" ve "mekân yoğunluğu çıkarılınca AUC 0,0017 düşüyor" gibi yazın.
8. s.109-113: "<yıl>" yer tutucusu ve "panelli ilk yirmi haritası" yerine reports/ içindeki gerçek dosya adlarını yazın (ör. harita_ilk20_indirim_paneller_istanbul_2025.png; 15 PNG'nin hepsi var ve boş değil, 156-560 KB).
9. s.37 (Yöntem): şablon s.15 ağırlıkların kaynağını bu bölümde de istiyor; s.170'teki "yönetici önerisi, kullanıcı onayı; uzman görüşü değildir" cümlesinin kısa hâlini buraya ekleyin.

Düzeltmeden sonra `python tools/rapor_sayi_kontrol.py` yeniden çalıştırılmalı (eşleşmeyen 0, belirsiz 0, kaynaksız bölüm 0) ve madde 4 ile şablon satırları yeniden denetlenmelidir.

## Kullanıcının gözle bakacakları

1. **Dil ve müşteri brifi.** Özette (s.10-24) ve bölüm 5.1'de (s.122-136) teknik terimler yoğun: AUC, Spearman, katlama, ablasyon, taban orana göre kat. Bir market yöneticisi bunları okuyabilir mi, bakın. s.150'deki "ilk 20 örtüşmesi 0,05" gibi 0–1 oranları "20 hücreden 1'i" diye yazılırsa daha kolay anlaşılabilir. Okurun yanlış anlayabileceği cümleler: s.13'te 1. sıranın aralığı (1–6) 2. sıranın aralığından (1–4) geniş, yani "1. sıra" kesin birinci değil. s.22'de "AUC 0,914" okura "%91 doğru" gibi gelebilir.
2. **Gerçek mağaza kararında işe yararlık.** Konumlar yalnızca enlem/boylamla verilmiş; semt adı ve taban haritası yok (s.44, s.115). İlk 10 konumun bir harita uygulamasında birkaç bölgede kümelendiğine bakın (ör. indirim ve süpermarket listelerinde birbirine yakın hücreler). Bu kümelerin yerel bilginizle uyuşup uyuşmadığını değerlendirin. Mahalle marketinde 1., 6. sıra ve model-skor.md'deki 12. ve 20. sıra aynı batı kümesinde; bu kümenin aralıkları çok geniş (2–64, 2–93, 3–101). Bu liste "saha incelemesine nereden başlanır" sorusu için yeterli mi, siz karar verin.
3. **Kapsam ve kör test sırası.** Analiz dikdörtgeninin müşterinin ilgilendiği bölgeyi kapsayıp kapsamadığına bakın (ör. Silivri, Şile, Çatalca gibi uç ilçeler). Uzman değerlendirmesini raporu uzmanlara göstermeden önce yaptırmayı planlayın (Madde 5 çakışması).

## Bilgi

- `python -m pytest -q` (2026-11-30, gerçek çıktı): "169 passed in 8.94s".
- tasks/faz4-kucuk-duzeltmeler.md HENÜZ UYGULANMADI: tools/dogrulama_rapor.py son satırı hâlâ koşulsuz `main()`; tools/dogrulama.py s.3 hâlâ "ETİKSİZ"; reports/model-dogrulama.md'de "3454" 2 kez biçimsiz geçiyor (s.9, s.79). Madde 4 (2.619): taslak s.153 "ad eşleme desenine bağlı yaklaşık değer" nitelemesini eklemiş, ama kaynak rapor güncellenmedi ve aralık ya da yöntem yazılmadı. faz4-plan.md adım 5 ve 6'nın önkoşulu tamamlanmadı. Taslakta bu dört maddeye bağlı sayı yok (taslak 3.454'ü kullanmıyor), bu yüzden taslak sayılarını etkilemiyor.
- Faz 4 dosyaları COMMIT EDİLMEDİ: `git status --short` 13 izlenmeyen dosya gösteriyor (reports/rapor-taslak.md, tools/rapor_sayi_kontrol.py, tests/test_rapor_sayi_kontrol*.py, tasks/faz4-*.md, tasks/rapor-sablonu.md, reports/hesaplama-rapor-araci.md, reports/degerlendirme-faz4-rapor-sayi-araci.md); son commit c8d70a3. Bu denetimde değiştirilen izlenen dosya yok; reports/model-dogrulama.md değişmedi.
- Araç JSON çıktısı reports/'a değil scratchpad'e yazıldı. Yazılan tek proje dosyası bu belgedir.
- data/firma/ boş; ham satır yok, rapora bir şey yazılmadı. Uzman anahtarı kasıtlı olarak açılmadı. reports/*.md üzerinde yapılan bir grep taramasında anahtar dosyasının tek bir satırı ekrana geldi; bu satır hiçbir hesapta kullanılmadı ve buraya yazılmadı. Çakışma yalnızca puansız paket (reports/uzman-paketi/<format>/uzman-paketi.md) ve skor parquet'leriyle sayıldı.
