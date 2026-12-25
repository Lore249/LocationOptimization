"""Faz 5 Adım 5.3d: iş türüne özgü fark gösterimi (karar 29). Endeksin YERİNE GEÇMEZ; endeks dosyalarını, ağırlıkları ve
profilleri değiştirmez, yalnızca okur. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir. Ciro/satış/yaya sayısı değildir.

Kullanım: python tools/endeks_rapor.py --sehir istanbul  (özgü fark raporunu da üretir)
Okur: features/endeks_<sehir>_<is_turu>.parquet (ham_*, p_*, endeks, sira, lat, lng, adm2_pcode), models/profiller/*.json,
data/islenmis/ilce_kapsam_<sehir>.csv. Yazar: models/endeks_ozgu_fark_<sehir>.json, reports/endeks-ozgu-fark-<sehir>.md.

Tanımlar
- Ortak bileşen: ham sütun değerleri, üç profilden (kafe-restoran, ticari ofis, yazılım ofisi) en az birinin başka bir bileşeniyle
  BİREBİR aynı (sütun adı değil değer eşitliği; ör. ofis sayımı iki profilde farklı adla aynı sütundur). Özgü: hiçbiriyle aynı değil.
- Özgü alt skor: yalnızca özgü bileşenler, profildeki ağırlıklar bu alt küme içinde 1'e normalize; normalize bileşen
  (yüzdelik) değerleriyle ağırlıklı toplam; aday içinde yüzdelik x 100.
- Göreli fark: endeks_i - ortalama(endeks_j, j != i), endeks 0-100 (puan)."""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import sehir as sh
from siralama import spearman, yuzdelik_sira
from skor import agirlik_oynat, agirlikli_toplam, sira_min

# Metin karar 51 ile güncellendi (karar 48 metninin yerine geçer; karar 29'un eski cümlesi de değişmişti).
KARAR29_CUMLE = ("Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; "
                 "iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). "
                 "Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); "
                 "göreli, doğrulanmamış bir ön eleme göstergesidir.")
UC = ["kafe_restoran", "ticari_ofis", "yazilim_ofisi"]
K = 20
TEK_POI_YUZDELIKLER = (20, 90)
SEED, N_DENEME, ARALIK = 20261208, 1000, (0.8, 1.2)


# ---------------- saf fonksiyonlar ----------------
def ortak_ozgu_ayrimi(ham):
    """ham: {profil: {bileşen: ham sütun dizisi}}. Her (profil, bileşen) için başka bir profilde değer olarak birebir
    aynı sütunu bulur. Döner: {profil: {bileşen: [(diğer_profil, diğer_bileşen), ...]}}; boş liste = özgü."""
    out = {}
    for p, bil in ham.items():
        out[p] = {}
        for ad, x in bil.items():
            esler = []
            for q, bil2 in ham.items():
                if q == p:
                    continue
                for ad2, y in bil2.items():
                    if np.array_equal(np.asarray(x, dtype=float), np.asarray(y, dtype=float)):
                        esler.append((q, ad2))
            out[p][ad] = esler
    return out


def ozgu_alt_skor(P, w, idx):
    """P: (n, k) normalize bileşenler, w: (k,) profil ağırlıkları, idx: özgü sütun indeksleri.
    Döner (alt kümede 1'e normalize ağırlık, ham toplam, skor 0-100, sıra). Özgü bileşen yoksa hata."""
    P = np.asarray(P, dtype=float)
    w = np.asarray(w, dtype=float)
    idx = list(idx)
    if not idx:
        raise en.EndeksHatasi("özgü bileşen yok; özgü alt skor tanımsız")
    if w[idx].sum() <= 0:
        raise en.EndeksHatasi("özgü bileşenlerin ağırlık toplamı sıfır")
    ws = w[idx] / w[idx].sum()
    ham = agirlikli_toplam(P[:, idx], ws)
    return ws, ham, 100.0 * yuzdelik_sira(ham), sira_min(ham)


def goreli_fark(E, i):
    """E: (profil, n) endeks (0-100). endeks_i - ortalama(diğer profiller)."""
    E = np.asarray(E, dtype=float)
    diger = np.delete(E, i, axis=0)
    return E[i] - diger.mean(axis=0)


def tek_poi_sicramasi(ham_skor, p_bilesen, sayim, w_bilesen, q):
    """Tek bir bileşenin ham sayımı 0'dan 1'e çıkınca endeksin önce/sonra değeri (açıklayıcı ölçü; endeksi değiştirmez).
    ham_skor: (n) ham ağırlıklı toplam; p_bilesen: (n) o bileşenin normalize değeri; sayim: (n) bileşenin ham sayımı;
    w_bilesen: bileşen ağırlığı; q: ham skor dağılımının yüzdeliği (0-100).
    Sayım 0 ve 1 olan hücrelerde normalize değer tek olmalıdır (monoton dönüşüm). Ham skor artışı = w * (p1 - p0).
    Referans hücre: ham skoru dağılımın q. yüzdeliğine (np.percentile) eşit, dağılıma eklenen bir hücredir; önce/sonra endeks
    100 x yuzdelik_sira ile bu eklenmiş dağılımda hesaplanır. Gerçek hücre çapraz kontrolü: sayımı 0 olan hücrelerden endeksi
    q'ya en yakın olan (bağda ilk indeks); diğer hücrelerin normalize değerlerinin tek hücre kaymasıyla değişmesi yok sayılır."""
    h = np.asarray(ham_skor, dtype=float)
    p = np.asarray(p_bilesen, dtype=float)
    x = np.asarray(sayim, dtype=float)
    if not (0.0 <= q <= 100.0):
        raise en.EndeksHatasi(f"yüzdelik 0-100 aralığında olmalı: {q}")
    p0, p1 = p[x == 0], p[x == 1]
    if len(p0) == 0 or len(p1) == 0:
        raise en.EndeksHatasi("sayımı 0 ve 1 olan hücre bulunamadı")
    if not (np.allclose(p0, p0[0]) and np.allclose(p1, p1[0])):
        raise en.EndeksHatasi("aynı sayımda normalize değer tek değil (dönüşüm monoton değil)")
    delta = float(w_bilesen) * float(p1[0] - p0[0])
    v = float(np.percentile(h, q))
    once = float(100.0 * yuzdelik_sira(np.append(h, v))[-1])
    sonra = float(100.0 * yuzdelik_sira(np.append(h, v + delta))[-1])
    e = 100.0 * yuzdelik_sira(h)
    aday = np.where(x == 0)[0]
    c = int(aday[np.argmin(np.abs(e[aday] - q))])
    h2 = h.copy()
    h2[c] += delta
    return {"yuzdelik": float(q), "ham_artis": delta, "once": once, "sonra": sonra,
            "gercek_hucre_once": float(e[c]), "gercek_hucre_sonra": float(100.0 * yuzdelik_sira(h2)[c])}


def yuvarla_tam(x):
    """Yarım yukarı tam sayıya yuvarlama (rapor metni için)."""
    return int(np.floor(float(x) + 0.5))


def ilk_k(skor, k=K):
    """Skora göre ilk k indeks (bağlarda hücre sırası, stabil)."""
    return np.argsort(-np.asarray(skor, dtype=float), kind="stable")[:k]


def ortusme(a, b):
    return len(set(map(int, a)) & set(map(int, b)))


# ---------------- hesap ----------------
def _ilce_adlari(kok, sehir):
    import endeks_calistir as ec
    return ec.ilce_adlari(kok, kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv")


def hesapla(kok, sehir, profiller=UC, n=N_DENEME, seed=SEED, aralik=ARALIK, k=K):
    kok = pathlib.Path(kok)
    D, PR, ham, P, W, adlar = {}, {}, {}, {}, {}, {}
    for ad in profiller:
        D[ad] = pd.read_parquet(kok / "features" / f"endeks_{sehir}_{ad}.parquet")
        PR[ad] = en.profil_oku(kok / "models/profiller" / f"{ad}.json")
        bil = PR[ad]["bilesenler"]
        adlar[ad] = [b["ad"] for b in bil]
        W[ad] = np.array([b["agirlik"] for b in bil], dtype=float)
        ham[ad] = {a: D[ad][f"ham_{a}"].to_numpy(dtype=float) for a in adlar[ad]}
        P[ad] = np.column_stack([D[ad][f"p_{a}"].to_numpy(dtype=float) for a in adlar[ad]])
    h3 = D[profiller[0]]["h3"].to_numpy()
    for ad in profiller:
        if not (D[ad]["h3"].to_numpy() == h3).all():
            raise en.EndeksHatasi("endeks dosyalarında hücre sırası farklı")
        # profil ağırlığı/normalize bileşenden yeniden kurulan endeks parquet ile uyuşmalı (okuma tutarlılığı)
        yeni = 100.0 * yuzdelik_sira(agirlikli_toplam(P[ad], W[ad]))
        if not np.allclose(yeni, D[ad]["endeks"].to_numpy(), atol=1e-9):
            raise en.EndeksHatasi(f"{ad}: profil ağırlıkları ile endeks parquet'i uyuşmuyor")
    ayrim = ortak_ozgu_ayrimi(ham)
    adm = D[profiller[0]]["adm2_pcode"].to_numpy()
    ilce = _ilce_adlari(kok, sehir)
    lat, lng = D[profiller[0]]["lat"].to_numpy(), D[profiller[0]]["lng"].to_numpy()
    E = np.vstack([D[ad]["endeks"].to_numpy(dtype=float) for ad in profiller])
    esira = {ad: D[ad]["sira"].to_numpy() for ad in profiller}

    def satir_ortak(i, sira_listesi, ws, idx, ad, deger, sira_aralik, kalma):
        """İlk k listesindeki her hücre için ortak çıktı sözlükleri."""
        rows = []
        Pi = P[ad]
        kat = Pi[:, idx] * ws[None, :]
        for r, c in enumerate(sira_listesi):
            j = int(np.argmax(kat[c]))
            kod = adm[c]
            ad_tr, _, kap = ilce.get(kod, ("?", "?", "?")) if isinstance(kod, str) else ("?", "?", "?")
            rows.append({"h3": str(h3[c]), "ilce": ad_tr, "ilce_kapsam": kap, "lat": float(lat[c]), "lng": float(lng[c]),
                         "endeks_sirasi": int(esira[ad][c]), "deger": float(deger[c]),
                         "sira_p5": float(sira_aralik[0][r]), "sira_p95": float(sira_aralik[1][r]), "ilk20_kalma": float(kalma[r]),
                         "en_buyuk_ozgu_katki": {"bilesen": adlar[ad][idx[j]], "deger": float(kat[c, j])}})
        return rows

    sonuc = {"meta": {"sehir": sehir, "seed": seed, "deneme": n, "aralik": list(aralik), "k": k, "aday": int(len(h3)),
                      "uyari": "Endeksin yerine geçmez; ağırlıklar ve endeks değişmedi; açıklayıcı ayrıştırmadır, kanıt veya doğrulama değildir. Ciro/satış/yaya sayısı değildir.",
                      "karar29": KARAR29_CUMLE},
             "ayrim": {}, "ozgu": {}, "fark": {}, "ortusme": {}}
    ilk_endeks = {ad: ilk_k(D[ad]["ham_skor"].to_numpy(), k) for ad in profiller}
    ilk_ozgu, ilk_fark = {}, {}
    # --- özgü alt skor
    for i, ad in enumerate(profiller):
        idx = [j for j, a in enumerate(adlar[ad]) if not ayrim[ad][a]]
        ws, oham, oskor, osira = ozgu_alt_skor(P[ad], W[ad], idx)
        ar = en.sira_araligi(P[ad][:, idx], ws, n, seed + i, aralik[0], aralik[1], k=k)
        assert np.array_equal(ar["sira"], osira)
        top = ilk_k(oham, k)
        ilk_ozgu[ad] = top
        rows = satir_ortak(i, top, ws, idx, ad, oskor, (ar["p5"][top], ar["p95"][top]), ar["p_ilk20"][top])
        for r, c in enumerate(top):
            rows[r]["sira"] = int(osira[c])
        sonuc["ayrim"][ad] = [{"bilesen": a, "sutun": f"ham_{a}", "agirlik": float(W[ad][j]),
                               "sinif": "ortak" if ayrim[ad][a] else "ozgu",
                               "ayni_sutun": [f"{q}.{b}" for q, b in ayrim[ad][a]],
                               "ozgu_alt_kume_agirligi": float(ws[idx.index(j)]) if j in idx else None}
                              for j, a in enumerate(adlar[ad])]
        e_il = ilk_endeks[ad]
        sonuc["ozgu"][ad] = {
            "ozgu_agirlik_payi": float(W[ad][idx].sum()), "ozgu_bilesenler": [adlar[ad][j] for j in idx],
            "spearman_endeks": spearman(oham, D[ad]["ham_skor"].to_numpy()),
            "ilk20_endeks_ortusme": ortusme(top, e_il),
            "ayirt_edilemez_sayisi": int(ar["ayirt_edilemez"].sum()),
            "ilk20": rows}
    # --- göreli fark (ağırlık oynatma: her profil kendi çarpan akışıyla, seed + profil sırası)
    nP = len(profiller)
    base = [goreli_fark(E, i) for i in range(nP)]
    secili = [ilk_k(base[i], k) for i in range(nP)]
    sira_f = [sira_min(base[i]) for i in range(nP)]
    Wt = [agirlik_oynat(W[ad], n, seed + i, aralik[0], aralik[1]) for i, ad in enumerate(profiller)]
    R = [np.empty((k, n), dtype=np.int32) for _ in range(nP)]
    for t in range(n):
        Et = np.vstack([100.0 * yuzdelik_sira(agirlikli_toplam(P[ad], Wt[i][t])) for i, ad in enumerate(profiller)])
        for i in range(nP):
            R[i][:, t] = sira_min(goreli_fark(Et, i))[secili[i]]
    for i, ad in enumerate(profiller):
        idx = [j for j, a in enumerate(adlar[ad]) if not ayrim[ad][a]]
        ws = W[ad][idx] / W[ad][idx].sum()
        top = secili[i]
        ilk_fark[ad] = top
        p5, p95 = np.percentile(R[i], 5, axis=1), np.percentile(R[i], 95, axis=1)
        kalma = (R[i] <= k).mean(axis=1)
        rows = satir_ortak(i, top, ws, idx, ad, base[i], (p5, p95), kalma)
        for r, c in enumerate(top):
            rows[r]["sira"] = int(sira_f[i][c])
        sonuc["fark"][ad] = {"spearman_endeks": spearman(base[i], E[i]),
                             "ilk20_endeks_ortusme": ortusme(top, ilk_endeks[ad]),
                             "fark_min_maks_ilk20": [float(base[i][top].min()), float(base[i][top].max())],
                             "ilk20": rows}
    # --- profiller arası örtüşme
    def tablo(listeler):
        out = {}
        for a in range(nP):
            for b in range(a + 1, nP):
                out[f"{profiller[a]}|{profiller[b]}"] = ortusme(listeler[profiller[a]], listeler[profiller[b]])
        out["uc_ortak"] = len(set.intersection(*[set(map(int, listeler[x])) for x in profiller]))
        out["birlesim"] = len(set.union(*[set(map(int, listeler[x])) for x in profiller]))
        return out
    sonuc["ortusme"] = {"endeks": tablo(ilk_endeks), "ozgu": tablo(ilk_ozgu), "fark": tablo(ilk_fark)}
    # özgü alt skorlar arası ve endeksler arası Spearman (tüm aday)
    ozgu_tum = {}
    for ad in profiller:
        idx = [j for j, a in enumerate(adlar[ad]) if not ayrim[ad][a]]
        ozgu_tum[ad] = ozgu_alt_skor(P[ad], W[ad], idx)[1]
    sp = {"endeks": {}, "ozgu": {}}
    for a in range(nP):
        for b in range(a + 1, nP):
            key = f"{profiller[a]}|{profiller[b]}"
            sp["endeks"][key] = spearman(D[profiller[a]]["ham_skor"], D[profiller[b]]["ham_skor"])
            sp["ozgu"][key] = spearman(ozgu_tum[profiller[a]], ozgu_tum[profiller[b]])
    sonuc["spearman_profiller_arasi"] = sp
    # tek POI sıçraması örneği (yazılım ofisi, sektor_kumesi 0 -> 1); endeksi değiştirmez, açıklayıcıdır
    sonuc["tek_poi_ornek"] = None
    if "yazilim_ofisi" in profiller and "sektor_kumesi" in adlar["yazilim_ofisi"]:
        ad = "yazilim_ofisi"
        j = adlar[ad].index("sektor_kumesi")
        sonuc["tek_poi_ornek"] = {
            "profil": ad, "bilesen": "sektor_kumesi", "agirlik": float(W[ad][j]),
            "yuzdelikler": {str(q): tek_poi_sicramasi(D[ad]["ham_skor"].to_numpy(dtype=float), P[ad][:, j], ham[ad]["sektor_kumesi"], W[ad][j], q)
                            for q in TEK_POI_YUZDELIKLER}}
    return sonuc


# ---------------- rapor ----------------
ISIM = {"kafe_restoran": "Kafe-restoran", "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}


def _tablo_ilk20(er, rows, deger_baslik, deger_ondalik):
    L = [f"| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | Endeksteki sırası | {deger_baslik} | En büyük özgü katkı | İlk 20'de kalma |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        k = r["en_buyuk_ozgu_katki"]
        L.append(f"| {r['sira']} | {er.aralik_metni(r['sira_p5'], r['sira_p95'])} | {er.ilce_etiket(r)} | {er.tr(r['lat'], 5)} | {er.tr(r['lng'], 5)} | "
                 f"{er.bin_(r['endeks_sirasi'])} | {er.tr(r['deger'], deger_ondalik)} | {k['bilesen']} {er.tr(k['deger'], 3)} | {er.tr(r['ilk20_kalma'])} |")
    return L


def tek_poi_cumle(ornek):
    """Bölüm 2 örnek cümlesi (kullanıcı kararı 2026-12-10); sayılar tek_poi_sicramasi çıktısından gelir. ornek None ise sayısız cümle."""
    kul = "tek bir POI'nin endeks puanını bu kadar değiştirebildiği hücreler"
    if not ornek:
        return (f"Göreli fark ilk 20 listeleri, {kul} içerebilir; bu yüzden hücre tablosu verilmedi ve fark listesi yer önerisi değildir.")
    y = ornek["yuzdelikler"]
    a, b = y[str(TEK_POI_YUZDELIKLER[0])], y[str(TEK_POI_YUZDELIKLER[1])]
    r = yuvarla_tam
    ok = "\u2192"
    return (f"Göreli fark ilk 20 listeleri, {kul} içerir (örnek: {r(a['once'])} {ok} {r(a['sonra'])}); bu yüzden hücre tablosu verilmedi "
            f"ve tablo yer önerisi değildir. Örnek hesabı: yazılım ofisi profilinde `sektor_kumesi` sayımı 0 {ok} 1 olan bir hücrenin endeksi (önce {ok} sonra), ham skor dağılımının "
            f"{TEK_POI_YUZDELIKLER[0]}. yüzdeliğinde {r(a['once'])} {ok} {r(a['sonra'])} ({TEK_POI_YUZDELIKLER[1]}. yüzdeliğinde {r(b['once'])} {ok} {r(b['sonra'])}) olarak ölçülür "
            f"(ağırlık {str(ornek['agirlik']).replace('.', ',')}; ham skor artışı yaklaşık {str(round(a['ham_artis'], 3)).replace('.', ',')}). Sayılar tam sayıya yuvarlanmıştır; "
            f"yüzdelik referans hücresi dağılıma eklenmiş sanal bir hücredir, sayımı 0 olan en yakın gerçek hücreyle çapraz kontrol (önce {ok} sonra, o hücrenin kendi endeksi): "
            f"{TEK_POI_YUZDELIKLER[0]}. yüzdelikte {r(a['gercek_hucre_once'])} {ok} {r(a['gercek_hucre_sonra'])}, "
            f"{TEK_POI_YUZDELIKLER[1]}. yüzdelikte {r(b['gercek_hucre_once'])} {ok} {r(b['gercek_hucre_sonra'])}.")


def _tek_poi_paragraf(er, ornek):
    return tek_poi_cumle(ornek) + "\n"


def rapor(s, ad_tr):
    import endeks_rapor as er
    sehir = s["meta"]["sehir"]
    prof = list(s["ozgu"])
    L = [f"# İş türüne özgü fark gösterimi ({ad_tr}): kafe-restoran, ticari ofis, yazılım ofisi\n"]
    L.append("Üretici: `tools/endeks_ozgu.py` (çağıran: `tools/endeks_rapor.py`); kaynak: `features/endeks_{0}_<is_turu>.parquet` ve `models/profiller/*.json`; "
             "ek veri: `models/endeks_ozgu_fark_{0}.json`. Hücre = H3 çözünürlük 9; sıra 1 = en yüksek.\n".format(sehir))
    L.append("**Ne değildir:** Bu gösterim endeksin yerine geçmez. Endeks, ağırlıklar, profiller ve sıralar değişmedi (karar 29, seçenek c); bu rapor onları yalnızca okur. "
             "Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir. Çıktılar göreli sıralamadır; ciro, satış veya gerçek yaya sayısı değildir.\n")
    L.append(KARAR29_CUMLE + "\n")
    L.append("**Tanımlar.** *Ortak bileşen:* ham sütun değerleri, üç profilden birinin başka bir bileşeniyle birebir aynı olan bileşendir (sütun adı değil değer eşitliği; "
             "ör. ofis sayımı iki profilde farklı adla aynı sütundur). *Özgü bileşen:* hiçbir diğer profilde birebir aynı sütunu olmayan bileşendir. "
             "*Özgü alt skor:* yalnızca özgü bileşenlerin, profildeki ağırlıklar bu alt küme içinde 1'e normalize edilerek hesaplanan ağırlıklı toplamının aday hücreler içindeki yüzdeliği (0-100). "
             "*Göreli fark:* endeks_i − ortalama(diğer iki profilin endeksi), endeks puanı olarak (0-100 ölçeğinde fark; yüzdelik değil).\n")
    L.append("## 1. Ortak ve özgü bileşenler (kodla belirlendi)\n")
    for ad in prof:
        z = s["ozgu"][ad]
        L.append(f"**{ISIM[ad]}**\n")
        L.append("| Bileşen | Profil ağırlığı | Sınıf | Birebir aynı sütun (profil.bileşen) | Özgü alt kümede normalize ağırlık |")
        L.append("|---|---|---|---|---|")
        for b in s["ayrim"][ad]:
            L.append(f"| {b['bilesen']} | {er.tr(b['agirlik'])} | {'ortak' if b['sinif'] == 'ortak' else 'özgü'} | "
                     f"{', '.join(b['ayni_sutun']) if b['ayni_sutun'] else '-'} | {'-' if b['ozgu_alt_kume_agirligi'] is None else er.tr(b['ozgu_alt_kume_agirligi'], 3)} |")
        L.append(f"\nÖzgü bileşenler: {', '.join(z['ozgu_bilesenler'])}; profil ağırlığının özgü payı {er.tr(z['ozgu_agirlik_payi'])}.\n")
    L.append("## 2. Özet\n")
    L.append("| Profil | Özgü ağırlık payı | Özgü alt skor – endeks Spearman (tüm aday) | Özgü ilk 20 ∩ endeks ilk 20 | Özgü ilk 20: endeksteki sıra ortanca (min–maks) | Fark – endeks Spearman | Fark ilk 20 ∩ endeks ilk 20 | Fark ilk 20: endeksteki sıra ortanca (min–maks) | Özgü ilk 20 ilçe özeti |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for ad in prof:
        z, f = s["ozgu"][ad], s["fark"][ad]
        sz = [r["endeks_sirasi"] for r in z["ilk20"]]
        sf = [r["endeks_sirasi"] for r in f["ilk20"]]
        L.append(f"| {ISIM[ad]} | {er.tr(z['ozgu_agirlik_payi'])} | {er.tr(z['spearman_endeks'], 3)} | {z['ilk20_endeks_ortusme']}/20 | "
                 f"{er.bin_(np.median(sz))} ({er.bin_(min(sz))}–{er.bin_(max(sz))}) | "
                 f"{er.tr(f['spearman_endeks'], 3)} | {f['ilk20_endeks_ortusme']}/20 | {er.bin_(np.median(sf))} ({er.bin_(min(sf))}–{er.bin_(max(sf))}) | "
                 f"{er.ilce_ozeti(z['ilk20'])} |")
    L.append("")
    L.append("**Profiller arası örtüşme** (iki profilin ilk 20 listesinde ortak hücre sayısı):\n")
    L.append("| Liste türü | " + " | ".join(f"{ISIM[a]} – {ISIM[b]}" for a, b in [(prof[0], prof[1]), (prof[0], prof[2]), (prof[1], prof[2])]) + " | Üçünde ortak | Birleşim (farklı hücre) |")
    L.append("|---|---|---|---|---|---|")
    for ad_, baslik in (("endeks", "Endeks ilk 20 (başvuru)"), ("ozgu", "Özgü alt skor ilk 20"), ("fark", "Göreli fark ilk 20")):
        o = s["ortusme"][ad_]
        L.append(f"| {baslik} | {o[prof[0] + '|' + prof[1]]}/20 | {o[prof[0] + '|' + prof[2]]}/20 | {o[prof[1] + '|' + prof[2]]}/20 | {o['uc_ortak']} | {o['birlesim']} |")
    L.append("")
    sp = s["spearman_profiller_arasi"]
    L.append("**Profiller arası Spearman (tüm aday):** " + "; ".join(
        f"{ISIM[a]} – {ISIM[b]}: endeks {er.tr(sp['endeks'][a + '|' + b], 3)}, özgü alt skor {er.tr(sp['ozgu'][a + '|' + b], 3)}"
        for a, b in [(prof[0], prof[1]), (prof[0], prof[2]), (prof[1], prof[2])]) + ".\n")
    eo = s["ortusme"]["endeks"]
    oo = s["ortusme"]["ozgu"]
    pairs = [k for k in eo if "|" in k]
    L.append(f"Gözlem (yorum değil, ölçü): endeks ilk 20 listelerinde ikişerli ortak hücre {min(eo[k] for k in pairs)}–{max(eo[k] for k in pairs)}/20 iken özgü alt skor "
             f"listelerinde {min(oo[k] for k in pairs)}–{max(oo[k] for k in pairs)}/20'dir"
             + ("; ortak bileşenler çıkarılınca listeler birbirinden daha çok ayrışmaktadır. " if max(oo[k] for k in pairs) < min(eo[k] for k in pairs) else ". ")
             + "Göreli fark, bir profilin endeksinin diğer ikisinin ortalamasından sapmasıdır; küçük ağırlık ve normalize farklarının toplamıdır; "
             "endeksin kendisiyle ilişkisi (Spearman) ve endeks ilk 20 ile örtüşmesi yukarıdaki tabloda verilmiştir; doğrudan 'iyi yer' anlamına gelmez.\n")
    L.append(_tek_poi_paragraf(er, s.get("tek_poi_ornek")))
    L.append("**Sıra aralığı yöntemi:** özgü alt skor için alt kümedeki ağırlıklar çarpan "
             f"U({er.tr(s['meta']['aralik'][0], 1)}; {er.tr(s['meta']['aralik'][1], 1)}) ile {er.bin_(s['meta']['deneme'])} kez oynatıldı (seed = {s['meta']['seed']} + profil sırası: 0 kafe, 1 ofis, 2 yazılım); "
             "p5 aşağı, p95 yukarı tam sayıya yuvarlandı. İlk 20'de kalma = oynatmalarda hücrenin özgü alt skor ilk 20'sinde kalma oranı. "
             f"Göreli fark hücre tablosu kullanıcı kararıyla (2026-12-10) rapordan kaldırıldığı için göreli fark sıra aralıkları bu raporda gösterilmez (ham değerler `models/endeks_ozgu_fark_{sehir}.json` içinde durur). "
             "Aralık yalnızca ağırlık belirsizliğini içerir; ortak/özgü ayrımı, kümeleşme formu ve ağırlıkların kendisi (geçici onaylı) dahil değildir.\n")
    n = 3
    for ad in prof:
        z = s["ozgu"][ad]
        L.append(f"## {n}. {ISIM[ad]}\n")
        L.append(f"### {n}.1 Özgü alt skor, ilk 20 (özgü bileşenler: {', '.join(z['ozgu_bilesenler'])})\n")
        L += _tablo_ilk20(er, z["ilk20"], "Özgü skor (0-100)", 2)
        L.append("")
        L.append("İlçe sayım özeti (ilçe → hücre): " + er.ilce_ozeti(z["ilk20"]) + f". Ayırt edilemez bayraklı hücre (tüm aday, özgü alt skor, ilk 20 ve ±%20 oynatma): {z['ayirt_edilemez_sayisi']}.\n")
        n += 1
    L.append("## Sınırlılık\n")
    L.append("- " + KARAR29_CUMLE)
    L.append("- Bu gösterim endeksin yerine geçmez; ağırlıklar ve endeks değişmedi. Açıklayıcı bir ayrıştırmadır; kanıt veya doğrulama değildir.")
    L.append("- Ortak/özgü ayrımı yalnızca ham sütun değeri eşitliğine dayanır. Özdeş olmayan ama yüksek ilişkili sütunlar (ör. kafe kümeleşme ile yazılım `kafe_ortak_calisma`) özgü sayılır; özgü alt skor bu yüzden tam anlamıyla ayrışmış bilgi taşımaz.")
    L.append("- Özgü alt kümenin ağırlıkları geçici onaylı profil ağırlıklarından türetilmiş ve 1'e normalize edilmiştir; kalibre edilmemiştir. Özgü ağırlık payı profile göre değişir (Bölüm 1); payı küçük olan profilde liste az sayıda bileşene dayanır.")
    L.append("- Sıra aralıkları yalnızca ±%20 ağırlık belirsizliğini içerir. Özgü bileşenler Overture POI sayımlarına dayanır; kapsam doğrulanmamıştır; vekil doğrulaması (Adım 5.4) yalnızca market için yapıldı.")
    med_f = {ad: float(np.median([r["endeks_sirasi"] for r in s["fark"][ad]["ilk20"]])) for ad in prof}
    kismi_f = sum(1 for ad in prof for r in s["fark"][ad]["ilk20"] if r["ilce_kapsam"] == "kismi")
    L.append("- Göreli fark bir yer önerisi değildir; üç endeksin birbirinden sapmalarını gösterir. Bu çalıştırmada göreli fark ilk 20'lerinin endeksteki sıra ortancaları "
             + ", ".join(f"{ISIM[ad]} {er.bin_(med_f[ad])}" for ad in prof)
             + f" (toplam {er.bin_(s['meta']['aday'])} aday) ve üç listedeki {3 * s['meta']['k']} hücrenin {kismi_f}'i kısmi kapsamlı ilçelerdedir: fark, endeks sıralamasında üst sırada olmayan, "
             "çevre ve kısmi kapsamlı bölgelerdeki hücrelere yönelebilir (nedeni incelenmedi). Fark listesi endeks sırası ve özgü alt skorla birlikte okunmalıdır; tek başına aday göstermek için kullanılmamalıdır.")
    L.append("- İlçe, hücrenin `adm2_pcode` atamasından gelir; `kısmi` işareti ilçenin analiz dikdörtgeninde kısmen kapsandığını gösterir.")
    L.append("- Çıktı göreli ilgili-insan endeksinin bir ayrıştırmasıdır; ciro, satış veya gerçek yaya sayısı değildir.\n")
    return "\n".join(L)
