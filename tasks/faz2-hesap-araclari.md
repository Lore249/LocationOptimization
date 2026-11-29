# Görev: faz2-hesap-araclari — mesafe, erişim, sıralama ölçütü ve harita araçları

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Önkoşul: tasks/faz2-kararlar.md kullanıcı tarafından onaylanmış olmalı (K3, K7 değerleri).

## Amaç
Faz 2 hesaplarının dayanacağı test edilmiş fonksiyonları tools/ altına yazmak. Bu görev gerçek veri üzerinde skor ÜRETMEZ.

## Yapılacak (önce test, sonra kod; `python -m pytest -q` geçmeli)
1. tools/mesafe.py
   - `haversine_m(lat1, lng1, lat2, lng2)`: vektörel, metre. Dünya yarıçapı sabiti dokümante edilsin.
   - Testler: bilinen iki nokta (örn. 1° enlem ≈ 111,2 km), simetri, sıfır mesafe, dizi girdisi.
2. tools/erisim.py
   - `yaricap_toplami(hedef_lat, hedef_lng, kaynak_lat, kaynak_lng, deger, r_m)`: her hedef nokta için r_m içindeki kaynak değerlerinin toplamı (BallTree haversine veya eşdeğeri; sklearn kurulu değilse kurma, raporda belirt ve saf numpy ile parça parça yap).
   - `yaricap_sayimi(...)`: aynı, değer = 1.
   - Testler: elle hesaplanabilen küçük örnek; sınırda nokta (r'nin hemen içi/dışı); toplamın korunması (r çok büyükken toplam = tüm değerler).
3. tools/huff.py mevcut (`huff_olasiliklari`) — DEĞİŞTİRME. Ek olarak tools/huff_aday.py:
   - `aday_huff(aday_lat, aday_lng, talep_lat, talep_lng, talep_nufus, magaza_lat, magaza_lng, magaza_cekicilik, aday_cekicilik, alfa, d_max_m, d_min_m)`: her aday hücre için, aday merkezine yeni bir mağaza eklendiğinde d_max içindeki talep hücrelerinden yeni mağazaya düşen Huff olasılığı × nüfus toplamı (beklenen çekim, nüfus birimi). Her talep hücresi için yalnızca d_max içindeki mağazalar + aday mağaza dikkate alınır; mesafeler d_min ile alttan kırpılır.
   - İçeride `huff_olasiliklari` kullanılsın. Her talep hücresinde olasılık satır toplamı 1 doğrulaması (assert veya dönüş değeri).
   - Testler: rakipsiz aday → çekim = d_max içindeki nüfus toplamı; eşit mesafede bir rakip ve eşit çekicilik → yarı; uzak rakip etkisi azalır; d_min kırpması.
4. tools/siralama.py
   - `spearman(a, b)`, `ilk_k_ortusme(a, b, k)` (iki sıralamanın ilk-k kümesinin örtüşme oranı), `yuzdelik_sira(x)` (0–1, bağlar ortalama).
   - Testler: aynı sıralama → 1; ters sıralama → −1; bilinen örnek; bağlar.
5. tools/harita.py
   - `hucre_haritasi(h3_listesi, degerler, cikti_png, baslik, etiketler=None)`: H3 hücre poligonlarını değerle renklendirip PNG yazar (matplotlib; ek paket kurma). Opsiyonel etiket (ör. A–O harfleri). Test: dosya oluşur, boş değil.

## Çıktı
- Yukarıdaki tools/ dosyaları ve tests/test_mesafe.py, tests/test_erisim.py, tests/test_huff_aday.py, tests/test_siralama.py, tests/test_harita.py
- reports/hesaplama-faz2-araclar.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler). Bilinmeyenler: alfa kalibre edilmedi; kuş uçuşu mesafe yürüme ağını temsil etmez.

## Sınırlar
- data/ altına yazma; gerçek veriyle skor üretme. data/firma/ dokunma. Yeni paket kurma (gerekirse raporda belirt ve dur).
