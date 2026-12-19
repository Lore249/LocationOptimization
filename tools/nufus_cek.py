"""WorldPop R2025A (Global2) nüfus rasteri: indir ve bbox'a kırp.
Kaynak: WorldPop Global2, R2025A v1, constrained, 100 m. Lisans CC-BY-4.0, DOI 10.5258/SOTON/WP00839 (100 m ürün; 2026-12-19 düzeltildi).
UYARI: 100 m dosyası BM toplamına göre DÜZELTİLMEMİŞTİR.
Kullanım: python tools/nufus_cek.py --sehir istanbul --yil 2025 [--bbox 28.5 40.8 29.5 41.3]
--sehir zorunlu; --bbox verilmezse config/sehirler.json'daki bbox okunur (null ise çıkış kodu 2).
bbox sırası: batı güney doğu kuzey (derece)
"""
import argparse
import json
import pathlib

import numpy as np

import sehir as sh

URL_SABLON = ("https://data.worldpop.org/GIS/Population/Global_2015_2030/R2025A/{yil}/TUR/v1/"
              "100m/constrained/tur_pop_{yil}_CN_100m_R2025A_v1.tif")


def url_olustur(yil=sh.VARSAYILAN_WORLDPOP_YIL):
    return URL_SABLON.format(yil=yil)


def indir(url, hedef):
    """Ağ çağrısı: tam dosyayı indirir; varsa tekrar indirmez."""
    import requests

    hedef = pathlib.Path(hedef)
    if hedef.exists() and hedef.stat().st_size > 0:
        return hedef
    hedef.parent.mkdir(parents=True, exist_ok=True)
    gecici = hedef.with_suffix(".part")
    with requests.get(url, stream=True, timeout=180) as r:
        r.raise_for_status()
        with open(gecici, "wb") as f:
            for parca in r.iter_content(1 << 20):
                f.write(parca)
    gecici.replace(hedef)
    return hedef


def kirp(kaynak, hedef, bbox):
    """Rasteri bbox'a kırpıp hedefe yazar. Döndürür: özet sözlük (nodata hariç)."""
    import rasterio
    from rasterio.windows import Window, from_bounds

    bati, guney, dogu, kuzey = bbox
    with rasterio.open(kaynak) as src:
        pencere = from_bounds(bati, guney, dogu, kuzey, transform=src.transform)
        pencere = pencere.round_offsets(op="floor").round_lengths(op="ceil")
        pencere = pencere.intersection(Window(0, 0, src.width, src.height))
        veri = src.read(1, window=pencere)
        profil = src.profile.copy()
        profil.update(height=veri.shape[0], width=veri.shape[1],
                      transform=src.window_transform(pencere), compress="deflate")
        nodata = src.nodata
    pathlib.Path(hedef).parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(hedef, "w", **profil) as dst:
        dst.write(veri, 1)
    return ozet(veri, nodata)


def ozet(veri, nodata):
    """Nodata (ve NaN) dışı hücreler üzerinden özet."""
    gecerli = np.isfinite(veri)
    if nodata is not None and np.isfinite(nodata):
        gecerli &= veri != nodata
    v = veri[gecerli].astype("float64")
    return {
        "boyut_satir_sutun": [int(veri.shape[0]), int(veri.shape[1])],
        "hucre_toplam": int(veri.size),
        "nodata_disi_hucre": int(v.size),
        "nodata_degeri": None if nodata is None else float(nodata),
        "toplam_nufus": float(v.sum()) if v.size else 0.0,
        "min": float(v.min()) if v.size else None,
        "maks": float(v.max()) if v.size else None,
        "negatif_hucre": int((v < 0).sum()),
    }


def hedef_yolu(sehir, yil, dizin):
    """Kırpılmış çıktı yolu (ad sehir.py'de üretilir; ağ yok)."""
    return pathlib.Path(dizin) / sh.nufus_dosya_adi(sehir, yil)


def calistir(bbox, yil, dizin, sehir):
    d = pathlib.Path(dizin)
    url = url_olustur(yil)
    tam = d / url.rsplit("/", 1)[1]
    indir(url, tam)
    hedef = hedef_yolu(sehir, yil, d)
    s = kirp(tam, hedef, bbox)
    s.update({"sehir": sehir, "url": url, "tam_dosya_bayt": tam.stat().st_size, "cikti": str(hedef),
              "cikti_bayt": hedef.stat().st_size, "bbox": list(bbox), "yil": yil})
    print(json.dumps(s, ensure_ascii=False, indent=2))
    return s


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--bbox", nargs=4, type=float, default=None, help="verilmezse şehir yapılandırmasından")
    p.add_argument("--yil", type=int, default=sh.VARSAYILAN_WORLDPOP_YIL)
    p.add_argument("--dizin", default="data/ham/worldpop")
    a = p.parse_args(argv)
    try:
        bbox = sh.bbox_coz(a.sehir, a.bbox, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    return calistir(bbox, a.yil, a.dizin, a.sehir)


if __name__ == "__main__":
    cli()
