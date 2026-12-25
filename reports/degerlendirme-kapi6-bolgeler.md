Karar: KABUL

# Değerlendirme: Kapı 6 bölge listesi, Tur 2 (güncel)

Tarih: 2026-12-25. Denetlenen: `reports/kapi6-bolgeler.md` (düzeltilmiş). Görev: `tasks/faz6-kapi6-bolge-listesi.md`, "Düzeltme 1".

Tur 1'deki iki hata giderildi. Bölgeler, sıralar, aralıklar ve bağlantılar hâlâ doğru. Yeni metinlerde hata bulunmadı.

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Düzeltme 1: spor salonu notu | "Bu sınama spor salonu için yapılmadı" eklendi; Zayıf etiketinin veri tanımı kontrolünden geldiği yazıyor | Geçti |
| Düzeltme 2: bölge alanı | "yaklaşık 0,8 km²" yazıyor; ölçülen 0,81-0,82 km². 560 m duruyor | Geçti |
| Düzeltme 3: etiket anlamları | Üç etiketin de kısa açıklaması var | Geçti |
| Düzeltme 4: harita merkezi | "harita açıldığında ekranın ortası bölgenin merkezidir" yazıyor | Geçti |
| 10 satır ve 10 bağlantı | `sina.py` düzeltilmiş dosyada yeniden çalıştırıldı: 81 kontrolün 81'i geçti. Beklenen değerler katmanlardan hesaplandı, önceki sürümden alınmadı | Geçti |
| Zayıf (market) ve Sınırlı açıklamaları | `models/geriye_test_market_tek_istanbul.json`: market iki basit ölçüden de düşük; kafe ve yazılım ofisi ikisinden de ayırt edilemiyor. Karar 52 ile tutarlı | Geçti |
| "50 kaydın en az 13'ü" | `models/kalite_kontrol_spor_salonu_istanbul.json`: örnek 50, uygun değil 13, etiketlenmeyen 37. Kalan 37 bilinmediği için "en az" doğru | Geçti |
| "bir insan değil, yapay zekâ yaptı" | Aynı dosya ve karar 55: 13 satırı Claude etiketledi, insan kontrolü yapılmadı. Cümle uygulamadakiyle aynı | Geçti |
| Karar 59 | Sakarya için "yaya akışı testi yapılamadı" yazıyor; İstanbul sınaması ve market nedeni "İstanbul" diye anılıyor, Sakarya'ya taşınmıyor | Geçti |
| Yasak ifade, ciro, siyasi veri | Aranan sözcüklerin hiçbiri yok | Geçti |
| İşletme adı | `tools/ad_taramasi.py`: TEMİZ | Geçti |
| Yan etki | `data/uygulama/kullanim/` boş; izlenen dosyalarda değişiklik yok | Geçti |

Yapılmayanlar: `python -m pytest -q` yöneticinin talimatıyla çalıştırılmadı. Ağa çıkılmadı, bağlantılar açılmadı. Bu karar yalnızca bölge listesi içindir; Kapı 6'yı yalnızca kullanıcı geçirir.

Açık konu (bu görevin dışında): "0,7 km²" ifadesi `app/sorgu.py` ve `reports/uygulama-ornekleri.md` içinde duruyor. Kullanıcı uygulamada 0,7, bu listede 0,8 görecek.

Geçici dosyalar (`gecici/degerlendirme-kapi6-bolgeler/`): `sina.py`, `sina-cikti.txt` (Tur 1), `sina-cikti-tur2.txt`, `tur1.md` (Tur 1 raporunun kopyası), `tur2.md`.

## Kullanıcıya bakılacaklar

1. Bir bağlantıyı açın: harita uydu görünümünde ve doğru ilçede mi açılıyor?
2. Her bölgede yerleşim var mı, yoksa çoğu orman, su, boş arazi, askeri alan ya da sanayi mi?
3. Sakarya'daki beş bölge yerel bilginizle çelişiyor mu?

---

# Tur 1 (önceki karar, değiştirilmedi)

Karar: RED

# Değerlendirme: Kapı 6 bölge listesi

Tarih: 2026-12-25. Denetlenen: `reports/kapi6-bolgeler.md`. Görev: `tasks/faz6-kapi6-bolge-listesi.md`.

Bölgeler, sıralar, sıra aralıkları, ilçeler ve bağlantılar doğru. RED yalnızca iki metin hatası için verildi. Bölge listesi ve bağlantılar değişmeyecek.

## Düzeltilecekler

1. **İstanbul sınama notu spor salonu için doğru değil.** Not şöyle: "İstanbul: raylı sistem yolcu sayılarıyla yapılan sınamada yeterli uyum çıkmadı." İstanbul listesinin 4. bölgesi spor salonundan geliyor, ama spor salonu bu sınamaya hiç girmedi.
   - Kanıt: `models/geriye_test_market_tek_istanbul.json` içinde `yaya_akisi.endeks` altında spor salonu yok. Oradaki bütün iş türlerinin kararı "geçmedi".
   - Uygulama spor salonunda bu cümleye bir düzeltme ekliyor: "Bu sınama spor salonu için yapılmadı; yukarıdaki cümle diğer iş türleri içindir." (`app/sorgu.py`, `sade_ek`). Raporda bu ek yok.
   - Spor salonunun "Zayıf" etiketi başka bir nedenden geliyor: veri tanımı kalite kontrolü geçilmedi (karar 55).
   - Düzeltme: nota "Bu sınama spor salonu için yapılmadı" bilgisi eklensin.
2. **Bölge alanı yanlış.** Raporda "yaklaşık 0,7 km²" yazıyor. Listedeki 10 bölgenin alanı 0,81-0,82 km². Sıralanan bütün bölgelerde de 0,81-0,82 km². 0,7, H3'ün dünya ortalamasıdır (0,737). Aynı cümledeki 560 m ile de çelişiyor: köşesi 560 m uzakta olan altıgenin alanı yaklaşık 0,81 km² eder.
   - Düzeltme: "yaklaşık 0,8 km²" yazılsın ya da alan bilgisi çıkarılsın. 560 m kalsın.

## Kontroller

Yöntem: `gecici/degerlendirme-kapi6-bolgeler/sina.py`. `app/` ve `tools/` içe aktarılmadı; veri-ajani'nin betikleri çalıştırılmadı. Yalnızca katman dosyaları ve h3 kullanıldı. 81 kontrolün 81'i geçti; bu betik yukarıdaki iki metin hatasını sınamıyor.

| Kontrol | Kanıt | Sonuç |
|---|---|---|
| Seçim kuralı | Kural sıfırdan uygulandı; aynı 5 + 5 bölge aynı sırayla çıktı. Atlanan tekrarlar: İstanbul'da ofis 1.; Sakarya'da ofis 1. ve 2., yazılım ofisi 1., spor salonu 1. | Geçti |
| Sıra | On katmanda skordan yeniden hesaplandı; bütün sıralanan bölgelerde `sira` ile aynı | Geçti |
| Sıra aralığı | On katmanda 1.000 denemeden yeniden hesaplandı (p5-p95); bütün bölgelerde aynı. Rapordaki 10 aralık doğru | Geçti |
| Sıralanan bölge sayısı | İstanbul 2.600, Sakarya 3.281 | Geçti |
| İlçe ve "sınırında" ekleri | 10 satır katmanla aynı; dört sınır eki doğru. İlçelerin hepsi tam kapsamlı, eksik uyarı yok | Geçti |
| Koordinat | Bölge merkezinden fark en çok 0,1 m; her nokta kendi bölgesinin içinde; enlem ve boylam doğru sırada | Geçti |
| Bağlantı biçimi | 10 bağlantı görevdeki biçimle birebir aynı. Ağa çıkılmadı, bağlantılar açılmadı | Geçti |
| 560 m | Merkez-köşe uzaklığı 551-565 m, ortalama 559-560 m | Geçti |
| Sağlamlık etiketleri | İstanbul: market Zayıf, kafe Sınırlı ve yazılım Sınırlı sonuç dosyasındaki karşılaştırmalardan, spor salonu Zayıf (en çok 37/50, eşik 40) kalite kontrolü dosyasından çıkıyor. Sakarya: üçü de "Henüz sınanmadı" | Geçti |
| Karar 59 | Sakarya notu var; İstanbul sınaması yalnızca "İstanbul:" diye anılıyor, Sakarya'ya taşınmıyor | Geçti |
| Notların doğruluğu | Görevde istenen notların hepsi var; sonradan eklenen İstanbul notu ve bölge alanı hatalı | **Kaldı** (madde 1 ve 2) |
| Yasak ifade, ciro, siyasi veri | Aranan sözcüklerin hiçbiri yok | Geçti |
| İşletme adı | `tools/ad_taramasi.py`: TEMİZ | Geçti |
| Yan etki | `data/uygulama/kullanim/` boş; izlenen dosyalarda değişiklik yok | Geçti |

`python -m pytest -q` bu denetimde çalıştırılmadı: yöneticinin talimatıyla başka bir değerlendirici çalıştırıyor. Bu rapor test takımı ya da Kapı 6'nın geri kalanı için karar vermez.

## Anlaşılırlık (zorunlu değil)

Metin genel olarak kısa ve anlaşılır. Üç öneri:

- "Sağlamlık etiketi"nin ne demek olduğu yazmıyor. Kısa bir açıklama yeterli: "Zayıf: sonuçlara çok temkinli bakın; Sınırlı: kaba bir ön eleme."
- Bağlantı biçimi haritaya işaret koymayabilir. "Harita açıldığında ekranın ortası bölgenin merkezidir" cümlesi yardımcı olur.
- Listede Sakarya için ofis ve spor salonu görünmüyor, çünkü bu iş türlerinin ilk bölgeleri zaten listede. Sakarya 2 aynı zamanda ofis ve yazılım ofisinde, Sakarya 1 ise spor salonunda 1. sırada (aralık 1-2). Bu yazılabilir.

## Bilinmeyenler ve riskler

- Aynı "0,7 km²" ifadesi uygulamada (`app/sorgu.py`, terimler) ve `reports/uygulama-ornekleri.md` içinde de var. Bu görevin dışında; düzeltilip düzeltilmeyeceğine yönetici karar vermeli.
- Sıra aralığı yalnızca ağırlık belirsizliğini gösterir. Bölgelerin gerçekte uygun olup olmadığı bu denetimde sınanmadı.

## Geçici dosyalar

`gecici/degerlendirme-kapi6-bolgeler/sina.py`, `gecici/degerlendirme-kapi6-bolgeler/sina-cikti.txt`

## Kullanıcıya bakılacaklar

1. Bir bağlantıyı açın: harita uydu görünümünde ve doğru ilçede mi açılıyor?
2. Her bölgede yerleşim var mı, yoksa çoğu orman, su, boş arazi, askeri alan ya da sanayi mi?
3. Sakarya'daki beş bölge yerel bilginizle çelişiyor mu?
