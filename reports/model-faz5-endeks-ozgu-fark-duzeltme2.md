# Model ajanı raporu: Faz 5 Adım 5.3d düzeltme 2 ("Fark ilk 20 ilçe özeti" sütununun kaldırılması, İstanbul)

Görev: `tasks/faz5-endeks-ozgu-fark-duzeltme2.md`. Ajan: model-ajani. Tarih: 2026-12-10. Dayanak: kullanıcı kararı (2026-12-10). Denetim degerlendirici ve kullanıcıdadır; bu rapor bir başarı iddiası taşımaz.

## Durum
Sütun üreticiden kaldırıldı, rapor yalnızca `endeks_ozgu.hesapla` + `endeks_ozgu.rapor` zinciriyle yeniden üretildi. Diskteki rapor kod çıktısıyla birebir aynı; 12 korunan dosya bayt düzeyinde aynı; pytest 332 geçti. Commit yapılmadı.

## Değişen satırlar (önce / sonra)
Raporun yalnızca Bölüm 2 özet tablosunun 5 satırı değişti (`diff`: 55-59. satırlar); başka satır değişmedi.

Önce:
```
| Profil | ... | Fark ilk 20: endeksteki sıra ortanca (min–maks) | Özgü ilk 20 ilçe özeti | Fark ilk 20 ilçe özeti |
|---|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | ... | 11.264 (8.677–12.980) | Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1 | Şile (kısmi) 15, Beykoz 5 |
| Ticari ofis | ... | 4.415 (1.780–12.469) | Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4 | Esenyurt 6, Tuzla 5, Arnavutköy (kısmi) 3, ... |
| Yazılım ofisi | ... | 7.908 (7.180–8.782) | Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1 | Eyüpsultan (kısmi) 13, Pendik (kısmi) 2, ... |
```
Sonra:
```
| Profil | ... | Fark ilk 20: endeksteki sıra ortanca (min–maks) | Özgü ilk 20 ilçe özeti |
|---|---|---|---|---|---|---|---|---|
| Kafe-restoran | ... | 11.264 (8.677–12.980) | Şişli 7, Fatih 6, Kadıköy 6, Beyoğlu 1 |
| Ticari ofis | ... | 4.415 (1.780–12.469) | Şişli 7, Beyoğlu 5, Fatih 4, Kadıköy 4 |
| Yazılım ofisi | ... | 7.908 (7.180–8.782) | Şişli 16, Beyoğlu 2, Beşiktaş 1, Kadıköy 1 |
```
("..." ile gösterilen sütunlar değişmedi: ağırlık payı, Spearman, ilk 20 örtüşmeleri, sıra ortancaları.) Tablo 10 sütundan 9 sütuna indi. `grep -c "Fark ilk 20 ilçe özeti" reports/endeks-ozgu-fark-istanbul.md` sonucu 0.

Üretici (`tools/endeks_ozgu.py`): başlık satırı, ayraç satırı ve profil satırı hücresi kaldırıldı; başka kod değişmedi.

Metin atıfı: Sütuna doğrudan atıf yapan cümle yoktur. Sınırlılıktaki "üç listedeki 60 hücrenin 38'i kısmi kapsamlı ilçelerdedir" cümlesi ilçe adı vermeyen, kodla üretilen bir sayıdır ve sütunun içeriğine değil kapsam sınırlılığına dayanır; olduğu gibi bırakıldı. Bu kararı denetime açıyorum: sütunun kaldırılma gerekçesi (ilçe dağılımının yer önerisi gibi okunması) bu sayı için de geçerli sayılırsa cümle ayrıca sadeleştirilebilir (kullanıcı kararı). `reports/model-faz5-endeks.md` bu sütuna atıf yapmadığı için dokunulmadı.

`models/endeks_ozgu_fark_istanbul.json`: değişmedi (SHA-256 aynı).

## Test
- `test_ozgu_rapor_gercek_dosyalarla_fark_hucre_tablosu_kaldirildi` genişletildi: "Fark ilk 20 ilçe özeti" metninin yokluğu, "Özgü ilk 20 ilçe özeti" varlığı ve Bölüm 2 tablosunun başlık, ayraç ve 3 profil satırında eşit (9 sütun) sütun sayısı denetleniyor.
- `test_ozgu_rapor_diskteki_dosya_kod_ciktisiyla_ayni` (disk raporu ve JSON, kod çıktısıyla birebir) değişmeden geçiyor.
- `.venv/Scripts/python.exe -m pytest -q`: 332 geçti, skip yok (yeni test eklenmedi; mevcut test genişletildi).

## Birebir eşleşme kanıtı
Yeniden üretimden sonra ayrı bir denetimde `endeks_ozgu.hesapla` + `endeks_ozgu.rapor` çıktısı ile diskteki `reports/endeks-ozgu-fark-istanbul.md` karakter karakter karşılaştırıldı: `rapor_birebir True`.

## SHA-256
Üretilen dosyalar (tam):
| Dosya | Önce | Sonra |
|---|---|---|
| `reports/endeks-ozgu-fark-istanbul.md` | c03c2a121bfa52c7578b4abd36e7fafab6c657841d641e958ff39e06839f95b7 | 2144b3b8ece91466d8fc9bf6865627c0aad890790d9816439c879ec480772ee1 |
| `models/endeks_ozgu_fark_istanbul.json` | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 | 3dbe70dc4329b599b17ef03b70ee0daae01f65088733c298f65e4dabc75fb133 (aynı) |
| `reports/model-faz5-endeks.md` | 826450f66d9213b27af8aeb8f20c424bcbe8ea20f88182e59663cb967553751e | aynı |

Korunan 12 dosya (ilk 16 karakter; `diff` ile tam 64 karakterlik özetler de aynı):
| Dosya | Önce | Sonra | Aynı |
|---|---|---|---|
| `features/endeks_istanbul_kafe_restoran.parquet` | 3a7dfc2612367ff6 | 3a7dfc2612367ff6 | evet |
| `features/endeks_istanbul_ticari_ofis.parquet` | 4b680f9aeeadb28a | 4b680f9aeeadb28a | evet |
| `features/endeks_istanbul_yazilim_ofisi.parquet` | ba1b3869cb7aa093 | ba1b3869cb7aa093 | evet |
| `features/endeks_istanbul_market_indirim.parquet` | 339a9efcb83840d5 | 339a9efcb83840d5 | evet |
| `features/endeks_istanbul_market_mahalle_market.parquet` | 54497aa14fd2a4b0 | 54497aa14fd2a4b0 | evet |
| `features/endeks_istanbul_market_supermarket.parquet` | b0e9e24d9ca6586b | b0e9e24d9ca6586b | evet |
| `models/profiller/kafe_restoran.json` | 3f2ffc2dd769eded | 3f2ffc2dd769eded | evet |
| `models/profiller/ticari_ofis.json` | 13749014c7c0ad22 | 13749014c7c0ad22 | evet |
| `models/profiller/yazilim_ofisi.json` | 49253dab99948758 | 49253dab99948758 | evet |
| `models/profiller/market.json` | 0da5f982b1050c84 | 0da5f982b1050c84 | evet |
| `models/agirliklar.json` | 563d9a0167231121 | 563d9a0167231121 | evet |
| `reports/endeks-ilk20-ilceler-istanbul.md` | fbccc6f20b952fa8 | fbccc6f20b952fa8 | evet |

## Değişen dosyalar
`tools/endeks_ozgu.py`, `tests/test_endeks.py`, `reports/endeks-ozgu-fark-istanbul.md` (yeniden üretildi), bu rapor.

## Bilinmeyenler
- Sınırlılıktaki "38/60 kısmi kapsamlı ilçe" sayısı bırakıldı (yukarıda); kullanıcı bunun da kalkmasını isterse ayrı küçük düzeltme gerekir.
- Fark listesinin hücre düzeyindeki verisi (ilçe, koordinat, sıra aralığı) hâlâ `models/endeks_ozgu_fark_istanbul.json` içinde durur; raporda görünmez. Başka bir belge kaldırılan sütundaki ilçe sayılarını alıntılıyorsa güncel olmayabilir (bu görevde yalnızca `reports/model-faz5-endeks.md` kontrol edildi; atıf yok).
- Rapor-kod eşleşme testi, parquet dosyaları olmayan bir makinede atlanır.
