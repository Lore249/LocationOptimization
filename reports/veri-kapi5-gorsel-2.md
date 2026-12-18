# Veri ajanı raporu: Kapı 5 görsel paketi, ikinci sürüm (İstanbul, karar 50)

## Durum
Üretildi; değerlendirici denetimi bekliyor. Yeni skor ya da model hesabı yok; yalnızca hazır dosyalar okundu. Yeni Market endeksinin yaya akışı sonucu bu pakette yoktur ("ayrı raporda"). Kapı 5'i kullanıcı geçirir.

## Girdi dosyaları
- features/endeks_market_tek_istanbul.parquet (yeni Market), features/endeks_istanbul_kafe_restoran.parquet, features/endeks_istanbul_ticari_ofis.parquet, features/endeks_istanbul_yazilim_ofisi.parquet
- features/market_tek_ozellik_istanbul.parquet (`rakip_10dk_market`), features/yerlesim_istanbul_market.parquet (`skor_ana`)
- features/endeks_istanbul_market_{indirim,supermarket,mahalle_market}.parquet (yalnızca eski üç biçimin ilk 10 ilçe dağılımı için okundu)
- data/islenmis/hucre_ilce_istanbul.parquet (varlık denetimi), data/islenmis/ilce_kapsam_istanbul.csv; ilçe adları sınır dosyasından (Türkçe yazım)
- data/firma/ ve Overture 2026-10-21 açılmadı; OSM verisi ya da karosu yok.

## Çıktı dosyaları
- tools/kapi5_gorsel_2.py (yeni giriş noktası; `tools/kapi5_gorsel.py` işlevlerini içe aktarır, onun `calistir`/`main` yolu çalıştırılmadı), tests/test_kapi5_gorsel_2.py (7 test)
- reports/kapi5-ilk10-istanbul-2.md, reports/kapi5-ilk10-istanbul-2.png, reports/kapi5-ayrisma-istanbul-2.png
- reports/kapi5-ilk10-istanbul.md: yalnızca başına `<!-- EK: karar 50 -->` ... `<!-- /EK -->` bloğu eklendi (market biçimi bölümleri yanıltıcı notu, yeni dosyaya bağlantı, karar 48 ek cümlesi). Alttaki metin bayt bayt aynı (bloğu çıkarınca yedekle birebir eşit).
- Bu rapor. data/KUNYE.md'ye satır eklenmedi (yeni veri kaynağı yok).

## Ne yapıldı
- Dört iş türü: Market (tek endeks), Kafe-restoran, Ticari ofis, Yazılım ofisi. İlk 10 seçimi, ayrışma seçimi, küme çerçevesi, yakın plan paneli ve etiket-hücre çakışma denetimi ilk sürümle aynı kod ve kurallardır. Ayrışma haritasında endeks tarafı yeni Market, model tarafı `skor_ana`.
- Rakip sayısı Market için `rakip_10dk_market` (features/market_tek_ozellik_istanbul.parquet) değerinden okunur; 0 ise "veri kaynağında kayıtlı rakip yok". Diğer üç türün endeksinde rakip bileşeni olmadığı için o sütunda "-" yazar (metinde belirtildi). Ayrışma başlığı ve metni koda gömülü eski ifadelerden ("mahalle market", "altı endeksin/altı liste") arındırıldı; yeni sürümde "Market endeksi (tek endeks)" ve "dört liste" yazar.
- Metinde: karar 48 sınırlılık notu ve karar 50 ek cümlesi ("Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir."), karar 50 rakip notu (İstanbul için 75 BİM kaydı, 3.593 zinciri bilinmeyen mağaza; başka şehirde sayılar yazılmaz, metin bunu belirtir), eski üç biçimin ilk 10 ilçe dağılımı ("tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)" notu ve reports/kapi5-ilk10-istanbul.md bağlantısıyla), dört iş türü için ortak hücreler tablosu.
- Her ilk 10 satırında: sıra, ilçe, hücre merkezi, sıra aralığı (p5-p95), en etkili üç bileşen, rakip sayısı, kısmi kapsam uyarısı, uydu bağlantısı, boş "Kullanıcı notu".
- Eski kapi5 dosyaları ve PNG'leri yazılmadı; araç mevcut -2 çıktıların üzerine yalnızca `--yeniden` ile yazar (ilk çalıştırmada var olan -2 çıktıda durur).

### İlk 10 ilçe dağılımı (ölçülen)
| İş türü | İlk 10'un ilçe dağılımı |
|---|---|
| Market (yeni, tek endeks) | Güngören 7, Bağcılar 1, Esenyurt 1, Zeytinburnu 1 |
| Kafe-restoran | Fatih 5, Şişli 3, Beyoğlu 2 |
| Ticari ofis | Beyoğlu 6, Şişli 4 |
| Yazılım ofisi | Şişli 6, Beyoğlu 4 |
| Eski: Market, indirim (tanım hatası nedeniyle yanıltıcı) | Bağcılar 4, Esenler 3, Zeytinburnu 2, Esenyurt 1 |
| Eski: Market, süpermarket (tanım hatası nedeniyle yanıltıcı) | Kağıthane 5, Esenler 4, Bahçelievler 1 |
| Eski: Market, mahalle market (tanım hatası nedeniyle yanıltıcı) | Güngören 6, Bağcılar 2, Bayrampaşa 1, Esenyurt 1 |

Kafe, ofis ve yazılım dağılımları ilk sürümdekilerle aynı. Ortak hücreler (dört liste): 40 giriş, 29 ayrı hücre; 1 iş türünde 21, 2 iş türünde 5, 3 iş türünde 3 hücre (üç iş türünde olanlar kafe, ofis, yazılım; yeni Market ilk 10'u diğer üç türün ilk 10'uyla ortak hücre içermiyor).

Yeni Market ilk 10 rakip sayıları (sıra 1-10): 0, 10, 9, 11, 7, 11, 11, 10, 13, 10 (sıra 1 hücresinde kayıtlı rakip yok; diğer dokuzunda 7-13). Ayrışma: aday 2.564 hücre, ikisinde de ilk %10'da 1.053. A grubunun 10 hücresinde de rakip sayısı 0 (Beylikdüzü 6, Arnavutköy 3, Maltepe 1; ilçe dağılımı tablodan). B grubu: Kadıköy 4, Bakırköy 4, Beşiktaş 2; rakip sayıları 21-51.

## Doğrulama
- PNG'ler Read ile açılıp gözle denetlendi: ilk 10 haritasında 40 hücrenin hepsi numarasıyla seçiliyor (Market genel görünümde 1 ve 5 tek, K1 sekiz hücre; kafe 3 küme, ofis ve yazılım 2'şer küme); ayrışma haritasında 20 hücre (A: K1 altı, K2 üç, A8 tek; B: K1 dört, K2 iki, K3 dört). Etiketlerin hiçbiri bir hedef hücreyi örtmüyor; kod da bunu yerleştirirken ve çizimden sonra denetliyor (çakışmada PNG yazılmaz, hata atılır). İstisna: A8 (Maltepe) genel görünümde küçük bir nokta olarak görünür; yeri çizgiyle ve tablodaki koordinatla belli.
- Dosya boyutları: kapi5-ilk10-istanbul-2.png 610.489 bayt, kapi5-ayrisma-istanbul-2.png 373.776 bayt (boş değil); PNG değer aralığı kontrolü gerekmez (harita). Endeks dosyalarının satır sayısı 18.071 ve h3 tekil (kod denetler).
- Eski `reports/kapi5-ilk10-istanbul.png` ve `kapi5-ayrisma-istanbul.png` SHA-256 değerleri çalıştırma öncesi ve sonrası aynı. `reports/kapi5-ilk10-istanbul.md`: EK bloğu çıkarıldığında önceki içerikle birebir eşit; blok bir kez var (`--yeniden` ile ikinci çalıştırmada yinelenmedi). Bu dosyayı koddan karşılaştıran bir test yok (tests/ içinde bu dosyaya atıf bulunmadı), bu yüzden test güncellenmedi; yeni testte blok çıkarma işlevi sınanıyor.
- tests/test_kapi5_gorsel_2.py: 7 test geçti (rakip metni, EK bloğu çıkarma/uygulama/yineleme, rakip notu şehir parametresi, karar 48-50 metin sabitleri, sentetik şehirle uçtan uca: dosya adları, 40+20 uydu bağlantısı, eski dosyaların yazılmaması, üzerine yazma engeli, `--yeniden`).
- Tam pytest: önce `tests/test_geriye_test_market_tek.py` koleksiyonda hata verdi (tools/geriye_test_market_tek.py o sırada yoktu, B bölümü başka bir ajanın işi); bu dosya hariç 802 test geçti. Dosya sonradan oluştuğu için tam pytest yeniden başlatıldı; sonucu aşağıdaki "Son kontroller" satırında.
- tools/ad_taramasi.py: TEMİZ (bulgu yok).
- tools/ileriye_kayit.py --sehir istanbul --dogrula: kontrol edilen dosya 14; DOĞRULAMA: TAMAM (UYARI satırı yok).
- tools/market_tek.py --sehir istanbul --dogrula: kontrol edilen dosya 3; DOĞRULAMA: TAMAM (UYARI satırı yok).

Son kontroller (tam pytest, yeniden): 816 test geçti (tam pytest, hiçbir dosya hariç tutulmadan).

## Bilinmeyenler ve riskler
- Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0 çevrede market olmadığı anlamına gelmez; çift kayıtlar ayıklanmadı (karar 50). A grubunun 10 hücresinde rakip 0 görünmesi bu sınırlılık altında okunmalıdır.
- Kafe, ofis ve yazılım türlerinde rakip sayısı sütunu "-"dır (endekslerinde rakip bileşeni yok); görev metni "rakip sayısı"nı her satır için istedi, bunu Market ile sınırlı yorumladım. Başka bir yorum gerekirse sütun eklenir.
- Karar 50 rakip notundaki sayılar (75, 3.593) İstanbul'a özgü; araç başka şehirde bu iki sayıyı yazmaz ve metinde yazılmadığını belirtir (Sakarya için sayılar ayrıca üretilmeli).
- Eski kapi5-ilk10-istanbul.md hâlâ "Bu dosya tools/kapi5_gorsel.py ile koddan üretilir" diyor; o aracı yeniden çalıştırmak EK bloğunu siler ve eski dosyaların üzerine yazar, bu yüzden çalıştırılmamalıdır.
- Zemin gri tonu, Market endeks dosyasındaki ham nüfus bileşenidir (tüm panellerde ortak; ilk sürümde mahalle market dosyasındaydı, değer aynı kaynaktan).
- Uydu bağlantıları Google Haritalar'a gider; hücrelerin gerçek kullanımı yalnızca kullanıcının gözle bakışıyla anlaşılır. Bu dosyalar yorum yapmaz.
- Çalışma ağacında başkalarının (yönetici, hesaplama-ajani) henüz commit edilmemiş değişiklikleri var (reports/endeks-ilk20-ilceler-istanbul.md, model-faz5-endeks.md, model-faz5-ileriye-kayit.md, tests/test_geriye_test_market_tek.py, tools/geriye_test_market_tek.py); bunlara dokunulmadı.
