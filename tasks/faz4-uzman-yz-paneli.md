# Görev: faz4-uzman-yz-paneli — YZ uzman paneli (kör paket, mahalle marketi)

Kaynak: kullanıcı talebi (2026-11-30/12-01). Kapı 4 onaylı (commit 11f90cb). Kullanıcı kararı: yalnızca mahalle marketi paketi (3 çağrı).
Bu bir "YZ uzman paneli"dir; insan uzman doğrulaması DEĞİLDİR ve raporda öyle sunulmaz. İnsan uzman değerlendirmesi (kullanıcı kararıyla proje sonunda) ayrıca beklenmektedir.

## Adım 1 — uzman alt ajanı (3 bağımsız çağrı)
- Roller: (1) perakende gayrimenkul danışmanı, (2) market zinciri saha müdürü, (3) şehir plancısı.
- Her çağrıya YALNIZCA paket yolu ve rol verilir: reports/uzman-paketi/mahalle_market/uzman-paketi.md (+ aynı klasördeki iki harita PNG'si). Skor, sıra, katman veya reports/uzman-anahtar.md VERİLMEZ.
- Not: kullanıcının yazdığı "reports/uzman-paketi.md" yolu yoktur; paketler format başına reports/uzman-paketi/<format>/ altındadır.
- Pakette mahalle adı yok; konumlar A–Y harfi + enlem/boylam. Ajan semti biliyorsa tahmin eder; emin değilse "Tanımıyorum" listesine alır.
- Çıktılar: reports/uzman-yz-perakende-gayrimenkul-danismani.md, reports/uzman-yz-market-zinciri-saha-muduru.md, reports/uzman-yz-sehir-plancisi.md.
- Körlük sınırı: uzman ajanının Read aracı var; anahtar dosyasına erişmemesi talimatla sağlanır, teknik olarak engellenmez. Raporda belirtilir.

## Adım 2 — hesaplama-ajani: uyum
- Her YZ çıktısının sıralaması ile sistem sırası (reports/uzman-anahtar.md, mahalle_market bölümü; harf → sira) arasında Spearman uyumu; yalnızca sıra verilen (tanınan) konumlar; "Tanımıyorum" konumları hesaba GİRMEZ. Her çıktı için kullanılan konum sayısı n.
- Ek (bilgi): katman (yüksek/orta/düşük) bazında YZ sıralamasının ortalaması; üç YZ çıktısı arasındaki ikili Spearman (ortak tanınan konumlar üzerinden); küçük n uyarısı.
- tools/siralama.py spearman fonksiyonu kullanılır (testli).
- Ek (harita sızıntısı kontrolü, 2026-12-01): üç uzman da paket haritalarındaki gölgelemenin 10 dk yürüme nüfusunu gösterdiğini ve sıralamalarını etkilemiş olabileceğini bildirdi. Bu nüfus değişkeni skorun girdisidir. Haritadaki değişken features/ içinde bulunabiliyorsa: (a) her YZ sıralaması ile bu nüfus değişkeninin sırası arasında Spearman, (b) sistem sırası ile aynı değişken arasında Spearman (aynı n konum). Böylece YZ–sistem uyumunun ne kadarının haritadaki tek değişkenden gelebileceği görülür. Değişken bulunamazsa bunu raporda belirt, uydurma.
- Çıktı: reports/uzman-yz-uyum.md — başlık ve özet "YZ uzman paneli" etiketli; "insan uzman doğrulaması değildir" uyarısı; n, Spearman, sınırlılıklar (YZ'nin koordinattan semt tahmini; konum tanıma hataları; YZ'lerin ortak eğilimleri; körlüğün talimata dayanması; tek format).
- Anahtar dosyası reports/uzman-anahtar.md .gitignore'dadır; uyum raporuna harf→h3 eşleşmesi veya sistem sırası listesi YAZILMAZ (yalnızca toplu ölçüler).

## Adım 3 — degerlendirici
Çıktıları denetler (körlük, sayıların yeniden hesabı, etiketleme).

## Kullanıcı kararı (2026-12-01)
- Paket haritalarındaki 10 dk yürüme nüfusu gölgesi insan uzman paketinde de KALACAK (kaldırılmayacak). İnsan uzman formları gelince uyum raporunda bu kısmi sızıntı sınırlılık olarak yazılır; YZ panelindeki gibi nüfus sabit tutularak kısmi Spearman da verilir.

## Sınırlar
- Siyasi veri, ciro yok. data/firma/ dokunma. Uzman ajanlarına skor/anahtar verme.
