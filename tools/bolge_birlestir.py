"""Faz 6.1: bölge birleştirici (görev: tasks/faz6-bolge-birlestir.md; kurallar sonuçlardan önce sabitlendi).
Çözünürlük 9 aday hücrelerin endeksini çözünürlük 8 bölgelerine ortalamayla toplar; bölge sırasını, ağırlık denemelerinde yeniden
sıralanan %5-%95 sıra aralığını, en etkili üç etkeni, ilçe/kapsama ve rakip bilgisini üretir. Göreli endekstir; ciro, satış veya yaya
sayısı değildir. Uygulama (6.2) yalnızca bu hazır katmanları okur.

Kullanım:
  python tools/bolge_birlestir.py --sehir istanbul                      # dört iş türü; var olan çıktının üzerine yazmaz
  python tools/bolge_birlestir.py --sehir istanbul --is-turu market     # yalnızca seçilen iş türü (özet de yalnızca onu içerir)
  python tools/bolge_birlestir.py --sehir istanbul --is-turu spor_salonu  # karar 55: yalnızca spor salonu katmanı; özet dosyasına bölüm eklenir
  python tools/bolge_birlestir.py --sehir istanbul --yeniden            # bu aracın kendi çıktılarını yeniden üret

Okur (yalnızca okur): features/endeks_market_tek_<şehir>.parquet (market) ve features/endeks_<şehir>_<iş türü>.parquet, profiller
(market: models/profiller_v2/market.json; diğerleri models/profiller/<iş türü>.json), data/islenmis/hucre_ilce_<şehir>.parquet,
data/islenmis/ilce_kapsam_<şehir>.csv, (yalnızca market rakip notu sayıları için) marketler_<şehir>_bbox_<sürüm>.parquet.
Yazar: data/uygulama/<şehir>/bolge_<iş türü>.parquet, bolge_<iş türü>_deneme.npy, bolge_<iş türü>_meta.json (git dışı) ve
models/bolge_ozet_<şehir>.json (yalnızca özet). Sağlama tutmazsa BolgeHatasi atılır ve hiçbir dosya yazılmaz."""
import argparse
import hashlib
import json
import pathlib
import sys

import h3
import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import endeks_calistir as ec
import sehir as sh
from siralama import yuzdelik_sira
from skor import agirlik_oynat, agirlikli_toplam, sira_min

IS_TURLERI = ("market", "kafe_restoran", "ticari_ofis", "yazilim_ofisi")
EK_IS_TURLERI = ("spor_salonu",)   # karar 55: varsayılan çalıştırmaya girmez; --is-turu ile ayrıca üretilir (özet dosyasına eklenir)
TUM_IS_TURLERI = IS_TURLERI + EK_IS_TURLERI
BOLGE_COZUNURLUGU = 8
ASGARI_HUCRE = 4
YUVARLAMA = 9          # sıralamadan önce skor 9 ondalığa yuvarlanır (toplama sırasından doğan 1e-14'lük gürültü eşitliği bozmasın)
TOLERANS = 1e-9
ILK_N = 3
RAKIP_YUZDELIK = {"yuksek": None, "orta": 90, "dusuk": 75}
RAKIP_ADLARI = {"yuksek": "yüksek", "orta": "orta", "dusuk": "düşük"}
SINIRLILIK_NOTU = ("Kafe, ofis ve yazılım endeksleri büyük ölçüde ortak kentsel yoğunluk bileşenine dayanıyor ve birbirine yakın; "
                   "iş türüne özgü ayrışma bu sürümde sınanamadı (yerleşim modeli kurulmadı). "
                   "Endeks, istasyon yolcu sayısıyla yaya akışı testinde 0,4 eşiğini geçemedi (dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); "
                   "göreli, doğrulanmamış bir ön eleme göstergesidir.")
ARALIK_NOTU = "Bu aralık yalnızca ağırlık belirsizliğini gösterir; veri hatasını ve işletme başarısını göstermez."
UYARI = "Göreli endeks; ciro, satış veya yaya sayısı değildir. Kira ve bütçe bilgisi içermez."
YASAK_KOKLER = ("doğrulandı", "güven", "olasılı", "doğruluk yüzdesi", "model destekli")

# Etken adları: TEK sözlük (görev kuralı 10). Anahtar profildeki bileşen adıdır. Yön, profildeki işaretten gelir.
ETKEN_AD = {
    "nufus": "yürüme mesafesindeki nüfus",
    "isik": "gece ışığı (ekonomik faaliyet göstergesi)",
    "poi": "yakındaki iş yeri ve hizmet noktası sayısı",
    "rakip": "çevredeki market mağazası sayısı",
    "cekim": "Huff beklenen çekim (nüfus ve mağaza uzaklığına göre)",
    "ofis_okul_yogunlugu": "çevredeki ofis, okul ve üniversite yoğunluğu",
    "ulasim": "toplu taşıma durakları (otobüs, tren, metro)",
    "cekim_noktalari": "park, sahil ve alışveriş merkezi yakınlığı",
    "kumelesme": "çevredeki kafe ve restoran kümelenmesi",
    "ofis_yogunlugu": "çevredeki ofis ve ortak çalışma alanı yoğunluğu",
    "okul_universite": "okul ve üniversite yoğunluğu",
    "sektor_kumesi": "yazılım ve bilişim şirketi kümelenmesi",
    "universite": "üniversite yakınlığı",
    "diger_ofisler": "diğer ofis ve ortak çalışma alanı yoğunluğu",
    "kafe_ortak_calisma": "kafe ve ortak çalışma alanı yoğunluğu",
}
YON_AD = {"+": "yüksek", "-": "düşük", "kumelesme": "yüksek"}
# İş türüne özgü etken adı ve rakip birimi (karar 55); tanımlı olmayan iş türleri (market dahil) ETKEN_AD ve "market" ifadesini kullanır.
ETKEN_AD_IS_TURU = {"spor_salonu": {"rakip": "çevredeki spor salonu sayısı"}}
RAKIP_BIRIMI = {"spor_salonu": "spor salonu"}
SPOR_SALONU_NOTU = ("Spor salonu endeksi yaya akışı testine girmedi; göreli, doğrulanmamış bir ön eleme göstergesidir. "
                    "Rakip yalnızca Overture'daki spor salonu (gym) kayıtlarıdır.")


class BolgeHatasi(RuntimeError):
    """Girdi, sağlama ya da çıktı çakışması sorunu; hiçbir dosya yazılmadı."""


# ---------------------------------------------------------------- yollar
def profil_yolu(is_turu, kok):
    if is_turu in ("market", "spor_salonu"):
        return kok / f"models/profiller_v2/{is_turu}.json"
    return kok / f"models/profiller/{is_turu}.json"


def endeks_yolu(sehir, is_turu, kok):
    return kok / "features" / (f"endeks_market_tek_{sehir}.parquet" if is_turu == "market" else f"endeks_{sehir}_{is_turu}.parquet")


def cikti_yollari(sehir, is_turu, kok):
    d = kok / "data" / "uygulama" / sehir
    return {"katman": d / f"bolge_{is_turu}.parquet", "deneme": d / f"bolge_{is_turu}_deneme.npy", "meta": d / f"bolge_{is_turu}_meta.json"}


def ozet_yolu(sehir, kok):
    return kok / "models" / f"bolge_ozet_{sehir}.json"


def _sha(yol):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for blok in iter(lambda: f.read(1 << 20), b""):
            h.update(blok)
    return h.hexdigest()


# ---------------------------------------------------------------- sıralama çekirdeği
def sirala(S):
    """Satır başına sıralama (1 = en büyük skor). S: (deneme, bölge) ya da tek boyutlu; sütunlar bölge kimliğine göre SÖZLÜK sırasında
    dizilmiş olmalıdır: skorlar 9 ondalığa yuvarlanır, eşit skorda sütun sırası (= kimlik sırası) belirler (belirlenimci, sıra 1..n tekil)."""
    S = np.asarray(S, dtype=float)
    tek = S.ndim == 1
    S2 = np.round(S[None, :] if tek else S, YUVARLAMA)
    n = S2.shape[1]
    order = np.argsort(-S2, axis=1, kind="stable")
    R = np.empty(S2.shape, dtype=np.int32)
    np.put_along_axis(R, order, np.broadcast_to(np.arange(1, n + 1, dtype=np.int32), S2.shape), axis=1)
    return R[0] if tek else R


def aralik_hesapla(R):
    """Deneme sıralarından (deneme, bölge) bölge başına p5, p50, p95 (doğrusal aradeğer; hücre aracıyla aynı yöntem)."""
    p5, p50, p95 = (np.percentile(R, q, axis=0) for q in (5, 50, 95))
    return p5, p50, p95


def aralik_goster(p5, p95):
    """Gösterim aralığı: alt = taban(p5), üst = tavan(p95); sıra aralığı p5-p95'i kapsayan tam sayılar."""
    return int(np.floor(p5 + 1e-9)), int(np.ceil(p95 - 1e-9))


def _buyuk_ilk(s):
    if not s:
        return s
    c = s[0]
    return {"i": "İ", "ı": "I"}.get(c, c.upper()) + s[1:]


def _sayi_tr(x):
    x = float(x)
    return str(int(x)) if x == int(x) else f"{x:.1f}".replace(".", ",")


# ---------------------------------------------------------------- etkenler
def etken_adi(bilesen, is_turu=None, sehir_adlari=None):
    """sehir_adlari: şehir kaydındaki (config/sehirler.json uygulama.etken_adlari) bileşen adı geçersiz kılmaları; ör. Sakarya'da metro kaydı yok."""
    if sehir_adlari and bilesen in sehir_adlari:
        return sehir_adlari[bilesen]
    ozel = ETKEN_AD_IS_TURU.get(is_turu, {})
    if bilesen in ozel:
        return ozel[bilesen]
    if bilesen not in ETKEN_AD:
        raise BolgeHatasi(f"bileşen için sade ad yok (ETKEN_AD sözlüğüne eklenmeli): {bilesen!r}")
    return ETKEN_AD[bilesen]


def seviye_adi(d):
    """Aday hücreler içindeki yüzdelik düzeyi (0-1) -> düşük / orta / yüksek (eşitlik 1/3 ve 2/3)."""
    return "düşük" if d < 1 / 3 else ("orta" if d < 2 / 3 else "yüksek")


def en_etkili_uc(katki, duzey, adlar, isaretler, n=3, is_turu=None, sehir_adlari=None):
    """katki, duzey: bileşen sırasıyla bölgenin aday hücre ortalamaları (katki = ağırlık x bileşen değeri >= 0; duzey = bileşen değeri, 0-1,
    skor yönünde). Mutlak değerce en büyük n bileşen (eşitlikte profil sırası). 'yon': değişkenin hangi değerinin skoru artırdığı (profil işareti:
    '+' yüksek, '-' düşük, kümeleşme yüksek). 'seviye': bölgedeki ham değişkenin aday hücreler içindeki düzeyi (ters işaretli bileşende 1 - duzey);
    yani en büyük katkı, değişkenin yüksek olduğu anlamına gelmeyebilir (ağırlık büyükse düşük düzeyde de katkı büyük kalır)."""
    katki = np.asarray(katki, dtype=float)
    sira = np.argsort(-np.abs(katki), kind="stable")[:n]
    out = []
    for j in sira:
        ad = etken_adi(adlar[j], is_turu, sehir_adlari)
        yon = YON_AD[isaretler[j]]
        ham_duzey = 1.0 - float(duzey[j]) if isaretler[j] == "-" else float(duzey[j])
        sev = seviye_adi(ham_duzey)
        out.append({"bilesen": adlar[j], "ad": ad, "isaret": isaretler[j], "yon": yon, "katki": round(float(katki[j]), 6),
                    "duzey": round(float(duzey[j]), 6), "seviye": sev,
                    "metin": f"{_buyuk_ilk(ad)}: aday hücreler arasında {sev} düzeyde ({yon} olması skoru artırır)"})
    return out


# ---------------------------------------------------------------- birleştirme
def bolge_kimligi(h3_dizisi, res=BOLGE_COZUNURLUGU):
    """Her çözünürlük 9 hücre -> çözünürlük `res` ebeveyni (h3.cell_to_parent)."""
    out = []
    for h in h3_dizisi:
        if not isinstance(h, str) or not h3.is_valid_cell(h):
            raise BolgeHatasi(f"geçersiz H3 hücresi: {h!r}")
        if h3.get_resolution(h) <= res:
            raise BolgeHatasi(f"hücre çözünürlüğü {h3.get_resolution(h)}; bölge çözünürlüğü {res} ebeveyn olamaz")
        out.append(h3.cell_to_parent(h, res))
    return np.array(out, dtype=object)


def _ilce_atama(kod, pcode, nb):
    """Bölge başına çoğunluk ilçesi (eşitlikte adm2_pcode sözlük sırası) ve ilçe listesi [(pcode, hücre sayısı)] (aynı sıralı)."""
    d = pd.DataFrame({"kod": kod, "p": pcode})
    d = d[d["p"].notna()]
    g = d.groupby(["kod", "p"]).size().reset_index(name="n")
    g = g.sort_values(["kod", "n", "p"], ascending=[True, False, True], kind="stable")
    liste = {int(k): [(str(p), int(n)) for p, n in zip(a["p"], a["n"])] for k, a in g.groupby("kod", sort=False)}
    return [liste.get(i, []) for i in range(nb)]


def birlestir(hucre, B, w0, adlar, isaretler, ilce_bilgi, *, n_deneme, seed, aralik, rakip_var=False, res=BOLGE_COZUNURLUGU, asgari=ASGARI_HUCRE, is_turu=None,
              sehir_adlari=None):
    """hucre: DataFrame [h3, ilce_pcode (boş olabilir), ham_rakip (yalnızca rakip_var)]; B: (n, k) bileşen matrisi (p_*); w0: varsayılan ağırlıklar.
    ilce_bilgi: {pcode: {'ad', 'ad_ascii', 'kapsama_orani', 'durum'}}. Döner dict: katman (DataFrame, bölge kimliğine göre sözlük sırası),
    deneme (deneme x sıralanan bölge skor matrisi, katmandaki sıralananlarla aynı sırada), hucre (sağlama için hücre düzeyi çıktılar), sagl (bağımsız denetimler)."""
    B = np.ascontiguousarray(B, dtype=float)
    w0 = np.asarray(w0, dtype=float)
    if len(hucre) == 0:
        raise BolgeHatasi("aday hücre yok")
    if B.shape != (len(hucre), len(w0)) or len(adlar) != len(w0) or len(isaretler) != len(w0):
        raise BolgeHatasi("boyut uyumsuz: B, ağırlık, ad ve işaret uzunlukları")
    if hucre["h3"].duplicated().any():
        raise BolgeHatasi("yinelenen aday hücre")
    en.agirlik_denetle(w0, "bolge_birlestir")
    bolge = bolge_kimligi(hucre["h3"].to_numpy(), res)
    ids, kod = np.unique(bolge.astype(str), return_inverse=True)
    nb = len(ids)
    say = np.bincount(kod, minlength=nb)
    siralanan = say >= asgari
    # nokta (varsayılan ağırlık)
    raw0 = agirlikli_toplam(B, w0)
    e0 = 100.0 * yuzdelik_sira(raw0)
    skor = np.bincount(kod, weights=e0, minlength=nb) / say
    # ağırlık denemeleri: endeksi üreten aracın kuralı (agirlik_oynat, aynı seed ve aralık); her denemede hücre endeksi yeniden
    # hesaplanır, bölge skoru yeniden ortalanır; bölge sıraları sonra yeniden hesaplanır
    W = agirlik_oynat(w0, n_deneme, seed, *aralik)
    S_tum = np.empty((n_deneme, nb))
    hucre_sira = np.empty((len(hucre), n_deneme), dtype=np.int32)
    for t in range(n_deneme):
        raw = agirlikli_toplam(B, W[t])
        hucre_sira[:, t] = sira_min(raw)
        S_tum[t] = np.bincount(kod, weights=100.0 * yuzdelik_sira(raw), minlength=nb) / say
    S = S_tum[:, siralanan]
    R = sirala(S)
    p5s, p50s, p95s = aralik_hesapla(R)
    sira_nokta = sirala(skor[siralanan])
    # katman
    n_k = len(w0)
    katki_h = B * w0[None, :]
    katki_b = np.column_stack([np.bincount(kod, weights=katki_h[:, j], minlength=nb) / say for j in range(n_k)])
    duzey_b = np.column_stack([np.bincount(kod, weights=B[:, j], minlength=nb) / say for j in range(n_k)])
    ilce_liste = _ilce_atama(kod, hucre["ilce_pcode"].to_numpy(), nb)
    lat_lng = [h3.cell_to_latlng(i) for i in ids]
    satirlar = []
    for i in range(nb):
        il = ilce_liste[i]
        atanan = il[0][0] if il else None
        bilgi = ilce_bilgi.get(atanan) if atanan else None
        if atanan and bilgi is None:
            raise BolgeHatasi(f"ilçe bilgisi yok: {atanan}")
        satirlar.append({
            "bolge": ids[i], "lat": lat_lng[i][0], "lng": lat_lng[i][1], "aday_hucre": int(say[i]), "siralandi": bool(siralanan[i]),
            "durum": "sıralandı" if siralanan[i] else f"sıralanmadı (aday hücre < {asgari})",
            "skor": float(skor[i]),
            "ilce_pcode": atanan, "ilce": bilgi["ad"] if bilgi else None, "ilce_coklu": len(il) > 1,
            "ilceler_json": json.dumps([{"pcode": p, "ad": ilce_bilgi[p]["ad"], "hucre": n} for p, n in il], ensure_ascii=False),
            "ilce_kapsama_orani": float(bilgi["kapsama_orani"]) if bilgi else np.nan,
            "ilce_kapsam_durumu": bilgi["durum"] if bilgi else None,
            "kismi_ilce_var": any(ilce_bilgi[p]["durum"] == "kismi" for p, _ in il),
            "etkenler_json": json.dumps(en_etkili_uc(katki_b[i], duzey_b[i], adlar, isaretler, is_turu=is_turu, sehir_adlari=sehir_adlari), ensure_ascii=False)})
    kat = pd.DataFrame(satirlar)
    if is_turu in RAKIP_BIRIMI:   # yalnızca iş türüne özgü birimi olan katmanlarda sütun var; market ve diğer katmanlar değişmez
        kat["rakip_birimi"] = RAKIP_BIRIMI[is_turu]
    kat["rakip_degeri"] = (hucre.assign(_k=kod).groupby("_k")["ham_rakip"].median().reindex(range(nb)).to_numpy(dtype=float)
                           if rakip_var else np.nan)
    sira = pd.array([pd.NA] * nb, dtype="Int64")
    alt = pd.array([pd.NA] * nb, dtype="Int64")
    ust = pd.array([pd.NA] * nb, dtype="Int64")
    p5 = np.full(nb, np.nan)
    p50 = np.full(nb, np.nan)
    p95 = np.full(nb, np.nan)
    idx = np.where(siralanan)[0]
    sira[idx] = sira_nokta
    p5[idx], p50[idx], p95[idx] = p5s, p50s, p95s
    gosterim = [aralik_goster(a, b) for a, b in zip(p5s, p95s)]
    alt[idx] = [g[0] for g in gosterim]
    ust[idx] = [g[1] for g in gosterim]
    kat["sira"], kat["sira_p5"], kat["sira_p50"], kat["sira_p95"], kat["sira_alt"], kat["sira_ust"] = sira, p5, p50, p95, alt, ust
    kat["aralik_genisligi"] = p95 - p5
    # bağımsız sağlama (pandas groupby ve ayrı hesap)
    gb = pd.DataFrame({"b": bolge.astype(str), "e": e0}).groupby("b")["e"].mean().reindex(ids).to_numpy()
    sagl = {"bolge_skor_groupby_en_buyuk_fark": float(np.abs(gb - skor).max()),
            "hucre_toplami": int(say.sum()), "bolge_sayisi": int(nb),
            "ilce_hucre_toplami_tutuyor": bool(sum(n for il in ilce_liste for _, n in il) == int(hucre["ilce_pcode"].notna().sum())),
            "siralanan_nokta_sira_aralikta": int(((sira_nokta >= p5s - 1e-9) & (sira_nokta <= p95s + 1e-9)).sum())}
    return {"katman": kat, "deneme": S, "hucre": {"endeks": e0, "sira_p5": np.percentile(hucre_sira, 5, axis=1),
                                                  "sira_p50": np.percentile(hucre_sira, 50, axis=1), "sira_p95": np.percentile(hucre_sira, 95, axis=1)},
            "sagl": sagl, "katki_h": katki_h}


# ---------------------------------------------------------------- sorgu (hazır katmandan; hesap yok, yalnızca süzgeçli yeniden sıralama)
def rakip_esikleri(katman):
    """Şehirdeki SIRALANAN bölgelerin rakip değeri dağılımından: orta = 90., düşük = 75. yüzdelik (doğrusal aradeğer). Rakip değeri yoksa None."""
    r = katman.loc[katman["siralandi"], "rakip_degeri"].to_numpy(dtype=float)
    if len(r) == 0 or np.isnan(r).all():
        return None
    return {k: float(np.percentile(r, q)) for k, q in RAKIP_YUZDELIK.items() if q is not None}


def _tr_kucuk(s):
    return str(s).replace("İ", "i").replace("I", "ı").lower()


def ilce_coz(ilce_tablosu, girdi):
    """İlçe adını (Türkçe ya da ASCII) ya da adm2_pcode'u pcode'a çevirir; bilinmiyorsa hata. ilce_tablosu: [{'pcode','ad','ad_ascii',...}]."""
    g = _tr_kucuk(girdi)
    for r in ilce_tablosu:
        if g in (_tr_kucuk(r["pcode"]), _tr_kucuk(r["ad"]), _tr_kucuk(r["ad_ascii"])):
            return r["pcode"]
    raise BolgeHatasi(f"bilinmeyen ilçe: {girdi!r}")


def rakip_metni(deger, rakip_var, birim=None):
    """birim None: market (eski metinler birebir); 'spor salonu': spor salonu metinleri (karar 55)."""
    if not rakip_var:
        return "uygulanmaz"
    if deger is None or (isinstance(deger, float) and np.isnan(deger)):
        return "bilinmiyor"
    if birim == "spor salonu":
        if deger == 0:
            return "veri kaynağında kayıtlı rakip yok (0, çevrede spor salonu olmadığı anlamına gelmez)"
        return f"veri kaynağında kayıtlı spor salonu: {_sayi_tr(deger)} (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)"
    if deger == 0:
        return "veri kaynağında kayıtlı rakip yok (0, çevrede market olmadığı anlamına gelmez)"
    return f"veri kaynağında kayıtlı market mağazası: {_sayi_tr(deger)} (bölgedeki aday hücrelerin ortancası, 10 dk yürüme çevresi)"


def sorgu(katman, deneme, ilce_tablosu, rakip_var, *, ilceler=None, rakip_toleransi="yuksek", ilk=ILK_N, rakip_esik=None):
    """Hazır katman ve deneme matrisinden en iyi `ilk` bölge. ilceler: pcode listesi (None = bütün şehir); rakip_toleransi: yuksek|orta|dusuk.
    Süzgeç seçilince sıra ve aralık SEÇİLEN bölgeler içinde, her denemede yeniden sıralanarak hesaplanır; şehir sırası da döner.
    Hiç kapsanmayan ilçe (durum 'yok') seçilemez (karar 6, 17). Boş sonuç hata değildir (bos=True)."""
    tol = _tr_kucuk(rakip_toleransi).replace("ü", "u").replace("ş", "s")
    if tol not in RAKIP_YUZDELIK:
        raise BolgeHatasi(f"bilinmeyen rakip toleransı: {rakip_toleransi!r}; geçerli: yuksek, orta, dusuk")
    sir = katman[katman["siralandi"]].reset_index(drop=True)
    birim = str(katman["rakip_birimi"].iloc[0]) if "rakip_birimi" in katman.columns and len(katman) else None
    if deneme.shape != (deneme.shape[0], len(sir)):
        raise BolgeHatasi("deneme matrisi ile sıralanan bölge sayısı uyuşmuyor")
    if not sir["bolge"].is_monotonic_increasing:
        raise BolgeHatasi("katman bölge kimliğine göre sıralı olmalı")
    tablo = {r["pcode"]: r for r in ilce_tablosu}
    secilen = None
    if ilceler:
        secilen = list(dict.fromkeys(ilceler))
        for p in secilen:
            if p not in tablo:
                raise BolgeHatasi(f"bilinmeyen ilçe: {p!r}")
            if tablo[p]["durum"] == "yok":
                raise BolgeHatasi(f"{tablo[p]['ad']}: bu ilçe hiç kapsanmıyor; seçilemez (karar 6, 17)")
    maske = np.ones(len(sir), dtype=bool) if secilen is None else sir["ilce_pcode"].isin(secilen).to_numpy()
    ilce_secili_sayisi = int(maske.sum())
    elenen, durum_tol, esik = 0, "uygulanmaz", None
    if not rakip_var:
        durum_tol = "uygulanmaz"
    elif RAKIP_YUZDELIK[tol] is None:
        durum_tol = "süzgeç yok"
    else:
        esikler = rakip_esik if rakip_esik is not None else rakip_esikleri(katman)
        if esikler is None:
            raise BolgeHatasi("rakip eşikleri hesaplanamadı")
        esik = float(esikler[tol])
        ele = (sir["rakip_degeri"].to_numpy(dtype=float) > esik) & maske
        elenen = int(ele.sum())
        maske = maske & ~ele
        durum_tol = "uygulandı"
    sonuc = {"kume_bolge_sayisi": int(maske.sum()), "sehir_bolge_sayisi": int(len(sir)), "ilce_secili_bolge_sayisi": ilce_secili_sayisi,
             "ilceler": secilen, "rakip_toleransi": RAKIP_ADLARI[tol], "rakip_toleransi_durumu": durum_tol,
             "elenen_bolge_sayisi": elenen, "rakip_esigi": esik, "bos": False, "mesaj": None, "bolgeler": [],
             "aralik_notu": ARALIK_NOTU, "sinirlilik_notu": SINIRLILIK_NOTU}
    if maske.sum() == 0:
        sonuc["bos"] = True
        sonuc["mesaj"] = ("Seçilen ilçede sıralanan bölge yok." if ilce_secili_sayisi == 0 else
                          "Rakip toleransı seçilen bütün bölgeleri eledi; bu süzgeçte sıralanan bölge kalmadı.")
        return sonuc
    alt_kume = sir[maske].reset_index(drop=True)
    S = deneme[:, maske]
    R = sirala(S)
    p5, p50, p95 = aralik_hesapla(R)
    sira = sirala(alt_kume["skor"].to_numpy())
    N = len(alt_kume)
    for i in np.argsort(sira, kind="stable")[:ilk]:
        r = alt_kume.iloc[i]
        lo, hi = aralik_goster(p5[i], p95[i])
        sh_lo, sh_hi = int(r["sira_alt"]), int(r["sira_ust"])
        etk = json.loads(r["etkenler_json"])
        kismi = r["ilce_kapsam_durumu"] == "kismi"
        sonuc["bolgeler"].append({
            "bolge": r["bolge"], "lat": float(r["lat"]), "lng": float(r["lng"]), "skor": float(r["skor"]), "aday_hucre": int(r["aday_hucre"]),
            "sira": int(sira[i]), "sira_alt": lo, "sira_ust": hi, "sira_p5": float(p5[i]), "sira_p95": float(p95[i]), "kume_bolge_sayisi": int(N),
            "sira_metni": f"Sıra {int(sira[i])} ({N} bölge içinde; ağırlıklar değişince {lo}-{hi})",
            "sehir_sira": int(r["sira"]), "sehir_sira_alt": sh_lo, "sehir_sira_ust": sh_hi,
            "sehir_sira_metni": f"Şehir genelinde sıra {int(r['sira'])} ({len(sir)} bölge içinde; ağırlıklar değişince {sh_lo}-{sh_hi})",
            "ilce_pcode": r["ilce_pcode"], "ilce": r["ilce"], "ilce_coklu": bool(r["ilce_coklu"]), "ilceler": json.loads(r["ilceler_json"]),
            "kapsama_orani": float(r["ilce_kapsama_orani"]), "kapsam_durumu": r["ilce_kapsam_durumu"],
            "kapsam_uyarisi": (f"{r['ilce']}: kısmi kapsam (kapsama oranı %{100 * float(r['ilce_kapsama_orani']):.1f}".replace(".", ",") + ")") if kismi else None,
            "rakip_degeri": None if not rakip_var else float(r["rakip_degeri"]), "rakip_metni": rakip_metni(float(r["rakip_degeri"]) if rakip_var else None, rakip_var, birim),
            "etkenler": etk})
    return sonuc


# ---------------------------------------------------------------- dosya hesabı
def ilce_bilgisi(sehir, kok):
    """pcode -> {'ad' (Türkçe), 'ad_ascii', 'kapsama_orani', 'durum'} (ilce_kapsam csv + endeks_calistir.ilce_adlari)."""
    kap_yol = kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv"
    kap = pd.read_csv(kap_yol)
    adlar = ec.ilce_adlari(kok, kap_yol)
    return {r["adm2_pcode"]: {"ad": adlar[r["adm2_pcode"]][0], "ad_ascii": r["adm2_name"], "kapsama_orani": float(r["kapsama_orani"]),
                              "durum": r["durum"]} for _, r in kap.iterrows()}


def market_rakip_notu_sayilari(sehir, kok, surum=sh.VARSAYILAN_OVERTURE_SURUM):
    """Karar 50 rakip notunun sayıları şehrin veri dosyasından: zinciri BİM olan mağaza kaydı ve zinciri bilinmeyen mağaza sayısı."""
    yol = sh.marketler_parquet(sehir, surum, kok)
    if not yol.is_file():
        raise BolgeHatasi("market noktaları dosyası yok (rakip notu sayıları hesaplanamadı)")
    m = pd.read_parquet(yol, columns=["nokta_turu", "zincir"])
    m = m[m["nokta_turu"] == "magaza"]
    return {"bim_kayit": int((m["zincir"] == "BİM").sum()), "zinciri_bilinmeyen_magaza": int((m["zincir"] == "bilinmiyor").sum()),
            "magaza": int(len(m)), "veri_surumu": surum}


def rakip_notu_metni(s, sehir_adi, bulunma_eki):
    """Karar 50 rakip notu; sayılar şehrin verisinden (market_rakip_notu_sayilari); bulunma eki şehir kaydından (sehir.bulunma_eki), sabit ek yok."""
    bilinmeyen = f"{s['zinciri_bilinmeyen_magaza']:,}".replace(",", ".")
    return (f"Rakip sayısı yalnızca veri kaynağındaki mağazaları sayar; 0, çevrede market olmadığı anlamına gelmez. "
            f"{sehir_adi}{bulunma_eki} BİM için yalnızca {s['bim_kayit']} kayıt var; {bilinmeyen} mağazanın zinciri bilinmiyor.")


def _dagilim(x):
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return None
    return {"min": float(x.min()), "p5": float(np.percentile(x, 5)), "ortanca": float(np.median(x)), "ortalama": float(x.mean()),
            "p95": float(np.percentile(x, 95)), "maks": float(x.max())}


def sinirlilik_notu_sehir(sehir):
    """Katman meta ve özetindeki sınırlılık notu, şehir kaydına göre: yaya akışı testi yapıldıysa karar 51 metni; yapılamadıysa o şehrin görünür notu
    (İstanbul'un sınama cümlesi başka şehrin katmanına yazılmaz; karar 59)."""
    u = sh.uygulama_kaydi(sehir)
    return SINIRLILIK_NOTU if u["yaya_testi"] == "yapildi" else u["gorunur_not"]


def hesapla_is_turu(sehir, is_turu, kok=None):
    """Tek iş türü için bütün hesap (dosya yazmaz). Sağlama tutmazsa BolgeHatasi."""
    if is_turu not in TUM_IS_TURLERI:
        raise BolgeHatasi(f"bilinmeyen iş türü {is_turu!r}; geçerli: {', '.join(TUM_IS_TURLERI)}")
    sh.sehir_bilgi(sehir)
    kok = pathlib.Path(kok) if kok else sh.KOK
    py, ey = profil_yolu(is_turu, kok), endeks_yolu(sehir, is_turu, kok)
    iy = kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet"
    sh.girdi_denetle(py, ey, iy, kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv")
    profil = en.profil_oku(py)
    bil = profil["bilesenler"]
    adlar, isaretler = [b["ad"] for b in bil], [b["isaret"] for b in bil]
    w0 = np.array([b["agirlik"] for b in bil], dtype=float)
    e = pd.read_parquet(ey)
    pc = [f"p_{a}" for a in adlar]
    eksik = [c for c in pc + ["h3", "endeks", "ham_skor", "sira_p5", "sira_p95", "adm2_pcode"] if c not in e.columns]
    if eksik:
        raise BolgeHatasi(f"endeks dosyasında sütun yok: {eksik}")
    rakip_var = "rakip" in adlar
    if rakip_var and "ham_rakip" not in e.columns:
        raise BolgeHatasi("profilde rakip bileşeni var ama endeks dosyasında ham_rakip yok")
    ilce_h = pd.read_parquet(iy, columns=["h3", "adm2_pcode"]).rename(columns={"adm2_pcode": "ilce_pcode"})
    hucre = e[["h3"] + (["ham_rakip"] if rakip_var else [])].merge(ilce_h, on="h3", how="left", validate="one_to_one")
    ilce_uyumsuz = int((hucre["ilce_pcode"].fillna("-").to_numpy() != e["adm2_pcode"].fillna("-").to_numpy()).sum())
    B = np.ascontiguousarray(e[pc].to_numpy(dtype=float))   # endeksi üreten araçla aynı bellek düzeni (BLAS toplama sırası eşitlikleri etkiler)
    ib = ilce_bilgisi(sehir, kok)
    sehir_adlari = sh.uygulama_kaydi(sehir).get("etken_adlari") or {}
    s = birlestir(hucre, B, w0, adlar, isaretler, ib, n_deneme=ec.N_DENEME, seed=ec.SEED, aralik=ec.ARALIK_ANA, rakip_var=rakip_var,
                  is_turu=is_turu, sehir_adlari=sehir_adlari)
    kat, hs = s["katman"], s["hucre"]
    # sağlama 1: nokta hücre skoru endeks dosyasıyla; sağlama 2: denemeler yeniden üretildi (hücre sıra aralığı dosyayla)
    fark_e = float(np.abs(hs["endeks"] - e["endeks"].to_numpy()).max())
    fark_ham = float(np.abs(agirlikli_toplam(B, w0) - e["ham_skor"].to_numpy()).max())
    fark_p5 = float(np.abs(hs["sira_p5"] - e["sira_p5"].to_numpy()).max())
    fark_p95 = float(np.abs(hs["sira_p95"] - e["sira_p95"].to_numpy()).max())
    kt = [f"katki_{a}" for a in adlar]
    fark_katki = float(np.abs(s["katki_h"] - e[kt].to_numpy()).max()) if all(c in e.columns for c in kt) else None
    sag = {"nokta_endeks_en_buyuk_fark": fark_e, "nokta_ham_skor_en_buyuk_fark": fark_ham,
           "hucre_sira_p5_en_buyuk_fark": fark_p5, "hucre_sira_p95_en_buyuk_fark": fark_p95, "katki_en_buyuk_fark": fark_katki,
           "bolge_skor_groupby_en_buyuk_fark": s["sagl"]["bolge_skor_groupby_en_buyuk_fark"],
           "ilce_uyumsuz_hucre": ilce_uyumsuz, "ilce_hucre_toplami_tutuyor": s["sagl"]["ilce_hucre_toplami_tutuyor"],
           "hucre_toplami_aday": s["sagl"]["hucre_toplami"] == len(e), "tolerans": TOLERANS}
    sag["tuttu"] = bool(fark_e <= TOLERANS and fark_ham <= TOLERANS and fark_p5 <= TOLERANS and fark_p95 <= TOLERANS
                        and (fark_katki is None or fark_katki <= TOLERANS) and sag["bolge_skor_groupby_en_buyuk_fark"] <= TOLERANS
                        and ilce_uyumsuz == 0 and sag["ilce_hucre_toplami_tutuyor"] and sag["hucre_toplami_aday"])
    if not sag["tuttu"]:
        raise BolgeHatasi(f"{is_turu}: sağlama tutmadı; çalışma durdu, hiçbir dosya yazılmadı: " + json.dumps(sag, ensure_ascii=False))
    sir = kat[kat["siralandi"]]
    esik = rakip_esikleri(kat) if rakip_var else None
    notu = None
    if is_turu == "market":
        notu = market_rakip_notu_sayilari(sehir, kok)
        notu["metin"] = rakip_notu_metni(notu, sh.sehir_bilgi(sehir).get("ad") or sehir.capitalize(), sh.bulunma_eki(sehir))
    ilce_tab = []
    for p, b in sorted(ib.items()):
        sub = kat[kat["ilce_pcode"] == p]
        ilce_tab.append({"pcode": p, "ad": b["ad"], "ad_ascii": b["ad_ascii"], "kapsama_orani": b["kapsama_orani"], "durum": b["durum"],
                         "bolge_sayisi": int(len(sub)), "siralanan_bolge_sayisi": int(sub["siralandi"].sum())})
    meta = {"sehir": sehir, "is_turu": is_turu, "bolge_cozunurlugu": BOLGE_COZUNURLUGU, "asgari_aday_hucre": ASGARI_HUCRE,
            "deneme": ec.N_DENEME, "seed": ec.SEED, "agirlik_araligi": list(ec.ARALIK_ANA), "yuvarlama_ondalik": YUVARLAMA,
            "profil": py.relative_to(kok).as_posix(), "profil_sha256": _sha(py), "profil_durumu": profil["durum"],
            "endeks_dosyasi": ey.relative_to(kok).as_posix(), "endeks_sha256": _sha(ey),
            "bilesenler": [{"ad": a, "isaret": i, "agirlik": float(w), "sade_ad": etken_adi(a, is_turu, sehir_adlari)} for a, i, w in zip(adlar, isaretler, w0)],
            "agirliklar_notu": "Varsayılan ağırlıklar (profil dosyası); kalibre edilmedi.",
            "rakip_bileseni_var": bool(rakip_var), "rakip_toleransi": ("rakip bileşeni var: yuksek (süzgeç yok), orta (> 90. yüzdelik elenir), dusuk (> 75. yüzdelik elenir)"
                                                                         if rakip_var else "uygulanmaz (profilde rakip bileşeni yok)"),
            "rakip_esikleri": esik, "rakip_notu": notu, "ilceler": ilce_tab,
            "aralik_notu": ARALIK_NOTU, "sinirlilik_notu": sinirlilik_notu_sehir(sehir), "uyari": UYARI,
            "sayilar": {"bolge": int(len(kat)), "siralanan": int(len(sir)), "siralanmayan": int(len(kat) - len(sir))},
            "sagl_tuttu": True}
    if is_turu in RAKIP_BIRIMI:
        meta["rakip_birimi"] = RAKIP_BIRIMI[is_turu]
        meta["sinirlilik_notu_is_turu"] = SPOR_SALONU_NOTU
    return {"katman": kat, "deneme": s["deneme"], "meta": meta, "sag": sag, "sagl_ek": s["sagl"], "sir": sir, "kok": kok}


def ozet_bolumu(r):
    """models/bolge_ozet_<şehir>.json için iş türü özeti: yalnızca sayılar ve dağılımlar (bölge ya da hücre kimliği yok)."""
    kat, sir, meta = r["katman"], r["sir"], r["meta"]
    ilk10 = sir.nsmallest(10, "sira")
    en1 = {}
    for j in sir["etkenler_json"]:
        b = json.loads(j)[0]["bilesen"]
        en1[b] = en1.get(b, 0) + 1
    return {
        "profil": meta["profil"], "profil_durumu": meta["profil_durumu"], "agirliklar": {b["ad"]: b["agirlik"] for b in meta["bilesenler"]},
        "bolge_sayisi": meta["sayilar"]["bolge"], "siralanan": meta["sayilar"]["siralanan"], "siralanmayan": meta["sayilar"]["siralanmayan"],
        "aday_hucre_toplami": int(kat["aday_hucre"].sum()),
        "siralanan_aday_hucre_dagilimi": _dagilim(sir["aday_hucre"]),
        "siralanmayan_aday_hucre_dagilimi": {str(k): int(v) for k, v in kat.loc[~kat["siralandi"], "aday_hucre"].value_counts().sort_index().items()},
        "aralik_genisligi_p95_p5": _dagilim(sir["aralik_genisligi"]),
        "aralik_genisligi_ilk10": _dagilim(ilk10["aralik_genisligi"]),
        "nokta_sira_aralik_icinde": int(r["sagl_ek"]["siralanan_nokta_sira_aralikta"]),
        "ilce_coklu_bolge": int(kat["ilce_coklu"].sum()), "kismi_kapsamli_ilcede_siralanan_bolge": int((sir["ilce_kapsam_durumu"] == "kismi").sum()),
        "ilce_sayisi_siralanan_bolgeli": int(sir["ilce_pcode"].nunique()),
        "ilk_etken_dagilimi": dict(sorted(en1.items(), key=lambda kv: (-kv[1], kv[0]))),
        "rakip_toleransi": meta["rakip_toleransi"],
        "rakip_esikleri": meta["rakip_esikleri"],
        "rakip_degeri_dagilimi": _dagilim(sir["rakip_degeri"]) if meta["rakip_bileseni_var"] else None,
        "rakip_notu_sayilari": None if meta["rakip_notu"] is None else {k: v for k, v in meta["rakip_notu"].items() if k != "metin"},
        "elenen_bolge_sayisi": ({k: int((sir["rakip_degeri"].to_numpy(dtype=float) > v).sum()) for k, v in meta["rakip_esikleri"].items()}
                                if meta["rakip_esikleri"] else None),
        "saglama": r["sag"]}


def _json_hazirla(o):
    if isinstance(o, dict):
        return {str(k): _json_hazirla(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_json_hazirla(v) for v in o]
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def calistir(sehir, is_turleri=IS_TURLERI, kok=None, yeniden=False):
    """Hesaplar, sağlar; sağlama tutarsa dosyaları yazar. Var olan çıktının üzerine yazmaz (yeniden=True değilse BolgeHatasi)."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    var = []
    for t in is_turleri:
        var += [p.name for p in cikti_yollari(sehir, t, kok).values() if p.exists()]
    oz_yol = ozet_yolu(sehir, kok)
    # yalnızca ek iş türleri (spor_salonu) istenirse mevcut özet dosyasına bölüm EKLENİR; diğer bölümlerin içeriği değişmez (karar 55)
    ekle = bool(is_turleri) and all(t in EK_IS_TURLERI for t in is_turleri)
    if oz_yol.exists() and not ekle:
        var.append(oz_yol.name)
    if oz_yol.exists() and ekle:
        mevcut = json.loads(oz_yol.read_text(encoding="utf-8"))
        var += [f"{oz_yol.name}:{t}" for t in is_turleri if t in mevcut.get("is_turleri", {})]
    if var and not yeniden:
        raise BolgeHatasi("çıktı zaten var; ezilmez (--yeniden ile yeniden üretilir): " + ", ".join(var))
    sonuc = {t: hesapla_is_turu(sehir, t, kok) for t in is_turleri}   # önce hepsi hesaplanır: hata olursa hiçbir dosya yazılmaz
    for t, r in sonuc.items():
        y = cikti_yollari(sehir, t, kok)
        y["katman"].parent.mkdir(parents=True, exist_ok=True)
        r["katman"].to_parquet(y["katman"], index=False)
        np.save(y["deneme"], r["deneme"])
        y["meta"].write_text(json.dumps(_json_hazirla(r["meta"]), ensure_ascii=False, indent=1), encoding="utf-8")
    if ekle and oz_yol.exists():
        ozet = json.loads(oz_yol.read_text(encoding="utf-8"))
        for t, r in sonuc.items():
            ozet["is_turleri"][t] = _json_hazirla(ozet_bolumu(r))
        oz_yol.write_text(json.dumps(ozet, ensure_ascii=False, indent=1), encoding="utf-8")
        return sonuc
    ozet = {"meta": {"sehir": sehir, "bolge_cozunurlugu": BOLGE_COZUNURLUGU, "asgari_aday_hucre": ASGARI_HUCRE, "deneme": ec.N_DENEME, "seed": ec.SEED,
                     "agirlik_araligi": list(ec.ARALIK_ANA), "yuvarlama_ondalik": YUVARLAMA, "uyari": UYARI, "aralik_notu": ARALIK_NOTU,
                     "sinirlilik_notu": sinirlilik_notu_sehir(sehir),
                     "not": "Yalnızca özet: bölge ya da hücre kimliği listesi içermez. Katmanlar data/uygulama/<şehir>/ altındadır (git dışı)."},
             "is_turleri": {t: ozet_bolumu(r) for t, r in sonuc.items()}}
    oz_yol.write_text(json.dumps(_json_hazirla(ozet), ensure_ascii=False, indent=1), encoding="utf-8")
    return sonuc


def katman_oku(sehir, is_turu, kok=None):
    """Hazır katmanı okur: (katman DataFrame, deneme matrisi, meta). Hesap yapmaz."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    y = cikti_yollari(sehir, is_turu, kok)
    for p in y.values():
        if not p.is_file():
            raise BolgeHatasi(f"katman dosyası yok: {p.name} (önce tools/bolge_birlestir.py çalıştırılmalı)")
    return pd.read_parquet(y["katman"]), np.load(y["deneme"]), json.loads(y["meta"].read_text(encoding="utf-8"))


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(ap)
    ap.add_argument("--is-turu", action="append", choices=TUM_IS_TURLERI, default=None,
                    help="yalnızca bu iş türü (tekrarlanabilir; varsayılan ilk dördü; spor_salonu yalnızca burada seçilir)")
    ap.add_argument("--yeniden", action="store_true", help="bu aracın kendi çıktılarını yeniden üret")
    a = ap.parse_args(argv)
    try:
        s = calistir(a.sehir, tuple(a.is_turu) if a.is_turu else IS_TURLERI, a.kok, a.yeniden)
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi) as hata:
        sh.hata_cik(hata)
        return 2
    except BolgeHatasi as hata:
        print(f"DUR: {hata}", file=sys.stderr)
        return 3
    for t, r in s.items():
        n = r["meta"]["sayilar"]
        print(f"{t}: bölge {n['bolge']}, sıralanan {n['siralanan']}, sıralanmayan {n['siralanmayan']}; sağlama tuttu: {r['sag']['tuttu']}")
    return 0


if __name__ == "__main__":
    sys.exit(cli())
