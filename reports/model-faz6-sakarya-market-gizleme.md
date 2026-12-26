# Faz 6: Sakarya market ve spor salonu sonuçlarının gizlenmesi (karar 64 ve 65)

Görev: `tasks/faz6-sakarya-market-gizleme.md` ("Ek (karar 65)" dahil). Uygulayan: model-ajani. Tarih: 2026-12-26. Kapı 6 geçmiş sayılmaz; kabul kararı değerlendirici ve kullanıcınındır.

Tarihçe: karar 64 ile Sakarya spor salonuna bir ek cümle eklenmişti; karar 65 ile bu cümle commit edilmeden kaldırıldı ve spor salonu da gizlendi.

## Yapılan
- Sakarya + Market ve Sakarya + Spor salonu seçilince yalnızca o seçimin gizleme metni gösterilir (sarı uyarı kutusu). Sonuç başlığı, kalite kutusu, harita, kartlar, indirme düğmeleri ve iki kapalı bölüm çizilmez; arama kaydı yazılmaz. Üç soru ekranda kalır. Market metni karar 64'teki, spor salonu metni karar 65'teki metindir.
- Gizleme `sorgula()` içinde veri okunmadan, ayrıca ekran verisinin tek üreticisi `ekran_olustur` içinde uygulanır (`SonucGizliHatasi`). Gizli seçim için CSV ve KML üretilemez. Atlatma parametresi yoktur.
- Kural dosyası `config/sonuc_gosterim.json`: şehir, iş türü, davranış (tek geçerli değer `gizle`), metin, kaynak (dosya, tablo, sütun), tarih, karar no, kontrolün türü. Sayı alanları (`sanayi_bolge_sayisi`, `ilk_n`) ve yer tutucular yalnızca birlikte yazılır.
  - Market: 9/10, `reports/model-faz6-sanayi-sinama.md`, "ana, tasarım dahil" sütunu; yapay zekâ kontrolü, insan kontrolü değil.
  - Spor salonu: sayı yok; kaynak `reports/kapi6-bolgeler.md`, "Gördüğüm" sütunu (kullanıcının gözle kontrolü, insan kontrolü, 2026-12-26).
- Dosya sorunlarında sonuç gösterilmez: dosya yok, bozuk, liste boş, alan eksik, tür yanlış, sayı tutarsız, sayı ve yer tutucu uyumsuz, davranış, şehir ya da iş türü tanınmıyor, aynı seçim iki kez yazılmışsa hiçbir seçimde sonuç gösterilmez; var olan sade dosya hatası görünür. Tek istisna `config/sehirler.json` dosyası da olmayan uydurma test kökleridir.

## Düzeltme 1 (değerlendirici RED, tur 1)
- Bulgu: `sorgula("sakarya", "Market")`, `"MARKET"` ve `"Spor_salonu"` gizlemeyi atlatıyordu (dosya sistemi harf ayırmadığı için katman açılıyor, kural bulunmuyordu); ekran verisi, CSV ve KML üretilebiliyordu.
- Düzeltme: `app/sorgu.py` `_gizli_ise_reddet` başında şehir ve iş türü kodu, `tools/sehir.py` şehir kodu kuralıyla (yalnızca küçük harf ASCII, rakam, `_`; tam eşleşme) kural aramasından ve veri okumadan önce denetlenir; geçersizse `GirdiHatasi` (ekranda var olan sade girdi hatası). Her ikisi de `sorgula` ve `ekran_olustur` bu işlevi çağırdığı için kapsanır.
- Yeni testler (`tests/test_sakarya_gizleme.py`): iş türü için 17 bozuk yazım, şehir için 12 bozuk yazım (iki gizli türle), İstanbul için 2; yeni bir katmanın (`yeni_tur_2`) kod değişmeden listeye girip sorgulanması.
- Değerlendiricinin deneme betiğinde üç yazım artık reddediliyor.

## Değişen ve yeni dosyalar
| dosya | değişiklik |
|---|---|
| `config/sonuc_gosterim.json` | yeni, iki `gizle` kaydı |
| `app/sorgu.py` | kural okuma, iki hata sınıfı, `sorgula` ve `ekran_olustur` denetimi |
| `app/uygulama.py` | gizleme metninin gösterilmesi |
| `tests/test_sakarya_gizleme.py` | yeni (109 test) |
| `tests/conftest.py` | `gizlemeyi_kapat` yardımcısı |
| `tests/test_sakarya_uygulama.py`, `tests/test_uydu_notu.py`, `tests/test_csv_excel.py`, `tests/test_rakip_gerekce.py` | aşağıda |
| `reports/uygulama-ornekleri.md` | Örnek 5 ve 6'ya tarihli not ve yeni ekran; eski ekran metinleri silinmedi |

`app/` ve var olan test dosyalarının satır sonları korundu (karışık satır sonlu `tests/test_sakarya_uygulama.py` dahil; LF olan `tests/conftest.py` LF kaldı). Yeni iki dosya CRLF'dir.

## Değişen var olan testler
Neden: aşağıdaki testler Sakarya market ya da spor salonu sonucunu okuyor ve karar 64, 65 sonrası gizlemeye takılıyor. Commit'teki hiçbir test ya da iddia silinmedi, atlanmadı, daraltılmadı. (Karar 64 için yazılıp commit edilmeyen ek cümle testleri kaldırıldı.)

`gizlemeyi_kapat` gizleme kuralını yalnızca test içinde monkeypatch ile devre dışı bırakır. "Gizli ekran denetimi" (`gizli_ekran_denetle`): tek uyarı kutusu o seçimin gizleme metnidir; başlık, kalite kutusu, harita, kart, indirme, kapalı bölüm ve bölge sayısı sorusu yoktur.

### Yalnızca sorgu ve dosya düzeyi (eski: doğrudan `sorgula`; yeni: önce `gizlemeyi_kapat()`, iddialar aynı)
- `test_sakarya_uygulama.py`: `test_sakarya_bes_is_turunun_etiketi`, `test_karar59_notu_ekranda_ve_uc_dosyada`, `test_sakarya_gorunen_metin_csv_kml_yasak_kelimesiz`, `test_kml_gecerli_xml_ve_sade_csv_bolge_sayisi`, `test_sakarya_ilk_3_10_20_bolge_araciyla_ayni`, `test_sakarya_sade_alanlarda_jargon_ve_yasak_ifade_yok`, `test_kapsam_eksikligi_sayilari_dosyadan_okunur_ve_istanbuldan_buyuk`, `test_sakarya_rakip_notu_sakarya_sayilariyla_ve_istanbul_metni_degismedi`, `test_sakarya_kullanim_kaydi_gercek_klasore_yazmaz`, `test_rakip_esigi_sifirsa_cok_denmez_orta_ve_az_ayni_sonuc`, `test_sakarya_kapsam_cumlesi_daraltildi_ekranda_ve_dosyada`
- `test_uydu_notu.py`: `test_ayrintili_csv_son_sutun_baglanti_digerleri_degismez`
- `test_csv_excel.py`: `test_bicim_ve_degerler_katmanla_ayni`
- `test_rakip_gerekce.py`: `test_sakarya_gercek_katmanda_rakip_sifir_kartlarda_celiski_yok`

### Arayüz testleri
| test | eski | yeni |
|---|---|---|
| `test_ekranda_etiket_not_ve_kaynak_satiri` (market, spor salonu) | sonuç ekranı denetlenir | önce gizli ekran ve "kayıt yok" denetimi; sonra kural kapalı, eski iddialar |
| `test_uc_tik_en_fazla_uc_secim_sakaryada` | market seçilince sonuç başlığı, ilçe süzgeci | önce gizli ekran ve düğme yok; sonra kural kapalı, eski iddialar |
| `test_ayrintilar_karar60_tek_cumle_ve_istanbul_sinamasi_basligi_altinda` (market, spor salonu) | kapalı bölüm metinleri | önce gizli ekran; sonra kural kapalı, eski iddialar |
| `test_yasak_ifade_tum_ekranda_sakarya` | beş iş türü gezilir | beş iş türü gerçek ekranda (market ve spor salonu gizleme metni), ardından kural kapalı beş iş türü yeniden |
| `test_ekranda_sakarya_kapsam_kutusu_daraltilmis` | market kapsam kutusu | önce gizli ekran; sonra kural kapalı, eski iddia |
| `test_uydu_notu.py::test_ekranda_not_gorunur_ve_kart_basina_bir_dogru_baglanti` (sakarya-market, sakarya-spor_salonu) | not ve kart bağlantıları | önce gizli ekran ve bağlantı yok; sonra kural kapalı, eski iddialar (`sorgula` çağrısı ekran açıldıktan sonraya alındı) |

## Değişmezlik kanıtı
Aynı gerçek veri üzerinde HEAD kopyasının kodu (değişiklikten önceki hâl) ile son kod karşılaştırıldı (`gecici/gizleme/k65_once.json`, `k65_simdi.json`).
- Gizli olmayan 8 seçim, her biri rakip "Fark etmez" ve "Az olsun" ile (16 satır).
- İlçe süzgeçli 6 seçim: İstanbul market (Adalar), spor salonu (Şile, az rakip), kafe/restoran (Kadıköy ve Fatih); Sakarya ofis (Hendek), kafe/restoran (Adapazarı ve Serdivan), yazılım ofisi (Arifiye, az rakip).
- 22 satırın hepsinde kartlar, bütün bölgelerin sırası, sıra aralığı ve skoru, ekran verisinin tamamı, sade CSV, ayrıntılı CSV ve KML özetleri aynı.
- `data/uygulama/`, `models/`, `features/`: 121 dosyanın SHA-256 değerleri kod değişmeden alınan görüntüyle aynı (30 + 58 + 33).

## Test sonucu
`tests/` altındaki 56 dosya ve `tools/test_huff.py` (dosya başına ayrı süreç): **toplanan 1412, geçen 1412, kalan 0, atlanan 0**. 1412 = önceki 1303 + 109 yeni test. Testler bu Mac'te çalıştırıldı; Windows'ta çalıştırılmadı.

İşletme adı taraması (çalışma ağacı): TEMİZ. `data/uygulama/kullanim/` boş.

## Bilinmeyenler ve riskler
- Spor salonu gizlemesinin dayanağı kullanıcının iki bölgeye gözle bakışıdır (Sakarya spor salonu 1. sıra, aralık 1-2, ve 2. sıra, aralık 1-2). Listenin geri kalanı insan tarafından bakılmadı.
- Market metnindeki 9 sayısı yapay zekâ kontrolüdür, insan kontrolü değildir.
- Gizleme kuralı elle yazılır. Sıralama ya da veri yeniden üretilirse kural kendiliğinden güncellenmez: gizleme sürer, market sayısı yeniden sayılmalı, metinlerdeki ifadeler yeniden gözle denetlenmelidir.
- İlçe seçilince de gizlenir; o ilçenin listesinde sanayi alanı olup olmadığı ayrıca bakılmadı.
- Gizleme yalnızca uygulamadadır. İki endeks veri dosyalarında ve raporlarda durur; daha önce indirilmiş dosyalar etkilenmez.
- Gizli olmayan Sakarya seçimlerinin sorunsuz olduğu anlamı çıkmaz. Gözle kontrolde diğer Sakarya bölgelerinde "iş yerleri" de görüldü; kaynak tabloda ofis ve yazılım ofisinde ikinci ölçümde sanayi görünen bölgeler vardır.
- Ekranın tarayıcıdaki görünümü gözle sınanmadı; denetim streamlit AppTest ile başsızdır.
- Kod biçimi denetimi `sorgula` ve `ekran_olustur` içindir. `katman_yukle` ve `tools/bolge_birlestir.py` hazır katmanı ham okur (ekran verisi, CSV ve KML üretmez; uygulama gizli seçimde `katman_yukle` ile yalnızca ilçe listesini alır). Büyük harfli adla eklenecek yeni bir katman listede görünür ama sorgulanmaz. Windows'ta sınanmadı.
- Döngüsellik ve zaman sızıntısı: bu görevde özellik, model ya da ağırlık üretilmedi; yeni risk yoktur.

## Geçici dosyalar (git dışı, `gecici/gizleme/`)
Betikler: `anlik.py`, `anlik8.py`, `duzenle.py`, `testler.py`, `karar65.py` (bir kez çalışan düzenleme betikleri), `ekran.py`, `ekran65.py` (kullanılmadı), `tam.sh`. Çıktılar: `once.json`, `sonra.json`, `k65_*.json`, `ara_*.log`, `tam_*.log`, `tam_*.kod`, `say_*.txt`. `head/`: izlenen dosyaların HEAD kopyası (içinde test dosyaları da vardır; test sayısı ve değişmezlik karşılaştırması için). Hiçbiri silinmedi. Yeni testlerden biri, değiştirilmiş kural dosyasını pytest'in sistem geçici klasörüne yazar (işletme adı ve gerçek veri içermez).
