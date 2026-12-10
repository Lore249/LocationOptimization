Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.3d düzeltme 2 ("Fark ilk 20 ilçe özeti" sütununun kaldırılması, İstanbul), tur 1

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme2.md`. Ajan raporu: `reports/model-faz5-endeks-ozgu-fark-duzeltme2.md`. Tarih: 2026-12-10. HEAD = 8cd4ed2 (düzeltme 1, KABUL); değişiklikler henüz commit edilmedi. Dayanak: kullanıcı kararı ("sütun kalksın; ayrı küçük düzeltme; endeks çıktılarının SHA-256'sı değişmesin").

Yeniden üretim ve kontroller geçici klasörde yapıldı. Hiçbir proje dosyası değiştirilmedi.

## Gerekçe (kısa)
Değişiklik dar kapsamlı ve beklendiği gibi: yalnızca sütun kaldırılmış, başka metin değişmemiş. Tablo bozulmamış. Diskteki rapor güncel kodun çıktısıyla bayt bayt aynı. Korunan 12 dosya, JSON ve `reports/model-faz5-endeks.md` değişmemiş. pytest 332 geçiyor.

## Bulgular

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | `git diff HEAD` yalnızca beklenen değişiklikleri mi içeriyor | GEÇTİ | `--stat` çıktısı yalnızca 3 dosya gösteriyor: `reports/endeks-ozgu-fark-istanbul.md` (5 satır değişti; hepsi Bölüm 2 özet tablosu, rapor satır 55-59), `tools/endeks_ozgu.py` (başlık, ayraç ve profil satırı f-string'inden yalnızca son sütun çıkmış; 3 satır), `tests/test_endeks.py` (+3 satır assert). İzlenmeyen yeni dosyalar yalnızca görev dosyası ve ajan raporu. `git diff HEAD --quiet -- models/ reports/model-faz5-endeks.md reports/endeks-ilk20-ilceler-istanbul.md` temiz. |
| 2a | Raporda sütun yok mu; diğer sütunlar duruyor mu | GEÇTİ | "Fark ilk 20 ilçe özeti" için 0 eşleşme, "Özgü ilk 20 ilçe özeti" için 1 eşleşme var. |
| 2b | Tablo bozulmamış mı | GEÇTİ | Bölüm 2 özet tablosundaki 5 satırın (başlık, ayraç, 3 profil) her biri 9 sütun. Rapordaki bütün markdown tablolarını satır satır taradım: sütun sayısı tutarsız tablo sayısı 0. |
| 2c | Kalan değerler önceki raporla aynı mı | GEÇTİ | Diff'te eski ve yeni satırların ilk 9 hücresi birebir aynı. Örnek: Kafe-restoran satırı 0,60 / 0,964 / 6/20 / 112 (8–924) / 0,146 / 0/20 / 11.264 (8.677–12.980) / Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1. Ticari ofis ve yazılım satırları da aynı. Yalnızca son hücre kaldırılmış. |
| 3 | Diskteki rapor kod çıktısıyla bayt bayt aynı mı | GEÇTİ | `endeks_ozgu.hesapla` + `rapor` çıktısını üreticinin yazma yoluyla (`write_text(..., encoding="utf-8")`) geçici klasöre yazdım. Rapor `bayt ayni: True` (SHA-256 `2144b3b8ece91466…`, ajan tablosuyla aynı). JSON `bayt ayni: True` (`3dbe70dc4329b599…`). |
| 4 | Korunan 12 dosya, JSON ve model raporu değişmedi mi | GEÇTİ | Kendi `sha256sum` çıktım (ilk 16), önceki denetimlerle aynı. Parquet'ler: kafe 3a7dfc2612367ff6, ofis 4b680f9aeeadb28a, yazılım ba1b3869cb7aa093, indirim 339a9efcb83840d5, mahalle 54497aa14fd2a4b0, süpermarket b0e9e24d9ca6586b. Profiller: kafe 3f2ffc2dd769eded, ofis 13749014c7c0ad22, yazılım 49253dab99948758, market 0da5f982b1050c84. Ağırlıklar 563d9a0167231121. İlk 20 ilçe raporu fbccc6f20b952fa8. `models/endeks_ozgu_fark_istanbul.json` 3dbe70dc4329b599 ve `reports/model-faz5-endeks.md` 826450f66d9213b2; ikisi de düzeltme 1 Tur 3'teki değerle aynı. |
| 5 | pytest | GEÇTİ | `.venv/Scripts/python.exe -m pytest -q` → `332 passed in 45.66s`. Genişletilen test sütunun yokluğunu, "Özgü ilk 20 ilçe özeti" sütununun varlığını ve özet tablosunun 5 satırında eşit sütun sayısını (9) denetliyor. Diskteki raporu kod çıktısıyla karşılaştıran test değişmeden geçiyor. |
| 6 | Karar 29, ciro, siyasi, "başarılı", mutlak yol | GEÇTİ | Karar 29 cümlesi `grep -c -F` ile 2 kez birebir geçiyor. Raporda "ciro" yalnızca olumsuz anlamda geçiyor (satır 5 ve 173). Siyasi veri yok. Raporda ve ajan raporunda "başarılı" ve mutlak yol deseni için 0 eşleşme var. |

Not (karara etkisi yok): Kaldırılan ilçe sayımları ("Şile (kısmi) 15", "Eyüpsultan (kısmi) 13" vb.) yalnızca iki denetim belgesinde geçiyor: önceki denetim raporu `reports/degerlendirme-faz5-endeks-ozgu-fark-duzeltme1.md` ve bu ajanın önce/sonra gösterimi. İkisi de değişikliğin kaydı; teslim raporu değil. Bunların dışında `reports/` ve `tasks/` içinde bu sayıları alıntılayan belge yok.

## Görüş (karara etkisi yok): Sınırlılıktaki "üç listedeki 60 hücrenin 38'i kısmi kapsamlı ilçelerdedir" cümlesi
Kullanıcı kararıyla çelişmiyor. Kaldırılan sütun, listenin **hangi ilçelerde** olduğunu adlarıyla verdiği için yer önerisi gibi okunabiliyordu. Bu cümle ise ilçe adı vermiyor. Tek bir toplu oran veriyor ve bunu listeye karşı bir uyarı olarak kullanıyor: listenin kısmi kapsamlı, çevre bölgelere yöneldiğini, nedeninin incelenmediğini ve listenin tek başına aday göstermek için kullanılmaması gerektiğini söylüyor. Yani kullanıcının amacına (tablo yer önerisi değildir) hizmet ediyor. Kalmasını öneririm.

## Kullanıcıya bakılacaklar
1. Bölüm 2 özet tablosunu bir kez gözle kontrol edin. Kalan iki fark sütunu (fark ilk 20 ∩ endeks ilk 20 ve endeksteki sıra ortancası) yeterli mi?
2. Sınırlılıktaki "60 hücrenin 38'i kısmi kapsamlı ilçelerde" cümlesi kalsın mı? Önerim kalması (yukarıdaki görüş).
3. Commit öncesinde `git status` ile yalnızca üç değişen dosya ile görev, ajan ve değerlendirme dosyalarının eklendiğini kontrol edin.
