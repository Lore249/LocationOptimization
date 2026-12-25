# Faz 6 — Kapı 6 ön denetimi

Tarih: 2026-12-25. Sorumlu: degerlendirici. Kapıyı yalnızca kullanıcı geçirir; bu denetim öneridir.

## Amaç
`tasks/kapi-kontrol-listesi.md` "Kapı 6" bölümündeki her maddeyi bağımsız kanıtla denetlemek ve kapının kullanıcıya sunulmaya hazır olup olmadığını söylemek.

## Girdi
- HEAD 2f34359 (origin/main ile aynı). `tasks/kararlar-faz5.md` (özellikle karar 44, 45, 50-61), `tasks/faz6-gorevler.md`.
- `app/`, `tools/`, `tests/`, `reports/uygulama-ornekleri.md`, `reports/sakarya-rapor.md`, `reports/degerlendirme-faz6-*.md`, `data/uygulama/<sehir>/`.

## Ortam (Mac, 2026-12-25)
- Proje Windows'tan bu Mac'e kopyalandı. Python 3.15.3 (Windows'ta 3.15.2), paket sürümleri aynı. `.venv/Scripts/python.exe` bağlantısı çalışır.
- Yöneticinin gözlemi (kendin sına, güvenme): 1251 testin 1246'sı geçti, 5'i kaldı. Kalanlar: `tests/test_endeks.py` içinde 4 `test_ozgu_*` testi (iddia: kayan nokta yuvarlaması eşit skorların sırasını değiştiriyor) ve `tests/test_ileriye_kayit.py::test_git_kod_durumu_crlf_ve_degisiklik` (iddia: `core.autocrlf` genel git ayarında yok). HEAD aynıyken Windows'ta 1251 geçti (`reports/degerlendirme-faz6-yas-katmani-sakarya.md`).
- Kodu, testi, veriyi ya da git ayarını değiştirerek test geçirmek yasaktır. Bu 5 testin ürün sonucunu etkileyip etkilemediğini ve "pytest geçiyor" maddesinin durumunu açıkça yaz.
- Test süresi: dosyaları ayrı süreçlerde, en çok 6 paralel çalıştır; `tools/test_huff.py` (4 test) `tests/` dışındadır, unutma. Toplam 1251 olmalı. En yavaşlar `test_yerlesim.py` ve `test_yerlesim_isik.py`; iş parçacığı yarışını önlemek için `OMP_NUM_THREADS=2` verilebilir (verildiyse raporda yaz).

## Kurallar
- Uygulamada elle arama yapma; `data/uygulama/kullanim/` boş kalmalı (karar 57). Ekran denetimini mevcut AppTest testleriyle ve kullanım kaydı kapalıyken yap.
- 8501 portunu kullanma; kullanıcı orada uygulamaya bakıyor olabilir. Kendi başlattığın süreç dışında süreç durdurma.
- `data/firma/` içeriğini açma. Geçici dosyalar yalnızca `gecici/degerlendirme-kapi6/`.
- git checkout, reset, stash, renormalize, commit, push yok.

## Çıktı
`reports/degerlendirme-kapi6.md`:
- İlk satır "Karar: KABUL" (kullanıcıya sunulmaya hazır) ya da "Karar: RED".
- Madde tablosu: madde | durum (karşılandı / karşılanmadı / kullanıcı bakacak) | kanıt.
- En az 3 bölgenin (en az biri Sakarya) skoru ve sırası bağımsız hesapla doğrulanır.
- RED ise numaralı düzeltme listesi. Bilinen, engel olmayan küçük düzeltmeler (`tasks/faz6-rakip-suzgeci.md` son bölüm) not olarak yazılır.

## Başarı ölçütü
Kapı 6'nın bütün maddeleri kanıtlı; kullanıcının gözle bakacağı maddeler "karşılandı" yazılmaz.
