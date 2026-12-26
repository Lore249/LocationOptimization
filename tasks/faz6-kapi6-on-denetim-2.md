# Görev: Kapı 6 ön denetimi, 2. çalışma

Faz 6. Denetleyen: degerlendirici. Tarih: 2026-12-26. Kullanıcı istedi. Kapı 6'yı yalnızca kullanıcı geçirir; sonuç öneridir.

## Amaç
İlk ön denetim (`reports/degerlendirme-kapi6.md`, HEAD 2f34359) Mac'te kalan 5 test yüzünden RED idi. Aynı denetim yayımlanan kod (a375350) üzerinde baştan yapılır.

## Girdiler
- `tasks/kapi-kontrol-listesi.md`, Kapı 6: 13 madde ve karar 64-65 etki notları
- `tasks/kararlar-faz5.md` (45, 50-65), `reports/kapi6-bolgeler.md`, `reports/sakarya-rapor.md`, `reports/uygulama-ornekleri.md`
- İlk ön denetimin 5. ve 6. bölümlerindeki düzeltilecekler ve notlar

## Yapılacaklar
1. 13 maddeyi tek tek, kendi kanıtınla değerlendir: Karşılandı, Karşılanmadı ya da Kullanıcı kararı. Yöneticinin ya da önceki raporların iddiasını kanıt sayma.
2. Tam test takımı (`tests/` ve `tools/test_huff.py`) baştan; toplanan, geçen, kalan, atlanan.
3. İlk denetimin 5 düzeltmesinin yapılıp yapılmadığı; `ileriye_kayit.py` ve `market_tek.py --dogrula`.
4. Gösterilen 8 seçimin sıra, skor ve aralıklarından örnekleri `tools/` ve `app/` kullanmadan yeniden hesapla (en az 4 bölge, iki şehir).
5. Gizli 2 seçim: metinler, indirme, kayıt.
6. Madde 7'nin sözü ("CSV ve KML'de tam metin var") ile Sakarya dosyaları (karar 59 notu) arasındaki fark kararlarla açıklanıyor mu.
7. Madde 12: kullanıcının gözle kontrolü ve yerel bilgi yanıtı kayıtlı mı; iki bölgenin sonradan gizlenmesi maddeyi etkiler mi.
8. Commit edilmemiş belge değişikliği: `tasks/kararlar-faz5.md`, karar 63 altındaki CSV kontrolü kaydı. Kullanıcının sözleri aynen mi, insan ve yapay zekâ kontrolü ayrı mı, sınırları yazılmış mı.

## Çıktı
`reports/degerlendirme-kapi6-2.md` (ilk satır karar). İlk rapor değişmez. Geçici dosyalar `gecici/degerlendirme-kapi6-2/`.

## Yapılmayacaklar
Başka dosya değiştirme, silme, commit, push. `data/uygulama/kullanim/` boş kalır. `data/firma/` açılmaz.
