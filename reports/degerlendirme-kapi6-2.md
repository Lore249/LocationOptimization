Karar: KABUL

# Değerlendirme: Kapı 6 ön denetimi, 2. çalışma

Tarih: 2026-12-26. Görev: `tasks/faz6-kapi6-on-denetim-2.md`. HEAD a375350 (`origin/main` ile aynı). Ortam: Mac, Python 3.15. **Kapı 6'yı yalnızca kullanıcı geçirir; bu rapor öneridir.** İlk ön denetim (`reports/degerlendirme-kapi6.md`) değişmedi.

**Özet:** 13 maddenin 13'ü karşılandı. İlk denetimde RED'e yol açan 5 test artık geçiyor. Engelleyen bulgu yok. Kullanıcının kapı kararından önce bilmesi gereken dört nokta 6. bölümdedir.

## 1. Kapı 6 maddeleri

| # | Madde | Durum | Kanıt |
|---|---|---|---|
| 1 | pytest geçiyor | Karşılandı | `python -m pytest -q` tek parça: 1412 geçti. Dosya dosya paralel çalıştırma: 57 dosya, yine 1412 geçti (bölüm 2) |
| 2 | Uygulama çalışıyor; üç örnek sorgu var | Karşılandı | Ayrı portta (8643) ana sayfa 200, sağlık 200, yalnızca 127.0.0.1; sonra kapatıldı. `reports/uygulama-ornekleri.md` içindeki 6 örnek bugünkü ekranla karşılaştırıldı: ekranda olup örnekte olmayan metin 0 (Sakarya için "Yeni ekran" bölümleri) |
| 3 | Hatalı girdide açık mesaj; kapsanmayan ilçe seçilemiyor | Karşılandı | 38 ilçe seçeneği arasında Silivri yok; zorla verilince ve uydurma ilçede hata, boş sonuçta (Beyoğlu, "Az olsun") mesaj çıkıyor. Üçünde de "Ne yapabilirsiniz" var |
| 4 | Sıra aralığı, kapsam, kalite etiketi | Karşılandı | Gösterilen 8 seçimin hepsinde 3 kartta aralık, 1 kapsam satırı ve etiket var. Şile'de "yaklaşık %29'u kapsanıyor" uyarısı çıkıyor. Test: `test_uc_madde_her_sonuc_ekraninda_gorunur` |
| 5 | Yasak ifadeler yok | Karşılandı | 8 ekranda (kapalı bölümler dahil), 24 dışa aktarım metninde ve kullanıcıya dönük 3 belgede 0 bulgu. Test: `test_yasak_ifade_ekranin_tamaminda_bes_is_turu` |
| 6 | Market etiketi daha zayıf, dosyadan okunuyor | Karşılandı | İstanbul: Market Zayıf (kırmızı); Kafe, Ofis, Yazılım Sınırlı (turuncu). Sonuç dosyasında Market iki temel çizginin de altında, diğer üçü "ayırt edilemiyor". Test: `test_kalite_dosya_degisince_etiket_degisir` |
| 7 | Sınırlılık notu, tam metin, sürüm, atıf | Karşılandı | Sade not 8 ekranda görünür. Karar 51 metni, sürüm ve atıflar kapalı bölümde. İstanbul'un 5 seçiminde metin CSV ve KML'de aynen var; Sakarya'da bilerek yok (bölüm 5). Ciro yalnızca "içermez" cümlesinde geçiyor; siyasi veri yok |
| 8 | Sade arayüz | Karşılandı | 8 varsayılan ekranda kendi 17 terimlik taramamda bulgu 0. Test: `test_varsayilan_ekranda_jargon_yok` |
| 9 | Spor salonu ve yaş katmanı | Karşılandı | Profil `onayli`; ağırlıklar karar 54 ile aynı (0,35 / 0,15 / 0,10 / 0,15 / 0,25). Kalite kontrolü en çok 37/50, eşik 40; etiket Zayıf. Yaş ölçümü "değişmiyor": İstanbul 38/38, Sakarya 16/16 ilçe; uygulamada yaş katmanı yok |
| 10 | Sakarya | Karşılandı | Görünen 3 iş türünde "Henüz sınanmadı". Karar 59 notu ekranda, iki CSV'de ve KML'de. Raylı sistem ifadesi ve İstanbul'un sınama sayıları görünen ekranda ve dosyalarda yok. Kapsam eksikliği dosyada %32,2'ye karşı %9,0. İki "yapılamadı" gerekçesi `reports/sakarya-rapor.md` bölüm 6'da |
| 11 | `data/firma` uygulamaya girmiyor | Karşılandı | `app/` içinde hiç geçmiyor; klasör boş ve git dışı |
| 12 | Uydu ve yerel bilgi kontrolü | Karşılandı | Kullanıcı her şehirde 5 bölgeye baktı; sözleri aynen kayıtlı. Yerel bilgi yanıtı kayıtlı: "Yerel bilgimle çelişen bölge yok". Gizlenen iki bölgenin etkisi bölüm 5'te |
| 13 | Sakarya market ve spor salonu gizli | Karşılandı | İki iş türünde 5'er ilçe ve rakip birleşimi denendi: ekranda yalnızca kararın metni var; sonuç, harita, indirme ve kapalı bölüm yok, yeni arama kaydı 0. Kural `config/sonuc_gosterim.json` dosyasından okunuyor; "9 / 10" kaynak raporun tablosuyla aynı. Test: `tests/test_sakarya_gizleme.py` |

## 2. Testler

| Çalıştırma | Toplanan | Geçen | Kalan | Atlanan |
|---|---|---|---|---|
| Tek parça, `python -m pytest -q` | 1412 | 1412 | 0 | 0 |
| Dosya dosya, 6 paralel (`tests/` 56 dosya ve `tools/test_huff.py`) | 1412 | 1412 | 0 | 0 |

Windows'ta çalıştırılmadı.

## 3. İlk ön denetimin düzeltmeleri

Görev dosyası "5 düzeltme" diyor. İlk raporun 5. bölümünde 4 madde vardır; 5 olan, kalan test sayısıdır.

| İlk rapordaki madde | Durum |
|---|---|
| 5.1 Uydurma verili test | Yapıldı: eşitlik artık açıkça bekleniyor |
| 5.2 `endeks_ozgu.py` tutarlılık denetimi | Yapıldı: hesap, platformdan bağımsız ağırlıklı toplama geçti; tolerans gevşetilmedi |
| 5.3 `test_ileriye_kayit.py` git ayarı | Yapıldı: ayar testin kendi geçici deposunda |
| 5.4 Testlerin yeniden çalışması ve iki `--dogrula` | Yapıldı: `ileriye_kayit.py` TAMAM (14 dosya), `market_tek.py` TAMAM (3 dosya) |
| 6. bölüm: `bolge_birlestir.py` Mac'te duruyordu | Düzeldi: 4 katman bellekte yeniden üretildi. Enlem ve boylam dışındaki bütün sütunlar dosyayla birebir aynı; ölçülen 2 katmanda koordinat farkı en çok 2e-14 derece |
| 6. bölüm: iki küçük metin düzeltmesi | Yapıldı |

İlk denetimden bu yana `models/` ve `features/` altında izlenen hiçbir dosya değişmedi.

## 4. Bağımsız hesap

`tools/` ve `app/` kullanılmadan, endeks dosyalarından değil özellik dosyalarından yeniden hesaplandı. "Aralık", ağırlıklar 0,8-1,2 katı oynatılınca %5-%95 sıradır. Veri hatasını ve işletme başarısını göstermez.

| Şehir, iş türü | Bölge | Hesap: sıra; skor; aralık | Dosya |
|---|---|---|---|
| İstanbul, market | Güngören | 1; 99,845047; 1-2 | aynı |
| İstanbul, kafe/restoran | Esenyurt | 10; 99,057633; 9-12 | aynı |
| İstanbul, yazılım ofisi | Beşiktaş | 250; 89,466361; 238-262 | aynı |
| İstanbul, spor salonu | Zeytinburnu | 2; 98,924816; 2-3 | aynı |
| Sakarya, kafe/restoran | Adapazarı | 1; 99,979367; 1-1 | aynı |
| Sakarya, ofis | Geyve | 250; 91,369673; 246-253 | aynı |
| Sakarya, yazılım ofisi | Adapazarı | 10; 99,459784; 7-12 | aynı |

- **Bütün katmanlar (gösterilen 8 ve gizli 2):** sıra aralıkları bütün bölgelerde aynı. Katman başına 2-14 bölgenin sırası 1 oynuyor; etkilenen en üst sıra 204. Skor farkı en çok 0,0016 puan. Neden büyük olasılıkla eşit skorlardaki yuvarlama farkı.
- **Ekran:** gösterilen 8 seçimin ilk 3 kartı bu hesapla aynı bölgeyi, sırayı ve aralığı gösteriyor.
- **Rakip ortancası:** market ve spor salonunda iki şehirde de farklı bölge 0.

## 5. Görevin özel soruları

**Madde 7 ve Sakarya dosyaları.** Fark kararla açıklanıyor. Karar 59, karar 51 metninin Sakarya ekranında yalnızca Ayrıntılar bölümünde, "Sakarya için geçerli değildir" başlığı altında durmasını istiyor; CSV ve KML için karar 59 notunu istiyor. Kontrol listesindeki maddenin sözü bu istisnayı yazmıyor.

**Madde 12 ve gizlenen iki bölge.** Madde "her şehirde en az 5 bölgenin kontrolü" istiyor ve bu yapıldı; gizleme bu kontrolün sonucudur. Kullanıcının baktığı 3 Sakarya bölgesi hâlâ görünüyor. Bu üçü, görünen üç iş türünün de ilk 3'üdür:

| Sakarya bölgesi (hepsi Adapazarı) | Kafe/Restoran | Ofis | Yazılım ofisi | Kullanıcının sözü |
|---|---|---|---|---|
| 40.776451, 30.401535 | 1 (1-1) | 1 (1-1) | 1 (1-1) | "iş yerleri konut" |
| 40.771638, 30.392060 | 2 (2-2) | 2 (2-2) | 3 (2-3) | "konut" |
| 40.780260, 30.390994 | 3 (3-3) | 3 (3-3) | 2 (2-3) | "iş yerleri okul konut" |

Yani Sakarya'da süzgeçsiz ilk ekranda çıkan bütün bölgelere kullanıcı bakmış durumda. Üç bölgenin yeterli olup olmadığı yine kullanıcının takdiridir.

**CSV kaydı (commit edilmemiş, `tasks/kararlar-faz5.md`, karar 63).** Kayıt doğru:
- Kullanıcının iki sözü aynen yazılmış.
- İnsan ve yapay zekâ kontrolü ayrı satırlarda.
- Sınırlar yazılı: yalnızca bu dosya; Excel'in sürümü ve dil ayarı bilinmiyor.
- Yapay zekâ kontrolündeki sayılar uygulamanın ürettiği aynı dosyada yeniden bulundu: 27 not, 22 sütun, 2.600 satır, bozuk satır ve boş hücre 0, şehir sırası 1-2600 kesintisiz.

## 6. Kapı kararından önce bilinmesi gerekenler

1. **İstanbul spor salonu 2. sırası (Zeytinburnu, aralık 2-3) uygulamada görünüyor ve sanayi alanı olarak etiketlenmişti.** Bu, Claude'un vekil kontrolüdür, insan kontrolü değildir (`reports/model-faz6-sanayi-sinama.md`, satır 133). Aynı sınamada spor salonu 6. (Bayrampaşa, 3-12) ve market 7. (Esenyurt, 1-47) sırası da sanayi etiketi aldı. Bu üç bölge kullanıcının baktığı listede yoktu.
2. **Endeks yaya akışı sınamasını geçmedi.** İstanbul'da dört iş türü 0,4'ün altında; spor salonu bu sınamaya girmedi. Sakarya hiç sınanmadı.
3. **Sakarya'da 5 iş türünden 2'si gösterilmiyor.** Görünen üçünün ilk 3'ü aynı üç bölgedir.
4. **Excel kontrolü yalnızca İstanbul / Market dosyası içindir.** Türkçe ayarlı Excel olup olmadığı yazılmadı.

## 7. Öneriler (engel değil)
- `tasks/kapi-kontrol-listesi.md`, madde 7: "Sakarya'da CSV ve KML karar 59 notunu taşır" istisnası etki notlarına eklenebilir.
- Kullanıcı, kapı kararından önce İstanbul spor salonu 2. sırasına (41.022614, 28.912550; aralık 2-3) uydu görünümünden bakabilir.

## 8. Yapılmayanlar
- Tarayıcıda görsel düzen, harita karoları ve indirme düğmesine tıklama denenmedi; ekranlar başsız test aracıyla okundu.
- Nüfus, gece ışığı, mekân sayıları ve Huff değerleri ham kaynaktan yeniden üretilmedi.
- Uydu görüntülerine bakılmadı; sanayi etiketleri önceki rapordan alındı.

**Temizlik:** ad taraması TEMİZ. Denetim öncesi ve sonrası 698 dosyanın boyutu ve değişme zamanı aynı. `data/uygulama/kullanim/` boş. 8501'deki uygulamaya dokunulmadı.

Geçici dosyalar (`gecici/degerlendirme-kapi6-2/`): `kos.sh`, `toplama.txt`, `t/`, `tek_parca.txt`, `hesap.py`, `hesap.txt`, `hesap_ilk20.json`, `ekran.py`, `ekran.txt`, `ekran_hata.txt`, `ekranlar.json`, `k51.py`, `ornek.py`, `katman.py`, `kayit/`, `streamlit.txt`, `once.txt`, `sonra.txt`. `ekran.txt` içindeki "k51 ... False" değerleri betikteki arama hatasındandır (eski karar 48 metnini aradı); doğru sonuç `k51.py` ile alındı.

## Kullanıcıya bakılacaklar
1. İstanbul spor salonu 2. sırası (Zeytinburnu, aralık 2-3) uydu görünümünde sanayi mi; öyleyse görünmeye devam etsin mi?
2. Sakarya'da görünen üç iş türü ve baktığınız üç bölge kapı için yeterli mi?
3. Harita ve kartlar tarayıcıda düzgün görünüyor mu?

## Ek: karar 66 kaydı

**Bu ekin kararı: RED (yalnızca kaydın yazımı için).** İlk satırdaki karar 2. ön denetime aittir ve değişmedi. Kullanıcının kapı kararı bu RED'den etkilenmez.

Tarih: 2026-12-26. Denetlenen: ec5bb3c üzerindeki commit edilmemiş değişiklik (`tasks/kararlar-faz5.md`, `tasks/kapi-kontrol-listesi.md`, `reports/kapi6-bolgeler.md`, `tasks/faz6-gorevler.md`, `README.md`). Kullanıcının soru ve yanıtları yöneticinin ilettiği metinle karşılaştırıldı.

**Düzeltilecekler**
1. **Sorunun sınırı yazılmamış** (`tasks/kararlar-faz5.md` satır 248; `reports/kapi6-bolgeler.md` satır 64). Soru "Üç bölgede, en azından Zeytinburnu'nda ne görüyorsunuz?" idi; yani yalnızca Zeytinburnu'na bakarak da yanıtlanabilirdi. Kayıt ise üç bölgenin de insan kontrolünden geçtiği izlenimini veriyor. İki yere de sorunun kendisi ve şu cümle eklensin: "Kullanıcının üç bölgenin üçüne de bakıp bakmadığı bilinmiyor."
2. **Kullanıcıya söylemediği bir tercih yazılmış** (`tasks/kararlar-faz5.md` satır 249). "İstanbul için gizleme istemedi", gizlemeye karşı çıktığı biçiminde okunabilir; iletilen yanıtlarda gizleme hiç geçmiyor. Şöyle yazılsın: "Kullanıcı gizleme hakkında bir şey yazmadı. Uygulama değişmedi; bu bölgeler görünmeye devam ediyor (yönetici notu)."
3. **Sıra aralığı eksik** (`tasks/kararlar-faz5.md` satır 247). "Görünen üç iş türünün ilk 3'ü aynı üç bölge" cümlesine aralık eklensin: "(sıra aralıkları 1-1 ile 3-3 arasında)" (CLAUDE.md kural 8).

**Doğru bulunanlar**
- Gözlem iki dosyada ve "geçiriyorum" sözü karar 66'da aynen yazılmış. İnsan gözlemi ile yapay zekâ etiketi ayrı.
- Üç bölgenin ilçe, sıra, aralık ve koordinatları hazır katmanlarla aynı: Zeytinburnu spor salonu 2 (2-3), Bayrampaşa spor salonu 6 (3-12), Esenyurt market 7 (1-47). Üçünün "sanayi" etiketi kaynak raporda var.
- Karar 66'daki sayılar ve sınırlar bu raporla uyuşuyor. Kapsam karar 52 ile aynı.
- Beş belge kapı durumunda çelişmiyor; eski "geçilmedi" ifadelerinin tarihli olduğu kontrol listesinde yazılı. "İstanbul'daki 5 bölgede sanayi görülmedi" yorumunun yalnızca tablodaki 5 bölge için olduğu belirtilmiş.
- Eklenen satırlarda yasak ifade, ciro tahmini ya da siyasi veri yok.

**Testler:** belgeleri okuyan 5 test dosyasında 364 test geçti, kalan yok. Ad taraması TEMİZ. Kod değişmediği için tam takım yinelenmedi. Geçici dosyalar: `gecici/degerlendirme-kapi6-2/ek/`.

### Tur 2 (2026-12-26)

**Bu turun kararı: KABUL.** Tur 1'deki üç düzeltme yapılmış:

1. Soru iki dosyaya da aynen eklendi; "üç bölgenin üçüne de bakıp bakmadığı bilinmiyor" cümlesi iki yerde de var.
2. "Gizleme istemedi" ifadesi kalktı; yerine "gizleme hakkında bir şey yazmadı" ve yönetici notu geldi.
3. İlk 3 cümlesine sıra aralıkları eklendi (1-1 ile 3-3 arasında); bölüm 5'teki tabloyla aynı.

Kullanıcının sözleri, bölgelerin sıraları, aralıkları ve koordinatları değişmedi. Yeni bir çelişki, yasak ifade, ciro tahmini ya da siyasi veri yok. Belgeleri okuyan aynı 5 test dosyasında 364 test geçti, kalan yok; ad taraması TEMİZ.

Doğrulanamayan: kayıttaki "uydu bağlantısı verildi" bilgisi yöneticinin beyanıdır; sohbet kaydı bu denetimde görülmedi. Geçici dosyalar: `gecici/degerlendirme-kapi6-2/ek/tur2_*.txt`.

### Tur 2 eki (2026-12-26, son hâl)

**Karar: KABUL.** Tur 2 yazılırken kullanıcı iki soruyu daha yanıtladı ve kayıt değişti (`tasks/kararlar-faz5.md` satır 248-249, `reports/kapi6-bolgeler.md` satır 64). Karar bu son hâl içindir.

- "Hepsine baktım hepsi okay" iki dosyada, "etsin" karar 66'da, yöneticinin ilettiği biçimde aynen yazılmış. Tur 2'deki 1. ve 2. maddede anılan "bilinmiyor" ve "gizleme hakkında bir şey yazmadı" cümleleri bu yanıtlarla geçersiz kaldı; kaldırılmaları doğru.
- Bölgelerin görünmeye devam etmesi artık kullanıcının kendi yanıtına dayanıyor.
- "Hepsi okay" sözünün neyi anlattığı açık değil. Kayıt bunu yorumlamadan aktarıyor; bu doğru. Söz "sanayi yok" diye okunmamalıdır, çünkü kullanıcının önceki gözlemi sanayi yönündedir.
- Sıra, aralık ve koordinatlar değişmedi. Yasak ifade, ciro ya da siyasi veri yok.
- Belgeleri okuyan aynı 5 test dosyasında 364 test geçti, kalan yok; ad taraması TEMİZ. Geçici dosyalar: `gecici/degerlendirme-kapi6-2/ek/tur2ek_*.txt`.
