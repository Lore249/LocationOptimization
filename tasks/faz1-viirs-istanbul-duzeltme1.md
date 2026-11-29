# Düzeltme 1: faz1-viirs-istanbul (yalnızca rapor metni)

Sorumlu: veri-ajani. Kaynak: reports/degerlendirme-faz1-viirs-istanbul.md (Karar: RED, tur 1/2). Veri doğru bulundu; YENİDEN ÇEKİM YAPMA, PNG/TIF/KUNYE'ye dokunma. Yalnızca reports/veri-viirs-istanbul.md.

## Zorunlu
1. "Tek piksel aşırı değer" ifadesini kaldır; yerine python ile ölçtüğün değerleri yaz (yorum yok): maks pikselin merkez koordinatı, en büyük 5 değer ve konumları, 100'den büyük piksel sayısı, p99.9 değeri. (Değerlendirici: maks merkez ≈ 28.975002 D, 41.004166 K; ilk 4 en büyük değer aynı 3×3 blokta, komşular 202–285; >100 piksel 415; p99.9 177.94.)
2. Ölçek notuna ekle (python ile hesapla): GeoTIFF'in tüm piksel ortalaması bbox dışındaki ≈ yarım piksellik kenar halkasını da içerir; merkezi bbox içinde kalan piksellerin ortalamasını ayrıca yaz (değerlendirici: 19.113; EE doğal ızgarada bbox 19.140; 500 m ölçekte 19.223). Kalan farkın ölçekten geldiğini yalnızca ölçüm tanımı olarak belirt.
3. Betiklerin JSON çıktısını OLDUĞU GİBİ koy (ters eğik çizgi kaçışlarını düzenleme). 2023 PNG'nin üzerine yazılmadan önceki değiştirilme zamanını ve boyutunu ekle (önceki çalıştırmadan bildiğin değer: 34 862 bayt, 13:45:03; Faz 1 ilk hali 13:18:00).

## Sınırlar
- Yorum yok. data/, reports/*.png, data/KUNYE.md'ye dokunma. EE çalıştırma. data/firma/ dokunma.
