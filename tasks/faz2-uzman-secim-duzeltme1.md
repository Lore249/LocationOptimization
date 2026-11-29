# Düzeltme 1: faz2-uzman-secim — konumsal sızıntının giderilmesi (kullanıcı kararı A, 2026-11-29)

Sorumlu: model-ajani. Denetim: degerlendirici.
Kaynak: reports/degerlendirme-faz2-uzman-secim.md (Karar: RED, tur 1/2). Uygulama doğru bulundu; sorun başarı ölçütü ("paketten sistem sırası anlaşılmıyor"): yüksek katman sıkı kümeler (en yakın seçili komşu ortancası ~650–730 m), orta/düşük dağınık (4–8,5 km) → "en yakın komşu yakınsa yüksek" kuralının AUC'si 0,943 / 1,000 / 0,947. Ayrıca düşük katman neredeyse boş hücreler (10 dk nüfus ~20–100).

## Kullanıcı kararı (A) ve yöneticinin uygulama tanımı
Nüfuslu alt küme P = aday hücreler içinde nufus_10dk ≥ aday evren ortancası (değerlendirici: ≈1.979; kodla yeniden hesapla).
1. **Mesafe şartı:** seçilen TÜM 25 konum (katmanlar arası dahil) arasında en az 2.000 m (haversine).
2. **Yüksek (15):** aday evrende sıra sırasıyla açgözlü seçim, 2 km şartıyla ilk 15. (Kullanıcının "en yüksek 15" talebi bu kararla "2 km aralıklı en iyi 15" olarak uygulanır; yüksek katmanın en büyük sırasını raporla.)
3. **Orta (5):** P içinde, P'ye göre skor yüzdeliği 0,45–0,55 olan hücrelerden rastgele (seed 20261129), 2 km şartı tüm seçilmişlere göre.
4. **Düşük (5):** P içinde, P'ye göre skor yüzdeliği en düşük %10 olan hücrelerden rastgele (aynı seed), 2 km şartı. (Önceki "son %10 + grup ortancası" kuralı kaldırılır; gerekçe: aday evrenin son %10'unda nufus_10dk en çok ~140, P ile kesişim boş.)
5. **Seçim sırası:** yüksek → orta → düşük (her adımda mesafe şartı önceki tüm seçilmişlere göre).

## Sızıntı ölçümü (zorunlu; rapora komut + çıktı)
- Format başına: katman bazında en yakın seçili komşu mesafesi ortancası; "en yakın komşu mesafesi küçükse yüksek" kuralının yüksek-vs-diğer AUC'si (değerlendiricinin tanımıyla aynı).
- Hedef: AUC < 0,70. 2 km ile hedef tutmazsa 3 km ile tekrarla ve iki sonucu da raporla; 3 km'nin üstüne ÇIKMA — tutmuyorsa dur ve sonucu yöneticiye bildir.
- Ek ölçüm (bilgi): 10 dk nüfusun katmanları ayırma AUC'si (uzman haritada nüfusu gri tonda görecek; bu meşru bir bağlam bilgisidir, sızıntı sayılmaz ama raporla).
- Harf ataması: önceki kural aynen (seed 20261129 + k, |ρ| < 0,10 olan ilk k).

## Diğer düzeltmeler
- reports/model-uzman-paketi.md satır ~62'deki "yaklaşık 175 m kenar" → "yaklaşık 210 m" (kodla ölçülmüş değerle tutarlı).
- Formlara format adı: uzman-formu-*.csv'nin ilk satırları "Format: <İndirim marketi | Süpermarket | Mahalle marketi>" ve "Uzman kodu: U1…U5" (dosya adları aynı kalabilir).
- Anahtara her konum için hem aday evren sırası hem (orta/düşük için) P içi yüzdelik eklensin.

## Yeniden üretilecekler
models/uzman-secim.json, models/uzman-anahtar.json, reports/uzman-anahtar.md, reports/uzman-paketi/<format>/uzman-paketi.md ve uzman-formu-1..5.csv, reports/model-uzman-paketi.md (başa "Düzeltme 1"), tools/uzman*.py ve tests/test_uzman.py (yeni kurallar için test). Metin sızıntı kontrolü + Spearman yeniden.

## Sınırlar
- Skor dosyalarına dokunma. Harita ve zip YOK (veri-ajani haritaları yeni seçimden çizecek). Paketi dışarı gönderme. Semt adı uydurma. Gerçek pytest.
