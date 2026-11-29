Karar: KABUL

# Değerlendirme: uzman paketi zip'leri (tur 1/2)

**Denetlenen dosyalar**
- reports/uzman-paketi-indirim.zip
- reports/uzman-paketi-supermarket.zip
- reports/uzman-paketi-mahalle_market.zip
- tools/uzman_zip.py
- reports/model-uzman-paketi.md, "Zip paketleri" bölümü

Bu bir Kapı 2 denetimi değildir.

**Kendi kodum:** C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\uzman_denetim\
- z1.py: zip içeriği, md5, sızıntı, bağlantılar
- z2.py: herkese açık dosyalarla eşleştirme sayımı

Ajanın tools/uzman_zip.py dosyasını çalıştırmadım. Zip'leri Python zipfile ile salt okunur açtım; diske açmadım.

## 1. Zip bütünlüğü ve içerik

| zip | testzip | girdi sayısı | hepsi "uzman-paketi-<format>/" altında | içerik tam olarak 8 dosya (uzman-paketi.md, uzman-haritasi.png, uzman-yakin-gorunum.png, uzman-formu-1..5.csv) | yorum / ekstra alan |
|---|---|---|---|---|---|
| indirim | None (hatasız) | 8 | True | True | boş / 0 |
| supermarket | None | 8 | True | True | boş / 0 |
| mahalle_market | None | 8 | True | True | boş / 0 |

- Hiçbir zipte anahtar, seçim, sızıntı ya da tanı dosyası yok. Dosya adları yukarıdaki 8 dosyadan ibaret.
- Dizin girdisi de ek dosya da yok.

## 2. md5 ve bayt eşliği
**Paket klasörüyle eşlik:** Zip içindeki 24 dosyanın hepsinin md5'i, reports/uzman-paketi/<format>/ içindeki karşılığıyla aynı.

**Önceki turlarla eşlik:**
- 18 .md/.csv dosyasının md5 öneki, faz2-uzman-secim Tur 2'de ve harita denetiminde kaydettiğim değerlerle aynı. Örnekler: indirim md d1247852, supermarket md 268f3a51, mahalle_market md 5ed54068; formlar 36ca72ad … 1cb16a5c.
- 6 PNG'nin md5'ini önceki turda kaydetmemiştim. Bunun yerine zip içindeki PNG'leri, harita denetiminde tools/harita.py ile kendim yeniden çizdiğim görüntülerle (scratchpad png/) karşılaştırdım: 6/6 piksel piksel aynı.

## 3. Metin sızıntısı (açılmış içerik)
- **Taranan dosyalar:** zip içindeki .md ve .csv dosyaları.
- **Aranan kelimeler:** skor, katman, yüksek/orta/düşük, bileşen, sıra*, rank, puan, score, tier, p5, p95, ilk20, siyasi, uyarı*, sızıntı*, AUC, adım, hedef, yapay, "kıl payı", anahtar, seed, "j =".
  - İzinli kelimeler: "sıralayın", "sıralama" ve "uzman_sirasi" sütunu. "Ciro" yalnızca "Ciro veya satış tahmini istemiyoruz" cümlesinde geçiyor.
- **h3 kontrolü:** 40.132 h3 kimliği ve 15 karakterlik onaltılık desen arandı.
- **Sonuç:** 3/3 zipte 0 ihlal.
- **PNG metinleri:** Harita denetiminde Read ile kontrol edildi; skor, sıra, katman ifadesi yok.

## 4. PNG bağlantıları
Her uzman-paketi.md içindeki bağlantılar (uzman-haritasi.png, uzman-yakin-gorunum.png), zip içinde aynı klasördeki dosyaya çözülüyor (3/3).

## 5. .gitignore ve git geçmişi
`git check-ignore -v` ile kontrol ettiğim dosyaların hepsi yok sayılıyor:

| dosya | .gitignore satırı |
|---|---|
| reports/uzman-anahtar.md | 8 |
| models/uzman-anahtar.json | 9 |
| models/uzman-secim.json | 10 |
| models/uzman-sizinti.json | 11 |
| models/uzman-duzeltme2-tani.json | 12 |

- `git log --all --oneline -- <yol>`: beş dosyanın hiçbiri git geçmişinde yok (0 commit).
- Not: zip'ler, tools/uzman*.py, tests/test_uzman.py, reports/model-uzman-paketi.md ve degerlendirme raporları izlenmiyor ama yok sayılmıyor da. Commit edilirlerse depoya girerler.
- tasks/faz2-uzman-paketi.md (seed 20261129 kuralı) 76209cb commit'inde zaten var.

## 6. pytest
Ajanın beyanı 105 passed. Bu kısa denetimde pytest'i yeniden çalıştırmadım. faz2-uzman-secim Tur 2'deki son çalıştırmam 104 passed idi; ajan zip testini ekledi. Karar zip içeriğinin bağımsız doğrulamasına dayanıyor.

## 7. Ek risk değerlendirmesi: açık depodan eşleştirme (yalnızca sayılar)
- `main`, `origin/main` ile aynı noktada. Bu yüzden models/skor_<format>.parquet ve reports/siralama_h3.csv uzak depoda bulunuyor. Depo görünürlüğünü dış servise bağlanarak kontrol etmedim; yöneticinin "herkese açık" bilgisine dayanıyorum.
- Paketteki 5 ondalıklı enlem/boylamla eşleşen konum sayısı:

| format | skor parquet, 5 ondalık tam eşleşme | lat/lng → h3 (h3.latlng_to_cell, res 9) → parquet | aynı h3 ile siralama_h3.csv | yalnızca koordinatla siralama_h3.csv'de < ~30 m tek en yakın satır |
|---|---|---|---|---|
| indirim | 25/25 | 25/25 | 25/25 | 25/25 |
| supermarket | 25/25 | 25/25 | 25/25 | 25/25 |
| mahalle_market | 25/25 | 25/25 | 25/25 | 25/25 |

- Bu, paketi alan ve açık depoyu bulan birinin 25 konumun sistem sırasını, sıra aralığını ve bileşenlerini doğrudan okuyabileceği anlamına geliyor. Bunun için anahtar dosyasına gerek yok. Paketin körlüğü, uzmanların depoya ulaşmamasına bağlı.
- Bu risk zip'in içeriğinden değil, depo görünürlüğünden kaynaklanıyor. Kararı değiştirmiyor, ama uzmanlara göndermeden önce kullanıcının karar vermesi gerekiyor (aşağıda).
- Ayrıca: tools/uzman*.py, görev dosyaları ve skor dosyaları birlikte açık olursa, anahtar seed'den birebir yeniden üretilebilir. Ben bunu kendi kodumla yaptım.

## Kullanıcıya bakılacaklar
1. **Açık depo riski (en önemlisi):** GitHub'daki depoda skor dosyaları ve reports/siralama_h3.csv var. Paketteki koordinatlar bu dosyalarla 3 formatta 25/25 eşleşiyor, yani anahtar olmadan da sistem sırası okunabilir. Uzmanlara göndermeden önce şunlardan birine karar verin:
   - depoyu geçici olarak özel yapmak,
   - uzmanlarla depo adresini paylaşmamak,
   - ya da riski bilerek kabul etmek.

   Geçmişten dosya silmek yıkıcı bir işlemdir; yalnızca sizin açık talimatınızla yapılabilir.
2. **Commit kapsamı:** Zip'ler, tools/uzman*.py, reports/model-uzman-paketi.md ve değerlendirme raporları yok sayılmıyor. Uzman değerlendirmesi bitene kadar bunların açık depoya push edilip edilmeyeceğine karar verin. Seed, kurallar ve kod birlikte anahtarı yeniden üretmeye yetiyor.
3. **Göndermeden önce son göz kontrolü:** Her zip'i bir kez açıp PNG'lerin ve yönerge metninin doğru formata ait olduğuna bakın (ör. supermarket zip'inde "SÜPERMARKET" yazıyor mu).
