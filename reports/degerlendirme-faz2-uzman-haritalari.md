Karar: KABUL

# Değerlendirme: faz2-harita madde 4–5 (uzman paketi haritaları), tur 1/2

**Kapsam:** tasks/faz2-harita.md madde 4–5 ve yönetici talimatı:
- arka plan: aday hücrelerin nufus_10dk değeri; renk çubuğu etiketi "nüfus (10 dk yürüme)"
- vurgulu_harita başlığı: "<Format> — konumlar"
- cok_panel_yakin: 25 panel, yaricap_m 2000, panel başlığı yalnızca harf

**Denetlenenler:**
- Rapor: reports/veri-uzman-haritalari.md
- 6 PNG: reports/uzman-paketi/<format>/uzman-haritasi.png ve uzman-yakin-gorunum.png (format: indirim, supermarket, mahalle_market)

Bu bir Kapı 2 denetimi değildir. Madde 1–3 (skor haritaları) ve zip bu denetimin kapsamı dışında.

**Denetim kodu:** C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\uzman_denetim\
- h1.py: araçla yeniden çizim ve piksel karşılaştırması
- h2.py: araçtan bağımsız piksel→h3 doğrulaması
- h3c.py, h3d.py: gri ton sızıntısı
- png/: yeniden çizilen görüntüler

## 1. Görsel kontrol (6 PNG Read ile açıldı)
**Metinler**
- Genel haritaların başlıkları: "İndirim — konumlar", "Süpermarket — konumlar", "Mahalle market — konumlar".
- Renk çubuğu: "nüfus (10 dk yürüme)" ve 10000–80000 arası sayısal değerler.
- Yakın görünümlerde genel başlık yok; panel başlıkları A…Y sırasıyla yalnızca harf.
- Hiçbir PNG'de skor, sıra, katman ya da yüksek/orta/düşük ifadesi yok.

**Okunabilirlik**
- Yakın görünümlerde 25 harfin hepsi okunuyor (3/3 format). Her harf hem panel başlığında hem de vurgulu hücrenin içinde var.
- Genel haritalarda 25 harfin hepsi görünüyor (her formatta saydım). Bazıları üst üste biniyor, örneğin indirimde Y/W, U/A, H/C; supermarket'te M/O/U ve H. Ajanın raporu bunu kendisi belirtiyor.

**Vurgu biçimi:** Tüm harflerde aynı. Kodda tek renk tanımlı (`VURGU_RENK = "#e8590c"`). Kenar ve etiket kutusu da aynı. Görsel olarak da 75 panelde fark görmedim.

## 2. Harf→konum doğruluğu
**(a) Araçla yeniden çizim (h1.py).** tools/harita.py `vurgulu_harita` ve `cok_panel_yakin` fonksiyonlarını aynı girdilerle scratchpad'de çalıştırdım. Girdiler:
- arka plan: features/h3_ozellikler.parquet içinde aday == True olan 19.405 hücre ve nufus_10dk
- vurgular: models/uzman-secim.json'daki A–Y sırası
- başlıklar ve parametreler talimattaki gibi

Sonuç: 6/6 PNG proje dosyalarıyla piksel piksel aynı (fark eden piksel 0; genel harita 649.636, yakın görünüm 4.642.274 piksel). `disarida_kalan` boş, `cizilen` 25, `panel` 25.

Karşılaştırmanın duyarlı olduğunu da sınadım: A–E harflerinin h3'lerini döndürünce yaklaşık 696.000–698.000 piksel farklı çıkıyor.

**(b) Araçtan bağımsız kontrol (h2.py).**
- Yöntem:
  - Panel çerçevelerini görüntüden tespit ettim.
  - Her panelde, merkez hücrenin 2. ve 3. halkasındaki komşu hücrelerin piksel rengini okudum.
  - Bu rengi, beklenen gri tonla (Greys 0,08–0,63; nufus_10dk min–maks) karşılaştırdım.
- Sonuç:
  - Kendi h3'üyle ortanca mutlak RGB hatası her panelde en fazla 0,32.
  - "25 h3'ten en iyi eşleşen hangisi" testinde her formatta 25/25 panel kendi harfinin h3'ünü seçiyor.

Yani tüm harflerde panel merkezi, uzman-secim.json'daki h3 ile eşleşiyor. Görevde istenen en az 5 harf yerine 25 harfin hepsi doğrulandı.

## 3. Görsel sızıntı
**Biçim:** Vurgu tüm harflerde aynı (madde 1). Panel sırası A–Y. Harf sırası ile sistem sırası arasındaki ilişki zaten küçük; Tur 2'de doğrulandı: ρ = −0,0808 / −0,0908 / −0,0685. Pencereye giren diğer seçilmiş konumlar gri kalıyor, vurgulanmıyor; bu yüzden ek bir yakınlık ipucu yok.

**Gri ton (nüfus) ile katman ayırma (h3c.py, h3d.py).** Ölçü: yüksek katman ile diğerleri arasında AUC* = |AUC − 0,5| + 0,5.

| format | merkez hücre nufus_10dk | 2 km pencere ortalaması | 2 km pencere std (bilgi) |
|---|---|---|---|
| indirim | 0,667 | 0,560 | 0,513 |
| supermarket | 0,713 | 0,553 | 0,820 |
| mahalle_market | 0,613 | 0,607 | 0,760 |

- **Merkez hücre:** AUC* değerleri, Tur 2'de doğrulanan nüfus AUC*'larıyla birebir aynı (0,667 / 0,713 / 0,613); tutarlı.
- **Pencere ortalaması:** Panelde görülen genel gri ton katmanı ayırmıyor (0,55–0,61).
- **Pencere std (bilgi):** supermarket ve mahalle_market'te yüksek katman panellerinin çevresi daha değişken. Ortanca std yüksek katmanda 13.922 / 11.952, diğerlerinde 9.798 / 7.633.
  - Bu, haritanın biçiminden gelen bir sızıntı değil; konumların kendi nüfus dokusu. Uzmanın meşru olarak göreceği bir bağlam bilgisi.
  - Yine de bir uzmanın bundan katman çıkarması zor ama mümkün. Kullanıcıya not edildi.

Genel harita ölçeğindeki mekânsal düzen, Tur 2'de ölçülen en yakın komşu AUC*'larıyla aynı (0,660 / 0,707 / 0,570). Haritalar bu değerlere yeni bir ipucu eklemiyor.

## 4. Araç
- Çizim yalnızca tools/harita.py ile yapılmış. 6/6 PNG bu araçla piksel düzeyinde yeniden üretiliyor.
- tools/harita.py'nin mtime'ı 14:27:33, PNG'lerden (14:57) önce. git'teki değişiklik faz2-harita-arac2 görevine ait; ayrı denetlendi.
- tools/ altında bu iş için yeni dosya yok. İzlenmeyen dosyalar yalnızca uzman*.py; bunlar faz2-uzman-secim'e ait.

## 5. Değişmemesi gerekenler
- **Paket .md/.csv (18 dosya):** md5'leri, faz2-uzman-secim Tur 2 denetiminde kaydettiğim değerlerle aynı. Örnek: indirim uzman-paketi.md d1247852…, supermarket 268f3a51…, mahalle_market 5ed54068…; formlar 36ca72ad… vb.
- **Anahtar ve seçim:** models/uzman-anahtar.json, models/uzman-secim.json ve reports/uzman-anahtar.md mtime'ı 14:53:26 (Tur 2'den beri aynı).
- **Skor ve features:** md5'ler skor denetimindeki kayıtlarla aynı: 10db2d8f, 085b1afa, 9c81560a, caf58c65, b68b50c3, c649f08e, a2a00e22.
- **Zip:** Projede .zip dosyası yok.
- **data/firma:** 0 dosya; dokunulmamış.
- **Yasaklar:** Ciro yok, siyasi veri yok.
- **Rapor:** reports/veri-uzman-haritalari.md'deki PNG boyutları (961 × 676 ve 2218 × 2093) ve metin tablosu, görsellerle ve yeniden çizimle tutarlı. Rapor yorum içermiyor.

## Engelleyici olmayan not
Genel haritalarda (uzman-haritasi.png) etiketler kısmen üst üste biniyor. Konumu kesin okumak için yakın görünüm ve Google Maps bağlantıları var. Araç etiket çakışmasını otomatik raporlamıyor; ajan bunu gözle listelemiş.

## Kullanıcıya bakılacaklar
1. Genel haritalarda kümelenen bölgelerdeki harfler kısmen üst üste biniyor. Uzmana gönderirken bunun kabul edilebilir olup olmadığına bakın. Yakın görünümde hepsi net.
2. Arka plan gri skalası 0–81.000 aralığında olduğu için şehir ölçeğindeki harita çok soluk. Nüfus bağlamı ancak yakın görünümde belirgin. Uzmanın işine yarayıp yaramadığına gözle bakın.
3. Bilgi: supermarket ve mahalle_market'te yüksek katman panellerinin çevresi daha değişken bir nüfus dokusu gösteriyor (pencere std AUC* 0,82 / 0,76). Bu konumların kendi özelliği, haritanın biçiminden gelmiyor. Uzman sonuçlarını yorumlarken akılda tutun.
