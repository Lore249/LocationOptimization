Karar: KABUL

# Değerlendirme: README.md yeniden yazımı

İlk satır son karardır (en alttaki "Ek: karar 67"). Bu satırdan Tur 2 başlığına kadar olan metin Tur 1 kaydıdır; Tur 1 kararı RED idi.

Tarih: 2026-12-26. HEAD a63cbf0; denetlenen: commit edilmemiş `README.md`. Bu iş için ayrı görev dosyası yok; ölçütler yöneticinin mesajından alındı.

**Neden RED:** README'nin çoğu kaynaklarla uyuşuyor, ama üç yerde okuyucuya eksik ya da yanlış bilgi veriyor. Üçü de birer cümlelik düzeltmedir.

## Düzeltilecekler

1. **Satır 13, gizlilik cümlesi eksik.** "Harita zemini internetten (OpenStreetMap) yüklenir" diyor. Harita bileşenine 9 dış adres daha veriliyor: CSS ve JavaScript dosyaları cdn.jsdelivr.net, cdnjs.cloudflare.com ve code.jquery.com üzerinde. "Uydu görünümünde bak" bağlantısı da bölgenin koordinatıyla Google Haritalar'ı açıyor.
   Öneri metin: "Harita zemini (OpenStreetMap) ve harita kitaplıkları internetten yüklenir; uydu bağlantısına tıklanırsa bölgenin koordinatı Google Haritalar'da açılır."
2. **Satır 27, bileşen anlatımı yanlış.** "Her iş türü için ... rakipler" diyor. Rakip bileşeni yalnızca Market ve Spor salonunda var; Kafe/Restoran, Ofis ve Yazılım ofisinde yok, uygulama da rakip sorusunu bu üçünde sormuyor. Her profilde bulunan gece ışığı ise anılmamış.
   Öneri metin: "Her iş türü için yürüme mesafesindeki nüfus, gece ışığı ve iş türüne göre seçilen mekân sayıları ağırlıklarla toplanır; çevredeki rakip sayısı yalnızca market ve spor salonunda hesaba katılır." Satır 8'e de "(market ve spor salonunda)" eklensin.
3. **Satır 89-96, ilçe sınırı kaynağı yok.** Uygulama ilçe sınırlarını HDX COD-AB'den alıyor ve kendi atıflarında gösteriyor. README listesinde ve `ATTRIBUTION.md`'de bu kaynak geçmiyor; bu yüzden satır 96'daki "Tam atıflar" ifadesi bu kaynak için doğru değil.
   Düzeltme: README'ye "İlçe sınırları: HDX COD-AB (OCHA; lisansı belirsiz, ayrıntı `data/KUNYE.md`)" satırı ve `ATTRIBUTION.md`'ye aynı kaynağın bölümü eklensin.

## Doğrulananlar

| Konu | Sonuç |
|---|---|
| Etiketler, 2.600 ve 3.281 bölge, gizli iki seçim | Aynı (`reports/degerlendirme-kapi6-2.md` bölüm 1 ve 4) |
| Hücre 0,1 km², bölge 0,8 km² | Doğru: İstanbul ve Sakarya'da 0,117 ve 0,81-0,82 km² |
| 1.000 deneme; "önceden konan" 0,4 eşiği | Doğru: eşik dosyası 2026-12-10, ilk sonuç 2026-12-16 tarihli commit'te |
| Spor salonu sınamaya girmedi; Sakarya sınanmadı | Doğru |
| Yerleşim modeli | Doğru: nüfusla farkın aralığı -0,006 ile 0,016, sıfırı içeriyor |
| Python 3.15, Mac ve Windows cümlesi | Doğru. Tam takım a375350'de 1412/1412 geçti; o günden beri `app/`, `tools/`, `tests/` ve `config/` değişmedi |
| Depoda olmayan klasörler, klasör tablosu, 10 bağlantı | Doğru; bağlantıların hepsi izlenen dosyalara gidiyor |
| WorldPop, Overture, VIIRS, İBB lisans ve atıfları | `ATTRIBUTION.md` ile uyumlu |
| Yasak ifade, ciro tahmini, siyasi veri, işletme adı, kişisel bilgi, yerel yol | Yok; ad taraması TEMİZ |

**"Yalnızca depoyu indirince" cümlesi doğru.** `git clone` ile kendi kopyamı aldım: 1405 test toplandı; 1146 geçti, 8 kaldı, 251 atlandı. Yöneticinin sayılarıyla aynı.
- Kalan 8 testin 8'inin nedeni eksik dosya: `test_yerlesim_pozitif` 6, `test_endeks` 1, `test_sehir` 1.
- `test_sehir` testi, yol adlarını geçtikten sonra WorldPop dosyasının var olmasını istiyor; yani nedeni gerçekten eksik dosya.
- Veri olmadığı için 7 test hiç toplanmıyor (1412 yerine 1405).
- Uygulama bu kopyada "hazır verileri bulunamadı" diyor ve sonuç göstermiyor.

Belgeleri okuyan 5 test dosyasında 364 test geçti, kalan yok.

## Öneriler (engel değil)
- **İstanbul'un tamamı kapsanmıyor.** Silivri hiç yok; Çatalca'nın %12'si, Şile'nin %29'u kapsanıyor. "Bilinen sınırlar"a bir cümle eklenebilir.
- **Satır 5, İngilizce özet:** beş iş türünün Sakarya'da ikisinin gösterilmediği yazılabilir.
- **Eski README'den kalkan bilgi:** ham veriyi indiren araçlar (`nufus_cek.py`, `poi_cek.py`, `viirs_cek.py`) ve gece ışığı için gereken Earth Engine hesabı ile `EE_PROJECT` ayarı. Satır 77'ye bir cümleyle eklenebilir; bu, kurulum rehberi sayılmaz.
- **Satır 87:** "8'i" sayısı testler değiştikçe eskir; "birkaçı" daha dayanıklıdır.
- **Satır 92:** gece ışığının lisansı `ATTRIBUTION.md`'de "doğrulanmadı" diye kayıtlı; kısaca belirtilebilir.

## Sınırlar
Dış adresler, uygulamanın harita bileşenine verdiği listeden okundu; tarayıcının ağ trafiği izlenmedi. Windows'ta deneme yapılmadı.

Başka dosya değişmedi; 8501'e dokunulmadı, `data/uygulama/kullanim/` boş. Geçici dosyalar: `gecici/degerlendirme-readme/` (`klon/`, `log/`, `t.sh`, `test_*.txt`).

## Kullanıcıya bakılacaklar
1. Tanıtım, aracı ilk kez gören birine açık geliyor mu?
2. İlçe sınırı verisinin lisansı belirsiz; herkese açık depoda böyle belirtilmesi yeterli mi?

## Tur 2 (2026-12-26)

| Dosya | Karar |
|---|---|
| `README.md` | **KABUL** |
| `ATTRIBUTION.md` | **KABUL** |

**Üç engelleyen bulgu giderildi.** Satır numaraları son hâle göredir.
1. Gizlilik (satır 13): harita kitaplıkları ve Google Haritalar yazılmış.
2. Bileşenler (satır 8 ve 27): rakip yalnızca market ve spor salonunda; gece ışığı eklenmiş.
3. İlçe sınırı kaynağı (satır 94): veri seti, kaynak, yayıncı, sürüm ve belirsiz lisans yazılmış; uygulamanın atfı ve `data/KUNYE.md` ile aynı.

Beş öneri de uygulanmış. Yeni cümleler kaynaklarla uyuşuyor: Çatalca %12, Şile %29, Silivri yok; Sakarya'da iki iş türü gösterilmiyor; `EE_PROJECT` yalnızca `viirs_cek.py` için gerekiyor.

**README, `ATTRIBUTION.md` değişikliği olmadan da doğru ve yeterli.** İlçe sınırı satırı atfı ve lisans durumunu kendi içinde taşıyor ve depoda bulunan `data/KUNYE.md`'ye bağlanıyor. Satır 98 artık "diğer kaynakların tam atıfları" diyor. İki dosya bu yüzden ayrı commit'lerde ve ayrı zamanlarda gönderilebilir.

**`ATTRIBUTION.md`:** yeni bölüm künyeyle ve uygulamanın atfıyla aynı. Ham sınır dosyasının depoda olmadığı doğru; `data/` altında izlenen tek dosya `KUNYE.md`.

**Numarasız başlık testi etkisizleştirmiyor.** `test_kaynak_satiri_gorunur_genisletici_disinda_ve_atiflarla_uyumlu` yalnızca numaralı bölümleri sayar ve dört kaynağı ekrandaki kaynak satırıyla karşılaştırır; bu denetim aynen sürüyor. Ancak yeni bölüm bu testin dışında kalıyor: ilçe sınırı atfı silinirse bu test uyarmaz. Sentinel-2 bölümü de aynı biçimde numarasızdır.

**Testler:** belgeleri okuyan aynı 5 dosyada 364 test geçti, kalan yok. Ad taraması TEMİZ. Geçici dosyalar: `gecici/degerlendirme-readme/tur2_test_*.txt`.

**Öneriler (engel değil)**
- README satır 78: "Ham veriyi ... indirir" cümlesi "Nüfus, mekân ve gece ışığı verisini ... indirir" diye daraltılabilir. İlçe sınırı dosyasını bu üç araç indirmiyor.
- İlçe sınırı atfının `ATTRIBUTION.md`'de bulunduğunu denetleyen kısa bir test ileride eklenebilir.

## Ek: karar 67 (2026-12-26)

**Karar: KABUL** (`README.md` ve `tasks/kararlar-faz5.md`). HEAD 008822e üzerindeki commit edilmemiş değişiklik denetlendi. Soru ve yanıt yöneticinin ilettiği metinden alındı.

- **Karar 67 kullanıcının yanıtını aşmıyor.** Yanıt "tamamen kapat, README'yi düzelt ve gönder" idi. Kapatma, "yapılmadı" yazılması ve paketlerin dosyalarda durması, yanıtlanan sorudaki öneride vardı. Alıntı ("tamamen kapat") aynen.
- **Yapay zekâ paneli** iki dosyada da insan uzman değerlendirmesinin yerine konmuyor.
- **README'de çelişki kalmadı:** Faz 4 satırı ve panel paragrafı aynı şeyi söylüyor; "beklenmektedir" ve "proje sonunda" ifadeleri kalktı.
- **Eski belgeler:** `reports/rapor-taslak.md` ve `reports/uzman-yz-uyum.md` hâlâ değerlendirmenin proje sonunda yapılacağını yazıyor. Karar 67 yalnızca "beklenmektedir" ifadelerini anıyor, ama kapsadığı açık. Form paketleri depoda duruyor.
- **Veri indirme cümlesi** (satır 78) üç aracın gerçekten indirdiği veriyle sınırlandı.
- Bağlantıların hepsi geçerli; yasak ifade yok. Belgeleri okuyan 5 test dosyasında 364 test geçti, kalan yok; ad taraması TEMİZ.

Öneri (engel değil): karar 67'ye kullanıcıya sorulan soru da eklenebilir; o zaman paketlerin neden silinmediği kayıttan anlaşılır. Geçici dosyalar: `gecici/degerlendirme-readme/k67_test_*.txt`.
