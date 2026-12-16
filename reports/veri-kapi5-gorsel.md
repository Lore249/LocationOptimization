# Veri ajanı raporu: Kapı 5 görsel paketi (İstanbul)

## Durum
Değerlendirici KABUL (Tur 2, reports/degerlendirme-kapi5.md); ilk sürüm RED almıştı. Yeni skor ya da model hesabı yok; yalnızca hazır dosyalar okundu.

## Girdi dosyaları
- features/endeks_istanbul_*.parquet (6 dosya), features/yerlesim_istanbul_market.parquet (`skor_ana`)
- data/islenmis/hucre_ilce_istanbul.parquet (yalnızca okunabilirlik denetimi), data/islenmis/ilce_kapsam_istanbul.csv
- features/h3_ozellikler_istanbul.parquet (rakip sayısı), data/ham/sinir/ altındaki ilçe sınır dosyası (Türkçe ilçe adları)
- data/firma/ ve Overture 2026-10-21 dosyaları açılmadı.

## Çıktı dosyaları
- tools/kapi5_gorsel.py, tests/test_kapi5_gorsel.py
- reports/kapi5-ilk10-istanbul.md, reports/kapi5-ilk10-istanbul.png, reports/kapi5-ayrisma-istanbul.png

## Ne yapıldı
Altı endeksin ilk 10 hücresi (sıra artan, eşitlikte h3 artan) ve market için iki skorun ayrıştığı 10 + 10 hücre (kural rapor dosyasında) tabloya ve haritaya döküldü. Zemin: harita.py gri tonlu hücre zemini yaklaşımı; ilçe sınırı hücre atamasından türetildi; OSM verisi alınmadı. Yeni veri kaynağı indirilmedi; data/KUNYE.md'ye satır eklenmedi.

## Doğrulama
- tests/test_kapi5_gorsel.py: 20 test geçti (ilk 10 seçimi, eşitlikte belirlenimci sıra, ayrışma seçimi, küme bulma, etiket kutusu ile hücre çakışma denetimi ve yerleştirme, uçtan uca çizim, rakip sayısı biçimi).
- İlk sürümde etiketler yakın hücrelerin üstüne biniyordu (mahalle market panelinde 2-7. sıra hücreleri etiketlerin altında kalıyordu; market indirim ve ayrışma A panelinde de benzer sorun vardı). Değerlendirici buldu; düzeltildi: kümelenen hücreler için yakın plan panelleri eklendi, etiketler hiçbir hedef hücreyi örtmeyecek biçimde yerleştiriliyor ve çizimden sonra kod bağımsız denetliyor (çakışmada PNG yazılmaz). Yeni PNG'ler Read ile açılıp numaralı hücreler tek tek kontrol edildi (ilk 10 haritasında 60, ayrışma haritasında 20 hücre). İstisna: A8 (Maltepe) genel görünümde yalnızca siyah bir nokta olarak görünür, dolgusu seçilmez; yeri çizgiyle ve tablodaki koordinatla bellidir.
- Ad taraması: TEMİZ (bulgu yok).
- Tam pytest: 761 test geçti (değerlendirici Tur 2'de bağımsız çalıştırdı).

## Bilinmeyenler ve riskler
- PNG dosya adları görev metnindeki adlarla verildi (bölge var, yıl yok).
- Harita zemini, mahalle market endeks dosyasındaki ham nüfus bileşenidir; tüm panellerde ortaktır.
- İlçe adları Türkçe yazımla gösterilir (kaynak: sınır dosyasının adm2_name1 alanı, tools/endeks_calistir.py ilce_adlari). Bileşen adları (katki_*) ham dosyadaki aksansız adlarla.
- Market tablolarındaki rakip sayısı (features/h3_ozellikler_istanbul.parquet): 0 ise rakip gerçekten mi yok, veri mi eksik, bilinmiyor.
- Uydu görüntüsü bağlantıları Google Haritalar'a gider; hücrelerin gerçek kullanımı yalnızca kullanıcının gözle bakışıyla anlaşılır, bu dosyalar yorum yapmaz.
