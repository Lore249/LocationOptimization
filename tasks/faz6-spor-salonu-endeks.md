# Faz 6.2b (2. adım) — Spor salonu sütunları, endeks ve kalite kontrolü örneği, İstanbul

Tarih: 2026-12-19. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: karar 45, 52, 53, 54 (`tasks/kararlar-faz5.md`); profil taslağı `models/profiller_v2/spor_salonu.json` (commit 7ecd89d); kalite kuralı `tasks/faz6-spor-salonu-kalite-kurali.md` (seed'ler 20261221 ve 20261222, commit 7ecd89d; örnek çekilmeden önce kayıtta).

## Amaç
Onaylı varsayılan ağırlıklarla spor salonu endeksini kurmak, ağırlık duyarlılığını ve diğer endekslerle benzerliği ölçmek, kalite kontrolü için 50 örneği çekip ön etiketlemek. Kalite kararı **kullanıcının elle kontrolünden sonra** kesinleşir (kural dosyası, "Etiketleme").

## Yapılacaklar
1. **Profil onayı:** `models/profiller_v2/spor_salonu.json` içinde durum onaylı olur (`onay_tarihi` 2026-12-19, `onaylayan` kullanıcı, karar 54); ağırlıklar değişmez; her bileşende `agirlik_durumu` "varsayilan" kalır; gerekçeye "Varsayılan, kaynaksız; ev yakınlığı varsayımı (karar 54)." eklenir. Mevcut `profil_oku` onaylı profili okuyabilmeli; okuyamıyorsa okuyucu en küçük değişiklikle genişletilir ve testlenir (diğer profillerin sonuçları değişmez).
2. **Sütunlar:** `kat10_spor_salonu_ofis_yogunlugu` ve `kat10_spor_salonu_ulasim` (ticari ofis profilindeki kümelerle aynı tanım; mevcut sütun aynıysa yeniden kullanılır ve eşitliği sınanır), `kat10_spor_salonu_rakip` (yalnızca `gym`, 615,4 m, Overture 2026-11-18.0). Aday hücreler: 18.071 (`aday_f5`).
3. **Endeks:** mevcut endeks yolunun aynısıyla (yüzdelik dönüşümü, rakip için 1 − yüzdelik, 1.000 ağırlık denemesi, seed 20261208, çarpan 0,8-1,2; geniş duyarlılık 0,5-1,5). Çıktı `features/endeks_istanbul_spor_salonu.parquet` (git dışı; `features/*.parquet` kuralı). Var olan çıktının üzerine yazılmaz.
4. **Ölçümler:** skor histogramı (dar aralıkta toplanma kontrolü), ağırlık duyarlılığı (sıra aralığı genişliği), diğer dört endeksle (market tek, kafe-restoran, ticari ofis, yazılım ofisi) Spearman ve ilk 20 / ilk %10 ortaklığı; ilk 10 hücrenin ilçe dağılımı (yalnızca ilçe adı ve sayı).
5. **Kalite kontrolü örneği:** kural dosyasındaki evren ve seed'lerle 50 kayıt çekilir (`tools/yerlesim_pozitif.ornek_sec`); ajan kural dosyasındaki ölçütlerle **ön etiket** verir. Ad içeren kontrol tablosu yalnızca git dışı bir yola yazılır (`gecici/spor_salonu/` ya da `reports/spor-salonu-kontrol-istanbul.md`; ikincisi seçilirse **dosya yazılmadan önce** `.gitignore`'a eklenir). Tablo kullanıcının elle kontrolüne hazır biçimde olur: satır no, ad, kategori, confidence, ajan etiketi, tek cümle gerekçe, boş "kullanıcı etiketi" sütunu.
6. **Durma noktası:** ön etiket sayıları raporlanır, ancak 40/50 kararı **verilmez**; "kullanıcı kontrolü bekliyor" yazılır.

## Kesin kurallar
- Ağırlıklar, seed'ler, eşik (40/50) ve kural dosyası değişmez.
- `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt, mevcut endeks dosyaları ve diğer profiller değişmez.
- Commit'e girecek dosyalarda işletme adı yok (kural 14); rapor yalnızca sayı ve satır numarası taşır.
- Yasak ifadeler (karar 52) kullanılmaz. Ciro, kira, siyasi veri yok; `data/firma/` açılmaz.
- Rapordaki her sıralama iddiasının yanında sıra aralığı ve sınırlılık bulunur: spor salonu endeksi yaya akışı testine girmedi; göreli, doğrulanmamış bir ön eleme göstergesidir.

## Çıktılar
- `models/profiller_v2/spor_salonu.json` (onaylı), `tools/spor_salonu_endeks.py` (ya da mevcut aracın genişletilmesi), testler, `models/endeks_ozet_spor_salonu_istanbul.json` (yalnızca özet; hücre kimliği listesi yok), `reports/model-faz6-spor-salonu-endeks.md`.
- Git dışı: `features/endeks_istanbul_spor_salonu.parquet`, ad içeren kontrol tablosu.

## Başarı ölçütü
- Nokta endeksi bağımsız olarak (değerlendirici) en az 3 hücrede yeniden hesaplanabiliyor; sayımlar `models/spor_salonu_sayim_istanbul.json` ile tutarlı.
- 50 örnek seed'den yeniden üretilebiliyor (aynı kimlikler).
- `pytest -q` geçer; `tools/ad_taramasi.py` TEMİZ; iki kayıt doğrulaması TAMAM.
- Proje dışına dosya yazılmaz; geçici dosyalar `gecici/spor_salonu/`. Commit yapılmaz.
