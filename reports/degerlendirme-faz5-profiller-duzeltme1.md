Karar: KABUL

# Değerlendirme: Faz 5 Adım 5.1, düzeltme 1 (profiller)

Tarih: 2026-12-02. Denetleyen: degerlendirici (bağımsız).
Görev: `tasks/faz5-profiller-duzeltme1.md`. Önceki karar: `reports/degerlendirme-faz5-profiller.md` (RED; engelleyici tek bulgu: `supermarket` kategorisi 0 kayıtlı ve sayılmamış).
Denetlenen dosyalar: `models/profiller/market.json`, `reports/model-faz5-profiller.md`. Ayrıca diğer üç profilin değişmediği kontrol edildi.

Kapsam notu: bu KABUL yalnızca profillerin görev kurallarına ve iç tutarlılığa uyduğunu gösterir. Ağırlıkların hepsi hâlâ **öneri**. Kullanıcı onayı olmadan Adım 5.3'e geçilmez (karar 5).

## Yöntem
- Betikler proje dışındaki geçici dizinde: `.../scratchpad/denetim_duz1.py` (yeni) ve `.../scratchpad/denetim.py` (ilk denetim betiği, yeniden çalıştırıldı). Çalıştırma: `.venv/Scripts/python.exe -I`.
- İlk denetimde betik çıktısından alınan bileşen değerleri `denetim_duz1.py` içine sabit olarak yazıldı: ad, işaret, ağırlık, ağırlık durumu, veri durumu, vekil, vekil_neyin_yerine; ayrıca rakip_kumelesme kategorileri ve bekleyen bileşen adları. Şimdiki dosyalar bunlarla karşılaştırıldı.
- Profiller git'te takipsiz olduğu için git diff kullanılamadı. Değişmezlik bu yüzden iki yolla gösterildi: içerik karşılaştırması ile dosya boyutu ve değişiklik zamanının ilk denetimle karşılaştırılması.
- Testler: `.venv/Scripts/python.exe -m pytest -q -p no:cacheprovider` → `174 passed in 25.85s`.
- `data/firma/`, `reports/uzman-anahtar.md` ve `models/uzman-*.json` dosyaları açılmadı.

## Kontrol tablosu

| # | Ölçüt | Sonuç | Kanıt |
|---|---|---|---|
| 1 | Dört profilde sıfır kayıtlı kategori yok (market dahil; kodla sayıldı) | GEÇTİ | `denetim_duz1.py` çıktısı. Market: grocery_store 8.023, convenience_store 1.224, superstore 267, discount_store 132. Kafe (15 kategori), ticari ofis (7) ve yazılım (10) kategorilerinin en küçüğü metro_station 27. Sıfır kayıtlı kategori yok |
| 2 | `supermarket` market kategori listesinden çıkarıldı | GEÇTİ | market.json:77-82 listesi `grocery_store, convenience_store, discount_store, superstore`. "supermarket" dosyada yalnızca iki yerde geçiyor: format sütun adı (market.json:50; `rakip_10dk_supermarket` features'ta var) ve not alanı (:87) |
| 3 | Market kategori sayıları bağımsız sayımla tutuyor | GEÇTİ | Kendi sayımım: supermarket 0, grocery_store 8023, convenience_store 1224, discount_store 132, superstore 267. Raporla birebir aynı (model-faz5-profiller.md:66-72, :84-88) |
| 4 | `supermarket` notu profilde ve raporda | GEÇTİ | market.json:87 (`rakip_kumelesme.not`); model-faz5-profiller.md:74 ve :129 |
| 5 | Market bileşenleri, işaretleri ve ağırlıkları değişmedi; `agirliklar.json` ile birebir | GEÇTİ | Bileşen değerleri ilk denetimle aynı (`True`). agirliklar.json karşılaştırması 5/5: yön, ağırlık, sütun, gerekçe ve kaynak notu eşleşiyor |
| 6 | Diğer üç profil değişmedi | GEÇTİ | Bileşen değerleri, kategoriler ve bekleyenler ilk denetimle aynı (`True` ×3). Dosya boyutu ve değişiklik zamanı da ilk denetimdekiyle aynı: kafe_restoran.json 5549 B, ticari_ofis.json 4575 B, yazilim_ofisi.json 5229 B; üçü de 13:58:15. Yalnızca market.json değişmiş (14:02:56) |
| 7 | Ağırlık toplamı 1; bekleyen bileşenlerin ağırlığı null | GEÇTİ | Dört profilde `toplam=1.0`, `null: True` |
| 8 | `durum="öneri"`, `onay_tarihi=null`, `onaylayan=null` | GEÇTİ | Dört profilde `durum='öneri' onay_tarihi=None onaylayan=None` |
| 9 | JSON geçerli; zorunlu alanlar tam | GEÇTİ | `denetim.py` dört dosyada `eksik_ust=[] eksik_bilesen_alan=[] eksik_rk=[]` |
| 10 | Raporda komut parçası ve ham çıktı var | GEÇTİ | Sayım parçası :77-81 ve ham çıktı :83-90. Şema ve toplam kontrolünün parçası :94-102 ve ham çıktısı :104-110 |
| 11 | Bilinmeyenler bölümüne istenen maddeler eklendi | GEÇTİ | coworking_space örtüşmesi :125; ofis_yogunlugu çift rolü :126; kafe çakışmasının kullanıcı kararı beklediği :127; vekil etiketleri :128; supermarket ve superstore :129 |
| 12 | OSM, kira, bütçe, ciro veya siyasi içerik eklenmedi | GEÇTİ | `denetim.py` taramasında bileşenlerde eşleşme yok. Rapordaki tek eşleşme :6, o da "hesaplanmadı" / "denmiyor" bağlamında |
| 13 | Beklenmeyen yeni dosya yok; projeye betik bırakılmamış | GEÇTİ | `git status`: ilk denetime göre yalnızca `tasks/faz5-profiller-duzeltme1.md` (yönetici) ve `reports/degerlendirme-faz5-profiller.md` (benim) eklendi. İlk değerlendirmeden sonra değişen dosyalar yalnızca market.json, model-faz5-profiller.md ve görev dosyası (`find -newer`) |
| 14 | `tools/` değişmedi | GEÇTİ | `git status` içinde `tools/` yok; test paketi 174 passed |

## Bulgular

### Engelleyici
Yok.

### Engelleyici değil
1. **Şema dışı alan:** market.json:87 dosyasındaki `rakip_kumelesme.not` alanı görev şemasında yok. Şema ek alanı yasaklamıyor ve not görev dosyasının istediği metni taşıyor. İleride bu profilleri okuyacak kodun ek alanı yok sayması gerekir.
2. **Rapor başlığı eski görevi gösteriyor:** başlık satırı hâlâ yalnızca `tasks/faz5-profiller.md` görevini gösteriyor (model-faz5-profiller.md:3). Düzeltme görevi metin içinde "düzeltme 1" diye anılıyor (:64) ama görev dosyasının yolu yazılmamış. Kayıt eksiği.
3. **Kod parçası yalnızca market için:** 17 satırlık ilk kategori tablosu için ayrı bir kod parçası yok; rapor "aynı yöntemle, `assert v>0`" diyor (:91). Gösterilen parça aynı yöntemi kapsıyor ve 17 sayının hepsi bağımsız sayımla birebir tuttu. Bu yüzden kabul edilebilir.
4. **Rapordaki git cümlesi:** :112 "yalnızca models/profiller/ ve bu rapor eklendi" diyor. Şu anda yönetici ve değerlendirici dosyaları da takipsiz. Ajanın kendi yazdığı dosyalar açısından cümle doğru.
5. **Format örneklemi küçük:** süpermarket formatı yalnızca 267 `superstore` kaydıyla besleniyor; indirim formatında 132 kayıt var. Format başına örneklem küçük. Rapor bunu yazmış (:129). Bu bir veri sınırlılığı, kural ihlali değil.
6. İlk denetimde engelleyici olmayan bulgu olarak yazılan iki çakışma bileşenlerde olduğu gibi duruyor: kafede kümeleşme ve rakip_huff, yazılımda coworking_space örtüşmesi. Görev bileşen değişikliğini yasakladığı için bu doğru. İkisi de Bilinmeyenler bölümüne kayıtlı.

## Kullanıcının karar vermesi gereken noktalar
- Kafe-restoranda `kumelesme` (0,15) ile `rakip_huff` (−, 0,10) aynı beş kategoriyi kullanıyor. Hangisi kalsın, ya da ikisi birden mi? (kafe_restoran.json:76-93)
- Kafe, ticari ofis ve yazılım ofisindeki ağırlıkların hepsi dayanaksız (`varsayilan`) ve kümeleşme eşikleri tanımsız (`esik: null`). Bunlar onaylanacak mı, değiştirilecek mi, yoksa Adım 5.3'te duyarlılık taramasına mı bırakılacak?
- Vekil etiketleri ("nitelikli işgücü havuzu", "işgücü havuzu") görev kural 2'deki etiketlere çevrilsin mi, yoksa böyle mi kalsın?

## Kullanıcıya bakılacaklar
1. `models/profiller/kafe_restoran.json:76-93`: kümeleşme ile Huff rakip bileşeninin aynı kategorileri ters işaretle kullanması.
2. Ticari ofiste ulaşım bileşeni 0,20 ağırlıklı ama dayanağı zayıf: metro_station yalnızca 27 kayıt ve metrobüs kategorisi yok (`models/profiller/ticari_ofis.json:22-32`).
3. `models/profiller/market.json:87` notu: süpermarket formatı yalnızca 267 `superstore` kaydıyla besleniyor. Bu format için yapılacak sıralama yorumlarında örneklemin küçük olduğu dikkate alınmalı.
