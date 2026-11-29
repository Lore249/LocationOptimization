"""Uzman paketi: seçim, metin, formlar, anahtar, sızıntı kontrolü. Harita ve zip YOK."""
import json
import pathlib
import re
import sys

import h3
import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from uzman import ADIMLAR, yuksek_sec, nufus_bandi_sec, katmanli_sec_v2, en_yakin_komsu_m, auc, p_alt_kume, merdiven_ara, sizinti_olc
from siralama import spearman
from mesafe import haversine_m

KOK = pathlib.Path(__file__).resolve().parents[1]
SEED = 20261129
FORMAT_ADI = {"indirim": "İndirim marketi", "supermarket": "Süpermarket", "mahalle_market": "Mahalle marketi"}
FORMATLAR = {"indirim": "İNDİRİM MARKETİ", "supermarket": "SÜPERMARKET", "mahalle_market": "MAHALLE MARKETİ"}
KATMAN_AD = {"yuksek": "yüksek", "orta": "orta", "dusuk": "düşük"}
# Kullanıcı kararı (2026-11-29): hedefi kıl payı tutturamayan supermarket için Adım 3, j = 18 kullanılır.
ZORLA = {"supermarket": (3, 18)}
YAZ_PAKET = {"supermarket"}   # yalnızca bu formatların paket klasörleri yeniden yazılır (diğerlerine dokunulmaz)
HARFLER = [chr(ord("A") + i) for i in range(25)]


def kenar_uzunlugu_m(h3_kimlikleri, n=2000, seed=1):
    """Örnek res-9 hücrelerinin köşelerinden Haversine ile ortalama kenar uzunluğu (m)."""
    L = []
    for c in pd.Series(list(h3_kimlikleri)).sample(n, random_state=seed):
        b = h3.cell_to_boundary(c)
        for i in range(6):
            (a1, o1), (a2, o2) = b[i], b[(i + 1) % 6]
            L.append(float(haversine_m(a1, o1, a2, o2)))
    return float(np.mean(L))


def harf_ata(n, siralar, seed=SEED, esik=0.10, kmax=1000):
    """Deterministik harf ataması: seed+k (k=0,1,...) ile karıştır, |Spearman(harf sırası, sistem sırası)| < esik
    olan İLK k'yı kullan. siralar: n elemanlı sistem sıraları (seçim sırasıyla). Döner: (perm, k, rho)."""
    siralar = np.asarray(siralar, dtype=float)
    for k in range(kmax):
        perm = np.random.default_rng(seed + k).permutation(n)
        rho = spearman(np.arange(n), siralar[perm])
        if abs(rho) < esik:
            return perm, k, rho
    raise RuntimeError("uygun k bulunamadı")


def yonerge(ad, konumlar, kenar_m):
    s = [f"# Konum değerlendirme formu", "",
         f"Aşağıdaki 25 konumu, yeni bir {ad} açmak için en uygundan (1) en uygunsuza (25) sıralayın. "
         "Ciro veya satış tahmini istemiyoruz; yerel bilginize göre göreli bir sıralama yeterli. "
         "Emin olmadığınız konumlara not düşebilirsiniz. Lütfen başka uzmanlarla konuşmadan doldurun.", "",
         f"Her konum, kenar uzunluğu yaklaşık {kenar_m:.0f} m olan altıgen bir hücrenin merkezidir (semt veya mahalle adı verilmemiştir). "
         "Formu (uzman-formu-N.csv) size verilen koda göre doldurun: uzman_sirasi sütununa 1-25 arası, her sayıyı bir kez kullanın.", "",
         "Haritalar: [uzman-haritasi.png](uzman-haritasi.png) (genel görünüm), "
         "[uzman-yakin-gorunum.png](uzman-yakin-gorunum.png) (her konum için yakın çevre).", "",
         "| Harf | Enlem | Boylam | Harita |", "|---|---|---|---|"]
    for k in konumlar:
        la, ln = f"{k['lat']:.5f}", f"{k['lng']:.5f}"
        s.append(f"| {k['harf']} | {la} | {ln} | [Google Maps](https://www.google.com/maps?q={la},{ln}) |")
    return "\n".join(s) + "\n"


def sizinti_kontrol(klasor, h3_kimlikleri, sira_degerleri_yok=True):
    """Paket klasöründeki metin dosyalarını tarar; ihlal listesi döner."""
    yasak = re.compile(r"\b(skor\w*|katman\w*|y[uü]ksek\w*|orta\w*|d[uü][sş][uü]k\w*|bile[sş]en\w*)\b", re.I)
    ihlal = []
    for p in sorted(klasor.rglob("*")):
        if p.suffix.lower() not in (".md", ".csv", ".txt", ".json"):
            continue
        t = p.read_text(encoding="utf-8-sig")
        for m in yasak.finditer(t):
            ihlal.append((p.name, "yasak_kelime", m.group(0)))
        for m in re.finditer(r"s[ıi]ra\w*", t, re.I):
            if m.group(0).lower() not in ("sıralayın", "sıralama", "sirasi"):
                ihlal.append((p.name, "sira_kelimesi", m.group(0)))
        for h in h3_kimlikleri:
            if h in t:
                ihlal.append((p.name, "h3_kimlik", h))
        if re.search(r"\b8[0-9a-f]{14}\b", t):
            ihlal.append((p.name, "h3_deseni", ""))
    return ihlal


def main():
    oz = pd.read_parquet(KOK / "features" / "h3_ozellikler.parquet")[["h3", "nufus_10dk"]]
    ozet, secim_json, anahtar_json, anahtar_md = {}, {}, {}, ["# Uzman anahtarı (UZMANA GİTMEZ)", "",
        "Düzeltme 2 (2026-11-29): format başına adım/j aşağıda. Adım 0-3: B = yüksek katman nufus_10dk bandı; orta/düşük B içi yüzdelik (0 = en yüksek skor). Düzeltme 1 (2 km) kullanılan formatta yüzdelik P (nufus >= aday evren ortancası) içindedir. AUC* = |AUC-0,5|+0,5. Aday evren sırası = models/skor_<format>.parquet sira.", "", "Paketler arası aynı harf aynı konum değildir (her pakette harfler ayrı karıştırıldı). "
        "Bu dosya paket klasörlerinin ve zip'lerin dışındadır; uzmanlarla paylaşılmaz.", ""]
    tum_h3 = set()
    KENAR_M = round(kenar_uzunlugu_m(oz['h3']), -1)
    print('kenar_m', KENAR_M)
    for fmt, ad in FORMATLAR.items():
        s = pd.read_parquet(KOK / "models" / f"skor_{fmt}.parquet").merge(oz, on="h3", how="left")
        tum_h3 |= set(s["h3"])
        argl = (s["sira"].to_numpy(), s["lat"].to_numpy(), s["lng"].to_numpy(), s["nufus_10dk"].to_numpy())
        P, pyuz = p_alt_kume(s["sira"].to_numpy(), s["nufus_10dk"].to_numpy())
        mv = merdiven_ara(*argl)
        sc = mv["secilen"]
        if fmt in ZORLA:
            ad_, j_ = ZORLA[fmt]; a_ = ADIMLAR[ad_]
            yk_ = yuksek_sec(argl[0], argl[1], argl[2])
            rz = nufus_bandi_sec(*argl, yk_, np.random.default_rng(SEED + j_), max_m=a_["max_m"], yuzde=a_["yuzde"], min_ic_m=a_.get("min_ic_m"))
            assert rz["yeterli"]
            sc = {"adim": ad_, "j": j_, "sonuc": rz, "idx": yk_ + rz["orta"] + rz["dusuk"]}
        if sc is not None:   # Düzeltme 2 (merdiven): hedef tuttu
            idxs = list(sc["idx"]); adim_ad = f"Adım {sc['adim']}"; jj = sc["j"]
            bz = sc["sonuc"]["b_yuzdelik"]; B_boyut = sc["sonuc"]["B_boyut"]; uyari = True if fmt in ZORLA else None
            bz_ad = "B"
        else:   # hedef tutmadı: Düzeltme 1 (2 km) seçimi; sızıntı uyarısı yalnızca anahtar/rapora
            rd1 = katmanli_sec_v2(*argl, np.random.default_rng(SEED), min_m=2000.0)
            idxs = rd1["yuksek"] + rd1["orta"] + rd1["dusuk"]; adim_ad = "Düzeltme 1 (2 km)"; jj = None
            bz = pyuz; B_boyut = int(P.sum()); bz_ad = "P"
            uyari = True
        assert len(idxs) == 25
        olcum = sizinti_olc(argl[1], argl[2], argl[3], idxs)
        olcum.update({"adim": adim_ad, "j": jj, "B_veya_P_boyut": B_boyut, "yuksek_en_buyuk_sira": int(argl[0][idxs[:15]].max()),
                      "orta_aday_evren_sira_araligi": [int(argl[0][idxs[15:20]].min()), int(argl[0][idxs[15:20]].max())],
                      "dusuk_aday_evren_sira_araligi": [int(argl[0][idxs[20:]].min()), int(argl[0][idxs[20:]].max())],
                      "hedef_tuttu": bool(max(olcum["auc_en_yakin_komsu"], olcum["auc_nufus_yonsuz"]) < 0.70),
                      "sizinti_uyarisi": bool(uyari)})
        pyuz = bz
        r = {"yuksek": idxs[:15], "orta": idxs[15:20], "dusuk": idxs[20:]}
        katman = {i: k for k in ("yuksek", "orta", "dusuk") for i in r[k]}
        idx0 = np.array(list(katman))
        kume_once = set(s.loc[idx0, "h3"])
        perm, k_kullanilan, rho_k = harf_ata(len(idx0), s.loc[idx0, "sira"].to_numpy())
        idx = idx0[perm]
        assert set(s.loc[idx, "h3"]) == kume_once   # harf ataması seçimi değiştirmez
        assert len(idx) == 25 and len(set(idx.tolist())) == 25
        konumlar = [{"harf": HARFLER[j], "h3": s.at[i, "h3"], "lat": float(s.at[i, "lat"]), "lng": float(s.at[i, "lng"])}
                    for j, i in enumerate(idx)]
        secim_json[fmt] = [{k: v for k, v in x.items()} for x in konumlar]
        satirlar = []
        for j, i in enumerate(idx):
            row = s.loc[i]
            satirlar.append({"harf": HARFLER[j], "h3": row.h3, "lat": float(row.lat), "lng": float(row.lng),
                             "katman": KATMAN_AD[katman[i]], "skor": float(row.skor), "sira": int(row.sira),
                             "sira_p5": float(row.sira_p5), "sira_p95": float(row.sira_p95), "p_ilk20": float(row.p_ilk20),
                             "aday_evren_sirasi": int(row.sira), "adim": adim_ad, "j": jj, "auc_en_yakin_komsu": olcum["auc_en_yakin_komsu"], "auc_nufus": olcum["auc_nufus_yonsuz"], "yuzdelik_kaynagi": bz_ad, "B_P_icinde_yuzdelik": (None if np.isnan(pyuz[i]) else float(pyuz[i]))})
        anahtar_json[fmt] = satirlar
        rho = spearman(np.arange(25), [x["sira"] for x in satirlar])
        ozet[fmt] = {"katman_sayilari": {KATMAN_AD[k]: len(r[k]) for k in ("yuksek", "orta", "dusuk")},
                     "harf_sira_spearman": rho, "k": k_kullanilan, "rho_k": rho_k,
                     "h3_kumesi_ayni": True, "adim": adim_ad, "j": jj, "B_veya_P_boyut": B_boyut,
                     "nufus_ortanca_evren": float(np.median(argl[3])), "olcum": olcum}
        klasor = KOK / "reports" / "uzman-paketi" / fmt
        klasor.mkdir(parents=True, exist_ok=True)
        if fmt in YAZ_PAKET:
            (klasor / "uzman-paketi.md").write_text(yonerge(ad, konumlar, KENAR_M), encoding="utf-8")
        for u in (range(1, 6) if fmt in YAZ_PAKET else []):
            L = [f"Format: {FORMAT_ADI[fmt]}", f"Uzman kodu: U{u}", "harf,uzman_sirasi,not"] + [f"{h},," for h in HARFLER]
            (klasor / f"uzman-formu-{u}.csv").write_text("\n".join(L) + "\n", encoding="utf-8-sig", newline="\n")
        satir_ust = f"Seçim: {adim_ad}" + (f", j = {jj}" if jj is not None else "") + f"; AUC* en yakın komşu {olcum['auc_en_yakin_komsu']:.3f}, AUC* nüfus {olcum['auc_nufus_yonsuz']:.3f}; {bz_ad} boyutu {B_boyut}; harf ataması k = {k_kullanilan}, rho = {rho_k:.4f}."
        if uyari:
            satir_ust += (f" UYARI: {fmt} paketinde konumsal ve nüfus sızıntısı riski var: hedef (< 0,70) kıl payı tutmadı "
                          f"(AUC* {olcum['auc_en_yakin_komsu']:.3f} / {olcum['auc_nufus_yonsuz']:.3f}); "
                          "bu paketten elde edilecek uzman uyumu yapay yüksek olabilir. (Uyarı pakete yazılmaz.)")
        anahtar_md += [f"## {fmt}", "", satir_ust, "", "| harf | h3 | lat | lng | katman | skor | aday evren sırası | B/P içi yüzdelik | sira_p5 | sira_p95 | p_ilk20 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for x in satirlar:
            anahtar_md.append(f"| {x['harf']} | {x['h3']} | {x['lat']:.5f} | {x['lng']:.5f} | {x['katman']} | {x['skor']:.4f} | {x['sira']} | {('-' if x['B_P_icinde_yuzdelik'] is None else format(x['B_P_icinde_yuzdelik'], '.3f'))} | {x['sira_p5']:.0f} | {x['sira_p95']:.0f} | {x['p_ilk20']:.2f} |")
        anahtar_md.append("")
    (KOK / "models" / "uzman-secim.json").write_text(json.dumps(secim_json, ensure_ascii=False, indent=1), encoding="utf-8")
    (KOK / "models" / "uzman-anahtar.json").write_text(json.dumps(anahtar_json, ensure_ascii=False, indent=1), encoding="utf-8")
    (KOK / "reports" / "uzman-anahtar.md").write_text("\n".join(anahtar_md), encoding="utf-8")
    (KOK / "models" / "uzman-sizinti.json").write_text(json.dumps({k: v["olcum"] for k, v in ozet.items()}, ensure_ascii=False, indent=1), encoding="utf-8")
    ihlal = sizinti_kontrol(KOK / "reports" / "uzman-paketi", tum_h3)
    ozet["sizinti_ihlal_sayisi"] = len(ihlal)
    ozet["sizinti_ihlaller"] = ihlal
    print(json.dumps(ozet, ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
