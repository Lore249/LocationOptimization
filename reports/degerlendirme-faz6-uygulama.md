Karar: KABUL (Tur 2, 2026-12-22; Tur 1 kararı RED idi, aşağıda)

# Değerlendirme: Faz 6.2 yerel uygulama (İstanbul, dört iş türü)

Tarih: 2026-12-21. Görev: `tasks/faz6-uygulama.md`. Denetlenen: `app/`, `tests/test_sorgu.py`, `tests/test_uygulama_metin.py`, `requirements.txt`, `.streamlit/config.toml`, `reports/uygulama-ornekleri.md` (commit edilmemiş).

Tek zorunlu düzeltme var: üç iş türünde "Ağırlıklar" bölümü bir etkenin yönünü ters yazıyor. Sıralama, sayılar, etiket, kapsam ve dışa aktarım doğru bulundu.

## Zorunlu düzeltme

1. **Kümeleşme bileşeninin yönü ekranda ters yazılıyor.** `app/uygulama.py`, "Ağırlıklar" bölümü: `yon = "yüksek olması..." if a["isaret"] == "+" else "düşük olması skoru artırır"`. İşaretin üçüncü değeri `kumelesme` "düşük" koluna düşüyor. Ekranda görülen:
   - Kafe-restoran: "çevredeki kafe ve restoran kümelenmesi: 0,25 (düşük olması skoru artırır)"
   - Ticari ofis: "çevredeki ofis ve ortak çalışma alanı yoğunluğu: 0,30 (düşük olması skoru artırır)"
   - Yazılım ofisi: "yazılım ve bilişim şirketi kümelenmesi: 0,25 (düşük olması skoru artırır)"

   Profil bunun tersini söylüyor: sayım eşiğe kadar skoru artırır, sonra artış durur ve düşmez (`models/profiller/kafe_restoran.json`, karar 28). Aynı ekrandaki kart da "yüksek olması skoru artırır" yazıyor; ekran kendisiyle çelişiyor. Üç iş türünün her birinde en yüksek ağırlıklı (ya da eşit en yüksek) etken etkileniyor.
   - Düzeltme: yön `tools/bolge_birlestir.py` içindeki `YON_AD` sözlüğünden okunsun; tanınmayan işaret açık hata versin.
   - Test: dört iş türünde ekrandaki her ağırlık satırının yönü `YON_AD` ile karşılaştırılsın. Mevcut 981 test bu hatayı yakalamadı.

## Kontrol sonuçları

| Madde | Sonuç | Kanıt |
|---|---|---|
| Üç madde her sonuç ekranında | Geçti | AppTest: dört iş türü, Şile, Esenyurt+Pendik düşük tolerans; hepsinde 3 kart, aralık, kapsam, etiket |
| Biri eksikse sonuç yok | Geçti | Kapsam, aralık ve etiket ayrı ayrı bozuldu: üçünde de "Sonuç gösterilemiyor", 0 kart, 0 indirme düğmesi |
| Boş ve hatalı durum | Geçti | Market, Beyoğlu, düşük tolerans: 13 bölgenin 13'ü elendi, açık mesaj, kart yok. Silivri listede yok |
| Kısmi kapsam | Geçti | 6 kısmi ilçenin tamamında, dört iş türünde, her kartta oranlı uyarı (ör. Şile %29,5) |
| Etiket dosyadan | Geçti | Geçici kökte dosya değiştirildi: Market Orta ve Sınırlı, Kafe Zayıf oldu; tanınmayan değer ve eksik dosya hata verdi; anahtar yoksa "Henüz sınanmadı" |
| Market daha zayıf görünüyor (karar 52) | Geçti | Market Zayıf, kırmızı kutu; diğer üçü Sınırlı, turuncu kutu |
| Yaya akışı değeri ve "geçmedi" | Geçti | 0,0797 / 0,3926 / 0,3642 / 0,3524; dördünde de "geçmedi" yazıyor |
| Karar 51 ve 39 notları, kira ve bütçe, atıflar, rakip notu | Geçti | Karar 51 notu karar dosyasıyla aynı (test); WorldPop, Overture, VIIRS, OSM, İBB atıfları var |
| "Varsayılan ağırlıklar" etiketi | Geçti | Dört iş türünde var; bölümün içeriği hatalı (zorunlu düzeltme 1) |
| Yasak kökler, ciro, siyasi veri, kira tahmini | Geçti | Ekran, CSV, KML ve harita HTML'inde bulgu yok; örnek raporu ilgili test tarıyor |
| CSV ve KML | Geçti | 5 sorgu: KML ayrıştırılıyor, 3 kapalı çokgen; CSV okunuyor; notlar ikisinde aynı; Türkçe karakterler doğru; koordinatlar 28,55-29,44 D ve 41,00-41,20 K |
| Hesap yok, firma verisi yok | Geçti | Yalnızca hazır katman ve sonuç dosyaları okunuyor; süzgeçli yeniden sıralama 6.1 aracının `sorgu` fonksiyonunda |
| Korunan dosyalar | Geçti | `git diff HEAD` boş; iki `--dogrula` TAMAM (14 ve 3 dosya) |
| `requirements.txt` | Geçti | `pip freeze` ile aynı; `pip check` temiz; yerel yol yok |
| Mevcut paketler değişmedi | Geçti | 2026-12-19 tarihli 16 paket kaydının tamamı yeni web paketleri; eski paket kayıtlarının tarihi daha önce |
| Yalnızca bu bilgisayar | Geçti (koşullu) | Kendi başlattığım sunucu yalnızca 127.0.0.1'de dinledi, kullanım istatistiği kapalı; sunucuyu kapattım. Koşul: öneri 1 |
| pytest ve ad taraması | Geçti | 981 geçti; ad taraması TEMİZ |

## Sayıların bağımsız kontrolü

Üç örneği katman ve deneme dosyalarından kendi kodumla hesapladım (`sorgu` fonksiyonu kullanılmadı); hepsi raporla aynı. Örnek rapordaki kart, kapsam ve etiket metinleri de ekran verisiyle birebir aynı.

| Örnek | Sonuç |
|---|---|
| Market, İstanbul | Güngören 1 (1-2), Güngören 2 (2-3), Küçükçekmece 3 (3-6) |
| Kafe-restoran, Şile | 99 bölge; şehir sıraları 1.146 (1.123-1.177), 1.459 (1.445-1.477), 1.469 (1.410-1.534) |
| Market, Esenyurt ve Pendik, düşük tolerans | 196 bölgeden 71 elendi, 125 kaldı; ilk üç Esenyurt; şehir sıraları 7 (1-47), 52 (36-72), 66 (32-124) |

Aralıklar yalnızca ağırlık belirsizliğini gösterir. Market bölge skorları hücre endeksinden de yeniden hesaplandı; en büyük fark 1e-13'ün altında.

"Şehir sırası 7, aralık 1-47" ekranda açık: satır "Şehir genelinde sıra 7 (2.600 bölge içinde; ağırlıklar değişince 1-47)" diyor, süzgeç içi sıra (1, aralık 1-1) ayrı satırda.

## Öneriler (zorunlu değil)

1. **Çalıştırma klasörü:** `.streamlit/config.toml` yalnızca proje kökünden çalıştırınca okunuyor. Başka klasörde `streamlit config show` adresi boş, kullanım istatistiğini açık gösterdi; ajanın ayarsız ilk denemesinde de sunucu bütün ağ arayüzlerini dinlemiş. Çalıştırma talimatına "proje kökünden" yazılsın ya da adres uygulamada denetlensin.
2. **Endeks yüzde sanılabilir:** "Bölge endeksi: 99,8 (0-100, göreli)" satırına "yüzde ya da başarı puanı değildir" eklenebilir.
3. **Teknik sözcükler:** "Huff", "Spearman", "aday hücre", "temel çizgi", "seed" ve dosya özeti sade kullanıcıya bir şey söylemiyor. Kısa açıklama eklenebilir ya da teknik satırlar açılır bölüme alınabilir.
4. **"Neden önerildi" altında düşük düzey:** Şile 2. ve 3. kartta "düşük düzeyde (yüksek olması skoru artırır)" yazıyor; neden gibi okunmuyor. Kısa bir açıklama yararlı olur.
5. **Veri sürümü:** gece ışığının yılı ve sürümü yazmıyor ("VIIRS gece ışığı").
6. **İlçe sınırı kaynağı:** HDX/OCHA sınırları ilçe adı ve kapsama için kullanılıyor, ama atıflarda ve `ATTRIBUTION.md`'de yok. Eksik bu görevden önce de vardı; künyede lisans "belirsiz" yazıyor.
7. **CSV:** süzgeçsiz sorguda `sehir_sirasi` boş, süzgeçli sorguda cümle içeriyor. Sıra, alt ve üst sınır ayrı sayı sütunları olabilir.
8. **Kullanım kaydı:** `data/uygulama/kullanim/` içinde 2 kayıt var (2026-12-19 ve 2026-12-21). Muhtemelen ajanın sunucu denemelerinden; ileriye dönük kullanımda gerçek sorgu sayılmamalı. Denetimim bu dosyayı değiştirmedi (SHA-256 önce ve sonra aynı).

## Sınırlar

- Ekran gerçek tarayıcıda gözle görülmedi; harita, renkler ve yerleşim yalnızca test aracı ve HTML üzerinden denetlendi.
- Kapı 6'nın spor salonu, Sakarya ve uydu kontrolü maddeleri bu görevin kapsamında değil.
- Geçici dosyalar: `gecici/degerlendirme-uygulama/` (`ekran.py`, `hata.py`, `kok/`, CSV ve KML denemeleri, `sunucu.txt`, `pid.txt`).

## Kullanıcıya bakılacaklar

1. Düzeltmeden sonra Kafe-restoran ekranında "Ağırlıklar" bölümünü açın: kümelenme satırı "yüksek olması skoru artırır" demeli.
2. Tarayıcıda harita ve üç kart rahat okunuyor mu; Market'in kırmızı kutusu diğerlerinin turuncusundan belirgin mi?
3. Kart metnini teknik bilgisi olmayan birine okutun: "99,8" değerini yüzde ya da başarı puanı sanıyor mu?

---

# Tur 2 (2026-12-22)

Karar: KABUL

Tur 1'deki zorunlu düzeltme yapıldı. Öneri 2-7 uygulandı. Spor salonu karar 55'e uygun biçimde eklendi. Denetlenen dosyalar commit edilmemiş hâliyle incelendi.

## Tur 1 düzeltmesi
- **Yön metni:** Yön artık `sorgu.yon_adi` ile `bolge_birlestir.YON_AD`'dan okunuyor. Tanınmayan işaret `UygulamaHatasi` veriyor (uydurma kökle denendi).
- **AppTest sonucu:** Kafe-restoran, Ticari ofis ve Yazılım ofisinin kümelenme satırları "yüksek olması skoru artırır" yazıyor. Market ve Spor salonunda yalnızca rakip sayısı "düşük olması" yazıyor; bu, profildeki eksi işarete uyuyor.
- **Yeni testler:** Ekranda bütün ağırlık satırlarını profille karşılaştırıyorlar (`tests/test_uygulama_metin.py::test_agirlik_satirlari_yonu_profildeki_isaretle_ayni` ve `tests/test_sorgu.py::test_agirlik_ve_etken_yonu_profildeki_isaretle_ayni`). Eski kodla Tur 1'de bu üç satır ters çıkmıştı.

## Önerilerin uygulanması (2-7)
- **Skor notu:** "Yüzde ya da başarı puanı değildir…" ekranda, CSV'de ve KML'de var.
- **Teknik sözcükler:** "Terimler" açılır bölümü eklendi. "Neden önerildi" satırında düzey ve yön ayrı cümle.
- **Veri sürümü:** VIIRS V2.2 (2025) ve HDX COD-AB v01 eklendi. HDX/OCHA atfında lisans künyedeki gibi "belirsiz" yazıyor.
- **CSV sütunları:** Süzgeç içi ve şehir geneli için sıra, alt, üst ve bölge sayısı ayrı sayı sütunları. Süzgeçsiz sorguda da dolu.
- **Yerel çalışma denetimi:** AppTest'te kullanım istatistiği açıkken ve adres boşken kırmızı uyarı çıktı; kart ve indirme düğmesi yok. Başlatma komutu uygulamada ve örnek raporunda yazılı.

## Spor salonu (karar 55)
- **Görünüm:** Listede beşinci sırada, Zayıf (kırmızı kutu). Metin: "Yalnızca endeks. Bu iş türünün veri tanımı kalite kontrolünde 40/50 eşiğini geçmedi (en çok 37/50)."
- **Etiketin altındaki satırlar:** "Kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı.", makullük testi cümlesi, "Yaya akışı testi: henüz sınanmadı." Karar 51 notunun yanında "Spor salonu bu teste girmedi." var.
- **Kart:** Spearman 0,939 notu ve Spearman'ın sade açıklaması var. Rakip satırı "spor salonu" diyor; market rakip notu ve BİM notu çıkmıyor.
- **Gerçek dosyada `uygun: null` sorunu yok:** Gerçek dosyayla AppTest'te ekran hatasız açıldı. `_kalite_kontrolu` null değeri üst sınır olarak (`uygun_en_cok`) okuyor.
- **Değerler dosyadan geliyor:** Geçici kökteki kopyada denendi:
  - `uygun_en_cok` 30 yapılınca metin "en çok 30/50" oldu.
  - Üst sınır eşiğe (40) ulaşınca açık hata çıktı, sonuç gösterilmedi.
  - `uygun` 35 yapılınca metin "35/50" oldu.
  - Kalite kontrolü dosyası yokken etiket "Henüz sınanmadı" oldu.
  - Spearman değeri 0,85 yapılınca "çok yakın" ifadesi düştü.
- **YAKIN_ESIK = 0,9:** Kabul edilebilir. Yalnızca hangi cümlenin seçileceğini belirliyor, düzeyi ya da sıralamayı etkilemiyor. Bugünkü değer 0,939 ve cümle kullanıcının istediğiyle aynı. Ancak bu değer ajanın koyduğu, kaynaksız bir sabit; kullanıcı kararı değil (öneri 1).
- **Bağımsız hesap (Örnek 4):** Katman ve deneme dosyalarından kendi kodumla hesapladım: eşik 3,0, 558 elendi, 2.042 kaldı.

| Sıra | İlçe | Süzgeç içi aralık | Şehir sırası |
|---|---|---|---|
| 1 | Küçükçekmece | 1-2 | 1 (1-2) |
| 2 | Zeytinburnu | 2-3 | 2 (2-3) |
| 3 | Bahçelievler | 3-5 | 4 (3-7) |

  Hepsi raporla ve ekranla aynı.

## Market metni ve örnek raporu
- Market rakip satırı "market mağazası" diyor. Karar 50 notu ekranda karar metniyle birebir aynı ("0, çevrede market olmadığı anlamına gelmez…").
- Örnek 1-3'ün sıraları, aralıkları ve sayıları Tur 1'dekiyle aynı. Değişen yalnızca metin: "market mağazası", "toplam mekân (POI) sayısı", "Spearman katsayısı".
- Örnek raporu testi 9 yerine 12 kart bekliyor. Bu doğru: 4 örnek × 3 kart. Test yasak kökleri, H3 kimliği olmadığını ve Zayıf/Sınırlı etiketlerini de aramaya devam ediyor; anlamını koruyor.

## Kontroller
- **Tam pytest:** 1018 geçti, 1 uyarı (eski, spor salonu kategori uyarısı).
- **Ad taraması:** TEMİZ. **İki `--dogrula`:** TAMAM.
- **Paketler:** `pip freeze` `requirements.txt` ile aynı. Denetlenen dosyalarda kişisel yol yok.
- **Dokunulmayan dosyalar:** `tools/market_tek.py` ve `tools/geriye_test_market_tek.py` değişmedi. Değişen `tools/bolge_birlestir.py` ve spor salonu dosyaları ayrı denetimde.
- **Kullanım kaydı:** Denemelerimde kayıt geçici köke yazıldı. Gerçek `data/uygulama/kullanim/` dosyasının SHA-256'sı Tur 1'den beri aynı.
- **Yasak kökler, ciro, siyasi veri:** Beş iş türünde ekran, CSV ve KML'de bulgu yok.

## Öneriler (zorunlu değil)
1. `YAKIN_ESIK = 0,9` karar kaydında ya da görev raporunda "ajan sabiti, kaynaksız; yalnızca cümle seçimi" diye yazılsın.
2. Yerel çalışma denetimi yalnızca sonucu gizliyor; sunucu yanlış klasörden başlatılırsa bütün ağ arayüzlerini dinlemeye devam eder. Kullanıcıya verilecek talimatta başlatma komutu ve "proje klasöründen" uyarısı açıkça yer alsın.
3. Kalite kontrolü dosyasındaki "ön etiketleri bir yapay zekâ ajanı verdi" cümlesi ekrana taşınmıyor. Vekil etiket satırı yeterli görünüyor; istenirse eklenebilir.

## Başsız testlerin kapsamı

Tarayıcıda bakılmadı. Testler Streamlit test aracı (AppTest) ve üretilen metin ya da HTML üzerinden çalışıyor.

**Kapsıyor:**
- Ekrandaki bütün metinler: kart, sıra ve aralık, kapsam uyarısı, kalite etiketi, notlar, atıflar, terimler, ağırlık satırları.
- Kutu türleri: Zayıf kırmızı (`st.error`), Sınırlı turuncu (`st.warning`).
- Hata ve boş durumlar: eksik madde, eksik ya da bozuk sonuç dosyası, kapsanmayan ilçe, boş sonuç, yerel olmayan çalışma.
- İndirme düğmelerinin varlığı; CSV ve KML içeriği.
- Harita HTML'i: altıgen sayısı ve OSM atfı.
- En iyi üç bölgenin `tools/bolge_birlestir.py` sorgusuyla eşleşmesi.
- Kullanım kaydı açma ve kapama.

**Kapsamıyor:**
- Görsel düzen: sütunlar, kartların hizası, uzun metinlerin sığması.
- Gerçek renklerin ve kırmızı ile turuncu farkının gözle ayırt edilmesi.
- OSM karolarının yüklenmesi ve haritanın doğru yere yakınlaşması (ağ gerektirir).
- Tarayıcıya özgü davranış: indirilen dosyanın açılması, Excel'in Türkçe ayarlarıyla CSV'nin sütunlara bölünmesi.
- Okunabilirlik ve sade kullanıcının metni doğru anlaması.

Geçici dosyalar (Tur 2): `gecici/degerlendirme-uygulama/tur2.py`, `kok2/`, `pytest_tur2.txt`.

## Kullanıcıya bakılacaklar (Tur 2)
1. Uygulamayı proje klasöründen `.venv/Scripts/python.exe -I -m streamlit run app/uygulama.py` ile açın. Market ve Spor salonu kırmızı, diğer üçü turuncu görünmeli.
2. Spor salonu kartında vekil etiket satırını ve "nüfus sıralamasına çok yakın (Spearman 0,939)" notunu okuyun; anlaşılır mı?
3. Haritada üç altıgen doğru ilçede mi (ör. Market: Güngören, Güngören, Küçükçekmece)? İndirilen KML'yi bir harita programında açıp aynı yerleri gösterdiğine bakın.
