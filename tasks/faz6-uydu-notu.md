# Faz 6 — Sanayi alanı notu ve uydu bağlantısı (karar 62)

Tarih: 2026-12-25. Sorumlu: model-ajani. Denetim: degerlendirici. KABUL gelirse yerel commit; push için kontrol listesi kullanıcıya gösterilir. Kapı 6 geçmiş sayılmaz.

## Amaç
Karar 62'yi (`tasks/kararlar-faz5.md`) uygulamak. Sıralama, skor, ağırlık, eşik ve tanım değişmez.

## İşler
1. **Görünür not** (`app/sorgu.py` metinleri, `app/uygulama.py` ekran): karar 62'deki metin aynen; iki şehir, beş iş türü. Kapalı bölümde değil; liste varken, kartlardan önce görünür. Liste boşsa gösterilmez (yönetici kararı: "Bu liste" ifadesi boş sonuçta anlamsız). Ek cümle yalnızca market ve spor salonunda. İş türü ayrımı ekrana elle dağıtılmaz, tek işlevden gelir.
2. **Uydu bağlantısı:** her sonuç kartında (ilk üç kart ve "daha fazla bölge" kısa kartları) "Uydu görünümünde bak". Tek işlev üretir: `https://www.google.com/maps/@?api=1&map_action=map&center=<enlem>,<boylam>&zoom=16&basemap=satellite`; koordinat katmandaki bölge merkezi, 6 ondalık, nokta ayraçlı. Uygulama bu adrese istek yapmaz; gömülü harita, görsel ya da API anahtarı yok.
3. **Ayrıntılı CSV:** sona yeni sütun, bağlantı. Mevcut sütunların adı, sırası ve değerleri değişmez; sütun ayracı ve Türkçe karakter düzeni bozulmaz. Sade CSV ve KML değişmez.
4. **Testler:** iki şehir x beş iş türünde not metni birebir ve görünür (kapalı bölümde değil); ek cümle yalnızca doğru iş türlerinde; kart başına bir doğru bağlantı (merkez = katman merkezi); CSV sütunu; boş sonuçta not yok; uygulama dışarıya istek yapmıyor. Mevcut testler gevşetilmez; jargon ve yasak ifade testleri geçer.
5. **`reports/uygulama-ornekleri.md`:** altı örnek yeni ekrandan üretilir (üretici kopyası `gecici/kucuk-metin/`). Yalnızca yeni not ve bağlantı metni değişmeli.
6. **`reports/sakarya-rapor.md`:** kısa bir "Bilinen sorun: sanayi alanı" bölümü: inceleme özeti (sayılar `reports/model-faz6-sanayi-inceleme.md`'den, sıraların yanında aralık), Sakarya market 1. ve 2. sırasının sanayi alanında görünmesi (Claude'un vekil kontrolü; insan kontrolü değil), nedenin kanıtlanmaması, ekran notu ve bağlantı, seçenek B'nin gelecek iş olması. Mevcut metin ve sayılar değişmez.
7. `reports/model-faz6-sanayi-inceleme.md` "Düzeltme 1" bölümündeki "farkın nedeni incelenmedi" cümlesi güncellenir: neden, denetimin ilk turda farklı seed (7) kullanması; doğru aralıklar bu rapordakiler (`reports/degerlendirme-faz6-sanayi-inceleme.md`, Tur 2). Başka satır değişmez.

## Dokunulmaz
`tools/`, `data/`, `features/`, `models/`, `config/`. Kullanım kaydı boş kalır. Commit yok. OSM verisi yok. CRLF korunur.

## Çıktı
Kod, testler, güncellenen raporlar, kısa `reports/model-faz6-uydu-notu.md`. Geçici: `gecici/uydu-notu/`.

## Başarı ölçütü
İlgili testler geçer; bütün kartların sıra, skor, aralık ve rakip değerleri önceki sürümle aynı (bağımsız karşılaştırma); veri dosyalarının SHA-256 değerleri aynı.
