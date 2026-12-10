# Faz 5 — Test eşikleri (sonuçlardan önce sabitlenir)

Tarih: 2026-12-10. Karar veren: kullanıcı (2026-12-10). Yazan: yönetici.
Dayanak: `reports/rapor4.md` (Eşikler paragrafı ve Adım 5.6 istemi); `tasks/kapi-kontrol-listesi.md` Kapı 5 ("eşik dosyasının git commit'i sonuç dosyalarından önce").

**Kaynak notu:** Bu değerler literatürden alınmamıştır. Kullanıcı önerisidir (rapor 4'teki başlangıç önerilerinden). Kalibre edilmiş ya da yayımlanmış bir standart değildir.

**Değişmezlik:** Bu dosya Adım 5.4 (yerleşim modeli) ve 5.6 (testler) sonuçları üretilmeden önce git'e commit edilir. Sonuçlar görüldükten sonra eşikler değiştirilmez. Bir eşik sonradan sorunlu görülürse bu dosya değiştirilmez; yeni bir dosya ve gerekçe yazılır ve raporda hem bu dosyadaki eşikle hem yenisiyle sonuç birlikte gösterilir.

## Eşikler

1. **Mekânsal blok doğrulama (Adım 5.4):** Modelin ilk %10'unun pozitifleri yakalama oranı (ilk %10 isabeti), rastgele beklentinin **en az 2 katı** olmalıdır.
2. **Yaya akışı uyumu (Adım 5.6):** Spearman **en az 0,4** olmalıdır. İBB ray verisi (indirme ve istasyon eşlemesi; karar 18, 20, 25-27) doğrulanamazsa bu test "yapılamadı" olarak yazılır ve nedeni belirtilir. Yerine başka bir test konmaz.
3. **Temel çizgiler (Adım 5.4):** Modelin ilk %10 isabeti, **yalnızca-nüfus** ve **yalnızca-merkezilik** temel çizgilerinin ilk %10 isabetini geçmelidir. Geçemezse iş türüne özgü katkı **kanıtlanmamış** sayılır (karar 29 ile bağlantılı).

## Uygulama tanımları (sonuçlardan önce sabit)

- **Değerlendirme birimi:** Her iş türü (market, kafe-restoran, ticari ofis, yazılım ofisi) ve her şehir ayrı değerlendirilir. Sonuç iş türü başına "eşiği geçti / geçmedi / yapılamadı" olarak yazılır. Bir iş türünün sonucu diğerlerine aktarılmaz.
- **İlk %10 isabeti:** Mekânsal blok çapraz doğrulamanın bölme dışı (out-of-fold) tahminleri birleştirilir. Aday hücreler skora göre azalan sıralanır; ilk %10'daki etiketli pozitif hücrelerin, tüm etiketli pozitiflere oranı hesaplanır. Eşit skorlu hücreler sınırda bölünürse bu kesir olarak dağıtılır.
- **Rastgele beklenti:** İlk %10 için 0,10 (pozitiflerin %10'u). Eşik 1 bu nedenle "ilk %10 isabeti ≥ 0,20" demektir. Aynı ölçünün blok bootstrap aralığı da raporlanır. Karar nokta değerle verilir; aralık sınırlılık olarak yazılır.
- **Yürüme yarıçapı (iki temel çizgi için ortak):** `tools/izokron.py` içindeki `yurume_esigi_m(10)` = 10 dk × 80 m/dk / 1,3 = 615,4 m. Hücre merkezinden kuş uçuşu ölçülür. Hız ve dolaşım katsayısı kalibre edilmedi. Endeksteki 10 dakikalık bileşenlerin hepsi (`nufus_10dk`, `poi_10dk`, kategori sayımları) aynı eşiği kullanır (`reports/hesaplama-faz5-kategori-ozellik.md` "Eşik" satırı).
- **Yalnızca-nüfus temel çizgisi (kullanıcı onayı 2026-12-10):** Hücre merkezinden 615,4 m yarıçap içindeki WorldPop nüfus toplamı, tek başına skor olarak. Endeksin nüfus bileşeniyle (`nufus_10dk`) aynı sütundur: 100 m WorldPop pikselleri hücre merkezi yarıçapında toplanır (`tools/izokron_piksel_calistir.py`). Yarıçap farkı yoktur.
- **Yalnızca-merkezilik temel çizgisi (kullanıcı onayı 2026-12-10):** Hücre merkezinden 615,4 m yarıçap içindeki toplam Overture POI sayısı, tek başına skor olarak. Değerlendirilen iş türünün kendi pozitif kategorileri (5.4'te o iş türü için yazılan pozitif tanımı) bu sayıdan çıkarılır; bu, modeldeki sızıntı kuralının aynısıdır. Bu tanım "genel kentsel yoğunluk / merkezilik" eksenini temsil eder.
  - *Endeksle farkı:* Endekste "merkezilik" adlı bir bileşen yoktur. En yakın bileşen market ve ticari ofis profillerindeki `poi` bileşenidir (`poi_10dk`, aile "hareketlilik"). Yarıçap aynıdır (615,4 m). Tek fark, temel çizgide iş türünün kendi kategorisinin çıkarılmasıdır; endeksteki `poi_10dk` tüm POI'leri sayar. Kafe-restoran ve yazılım ofisi profillerinde `poi` bileşeni yoktur.
- **"Geçmek":** Modelin ilk %10 isabeti, temel çizginin aynı bölmeler ve aynı pozitif tanımıyla hesaplanan ilk %10 isabetinden kesin büyük olmalıdır.
- **Spearman (eşik 2):** Ölçümün birimi (istasyon), eşleme ve toplama yöntemi `tasks/faz5-geriye-test.md` içinde 5.6 başlamadan yazılır. Eşik değeri (0,4) bu dosyada sabittir. İstasyon sayısı ve güven aralığı da raporlanır.

## Raporlama
Her test raporu bu dosyanın commit kimliğini ve sonuç dosyalarının commit kimliklerini verir. Eşik commit'inin daha önce olduğu `git log` ile gösterilir. "Eşiği geçti" ifadesi başarı ya da kanıt değildir; vekil etiketli bir makullük testinin sonucudur (CLAUDE.md, model-ajani kuralları).
