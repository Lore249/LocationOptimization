# Faz 5 — Adım 5.3b düzeltme 1 (endeks)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Neden: `reports/degerlendirme-faz5-endeks.md` — RED. Hesaplar doğru (bağımsız yeniden hesapta fark 0); ret, kümeleşme bileşeninin davranışının raporda sayılarla gösterilmemesi ve kullanıcıdan bu bilgi olmadan T seçmesinin istenmesi nedeniyle. Ana görev: `tasks/faz5-endeks.md` (kuralları geçerli).

## Değişmeyecekler
- Ana çalıştırma (`features/endeks_istanbul_*.parquet`, mevcut form ve p75 başlangıç T) DEĞİŞMEZ; ağırlıklar ve profiller değişmez. Bu turda form veya T **seçilmez** (kullanıcı kararı).

## Yapılacaklar
1. **Kümeleşme tanı tablosu** (kafe_restoran, ticari_ofis, yazilim_ofisi; her aday T için, p50/p75/p90/p95): aday hücrelerde sayım dağılımı (0 payı dahil); sayım değerine göre normalize bileşen değeri (en az ilk 10 farklı sayım değeri); `x == T` grubunun büyüklüğü; ilk 20 ve ilk 100'de `x == T` payı; en yoğun %1 hücrenin (sayıma göre) sıra ortancası ve en yüksek sayımlı 10 hücrenin sıraları; `g(2T) = g(0)` eşitliğinin sonucu (ör. 2T sayımlı hücrelerin sayısı). Profillerin "kümeleşme olumlu" gerekçesiyle çelişki açıkça yazılsın.
2. **Alternatif formlar — yalnızca karşılaştırma (seçim yok):** aynı ağırlıklarla, ana dosyalara yazmadan, aşağıdaki formları hesapla ve her biri için ana çalıştırmaya göre Spearman, ilk 20 örtüşmesi, en yoğun %1 hücrenin sıra ortancası, ilk 20'nin ilçe dağılımı ver:
   - A (mevcut): tepe g(x)=x (x≤T), 2T−x (x>T), T = p75 (aday hücrelerde).
   - B: tepe, ama T = yalnızca sayımı > 0 olan aday hücrelerde p75.
   - C (plato): g(x)=min(x, T) (T = sayımı > 0 olanlarda p75); doygunluk sonrası artış durur, düşmez.
   - D (monoton yumuşak): g(x)=log(1+x) (doygunluk yok; ayrıca değerlendirme için).
   Her form için kısa, sade bir açıklama yaz (ne ödüllendirir, ne cezalandırır). Ek dosya gerekiyorsa yalnızca `models/endeks_form_karsilastirma_istanbul.json` olarak yaz (parquet çıktılarının üzerine yazma).
3. **İlk 20 tablolarına not** (kafe, ofis, yazılım): "Sıra aralığı yalnızca ağırlık belirsizliğini içerir; kümeleşme eşiği/formu belirsizliğini içermez (T değişince ilk 20 tamamen değişebilir)."
4. **Bilinmeyenler** bölümündeki "hangi T'nin makul olduğuna dair ölçüt yok" ifadesini düzelt: tanı tablosu ve form karşılaştırmasına atıf yap. **Kullanıcı kararları** bölümüne: (a) kümeleşme formu (A/B/C/D), (b) T tanımı, seçenekler olarak yazılsın; ajan seçim yapmaz, öneri de ancak "değerlendirme" başlığı altında ve gerekçeyle yazılabilir.
5. **Mahalle market Faz 2 farkı** (ilk 20 örtüşmesi 0,85): farklı çıkan hücreleri hücre düzeyinde açıkla (Faz 2 sırası, yeni sıra, bileşen yüzdeliklerinin değişimi; aday kümesi değişiminin hangi bileşenin yüzdeliğini nasıl kaydırdığı).
6. Küçük: "sıfıra yakın" yerine ölçülen değeri (ör. "0,00") yaz. `tools/endeks.py` `kaynak_ad_duzelt` içindeki U+E000 yer tutucusunu kaynakta `""` kaçış dizisiyle yaz (davranış aynı; test geçmeye devam etmeli).

## Kısıtlar
- Yalnızca `reports/model-faz5-endeks.md`, `tools/endeks.py` (madde 6), gerekirse `tools/endeks_calistir.py`'ye karşılaştırma için yeni bir fonksiyon/argüman (mevcut davranış aynı kalmalı) ve `models/endeks_form_karsilastirma_istanbul.json` değişir/eklenir. Yeni kod eklenirse testi de eklenir.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (302 + yeni). Seed 20261208.
- Raporda mutlak yerel yol yok; ciro yok; siyasi veri yok; "başarılı" yok. `data/firma/` ve uzman anahtarları açılmaz. Git commit yok.

## Başarı ölçütü
- Tanı tablosu ve A-D karşılaştırması raporda; kullanıcı kararları seçenek olarak yazılmış; ana çıktılar değişmemiş (SHA-256 önce/sonra).
- Mahalle market farkı hücre düzeyinde açıklanmış; küçük düzeltmeler yapılmış.
