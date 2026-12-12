# Faz 5 — Kafe-restoran, ticari ofis ve yazılım ofisi: ikinci kaynakla yeniden değerlendirme protokolü

Durum: PLAN (kullanıcı kararı 2026-12-12, karar 37). **Şimdi uygulanmaz.** 5.4b sonuçlarından önce commit edilir; 5.4b bittikten sonra ayrı görev olarak, kullanıcı başlat dediğinde çalıştırılır.
Bu dosya `tasks/faz5-kafe-yeniden-degerlendirme.md` dosyasının yerini alır (kafe seed'leri aynen korunur).
Ajan: model-ajani. Denetim: degerlendirici.

## Neden
5.4a'da üç iş türü 40/50 kalite eşiğinin altında kaldı: kafe-restoran 36/50, ticari ofis (tanım 2) 12/50, yazılım ofisi (tanım 2) 19/50. Şüphelilerin çoğu, adın işletme türünü göstermediği satırlardı. Bu protokol, tanımları değiştirmeden, satırların ikinci bir kaynakla çözülüp çözülemeyeceğini sınar.

## Sabitler (çalıştırmadan önce değişmez)
| İş türü | Pozitif tanımı | Yeni 50 örnek seed'i | Kontrol tablosunda 10 uygun seed'i |
|---|---|---|---|
| Kafe-restoran | 5.4a kümesi (cafe, coffee_shop, restaurant, turkish_restaurant, fast_food_restaurant) | 20261214 | 20261215 |
| Ticari ofis | tanım 2: yalnızca `corporate_or_business_office` | 20261216 | 20261217 |
| Yazılım ofisi | tanım 2: yalnızca `software_development` | 20261218 | 20261219 |

- Örnekleme: `ornek_sec` (kimlikler sıralanıp tekilleştirilir, yerine koymasız), evren ve etiket kuralı 5.4a ile aynı. Önceki örnekler karar için kullanılmaz (aynı veriyle iki kez karar verilmez); örtüşen kayıt sayısı raporlanır.
- **Eşik:** en az 40/50 "uygun" (değişmez). Tanım değişikliği bu protokolün kapsamı dışındadır.
- Aynı kurallar üç iş türüne ve her iş türünde **50 satırın tamamına** uygulanır (yalnızca şüphelilere uygulanırsa sonuç yukarı yanlı olur; kaynak "uygun değil" gösterirse "uygun" satır da düşer).

## Adımlar
1. **1. aşama etiketi:** mevcut kural tablosu (`models/yerlesim_pozitif_kural_istanbul.json`) değiştirilmeden uygulanır ve raporlanır.
2. **İkinci kaynak A — Overture veri alanları (öncelikli; aynı Overture sürümü, ücretsiz, ek indirme yok):**
   - **Web sitesi** (`websites`): yalnızca adres metnine bakılır; ajan siteyi açmaz, sayfa kazımaz. Alan adı veya yol iş türü sözcüğü içeriyorsa (ör. kafe/restoran/yemek; ofis için tüzel/hizmet sözcükleri; yazılım için yazılım/BT sözcükleri — 5.4a kural tablosundaki sözcük listeleri) → **kanıt**; başka sektör sözcüğü içeriyorsa → **karşı kanıt**.
   - **Marka** (`brand`): marka iş türünün bilinen bir zinciriyse (yalnızca kodda yazılı listedeki markalar) → kanıt; başka sektör markasıysa → karşı kanıt.
   - **Alternatif kategoriler** (`categories.alternate`): iş türünün pozitif kümesinde ya da açıkça aynı türde bir kategori → kanıt; açıkça başka sektör kategorisi → karşı kanıt.
   - **Kaynaklar** (`sources`): yalnızca **varlık** kanıtıdır, tür kanıtı değildir. Kayıt birden fazla bağımsız veri setinde geçiyorsa raporda "varlık doğrulandı" diye işaretlenir; etiketi tek başına değiştirmez.
   - Alanlardan biri veride yoksa ya da boşsa "bilgi yok" sayılır; alan kapsamı (dolu oranı) iş türü başına raporlanır.
3. **İkinci kaynak B — OpenStreetMap (isteğe bağlı):** yalnızca kullanıcı ayrıca onaylarsa (ODbL lisansı, atıf ATTRIBUTION.md'ye işlenir, türetilmiş veri dağıtılmaz). Kural: 50 m içinde, normalize ad token örtüşmesi ≥ 0,5 olan nesne; `amenity`/`office`/`shop` etiketi türü gösteriyorsa kanıt, başka türü gösteriyorsa karşı kanıt.
4. **Elle kontrol (kullanıcı) — süre maliyeti önceden bildirilir:** A (ve onaylandıysa B) adımından sonra "bilgi yok" kalan satır sayısı iş türü başına raporlanır. Yönetici bu sayıyı ve tahmini süreyi (satır başına yaklaşık 1 dakika: haritada ad + sokak görüntüsü) kullanıcıya bildirir; **kullanıcı onaylamadan elle kontrol yapılmaz.** Kullanıcı kendi tarayıcısında bakar; ajan web kazıması yapmaz, ücretli API kullanmaz. Onay verilmezse bu satırlar 1. aşama etiketini korur.
5. **Birleştirme kuralı (sabit):** karşı kanıt → "uygun değil"; kanıt → "uygun"; ikisi birlikte → "şüpheli"; bilgi yok → 1. aşama etiketi (elle kontrol yapıldıysa kullanıcı kararı). Her satırda etiketi hangi kaynağın belirlediği yazılır.
6. Kontrol kararları kimin önerisi olduğuyla yazılır ("Claude önerisiyle, kullanıcı onaylı" ya da "kullanıcı"); bağımsız insan doğrulaması diye sunulmaz.

## Karar kuralı (iş türü başına)
- Son etiketle **≥ 40/50** → iş türü için 5.4b, aynı kodla (`--is-turu`) ve aynı sabitlerle (`tasks/faz5-esikler.md`, `tasks/faz5-yerlesim.md`, `tasks/faz5-yerlesim-b.md`) çalıştırılmak üzere önerilir; kurulup kurulmayacağına kullanıcı karar verir.
- **< 40/50** → iş türü "yalnızca endeks, yerleşim modeli yok" olarak kalır; Faz 5'te yeniden deneme yapılmaz.
- 1. aşama, A sonrası, (B sonrası) ve son etiket sayıları birlikte raporlanır; her kaynağın sayıyı ne kadar değiştirdiği görünür.

## Çıktılar (o zaman)
- `reports/model-faz5-yeniden-degerlendirme.md` (adsız; yalnızca sayılar ve satır numaraları). Adlı örnek, etiket ve kontrol tabloları git dışı (CLAUDE.md kural 14); web sitesi adresleri de işletme adı içerebileceği için yalnızca git dışı dosyalarda yer alır.

## Kısıtlar
- Ciro, kira, bütçe, siyasi veri yok; data/firma/ açılmaz; ajan commit yapmaz; ücretli kaynak yok; web kazıması yok.
