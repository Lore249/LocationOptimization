# Kapı kontrol listeleri

Kural: Her madde için kanıt yaz (komut çıktısı, dosya yolu, sayı). Kanıtı olmayan madde GEÇMEDİ sayılır. Kapıyı yalnızca kullanıcı geçirir; değerlendirici öneri verir.

## Kapı 1 — Veri (Faz 1)
- Her veri kaynağı data/KUNYE.md içinde var (kaynak, sürüm, çekim tarihi, lisans).
- data/islenmis/h3_istanbul.parquet var ve boş değil.
- Market POI'leri zincir ve format sütunlarıyla etiketli; "bilinmiyor" oranı raporlanmış.
- Boş hücre oranı raporlanmış.
- Toplam nüfus kaynakla aynı mertebede (en fazla %2 fark ya da fark açıklanmış).
- Gece ışığı kurulduysa: VIIRS PNG'leri boş veya siyah değil, değer aralığı makul. Kurulmadıysa "uygulanmadı" diye işaretli ve raporda belirtilmiş.
- Siyasi veri indirilmemiş.
- python -m pytest -q geçiyor.
- Kullanıcının gözle bakacakları: PNG haritalarının şehir yapısıyla uyumu; lisans notları ticari kullanıma uygun mu.

## Kapı 2 — Skorlama (Faz 2)
- python -m pytest -q geçiyor.
- Huff olasılıklarının satır toplamları 1.
- Ağırlıklar models/agirliklar.json içinde ve gerekçeli.
- Sıralama aralığı hesaplanmış; birbirinden ayırt edilemeyen mahalleler işaretli.
- Raporda "alfa kalibre edilmedi" uyarısı var.
- En az bir sayı bağımsız olarak yeniden hesaplanmış ve eşleşiyor.
- Uzman değerlendirme paketi puansız; anahtar ayrı dosyada.
- YZ uzman çıktıları kullanıldıysa "YZ uzman görüşü" etiketli, kör pakete dayalı ve raporda insan uzman doğrulaması olarak sunulmamış.
- Kullanıcının gözle bakacakları: uzman sıralamasıyla uyum; ilk 20 hücrenin harita üzerindeki mantığı; öneriler yerel bilgiyle çelişiyor mu.

## Kapı 3 — Vekil doğrulama (Faz 3)
- Mekânsal bloklu çapraz doğrulama kullanılmış (rastgele CV değil).
- Rakip ve market yoğunluğu özellikleri doğrulamadan çıkarılmış.
- Seed sabit; aynı komut aynı metrikleri veriyor.
- Rastgele ve yalnızca-nüfus temel çizgileriyle karşılaştırma var.
- Ablasyon tablosu var.
- models/dogrulama.json ile rapordaki sayılar eşleşiyor.
- Sınırlılıklar yazılı (döngüsellik; mevcut mağaza başarılı mağaza demek değildir).
- Kullanıcının gözle bakacakları: başarının işletme açısından anlamlı olup olmadığı; vekilin zayıf olduğu yerlerin raporda dürüstçe yazılıp yazılmadığı.

## Kapı 4 — Rapor (Faz 4)
- tools/rapor_sayi_kontrol.py eşleşmeyen sayı göstermiyor.
- Her sıralama iddiasında sıralama aralığı var.
- Ciro tahmini yok; siyasi veri yok.
- Sınırlılıklar bölümü var; kaynaklar ve veri künyesi ekte.
- Müşteri verisi (varsa) raporlara sızmıyor.
- Kullanıcının gözle bakacakları: dilin müşteri brifine uygunluğu; gerçek bir mağaza kararında işe yarayıp yaramayacağı.

## Kapı 5 — Model (Faz 5)
Kaynak: reports/rapor4.md Kapı 5 önerisi; tasks/kararlar-faz5.md karar 8 gereği kira maddesi çıkarıldı (kullanıcı onayı 2026-12-10).
- python -m pytest -q geçiyor.
- Dört iş türü için profil dosyası var; gerekçesiz ağırlıklar "varsayılan" işaretli.
- Mekânsal blok çapraz doğrulama kullanılmış; hücrenin kendi işletmesi özelliklerde yok (sızıntı kontrolü yazılı).
- Rastgele ve yalnızca-nüfus temel çizgisi ve ablasyon tablosu var.
- Zamansal test ya T0 tarihli özelliklerle yapılmış ve açılış tarihi vekilinin sınırlılığı yazılı, ya da T0 verisi olmadığı için "yapılamadı" diye gerekçelendirilmiş ve ileriye dönük kayıt başlamış.
- Eşikler (tasks/faz5-esikler.md) sonuçlardan önce yazılmış; eşik dosyasının git commit'i sonuç dosyalarından önce (git log ile gösterilir).
- Skor histogramı raporlanmış; skorlar dar bir aralıkta toplanmıyor.
- Kararlar tasks/kararlar-faz5.md içinde yazılı (OSM, ilçe sınırı, çözünürlük, ücretli kaynak, ağırlık onayı); mevcut 174 test geçmeye devam ediyor.
- Ciro tahmini yok; siyasi veri yok; data/firma kullanılmamış.
- Kullanıcının gözle bakacakları: her iş türünde ilk 10 hücrenin harita üzerinde mantığı; iki skorun ayrıştığı hücreler.
- **Durum: GEÇTİ, sınırlı kapsamla (kullanıcı, 2026-12-19; karar 52).** Endeks açıklanabilir ön eleme ve sıralama aracı olarak geçti; doğrulanmış tahmin ya da yaya akışı doğrulaması olarak değil. Yaya akışı uyumu dört iş türünde de 0,4'ün altında (Market 0,0797; Kafe-restoran 0,3926; Ticari ofis 0,3642; Yazılım ofisi 0,3524); endeks yalnızca toplam POI ve yalnızca merkezilik çizgilerinden ayrışmıyor, Market bu çizgilerin açıkça altında. Merkezilik çizgisinin 0,4 üstünde olması bir geçme sonucu değildir. Model "yalnızca endeks" etiketiyle kalır (karar 40, 48, 51 değişmez).

## Kapı 6 — Uygulama ve Sakarya (Faz 6)
**Durum: GEÇTİ (kullanıcı, 2026-12-26; karar 66).** Aşağıdaki "Kapı 6 geçilmedi" ifadeleri yazıldıkları güne aittir.
Kaynak: reports/rapor4.md Kapı 6 önerisi; karar 8 gereği bütçe maddeleri çıkarıldı, karar 43-45 maddeleri eklendi (2026-12-15), market maddesi karar 50 ile güncellendi (2026-12-16).
- python -m pytest -q geçiyor.
- streamlit run app/uygulama.py çalışıyor; üç örnek sorgu reports/uygulama-ornekleri.md içinde.
- Hatalı girdide (ör. seçili ilçede veri yok) açık mesaj var; hiç kapsanmayan ilçe seçilemiyor.
- Üç bilgi her sonuç ekranında görünüyor ve testi var: sıra aralığı, kapsam uyarısı (kısmi kapsamda), iş türü kalite etiketi (market tek sektör, karar 50).
- "Doğrulandı", "güven", "olasılık", "doğruluk yüzdesi" ve "model destekli" ifadeleri sonuç ekranında, dışa aktarımda ve Faz 6'da yeni yazılan kullanıcıya dönük belgelerde yok; testi var (karar 52; kapsam `tasks/faz6-gorevler.md` 6.2).
- Market kalite etiketi diğer iş türlerinden daha zayıf gösteriliyor ve sonuç dosyasından okunuyor (karar 52); testi var.
- Her sonuçta sade sınırlılık notu görünüyor. Karar 51'in tam metni, veri sürümü ve atıflar her sonuçta "Ayrıntılar" bölümünde bulunuyor; CSV ve KML'de tam metin var (karar 56). Ciro ve siyasi veri yok.
- Sade arayüz (karar 56): varsayılan ekranda teknik terim yok; üç madde düz dille görünüyor; testi var.
- Spor salonu: profil ağırlıkları kullanıcı onaylı; kalite kontrolü sonucu etikete yansımış. Yaş katmanı: ilçe içi ölçüm raporlanmış ve karar 45 uygulanmış.
- Sakarya: POI kapsam eksikliği raporlanmış; yaya akışı testi "yapılamadı" (saha sayımı yapılmadı, karar 59) diye raporlanmış ve yerine vekil ya da uydurma veri konmamış; Sakarya ekranında kalite etiketi "Henüz sınanmadı" (spor salonu Zayıf korunur) ve sınanmadı notu ekranda, CSV ve KML'de görünüyor; İstanbul sınama sonuçları Sakarya için geçerliymiş gibi gösterilmiyor; testi var. Şehirler arası aktarım sonucu ya da "yapılamadı" gerekçesi yazılı. (2026-12-22, karar 59 ile güncellendi; eski metin: "yaya sayımı Spearman'ı var".)
- data/firma uygulamaya girmiyor.
- Kullanıcının gözle bakacakları: her şehirde en az 5 bölgenin uydu görünümünde kontrolü; Sakarya'da yerel bilgiyle çelişen bölge var mı.
- Sakarya market ve Sakarya spor salonu (karar 64 ve 65 ile eklendi, 2026-12-26): sonuç, harita, indirme ve arama kaydı yok; yerine karar 64'ün (market) ve karar 65'in (spor salonu) metni aynen görünüyor; ilçe ve rakip seçimi bunu değiştirmiyor; kural ve sayılar dosyadan okunuyor; testi var.

Karar 64 ve 65'in yukarıdaki maddelere etkisi (2026-12-26; maddelerin metni değişmedi, Kapı 6 geçilmedi):
- "Üç örnek sorgu": Sakarya market ve spor salonu örnekleri artık eski ekranı gösterir; örnek dosyasına tarihli not ve yeni ekranlar eklendi. İstanbul örnekleri geçerlidir.
- "Üç bilgi her sonuç ekranında", "Her sonuçta sade sınırlılık notu" ve "Sade arayüz": Sakarya market ve spor salonunda sonuç ekranı olmadığı için bu bilgiler orada aranmaz; diğer sekiz seçimde aynen aranır.
- "Market kalite etiketi daha zayıf gösteriliyor": yalnızca İstanbul market ekranında görülür.
- "Spor salonu" maddesi: "Zayıf" etiketi yalnızca İstanbul spor salonu ekranında görülür.
- "Sakarya" maddesi: "Henüz sınanmadı" etiketi kafe/restoran, ofis ve yazılım ofisinde görünür. Sakarya market ve spor salonunda etiket, CSV ve KML yoktur.
- "Gözle bakılacaklar": `reports/kapi6-bolgeler.md` listesindeki Akyazı bölgesi yalnızca market sırasıyla seçilmişti ve artık görünmez. Kullanıcı onayıyla yerine Arifiye (spor salonu 2. sıra, aralık 1-2) kondu; Hendek spor salonu 1. sırasıyla (1-2) yazıldı. Kullanıcı 10 bölgeye 2026-12-26'da baktı (insan kontrolü): İstanbul'daki 5 bölgede sanayi görmedi; Sakarya'da sanayi gördüğü iki bölge spor salonu 1. (1-2) ve 2. (1-2) sırasıdır. Bu ikisi karar 65'ten sonra uygulamada görünmez; görülebilen 3 Sakarya bölgesi kalır. Kullanıcı, Sakarya'da yerel bilgisiyle çelişen bölge olmadığını yazdı (2026-12-26; listedeki 5 bölge için).
