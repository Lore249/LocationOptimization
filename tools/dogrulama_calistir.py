"""Vekil doğrulama çalıştırıcısı (makullük testi; ağırlık öğrenme/kalibrasyon YOK).

Kullanım:
  python tools/dogrulama_calistir.py [--cikti models/dogrulama.json]
  python tools/dogrulama_calistir.py --karsilastir a.json b.json   (zaman damgası hariç eşitlik)
Girdi dosyalarından biri yoksa açık hata verir (çıkış kodu 2).
"""
import argparse
import hashlib
import json
import pathlib
import sys
import datetime

import numpy as np
import pandas as pd

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
from dogrulama import (  # noqa: E402
    auc, ilk_k_isabet, spearman_skor, blok_ata, katlama_ata, katlama_maskeleri,
    permutasyon_temel, ablasyon_agirliklari, birlesik_skor, ozet,
)

SEED = 20261129
N_PERM = 1000
KS = (100, 500, 1000)
N_KATLAMA = 5
GIRDI = {
    "h3_istanbul": KOK / "data" / "islenmis" / "h3_istanbul.parquet",
    "h3_ozellikler": KOK / "features" / "h3_ozellikler.parquet",
    "poi_market_haric": KOK / "features" / "poi_market_haric.parquet",
}
# Doğrulama sürümü ağırlıkları (K9 ağırlıklarından yalnızca rakip/Huff atılıp normalize edilir)
HAM_AGIRLIK = {"nufus": 0.35, "isik": 0.15, "poi": 0.10}
TOPTAN = ["market_zincir_metro", "market_zincir_bizim_toptan"]


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def yukle():
    eksik = [f"{ad}: {p}" for ad, p in GIRDI.items() if not p.exists()]
    if eksik:
        sys.exit("HATA: girdi dosyası yok (doğrulama çalıştırılamaz):\n  " + "\n  ".join(eksik))
    a = pd.read_parquet(GIRDI["h3_istanbul"])
    b = pd.read_parquet(GIRDI["h3_ozellikler"])
    c = pd.read_parquet(GIRDI["poi_market_haric"])
    for ad, d, kol in (("h3_ozellikler", b, ["h3", "aday", "nufus_10dk", "isik", "poi_10dk"]),
                       ("poi_market_haric", c, ["h3", "poi_10dk_market_haric", "poi_10dk_gida_haric"]),
                       ("h3_istanbul", a, ["h3"])):
        yok = [k for k in kol if k not in d.columns]
        if yok:
            sys.exit(f"HATA: {ad} içinde sütun yok: {yok}")
    zincir = [k for k in a.columns if k.startswith("market_zincir_") and k != "market_zincir_bilinmiyor"]
    tum = (b[["h3", "aday", "nufus_10dk", "isik", "poi_10dk"]]
           .merge(c[["h3", "poi_10dk_market_haric", "poi_10dk_gida_haric"]], on="h3", how="left", validate="1:1")
           .merge(a[["h3", "market_zincir_bilinmiyor"] + zincir], on="h3", how="left", validate="1:1"))
    if tum[["poi_10dk_market_haric", "poi_10dk_gida_haric"]].isna().any().any():
        sys.exit("HATA: poi_market_haric h3 eşleşmesinde eksik değer var")
    ev = tum[tum["aday"].astype(bool)].reset_index(drop=True)
    return ev, zincir


def metrikler(y, skor, sayim, ks=KS):
    m = {"auc": auc(y, skor), "spearman": spearman_skor(skor, sayim)}
    for k in ks:
        if k <= len(y):
            r = ilk_k_isabet(y, skor, k)
            m[f"ilk_{k}_oran"] = r["oran"]
            m[f"ilk_{k}_lift"] = r["lift"]
    return m


def hesapla():
    ev, zincir = yukle()
    sayim = ev[zincir].sum(axis=1).to_numpy(dtype=float)
    y = (sayim >= 1).astype(int)
    toptansiz = ev[[z for z in zincir if z not in TOPTAN]].sum(axis=1).to_numpy(dtype=float)
    y_tt = (toptansiz >= 1).astype(int)

    bil = {"nufus": ev["nufus_10dk"].to_numpy(float), "isik": ev["isik"].to_numpy(float),
           "poi": ev["poi_10dk_market_haric"].to_numpy(float)}
    w_tam = ablasyon_agirliklari(HAM_AGIRLIK)
    talep = birlesik_skor(bil, w_tam)
    nufus = bil["nufus"]

    out = {
        "uretim_zamani": datetime.datetime.now().isoformat(timespec="seconds"),
        "seed": SEED, "n_permutasyon": N_PERM, "ks": list(KS), "n_katlama": N_KATLAMA,
        "tanimlar": {
            "evren": "aday hücreler (nufus>0)",
            "pozitif": "sum(market_zincir_*, bilinmiyor HARİÇ) >= 1; diğer aday hücreler ETİKETSİZ (negatif değil)",
            "talep_skoru": "yüzdelik sıra (aday evren) ağırlıklı toplamı: nufus_10dk, isik, poi_10dk_market_haric",
            "agirlik_ham": HAM_AGIRLIK, "agirlik_normalize": w_tam,
            "rakip_huff": "KULLANILMADI (market konumlarından türetildiği için döngüsel)",
            "spearman": "skor ile hücredeki bilinen zincir market sayısı",
            "katlama": "H3 res-6 üst hücre blokları seed ile 5 katlamaya atanır; model eğitilmediği için "
                       "katlamalar bağımsız alt örneklerde metrik değişkenliğini ölçer (rastgele CV değil)",
        },
        "girdi_md5": {ad: md5(p) for ad, p in GIRDI.items()},
        "evren": {"n_hucre": int(len(ev)), "n_pozitif": int(y.sum()), "taban_oran": float(y.mean()),
                  "n_pozitif_toptansiz": int(y_tt.sum()),
                  "n_yalniz_bilinmeyen_zincir": int(((sayim == 0) & (ev["market_zincir_bilinmiyor"].to_numpy(float) >= 1)).sum())},
    }

    # Ana metrikler ve temel çizgiler
    out["ana"] = {"talep_skoru": metrikler(y, talep, sayim), "yalniz_nufus": metrikler(y, nufus, sayim)}
    out["rastgele_temel"] = permutasyon_temel(y, N_PERM, SEED, KS, sayim)
    out["fark_talep_eksi_nufus"] = {k: out["ana"]["talep_skoru"][k] - out["ana"]["yalniz_nufus"][k]
                                    for k in out["ana"]["talep_skoru"]}

    # Blok katlama (res-6) ve res-5 duyarlılığı
    bl6 = blok_ata(ev["h3"].tolist(), 6)
    kat = katlama_ata(bl6, N_KATLAMA, SEED)
    mask = katlama_maskeleri(kat, N_KATLAMA)
    kat_out = {"n_blok_res6": int(len(set(bl6.tolist()))), "katlamalar": [], "ozet": {}}
    for i, mk in enumerate(mask):
        yi = y[mk]
        kat_out["katlamalar"].append({
            "katlama": i, "n_hucre": int(mk.sum()), "n_pozitif": int(yi.sum()),
            "talep_skoru": metrikler(yi, talep[mk], sayim[mk]),
            "yalniz_nufus": metrikler(yi, nufus[mk], sayim[mk]),
        })
    for ad in ("talep_skoru", "yalniz_nufus"):
        anahtar = kat_out["katlamalar"][0][ad].keys()
        kat_out["ozet"][ad] = {a: ozet([f[ad][a] for f in kat_out["katlamalar"]]) for a in anahtar}
    out["blok_katlama"] = kat_out

    bl5 = blok_ata(ev["h3"].tolist(), 5)
    kat5 = katlama_ata(bl5, N_KATLAMA, SEED)
    a5 = {"n_blok_res5": int(len(set(bl5.tolist()))), "katlama_auc": {"talep_skoru": [], "yalniz_nufus": []}}
    for mk in katlama_maskeleri(kat5, N_KATLAMA):
        a5["katlama_auc"]["talep_skoru"].append(auc(y[mk], talep[mk]))
        a5["katlama_auc"]["yalniz_nufus"].append(auc(y[mk], nufus[mk]))
    a5["ozet"] = {ad: ozet(v) for ad, v in a5["katlama_auc"].items()}
    out["res5_duyarlilik"] = a5

    # Toptan hariç pozitif duyarlılığı
    out["duyarlilik_toptansiz_pozitif"] = {
        "toptan_zincirler": TOPTAN, "n_pozitif": int(y_tt.sum()),
        "talep_skoru": metrikler(y_tt, talep, toptansiz), "yalniz_nufus": metrikler(y_tt, nufus, toptansiz),
    }

    # Ablasyon
    tam = out["ana"]["talep_skoru"]
    abl = {}

    def kayit(ad, skor):
        m = metrikler(y, skor, sayim, ks=(1000,))
        m["fark_auc"] = m["auc"] - tam["auc"]
        m["fark_ilk_1000_oran"] = m["ilk_1000_oran"] - tam["ilk_1000_oran"]
        m["fark_spearman"] = m["spearman"] - tam["spearman"]
        abl[ad] = m

    kayit("tam", talep)
    for aile in HAM_AGIRLIK:
        kayit(f"cikar_{aile}", birlesik_skor(bil, ablasyon_agirliklari(HAM_AGIRLIK, cikar=aile)))
        kayit(f"tek_{aile}", birlesik_skor(bil, ablasyon_agirliklari(HAM_AGIRLIK, tek=aile)))
    for ad, kol, not_ in (("poi_gida_haric_surumu", "poi_10dk_gida_haric", None),
                          ("poi_10dk_surumu_BILGI_DONGUSEL", "poi_10dk", "yalnızca bilgi; market içerir, döngüsel")):
        b2 = dict(bil)
        b2["poi"] = ev[kol].to_numpy(float)
        kayit(ad, birlesik_skor(b2, w_tam))
        if not_:
            abl[ad]["not"] = not_
    out["ablasyon"] = abl
    return out


def karsilastir(a, b):
    ja, jb = (json.loads(pathlib.Path(p).read_text(encoding="utf-8")) for p in (a, b))
    ja.pop("uretim_zamani", None)
    jb.pop("uretim_zamani", None)
    ayni = json.dumps(ja, sort_keys=True) == json.dumps(jb, sort_keys=True)
    print("BİREBİR AYNI (zaman damgası hariç)" if ayni else "FARKLI")
    return 0 if ayni else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cikti", default=str(KOK / "models" / "dogrulama.json"))
    ap.add_argument("--karsilastir", nargs=2, metavar=("A", "B"))
    args = ap.parse_args()
    if args.karsilastir:
        sys.exit(karsilastir(*args.karsilastir))
    out = hesapla()
    p = pathlib.Path(args.cikti)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Yazıldı: {p}")


if __name__ == "__main__":
    main()
