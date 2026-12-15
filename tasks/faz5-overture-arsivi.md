# Faz 5 — Overture arşivi: amaç ve kullanım kuralı

Tarih: 2026-12-15. Onay: kullanıcı (karar 41, 42 ve 44). Bu dosya, arşiv dosyaları indirilmeden ve içeriklerine bakılmadan önce commit edilir (Ekim sürümü için ilk hâli 67045ba; sonraki değişiklikler en altta).

## Amaç
Overture açık sürümleri en fazla 60 gün saklıyor. İleride yapılacak zamansal test için geçmiş görüntüler yerelde biriktirilir. Bu adımda yalnızca indirme ve teknik kontrol yapılır.

## Kapsam
| Sürüm | Şehir | Ne zaman |
|---|---|---|
| 2026-10-21.0 | İstanbul, Sakarya | Bu dosya commit edilince; 20 Aralık 2026'dan önce |
| 16 Aralık 2026 sürümü | İstanbul, Sakarya | Karar 42 commit'li olduktan sonra ve yalnızca sürüm listesinde göründükten sonra; sürüm adı listeden alınır, tahmin edilmez |

Sonraki ayların sürümleri bu onaya dahil değildir.

## İndirme kuralları (veri-ajani)
1. `tools/poi_cek.py --sehir <sehir> --surum <sürüm>`; alan şehir yapılandırmasından gelir. Siyasi süzgeç aynen çalışır; süzülmemiş ham dosya diskte kalmaz.
2. Dosyalar `data/ham/overture/` altında sürüm adıyla durur (git dışı). Mevcut 2026-11-18 dosyaları değişmez; indirmeden önce ve sonra SHA-256 ile gösterilir.
3. `data/KUNYE.md`'ye sürüm, çekim tarihi, kapsam, kayıt sayısı, SHA-256, lisans notu ve "Faz 5 sonuçlarında kullanılmaz" ifadesi yazılır.
4. **İzin verilen kontroller:** dosya açılıyor mu, sütun adları, toplam kayıt sayısı, sınır kutusu, boyut, SHA-256, siyasi süzgecin çıkardığı sayı. Araç market sayısı ya da zincir özeti yazdırırsa rapora alınmaz. Aralık sürümünden itibaren kontrol betiği `marketler_*` dosyalarının kayıt sayısını ekrana da yazdırmaz.
5. **Yasak:** sürümleri karşılaştırmak, yeni ya da kaybolan kayıtları saymak, kategori, ad, ilçe veya hücre kırılımına bakmak, endeksle eşlemek.

## Kullanım kuralı (veriye bakılmadan yazıldı)
1. Ekim ve Aralık sürümleri **hiçbir Faz 5 sonucunda kullanılmaz**: endeks, model, kalite kontrolü, Adım 5.6 ve Kapı 5 dahil. Endeks 2026-11-18 sürümünde kalır.
2. Ekim sürümüyle endeks sınanmaz. Endeksin özellikleri 2026-11-18 kayıtlarından kuruldu; Ekim-Kasım arasında eklenen kayıtlar zaten özelliklerin içindedir (zaman sızıntısı).
3. Gelecekteki zamansal test: T0 = 2026-11-18 ve o tarihte dondurulan sıralama (`models/ileriye_kayit_istanbul.json`). Test en erken 2027-06'da, o zamanki sürümle yapılır.
4. **Açılış adayı:** pozitif kategoride olup kimliği (`id`) arşivdeki 2026-11-18 ve daha eski sürümlerde bulunmayan ve eski sürümlerde 100 m içinde aynı normalize adlı kaydı olmayan kayıt. 100 m varsayımdır.
5. **Ekim ve Aralık sürümlerinin işi:** aylık kayıt gürültüsünü ölçmek. Ardışık iki sürüm arasında açılış adayı sayılan kayıt oranı, testteki "yeni kayıt" sayısının ne kadarının gerçek açılış olmayabileceğine bağlam verir. Bu ölçüm de yalnızca gelecekteki test sırasında yapılır.
6. **Geçme ölçütü (karar 42):** 2026-11-18 sürümünde olmayıp yeni sürümde bulunan pozitif kategorili kayıtların, dondurulan sıralamanın ilk %10'unda olma oranı **en az 0,20** (rastgele beklenti 0,10 × 2). Aynı ölçü yalnızca-nüfus temel çizgisi (`nufus_10dk`) için de hesaplanır ve yanında verilir. Market, kafe-restoran, ticari ofis ve yazılım ofisi için ayrı uygulanır; market üç biçimiyle ayrı yazılır.
   - Karar, 4. maddedeki ayıklamadan geçen kayıtlarla verilir; ayıklanmamış bütün yeni kayıtların oranı yanında gösterilir.
   - 4. maddedeki ayıklama kuralı, test görevi yazılırken ve sonuca bakılmadan önce ayrıntılandırılır (kaynak ekleme ve kimlik değişimi). Sonuçtan sonra değişmez.
7. Sınırlılık: yeni kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi, geç kayıt).

## Çıktı ve başarı ölçütü
- Her sürüm için iki şehirde `places_*` ve `marketler_*` dosyaları; güncel `data/KUNYE.md`; kısa rapor `reports/veri-faz5-overture-arsivi.md`.
- İşletme adı raporda yok; `git status` yalnızca izinli dosyaları gösterir; eski dosyaların SHA-256 değerleri aynı.
- `degerlendirici` KABUL verince yönetici commit eder.

## Değişiklik kaydı
- 2026-12-15 (karar 42): geçme ölçütü eklendi (önceki hâli: "eşik test görevinde belirlenir"). Bu değişiklik Ekim sürümü indirildikten sonra, ama hiçbir karşılaştırma ya da kırılım yapılmadan yazıldı. Aralık sürümü henüz yayımlanmamıştı.
