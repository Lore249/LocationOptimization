# Görev: faz4-kucuk-duzeltmeler — Kapı 3 denetiminden kalan küçük düzeltmeler

Sorumlu: model-ajani. Denetim: degerlendirici (Kapı 4 denetimiyle birlikte).
Kaynak: reports/degerlendirme-kapi3.md (engelleyici olmayan bulgular).

1. tools/dogrulama_rapor.py: dosya sonundaki koşulsuz `main()` çağrısını `if __name__ == "__main__":` koruması altına al (içe aktarıldığında reports/model-dogrulama.md'yi yeniden yazmasın). Test ekle: modül içe aktarıldığında rapor dosyasının mtime'ı değişmez.
2. tools/dogrulama.py satır 3 docstring: "ETİKSİZ" → "ETİKETSİZ".
3. reports/model-dogrulama.md: "3454" → "3.454" (binlik ayırıcı; raporu JSON'dan yeniden üretirken biçimlendirici ile).
4. 2.619 "market adlı POI" sayısı: değerlendirici farklı ad eşlemeleriyle 2.074–2.731 buldu. Raporda sayının yanına sayım yöntemini (eşleme deseni, kelime sınırı, büyük/küçük harf, hangi kategoriler hariç) kodla açıkça yaz ya da sayıyı "yaklaşık 2.100–2.700 (ad eşleme desenine bağlı)" aralığıyla ver; hangisini seçtiğini raporla.
5. Metrikler DEĞİŞMEZ: dogrulama.json'u yeniden üretirsen metrik alanlarının önceki sürümle aynı olduğunu kodla göster. Gerçek pytest.
