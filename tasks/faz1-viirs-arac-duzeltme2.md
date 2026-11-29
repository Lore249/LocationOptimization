# Düzeltme 2 (tur 3, kullanıcı onayıyla 2026-11-28): faz1-viirs-arac

Sorumlu: hesaplama-ajani. Kaynak: reports/degerlendirme-faz1-viirs-arac.md (Tur 2: RED). Kod doğru bulundu; DEĞİŞTİRME (yalnızca test eklenir).
Not: yanlış "≈ 240 × 120" beklentisi yöneticinin görev dosyasından (faz1-viirs-arac-duzeltme1.md) geldi; o değer yalnızca sentetik (-180, 90) başlangıç için geçerlidir.

## Zorunlu (reports/hesaplama-viirs-arac.md)
1. Ek ve Doğrulama bölümlerindeki "beklenen boyut 240 × 120" ifadelerini düzelt: gerçek VIIRS ızgarasında (EE metadata, değerlendirici doğruladı: crs EPSG:4326, transform [0.0041666667, 0, -180.00208333335, 0, -0.0041666667, 75.00208333335], V21 2019 ve V22 2025'te aynı) İstanbul penceresi 241 × 121 piksel; pencere sınırları ≈ 28.497918–29.502085 D, 40.797916–41.302083 K (her kenardan ≈ 0.5 piksel taşma). Bu değerleri `hizali_pencere`'yi gerçek başlangıçla çağırarak KODLA üret, komut + çıktıyı rapora koy. 240 × 120'nin yalnızca sentetik başlangıç için geçerli olduğunu yaz.
2. "y negatif varsayıldı, denenmedi" cümlesini güncelle: değerlendirici gerçek EE `projection().getInfo()` ile doğruladı (crs, negatif y ölçeği, x0 = t[2], y0 = t[5]).
3. Başa "Düzeltme 2" bölümü.

## Test (tests/test_viirs_cek.py)
4. Gerçek başlangıçla (x0 = -180.00208333335, y0 = 75.00208333335, res = 0.0041666667) İstanbul bbox → 241 × 121, köşeler hizalı, bbox kapsanıyor. Ağ yok.

## Başarı ölçütü
- `python -m pytest -q` geçer (gerçek çıktı). Raporda yanlış piksel sayısı kalmaz (grep).

## Sınırlar
- tools/viirs_cek.py ve diğer araçlara dokunma. Earth Engine çalıştırma. data/ altına yazma.
