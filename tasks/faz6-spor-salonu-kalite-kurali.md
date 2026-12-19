# Faz 6.2b — Spor salonu pozitif etiket kalite kontrolü kuralı

Tarih: 2026-12-19. **Bu kural, örnek çekilmeden ve elle bakıştan önce yazılır ve commit edilir; sonuç ne olursa olsun değişmez.** Değişiklik kullanıcı kararı ister. Dayanak: karar 45, karar 53 (`tasks/kararlar-faz5.md`); biçim Adım 5.4a'daki (`tasks/faz5-yerlesim-a.md`) 50 örnek kontrolünün aynısıdır, yeni yöntem yok.

## Ne sınanır, ne sınanmaz
Yalnızca etiketin makullüğü: Overture'da `taxonomy.primary = gym` olan kayıtlar gerçekten "spor salonu" mu? Endeksin iyi olduğunu, rakip sayısının eksiksiz olduğunu ya da yaya akışıyla uyumu **sınamaz**. Sonuç "makullük testi"dir, kanıt değildir.

## Evren ve örnekleme
- Evren: Overture `2026-11-18.0` İstanbul places dosyasında `taxonomy.primary = gym` ve `operating_status` kalıcı kapalı olmayan kayıtlar (sayım: `models/spor_salonu_sayim_istanbul.json`: 4.426 kayıt, hepsinin `operating_status` değeri boş; kalıcı kapalı 0). `pilates_studio`, `yoga_studio`, `sport_or_fitness_facility` ve diğer yakın kategoriler evrene girmez.
- Örnek: 50 kayıt, `tools/yerlesim_pozitif.ornek_sec(idler, 50, SEED_ORNEK)`; kayıt kimlikleri sıralanıp tekilleştirilir, yerine koymasız. **SEED_ORNEK = 20261221.** Uygun satırlardan kullanıcıya gösterilecek 10 satırlık alt örnek için `uygun_ornek(..., 10, SEED_UYGUN)`, **SEED_UYGUN = 20261222**. İki seed da bu dosyada, hiçbir kayda bakılmadan sabitlendi.
- Örnek ve elle bakış **ağırlık onayından sonra** yapılır. Elle bakış gerekirse satır sayısı (50) ve tahmini süre önce bildirilir.

## Etiketleme
Her kayıt için ad, `taxonomy.primary`, `confidence` ve (varsa) `taxonomy.alternates` alanlarına bakılır; üç etiketten biri verilir ve en çok bir cümle gerekçe yazılır:
- **uygun:** kayıt, ad ve kategorisinden aletli çalışma (fitness, vücut geliştirme) sunan bir spor salonu olarak anlaşılıyor.
- **şüpheli:** salon olup olmadığı addan ya da kategoriden anlaşılmıyor; ad boş ya da yalnızca kişi/semt adı; aynı yerde görünen çift kayıt; yalnızca kişisel antrenör hizmeti gibi duran kayıt.
- **uygun değil:** açıkça başka bir iş (pilates, yoga, dövüş sporu, yüzme, dans, spor mağazası ve benzeri) ya da spor salonu olmayan bir yer.
Yalnızca bu alanlar kullanılır; web araması gibi veri kaynağı dışı bilgiye başvurulmaz.

## Geçme ölçütü
- **En az 40/50 "uygun" (%80).** Eşik Adım 5.4a'dakiyle aynıdır ve sonuçlardan önce sabittir. Tam eşikte, tek satırlık değişimin sonucu çevirebileceği raporda yazılır (50 örnekte yaklaşık ±%14 belirsizlik).
- **İkinci kaynak kontrolü ve karar 40'taki "çözülmemiş satırların yarısı" kuralı bu iş türü için uygulanmaz** (spor salonu için ikinci kaynak tanımlı değil); sonuç 50 satırın doğrudan etiketinden okunur.
- Ajan etiketi ile kullanıcının etiketi farklıysa kullanıcınınki geçerlidir; kalite kararı kullanıcı kontrolünden sonra kesinleşir (karar 40, 5.4a madde 4).

## Sonuç
- **40/50 ve üstü:** "devam" önerisi; iş türü yine de "yalnızca endeks" olarak kalır (yerleşim modeli ayrıca onay ister; karar 53). Etiket: istasyon yolcu testi çalıştırılmadıkça "Henüz sınanmadı" (`tasks/faz6-gorevler.md`, iş türü kalite etiketi).
- **40/50'nin altı:** iş türü **"yalnızca endeks" ve Zayıf etiketle çıkar** (karar 53); bu raporlanır; yerleşim modeli kurulmaz.
- İstasyon yolcu testi spor salonu için çalıştırılırsa eşik (0,4) ve birim listesi değişmez; sonuç ne olursa olsun yazılır (öneri, kullanıcıya ayrıca sorulur).

## Gizlilik (kural 14)
Ad içeren örnek ve kontrol tabloları yalnızca `gecici/spor_salonu/` altına (git dışı) yazılır; kullanıcıya göstermek için `reports/` altında bir yol gerekirse, dosya yazılmadan önce `.gitignore`'a eklenir; rapor ve commit yalnızca sayı ve satır numarası taşır; testlerde uydurma ad kullanılır. Ciro, kira ve siyasi veri yoktur; `data/firma/` açılmaz.
