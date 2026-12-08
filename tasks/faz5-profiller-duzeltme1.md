# Faz 5 — Adım 5.1 düzeltme 1 (profiller)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-02.
Neden: `reports/degerlendirme-faz5-profiller.md` — RED (tek engelleyici: sıfır kayıtlı kategori). Ana görev: `tasks/faz5-profiller.md` (kuralları aynen geçerli).

## Yapılacaklar
1. **Market kategorilerini say.** `tools/poi_cek.py:23-29` `MARKET_KATEGORILERI` içindeki her `taxonomy.primary` değerini `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` içinde KODLA say; komutu ve çıktıyı `reports/model-faz5-profiller.md` kategori tablosuna ekle.
2. **`supermarket` kategorisini çıkar.** `models/profiller/market.json` `rakip_kumelesme.kategoriler` listesinden (ve başka yerde geçiyorsa oradan) sıfır kayıtlı `supermarket` değerini çıkar. Profile ve rapora şu notu yaz: "Bu Overture sürümünde (2026-11-18) `supermarket` kategorisinde kayıt yoktur; süpermarket formatı yalnızca `superstore` ile beslenir (sayı: kodla sayılan değer)." `tools/poi_cek.py` ve diğer `tools/` dosyaları DEĞİŞMEZ.
3. **Doğrulama yeniden üretilebilir olsun.** Raporun Doğrulama bölümüne kategori sayımı, ağırlık toplamı ve JSON şema kontrolü için kullanılan komutun/betik içeriğinin ilgili parçasını ve ham çıktıyı ekle (yalnızca betik adı yetmez).
4. **Bilinmeyenlere ekle (bileşenleri değiştirmeden):**
   - `yazilim_ofisi.json`: `coworking_space` iki artı bileşende geçiyor (örtüşme).
   - `ticari_ofis.json`: `ofis_yogunlugu` hem gündüz nüfusu vekili hem kümeleşme bileşeni (çift rol).
   - `kafe_restoran.json`: aynı kategoriler kümeleşme ve `rakip_huff` bileşenlerinde (zaten yazılı; kullanıcı kararı beklediğini belirt).
   - Vekil etiketleri "nitelikli işgücü havuzu" / "işgücü havuzu": görev kural 2'deki etiketlerin ("gündüz nüfusu", "hane sayısı") dışında olduğunu not et; etiketi değiştirme, kullanıcıya bırak.

## Değişmeyecekler
- Hiçbir profilde bileşen, işaret veya **ağırlık** değişmez (ağırlıklar kullanıcı onayı bekliyor).
- `"durum": "öneri"`, `"onay_tarihi": null`, `"onaylayan": null` kalır.
- Yalnızca `models/profiller/market.json` ve `reports/model-faz5-profiller.md` değişir. Başka dosya yazılmaz.

## Başarı ölçütü
- Profillerde sıfır kayıtlı kategori yok (market dahil; kodla gösterilmiş).
- Market kategori sayım tablosu raporda; `supermarket` notu profilde ve raporda.
- Doğrulama bölümünde komut parçası ve ham çıktı var.
- Ağırlıklar ve diğer üç profil değişmemiş (git diff ile gösterilebilir).
