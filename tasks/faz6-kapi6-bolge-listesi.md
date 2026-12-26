# Faz 6 — Kapı 6 uydu kontrolü için bölge listesi

Tarih: 2026-12-25. Sorumlu: veri-ajani. Denetim: degerlendirici.

## Amaç
Kullanıcının Kapı 6 gözle kontrolünü (her şehirde en az 5 bölge, uydu görünümü) tıklanabilir bağlantılarla kolaylaştırmak. Yeni skor ya da hesap üretilmez.

## Girdi
`data/uygulama/istanbul/` ve `data/uygulama/sakarya/` hazır bölge katmanları. Salt okunur; `app/sorgu.py` okuma işlevleri kullanılabilir, kullanım kaydı yazılmaz (`data/uygulama/kullanim/` boş kalır, karar 57).

## Seçim kuralı (sonuçlara bakmadan sabit)
Her şehirde ilçe süzgeci yok, rakip "fark etmez". İş türü sırası: market, kafe-restoran, ticari ofis, yazılım ofisi, spor salonu. Önce her iş türünün 1. bölgesi, sonra 2. bölgeleri, sonra 3. bölgeleri bu sırayla gezilir; tekrar eden bölge atlanır; 5 farklı bölgede durulur. 5'e ulaşılamazsa aynı sırayla 4., 5. bölgelerle sürer.

## Çıktı
`reports/kapi6-bolgeler.md`. Kullanıcı için, kısa ve düz Türkçe. Her şehir için tablo: No | İlçe | Hangi iş türünde kaçıncı (sıra aralığıyla birlikte) | Uydu bağlantısı | Boş "Gördüğüm" sütunu.
- Bağlantı biçimi: `https://www.google.com/maps/@?api=1&map_action=map&center=<enlem>,<boylam>&zoom=16&basemap=satellite` (bölge merkezi).
- Altında "Neye bakılır": yerleşim var mı; orman, su, boş arazi, askeri ya da sanayi alanı mı; Sakarya'da yerel bilgiyle çelişiyor mu.
- Notlar: sıra aralığı yalnızca ağırlık belirsizliğini gösterir; endeks göreli bir ön elemedir; Sakarya sonuçları sahada ya da yolcu verisiyle sınanmadı ve kayıtlı mekân verisi daha eksik.
- "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli", ciro ve işletme adı yok.

## Kurallar
Geçici dosyalar yalnızca `gecici/kapi6-bolgeler/`. Başka dosya değişmez, ağdan indirme yok, commit yok. `data/firma/` açılmaz.

## Başarı ölçütü
5 + 5 farklı bölge; sıra ve aralıklar katman dosyasıyla aynı; koordinatlar bölgenin merkezinde; `git status` yalnızca yeni rapor ve görev dosyalarını gösterir.

## Düzeltme 1 (2026-12-25; dayanak: `reports/degerlendirme-kapi6-bolgeler.md`, RED)
1. İstanbul sınama notuna spor salonunun bu sınamaya girmediği eklenir ("Bu sınama spor salonu için yapılmadı"); spor salonunun Zayıf etiketinin veri tanımı kontrolünden geldiği düz dille yazılır (karar 55).
2. "yaklaşık 0,7 km²" yerine "yaklaşık 0,8 km²" yazılır; 560 m kalır.
3. Zayıf, Sınırlı ve Henüz sınanmadı etiketlerinin anlamı birer kısa cümleyle eklenir.
4. Bağlantı açılınca ekranın ortasının bölge merkezi olduğu yazılır.
Bölgeler, sıralar, aralıklar ve bağlantılar değişmez.

## Ek (2026-12-25; karar 64)
Sakarya'da seçim kuralı market olmadan yeniden uygulanır, çünkü Sakarya market sonucu gösterilmiyor. Beklenen 5 bölge: kafe/restoran 1, spor salonu 1, kafe/restoran 2, yazılım ofisi 2, spor salonu 2. İstanbul listesi değişmez.
