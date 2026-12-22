# Veri raporu: Faz 6.2c yaş katmanı ölçümü (20-34), Sakarya

Tarih: 2026-12-22. Görev: `tasks/faz6-yas-katmani-sakarya.md` (ölçüt ve hesap kuralları: `tasks/faz6-yas-katmani.md`). Sorumlu: veri-ajani. Değerlendirici denetimi bekleniyor.

## Durum
Ölçüm tamamlandı. Sonuç: **"değişmiyor"** (sayılan 16 ilçenin 16 tanesi "dar"). Ölçüt ve araç İstanbul ölçümüyle aynıdır; ikisi de değiştirilmedi. Görev dosyasındaki kurala göre katman ve hedef kitle filtresi eklenmez (karar 45). Uygulamaya hiçbir şey eklenmedi.

## Kaynak kontrolü
- Eldeki 8 ham dosya (`data/ham/worldpop_yas/`) tüm Türkiye'yi kapsıyor (sınır: 25,666 35,812 44,818 42,105; 22.983 x 7.552 piksel); Sakarya bbox'ı (29,9923 40,2924 31,0108 41,1843) bunun içinde. **İndirme yapılmadı.**
- Ürün: WorldPop Global2 R2025A v1 yaş-cinsiyet, constrained (CN), 100 m, 2025, CC BY 4.0, atıf zorunlu (dosya adları, boyut ve SHA-256: `data/KUNYE.md` Faz 6 satırı). İstanbul'da kullanılan dosyaların aynısı.

## Ölçüt (aynen)
- Her ilçe için aday hücrelerin 20-34 payının 10. ve 90. yüzdeliği; genişlik = p90 − p10 (yüzde puanı). Genişliği 2,0 puandan dar (p90 − p10 < 2,0) olan ilçe "dar" sayılır; sayılan ilçelerin en az yarısı dar ise "değişmiyor".
- **2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur.**
- Sayılan ilçe: en az 10 aday hücresi olan ilçe. Toplam nüfusu 0 olan hücre dışarıda. Pay = (20-24 + 25-29 + 30-34, kadın + erkek) / (T_F + T_M), hücre bazında, yüzde.

## Girdi dosyaları
- `data/ham/worldpop_yas/tur_*_2025_CN_100m_R2025A_v1.tif` (8 dosya, git dışı).
- `features/endeks_market_tek_sakarya.parquet` (aday kümesi: 22.849 hücre; yalnızca `h3` ve `adm2_pcode` okundu).
- `data/islenmis/h3_sakarya.parquet` (`nufus` sütunu), `data/islenmis/hucre_ilce_sakarya.parquet` (ilçe adı eşlemesi), `config/sehirler.json` (bbox).
- Araçlar: `tools/yas_katmani.py`, `tools/h3_indirge.py`, `tools/nufus_cek.py`, `tools/sehir.py`.

## Çıktı dosyaları
- `data/islenmis/yas_2034_sakarya.parquet` (git dışı; 41.555 satır, `aday` bayrağıyla).
- `models/yas_katmani_sakarya.json` (yalnızca özet; hücre kimliği yok).
- `data/ham/worldpop_yas/kirpik_sakarya/` (8 kırpık raster, git dışı).
- `data/KUNYE.md` (bir türetilmiş satır eklendi).
- `reports/veri-faz6-yas-katmani-sakarya.md` (bu dosya).
- Geçici (git dışı), `gecici/yas_katmani_sakarya/`: `kontrol.py`, `rapor_yaz.py`, `kunye_ekle.py`, `sha_once.txt`, `sha_sonra.txt`.

## Ne yapıldı
- `.venv/Scripts/python.exe -I tools/yas_katmani.py --sehir sakarya` çalıştırıldı. Araçta kod değişikliği yapılmadı.
- Aday hücre 22.849; toplamı 0 olan 97 hücre dışarıda; kalan 22.752 hücre. 16 ilçe sayıldı, sayılmayan 0.
- Harita ve grafik üretilmedi (görev çıktıları arasında yok).

## İlçe tablosu
p10 ve p90 yüzde, genişlik yüzde puanıdır. Son sütun duyarlılıktır (hücre / genişlik); yalnızca bilgi.

| Kod | İlçe | Hücre | p10 | p90 | Genişlik (p90−p10) | Ölçüt | Duyarlılık (hücre / genişlik) |
|---|---|---|---|---|---|---|---|
| TUR054001 | Adapazari | 1.920 | 21,179 | 21,180 | 0,0002 | dar | 583 / 0,0000 |
| TUR054002 | Akyazi | 2.869 | 21,444 | 21,444 | 0,0002 | dar | 383 / 0,0000 |
| TUR054003 | Arifiye | 558 | 25,036 | 25,037 | 0,0001 | dar | 231 / 0,0000 |
| TUR054004 | Erenler | 806 | 22,288 | 22,313 | 0,0245 | dar | 232 / 0,0000 |
| TUR054005 | Ferizli | 968 | 22,994 | 22,994 | 0,0003 | dar | 125 / 0,0000 |
| TUR054006 | Geyve | 2.482 | 20,863 | 20,864 | 0,0004 | dar | 180 / 0,0000 |
| TUR054007 | Hendek | 2.872 | 22,435 | 22,435 | 0,0003 | dar | 287 / 0,0000 |
| TUR054008 | Karapurcek | 552 | 20,863 | 20,864 | 0,0004 | dar | 63 / 0,0289 |
| TUR054009 | Karasu | 2.354 | 19,969 | 19,969 | 0,0003 | dar | 191 / 0,0000 |
| TUR054010 | Kaynarca | 1.674 | 22,994 | 22,994 | 0,0003 | dar | 95 / 0,0000 |
| TUR054011 | Kocaali | 1.654 | 19,892 | 19,892 | 0,0002 | dar | 87 / 0,0000 |
| TUR054012 | Pamukova | 1.238 | 20,173 | 20,173 | 0,0005 | dar | 115 / 0,0000 |
| TUR054013 | Sapanca | 616 | 21,483 | 21,484 | 0,0001 | dar | 155 / 0,0000 |
| TUR054014 | Serdivan | 807 | 27,306 | 27,306 | 0,0002 | dar | 305 / 0,0000 |
| TUR054015 | Sogutlu | 751 | 20,045 | 20,045 | 0,0006 | dar | 80 / 0,0000 |
| TUR054016 | Tarakli | 631 | 19,718 | 19,719 | 0,0005 | dar | 28 / 0,0000 |

## Sonuç
- Sayılan ilçe 16, dar 16. Karar: **değişmiyor**.
- Genişlikler: en küçük 0,000107, medyan 0,000302, en büyük 0,0245 puan (Erenler).
- Aday hücrelerde genel pay özeti (ilçesiz, bilgi): en az 16,62, p10 19,89, medyan 21,18, p90 22,99, en çok 27,31 yüzde.

## Duyarlılık (bilgi, karar değil)
Toplam nüfusu 50'den az aday hücreler çıkarılınca kalan 3.140 hücre; sayılan 16 ilçe, dar 16, sayılmayan 0; en büyük genişlik 0,0289 puan; sonuç **değişmiyor**.

## Gözlem (ölçüt dışı)
- İlçelerin orta değeri (p10 ile p90 ortası) en az 19,72, en çok 27,31 yüzde (JSON'dan hesaplandı). Pay ilçeler arasında farklı, ilçe içinde p10-p90 aralığı dar.
- Aşağıdaki iki sayı araçtan gelmez; git dışı `gecici/yas_katmani_sakarya/kontrol.py` ile `yas_2034_sakarya.parquet` üzerinden üretildi (süzgeç: `aday` ve `toplam_yas_dosyalari > 0`; sütun: `pay_yuzde`):
  - Kendi ilçesinin medyan payından 0,01 puandan az sapan hücre: 21.527 / 22.752 (%94,6). Hesap: `(pay_yuzde - groupby(adm2_pcode).transform("median")).abs() < 0.01`.
  - İlçe başına ayrı pay değeri sayısı (6 ondalık): medyan 435, en çok 750. Hesap: `round(6).nunique()`, ilçe bazında.
- Bu örüntü, yaş oranlarının ilçe ya da benzer bir idari düzeyde uygulanmış olmasıyla uyumludur; bunu söyleyen bir WorldPop ifadesi elde yok. Olası açıklama olarak kayıtlıdır.

## Doğrulama
- **Boşluk ve değer aralığı (kırpık, 8 raster, `kontrol.py`):** her biri 1.222 x 1.070 piksel, 276.628 geçerli piksel, dosya boyutu yaklaşık 1,14-1,15 MB; negatif değer yok; en küçük 0; en büyük: yaş grupları 4,51-6,69, T_F 57,98, T_M 56,72 kişi/piksel.
- **Aday hücre sayısı:** 22.849 (görevdeki 22.849 ile tutarlı). Dışarıdaki 97 hücrenin gerekçesi: yaş dosyalarında toplam 0; aynı hücrelerde mevcut `nufus` da 0 (97 / 97).
- **Toplam nüfus karşılaştırması:** aday hücrelerde `h3_sakarya` `nufus` toplamı 1.107.711; yaş dosyalarından T_F + T_M 1.107.711; göreli fark %0,0000013 (eşik %2: aşılmadı). Hücre başına en büyük mutlak fark 0,00009 kişi.
- **JSON alan adları:** `bbox_*` adlı alanlar Sakarya'da bbox'ı değil, `h3_sakarya` hücrelerini (ilçe birleşimi) toplar. `h3_tablosu_disina_dusen_hucre` (23.696) bbox içinde olup bu tabloda bulunmayan hücrelerdir; yaş grupları ve toplam için ayrı ayrı sayılıp toplanır. Kırpık raster toplamları (T_F + T_M) bu nedenle tablo toplamından büyüktür.
- **İstanbul çıktıları:** ölçümden önce alınan 155 dosyalık SHA-256 listesindeki (data/islenmis, features, models, data/uygulama/istanbul ve sakarya, data/ham/worldpop_yas) dosyaların hiçbiri değişmedi ya da silinmedi; yalnızca Sakarya'nın yeni dosyaları eklendi.
- **Testler:** `pytest -q`: 1251 geçti, 1 uyarı (539,9 sn).
- **Kontroller:** `tools/ad_taramasi.py`: TEMİZ. `ileriye_kayit.py --sehir istanbul --dogrula`: TAMAM (14 dosya, uyarısız). `market_tek.py --sehir istanbul --dogrula`: TAMAM (3 dosya, uyarısız). `data/uygulama/kullanim/` boş.
- Commit yapılmadı, dosya silinmedi, `data/firma/` açılmadı, siyasi veri kullanılmadı, proje dışına veri dosyası yazılmadı.

## Bilinmeyenler ve riskler
- Yaş oranlarının hangi idari düzeyden geldiği bilinmiyor. "Değişmiyor" sonucu, **bu ürünün** ilçe içinde yaş payı farkını neredeyse taşımadığını gösterir; gerçek ilçe içi yaş dağılımının sabit olduğunu göstermez.
- 2 puan eşiği keyfidir ve kaynağı yoktur.
- Ürün 2025 modelleme tahminidir, sayım değildir; BM toplamına göre düzeltilmemiştir. Pay bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez.
- Genel en küçük pay (16,62) ilçe p10 değerlerinin altındadır; az sayıdaki sapan hücrenin nedeni araştırılmadı.
- Değerlendirici denetimi ve bağımsız ilçe p10/p90 yeniden hesabı bekleniyor.
