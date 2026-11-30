# Düzeltme 1: faz4-rapor-sayi-araci

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz4-rapor-sayi-araci.md (Karar: RED, tur 1/2). Sentetik başarı ölçütü sağlanıyor; ama gerçek kaynaklarla uydurma sayıların çoğu "kaynakta var" çıkıyor (21 uydurmanın 15'i; reports/siralama_h3.csv tek başına 193.119 farklı değer).
Tasarım kararları yöneticinindir (kullanıcının teknik yetki devriyle).

## Zorunlu değişiklikler
1. **Bölüm bazında kaynak gösterimi (ana çözüm):** taslakta bir başlık (`#`, `##`, `###`) altında `<!-- kaynak: yol1; yol2 -->` yorumu varsa, o bölümdeki (bir sonraki aynı veya üst düzey başlığa kadar) sayılar YALNIZCA bu dosyalarda aranır. Yorum yoksa varsayılan kaynak kümesi kullanılır ve sonuçta "kaynaksız bölüm" uyarısı listelenir. Kaynak yolu yoksa hata (çıkış kodu 3). Her eşleşen sayı için JSON çıktısında hangi dosyada bulunduğu yazılsın.
2. **Varsayılan kaynak kümesi (yorum yoksa):** reports/ ve features/ altındaki *.csv, *.json, *.md — ŞUNLAR HARİÇ: reports/siralama_h3.csv, reports/degerlendirme-*.md, reports/uzman-anahtar.md, reports/uzman-paketi/** ve taslağın kendisi. Hariç listesi koddaki tek bir sabitte ve `--help`'te. uzman-anahtar.md kaynak yorumunda verilse bile REDDEDİLİR (kör değerlendirme anahtarı; hata).
3. **Taslakta Türkçe biçim kesin:** taslaktaki sayılar Türkçe kurala göre okunur: rakamlar arasında nokta ve ardından tam 3 rakam = binlik ayırıcı ("19.405" = 19405; "1.234.567"); virgül = ondalık ("0,914"). Taslakta İngilizce ondalık nokta ("0.914") görülürse "biçim uyarısı" sınıfında raporlanır (yine de 0.914 olarak aranır). Kaynaklarda (özellikle CSV/JSON) nokta ondalık okunmaya devam eder; MD kaynaklarda her iki biçim.
4. **Tamsayılar tam eşleşme:** taslakta ondalıksız yazılan sayı kaynaktaki değerle TAM eşit olmalı (±0,5 yuvarlaması yok). Ondalıklı yazılan sayılar için mevcut yazılı-hane yuvarlama kuralı (ROUND_HALF_UP) kalır.
5. **Tanımlayıcılarda kelime sınırı:** "H3 res 1" ≠ "H3 res 10", "v2" ≠ "v20" (regex `\b` ya da eşdeğeri; Türkçe harfleri de kelime karakteri say).
6. **Sessiz kaçırma yok:** Türkçe harflere (çğıöşüÇĞİÖŞÜ) bitişik rakamlar ve harf+sayı birleşik yazımlar ("ışık2", "AUC0,914") "belirsiz" sınıfında raporlansın; hiçbir rakam dizisi raporsuz kaybolmasın (test: taslaktaki tüm rakam dizileri = eşleşen + eşleşmeyen + tanımlayıcı + belirsiz + atlanan [URL/liste no] toplamı).
7. **Sağlamlık:** sayıya çevrilemeyen / taşan kaynak değerleri (InvalidOperation, Overflow) atlanır ve sayısı raporlanır; araç çökmez. Çıkış kodları: 0 = eşleşmeyen yok, 1 = eşleşmeyen var, 2 = taslak yok, 3 = kaynak/argüman hatası.
8. **Gerçekçi test (başarı ölçütü güçlendirildi):** testlerde, sentetik kaynak dizinine binlerce rastgele ondalık değer içeren büyük bir CSV ekle (gerçek siralama_h3.csv'ye benzer) ve (a) varsayılan hariç listesiyle, (b) bölüm kaynak yorumuyla bilerek yanlış sayıların yakalandığını göster. Ayrıca değerlendiricinin RED raporundaki somut örnekler (1.234 vs 1.2341; 19.405 vs 19.4049; "88" vs 87,6; "1" vs 0,73; "H3 res 1"; "v2"; "ışık2"; "AUC0,914"; 9e6820) için test.
9. reports/hesaplama-rapor-araci.md başına "Düzeltme 1"; kaynak yorumu sözdizimi örneğiyle; gerçek pytest.

## Sınırlar
- reports/rapor-taslak.md oluşturulmuş olsa bile İÇERİĞİNE DOKUNMA. Gerçek taslakla çalıştırma yapma. data/firma/ dokunma; yeni paket yok; `__main__` koruması korunur.
