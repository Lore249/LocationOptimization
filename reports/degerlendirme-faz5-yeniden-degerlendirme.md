Karar: KABUL

(Geçerli karar Tur 3'e aittir; bölüm en sonda. Tur 1 ve Tur 2 RED idi; metinleri kayıt için değiştirilmedi.)

# Değerlendirme — Faz 5 ikinci kaynak protokolü, otomatik kısım (Aşama 2, Tur 1; İstanbul)

Denetlenen: `reports/model-faz5-yeniden-degerlendirme.md`, `models/yerlesim_ikinci_kaynak_istanbul.json`, `tools/yerlesim_ikinci_kaynak.py`, `tests/test_yerlesim_ikinci_kaynak.py` ve üç git dışı dosya.
Dayanak: `tasks/faz5-yeniden-degerlendirme.md`, `tasks/faz5-ikinci-kaynak-a.md`, kararlar 32-39.

**Özet:** Örnekler, etiketler, sayımlar ve "üç iş türü de 40/50 altında" sonucu doğru; bağımsız olarak yeniden üretildi. RED yalnızca rapor metni içindir: bir cümle raporun kendi tablosuyla çelişiyor, görevin istediği iki bildirim eksik ve elle kontrol kararı için gereken bilgi yok. Örnek, etiket, kural, seed ve eşik değişmemeli; yeniden örnekleme gerekmez.

## Düzeltilecek maddeler

1. **(Zorunlu) Yanlış cümle.** "Bağımsızlık sınırı" bölümündeki "Fiilen tek kaynak web adresidir" kafe-restoran için doğru değil. Kafede marka alanı evrenin %11,7'sinde dolu ve "uygun olmayan -> uygun" geçişlerinin ikisinden biri (satır 33) yalnızca markadan geldi. Raporun kendi tablosu da bunu gösteriyor. Cümle ticari ofis ve yazılım ofisiyle sınırlanmalı.
2. **(Zorunlu) Elle kontrolün sınırlılığı yok.** Rapor üç iş türü için "elle kontrol sonucu değiştirebilir" diyor ama yalnızca 50/50 üst sınırını veriyor. Eklenmeli:
   - gereken net dönüşüm sayısı (Bölüm 4);
   - "uygun" satırların da elle kontrolde düşebileceği;
   - harita ve sokak görüntüsüyle bir yerin varlığının görülebileceği, ama "ticari ofis" ya da "yazılım ofisi" türünün çoğu kez belirlenemeyeceği (tabelasız plaza katı, kayıtlı adres). Bu, kafede daha az sorundur.
3. **(Zorunlu) Kural hatası bildirilmemiş.** Görev "kuralda hata görülürse düzeltilmez, raporlanır" diyor. 1. aşama ad normalleştirmesi Türkçe dışı aksanlı harfi (ör. é) harfe katlamıyor, boşluğa çeviriyor; bu yüzden kafe sözcüğünün aksanlı yazımı tanınmıyor. Kafe satır 36 bu nedenle "şüpheli" kaldı. Evrende 74 kafe kaydı aynı durumda; ofis ve yazılımda 0. Etkisi: kafe 25/27 yerine 26/28 olurdu, karar değişmez. Yalnızca yazılmalı, etiket ve kural değişmemeli.
4. **(Zorunlu) Örtüşme eksik.** Protokol önceki örneklerle örtüşmenin raporlanmasını istiyor. Ticari ofis için yalnızca tanım 2 örneği sayılmış (0). 5.4a'nın ilk ofis örneğiyle (tanım 1, seed 20261210) örtüşme 2 kayıt. Hangi örnekle karşılaştırıldığı da yazılmalı.
5. **(Küçük) Dizin sitesi kanıtı.** Kafe satır 44'ün web adresi bir şehir rehberinin firma sayfası. Protokol dizin sitelerini "bilgi yok" sayıyor, ama bu site dondurulmuş listede yok. Kafede web adresinden gelen tek geçiş budur; raporda sınırlılık olarak yazılmalı (bu satır sayılmazsa kafe 26/50).

## 1. Bağımsız yeniden hesap

Kendi betiğim ham Overture dosyasını, aday hücre tablosunu ve kural JSON'larını okudu; örnekleme, web, marka ve 1. aşama kuralları ajanın işlevleri kullanılmadan yazıldı.

- **Evren 5.4a ile aynı:** aday hücre 18.071. Kalıcı kapalı olmayan pozitif kayıt 35.562 / 1.402 / 1.986 (5.4a JSON ile aynı), aday hücre içinde 34.264 / 1.365 / 1.951. Aynı evrenden eski seed'lerle (20261210, 20261212) eski örnekler birebir çıktı.
- **Örnekler:** üç seed ile çekilen 50 kimlik ve sırası dosyalarla aynı.

| Sayı | Kafe-restoran | Ticari ofis | Yazılım ofisi | Raporla fark |
|---|---|---|---|---|
| 1. aşama (uygun/şüpheli/uygun değil) | 25/25/0 | 17/33/0 | 22/28/0 | yok (not) |
| Son etiket | 27/23/0 | 17/33/0 | 22/28/0 | yok (not) |
| "Bilgi yok" satır | 43 | 48 | 42 | yok |
| Bunlardan 1. aşamada uygun olmayan | 23 | 33 | 28 | yok (not) |
| Adı tekrar eden kanıt / yalnız web | 3/4 | 2/2 | 7/8 | yok |
| Örtüşme, raporun kullandığı örnek | 0 | 0 | 1 | yok |
| Örtüşme, 5.4a tanım 1 örneği | 0 | **2** | 0 | raporda yok |
| Web genel olmayan, evren | 10.518 (%30,7) | 1.264 (%92,6) | 1.612 (%82,6) | yok |
| Marka dolu, evren | 4.007 (%11,7) | 8 (%0,6) | 33 (%1,7) | yok |
| Alternatif kategori dolu, evren | 236 (%0,7) | 0 | 0 | yok |
| "Overture" dışında veri seti sayısı | hepsi 1 | hepsi 1 | hepsi 1 | yok |

Not: ilk hesabım kafede 26/24/0 ve 28/22/0 verdi. 150 satırdaki tek fark satır 36'ydı ve nedeni madde 3'teki aksan davranışıdır. Dondurulmuş kuralla sonuç 25 ve 27'dir.

## 2. Kural dondurma

- Kural dosyası SHA-256 `2d7902b9…cf69`; 7add47c'den beri değişmedi. 5.4a kural tablosu 3e05124'ten beri değişmedi.
- Sıra: kural dosyası 13:50:54, commit 13:52:50, örnek ve etiket dosyaları 13:54:08. Dosya zamanları, daha önce diske yazılmadan örnek çekilmediğini kanıtlayamaz.
- `tools/yerlesim_ikinci_kaynak.py` farkı yalnızca "adda tekrar" sayımı, JSON alanı ve rapor metni. 7add47c'deki sürümü 150 satırda çalıştırdım: 1. aşama, son etiket ve belirleyen kaynak aynı.

## 3. Birleştirme, karar kuralı ve kaçan kanıtlar

- Birleştirme ve karar kuralı protokole uygun; 50 satırın tamamına uygulanmış. Çakışma ve karşı kanıt 0.
- Kanıt veren web ve marka satırlarında yanlış sözcük eşleşmesi görmedim. Kaynağı sorunlu tek satır kafe 44 (madde 5).
- Genel olmayan web adresi olup "bilgi yok" kalan satır: kafe 7 (5'i şüpheli), ofis 44 (30'u şüpheli), yazılım 34 (23'ü şüpheli). Büyük çoğunluğunda adres yalnızca marka adını taşıyor; bilgi gerçekten yok.
- Sözcük listesinden kaynaklanan kaçırmalar (yalnızca bilgi): ofis 47 (adreste İngilizce yazılım sözcüğü, ofis listesinde yalnızca Türkçesi var); ofis 18 ve 33 (adda "genel müdürlük", listede yalnızca "genel merkez"); ofis 48 ("grubu" çekimi); ofis 10 ve 12 (mimarlık); kafe 40 (gazete, karşı kanıt listesinde yok).
- Ofisteki altı satırın hepsi uygun sayılsa bile 23/50 olur; karar değişmez.

## 4. Elle kontrol: gereken dönüşüm

| İş türü | Son uygun | 40 için gereken net dönüşüm | Dönüşebilecek satır | Gereken oran | Elle kontrolde düşebilecek "uygun" satır | Süre (satır başına 1 dk) |
|---|---|---|---|---|---|---|
| Kafe-restoran | 27 | 13 | 23 | %57 | 20 | 43 dk |
| Ticari ofis | 17 | 23 | 33 | %70 | 15 | 48 dk |
| Yazılım ofisi | 22 | 18 | 28 | %64 | 14 | 42 dk |

"Uygun" satırlardan her düşüş gereken dönüşümü bir artırır. 50/50 yalnızca kuramsal üst sınırdır. Toplam süre yaklaşık 133 dakika. Raporda dönüşüm sayısı ve tür belirlenebilirliği sınırlılığı yok (madde 2).

## 5. Rapor ve dosya denetimi

- Rapor, kontrol tablosu ve JSON sayımları kodun yeniden ürettiği çıktıyla aynı.
- Yazılı olanlar: döngüsellik, kural dondurma ve iki yönetici düzeltmesi, sınır aşımı beyanı, adı tekrar eden kanıt, "yalnızca endeks, yerleşim modeli yok". Nedensel ya da abartılı dil yok; ciro tahmini, sıralama iddiası ve siyasi veri yok.

## 6. Ad taraması

- 20 bulgu, 10 dosyanın index ve çalışma ağacı kopyaları; hepsi şehir adının ASCII yazımı (ofis satır 35'in adı) ve hepsi önceden izlenen, bu işte değişmeyen dosyalar.
- Commit'e girecek dört dosyada bulgu yok. Ayrı, büyük/küçük harf duyarsız taramamda 150 örnek adından yalnızca şehir adı eşleşti; kayıt kimliği, mutlak yol ve örnekten gelen işletme adresi yok.
- Rapor ve JSON'da web adresi yok. Testlerdeki adresler uydurma ya da genel platform adresi.
- Üç git dışı dosya `.gitignore` satır 30-32 ile dışarıda.

## 7. Korunan dosyalar ve kısıtlar

- 5.4a ve 5.4b çıktıları, profiller, ağırlıklar, ilk 20 ilçe raporu ve `tools/ad_taramasi.py` commit'teki hâliyle aynı; 6 endeks parquet'i 2026-12-10 tarihli.
- Kodda ağ çağrısı (yalnızca adres metni ayrıştırma), model kurma ve data/firma erişimi yok.
- `python -m pytest -q`: 566 geçti.

## Kapı 5 listesinden bu işe düşenler

| Madde | Durum | Kanıt |
|---|---|---|
| pytest geçiyor | Evet | 566 geçti |
| Kurallar ve eşik sonuçlardan önce | Evet | 7add47c 13:52:50, örnek 13:54:08 |
| Ciro, siyasi veri, data/firma yok | Evet | rapor okundu, kod tarandı |
| Profil, çapraz doğrulama, temel çizgi, histogram, zamansal test | Bu işin kapsamı dışında | model kurulmadı |

## Kullanıcıya bakılacaklar

1. Elle kontrol yapılıp yapılmayacağı: ofis ve yazılımda şüpheli satırların yaklaşık üçte ikisinin net "uygun" çıkması gerekir ve tür haritadan çoğu kez görülemez.
2. Kafe satır 44 ve 36 (kontrol tablosunda): biri dizin sitesinden kanıt almış, diğeri aksanlı yazım yüzünden şüpheli kalmış.
3. Ad taramasındaki şehir adı bulguları: yanlış pozitif, ama araç `[index]` satırı yazdığı için commit öncesinde onayınız gerekir.

---

# Tur 2 — düzeltme 1 denetimi

Görev: `tasks/faz5-ikinci-kaynak-a-duzeltme1.md` (5 madde). Karar: RED. Beş maddenin dördü tamam, sayılar ve etiketler doğru. Kalan iki iş rapor metninde bir cümle ve kodda bir sabittir.

## Düzeltilecek maddeler

1. **(Zorunlu) Yanlış payda.** "Elle kontrolün sınırlılığı" cümlesi "bilgi yok satırların en az %56,5'inin (ofis %69,7, yazılım %64,3) uygun çıkması gerekir" diyor. Bu oranlar bilgi yok satırların değil, **dönüşebilecek** (1. aşamada uygun olmayan) satırların oranıdır: 13/23, 23/33, 18/28. Bilgi yok satırların tamamı için gereken oran daha yüksektir: kafe 33/43 (%76,7), ofis 38/48 (%79,2), yazılım 32/42 (%76,2). Cümle "dönüşebilecek satırların" diye düzeltilmeli. Kullanıcı elle kontrole bu cümleyle karar vereceği için zorunlu.
2. **(Zorunlu) Kafe satır 44 şehre bağlı değil.** `DIZIN_SITESI_SATIRLARI = {"kafe_restoran": [44]}` yalnızca İstanbul örneği ve seed 20261214 için doğru, ama kodda şehir anahtarı yok. Araç başka şehirle çalışırsa o örneğin 44. satırını yanlışlıkla dizin sitesi diye raporlar (CLAUDE.md kural 12). Sabit şehre bağlanmalı. Raporda da satırın değerlendirici tarafından elle belirlendiği yazılmalı; şu an yalnızca kod yorumunda yazıyor.

Sabit satır numarası kullanmak, bu iki koşulla kabul edilebilir: etiketi değiştirmiyor, yalnızca "sayılmasaydı 26" hesabını yapıyor ve alan adını depoya yazmamış oluyor.

## Öncelikli denetim: aksan hatasının 5.4a örneklerine etkisi

Kuralları, normalleştirmeyi (eski ve düzeltilmiş), kontrol kararı katmanını ve marka-adda-geçmiyor maskesini kendi betiğimle yazdım. Maskeyi dosyadan almadım; market satırlarında ham market dosyasındaki zincir alanından iki normalleştirmeyle yeniden hesapladım.

| Örnek | Adı farklı katlanan satır | Etiketi ya da kuralı değişen satır | Son "uygun": şimdi -> düzeltilmiş olsaydı |
|---|---|---|---|
| Tanım 1 market | 0 | 0 | 40 -> 40 |
| Tanım 1 kafe-restoran | 0 | 0 | 36 -> 36 |
| Tanım 1 ticari ofis | 0 | 0 | 19 -> 19 |
| Tanım 1 yazılım ofisi | 0 | 0 | 20 -> 20 |
| Tanım 2 ticari ofis | 0 | 0 | 12 -> 12 |
| Tanım 2 yazılım ofisi | 0 | 0 | 19 -> 19 |

- Ajanın "0 satır" iddiası doğru. 300 satırın hiçbirinde iki normalleştirme farklı sonuç vermiyor. Eski normalleştirmeyle hesabım, dosyalardaki kural ve etiketle 300/300, tanım 1'in son etiketiyle 200/200 aynı.
- **M4 aynı normalleştirmeyi kullanıyor**, ama etkilenmiyor: 11 M4 satırı iki durumda da aynı (10, 14, 17, 18, 19, 22, 24, 27, 33, 43, 46). Tüm market dosyasında (9.615 kayıt) maske 0 kayıtta değişiyor; zincir adlarının hiçbiri farklı katlanmıyor.
- Ajanın kodu maskeyi dosyadaki hazır değerden alıyor, yani M4'ü kendisi sınamamış. Sonuç yine de doğru.
- Kullanıcının onayladığı market 40/50 ve kafe 36/50 bu hatadan etkilenmiyor.

## Beş maddenin durumu

| Madde | Durum | Kanıt |
|---|---|---|
| 1. Tek kaynak cümlesi | Tamam | Ofis ve yazılımla sınırlandı; kafede markanın katkısı (%11,7; 1 satır) yazıldı |
| 2. Elle kontrol sınırlılığı | Kısmen | 13/23/18, düşebilecek 20/15/14 ve tür belirlenebilirliği doğru yazılmış; oranın paydası yanlış (madde 1) |
| 3. Kural hatası bildirimi | Tamam | Evrende 74 / 0 / 0, örnekte satır 36, 27 -> 28; kendi hesabımla aynı |
| 4. Örtüşme | Tamam | Kafe 0; ofis tanım 1'de 2, tanım 2'de 0; yazılım 0 ve 1; kendi hesabımla aynı |
| 5. Dizin sitesi | Kısmen | 27 -> 26 doğru ve raporda yazılı; şehir bağı ve elle belirlendiği bilgisi eksik (madde 2) |

## Yan etki denetimi

- Örnek ve etiket CSV'lerinin değişme zamanı (13:54:08) ve boyutu (21.215 ve 30.329 bayt) Tur 1'dekiyle aynı. Tur 1'de SHA almadığım için bayt eşitliğini özetle kanıtlayamıyorum.
- JSON'daki eski sayım alanları, 7add47c'deki dondurulmuş kodun aynı CSV'den ürettiği özetle üç iş türünde de 0 farklı. Eklenenler yalnızca yeni alanlar.
- Kural dosyası SHA-256 aynı (`2d7902b9…cf69`). 5.4a ve 5.4b dosyaları değişmemiş. Rapor ve kontrol tablosu kod çıktısıyla aynı.
- Normalleştirme "ya olsaydı" hesabında bellekte geçici değiştirilip geri alınıyor; dosya ve etiketler etkilenmiyor.
- pytest: 573 geçti.

## Ad ve web adresi

- Rapor, JSON, araç, test, iki görev dosyası ve bu rapor, üç örnek dosyasındaki adlarla büyük/küçük harf duyarsız tarandı. Tek eşleşme şehir adı; işletme adı, kayıt kimliği ve mutlak yol yok.
- Rapor, JSON, görev dosyaları ve bu raporda web adresi yok. Testlerdeki adresler uydurma ya da genel platform adresi.
- `tools/ad_taramasi.py`: 20 bulgu, hepsi şehir adı ve bu işte değişmeyen dosyalarda.

## Kullanıcıya bakılacaklar

1. Bu, ikinci RED'dir; proje kuralına göre üçüncü tur için kullanıcıya sorulur. Kalan iş bir cümle ve bir sabittir; yeniden örnekleme ya da etiketleme gerekmez.
2. Elle kontrol kararı: 40'a ulaşmak için bilgi yok satırların dörtte üçünden fazlasının (33/43, 38/48, 32/42) uygun çıkması gerekir.
3. Market 40/50 ve kafe 36/50 kararları aksan hatasından etkilenmiyor; yeniden açılmaları gerekmez.

---

# Tur 3 — düzeltme 2 denetimi

Görev: `tasks/faz5-ikinci-kaynak-a-duzeltme2.md`; kural: karar 40. Karar: **KABUL**. Tur 2'nin iki zorunlu maddesi giderildi, karar 40 doğru uygulandı, sayılar ve etiketler değişmedi. Engelleyici bulgu yok.

## Maddelerin durumu

| Madde | Durum | Kanıt |
|---|---|---|
| 1. Payda | Giderildi | Cümle "o 23 / 33 / 28 satırın en az %56,5 / %69,7 / %64,3'ü" diyor ve paydanın bilgi yok satırların tamamı olmadığını yazıyor. Eski ifade raporda yok |
| 2. Dizin sitesi satırı | Giderildi | Sabit `istanbul` anahtarına bağlı; aynı tabloyla `sakarya` için çağırdım, boş sonuç döndü. Raporda "değerlendirici tarafından elle belirlendi (otomatik tespit değildir)" yazıyor; bu doğrudur (Tur 1, kafe satır 44) |
| 3. Karar 40 tablosu | Doğru | Aşağıdaki bağımsız hesap |
| 4. Zamanlama notu | Var | Otomatik sayıların (27/17/22 ve 43/48/42) kural yazılırken bilindiği açıkça yazılı |

## Karar 40, bağımsız hesap

Çözülmemiş satırları etiket CSV'sindeki üç kaynak durumundan saydım; ajanın özet işlevini kullanmadım.

| İş türü | Çözülmemiş | Çözülmüşlerde uygun | Gereken | Oran | Sonuç | Bilgi amaçlı oran |
|---|---|---|---|---|---|---|
| Kafe-restoran | 43 | 7 | 33 | %76,7 | uygulanmaz | 13/23 (%56,5) |
| Ticari ofis | 48 | 2 | 38 | %79,2 | uygulanmaz | 23/33 (%69,7) |
| Yazılım ofisi | 42 | 8 | 32 | %76,2 | uygulanmaz | 18/28 (%64,3) |

- Hepsi rapor ve JSON ile aynı. Üç iş türü de "yalnızca endeks, yerleşim modeli yok" kalıyor.
- Sınır denemesi (uydurma satırlarla): 10/20 uygulanır (tam yarı), 9/19 uygulanır, 11/21 uygulanmaz, 40/50 uygulanmaz; eşik zaten aşılmışsa "gerekmez". Karar 40 ile uyumlu.
- Kafe satır 44'ün kanıtı sayılmasaydı oran 34/44 (%77,3) olurdu; sonuç değişmez.

## Değişmezlik

- Örnek ve etiket CSV'lerinin SHA-256 değerleri Tur 2'de aldığım değerlerle aynı (`d8958bf1…349a`, `7cf45c7c…30b9`).
- Kural dosyası `2d7902b9…cf69`.
- JSON'un eski sayım alanları, 7add47c'deki dondurulmuş kodun aynı CSV'den ürettiği özetle üç iş türünde de 0 farklı. Tur 2'de eklenen elle kontrol alanlarının değerleri de Tur 2'dekiyle aynı.
- Rapor ve git dışı kontrol tablosu kod çıktısıyla aynı.
- Profiller, ağırlıklar, ilk 20 ilçe raporu, 5.4a kural tablosu, özeti, kontrol kararı ve kodu 4c97882'den beri değişmemiş. 6 endeks parquet'i 2026-12-10 tarihli. 5.4b dosyalarında commit edilmemiş değişiklik yok.
- Araçta ağ çağrısı, model kurma ve data/firma erişimi yok.

## Yöneticinin test düzeltmesi

`tests/test_yerlesim_pozitif.py` satır 575 (`adlar, *_ =`): doğru ve yeterli. `ad_listesi_ayikla` 9be062e'den beri 4 değer döndürüyor; işlevin başka kullanıcıları (`tools/ad_taramasi.py` ve `tests/test_ad_taramasi.py`) uyumlu. Testin denetlediği koşullar değişmedi. Dosyadaki tek fark bu satır. Düzeltme commit edilene kadar HEAD'de bu test hata verir.

## Rapor, ad taraması ve test

- Raporu baştan sona okudum: eski ifade, çelişki, eski test sayısı, işletme adı, web adresi, ciro ya da satış tahmini ve bağımsız insan doğrulaması iddiası yok. Ciro ve doğrulama sözcükleri yalnızca olumsuz uyarı cümlesinde geçiyor.
- `tools/ad_taramasi.py`: TEMİZ, çıkış kodu 0 (424 ad tarandı, 1 şehir adı atlandı). Büyük/küçük harf duyarsız kendi taramamda yalnızca şehir adı ve serbest listedeki bir market zinciri eşleşti.
- pytest: 626 geçti.

## Engelleyici olmayan öneriler

1. Raporun "Durum" satırı elle kontrolün kullanıcıda olduğunu söylüyor, JSON'da da `elle_kontrol.degistirebilir: true` duruyor. Karar 40 sonucu artık "uygulanmaz" olduğu için bu alanlar tek başına okunursa yanıltabilir. Uygulamada (Faz 6) `elle_kontrol_kurali.sonuc` kullanılmalı.
2. Satır 44 sayılmasaydı karar 40 oranının 34/44 olacağı ve sonucun değişmeyeceği rapora eklenebilir.

## Kullanıcıya bakılacaklar

1. Üç iş türünde yerleşim modeli kurulmuyor; uygulamada yalnızca endeks gösterilecek.
2. Karar 40 otomatik sayılar bilinirken yazıldı. Oranlar yarı sınırından uzak (%76-79), ama bu sıralama raporda açık kalmalı.
