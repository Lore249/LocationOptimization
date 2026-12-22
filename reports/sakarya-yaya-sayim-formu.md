# Sakarya yaya sayım formu (tek sayfa)

> **UYGULANMADI (kullanıcı kararı, 2026-12-22, karar 59):** Sakarya yaya sayımı yapılmayacak. Bu belge yalnızca kayıt için saklanır; değerlendirici denetimi karar verilmeden kapatıldı, içerik denetlenmemiştir. Araç gerçek veriyle hiç çalıştırılmadı.

Kural belgesi: `reports/sakarya-yaya-sayim-kurali.md`. Boş şablon: `config/sakarya_yaya_sayim_sablon.csv`. Telefonda doldurmak için aynı sütunları bir tabloya kopyalayın.

**Sayım:** Her noktada, her zaman diliminde 15 dakika (telefon saatiyle). Kaldırıma dik hayalî çizgiyi yürüyerek geçen herkesi, iki yönü birlikte sayın. Bisiklet, scooter, motosiklet ve araçtakiler sayılmaz. Bebek arabasındaki bebek ayrıca sayılmaz. Fotoğraf, video ve kişisel bilgi yok; sayan kişinin adı yazılmaz.

**Pencereler (başlangıç saati):** sabah 07:45-09:45; öğle 11:45-13:45; akşam 15:00-16:15. Ağır yağış, fırtına, buzlanma ya da yoğun sis varsa sayım yapılmaz, ertelenir. Tenha, karanlık ya da rahatsız edici bir yerde sayım yapılmaz; yedek noktaya geçilir.

**Biçimler:** tarih `YYYY-AA-GG` (örn. 2027-01-12); saat sayımın başlangıcı `SS:DD`, 24 saat (örn. 07:50); sayı tam sayı; enlem ve boylam listeden aynen, ondalık ayracı nokta; `hava` kodları: `acik`, `bulutlu`, `yagmurlu` (hafif), `karli_soguk`; `dilim`: `sabah`, `ogle`, `aksam`; `gun_turu`: `hafta_ici`, `hafta_sonu`, `ozel_gun`; `sure_dk`: 15; `yedek_mi`: 0 ya da 1. `not` alanına yalnızca sayım çizgisinin tarifi (ilk sayımda, örn. "durağın kuzeyindeki 2. direk"), "kalabalik" (sayarken yetişemediyseniz) ve yol çalışması gibi yer bilgisi yazılır; **kişi bilgisi yazmayın**.

Her nokta için bir blok doldurun (nokta listesi onaylandıktan sonra nokta_id, enlem, boylam ve yedek_mi önceden yazılı basılır).

| nokta_id | enlem | boylam | tarih | saat | sayi | hava | dilim | gun_turu | sure_dk | yedek_mi | not |
|---|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | sabah | | 15 | | |
| | | | | | | | ogle | | 15 | | |
| | | | | | | | aksam | | 15 | | |
| | | | | | | | sabah | | 15 | | |
| | | | | | | | ogle | | 15 | | |
| | | | | | | | aksam | | 15 | | |
| | | | | | | | sabah | | 15 | | |
| | | | | | | | ogle | | 15 | | |
| | | | | | | | aksam | | 15 | | |
| | | | | | | | sabah | | 15 | | |
| | | | | | | | ogle | | 15 | | |
| | | | | | | | aksam | | 15 | | |

Bir noktanın üç dilimi mümkünse aynı gün, değilse en çok 7 gün içinde yapılır. Üçü de tamamlanmayan nokta ana analize girmez.
