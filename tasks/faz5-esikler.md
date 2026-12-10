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
- **Yalnızca-nüfus temel çizgisi:** Hücrenin 10 dakikalık yürüme alanı nüfusu (Faz 5 endeksinde kullanılan nüfus bileşeni), tek başına skor olarak.
- **Yalnızca-merkezilik temel çizgisi (tanım önerisi; yönetici):** Hücrenin 10 dakikalık yürüme alanındaki toplam POI sayısı, tek başına skor olarak. Değerlendirilen iş türünün kendi pozitif kategorileri bu sayıdan çıkarılır (modeldeki sızıntı kuralının aynısı). Bu tanım "genel kentsel yoğunluk / merkezilik" eksenini temsil eder. Kullanıcı Adım 5.4 sonuç üretmeden önce değiştirebilir; sonuçlardan sonra değiştirilemez.
- **"Geçmek":** Modelin ilk %10 isabeti, temel çizginin aynı bölmeler ve aynı pozitif tanımıyla hesaplanan ilk %10 isabetinden kesin büyük olmalıdır.
- **Spearman (eşik 2):** Ölçümün birimi (istasyon), eşleme ve toplama yöntemi `tasks/faz5-geriye-test.md` içinde 5.6 başlamadan yazılır. Eşik değeri (0,4) bu dosyada sabittir. İstasyon sayısı ve güven aralığı da raporlanır.

## Raporlama
Her test raporu bu dosyanın commit kimliğini ve sonuç dosyalarının commit kimliklerini verir. Eşik commit'inin daha önce olduğu `git log` ile gösterilir. "Eşiği geçti" ifadesi başarı ya da kanıt değildir; vekil etiketli bir makullük testinin sonucudur (CLAUDE.md, model-ajani kuralları).
