Karar: KABUL

# Değerlendirme: faz2-harita, madde 1–3 (skor haritaları), Tur 2 (2/2)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-29.
Denetlenen: tasks/faz2-harita-duzeltme1.md; reports/harita_ilk20_<format>_paneller_istanbul_2025.png (3 adet); reports/veri-faz2-harita.md'nin "Düzeltme 1" bölümü.
Madde 4–5 (uzman paketi haritaları) kapsam dışı ve hâlâ bekliyor.
Geçici kod ve kopya PNG'ler (proje dışında): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\harita_skor_denetim\ (tur2.py, png\).

## Tur 2 özeti
Tur 1'deki okunabilirlik sorunu giderilmiş. Üç panel PNG'sinde 1–20 numaralarının hepsi okunuyor ve her panelin merkezi doğru sıradaki h3 hücresi. Rapordaki 20 satırlık tablolar skor dosyalarıyla birebir aynı. Mevcut 12 PNG değişmemiş. Düzeltme görevinin dört maddesi karşılanmış.

## T2-1. Panel PNG'leri
- **Görsel kontrol.** Üç PNG'ye Read ile baktım (2212×1679, 4×5 panel). Her panelin başlığı yalnızca sıra numarası (1–20). Turuncu merkez hücrenin içindeki etiket her panelde okunuyor; çakışma ya da birleşme yok. Tek bir ortak renk çubuğu var, etiketi "fırsat skoru". Başlıkta ya da panellerde ilçe/mahalle adı yok.
- **Yeniden üretim.** `cok_panel_yakin`'i aynı girdilerle scratchpad'de yeniden çalıştırdım: arka plan = 19.405 aday hücrenin skoru, vurgular = sıra 1–20, yaricap_m 1000, sutun 5, arka_etiket "fırsat skoru". Üç formatta da proje PNG'leriyle **farklı piksel 0**. Dönüş değeri `{'panel': 20}`.
- **Panel merkezleri.** Şekilden okudum. 20 panelin 20'sinde:
  - başlık = sıra numarası;
  - eksen merkezi = o sıradaki h3'ün merkezi (fark 0);
  - pencere 2.000 × 2.000 m (1 km yarıçap);
  - panelde tek metin var ve o da kendi sıra numarası.

  Hatalı panel 0. Koordinatla ayrıca karşılaştırdığım örnekler (1, 5, 10, 15 ve 20. paneller):
  - indirim 1: 891ec91114fffff, 41,038003 / 28,861028
  - supermarket 1: 891ec910c2fffff, 41,071336 / 28,978233
  - mahalle_market 1: 891ec9c5317ffff, 41,046735 / 28,637605
  - mahalle_market 20: 891ec9c53b3ffff, 41,052025 / 28,642651

  Hepsi panel merkezleriyle aynı.

## T2-2. 20 satırlık tablolar
Rapordaki üç tablonun her satırını parquet dosyalarıyla karşılaştırdım. Sütunlar: sira, h3, lat, lng (1e-6 hassasiyetle), sira_p5, sira_p95, ayirt_edilemez. Üç formatta da 20 satır var, **uyumsuz satır 0**. ayirt_edilemez sütunu tur 1'de doğruladığım listelerle aynı.

## T2-3. Okunamayan etiket listeleri ve "_paneller" notu
- Liste tur 1'deki bulgularımla tutarlı:
  - indirim tam harita: 1–10, 12 ve 19 okunmuyor (ben 1–12 demiştim; ajan 11'i kısmen örtülü sayıyor).
  - indirim yakın görünüm: "21", "209", "182" birleşmeleri.
  - supermarket yakın görünüm: "112".
  - mahalle_market yakın görünüm: 1. sıra "20"nin altında, görünmüyor.
- Ajan supermarket ve mahalle_market tam haritaları için de ayrıntılı liste vermiş. Gözle hazırlandığını açıkça yazıyor ve "kesinlik için _paneller PNG'si kullanılmalıdır" diyor. Bu makul: liste bir uyarı işlevi görüyor, kesin kaynak paneller ve tablo.
- "_paneller PNG'sine ve aşağıdaki tablolara bakın" notu rapordaki 14. satırda var. İlk-20 ve ilk-20 yakın PNG'lerinin hepsini kapsayacak şekilde, Düzeltme 1'in başında bir kez yazılmış.

## T2-4. Bilinmeyenler
Düzeltme 1'de şunlar var:
- "Şehir ölçeğindeki haritalar yalnızca genel konumu gösterir"
- belirsizlik renk ölçeğinin formatlar arasında farklı olduğu (maks 1.249 / 1.231 / 2.680)
- okunamayan etiket listesinin gözle hazırlandığı
- ayirt_edilemez hücrelerin haritada ayrı işaretlenmediği (sütun tablolarda var)
- madde 4–5'in beklediği

Görevin istediği notlar tam.

## T2-5. Mevcut 12 PNG değişmedi
Tur 1'de piksel piksel eşleştiğini gösterdiğim kopyalarla (scratchpad png\) yeniden karşılaştırdım: 12 PNG'nin 12'sinde farklı piksel 0. Dosyaların mtime'ı tur 1'deki gibi 14:32–14:33; yeni panel PNG'leri 14:37'de yazılmış.

## T2-6. Araç, tools/, yorum, skor dosyaları
- Çizim yalnızca tools/harita.py ile yapılmış: panel PNG'leri bu araçla piksel piksel yeniden üretiliyor.
- harita.py'nin md5'i d0165931… ve değişmemiş (faz2-harita-arac2 tur 2'de KABUL edilen sürüm).
- tools/ altında yeni dosya yok. Yalnızca model-ajani'nin uzman.py ve uzman_calistir.py dosyaları var; bunlar kapsam dışı, tur 1'de de vardı ve matplotlib kullanmıyorlar.
- Raporda yorum yok. grep ile ciro, satış, siyasi, başarılı, cazip, öneri ve ilçe adları arandı; sonuç yok.
- Skor dosyalarının md5'leri değişmemiş: indirim 10db2d8f…, supermarket 085b1afa…, mahalle_market 9c81560a….
- data/firma/ boş.
- `python -m pytest -q` → `98 passed`.

## Engelleyici olmayan notlar (Tur 2)
1. Panellerde komşu ilk-20 hücreleri (ör. 1. panelde 2. ve 4. sıra) gri kalıyor ve numaralanmıyor. Bu araç tasarımının sonucu. İlk-20 hücrelerinin birbirine bitişik olduğu panellerden anlaşılmıyor; bunu genel ve yakın haritalar gösteriyor.
2. İlk-20 hücrelerinin çevresindeki skorlar zaten yüksek. Ortak skala 0,1–0,9 olduğu için panellerin gri tonları birbirine çok yakın; panel içi kontrast düşük.
3. Taban harita (yol, kıyı) olmadığı için panellerde konumu tanımak zor. Konum için tablodaki lat/lng kullanılmalı.
4. Tur 1'deki öneriler hâlâ açık: fırsat skoru ve belirsizlik haritalarının renk çubuklarında etiket yok (araç geliştirmesi gerekir).

## Kullanıcıya bakılacaklar (Tur 2)
1. Her formatın ilk-20 konumlarını raporun 20 satırlık tablosundan (lat/lng) yerel bilgiyle karşılaştırın. Sıra numaralarının kesin kaynağı _paneller PNG'si ve bu tablodur; genel ve yakın haritalardaki birleşmiş etiketler ("21", "209", "112") yanıltıcıdır.
2. Mahalle market: batıdaki küme (1, 6, 20; 12 güneyde; lng ≈ 28,64–28,68) aralıkları çok geniş hücreler içeriyor (6: 2–64, 12: 2–93, 20: 3–101). Bu kümenin üst sıralarda olmasının yerel bilgiyle tutarlı olup olmadığına bakın.
3. Belirsizlik haritalarında renk ölçeği formatlar arasında farklı; formatları renge bakarak karşılaştırmayın.

---

# Tur 1 kaydı (değiştirilmedi; o turun kararı RED idi)


# Değerlendirme: faz2-harita, madde 1–3 (skor haritaları), tur 1/2

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-11-29.
Kapsam: tasks/faz2-harita.md madde 1–3 ve yöneticinin ek talimatı:
- ilk-20 haritasında arka plan etiketi "fırsat skoru" olacak
- ilk-20'yi kapsayan bir yakın görünüm PNG'si
- ayirt_edilemez hücreler ayrı işaretlenemiyorsa sıra numaraları raporda listelenecek

Madde 4–5 (uzman paketi haritaları) kapsam dışı.
Rapor: reports/veri-faz2-harita.md.
Geçici kod ve kopya PNG'ler (proje dışında): C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\harita_skor_denetim\ (kontrol.py, png\).

## Özet
Sayısal ve teknik tarafta sorun yok:
- 12 PNG'yi tools/harita.py ve raporda yazılı parametrelerle yeniden ürettim. 12'si de proje dosyalarıyla piksel piksel aynı (farklı piksel 0).
- Etiketler doğru hücrelerde.
- Belirsizlik istatistikleri ve ayirt_edilemez listeleri birebir tutuyor.

Ancak ilk-20 haritaları (özellikle yakın görünümler) okunabilir değil. Bitişik hücrelerin etiketleri üst üste biniyor. Bazı sıra numaraları hiç görünmüyor, yan yana duran etiketler de sahte sayılar gibi okunuyor:
- indirim yakın görünümünde "2" ile "1" bitişik ve "21" diye okunuyor. Haritada 21. sıra yok.
- "20" ile "19" üst üste binip "209" gibi görünüyor.
- mahalle market yakın görünümünde 1. sıranın etiketi görünmüyor.

Kullanıcı Kapı 2'de "ilk 20 hücrenin harita üzerindeki mantığı"na bu PNG'lere bakarak karar verecek. Rapor bu riski yalnızca indirim yakın görünümü için ve eksik yazıyor ("diğer yakın görünümler görsel olarak kontrol edilmedi"). Bu yüzden RED. Düzeltmeler küçük ve mevcut araçla yapılabilir.

## 1. 12 PNG var, boş ya da tek renk değil
Hepsi reports/ altında, 2026-11-29 14:32–14:33 tarihli. Benim ölçümüm raporun tablosuyla aynı:

| PNG | piksel | benzersiz renk |
|---|---|---|
| harita_firsat_skoru_indirim / supermarket / mahalle_market | 900×677 / 900×680 / 900×676 | 45.462 / 45.143 / 45.272 |
| harita_ilk20_indirim / supermarket / mahalle_market | 929×677 / 929×680 / 929×676 | 272 / 257 / 282 |
| harita_ilk20_*_yakin (indirim / supermarket / mahalle_market) | 929×677 / 929×790 / 929×676 | 888 / 1.135 / 641 |
| harita_siralama_belirsizligi_* | 919×689 (üçü de) | 33.809 / 38.940 / 31.488 |

İlk-20 haritalarındaki renk sayısının düşük olması beklenen bir durum: gri arka plan ve turuncu vurgulardan oluşuyorlar.

## 2. Görsel kontrol (12 PNG'nin 12'sine Read ile baktım) ve etiket konumları
- **Başlıklar.** "<format>: fırsat skoru (aday hücreler)", "<format>: ilk 20 hücre (sıra numarası)", "<format>: ilk 20 hücre, yakın görünüm", "<format>: sıra aralığı genişliği (sira_p95 - sira_p5)". Hepsi doğru değişkeni söylüyor.
- **Renk çubuğu.**
  - İlk-20 ve yakın görünüm haritalarında renk çubuğu etiketi "fırsat skoru". Gri arka planın değeri skor; yeniden üretimde de etiket "fırsat skoru" çıktı. Yönetici talimatı karşılanmış.
  - Fırsat skoru ve belirsizlik haritalarında renk çubuğu etiketsiz; ölçüt başlıkta yazıyor. Rapor bunu belirtmiş.
- **Etiket konumları.** Yeniden üretilen şekilden okudum. Üç formatta da 20 etiketin 20'si, skor dosyasındaki sira 1–20 h3 merkezlerinde (fark 0). Örnek olarak her formatta 1, 2, 5, 10 ve 20. sıraları dosyadaki lat/lng ile karşılaştırdım:
  - indirim 1. sıra: 891ec91114fffff, 41,03800 / 28,86103
  - supermarket 1. sıra: 891ec910c2fffff, 41,07134 / 28,97823
  - mahalle_market 1. sıra: 891ec9c5317ffff, 41,04673 / 28,63761

  Hepsi birebir aynı. Üç formatta da `disarida_kalan` listesi boş.
- **Yakın görünüm penceresi.** İlk-20 merkezlerinin sınırlayıcı kutusuna 0,02° pay eklenmiş. Kendi hesabımla raporla aynı:
  - indirim: 28,6585 / 40,97484 / 28,92553 / 41,07751
  - supermarket: 28,84592 / 40,98357 / 29,0033 / 41,09994
  - mahalle_market: 28,61761 / 40,9555 / 28,93761 / 41,07202

  20 vurgunun 20'si pencerenin içinde ve çizilmiş.
- **Okunabilirlik.** Birbirine 400 metreden yakın etiket çifti sayısı indirimde 20, süpermarkette 21, mahalle markette 17. Görselde:
  - indirim tam harita: 1–12. sıraların etiketleri sonraki etiketlerin altında kalmış, okunamıyor. Görünenler yalnızca 13–18 ve 20 civarı.
  - indirim yakın görünüm: "21" (2 ile 1), "209" (20 ile 19), "182" (18 ile 12), 7 ile 17 üst üste.
  - supermarket yakın görünüm: "112" (11 ile 2); 1, 3 ve 6 sıkışık.
  - mahalle_market yakın görünüm: 1. sıra 20 ve 6'nın altında kalmış, görünmüyor; 15 ve 18 çakışıyor; 8, 17'nin altında.
  - Rapordaki risk notu yalnızca indirim yakın görünümünü kapsıyor ve sahte sayı oluşmasından söz etmiyor.

## 3. Belirsizlik haritası = sira_p95 − sira_p5
Değeri kendim hesapladım (min / ortalama / maks):
- indirim: 0 / 274,4463 / 1.249,15
- supermarket: 0 / 321,0505 / 1.230,65
- mahalle_market: 0 / 544,5314 / 2.679,70

Ajanın sayılarıyla aynı. PNG'nin kendisi de bu değerle yeniden üretildiğinde piksel piksel aynı çıktı. Renk çubuğu üst sınırları da görselle tutarlı (≈1.250 / ≈1.230 / ≈2.680).

## 4. ayirt_edilemez listeleri (skor dosyalarından kendim ürettim)
- indirim: 11, 13–20
- supermarket: 13–20
- mahalle_market: 6, 8, 9, 10, 12–20

Raporla birebir aynı. Toplam ayirt_edilemez sayıları 19 / 18 / 32; faz2-skor denetimiyle aynı. İlk-20 dışında kalan ayirt_edilemez hücreler (sıra 21–32 civarı; mahalle markette 87'ye kadar) haritada yok. Görev yalnızca ilk-20'yi istiyor; bilgi için not edildi.

## 5. Çizimin yalnızca tools/harita.py ile yapıldığı
- 12 PNG, `hucre_haritasi` ve `vurgulu_harita` ile raporda yazılı parametreler kullanılarak yeniden üretildiğinde piksel piksel aynı çıkıyor. Başka çizim koduyla üretilmiş olsalardı bu beklenmezdi.
- tools/ altında yeni çizim dosyası yok. tools/uzman.py ve uzman_calistir.py model-ajani'ye ait ve kapsam dışı; uzman_calistir.py'de "harita" yalnızca metin olarak geçiyor, matplotlib kullanılmıyor.
- tools/harita.py'nin md5'i (d0165931…) faz2-harita-arac2 tur 2'de KABUL ettiğim sürümle aynı.

## 6. Yorum, skor dosyaları, data/firma
- Raporda yorum yok. ciro, satış, siyasi, başarılı, öneri, cazip gibi sözcükler geçmiyor.
- models/skor_*.parquet dosyalarının mtime'ı 14:10 (faz2-skor denetimindeki gibi); skor_mahalle_market md5'i 9c81560a… ile aynı.
- data/firma/ boş.
- `python -m pytest -q` → `98 passed`.

## Düzeltilecek maddeler
1. **İlk-20 etiketlerinin okunabilirliği.** Mevcut araçla (`vurgulu_harita(..., kapsam=...)` ya da `cok_panel_yakin`) ilk-20 hücrelerini kümelere ayıran ek yakın görünümler üretilmeli. Her sıra numarası okunur olmalı, iki etiket birleşip sahte bir sayı oluşturmamalı. Örnek: indirimde üç küme var: lng ≈ 28,68 (7, 17); lng ≈ 28,82–28,88 ve lat ≈ 41,01–41,06; lng ≈ 28,90 ve lat ≈ 41,00. Pencereler yalnızca koordinatla tanımlanmalı, ilçe ya da mahalle adı yazılmamalı. Yeni PNG'lerin adları ve pencereleri raporda listelenmeli. Araç bunu yapamıyorsa "araç eksik" yazılıp durulmalı.
2. **Görsel kontrol.** 12 PNG'nin (ve eklenecek yakın görünümlerin) tamamı görsel olarak kontrol edilmeli. Her ilk-20 PNG'si için hangi sıra numaralarının okunamadığı ya da başka bir etiketle birleştiği raporda listelenmeli; örneğin indirim yakın görünümde "21" = 2 + 1, "209" = 20 + 19.
3. **Konum tablosu.** Raporun "Bilinmeyenler ve riskler" bölümüne şu yazılmalı: şehir ölçeğindeki ilk-20 haritası yalnızca genel konumu gösterir, sıra numaraları orada okunamaz. Ayrıca kullanıcının her sıra numarasını bulabilmesi için format başına sira–h3–lat–lng tablosu eklenmeli (20 satır; skor dosyasından; yorumsuz).

## Engelleyici olmayan notlar
- Fırsat skoru ve belirsizlik haritalarındaki renk çubuklarına etiket eklenmesi önerilir ("fırsat skoru", "sıra aralığı genişliği (p95 − p5)"). `hucre_haritasi`'nda bu parametre yok; araç geliştirmesi gerektirir. Şimdilik başlıkta yazması yeterli.
- Belirsizlik haritasında renk ölçeği her formatta kendi min–maksına göre. Formatlar arası karşılaştırmada renkler aynı sayıyı göstermiyor (maks 1.249 / 1.231 / 2.680). Raporda bir satırla belirtilebilir.
- Bulgular (yorum değil, sayı): mahalle market belirsizliği en yüksek format (ortalama 544,5). İlk-20 hücreler birkaç kümede toplanıyor.

## Kullanıcıya bakılacaklar
1. Yakın görünümlerde etiketler birleşip sahte sayılar oluşturuyor (indirimde "21", "209", "182"; süpermarkette "112"; mahalle markette 1. sıra görünmüyor). Düzeltme gelene kadar ilk-20 konumlarını reports/model-skor.md'deki tablodan (h3, lat, lng) okuyun.
2. Mahalle market ilk-20'sinde batıdaki küme (1, 6, 20 ve güneyde 12; lng ≈ 28,64–28,68) ile doğudaki kümenin (28,81–28,92) ayrı ayrı yerel bilgiyle tutarlı olup olmadığına bakın. Batı kümesindeki 6, 12 ve 20. sıraların aralıkları çok geniş (2–64, 2–93, 3–101).
3. Belirsizlik haritalarında açık renkli (geniş aralıklı) alanların ilk-20 kümeleriyle çakışıp çakışmadığına göz atın. Renk ölçeği her formatta farklı.
