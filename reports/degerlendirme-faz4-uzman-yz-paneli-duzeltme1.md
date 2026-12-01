Karar: KABUL

# Değerlendirme: faz4-uzman-yz-paneli-duzeltme1 (RED sonrası tur 1)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-01.
Görev dosyası: tasks/faz4-uzman-yz-paneli-duzeltme1.md. Önceki karar: reports/degerlendirme-faz4-uzman-yz-paneli.md (RED, 3 madde).
Denetlenen dosya: reports/uzman-yz-uyum.md (116 satır, son değişiklik 15:23:57).
Bu iş bir YZ uzman panelidir. İnsan uzman doğrulaması değildir.

## Kısa gerekçe

Üç RED maddesinin üçü de giderildi. Tablolardaki sayılar değişmedi. Hesap kodu yeniden çalıştırıldı, çıktısı Türkçe biçime çevrildi ve rapordaki tablo satırlarıyla karşılaştırıldı: 23 satırın 23'ü birebir tuttu. Ondalık virgül ve "−" dönüşümünde yazım hatası yok. Yasak içerik yok. Etiket ve uyarı yerinde. Testler geçiyor.

Metin içindeki 2 basamaklı yuvarlamalarda üç küçük çift yuvarlama farkı var (aşağıda "Engelleyici olmayan notlar" bölümünde). Bunlar sonucu değiştirmiyor ve tablodaki 3 basamaklı değerlerle tutarlı. Bu yüzden RED gerekçesi saymadım.

## 1. RED maddeleri

| RED maddesi | Durum | Kanıt (reports/uzman-yz-uyum.md) |
|---|---|---|
| (1) "nüfus uyumu yapay yükseltmemiştir" yorumu kısmi Spearman ile çelişiyor | GİDERİLDİ | `grep "yapay yükseltmemiştir"` eşleşme bulmadı (yalnızca Düzeltme 1 notunda, kaldırıldığı belirtilirken geçiyor). Özet satır 13: "Nüfus sabit tutulunca (kısmi Spearman) YZ–sistem uyumu üç uzmanda da düşüyor: danışman −0,174 → −0,205, saha müdürü 0,224 → −0,002, plancı −0,108 → −0,213 … nüfus ipucu uyumu yukarı çekmiş olabilir. Ana sonuç değişmez: hiçbir uzmanda anlamlı YZ–sistem uyumu yok." Bu ifade sayılarla uyumlu. |
| (2) "neredeyse ilişkisiz" abartılı; Özet, Sınırlılıklar ve Bilinmeyenler tutarsız | GİDERİLDİ | "neredeyse ilişkisiz" artık yalnızca Düzeltme 1 notunda geçiyor. Özet: alt kümelerde "düşük ile orta arası" (0,18 / 0,36 / 0,18), 25 konumda 0,03, "ilişkisiz denemez". Sınırlılıklar satır 100: "nüfus ipucu YZ–sistem uyumunu yukarı çekmiş olabilir (saha müdüründe 0,224 → −0,002)". Bilinmeyenler satır 107: kısmi Spearman "−0,213 ile −0,002 aralığında … uyum üç uzmanda da düşer"; sistem–nüfus "0,18–0,36 (25 konumda 0,03); 'ilişkisiz' varsayılmamalıdır". Üç bölüm aynı yönde ve aynı sayılarla yazılmış. |
| (3) Saha müdürünün "anahtarın varlığından söz ediyor" iddiasının kaynağı yok | GİDERİLDİ | Satır 99: "Saha müdürü çağrısına görev dosyası yolu da verildi ve ajan, teslim raporunda bu dosyayı okuduğunu bildirdi; görev dosyası anahtar dosyasının adını ve varlığını içerir, içeriğini içermez." Çıktı dosyasında böyle bir ifade olduğu iddiası kaldırıldı. Kaynak, yöneticinin doğruladığı teslim raporu. Ben bu teslim mesajını göremiyorum; yöneticinin beyanına dayanıyor (Kullanıcıya bakılacaklar, madde 3). |

Yeni aşırı iddia: Yok. Özet satır 14'te "geçerlilik hakkında kanıt veya çürütme iddiası yoktur" ifadesi korunmuş. Plancıdaki nüfus izi Özet'te "(sınırda)" diye nitelenmiş (0,449; %95 AA [−0,02; 0,78]). Bu, aralığın sıfıra değmesiyle uyumlu.

## 2. Sayılar değişmedi mi

- Kod değişmedi. tools/uzman_uyum.py (15:15:42), tools/uzman_uyum_calistir.py (15:16:45) ve tests/test_uzman_uyum.py (15:15:33) dosyalarının değişiklik zamanı, önceki değerlendirmeden (15:22) önce. YZ çıktı dosyaları da 15:14'ten beri değişmedi.
- Yeniden üretim: `.venv/Scripts/python.exe tools/uzman_uyum_calistir.py <scratchpad>/yeniden2.md` çalıştırıldı. Çıktı, önceki turda ürettiğim yeniden.md ile `cmp` karşılaştırmasında AYNI çıktı. Üretilen tablolardaki ondalık nokta virgüle, "-" de "−" işaretine çevrildi. Ardından 23 tablo satırı (Tablo 1–3, 25 konum satırı, ortak 16 satırı) rapordaki satırlarla karşılaştırıldı: eksik veya farklı satır 0. Yani dönüşümde yanlış kopyalanmış rakam yok.
- Bağımsız betik (scipy, tools/ kodu kullanılmadı) aynı sonuçları verdi. Bildirilen ve bağımsız hesaplanan değerler:

  | ölçü | bildirilen | bağımsız |
  |---|---|---|
  | YZ–sistem | −0,174 / 0,224 / −0,108 | −0,174026 / 0,224060 / −0,107792 |
  | YZ–nüfus | 0,138 / 0,635 / 0,449 | 0,137662 / 0,634586 / 0,449351 |
  | sistem–nüfus (alt kümeler) | 0,184 / 0,355 / 0,177 | 0,184416 / 0,354887 / 0,176623 |
  | sistem–nüfus (25 konum) | 0,033 | 0,033077 |
  | ikili YZ uyumu | 0,581 / 0,695 / 0,903 | 0,581011 / 0,694530 / 0,902993 |
  | kısmi Spearman | −0,205 / −0,002 / −0,213 | −0,2048 / −0,0016 / −0,2128 |
  | üç uzmanın ortak konumu | 16 | 16 |
  | Tablo 3 katman ortalamaları (9 satır) | aynı | aynı |

- Biçim taraması: Metinde nokta ondalıklı sayı ya da ASCII eksili sayı kalmadı. Tek istisna Doğrulama satır 81'deki "[-1, 1]" aralık gösterimi. Bu bir sonuç sayısı değil.

## 3. Yasak içerik

- `grep "891e"`: eşleşme yok, yani harf→h3 eşleşmesi yok.
- Harf bazında sistem sırası ya da skoru yok, sistem sırası listesi de yok. Sistem bilgisi yalnızca toplu olarak veriliyor: Tablo 3'teki katman ortalamaları ve "~1–7000" aralığı.
- Doğrulama bölümündeki "Tanımıyorum" harf listeleri (G, J, L, P / A, B, L, P, S / B, F, K, L) kabul edilebilir. Bu listeler YZ çıktı dosyalarının kendi içeriğidir ve zaten o dosyalarda açıkça yazılıdır. Anahtardan hiçbir bilgi taşımıyorlar: sistem sırası, skor ya da katman içermiyorlar. Hangi konumların hesaba girdiğini göstererek yeniden üretilebilirliğe katkı sağlıyorlar.
- Ciro, satış ya da siyasi veri yok. `grep "ciro|satış|siyas|seçim|parti"` yalnızca satır 102'deki "Ciro/satış verisi yok, tahmini yapılmadı" ifadesini buldu. Sıralama iddiası yok; raporda yalnızca uyum ölçüleri var.
- reports/uzman-anahtar.md .gitignore'da (`git check-ignore`: .gitignore:8). data/firma/ boş.

## 4. Etiket, uyarı, testler

- Satır 1 "YZ uzman paneli", satır 3 "insan uzman doğrulaması değildir", satır 7 ve 9 etiket. Hepsi yerinde.
- `.venv/Scripts/python.exe -m pytest -q`: 174 passed in 26.84s.
- Satır 110–116'da "Düzeltme 1" bölümü var. Neyin değiştiğini doğru anlatıyor.

## Engelleyici olmayan notlar (rapor taslağına taşınırsa düzeltilmeli)

1. Metindeki 2 basamaklı değerlerde çift yuvarlama var. Değerler önce 3 basamağa, sonra 2 basamağa yuvarlanmış: danışman–plancı ikili uyumu 0,70 yazılmış, gerçek değer 0,6945 (2 basamakta 0,69). Saha müdürü YZ–nüfus 0,64 yazılmış, gerçek değer 0,6346 (0,63). Saha müdürü alt kümesinde sistem–nüfus 0,36 yazılmış, gerçek değer 0,3549 (0,35). Bu farklar 0,005'ten küçük. Tablodaki 3 basamaklı değerlerle tutarlılar ve yorumu değiştirmiyorlar. Yine de tools/rapor_sayi_kontrol.py ile denetlenecek bir metne taşınırsa 0,69 / 0,63 / 0,35 yazılmalı.
2. Sınırlılıklar satır 100'deki "Uzmanların kendi beyanları da nüfus izini doğruluyor" cümlesi biraz genel. Nüfus gölgeli haritayı açıkça anan yalnızca şehir plancısı. Diğer ikisi "haritalara" ya da "iki harita"ya dayandığını söylüyor. Bu cümle önceki sürümde de vardı, yeni bir iddia değil.
3. Satır 7'deki "degerlendirici denetimi bekleniyor" ifadesi bu kararla güncellenebilir.

## Kullanıcıya bakılacaklar

1. Paket haritalarındaki 10 dk yürüme nüfusu gölgelemesi, insan uzmanlara verilecek pakette de kalsın mı? Kalırsa insan uzman sonucu da aynı sızıntıyı taşır. Kısmi Spearman, saha müdüründeki 0,22'lik uyumun nüfus yoluyla açıklanabildiğini gösteriyor.
2. YZ paneli herhangi bir yerde anılırsa açıkça şu yazılmalı: üç YZ aynı modelden geliyor, birbirleriyle yüksek uyumlu (0,58–0,90) ve sistemle anlamlı bir uyum göstermedi. Bu, sistemin geçerliliği hakkında kanıt da çürütme de değildir.
3. Madde (3) için kaynak, saha müdürü ajanının yöneticiye verdiği teslim mesajı. Değerlendirici bu mesajı göremez, yalnızca yöneticinin beyanını kabul etti. İsterseniz bu mesajı gözle teyit edin.
