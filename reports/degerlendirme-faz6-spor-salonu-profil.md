Karar: KABUL

# Değerlendirme: Faz 6.2b 1. adım — spor salonu profil taslağı (İstanbul)

Tarih: 2026-12-19. Değerlendirici. Görev: `tasks/faz6-spor-salonu-profil.md` (b06f079). Ajan raporu: `reports/model-faz6-spor-salonu-profil.md`. Bağlam: karar 45, 52, 53 (`tasks/kararlar-faz5.md`); `tasks/faz6-gorevler.md` 6.2 ve 6.2b.

## Denetim maddeleri ve kanıt

1. **Endeks, sıralama, harita ve örnek üretilmemiş: GEÇTİ.** `git status --short --untracked-files=all` içinde spor salonuna ait yalnızca görevde sayılan altı dosya var (profil, kalite kuralı, sayım JSON, araç, test, rapor). Proje genelinde `*spor*` araması (git dışı dahil) ek dosya bulmadı. `gecici/spor_salonu/` içinde yalnızca `bagimsiz.py` ve `sayim_istanbul.json` var; örnek ya da adlı tablo yok. `data/uygulama/istanbul/` altındaki bölge dosyaları dört iş türüne ait ve 6.1 görevinin dosyaları; spor salonu dosyası yok.

2. **Sayımlar bağımsız olarak yeniden yapıldı: GEÇTİ.** Betik `gecici/degerlendirme-spor/bagimsiz_sayim.py`: pyarrow, shapely, scipy cKDTree (3B birim vektör, kiriş uzaklığı, R = 6.371.008,8 m). Ajanın kullandığı `kategori_say` ve geopandas kullanılmadı. Okunan sütunlar `geometry`, `taxonomy` ve `operating_status`; ad sütunu okunmadı. Sonuçlar:
   - Kaynak 432.226 satır; `gym` 4.426; `operating_status` hepsi boş (4.426).
   - H3 tablosunda (çözünürlük 9, 40.132 hücre) 4.426 kayıt var; aday hücrelerde 4.341; dolu hücre 2.485; hücre başına en çok 14.
   - Aday 18.071 hücre. 10 dk (615,38 m) içinde sıfır `gym` olan hücre 10.755 (%59,52). Ortalama 2,416; medyan 0; p75, p90 ve p95 sırasıyla 3, 8 ve 13; en çok 72.
   - Yakın kategoriler: `pilates_studio` 858, `sport_or_fitness_facility` 436, `yoga_studio` 141, `fitness_center` 0.
   Hepsi `models/spor_salonu_sayim_istanbul.json` ve raporla birebir aynı.

3. **Profil şeması ve içerik: GEÇTİ.**
   - Üst düzey anahtarlar mevcut beş profille (`models/profiller/*.json`, `models/profiller_v2/market.json`) aynı (fark kümesi boş).
   - Bileşenlerde ek olarak `ozellik_sutunu` ve `ozellik_dosyasi` alanları var. Bunlar yalnızca bilgi amaçlı; `endeks.sutun_coz` ve `profil_oku` bu alanları okumuyor.
   - Ağırlıklar 0,35 + 0,15 + 0,10 + 0,15 + 0,25 = 1,00. `agirlik_toplami` 1,0. İşaretler `ISARETLER` içinde; tek `-` rakipte.
   - Bütün ağırlıklar `"varsayilan"` ve `durum` = "taslak, kullanıcı onayı bekliyor". `profil_oku` taslağı `EndeksHatasi` ile reddediyor (test).
   - Her gerekçe tek cümle ve "varsayım, atıf yok" diye açıkça yazılmış. Rakip yönü kullanıcı kararı olarak, ağırlığı varsayım olarak ayrı ayrı belirtilmiş.
   - Yasak kökler (doğrulandı, güven, olasılı, doğruluk yüzdesi, model destekli) altı dosyanın hiçbirinde geçmiyor. Tek eşleşme testteki yasak listesi. "Doğrulanmamış" ifadesi serbest.
   - Sıra aralığı kuralı (1.000 deneme, seed 20261208, 0,8-1,2 ve geniş 0,5-1,5) `tools/endeks_ozgu.py:35`, `tools/endeks_calistir.py:25-26` ve `tools/skor_calistir.py:67` ile aynı.

4. **Kalite kuralı karar 53 ve 6.2 ile tutarlı: GEÇTİ.**
   - 40/50 altı sonucu "yalnızca endeks" ve Zayıf veriyor (karar 53; 6.2 Zayıf maddesi "6.2b kalite kontrolü 40/50'yi geçmeyen iş türü").
   - 40/50 ve üstünde "Henüz sınanmadı" çıkıyor; 6.2 bu etiketi "sonuç dosyasında anahtarı olmayan iş türü, ör. spor salonu" diye tanımlıyor. Çelişki yok.
   - Seed değerleri 20261221 ve 20261222; bunlar projede başka bir örneklemede kullanılmıyor. Tek eşleşme `tests/test_geriye_test.py:586`'daki uydurma test seed'i.
   - Eşik 5.4a ile aynı (`tasks/faz5-yerlesim-a.md:23`). `ornek_sec` ve `uygun_ornek` mevcut (`tools/yerlesim_pozitif.py:98,109`).

5. **Ağırlık soruları: GEÇTİ.** Üç soru var; her birinde öneri ve gerekçe bulunuyor. Gerekçeler noktalı virgülle bağlı uzun tek cümleler.

6. **Ad, ciro, kira, siyasi veri ve korunan dosyalar: GEÇTİ.**
   - Yeni dosyalarda işletme adı yok; sayım JSON'u yalnızca sayı ve kategori kodu içeriyor. Testte gerçek ad yok.
   - "kira" yalnızca `dislanan_ozellikler` içinde (karar 8). "ciro" ve "siyasi" yalnızca "kullanılmadı" cümlelerinde geçiyor.
   - `git diff --stat HEAD -- tools/market_tek.py tools/geriye_test_market_tek.py models/profiller models/profiller_v2/market.json` boş döndü. İzlenen dosyalardaki tek değişiklik `data/KUNYE.md`; bu, başka bir görevin (6.2c) değişikliği.

7. **Testler ve ad taraması: GEÇTİ.**
   - `.venv/Scripts/python.exe -I -m pytest -q tests/test_spor_salonu.py`: 10 test geçti.
   - Tam `pytest -q`: 901 test geçti (4 dk 34 sn). Ajanın yazdığı 860 ile arasındaki fark, başka ajanların yeni test dosyalarındaki 41 testle (`tests/test_bolge.py`, `tests/test_yas_katmani.py`) açıklanıyor.
   - `tools/ad_taramasi.py`: "AD TARAMASI: TEMİZ (bulgu yok)".

## Gözlemler (RED gerekçesi değil; yöneticiye)

- `tasks/faz6-gorevler.md` 6.2b 1. adımda okul yoğunluğu da geçiyor ve nüfus, ulaşım, ofis ve okul bileşenlerinin "yönü açıkça sorulur" deniyor. Görev dosyası okulu bileşen listesine koymadığı için profilde okul yok; `bekleyen_bilesenler` içinde de anılmamış. Ajan görev dosyasına uymuş. Kullanıcıya sunulurken okulun dışarıda kaldığı ve "+" yönlerinin varsayım olduğu belirtilmeli.
- 6.2'deki Zayıf metni ("…şu basit temel çizgilerin altında kaldı") temel çizgi sonucuna göre yazılmış. Spor salonu kalite kontrolünü geçemezse bu metin uymaz; 6.2'ye bu durum için ayrı bir metin gerekir. Bu, görev listesindeki bir eksik, ajanın hatası değil.
- Kalite kuralı dosyası henüz commit edilmedi. Kural gereği örnek çekilmeden önce commit edilmeli.

## Düzeltme listesi
Yok (KABUL).

## Geçici dosyalar
- `gecici/degerlendirme-spor/bagimsiz_sayim.py` (bağımsız sayım betiği; git dışı, `.gitignore:36`).

## Kullanıcıya bakılacaklar
1. Beş varsayılan ağırlık (nüfus 0,35; ofis 0,15; ulaşım 0,10; ışık 0,15; rakip −0,25): hiçbirinin kaynağı yok. Onay sizin kararınız.
2. Okul yoğunluğu bileşeni taslakta yok (6.2b'de anılıyordu). Dışarıda kalması uygun mu?
3. `sport_or_fitness_facility` (436 kayıt) tanım gereği dışarıda; bu yüzden rakip sayısı eksik olabilir.
