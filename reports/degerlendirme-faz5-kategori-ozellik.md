Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.3a, kategori özellikleri ve aday kümesi (İstanbul)

Değerlendirici: degerlendirici (bağımsız). Tarih: 2026-12-08.
Denetlenen: `tasks/faz5-kategori-ozellik.md` (bağlayıcı), `reports/hesaplama-faz5-kategori-ozellik.md`, `tools/kategori_ozellik.py`, `tools/kategori_ozellik_calistir.py`, `tests/test_kategori_ozellik.py`, `features/kategori_10dk_istanbul.parquet` (git dışı), `models/profiller/*.json`, `tasks/kararlar-faz5.md` (karar 16, 21, 24).
Yöntem: ajanın kendi sağlama kodunu kullanmadan, proje dışı geçici klasördeki kendi betiklerimle yeniden hesap. Hiçbir proje dosyası değiştirilmedi; yalnızca bu rapor yazıldı. Ağ çağrısı yok; `data/firma/` ve uzman anahtarları açılmadı.

## Kontrol tablosu

| # | Ölçüt | Rapor | Benim değerim (kanıt) | Sonuç |
|---|---|---|---|---|
| 1 | pytest | 278 geçti | `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` sonucu `278 passed in 29.42s` | Uygun |
| 2 | Eşik | 615,4 m | `tools/izokron.yurume_esigi_m(10)` = 615.3846... m (10 x 80 / 1,3) | Uygun |
| 3 | Çıktı dosyası var, boş değil | 40.132 x 17 | `features/kategori_10dk_istanbul.parquet` 1.197.633 bayt; (40132, 17); `h3` benzersiz ve `h3_istanbul` ile aynı sırada | Uygun |
| 4 | "uretilecek" bileşen sayısı / sütun | 12 sütun, 9 küme | Profil JSON'larında "uretilecek": kafe_restoran 4, ticari_ofis 3, yazilim_ofisi 5 = 12; market 0. Parquet'te 12 `kat10_*` sütunu, adları `kat10_<is_turu>_<bilesen_ad>` kuralına uygun; benzersiz küme 9 | Uygun |
| 5 | Kümeler JSON'dan mı okunuyor | Evet | `profil_kumeleri()` `models/profiller/*.json` dosyalarını okur, `veri_durumu == "uretilecek"` süzer, `kume_ayikla()` `tanim` metninden düzenli ifadeyle (`taxonomy.primary ∈ [...]` ve `= x`) çıkarır. Kodda sabit kategori listesi yok; test `test_gercek_profiller_tum_uretilecek_bilesenler` gerçek profillerle eşleşmeyi denetler | Uygun |
| 6 | Kaynak POI: ofis+okul | 4.796 | 4.796 | Uygun |
| 7 | Kaynak POI: ulaşım | 622 | 622 | Uygun |
| 8 | Kaynak POI: çekim noktaları | 5.434 | 5.434 | Uygun |
| 9 | Kaynak POI: kafe kümelenme | 35.562 | 35.562 | Uygun |
| 10 | Kaynak POI: ofis | 1.809 | 1.809 | Uygun |
| 11 | Kaynak POI: okul+üniversite | 2.987 | 2.987 | Uygun |
| 12 | Kaynak POI: yazılım sektörü | 3.094 | 3.094 | Uygun |
| 13 | Kaynak POI: üniversite | 1.855 | 1.855 | Uygun |
| 14 | Kaynak POI: kafe+ortak çalışma | 16.584 | 16.584 | Uygun |
| 15 | POI toplamı / taxonomy boş | 432.226 / 14.048 | 432.226 / 14.048 (pyarrow + shapely ile WKB okuma, geopandas kullanılmadan) | Uygun |
| 16 | Tüm hücrelerde yeniden sayım (BallTree haversine, query_radius count_only, r = 615,38 m / 6.371.008,8 m) | 0/1.200 (100 hücre örneği) | **12 sütunun tamamı, 40.132 hücrenin tamamı: uyumsuz 0** (toplamlar: 48.839; 6.342 x3; 55.502; 363.051; 18.437 x2; 30.402; 31.716; 18.856; 169.194) | Uygun |
| 17 | İkinci bağımsız yöntem (tam kaba kuvvet numpy haversine, tüm hücreler) | 20 hücre x 9 küme, 0 | ulaşım, yazılım sektörü, üniversite: 40.132 hücrede uyumsuz 0. Eşiğe 1 cm'den yakın çift sayısı 0 / 1 / 2 (sınır hassasiyeti ihmal edilebilir) | Uygun |
| 18 | Sütun istatistikleri (toplam, sıfır oranı, min, ort., maks) | Rapordaki tablo | 12 sütunun hepsi rapordaki değerlerle aynı (ör. kümelesme 363.051 / 0,678 / 0 / 9,046 / 873) | Uygun |
| 19 | aday_f5 | 18.071 | Kendi kuralımla (`ilcesiz == False` ve (`nufus > 0` veya `poi_toplam > 0`)): 18.071; parquet ile hücre bazında uyumsuz 0 | Uygun |
| 20 | Faz 2 aday | 19.405 | `nufus > 0`: 19.405; `features/h3_ozellikler_istanbul.parquet` `aday` sütunu da 19.405 ve `nufus > 0` ile uyumsuz 0 | Uygun |
| 21 | Çapraz tablo | 17.823 / 248 / 1.582 / 20.479 | 17.823 / 248 / 1.582 / 20.479 | Uygun |
| 22 | Girenler / çıkanlar | 248 hücre, 309 POI; 1.582 hücre hepsi ilçesiz, nüfus 471.958 | 248, 309; 1.582 hepsi ilçesiz, nüfus 471.957,6; ilçe dağılımı pcode düzeyinde aynı (Sarıyer TUR034030 = 40, Arnavutköy TUR034002 = 38, ... Küçükçekmece TUR034026 = 1; adlar `ilce_kapsam_istanbul.csv` ile eşleşiyor) | Uygun |
| 23 | adm2_pcode NaN = ilçesiz | 15.087 | 15.087 = 15.087; `adm2_pcode` girdiyle hücre bazında aynı | Uygun |
| 24 | Karar 16/21/24 uygunluğu | Uygun | Sayımda tüm 40.132 hücre ve tüm POI'ler kullanılıyor (il dışı dahil, karar 21); aday kuralı karar 24 metniyle aynı; en yakın ilçeye atama yok (karar 16) | Uygun |
| 25 | Mevcut dosyalar değişmedi | Değiştirilmedi | `git status`: izlenen dosyada değişiklik yok (yalnızca yeni, izlenmeyen 5 dosya). `data/islenmis/h3_istanbul.parquet` 2026-11-28; `hucre_ilce_istanbul.parquet` 10:28 (5.2b ürünü, kategori çalıştırmasından önce); `features/*_istanbul.parquet` 10:16; yeni çıktı 10:45. Çalıştırıcı kodu yalnızca `kategori_10dk_<sehir>.parquet` ve özet JSON yazar | Uygun |
| 26 | Şehir parametresi (kural 12) | `--sehir` zorunlu | `sh.arg_ekle`, yollar `tools/sehir.py`'den; şehre özel sabit yol yok | Uygun |
| 27 | Rapor yasakları | Yok | Raporda mutlak yerel yol yok; "ciro" yalnızca "ciro veya satış tahmini yoktur" cümlesinde geçiyor; siyasi veri yok; OSM yok; sıralama iddiası yok (adım sıralama üretmiyor) | Uygun |

## Bulgular

1. Tüm kritik sayılar bağımsız olarak yeniden üretildi; ajanın rapordaki 100 hücrelik örnek denetimi yerine 12 sütunun tamamı 40.132 hücrede iki ayrı yöntemle tutuyor. Uyumsuzluk yok.
2. Kümeler gerçekten JSON'dan okunuyor; tekil küme anahtarı sıralı demet olduğundan aynı kümenin farklı sırada yazılması bir kez sayılıyor (test var). Aynı profilde aynı sütun adı çakışması hata veriyor.
3. Küçük not (engelleyici değil): ajanın kendi "bağımsız" denetimi `yaricap_toplami` ile aynı kütüphaneyi (sklearn BallTree haversine) kullanıyor; bu yüzden tam bağımsız sayılmaz. Kaba kuvvet ek denetimi ve benim tüm hücre kaba kuvvet sayımım bu açığı kapatıyor.
4. Küçük not: sağlamadaki "kuramsal 11,3" değeri sabit kodlanmış yaklaşık hücre alanına (0,1053 km2) dayanıyor; raporda "yalnızca gözlem" olarak etiketlenmiş, sonuç doğurmuyor.
5. Rapordaki "Bilinmeyenler" yeterli: kalibre edilmemiş hız ve katsayı, kuş uçuşu, 14.048 taxonomy boş POI, Overture ofis/yazılım kapsamının doğrulanmadığı, form uygulanmadığı, kendi hücre sızıntısı ve özdeş sütunlar yazılmış. Ek olarak aşağıdaki 5.3b risk notu yazılmalı.

## 5.3b için risk notu (engelleyici değil; 5.3b görev dosyasında ele alınmalı)

- **Özdeş sütunlar:** üç ulaşım sütunu ve iki ofis sütunu özdeş; ayrıca `kat10_kafe_restoran_ofis_okul_yogunlugu` = `kat10_ticari_ofis_ofis_yogunlugu` + `kat10_ticari_ofis_okul_universite` (40.132 hücrede tam eşitlik doğrulandı). Özdeşlik profiller ARASINDA; tek bir profilin içinde aynı bilgi iki kez yok, bu yüzden profil başına endekste çift ağırlık sorunu oluşmaz. Risk, sütunlar tek bir modelde (ör. ortak yerleşim modeli veya türler arası karşılaştırma) birlikte kullanılırsa doğar: tam doğrusal bağımlılık. Yazılım profilinde `diger_ofisler` ile `kafe_ortak_calisma` aynı kategoriyi (coworking_space) paylaşır; bu kısmi örtüşme 5.3b'de not edilmeli.
- **Kendi hücre sızıntısı:** sayımlar hücrenin kendi POI'lerini içeriyor. 5.3b'de vekil yerleşim etiketi aynı kategoriden üretilirse (ör. hücrede kafe/restoran var -> `kumelesme`; hücrede yazılım şirketi var -> `sektor_kumesi`) etiket POI'si özelliğin içinde sayılır; bu doğrudan sızıntıdır ve doğrulama başarısını şişirir. 5.3b'de bu sütunlar etiketle birlikte kullanılırken kendi hücre (veya etiket POI'sinin kendisi) çıkarılmalı ya da halka (komşu hücreler) sayımı kullanılmalı; bu bir ablasyonla raporlanmalı.
- **Aday kuralı ile etiket ilişkisi:** `aday_f5` "POI > 0" içerdiğinden POI'ye dayalı etiketin pozitif hücreleri otomatik olarak aday olur; nüfussuz hücrelerde negatifler yalnızca POI'si olan hücrelerden gelir. Vekil doğrulamada bu seçim etkisi sınırlılık olarak yazılmalı.

## Kullanıcıya bakılacaklar
1. Aday kuralı "POI > 0": tek POI'li (çoğu kuzey ilçelerde, 248 hücre) nüfussuz hücreler aday oldu; bunun istenen davranış olup olmadığına haritada göz atın (Sarıyer 40, Arnavutköy 38, Eyüpsultan 32).
2. 5.3b görev dosyasında kendi hücre sızıntısının ve profiller arası özdeş sütunların nasıl ele alınacağının açıkça yazıldığını kontrol edin.
3. Ofis ve yazılım kategorilerinin Overture'daki kapsamı doğrulanmadı; birkaç bilinen iş bölgesinde (ör. Maslak, Levent) sayıların makul görünüp görünmediğine bakın.
