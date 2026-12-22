# Faz 6.3b — Sakarya yaya sayımı: nokta seçme kuralı ve sayım protokolü

> **UYGULANMADI (kullanıcı kararı, 2026-12-22, karar 59):** Sakarya yaya sayımı yapılmayacak. Bu belge yalnızca kayıt için saklanır; değerlendirici denetimi karar verilmeden kapatıldı, içerik denetlenmemiştir. Araç gerçek veriyle hiç çalıştırılmadı.

Tarih: 2026-12-22. Sorumlu: veri-ajani. Denetim: degerlendirici. Dayanak: `tasks/faz6-gorevler.md` 6.3 ("Nokta seçme kuralı, endekse bakılmadan görev dosyasında yazılır") ve 6.4; `reports/rapor4.md` satır 338 (dosya ve sütunlar), satır 379 (risk); kullanıcının 2026-12-22 ilkeleri (aşağıda a-g); CLAUDE.md kural 13 (zaman sızıntısı).

## Sıra (önemli)
1. Bu görevde **kural, seçim aracı, testler ve form** yazılır. Gerçek Sakarya nokta listesi **üretilmez**.
2. Değerlendirici denetler, ardından yönetici kuralı ve aracı commit eder (ön kayıt). Bu adımda Sakarya endeksi yoktur; endeks dosyası ya da endeks değeri okunmaz, hesaplanmaz.
3. Commit'ten sonra araç bir kez, sabit tohumla çalıştırılır. Nokta listesi kullanıcının onayına gider. Kullanıcı noktaları değiştirebilir; değişiklikler ve gerekçeleri kayda geçer.
4. Sayım bittikten sonra 6.4'te endeks kurulur ve Spearman hesaplanır.

## Kullanıcının ilkeleri (2026-12-22, bağlayıcı)
a) Başlangıç önerisi 20 nokta, en çok 25-30. Her noktada sabah, öğle ve akşam 15'er dakika sayım yapılır. Toplam saha süresi yolculuk dahil tahmin edilip yazılır.
b) Noktalar kamusal, güvenli ve yayan ya da toplu taşımayla ulaşılabilir yerlerdedir. İlçelere ve yoğun/sakin yerlere dengeli dağılır.
c) Sayım yalnızca sayıdır: fotoğraf, video ve kişisel bilgi yoktur.
d) Saat dilimleri, hafta içi/sonu, hava notu ve sayım çizgisi/yönü sabit bir protokolle yazılır.
e) Basılı ya da telefonda doldurulacak sade bir sayım formu verilir. Sütunları `data/ham/yaya/sakarya_yaya_sayim.csv` ile uyumludur.
f) Nokta listesi kullanıcının onayına gelir; kullanıcı değiştirebilir.
g) 20-30 noktanın istatistiksel gücünün düşük olacağı ve sonucun geniş belirsizlikle çıkacağı kuralın **başında** yazılır.

## İstenenler
1. **Kural belgesi** `reports/sakarya-yaya-sayim-kurali.md`. Kullanıcıya dönük, sade Türkçe, yasak ifadeler (karar 52) yok. Sırası:
   - **Başta (g):** 20-30 noktayla sıra uyumu (Spearman) ölçümünün belirsizliği geniştir. Bunu bir örnekle göster: n = 20 ve n = 30 için, gerçek uyum örneğin 0,4 iken tahminin tipik yayılımı ya da yüzde 95 aralığının genişliği. Değer, `tools/` içinde testli bir fonksiyonla benzetim yapılarak hesaplanır; elle yazılmaz. Sonucun "geçti/geçmedi" diye değil aralığıyla okunacağı da yazılır. 0,4 eşiği İstanbul'dakiyle aynı kalır (karar 50; `tasks/faz5-esikler.md`).
   - **Nokta seçme kuralı (endekse bakmadan):**
     - Evren: `data/islenmis/h3_sakarya.parquet` içindeki nüfuslu res 9 hücreler (eşik araçta parametre; varsayılan, rapordaki "50 kişiden kalabalık hücre" tanımı).
     - Erişilebilirlik ve kamusallık için yalnızca veriyle sınanabilen ön koşul: hücrede ya da komşu halkasında (k=1) Overture'da toplu taşıma durağı kategorisinde en az bir kayıt bulunur. Kategori listesi kuralda açıkça yazılır ve kırpılmış Sakarya places dosyasındaki gerçek kategori adlarından seçilir. OSM kullanılmaz.
     - Katmanlama: ilçe ve yoğunluk. Yoğunluk tek bir değişkendir: hücre nüfusu, aday evren içinde üçte birlik dilimler (sakin, orta, yoğun). POI ya da endeks bileşenleri katman ölçütü olarak kullanılmaz; gerekçesi kuralda yazılır.
     - İlçe dağılımı: ilçelere dengeli bir paylaştırma kuralı yaz (ör. nüfusa orantılı, her ilçeye en az 0 ya da 1; kuralı sen öner ve gerekçesini yaz). 16 ilçenin hepsine nokta koymanın yolculuk süresine etkisini de göster: "tam dağılım" ve "merkez ilçeler ağırlıklı" olmak üzere iki seçenek ve her birinin yolculuk dahil süre tahmini. Varsayılan seçenek 20 noktadır.
     - Seçim: katman içinde sabit tohumla rastgele hücre. Tohum kuralda yazılır (ör. 20261223). Aynı hücre iki kez seçilmez. Seçilen noktalar arasında en az bir mesafe bulunur (değeri sen öner).
     - Nokta konumu: seçilen hücrenin içindeki toplu taşıma durağı kaydı (yoksa komşu halkadaki en yakın durak). Ekranda ve listede durağın **koordinatı** verilir. Liste işletme adı içerebileceği için git dışı tutulur (aşağıda).
     - Yedek noktalar: her katman için 1 yedek. Kullanıcı bir noktayı güvensiz ya da erişilemez bulursa önce yedek kullanılır. Değişiklik ve gerekçesi kayda geçer.
   - **Sayım protokolü (d):**
     - Saat dilimleri: sabah, öğle, akşam (pencereleri sen öner; Aralık-Ocak gün ışığını dikkate al).
     - Günler: yalnız hafta içi. Hangi günlerin uygun olduğunu, resmî tatil ve özel gün kuralını yaz. Hafta sonu sayımı ayrı işaretlenir ve ana analize girmez; bu kural önceden yazılır.
     - Aynı noktanın üç dilimi mümkünse aynı gün, değilse en çok 7 gün içinde yapılır.
     - Hava notu: kategoriler sabittir (ör. açık, bulutlu, yağmurlu, karlı/çok soğuk). Şiddetli yağışta sayım ertelenir.
     - Sayım çizgisi: kaldırımın bir noktasında, kaldırıma dik hayalî bir çizgi. Kaldırımın iki yönü sayılır; karşı kaldırım sayılır mı, kuralı sen yaz. Kimler sayılır (yayalar; bisiklet, scooter ve araçtakiler sayılmaz; bebek arabasındaki çocuk ayrıca sayılmaz gibi) açıkça yazılır.
     - Araç: el sayacı ya da telefon sayacı uygulaması (kişisel veri toplamayan); 15 dakika telefon saatiyle.
     - Gizlilik: fotoğraf, video ve kişisel bilgi yok. Formda sayan kişinin adı yok.
     - Güvenlik: karanlık, tenha ya da güvensiz hissedilen noktada sayım yapılmaz, yedeğe geçilir.
   - **Saha süresi tahmini (a):**
     - Sayım süresi: nokta × 3 × 15 dk.
     - Yolculuk: noktalar arası kuş uçuşu mesafeden, açıkça yazılmış bir varsayımla (ör. toplu taşıma ortalama hızı ve bekleme). Varsayım "tahmin" diye etiketlenir.
     - Gün planı: yakın noktaları aynı güne toplayan basit bir gruplama ve kaç saha günü gerektiği.
     - 20, 25 ve 30 nokta için ayrı tahmin.
   - **Analizde nasıl kullanılacağı** (6.4'e not; sonuçtan önce sabitlenir):
     - Nokta değeri, üç dilim sayısının toplamıdır (eksik dilim varsa kuralı yaz).
     - Endeks değeri, noktanın düştüğü hücrenin endeksidir.
     - Ölçü Spearman ve bootstrap aralığıdır; tohum yazılır.
     - Hafta sonu ve yedek kullanımı duyarlılık olarak ayrıca raporlanır.
2. **Seçim aracı** `tools/yaya_nokta_sec.py`:
   - Şehir parametresi alır (CLAUDE.md kural 12).
   - Girdiler `h3_sakarya` ve kırpılmış places dosyası (`tools/sehir.py` yollarıyla).
   - Hiçbir endeks dosyasını okumaz; testi bunu da sınar.
   - Çıktı (git dışı): `data/ham/yaya/sakarya_yaya_noktalar.csv` (nokta_id, ilçe, katman, enlem, boylam, yedek mi, durak kategorisi) ve, ad gerekiyorsa, git dışı `reports/sakarya-yaya-noktalar.md`.
   - Bu görevde gerçek veriyle **çalıştırılmaz**; yalnızca uydurma veriyle test edilir.
   - Aynı tohum aynı listeyi verir; bu testle sınanır.
3. **Testler:** `tests/test_yaya_nokta_sec.py`. Şunları sınar:
   - uydurma veriyle katmanlama, en az mesafe ve tohumla tekrar üretim;
   - endeks dosyası okunmaması;
   - benzetim fonksiyonunun bilinen bir durumu doğru üretmesi.
4. **Sayım formu (e):**
   - `reports/sakarya-yaya-sayim-formu.md`: basılabilir, tek sayfa; her nokta için 3 satır.
   - `config/sakarya_yaya_sayim_sablon.csv`: boş şablon, yalnızca başlık satırı.
   - Sütunlar: rapor4'teki çekirdek sütunlar aynı adla ve sırayla başta (`nokta_id,enlem,boylam,tarih,saat,sayi,hava`), ardından ek sütunlar (ör. `dilim,gun_turu,sure_dk,yedek_mi,not`).
   - `saat` sayımın başlangıç saatidir (SS:DD). Biçimler (tarih YYYY-AA-GG, ondalık ayraç) açıkça yazılır.
   - `not` alanına kişisel bilgi yazılmayacağı formda belirtilir.
   - `data/ham/yaya/` git dışıdır; şablon config/ altında depoya girer.
5. `.gitignore`: nokta listesi işletme adı içerebiliyorsa `reports/sakarya-yaya-noktalar.md` eklenir (data/ham zaten git dışı). Bu satırı ekle.

## Sınırlar
- Sakarya endeksi yok ve hesaplanmaz. Endeks, özellik ya da skor dosyası okunmaz.
- OSM yok; siyasi veri yok; `data/firma/` açılmaz.
- Yalnızca proje klasörünün içine yaz; geçici dosyalar `gecici/sakarya-yaya/` altına.
- `app/` ve `tasks/` dosyalarına dokunma. Commit yapma.
- Sayıları `tools/` fonksiyonlarıyla üret.
- `.venv/Scripts/python.exe -I -m pytest -q` ve `.venv/Scripts/python.exe -I tools/ad_taramasi.py` çalıştırılır.

## Başarı ölçütü
- Kural belgesi a-g maddelerinin hepsini karşılar ve belirsizlik notu başta yer alır.
- Araç ve testleri geçer; araç endeks okumaz.
- Form ve şablon çekirdek sütunlarla uyumludur.
- Süre tahmini varsayımlarıyla birlikte yazılır.
- Gerçek nokta listesi bu görevde üretilmez.
