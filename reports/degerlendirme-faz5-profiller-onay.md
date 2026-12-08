Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.1, onay işlemi (profiller)

Tarih: 2026-12-08. Denetleyen: degerlendirici (bağımsız).
Görev: `tasks/faz5-profiller-onay.md`. Dayanak: `tasks/kararlar-faz5.md` karar 10-13 (kararlar-faz5.md:33-36).
Önceki denetim: `reports/degerlendirme-faz5-profiller-duzeltme1.md` (KABUL).
Denetlenen dosyalar: `models/profiller/{market,kafe_restoran,ticari_ofis,yazilim_ofisi}.json`, `reports/model-faz5-profiller.md`.

Kapsam notu: bu KABUL, onay işleminin görev dosyasına ve kararlara uygun yapıldığını gösterir. Ağırlıkların "doğru" olduğunu göstermez.
- Kafe-restoran, ticari ofis ve yazılım ofisi ağırlıkları yalnızca **geçici onaylı**. Adım 5.3'te duyarlılık taramasıyla sınanacak (karar 11).
- Kümeleşme eşikleri hâlâ tanımsız (karar 12).

## Yöntem
- Betikler proje dışında: `.../scratchpad/denetim_onay.py` ve onun kullandığı `.../scratchpad/denetim_duz1.py`. İkincisinde önceki denetimlerde kaydettiğim bileşen değerleri sabit olarak duruyor: ad, işaret, ağırlık, ağırlık durumu, veri durumu, vekil, vekil_neyin_yerine; ayrıca kategoriler ve bekleyenler. Çalıştırma: `.venv/Scripts/python.exe -I`.
- **Değişmezlik kontrolü (git kullanılamadığı için):** profiller git'te takipsiz. Önceki hali iki yolla karşılaştırdım:
  - Bileşen değerlerini kayıtlı değerlerle karşılaştırdım.
  - Her dosyada onay alanlarını eski değerlerine döndürdüm (`durum="öneri"`, `onay_tarihi=null`, `onaylayan=null`, `onay_notu` yok). Sonra dosyayı aynı biçimde yeniden yazdım (girinti 2, CRLF) ve bayt boyutunu düzeltme 1 denetiminde kaydettiğim boyutla karşılaştırdım. Önce, mevcut dosyanın aynı biçimle bayt bayt yeniden üretilebildiğini doğruladım.
- Testler: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `174 passed in 24.99s`.
- `data/firma/`, `reports/uzman-anahtar.md` ve `models/uzman-*.json` dosyaları açılmadı.

## Kontrol tablosu

| # | Ölçüt | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Kafe: `rakip_huff` bileşenlerde yok | GEÇTİ | `rakip_huff bilesenlerde: False` |
| 2 | Kafe: `rakip_huff`, `dislanan_ozellikler` içinde "karar 10" nedeniyle var | GEÇTİ | neden: "karar 10: aynı kategoriler kümeleşme bileşeninde ters işaretle de kullanılıyordu; …; 0,10 ağırlık kümeleşmeye aktarıldı" |
| 3 | Kafe: kümeleşme 0,25 ve `varsayilan`; gerekçeye karar 10 notu eklenmiş | GEÇTİ | `('kumelesme', 0.25, 'varsayilan')`. Gerekçe "… rakip_huff çıkarıldı, doygunluk etkisi eşik sonrası eksi kolda (karar 10)." ile bitiyor |
| 4 | Kafe: diğer altı bileşen değişmemiş; toplam 1,0 | GEÇTİ | Beklenen liste (önceki değerler, rakip_huff yok, kümeleşme 0,25) ile birebir aynı (`True`); `toplam=1.0`, beyan 1.0 |
| 5 | Kafe: aynı kategori iki farklı işaretli bileşende geçmiyor | GEÇTİ | Kategori başına işaret kümesi: çakışma `{}`; `-` işaretli bileşen yok |
| 6 | Kafe: `rakip_kumelesme` yapıyla tutarlı | GEÇTİ | `tur: kumelesme_esikli`; kural "…ayrı Huff rakip bileşeni yok, karar 10"; kategoriler önceki gibi 5 değer |
| 7 | Onay alanları görev dosyasındaki değerlerle birebir (onay_notu metni dahil) | GEÇTİ | market: `onayli`. Diğer üçü: `gecici_onay`. Dördünde `onay_tarihi='2026-12-08'`, `onaylayan='kullanıcı'`, `onay_notu birebir=True` (tasks/faz5-profiller-onay.md:9-10) |
| 8 | Market, ticari ofis ve yazılımda onay alanları dışında değişiklik yok | GEÇTİ | Bileşenler, kategoriler ve bekleyenler önceki değerlerle aynı (`True` ×3). Onay alanları geri alınınca bayt boyutu eskisiyle tam aynı: market 4486=4486, ticari_ofis 4575=4575, yazilim_ofisi 5229=5229 |
| 9 | Market `agirliklar.json` ile hâlâ birebir | GEÇTİ | Bileşen değerleri önceki denetimle aynı; o denetimde 5/5 eşleşme gösterilmişti |
| 10 | Kümeleşme eşikleri null ve `varsayilan` | GEÇTİ | kafe, ticari_ofis, yazilim_ofisi: `esik: None varsayilan`; market `huff_azalan`, `None varsayilan` |
| 11 | JSON geçerli; zorunlu alanlar tam; bekleyenlerin ağırlığı null | GEÇTİ | Dört dosyada `zorunlu tam: True`, `null: True`. Sıfır kayıtlı kategori eklenmedi; kategori listeleri önceki denetimle aynı |
| 12 | Raporda "Onay işlemi (2026-12-08)" bölümü: değişiklikler, önce/sonra tablosu, komut parçası, ham çıktı, durum ve tarih değerleri | GEÇTİ | model-faz5-profiller.md:132-179 (tablo :141-151, parça :155-160, ham çıktı :162-175) |
| 13 | Bilinmeyenlerdeki kafe çakışması maddesi güncellenmiş | KISMEN | :127 "karar 10 ile çözüldü" diye güncellenmiş. Aynı konudaki ilk madde (:118) eski haliyle duruyor (bulgu 1) |
| 14 | OSM, kira, bütçe, ciro veya siyasi içerik eklenmedi | GEÇTİ | Bileşen ve bekleyen taramasında eşleşme yok |
| 15 | Projeye betik bırakılmamış; model-ajani kapsam dışına yazmamış | GEÇTİ | Önceki değerlendirmemden sonra değişen proje dosyalarında `.py` dosyası yok. Bu iş için değişenler: 4 profil ve rapor. Diğer değişiklikler yöneticinin bildirdiği paralel işlerin kapsamında, bulgu sayılmadı: `CLAUDE.md`, `.claude/agents/model-ajani.md` (karar 14-15), `data/ham/ibb/`, `tasks/faz5-*`, `tasks/kararlar-faz5.md` |
| 16 | Testler | GEÇTİ | 174 passed |

## Bulgular

### Engelleyici
Yok.

### Engelleyici değil (raporda kalan eski ifadeler)
1. **Bilinmeyenlerde eski madde:** `reports/model-faz5-profiller.md:118` hâlâ "Kafe profilinde kümeleşme ve rakip_huff aynı kategorileri kullanır; … Birinin çıkarılması gerekebilir." diyor. Görev bu maddenin "karar 10 ile çözüldü" diye güncellenmesini istiyordu (tasks/faz5-profiller-onay.md:12). Yalnızca :127'deki tekrar maddesi güncellenmiş.
2. **Durum bölümü eski:** `reports/model-faz5-profiller.md:6` hâlâ "Hepsi ÖNERİDİR (`durum: öneri`, `onay_tarihi: null`) … Adım 5.3'e geçilmez" diyor. Rapor :179'da önceki bölümlerin tarihsel kayıt olduğunu yazıyor. Yine de raporu baştan okuyan biri yanlış durumu görür.
3. **Vekil etiketi maddesi eski:** :128 vekil etiketlerini "kullanıcıya bırakıldı" diye anlatıyor. Bu konu karar 13 ile karara bağlandı ("olduğu gibi kalır"), madde güncellenmemiş.
4. **Yeni alan ve değerler:** `onay_notu` alanı ile `onayli` ve `gecici_onay` durum değerleri ilk şemada yoktu (tasks/faz5-profiller.md:28). Bunlar onay görev dosyası tarafından açıkça istendi, bu yüzden ihlal değil. Bu profilleri okuyacak kod (Adım 5.3) bu değerleri tanımalı.

Önerilen küçük düzeltme (engelleyici değil): bulgu 1-3'teki üç satır tek bir rapor düzenlemesiyle güncellenebilir. Profil dosyalarına dokunmak gerekmez.

## Kullanıcının karar vermesi gereken noktalar
- Kümeleşme eşiği (karar 12): Adım 5.3'te aday eşikler denendikten sonra kullanıcı seçecek. O zamana kadar eşik tanımsız ve kümeleşme bileşeni hesaplanamaz.
- Üç yeni profilin geçici ağırlıkları (karar 11): Adım 5.3'teki duyarlılık taramasının sonucu kullanıcıya gösterilecek; kesin onay o zaman verilecek.

## Kullanıcıya bakılacaklar
1. `models/profiller/kafe_restoran.json`: kümeleşme bileşeni artık 0,25 ağırlıkla profilin en ağır iki bileşeninden biri (ofis_okul_yogunlugu da 0,25). Eşiği tanımsız olduğu için Adım 5.3'te sıralamayı en çok bu bileşen oynatabilir.
2. `reports/model-faz5-profiller.md:6` ve `:118`: raporu okurken güncel durumu "Onay işlemi (2026-12-08)" bölümünden (:132) alın; üstteki bölümler 2026-12-02 haliyle kalmış.
3. `models/profiller/ticari_ofis.json`: `ofis_yogunlugu` (0,30) hem gündüz nüfusu vekili hem kümeleşme bileşeni (çift rol). Bu bileşen onaylandığı haliyle kaldı.
