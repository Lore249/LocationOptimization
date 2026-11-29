# Düzeltme 1: faz2-harita (madde 1–3, skor haritaları)

Sorumlu: veri-ajani. Kaynak: reports/degerlendirme-faz2-harita.md (Karar: RED, tur 1/2). İçerik doğru bulundu (12 PNG araçla piksel piksel yeniden üretildi; etiketler doğru hücrede); sorun ilk-20 etiketlerinin okunamaması / birleşip sahte sayı gibi görünmesi.

## Yapılacak (YALNIZCA tools/harita.py ile; araç yetmezse dur ve "araç eksik" yaz)
1. Her format için okunur ilk-20 görünümü: `cok_panel_yakin` ile 20 panel — vurgu = sıra 1–20 hücreleri, vurgu_etiket = sıra numarası ("1" … "20"), arka plan = aday hücrelerin skoru, arka_etiket = "fırsat skoru", yaricap_m = 1000 (ya da okunurluk için seçtiğin değer; rapora yaz), sutun = 5. Dosya: reports/harita_ilk20_<format>_paneller_istanbul_2025.png. Panel başlığı yalnızca sıra numarası; ilçe/mahalle adı YOK.
2. Mevcut 12 PNG kalır (şehir ölçeği genel konumu gösterir). Raporda ilk-20 ve ilk-20 yakın PNG'leri için "etiketler üst üste binebilir; sıra numaraları için _paneller PNG'sine ve aşağıdaki tabloya bakın" notu.
3. TÜM PNG'lere (15) Read ile görsel olarak bak; her ilk-20 haritası için okunamayan / birleşen / görünmeyen etiketleri sıra numarasıyla listele (değerlendiricinin bulguları: indirim yakın 2+1 "21", 20+19 "209", 18+12 "182"; indirim tam harita 1–12 okunmuyor; süpermarket yakın 11+2 "112"; mahalle market yakın 1. sıra görünmüyor — kendin doğrula). Panel PNG'lerinde 20 numaranın hepsinin okunur olduğunu teyit et.
4. reports/veri-faz2-harita.md: başa "Düzeltme 1"; format başına 20 satırlık tablo: sira, h3, lat, lng, sira_p5, sira_p95, ayirt_edilemez (models/skor_<format>.parquet'ten, python ile); Bilinmeyenler'e "şehir ölçeğindeki haritalar yalnızca genel konumu gösterir; belirsizlik haritalarının renk ölçeği formatlar arasında farklıdır (maks 1.249 / 1.231 / 2.680)".

## Sınırlar
- Yorum yok. Skor dosyalarını değiştirme. Dış servis yok. data/firma/ dokunma. Uzman paketi haritaları (madde 4–5) hâlâ BEKLİYOR.
