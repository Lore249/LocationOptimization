# Görev: faz4-rapor-sayi-araci — rapor sayı kontrol aracı

Sorumlu: hesaplama-ajani. Denetim: degerlendirici.
Kaynak: kullanıcı talebi (2026-11-30). Kapı 4 maddesi: "tools/rapor_sayi_kontrol.py eşleşmeyen sayı göstermiyor".

## Amaç
tools/rapor_sayi_kontrol.py: reports/rapor-taslak.md içindeki her sayıyı bulsun; reports/ ve features/ altındaki CSV, JSON ve MD çıktı dosyalarında karşılığını arasın; eşleşmeyen sayıları listelesin.

## Gereksinimler
1. Sayı çıkarma (taslaktan): tamsayı, ondalık, yüzde, eksi işaretli sayılar; Türkçe biçim (binlik ayırıcı nokta "19.405", ondalık virgül "0,914", "%17,8") ve İngilizce biçim ("19405", "0.914"). Her sayı için satır numarası ve bağlam (satırın kısa parçası) tutulsun.
2. Kaynak dizin: reports/ ve features/ altındaki *.csv, *.json, *.md (özyinelemeli). reports/rapor-taslak.md'nin KENDİSİ kaynak sayılmaz. Parquet okunmaz (kullanıcı talebi CSV/JSON/MD). Kaynak listesi CLI ile değiştirilebilir olsun (`--kaynak` birden çok).
3. Eşleştirme: sayılar normalize edilerek (biçimden bağımsız sayısal değer) karşılaştırılır. Yuvarlama: taslaktaki sayının yazılı ondalık hanesine göre kaynaktaki değer yuvarlanınca eşitse eşleşmiş sayılır (ör. taslakta 0,914, kaynakta 0.91423 → eşleşir; taslakta 0,92 kaynakta 0.914 → EŞLEŞMEZ). Yüzde: "%17,8" hem 17.8 hem 0.178 olarak aranır. Bu kurallar raporda ve `--help` metninde açıkça yazılsın.
4. Tarih ve sürüm dizgeleri (ör. 2026-11-18, R2025A, V2.2, H3 res 9 gibi tanımlayıcılar): ayrı bir "tanımlayıcı" sınıfında raporlansın; metin olarak kaynaklarda aranır (sayısal yuvarlama uygulanmaz). Hangi desenlerin tanımlayıcı sayıldığı raporda listelensin.
5. Çıktı: ekrana özet (toplam sayı, eşleşen, eşleşmeyen, tanımlayıcı) + eşleşmeyenler tablosu (satır, sayı, bağlam); `--json <yol>` ile makine okunur çıktı; eşleşmeyen varsa çıkış kodu 1, yoksa 0.
6. Testler (tests/test_rapor_sayi_kontrol.py): sentetik kaynak dizini ve taslak — doğru sayılar eşleşir; BİLEREK YANLIŞ eklenen bir sayı yakalanır (başarı ölçütü); Türkçe/İngilizce biçimler; yuvarlama kuralı; yüzde; tanımlayıcılar; taslak dosyasının kendisi kaynak sayılmaz; çıkış kodu.
7. Gerçek taslakla çalıştırma bu görevin işi DEĞİL (taslak yönetici tarafından yazılıyor). Yalnızca sentetik test.

## Çıktı
- tools/rapor_sayi_kontrol.py, tests/test_rapor_sayi_kontrol.py
- reports/hesaplama-rapor-araci.md (rapor sözleşmesi: Durum, Girdi, Çıktı, Ne yapıldı, Doğrulama, Bilinmeyenler). Bilinmeyenler: "küçük sayılar (ör. 1, 5, 20) kaynaklarda tesadüfen eşleşebilir — eşleşme doğruluğu kanıtlamaz, yalnızca uydurma sayıyı yakalar".

## Sınırlar
- Raporun (reports/rapor-taslak.md) içeriğini DEĞİŞTİRME. data/firma/ dokunma. Yeni paket kurma. Gerçek pytest. `if __name__ == "__main__":` koruması zorunlu (içe aktarıldığında çalışmasın).
