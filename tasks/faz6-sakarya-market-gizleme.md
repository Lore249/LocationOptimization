# Görev: Sakarya market sonucunu gizlemek, Sakarya spor salonuna ek cümle (karar 64)

Faz 6. Uygulayan: model-ajani. Denetleyen: degerlendirici. Tarih: 2026-12-25. Kapı 6 geçmiş sayılmaz.

## Amaç
Kullanıcı kararı (karar 64, `tasks/kararlar-faz5.md`): bölgelere uyarı işareti eklenmez. Sıralama, skor, ağırlık, eşik, tanım ve veri dosyaları değişmez. Yalnızca gösterim değişir.

## Girdiler
- `app/sorgu.py`, `app/uygulama.py`, `config/sehirler.json` (biçim örneği), `tests/`
- Sayıların kaynağı: `reports/model-faz6-sanayi-sinama.md`, "İlk 10'daki sanayi bölgesi sayısı" tablosu, "ana, tasarım dahil" sütunu: Sakarya market 9/10, Sakarya spor salonu 4/10.

## Yapılacaklar
1. **Kural dosyası:** `config/sonuc_gosterim.json` (yeni, git'e girer). Kayıt başına: şehir, iş türü, davranış (`gizle` ya da `ek_cumle`), sanayi görünen bölge sayısı, ilk n, metin şablonu (sayılar yer tutucu), sayıların kaynağı (dosya ve sütun), tarih, karar no, kontrolün türü (yapay zekâ kontrolü, insan kontrolü değil). Şehir adı, iş türü, sayı ve metin koda yazılmaz; ek (9'u, 4'ü) var olan `sayi_iyelik` ile üretilebilir.
2. **Sakarya + Market:** sonuç, harita, kartlar, indirme düğmeleri, kalite kutusu, "Ayrıntılar" ve "Teknik ayrıntılar" bölümleri gösterilmez; arama kaydı yazılmaz. İlçe ve rakip seçimi ne olursa olsun aynıdır. Yerine yalnızca şu metin (aynen):
   > Sakarya'da market için bölge sıralaması şu an gösterilmiyor. Uydu görüntüsüne bakıldığında ilk 10 bölgenin 9'u sanayi alanı gibi görünüyor (yapay zekâ kontrolü, insan kontrolü değil). Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.
   - Gizleme yalnızca ekranda değil, `sorgula()` içinde de uygulanır: gizli seçim için ekran verisi üretilmez (ayrı bir hata sınıfı). Böylece CSV ve KML de üretilemez. Üretim kodunda gizlemeyi atlatan parametre olmaz.
3. **Sakarya + Spor salonu:** var olan sanayi notunun yanında görünür ek cümle (aynen):
   > Sakarya'da spor salonu için ilk 10 bölgenin 4'ü sanayi alanı gibi görünüyor (yapay zekâ kontrolü).
   - Boş sonuçta gösterilmez. CSV, KML ve sade CSV değişmez.
4. **Güvenli taraf:** kural dosyası yoksa, bozuksa, alanı eksikse, tanınmayan davranış varsa ya da aynı seçim iki kez yazılmışsa sonuç gösterilmez; var olan sade dosya hatası görünür. Sessizce "kural yok" sayılmaz. Uydurma test köklerinde `config/sehirler.json` için var olan istisna aynı biçimde uygulanabilir; gerçek kökte dosyanın yokluğu hatadır.
5. **Testler (yeni dosya):** iki metin aynen; gizli seçimde harita, kart, indirme, kalite kutusu, genişletici ve kullanım kaydı yok; ilçe ve rakip seçimiyle de yok; `sorgula` reddediyor; başka iş türüne ya da İstanbul'a geçince sonuç geri geliyor; diğer 8 şehir-iş türü ekranında bu iki metin yok; 4. maddenin hata durumları; dosyadaki sayılar kaynak raporun tablosuyla aynı; sayı dosyada değişince ekran metni değişiyor; sayılar ve kural `app/*.py` içinde yazılı değil.
6. **Var olan testler:** Sakarya market'i `sorgula` ile okuyan testler (`tests/test_sakarya_uygulama.py` 180, 220, 237, 247 ve arayüz testleri) silinmez, atlanmaz, daraltılmaz; iddiaları aynı kalır. Kuralı test içinde devre dışı bırakarak (monkeypatch) alttaki metin ve sıra denetimlerini sürdür; arayüz testlerinde Sakarya market için beklenen artık gizleme metnidir. Değişen her testi raporda eski ve yeni hâliyle yaz.
7. **Örnekler:** `reports/uygulama-ornekleri.md` içindeki Örnek 5'e (Sakarya market) ve Örnek 6'ya (Sakarya spor salonu) tarihli not ekle; Sakarya marketin yeni ekranını örnek olarak yaz. Eski metni silme.
8. **Değişmezlik kanıtı:** değişiklikten önce ve sonra gizli olmayan 9 seçimde kartlar, sıra, aralık, skor, üç dışa aktarım ve `data/uygulama/`, `models/`, `features/` SHA-256 değerleri aynı. Tam test takımı geçer.

## Yapılmayacaklar
- `data/`, `models/`, `features/` ve ağırlıklar değişmez. `ATTRIBUTION.md`, `data/KUNYE.md`, `reports/sakarya-rapor.md`, `reports/kapi6-bolgeler.md`, `tasks/kapi-kontrol-listesi.md`, `tasks/kararlar-faz5.md` dosyalarını yönetici yazar; dokunma.
- Commit, push, dosya silme yok. `data/uygulama/kullanim/` boş kalır; denemelerde arama kaydı kapalı ya da geçici klasörde olur.
- Raporda ve testlerde işletme adı, "doğrulandı" gibi yasak ifadeler ve ciro yok. Her sıranın yanında aralığı yazılır.
- Var olan dosyaların satır sonları (çoğu CRLF) korunur.

## Çıktı ve başarı ölçütü
- Rapor: `reports/model-faz6-sakarya-market-gizleme.md` (değişen dosyalar, değişen testler, değişmezlik kanıtı, tam test sonucu, sınırlılıklar).
- Başarı: yukarıdaki 8 madde karşılandı, testlerin tümü geçti, atlanan yok, değerlendirici KABUL.

## Ek (karar 65, 2026-12-26): spor salonu da gizlenir
Bu bölüm yukarıdaki madde 3'ün ve ek cümleyle ilgili test ve örnek maddelerinin yerine geçer.
1. **Sakarya + Spor salonu**, market ile aynı biçimde gizlenir (madde 2'nin bütün kuralları). Metin, aynen:
   > Sakarya'da spor salonu için bölge sıralaması şu an gösterilmiyor. Listenin başındaki bölgeler uydu görüntüsünde sanayi alanı gibi görünüyor. Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.
2. Market metni değişmez.
3. `ek_cumle` davranışı ve `sanayi_ek_cumle` alanı üretim kodundan, kural dosyasından ve testlerden çıkarılır (hiç commit edilmedi, kullanılmıyor). Tek geçerli davranış `gizle`dir.
4. Spor salonu metninde sayı yoktur: sayı alanları yalnızca metinde yer tutucu varsa zorunludur; yer tutucu varken sayı eksikse ya da sayı varken yer tutucu yoksa hata verilir. Kaynak alanı spor salonunda kullanıcının gözle kontrolünü gösterir (`reports/kapi6-bolgeler.md`; insan kontrolü, 2026-12-26; karar no 65).
5. `kurallar` listesi boşsa hata verilir (güvenli taraf). Gerçek kural dosyasında tam olarak bu iki seçimin bulunduğunu sınayan test vardır.
6. Var olan Sakarya spor salonu testleri market testleri gibi ele alınır: iddialar korunur, `gizlemeyi_kapat` yalnızca testte kullanılır.
7. `reports/uygulama-ornekleri.md`: Örnek 6'nın notu ve yeni ekranı buna göre düzeltilir; eski ekran metni silinmez.
8. Değişmezlik gizli olmayan 8 seçimde gösterilir; en az üç ilçe süzgeçli seçim de karşılaştırılır. Tam test takımı baştan çalışır.

## Düzeltme 1 (2026-12-26; dayanak: `reports/degerlendirme-faz6-sakarya-market-gizleme.md`, RED tur 1)
1. `app/sorgu.py`: iş türü kodu farklı yazılınca (ör. "Market", "MARKET", "Spor_salonu") gizleme atlanıyor, çünkü Mac ve Windows dosya sistemi harf ayırmaz. `sorgula` ve `ekran_olustur`, biçimi geçersiz iş türü kodunu veri okumadan reddeder: yalnızca küçük harf ASCII, rakam ve `_` (şehir kodundaki gibi). Yeni bir katmanın kod değişmeden listeye girmesi korunur.
2. Üç yazım ve baştaki/sondaki boşluk, yol ayırıcı gibi benzer yazımlar için test eklenir; şehir kodu için de aynı denetim sınanır.
3. Uygulayıcı raporundaki "sınanmadı" cümlesi güncellenir. Tam test takımı baştan çalışır, değişmezlik yinelenir.
