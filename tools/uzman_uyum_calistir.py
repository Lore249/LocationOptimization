"""Kullanım: python tools/uzman_uyum_calistir.py <cikti_md_parcasi>
YZ uzman paneli uyum tabloları (toplu ölçüler). Harf->h3 ve sistem sırası listesi çıktıya YAZILMAZ."""
import sys
import pathlib
import itertools

import numpy as np
import pandas as pd

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
from siralama import spearman
from uzman_uyum import yz_oku, anahtar_oku, spearman_ci_p

UZ = {"Perakende gayrimenkul danışmanı": "uzman-yz-perakende-gayrimenkul-danismani.md",
      "Market zinciri saha müdürü": "uzman-yz-market-zinciri-saha-muduru.md",
      "Şehir plancısı": "uzman-yz-sehir-plancisi.md"}
rd = lambda p: (KOK / p).read_text(encoding="utf-8")
anah = anahtar_oku(rd("reports/uzman-anahtar.md"), "mahalle_market")
oz = pd.read_parquet(KOK / "features/h3_ozellikler.parquet")[["h3", "nufus_10dk"]].set_index("h3")["nufus_10dk"]
iz = pd.read_parquet(KOK / "features/izokron_nufus.parquet")[["h3", "nufus_10dk"]].set_index("h3")["nufus_10dk"]
h3l = [a["h3"] for a in anah.values()]
pop = {k: float(oz.loc[a["h3"]]) for k, a in anah.items()}
cikti, dog = [], []
dog.append(f"- Anahtar mahalle_market konum sayısı: {len(anah)}; h3'lerin features/h3_ozellikler içinde bulunması: {sum(h in oz.index for h in h3l)}/{len(h3l)}.")
dog.append(f"- nufus_10dk, h3_ozellikler ile izokron_nufus arasında aynı mı (25 konum): {bool(np.allclose(oz.loc[h3l].to_numpy(), iz.loc[h3l].to_numpy()))}; negatif: {int((np.array(list(pop.values()))<0).sum())}; NaN: {int(np.isnan(list(pop.values())).sum())}.")

def pop_sira(harfler):  # 1 = en yüksek nüfus
    return pd.Series([pop[h] for h in harfler]).rank(ascending=False, method="average").to_numpy()

yz, rows, katman_rows = {}, [], []
for ad, dosya in UZ.items():
    s, tan = yz_oku(rd("reports/" + dosya))
    harfler = sorted(s, key=lambda h: s[h])
    n = len(harfler)
    ok = (sorted(s.values()) == list(range(1, n + 1)) and len(set(s)) == n and not set(s) & set(tan)
          and len(s) + len(tan) == 25 and set(s) | set(tan) == set(anah))
    dog.append(f"- {ad}: n_sıralı={n}, tanımıyorum={len(tan)} ({', '.join(sorted(tan))}); sıralar 1..n ardışık ve tekil, harfler tekrarsız ve anahtarla aynı 25'lik küme, sıralı+tanımıyorum=25: {ok}.")
    yz[ad] = (s, tan, harfler)
    sy = np.array([anah[h]["sira"] for h in harfler], float)
    yzs = np.array([s[h] for h in harfler], float)
    sy1n = pd.Series(sy).rank().to_numpy()
    ps = pop_sira(harfler)
    r_sys = spearman(yzs, sy); r_sys2 = spearman(yzs, sy1n)
    dog.append(f"- {ad}: Spearman sistem sırası ham vs 1..n yeniden sıralı: {r_sys:.6f} vs {r_sys2:.6f} (fark {abs(r_sys-r_sys2):.1e}); sistem sıraları alt kümede 1..n değil, yeniden sıralama gerekmez (sıra temelli).")
    a = spearman_ci_p(yzs, sy, seed=1); b = spearman_ci_p(yzs, ps, seed=2); c = spearman_ci_p(sy, ps, seed=3)
    # kısmi Spearman (nüfus sabit)
    rxy, rxz, ryz = a[0], b[0], c[0]
    kis = (rxy - rxz * ryz) / np.sqrt((1 - rxz**2) * (1 - ryz**2))
    rows.append((ad, n, a, b, c, kis))
    for k in ("yüksek", "orta", "düşük"):
        v = [s[h] for h in harfler if anah[h]["katman"] == k]
        katman_rows.append((ad, k, len(v), np.mean(v) if v else float("nan"), np.mean(np.array(v)/n) if v else float("nan")))

f = lambda t: f"{t[0]:.3f} [{t[1]:.2f}; {t[2]:.2f}] (p={t[3]:.4f})"
o = ["### Tablo 1. YZ sırası ile sistem sırası ve yürüme nüfusu (%95 bootstrap AA; permütasyon p; 10 000 yeniden örnekleme, sabit tohum)", "",
     "| uzman | n | Spearman (sistem) | Spearman (yürüme nüfusu) | Spearman sistem–nüfus (aynı n konum) | kısmi Spearman YZ–sistem (nüfus sabit) |", "|---|---|---|---|---|---|"]
for ad, n, a, b, c, kis in rows:
    o.append(f"| {ad} | {n} | {f(a)} | {f(b)} | {f(c)} | {kis:.3f} |")
# 25 konum sistem–nüfus
H = list(anah); sy25 = np.array([anah[h]["sira"] for h in H], float); ps25 = pop_sira(H)
t25 = spearman_ci_p(sy25, ps25, seed=4)
o += ["", f"Sistem sırası – yürüme nüfusu, 25 konumun tamamı: n=25, Spearman {f(t25)}.", "",
      "İşaret: sıra 1 = en uygun / en yüksek nüfus; pozitif değer = uyum. Nüfus sırası 1 = en yüksek `nufus_10dk` (features/h3_ozellikler.parquet).", ""]
dog.append(f"- Sistem–nüfus 25 konum n=25; ayrıca Tablo 1'deki üç alt-küme değerleri ayrı hesaplandı.")

o += ["### Tablo 2. İkili YZ uyumu (ortak sıralanan konumlar)", "", "| çift | n (ortak) | Spearman |", "|---|---|---|"]
for (a1, (s1, _, _)), (a2, (s2, _, _)) in itertools.combinations(yz.items(), 2):
    ort = sorted(set(s1) & set(s2))
    t = spearman_ci_p([s1[h] for h in ort], [s2[h] for h in ort], seed=5)
    o.append(f"| {a1} – {a2} | {len(ort)} | {f(t)} |")
ort3 = sorted(set.intersection(*[set(v[0]) for v in yz.values()]))
o += ["", f"Üçünün de sıraladığı ortak konum sayısı: {len(ort3)}.", ""]

o += ["### Tablo 3. Katman bazında YZ sırasının ortalaması (düşük sayı = YZ daha uygun bulmuş)", "",
      "| uzman | katman | k (sıralanan) | ortalama sıra | ortalama sıra / n |", "|---|---|---|---|---|"]
for ad, k, m, ms, mp in katman_rows:
    o.append(f"| {ad} | {k} | {m} | {'-' if m==0 else f'{ms:.1f}'} | {'-' if m==0 else f'{mp:.2f}'} |")
dog.append("- Katman satırlarında k toplamı her uzman için n'ye eşit: " + str(all(sum(r[2] for r in katman_rows if r[0]==ad)==n for ad,n,*_ in rows)) + ".")
pathlib.Path(sys.argv[1]).write_text("\n".join(o) + "\n\n### Otomatik doğrulama çıktıları\n\n" + "\n".join(dog) + "\n", encoding="utf-8")
