"""Düzeltme 2 (revizyon): gevşetme merdiveni, uygulanabilirlik ve AUC* tablosu (paket dosyalarını YAZMAZ)."""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from uzman import merdiven_ara, ADIMLAR, nufus_bandi_sec, uygun_mu, yakin_var_mi, haversine_m

KOK = pathlib.Path(__file__).resolve().parents[1]


def havuz(sira, lat, lng, nuf, yuksek, a):
    r0 = nufus_bandi_sec(sira, lat, lng, nuf, yuksek, np.random.default_rng(20261129), max_m=a["max_m"], yuzde=a["yuzde"], min_ic_m=a.get("min_ic_m"))
    yz = r0["b_yuzdelik"]; sec = [(lat[i], lng[i]) for i in yuksek]; out = {"B_boyut": r0["B_boyut"]}
    for ad, msk in (("orta", (yz >= .45) & (yz <= .55)), ("dusuk", yz >= .90)):
        c = np.where(msk)[0]
        ok = [i for i in c if uygun_mu(lat[i], lng[i], sec, 2000) and yakin_var_mi(lat[i], lng[i], sec, a["max_m"])]
        D = haversine_m(lat[ok][:, None], lng[ok][:, None], lat[ok][None, :], lng[ok][None, :]) if ok else np.zeros((0, 0))
        rg = np.random.default_rng(0); en = 0
        for _ in range(3000):
            ch = []
            for x in rg.permutation(len(ok)):
                if all(D[x, b] >= 2000 for b in ch):
                    ch.append(x)
            en = max(en, len(ch))
        out[ad] = {"B_yuzdelik_adayi": int(len(c)), "uygun_adayi": len(ok), "en_buyuk_2km_alt_kume": int(en)}
    return out


def main():
    oz = pd.read_parquet(KOK / "features" / "h3_ozellikler.parquet")[["h3", "nufus_10dk"]]
    out = {}
    for fmt in ["indirim", "supermarket", "mahalle_market"]:
        s = pd.read_parquet(KOK / "models" / f"skor_{fmt}.parquet").merge(oz, on="h3")
        a = [s[c].to_numpy() for c in ("sira", "lat", "lng", "nufus_10dk")]
        m = merdiven_ara(*a)
        sc = m["secilen"]
        out[fmt] = {"secilen": None if sc is None else {"adim": sc["adim"], "j": sc["j"], "B_boyut": sc["sonuc"]["B_boyut"]},
                    "hedef_tuttu": m["hedef_tuttu"], "tablo": m["tablo"],
                    "havuz": {str(x["adim"]): havuz(*a, m["yuksek"], x) for x in ADIMLAR}}
    (KOK / "models" / "uzman-duzeltme2-tani.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    for fmt, v in out.items():
        print(fmt, v["secilen"], v["hedef_tuttu"])
        for ad, h in v["havuz"].items():
            ok = [t for t in v["tablo"] if t["adim"] == int(ad) and t["yeterli"]]
            print("  adim", ad, h, "uygulanabilir j", len(ok), "/20")


if __name__ == "__main__":
    main()
