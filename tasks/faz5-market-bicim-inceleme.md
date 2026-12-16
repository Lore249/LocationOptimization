# Görev: faz5-market-bicim-inceleme (Kapı 5 öncesi teknik inceleme)

Tarih: 2026-12-16. Sorumlu: hesaplama-ajani. Denetim: degerlendirici. İsteyen: kullanıcı (Kapı 5 bu sonuç gelmeden kararlaştırılmaz).

## Soru
İndirim ve süpermarket endekslerinin ilk 10 hücresinde rakip sayısı hep 0. Neden: gerçekten rakip yok mu, yoksa indirim zincirleri (A101, ŞOK, BİM) "mahalle market" biçimine mi düşüyor?

## Kesin sınırlar
- Veri, endeks, özellik, profil ve ağırlık dosyaları **değişmez** (salt okunur). `features/`, `models/profiller/`, `models/agirliklar.json`, `data/` altına yazılmaz.
- Senaryo hesapları bellekte yapılır; yalnızca özet sayılar yazılır.
- Senaryolar **yaya akışı, yerleşim modeli ya da başka bir test sonucuyla karşılaştırılmaz**; sonuca bakarak tanım seçilmez.
- Overture 2026-10-21 dosyaları ve `data/firma/` açılmaz. İşletme adı yazılmaz; zincir marka adları serbest (kural 14). Ciro yok.

## Girdi
- `data/ham/overture/marketler_istanbul_bbox_2026-11-18.parquet` (zincir, format, nokta_turu)
- `features/h3_ozellikler_istanbul.parquet`, `features/endeks_istanbul_market_*.parquet`, `models/profiller/market.json`, `models/agirliklar.json`
- Kod: `tools/poi_cek.py` (FORMAT_ESLEME), `tools/ozellik_calistir.py`, `tools/huff_calistir.py`, `tools/huff.py`, `tools/endeks.py` ve `tools/endeks_calistir.py`
- Karar izi: `tasks/faz1-araclar.md`, `tasks/faz1-araclar-degisiklik1.md` (madde 2), `tasks/faz2-kararlar.md` (K5, K9), `reports/rapor4.md`, `reports/model-araclar.md` (zincir × format tablosu), `reports/rapor-taslak.md:181`

## A. Doğrulama (kullanıcının üç sorusu)
1. **Zincir × biçim çapraz tablosu:** bütün zincirler ve "bilinmiyor"; toptan noktalar ayrı. Ayrıca `taxonomy.primary` × zincir tablosu. A101, ŞOK, BİM, Migros, CarrefourSA satırları öne alınır; her biçimin kaçının zinciri bilinen, kaçının bilinmeyen olduğu yazılır.
2. **Rakip = 0 oranı:** `rakip_10dk_indirim`, `rakip_10dk_supermarket`, `rakip_10dk_mahalle_market` için (a) 18.071 aday hücrede, (b) o biçimin kendi endeksinin ilk %10'unda (1.807 hücre; eşitlik kuralı yazılır), (c) kendi ilk 10'unda.
3. **Asıl kontrol:** indirim ve süpermarketin ilk 10'undaki 20 hücrenin her biri için 10 dk içindeki **bütün** mağaza sayısı (toptan hariç) ve bunun A101, ŞOK, BİM, Migros, CarrefourSA, diğer zincir, bilinmeyen dağılımı.
4. **Karar izi:** biçim tanımı hangi kodda, hangi görev ve kararda; kim, ne zaman onayladı; "A101, ŞOK, BİM mahalle markete düşüyor" sonucu karar sırasında ya da sonra kullanıcıya açıkça yazılmış mı? Dosya ve satır ver. Bulunamazsa "yazılı kayıt bulunamadı" de, tahmin yazma.

## B. Seçeneklerin etkisi (karar için; hiçbir dosyaya uygulanmaz)
Senaryolar sonuçtan önce burada sabittir:
- **S0:** bugünkü tanım. Önce bellekte yeniden üretilir ve endeks dosyalarıyla aynı çıktığı gösterilir (en büyük mutlak fark). Aynı çıkmazsa dur, raporla.
- **S1, zincire göre biçim:** BİM, A101, ŞOK → indirim; Migros, Macrocenter, CarrefourSA → süpermarket; geri kalanlar bugünkü kategori kuralında. Bu eşleme senaryo varsayımıdır (aynı zincirin küçük ve büyük mağazaları ayrılmaz).
- **S2, bütün marketler rakip:** üç biçimde de rakip sayısı ve Huff çekimi bütün mağazalarla (toptan hariç) hesaplanır. Üç biçimin endeksi aynı çıkıyorsa bunu yaz.

S1 ve S2'de yalnızca `rakip` ve `cekim` bileşenleri yeniden hesaplanır; ağırlık, alfa (1,8), yarıçap ve normalizasyon aynı kalır. Her biçim ve senaryo için S0'a göre: biçim başına mağaza sayısı; rakip = 0 oranı (aday, yeni ilk %10); Spearman; ilk 10, ilk 20 ve ilk %10 ortaklığı; yeni ilk 10'un ilçe dağılımı; S0 ilk 10'un yeni sıraları.

Etkilenen donmuş işler listelenir (hesap yok): ileriye dönük kayıt, 5.4 etiketleri, yaya akışı testi, Kapı 5 paketi, Faz 2-4 raporu.

## Çıktı
- `tools/market_bicim_inceleme.py` (`--sehir` parametreli, çalışınca yalnızca aşağıdaki iki dosyayı yazar), `tests/test_market_bicim_inceleme.py`
- `models/market_bicim_inceleme_istanbul.json` (özet sayılar)
- `reports/hesaplama-faz5-market-bicim.md`: ilk yarım sayfada sade dille yanıt; ardından tablolar, karar izi, seçenek etkileri, bilinmeyenler. "Hatalı" ya da "doğru" hükmü ve öneri yazılmaz; bulgu yazılır, kararı kullanıcı verir.

## Başarı ölçütü
A1-A4 ve B kodla üretilmiş; S0 sağlaması geçmiş; tam pytest geçiyor; `tools/ad_taramasi.py` TEMİZ; korunan dosyaların SHA'sı değişmemiş (`tools/ileriye_kayit.py --sehir istanbul --dogrula`). Commit yok.
