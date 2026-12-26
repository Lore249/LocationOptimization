# Faz 6 — Sanayi alanı ölçütünün sınaması (karar 62, seçenek B'nin ilk adımı)

Tarih: 2026-12-25. Bu dosya, ölçüt ve gözle bakış sonuçlarına **bakılmadan** commit edilir; sonra 1-5. bölümler değiştirilmez (gerekirse sona tarihli not eklenir). Uygulamaya hiçbir şey eklenmez; sıralama, skor, ağırlık, eşik ve tanım değişmez. Kapı 6 geçmiş sayılmaz.

## 1. Bilinenler (dürüstlük kaydı)
- Ölçüt, `reports/model-faz6-sanayi-inceleme.md` bölüm 3'teki taslağın aynısıdır (commit 2c33c30). Sanayi kategorileri ve "en az 3 kayıt" sınırı Sakarya market 1. (Hendek) ve 2. (Akyazı) bölgeleri görülerek seçildi. Bu yüzden **bu iki bölge sayıma girmez**; ayrı satırda verilir.
- Bu dosya yazılırken bilinen başka gözlemler: `reports/kapi6-bolgeler.md` içindeki diğer 8 bölge yerleşim; Sakarya market 3. (Arifiye) ağırlıklı sanayi (Claude'un vekil kontrolü). Arifiye bilgisi taslaktan sonra geldi ve ölçütü değiştirmedi. Arifiye sayıma girer; sonuç Arifiye'siz de ayrıca yazılır.
- Hiçbir bölgenin (1. ve 2. dışında) sanayi kayıt sayısına ya da bayrağına bakılmadı.

## 2. Ölçüt (bayrak)
- Kayıtlar: şehrin kırpılmış Overture places dosyası (`data/islenmis/overture/places_<şehir>_2026-11-18.parquet`). Kayıt, noktası çözünürlük 8 H3 hücresine düşen bölgeye yazılır.
- Sanayi türü: `basic_category` şunlardan biri: manufacturer, industrial_facility_or_service, b2b_industrial_and_machine_service, supplier_or_distributor, wholesaler.
- Pay = sanayi türü kayıt / bölgedeki bütün kayıtlar.
- Şehir eşiği = o şehirde en az 5 kaydı olan **sıralanan** bölgelerin paylarının 90. yüzdeliği (`np.percentile`, doğrusal aradeğer).
- **Bayrak:** sanayi türü kayıt >= 3 **ve** pay >= şehir eşiği. Yuvarlama yok.

## 3. Sınama kümesi
İki şehir, beş iş türü; ilçe ve rakip süzgeci yok; bölge katmanlarında sıra 1-10. Tekrar eden bölge bir kez sayılır. 1. bölümdeki iki bölge çıkarılır.

## 4. Kör gözle bakış
- **Görüntü:** Copernicus Sentinel-2 L2A gerçek renk (10 m, açık ve ücretsiz; hesap gerekmez). 2026 Haziran-Eylül arasında, bölgede bulut olmayan en yeni çekim; yoksa 2025 yazı. Google ya da OSM kullanılmaz. Pencere: bölge merkezinden 2,4 km x 2,4 km, bölge altıgeni ince çizgiyle çizili.
- **Yeterlik denemesi:** 1. bölümdeki iki bölgenin görüntüsü kümeye karıştırılır. İki etiketleyici de ikisine birden "sanayi" ya da "karışık" demezse görüntü yetersiz sayılır, sayı üretilmez ve kullanıcıya dönülür.
- **Körlük:** görüntülere rastgele numara verilir (sabit seed); etiketleyici şehir, ilçe, koordinat, iş türü, sıra, skor ve bayrağı görmez, amaç dışındaki dosyaları açmaz. Etiketler, bayraklarla ancak iki etiket dosyası da bittikten sonra birleştirilir.
- **Soru:** altıgenin içi nedir?
  - `sanayi`: yapılı alanın yarıdan fazlası büyük çatılı fabrika, depo ya da sanayi sitesi.
  - `karisik`: sanayi/depo belirgin (yaklaşık dörtte bir ile yarı arası) ama çoğunluk değil.
  - `degil`: sanayi/depo yok ya da önemsiz.
  - `belirsiz`: görüntüden ayırt edilemiyor.
- İki bağımsız etiketleyici. Uyuşmazsa üçüncü kör bakış; çoğunluk geçerli, üçü de farklıysa `belirsiz`.
- Bakan yapay zekâdır: sonuç her yerde "Claude'un vekil kontrolü; insan kontrolü değil" diye yazılır.

## 5. Sayılar
- **Ana sayım:** sanayi = `sanayi`; sanayi değil = `karisik` ve `degil`. **İkinci sayım:** sanayi = `sanayi` ve `karisik`. `belirsiz` sayıma girmez, adedi yazılır.
- Yakalanan (bayraklı ve sanayi), kaçan (bayraksız ve sanayi), yanlış alarm (bayraklı ve sanayi değil), doğru boş. Toplam, İstanbul ve Sakarya ayrı; Arifiye'siz toplam ayrıca.
- Kaçanların kaçında hiç ya da 3'ten az kayıt olduğu; iş türüne göre ilk 10'daki sanayi bölgesi sayısı; iki etiketleyicinin uyuşma oranı; 1. bölümdeki 8 yerleşim gözlemiyle uyum.
- Başarı eşiği kullanıcı tarafından onaylanmadı: sonuç "geçti/kaldı" diye yazılmaz, yalnızca sayılar verilir.

## 6. İş bölümü ve çıktılar
- veri-ajani: küme, görüntüler, numara anahtarı → `gecici/sanayi-sinama/gorsel/` (yalnızca numaralı PNG) ve `gecici/sanayi-sinama/anahtar/`; künye satırı.
- model-ajani: bayraklar → `gecici/sanayi-sinama/bayrak/`.
- iki etiketleyici (birbirini, anahtarı ve bayrakları görmez) → `gecici/sanayi-sinama/etiket/`.
- model-ajani: birleştirme ve `reports/model-faz6-sanayi-sinama.md`. Denetim: degerlendirici.
- İşletme adı, ciro, siyasi veri yok. Bölge kimliği rapora yazılmaz; ilçe, iş türü ve sıra (aralığıyla) yazılır.

## Tarihli notlar (1-5. bölümler değişmedi)
- 2026-12-25, etiketler ve bayrak sonuçları görülmeden: bölüm 2'deki dosya yolu İstanbul için yoktur. İstanbul'da projenin kuralı (`tools/sehir.py`) gereği `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` kullanıldı; bu sürümün tek İstanbul places dosyasıdır. Ölçüt ve eşik kuralı aynıdır.
- 2026-12-25: `basic_category` alanı kayıtların yaklaşık %3'ünde boştur. "Bütün kayıtlar" kuralı gereği bunlar paydada sayılır, sanayi sayılmaz.
- 2026-12-25, etiketler görülmeden: "bulutsuz" tanımı görüntü hazırlanırken konuldu: pencerede Sentinel-2 SCL 3/8/9/10 payı en fazla %0,5 ve boş veri yok. 65 görüntü, 2026-09-05 ile 2026-09-25 arası; en yüksek pay %0,33.
- 2026-12-25, bayraklar görülmeden: iki etiketleyici 65 görüntünün 60'ında uyuştu. Üçüncü kör bakışa uyuşmayan 5 görüntü, hangisinin uyuşmadığı belli olmasın diye 5 başka görüntüyle birlikte verildi; bu 5 ek görüntünün üçüncü etiketi sayıma girmez.
