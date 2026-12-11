# Faz 5 — Adım 5.4a: yerleşim modeli için pozitif tanımı ve kalite kontrolü (İstanbul)

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-10.
Kaynak: kullanıcı onaylı `tasks/faz5-yerlesim.md` (commit `dc4b18f`) dosyasının yalnızca 5.4a bölümü; aşağıdaki metin oradan birebir alınmıştır.
**Bu görevde model kurulmaz.** 5.4a bitince durulur. Degerlendirici denetler, kullanıcı kontrol tablosunu inceler. Sonraki adım ayrı bir görevle verilir.

## Bağlam
- Amaç: her iş türü (market, kafe-restoran, ticari ofis, yazılım ofisi) için "pozitif" (mevcut işletme) tanımını kesinleştirmek ve kalitesini ölçmek.
- Bu bir vekil etikettir. Ciro, satış veya talep tahmini değildir.
- Şehir: İstanbul. Kod `--sehir` parametresi alır (CLAUDE.md kural 12).
- Kira ve bütçe yok (karar 8). Ciro yok. Siyasi veri yok.
- Ağırlıklar ve endeks dosyaları (`features/endeks_istanbul_*.parquet`) değişmez. Bu adım yalnızca yeni dosyalar üretir.
- Dayanaklar: `tasks/kararlar-faz5.md` (özellikle 10, 13, 19, 24, 28, 29); profil tanımları `models/profiller/*.json`; kategori sayımları `tools/kategori_ozellik.py`; ortak/özgü ayrımı `tools/endeks_ozgu.py`.

## 5.4a — Pozitif tanımı ve 50 örnek kalite kontrolü
1. Her iş türü için pozitif kategori kümesini Overture `taxonomy.primary` / `basic_category` değerleriyle yaz. Başlangıç önerisi aşağıda; ajan, verideki gerçek kategori adlarını listeleyip kesinleştirir:
   - market: Faz 5 market endeksinde rakip olarak sayılan market kategorileri (formatlar birleşik; format kırılımı ayrıca raporlanır).
   - kafe-restoran: kafe ve restoran kategorileri (endeks profilindeki küme).
   - ticari ofis: `corporate_or_business_office`, `coworking_space`.
   - yazılım ofisi: `software_development` ve yazılım profilindeki sektör kümesi.
2. **Etiket:** Bir aday hücre (`aday_f5`, karar 24), içinde en az bir pozitif POI varsa pozitiftir. Diğer aday hücreler etiketsizdir (pozitif-etiketsiz öğrenme, PU). Etiketsiz hücre negatif değildir.
3. **50 örnek kontrol:** Her iş türünün pozitif POI'lerinden sabit seed'le (20261210) 50 kayıt seç. Ajan her kaydı ad, kategori ve güven alanına bakarak "uygun / şüpheli / uygun değil" diye etiketler ve gerekçesini yazar.
   - **Kalite eşiği** (sonuçlardan önce sabit): en az 40/50 "uygun" (%80) ise iş türü devam eder. Altındaysa ertelenir ve kullanıcıya sorulur.
4. **Kullanıcı kontrol tablosu** (ayrı dosya, kolay okunur): `reports/yerlesim-pozitif-kontrol-istanbul.md`
   - Her iş türü için ayrı bölüm.
   - Bölümde "şüpheli" ve "uygun değil" satırlarının hepsi yer alır. Ayrıca "uygun" satırlardan sabit seed'le (20261211) seçilmiş 10 satır bulunur.
   - Sütunlar: no, işletme adı, Overture kategorisi, güven, ajan etiketi, kısa gerekçe (en çok bir cümle). Kullanıcı kararı için boş bir "Kullanıcı" sütunu bırakılır.
   - Mutlak yol yok, koordinat yok. Satırlar kısa tutulur.
   - Kullanıcının kararı ajanın etiketinden farklıysa kullanıcının kararı geçerlidir. Kalite kararı kullanıcı kontrolünden sonra kesinleşir.
5. Pozitif POI sayısı, pozitif hücre sayısı, etiketli oran (π_lab) ve kısmi kapsamlı ilçelerdeki payı raporla.
6. **Sızıntı ön listesi:** Her iş türü için iki liste ver. Sızıntı kuralı: değerlendirilen iş türünün kendi pozitif kategorisinden türeyen özellikler (rakip, kümeleşme ve sektör sayımları gibi) modelden tamamen çıkarılır.
   - Bu kural nedeniyle modelden çıkacak bileşenler;
   - modelde kalacak özgü bileşenler.
   
   Ortak/özgü ayrımı `tools/endeks_ozgu.py` sütun eşitliği kuralıyla yapılır. Bir iş türünde hiç özgü bileşen kalmıyorsa bunu açıkça yaz.
7. Çıktılar: `reports/model-faz5-yerlesim-pozitif.md`, `reports/yerlesim-pozitif-kontrol-istanbul.md` (ve gerekirse `models/yerlesim_pozitif_istanbul.json`).

## Kod
Pozitif seçimi, örnekleme, π_lab ve sızıntı listesi tools/ altında fonksiyon olarak yazılır ve testlenir (ör. `tools/yerlesim_pozitif.py` + `tests/test_yerlesim_pozitif.py`). Sayılar elle yazılmaz. 50 örnek etiketleri ajan değerlendirmesidir; gerekçeleriyle birlikte bir veri dosyasında tutulur ve rapor ondan üretilir.

## Kısıtlar
- **Model kurma, eğitme, skor üretme yok.** Yalnızca pozitif tanımı, kalite ve listeler.
- `.venv/Scripts/python.exe -m pytest -q` geçmeli (şu an 332).
- Raporlarda mutlak yerel yol yok; "başarılı" yok; ciro yok; siyasi veri yok.
- `data/firma/` ve uzman anahtarları açılmaz.
- **Ajan git commit yapmaz.** Paket kurma yok.
- Git Bash'te `C:\` biçiminde yol yok.

## Başarı ölçütü
- Pozitif tanımları, 50 örnek tabloları, kullanıcı kontrol tablosu, π_lab ve sızıntı ön listesi raporda.
- Kalite eşiğine göre iş türü başına "devam / ertele" önerisi var (kesin karar kullanıcı kontrolünden sonra).
- Kod testli; pytest geçiyor.
