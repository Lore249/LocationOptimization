# Değişiklik 3: faz1-araclar — siyasi kuruluş kayıtlarının çıkarılması (kullanıcı kararı 2026-11-28)

Sorumlu: model-ajani. Denetim: degerlendirici.
BAŞLAMA KOŞULU: faz1-araclar-degisiklik1/degisiklik2 denetimi tamamlanmış olmalı (yönetici başlatır).

## Kullanıcı kararı
Kapı 1 denetimi (reports/degerlendirme-kapi1.md, madde 10) ham places dosyasında 460 `political_organization` kaydı buldu. CLAUDE.md'ye göre siyasi değişken kapalıdır. Kullanıcı: bu kayıtlar ÇIKARILSIN. Kayıtlar diskte de tutulmaz.

## Yapılacak (tools/poi_cek.py)
1. Siyasi kategori süzgeci: `taxonomy.primary`, `taxonomy.hierarchy` (herhangi bir düzey), `taxonomy.alternates` veya `basic_category` alanlarından biri siyasi bir kategori içeren kayıtlar places çıktısından ÇIKARILIR. Önce mevcut places dosyasında "politic" (ve "party", "campaign", "election") alt dizgisini içeren TÜM kategori değerlerini kodla listele; listeyi raporda göster; açıkça siyasi olanları (örn. political_organization, political_party_office vb.) betikte sabit bir küme olarak tanımla. Belirsiz olanlar (örn. "government_office") siyasi DEĞİLDİR, çıkarma; raporda "değerlendirilip tutuldu" diye listele.
2. Süzgeç hem places çıktısına hem (dolaylı olarak) market alt kümesine uygulanır; market kümesinde siyasi kategorili kayıt olup olmadığını kodla kontrol et.
3. data/ham/overture/places_istanbul_bbox_2026-11-18.parquet dosyasını mevcut dosyadan süzerek yeniden yaz (yeniden indirme gerekmiyorsa indirme). Siyasi kayıtların ayrı bir dosyaya kaydedilmesi YASAK; yalnızca sayılarını raporla (ad, adres gibi ham satırları rapora YAZMA).
4. Market parquet'ini yeniden üret; sayıların değişmediğini (beklenen 9.623) veya değiştiyse nedenini yaz.
5. Testler (tests/test_poi_cek.py): sentetik veriyle primary = political_organization → çıkarılır; hierarchy içinde siyasi kategori → çıkarılır; alternates içinde → çıkarılır; government_office → tutulur.

## KUNYE ve rapor düzeltmeleri (Kapı 1 madde 1 ve 7)
- data/KUNYE.md: Overture satırındaki market sayısını güncelle (eski 9.646 → güncel değer); places satır sayısını güncelle; "siyasi kategoriler çıkarıldı" notu ekle; yanlış "Faz 2" başlığı/etiketi varsa "Faz 1" yap. VIIRS satırına DOKUNMA (veri-ajani ekleyecek). WorldPop satırını değiştirme.
- reports/model-araclar.md: başlıktaki/okuma rehberindeki "Faz 2" etiketlerini "Faz 1" yap (bu işler Faz 1'dir; kullanıcı kararı). Başa "Değişiklik 3" bölümü: süzgeç kümesi, kategori listesi, çıkarılan kayıt sayısı, eski → yeni (places 432.711 → ?, market 9.623 → ?).

## Sınırlar
- data/firma/, tools/h3_indirge.py, tools/viirs_cek.py ve testlerine dokunma.
- pytest çıktısını elle düzenleme. Silme komutu yok (dosyayı yerinde yeniden yazmak serbest).
