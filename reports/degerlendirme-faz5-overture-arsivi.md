Karar: KABUL

# Değerlendirme: Faz 5 Overture arşivi (2026-10-21.0)

Tur 1: RED. Tur 2: KABUL (dosyanın sonunda). Satır numaraları her turda, o turda denetlenen rapor sürümüne aittir.

## Tur 1 (RED)

Veri dosyaları sağlam; yeniden indirme gerekmez. RED yalnızca rapor metni içindir.

## Düzeltilecekler (engelleyici)
1. **Market alt kümesi sayıları raporda yazılı ve rapor bunun tersini söylüyor.** `reports/veri-faz5-overture-arsivi.md` satır 64 iki şehrin market alt kümesi toplamını veriyor ve aynı cümlede "rapora ve KUNYE'ye yazılmadı" diyor; satır 47 de aynı yanlış beyanı tekrarlıyor. Görev dosyası, indirme kuralı 4: "Araç market sayısı ya da zincir özeti yazdırırsa rapora alınmaz" (kural 67045ba'da da vardı, yani indirmeden önce). 2026-11-18'in karşılık sayıları KUNYE'de olduğundan sayı, yasak karşılaştırmayı mümkün kılıyor. İstenen: iki sayı satır 64'ten çıkarılsın; görüldükleri bilgisi sayısız kalsın; ilk sürümde yazılıp çıkarıldıkları tek cümleyle belirtilsin. KUNYE'nin yeni satırlarında bu sayılar yok (doğru).
2. **Karar 42'nin sağlanmayan şartı raporda açık yazılmamış.** Satır 59 sırayı doğru veriyor, ama karar 42'nin "Overture arşivi indirilmeden önce commit'li olmalıdır" dediğini ve bunun Ekim sürümü için sağlanmadığını söylemiyor. Satır 54'teki "İhlal yok" ile birlikte okuyan bunu kaçırır. İstenen: satır 59'a bu cümle eklensin; satır 54'teki "İhlal yok" ifadesi 1. maddeyi ve bu durumu yansıtacak biçimde düzeltilsin.

## Kanıtlar
| Kontrol | Sonuç | Kanıt |
|---|---|---|
| SHA-256 ve boyut, dört Ekim dosyası | Geçti | `sha256sum` ve `ls`: raporla birebir aynı; KUNYE'deki kısaltılmış değerler uyumlu |
| Açılıyor mu, sütunlar | Geçti | pyarrow ile dört dosya açıldı; sütun listeleri raporla aynı |
| places toplamı (yeniden sayıldı) | Geçti | İstanbul 425246, Sakarya 34398 |
| Ham ve çıkarılan sayılar | Kısmen | 425731 - 485 = 425246 ve 34456 - 58 = 34398 tutarlı; ham dosya tutulmadığı için ham sayı bağımsız sayılamadı |
| Sınır kutusu (geometriden yeniden hesap) | Geçti | İstanbul 28.5, 40.8, 29.5, 41.2997; Sakarya 29.9923, 40.2943, 31.0107, 41.1841; ikisi de yapılandırmadaki kutunun içinde |
| Süzülmemiş ya da geçici dosya | Geçti | Proje içinde `.tmp` yok; arşiv klasöründe yalnızca 4 Ekim ve 4 Kasım dosyası var; araç dosyayı yerinde değiştiriyor |
| 2026-11-18 dosyaları değişmemiş | Geçti | Dört tam SHA-256, `reports/veri-faz5-sakarya-poi.md` ve önceki değerlendirme raporlarındaki tam değerlerle aynı; değişiklik zamanları 2026-11-28 ve 2026-12-08 |
| Siyasi süzgeç | Geçti | Kalan kayıtlarda `siyasi_mi` 0 ve 0; `siyasi_maske` (kategori + ad) 0 ve 0 |
| KUNYE | Geçti | Fark 8 ekleme, 0 silme; sürüm, çekim tarihi, kapsam, kayıt sayısı, SHA-256, "kullanılmaz" ifadesi var; lisans notu mevcut Overture satırlarıyla aynı içerikte |
| İşletme adı, mutlak yol | Geçti | Raporda ve KUNYE eklemesinde yok; `tools/ad_taramasi.py`: TEMİZ |
| Sürüm karşılaştırması, yasak kırılım | Kısmen | Karşılaştırma, kategori, ilçe, hücre kırılımı yok; market alt kümesi toplamı var (madde 1) |
| Git | Geçti | Sekiz dosya `.gitignore` satır 4 (`data/ham/`) ile dışarıda; denetim sonunda durum: KUNYE değişik, veri raporu izlenmiyor. Başka denetimin iki dosyası bu sırada 7208190 ile commit edildi |
| Testler | Geçti | `pytest -q`: 626 geçti |
| Ciro, sıralama iddiası, siyasi veri | Geçti | Yok |

## Zaman sırası
| Olay (2026-12-15, +03:00) | Zaman | Kaynak |
|---|---|---|
| Arşiv kuralı, 67045ba | 20:50:31 | git |
| Ekim dosyalarının ilk oluşması ve son yazımı | 20:51:57 - 20:52:24 | dosya zaman damgası |
| Karar 42, a41394f | 20:53:08 | git |

- Arşiv kuralı indirmeden önce commit'liydi. Geçme ölçütü (karar 42) değildi; şart Ekim için sağlanmadı.
- `tasks/kararlar-faz5.md` karar 42 sıra notu doğru ve yeterli: şartın metni hemen üstünde, Ekim sürümünden sonra commit edildiği açık. Görev dosyasının değişiklik kaydı da aynı sırayı veriyor.
- Doğrulanamayanlar: indirme sürecinin 20:51:31'de başladığı (kayıt yok) ve kullanıcı metninin yöneticiye indirme başladıktan sonra ulaştığı. İkisi de beyandır.

## Bakış beyanı
Beyan, iki sürümün toplamlarının ve dosya boyutlarının aynı oturumda görüldüğünü saklamıyor; madde 1 dışında yeterli. Bakılmadığı iddiası dosyalardan kanıtlanamaz; beyan olarak kalır.

Bu denetimde de KUNYE farkının bağlam satırında bir Kasım satırı ve dosya listesinde iki sürümün boyutları görüldü; karşılaştırılmadı. Araç çıktısının proje dışındaki geçici dosyaları açılmadı.

## Öneriler (engelleyici değil)
1. Satır 65 "kayıt sayısını bile karşılaştırma" sözünü görev maddesi 3'ten alıntı gibi veriyor; görev dosyasında bu ifade yok. Kural 5'e ("sürümleri karşılaştırmak") atıf yapılsın.
2. Raporun ilk bölümündeki "karar 41, 44" ifadesine karar 42 eklensin.
3. 20:51:31 başlangıç zamanının kaynağı yazılsın ya da "beyan" diye işaretlensin.
4. Aralık sürümünde market özeti ekrana hiç gelmesin: teknik kontrol, market dosyaları için kayıt sayısı yazdırmasın.

## Kullanıcıya bakılacaklar
1. Karar 42'nin "önce commit" şartı Ekim sürümü için sağlanmadı. Ekim yalnızca gürültü ölçümü için saklanıyor; bu haliyle kabul ediyor musunuz?
2. Aralık sürümü indirilmeden önce a41394f'deki geçme ölçütünün sizin metninizle aynı anlama geldiğini kontrol edin (özellikle kararın ayıklanmış kayıtlarla verilmesi).

## Tur 2 (KABUL)
Denetlenen: düzeltilmiş `reports/veri-faz5-overture-arsivi.md`. Veri dosyaları ve KUNYE arşiv bölümü yalnızca değişmezlik için yeniden kontrol edildi. Tam pytest çalıştırılmadı (yönetici talimatı; yalnızca rapor metni değişti).

| Kontrol | Sonuç | Kanıt |
|---|---|---|
| Bulgu 1: market toplamları | Kapandı | İki sayı metin aramasıyla raporda bulunmadı, bu dosyada da yok; ilk sürümde yazılıp çıkarıldığı satır 47, 55 ve 68'de |
| Bulgu 2: karar 42 şartı | Kapandı | Satır 4, 56 ve 63: şart alıntılanmış, Ekim için sağlanmadığı açık |
| "İhlal yok" ifadesi | Kapandı | Satır 54-56: yerine iki sapma yazılmış |
| Öneri 1-3 (kural 5 atfı, karar 42, başlangıç saatinin kaynağı) | İşlendi | Satır 69, 4 ve 62 |
| Öneri 4 (Aralık kontrolünde market sayısı yazdırılmasın) | Açık | Raporda yok; Aralık indirme görevine yazılmalı |
| Veri dosyaları | Geçti | Sekiz SHA-256 Tur 1 ile aynı; Ekim dosyalarının boyut ve zamanları aynı |
| KUNYE arşiv bölümü | Geçti | Sayılar, SHA-256 ve "kullanılmaz" ifadesi aynı; fark yine 8 ekleme, 0 silme |
| Ad taraması, mutlak yol | Geçti | TEMİZ; raporda mutlak yol yok |

### Kalan tutarsızlık (engelleyici değil)
Satır 27 "Yalnızca izin verilen kontroller yapıldı" diyor; satır 55 ise kontrol sırasında market toplamlarının görüldüğünü sapma olarak yazıyor. Sapma raporun başında ve üç ayrı yerde açık olduğu için okuyucuyu yanıltmıyor. Commit'ten önce şöyle düzeltilmesi önerilir: "İzin verilen kontroller yapıldı (aşağıda); tek sapma market toplamlarının görülmesidir (bkz. Yasaklara uyum madde 1)." Bu tek cümlelik değişiklik yeni tur gerektirmez.

### Kullanıcıya bakılacaklar
Tur 1'deki iki madde geçerlidir: karar 42 şartının Ekim için sağlanmamış olması ve Aralık indirmesinden önce geçme ölçütünün metni.
