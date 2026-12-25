"""Faz 5 Adım 5.3c: kullanıcı inceleme raporları (göreli endeks; ciro/satış/yaya sayısı değildir).
Kullanım: python tools/endeks_rapor.py --sehir istanbul
Okur: models/endeks_ozet_<sehir>.json, features/endeks_<sehir>_<ad>.parquet, models/profiller/<is_turu>.json.
Yazar: reports/endeks-kafe-esik-duyarlilik-<sehir>.md, reports/endeks-ilk20-ilceler-<sehir>.md,
reports/endeks-ozgu-fark-<sehir>.md ve models/endeks_ozgu_fark_<sehir>.json (özgü fark: tools/endeks_ozgu.py; karar 29).
Hiçbir sayı elle yazılmaz; hepsi çıktı dosyalarından üretilir. Eşik duyarlılığı parquet'teki ham sayım ve bileşen
değerlerinden yeniden kurulur ve T = profil yüzdeliği için parquet'teki ham skorla birebir doğrulanır."""
import argparse
import json
import math
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import endeks_ozgu
from endeks_ozgu import KARAR29_CUMLE
import sehir as sh
from skor import agirlikli_toplam, sira_min
from siralama import spearman

K = 20
ISIM = {"market_indirim": "Market, indirim formatı", "market_supermarket": "Market, süpermarket formatı",
        "market_mahalle_market": "Market, mahalle market formatı", "kafe_restoran": "Kafe-restoran",
        "ticari_ofis": "Ticari ofis", "yazilim_ofisi": "Yazılım ofisi"}
SIRA = ["market_indirim", "market_supermarket", "market_mahalle_market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"]
FORM_ACIKLAMA = {"C_plato": "C: plato, g(x) = min(x, T)", "D_log1p": "D: g(x) = log(1 + x)"}


def tr(x, ondalik=2):
    """Türkçe ondalık virgül."""
    return f"{x:.{ondalik}f}".replace(".", ",")


def bin_(n):
    """Binlik ayırıcı nokta."""
    return f"{int(n):,}".replace(",", ".")


def tr_ad(x):
    """T gibi: tam sayı ise ondalıksız, değilse iki ondalık."""
    return f"{int(x)}" if float(x).is_integer() else tr(x, 2)


def aralik_metni(p5, p95):
    return f"{int(math.floor(p5))}–{int(math.ceil(p95))}"


def ilce_ozeti(ilk20):
    """ilçe (kısmi işaretli) -> hücre sayısı; çoktan aza, sonra ada göre."""
    kap = {r["ilce"]: r["ilce_kapsam"] for r in ilk20}
    sayim = {}
    for r in ilk20:
        sayim[r["ilce"]] = sayim.get(r["ilce"], 0) + 1
    items = sorted(sayim.items(), key=lambda kv: (-kv[1], kv[0]))
    return ", ".join(f"{a}{' (kısmi)' if kap[a] == 'kismi' else ''} {n}" for a, n in items)


def ilce_etiket(r):
    return r["ilce"] + (" (kısmi)" if r["ilce_kapsam"] == "kismi" else "")


def dagilim_metni(ilce_sayim, kap):
    items = sorted(ilce_sayim.items(), key=lambda kv: (-kv[1], kv[0]))
    return ", ".join(f"{a}{' (kısmi)' if kap.get(a) == 'kismi' else ''} {n}" for a, n in items)


# ---------------- eşik duyarlılığı (parquet'ten yeniden kurulur) ----------------
def esik_olcutleri(kok, sehir, ad, ozet_p, profil, yuzdelikler=(60, 75, 90)):
    ayar_j, ayar = en.kumelesme_ayari(profil)
    if ayar is None or ayar["kod"] != "C":
        raise en.EndeksHatasi(f"{ad}: eşik duyarlılığı yalnızca C_plato formu için tanımlı")
    d = pd.read_parquet(kok / "features" / f"endeks_{sehir}_{ad}.parquet")
    bil = profil["bilesenler"]
    adlar = [b["ad"] for b in bil]
    w = np.array([b["agirlik"] for b in bil], dtype=float)
    kad = adlar[ayar_j]
    x = d[f"ham_{kad}"].to_numpy(dtype=float)
    P = np.column_stack([d[f"p_{a}"].to_numpy(dtype=float) for a in adlar])
    ref = None
    sonuc = []
    for q in yuzdelikler:
        T = en.kumelesme_esik(x, ayar, q)
        Pq = P.copy()
        Pq[:, ayar_j] = en.yuzdelik_sira(en.kumelesme_form(x, "C", T))
        ham = agirlikli_toplam(Pq, w)
        if q == ayar["yuzdelik"]:
            if not np.allclose(ham, d["ham_skor"].to_numpy(), atol=1e-12):
                raise en.EndeksHatasi("yeniden kurulan T=profil yüzdeliği ham skoru parquet ile uyuşmuyor")
            ref = ham
        sonuc.append({"q": q, "T": T, "ham": ham, "sira": sira_min(ham)})
    if ref is None:
        raise en.EndeksHatasi("profil yüzdeliği duyarlılık listesinde yok")
    ilk_ref = {m: set(np.argsort(-ref, kind="stable")[:m].tolist()) for m in (20, 100, 500)}
    h3 = d["h3"].to_numpy()
    out = []
    for r in sonuc:
        sirali = np.argsort(-r["ham"], kind="stable")
        ilk20 = sirali[:K]
        row = {"q": r["q"], "T": r["T"], "ana": r["q"] == ayar["yuzdelik"],
               "spearman": spearman(ref, r["ham"]),
               "bag_grubu": int((x >= r["T"]).sum()), "bag_payi": float((x >= r["T"]).mean()),
               "ilk20_sayim_min_maks": (int(x[ilk20].min()), int(x[ilk20].max())),
               "ilk20_h3": [str(h3[i]) for i in ilk20]}
        for m in (20, 100, 500):
            row[f"ortusme{m}"] = len(ilk_ref[m] & set(sirali[:m].tolist())) / m
        out.append(row)
    return out, ayar, int(len(x)), int((x > 0).sum())


def kafe_esik_rapor(kok, sehir, ozet, ad_tr, ad="kafe_restoran"):
    profil = en.profil_oku(kok / "models/profiller" / f"{ad}.json")
    olc, ayar, n, npoz = esik_olcutleri(kok, sehir, ad, ozet["profiller"][ad], profil)
    oz_t = {t["yuzdelik"]: t for t in ozet["profiller"][ad]["T_adaylari"]}
    ilk20 = {r["h3"]: r for r in ozet["profiller"][ad]["ilk20"]}  # ilçe adı/kapsamı (T = profil yüzdeliği)
    kap = {r["ilce"]: r["ilce_kapsam"] for r in ilk20.values()}
    L = []
    L.append(f"# Kafe-restoran kümeleşme eşiği duyarlılığı ({ad_tr})\n")
    L.append("Üretici: `tools/endeks_rapor.py` (sayılar `models/endeks_ozet_{0}.json` ve `features/endeks_{0}_{1}.parquet` dosyalarından). "
             "Ağırlıklar profildedir ve değişmedi; yalnızca kümeleşme bileşeninin plato eşiği T oynatıldı. "
             "Çıktı göreli endekstir; ciro, satış veya gerçek yaya sayısı değildir.\n".format(sehir, ad))
    L.append(f"Form: {FORM_ACIKLAMA['C_plato']}; T = sayımı > 0 olan aday hücrelerde q. yüzdelik "
             f"(aday {bin_(n)} hücre; sayımı > 0 olan {bin_(npoz)}). Sayım sütunu: `kat10_kafe_restoran_kumelesme`. "
             f"**75. yüzdelik \"varsayılan eşik\"tir**; eşik durumu profilde `varsayilan` (kullanıcı kesinleştirmedi).\n")
    L.append("| Yüzdelik (q) | T | İlk 20 örtüşmesi (75'e göre) | İlk 100 örtüşmesi | İlk 500 örtüşmesi | Spearman (75'e göre, tüm aday) | İlk 20'de sayım (min–maks) | Eşik üstü bağ grubu (sayım ≥ T) | İlk 20 ilçe dağılımı |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    for r in olc:
        etiket = f"p{r['q']}" + (" (varsayılan eşik)" if r["ana"] else "")
        ilce = dagilim_metni(oz_t[r["q"]]["ilk20_ilce"], kap)
        # ozet T tablosu ile yeniden kurulan değerlerin tutarlılığı
        assert abs(oz_t[r["q"]]["T"] - r["T"]) < 1e-12
        assert abs(oz_t[r["q"]]["ilk20_ortusme"] - r["ortusme20"]) < 1e-12
        assert oz_t[r["q"]]["T_ustu_bag_grubu_x_ge_T"] == r["bag_grubu"]
        mn, mk = r["ilk20_sayim_min_maks"]
        L.append(f"| {etiket} | {tr_ad(r['T'])} | {tr(r['ortusme20'])} ({int(round(r['ortusme20'] * 20))}/20) | {tr(r['ortusme100'])} | {tr(r['ortusme500'])} | "
                 f"{tr(r['spearman'], 4)} | {mn}–{mk} | {bin_(r['bag_grubu'])} (aday payı %{tr(100 * r['bag_payi'], 1)}) | {ilce} |")
    L.append("")
    # ilk 20 hücrelerin aynı olup olmadığı
    kumeler = {tuple(sorted(r["ilk20_h3"])) for r in olc}
    ayni = len(kumeler) == 1
    L.append("## Sade açıklama\n")
    a = []
    a.append("T büyüdükçe sayımı eşiğin üstünde kalan hücreler (bağ grubu) küçülür; bu hücrelerin hepsi kümeleşme bileşeninde aynı değeri alır "
             f"(p60: {bin_(olc[0]['bag_grubu'])}, p75: {bin_(olc[1]['bag_grubu'])}, p90: {bin_(olc[2]['bag_grubu'])} hücre).")
    if ayni:
        mn = min(r["ilk20_sayim_min_maks"][0] for r in olc)
        a.append(f"Üç eşikte de ilk 20 hücre **aynı hücrelerdir** (örtüşme 20/20): bu hücrelerin kümeleşme sayımı en az {mn} olduğundan "
                 "üç eşiğin de üstündedir ve sıraları eşik değil diğer bileşenler belirler.")
    else:
        a.append("Üç eşikte ilk 20 hücreler tamamen aynı değildir (yukarıdaki örtüşme sütunu).")
    a.append(f"Tüm adayların genel sırası eşikle az değişir (75'e göre Spearman en düşük {tr(min(r['spearman'] for r in olc), 4)}); "
             f"ilk 100 örtüşmesi en düşük {tr(min(r['ortusme100'] for r in olc))}, ilk 500 örtüşmesi en düşük {tr(min(r['ortusme500'] for r in olc))}.")
    a.append("Bu tablo eşiğin sıralamaya etkisini ölçer; hangi eşiğin 'doğru' olduğunu söylemez, çünkü eşiği sınayacak etiket veya ciro verisi yoktur.")
    L.append(" ".join(a) + "\n")
    L.append("## Sınırlılık\n")
    L.append("- Eşik yüzdeliği ve plato formu kullanıcı kararıdır (karar 28); T durumu `varsayilan`, kalibre edilmedi.\n"
             "- Bu tablodaki ilk 20 örtüşmesi yalnızca T farkını içerir; ağırlık belirsizliği ayrı ölçülür (sıra aralığı p5–p95, `reports/endeks-ilk20-ilceler-" + sehir + ".md`). Sıra aralıkları T belirsizliğini içermez.\n"
             "- Kümeleşme sayımı Overture POI kapsamına bağlıdır; kafe-restoran kategorilerinin kapsamı doğrulanmadı. Plato formu doygunluğu cezalandırmaz (karar 28 sınırlılığı); eşiği aşan hücreler aynı değeri alır.\n"
             "- Spearman tüm aday hücreler üzerindedir ve ilk 20 hakkında bilgi vermez; ilk 20 örtüşmesi ile birlikte okunmalıdır.\n"
             "- Çıktı göreli ilgili-insan endeksidir; ciro, satış veya gerçek yaya sayısı değildir.\n")
    return "\n".join(L)


# ---------------- ilk 20 ilçe raporu ----------------
def ilk20_rapor(ozet, sehir, ad_tr):
    P = ozet["profiller"]
    L = [f"# İlk 20 hücre ve ilçe dağılımı ({ad_tr}), her iş türü\n"]
    L.append("Üretici: `tools/endeks_rapor.py` (kaynak: `models/endeks_ozet_{0}.json`). Hücre = H3 çözünürlük 9; sıra 1 = en yüksek göreli endeks; ham skoru eşit hücreler aynı sırayı alır (bağlarda en küçük sıra). "
             "Sıra aralığı: ağırlıklar çarpan U(0,8; 1,2) ile 1.000 kez oynatıldığında sırasının 5. ve 95. yüzdeliği "
             "(p5 aşağı, p95 yukarı tam sayıya yuvarlandı; seed {1}). `kısmi` = ilçe analiz dikdörtgeninde kısmen kapsanıyor. "
             "`İlk 20'de kalma` = oynatmalarda hücrenin ilk 20'de kalma oranı.\n".format(sehir, ozet["meta"]["seed"]))
    L.append("**Ne değildir:** sıralama ciro, satış veya gerçek yaya sayısı tahmini değildir; aday hücreler içinde göreli sıradır. Kafe-restoran, ticari ofis ve yazılım ofisi ağırlıkları geçici onaylıdır; market ağırlıkları onaylıdır. "
             "Kümeleşme formları kullanıcı kararıdır (karar 28): kafe-restoran C (plato, T = sayımı > 0 olan hücrelerde p75, \"varsayılan eşik\"), ticari ofis ve yazılım ofisi D (log(1 + x)).\n")
    kismi = sorted({r["ilce"] for ad in SIRA for r in P[ad]["ilk20"] if r["ilce_kapsam"] == "kismi"})
    L.append("Kısmi kapsamlı ilçe işareti: " + (", ".join(kismi) + " (tabloda `kısmi` ile işaretli)." if kismi
             else "bu altı listede kısmi kapsamlı ilçeye düşen hücre yoktur.") + "\n")
    L.append("## Özet: ilk 20 hücrenin ilçe dağılımı\n")
    L.append("| İş türü (kümeleşme formu) | İlçe → ilk 20'deki hücre sayısı |")
    L.append("|---|---|")
    for ad in SIRA:
        p = P[ad]
        form = "kümeleşme bileşeni yok" if p["kumelesme"] is None else p["kumelesme"]["form"]
        L.append(f"| {ISIM[ad]} ({form}) | {ilce_ozeti(p['ilk20'])} |")
    L.append("")
    for ad in SIRA:
        p = P[ad]
        L.append(f"## {ISIM[ad]}\n")
        if p["kumelesme"] is not None:
            k = p["kumelesme"]
            t = "" if k["T"] is None else f"; T = {tr_ad(k['T'])} ({k['esik_tanimi']}; durum: {k['esik_durumu']})"
            L.append(f"Kümeleşme formu: {FORM_ACIKLAMA.get(k['form'], k['form'])}{t}.\n")
        L.append("| Sıra | Sıra aralığı (p5–p95) | İlçe | lat | lng | İlk 20'de kalma |")
        L.append("|---|---|---|---|---|---|")
        for r in p["ilk20"]:
            L.append(f"| {r['sira']} | {aralik_metni(r['sira_p5'], r['sira_p95'])} | {ilce_etiket(r)} | {tr(r['lat'], 5)} | {tr(r['lng'], 5)} | {tr(r['p_ilk20'])} |")
        L.append("")
        L.append("İlçe sayım özeti (ilçe → hücre): " + ilce_ozeti(p["ilk20"]) + ".\n")
        L.append(f"İlk 20'de sıra aralığı genişliği (p95 − p5) ortanca {tr(p['ilk20_p5_p95_genislik']['ortanca'])}, en büyük {tr(p['ilk20_p5_p95_genislik']['maks'])}; "
                 f"ağırlık oynatmasında ilk 20'ye girme olasılığı ≥ 0,5 olan hücre {p['ilk20_p_ilk20_ge_0.5']}/20; ayırt edilemez bayraklı hücre sayısı (tüm aday) {p['ayirt_edilemez_sayisi']}.\n")
    L.append("## Sınırlılık (tüm tablolar için)\n")
    L.append("- " + KARAR29_CUMLE + " İş türüne özgü fark ayrıca gösterilir: `reports/endeks-ozgu-fark-" + sehir + ".md` (endeksin yerine geçmez).\n")
    L.append("- **Sıra aralığı yalnızca ağırlık belirsizliğini içerir** (±%20). Kümeleşme formunun veya eşiğin seçimi (karar 28) ve geçici onaylı ağırlıkların kesinleşmesi sıra aralığına dahil değildir; form/eşik değişirse ilk 20 listesi büyük ölçüde değişebilir (`reports/model-faz5-endeks.md` Bölüm 2.3, `reports/endeks-kafe-esik-duyarlilik-" + sehir + ".md`).\n"
             "- **Vekil sınırlılığı:** nüfus yerleşik nüfus vekilidir; gündüz nüfusu, hane ve gelir verisi yoktur. Ofis, okul, ulaşım ve kümeleşme sayıları Overture POI kapsamına bağlıdır; kapsam doğrulanmadı (Maslak, Levent gibi bilinen iş bölgeleri kontrol edilmedi). Hücreler kuş uçuşu 10 dk yürüme eşiğiyle sayılır; yol ağı yoktur.\n"
             "- **Kalibrasyon yok:** ağırlıklar ve Huff alfa'sı kalibre edilmedi; vekil doğrulaması (Adım 5.4) yalnızca market için yapıldı. Endeksin gerçek ilgili-insan yoğunluğunu yansıttığına dair kanıt bu raporda yoktur.\n"
             "- İlçe, hücrenin `adm2_pcode` atamasından gelir (kategori tablosu, karar 7); kısmi kapsamlı ilçelerde (işaretli) liste ilçenin yalnızca kapsanan bölümünü yansıtır.\n"
             "- Çıktı göreli ilgili-insan endeksidir; ciro, satış veya gerçek yaya sayısı değildir; kira ve bütçe bilgisi içermez. Her sıra iddiası sıra aralığıyla birlikte okunmalıdır; bu listeler yer önerisi değildir.\n")
    return "\n".join(L)


def main(sehir, kok=None):
    ad_tr = sh.sehir_bilgi(sehir)["ad"]
    kok = pathlib.Path(kok) if kok else sh.KOK
    ozet = json.loads((kok / "models" / f"endeks_ozet_{sehir}.json").read_text(encoding="utf-8"))
    (kok / "reports").mkdir(exist_ok=True)
    y1 = kok / "reports" / f"endeks-kafe-esik-duyarlilik-{sehir}.md"
    y2 = kok / "reports" / f"endeks-ilk20-ilceler-{sehir}.md"
    y1.write_text(kafe_esik_rapor(kok, sehir, ozet, ad_tr), encoding="utf-8")
    y2.write_text(ilk20_rapor(ozet, sehir, ad_tr), encoding="utf-8")
    y3 = kok / "reports" / f"endeks-ozgu-fark-{sehir}.md"
    ozgu = endeks_ozgu.hesapla(kok, sehir)
    (kok / "models" / f"endeks_ozgu_fark_{sehir}.json").write_text(json.dumps(ozgu, ensure_ascii=False, indent=1), encoding="utf-8")
    y3.write_text(endeks_ozgu.rapor(ozgu, ad_tr), encoding="utf-8")
    return y1, y2, y3


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    sh.arg_ekle(ap)
    a = ap.parse_args()
    try:
        for y in main(a.sehir, a.kok):
            print(y)
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi) as hata:
        sh.hata_cik(hata)
