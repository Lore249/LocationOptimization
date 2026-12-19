Karar: RED

# Değerlendirme: Kapı 5 kararının kayda geçirilmesi ve Faz 6 görev listesi (2026-12-19)

Denetlenen (commit edilmemiş, `git diff`): `tasks/kararlar-faz5.md` (karar 52), `tasks/kapi-kontrol-listesi.md` (Kapı 5 durum satırı, Kapı 6'ya iki madde), `tasks/faz6-gorevler.md`. Denetlenen dosyalar değiştirilmedi; geçici dosya yazılmadı (`gecici/degerlendirme-kapi5/` gerekmedi).

## Kod kontrolü
- `python -m pytest -q`: **850 passed** (226 s).
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py`: **AD TARAMASI: TEMİZ (bulgu yok)**; 424 tekil ad tarandı.
- Bağımsız yeniden hesap: `models/geriye_test_birimler_istanbul.csv` (çıkarma nedeni boş 244 birim, `gunluk_ortalama`) ile endeks parquet dosyaları `hucre`–`h3` üzerinden birleştirilip Spearman hesaplandı: Market 0,079667; Kafe-restoran 0,392606; Ticari ofis 0,364167; Yazılım ofisi 0,352402. Dördü de JSON ile ve karar 52'deki 0,0797 / 0,3926 / 0,3642 / 0,3524 ile aynı.

## Bulgular
**1. Karar 52 ve kapı listesi, (a)-(d):**
- Karar 52 dört maddeyi de içeriyor; kapsam cümlesi, "Merkezilik çizgisinin 0,4'ün üstünde olması bir geçme sonucu değildir" ve "karar 40, 48, 51 değişmez" ifadeleri var. Sayılar JSON ile aynı. Merkezilik çizgisi 0,4065-0,4102; Market farkının aralığı üç çizgide de 0'ın altında ("temel çizgiden düşük"), diğer üç iş türünde POI ve merkezilik farkları "ayırt edilemiyor". Bu, "ayrışmıyor; Market açıkça altında" ifadesiyle tutarlı.
- Karar 52'deki "sonradan eklenen bilgi amaçlı karşılaştırma" ibaresi `meta.bilgi_amacli` alanıyla tutarlı.
- Kapı 5 durum satırında (a) ve (b) var. Kullanıcının (b) maddesindeki "Merkezilik çizgisinin 0,4 üstünde olması bir geçme sonucu değildir" cümlesi **yok**. (c) ve (d) Kapı 6'ya eklenmiş.

**2. Kalite etiketinin koddan çıkarılması:**
- Alanlar var: `yaya_akisi.endeks.<anahtar>.temel_cizgi.<çizgi>.fark_yorumu`. Kurala göre bir betik yazıp çalıştırdım. Sonuç Market (`market_tek`) = Zayıf (5/5 "temel çizgiden düşük"); kafe-restoran, ticari ofis ve yazılım ofisi = Sınırlı (5/5 "ayırt edilemiyor"). Bugünkü sonuç listeyle aynı.
- Kural eksik: `fark_yorumu` alanı üçüncü bir değer de alabilir, "temel çizgiden yüksek" (`tools/geriye_test.py` 599-607; `tests/test_merkezilik_temel_cizgi.py` 113). Bu değer gelirse ve hiç "düşük" yoksa düzey tanımsız kalıyor. Görev, testin sonuç dosyasını değiştirerek sınanmasını istiyor; bu yüzden kuralın her durumu kapsaması gerekir.
- Anahtar eşlemesi yazılmamış. Geriye test JSON'unda `is_turu` alanı yok. Aynı dosyada eski üç biçimin anahtarları da duruyor (`market_indirim`, `market_supermarket`, `market_mahalle_market`); `market_indirim` karışık etiketli. Kod bütün anahtarları dolaşırsa eski biçimler ekrana girebilir (karar 50).
- Merkezilik JSON'u kendini "yeni eşik ya da karar kuralı yoktur" diye tanımlıyor. Liste ise onun fark etiketlerini düzey kuralına bağlıyor. Bugün düzeyleri değiştirmiyor, çünkü nüfus ve POI çizgileri aynı sonucu veriyor. Yine de bilgi amaçlı bir çizginin etikete karar girdisi olup olmadığı yazılmalı.
- "Market kartında ek satır, aynı dosyadan: 'Yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi.'" cümlesindeki kaynak yanlış. Bu bilgi iki JSON'un hiçbirinde yok; geriye test dosyasında yalnızca SHA kaydı var. Bilgi `models/yerlesim_istanbul_market.json` içinde, `bootstrap.fark.ana_eksi_nufus` alanında (p2,5 −0,0062; p97,5 0,0164). Bu hâliyle "elle yazılmaz" kuralı karşılanamıyor.
- Zayıf metni "(yalnızca nüfus, yalnızca toplam POI)" sabit yazılmış. Sonuç dosyası değişirse metin yanlış kalır; hangi çizgilerin "düşük" çıktığı dosyadan üretilmeli.

**3. Yedi öğe, yasak ifadeler, karar 49:**
- Yedi öğenin hepsi var: kart metni (satır 44-45), kapsam uyarısı (satır 4 ve 49), kalite etiketi (satır 50-55), yasak ifadeler (satır 48), her ekranda üç madde (satır 60 ve Kapı 6), Sakarya kırpma 6.3 (satır 83), 3D en sonda ve isteğe bağlı (tablo satır 8 ve 6.5).
- Sakarya kontrol değerleri (29.078 / 931) `reports/degerlendirme-faz5-sakarya-poi.md` satır 32-33 ile aynı.
- Beş ifadeli liste karar 52, faz6 satır 48 ve Kapı 6'da tutarlı. Dört ifadeli eski liste yalnızca karar 44 metninde, tarihsel kayıt olarak kalmış.
- Karar 49 ile çelişki yok; karar 52 koşulun kalktığını açıkça yazıyor.
- **Kapsam çelişkisi:** karar 52 ve faz6 satır 48 yasağı "raporlar"a da uyguluyor; Kapı 6 maddesi yalnızca "sonuç ekranında ve dışa aktarımda" diyor. Kullanıcının (d) maddesinde kapsam belirtilmemiş, "raporlar" eklemesi yöneticiye ait. Bugün `reports/` altında "doğrulandı" geçen 44, "güven" geçen 22, "olasılık" geçen 21 dosya var. Kural geriye dönük mü yoksa yalnızca kullanıcıya dönük yeni raporlar için mi, belirsiz.
- **Test belirsizliği:** "Türkçe ekler dahil" araması nasıl yapılacak, yazılmamış. Karar 51'in zorunlu notunda "doğrulanmamış", karar 52'nin kapsam cümlesinde "doğrulanmış tahmin … değildir" geçiyor. Kök araması yapılırsa zorunlu notun kendisi testi bozar; tam sözcük araması yapılırsa olumlu "doğrulanmış" kaçar.
- Biçim: 6.0'daki numaralar 1, 2, 3, 4, 6, 7, 5 sırasında.

**4. Yeni metinlerin içeriği:** Yasak ifadeler yalnızca olumsuz kullanılmış ("doğrulanmış tahmin … değildir / olarak geçmedi"). Ciro tahmini, siyasi veri ve işletme adı yok; BİM, tools/poi_cek.py'deki zincir listesinde olduğu için serbest. Sıralama iddiası yok.

**5. Ad taraması:** TEMİZ (yukarıda).

## Düzeltilecek maddeler
1. `faz6-gorevler.md` satır 54: "aynı dosyadan" ibaresi kaldırılsın. Market ek satırının kaynağı `models/yerlesim_istanbul_market.json` → `bootstrap.fark.ana_eksi_nufus` olarak yazılsın.
2. Satır 51-53: düzey kuralı her durumu kapsasın. "Temel çizgiden yüksek" değeri ve tanınmayan bir değer gelirse ne olacağı yazılsın; öneri: hiç "düşük" yoksa Sınırlı, tanınmayan değerde ekran hata verir. Zayıf metnindeki çizgi adları da sonuç dosyasından üretilsin.
3. Anahtar eşlemesi yazılsın: Market = `market_tek` (merkezilik JSON'unda `is_turu`); eski üç biçim anahtarı okunmaz (karar 50). Merkezilik çizgisinin düzeyi belirleyip belirlemediği de yazılsın; öneri: düzeyi önceden kayıtlı çizgiler (nüfus, POI) belirler, merkezilik yalnızca bilgi olarak gösterilir. Bu, merkezilik dosyasının "yeni karar kuralı yoktur" tanımıyla tutarlı olur.
4. Yasak ifade kapsamı karar 52, faz6 satır 48 ve Kapı 6'da aynı olsun. "Raporlar" kalacaksa "bundan sonraki, kullanıcıya dönük raporlar" diye sınırlansın ve kullanıcıya gösterilsin; kullanıcının metninde kapsam yoktu. Test kuralı da yazılsın: hangi biçimler yakalanır ("doğrulandı", "doğrulanmış" ve ekli biçimleri), hangi olumsuz biçimlere izin verilir (karar 51'deki "doğrulanmamış").
5. Kapı 5 durum satırına kullanıcının cümlesi eklensin: "Merkezilik çizgisinin 0,4 üstünde olması bir geçme sonucu değildir."
6. Faz6 6.0'daki numaralar sıraya konsun (1-7).

## Kullanıcıya bakılacaklar
1. Yasak ifadelerin "raporlar"a da uygulanması sizin isteğiniz mi? Bugün 44 raporda "doğrulandı" geçiyor; uygulanacaksa yalnızca yeni raporlara mı?
2. Market etiketindeki "Zayıf" ve diğerlerindeki "Sınırlı" sözcükleri ile metinleri, istediğiniz "daha zayıf gösterim"e uyuyor mu?
3. Merkezilik çizgisi (sonradan eklenen bilgi amaçlı karşılaştırma) uygulamadaki etiket düzeyini etkilesin mi, yoksa yalnızca bilgi olarak mı gösterilsin?

---

## Tur 2 (2026-12-19)

Karar (Tur 2): KABUL

Denetlenen: aynı üç dosya (commit edilmemiş, `git diff`). pytest yeniden çalıştırılmadı; değişiklik yalnızca `tasks/` altındaki md dosyalarında, Tur 1'de 850 test geçmişti. Ad taraması: **AD TARAMASI: TEMİZ (bulgu yok)**, 424 ad tarandı.

| Tur 1 maddesi | Durum | Kanıt |
|---|---|---|
| 1. Yerleşim satırının kaynağı | Giderildi | faz6 6.2: `models/yerlesim_istanbul_market.json` → `bootstrap.fark.ana_eksi_nufus`. Alan var: p2,5 −0,0062, p97,5 0,0164; aralık 0'ı içerdiği için "ayırt edilemedi" metni bugünkü dosyayla tutarlı. |
| 2. Düzey kuralının bütünlüğü | Giderildi | Kural sırasıyla şöyle: "düşük" varsa Zayıf; yoksa ve "ayırt edilemiyor" varsa Sınırlı; hepsi "yüksek" ise Orta (0,4 altındaysa "eşiği geçmedi" eki); anahtar yoksa Henüz sınanmadı; tanınmayan değerde açık hata. `fark_yorumu` alanının alabileceği üç değerin (`tools/geriye_test.py` 599-607) her birleşimi bir düzeye düşüyor. Çizgi adları dosyadan üretiliyor. |
| 3. Anahtar eşlemesi ve merkezilik | Giderildi | Yol `yaya_akisi.endeks.<anahtar>.temel_cizgi.{nufus_10dk,poi_10dk}.fark_yorumu`; Market = `market_tek`; eski üç biçim okunmuyor; merkezilik yalnızca bilgi. Kuralı yalnızca bu iki çizgiyle yeniden uyguladım: market_tek = Zayıf (2/2 "düşük"), kafe_restoran, ticari_ofis, yazilim_ofisi = Sınırlı (2/2 "ayırt edilemiyor"). |
| 4. Yasak ifade kapsamı ve testi | Giderildi | Karar 52, faz6 6.2 (satır 48) ve Kapı 6 aynı kapsamı yazıyor: ekran, dışa aktarım ve Faz 6'da yeni yazılan kullanıcıya dönük belgeler; eski raporlar tarihsel kayıt. Test kökleri: `doğrulandı`, `güven`, `olasılı`, `doğruluk yüzdesi`, `model destekli`. Bu kökleri denedim: "doğrulanmamış", "doğrulanmış tahmin" ve "yaya akışı doğrulaması" hiçbir kökle eşleşmiyor. Karar 51'in zorunlu notu ve karar 52'nin kapsam cümlesi bu yüzden testi bozmuyor. |
| 5. Kapı 5 durum satırı | Giderildi | `tasks/kapi-kontrol-listesi.md` satır 57'de "Merkezilik çizgisinin 0,4 üstünde olması bir geçme sonucu değildir." var. |
| 6. 6.0 numaraları | Giderildi | 1-7 sıralı. |

Ek kontrol: yeni metinlerde yasak köklerin olumlu kullanımı, ciro, siyasi veri ya da işletme adı yok. Sayılar (0,0797 / 0,3926 / 0,3642 / 0,3524) değişmemiş. Karar 49 ile çelişki yok.

Kalan küçük not (engel değil): test kökleri olumlu "doğrulanmış" biçimini yakalamıyor. Kök "doğrulanmış" olarak eklenirse kapsam uyarısındaki "doğrulanmış tahmin … değildir" cümlesi de yakalanır. Kullanıcının listesi yalnızca "doğrulandı" dediği için bu seçim savunulabilir.

### Kullanıcıya bakılacaklar (Tur 2)
1. Yasak ifade kapsamı (yalnızca ekran, dışa aktarım ve Faz 6'da yeni yazılan kullanıcıya dönük belgeler; eski raporlar tarihsel kayıt) sizin niyetinize uyuyor mu?
2. Yönetici tarafından eklenen ve bugün hiçbir iş türünde çıkmayan "Orta" düzeyinin adı ve metni uygun mu?
3. Olumlu "doğrulanmış" biçimi de yasak listesine girsin mi?
