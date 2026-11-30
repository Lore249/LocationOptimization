# Düzeltme 2 (tur 3, kullanıcı onayıyla 2026-11-30): faz4-rapor-sayi-araci

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz4-rapor-sayi-araci.md (Tur 2: RED). Tur 1 RED nedenleri giderildi; iki yeni açık.

## Zorunlu
1. **Hariç listesi her yolda uygulansın:** `<!-- kaynak: … -->` yorumunda bir DİZİN verildiğinde (ör. `reports`, `features`, `models`) dizin özyinelemeli açılır ve HARIC_VARSAYILAN + aşağıdaki yasak listesi uygulanır. Bir DOSYA açıkça verildiğinde: yasak listesindeyse reddedilir (kod 3); HARIC_VARSAYILAN'daysa (ör. siralama_h3.csv, degerlendirme-*.md) kabul edilir ama sonuçta "açık hariç dosya kullanıldı" uyarısı listelenir.
2. **Yasak liste (her durumda red, kod 3; dizin açılırken sessizce dışarıda):**
   - `.gitignore` tarafından yok sayılan tüm yollar (git check-ignore ile ya da .gitignore desenlerini okuyarak; git yoksa desen okuma),
   - adında `uzman-anahtar`, `uzman-secim`, `uzman-sizinti`, `uzman-duzeltme2-tani` geçen her dosya (reports/ ve models/ dahil),
   - `data/firma/` altındaki her şey,
   - `data/ham/` altındaki her şey.
   Yasak liste koddaki tek bir sabitte ve `--help`'te.
3. **reports/hesaplama-rapor-araci.md** HARIC_VARSAYILAN'a eklensin (örnek sayılar içeriyor).
4. **Testler:** `<!-- kaynak: reports -->` ve `<!-- kaynak: models -->` dizin yorumlarıyla hariç ve yasak dosyaların gelmediği; `models/uzman-anahtar.json`, `models/uzman-secim.json`, `data/firma/x.csv` (sentetik) ve .gitignore'daki bir yol açıkça verilince kod 3; açık verilen siralama_h3.csv için uyarı; değerlendiricinin tur 2 örnekleri.
5. reports/hesaplama-rapor-araci.md başına "Düzeltme 2"; gerçek pytest.

## Sınırlar
- reports/rapor-taslak.md'ye dokunma; gerçek taslakla çalıştırma yok; data/firma/ içeriğini okuma (yalnızca yol kontrolü); yeni paket yok; `__main__` koruması korunur.
