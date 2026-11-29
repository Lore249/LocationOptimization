Karar: KABUL

# Değerlendirme: faz2-uzman-secim — Tur 2 (2/2)

**Kapsam**
- Düzeltme 1 ve Düzeltme 2'nin birlikte denetimi: tasks/faz2-uzman-secim-duzeltme1.md ile tasks/faz2-uzman-secim-duzeltme2.md (Revizyon, Revizyon 2 ve "Kullanıcı kararı GÜNCELLEME" dahil).
- Kullanılan seçimler:
  - indirim: Adım 0, j = 6
  - mahalle_market: Adım 0, j = 2
  - supermarket: Adım 3, j = 18. Hedefi kıl payı tutmuyor; kullanıcı bunu bilerek kabul etti.
- Harita ve zip bu denetimin dışında. Bu bir Kapı 2 denetimi değildir.

**Denetim kodu**
- Ajanın tools/uzman*.py dosyalarını çağırmadım. Seçimleri numpy, scipy, sklearn, h3 ve kendi haversine fonksiyonumla yeniden ürettim.
- Kod: C:\Users\Kerem\AppData\Local\Temp\claude\e92a373263f37143\2f5f6ea6-545f-47f9-810f-39173bbd427e\scratchpad\uzman_denetim\t2.py, t2run.py, t2b.py, t2c.py, t2d.py
- Tur 1 kodu aynı klasörde: d1.py … d4.py

**Tur 1 özeti:** Tur 1'de RED verdim. Neden 500 m kuralıyla seçilen yüksek katmanın sıkı kümelenmesiydi: en yakın komşu AUC'si 0,943 / 1,000 / 0,947 çıkıyordu. Raporda ayrıca bir "175 m" tutarsızlığı vardı. İkisi de giderildi.

## 1. pytest
`python -m pytest -q` → `104 passed in 7.76s`. Ajanın beyanıyla aynı.

## 2. Bağımsız yeniden üretim: indirim ve mahalle_market (Adım 0)
Kurallar: yüksek 15 için aday evrende sıra sırasıyla açgözlü seçim, tüm çiftler ≥ 2 km.
- B: yüksek katman hariç, nufus_10dk değeri yüksek katmanın p10–p90 aralığında olan hücreler.
- B içi yüzdelik: (B içindeki 0 tabanlı sıra) / (n_B − 1).
- Orta: yüzdelik 0,45–0,55. Düşük: yüzdelik ≥ 0,90.
- Rastgele sıra: `default_rng(20261129 + j)`; önce orta, sonra düşük adayları için permütasyon.
- Her aday tüm seçilmişlere ≥ 2 km uzakta olmalı ve en az bir seçilmişe ≤ 6 km yakın olmalı.

| ölçüt | indirim | mahalle_market |
|---|---|---|
| yüksek 15 kümesi = anahtar; yüksek katmanın en büyük sırası | True; 187 | True; 198 |
| B p10 / p90 (nufus_10dk); B boyutu | 36.251,6 / 57.128,7; 841 | 19.530,7 / 56.119,3; 3.212 |
| orta ve düşük B bandında | True | True |
| orta B yüzdelikleri | 0,4714–0,5321 | 0,4653–0,5051 |
| düşük B yüzdelikleri | 0,9321–0,9940 | 0,9215–0,9969 |
| anahtardaki B içi yüzdelik = benim hesabım | True | True |
| en küçük çift mesafe | 2.013,1 m | 2.172,3 m |
| her orta/düşük ≤ 6 km'de en az bir seçilmiş (o anda seçilmiş olanlara göre de) | True | True |
| 25 h3 kümesi ve katmanlar = anahtar | True (y/o/d True) | True (y/o/d True) |
| AUC* en yakın komşu / nüfus (benim hesabım) | 0,6600 / 0,6667 | 0,5700 / 0,6133 |
| katman ortancası nufus_10dk (y/o/d) | 48.402 / 40.395 / 39.772 | 39.341 / 45.551 / 22.988 |
| katman ortancası en yakın komşu, m (y/o/d) | 2.439 / 2.234 / 2.234 | 2.630 / 2.599 / 3.305 |
| orta / düşük aday evren sıra aralığı | 551–642 / 3.336–4.167 | 1.907–2.107 / 4.698–6.668 |

**İlk uygun j:** j = 0…19 tablosunu kendim yeniden hesapladım. models/uzman-duzeltme2-tani.json ile 20/20 satır eşleşiyor; uygulanabilirlik ve AUC* değerlerinde 0 uyuşmazlık var.
- indirim:
  - Uygulanamayan j'ler: 0, 3, 4, 5. Orta 5 aday buluyor, düşük ancak 3–4.
  - j = 1: 0,657 / 0,707. Nüfus AUC*'ı ≥ 0,70.
  - j = 2: 0,713 / 0,673. En yakın komşu AUC*'ı ≥ 0,70.
  - İki AUC*'ın birlikte < 0,70 olduğu ilk j = 6. Ayrıca Adım 0'da bunu sağlayan tek j de 6.
- mahalle_market:
  - j = 0: 0,510 / 0,833.
  - j = 1: 0,740 / 0,787.
  - İlk uygun j = 2 (0,570 / 0,613).

Bu, ajanın beyanıyla aynı. AUC*'ı |AUC − 0,5| + 0,5 olarak hesapladım. Kullandığım ölçütler: "en yakın seçili komşu mesafesi küçükse yüksek" ve "nufus_10dk büyükse yüksek"; ikisi de sklearn roc_auc_score ile.

## 3. supermarket (Adım 3, j = 18; kullanıcı kararı)
Adım 3 kuralları:
- B = p5–p95.
- En az bir seçilmişe ≤ 10 km.
- Orta/düşük adaylar yüksek katmana ≥ 2 km, kendi aralarında ≥ 1 km.

Adım 0–3 tablosunu (4 × 20 j) bağımsız olarak yeniden hesapladım. tani.json ile 80/80 satır eşleşiyor.
- Adım 0–2: 60/60 j uygulanamadı. Örneğin Adım 0'da orta en çok 2–3, düşük 0 aday buluyor.
- Adım 3: 20/20 j uygulanabilir, ama hiçbirinde iki AUC* birlikte < 0,70 değil. En küçük max(AUC*) j = 18'de: 0,707 / 0,713.

j = 18 seçiminin kendi üretimimle karşılaştırması:
- Yüksek, orta ve düşük katmanlar ile 25 h3 kümesi anahtarla aynı (True).
- B p5 / p95: 39.932,1 / 62.858,6; B = 702; orta ve düşük bandın içinde.
- B içi yüzdelikler: orta 0,4551–0,5350, düşük 0,9301–0,9829. Anahtardaki değerlerle eşleşiyor.
- Mesafeler:
  - yüksek–yüksek en az 2.035 m
  - orta/düşük–yüksek en az 2.022 m
  - orta/düşük kendi arasında en az 1.304 m
  - her orta/düşük için ≤ 10 km'de en az bir seçilmiş var
- AUC*: 0,7067 / 0,7133. Ham AUC en yakın komşu için 0,293; bu ters yönde bir ipucu demek: orta ve düşük konumlar birbirine daha yakın. Ham nüfus AUC'si 0,713.
- Katman ortancaları:
  - nufus_10dk: 47.057 / 46.794 / 42.223
  - en yakın komşu: 2.324 / 1.906 / 2.399 m
- Sıra aralıkları: yüksek katmanın en büyük sırası 169; orta 969–1.458; düşük 3.494–4.004.

Ajanın bütün beyanlarıyla aynı.

"Hedef (< 0,70) kıl payı tutmadı … uzman uyumu yapay yüksek olabilir" uyarısı nerede:
- Var: reports/uzman-anahtar.md (supermarket bölümü, satır 41), reports/model-uzman-paketi.md (SON DURUM bölümü), models/uzman-sizinti.json (`sizinti_uyarisi`).
- Yok: pakette. "uyarı, sızıntı, AUC, adım, hedef, yapay, kıl payı" kelimeleriyle taradım; reports/uzman-paketi/ altında eşleşme 0.

## 4. Harf ataması
`default_rng(20261129 + k).permutation(25)` ve spearmanr(harf indeksi, sistem sırası) ile hesapladım. Üç formatta da ilk denemede (k = 0) |ρ| < 0,10:
- indirim: ρ = −0,0808
- supermarket: ρ = −0,0908
- mahalle_market: ρ = −0,0685

Benim harf→h3 eşlemem anahtarla birebir aynı (3/3). models/uzman-secim.json yalnızca harf, h3, lat ve lng sütunlarını içeriyor; harf→h3 eşlemesi anahtarla aynı (3/3).

## 5. Metin sızıntısı, paket içeriği, formlar
- reports/uzman-paketi/ altında yalnızca 18 dosya var (3 × uzman-paketi.md + 15 form). Anahtar dosyaları paketin dışında.
- Taradığım kelimeler: skor, katman, yüksek, orta, düşük, bileşen, sıra*, rank, puan, score, tier, p5, p95, ilk20, nüfus, ciro, satış, semt, mahalle, ilçe, siyasi, oy, parti, uyarı, sızıntı, auc, adım, hedef, yapay, kıl payı.
  - Üç pakette eşleşmeler yalnızca yönerge cümlelerinde: "sıralayın", "sıralama", "Ciro veya satış tahmini istemiyoruz", "semt veya mahalle adı verilmemiştir", format adı "MAHALLE MARKETİ" ve sütun adı "uzman_sirasi".
- 40.132 h3 kimliğinden hiçbiri pakette geçmiyor; 15 onaltılık karakterlik h3 deseni de yok.
- Tablo dışındaki sayılar yalnızca 1, 25 ve 210.
- Liste A→Y sırasında.
- Koordinatlar: 3 × 25 satırda enlem/boylam = `h3.cell_to_latlng(anahtar h3)` değerinin 5 ondalığı; Google Maps bağlantısındaki koordinatlar tablodakiyle aynı. Uyuşmazlık 0.
- Format adları doğru (İNDİRİM MARKETİ / SÜPERMARKET / MAHALLE MARKETİ). Üç pakette de "başka uzmanlarla konuşmadan" ve "yaklaşık 210 m" ifadeleri var.
- 210 m'yi tur 1'de 40.132 hücrenin bütün kenarlarından kendim hesapladım: ortalama 211,7 m.
- "175 m" artık hiçbir paket, araç ya da rapor dosyasında yok. mahalle_market'teki tek "175" bir koordinatın parçası (28.81757). model-uzman-paketi.md satır 290'da ise yalnızca "175 m ifadesi kalmadı" cümlesinde geçiyor.
- Formlar: 15/15 dosya UTF-8 BOM ile başlıyor. Satır 1 "Format: İndirim marketi | Süpermarket | Mahalle marketi", satır 2 "Uzman kodu: U1…U5", satır 3 "harf,uzman_sirasi,not", ardından A..Y için 25 boş satır geliyor. İsim yok.
- Paketler arasında aynı harf aynı konum değil. Anahtarda bu not var ("aynı harf aynı konum").

## 6. indirim ve mahalle_market dosyaları supermarket yeniden üretiminde değişmedi
- Paket dosyalarının mtime'ları 14:51:10 (indirim) ve 14:51:11 (mahalle_market). Supermarket yeniden üretimi 14:53:26'da; tools/uzman_calistir.py `YAZ_PAKET = {"supermarket"}`.
- Bu iki paketin içeriği, benim bağımsız seçimimden türeyen anahtarla bire bir tutarlı: koordinat uyuşmazlığı 0, h3 kümeleri eşit.
- Yeniden üretimden önceki md5 değerlerini ben kaydetmediğim için md5 karşılaştırmasını yapamadım. Kanıt mtime ve içerik tutarlılığıdır. Güncel md5'ler: indirim uzman-paketi.md d1247852…, mahalle_market uzman-paketi.md 5ed54068…

## 7. Girdiler, data/firma, yasaklar
- md5 değerleri tur 1 ve reports/degerlendirme-faz2-skor.md kayıtlarıyla aynı:
  - skor_indirim 10db2d8f…
  - skor_supermarket 085b1afa…
  - skor_mahalle_market 9c81560a…
  - firsat_skoru caf58c65…
  - h3_ozellikler b68b50c3…
  - huff c649f08e…
  - izokron_nufus a2a00e22…
- `git status --short models features data` yalnızca izlenmeyen uzman-*.json dosyalarını gösteriyor; izlenen dosyalarda değişiklik yok.
- data/firma: 0 dosya, mtime 2026-11-26.
- Ciro sayısı yok. Siyasi veri yok. Anahtar her konum için sira_p5 ve sira_p95 aralığını veriyor.

## Engelleyici olmayan notlar (Kapı 2'den önce düzeltilmesi önerilir)
1. reports/model-uzman-paketi.md'nin rapor sözleşmesi bölümleri ("Durum", "Girdi", "Ne yapıldı", "Bilinmeyenler ve riskler", satır ~323–347) hâlâ Düzeltme 1 durumunu anlatıyor. Örnekler:
   - "Konumsal sızıntı: AUC 0,78–0,93 (2 km); hedef tutmadı"
   - "düşük katman … aday evren sırası 9.018–11.841"
   - Girdi listesinde düzeltme2 görev dosyası yok.

   SON DURUM bölümü doğru, ama Bilinmeyenler son seçimle çelişiyor. Faz 4'te bu rapordan sayı alınacağı için bu bölümler son duruma göre güncellenmeli. Eklenmesi gereken yeni riskler:
   - j araması
   - supermarket'te ters yönlü en yakın komşu ipucu
   - "düşük = B'ye göre düşük"
2. AUC* değerleri, 20 j içinden düşük AUC veren seed seçildikten sonra ölçüldü. Bu yüzden iyimser. Aynı adımda farklı j'lerle değerler geniş bir aralıkta değişiyor: supermarket Adım 3'te en yakın komşu AUC*'ı 0,667–1,000; mahalle_market Adım 0'da nüfus AUC*'ı 0,613–0,833. 25 noktayla 0,70 eşiğinin hemen altı ve hemen üstü istatistiksel olarak ayırt edilemez. Bu not raporun Bilinmeyenler bölümüne yazılmalı.

## Kullanıcıya bakılacaklar
1. **Supermarket, Adım 3 j = 18 mi Düzeltme 1 mi?** İki seçimi de kendim yeniden ürettim. Ölçümlere göre j = 18 açıkça daha kör:
   - AUC*: j = 18'de 0,707 / 0,713, Düzeltme 1'de 0,927 / 1,000. Düzeltme 1'de katman yalnızca nüfustan kusursuz ayrılıyor.
   - nufus_10dk ortancası (y/o/d): j = 18'de 47.057 / 46.794 / 42.223, Düzeltme 1'de 47.057 / 14.616 / 2.794.

   j = 18'in bedeli iki şey:
   - Orta (sıra 969–1.458) ve düşük (3.494–4.004) katmanlar şehrin ortası veya kuyruğu değil, "nüfusu yüksek katmana benzeyen bölgelerdeki görece zayıf" hücreler. Test artık "model nüfus dışında bir şey yakalıyor mu?" sorusunu sınıyor.
   - Orta ve düşük konumlar birbirine 1,3 km'ye kadar yakın olabiliyor. Bu ters yönlü bir ipucu: ham en yakın komşu AUC'si 0,293.

   0,707 ile 0,70 arasındaki fark 25 noktayla anlamlı değil. Kararınızın (j = 18) ölçümle uyumlu olduğu görüşündeyim.
2. Haritalar yeni seçimden çizildiğinde gözle kontrol edin: yüksek konumlar ile orta/düşük konumlar haritada görsel olarak ayrışıyor mu, nüfus gri tonu katmanı ele veriyor mu?
3. Üç paketin "düşük" katmanı şehrin en kötü yerleri değil, benzer nüfuslu bölgelerdeki görece zayıf hücreler. Uzman sonuçlarını (Spearman, Kendall W) yorumlarken bunu ve AUC*'ların seed seçimi nedeniyle iyimser olduğunu göz önünde tutun.
