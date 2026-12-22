Karar: KABUL

# Değerlendirme: spor salonu kalite sonucu ve bölge katmanı, İstanbul (Faz 6.2b 3. adım)

Tarih: 2026-12-22. Değerlendirici: degerlendirici (bağımsız). Görev: `tasks/faz6-spor-salonu-bolge.md` (63ece28). Bağlam: `tasks/kararlar-faz5.md` karar 53, 54, 55; `tasks/faz6-bolge-birlestir.md`; `tasks/faz6-spor-salonu-kalite-kurali.md`. Ajan raporları: `reports/model-faz6-spor-salonu-endeks.md`, `reports/model-faz6-bolge.md` ("Ek: spor salonu").
Bu görev bir kapıya bağlı değildir; Kapı 6 listesinden ilgili maddeler (pytest, yasak ifadeler, ciro/siyasi yok, spor salonu kalite sonucunun etikete yansıması, `data/firma` yok) aşağıda kanıtlanmıştır. Uygulama (`app/` vb.) bu denetimin kapsamı dışındadır.

## Bulgular (her madde kanıtlı)

### 1. Karar 55 metni (rapor, JSON, git dışı tablo)
- `models/kalite_kontrol_spor_salonu_istanbul.json`: ornek 50, esik 40, `uygun` null, uygun_en_cok 37, uygun_degil 13, etiketlenmeyen 37, gecti false, kalite_etiketi "Zayıf", is_turu_etiketi "yalnızca endeks", etiket_kaynagi aynen "kullanıcı adına vekil etiketi; insan elle kontrolü yapılmadı". etiket_aciklamasi: Claude (sohbet asistanı), yalnızca ad, kategori ve confidence alanları, web araması yok, "insan kontrolü gibi sunulmaz". sinirlilik: makullük testi, kanıt değil, insan kontrolüyle değişebilir; ön etiketleri de bir yapay zekâ ajanı verdi. Kart notu "Spearman 0,939", sayı özet dosyasından okunuyor (0,93883…). `uygun` sayısı uydurulmamış (null ve açıklama var).
- 50 örnek kimliğinin SHA-256'sını kendim hesapladım (sıralı kimlikler, satır sonuyla birleşik): `09fe901b…4d59b0`, JSON'daki ve araçtaki sabitle aynı.
- `reports/model-faz6-spor-salonu-endeks.md`: "kullanıcı kontrolü bekliyor" ifadesi kalite bölümünden kalkmış; vekil etiketi cümlesi, Claude, üç alan, web araması yok, geçmedi (en çok 37/50, eşik 40/50), "yalnızca endeks" ve Zayıf, makullük testi ve ön etiket notu yazılmış.
- Git dışı kontrol tablosu (`reports/spor-salonu-kontrol-istanbul.md`, `.gitignore:43`): betikle ayrıştırdım (adları yazdırmadan): 50 satır; son sütunda 13 "uygun değil (vekil)", 37 boş; vekil satırları 1, 10, 13, 14, 16, 19, 21, 24, 28, 32, 44, 47, 49. Bunlar ajanın ön etiketindeki 13 "uygun değil" satırıyla aynı. Dosya başında etiketin kaynağı cümlesi var.

### 2. `tools/bolge_birlestir.py` değişikliği
- `git diff`: +50/-15 satır. `IS_TURLERI` (varsayılan dört) değişmedi; `EK_IS_TURLERI`/`TUM_IS_TURLERI`, profil yolu dalı, `ETKEN_AD_IS_TURU` ve `RAKIP_BIRIMI` sözlükleri, `rakip_metni` için `birim` parametresi, özet dosyasına bölüm ekleme eklenmiş. Hesap çekirdeği (`birlestir` içindeki skor, deneme, sıra, aralık, ilçe ataması) değişmemiş; yalnızca `is_turu` parametresi etken adına ve `rakip_birimi` sütununa geçiyor. En küçük değişiklik sayılır.
- Rakip metni: spor salonu "veri kaynağında kayıtlı spor salonu: N …" ve 0 için "veri kaynağında kayıtlı rakip yok (0, çevrede spor salonu olmadığı anlamına gelmez)". Katmanın 3.395 bölgesindeki etken metinlerinde "market" 0, "mağaza" 0. Spor salonu meta dosyasında `rakip_notu` null (BİM notu yok), `rakip_birimi` "spor salonu".
- Market metni eski haliyle aynı (test ve aşağıdaki 72 sorgu karşılaştırması).

### 3. Dört eski katman ve eski/yeni araç karşılaştırması
- 12 dosyanın SHA-256'sını kendim hesapladım (`gecici/degerlendirme-spor-bolge/sha_simdi.txt`); ajanın önceki listesiyle birebir aynı (ör. market parquet `a8b00624…2192cc`, kafe-restoran `b072c5b7…c846dd`, ticari ofis `3f2e95d6…39c25d`, yazılım ofisi `e1c17f33…797c84`); dosya tarihleri 2026-12-19 11:55.
- Eski araç `git show HEAD:tools/bolge_birlestir.py` ile `gecici/degerlendirme-spor-bolge/eski/` altına çıkarıldı. Dört iş türü x 6 ilçe seçimi (ajanınkinden farklı, rastgele seçimler dahil) x 3 tolerans = **72 sorguda eski ve yeni araç çıktısı aynı (fark 0)**.
- Yeni araçla market ve kafe-restoran katmanları bellekte yeniden hesaplandı: katman, deneme matrisi ve meta diskteki dosyalarla birebir aynı.
- `models/bolge_ozet_istanbul.json`: `meta` ve dört eski bölüm git HEAD ile birebir aynı; yalnızca `spor_salonu` bölümü eklenmiş.

### 4. Bağımsız hesap (proje aracı içe aktarılmadan; `gecici/degerlendirme-spor-bolge/bagimsiz.py`)
Endeks dosyasından h3 ebeveyni (res 8), `groupby` ortalaması, kendi sıralamam (eşitlikte kimlik sırası), kendi ağırlık oynatmam (U(0,8;1,2), seed 20261208, 1.000 deneme) ve kendi yüzdelik sıra hesabım:
- Bölge 3.395, sıralanan 2.600, sıralanmayan 795 (rapordakiyle aynı). Skor farkı en çok 4,3e-14; nokta sıra farkı 0; p5 ve p95 farkı 0 (2.600 bölgenin hepsinde).
- Aralık genişliği ortanca 89,05; 100 üstü 1.154; p5 11, p95 259,1, en geniş 466,15; ilk 10'da ortanca 7, en geniş 26; nokta sıra aralık içinde 2.600/2.600.
- Örnek bölgeler (skor; sıra aralığı p5-p95, gösterim): sıra 1 99,162; 1-2 (Küçükçekmece, rakip 3). Sıra 2 98,925; 2-3 (Zeytinburnu, 1). Sıra 3 98,843; 1-6 (Zeytinburnu, 6). Sıra 650 74,773; 601,95-730,05 (601-731). Sıra 1.300 49,497; 1.227,95-1.356 (1.227-1.356). Sıra 2.599 0,109; 2.598-2.600. Hepsi katmanla aynı.
- Tolerans eşikleri: orta 7 (90. yüzdelik), düşük 3 (75. yüzdelik); elenen 257 / 558; sıralananlarda rakip 0 payı %58,4; rakip ortanca 0, p95 12, en çok 58. Orta toleransta küme 2.343 ve ilk üç bölge şehir sırası 1, 2, 3 (raporla aynı).
- İlk 10 bölgenin ilçe dağılımı, rakip değeri aralığı (0-17, biri 0), ilk etken dağılımı (nüfus 1.377, rakip 1.223), çok ilçeli 377, kısmi kapsamlı ilçede sıralanan 995, ilçe 38: hepsi raporla aynı.
- Bölge kuralları 1-10 ve 12 spor salonunda aynı uygulanmış; kural 9'daki rakip toleransı profilde negatif rakip olduğu için uygulanmış (görev dosyası bunu istiyor).

### 5. Metin denetimi
- Değişen/yeni satırlarda (iki rapor, özet JSON, iki araç, yeni test) ve kalite JSON'unda yasak kökler (doğrulandı, güven, olasılı, doğruluk yüzdesi, model destekli), "ciro", "kira", "siyasi", "satış": 0. H3 benzeri kimlik 0, ilçe kodu 0, uzun kayıt kimliği 0. Spor salonu meta dosyasındaki "ciro/kira" geçişleri yalnızca ortak uyarı cümlesidir ("ciro, satış veya yaya sayısı değildir. Kira ve bütçe bilgisi içermez."), diğer katmanlarla aynı.
- Sıralama iddiaları aralıkla verilmiş (örnek sorguda 1-2, 2-3, 1-6; ilk 10 genişliği 7/26; aralık notu ve "yalnızca ağırlık belirsizliğini gösterir" sınırlılığı yazılı).

### 6. Korunan dosyalar
- `git diff HEAD` boş: `tools/market_tek.py`, `tools/geriye_test_market_tek.py`, iki ileriye kayıt, `models/profiller_v2/`, `models/profiller/`, `tools/endeks.py`.
- Endeks dosyalarının tarihleri değişmemiş (2026-12-10/17/19); spor salonu endeksi SHA-256 `ff1f048c…8833b`, raporla aynı.
- `models/spor_salonu_ornek_istanbul.csv` (git dışı, `.gitignore:45`): 2026-12-21 14:24 tarihli (4018dc1 commit'inden önce), `gecici/spor_salonu/ornek_istanbul.csv` ile bayt olarak aynı; kimlik SHA-256 aynı. Bu görevde değişmemiş.

### 7. Komutlar
- `.venv/Scripts/python.exe -I -m pytest -q tests/test_bolge.py tests/test_bolge_spor_salonu.py tests/test_spor_salonu.py tests/test_spor_salonu_endeks.py`: **67 passed**.
- Tam `pytest -q`: **1.018 passed** (4 dk 52 sn; 1 bilinen uyarı).
- `tools/ad_taramasi.py`: **AD TARAMASI: TEMİZ**.
- `tools/ileriye_kayit.py --sehir istanbul --dogrula`: **TAMAM** (14 dosya). `tools/market_tek.py --sehir istanbul --dogrula`: **TAMAM** (3 dosya).
- Çıktı dosyaları var ve boş değil: `data/uygulama/istanbul/bolge_spor_salonu.parquet` (502.484 bayt), `_deneme.npy` (20.800.128), `_meta.json` (10.486); kalite JSON ve özet JSON dolu. İkisi de git dışı (`.gitignore:40`, `:43`).

## Engelleyici olmayan notlar
1. `reports/model-faz6-bolge.md` ekinde "olası açıklamalardır" ifadesi var. Yasak köklerle eşleşmez ve teknik rapordur; bu cümle kullanıcıya dönük bir belgeye taşınırsa "akla gelen açıklamalar" gibi yazılması önerilir.
2. Git dışı kontrol tablosunda vekil etiketleri "kullanıcı etiketi" başlıklı sütunda duruyor. Her hücrede "(vekil)" ve dosya başında kaynak cümlesi olduğu için yanıltıcı değil; ileride insan kontrolü yapılırsa ayrı bir sütun açılması daha açık olur.
3. Spor salonu açıklama notu (`SPOR_SALONU_NOTU`) `RAKIP_BIRIMI` anahtarıyla bağlanmış; yeni bir iş türü eklenirse bu bağ ayrılmalı. Bugünkü çıktıyı etkilemiyor.

## Düzeltme listesi
Yok (KABUL).

## Geçici dosyalar (proje içi, git dışı)
`gecici/degerlendirme-spor-bolge/`: `tablo.py`, `sha_ornek.py`, `sha_simdi.txt`, `bagimsiz.py`, `eski_yeni.py`, `metin.py`, `eski/bolge_birlestir_eski.py` (ve onun `__pycache__`). Proje dışına dosya yazılmadı; hiçbir proje dosyası düzenlenmedi.

## Kullanıcıya bakılacaklar
1. Git dışı kontrol tablosundaki 13 "uygun değil (vekil)" satırı: etiketler yapay zekâ vekilidir; isterseniz birkaçına kendiniz bakın (sonuç yine en çok 37/50 kalır, ancak kayıt insan kontrolüne dönüşür).
2. Spor salonu sıra aralıkları geniş (ortanca 89, 1.154 bölgede 100'ün üstünde): uygulamada orta sıralardaki bölgelerin kartında aralığın açıkça görünüp görünmediği.
3. İlk üç bölgenin (Küçükçekmece 1, Zeytinburnu 2; aralıklar 1-2, 2-3, 1-6) uydu görünümünde makul olup olmadığı.
