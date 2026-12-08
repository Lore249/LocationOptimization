# Faz 5 — Adım 5.1: iş türü profilleri

Ajan: model-ajani. Denetim: degerlendirici. Tarih: 2026-12-02.

## Amaç
Dört iş türü için ilgili-insan endeksinin **önerilen** profil dosyalarını yazmak: hangi özellik ailesi, hangi yönde (işaret), hangi başlangıç ağırlığıyla, hangi gerekçeyle. Bu adım hesap yapmaz, skor üretmez; yalnızca profil tanımıdır. Ağırlıklar **öneridir**, kullanıcı onaylayana kadar kesin değildir; onay gelmeden Adım 5.3'e geçilmez.

## Girdiler (yalnızca oku)
- `tasks/kararlar-faz5.md` — bağlayıcı kararlar (özellikle 1 OSM yok, 3 çözünürlük, 4 ücretli kaynak yok, 5 ağırlık onayı, 8 kira ve bütçe yok).
- `models/agirliklar.json` — mevcut market ağırlıkları (5 bileşen: nüfus 0,35; ışık 0,15; POI 0,10; rakip 0,15; Huff çekim 0,25), gerekçeleri ve yönleri.
- `reports/rapor4.md` satır 78-89 — dört iş türünün profil tablosu (ilgili kitle, ana özellikler, rakip/kümeleşme) ve vekil kuralı.
- `reports/envanter-faz5.md` Bölüm 4 ve 6 — mevcut veri katmanları ve sütunlar; Overture kategori sayıları.
- `features/h3_ozellikler.parquet` (sütun adları için), `data/ham/overture/places_istanbul_bbox_2026-11-18.parquet` (yalnızca `taxonomy.primary` değerlerinin varlığını ve sayısını kodla kontrol etmek için; `categories` alanı yoktur).

## Çıktılar
- `models/profiller/market.json`
- `models/profiller/kafe_restoran.json`
- `models/profiller/ticari_ofis.json`
- `models/profiller/yazilim_ofisi.json`
- `reports/model-faz5-profiller.md` (rapor sözleşmesi: Durum, Girdi dosyaları, Çıktı dosyaları, Ne yapıldı, Doğrulama, Bilinmeyenler ve riskler)

Başka dosya yazma veya değiştirme. `models/agirliklar.json`, `tools/`, `tests/`, `features/` değişmez.

## Profil dosyası şeması (her dosya)
```json
{
  "is_turu": "market | kafe_restoran | ticari_ofis | yazilim_ofisi",
  "durum": "öneri",
  "onay_tarihi": null,
  "onaylayan": null,
  "ilgili_kitle": "kısa tanım",
  "bilesenler": [
    {
      "ad": "kısa_ad",
      "aile": "talep | refah | hareketlilik | ulaşım | rakip | kümeleşme | ...",
      "tanim": "ne ölçülür; mevcut sütun varsa adı (örn. nufus_10dk), yoksa üretim tarifi (örn. 10 dk yürüme eşiğinde taxonomy.primary ∈ [...] sayısı)",
      "veri_kaynagi": "WorldPop | VIIRS | Overture places | ...",
      "veri_durumu": "mevcut | uretilecek",
      "isaret": "+ | - | kumelesme",
      "agirlik": 0.0,
      "agirlik_durumu": "gerekceli | varsayilan",
      "gerekce": "neden bu yön ve bu ağırlık",
      "vekil": false,
      "vekil_neyin_yerine": null
    }
  ],
  "agirlik_toplami": 1.0,
  "rakip_kumelesme": {
    "tur": "huff_azalan | kumelesme_esikli",
    "kategoriler": ["taxonomy.primary değerleri"],
    "kural": "açıklama",
    "esik": null,
    "esik_durumu": "gerekceli | varsayilan",
    "gerekce": "..."
  },
  "bekleyen_bilesenler": [
    {"ad": "...", "neden": "veri yok / Adım 5.2'ye bağlı / karar 1 (OSM)", "agirlik": null}
  ],
  "dislanan_ozellikler": [
    {"ad": "...", "neden": "..."}
  ]
}
```

## Kurallar
1. **Market profili** `models/agirliklar.json`'dan türetilir: aynı 5 bileşen, aynı yön, aynı ağırlık, aynı gerekçe (kaynak alanında "models/agirliklar.json'dan türetildi" yaz). Üç format (indirim, süpermarket, mahalle market) için format bazlı sütun adlarını (`rakip_10dk_<format>`, `cekim_<format>_a18`) koru. Market için yeni bileşen önerirsen ağırlığını değiştirmeden `bekleyen_bilesenler` altına yaz.
2. **Kafe-restoran, ticari ofis, yazılım ofisi:** `rapor4.md:78-89` tablosundan başla. Gündüz nüfusu ve hane verisi YOK: yerine ofis, okul, üniversite POI sayıları kullanılır ve `"vekil": true`, `"vekil_neyin_yerine": "gündüz nüfusu"` (veya "hane sayısı") diye işaretlenir.
3. **Kümeleşme:** Huff yalnızca azalan etkiyi modelliyor (`tools/huff.py`). Kafe, ticari ofis ve yazılım ofisi için kümeleşmeyi yeni bir bileşen olarak tanımla (`"isaret": "kumelesme"`): aynı kategorinin sayısı bir eşiğe kadar artı, eşikten sonra eksi. Eşik için kaynak/gerekçe yoksa `"esik": null` ve `"esik_durumu": "varsayilan"` bırak; sayı uydurma. Kümeleşme bileşeninin matematiksel formunu (örn. eşik öncesi/sonrası doğrusal) tarif et ama hesaplama.
4. **Veri sınırı:** Yalnızca ücretsiz ve herkese açık, OSM olmayan kaynaklar (karar 1, 4). Şu an mevcut olanlar: WorldPop nüfus, VIIRS ışık, Overture places kategorileri, mevcut `features/` sütunları. OSM'e dayanan özellikler (yaya yolu yoğunluğu, yol ağı, OSM binaları) `dislanan_ozellikler`e "karar 1 (OSM)" nedeniyle yazılır. İBB raylı sistem verisi henüz doğrulanmadı (Adım 5.2 madde 4): ulaşım bileşenleri ya Overture kategorisiyle (`bus_station` gibi; kodla varlığını göster) tanımlanır ya da `bekleyen_bilesenler`e yazılır. Bekleyen bileşenin ağırlığı `null` olur; `agirlik_toplami` yalnızca `bilesenler` için 1 olmalıdır.
5. **Kira ve bütçe yok** (karar 8): profilde kira, bütçe, ₺/m² bileşeni olmaz.
6. **Kategori kontrolü:** Kullandığın her `taxonomy.primary` değeri için places dosyasında kayıt sayısını KODLA say ve rapora tablo olarak koy (komut ve çıktı). Sıfır kayıtlı kategoriyi kullanma. `categories` alanı kullanılmaz.
7. **Ağırlıklar öneridir** (karar 5): her dosyada `"durum": "öneri"`, `"onay_tarihi": null`. Gerekçesi olmayan ağırlık `"agirlik_durumu": "varsayilan"`. Uydurma kaynak, uydurma literatür yok. Ağırlık toplamının 1 olduğunu KODLA kontrol et (komut ve çıktı rapora).
8. **JSON geçerliliği:** dört dosyanın da `json.load` ile açıldığını ve şemadaki zorunlu alanları içerdiğini kodla kontrol et; çıktıyı rapora koy.
9. Siyasi değişken yok. Ciro tahmini yok. `data/firma/` açılmaz. `reports/uzman-anahtar.md` ve `models/uzman-*.json` açılmaz.
10. Python: `.venv/Scripts/python.exe -I`; yardımcı betik gerekiyorsa proje dışında geçici dizinde tut, projeye betik bırakma.

## Başarı ölçütü
- Dört JSON dosyası var, geçerli, şemaya uyuyor; `bilesenler` ağırlık toplamı 1 (kodla gösterilmiş).
- Market profili `models/agirliklar.json` ile birebir uyumlu (bileşen, yön, ağırlık).
- Her bileşende işaret ve gerekçe var; gerekçesiz ağırlık "varsayilan"; vekiller "vekil" işaretli.
- Kafe, ticari ofis ve yazılım ofisinde kümeleşme bileşeni tanımlı; eşik uydurulmamış.
- OSM, kira, bütçe bileşeni yok; kullanılan her kategori places'te kodla sayılmış ve sıfırdan büyük.
- Rapor "Bilinmeyenler ve riskler" bölümünde vekillerin zayıflığını ve bekleyen bileşenleri yazıyor; "başarılı" demiyor.
