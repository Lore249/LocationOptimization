"""Uzman paketi seçimi (saf fonksiyonlar). Kör değerlendirme için katmanlı seçim."""
import numpy as np

from mesafe import haversine_m


def uygun_mu(lat, lng, secili, min_m=500.0):
    """Aday nokta, seçili (lat, lng) listesindeki tüm noktalara >= min_m uzaktaysa True."""
    return all(haversine_m(lat, lng, a, b) >= min_m for a, b in secili)


def katmanli_sec(sira, lat, lng, nufus, rng, n_yuksek=15, n_orta=5, n_dusuk=5, min_m=500.0,
                 orta_aralik=(0.45, 0.55), dusuk_alt=0.90, dusuk_esik="evren"):
    """Dizi indeksleri döner: {'yuksek': [...], 'orta': [...], 'dusuk': [...], 'atlanan': {...}}.

    yuksek: sira sırasıyla ilk n_yuksek uygun hücre (min_m şartı); atlananlar sayılır.
    orta:   sira yüzdeliği (sira-1)/(n-1) orta_aralik içinde olanlardan rastgele (rng karışık sıra).
    dusuk:  yüzdelik >= dusuk_alt ve nufus >= ortanca olanlardan rastgele; dusuk_esik='evren' ise ortanca tüm
            evrenin, 'grup' ise yalnızca son-%10 grubunun nufus ortancasıdır.
    Atlanan = min_m şartı yüzünden reddedilen aday sayısı (katman başına).
    """
    sira = np.asarray(sira); lat = np.asarray(lat); lng = np.asarray(lng); nufus = np.asarray(nufus)
    n = len(sira)
    yuz = (sira - 1) / (n - 1)
    secili, sonuc, atlanan = [], {"yuksek": [], "orta": [], "dusuk": []}, {}

    def al(adaylar, hedef, ad):
        atl = 0
        for i in adaylar:
            if len(sonuc[ad]) == hedef:
                break
            if uygun_mu(lat[i], lng[i], secili, min_m):
                sonuc[ad].append(int(i)); secili.append((lat[i], lng[i]))
            else:
                atl += 1
        atlanan[ad] = atl

    al(np.argsort(sira, kind="stable"), n_yuksek, "yuksek")
    orta = np.where((yuz >= orta_aralik[0]) & (yuz <= orta_aralik[1]))[0]
    al(rng.permutation(orta), n_orta, "orta")
    alt = yuz >= dusuk_alt
    esik = np.median(nufus) if dusuk_esik == "evren" else np.median(nufus[alt])
    dus = np.where(alt & (nufus >= esik))[0]
    al(rng.permutation(dus), n_dusuk, "dusuk")
    sonuc["atlanan"] = atlanan
    return sonuc


def p_alt_kume(sira, nufus):
    """P = nufus >= aday evren ortancası. Döner (maske, p_yuzdelik): P içinde sıra konumu
    (rank_P - 1)/(|P| - 1), 0 = en yüksek skor, 1 = en düşük skor; P dışı NaN."""
    sira = np.asarray(sira); nufus = np.asarray(nufus)
    P = nufus >= np.median(nufus)
    yuz = np.full(len(sira), np.nan)
    idx = np.where(P)[0]
    r = np.argsort(np.argsort(sira[idx], kind="stable"), kind="stable")
    yuz[idx] = r / (len(idx) - 1)
    return P, yuz


def katmanli_sec_v2(sira, lat, lng, nufus, rng, min_m=2000.0, n_yuksek=15, n_orta=5, n_dusuk=5,
                    orta_aralik=(0.45, 0.55), dusuk_ust=0.10):
    """Düzeltme 1: tüm seçilmişler arası >= min_m.
    yuksek: aday evrende sıra sırasıyla açgözlü ilk n_yuksek uygun hücre.
    orta:   P içinde P-yüzdeliği orta_aralik olanlardan rastgele.
    dusuk:  P içinde skoru en düşük %10 (P-yüzdeliği >= 1 - dusuk_ust) olanlardan rastgele.
    Sıra: yuksek -> orta -> dusuk. Döner indeks listeleri ve atlanan sayıları."""
    sira = np.asarray(sira); lat = np.asarray(lat); lng = np.asarray(lng)
    P, yuz = p_alt_kume(sira, nufus)
    secili, sonuc, atlanan = [], {"yuksek": [], "orta": [], "dusuk": []}, {}

    def al(adaylar, hedef, ad):
        atl = 0
        for i in adaylar:
            if len(sonuc[ad]) == hedef:
                break
            if uygun_mu(lat[i], lng[i], secili, min_m):
                sonuc[ad].append(int(i)); secili.append((lat[i], lng[i]))
            else:
                atl += 1
        atlanan[ad] = atl

    al(np.argsort(sira, kind="stable"), n_yuksek, "yuksek")
    orta = np.where(P & (yuz >= orta_aralik[0]) & (yuz <= orta_aralik[1]))[0]
    al(rng.permutation(orta), n_orta, "orta")
    dus = np.where(P & (yuz >= 1 - dusuk_ust))[0]
    al(rng.permutation(dus), n_dusuk, "dusuk")
    sonuc["atlanan"] = atlanan
    sonuc["p_yuzdelik"] = yuz
    return sonuc


def en_yakin_komsu_m(lat, lng):
    """Her noktanın diğer noktalara en yakın mesafesi (m)."""
    lat = np.asarray(lat, dtype=float); lng = np.asarray(lng, dtype=float)
    D = haversine_m(lat[:, None], lng[:, None], lat[None, :], lng[None, :])
    np.fill_diagonal(D, np.inf)
    return D.min(axis=1)


def auc(pozitif_skor, negatif_skor):
    """Mann-Whitney AUC: P(pozitif skor > negatif skor) + 0,5 P(eşit)."""
    p = np.asarray(pozitif_skor, dtype=float); q = np.asarray(negatif_skor, dtype=float)
    g = (p[:, None] > q[None, :]).mean() + 0.5 * (p[:, None] == q[None, :]).mean()
    return float(g)


def yuksek_sec(sira, lat, lng, n=15, min_m=2000.0):
    """Aday evrende sıra sırasıyla açgözlü, >= min_m, ilk n indeks."""
    sira = np.asarray(sira); secili, idx = [], []
    for i in np.argsort(sira, kind="stable"):
        if len(idx) == n:
            break
        if uygun_mu(lat[i], lng[i], secili, min_m):
            idx.append(int(i)); secili.append((lat[i], lng[i]))
    return idx


def yakin_var_mi(lat, lng, secili, max_m):
    """Seçililerden en az birine <= max_m ise True."""
    return any(haversine_m(lat, lng, a, b) <= max_m for a, b in secili)


def nufus_bandi_sec(sira, lat, lng, nufus, yuksek, rng, min_m=2000.0, max_m=6000.0,
                    n_orta=5, n_dusuk=5, orta_aralik=(0.45, 0.55), dusuk_ust=0.10, yuzde=(10, 90), min_ic_m=None):
    """Düzeltme 2: yüksek verilir; B = nufus, yüksek katmanın nufus p10-p90 aralığında olan (yüksekler hariç) aday hücreler.
    orta: B yüzdeliği (0 = en yüksek skor) orta_aralik; dusuk: B yüzdeliği >= 1 - dusuk_ust.
    Her orta/düşük adayı yüksek katmana >= min_m, önceden seçilmiş orta/düşüklere >= min_ic_m (varsayılan min_m) ve en az bir seçiliye <= max_m olmalı. Sıra: orta -> dusuk; adaylar rastgele.
    Döner: dict(orta, dusuk, B_boyut, b_yuzdelik, atlanan, yeterli) ; yeterli False ise hedef sayıya ulaşılamadı."""
    sira = np.asarray(sira); lat = np.asarray(lat); lng = np.asarray(lng); nufus = np.asarray(nufus)
    lo, hi = np.percentile(nufus[yuksek], list(yuzde))
    B = (nufus >= lo) & (nufus <= hi)
    B[yuksek] = False
    idxB = np.where(B)[0]
    yuz = np.full(len(sira), np.nan)
    r = np.argsort(np.argsort(sira[idxB], kind="stable"), kind="stable")
    yuz[idxB] = r / (len(idxB) - 1)
    min_ic_m = min_m if min_ic_m is None else min_ic_m
    secili = [(lat[i], lng[i]) for i in yuksek]
    yuk_secili = list(secili)
    sonuc, atlanan = {"orta": [], "dusuk": []}, {}

    def al(adaylar, hedef, ad):
        atl = 0
        for i in adaylar:
            if len(sonuc[ad]) == hedef:
                break
            if (uygun_mu(lat[i], lng[i], yuk_secili, min_m) and uygun_mu(lat[i], lng[i], secili[len(yuk_secili):], min_ic_m)
                    and yakin_var_mi(lat[i], lng[i], secili, max_m)):
                sonuc[ad].append(int(i)); secili.append((lat[i], lng[i]))
            else:
                atl += 1
        atlanan[ad] = atl

    orta = np.where(B & (yuz >= orta_aralik[0]) & (yuz <= orta_aralik[1]))[0]
    al(rng.permutation(orta), n_orta, "orta")
    dus = np.where(B & (yuz >= 1 - dusuk_ust))[0]
    al(rng.permutation(dus), n_dusuk, "dusuk")
    return {"orta": sonuc["orta"], "dusuk": sonuc["dusuk"], "B_boyut": int(B.sum()), "b_yuzdelik": yuz,
            "atlanan": atlanan, "yeterli": len(sonuc["orta"]) == n_orta and len(sonuc["dusuk"]) == n_dusuk,
            "nufus_bandi": (float(lo), float(hi))}


def sizinti_olc(lat, lng, nufus, idx, n_yuksek=15):
    """idx: önce yüksek (n_yuksek), sonra diğerleri. Döner iki AUC (yön bağımsız nüfus) ve ortancalar."""
    idx = np.asarray(idx)
    nn = en_yakin_komsu_m(np.asarray(lat)[idx], np.asarray(lng)[idx])
    nuf = np.asarray(nufus, dtype=float)[idx]
    yk = np.arange(len(idx)) < n_yuksek
    a_nn = auc(-nn[yk], -nn[~yk]); a_nn = abs(a_nn - 0.5) + 0.5
    a_n = auc(nuf[yk], nuf[~yk]); a_n = abs(a_n - 0.5) + 0.5
    sl = {"yuksek": yk, "diger": ~yk}
    return {"auc_en_yakin_komsu": a_nn, "auc_nufus_yonsuz": a_n,   # ikisi de yön bağımsız (AUC*)
            "nn_ortanca_m": {"yuksek": float(np.median(nn[yk])), "orta": float(np.median(nn[n_yuksek:n_yuksek + 5])),
                             "dusuk": float(np.median(nn[n_yuksek + 5:]))},
            "nufus_ortanca": {"yuksek": float(np.median(nuf[yk])), "orta": float(np.median(nuf[n_yuksek:n_yuksek + 5])),
                              "dusuk": float(np.median(nuf[n_yuksek + 5:]))},
            "en_kucuk_cift_m": float(nn.min())}


def seed_ara(sira, lat, lng, nufus, seed=20261129, n_j=20, hedef=0.70, **kw):
    """j = 0..n_j-1: rng = seed + j ile nufus_bandi_sec; iki AUC < hedef olan ilk j; yoksa max(AUC) en küçük j.
    Döner (secilen_j, tablo, hedef_tuttu, sonuc_secilen, idx_secilen). Uygulanamayan j tabloda yeterli=False."""
    yuksek = yuksek_sec(sira, lat, lng)
    tablo, sonuclar = [], {}
    for j in range(n_j):
        r = nufus_bandi_sec(sira, lat, lng, nufus, yuksek, np.random.default_rng(seed + j), **kw)
        if not r["yeterli"]:
            tablo.append({"j": j, "yeterli": False, "n_orta": len(r["orta"]), "n_dusuk": len(r["dusuk"])}); continue
        idx = yuksek + r["orta"] + r["dusuk"]
        o = sizinti_olc(lat, lng, nufus, idx)
        o.update({"j": j, "yeterli": True, "max_auc": max(o["auc_en_yakin_komsu"], o["auc_nufus_yonsuz"])})
        tablo.append(o); sonuclar[j] = (r, idx)
    gecerli = [t for t in tablo if t["yeterli"]]
    if not gecerli:
        return None, tablo, False, None, None
    ilk = next((t for t in gecerli if t["max_auc"] < hedef), None)
    sec = ilk if ilk else min(gecerli, key=lambda t: t["max_auc"])
    j = sec["j"]
    return j, tablo, ilk is not None, sonuclar[j][0], sonuclar[j][1]


ADIMLAR = [  # gevşetme merdiveni (2 km alt sınır değişmez)
    {"adim": 0, "yuzde": (10, 90), "max_m": 6000.0},
    {"adim": 1, "yuzde": (5, 95), "max_m": 6000.0},
    {"adim": 2, "yuzde": (5, 95), "max_m": 10000.0},
    {"adim": 3, "yuzde": (5, 95), "max_m": 10000.0, "min_ic_m": 1000.0},   # SON adım (Revizyon 2): orta/düşük kendi aralarında >= 1 km
]


def merdiven_ara(sira, lat, lng, nufus, seed=20261129, n_j=20, hedef=0.70, adimlar=ADIMLAR):
    """Her adım için j = 0..n_j-1 dene; iki AUC* < hedef olan İLK (adım, j) kullanılır.
    Döner dict: tablo (tüm adım x j), secilen (adim, j, sonuc, idx) ya da None, hedef_tuttu, yuksek."""
    yuksek = yuksek_sec(sira, lat, lng)
    tablo, secilen = [], None
    for a in adimlar:
        for j in range(n_j):
            r = nufus_bandi_sec(sira, lat, lng, nufus, yuksek, np.random.default_rng(seed + j),
                                max_m=a["max_m"], yuzde=a["yuzde"], min_ic_m=a.get("min_ic_m"))
            t = {"adim": a["adim"], "j": j, "B_boyut": r["B_boyut"]}
            if not r["yeterli"]:
                t.update({"yeterli": False, "n_orta": len(r["orta"]), "n_dusuk": len(r["dusuk"])})
                tablo.append(t); continue
            idx = yuksek + r["orta"] + r["dusuk"]
            o = sizinti_olc(lat, lng, nufus, idx)
            t.update(o); t["yeterli"] = True
            t["max_auc"] = max(o["auc_en_yakin_komsu"], o["auc_nufus_yonsuz"])
            tablo.append(t)
            if secilen is None and t["max_auc"] < hedef:
                secilen = {"adim": a["adim"], "j": j, "sonuc": r, "idx": idx, "yuzde": a["yuzde"], "max_m": a["max_m"]}
    return {"tablo": tablo, "secilen": secilen, "hedef_tuttu": secilen is not None, "yuksek": yuksek}
