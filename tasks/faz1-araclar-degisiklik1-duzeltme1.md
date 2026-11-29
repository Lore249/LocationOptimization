# Düzeltme 1: faz1-araclar-degisiklik1 (yalnızca rapor metni)

Sorumlu: model-ajani. Kaynak: reports/degerlendirme-faz1-araclar-degisiklik1.md (Karar: RED, tur 1/2). Kod ve veri doğru; DEĞİŞTİRME. Yalnızca reports/model-araclar.md.

## Zorunlu
1. Bilinmeyenler satır ~340'ı güncel değerlerle yeniden yaz: zincir bilinmiyor 3.641 (%37,7); BİM 75 = 1 brand + 74 isim kuralı; brand boş 3.912 kaydın 3.411'i hâlâ "bilinmiyor". Satır ~344'ü kullanıcı kararıyla uyumlu yaz: "kategori listesi kullanıcı kararıyla değişmedi (2026-11-28)".
2. Satır ~194 ("İşletme adı hiçbir zaman kullanılmaz"), ~204 ("superstore → süperstore"), ~241-266 ve ~309-332'deki eski ifadeleri ya güncel kurala/sayılara göre güncelle ya da açıkça "Geçmiş (Değişiklik 1 öncesi)" başlığı altına taşı. Güncel görünen hiçbir bölümde eski kural veya sayı kalmasın.
3. Bilinmeyenler'e isim kuralının yanlış pozitif riskini KOD + ÇIKTI ile, sayıyla ekle (kuralı değiştirmeden):
   - isim_kurali kayıtları içinde mağaza dışı adlar (genel merkez, bölge müdürlüğü, marketing, group/gmbh, online, sanal market vb.) sayısı ve oranı (değerlendirici: 8 / 501, %1,6)
   - toptan / cash & carry / gross / toptancı adlar sayısı ve oranı (değerlendirici: 12 / 501, %2,4)
   - zincir dağılımı (değerlendirici: Metro 18 isim kaydının 13'ü bu iki sınıfta)
   - tutarsızlık: brand "Migros Sanal Market" → bilinmiyor, ama brand boş + ad "Migros Sanalmarket" → Migros
   - Kullandığın anahtar kelime listesini rapora yaz. Sayıların değerlendiricininkinden farkı varsa nedenini yaz.
4. Raporun başındaki uyarı notunu, hangi bölümlerin güncel, hangilerinin geçmiş olduğunu açıkça belirtecek şekilde güncelle.

## Sınırlar
- Kod, test, veri dosyalarına dokunma. Kuralı değiştirme (mağaza dışı kayıtların dışlanması kullanıcı kararıdır).
- data/firma/, h3 dosyaları, data/KUNYE.md'ye dokunma.
- Sayım için geçici betik gerekiyorsa scratchpad'e yaz, betik metnini rapora koy.
