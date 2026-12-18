"""İşletme adı taraması: git dışı örnek dosyalarındaki işletme adları depoya girmiş mi?

Kural (CLAUDE.md): işletme adı içeren dosya depoya girmez, yalnızca sayı özeti girer;
zincir marka adları (tools/poi_cek.py::ZINCIR_ADLARI) serbesttir.

Ad kaynağı: git'in yok saydığı (git dışı) ve 'ad' sütunu olan CSV dosyaları (models/, reports/).
Tarama yalnızca yerelde çalışır; bulunan adlar yalnızca terminale yazılır, hiçbir dosyaya yazılmaz.

Sınırlılıklar:
- 4 karakterden kısa adlar (ör. "nop") çok genel olduğu için TARANMAZ; sayıları her çalışmada yazılır.
- Eşleşme birebir metin eşleşmesidir (büyük/küçük harf duyarlı); yazımı değiştirilmiş ad yakalanmaz.
- İkili dosyalar (parquet vb.) taranmaz.
- Tamamı "İstanbul" ya da "Sakarya" olan adlar TARANMAZ (karar 40; büyük/küçük harf ve aksan duyarsız, tam
  eşleşme); sayıları her çalışmada yazılır. Şehir adını yalnızca içeren adlar (ör. "Örnek Market İstanbul") taranır.
- Ad kaynağı yoksa ya da taranacak ad kalmıyorsa araç "TEMİZ" demez: "taranamadı: kaynak yok" yazar, 2 ile çıkar.

Kullanım:
  python -I tools/ad_taramasi.py                      # çalışma ağacı (izlenen + git dışı olmayan izlenmeyen) + index
  python -I tools/ad_taramasi.py --aralik origin/main..HEAD   # push edilecek commit'ler
  python -I tools/ad_taramasi.py --tum-gecmis          # tüm commit geçmişi (git rev-list --all)
Çıkış kodu: 0 = bulgu yok, 1 = bulgu var, 2 = taranamadı (ad kaynağı yok ya da boş).
"""
import argparse
import csv
import os
import subprocess
import sys
import tempfile
from contextlib import contextmanager

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Geçici ad listesi sistem temp klasörüne DEĞİL, proje içindeki git dışı klasöre yazılır (karar 51).
# Yol bu dosyanın konumundan çözülür (çalışma dizininden bağımsız); KOK (git çalışma dizini) ile ayrı tutulur.
PROJE_KOKU = KOK
GECICI_GOREL = os.path.join("gecici", "ad_taramasi")
sys.path.insert(0, os.path.join(KOK, "tools"))
from poi_cek import ZINCIR_ADLARI, normalize  # noqa: E402

AD_SUTUNLARI = ("ad", "isim", "name")
SEHIR_ADLARI = ("istanbul", "sakarya")  # karar 40: normalize edilmiş adın TAMAMI bunlardan biriyse taranmaz
EN_KISA = 4  # bundan kısa adlar (ör. "Ece") çok genel; taranmaz, sayısı raporlanır


def _git(*args, girdi=None):
    r = subprocess.run(["git", *args], cwd=KOK, capture_output=True, text=True,
                       encoding="utf-8", input=girdi)
    return r


def gecici_klasor():
    """Proje içi git dışı geçici klasörü (yoksa oluşturur) döndürür; git dışı değilse RuntimeError."""
    klasor = os.path.join(PROJE_KOKU, GECICI_GOREL)
    os.makedirs(klasor, exist_ok=True)
    r = subprocess.run(["git", "check-ignore", "-q", os.path.join(klasor, "ad_listesi.txt")],
                       cwd=PROJE_KOKU, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"{GECICI_GOREL}/ git dışı doğrulanamadı (git check-ignore çıkış {r.returncode}); "
                           "ad listesi yazılmadı. .gitignore'a gecici/ ekleyin.")
    return klasor


@contextmanager
def ad_listesi_dosyasi(adlar):
    """Ad listesini proje içi git dışı geçici dosyaya yazar, yolunu verir; çıkışta (hata olsa bile) siler."""
    klasor = gecici_klasor()
    with tempfile.NamedTemporaryFile("w", suffix=".txt", dir=klasor, delete=False, encoding="utf-8") as f:
        yol = f.name
        try:
            f.write("\n".join(adlar) + "\n")
        except BaseException:
            f.close()
            os.unlink(yol)
            raise
    try:
        yield yol
    finally:
        if os.path.exists(yol):
            os.unlink(yol)


def zincir_mi(ad):
    """Ad yalnızca bir zincir marka adıysa (ör. 'Şok', 'Migros Türkiye', 'A101') True."""
    n = normalize(ad)
    return n in ZINCIR_ADLARI


def sehir_adi_mi(ad):
    """Adın tamamı bir proje şehrinin adıysa True (büyük/küçük harf ve aksan duyarsız, tam eşleşme)."""
    return normalize(ad) in SEHIR_ADLARI


def ad_listesi_ayikla(adlar):
    """(taranacak, zincir_sayisi, kisa_sayisi, sehir_sayisi) döndürür; taranacak tekil ve sıralı."""
    taranacak, zincir, kisa, sehir = set(), set(), set(), set()
    for a in adlar:
        if not isinstance(a, str):
            continue
        a = a.strip()
        if not a:
            continue
        if zincir_mi(a):
            zincir.add(a)
        elif sehir_adi_mi(a):
            sehir.add(a)
        elif len(a) < EN_KISA:
            kisa.add(a)
        else:
            taranacak.add(a)
    return sorted(taranacak), len(zincir), len(kisa), len(sehir)


def ad_kaynaklari():
    """Git dışı (yok sayılan) ve ad sütunu olan CSV yolları."""
    r = _git("ls-files", "--others", "--ignored", "--exclude-standard", "--", "models", "reports")
    yollar = []
    for y in r.stdout.splitlines():
        if not y.endswith(".csv"):
            continue
        with open(os.path.join(KOK, y), encoding="utf-8", newline="") as f:
            bas = next(csv.reader(f), [])
        if any(s in AD_SUTUNLARI for s in bas):
            yollar.append(y)
    return sorted(yollar)


def adlari_oku(yollar):
    adlar = []
    for y in yollar:
        with open(os.path.join(KOK, y), encoding="utf-8", newline="") as f:
            for satir in csv.DictReader(f):
                for s in AD_SUTUNLARI:
                    if s in satir:
                        adlar.append(satir[s])
    return adlar


def tara(adlar, hedefler):
    """git grep -F ile adları arar. hedefler: [] (çalışma ağacı), ['--cached'] veya commit listesi.
    Dönüş: {(ad, konum)} kümesi; konum 'commit:yol' ya da 'yol'."""
    if not adlar:
        return set()
    with ad_listesi_dosyasi(adlar) as desen:
        r = _git("grep", "-I", "-o", "-F", "-f", desen, *hedefler)
    if r.returncode not in (0, 1):
        raise RuntimeError(r.stderr)
    bulgu = set()
    ad_kumesi = set(adlar)
    for satir in r.stdout.splitlines():
        # biçim: [commit:]yol:eşleşme  (yol ':' içerebilir; eşleşme sondadır)
        for ad in ad_kumesi:
            if satir.endswith(":" + ad):
                bulgu.add((ad, satir[: -len(ad) - 1]))
                break
    return bulgu


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = p.add_mutually_exclusive_group()
    g.add_argument("--aralik", help="commit aralığı, ör. origin/main..HEAD")
    g.add_argument("--tum-gecmis", action="store_true")
    a = p.parse_args(argv)

    kaynaklar = ad_kaynaklari()
    if not kaynaklar:
        print("AD TARAMASI: TARANAMADI: kaynak yok (git dışı, ad sütunlu CSV bulunamadı)")
        return 2
    taranacak, n_zincir, n_kisa, n_sehir = ad_listesi_ayikla(adlari_oku(kaynaklar))
    print(f"Ad kaynakları: {', '.join(kaynaklar)}")
    print(f"Taranan tekil ad: {len(taranacak)} | serbest zincir adı: {n_zincir} | "
          f"{EN_KISA} karakterden kısa (taranmadı): {n_kisa} | "
          f"yalnızca şehir adı (atlandı): {n_sehir}")
    if not taranacak:
        print("AD TARAMASI: TARANAMADI: kaynak yok (kaynak dosyalarda taranacak ad yok)")
        return 2

    if a.tum_gecmis:
        revler = _git("rev-list", "--all").stdout.split()
        kapsam = f"tüm geçmiş ({len(revler)} commit)"
        bulgu = tara(taranacak, revler)
    elif a.aralik:
        revler = _git("rev-list", a.aralik).stdout.split()
        kapsam = f"{a.aralik} ({len(revler)} commit)"
        bulgu = tara(taranacak, revler) if revler else set()
    else:
        kapsam = "çalışma ağacı (izlenen + .gitignore dışı izlenmeyen) + index"
        index = tara(taranacak, ["--cached"])
        bulgu = {(ad, "[index] " + k) for ad, k in index} | {
            (ad, "[çalışma ağacı] " + k) for ad, k in tara(taranacak, ["--untracked"])}

    print(f"Kapsam: {kapsam}")
    if not bulgu:
        print("AD TARAMASI: TEMİZ (bulgu yok)")
        return 0
    print(f"AD TARAMASI: BULGU VAR ({len(bulgu)} ad-konum)")
    for ad, konum in sorted(bulgu, key=lambda t: (t[1], t[0])):
        print(f"  {konum}  <-  {ad}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
