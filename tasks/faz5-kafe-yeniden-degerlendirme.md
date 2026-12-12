# Faz 5 — Kafe-restoran pozitif tanımı: yeniden değerlendirme protokolü

> **YERİNİ ALDI (2026-12-12, karar 37):** Bu protokol `tasks/faz5-yeniden-degerlendirme.md` ile değiştirildi (kafe + ticari ofis + yazılım ofisi; Overture alanları öncelikli; OSM isteğe bağlı; elle kontrol süre bildirimi ve onayla). Kafe seed'leri (20261214, 20261215) aynen korundu. Bu dosya iz için durur; uygulanmaz.

Durum: PLAN (kullanıcı kararı 2026-12-11, karar 35). **Şimdi uygulanmaz.** 5.4b sonuçlarından önce commit edilir; 5.4b bittikten sonra ayrı görev olarak, kullanıcı başlat dediğinde çalıştırılır.
Ajan: model-ajani (örnek ve kod), veri-ajani (ikinci kaynak eşlemesi gerekirse). Denetim: degerlendirici.

## Neden
5.4a'da kafe-restoran 50 örnekte 36 "uygun" aldı (eşik 40/50). Şüphelilerin çoğu adın türü göstermediği satırlardı (ör. tatlıcı/pastane, genel yiyecek adı, site lokali). Bu protokol, tanımı değiştirmeden, şüpheli satırların ikinci bir kaynakla çözülüp çözülemeyeceğini sınar.

## Sabitler (çalıştırmadan önce değişmez)
- **Tanım:** 5.4a kafe-restoran pozitif kümesi aynen (cafe, coffee_shop, restaurant, turkish_restaurant, fast_food_restaurant). Tanım değişikliği bu protokolün kapsamı dışındadır; istenirse önce ayrı bir görev dosyasıyla yazılıp commit edilir.
- **Yeni 50 örnek:** seed **20261214**, `ornek_sec` yöntemi (kimlikler sıralanıp tekilleştirilir, yerine koymasız), evren 5.4a ile aynı. 5.4a'nın 50 örneği karar için kullanılmaz (aynı veriyle iki kez karar vermemek için); örtüşen kayıt sayısı raporlanır.
- **Kontrol tablosunda gösterilecek 10 uygun:** seed **20261215**.
- **Eşik:** en az 40/50 "uygun" (değişmez).

## Adımlar
1. **Kural etiketi:** yeni 50 örnek, mevcut kural tablosuyla (`models/yerlesim_pozitif_kural_istanbul.json`, değiştirilmeden) etiketlenir. Bu "1. aşama etiketi"dir ve raporlanır.
2. **İkinci kaynak kontrolü — 50 satırın TAMAMINA uygulanır** (yalnızca şüphelilere uygulanırsa sonuç yukarı yanlı olur; kaynak "uygun değil" gösterirse "uygun" satır da düşer). Sırayla, yalnızca ücretsiz kaynaklar:
   a. **Overture ek alanları** (aynı sürüm): alternatif kategoriler, web sitesi, sosyal medya, marka alanı. Bir alan yiyecek-içecek işletmesi olduğunu açıkça gösteriyorsa "kanıt var", başka sektör gösteriyorsa "karşı kanıt".
   b. **OpenStreetMap** (ücretsiz, ODbL; yalnızca yerel doğrulama için, türetilmiş veri dağıtılmaz): kaydın 50 m içinde, ad benzerliği eşiği önceden sabit (normalize ad, token örtüşmesi ≥ 0,5) olan bir OSM nesnesi varsa etiketine bakılır: `amenity=cafe|restaurant|fast_food` → kanıt; başka `shop`/`office`/`amenity` → karşı kanıt; eşleşme yoksa "bilgi yok". OSM lisansı ve atıfı kullanılmadan önce ATTRIBUTION.md'ye işlenir.
   c. **Harita ile elle kontrol (kullanıcı):** a ve b'den sonra "bilgi yok" kalan satırlar kullanıcıya kontrol tablosunda verilir; kullanıcı kendi tarayıcısında harita/sokak görüntüsüne bakarak karar yazar. Ajan web sayfası kazımaz, ücretli API kullanmaz.
3. **Birleştirme kuralı (sabit):** karşı kanıt → "uygun değil"; kanıt → "uygun"; ikisi de varsa → "şüpheli"; bilgi yok → 1. aşama etiketi (kullanıcı c'de karar verdiyse kullanıcı kararı). Her satırda hangi kaynağın belirlediği yazılır.
4. **Kontrol kararları** raporda kimin önerisi olduğuyla yazılır ("Claude önerisiyle, kullanıcı onaylı" ya da "kullanıcı"); bağımsız insan doğrulaması diye sunulmaz.

## Karar kuralı
- Son etiketle **≥ 40/50 uygun** → kafe için yerleşim modeli görevi önerilir (5.4b ile aynı tasarım; eşikler, temel çizgiler ve ayar kuralları `tasks/faz5-esikler.md` ve `tasks/faz5-yerlesim.md` ile aynı). Kurulup kurulmayacağına kullanıcı karar verir.
- **< 40/50** → kafe "yalnızca endeks, yerleşim modeli yok" olarak kalır; Faz 5'te yeniden deneme yapılmaz. Sonuç ve şüphe nedenlerinin dağılımı raporlanır.
- 1. aşama (yalnızca kural) ve son etiket sayıları birlikte raporlanır; ikinci kaynağın sayıyı ne kadar değiştirdiği açıkça görünür.

## Çıktılar (o zaman)
- `reports/model-faz5-kafe-yeniden.md` (adsız, yalnızca sayılar ve satır numaraları), git dışı adlı örnek/etiket dosyaları ve kontrol tablosu (CLAUDE.md kural 14).

## Kısıtlar
- Ciro, kira, bütçe, siyasi veri yok; data/firma/ açılmaz; ajan commit yapmaz; ücretli kaynak yok.
