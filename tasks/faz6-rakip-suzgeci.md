# Faz 6.4-D: Rakip süzgeci incelemesi ve spor salonu kart çelişkisi

Tarih: 2026-12-22. Faz 6. Ajan: model-ajani. Denetim: degerlendirici.

## Amaç
**Kullanıcının tarayıcı bulgusu (2026-12-22):** "Seçilen rakip seçeneğinde genelde ilk 3 değişmiyor; burada bir sorun var mı, araştır."

- **A. İnceleme.** Bu davranış bir hata mı, yoksa süzgeç tanımının doğal sonucu mu? Sayıyla gösterilecek; kodda değişiklik yapılmaz.
- **B. Kart çelişkisinin düzeltilmesi.** Görev `tasks/faz6-sakarya-endeks.md` "Ertelenmiş küçük düzeltmeler" madde 2'de tanımlı:
  - Spor salonu, Sakarya, 2. ve 3. kart: "çevrede orta sayıda spor salonu var" ile "veri kaynağında kayıtlı rakip yok" aynı kartta yer alıyor.

## Bilinen tanım (kodda)
- Rakip sorusu yalnızca rakip bileşeni olan iş türlerinde sorulur: Market ve Spor salonu.
- Süzgeç `tools/bolge_birlestir.py` içindeki `rakip_esikleri` ve `sorgu` fonksiyonlarıyla uygulanır:
  - **Eşikler:** şehirdeki sıralanan bölgelerin rakip değeri dağılımından hesaplanır. "Orta düzeyde olabilir" 90. yüzdeliği aşanları eler. "Az olsun" 75. yüzdeliği aşanları eler.
  - **Ağırlıklar:** değişmez; süzgeç yalnızca eler (görev 6.0 madde 3, yönetici kararı 2026-12-19).
- Profillerde rakip ağırlığı zaten negatiftir. Market profilinde "market başına nüfus", spor salonu profilinde −0,25 ağırlık vardır. Bu yüzden üst sıralardaki bölgelerin rakibi zaten az olabilir.

## A. İnceleme (dosya yazmaz, yalnızca rapor)
Araçlar: `tools/bolge_birlestir.py` sorgu fonksiyonu ve `data/uygulama/<şehir>/` katmanları. Yeni hesap tanımı yapılmaz.

Her şehir (İstanbul, Sakarya) × rakip bileşenli iş türü (Market, Spor salonu) × seçenek (Fark etmez / Orta / Az) için şunlar ölçülür:
1. Elenen bölge sayısı ve eşik değeri.
2. "Fark etmez"e göre ilk 3, ilk 10 ve ilk 20'de değişen bölge sayısı.
3. "Fark etmez" ilk 3/10/20 bölgelerinin rakip değerinin şehirdeki yüzdelik konumu (en küçük, ortanca, en büyük).
4. İlçe süzgeçli örnekler. İlçeler veriye bakmadan şöyle seçilir:
   - İstanbul: Kadıköy, Esenyurt, Pendik, Beşiktaş, Fatih.
   - Sakarya: Adapazarı, Serdivan, Erenler.
   Her ilçede ilk 3'ün değişip değişmediği ölçülür. Ayrıca ilçe seçiliyken eşiğin şehir dağılımından mı, ilçe dağılımından mı geldiği yazılır (koddan okunur).
5. Kod hatası olup olmadığı. Bakılacaklar:
   - Seçenek değişince süzgeç gerçekten uygulanıyor mu?
   - Uygulamada seçenek ile bolge_birlestir anahtarı doğru eşleniyor mu?
   - Ekrandaki "X bölge listelenmedi" sayısı doğru mu?
   - Önbellek ya da oturum durumu yüzünden eski sonuç gösteriliyor mu?
   Varsa en küçük yeniden üretim adımıyla yazılır.

**Raporun sonucu iki maddeden birini açıkça söyler:**
- (a) kod hatası var;
- (b) kod doğru çalışıyor ve ilk 3'ün değişmemesi tanımdan geliyor.

(b) ise süzgeç tanımı için 2-3 seçenek sunulur, her biri artı ve eksileriyle. Örnekler:
- eşikleri sıkılaştırmak (ör. ortanca ya da 50. yüzdelik);
- eşiği seçilen ilçenin dağılımından almak;
- ekranda "bu seçim ilk 3'ü değiştirmedi; elenen X bölge alt sıralardaydı" demek;
- olduğu gibi bırakmak.

Seçeneklerin sonuçları sayıyla gösterilir. **Karar kullanıcınındır (ürün tanımı); bu görevde tanım değiştirilmez.**

## B. Kart çelişkisinin düzeltilmesi
- "Öne çıkanlar" ya da "Başlıca özellikleri" satırı, rakip değeri 0 olan bir bölge için "çevrede orta/çok sayıda <rakip> var" dememeli. Düzeltme kodda yapılır, büyük olasılıkla `app/sorgu.py` ya da `tools/bolge_birlestir.py` içindeki gerekçe üretiminde. Nedenini koddan bul: yüzdelik dilimde sıfırların çok olması olabilir.
- İstanbul ekranı, CSV ve KML metinleri birebir aynı kalır; testle gösterilir. Sakarya katmanları yeniden üretilecekse parquet ve npy SHA'ları aynı kalmalı. Yalnızca metin değişebilir; değişirse farkı yaz.
- Test: rakip değeri 0 olan kartta "orta/çok sayıda" ifadesi geçmez (Sakarya spor salonu ve market, ayrıca uydurma veri).
- Aynı turda `tools/market_tek_sehir.py` satır 191'deki "Rakipsiz görünen hücreler" ifadesi "Veri kaynağında kayıtlı rakibi olmayan hücreler" olur ve `reports/model-faz6-market-tek-sakarya.md` yeniden üretilir. Bu, kullanıcı kararı gereği "araç bir sonraki değiştiğinde" yapılacak işti; bu görevde araç değişmese bile yapılır. Parquet SHA'ları aynı kalmalı; `tools/market_tek.py` dosyasına dokunulmaz.
- `reports/uygulama-ornekleri.md` Örnek 6 yeniden üretilir.

## Çıktı
- `reports/model-faz6-rakip-suzgeci.md`: A bölümünün tabloları ve (a)/(b) sonucu, B bölümünde yapılan değişiklikler ve testler.
- Geçici dosyalar `gecici/rakip-suzgeci/` altına konur.

## Başarı ölçütü
- `.venv/Scripts/python.exe -I -m pytest -q` geçer.
- `.venv/Scripts/python.exe -I tools/ad_taramasi.py` TEMİZ.
- İstanbul SHA-256 listesi değişmez: `data/islenmis/*istanbul*`, `features/*istanbul*`, `models/*istanbul*`, `data/uygulama/istanbul/*`.
- İki kayıt doğrulaması `--dogrula` UYARI vermeden TAMAM.
- `data/uygulama/kullanim/` boş kalır (karar 57).
- Yasak ifadeler geçmez: "doğrulandı", "güven" kökü, "olasılık", "doğruluk yüzdesi", "model destekli".
- Her sıralama iddiasının yanında aralık ve sınırlılık bulunur.
- Proje dışına yazılmaz, commit yapılmaz, dosya silinmez, data/firma açılmaz.

## Yönetici kararı (2026-12-22, A/B raporundan sonra)
- **İstanbul'daki aynı çelişki giderilir.** 372 bölge kaydında rakip değeri 0, ama gerekçe "orta" diyor. Bu bir hata düzeltmesidir ve "İstanbul metinleri birebir aynı" kuralının tek istisnasıdır.
- **Ölçüt kartın rakip satırıyla aynı olur:** bölge rakip değeri (ortanca) 0 ise gerekçe "orta/çok sayıda" demez. Şehir eşiği şartı kaldırılır.
- **İstanbul'da başka metin değişmez;** testle gösterilir. Veri dosyalarının SHA'ları değişmez.
- **Süzgeç tanımı (A.6) kullanıcı kararıdır** (bekleyen soru 25). Bu düzeltmede tanıma dokunulmaz.

## Ertelenmiş küçük düzeltmeler (değerlendirici KABUL, engel değil; 2026-12-22)
`app/sorgu.py` bir sonraki değiştiğinde yapılır, ayrı tur açılmaz:
1. `RAKIP_DUZEY_ACIKLAMA` "düzey ortada çıkabilir" diyor; Sakarya spor salonunda düzeyi "yüksek" olan 17 karta da ekleniyor. "orta ya da yüksek çıkabilir" olmalı.
2. `tests/test_rakip_gerekce.py` üst açıklaması ilk sürümden kalmış ("İstanbul metinleri değişmez"); güncellenir.
