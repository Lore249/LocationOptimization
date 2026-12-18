# Not: Faz 2-4 raporlarındaki market biçimleri nasıl okunmalı

Tarih: 2026-12-17. Dayanak: karar 50 (`tasks/kararlar-faz5.md`). Faz 2-4 dosyaları değiştirilmedi; bu not onlarla birlikte okunur.

## Kısaca
Faz 2-4 raporları "indirim", "süpermarket" ve "mahalle marketi" için ayrı sıralama verir. Bu ayrım **tanım hatası nedeniyle yanıltıcıdır**: A101, ŞOK ve BİM mağazalarının neredeyse tamamı veride "mahalle market" etiketlidir. Bu yüzden "indirim" listesi, indirim zincirlerinin rekabetini göstermez.

## Ne bulundu
Sayılar `reports/hesaplama-faz5-market-bicim.md` dosyasındandır (İstanbul, Overture 2026-11-18).
- Mağazanın biçimi zincir adından değil, yalnızca veri kaynağının kategorisinden atanıyordu. 9.560 mağazanın 126'sı "indirim", 248'i "süpermarket", 9.186'sı "mahalle market" oldu.
- "İndirim" etiketli 126 mağazanın hepsinin zinciri bilinmiyor. A101, ŞOK ve BİM'in 4.510 mağazasının 4.505'i "mahalle market" etiketli.
- Rakip sayısı yalnızca aynı biçimden sayılıyordu. Faz 5'in indirim ve süpermarket ilk 10 listelerindeki 20 hücrenin hepsinde rakip 0 görünüyordu; oysa 10 dakikalık yürüme mesafesinde 18-52 market vardı.

## Faz 2-4'te hangi sonuçlar etkilenir

| Sonuç | Etki |
|---|---|
| İndirim ve süpermarket ilk 20 tabloları, haritaları ve "beyaz alan" yorumları (`reports/rapor-taslak.md`, `reports/model-skor.md`) | Kullanılmamalı. "Aynı formatta rakip yok" ifadesi çevrede market olmadığı anlamına gelmez. |
| Mahalle marketi tabloları | Adı yanıltıcı: pratikte neredeyse bütün marketleri sayar. Yeni tek market tanımıyla yakından örtüşür (Faz 5 aday hücrelerinde Spearman 0,9997; kaynak `reports/model-faz5-market-tek.md`). |
| "Rakip bileşeni seyrek" sınırlılığı (`reports/rapor-taslak.md`, satır 181) | Faz 2-4 oranları (%94,9 / %89,4) bu notta yeniden denetlenmedi; Faz 5 aday hücrelerinde aynı oranlar %94,7 / %89,1. Nedeni yazılmamıştı: zincirler başka biçimde etiketli. |
| Uzman paketleri ve YZ uzman görüşleri | Üç biçimin konumlarına dayanır; indirim ve süpermarket için aynı sınırlılık geçerlidir. |
| Zincir konumlarıyla vekil doğrulama (Faz 3) | Etkilenmez: yalnızca talep bileşenlerini sınar, rakip ve çekim kullanmaz. |

## Yerine ne geçti
Faz 5'ten itibaren tek "Market" endeksi vardır; dört market kategorisindeki bütün mağazalar rakip sayılır (toptan hariç). Sonuçlar: `reports/model-faz5-market-tek.md`. Faz 2-4 sıralamaları yeni tanımla **yeniden hesaplanmadı**.

## Yeni tanımda da kalan sınırlılıklar
- Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez.
- İstanbul'da BİM için yalnızca 75 kayıt var; 3.593 mağazanın zinciri bilinmiyor. Aynı mağazanın çift kaydı ayıklanmadı.
- Sıralama görelidir; ağırlıklar kalibre edilmedi. Ciro ya da müşteri sayısı göstermez.
