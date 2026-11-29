"""Uzman paketi zip'leri (anahtar ve models/ DAHİL DEĞİL) ve zip sızıntı kontrolü."""
import hashlib
import json
import pathlib
import re
import sys
import zipfile

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from uzman_calistir import sizinti_kontrol

KOK = pathlib.Path(__file__).resolve().parents[1]
FORMATLAR = ["indirim", "supermarket", "mahalle_market"]
YASAK_AD = re.compile(r"anahtar|secim|sizinti|tani", re.I)


def zip_olustur(klasor, zip_yolu, ic_ad):
    """klasor içindeki dosyaların hepsini (alt klasör yok varsayımıyla) ic_ad/ altında zip'ler."""
    dosyalar = sorted(p for p in klasor.iterdir() if p.is_file())
    if any(YASAK_AD.search(p.name) for p in dosyalar):
        raise ValueError("yasak dosya adı")
    with zipfile.ZipFile(zip_yolu, "w", zipfile.ZIP_DEFLATED) as z:
        for p in dosyalar:
            z.write(p, f"{ic_ad}/{p.name}")
    return [p.name for p in dosyalar]


def md5(b):
    return hashlib.md5(b).hexdigest()


def main(gecici):
    tum_h3 = set()
    for f in FORMATLAR:
        tum_h3 |= set(pd.read_parquet(KOK / "models" / f"skor_{f}.parquet")["h3"])
    sonuc = {}
    for f in FORMATLAR:
        klasor = KOK / "reports" / "uzman-paketi" / f
        zp = KOK / "reports" / f"uzman-paketi-{f}.zip"
        zip_olustur(klasor, zp, f"uzman-paketi-{f}")
        hedef = gecici / f
        hedef.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zp) as z:
            assert z.testzip() is None
            adlar = z.namelist()
            z.extractall(hedef)
            md5_ayni = all(md5(z.read(a)) == md5((klasor / pathlib.Path(a).name).read_bytes()) for a in adlar)
        ic = hedef / f"uzman-paketi-{f}"
        ihlal = sizinti_kontrol(ic, tum_h3)
        ek = []
        for p in sorted(ic.glob("*")):
            if p.suffix in (".md", ".csv"):
                t = p.read_text(encoding="utf-8-sig")
                for m in re.finditer(r"uyar\w*|s[ıi]zint[ıi]\w*|AUC\w*|kıl payı", t, re.I):
                    ek.append((p.name, m.group(0)))
        md = (ic / "uzman-paketi.md").read_text(encoding="utf-8")
        baglanti = re.findall(r"\]\(([^)]+\.png)\)", md)
        sonuc[f] = {"zip": str(zp.relative_to(KOK)), "boyut_bayt": zp.stat().st_size, "dosyalar": adlar,
                    "yasak_ad_yok": not any(YASAK_AD.search(a) for a in adlar),
                    "md5_paket_klasoruyle_ayni": bool(md5_ayni),
                    "metin_sizinti_ihlal": len(ihlal), "uyari_vb_metin": ek,
                    "harita_baglantilari": {b: (ic / b).exists() for b in baglanti}}
    return sonuc


if __name__ == "__main__":
    import tempfile
    g = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(tempfile.mkdtemp())
    print(json.dumps(main(g), ensure_ascii=False, indent=1))
