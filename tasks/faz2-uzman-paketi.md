# Görev: faz2-uzman-paketi — 3-5 uzman için kör (puansız) değerlendirme paketi

Sorumlu: model-ajani (seçim, paket metni, formlar, anahtar, zip) + veri-ajani (haritalar, tools/harita.py ile). Denetim: degerlendirici.
Önkoşul: faz2-skor + faz2-skor-revizyon1 KABUL. Birim ve format kararları verildi (aşağıda).
Kullanıcı talepleri (2026-11-29): "paketi hazırla, uzmanı ben bulurum, paketi bana at" ve "3-5 uzmanın kör değerlendirmesi için paket hazırla; en yüksek 15, orta 5 ve en düşük 5 mahalleyi karışık sırayla, puansız listele; her uzman için boş bir sıralama formu ekle; gerçek sırayı ayrı bir dosyada tut (reports/uzman-anahtar.md), pakete koyma".
Uzmanları kullanıcı bulur ve paketi KENDİSİ iletir; ajanlar paketi hiçbir yere göndermez.

## Birim ve format (kullanıcı kararı 2026-11-29)
- Birim: H3 res-9 hücresi (seçenek B). Pakette "konum" olarak geçer; mahalle/ilçe adı YAZILMAZ (uydurma yok). İleride sınır verisiyle A veya A+B'ye geçilebilir (ayrı görev).
- Format: ÜÇ AYRI PAKET — indirim, supermarket, mahalle_market. Her paket kendi formatının skor dosyasından (models/skor_<format>.parquet, ±%20) seçilir ve yönergede o format adı geçer ("yeni bir İNDİRİM MARKETİ / SÜPERMARKET / MAHALLE MARKETİ açmak için"). Harfler her pakette ayrı karıştırılır (paketler arası aynı harf aynı konum DEĞİLDİR; bunu yönergeye yazma, anahtarda belirt).

## Seçim (model-ajani)
1. Güncel (±%20) skor dosyasından: en yüksek 15 (sira 1–15), orta 5 (sira yüzdeliği 0,45–0,55 aralığından rastgele), en düşük 5 (son %10'dan rastgele; nüfusu çok düşük/kenar birimlerden kaçınmak için nufus_10dk ≥ aday evren ortancası şartı). Seçilen birimler arasında en az 500 m mesafe şartı (aynı yerin komşu hücreleri tekrar etmesin; şart ilk-15'i bozarsa sıradaki uygun birim alınır ve rapora yazılır). Seed 20261129 (format başına aynı seed).
2. Her formatta 25 birimi karıştır (aynı seed) ve A–Y harfleri ver.
3. Not: katmanlar 15/5/5 olduğu için uzman "çoğunluğun iyi" olduğunu tahmin edebilir; pakette katman oranı YAZILMAZ.

## Paket (uzmana gidecek) — reports/uzman-paketi/<format>/ (her format için aynı içerik)
SKOR, SIRA, KATMAN, BİLEŞEN DEĞERİ, h3 KİMLİĞİ YOK.
- uzman-paketi.md: kısa, sade Türkçe yönerge: "Aşağıdaki 25 konumu, yeni bir MAHALLE MARKETİ açmak için en uygundan (1) en uygunsuza (25) sıralayın. Ciro veya satış tahmini istemiyoruz; yerel bilginize göre göreli bir sıralama yeterli. Emin olmadığınız konumlara not düşebilirsiniz. Lütfen başka uzmanlarla konuşmadan doldurun." Her harf için: enlem, boylam (5 ondalık), Google Maps bağlantısı (https://www.google.com/maps?q=<enlem>,<boylam>). Semt adı bilinmiyorsa YAZMA (uydurma).
- uzman-haritasi.png: 25 konum harflerle, İstanbul genel görünümü (veri-ajani, tools/harita.py).
- uzman-yakin-gorunum.png: çoklu panel, her harf için ≈2 km çevre (çevre hücreler nüfusa göre gri ton; dış servis / karo indirme YOK).
- formlar: uzman-formu-1.csv … uzman-formu-5.csv (5 adet; 3-5 uzman için) — sütunlar: harf, uzman_sirasi (boş), not (boş); üstte "Uzman kodu: U1 … U5" satırı (isim yok). UTF-8 BOM'lu.
- reports/uzman-paketi-<format>.zip (3 zip): o formatın paket klasöründeki dosyaların hepsi (anahtar HARİÇ).

## Anahtar (uzmana GİTMEZ) — reports/uzman-anahtar.md (kullanıcının istediği yol; format başına ayrı bölüm) + models/uzman-anahtar.json (makine okunur kopya)
format → harf → h3, lat, lng, katman (yüksek/orta/düşük), skor, sira, sira_p5, sira_p95, p_ilk20. Anahtar reports/uzman-paketi/ KLASÖRÜNÜN DIŞINDA durur ve zip'e GİRMEZ.

## Kontrol (başarı ölçütü: paketten sistem sırası anlaşılmıyor; anahtar ayrı)
- Paket klasöründeki ve zip içindeki hiçbir dosyada skor/sıra/katman/h3/bileşen bilgisi olmadığını kodla doğrula (grep: "skor", "sira", "sıra" (yönerge cümlesi dışında), "katman", "yuksek/orta/dusuk", h3 kimlikleri). PNG başlık/lejantında yalnızca harf ve "nüfus".
- Harf sırası ile sistem sırası arasında Spearman'ı hesapla ve |ρ| küçük olduğunu raporla (karıştırmanın sızdırmadığını göster).
- Zip'i aç, dosya listesini doğrula, anahtarın zip'te olmadığını göster.
- Uzman formları geldiğinde (ayrı görev): her uzman için anahtarla Spearman, uzmanlar arası uyum (Kendall W), katman ayırma başarısı (tools/siralama.py; gerekirse testli fonksiyon).

## Rapor
reports/model-uzman-paketi.md (rapor sözleşmesi) + reports/veri-uzman-haritalari.md.

## Sınırlar
- Paketi dışarı gönderme. data/firma/ dokunma; siyasi veri yok; ciro yok. Skor dosyalarını değiştirme.
