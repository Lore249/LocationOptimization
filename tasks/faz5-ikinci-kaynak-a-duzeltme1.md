# Faz 5 ikinci kaynak, otomatik kısım — düzeltme 1 (yalnızca rapor)

Kaynak: `reports/degerlendirme-faz5-yeniden-degerlendirme.md`, Tur 1 (RED). Ajan: model-ajani.
**Değişmez:** örnekler, etiketler, kural dosyası (7add47c), 5.4a kural tablosu, seed, eşik, sayılar, karar durumu. Düzeltmeler `rapor_metni` üzerinden, sayılar koddan.

1. "Fiilen tek kaynak web adresidir" cümlesi yalnızca ticari ofis ve yazılım ofisi için yazılır; kafede markanın katkısı ayrıca belirtilir.
2. Elle kontrol sınırlılığı: 40'a ulaşmak için gereken net dönüşüm sayısı (iş türü başına, koddan); "bilgi yok" satırlar arasındaki uygunların da düşebileceği ve gereken sayıyı artıracağı; ticari ofis ve yazılım ofisi türünün harita ve sokak görüntüsünden çoğu kez belirlenemeyebileceği.
3. Kural hatası bildirimi: 1. aşama ad normalleştirmesi "é" gibi aksanlı harfleri boşluğa çeviriyor. Etkilenen evren kaydı ve örnek satırı sayısı yazılır; düzeltilmediği ve kararı değiştirmediği belirtilir. Aynı hatanın 5.4a'nın mevcut dört iş türü örneğinde (tanım 1 ve tanım 2) kaç satırın etiketini etkilediği de sayılıp **yalnızca raporlanır**; 5.4a dosyaları değiştirilmez.
4. Önceki örnekle örtüşme: ticari ofis ve yazılım ofisi için hem tanım 1 hem tanım 2 örneğiyle ayrı ayrı; hangi örnekle karşılaştırıldığı yazılır.
5. Kafe satır 44'ün kanıtı, dondurulmuş genel barındırıcı listesinde olmayan bir dizin sitesinden geliyor; sayılmasaydı kafe sayısının ne olacağı sınırlılık olarak yazılır.

Başarı ölçütü: etiket CSV'sinde ve JSON'daki mevcut sayılarda değişiklik yok (önce kopya al, alan alan karşılaştır); disk raporu = kod çıktısı; pytest geçer; commit'e girecek dosyalarda ad ve web adresi yok; değerlendirme raporuna dokunulmaz; commit yok.
