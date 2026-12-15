# Faz 5 Adım 5.4b ek inceleme (gece ışığı) — düzeltme 1

Kaynak: `reports/degerlendirme-faz5-yerlesim.md`, "Ek inceleme: gece ışığı (Tur 1)" (RED). Ajan: model-ajani.
Ana model, skorlar, eşikler ve yedi analizin sonuçları değişmez.

Zorunlu:
1. Commit satırı: 5.4b sonuçları 4c97882 ile commit edildi; kimlik yazılır, "commit edilmedi" ifadesi kalkar. Bölüm 13'e ek inceleme görevinin kimliği (015354c) eklenir. Bu düzeltmenin kendi commit'i henüz yoksa bu açıkça söylenir, tahmini kimlik yazılmaz.
2. `--asama` verilmeden çalışan komut `isik_inceleme` alanını silmemeli: `hesapla()` alanı korur, ama parquet/etiket/kat değiştiyse eski incelemeyi geçerliymiş gibi taşımaz (uyumsuzlukta uyarıp yeniden hesaplatır ya da hata verir). Ek incelemenin komutu rapora yazılır. Test: alan korunuyor; alan yokken ilgili test sessizce atlanmıyor. Davranış geçici klasörde uydurma veriyle sınanır, gerçek modeli yeniden eğitmek gerekmez.

Küçük:
3. Grup içi AUC'lere blok bootstrap %95 aralığı eklenir ("değerlendirici isteğiyle sonradan eklendi" etiketiyle). 13.4'te kaç grubun aralığının 0,5'i içerdiği ve en büyük değerin yalnızca 3 pozitifli gruptan geldiği yazılır; "10 grubun hepsi 0,5 üstünde" bu bilgi olmadan sunulmaz.
4. Katsayıların üçüncü ondalığının çözücü toleransına bağlı olduğu bir cümleyle yazılır.
5. "10'inde" → "10'unda".

Başarı ölçütü: parquet SHA-256 aynı; JSON'daki eski ölçüt, eşik ve yedi analiz değeri aynı (alan alan); disk raporu = kod çıktısı; pytest geçer; bu işin dosyalarında ad bulgusu yok; değerlendirme raporuna ve ikinci kaynak dosyalarına dokunulmaz; commit yok.
