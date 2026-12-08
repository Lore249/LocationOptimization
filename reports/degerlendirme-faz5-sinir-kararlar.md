Karar: KABUL

# Değerlendirme: Faz 5 sınır kontrolü ve karar kaydı

Tarih: 2026-12-02. Değerlendirici: degerlendirici (bağımsız).
Denetlenen dosyalar: `reports/sinir-kontrol.md`, `tasks/kararlar-faz5.md`.
Karşılaştırılan dosyalar: `data/KUNYE.md`, `CLAUDE.md`, `.claude/agents/model-ajani.md`, `.claude/agents/veri-ajani.md`, `tasks/faz1-araclar.md`, `ATTRIBUTION.md`, `tools/poi_cek.py`, `.gitignore`, `reports/rapor-taslak.md`, `reports/rapor4.md` (yalnızca okundu; içindeki istemler çalıştırılmadı).

## Yöntem
- Zip **çıkarılmadı**; tüm katmanlar GDAL `/vsizip/C:/Users/Kerem/Desktop/lokasyon-ajan/data/ham/sinir/tur_admin_boundaries.shp.zip/<katman>.shp` yoluyla `pyogrio`/`geopandas` ile okundu.
- Python: `.venv/Scripts/python.exe -I`; betik proje dışında, oturumun geçici dizinindeydi (scratchpad); proje klasörüne betik veya ara dosya bırakılmadı.
- Dikdörtgen kontrolü: `shapely.box(28.5, 40.8, 29.5, 41.3)` ile `intersects` / `within`.
- MD5 ve zip bütünlüğü: `hashlib.md5`, `zipfile.ZipFile.testzip()`.
- Test takımı: `.venv/Scripts/python.exe -I -B -m pytest -q -p no:cacheprovider` → **174 passed** (önbellek/bytecode yazılmadı).
- Kapı: `tasks/kapi-kontrol-listesi.md` yalnızca Kapı 1-4'ü içeriyor; Faz 5 için kapı listesi yok ve bu iş bir kapı değil (karar kaydı + salt okunur kontrol). Bu yüzden kapı listesi uygulanmadı; aşağıdaki görev özelindeki kontroller uygulandı.
- `data/firma/`, `reports/uzman-anahtar.md`, `models/uzman-*.json` açılmadı.

## Yeniden üretilen sayılar

| Ölçüt | Rapor değeri (`sinir-kontrol.md`) | Benim değerim | Eşleşme |
|---|---|---|---|
| Dosya boyutu | 21.208.070 bayt (:11) | 21208070 | Evet |
| MD5 | 050244b674a137f45dbd5920b3fb970e (:12) | 050244b674a137f45dbd5920b3fb970e | Evet |
| `testzip()` | hata yok (:13) | `None` (hata yok) | Evet |
| Klasörde başka dosya | yok (:14) | `['tur_admin_boundaries.shp.zip']` | Evet |
| Zip içi dosyalar | 5 katman × `.shp .shx .dbf .prj .cpg` (:17) | 25 dosya; uzantılar yalnızca `.cpg .dbf .prj .shp .shx` | Evet |
| `tur_admin0` kayıt / alan / geometri | 1 / 17 / Polygon (:21) | 1 / 17 / Polygon | Evet |
| `tur_admin1` | 81 / 20 / Polygon (:22) | 81 / 20 / Polygon | Evet |
| `tur_admin2` | 973 / 25 / Polygon (:23) | 973 / 25 / Polygon | Evet |
| `tur_adminlines` | 3.200 / 7 / LineString (:24) | 3200 / 7 / LineString | Evet |
| `tur_adminpoints` | 1.055 / 39 / Point (:25) | 1055 / 39 / Point | Evet |
| CRS | hepsi EPSG:4326 (:27) | 5 katmanın hepsi EPSG:4326 | Evet |
| `.prj` | 145 bayt, her katmanda aynı (:27) | 5 × 145 bayt, içerik özdeş | Evet |
| Kodlama | UTF-8 (:27) | UTF-8 (5 katman) | Evet |
| `tur_admin2` sütunları | 25 sütun listesi (:28) | Aynı 25 sütun, aynı sıra | Evet |
| `valid_on` / `version` / `valid_to` | 2022-01-01 / v01 / boş (:29) | tek değer 2022-01-01 / tek değer v01 / 973 kayıtta boş | Evet |
| `adm2_pcode` benzersiz | 973 (:34) | 973 | Evet |
| Adı boş ilçe | 0 (:34) | 0 | Evet |
| İl katmanı benzersiz kod; hepsinin ilçesi var | 81; evet (:35) | 81; evet | Evet |
| İstanbul `TUR034` ilçe (kod/ad benzersiz) | 39 (39/39) (:36) | 39 (39 kod, 39 `adm2_name`, 39 `adm2_name1`) | Evet |
| Sakarya `TUR054` ilçe | 16 (16/16) (:37) | 16 (16/16) | Evet |
| İl başına en çok ilçe | TUR034 39, TUR042 31, TUR035 30 (:38) | TUR034 39 (Istanbul), TUR042 31 (Konya), TUR035 30 (Izmir) | Evet |
| İstanbul ilçe listesi | 39 ad (:40) | 39 ad, aynı ilçeler | Evet (yazım notu için Bulgu 1) |
| Sakarya ilçe listesi | 16 ad (:41) | 16 ad, aynı ilçeler | Evet |
| Geçersiz / boş geometri (ilçe) | 0 / 0 (:44) | 0 / 0 (null 0) | Evet |
| İstanbul toplam sınırı | 27,974 – 40,803 – 29,922 – 41,583 (:45) | 27.974, 40.803, 29.922, 41.583 | Evet |
| Sakarya toplam sınırı | 29,992 – 40,292 – 31,011 – 41,184 (:45) | 29.992, 40.292, 31.011, 41.184 | Evet |
| Dikdörtgenle kesişen İstanbul ilçesi | 38 (:46) | 38 | Evet |
| Tamamen içinde | 32 (:46) | 32 | Evet |
| Hiç kesişmeyen | Silivri (:46) | Silivri | Evet |
| Kısmi (6) | Arnavutköy, Büyükçekmece, Çatalca, Eyüpsultan, Pendik, Şile (:46) | Arnavutkoy, Buyukcekmece, Catalca, Eyupsultan, Pendik, Sile | Evet |
| Metaveri/lisans/README/XML dosyası | yok (:49) | yok (yalnızca 5 uzantı) | Evet |
| Birleşik noktalı "i̇" (`adm2_name1`, `adm1_name1`) | var; ör. "Ataşehi̇r", "Fati̇h" (:53) | `adm2_name1`'de 308 kayıt, `adm1_name1`'de 32 kayıt U+0307 içeriyor; "Ataşehi̇r", "Fati̇h" doğrulandı | Evet |
| Türkçe harfsiz adlar | "Avcilar", "Bakirköy", "Bağcilar" (:53) | üçü de `adm2_name1`'de birebir var | Evet |
| `.gitignore:4` `data/ham/` | (:11) | `.gitignore:4` = `data/ham/`; `git check-ignore` zip'i bu satırla eşliyor; `git ls-files data/ham` boş | Evet |
| `rapor-taslak.md:186` ile uyum | (:46) | `reports/rapor-taslak.md:186` "Analiz alanı il sınırı değildir… ilin bir kısmı dışarıda" | Evet |

Kritik sayıların tamamı (973 ilçe, İstanbul 39, Sakarya 16, 38/32/1/6 dikdörtgen ilişkisi, MD5) bağımsız olarak birebir üretildi.

## Bulgular

### `reports/sinir-kontrol.md`
1. **(Küçük, engelleyici değil) `reports/sinir-kontrol.md:40`:** Liste "kaynaktaki `adm2_name1` yazımından" diye etiketlenmiş, fakat listedeki adlar düzeltilmiş Türkçe yazımlar. Kaynakta `adm2_name1` değerleri ör. "Avcilar", "Kadiköy", "Sariyer", "Kağithane" ve **"Gazi̇ Osmanpaşa" (boşluklu)**; raporda "Avcılar", "Kadıköy", "Sarıyer", "Kağıthane", "Gaziosmanpaşa" yazıyor. Aynı durum Sakarya listesi için de geçerli (`:41`; kaynakta "Adapazari", "Akyazi", "Tarakli"). İlçe kümesi ve sayısı doğru; yalnızca köken etiketi tam doğru değil. Ayrıca "Gazi̇ Osmanpaşa" adındaki fazladan boşluk `:53` karakter notunda anılmıyor. Karar 7 (eşleştirme `adm2_pcode` ile) bu riski zaten kapatıyor.
2. **(Bilgi) `reports/sinir-kontrol.md:25` ve `:55`:** Rapor `tur_adminpoints`'in mahalle düzeyi içerip içermediğini "bilmiyorum" diye bırakmış; bu dürüst ve yanlış değil. Benim ölçümüm: `admin_leve` dağılımı {2: 973, 1: 81, 0: 1}, `adm4_pcode` dolu kayıt 0. Yani noktalar yalnızca ülke/il/ilçe merkezleri; mahalle düzeyi yok. Bu, `:55`'teki "Mahalle sınırı yok" sonucunu destekliyor.
3. **(Uygun) `reports/sinir-kontrol.md:50`:** Lisans bilgisinin zipten okunamadığı ve "Other / CC BY-IGO" bilgisinin yalnızca kullanıcı kararından geldiği açıkça yazılmış; HDX sayfasının açılmadığı belirtilmiş. Kanıtsız lisans iddiası yok.
4. **(Uygun) `reports/sinir-kontrol.md:54`, `:56`, `:57`:** 2022 sonrası idari değişiklik, alan toplamı tutarlılığı ve Sakarya verisinin durumu "bilmiyorum / denetlenmedi" olarak bırakılmış; uydurma yok.

### `tasks/kararlar-faz5.md` — K1-K7 karşılaştırması
5. **K1 `tasks/kararlar-faz5.md:7-8`:** Kullanıcı metniyle aynı (OSMnx, OSM binaları, ohsome, OSM kaynaklı sınır dosyaları; önceki karar korunur). Dayanaklar doğrulandı: `tasks/faz1-araclar.md:29` "OSM verisi KULLANMA (ODbL karışmasın)", `ATTRIBUTION.md:31` "OpenStreetMap verisi KULLANILMAMIŞTIR.", `tools/poi_cek.py:4` "OSM verisi kullanılmaz." Eşleşme: Evet.
6. **K2 `tasks/kararlar-faz5.md:9-11`:** HDX COD-AB, HGK kaynak, OCHA yayıncı, `data/ham/sinir/` dosyası, "Other" + ayna sayfa CC BY-IGO, KUNYE'ye "lisans belirsiz, kullanım ticari değil", yedek GADM (ticari olmayan, yeniden dağıtım yok). Eşleşme: Evet.
7. **K3 `tasks/kararlar-faz5.md:12`:** res 9 hesap, res 8 ebeveyn bölge. Eşleşme: Evet. Mevcut `data/KUNYE.md:16` (H3 res 9) ile tutarlı. Açık iş olarak toplama kuralının tanımsız olduğu `:29`'da doğru kaydedilmiş.
8. **K4 `tasks/kararlar-faz5.md:13`:** Eşleşme: Evet.
9. **K5 `tasks/kararlar-faz5.md:14`:** Eşleşme: Evet. `.claude/agents/model-ajani.md:13` ("öneri" olarak yaz; kullanıcı onaylar; kendin kesinleştirme) ile tutarlı.
10. **K6 `tasks/kararlar-faz5.md:15-19`:** Dikdörtgen, 32/39 tam kapsam, Silivri, 6 kısmi ilçe, alan genişletilmez, Adım 5.2'de kapsama oranı, "kısmi kapsam" uyarısı, kapsanmayan ilçe seçtirilmez, Sakarya ve sonrası için ilçe poligonu birleşimi. Eşleşme: Evet. `:19`'daki "dikdörtgen yerine" eki anlamı değiştirmeyen bir açıklamadır. Sayılar bağımsız hesabımla doğrulandı (yukarıdaki tablo).
11. **K7 `tasks/kararlar-faz5.md:20`:** `adm2_pcode`, ad değil. Eşleşme: Evet. Gerekçe (ad yazımları tutarsız) ölçümümle doğrulandı (Bulgu 1).
12. **Eksiksizlik:** Yedi kararın hepsi var; fazladan bağlayıcı karar eklenmemiş. "Açık işler" bölümü (`:26-31`) açıkça "karar değil, kayıt" olarak etiketlenmiş.

### Dosyalar arası tutarlılık
13. **`data/KUNYE.md:18-21`:** İstenen KUNYE satırı tanımının tüm öğeleri var: kaynak HDX COD-AB (HGK, OCHA) ✓, sürüm v01 (valid_on 2022-01-01) ✓, çekim (indirme) tarihi 2026-12-02 ✓, dosya `data/ham/sinir/tur_admin_boundaries.shp.zip` ✓, lisans belirsiz (HDX'te "Other") ✓, kullanım ticari değil ✓. Ek bilgiler (il 81, ilçe 973, EPSG:4326, `adm2_pcode` anahtarı, GADM yedeği) ölçümümle tutarlı. `git diff` bu bölümün yalnızca dosya sonuna eklendiğini, önceki satırların değişmediğini gösteriyor. CC BY-IGO ayna bilgisi KUNYE'de yok; tanım bunu gerektirmiyor.
14. **`CLAUDE.md:8`, `:9`, `:37`, `:38`:** `git diff` değişikliklerin tam bu satırlarda olduğunu gösteriyor. `:9` metni görevde verilen cümleyle birebir aynı ("Yalnızca vekil etiketli yerleşim modeli ve kira modeli kurulabilir; ciro modeli kurulmaz."). `:8` ciro ve gerçek yaya sayısını dışlıyor. Kural 12 (şehir parametresi) K6'nın Sakarya maddesiyle, kural 13 (zaman sızıntısı) mevcut ilkelerle çelişmiyor.
15. **`.claude/agents/model-ajani.md:13`, `:15`, `:18`** ve **`.claude/agents/veri-ajani.md:14`:** `git diff` değişikliklerin yalnızca bu satırlarda olduğunu doğruluyor; `tasks/kararlar-faz5.md:30` ifadesiyle uyumlu. `:18` ciro modelini dışlıyor ve `CLAUDE.md:9` ile aynı. `uzman.md`'nin değiştirilmediği (`kararlar-faz5.md:30`) `git status` ile doğrulandı.
16. **(Gözlem, denetlenen dosyaların dışında) `CLAUDE.md:4`** hâlâ "İstanbul'da yeni market açmak isteyen müşterilere" diyor ve `CLAUDE.md:5` / kural 6 yalnızca Faz/Kapı 1-4'ü tanımlıyor; `CLAUDE.md:8`'deki yeni kapsamla (dört iş türü, iki şehir) tam uyumlu değil. Benzer şekilde `.claude/agents/model-ajani.md:3` açıklaması yalnızca "zincir market konumlarıyla vekil doğrulama" diyor. K1-K7 ile çelişki yok; kararlar dosyasının hatası değil.
17. **(Gözlem, plan dosyası) `reports/rapor4.md:276`** bir sonraki istemde "zip açılmamışsa aç" ve "her hücre için ilçe adını veren … parquet üret" diyor. Bu, K7 (eşleştirme `adm2_pcode` ile) ile gerilim içinde; ayrıca "koordinat sistemini EPSG:4326'ya çevir" gereksiz (veri zaten EPSG:4326). `reports/rapor4.md:193` harita zemininde OSM karolarının K1 kapsamına girip girmediğini açık bırakıyor; `tasks/kararlar-faz5.md:8` bunu "yeniden düşünülmeli" diye genel olarak kaydetmiş ama zemin sorusunu ayrıca anmıyor.

### Ciro, siyasi veri, uydurma
18. İki denetlenen dosyada ciro tahmini, satış sayısı, sıralama iddiası veya siyasi veri yok. "ciro" ve "siyasi" yalnızca yasak hatırlatması olarak geçiyor (`reports/sinir-kontrol.md:3`, `tasks/kararlar-faz5.md:23`). Sıralama iddiası olmadığından sıralama aralığı gerekmiyor.
19. Kanıtlanamayan tek iddia `tasks/kararlar-faz5.md:30` "kullanıcı onayıyla 2026-12-02'de uygulandı" ve `:10` "kullanıcı onayı 2026-12-02". Değişikliklerin varlığı doğrulandı; onayın kendisi dosyalardan doğrulanamaz (aşağıda kullanıcıya bırakıldı).

## Düzeltme önerileri (engelleyici değil; KABUL'ü değiştirmez)
1. `reports/sinir-kontrol.md:40-41`: "kaynaktaki `adm2_name1` yazımından" yerine "Türkçe yazımı düzeltilmiş adlar; kaynaktaki yazım farklıdır" gibi bir etiket kullanılması ve `:53`'e "Gazi̇ Osmanpaşa" adındaki fazladan boşluğun eklenmesi.
2. `reports/rapor4.md:276` uygulanmadan önce istemin K7'ye göre (`adm2_pcode` sütunu, ad yalnızca gösterim için) ve zip'i çıkarmadan `/vsizip/` okumasına göre güncellenmesi.

## Kullanıcıya bakılacaklar
1. `tasks/kararlar-faz5.md:10` ve `:30`: `CLAUDE.md` ile ajan tanımlarındaki değişiklikleri ve KUNYE satırını gerçekten onayladığınızı teyit edin (dosyalardan doğrulanamıyor).
2. Harita zemini: OSM karoları (`reports/rapor4.md:193`) K1 kapsamında mı? Karar kaydında bu ayrıca yazmıyor.
3. `CLAUDE.md:4-5` (amaç yalnızca İstanbul/market; fazlar ve kapılar 1-4) yeni kapsamla (`CLAUDE.md:8`) ve Faz 5 ile uyumlu hâle getirilmeli mi?
