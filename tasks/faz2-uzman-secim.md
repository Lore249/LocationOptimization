# Görev: faz2-uzman-secim — uzman paketleri için seçim, metin, formlar ve anahtar (harita ve zip hariç)

Sorumlu: model-ajani. Denetim: degerlendirici.
Önkoşul: faz2-skor + revizyon1 KABUL (reports/degerlendirme-faz2-skor.md).
Ayrıntılı kurallar: tasks/faz2-uzman-paketi.md (seçim, paket içeriği, anahtar, sızıntı kontrolü). Bu görev o dosyanın HARİTA ve ZIP DIŞINDAKİ kısmıdır; haritaları veri-ajani (tasks/faz2-harita.md), zip'i bu görevin devamı olarak sen yapacaksın (haritalar KABUL aldıktan sonra ayrı mesajla).

## Yapılacak (üç format: indirim, supermarket, mahalle_market)
1. Seçim (faz2-uzman-paketi.md "Seçim"): 15 yüksek / 5 orta / 5 düşük; en az 500 m kuralı; seed 20261129; karıştır; A–Y.
2. models/uzman-secim.json: format → [{harf, h3, lat, lng}] (yalnızca harita için; skor/sıra/katman YOK).
3. reports/uzman-paketi/<format>/uzman-paketi.md: yönerge (format adıyla) ve konum listesi (harf, enlem, boylam 5 ondalık, Google Maps bağlantısı). Harita dosyalarına göreli bağlantı (uzman-haritasi.png, uzman-yakin-gorunum.png) — dosyalar henüz yoksa bağlantı yine yazılsın.
4. reports/uzman-paketi/<format>/uzman-formu-1.csv … -5.csv (UTF-8 BOM; "Uzman kodu: U1…U5"; harf, uzman_sirasi, not).
5. Anahtar: reports/uzman-anahtar.md (format başına bölüm; harf → h3, lat, lng, katman, skor, sira, sira_p5, sira_p95, p_ilk20; "paketler arası aynı harf aynı konum değildir" notu) ve models/uzman-anahtar.json.
6. Sızıntı kontrolü (paket klasörlerinde, kodla): "skor", "katman", "yuksek/yüksek", "orta", "dusuk/düşük", h3 kimlikleri, sıra değerleri bulunmuyor (yönergedeki "sıralayın" fiili hariç); harf sırası ile sistem sırası Spearman |ρ| (format başına).
7. Rapor: reports/model-uzman-paketi.md (rapor sözleşmesi).

## Sınırlar
- Paketi dışarı gönderme. Semt/mahalle adı uydurma. Skor dosyalarını değiştirme. data/firma/ dokunma; siyasi veri yok; ciro yok.
