"""UYGULANMADI (kullanıcı kararı, 2026-12-22, karar 59): Sakarya yaya sayımı yapılmayacak; bu araç yalnızca kayıt için saklanır, denetlenmemiştir ve gerçek veriyle hiç çalıştırılmadı.

Yaya sayımı: belirsizlik benzetimi ve saha süresi tahmini (Faz 6.3b). Kural belgesi: reports/sakarya-yaya-sayim-kurali.md.
Endeks dosyası okumaz; kural parametreleri config/yaya_sayim_kural.json içindedir.

1) Belirsizlik benzetimi (benzetim, bootstrap_genislik):
   Gerçek sıra uyumu (Spearman) rho olan iki değişkenden n çiftlik örnek çekilir; örnekteki Spearman hesaplanır. Bu tekrar sayısınca yinelenir.
   İki değişken ortak normal alınır; Pearson r = 2 sin(pi rho / 6) ile gerçek Spearman rho elde edilir. Sayım gürültüsü (rastgele
   sayım dalgalanması), ölçüm hatası ve noktaların dağılımı modele KATILMAZ; gerçekte yayılım bu değerden daha geniş olur.
   Bootstrap: her yapay veri setinden noktalar yerine koyarak çekilir, yüzde 95 aralığın (p2,5 - p97,5) genişliği ortalanır.
2) Saha süresi tahmini (sure_tahmini): noktalar gün gruplarına ayrılır; her grup bir günde üç zaman diliminde (sabah, öğle, akşam)
   aynı sırayla (yön dönüşümlü) gezilir. Süreler varsayımdır (config), ölçüm değildir.
"""
import argparse
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I kipinde tools/ yolda degildir
import sehir as sh  # noqa: E402
import yaya_nokta_sec as yn  # noqa: E402

DILIMLER = ("sabah", "ogle", "aksam")


# ---------------------------------------------------------------- belirsizlik
def spearman_satir(x, y):
    """x, y: (tekrar, n) diziler. Satır başına Spearman (sıra korelasyonu; eşitlikte ortalama sıra). Sabit satır için NaN."""
    rx = rankdata(x, axis=1)
    ry = rankdata(y, axis=1)
    rx = rx - rx.mean(axis=1, keepdims=True)
    ry = ry - ry.mean(axis=1, keepdims=True)
    pay = (rx * ry).sum(axis=1)
    payda = np.sqrt((rx ** 2).sum(axis=1) * (ry ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(payda > 0, pay / np.where(payda > 0, payda, 1), np.nan)


def pearson_r(rho_spearman):
    """Ortak normal için gerçek Spearman rho'yu veren Pearson r."""
    return 2.0 * math.sin(math.pi * rho_spearman / 6.0)


def _ciftler(rng, tekrar, n, rho):
    r = pearson_r(rho)
    z1 = rng.standard_normal((tekrar, n))
    z2 = rng.standard_normal((tekrar, n))
    return z1, r * z1 + math.sqrt(max(0.0, 1.0 - r * r)) * z2


def benzetim(n, rho, tekrar, tohum, esik=0.4):
    """Örnekteki Spearman'ın yayılımı. Döner: ortalama, sd, p2_5, p97_5, genislik (p97,5 - p2,5), esik_ustu_pay (örnek >= esik olan benzetim payı)."""
    if n < 3:
        raise ValueError("n en az 3 olmalı")
    rng = np.random.default_rng(int(tohum))
    x, y = _ciftler(rng, int(tekrar), int(n), float(rho))
    rs = spearman_satir(x, y)
    p1, p2 = np.nanpercentile(rs, [2.5, 97.5])
    return {"n": int(n), "gercek_rho": float(rho), "tekrar": int(tekrar), "ortalama": float(np.nanmean(rs)),
            "sd": float(np.nanstd(rs, ddof=1)), "p2_5": float(p1), "p97_5": float(p2), "genislik": float(p2 - p1),
            "esik": float(esik), "esik_ustu_pay": float(np.nanmean(rs >= esik))}


def bootstrap_genislik(n, rho, veri_sayisi, cekim, tohum, esik=0.4):
    """Her yapay veri setinde bootstrap yüzde 95 aralığı (nokta yerine koyma, yüzdelik yöntemi). Döner: ortalama genişlik,
    aralığın eşiği (esik) içerdiği veri seti payı."""
    rng = np.random.default_rng(int(tohum))
    x, y = _ciftler(rng, int(veri_sayisi), int(n), float(rho))
    gen, icerir = [], []
    for i in range(int(veri_sayisi)):
        idx = rng.integers(0, int(n), size=(int(cekim), int(n)))
        rs = spearman_satir(x[i][idx], y[i][idx])
        if np.isnan(rs).all():
            continue
        a, b = np.nanpercentile(rs, [2.5, 97.5])
        gen.append(b - a)
        icerir.append(a <= esik <= b)
    return {"n": int(n), "gercek_rho": float(rho), "veri_sayisi": len(gen), "cekim": int(cekim),
            "bootstrap_genislik_ortalama": float(np.mean(gen)), "bootstrap_esigi_iceren_pay": float(np.mean(icerir))}


def belirsizlik_tablosu(kural):
    b = kural["belirsizlik"]
    sat = []
    for rho in b["gercek_rho"]:
        for n in b["n"]:
            s = benzetim(n, rho, b["tekrar"], kural["benzetim_tohum"], b["esik"])
            s.update({k: v for k, v in bootstrap_genislik(n, rho, b["bootstrap_veri_sayisi"], b["bootstrap_cekim"],
                                                           kural["benzetim_tohum"], b["esik"]).items()
                      if k.startswith("bootstrap")})
            sat.append(s)
    return sat


# ---------------------------------------------------------------- saha süresi
def bacak_dk(km, hiz_kmsa, dolambac, bekleme_dk):
    """Bir yolculuk bacağının süresi (dk): bekleme + dolambaçlı mesafe / hız."""
    return float(bekleme_dk) + 60.0 * float(dolambac) * float(km) / float(hiz_kmsa)


def yol_dk(zincir, D, ayar):
    """Zincirdeki ilk ve son sayımın başlangıçları arası süre (dk): (k-1) x sayım + aradaki yolculuk bacakları."""
    t = (len(zincir) - 1) * ayar["sayim_dk"]
    for a, b in zip(zincir[:-1], zincir[1:]):
        t += bacak_dk(D[a][b], ayar["hiz_kmsa"], ayar["dolambac"], ayar["bekleme_dk"])
    return t


def gruplama(D, d0, ayar):
    """Noktaları gün gruplarına ayırır. Tohum = tabana en uzak kalan nokta; sonra son noktaya en yakın kalan nokta eklenir;
    başlangıçlar arası süre en dar zaman penceresini (varsayılan akşam) aşmayana kadar. Döner: [[nokta indeksleri sırayla], ...]."""
    pencere = min(ayar["pencere_baslangic_dk"].values())
    kalan = set(range(len(d0)))
    gruplar = []
    while kalan:
        tohum = max(kalan, key=lambda i: (d0[i], -i))
        zincir = [tohum]
        kalan.remove(tohum)
        while kalan:
            son = zincir[-1]
            aday = min(kalan, key=lambda j: (D[son][j], j))
            if yol_dk(zincir + [aday], D, ayar) <= pencere:
                zincir.append(aday)
                kalan.remove(aday)
            else:
                break
        gruplar.append(zincir)
    return gruplar


def gun_suresi(zincir, D, d0, ayar):
    """Bir gün: tabandan ilk noktaya, üç dilimde zincir (yön dönüşümlü), son noktadan tabana. Sayım ve yolculuk dk."""
    b = lambda km: bacak_dk(km, ayar["hiz_kmsa"], ayar["dolambac"], ayar["bekleme_dk"])
    yol = sum(b(D[a][c]) for a, c in zip(zincir[:-1], zincir[1:]))
    yolculuk = b(d0[zincir[0]]) + len(DILIMLER) * yol + b(d0[zincir[-1]])
    sayim = len(DILIMLER) * len(zincir) * ayar["sayim_dk"]
    return {"nokta": len(zincir), "sayim_dk": float(sayim), "yolculuk_dk": float(yolculuk)}


def sure_tahmini(D, d0, ayar):
    """D: (m x m) km, d0: tabana km. Döner toplam sayım, yolculuk, gün sayısı ve grup boyutları."""
    gruplar = gruplama(D, d0, ayar)
    gunler = [gun_suresi(g, D, d0, ayar) for g in gruplar]
    sayim = sum(g["sayim_dk"] for g in gunler)
    yol = sum(g["yolculuk_dk"] for g in gunler)
    return {"nokta": len(d0), "gun": len(gunler), "sayim_saat": sayim / 60.0, "yolculuk_saat": yol / 60.0,
            "toplam_saat": (sayim + yol) / 60.0, "grup_boyutlari": sorted((g["nokta"] for g in gunler), reverse=True)}


def ilce_ici_km(alan_km2, ayar):
    return float(min(max(ayar["ilce_ici_katsayi"] * math.sqrt(alan_km2), ayar["ilce_ici_en_az_km"]), ayar["ilce_ici_en_cok_km"]))


def vekil_mesafe(ilce_tablo, kota, taban_ilce, ayar):
    """Gerçek nokta konumu yokken: aynı ilçedeki noktalar arası = ilçe içi mesafe varsayımı (0,5 x alanın karekökü, sınırlı);
    farklı ilçeler = ilçe merkezleri arası kuş uçuşu (en az ilce_arasi_en_az_km). ilce_tablo: kod, lat, lng, alan_km2 sütunları.
    Döner (D, d0, nokta_ilceleri)."""
    t = ilce_tablo.set_index("kod")
    nok = [k for k in sorted(kota) for _ in range(kota[k])]
    m = len(nok)
    ic = {k: ilce_ici_km(t.at[k, "alan_km2"], ayar) for k in set(nok)}
    D = np.zeros((m, m))
    for i in range(m):
        for j in range(m):
            if i == j:
                continue
            a, b = nok[i], nok[j]
            if a == b:
                D[i, j] = ic[a]
            else:
                D[i, j] = max(yn.haversine_m(t.at[a, "lat"], t.at[a, "lng"], t.at[b, "lat"], t.at[b, "lng"]) / 1000.0,
                              ayar["ilce_arasi_en_az_km"])
    d0 = np.zeros(m)
    for i, a in enumerate(nok):
        if a == taban_ilce:
            d0[i] = ic[a]
        else:
            d0[i] = max(yn.haversine_m(t.at[taban_ilce, "lat"], t.at[taban_ilce, "lng"], t.at[a, "lat"], t.at[a, "lng"]) / 1000.0,
                        ayar["ilce_arasi_en_az_km"])
    return D, d0, nok


def koordinat_mesafe(enlem, boylam, taban_enlem, taban_boylam):
    """Gerçek liste çıkınca: noktaların kuş uçuşu mesafe matrisi (km) ve tabana mesafe."""
    m = len(enlem)
    D = np.zeros((m, m))
    for i in range(m):
        for j in range(m):
            if i != j:
                D[i, j] = yn.haversine_m(enlem[i], boylam[i], enlem[j], boylam[j]) / 1000.0
    d0 = np.array([yn.haversine_m(taban_enlem, taban_boylam, e, b) / 1000.0 for e, b in zip(enlem, boylam)])
    return D, d0


def ilce_ozeti(ilceler):
    """ilceler (GeoDataFrame, EPSG:4326): kod, ad, lat, lng (merkez noktası), alan_km2 (eşit alanlı EPSG:6933)."""
    import ilce as il
    g = ilceler.to_crs(il.ESIT_ALAN_CRS)
    merkez = g.geometry.centroid
    ger = gpd_points_to_4326(merkez, il.ESIT_ALAN_CRS)
    return pd.DataFrame({"kod": ilceler["adm2_pcode"].to_numpy(), "ad": ilceler["adm2_name"].to_numpy(),
                         "lat": ger.y.to_numpy(), "lng": ger.x.to_numpy(), "alan_km2": (g.geometry.area / 1e6).to_numpy()})


def gpd_points_to_4326(seri, crs):
    import geopandas as gpd
    return gpd.GeoSeries(seri.values, crs=crs).to_crs("EPSG:4326")


def senaryo_tablosu(ilce_tablo, nufus, kural):
    """Her nokta sayısı x ilçe dağılımı seçeneği x (varsayılan, iyimser, kötümser) için süre tahmini."""
    p = kural["plan"]
    cikti = []
    for n in p["nokta_sayilari"]:
        for secenek in yn.SECENEKLER:
            kota = yn.ilce_payi(nufus, n, secenek, kural["merkez_ilceler"], kural["merkez_payi"], kural["merkez_taban"])
            kota = {k: v for k, v in kota.items() if v > 0}
            satir = {"n": n, "secenek": secenek, "ilce_kotasi": {k: int(v) for k, v in sorted(kota.items())}}
            for ad, ek in (("varsayilan", {}), ("iyimser", p["duyarlilik"]["iyimser"]), ("kotumser", p["duyarlilik"]["kotumser"])):
                ayar = {**{k: v for k, v in p.items() if k != "duyarlilik"}, **ek}
                D, d0, _ = vekil_mesafe(ilce_tablo, kota, p["taban_ilce"], ayar)
                satir[ad] = sure_tahmini(D, d0, ayar)
            cikti.append(satir)
    return cikti


def ilce_nufus(kapsam_csv, sehir):
    d = pd.read_csv(kapsam_csv)
    d = d[(d["sehir"] == sehir) & (d["min_nufus"] == 0)].drop_duplicates("adm2_pcode")
    return {r["adm2_pcode"]: float(r["nufus_toplam"]) for _, r in d.iterrows()}


# ---------------------------------------------------------------- komut satırı
def cli(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(p)
    p.add_argument("komut", choices=["benzetim", "sure"])
    p.add_argument("--kural", default=None)
    p.add_argument("--cikti-json", required=True, help="proje içi yol (var olan dosyanın üzerine yazılmaz)")
    p.add_argument("--kapsam-csv", default=None, help="ilçe nüfusu için (varsayılan reports/<sehir>-veri-kapsam-ilce.csv)")
    p.add_argument("--sinir-zip", default=None)
    a = p.parse_args(argv)
    try:
        kok = pathlib.Path(a.kok) if a.kok else sh.KOK
        k = yn.kural_yukle(a.sehir, a.kural)
        cikti = yn._proje_ici(a.cikti_json, kok)
        if cikti.exists():
            raise yn.NoktaSecimHatasi(f"çıktı dosyası zaten var, üzerine yazılmaz: {cikti.name}")
        if a.komut == "benzetim":
            sonuc = belirsizlik_tablosu(k)
        else:
            import ilce as il
            zip_yol = pathlib.Path(a.sinir_zip) if a.sinir_zip else kok / "data/ham/sinir/tur_admin_boundaries.shp.zip"
            csv = pathlib.Path(a.kapsam_csv) if a.kapsam_csv else kok / f"reports/{a.sehir}-veri-kapsam-ilce.csv"
            sh.girdi_denetle(zip_yol, csv)
            ilceler = il.il_sec(il.oku_ilce(zip_yol), sh.sehir_bilgi(a.sehir, yol=a.yapilandirma)["adm1_pcode"])
            sonuc = {"ilce": ilce_ozeti(ilceler).to_dict("records"),
                     "senaryolar": senaryo_tablosu(ilce_ozeti(ilceler), ilce_nufus(csv, a.sehir), k)}
        cikti.parent.mkdir(parents=True, exist_ok=True)
        cikti.write_text(json.dumps(sonuc, ensure_ascii=False, indent=2), encoding="utf-8")
    except (yn.NoktaSecimHatasi, sh.SehirHatasi, FileNotFoundError) as e:
        sh.hata_cik(e)
    return 0


if __name__ == "__main__":
    sys.exit(cli())
