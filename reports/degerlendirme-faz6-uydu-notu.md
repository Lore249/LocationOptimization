Karar: KABUL

# Değerlendirme: Faz 6, sanayi alanı notu ve uydu bağlantısı (karar 62)

Tarih: 2026-12-25. Görev: `tasks/faz6-uydu-notu.md`. Denetlenen rapor: `reports/model-faz6-uydu-notu.md`. Ajanın betikleri kullanılmadı; denetim betikleri `gecici/degerlendirme-uydu-notu/` içindedir. Zorunlu düzeltme maddesi yok. Bu karar Kapı 6 onayı değildir.

**Kapsam dışı:** tam test takımı ile `tools/` ve `tests/test_skor.py` değişiklikleri bu denetimde sınanmadı; onları `tasks/faz6-mac-uyum.md` denetimi yapıyor. Commit için iki denetimin de KABUL vermesi gerekir.

## 1. Not (`ekran.py`, AppTest, kullanım kaydı taklit)

| Kontrol | Sonuç |
|---|---|
| Metin, karar 62 ve kullanıcının yazdığı metinle harfi harfine aynı | evet (metin betiğe elle yazıldı) |
| 2 şehir x 5 iş türü: bir kez, uyarı kutusunda, kapalı bölüm dışında, haritadan ve ilk karttan önce | 10/10 |
| Ek cümle yalnızca market ve spor salonunda, doğru birimle | 10/10 |
| Boş sonuç (Market, Şişli, "Az olsun") | not 0, bağlantı 0, boş sonuç mesajı var |

İlk koşuda betiğim 10 satırda da HATA verdi. Neden betikti: kapalı bölümdeki kart başlıklarını da sayıyordu. Koşul düzeltilince 10/10 geçti; uygulamada sorun yoktu.

## 2. Bağlantı

- 20 bölge açıkken her ekranda 20 bağlantı var; her biri kendi kartının içinde (10/10 ekran, ilk üç ve kısa kartlar).
- 85.642 kart satırında adres, katman dosyasındaki merkezden yeniden kurulan adresle aynı: yanlış 0. Enlem önce, nokta ayraç, 6 ondalık, zoom=16, basemap=satellite. Merkezler H3 merkezinden en çok 2,1e-14 derece sapıyor.
- Ekrandaki markdown metninde `&` ve `@` bozulmamış. Tarayıcının ürettiği son adres sınanmadı.
- Dış ağ kapatılıp izlendi: dış bağlantı denemesi 0. `app/` içinde Google adresi yalnızca bağlantı işlevinde geçiyor; gömülü harita ya da anahtar yok.

## 3 ve 4. HEAD ile karşılaştırma (`dok.py`, `kiyas.py`)

HEAD'in `app/` ve `tools/` dosyaları `git show` ile alındı. 2 şehir x 5 iş türü x 3 rakip seçeneği = 30 sorgu, 85.642 kart.

| Ne | Sonuç |
|---|---|
| Kart alanları (sıra, aralık, skor, ilçe, rakip dahil) | fark yok; tek yeni alan `uydu` |
| Etken açıklaması | 15.942 kartta yalnızca bilinen metin düzeltmesi ("orta ya da yüksek çıkabilir") |
| Ayrıntılı CSV | sona tek sütun; eski sütunların adı, sırası ve değerleri aynı (metin düzeltmesi hariç) |
| Ayrıntılı CSV notları | yalnızca 0,7 -> 0,8 km² farkı |
| Sade CSV | birebir aynı (30/30) |
| KML | 30/30 dosyada yalnızca 0,7 -> 0,8 km² farkı; not ya da bağlantı yok |

CSV yapısı: utf-8-sig, virgül ayraç, satır başı `# ` notları korunuyor. Adres virgül içerdiği için tırnak içinde (Sakarya market: 3.281/3.281 satır). Excel'de açılış sınanmadı.

## 5. Testler

- `test_uydu_notu` 23, `test_sorgu` 108, `test_uygulama_metin` 61, `test_sakarya_uygulama` 55: geçti.
- Bozma denemeleri (bellekte ya da geçici kopyada): 13/13 yakalandı; bozulmamış iki kontrol koşusu geçti. Denenenler: metin değişikliği, kafede ek cümle, ters koordinat, 0,00001 derece kayma, virgüllü ondalık, boş sonuçta not, CSV sütun adı, sade CSV'ye sızma, notun kapalı bölüme alınması, kaldırılması ve kartlardan sonraya konması, kısa kartta bağlantı eksikliği, dış ağ isteği.
- Gevşetme yok: `test_sorgu.py` artık son üç sütunu sırayla sınıyor; `test_uygulama_metin.py`, `test_sakarya_uygulama.py` ve `conftest.py` HEAD ile aynı.

## 6. Belgeler

- `reports/sakarya-rapor.md`: 18 satır eklendi, silinen 0. Sayılar inceleme raporuyla ve `duzeltme.json` ile aynı. Kritik sayılar yeniden hesaplandı: bölge içi nüfus 2.425 ve 2.639; market 1. sıra (1-1) ve 2. sıra (2-3). Sıraların yanında aralık var. "Vekil kontrol; insan kontrolü değildir", "Neden kanıtlanmadı" ve B'nin gelecek iş olduğu yazıyor.
- `reports/uygulama-ornekleri.md`: 6 not ve 18 bağlantı satırı eklendi. HEAD'e göre diğer fark yalnızca 6 satırdaki 0,7 -> 0,8 km².
- `reports/model-faz6-sanayi-inceleme.md`: eski hâli üreticisinin kopyasıyla yeniden üretildi; tek fark "Farkın nedeni" cümlesi. Seed 7 açıklaması `reports/degerlendirme-faz6-sanayi-inceleme.md` Tur 2 ile uyumlu.
- `tasks/kararlar-faz5.md`: karar 62 ve açık iş satırı eklendi, silinen satır yok; kendi içinde ve kullanıcının kararıyla tutarlı.

## 7. Kurallar

- Eklenen satırlarda ciro, siyasi veri, yasak ifade ya da OSM verisi yok. Ad taraması: TEMİZ.
- `data/`, `features/`, `models/`, `config/`: 225 dosyanın SHA-256 değerleri denetimin başında ve sonunda aynı, ajanın iş öncesi listesiyle de aynı. `data/uygulama/kullanim/` boş.
- Satır sonları: bu görevin değiştirdiği izlenen dosyaların hepsi CRLF, karışık satır yok.

## Engel olmayan gözlemler

1. Sade CSV ve KML'de not ve bağlantı yok (görev böyle istiyor); bu dosyaları alan kişi uyarıyı görmez.
2. `tools/endeks_ozgu.py` ve `tests/test_endeks.py` çalışma kopyasında LF satır sonlu. Bu görevin değişikliği değil; diğer denetimin konusu.
3. Not sıralamayı düzeltmez; sanayi alanları listenin üstünde kalabilir (raporda yazılı).

## Geçici dosyalar (`gecici/degerlendirme-uydu-notu/`)

`dok.py`, `kiyas.py`, `ekran.py`, `ekran.txt`, `tani.py`, `sha_basta.txt`, `head/`, `mut/`, `yeniden/`, `head.pkl` ve `yeni.pkl` (birlikte yaklaşık 825 MB; bölge kimliği içerir, işletme adı içermez; silinebilir).

## Kullanıcıya bakılacaklar

1. Sakarya, Market: turuncu not kartlardan önce rahat okunuyor mu?
2. 1. ve 2. kartta "Uydu görünümünde bak": yeni sekmede, uydu görünümünde ve doğru yerde açılıyor mu?
3. Ayrıntılı CSV Excel'de: Türkçe harfler doğru mu, sütunlar ayrılıyor mu, son sütundaki adres tam mı?
