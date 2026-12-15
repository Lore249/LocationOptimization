# Faz 5 — İkinci kaynak (Overture alanları) yeniden değerlendirme raporu

Durum: Aşama 2 çıktısı (kod çıktısı; elle düzenlenmez). Kapı kararı ve elle kontrol kullanıcıdadır. Kesin sonuç değildir; bu bir pozitif tanımı kalite kontrolüdür, bağımsız insan doğrulaması değildir. Ciro, satış veya talep tahmini içermez.

Şehir: istanbul; Overture sürümü 2026-11-18.0; eşik en az 40/50 'uygun'. Kural dosyası ve 5.4a kural tablosu önce/sonra SHA-256 ile karşılaştırıldı ve değişmedi.

Birleştirme kuralı (sabit): karşı kanıt -> 'uygun değil'; kanıt -> 'uygun'; ikisi birlikte (aynı kaynakta ya da kaynaklar arası) -> 'şüpheli'; hiçbirinde bilgi yok -> 1. aşama etiketi. Etiketi belirleyen kaynak her satırda yazılır. 'Kaynaklar' (sources) yalnızca varlık kanıtıdır; etiketi değiştirmez.

## Kuralların dondurulması

Kurallar (`models/yerlesim_ikinci_kaynak_kural.json`) yeni 50'lik örnekler çekilmeden ÖNCE yazıldı, yönetici tarafından incelenip commit edildi ve donduruldu. Kural dosyasının son commit kimliği: `7add47cde512`. 5.4a kural tablosu değiştirilmedi (son commit: `3e05124a61e0`). Kural dosyası, kural tablosu, seed, tanım ve eşik Aşama 2 boyunca değişmedi (SHA-256 önce = sonra). Kuralda hata görülürse düzeltilmez, raporlanır.

Yönetici düzeltmeleri (örnekten önce):
- 'market' içerir -> tam (+ supermarket, hipermarket içerir): 'marketing' sözcüğünü perakende sanmasın (kafe-restoran, ticari ofis karşı kanıt).
- 'manti' içerir -> tam: 'mantik', 'romantik' eşleşmesin (kafe-restoran kanıt).

Sınır aşımı beyanı (Aşama 1): Kural yazılırken ajan, ofis ve yazılım evreninde 2 ve üzeri kayıtta geçen web alan adlarını ve 2-3 kayıtlık marka adlarını da gördü; görev yalnızca çok kayıtta geçen genel barındırıcılara izin veriyordu. Ajanın beyanına göre bunlardan kurala giren yok. Yeni 50'lik örnekler çekilmedi.

## Bağımsızlık sınırı

Alternatif kategoriler aynı Overture sınıflandırmasından gelir; web adresi çoğu kez işletme adını tekrarlar. Bunlar bağımsız kanıt değildir; ikinci kaynak yalnızca adın göstermediği bilgiyi aynı veri kümesinin başka alanlarından okur. Bu evrende her kayıt tek bir kaynak veri setinden gelir (en az iki bağımsız veri setinde geçen kayıt: kafe-restoran 0, ticari ofis 0, yazılım ofisi 0); alternatif kategori alanı evrende kafe-restoran 236/34264, ticari ofis 0/1365, yazılım ofisi 0/1951 kayıtta dolu. Ticari ofis ve yazılım ofisinde fiilen tek kaynak web adresidir ve çoğu kez işletme adını tekrarlar (marka alanı evrende ticari ofis %0,6, yazılım ofisi %1,7 dolu; alternatif kategori alanı boştur). Kafe-restoranda marka alanı da katkı verir (evrende %11,7 dolu; örnekte etiketi tek başına değiştiren satır: web 1, marka 1, alternatif kategori 0); yine de kanıtın çoğu adın zaten gösterdiği bilgidir. Kaynak veri seti alanı yalnızca varlık işaretidir ve etiketi değiştirmez. Aşağıda yalnızca web + marka ile (alternatif kategori olmadan) çıkan sayı bilgi amaçlıdır; karara girmez.

## Kafe-restoran

- 1. aşama: uygun 25, şüpheli 25, uygun değil 0 (50 satır).
- İkinci kaynaktan sonra (karara girer): uygun 27, şüpheli 23, uygun değil 0.
- Yalnızca web + marka (bilgi amaçlı, karara girmez): uygun 27, şüpheli 23, uygun değil 0.
- Aynı kayıtta kanıt ve karşı kanıt (şüpheli): 0.
- Önceki örneklerle örtüşen kayıt (önceki örnekler karar için kullanılmadı; sayı = örtüşen / önceki örnekteki kayıt): 5.4a örneği (tanım 1, seed 20261210): 0 / 50.
- Kanıt yalnızca web adresinden geldi ve 'uygun' verdi: 4 satır; bunların 3 tanesinde eşleşen sözcük işletme adında da geçiyor (adı tekrar eden kanıt), 1 tanesinde geçmiyor. Web adresinde kanıt sözcüğü olan 5 satırın 4 tanesinde sözcük adda da geçiyor.
- Varlık doğrulandı (en az iki bağımsız veri seti): 0 / 50.

| Kaynak (tek başına, 1. aşamaya göre) | Değişen satır | Uygun olmayan -> uygun | Uygun -> uygun olmayan |
|---|---|---|---|
| Web sitesi | 1 | 1 | 0 |
| Marka | 1 | 1 | 0 |
| Alternatif kategori | 0 | 0 | 0 |

- Etiketi belirleyen kaynak (satır sayısı): birinci_asama 43; marka 2; web 4; web+marka 1.
- 'Bilgi yok' kalan satır: 43 (1. aşamada uygun 20, şüpheli 23, uygun değil 0).
- Bilgi yok satırların hepsi uygun çıksa ulaşılabilecek en yüksek 'uygun': 50 / 50 (eşik 40); bu yalnızca kuramsal üst sınırdır, elle kontrolün uygulanıp uygulanmayacağını aşağıdaki karar 40 kuralı belirler. Elle kontrol yapılmadı.
- Sınırlılık: son 'uygun' 27 olduğundan eşiğe (40) ulaşmak için en az 13 net dönüşüm gerekir; 1. aşamada uygun olmayan ve ikinci kaynakta çözülmemiş 23 satır dönüşebilir. Bu, o 23 satırın en az %56,5'inin uygun çıkması demektir (payda: dönüşebilecek satır; 'bilgi yok' satırların tamamı değil). 'Bilgi yok' satırlar arasındaki 20 uygun satır da elle kontrolde düşebilir; her düşüş gereken dönüşüm sayısını bir artırır. Süre: 43 satır için yaklaşık 43 dakika (satır başına 1 dakika). Kafe-restoranda tür çoğu kez haritada görülebilir; bu sınırlılık ofis ve yazılımda daha büyüktür.
- Karar kuralına göre durum (otomatik sayılarla): son etiketle 40/50 altı: iş türü 'yalnızca endeks, yerleşim modeli yok' olarak kalır; Faz 5'te yeniden deneme yapılmaz. Elle kontrol kuralı (karar 40) sonucu: elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok (ayrıntı aşağıdaki karar 40 tablosunda).

| Alan doluluğu | Evren n | Evren dolu | Örnek dolu (50) |
|---|---|---|---|
| Web sitesi dolu | 34264 | 12758 (%37,2) | 18 (%36,0) |
| Web sitesi genel olmayan | 34264 | 10518 (%30,7) | 12 (%24,0) |
| Marka dolu | 34264 | 4007 (%11,7) | 3 (%6,0) |
| Alternatif kategori dolu | 34264 | 236 (%0,7) | 0 (%0,0) |
| En az iki bağımsız veri seti | 34264 | 0 (%0,0) | 0 (%0,0) |

## Ticari ofis

- 1. aşama: uygun 17, şüpheli 33, uygun değil 0 (50 satır).
- İkinci kaynaktan sonra (karara girer): uygun 17, şüpheli 33, uygun değil 0.
- Yalnızca web + marka (bilgi amaçlı, karara girmez): uygun 17, şüpheli 33, uygun değil 0.
- Aynı kayıtta kanıt ve karşı kanıt (şüpheli): 0.
- Önceki örneklerle örtüşen kayıt (önceki örnekler karar için kullanılmadı; sayı = örtüşen / önceki örnekteki kayıt): 5.4a tanım 1 örneği (seed 20261210): 2 / 50; 5.4a tanım 2 örneği (seed 20261212): 0 / 50.
- Kanıt yalnızca web adresinden geldi ve 'uygun' verdi: 2 satır; bunların 2 tanesinde eşleşen sözcük işletme adında da geçiyor (adı tekrar eden kanıt), 0 tanesinde geçmiyor. Web adresinde kanıt sözcüğü olan 2 satırın 2 tanesinde sözcük adda da geçiyor.
- Varlık doğrulandı (en az iki bağımsız veri seti): 0 / 50.

| Kaynak (tek başına, 1. aşamaya göre) | Değişen satır | Uygun olmayan -> uygun | Uygun -> uygun olmayan |
|---|---|---|---|
| Web sitesi | 0 | 0 | 0 |
| Marka | 0 | 0 | 0 |
| Alternatif kategori | 0 | 0 | 0 |

- Etiketi belirleyen kaynak (satır sayısı): birinci_asama 48; web 2.
- 'Bilgi yok' kalan satır: 48 (1. aşamada uygun 15, şüpheli 33, uygun değil 0).
- Bilgi yok satırların hepsi uygun çıksa ulaşılabilecek en yüksek 'uygun': 50 / 50 (eşik 40); bu yalnızca kuramsal üst sınırdır, elle kontrolün uygulanıp uygulanmayacağını aşağıdaki karar 40 kuralı belirler. Elle kontrol yapılmadı.
- Sınırlılık: son 'uygun' 17 olduğundan eşiğe (40) ulaşmak için en az 23 net dönüşüm gerekir; 1. aşamada uygun olmayan ve ikinci kaynakta çözülmemiş 33 satır dönüşebilir. Bu, o 33 satırın en az %69,7'inin uygun çıkması demektir (payda: dönüşebilecek satır; 'bilgi yok' satırların tamamı değil). 'Bilgi yok' satırlar arasındaki 15 uygun satır da elle kontrolde düşebilir; her düşüş gereken dönüşüm sayısını bir artırır. Süre: 48 satır için yaklaşık 48 dakika (satır başına 1 dakika). Haritada ad ve sokak görüntüsüyle bir yerin varlığı görülebilir, ancak 'ticari ofis' ya da 'yazılım ofisi' türü çoğu kez belirlenemeyebilir (tabelasız plaza katı, kayıtlı adres); bu sınırlılık kafe-restoranda daha azdır.
- Karar kuralına göre durum (otomatik sayılarla): son etiketle 40/50 altı: iş türü 'yalnızca endeks, yerleşim modeli yok' olarak kalır; Faz 5'te yeniden deneme yapılmaz. Elle kontrol kuralı (karar 40) sonucu: elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok (ayrıntı aşağıdaki karar 40 tablosunda).

| Alan doluluğu | Evren n | Evren dolu | Örnek dolu (50) |
|---|---|---|---|
| Web sitesi dolu | 1365 | 1286 (%94,2) | 47 (%94,0) |
| Web sitesi genel olmayan | 1365 | 1264 (%92,6) | 46 (%92,0) |
| Marka dolu | 1365 | 8 (%0,6) | 1 (%2,0) |
| Alternatif kategori dolu | 1365 | 0 (%0,0) | 0 (%0,0) |
| En az iki bağımsız veri seti | 1365 | 0 (%0,0) | 0 (%0,0) |

## Yazılım ofisi

- 1. aşama: uygun 22, şüpheli 28, uygun değil 0 (50 satır).
- İkinci kaynaktan sonra (karara girer): uygun 22, şüpheli 28, uygun değil 0.
- Yalnızca web + marka (bilgi amaçlı, karara girmez): uygun 22, şüpheli 28, uygun değil 0.
- Aynı kayıtta kanıt ve karşı kanıt (şüpheli): 0.
- Önceki örneklerle örtüşen kayıt (önceki örnekler karar için kullanılmadı; sayı = örtüşen / önceki örnekteki kayıt): 5.4a tanım 1 örneği (seed 20261210): 0 / 50; 5.4a tanım 2 örneği (seed 20261212): 1 / 50.
- Kanıt yalnızca web adresinden geldi ve 'uygun' verdi: 8 satır; bunların 7 tanesinde eşleşen sözcük işletme adında da geçiyor (adı tekrar eden kanıt), 1 tanesinde geçmiyor. Web adresinde kanıt sözcüğü olan 8 satırın 7 tanesinde sözcük adda da geçiyor.
- Varlık doğrulandı (en az iki bağımsız veri seti): 0 / 50.

| Kaynak (tek başına, 1. aşamaya göre) | Değişen satır | Uygun olmayan -> uygun | Uygun -> uygun olmayan |
|---|---|---|---|
| Web sitesi | 0 | 0 | 0 |
| Marka | 0 | 0 | 0 |
| Alternatif kategori | 0 | 0 | 0 |

- Etiketi belirleyen kaynak (satır sayısı): birinci_asama 42; web 8.
- 'Bilgi yok' kalan satır: 42 (1. aşamada uygun 14, şüpheli 28, uygun değil 0).
- Bilgi yok satırların hepsi uygun çıksa ulaşılabilecek en yüksek 'uygun': 50 / 50 (eşik 40); bu yalnızca kuramsal üst sınırdır, elle kontrolün uygulanıp uygulanmayacağını aşağıdaki karar 40 kuralı belirler. Elle kontrol yapılmadı.
- Sınırlılık: son 'uygun' 22 olduğundan eşiğe (40) ulaşmak için en az 18 net dönüşüm gerekir; 1. aşamada uygun olmayan ve ikinci kaynakta çözülmemiş 28 satır dönüşebilir. Bu, o 28 satırın en az %64,3'inin uygun çıkması demektir (payda: dönüşebilecek satır; 'bilgi yok' satırların tamamı değil). 'Bilgi yok' satırlar arasındaki 14 uygun satır da elle kontrolde düşebilir; her düşüş gereken dönüşüm sayısını bir artırır. Süre: 42 satır için yaklaşık 42 dakika (satır başına 1 dakika). Haritada ad ve sokak görüntüsüyle bir yerin varlığı görülebilir, ancak 'ticari ofis' ya da 'yazılım ofisi' türü çoğu kez belirlenemeyebilir (tabelasız plaza katı, kayıtlı adres); bu sınırlılık kafe-restoranda daha azdır.
- Karar kuralına göre durum (otomatik sayılarla): son etiketle 40/50 altı: iş türü 'yalnızca endeks, yerleşim modeli yok' olarak kalır; Faz 5'te yeniden deneme yapılmaz. Elle kontrol kuralı (karar 40) sonucu: elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok (ayrıntı aşağıdaki karar 40 tablosunda).

| Alan doluluğu | Evren n | Evren dolu | Örnek dolu (50) |
|---|---|---|---|
| Web sitesi dolu | 1951 | 1642 (%84,2) | 43 (%86,0) |
| Web sitesi genel olmayan | 1951 | 1612 (%82,6) | 42 (%84,0) |
| Marka dolu | 1951 | 33 (%1,7) | 1 (%2,0) |
| Alternatif kategori dolu | 1951 | 0 (%0,0) | 0 (%0,0) |
| En az iki bağımsız veri seti | 1951 | 0 (%0,0) | 0 (%0,0) |

## Elle kontrol kuralı (karar 40)

Kural (kullanıcı, karar 40): 40/50'ye ulaşmak için çözülmemiş satırların EN FAZLA YARISININ uygun çıkması gerekiyorsa o türün çözülmemiş bütün satırlarına elle kontrol uygulanır (süre önce bildirilir, kullanıcı onaylamadan başlamaz). Yarıdan fazlası gerekiyorsa uygulanmaz; tür 'yalnızca endeks, yerleşim modeli yok' kalır. Eşitlik (tam yarı) 'uygulanır' sayılır. Tanım: çözülmemiş satır = ikinci kaynakta 'bilgi yok' kalan satır; gereken uygun = 40 - (çözülmüş satırlardaki uygun); oran = gereken uygun / çözülmemiş satır.

Zamanlama notu: kural elle kontrolün sonuçlarından önce yazıldı; ancak otomatik kısmın sayıları (kafe-restoran 27, ticari ofis 17, yazılım ofisi 22 uygun; 43 / 48 / 42 bilgi yok) kuralın yazıldığı sırada biliniyordu.

| İş türü | Çözülmemiş satır | Çözülmüş satırlardaki uygun | Eşik için gereken uygun | Oran (gereken / çözülmemiş) | Kural sonucu | Bilgi amaçlı: dönüşebilecek satır üzerinden oran |
|---|---|---|---|---|---|---|
| kafe-restoran | 43 | 7 | 33 | %76,7 | elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok | %56,5 (13 / 23) |
| ticari ofis | 48 | 2 | 38 | %79,2 | elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok | %69,7 (23 / 33) |
| yazılım ofisi | 42 | 8 | 32 | %76,2 | elle kontrol uygulanmaz; yalnızca endeks, yerleşim modeli yok | %64,3 (18 / 28) |

Bilgi amaçlı sütun karara girmez: çözülmemiş satırlar içindeki uygun satırların uygun kalacağı varsayımıyla, yalnızca 1. aşamada uygun olmayan çözülmemiş satırlar üzerinden hesaplanır.

## Kural hatası bildirimi: 1. aşama ad normalleştirmesi

1. aşama ad normalleştirmesi (yerlesim_pozitif.ad_normallestir) Türkçe dışı aksanlı harfleri (ör. é) harfe katlamıyor, boşluğa çeviriyor; aksanlı yazılan bir sözcük (ör. 'café') kural kalıbıyla eşleşmiyor. Düzeltilmedi, etiket ve kural değişmedi; yalnızca 'düzeltilmiş olsaydı' hesabı raporlanır. Karar durumu değişmedi.

| İş türü | Evren kaydı | Adı farklı katlanan | 1. aşama etiketi değişecek (evren) | Bu işin örnek satırı: adı farklı katlanan | Etiketi değişecek satır (no) |
|---|---|---|---|---|---|
| kafe-restoran | 34264 | 713 | 74 (şüpheli -> uygun: 74) | 2 | 36 (şüpheli -> uygun; ikinci kaynak sonrası şüpheli -> uygun) |
| ticari ofis | 1365 | 8 | 0 | 0 | yok |
| yazılım ofisi | 1951 | 12 | 0 | 0 | yok |

- kafe-restoran: düzeltilmiş normalleştirmeyle ikinci kaynak sonrası 'uygun' 27 yerine 28 olurdu (karar 40 için çözülmüş satırlardaki uygun 7 yerine 7; eşik 40: değişmez).
- ticari ofis: düzeltilmiş normalleştirmeyle ikinci kaynak sonrası 'uygun' 17 yerine 17 olurdu (karar 40 için çözülmüş satırlardaki uygun 2 yerine 2; eşik 40: değişmez).
- yazılım ofisi: düzeltilmiş normalleştirmeyle ikinci kaynak sonrası 'uygun' 22 yerine 22 olurdu (karar 40 için çözülmüş satırlardaki uygun 8 yerine 8; eşik 40: değişmez).

Aynı hata 5.4a'nın mevcut örneklerinde (yalnızca raporlanır; 5.4a dosyaları değiştirilmedi):

- tanım 1, kafe-restoran: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 36 yerine 36; eşik koşulu değişmez.
- tanım 1, market: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 40 yerine 40; eşik koşulu değişmez.
- tanım 1, ticari ofis: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 19 yerine 19; eşik koşulu değişmez.
- tanım 1, yazılım ofisi: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 20 yerine 20; eşik koşulu değişmez.
- tanım 2, ticari ofis: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 12 yerine 12; eşik koşulu değişmez.
- tanım 2, yazılım ofisi: etiketi değişecek satır sayısı 0 (no: yok); 'uygun' 19 yerine 19; eşik koşulu değişmez.

## Sınırlılık: dondurulmuş genel listede olmayan dizin sitesi

Protokol dizin sitelerini 'bilgi yok' sayar; ancak aşağıdaki satır(lar)ın web kanıtı, dondurulmuş genel barındırıcı listesinde bulunmayan bir dizin sitesinden gelir. Satır değerlendirici tarafından elle belirlendi (otomatik tespit değildir). Liste değiştirilmedi ve etiket değişmedi; yalnızca bu kanıt sayılmasaydı ne olacağı yazılır.

- kafe-restoran satır 44: son 'uygun' 27; bu kanıt sayılmasaydı 26.

## Bilinmeyenler ve riskler

- Döngüsellik: pozitif tanım Overture kategorisidir; ikinci kaynak da Overture alanlarıdır. Alternatif kategori aynı sınıflandırmadan, web adresi ve marka çoğu kez aynı ad alanından türer; bağımsız kanıt sayılmaz.
- Web adresi yalnızca metin olarak okundu; site açılmadı, içerik doğrulanmadı. Alan adı ile gerçek faaliyet arasında fark olabilir.
- Kısa terimler (kafe, cafe, pide, ofis, soft vb.) sözcük kenarında eşleşir; nadir yanlış eşleşme mümkündür.
- Kaynak veri setleri: bu evrende her kayıt tek bir kaynak veri setinden geliyorsa 'varlık doğrulandı' işareti bilgi vermez.
- Kurallardaki seçimler (hangi sözcük, marka, kategori) Aşama 1'de örnekten önce yazıldı; yine de tartışmalıdır ve kullanıcı incelemesine açıktır.
- Örnek 50 satırdır; sayılardaki belirsizlik büyüktür. Eşik kararı kullanıcıya aittir.
