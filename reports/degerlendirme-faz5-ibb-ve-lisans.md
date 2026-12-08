Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.2d — İBB raylı sistem verisi doğrulaması ve Overture tema lisansları

Tarih: 2026-12-08. Değerlendirici: degerlendirici (bağımsız).
Denetlenen: `reports/veri-faz5-ibb-ve-lisans.md` (veri-ajani). Görev: `tasks/faz5-ibb-ve-lisans.md`. Kararlar: `tasks/kararlar-faz5.md` (karar 1 OSM yok, karar 4 ücretli kaynak yok).

Kapsam notu: KABUL yalnızca bu raporun bir "doğrulama ve bilgi" raporu olarak kabulüdür. Görevin 3. ve 6. maddeleri (ham dosyayı `data/ham/ibb/` altına indirme, boyut/satır kontrolü, KUNYE satırı) yönetici talimatıyla yapılmadı. Rapor bunu açıkça yazıyor. Bu yüzden İBB verisi şu an kullanıma hazır DEĞİL, indirme ayrı bir görevle yapılmalı.

Kapı notu: `tasks/kapi-kontrol-listesi.md` dosyasında yalnızca Kapı 1-4 var; Faz 5 için bir kapı listesi yok. Bu yüzden görev dosyasındaki başarı ölçütünü ve Kapı 1'in (Veri) bu işe uyan maddelerini uyguladım.

## Kontrol tablosu

| # | Madde | Sonuç | Kanıt |
|---|---|---|---|
| 1 | `python -m pytest -q` geçiyor | GEÇTİ | `.venv/Scripts/python.exe -m pytest -q` → "236 passed in 25.08s" |
| 2 | İBB paketi var, HTTP kodu | GEÇTİ | `package_show?id=yas-grubuna-gore-rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari` → HTTP 200, 13635 bayt (rapordaki bayt sayısıyla aynı) |
| 3 | Lisans kimliği ve bağlantısı | GEÇTİ | API: `license_id=ibb-license`, "Istanbul Metropolitan Municipality Open Data License", `https://data.ibb.gov.tr/license`. Lisans sayfası HTTP 200; metinde "ticari olarak ve ticari olmayan şekilde" kullanım serbest, CC BY 4.0 atıf ifadesi, "Bilgilerdeki kişisel veriler" muafiyeti var. Raporla aynı. |
| 4 | Yayıncı, tarihler | GEÇTİ | org `bilgi-islem-daire-baskanligi`; oluşturulma 2021-07-07, son değişiklik 2026-02-05. Raporla aynı. |
| 5 | Kaynak listesi ve boyutlar | GEÇTİ | API: 2021 XLSX 1.036.902; 2022 CSV 55.982.144; 2023 CSV 57.484.822; 2024 CSV 72.653.221; 2025 CSV 73.605.423 bayt. Beşi de raporla birebir aynı. |
| 6 | Alan listesi | GEÇTİ | `datastore_search?limit=0` (2024 ve 2025): `_id`(int) ve `transaction_year, transaction_month, transaction_day, line, station_name, station_number, age, town, longitude, latitude, passage_cnt, passanger_cnt` (hepsi text). Raporla aynı. |
| 7 | Kritik sayı bağımsız yeniden hesap: kayıt sayısı | GEÇTİ | datastore `total`: 2024 = 660.646; 2025 = 678.010. Raporla aynı. |
| 8 | Zaman çözünürlüğü ve dönem | GEÇTİ (eksik bilgi var, bkz. Bulgu 2) | Günlük (yıl/ay/gün alanları). Benim sorgum: 2024 ve 2025'te 1-12. ayların hepsi var (`datastore_search ... fields=transaction_year,transaction_month&distinct=true`). Raporda ay kapsamı yazılmamış. |
| 9 | Koordinat durumu | GEÇTİ | `longitude`/`latitude` alanları var ve text türünde (madde 6). Bozuk biçim örnekleri raporda örnek olarak verilmiş; bozuk oranı "ölçmedim" diye açıkça yazılmış. Örnek değerleri yeniden çekmedim. |
| 10 | Ayrı istasyon konum veri seti | GEÇTİ | `package_show?id=rayli-sistem-istasyon-noktalari-verisi` → HTTP 200; başlık "Raylı Sistem İstasyon Noktaları Verisi", `ibb-license`, org `ulasim-daire-baskanligi`, son değişiklik 2026-11-06, tek kaynak GeoJSON 146.274 bayt. Raporla aynı. `station_number` eşleşmesi "bilmiyorum" diye yazılmış. |
| 11 | Overture bina ve ulaşım lisansı kaynağıyla | GEÇTİ | `https://docs.overturemaps.org/attribution/` HTTP 200. Sayfa metninde "Buildings ... License for theme: ODbL © OpenStreetMap contributors" ve "Transportation ... License for theme: ODbL © OpenStreetMap contributors ... Data from TomTom ... Last updated on May 15, 2026". Raporla aynı. Rapor kullanılabilirlik kararı vermemiş (görev 5. madde gereği). |
| 12 | Belirsizler "bilmiyorum" olarak yazılmış | GEÇTİ | 2021-2023 kayıt sayısı, koordinat bozukluk oranı, istasyon eşleşmesi, parçaların tamlığı, 2021 kapsamı: hepsi "bilmiyorum / doğrulanmadı" olarak yazılmış. |
| 13 | Uydurma veya kanıtsız iddia | YOK | Bağımsız denetlediğim iddiaların (madde 2-7, 10, 11) hepsi tuttu. "İstanbulkart tanımlı yolcular" notu da paket açıklamasında var ("Yaş grubu kırılımı İstanbul kartı tanımlı olup yaş ve cinsiyet bilgileri yer alan kişiler üzerinde yapılmıştır"). |
| 14 | `data/ham/ibb/` boş | GEÇTİ | `ls -la data/ham/ibb/` → yalnızca `.` ve `..` |
| 15 | `data/KUNYE.md` değişmemiş | GEÇTİ | `git diff data/KUNYE.md` boş; dosya değişiklik zamanı 2026-12-02 13:52 (görev dosyası 2026-12-08 10:08'de yazılmış) |
| 16 | Başka proje dosyası değişmiş mi (bu ajan kaynaklı) | GEÇTİ | `git status`: bu ajana ait tek yeni dosya `reports/veri-faz5-ibb-ve-lisans.md`. Diğer değişiklikler (`config/sehirler.json`, `tools/ilce*.py`, `tests/test_ilce.py`, `tasks/faz5-ilce-esle.md`, `reports/hesaplama-faz5-ilce-esle.md`) ve görev zamanından sonra oluşan `data/islenmis/` dosyaları (`hucre_ilce_istanbul.parquet`, `ilce_kapsam_istanbul.csv`, `alan_sakarya.gpkg`) 5.2b/5.2a işine ait, denetim kapsamı dışında. |
| 17 | Siyasi veri, ciro, OSM indirmesi yok | GEÇTİ | Raporda ciro veya siyasi veri yok (grep: "ciro", "siyasi", "seçim" yok). Overture'dan ve OSM'den veri indirilmemiş; `data/ham/` altında bu işe ait yeni dosya yok. Ücretli kaynak yok. |
| 18 | Ara dosyaların rapordaki boyutları | GEÇTİ | Proje dışındaki geçici klasörde (`...\scratchpad\chunks\`) 11 parça var; bayt boyutları raporda yazılanlarla birebir aynı. |

## Bulgular

1. **2024 parçaları kesin olarak eksik (rapor "bilmiyorum" diyor, ben ölçtüm).** Satır sayımı (`wc -l`, başlık satırı dahil): 2024 parçaları 100.001 + 100.001 + 100.001 + 11.527, yani yaklaşık 311.526 veri satırı. Datastore toplamı 660.646, yani 2024 parçaları kaydın yaklaşık yarısı. Raporun gözlediği "parça toplamı API boyutunun yarısı" farkının nedeni kodlama değil, eksik indirme. 2025 parçaları 6 × 100.000 + 78.010 = 678.010 satır, datastore toplamıyla aynı (tırnak içi satır sonu olmadığı varsayımıyla). Bu parçalar proje dışında ve geçici; kullanılmamalı, resmî indirme ayrı görevde yapılmalı. Rapor dürüstçe "kullanılamaz" dediği için RED gerekçesi değil.
2. **Ay kapsamı yazılmamış.** Görev "kapsadığı dönem (yıl/ay)" istiyor; raporda yalnızca yıllık dosyalar var, ay aralığı yok. Benim sorgumda 2024 ve 2025'te 12 ayın hepsi var. 2021-2023'ün ay kapsamını sorgulamadım. Küçük eksik; RED gerektirmiyor.
3. **Paket açıklamasında ayrı bir toplam veri seti adı geçiyor.** Açıklamada toplam istasyon yolcu sayılarının ayrı bir veri setinde (`rayli-sistemler-istasyon-bazli-yolcu-ve-yolculuk-sayilari`) olduğu yazıyor. Yaş grubu kırılımı yalnızca İstanbulkart'ı tanımlı ve yaş/cinsiyet bilgisi olan yolcuları kapsıyor. Rapor bu sınırlılığı yazmış ama toplam veri setini belirtmemiş. Yaya talebine vekil olarak toplam veri seti daha uygun olabilir. Bunu yönetici değerlendirmeli; denetlemedim.
4. **200 MB eşiği.** Görev eşiği tek dosya için koyuyor (">200 MB indirmeden önce dur"); tek tek hiçbir dosya eşiği aşmıyor. Raporun "toplamda aşılıyor, karar gerekir" yorumu temkinli ve kabul edilebilir.
5. **Overture ve karar 1.** Bina ve ulaşım temaları ODbL lisanslı ve OSM içeriği barındırıyor. Bu, karar 1 (OSM türevi veri girdi olarak alınmaz) ile doğrudan ilişkili. Rapor kararı kullanıcıya bırakmış; doğru davranış bu.

## Düzeltme listesi
KABUL; zorunlu düzeltme yok. Sonraki indirme görevine önerilenler:
1. Dosyaları resmî kaynaktan veya tam datastore dökümünden indir; satır sayısını datastore `total` ile karşılaştır (2024: 660.646; 2025: 678.010).
2. 2021-2023 için ay kapsamını ve kayıt sayısını raporla.
3. Koordinat ayrıştırma kuralı yaz ve bozuk oranı ölç; `rayli-sistem-istasyon-noktalari-verisi` ile `station_number` eşleşmesini sına. KUNYE satırını indirme doğrulandıktan sonra ekle.

## Kullanıcıya bakılacaklar
1. Overture bina ve ulaşım temaları ODbL/OSM içerikli. Karar 1 kapsamında bunları kullanıp kullanmamak sizin kararınız.
2. Yaş grubu verisi yalnızca İstanbulkart'ı tanımlı ve yaş bilgisi olan yolcuları kapsıyor. Toplam yolcu veri setinin mi, yaş kırılımlı veri setinin mi kullanılacağına karar verin. İndirme ayrıca yaklaşık 261 MB tutuyor; onay sizde.
3. İBB lisansı atıf istiyor. Yayınlanan çıktılara ve `ATTRIBUTION.md`'ye İBB atfının eklendiğini gözle kontrol edin.
