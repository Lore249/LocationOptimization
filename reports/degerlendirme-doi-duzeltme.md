Karar: KABUL

# Değerlendirme: WorldPop nüfus rasterı DOI düzeltmesi (WP00840 -> WP00839)

Tarih: 2026-12-19. Değerlendirici. Kullanıcı kararı (2026-12-19): yalnızca dört dosyada düzeltme; eski raporlar değişmez. Değişiklikler commit edilmemiş, `git diff` ile denetlendi.

## 1) Diff kapsamı: GEÇTİ
- `git diff --stat`: 4 dosya, 4 ekleme, 4 silme (ATTRIBUTION.md, data/KUNYE.md, tasks/faz1-araclar.md, tools/nufus_cek.py). Başka izlenen dosyada değişiklik yok (`git status --short` yalnızca bu 4 dosya).
- `git diff --ignore-cr-at-eol -U0`: değişen satırlar tam olarak `ATTRIBUTION.md:10`, `data/KUNYE.md:5`, `tasks/faz1-araclar.md:18`, `tools/nufus_cek.py:2`. Her satırda yalnızca DOI `WP00840` -> `WP00839` oldu ve "2026-12-19 düzeltildi" notu eklendi; satırın geri kalanı (sürüm, tarih, çözünürlük, bbox, lisans notu) aynı.
- Git "LF will be replaced by CRLF" uyarısı veriyor; bu yalnızca satır sonu uyarısı, stat sayısı 4 satırda kalıyor.

## 2) Ürün ve DOI tutarlılığı: GEÇTİ
- `tools/nufus_cek.py` satır 16-17: URL `.../R2025A/{yil}/TUR/v1/100m/constrained/tur_pop_{yil}_CN_100m_R2025A_v1.tif` (100 m, constrained). data/KUNYE.md satır 5: "100 m; ... 600x1200 hücre".
- WorldPop DOI sayfaları (herkese açık, curl ile yalnızca standart çıktıya okundu, dosya yazılmadı):
  - WP00839: "Constrained estimates of 2015-2030 total number of people per grid square at a resolution of 3 arc (approximately 100m at the equator) R2025A version v1".
  - WP00840: "... resolution of 30 arc (approximately 1km at the equator) R2025A version v1".
- Bu, reports/degerlendirme-faz6-yas-katmani.md madde 5 (satır 52-57) ile aynı. Düzeltme doğru.
- Dört hedef dosyada artık DOI olarak WP00840 geçmiyor; yalnızca "önceki kayıt 1 km ürünüydü" notunda geçiyor (ATTRIBUTION.md, KUNYE satır 5, faz1-araclar.md). WP00841 (yaş-cinsiyet, KUNYE satır 52) dokunulmamış.

## 3) tools/nufus_cek.py davranışı: GEÇTİ
- Tek değişen satır modül docstring'inin 2. satırı; kod satırı değişmedi.
- `.venv/Scripts/python.exe -I -m pytest -q tests/ -k nufus`: `11 passed, 886 deselected`.

## 4) Ad taraması: GEÇTİ
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py`: `AD TARAMASI: TEMİZ (bulgu yok)` (424 tekil ad tarandı; çalışma ağacı + index).

## Notlar (RED nedeni değil)
- data/KUNYE.md satır 52 (yaş-cinsiyet satırı) sonunda şu not hâlâ duruyor: "satır 5'teki DOI WP00840 ... satır 5 değiştirilmedi, düzeltme kararı yöneticide". Satır 5 artık düzeltildiği için bu not eskidi. Kullanıcı kararı dört satırla sınırlı olduğundan bu denetimde hata sayılmadı; ayrı bir kararla güncellenebilir.
- tasks/bekleyen-sorular.md satır 9 (soru 10) hâlâ açık soru olarak görünüyor; yöneticinin kapatması gerekir.
- Eski raporlarda (reports/degerlendirme-kapi1.md, reports/model-araclar.md vb.) WP00840 kalıyor; kullanıcı kararına göre bunlar tarihsel kayıt.

Geçici dosya oluşturulmadı; proje dışına dosya yazılmadı. Commit yapılmadı.

## Kullanıcıya bakılacaklar
1. data/KUNYE.md satır 52 sonundaki eskimiş "satır 5 değiştirilmedi" notu güncellensin mi?
2. ATTRIBUTION.md satır 10'daki atıf cümlesinin dış okuyucuya uygun göründüğü (düzeltme notu atıf satırında kalsın mı).
3. tasks/bekleyen-sorular.md soru 10'un kapatıldığı.
