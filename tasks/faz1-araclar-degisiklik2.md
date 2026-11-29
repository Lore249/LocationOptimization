# Değişiklik 2: faz1-araclar — mağaza dışı kayıtlar ve toptan etiketi (kullanıcı kararı 2026-11-28)

Sorumlu: model-ajani. Denetim: degerlendirici.
Önkoşul: tasks/faz1-araclar-degisiklik1-duzeltme1.md tamamlanmış olmalı.

## Kullanıcı kararı
Yöneticinin önerisi onaylandı: mağaza OLMAYAN kayıtlar yazılı bir anahtar kelime listesiyle market verisinden çıkarılsın; toptan / cash & carry noktaları çıkarılmasın, ayrı etiketle tutulsun (rakip sayımına girip girmeyeceği sonra karar verilecek).

## Yapılacak (tools/poi_cek.py)
1. **Mağaza dışı süzgeç:** normalize edilmiş ad (names.primary; Değişiklik 1'deki normalizasyon) aşağıdaki anahtar kelimelerden birini TAM KELİME olarak içeriyorsa kayıt market alt kümesinden ÇIKARILIR. Liste betikte sabit tablo olsun, raporda tam yazılsın:
   - genel mudurluk, genel merkez, bolge mudurlugu, mudurlugu, merkez ofis, ofis, marketing, group, gmbh, online, sanal market, sanalmarket, dagitim merkezi, depo, lojistik
   - Değerlendiricinin raporundaki 8 mağaza dışı örnekle (reports/degerlendirme-faz1-araclar-degisiklik1.md) listeyi doğrula; listede eksik kalan yaygın bir ifade görürsen ekleme yapma, raporda "önerilen ek" olarak yaz.
   - Süzgeç TÜM market kayıtlarına uygulanır (zincir_kaynak ne olursa olsun) — yalnızca isim kuralı kayıtlarına değil.
2. **Toptan etiketi:** yeni sütun `nokta_turu`: "toptan" | "magaza". Normalize ad şu ifadelerden birini tam kelime olarak içeriyorsa "toptan": toptan, toptanci, cash carry, cash and carry, gross market, grossmarket, grosmarket. Diğerleri "magaza". Liste betikte sabit, raporda tam.
   - Format sütunu DEĞİŞMEZ (kategori kuralı). nokta_turu ayrı bir boyuttur.
3. Mağaza dışı süzgeç ile toptan etiketi çakışırsa (örn. "Metro Grosmarket Genel Merkez") mağaza dışı kazanır (çıkarılır).
4. Testler (tests/test_poi_cek.py): "Metro Genel Merkez" → çıkarılır; "A101 Avrupa Bölge Müdürlüğü" → çıkarılır; "Migros Sanalmarket" → çıkarılır; "Metro Cash & Carry Bayrampaşa" → toptan; "Migros Kıraç Toptan" → toptan; "A101 Kadıköy" → magaza; "Ofisim Market" → kelime sınırı doğru uygulanıyor mu (ofis ≠ ofisim). `python -m pytest -q` geçer.
5. Mevcut places dosyasından market parquet'ini yeniden üret (indirme yok).

## Rapor (reports/model-araclar.md başına "Değişiklik 2")
Kodla üretilmiş (komut + gerçek çıktı):
- çıkarılan mağaza dışı kayıt sayısı, zincir_kaynak ve zincir kırılımıyla; çıkarılan tüm adların listesi (sayı küçükse tamamı)
- yeni market satır sayısı (eski 9.646)
- nokta_turu dağılımı; toptan kayıtların zincir kırılımı
- güncel zincir sayım tablosu, zincir "bilinmiyor" oranı, zincir_kaynak dağılımı, format dağılımı
- eski → yeni sayılar tablosu
- Bilinmeyenler: anahtar kelime listesinin kapsamı (gözden kaçan mağaza dışı kayıt olabilir), H3 tablosunda market_toplam'ın toptan noktaları da içereceği (ayrı sütun gerekirse araç değişikliği gerekir).
- Rapordaki geçmiş/güncel ayrımını koru (Değişiklik 1 düzeltmesinde kurulan yapı).

## Revizyon A (yönetici, 2026-11-28) — liste hatası düzeltmesi
Model-ajani raporuna göre "group" ifadesi gerçek marketleri de çıkardı (örn. "Aydınlı Group Marketleri", "Sevmiş Group Market 1", brand'i Onur Market olan 3 "Onur Group" kaydı) ve "depo" "Depo Market" gibi mağazaları yakalıyor. Kullanıcının kararı mağaza OLMAYAN kayıtları çıkarmaktır; liste yöneticinin yazdığı bir uygulama ayrıntısıdır ve bu yönde düzeltilir:
- `MAGAZA_DISI_IFADELER` listesinden "group" ve "depo" ÇIKAR. ("Metro Group GmbH" yine "gmbh" ile çıkar.)
- Testler: "Aydınlı Group Marketleri" → magaza (çıkarılmaz); "Depo Market" → çıkarılmaz; "Metro Group GmbH" → çıkarılır.
- Market parquet'ini yeniden üret, "Değişiklik 2" bölümündeki sayıları güncelle (Revizyon A notuyla, eski → yeni). Çıkarılan adların güncel listesini yaz.
- "Hakmar Toptan Fiyatına Perakende Satış Mağazası" gibi uç durumları kural değiştirmeden raporda tutmaya devam et.

## Sınırlar
- data/firma/, tools/h3_indirge.py, tools/viirs_cek.py, tests/test_h3_indirge.py, tests/test_viirs_cek.py, data/KUNYE.md'ye dokunma.
- Silme yok, paket kurma yok.
