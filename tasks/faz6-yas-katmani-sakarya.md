# Faz 6.2c: Yaş katmanı ölçümü (20-34), Sakarya

Tarih: 2026-12-22. Ajan: veri-ajani. Denetim: degerlendirici. Dayanak: karar 45, karar 53, `tasks/faz6-yas-katmani.md` (İstanbul görevi). Kapı 6'nın yaş katmanı maddesi için.

**Bu dosya Sakarya yaş verisine bakılmadan commit edilir.**

## Amaç
Sakarya aday hücrelerinde 20-34 yaş payının ilçe içinde değişip değişmediğini, İstanbul'dakiyle aynı ölçüt ve aynı araçla ölçmek.

## Ölçüt ve hesap kuralları
`tasks/faz6-yas-katmani.md` "Karar ölçütü" ve "Hesap kuralları" bölümleri aynen geçerlidir (p90 − p10 < 2,0 puan; sayılan ilçelerin en az yarısı; en az 10 aday hücre; toplam nüfusu 0 olan hücre dışarıda; 50 kişi duyarlılığı yalnızca bilgi). Hiçbiri değiştirilmez.
Sakarya'ya özgü girdiler:
- Aday hücreler: `features/endeks_market_tek_sakarya.parquet` (22.849 hücre).
- İlçe eşlemesi: `data/islenmis/hucre_ilce_sakarya.parquet` (16 ilçe).

## Kaynak
- WorldPop R2025A yaş-cinsiyet, 100 m, 2025, CC BY 4.0; İstanbul'da kullanılan ürün ve sürümün aynısı.
- Önce `data/ham/worldpop_yas/` ve `data/KUNYE.md` incelenir: eldeki dosyalar Sakarya'yı kapsıyorsa yeniden indirilmez.
- Kapsamıyorsa yalnızca eksik alan indirilir. Boyut önceden raporlanır; 3 GB'ı aşarsa ya da ürün türü farklıysa indirilmez, durulur. İstanbul ham dosyalarının üzerine yazılmaz.
- Yeni indirme `data/KUNYE.md`'ye işlenir (dosya adı, boyut, SHA-256, tarih, kırpma kutusu, lisans).

## Çıktılar
- `data/islenmis/yas_2034_sakarya.parquet` (git dışı), `models/yas_katmani_sakarya.json` (yalnızca özet; hücre kimliği yok).
- `reports/veri-faz6-yas-katmani-sakarya.md`: kaynak kontrolü, ölçüt, ilçe tablosu, sonuç, duyarlılık, bilinmeyenler. Şu cümle aynen yer alır: "2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur."
- Araçta Sakarya için kod değişikliği gerekirse en küçük değişiklik yapılır, testi yazılır ve İstanbul sonucunun aynı kaldığı gösterilir.

## Sonuç nasıl kullanılır
- "Değişmiyor": katman ve hedef kitle filtresi eklenmez (karar 45).
- "Değişiyor": uygulamaya hiçbir şey eklenmez; sonuç kullanıcıya gösterilir, karar kullanıcınındır.

## Başarı ölçütü
- Aday hücre sayısı 22.849 ile tutarlı; dışarıda kalanlar gerekçeli.
- Aday hücrelerdeki toplam nüfus, `h3_sakarya` `nufus` sütunuyla karşılaştırılmış; fark %2'yi aşarsa nedeni yazılmış.
- İstanbul çıktılarının SHA-256 değerleri değişmemiş (`data/islenmis`, `features`, `models`, `data/uygulama/istanbul`).
- `.venv/Scripts/python.exe -I -m pytest -q` geçer; `tools/ad_taramasi.py` TEMİZ; iki kayıt doğrulaması (`--sehir istanbul --dogrula`) uyarısız TAMAM; `data/uygulama/kullanim/` boş.
- Geçici dosyalar `gecici/yas_katmani_sakarya/` altında. Proje dışına yazılmaz, dosya silinmez, commit yapılmaz, `data/firma/` açılmaz, siyasi veri yok.
