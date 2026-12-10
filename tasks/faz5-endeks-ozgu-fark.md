# Faz 5 — Adım 5.3d: profil metin temizliği ve iş türüne özgü farkın gösterimi (İstanbul)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: `tasks/kararlar-faz5.md` karar 29 ve 30 (kullanıcı onayı 2026-12-10); `reports/degerlendirme-faz5-endeks-form.md` (yöntem gözlemi).

## Amaç
(1) Profillerdeki eski kümeleşme formu anlatımlarını karar 28'e göre temizlemek; (2) endeksi DEĞİŞTİRMEDEN, kafe-restoran, ticari ofis ve yazılım ofisi için iş türüne özgü farkı ayrı bir gösterimle raporlamak; (3) karar 29'daki sınırlılık cümlesini raporlara eklemek.

## Yapılacaklar
1. **Profil temizliği (karar 30):** `models/profiller/kafe_restoran.json`, `ticari_ofis.json`, `yazilim_ofisi.json` içinde eski form anlatımlarını (tepe, "eşikten sonra eksi", `kumelesme_esikli`, eski `esik`/`esik_durumu` değerleri; `gerekce` ve `onay_notu` içindeki eski form cümleleri) karar 28'e göre güncelle. `rakip_kumelesme.tur` değerini forma uygun yap (ör. kafe `kumelesme_plato`, ofis/yazılım `kumelesme_log1p`) ve kodun bu alanı okuduğu yerler varsa testlerle birlikte uyumla. **Ağırlık, işaret, kategori, `durum`, `onay_tarihi`, `onaylayan`, `kumelesme_form`, `esik_tanimi` değerlerine dokunma.** Önce/sonra alan farkını kodla çıkarıp rapora koy; endeks yeniden çalıştırıldığında sonuçların birebir aynı kaldığını göster (SHA-256 veya `DataFrame.equals`).
2. **İş türüne özgü fark (karar 29, yalnızca ek gösterim):** endeks dosyalarını değiştirmeden, kafe, ofis ve yazılım için şunları üret:
   - **Özgü alt skor:** profilin yalnızca diğer iki profilde (kafe/ofis/yazılım) birebir aynı sütunla geçmeyen bileşenlerinden, profildeki ağırlıklar bu alt küme içinde 1'e normalize edilerek hesaplanan yüzdelik skor (aday içinde). Hangi bileşenlerin "ortak", hangilerinin "özgü" sayıldığını sütun eşitliğine göre kodla belirle ve tabloyla yaz.
   - **Göreli fark:** `endeks_i − ortalama(endeks_j, j ≠ i)` (üç profil arasında).
   - Her ikisi için ilk 20 hücre: sıra, ilçe (Türkçe; kısmi işaretli), lat/lng, endeksteki sırası, en büyük özgü katkı; ilçe sayım özeti; üç profilin özgü ilk 20 listeleri arasındaki örtüşme.
   - Bu gösterimlerin endeksin yerine geçmediğini, ağırlıkların değişmediğini ve kanıt değil açıklayıcı bir ayrıştırma olduğunu açıkça yaz.
   - Çıktı: `reports/endeks-ozgu-fark-istanbul.md` (araçla üretilsin: `tools/endeks_rapor.py`'ye ekle veya yeni bir fonksiyon; elle sayı yok). Gerekirse ek veri `models/endeks_ozgu_fark_istanbul.json`.
3. **Sınırlılık cümlesi (karar 29) birebir:** "Kafe, ofis ve yazılım endeksleri şu an büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; iş türüne özgü ayrışma Adım 5.4 yerleşim modelinden gelecek." Bu cümleyi `reports/model-faz5-endeks.md` (Bölüm 9 sınırlılıkları), `reports/endeks-ilk20-ilceler-istanbul.md` (üretici `tools/endeks_rapor.py` üzerinden; raporu yeniden üret) ve `reports/endeks-ozgu-fark-istanbul.md` içine ekle.
4. **Model raporu küçük düzeltmesi:** sondaki tarihsel "Değişmezlik kanıtı" tablosunun başına hangi adıma (düzeltme 1) ait olduğunu belirten not ekle.

## Kısıtlar
- Endeks değerleri, sıralar, ağırlıklar değişmez. Market profili ve market çıktıları değişmez.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (322 + yeni). Yeni kod için test ekle.
- Ciro yok; siyasi veri yok; "başarılı" yok; raporlarda mutlak yerel yol yok; her ilk-20 iddiasında sıra/aralık bilgisi ve sınırlılık var.
- Git Bash'te Windows yolunu `C:\...` biçiminde yazma (ajan tanımındaki "Yollar" kuralı). `data/firma/` ve uzman anahtarları açılmaz. Git commit yok.

## Başarı ölçütü
- Profillerde eski form anlatımı kalmadı (grep ile gösterilmiş); korunması gereken alanlar aynı; endeks birebir aynı.
- `reports/endeks-ozgu-fark-istanbul.md` araçla üretilmiş; ortak/özgü bileşen ayrımı kodla yapılmış ve raporda.
- Sınırlılık cümlesi üç raporda birebir var.
