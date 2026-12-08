# Veri raporu: Faz 5, Adım 5.2d — İBB raylı sistem verisi doğrulaması ve Overture tema lisansları

Tarih: 2026-12-08. Ajan: veri-ajani. Görev dosyası: `tasks/faz5-ibb-ve-lisans.md`.

## Durum
- İBB veri seti: VAR, lisans ücretsiz ve ticari kullanıma açık (atıf şartlı), koordinat alanı VAR. Meta veri ve lisans doğrulandı.
- Ham dosya indirmesi: `data/ham/ibb/` altında DOSYA YOK. İndirme tamamlanmadı (aşağıda neden). Dosya boyutu/satır sayısı doğrulaması YAPILMADI.
- Overture bina ve ulaşım temaları: lisans bulundu ve kaynağıyla yazıldı. Veri indirilmedi.
- `data/KUNYE.md`: değiştirilmedi (doğrulanmış indirme yok).
- Neden takıldım: İBB sunucusunun dosya indirme adresi çok yavaş (yaklaşık 24 KB/s) ve bağlantıyı yarıda kesiyor, devam ettirmeyi (byte range) desteklemiyor; bu yüzden indirme birkaç tur yeniden denemeye ve alternatif yönteme (veri deposu dökümü, parça parça) girdi ve tur sınırına takıldı.

## Girdi dosyaları
Yerel girdi yok. Uzak kaynaklar:
- https://data.ibb.gov.tr/api/3/action/package_show?id=yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari (HTTP 200, 13635 bayt)
- https://data.ibb.gov.tr/license (HTTP 200)
- https://data.ibb.gov.tr/api/3/action/datastore_search?resource_id=... (2025 ve 2024 kaynakları için, HTTP 200)
- https://data.ibb.gov.tr/api/3/action/package_search?q=istasyon (HTTP 200, 46 sonuç)
- https://data.ibb.gov.tr/api/3/action/package_show?id=rayli-sistem-istasyon-noktalari-verisi (HTTP 200)
- https://docs.overturemaps.org/attribution/ (HTTP 200), /guides/buildings/ (200), /guides/transportation/ (200), /schema/reference/transportation/segment/ (200), /schema/reference/buildings/building/ (200). `/attribution-licensing` adresi HTTP 404 verdi; doğru adres `/attribution/`.

## Çıktı dosyaları
- `reports/veri-faz5-ibb-ve-lisans.md` (bu rapor).
- `data/ham/ibb/`: boş.
- Not (proje dışı geçici alan, doğrulanmadı): indirme denemelerinin ara çıktıları oturum geçici klasöründe duruyor: `C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\ee538032-8b17-4158-9fb9-c3d341c16b53\scratchpad\chunks\` altında 2025 için 7 parça (2025_000 ... 2025_006) ve 2024 için 4 parça (2024_000 ... 2024_003) CSV. Parçaları birleştirmedim, satır sayısını ve değer aralığını kontrol etmedim; proje klasörüne taşımadım. Eksiksiz olup olmadıklarını bilmiyorum. Yarım kalmış önceki doğrudan indirme denemeleri de `scratchpad\partial\` altında duruyor ve kullanılamaz (2024: 8.634.368 bayt, 2025: 6.406.144 bayt kısmi dosya).

## Ne yapıldı
### 1) İBB veri seti (CKAN API ile)
- Başlık: "Yaş Grubuna Göre Raylı Sistemler İstasyon Bazlı Yolcu ve Yolculuk Sayıları". Paket adı: `yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari`.
- Yayıncı: Bilgi İşlem Dairesi Başkanlığı (organizasyon `bilgi-islem-daire-baskanligi`).
- Lisans: `ibb-license`, "Istanbul Metropolitan Municipality Open Data License", https://data.ibb.gov.tr/license. Lisans sayfası metni (okundu): bilgiyi kopyalama, dağıtma, uyarlama serbest; "ticari olarak ve ticari olmayan şekilde" kullanım serbest; bilgi sağlayıcının atıf bildirimine uyma veya kaynağa bağlantı verme zorunlu (belirli ifade yoksa "Atıf 4.0 Uluslararası (CC BY 4.0) kapsamında lisanslanan kamu sektörü bilgilerini içerir" ifadesi). Muafiyet: bilgilerdeki kişisel veriler lisans kapsamında değil. Onaylamama ve garanti etmeme maddeleri var.
- Oluşturulma: 2021-07-07; son meta veri güncellemesi: 2026-02-05. Güncelleme sıklığı alanı boş.
- Zaman çözünürlüğü: günlük (sütunlar yıl, ay, gün). Yaş grubu ve istasyon kırılımlı.
- Kaynaklar (yıllık dosyalar):

| Yıl | Biçim | Boyut (bayt, API) | Kayıt sayısı (datastore) |
|---|---|---|---|
| 2021 | XLSX | 1.036.902 | bilmiyorum (sorgulamadım) |
| 2022 | CSV | 55.982.144 | bilmiyorum |
| 2023 | CSV | 57.484.822 | bilmiyorum |
| 2024 | CSV | 72.653.221 | 660.646 |
| 2025 | CSV | 73.605.423 | 678.010 |

  Beş dosyanın toplamı yaklaşık 261 MB (tek tek hiçbiri 200 MB üstü değil).
- Sütunlar (2024 ve 2025 datastore alanları, hepsi metin türünde): `_id, transaction_year, transaction_month, transaction_day, line, station_name, station_number, age, town, longitude, latitude, passage_cnt, passanger_cnt`. İstasyon kimliği: `station_number` (örn. `KAD-KD1`), ad: `station_name`, ilçe: `town`, hat: `line`, yaş grubu: `age`.
- Koordinat: VAR (`longitude`, `latitude`), ancak metin biçiminde ve bazı satırlarda bozuk/tutarsız. Gözlenen örnekler (2025 ilk 3 kayıt): `290.229.444.444.444` ve `409.907.222.222.222` (noktalar binlik ayracı gibi yazılmış; ondalık noktası yok), `29.014`, `410.256.111.111.111`; ayrıca düzgün biçimli örnek 2024'te `29.13771590655739` / `40.984903798408396`. Bozuk biçimin tüm dosyadaki oranını ölçmedim. İndirgemeden önce koordinat ayrıştırma kuralı gerekir; kural yazılmadı. Ayrıca `age` alanında "Unkown" değeri görüldü.
- Ayrı istasyon konum veri seti (arama sonucu): `rayli-sistem-istasyon-noktalari-verisi` ("Raylı Sistem İstasyon Noktaları Verisi", lisans `ibb-license`, son güncelleme 2026-11-06, GeoJSON, 146.274 bayt) ve `rayli-sistemler-istasyon-bilgileri` türevi başka kayıtlar bulundu (örn. `rayli-sistemlere-ait-istasyon-bilgileri`, `metro-istanbul-istasyon-bilgi-listesi`, `rayli-ulasim-istasyonlari-vektor-verisi`). Bunları indirmedim ve alanlarını incelemedim; `station_number` ile eşleşip eşleşmediğini bilmiyorum.
- İndirme denemeleri:
  1. Doğrudan dosya adresi (resource `download` URL'si) ile 2024 CSV: HEAD isteği HTTP 200, Content-Length 72.653.221; gövde indirmesi yaklaşık 8,6 MB'ta "end of response with 64018853 bytes missing" hatasıyla kesildi; yeniden denemelerde "HTTP server does not seem to support byte ranges" ve bağlantı zaman aşımı alındı. 2025 için de hız yaklaşık 24 KB/s idi ve kısmi dosyada kaldı.
  2. Alternatif: aynı portalın veri deposu döküm adresi (`https://data.ibb.gov.tr/datastore/dump/<resource_id>?format=csv&limit=100000&offset=<n>`), HTTP 200, saniyede yaklaşık 130 KB. Parçalar (üstteki bölüm) geçici klasöre indirildi. Bu, resmî dosya ile aynı kaynağın datastore kopyasıdır; dosyayla bayt bayt aynı olduğunu doğrulamadım.
  3. Yöneticinin durdurma talimatı üzerine arka plandaki işleri durdurdum; döküm betiği durdurma anında sona ermiş görünüyordu, ancak çıktısını doğrulamadım.

### 2) Overture Maps lisansları (docs.overturemaps.org/attribution/, çekim 2026-12-08)
- Buildings (bina) teması: sayfada "License for theme: ODbL" (© OpenStreetMap contributors, Open Database License). Alt kaynaklar ve lisansları sayfada: Esri Community Maps (CC BY 4.0), Microsoft Global ML Building Footprints (ODbL), Google Open Buildings (CC BY 4.0), Doğu Asya binaları (Zenodo, CC BY 4.0), İspanya BTN 2024 (CC BY 4.0), Vancouver (Open Government Licence – Vancouver) vb. Bina rehberi (`/guides/buildings/`): ana kaynak OpenStreetMap, en yüksek birleştirme önceliği OSM'de; "Because it includes OpenStreetMap data, the buildings theme is published under the ODbL license"; `building_part` yalnızca OSM'den.
- Transportation (ulaşım) teması: "License for theme: ODbL" (© OpenStreetMap contributors, Open Database License) ve "Data from TomTom". Ulaşım rehberi (`/guides/transportation/`): ana kaynak OpenStreetMap, TomTom ve yerel/bölgesel yetkili kaynaklarla zenginleştirilmiş; "Because it includes OpenStreetMap data, the transportation theme is published under the ODbL license". Şema örneklerinde (`segment`) `sources[].dataset = OpenStreetMap`, `license = ODbL-1.0`.
- Bulgu (karar 1 açısından kullanılabilirlik kararı verilmedi): her iki tema da OpenStreetMap'ten türetilmiş içerik barındırıyor ve ODbL ile yayımlanıyor.
- Sayfanın sürüm göstergesi v2.0.0; sayfada ulaşım için "Last updated on May 15, 2026" yazıyor. Bina teması için sayfa içi güncelleme tarihini görmedim.
- Overture'dan veri indirilmedi.

### Kullanılan komutlar (özet)
- `curl -sS -m 60 -o pkg.json -w "%{http_code} %{size_download}" "https://data.ibb.gov.tr/api/3/action/package_show?id=yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari"`
- `.venv/Scripts/python.exe -I -c "<pkg.json'u okuyup alanları yazdıran kısa betik>"`
- `curl -sS -L -o lic.html https://data.ibb.gov.tr/license` (HTML etiketleri python -I ile ayıklandı)
- `curl -sSI -L <resource download URL>` (2024 ve 2025, başlıklar)
- `curl -sS -L -o <dosya> <resource download URL>` ve `-C -` ile devam denemeleri (başarısız)
- `curl -sS "https://data.ibb.gov.tr/api/3/action/datastore_search?resource_id=<id>&limit=3"`
- `curl -sS "https://data.ibb.gov.tr/api/3/action/package_search?q=istasyon&rows=30&fl=name,title,license_id,metadata_modified"`
- `curl -sS -L "https://data.ibb.gov.tr/datastore/dump/<id>?format=csv&limit=100000&offset=<n>"` (parçalı döküm; geçici klasöre)
- `curl -sS -L -o <dosya> https://docs.overturemaps.org/<sayfa>` ve python -I ile metin ayıklama.

## Doğrulama
- Doğrulananlar: paket varlığı (HTTP 200), lisans kimliği/adı/metni, kaynak listesi ve API boyutları, alan listesi (datastore), kayıt sayıları (2024: 660.646; 2025: 678.010), Overture tema lisansları sayfa metninden.
- Doğrulanmayanlar: indirilen dosyanın boyutu, satır sayısı, değer aralığı, boş/hatalı olup olmadığı; koordinat bozukluk oranı; hiçbir ham dosya `data/ham/ibb/` altında değil.
- Geçici klasördeki parçaların boyutları (ls çıktısı): 2025: 11.345.107; 11.458.633; 11.450.404; 11.457.243; 11.453.189; 11.455.206; 8.943.455 bayt (toplam yaklaşık 77,6 MB). 2024: 10.958.601; 11.083.108; 11.076.586; 1.275.759 bayt (toplam yaklaşık 34,4 MB). Not: 2024 için API boyutu 72,65 MB iken parça toplamı yaklaşık 34,4 MB; metin kodlaması ve ayraç farkı olabilir ama nedenini bilmiyorum, bu fark çözülmeden kullanılamaz. Satır sayıları doğrulanmadı.

## Bilinmeyenler ve riskler
- Dosya içeriği doğrulanmadı; 2024 parça toplamı API boyutunun yaklaşık yarısı (yukarıda). Eksik veya farklı olabilir; bilmiyorum.
- Koordinat alanları metin ve bazı satırlarda binlik ayraçlı biçimde (ondalık noktası yok); ayrıştırma kuralı gerekir ve bozuk oranı bilinmiyor. İndirgeme öncesi aynı istasyon için koordinatın tutarlılığı sınanmalı.
- `rayli-sistem-istasyon-noktalari-verisi` ile `station_number` eşleşmesi doğrulanmadı; koordinat sorununda yedek olabilir (bilmiyorum).
- Kaynak dosya sunucusu yavaş ve kesintili; indirme için ya kalıcı bir indirme aracı (araç eksik: tools/ altında yok) ya da geçici klasördeki parçaların kontrolü gerekir. Toplam hacim yaklaşık 261 MB (5 dosya); 200 MB eşiği toplamda aşılıyor, kullanıcı/yönetici kararı gerekir. 2021 dosyası XLSX ve yalnızca 1 MB, kapsamı bilinmiyor.
- Veri kişisel veri içermediği iddia edilmiyor; lisans kişisel verileri kapsam dışı bırakıyor. Yaş grubu kırılımı yalnızca İstanbulkart tanımlı yolcular için (veri seti açıklamasından); tüm yolcuları temsil ettiği doğrulanmadı.
- Lisans atıf şartı: yayınlanan çıktılarda İBB atfı gerekir (`ATTRIBUTION.md`'ye eklenmesi yöneticinin işi).
- Overture temaları OSM türevi (ODbL); proje kararı 1 ile ilişkisi yönetici/kullanıcı değerlendirmesidir.
- Bu raporu yazdığım sırada `data/KUNYE.md`'ye satır eklenmedi; indirme doğrulandığında eklenmeli. Overture için "indirilmedi, yalnızca lisans incelendi" satırı da eklenmedi (yönetici talimatı: ekleme).
