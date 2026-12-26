Karar: KABUL

# Tur 2 (2026-12-25): sanayi alanı ölçütünün sınaması

Denetlenen: `reports/model-faz6-sanayi-sinama.md` (düzeltilmiş hâli). Kapı 6 geçmiş sayılmaz. Tur 1 metni (RED) aşağıda değişmeden duruyor.

**Kısaca:** İki RED maddesi de giderildi. Sayımlar, etiketler ve bölge listesi değişmedi.

| kontrol | sonuç | kanıt |
|---|---|---|
| Madde 1: aralıksız sıralar | Giderildi | Özet 5, "Arifiye" açıklaması ve öneri paragrafında market 3 (2-3), spor salonu 2 (1-2) ve 3 (3-7) yazılı. Raporda aralıksız tek bölge sırası kalmadı |
| Madde 2: zayıf dayanak | Giderildi | Özet 6 ve bölüm 6, spor salonu 3. sırasının (3-7) 2'ye 1 ve düşük eminlikle etiketlendiğini söylüyor. "Karışık olsaydı kaçan 5, ilk 3'te sanayi 2" cümlesi Tur 1 bulgumla aynı |
| Yeni sınırlılık maddesi | Uyumlu | 35 görüntünün 34'ü, Bahçelievler market 4 (3-8) farkı ve 6 kaçanın dördündeki belirsizlik Tur 1 bulgularımla aynı. "Kör değildi" ifadesi benim "tam kör değildim" ifademden daha temkinli; sorun değil |
| Başka değişiklik | Yok | Eski kopya (`gecici/sanayi-sinama/birlesim/rapor_tur0.md`) ile fark: 4 satır değişmiş, 1 satır eklenmiş; hepsi yukarıdaki cümleler |
| Sayım tabloları ve liste | Aynı | Ana ve ikinci sayım tabloları Tur 1'deki kendi sayılarımla birebir; 23 satırlık bölge listesinde fark 0. `sina.py` yeniden çalıştırıldı, çıktısı aynı |
| Ham dosyalar | Aynı | A, B, C etiketleri, anahtar ve bayrak dosyasının SHA-256 değerleri değişmemiş |
| Özet | Uygun | 8 satır, düz Türkçe |

## Açık kalan, zorunlu olmayan notlar

1. `ATTRIBUTION.md` içine push'tan önce kısa bir Sentinel-2 maddesi eklenmesini öneririm ("Contains modified Copernicus Sentinel data 2026").
2. `reports/sakarya-rapor.md` içindeki "Diğer iş türleri ve İstanbul bu açıdan incelenmedi" cümlesi bu sınamayla eskidi; güncellenmeli.

Test takımı, ağ ve commit kullanılmadı. Eklenen geçici dosyalar: `gecici/degerlendirme-sanayi-sinama/` içinde tur1.md, tur2.md, tur2.py, cikti_tur2.txt (git dışı).

## Kullanıcıya bakılacaklar

1. Sakarya spor salonu 2 (1-2) ve 3 (3-7), Arifiye: uydu görünümünde gerçekten sanayi mi? Etiketleri kesin değil.
2. Sakarya market ilk 10'unun 9'u "sanayi" etiketli (vekil kontrol). Kapı 6 kararında bunu kabul edilebilir bir sınırlılık sayıyor musunuz?
3. Seçenek 1, 2 ya da 3 kararı.

---

# Tur 1 metni (değişmedi)

Karar: RED

# Değerlendirme: sanayi alanı ölçütünün sınaması

Tarih: 2026-12-25. Denetlenen: `reports/model-faz6-sanayi-sinama.md`. Kural: `tasks/faz6-sanayi-olcut-sinama.md` (commit e354788). Kapı 6 geçmiş sayılmaz.

**Kısaca:** Bütün sayılar, etiketler ve bölge listesi doğru çıktı. RED nedeni iki metin eksiği: bazı sıralar aralıksız yazılmış ve bir sonucun zayıf dayandığı özette söylenmemiş. Etiketler ve sayımlar değişmemeli; sınamayı yeniden yapmak gerekmez.

Kanıt: `gecici/degerlendirme-sanayi-sinama/sina.py` ve `sina2.py`; ajanın betikleri çağrılmadı. Test takımı ve ağ kullanılmadı.

## Düzeltilecek maddeler

1. **Aralıksız sıralar (CLAUDE.md kural 8).** Üç yerde sıra var, aralık yok:
   - Özet 5: Sakarya market 3 (2-3); spor salonu 2 (1-2) ve 3 (3-7).
   - Bölüm 2'deki "Arifiye" açıklaması: market 3 (2-3).
   - Bölüm 6, öneri paragrafı: aynı üç sıra.
2. **"Spor salonunda ilk 3'ün üçü de" sonucunun dayanağı.** Sakarya spor salonu 3. sırası (3-7) üç bakışta 2'ye 1 "sanayi" oldu ve üç etiketleyici de eminliğini "düşük" yazdı. Bölüm 3'te yalnızca "(çoğunluk)" yazıyor. Özet 5 ya da 6'da ve bölüm 6'daki Kapı 6 cümlesinde bu etiketin çoğunlukla ve düşük eminlikle verildiği söylenmeli. Bu bölge "karışık" olsaydı ana sayımda kaçan 6 yerine 5, spor salonu ilk 3'ünde sanayi 3 yerine 2 olurdu.

## Zorunlu olmayan notlar

- **`ATTRIBUTION.md`:** görüntü depoya girmiyor, ama dosya `reports/` tablolarının kaynaklarını listelediğini söylüyor ve bu rapordaki etiketler Sentinel-2'den türetildi. Push'tan önce kısa bir Sentinel-2 maddesi eklenmesini öneririm: "Contains modified Copernicus Sentinel data 2026".
- **`reports/sakarya-rapor.md`:** "Diğer iş türleri ve İstanbul bu açıdan incelenmedi" cümlesi bu sınamayla eskidi; sınama kabul edilince güncellenmeli.
- Özet 6'daki "Sakarya'da ilk 10'un 9'u (market)" yerine "Sakarya market ilk 10'unun 9'u" daha açık olur.

## Doğrulanan sayımlar

| sayım | grup | bölge | yakalanan | kaçan | yanlış alarm | doğru boş |
|---|---|---|---|---|---|---|
| ana | Toplam | 63 | 7 | 6 | 2 | 48 |
| ana | İstanbul | 31 | 1 | 2 | 1 | 27 |
| ana | Sakarya | 32 | 6 | 4 | 1 | 21 |
| ana | Toplam, Arifiye'siz | 62 | 7 | 5 | 2 | 48 |
| ana | Sakarya, Arifiye'siz | 31 | 6 | 3 | 1 | 21 |
| ikinci | Toplam | 63 | 9 | 14 | 0 | 40 |
| ikinci | İstanbul | 31 | 2 | 6 | 0 | 23 |
| ikinci | Sakarya | 32 | 7 | 8 | 0 | 17 |
| ikinci | Toplam, Arifiye'siz | 62 | 9 | 13 | 0 | 40 |
| ikinci | Sakarya, Arifiye'siz | 31 | 7 | 7 | 0 | 17 |

## Kontroller

| # | Kontrol | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Kural değişmemiş | Geçti | Commit'teki metin şimdiki dosyanın başında aynen duruyor; sonda yalnızca dört tarihli not var. Bayrak betiğinin kaydettiği SHA-256, commit'teki dosyanınkiyle aynı |
| 1 | Küme ve bayraklar | Tuttu | 65 bölge = 63 + 2 tasarım (İstanbul 31, Sakarya 32). Eşikler 0,1111 (1.685 bölge) ve 0,1333 (482 bölge). Kayıt sayıları ve bayraklarda fark 0 |
| 1 | Eşiğe yakın bölgeler | Not | Sakarya ticari ofis 9 (8-11): pay 0,147, bayraklı. İstanbul spor salonu 2 (2-3): pay 0,104, bayraksız. İstanbul market 3 (3-6): pay 0,097, bayraksız. Sakarya market 9 (8-10): tam 3 sanayi kaydı, bayraklı. Eşik denemesi yapılmadı |
| 2 | Anahtar ve pencere yeri | Tuttu | İş türü ve sıra listeleri birebir. 50 görüntü, komşu görüntülerle örtüşmesinden doğrulandı (kayma en çok 1 piksel, 10 m). Kıyı, göl ve stadyum gibi yer işaretleriyle 6 görüntü ayrıca uyuyor (013, 022, 030, 045, 046, 060) |
| 2 | Körlük | İz yok | Sıra: commit 22:05:33, bayrak 22:06:56, görüntüler 22:09:05'e kadar, A ve B 22:11:46-22:11:50, C 22:12:30, birleştirme 22:13:16. PNG'lerde metadata yok, klasörde yalnızca numaralı PNG var, gerekçelerde yer adı yok. Etiketleyicilerin başka dosya açmadığı dosyalardan kanıtlanamaz |
| 3 | Uyuşma | Tuttu | 60/65, kappa 0,86; 58/63, kappa 0,85. Uyuşmayan 5 görüntünün sonucu ve C'nin 5 ek görüntüsü (5/5) doğru |
| 3 | Kaçanların kayıt durumu | Tuttu | Ana 6: sanayi kaydı 0 olan 1, 3'ten az olan 2, yeterli kayıtlı ama payı düşük 4. İkinci 14: 1, 2 ve 12 |
| 3 | İş türüne göre sanayi | Tuttu | Sakarya market 9/10 (tasarım hariç 7/8); Sakarya spor salonu 4/10, ilk 3'ün üçü (madde 2); İstanbul market 1/10, spor salonu 2/10; diğerlerinde ana sayımda 0 |
| 4 | Bölge listesi | Tuttu | 23 satırın ilçe, iş türü, sıra, aralık, kayıt ve etiketleri birebir |
| 5 | Yorumlar | Kısmen | Oranlar, küçük küme, aynı modelin kopyaları ve "vekil kontrol; insan kontrolü değil" yazılı. "Geçti/kaldı" yok. Seçenekler dengeli, öneri 1 sayılardan çıkıyor. Özet 8 satır. Eksik: madde 1 ve 2 |
| 6 | Künye ve lisans | Uygun | 7 sahne ve 2026-09-05 ile 2026-09-25 tarihleri anahtarla aynı; en yüksek bulut payı %0,33; işleme sürümleri 05.12 ve 05.13. Lisans özeti ve atıf metni indirilen bildirimle uyumlu. "En yeni bulutsuz çekim" ağ olmadan sınanamadı |
| 7 | Değişiklik ve yasaklar | Geçti | `tools/`, `config/`, `models/`, `features/` ve bölge katmanları değişmemiş. Bölge kimliği, işletme adı, OSM, ciro, siyasi veri yok. `app/` ve `tests/` denetlenmedi (karar 63) |

## Görüntülere kendi bakışım

Bu da yapay zekâ bakışıdır; insan kontrolü değildir. 35 görüntüye karışık sırayla baktım: listedeki 23 bölge, 2 tasarım bölgesi ve rastgele 10 "değil". Etiketimi numara eşlemesini görmeden yazdım; ama raporun gerekçelerini önceden okuduğum için tam kör değildim.

- 35 görüntünün 34'ünde aynı etikete vardım. Ana sayımdaki 15 bölgenin hiçbirinde ters düşmedim.
- **Ters düştüğüm tek görüntü 038** (İstanbul, Bahçelievler, market 4 (3-8)): son etiket "değil", ben emin olmadan "karışık" dedim. A da "karışık", B ve C "değil" demişti. "Karışık" olsaydı yalnızca ikinci sayım değişirdi (kaçan 15, doğru boş 39).
- Aynı etikete vardığım ama emin olmadığım görüntüler: 003, 011, 018, 026, 037, 042, 062. Bunların dördü (011, 037, 042, 062) ana sayımdaki 6 kaçanın içinde; kaçan sayısı bu yüzden yaklaşık okunmalı.

## Geçici dosyalar

`gecici/degerlendirme-sanayi-sinama/`: bak.py, sina.py, sina2.py, cikti.txt, benim_etiket.csv, pafta0-8.png, yer.png (git dışı).

## Kullanıcıya bakılacaklar

1. Sakarya spor salonu 2 (1-2) ve 3 (3-7), Arifiye: uydu görünümünde gerçekten sanayi mi? İkisi de emin olunmayan etiketler.
2. Sakarya market ilk 10'unun 9'u "sanayi" etiketli. Kapı 6 kararında bunu kabul edilebilir bir sınırlılık sayıyor musunuz?
3. Seçenek 1, 2 ya da 3 kararı.
