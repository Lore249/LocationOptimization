# Faz 5 Adım 5.4a — Tanım 2: ticari ofis ve yazılım ofisi için daraltılmış pozitif tanımı ve yeni 50 örnek

Durum: ONAYLI (kullanıcı, 2026-12-11). Bu dosya yeni örnek çekilmeden ÖNCE commit edilir (sonuçlardan önce sabit).
Ajan: model-ajani. Denetim: degerlendirici. Model kurulmaz; 5.4b'ye geçilmez.

## Kararlar (kullanıcı, 2026-12-11)
- **Ticari ofis, tanım 2:** pozitif kategori kümesi yalnızca `corporate_or_business_office` (`coworking_space` çıkarıldı).
- **Yazılım ofisi, tanım 2:** pozitif kategori kümesi yalnızca `software_development` (`information_technology_company` çıkarıldı).
- Market ve kafe-restoran tanımları değişmez; onların kesinleştirmesi `tasks/faz5-yerlesim-a-kesinlestirme.md` ile yapılır.
- **Kalite eşiği değişmez:** en az 40/50 "uygun".

## Sabitler (sonuçlardan önce)
- Yeni 50 örnek seed'i: **20261212** (her iki iş türü için; mevcut `ornek_sec` yöntemi: kimlikler sıralanıp tekilleştirilir, yerine koymasız basit rastgele örnek). Evren: tanım 2 pozitif kümesindeki, aday hücrelere (`aday_f5`) düşen POI'ler; etiket kuralı ve kalıcı kapalı süzgeci 5.4a ile aynı.
- Kontrol tablosunda gösterilecek 10 "uygun" satırın seed'i: **20261213**.
- Yeni örnek eski örnekten bağımsız çekilir; eski örnekle örtüşen kayıt sayısı raporlanır (örtüşme dışlanmaz).
- **Etiketleme:** mevcut kural tablosu (`models/yerlesim_pozitif_kural_istanbul.json`, `kural_uygula`) **değiştirilmeden** uygulanır; yeni kural eklenmez, kural silinmez. Hiçbir kurala uymayan satır tablodaki varsayılanı alır (şüpheli). Ajan bir satırın etiketine katılmıyorsa etiketi değiştirmez; "ajan notu" sütununa tek cümle yazar (kontrol tablosunda kullanıcı görür).

## Çıktılar
- Git dışı (adlı): `models/yerlesim_pozitif_ornek_tanim2_istanbul.csv`, `models/yerlesim_pozitif_etiket_tanim2_istanbul.csv`, `reports/yerlesim-pozitif-kontrol-tanim2-istanbul.md` (kontrol tablosu: biçim 5.4a ile aynı; şüpheli + uygun değil satırlarının hepsi, seed 20261213 ile 10 uygun, boş "Kullanıcı" sütunu, ek olarak "Ajan notu").
- Model raporuna (`reports/model-faz5-yerlesim-pozitif.md`) "Tanım 2 (ticari ofis, yazılım ofisi)" bölümü: yeni pozitif POI / pozitif hücre / π_lab / kısmi ilçe payı; yeni 50 örnek uygun-şüpheli-uygun değil sayıları ve eşiğe göre öneri (kesin karar kullanıcı kontrolünden sonra); sızıntı ön listesi (çıkan / kalan özgü bileşenler) ve kendi kategorisinin `poi_10dk` içindeki payı tanım 2'ye göre yeniden. Tanım 1 sonuçları (ofis 19/50, yazılım 20/50) iz için raporda kalır, "tanım 1" diye etiketlenir.
- `models/yerlesim_pozitif_istanbul.json`: tanım 2 sayıları ayrı anahtarla eklenir (tanım 1 sayıları silinmez).

## Kısıtlar
- Kod `--sehir` alır; sayılar koddan üretilir; testler uydurma adla yazılır (CLAUDE.md kural 14).
- Korunan dosyalar değişmez (SHA-256 önce/sonra): 6 `features/endeks_istanbul_*.parquet`, 4 `models/profiller/*.json`, `models/agirliklar.json`, `reports/endeks-ilk20-ilceler-istanbul.md`, `reports/yerlesim-pozitif-kontrol-istanbul.md` ve yedeği.
- `data/firma/` açılmaz; ajan commit yapmaz; paket kurmaz; ciro, kira, bütçe, siyasi veri yok.
