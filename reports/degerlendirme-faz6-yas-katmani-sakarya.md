Karar: KABUL

# Değerlendirme: Faz 6.2c yaş katmanı ölçümü (20-34), Sakarya

Tarih: 2026-12-22. Denetlenen: `reports/veri-faz6-yas-katmani-sakarya.md`, `models/yas_katmani_sakarya.json`, `data/KUNYE.md` farkı. Ölçüt: `tasks/faz6-yas-katmani.md`, `tasks/faz6-yas-katmani-sakarya.md`.

## 1. Bağımsız yeniden hesap
Betik: `gecici/degerlendirme-yas-sakarya/hesap.py`. Türkiye ham rasterlarını doğrudan okur; ajanın aracını, kırpık rasterlarını ve ara tablosunu kullanmaz.

Birim: pay önce oran (0-1) olarak hesaplandı, sonra 100 ile çarpıldı. JSON ve rapordaki genişlik yüzde puanıdır; 2,0 eşiğiyle aynı birimdedir. Birim hatası yok.

| İlçe | Hücre | p10 (%) | p90 (%) | Genişlik (puan) | JSON |
|---|---|---|---|---|---|
| Erenler | 806 | 22,2883 | 22,3128 | 0,024497 | 0,024497 |
| Adapazarı | 1.920 | 21,1794 | 21,1796 | 0,000210 | 0,000210 |
| Serdivan | 807 | 27,3055 | 27,3057 | 0,000186 | 0,000186 |
| Taraklı | 631 | 19,7184 | 19,7189 | 0,000452 | 0,000452 |

- 16 ilçenin tamamında genişlik JSON ile 6 ondalıkta aynı. Dar ilçe 16/16; en geniş Erenler. Sonuç "değişmiyor".
- Aday hücre 22.849, tekrarsız, ilçesiz 0. Nüfusu 0 olan 97; kullanılan 22.752. Aday toplam nüfusu 1.107.711.
- 50 kişi duyarlılığı: 3.140 hücre, dar 16/16, en geniş 0,0289 puan (Karapürçek). Raporla aynı.
- Medyandan 0,01 puandan az sapan 21.527 / 22.752 hücre; ilçe başına ayrı pay değeri medyan 435, en çok 750. Raporla aynı.

## 2. Yorum
- Rapor nedeni ihtiyatlı anlatıyor: örüntü, oranların ilçe ya da benzer bir idari düzeyde uygulanmasıyla uyumlu; WorldPop ifadesi olmadığı ve bunun olası açıklama olduğu yazılı.
- Rapor, sonucun bu ürünün ilçe içi farkı neredeyse taşımadığını gösterdiğini, gerçek ilçe içi dağılımın sabit olduğunu göstermediğini açıkça yazıyor. Gençlerin eşit dağıldığı iddiası yok.
- Ek gözlem (düzeltme gerektirmez): Geyve ile Karapürçek (20,863) ve Ferizli ile Kaynarca (22,994) neredeyse aynı paya sahip. Oranların kimi yerde ilçeden daha kaba bir birimden gelmiş olabileceğini düşündürür; kanıt değildir.
- Ek gözlem: ilçe içi en küçük-en büyük farkı 1,4 ile 8,4 puan arasında. Bu, az sayıda sapan hücreden gelir; ölçüt p10-p90 olduğu için sonucu etkilemez. Rapor sapan hücrelerin araştırılmadığını yazıyor.

## 3. Ölçüt
- `tasks/faz6-yas-katmani.md` ve `tools/yas_katmani.py` son olarak İstanbul ölçümünün commit'lerinde ya da öncesinde değişti; çalışma ağacında fark yok. Sakarya görev dosyası commit'i 21:22:52, kırpık rasterlar 21:23.
- "2 puan keyfi bir varsayımdır, veriye bakmadan sabitlenmiştir ve kaynağı yoktur." cümlesi raporda ve JSON'da aynen var.

## 4. Kaynak ve künye
- Ham raster sınırı 25,666 35,812 44,818 42,105 (22.983 x 7.552, EPSG:4326); Sakarya kutusu içinde.
- Dosyalar İstanbul'da kullanılanların aynısı (R2025A v1, CN, 100 m, 2025; dosya tarihi 2026-12-19). 8 dosyanın boyutu ve SHA-256 değeri yeniden hesaplandı, `data/KUNYE.md` ile 8/8 eşleşti.
- Yeni künye satırı doğru: dosya yolları, kutu, 1.222 x 1.070 piksel, yeni indirme yok, CC BY 4.0 (atıf). Türetilmiş dosyaların SHA-256 değeri satırda yok; görev bunu yalnızca yeni indirme için istiyor, İstanbul satırı da aynı biçimde.

## 5. Değişmeyenler
- `sha_once.txt`: 155 dosyanın 155'i aynı, fark 0. Listede olmayan 10 dosya var, hepsi Sakarya yaş çıktısı (8 kırpık raster, 1 parquet, 1 JSON).
- `tools/`, `app/`, `tests/`: git farkı yok.
- JSON'da hücre kimliği yok. 15 haneli dört eşleşme ondalık sayıların parçasıdır.
- `yas_2034_sakarya.parquet`, `kirpik_sakarya/` ve `gecici/` git dışı.

## 6. Kapı 6 kontrolleri (bu görevle ilgili maddeler)
- `pytest -q`: 1251 geçti, 1 uyarı (545,9 sn).
- `tools/ad_taramasi.py`: TEMİZ.
- `ileriye_kayit.py --sehir istanbul --dogrula`: TAMAM, 14 dosya, uyarısız. `market_tek.py --sehir istanbul --dogrula`: TAMAM, 3 dosya, uyarısız.
- `data/uygulama/kullanim/`: boş.
- Yasak ifade taraması (rapor ve JSON): bulgu yok. Ciro yok; siyasi veri yalnızca "kullanılmadı" beyanında geçiyor.
- Yaş katmanı maddesi: ilçe içi ölçüm raporlanmış; karar 45 uygulanmış (uygulamaya ekleme yok).
- Kapı 6'nın diğer maddeleri bu görevin kapsamında değil, denetlenmedi.

## Yapılmayan kontroller
- WorldPop sayfası ve lisans metni çevrimiçi yeniden açılmadı; künyedeki kayıt esas alındı.
- Ajanın "`data/firma/` açılmadı" ve "proje dışına yazılmadı" beyanları geriye dönük kanıtlanamaz.

## Geçici dosyalar
`gecici/degerlendirme-yas-sakarya/`: `hesap.py`, `once.txt`, `simdi.txt`.

## Kullanıcıya bakılacaklar
1. Sonuç "bu veri ilçe içi yaş farkını göstermiyor" demektir; "Sakarya'da gençler eşit dağılıyor" diye okunmamalı.
2. Yaş katmanının ve hedef kitle filtresinin Sakarya'da da eklenmemesi (karar 45).

KABUL
