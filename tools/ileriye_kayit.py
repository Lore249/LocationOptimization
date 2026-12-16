"""Faz 5, Adım 5.6, C1: bugünkü sıralamanın değişmez biçimde kaydı (ileriye dönük test için).

Görev: tasks/faz5-geriye-test.md C bölümü madde 1. Test kuralı: tasks/faz5-overture-arsivi.md ve tasks/kararlar-faz5.md karar 42
(geçme ölçütü: yeni kayıtların ilk %10'da olma oranı en az 0,20; ayıklanmış kayıtlarla; yalnızca-nüfus da hesaplanır).

Bu araç HİÇBİR SKORU YENİDEN HESAPLAMAZ ve hiçbir test yapmaz: dosyaları arşive kopyalar, SHA-256 değerlerini ve ilk %10 sınırlarını yazar.
  * Arşiv: data/arsiv/<dönem>/ (git dışı), kaynak yolları aynen yansıtılır. Var olan arşiv dosyasının üzerine YAZILMAZ: içerik farklıysa
    hata, aynıysa geçer. Kopyanın SHA-256 değeri kaynakla karşılaştırılır; uyuşmazsa kopya silinir ve hata verilir.
  * Kayıt: models/ileriye_kayit_<şehir>.json (git'e girer; hücre listesi yoktur). Var olan kayıt dosyası ezilmez.
  * Doğrulama: `--dogrula` kaydı diske karşı denetler (arşiv SHA-256, satır sayısı ve ilk %10 sınırlarının arşivdeki dosyalardan
    yeniden türetilmesi). Kaynak (features/, models/) dosyalarının sonradan değişmesi yalnızca uyarıdır; hakem arşiv kopyası ve
    git'teki kayıttır.

İlk %10 kuralı tasks/faz5-esikler.md ile aynıdır: n_üst = 0,10 * n (kesirli olabilir); sınır skoru = ceil(n_üst)'inci en büyük skor;
sınır skorundaki eşit gruptan (n_üst - kesin üstteki hücre sayısı) / grup boyu kesri sayılır. Kesirler tam (Fraction) hesaplanır.

Şehir parametrelidir; şehre özel sabit yoktur (şehir adı yalnızca dosya adlarına girer).

Kullanım:
  python tools/ileriye_kayit.py --sehir istanbul --donem 2026-12            # arşivle ve kaydı yaz
  python tools/ileriye_kayit.py --sehir istanbul --dogrula                  # kaydı diske karşı denetle
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import pathlib
import re
import shutil
import subprocess
import sys
from fractions import Fraction

import numpy as np
import pyarrow.parquet as pq

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import sehir as sh  # noqa: E402

HAM_OVERTURE = "data/ham/overture"
POI_CEK = "tools/poi_cek.py"
ORAN = Fraction(1, 10)
SKOR_SUTUNU_ENDEKS = "endeks"
SKOR_SUTUNU_YERLESIM = "skor_ana"
SKOR_SUTUNU_TEMEL = "nufus_10dk"
EN_ERKEN_TEST = "2027-06"
TEST_KURALI = {
    "dayanak": "tasks/faz5-overture-arsivi.md (Kullanım kuralı) ve tasks/kararlar-faz5.md karar 42 (kullanıcı onaylı yorum: ayıklanmış kayıtlar)",
    "olcut": "2026-11-18 sürümünde olmayıp yeni sürümde bulunan pozitif kategorili kayıtların, bu kayıttaki sıralamanın ilk %10'unda olma oranı",
    "esik": 0.20,
    "temel_cizgi": "yalnızca-nüfus (nufus_10dk) için de aynı ölçü hesaplanır",
    "ayiklama": "kaynak ekleme ve kimlik değişimi ayıklanır; ayıklanmamış oran yanında gösterilir; ayıklama kuralı testten önce yazılır",
    "sinirlilik": "yeni kayıt yeni açılış demek değildir (kaynak eklenmesi, kimlik değişimi, geç kayıt)",
}


class ArsivHatasi(Exception):
    pass


class ArsivCakismasi(ArsivHatasi):
    """Var olan bir dosyanın üzerine yazılmak istendi (içerik farklı)."""


# ------------------------------------------------------------------ yardımcılar
def sha256_dosya(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


def guvenli_kopyala(kaynak, hedef):
    """Kaynağı hedefe kopyalar; var olan hedefin üzerine yazmaz. 'kopyalandi' ya da 'zaten_ayni' döner."""
    kaynak, hedef = pathlib.Path(kaynak), pathlib.Path(hedef)
    ks = sha256_dosya(kaynak)
    if hedef.exists():
        if sha256_dosya(hedef) == ks:
            return "zaten_ayni"
        raise ArsivCakismasi(f"arşivde farklı içerikli dosya var, üzerine yazılmadı: {hedef.name}")
    hedef.parent.mkdir(parents=True, exist_ok=True)
    geci = hedef.with_name(hedef.name + ".tmp")
    if geci.exists():
        geci.unlink()
    shutil.copyfile(kaynak, geci)
    try:
        if sha256_dosya(geci) != ks:
            raise ArsivHatasi(f"kopyanın SHA-256 değeri kaynakla uyuşmuyor: {hedef.name}")
        os.replace(geci, hedef)
    finally:
        if geci.exists():
            geci.unlink()
    return "kopyalandi"


def ilk_yuzde_ozet(skor, oran=ORAN):
    """İlk %oran sınırı özeti (tasks/faz5-esikler.md kuralı); hücre listesi içermez."""
    s = np.asarray(skor, dtype=float)
    n = int(len(s))
    if n == 0:
        raise ValueError("boş skor")
    if np.isnan(s).any():
        raise ValueError("skorda NaN var")
    n_ust = Fraction(oran) * n
    kcut = max(1, math.ceil(n_ust))
    sinir = float(np.sort(s)[::-1][kcut - 1])
    kesin = int((s > sinir).sum())
    grup = int((s == sinir).sum())
    kesir = (n_ust - kesin) / grup
    return {
        "n": n,
        "ilk10_kesirli": float(n_ust),
        "ilk10_hucre_sayisi": int(kcut),
        "kesin_ustte": kesin,
        "sinir_skoru": sinir,
        "sinir_grup_boyu": grup,
        "sinir_kesri": f"{kesir.numerator}/{kesir.denominator}",
        "sinir_kesri_ondalik": float(kesir),
    }


def _fold(m):
    tablo = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g", "ü": "u", "Ü": "u", "ö": "o", "Ö": "o",
                           "ç": "c", "Ç": "c"})
    return m.translate(tablo).lower()


def kunye_surumleri(metin, sehir):
    """data/KUNYE.md tablolarından WorldPop, Overture ve VIIRS sürüm hücrelerini okur (arşiv satırları atlanır).
    Overture için önce şehre özel satır, yoksa şehirsiz Faz 1 satırı seçilir."""
    satirlar = []
    for l in metin.splitlines():
        if l.startswith("|"):
            h = [x.strip() for x in l.strip().strip("|").split("|")]
            if len(h) >= 2:
                satirlar.append(h)
    bul = {}
    for h in satirlar:
        ad = h[0]
        if ad.startswith("WorldPop Global2") and "worldpop" not in bul:
            bul["worldpop"] = h[1]
        elif ad.startswith("NOAA/EOG VIIRS") and "viirs" not in bul:
            bul["viirs"] = h[1]
    ov_sehir, ov_genel = None, None
    for h in satirlar:
        ad = h[0]
        if not ad.startswith("Overture Maps Places") or "arsiv" in _fold(ad):
            continue
        if _fold(sehir) in _fold(ad):
            ov_sehir = ov_sehir or h[1]
        elif "," not in ad:
            ov_genel = ov_genel or h[1]
    ov = ov_sehir or ov_genel
    if ov:
        bul["overture"] = ov
    eksik = [k for k in ("worldpop", "overture", "viirs") if k not in bul]
    if eksik:
        raise ArsivHatasi(f"data/KUNYE.md içinde sürüm satırı bulunamadı: {', '.join(eksik)}")
    return {k: bul[k] for k in ("overture", "worldpop", "viirs")}


def _git(kok, *a):
    return subprocess.run(["git", *a], cwd=kok, capture_output=True, text=True, timeout=60)


def _git_head(kok):
    r = _git(kok, "rev-parse", "HEAD")
    if r.returncode != 0:
        raise ArsivHatasi("git HEAD okunamadı")
    return r.stdout.strip()


def _git_kaynak_durumu(kok, yollar):
    """Kaynakların git durumu: izlenen ve değişmemiş sayısı, izlenen ama değişmiş olanlar, git dışı olanlar. Git yoksa None."""
    try:
        r = _git(kok, "ls-files", "--", *yollar)
        if r.returncode != 0:
            return None
        izlenen = set(r.stdout.split())
        degismis = []
        if izlenen:
            st = _git(kok, "status", "--porcelain", "--", *sorted(izlenen))
            if st.returncode != 0:
                return None
            degismis = sorted(l[3:].strip() for l in st.stdout.splitlines() if l.strip())
        return {"izlenen_degismemis": len(izlenen) - len(degismis), "izlenen_degismis": degismis,
                "git_disi": sorted(y for y in yollar if y not in izlenen)}
    except (OSError, subprocess.SubprocessError):
        return None


def _git_kod_durumu(kok, yol):
    """(HEAD ile aynı mı, HEAD'deki blob'un SHA-256 değeri). Çalışma kopyası satır sonu dönüşümü (CRLF) nedeniyle blob'dan farklı
    baytlara sahip olabilir; bu yüzden karşılaştırma `git diff` ile yapılır. Git yoksa ya da dosya izlenmiyorsa (None, None)."""
    try:
        r = subprocess.run(["git", "show", f"HEAD:{yol}"], cwd=kok, capture_output=True, timeout=60)
        if r.returncode != 0:
            return None, None
        d = _git(kok, "diff", "--quiet", "HEAD", "--", yol)
        return d.returncode == 0, hashlib.sha256(r.stdout).hexdigest()
    except (OSError, subprocess.SubprocessError):
        return None, None


def _satir_sayisi(yol):
    if str(yol).endswith(".parquet"):
        return int(pq.ParquetFile(yol).metadata.num_rows)
    return None


def _kolon(yol, sutun):
    return pq.read_table(yol, columns=["h3", sutun]).to_pandas()


def _kaynak_plani(kok, sehir, overture_surumu):
    """(göreli yol, rol, skor_sutunu) listesi. overture_surumu: endeksin dayandığı Overture sürümü (KUNYE; dosya adları buradan)."""
    f = kok / "features"
    endeksler = sorted(p.name for p in f.glob(f"endeks_{sehir}_*.parquet"))
    profiller = sorted(p.name for p in (kok / "models" / "profiller").glob("*.json"))
    if not endeksler:
        raise ArsivHatasi(f"features/endeks_{sehir}_*.parquet bulunamadı")
    if not profiller:
        raise ArsivHatasi("models/profiller/*.json bulunamadı")
    plan = [(f"features/{e}", "endeks", SKOR_SUTUNU_ENDEKS) for e in endeksler]
    plan.append((f"features/yerlesim_{sehir}_market.parquet", "yerlesim", SKOR_SUTUNU_YERLESIM))
    plan.append((f"features/h3_ozellikler_{sehir}.parquet", "temel_cizgi_girdisi", SKOR_SUTUNU_TEMEL))
    plan += [(f"models/profiller/{p}", "profil", None) for p in profiller]
    plan.append((f"{HAM_OVERTURE}/{sh.places_dosya_adi(sehir, overture_surumu)}", "overture_poi", None))
    plan.append((f"{HAM_OVERTURE}/{sh.marketler_dosya_adi(sehir, overture_surumu)}", "overture_poi", None))
    eksik = [y for y, _, _ in plan if not (kok / y).is_file()]
    if not (kok / POI_CEK).is_file():
        eksik.append(POI_CEK)
    if eksik:
        raise ArsivHatasi(f"kaynak dosya yok: {', '.join(eksik)}")
    return plan


def _skorlari_ozetle(kok, plan):
    """Her skor için ilk %10 özeti. Aday kümesi endeks dosyalarının h3 kümesidir (hepsi aynı olmalı)."""
    adaylar = None
    skorlar = []
    for yol, rol, sutun in plan:
        if rol != "endeks":
            continue
        d = _kolon(kok / yol, sutun)
        if d["h3"].duplicated().any():
            raise ArsivHatasi(f"yinelenen h3: {yol}")
        k = set(d["h3"])
        if adaylar is None:
            adaylar = k
        elif k != adaylar:
            raise ArsivHatasi(f"endeks dosyalarının aday kümeleri farklı: {yol}")
        skorlar.append({"ad": pathlib.PurePosixPath(yol).stem, "dosya": yol, "skor_sutunu": sutun, "rol": "ana",
                        "ilk10": ilk_yuzde_ozet(d[sutun].to_numpy())})
    for yol, rol, sutun in plan:
        if rol != "yerlesim":
            continue
        d = _kolon(kok / yol, sutun)
        if set(d["h3"]) != adaylar:
            raise ArsivHatasi(f"yerleşim dosyasının aday kümesi endeksle aynı değil: {yol}")
        skorlar.append({"ad": pathlib.PurePosixPath(yol).stem, "dosya": yol, "skor_sutunu": sutun, "rol": "bilgi",
                        "ilk10": ilk_yuzde_ozet(d[sutun].to_numpy())})
    temel = None
    for yol, rol, sutun in plan:
        if rol != "temel_cizgi_girdisi":
            continue
        d = _kolon(kok / yol, sutun)
        if d["h3"].duplicated().any():
            raise ArsivHatasi(f"yinelenen h3: {yol}")
        d = d[d["h3"].isin(adaylar)]
        if len(d) != len(adaylar):
            raise ArsivHatasi(f"temel çizgi dosyasında aday hücreler eksik: {yol}")
        temel = {"ad": sutun, "dosya": yol, "skor_sutunu": sutun, "rol": "temel_cizgi",
                 "ilk10": ilk_yuzde_ozet(d[sutun].to_numpy())}
    return len(adaylar), skorlar, temel


def kayit_yolu(kok, sehir):
    return pathlib.Path(kok) / "models" / f"ileriye_kayit_{sehir}.json"


# ------------------------------------------------------------------ kaydet
def kaydet(sehir, donem, kok=KOK, commit=None, kayit_tarihi=None):
    kok = pathlib.Path(kok)
    if not re.fullmatch(r"\d{4}-\d{2}", donem):
        raise ArsivHatasi("dönem YYYY-AA biçiminde olmalı")
    ky = kayit_yolu(kok, sehir)
    if ky.exists():
        raise ArsivCakismasi("kayıt dosyası zaten var; ezilmez")
    kunye = kunye_surumleri((kok / "data" / "KUNYE.md").read_text(encoding="utf-8"), sehir)
    m = re.match(r"\d{4}-\d{2}-\d{2}(\.\d+)?", kunye["overture"])
    if not m:
        raise ArsivHatasi("KUNYE Overture sürümü okunamadı")
    plan = _kaynak_plani(kok, sehir, m.group(0))
    n_aday, skorlar, temel = _skorlari_ozetle(kok, plan)
    arsiv = kok / "data" / "arsiv" / donem
    # önce çakışma denetimi: hiçbir dosya yazılmadan bütün hedefler gözden geçirilir
    ozetler = {}
    for yol, _, _ in plan:
        ozetler[yol] = sha256_dosya(kok / yol)
        hedef = arsiv / yol
        if hedef.exists() and sha256_dosya(hedef) != ozetler[yol]:
            raise ArsivCakismasi(f"arşivde farklı içerikli dosya var, üzerine yazılmadı: {yol}")
    git_durumu, kod_head_ayni, kod_blob = None, None, None
    if commit is None:
        git_durumu = _git_kaynak_durumu(kok, [y for y, _, _ in plan] + [POI_CEK])
        kod_head_ayni, kod_blob = _git_kod_durumu(kok, POI_CEK)
        commit = _git_head(kok)
    for yol, _, _ in plan:
        guvenli_kopyala(kok / yol, arsiv / yol)
    dosyalar = [{"yol": y, "rol": r, "sha256": ozetler[y], "satir_sayisi": _satir_sayisi(kok / y)} for y, r, _ in plan]
    kayit = {
        "surum": 1,
        "sehir": sehir,
        "kayit_tarihi": kayit_tarihi or datetime.date.today().isoformat(),
        "commit": commit,
        "commit_notu": "kayıt yazılırken HEAD; kaydın kendisi bu commit'ten sonra eklenir",
        "kaynaklar_git_durumu": git_durumu,
        "arsiv_dizini": f"data/arsiv/{donem}",
        "en_erken_test_tarihi": EN_ERKEN_TEST,
        "test_kurali": TEST_KURALI,
        "veri_surumleri": kunye,
        "aday_hucre_sayisi": n_aday,
        "ilk10_kurali": "tasks/faz5-esikler.md: n_ust = 0,10*n; sınır skorundaki eşit gruptan (n_ust - kesin_ustte)/grup_boyu kesri sayılır",
        "dosyalar": dosyalar,
        "skorlar": skorlar,
        "temel_cizgi": temel,
        "pozitif_yeniden_uretim": {
            "aciklama": "Pozitif kategoriler profillerden; market için üç biçim ayrımı (FORMAT_ESLEME) ve mağaza dışı ad süzgeci (market_sureci) kod olarak tools/poi_cek.py içindedir",
            "kod": POI_CEK, "semboller": ["FORMAT_ESLEME", "market_sureci"], "kod_sha256": sha256_dosya(kok / POI_CEK), "kod_git_blob_sha256": kod_blob, "kod_commit": commit,
            "kod_head_ile_ayni": kod_head_ayni,
            "kod_sha256_notu": "kod_sha256 çalışma kopyasının baytlarıdır (Windows'ta CRLF olabilir); kod_git_blob_sha256 git'teki (LF) sürümün SHA-256 değeridir",
            "overture_poi_dosyalari": [d["yol"] for d in dosyalar if d["rol"] == "overture_poi"],
            "overture_poi_notu": "2026-11-18 sürümü Overture'dan yaklaşık 60 gün sonra yeniden indirilemeyebilir; tek kopya yereldedir (arşivde ve data/ham/ altında)"},
        "acik_konular": [
            "(a) ticari ofis ve yazılım ofisinde gelecekteki testte tanım 1 mi tanım 2 mi (karar 34) geçerli: testten önce kullanıcı kararı",
            "(b) aday hücre dışına düşen yeni kayıtların paydaya girip girmeyeceği: testten önce kullanıcı kararı",
            "(c) aday kümesi endeks dosyalarından alınır (aday_hucre_sayisi); h3_ozellikler dosyasındaki aday sütunu farklı bir kümedir"],
        "uyari": "Sıralama göreli ilgili-insan endeksidir; ciro veya yaya sayısı değildir. Kayıt endeksin doğru olduğunu göstermez.",
    }
    ky.write_text(json.dumps(kayit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return kayit


# ------------------------------------------------------------------ doğrula
def dogrula(sehir, kok=KOK):
    kok = pathlib.Path(kok)
    ky = kayit_yolu(kok, sehir)
    if not ky.is_file():
        raise ArsivHatasi("kayıt dosyası yok")
    k = json.loads(ky.read_text(encoding="utf-8"))
    arsiv = kok / k["arsiv_dizini"]
    sorunlar, uyarilar = [], []
    for d in k["dosyalar"]:
        a = arsiv / d["yol"]
        if not a.is_file():
            sorunlar.append(f"arşivde dosya yok: {d['yol']}")
        elif sha256_dosya(a) != d["sha256"]:
            sorunlar.append(f"arşiv SHA-256 kayıtla uyuşmuyor: {d['yol']}")
        elif d["satir_sayisi"] is not None and _satir_sayisi(a) != d["satir_sayisi"]:
            sorunlar.append(f"arşiv satır sayısı kayıtla uyuşmuyor: {d['yol']}")
        c = kok / d["yol"]
        if not c.is_file():
            uyarilar.append(f"kaynak dosya artık yok: {d['yol']}")
        elif sha256_dosya(c) != d["sha256"]:
            uyarilar.append(f"kaynak dosya kayıttan sonra değişmiş (arşiv kopyası hakem): {d['yol']}")
    pe = k.get("pozitif_yeniden_uretim")
    if pe:
        kod = kok / pe["kod"]
        if not kod.is_file():
            uyarilar.append(f"pozitif üretim kodu artık yok: {pe['kod']}")
        elif sha256_dosya(kod) != pe["kod_sha256"]:
            uyarilar.append(f"pozitif üretim kodu kayıttan sonra değişmiş (git'te commit {pe['kod_commit'][:7]} sürümü hakem): {pe['kod']}")
    if not sorunlar:   # sınırlar yalnızca arşiv sağlamsa arşivden yeniden türetilir
        sut = {s["dosya"]: s["skor_sutunu"] for s in k["skorlar"] + [k["temel_cizgi"]]}
        ar_plan = [(d["yol"], d["rol"], sut.get(d["yol"])) for d in k["dosyalar"]]
        try:
            n, skorlar, temel = _skorlari_ozetle(arsiv, ar_plan)
        except ArsivHatasi as e:
            sorunlar.append(f"arşivden yeniden türetme başarısız: {e}")
        else:
            if n != k["aday_hucre_sayisi"]:
                sorunlar.append("aday hücre sayısı kayıtla uyuşmuyor")
            kayitli = {s["dosya"]: s["ilk10"] for s in k["skorlar"]}
            for s in skorlar:
                if kayitli.get(s["dosya"]) != s["ilk10"]:
                    sorunlar.append(f"ilk10 özeti kayıtla uyuşmuyor: {s['dosya']}")
            if temel["ilk10"] != k["temel_cizgi"]["ilk10"]:
                sorunlar.append("ilk10 özeti kayıtla uyuşmuyor: temel çizgi")
    return {"tamam": not sorunlar, "sorunlar": sorunlar, "kaynak_uyarilari": uyarilar,
            "kontrol_edilen_dosya": len(k["dosyalar"]), "kayit_commit": k["commit"]}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sehir", required=True)
    ap.add_argument("--donem", default=None, help="YYYY-AA (arşiv alt dizini); kayıt için zorunlu")
    ap.add_argument("--dogrula", action="store_true", help="kaydı diske karşı denetle (dosya yazmaz)")
    ap.add_argument("--kok", default=str(KOK), help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        if a.dogrula:
            r = dogrula(a.sehir, kok=a.kok)
            print(f"kontrol edilen dosya: {r['kontrol_edilen_dosya']}; kayıt commit: {r['kayit_commit']}")
            for u in r["kaynak_uyarilari"]:
                print("UYARI:", u)
            for s in r["sorunlar"]:
                print("SORUN:", s)
            print("DOĞRULAMA:", "TAMAM" if r["tamam"] else "BAŞARISIZ")
            return 0 if r["tamam"] else 1
        if not a.donem:
            ap.error("--donem gerekli")
        k = kaydet(a.sehir, a.donem, kok=a.kok)
        print(f"kaydedildi: {len(k['dosyalar'])} dosya; aday hücre: {k['aday_hucre_sayisi']}; commit: {k['commit']}")
        for s in k["skorlar"] + [k["temel_cizgi"]]:
            o = s["ilk10"]
            print(f"  {s['ad']:48s} {s['rol']:11s} ilk10={o['ilk10_hucre_sayisi']} sınır={o['sinir_skoru']} "
                  f"grup={o['sinir_grup_boyu']} kesir={o['sinir_kesri']}")
        return 0
    except ArsivHatasi as e:
        print("HATA:", e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
