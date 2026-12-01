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