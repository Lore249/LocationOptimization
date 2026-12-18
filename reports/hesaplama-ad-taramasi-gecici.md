# Hesaplama raporu: ad_taramasi.py geçici dosya konumu

## Durum
Tamamlandı (commit yapılmadı). Dayanak: tasks/kararlar-faz5.md karar 51 ve proje dışı yazma yasağı.

## Girdi
- tools/ad_taramasi.py (satır ~106: işletme adı listesi `tempfile.NamedTemporaryFile` ile sistem geçici klasörüne yazılıyordu).
- tests/test_ad_taramasi.py.

## Çıktı
- tools/ad_taramasi.py: ad listesi artık proje içindeki git dışı `gecici/ad_taramasi/` klasörüne yazılıyor.
- tests/test_ad_taramasi.py: 7 yeni test (toplam 31).
- Bu rapor.

## Ne yapıldı
- `gecici_klasor()`: klasör `PROJE_KOKU` (bu dosyanın konumundan çözülür, çalışma dizininden bağımsız) altında oluşturulur. Ardından `git check-ignore -q` ile git dışı olduğu doğrulanır; değilse `RuntimeError` verilir ve hiçbir şey yazılmaz.
- `ad_listesi_dosyasi(adlar)`: bağlam yöneticisi. Dosya `dir=` ile bu klasöre yazılır. Çıkışta, hata olsa bile, try/finally ile silinir. Yazma sırasında hata olursa da silinir.
- `tara()` bu bağlam yöneticisini kullanır. Başka hiçbir davranış değişmedi.
- `PROJE_KOKU` ayrı bir sabit. `KOK` (git çalışma dizini) testlerde geçici depoya yönlendirilmeye devam eder ve eski testler bozulmaz.
- Sıra sapması: istenen sıra "önce test" idi; ben önce fonksiyonu, sonra testi yazdım. Bunu dengelemek için yeni testleri eski kodda (HEAD sürümü) çalıştırdım. Yeni 7 testin 7'si orada başarısız oldu, yani testler eski davranışı yakalıyor.

## Doğrulama
- `.venv/Scripts/python.exe -I -m pytest -q tests/test_ad_taramasi.py`: 31 geçti, 0 başarısız.
- Yeni testlerin kapsadığı noktalar:
  - Dosya proje içinde `gecici/ad_taramasi/` altında oluşur.
  - Sistem temp'i kullanılmaz (tempfile.tempdir tuzak klasöre yönlendirilip boş kaldığı doğrulandı).
  - İş bitince dosya silinir.
  - Hata (ValueError, git grep hatası) olunca da silinir.
  - `gecici/` git dışı değilse araç durur.
  - Klasör yoksa oluşturulur.
  - Çalışma dizininden bağımsızdır.
- Önce/sonra çıktı karşılaştırması (aynı çalışma ağacı, cmp ile bayt bayt aynı):
  - Çalışma ağacı taraması: önce ve sonra aynı. Çıkış kodu 0.
  - `--aralik origin/main..HEAD`: önce ve sonra aynı. Çıkış kodu 0.
  - Başka çalışma dizininden (gecici/) çalıştırma: aynı çıktı.
  - Her üçünde de: "Taranan tekil ad: 424 | serbest zincir adı: 6 | 4 karakterden kısa (taranmadı): 1 | yalnızca şehir adı (atlandı): 1", "AD TARAMASI: TEMİZ (bulgu yok)". Aralıkta 1 commit.
- `git check-ignore -v gecici/ad_taramasi`: `.gitignore:36:gecici/`.
- Çalıştırma sonrası `gecici/ad_taramasi/` boş (dosya kalmadı).

## Bilinmeyenler
- Windows'ta bir antivirüs dosyayı kilitlerse `os.unlink` hata verebilir. Önceki davranışla aynı risk, burada ek önlem yok.
- Testlerin kendi `tmp_path` kullanımına dokunulmadı (ayrı konu).
- Bu bir çıktı değişikliği değil; sayısal hesap yok, ciro/yaya tahmini yok.

## Geçici dosyalar (git dışı, gecici/ad-taramasi-duzeltme/)
- once_calisma.txt, once_aralik.txt, sonra_calisma.txt, sonra_aralik.txt, sonra_baska_cwd.txt (çıktı karşılaştırması).
- eski/ (HEAD sürümü araç kopyası ve test_eski.py; yeni testlerin eski kodda başarısız olduğunu göstermek için).
