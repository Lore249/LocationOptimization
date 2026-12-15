# Faz 6 — Görev listesi (uygulama ve Sakarya)

Tarih: 2026-12-15. Onay: kullanıcı (karar 43-46). Faz 6 işleri Kapı 5 onayından önce başlamaz. Her madde başlarken kendi görev dosyası yazılır.
Dayanak: `reports/rapor4.md` Bölüm 5 ve Faz 6; çelişen yerde `tasks/kararlar-faz5.md` geçerlidir (bütçe ve kira yok: karar 8; sıralama endeksten: karar 39).

## 6.1 Bölge birleştirici
- Girdi: şehir, iş türü, ilçe listesi (isteğe bağlı), rakip toleransı. Çözünürlük 9 hücreleri çözünürlük 8 bölgelerine toplanır; toplama kuralı görev dosyasında sonuçtan önce yazılır. En iyi 3 bölge döner.
- **Sıra aralığı:** her bölge için sıra ve %5-%95 sıra aralığı. Aralık, ağırlık denemelerinin her birinde bölgeler yeniden sıralanarak hesaplanır; hücre aralıklarının ortalaması alınmaz.

## 6.2 Streamlit uygulaması (yerel)
- Girdiler: şehir, ilçe, iş türü, rakip toleransı. Çıktılar: etkileşimli harita, üç bölge kartı, CSV ve KML. Uygulama hesap yapmaz; hazır katmanları okur.
- **Kart:** sıra ve aralık birlikte, ör. "Sıra 2 (ağırlıklar değişince 1-9)". Altında: "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez." Ayrıca en etkili üç etken ("neden önerildi") ve rakip sayısı.
- **Yasak sözcükler:** sonuç ekranında ve dışa aktarılan dosyalarda "güven", "olasılık" ve "doğruluk yüzdesi" kullanılmaz; "model destekli" de kullanılmaz (karar 39).
- **Kapsam uyarısı:** kısmi kapsamlı ilçede kapsama oranıyla uyarı; hiç kapsanmayan ilçe seçilemez (karar 6, 17). Bilinen veri eksikleri (ör. Sakarya'da BİM) yazılır.
- **İş türü kalite etiketi** (sonuç dosyasından okunur, koda elle yazılmaz):
  - Market: "Endeks; yerleşim modeli nüfusa göre sıralamadan ayırt edilemedi." Yaya akışı sonucu tek "market" satırı olarak yazılmaz: indirim, süpermarket ve mahalle market için üç satır ya da "kısmen geçti (2/3)" biçimi (karar 43). "Geçti" başarı ya da kanıt anlamına gelmez.
  - Kafe-restoran, ticari ofis, yazılım ofisi: "Yalnızca endeks, yerleşim modeli yok."
  - Kalite kontrolü henüz yapılmamış iş türü: "Henüz sınanmadı."
- Sınırlılık notu, veri sürümü ve atıflar her sonuçta görünür. Karar 29 ve 39'daki notlar yer alır.

## 6.2b Spor salonu: beşinci iş türü (karar 45)
- Kapı 5'ten sonra; önce yalnızca endeks. Tanım: yalnızca Overture `taxonomy.primary = gym`. Pilates ve yoga stüdyoları dışarıda.
- Sıra: profil taslağı (ağırlıklar "varsayılan") → kullanıcı onayı → endeks ve duyarlılık → kalite kontrolü (kural ve seed örnekten önce commit edilir; 50 örnek, eşik 40/50).
- 40/50 geçilmezse "yalnızca endeks" etiketiyle kalır. Yerleşim modeli ayrıca onay ister.

## 6.2c Yaş katmanı ölçümü: 20-34 (karar 45)
- Kaynak: WorldPop R2025A yaş-cinsiyet, 100 m, 2025, CC BY 4.0. Gruplar: 20-24, 25-29, 30-34. Dosya adları, boyutlar ve yaş oranlarının idari düzeyi indirmeden önce doğrulanır.
- **Önce ölçüm:** hücre başına 20-34 payının (20-34 nüfusu / toplam nüfus) ilçe içinde değişip değişmediği. "Değişmiyor" ölçütü görev dosyasında, veriye bakılmadan yazılır ve kullanıcı onaylar. Sonuç kullanıcıya gösterilir.
- İlçe içinde değişmiyorsa katman eklenmez ve uygulamada hedef kitle filtresi olmaz.
- Eklenirse uygulamada "20-34" yazılır ("18-35" değil) ve kartta şu ifade yer alır: "Bölgede oturanları gösterir; orada çalışanları veya gezenleri göstermez."

## 6.3 Sakarya veri hattı
- Faz 1 hattı şehir parametresiyle; POI ilçe birleşimiyle kırpılır. Kullanıcı 20-30 noktada yaya sayımı yapar. İstanbul çıktısı değişmez.

## 6.4 Sakarya endeksi ve testleri
- Endeks, duyarlılık, yaya sayımı Spearman'ı; yerleşim modeli olan tür için şehirler arası aktarım.

## 6.5 İsteğe bağlı son iş: 3D altıgen görünümü (karar 46)
- Altıgen yüksekliği endeksi gösterir. Bina modeli yok (karar 19). Yeni bilgi eklemez; Kapı 6'nın koşulu değildir.
