"""Rapor taslagindaki her sayiyi reports/ ve features/ cikti dosyalarinda arar.

Kurallar (ayrintisi --help ve reports/hesaplama-rapor-araci.md):
  1. Taslakta Turkce bicim kesin: "19.405" (nokta + tam 3 rakam) = binlik, "0,914" = ondalik.
     Taslakta Ingilizce ondalik nokta ("0.914") "bicim uyarisi" verir, yine 0.914 olarak aranir.
  2. Ondalikli yazilan sayida kaynak deger yazili hane sayisina gore yuvarlanir (yari yukari).
     Ondaliksiz yazilan sayi kaynak degerle TAM esit olmalidir.
  3. Yuzde: %17,8 hem 17.8 hem 0.178 olarak aranir.
  4. Tanimlayicilar (tarih, H3 res N, harf+rakam kodlari) kelime sinirli metin olarak aranir.
  5. Hicbir rakam dizisi raporsuz kaybolmaz: sayisal / tanimlayici / belirsiz / atlanan.
  6. Bolum bazinda kaynak: baslik altina <!-- kaynak: yol1; yol2 --> yorumu.
Taslagin kendisi kaynak sayilmaz; taslak dosyasi asla yazilmaz.
"""
import argparse
import fnmatch
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

KOK = Path(__file__).resolve().parent.parent
VARSAYILAN_TASLAK = KOK / "reports" / "rapor-taslak.md"
VARSAYILAN_KAYNAKLAR = [KOK / "reports", KOK / "features"]
UZANTILAR = {".csv", ".json", ".md"}

# Varsayilan kaynak kumesinden (kaynak yorumu yokken) haric tutulanlar; kok'e gore, '/' ayiricili.
HARIC_VARSAYILAN = [
    "reports/siralama_h3.csv",
    "reports/degerlendirme-*.md",
    "reports/uzman-anahtar.md",
    "reports/uzman-paketi/*",
    "reports/hesaplama-rapor-araci.md",
]
# YASAK LISTE (tek sabit): hicbir durumda kaynak olamaz. Acik verilirse hata (kod 3),
# dizin acilirken sessizce disarida birakilir.
#  - .gitignore'un yok saydigi tum yollar (desenler okunur; git cagrilmaz)
#  - adinda su parcalardan biri gecen her dosya (kor degerlendirme)
#  - data/firma/ ve data/ham/ altindaki her sey (yalnizca yol kontrolu, icerik okunmaz)
YASAK_AD_PARCALARI = ("uzman-anahtar", "uzman-secim", "uzman-sizinti", "uzman-duzeltme2-tani")
YASAK_YOLLAR = ("data/firma", "data/ham")

_TR = "çğıöşüÇĞİÖŞÜ"
TANIMLAYICI_DESENLERI = [
    ("tarih", r"(?<!\w)\d{4}-\d{2}-\d{2}(?!\w)"),
    ("h3_cozunurluk", r"(?<!\w)H3\s+res(?:olution)?\s*\d+(?!\w)"),
    ("harfli_kod_surum", r"(?<!\w)[A-Za-z]+\d+(?:\.\d+)*[A-Za-z0-9]*(?!\w)"),
]
_TANIM_RE = [(ad, re.compile(d)) for ad, d in TANIMLAYICI_DESENLERI]
# belirsiz desenler (tanimlayicidan ONCE uygulanir)
_BELIRSIZ_TR_RE = re.compile(rf"(?<!\w)(?=\w*[{_TR}])(?=\w*\d)\w+(?:[.,]\d+)*")
_BELIRSIZ_VIRGUL_RE = re.compile(r"(?<!\w)[A-Za-z]+\d+,\d+(?:[.,]\d+)*")

_KAYNAK_YORUM_RE = re.compile(r"<!--\s*kaynak:\s*(.*?)\s*-->", re.I)
_BASLIK_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
_URL_RE = re.compile(r"https?://\S+")
_LISTE_RE = re.compile(r"^(\s*(?:#+\s*)?\d+(?:\.\d+)*[.)])(?=\s)")
_SAYI_RE = re.compile(
    r"(?P<eksi>(?<![\w.,])[-−])?(?P<on>%)?(?<![\w.,])(?P<g>\d+(?:[.,]\d+)*)(?P<son>\s?%)?")
_KALAN_RE = re.compile(r"\d+(?:[.,]\d+)*")
_KAYNAK_SAYI_MD = re.compile(r"(?<![\w.,])[-−]?\d+(?:[.,]\d+)*")
_KAYNAK_SAYI_EN = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")

_TR_BINLIK = re.compile(r"^[1-9]\d{0,2}(?:\.\d{3})+$")
_TR_BINLIK_ONDALIK = re.compile(r"^[1-9]\d{0,2}(?:\.\d{3})+,\d+$")


class KaynakHatasi(Exception):
    """Kaynak yolu / argüman hatasi (cikis kodu 3)."""


def _rakam(s):
    return len(re.findall(r"\d+", s))


def _dec(s):
    try:
        d = Decimal(s)
    except (InvalidOperation, ValueError):
        return None
    if not d.is_finite() or d.adjusted() > 30 or d.adjusted() < -30:
        return None
    return d


# ---------------------------------------------------------------- sayi okuma

def oku_taslak_sayisi(govde):
    """Taslak (Turkce kesin) okuma: (Decimal, hane, bicim_uyarisi_mi) ya da None (belirsiz)."""
    if govde.isdigit():
        return Decimal(govde), 0, False
    if re.fullmatch(r"\d+,\d+", govde):
        tam, ond = govde.split(",")
        return Decimal(f"{tam}.{ond}"), len(ond), False
    if _TR_BINLIK.match(govde):
        return Decimal(govde.replace(".", "")), 0, False
    if _TR_BINLIK_ONDALIK.match(govde):
        t, o = govde.replace(".", "").split(",")
        return Decimal(f"{t}.{o}"), len(o), False
    if re.fullmatch(r"\d+\.\d+", govde):
        tam, ond = govde.split(".")
        return Decimal(f"{tam}.{ond}"), len(ond), True
    return None


def adaylar(govde):
    """Kaynak (MD) tarafi: Turkce ve Ingilizce yorumlarin hepsi; (Decimal, hane) listesi."""
    sonuc = []

    def ekle(tam, ond):
        d = _dec(tam + ("." + ond if ond else ""))
        if d is not None and (d, len(ond)) not in sonuc:
            sonuc.append((d, len(ond)))

    ay = re.findall(r"[.,]", govde)
    if not ay:
        ekle(govde, "")
        return sonuc
    p = re.split(r"[.,]", govde)
    if len(set(ay)) == 1 and len(ay) > 1:
        if all(len(x) == 3 for x in p[1:]) and 1 <= len(p[0]) <= 3 and p[0] != "0":
            ekle("".join(p), "")
        return sonuc
    if len(set(ay)) == 1:
        ekle(p[0], p[1])
        if len(p[1]) == 3 and p[0] != "0" and len(p[0]) <= 3:
            ekle(p[0] + p[1], "")
        return sonuc
    ekle("".join(p[:-1]), p[-1])
    return sonuc


# ---------------------------------------------------------------- taslak cozumleme

def _baglam(satir, bas, son, pay=30):
    return satir[max(0, bas - pay):min(len(satir), son + pay)].strip()


def taslak_cozumle(metin):
    """Taslagi cozer. Dondurur: ogeler listesi ve frame listesi."""
    satirlar = metin.splitlines()
    frameler = []   # {"seviye","baslik","satir","kaynak","ust"}
    yigin = []
    satir_frame = []
    for no, s in enumerate(satirlar, 1):
        m = _BASLIK_RE.match(s)
        if m:
            sev = len(m.group(1))
            while yigin and frameler[yigin[-1]]["seviye"] >= sev:
                yigin.pop()
            frameler.append({"seviye": sev, "baslik": m.group(2), "satir": no, "kaynak": None,
                             "ust": yigin[-1] if yigin else None})
            yigin.append(len(frameler) - 1)
        elif not yigin and _KAYNAK_YORUM_RE.search(s):
            frameler.append({"seviye": 0, "baslik": "(basliksiz)", "satir": no, "kaynak": None, "ust": None})
            yigin.append(len(frameler) - 1)
        if not yigin and frameler == []:
            satir_frame.append(None)
        else:
            satir_frame.append(yigin[-1] if yigin else None)
        ym = _KAYNAK_YORUM_RE.search(s)
        if ym and yigin:
            yollar = [x.strip() for x in ym.group(1).split(";") if x.strip()]
            fr = frameler[yigin[-1]]
            fr["kaynak"] = (fr["kaynak"] or []) + yollar

    ogeler = []
    for no, orijinal in enumerate(satirlar, 1):
        fi = satir_frame[no - 1]
        w = orijinal
        atlanan = 0

        def mask(rx, kayit=None, _no=no, _o=orijinal):
            nonlocal w, atlanan

            def f(mm):
                nonlocal atlanan
                if kayit is None:
                    atlanan += _rakam(mm.group())
                else:
                    kayit(mm)
                return " " * len(mm.group())
            w = rx.sub(f, w)

        mask(_KAYNAK_YORUM_RE)
        mask(_URL_RE)
        lm = _LISTE_RE.match(w)
        if lm:
            atlanan += _rakam(lm.group(1))
            w = " " * len(lm.group(1)) + w[lm.end(1):]

        def oge(tur, mm, **ek):
            ogeler.append({"tur": tur, "satir": no, "metin": mm.group().strip(),
                           "baglam": _baglam(orijinal, mm.start(), mm.end()), "frame": fi, **ek})

        for ad, rx in _TANIM_RE[:2]:
            mask(rx, lambda mm, ad=ad: oge("tanimlayici", mm, desen=ad))
        mask(_BELIRSIZ_TR_RE, lambda mm: oge("belirsiz", mm, neden="Turkce harfe bitisik rakam"))
        mask(_BELIRSIZ_VIRGUL_RE, lambda mm: oge("belirsiz", mm, neden="harf+sayi birlesik, virgullu"))
        ad, rx = _TANIM_RE[2]
        mask(rx, lambda mm: oge("tanimlayici", mm, desen=ad))

        for mm in list(_SAYI_RE.finditer(w)):
            g = mm.group("g")
            sonraki = w[mm.end():mm.end() + 1]
            yuzde = bool(mm.group("on") or mm.group("son"))
            okunan = oku_taslak_sayisi(g)
            if sonraki and (sonraki.isalpha() or sonraki == "_"):
                tm = re.compile(r"\w+(?:[.,]\w+)*").match(orijinal, mm.start("g"))
                bit = tm.end() if tm else mm.end()
                ogeler.append({"tur": "belirsiz", "satir": no, "metin": orijinal[mm.start():bit].strip(),
                               "baglam": _baglam(orijinal, mm.start(), bit), "frame": fi,
                               "neden": "harfe bitisik rakam"})
                w = w[:mm.start()] + " " * (bit - mm.start()) + w[bit:]
                continue
            elif okunan is None:
                oge("belirsiz", mm, neden="ayirici duzeni Turkce kurala uymuyor")
            else:
                d, hane, uyari = okunan
                if mm.group("eksi"):
                    d = -d
                oge("sayisal", mm, deger=d, hane=hane, yuzde=yuzde, bicim_uyarisi=uyari)
            w = w[:mm.start()] + " " * (mm.end() - mm.start()) + w[mm.end():]
        for mm in list(_KALAN_RE.finditer(w)):
            oge("belirsiz", mm, neden="cozumlenemeyen rakam dizisi")
        ogeler.append({"tur": "atlanan", "satir": no, "rakam": atlanan, "frame": fi})
    return ogeler, frameler


def _etkin_kaynak(frameler, fi):
    while fi is not None:
        if frameler[fi]["kaynak"] is not None:
            return tuple(frameler[fi]["kaynak"])
        fi = frameler[fi]["ust"]
    return None


# ---------------------------------------------------------------- kaynak dosyalari

def _goreli(p, kok):
    try:
        return Path(p).resolve().relative_to(Path(kok).resolve()).as_posix()
    except ValueError:
        return None


_GITIGNORE_ONBELLEK = {}


def gitignore_desenleri(kok):
    anahtar = str(Path(kok).resolve())
    if anahtar not in _GITIGNORE_ONBELLEK:
        desenler = []
        gi = Path(kok) / ".gitignore"
        try:
            satirlar = gi.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            satirlar = []
        for ln in satirlar:
            ln = ln.strip()
            if ln and not ln.startswith("#") and not ln.startswith("!"):
                desenler.append(ln)
        _GITIGNORE_ONBELLEK[anahtar] = desenler
    return _GITIGNORE_ONBELLEK[anahtar]


def _gitignore_mi(rel, kok):
    parcalar = rel.split("/")
    for d in gitignore_desenleri(kok):
        d = d.rstrip("/")
        if not d:
            continue
        if "/" in d:
            d = d.lstrip("/")
            for i in range(1, len(parcalar) + 1):
                if fnmatch.fnmatch("/".join(parcalar[:i]), d):
                    return True
        elif any(fnmatch.fnmatch(x, d) for x in parcalar):
            return True
    return False


def yasak_mi(p, kok):
    """Yasak liste kontrolu (yalnizca yol; icerik okunmaz)."""
    ad = Path(p).name.lower()
    if any(x in ad for x in YASAK_AD_PARCALARI):
        return True
    g = _goreli(p, kok)
    if g is None:
        return False
    if any(g == y or g.startswith(y + "/") for y in YASAK_YOLLAR):
        return True
    return _gitignore_mi(g, kok)


def _haric_mi(p, kok):
    g = _goreli(p, kok)
    return g is not None and any(fnmatch.fnmatch(g, k) for k in HARIC_VARSAYILAN)


def _dosyalar_dizin(yol, taslak_r, kok):
    yol = Path(yol)
    if yol.is_dir():
        adaylar_ = sorted(p for p in yol.rglob("*") if p.is_file() and p.suffix.lower() in UZANTILAR)
    elif yol.is_file() and yol.suffix.lower() in UZANTILAR:
        adaylar_ = [yol]
    else:
        adaylar_ = []
    return [p for p in adaylar_ if p.resolve() != taslak_r and not yasak_mi(p, kok)]


def varsayilan_dosyalar(kaynaklar, taslak, kok, acik_verildi):
    taslak_r = Path(taslak).resolve()
    sonuc = []
    for k in kaynaklar:
        k = Path(k)
        if not k.exists():
            if acik_verildi:
                raise KaynakHatasi(f"Kaynak bulunamadi: {k}")
            continue
        if yasak_mi(k, kok):
            raise KaynakHatasi(f"Kaynak yasak listede (gitignore/kor degerlendirme/data/firma/data/ham): {k}")
        for p in _dosyalar_dizin(k, taslak_r, kok):
            if not _haric_mi(p, kok) and p not in sonuc:
                sonuc.append(p)
    return sonuc


def yorum_dosyalari(yollar, taslak, kok, acik_haric=None):
    """Yorum yollarini dosyalara acar. Yasak: acik verilirse hata, dizinde sessizce disarida.
    Haric: dizinde disarida; acik dosya verilirse kabul edilir ve acik_haric listesine yazilir."""
    taslak_r = Path(taslak).resolve()
    sonuc = []
    for y in yollar:
        p = Path(y)
        p = (p if p.is_absolute() else Path(kok) / p)
        if yasak_mi(p, kok):
            raise KaynakHatasi(f"Kaynak yasak listede (gitignore/kor degerlendirme/data/firma/data/ham): {y}")
        if _goreli(p, kok) is None:
            raise KaynakHatasi(f"Kaynak proje klasoru disinda: {y}")
        if not p.exists():
            raise KaynakHatasi(f"Kaynak bulunamadi: {y}")
        if p.is_file() and p.suffix.lower() not in UZANTILAR:
            raise KaynakHatasi(f"Desteklenmeyen kaynak uzantisi (csv/json/md): {y}")
        if p.is_file():
            if _haric_mi(p, kok) and acik_haric is not None and _goreli(p, kok) not in acik_haric:
                acik_haric.append(_goreli(p, kok))
            if p.resolve() != taslak_r and p not in sonuc:
                sonuc.append(p)
        else:
            for f in _dosyalar_dizin(p, taslak_r, kok):
                if not _haric_mi(f, kok) and f not in sonuc:
                    sonuc.append(f)
    return sonuc


class Kaynak:
    """Tek dosyanin sayi kumesi ve normalize metni."""

    def __init__(self, yol):
        self.yol = Path(yol)
        self.atlanan = 0
        self.degerler = set()
        self.okunamadi = False
        try:
            t = self.yol.read_text(encoding="utf-8", errors="replace")
        except OSError:
            self.okunamadi = True
            t = ""
        self.metin = re.sub(r"\s+", " ", t).lower()
        if self.yol.suffix.lower() == ".md":
            for mm in _KAYNAK_SAYI_MD.finditer(t):
                g = mm.group()
                eksi = g[0] in "-−"
                for d, _ in adaylar(g.lstrip("-−")):
                    self.degerler.add(-d if eksi else d)
        else:
            for mm in _KAYNAK_SAYI_EN.finditer(t):
                d = _dec(mm.group())
                if d is None:
                    self.atlanan += 1
                else:
                    self.degerler.add(d)
        self._onb = {}

    def _yuv(self, hane):
        if hane not in self._onb:
            q = Decimal(1).scaleb(-hane)
            kume = set()
            for d in self.degerler:
                try:
                    kume.add(d.quantize(q, rounding=ROUND_HALF_UP))
                except InvalidOperation:
                    self.atlanan += 1
            self._onb[hane] = kume
        return self._onb[hane]

    def var(self, deger, hane):
        try:
            if hane == 0 and deger == deger.to_integral_value():
                return deger in self.degerler
            return deger.quantize(Decimal(1).scaleb(-hane), rounding=ROUND_HALF_UP) in self._yuv(hane)
        except InvalidOperation:
            return False

    def tanimlayici_var(self, metin):
        hedef = re.sub(r"\s+", " ", metin).lower()
        return re.search(r"(?<!\w)" + re.escape(hedef) + r"(?!\w|[.,]\d)", self.metin) is not None


def sayi_eslesir(oge, kaynak):
    d, h = oge["deger"], oge["hane"]
    if h == 0:
        if d in kaynak.degerler:
            return True
    elif kaynak.var(d, h):
        return True
    if oge["yuzde"] and kaynak.var(d / 100, h + 2):
        return True
    return False


# ---------------------------------------------------------------- ana kontrol

def kontrol(taslak, kaynaklar=None, kok=None):
    kok = Path(kok) if kok else KOK
    taslak = Path(taslak)
    ogeler, frameler = taslak_cozumle(taslak.read_text(encoding="utf-8"))
    acik = kaynaklar is not None
    varsayilan = varsayilan_dosyalar(kaynaklar if acik else [kok / "reports", kok / "features"],
                                     taslak, kok, acik)
    onbellek = {}

    def yukle(p):
        if p not in onbellek:
            onbellek[p] = Kaynak(p)
        return onbellek[p]

    spec_dosya = {}
    acik_haric = []

    def dosyalar_icin(fi):
        spec = _etkin_kaynak(frameler, fi)
        if spec not in spec_dosya:
            spec_dosya[spec] = varsayilan if spec is None else yorum_dosyalari(spec, taslak, kok, acik_haric)
        return spec, spec_dosya[spec]

    # tum yorum kaynaklarini baslangicta dogrula (hata erken)
    for fi in range(len(frameler)):
        if frameler[fi]["kaynak"] is not None:
            dosyalar_icin(fi)

    def etiket(p):
        return _goreli(p, kok) or str(p)

    eslesenler, eslesmeyen, tanim, belirsiz, bicim = [], [], [], [], []
    kaynaksiz = {}
    k = {"sayisal": 0, "tanimlayici": 0, "belirsiz": 0, "atlanan": 0}
    sayisal_toplam = eslesen = 0
    for o in ogeler:
        tur = o["tur"]
        if tur == "atlanan":
            k["atlanan"] += o["rakam"]
            continue
        k[tur] += _rakam(o["metin"])
        if tur == "belirsiz":
            belirsiz.append({"satir": o["satir"], "metin": o["metin"], "neden": o["neden"], "baglam": o["baglam"]})
            continue
        spec, dosyalar = dosyalar_icin(o["frame"])
        if spec is None:
            fi = o["frame"]
            kaynaksiz.setdefault(fi, (frameler[fi]["baslik"] if fi is not None else "(basliksiz)",
                                      frameler[fi]["satir"] if fi is not None else 1))
        bolum = frameler[o["frame"]]["baslik"] if o["frame"] is not None else "(basliksiz)"
        if tur == "tanimlayici":
            bul = [p for p in dosyalar if yukle(p).tanimlayici_var(o["metin"])]
            kayit = {"satir": o["satir"], "metin": o["metin"], "tur": o["desen"], "baglam": o["baglam"],
                     "bulundu": bool(bul), "dosya": etiket(bul[0]) if bul else None, "bolum": bolum}
            tanim.append(kayit)
            if bul:
                eslesen += 1
            else:
                eslesmeyen.append({"satir": o["satir"], "metin": o["metin"], "baglam": o["baglam"],
                                   "sinif": "tanimlayici", "bolum": bolum})
            continue
        sayisal_toplam += 1
        if o["bicim_uyarisi"]:
            bicim.append({"satir": o["satir"], "metin": o["metin"], "baglam": o["baglam"]})
        bul = [p for p in dosyalar if sayi_eslesir(o, yukle(p))]
        if bul:
            eslesen += 1
            eslesenler.append({"satir": o["satir"], "metin": o["metin"], "dosya": etiket(bul[0]),
                               "dosya_sayisi": len(bul), "bolum": bolum,
                               "kaynak_modu": "varsayilan" if spec is None else "bolum"})
        else:
            eslesmeyen.append({"satir": o["satir"], "metin": o["metin"], "baglam": o["baglam"],
                               "sinif": "sayisal", "bolum": bolum})
    toplam_rakam = sum(k.values())
    uyarilar = [f"açık hariç dosya kullanıldı: {h}" for h in acik_haric]
    uyarilar += [f"kaynaksız bölüm: '{b}' (satır {s}) varsayılan kaynak kümesiyle arandı"
                for b, s in sorted(kaynaksiz.values(), key=lambda x: x[1])]
    atl = sum(v.atlanan for v in onbellek.values())
    return {
        "taslak": str(taslak),
        "kaynak_dosya_sayisi": len(varsayilan),
        "toplam": sayisal_toplam + len(tanim),
        "sayisal_toplam": sayisal_toplam,
        "eslesen": eslesen,
        "eslesenler": eslesenler,
        "tanimlayici": tanim,
        "eslesmeyen": sorted(eslesmeyen, key=lambda x: x["satir"]),
        "belirsiz": belirsiz,
        "bicim_uyarisi": bicim,
        "uyarilar": uyarilar,
        "atlanan_kaynak_deger": atl,
        "kapanis": {"rakam_dizisi_toplam": len(re.findall(r"\d+", taslak.read_text(encoding="utf-8"))),
                    **k, "toplam_siniflanan": toplam_rakam,
                    "tutarli": toplam_rakam == len(re.findall(r"\d+", taslak.read_text(encoding="utf-8")))},
    }


_YARDIM = f"""Kurallar:
  Taslakta Turkce bicim kesin: "19.405" (nokta + tam 3 rakam) = binlik, "0,914" = ondalik.
    Taslakta Ingilizce ondalik nokta ("0.914") 'bicim uyarisi' verir, yine 0.914 olarak aranir.
  Ondalikli yazilan sayi: kaynak deger yazili haneye gore yuvarlanir (yari yukari);
    0,914 <- 0.91423 eslesir, 0,92 <- 0.914 eslesmez. Ondaliksiz (tamsayi) TAM esit olmali.
  Yuzde: %17,8 hem 17.8 hem 0.178 olarak aranir (tamsayi yuzde: 50 tam, 0.50 yuvarlamali).
  Tanimlayicilar (tarih, H3 res N, R2025A/V2.2 gibi harf+rakam) kelime sinirli metin olarak aranir.
  Belirsiz sinif: Turkce harfe/harfe bitisik rakam (ışık2, AUC0,914, 12abc), Turkce kurala uymayan
    ayirici duzeni (1,234,567; 1.2.3). Hicbir rakam dizisi raporsuz kaybolmaz ('kapanis').
  Atlananlar: URL'ler, satir basi liste/baslik numaralari, kaynak yorumlari.
Bolum bazinda kaynak: baslik altina  <!-- kaynak: reports/a.md; features/b.csv -->  yazilirsa
  o bolumdeki (ayni/ust duzey sonraki basliga kadar) sayilar YALNIZCA bu dosyalarda aranir;
  yorum yoksa varsayilan kume + 'kaynaksiz bolum' uyarisi. Yol yoksa hata (kod 3).
  Dizin yorumu ozyinelemeli acilir; haric ve yasak liste uygulanir. Acik verilen HARIC dosya kabul
  edilir ama 'açık hariç dosya kullanıldı' uyarisi cikar.
YASAK LISTE (acik verilirse kod 3, dizin acilirken sessizce disarida; icerik okunmaz):
  .gitignore'un yok saydigi tum yollar; adinda {', '.join(YASAK_AD_PARCALARI)} gecen dosyalar;
  {', '.join(y + '/' for y in YASAK_YOLLAR)} altindaki her sey.
Varsayilan kumeden/dizin acilisindan haric (HARIC_VARSAYILAN): {', '.join(HARIC_VARSAYILAN)} ve taslagin kendisi.
Cikis kodlari: 0 eslesmeyen/belirsiz yok; 1 eslesmeyen veya belirsiz var; 2 taslak yok; 3 kaynak/arguman hatasi."""


class _Ayrac(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        print(f"Argüman hatası: {message}", file=sys.stderr)
        raise SystemExit(3)


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = _Ayrac(description="Rapor taslagindaki sayilari kaynak ciktilarda dogrular.",
                epilog=_YARDIM, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--taslak", default=str(VARSAYILAN_TASLAK), help="taslak yolu (varsayilan reports/rapor-taslak.md)")
    ap.add_argument("--kaynak", action="append", help="varsayilan kume yerine kaynak dizin/dosya; birden cok verilebilir")
    ap.add_argument("--kok", default=str(KOK), help="proje koku (kaynak yorumu yollari ve haric listesi buna goredir)")
    ap.add_argument("--json", dest="json_yol", help="makine okunur cikti yolu")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        if e.code in (0, None):
            raise
        return 3
    if not Path(a.taslak).is_file():
        print(f"Taslak bulunamadi: {a.taslak}", file=sys.stderr)
        return 2
    try:
        s = kontrol(a.taslak, a.kaynak, kok=a.kok)
    except KaynakHatasi as e:
        print(f"Kaynak hatasi: {e}", file=sys.stderr)
        return 3
    except Exception as e:  # beklenmeyen: "eslesmeyen var" (1) ile karismasin
        print(f"Beklenmeyen hata: {type(e).__name__}: {e}", file=sys.stderr)
        return 3
    kp = s["kapanis"]
    print(f"Varsayilan kume dosya: {s['kaynak_dosya_sayisi']} | Toplam: {s['toplam']} | Eslesen: {s['eslesen']} | "
          f"Eslesmeyen: {len(s['eslesmeyen'])} | Tanimlayici: {len(s['tanimlayici'])} | "
          f"Belirsiz: {len(s['belirsiz'])} | Bicim uyarisi: {len(s['bicim_uyarisi'])} | "
          f"Atlanan kaynak deger: {s['atlanan_kaynak_deger']}")
    print(f"Rakam dizisi kapanisi: toplam {kp['rakam_dizisi_toplam']} = sayisal {kp['sayisal']} + "
          f"tanimlayici {kp['tanimlayici']} + belirsiz {kp['belirsiz']} + atlanan {kp['atlanan']} "
          f"({'tutarli' if kp['tutarli'] else 'TUTARSIZ'})")
    for u in s["uyarilar"]:
        print("UYARI", u)
    if s["eslesmeyen"]:
        print("\nESLESMEYEN\nsatir | sayi | sinif | baglam")
        for x in s["eslesmeyen"]:
            print(f"{x['satir']} | {x['metin']} | {x['sinif']} | {x['baglam']}")
    if s["belirsiz"]:
        print("\nBELIRSIZ (elle kontrol)\nsatir | metin | neden | baglam")
        for x in s["belirsiz"]:
            print(f"{x['satir']} | {x['metin']} | {x['neden']} | {x['baglam']}")
    if s["bicim_uyarisi"]:
        print("\nBICIM UYARISI (Ingilizce ondalik nokta)")
        for x in s["bicim_uyarisi"]:
            print(f"{x['satir']} | {x['metin']}")
    if a.json_yol:
        Path(a.json_yol).write_text(json.dumps(s, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return 1 if (s["eslesmeyen"] or s["belirsiz"]) else 0


if __name__ == "__main__":
    sys.exit(main())
