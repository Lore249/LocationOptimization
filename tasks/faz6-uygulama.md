# Faz 6.2 — Yerel Streamlit uygulaması (İstanbul, dört iş türü)

Tarih: 2026-12-19. Sorumlu: model-ajani. Denetim: degerlendirici. Dayanak: `tasks/faz6-gorevler.md` 6.2 (ayrıntılı ekran kuralları orada; bu dosya görev tanımıdır), `tasks/kararlar-faz5.md` karar 8, 9, 39, 44, 48, 50, 51, 52, 53, 54; Kapı 6 maddeleri `tasks/kapi-kontrol-listesi.md`.
Kapı 5 sınırlı kapsamla geçti (karar 52): uygulama, açıklanabilir bir ön eleme ve sıralama aracıdır; doğrulanmış tahmin göstermez.

## Amaç
Kullanıcının şehir, ilçe, iş türü ve rakip toleransı seçerek en iyi üç bölgeyi harita ve kartlarla gördüğü, CSV ve KML indirebildiği yerel bir uygulama. Uygulama **hesap ve eğitim yapmaz**; yalnızca hazır katmanları okur.

## Teknik çerçeve (yönetici kararı, karar 33 A)
- Streamlit + folium (`streamlit-folium`). **Kurulumdan önce** Python 3.15 ile uyum denenir (ör. `pip install --dry-run` ya da geçici bir sanal ortamda, proje içinde `gecici/uygulama/`). Uyumsuzsa kurulum yapılmaz, durum raporlanır ve durulur. Kurulursa sürümler `requirements.txt`'e sabitlenir.
- Okunan girdiler: `data/uygulama/<sehir>/bolge_<iş türü>.parquet`, `_deneme.npy`, `_meta.json` (6.1); sorgu mantığı `tools/bolge_birlestir.py` fonksiyonları içe aktarılarak kullanılır (yeniden yazılmaz). Kalite etiketi ve yaya akışı değerleri `models/geriye_test_market_tek_istanbul.json`, `models/merkezilik_temel_cizgi_istanbul.json` (yalnızca bilgi), `models/yerlesim_istanbul_market.json`'dan her açılışta okunur (6.2 "İş türü kalite etiketi" kuralı aynen).
- İş türü listesi mevcut katmanlardan kurulur: bugün Market, Kafe-restoran, Ticari ofis, Yazılım ofisi. Spor salonu katmanı (6.2b sonrası) eklenince kod değişmeden listeye girer; anahtarı sonuç dosyasında yoksa etiket "Henüz sınanmadı".

## Ekran kuralları (özet; ayrıntı ve metinler `tasks/faz6-gorevler.md` 6.2)
1. **Her sonuç ekranında üç madde** (Kapı 6): sıra aralığı kartı ("Sıra 2 (ağırlıklar değişince 1-9)" ve altında "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."), kapsam uyarısı (kısmi kapsamlı ilçede kapsama oranıyla), iş türü kalite etiketi (Zayıf / Sınırlı / Orta / Henüz sınanmadı; Market bugün Zayıf). Biri eksikse ekran sonuç göstermez.
2. **Süzgeçli sıra:** ilçe ya da rakip süzgecinde kartta "N bölge içinde" sırası ve şehir genelindeki sıra birlikte yazılır (Şile örneği: ilçe içinde 1, şehir genelinde 1.731).
3. **Neden önerildi:** en etkili üç etken, sade Türkçe adlarla; "skora en çok katkı veren" diye sunulur, "bölgeyi ayıran etken" diye sunulmaz; düzey (`seviye`) yanında gösterilir.
4. **Rakip:** Market'te sayı ve rakip notu (karar 50; sayılar meta dosyasından); 0 ise "veri kaynağında kayıtlı rakip yok". Diğer iş türlerinde "uygulanmaz" (boş tire değil).
5. **Sınırlılık notu** her sonuçta (karar 51, aynen), karar 39 notu, "kira ve bütçe bilgisi içermez" (karar 8), veri sürümü ve atıflar (ATTRIBUTION.md; harita zemini için "© OpenStreetMap contributors", karar 9; OSM veri olarak okunmaz).
6. **Yasak ifadeler** (karar 52): "doğrulandı", "güven", "olasılık", "doğruluk yüzdesi", "model destekli" ekranda ve dışa aktarımda yok; test 6.2'deki kök kuralıyla arar, "doğrulanmamış" izinlidir.
7. **Ağırlık etiketi:** bütün iş türlerinde "varsayılan ağırlıklar" (karar 11, 54).
8. **Hatalı girdi:** seçili ilçede sıralanan bölge yoksa açık mesaj; hiç kapsanmayan ilçe (ör. Silivri) seçilemez.
9. **Dışa aktarım:** CSV ve KML aynı notları (sınırlılık, kalite etiketi, aralık, veri sürümü) taşır; işletme adı yok.
10. **Kullanım kaydı** (yönetici kararı): yalnızca yerelde, git dışı `data/uygulama/kullanim/` altında; tarih, iş türü, ilçe süzgeci, dönen bölgeler; kişisel bilgi yok. Kenar çubuğunda açılıp kapatılabilir; varsayılan açık.
11. Ciro, kira, bütçe, siyasi veri yok; `data/firma/` uygulamaya girmez.

## Çıktılar
- `app/uygulama.py`, `app/sorgu.py`, `app/harita.py`, `tests/test_sorgu.py` (ve gerekirse `tests/test_uygulama_metin.py`), `requirements.txt`, `reports/uygulama-ornekleri.md` (üç örnek sorgu: ekran metni, ilçe adları ve sayılar; bölge kimliği ve işletme adı yok).

## Başarı ölçütü
- `streamlit run app/uygulama.py` açılıyor (başsız çalıştırmayla ya da Streamlit test aracıyla sınanır; ekran görüntüsü gerekmez).
- Otomatik testler: üç madde her sonuçta var; sıra aralığı ve süzgeçli sıra metni; kapsam uyarısı; Market Zayıf, diğer üçü Sınırlı (bugünkü dosyalarla) ve uydurma dosyayla etiketin değiştiği; sınırlılık notu aynen; yasak ifadeler ekran ve CSV/KML'de yok; hatalı girdi mesajı; kapsanmayan ilçe seçilemiyor; işletme adı hiçbir çıktıda yok.
- Uygulama sorgusunun en iyi 3 bölgesi `tools/bolge_birlestir.py` sorgusuyla birebir aynı.
- `pytest -q` geçer; `tools/ad_taramasi.py` TEMİZ; iki kayıt doğrulaması TAMAM.
- Proje dışına dosya yazılmaz; geçici dosyalar `gecici/uygulama/`. Commit yapılmaz.
