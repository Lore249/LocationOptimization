# Faz 5 — Adım 5.3c: seçilen kümeleşme formlarıyla endeksin yeniden üretimi (İstanbul)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Dayanak: `tasks/kararlar-faz5.md` karar 28 (kullanıcı onayı 2026-12-10); önceki adım `tasks/faz5-endeks.md`, `tasks/faz5-endeks-duzeltme1.md` (KABUL).

## Amaç
Kafe-restoran (C: plato), ticari ofis ve yazılım ofisi (D: log(1+x)) endekslerini seçilen formlarla yeniden üretmek; kafe eşiği duyarlılığını ve her iş türünün ilk 20 ilçe listesini kullanıcı incelemesi için yazmak. Ağırlıklar DEĞİŞMEZ.

## Yapılacaklar
1. **Profillere form kaydı:** `models/profiller/kafe_restoran.json`, `ticari_ofis.json`, `yazilim_ofisi.json` içindeki kümeleşme bileşenine (ve `rakip_kumelesme` bölümüne) şu alanları ekle; başka hiçbir alanı (ağırlık, işaret, kategori, onay alanları) değiştirme:
   - kafe: `"kumelesme_form": "C_plato"`, `"esik_tanimi": "sayımı > 0 olan aday hücrelerde 75. yüzdelik"`, `"esik_durumu": "varsayilan"`.
   - ofis ve yazılım: `"kumelesme_form": "D_log1p"`, `"esik_tanimi": null`.
   - `tanim` metnindeki eski form tarifini ("eşiğe kadar artı, sonra eksi") karar 28'e göre güncelle ve "karar 28" atfı ekle.
   Değişikliği önce/sonra JSON farkıyla rapora koy; ağırlık toplamları 1 kalmalı (kodla).
2. **Kod:** `tools/endeks.py` / `tools/endeks_calistir.py` kümeleşme formunu **profilden** okusun (`kumelesme_form`); form alanı yoksa açık hata. Mevcut A (tepe) davranışı kaldırılmaz ama yalnızca karşılaştırma için kalır. Test ekle (formun profilden okunduğu, bilinmeyen formda hata).
3. **Yeniden üretim:** dört iş türünün endeksini yeniden hesapla (market değişmez; yine de aynı çalıştırmada üretilip önceki dosyayla birebir aynı olduğu SHA-256/`DataFrame.equals` ile gösterilsin). Seed 20261208, 1000 deneme, U(0,8; 1,2). Kafe/ofis/yazılım dosyalarının (`features/endeks_istanbul_*.parquet`) üzerine yazılması bu adımda **beklenir**; önceki A formu sonuçları `models/endeks_form_karsilastirma_istanbul.json`'da kayıtlı. Geniş oynatma ve bileşen-çıkar duyarlılığını yeni formlarla yeniden yap; `models/endeks_ozet_istanbul.json`'u güncelle (form bilgisi dahil).
4. **Kafe eşik duyarlılığı** (kullanıcı isteği): T = sayımı > 0 olan aday hücrelerde **60., 75. ve 90. yüzdelik**. Her T için: T değeri, ilk 20 örtüşmesi (75'e göre), Spearman, ilk 20'nin ilçe dağılımı, eşik üstü bağ grubu büyüklüğü. 75'i **"varsayılan eşik"** diye işaretle. Dosya: `reports/endeks-kafe-esik-duyarlilik-istanbul.md` (kısa; tablo + 3-5 cümle sade açıklama + sınırlılık).
5. **İlk 20 ilçe listesi** (kullanıcı isteği): `reports/endeks-ilk20-ilceler-istanbul.md` — her iş türü (market 3 format dahil) için ilk 20 hücre: sıra, sıra aralığı (p5–p95), ilçe (Türkçe ad; kısmi kapsamlı ilçeler "kısmi" işaretli), lat/lng; altında ilçe sayım özeti (ilçe → kaç hücre) ve sınırlılık notu (sıra aralığı form/eşik belirsizliğini içermez; vekil ve kalibrasyon sınırlılıkları; ciro değildir).
6. **Ana rapor:** `reports/model-faz5-endeks.md`'ye "Seçilen formlar (karar 28)" bölümü ekle: yeni sonuçların özeti, yeni duyarlılık, histogram ve yoğunlaşma (yeni PNG'ler aynı adla yeniden üretilebilir), Bilinmeyenler güncellemesi. Değerlendiricinin küçük bulgularını düzelt: Bölüm 7'deki "hepsi ilçesiz" → "il dışı veya ilçesiz"; açıklamasız "(16283)" gibi sayıları ya açıkla (satır indeksi ise h3 kimliği yaz) ya kaldır; Bölüm 2.3'teki "aşağıdaki tablolarda" atfını düzelt.

## Kısıtlar
- Ağırlık, işaret, kategori, onay alanı DEĞİŞMEZ. Market endeksi değişmez.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (308 + yeni).
- Raporlarda mutlak yerel yol yok; ciro yok; siyasi veri yok; "başarılı" yok; her ilk-20 iddiasında sıra aralığı ve sınırlılık var (CLAUDE.md kural 8).
- `data/firma/` ve uzman anahtarları açılmaz. Git commit yok. Paket kurma yok.

## Başarı ölçütü
- Profillerde form alanları var ve kod formu profilden okuyor (testli); ağırlıklar aynı.
- Kafe C (T = pozitif sayımlarda p75), ofis ve yazılım D ile endeksler yeniden üretilmiş; market birebir aynı.
- `reports/endeks-kafe-esik-duyarlilik-istanbul.md` ve `reports/endeks-ilk20-ilceler-istanbul.md` var; ana rapor güncellenmiş.
