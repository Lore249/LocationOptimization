"""Faz 5, Kapı 5 öncesi market biçim incelemesi (salt okunur; ciro/yaya sayısı değildir).
Soru: indirim ve süpermarket endekslerinin ilk 10 hücresinde rakip sayısı neden 0? (A1-A4 doğrulama, B senaryo etkisi.)
Kullanım: python tools/market_bicim_inceleme.py --sehir istanbul
Okur (yalnızca okur): data/ham/overture/marketler_<sehir>_bbox_<sürüm>.parquet (zincir, format, nokta_turu, tax_primary, lat, lon),
data/islenmis/h3_<sehir>.parquet, features/h3_ozellikler_<sehir>.parquet, features/kategori_10dk_<sehir>.parquet,
features/endeks_<sehir>_market_<biçim>.parquet, models/profiller/market.json, data/islenmis/ilce_kapsam_<sehir>.csv.
YAZAR yalnızca iki dosya: models/market_bicim_inceleme_<sehir>.json ve reports/hesaplama-faz5-market-bicim.md.
Senaryolar bellekte kalır. Hesap fonksiyonları (aday_huff, yaricap_toplami, endeks.*, siralama.*) içe aktarılır, yeniden yazılmaz.
S0 (bugünkü tanım) endeks dosyalarıyla aynı çıkmazsa S0Hatasi atılır ve senaryolara geçilmez; hiçbir dosya yazılmaz."""
import argparse
import json
import pathlib
import re
import subprocess
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import endeks as en
import endeks_calistir as ec
import sehir as sh
from huff_aday import aday_huff
from huff_calistir import CEKICILIK, D_MAX, D_MIN, FORMATLAR
from izokron import yaricap_toplami, yurume_esigi_m
from siralama import ilk_k_ortusme, spearman

ALFA = 1.8                      # profildeki cekim bileşeni (cekim_<biçim>_a18); kalibre edilmedi
ON_ZINCIRLER = ("A101", "ŞOK", "BİM", "Migros", "CarrefourSA")
GRUPLAR = ON_ZINCIRLER + ("diğer zincir", "bilinmiyor")
BICIM_SIRA = ("indirim", "süpermarket", "mahalle market")        # FORMATLAR değerleri
S1_ESLEME = {"BİM": "indirim", "A101": "indirim", "ŞOK": "indirim",
             "Migros": "süpermarket", "Macrocenter": "süpermarket", "CarrefourSA": "süpermarket"}
TOLERANS = 1e-9
RAPOR_AD = "hesaplama-faz5-market-bicim.md"
K10, K20, ORAN = 10, 20, 0.10


class S0Hatasi(RuntimeError):
    """S0 (bugünkü tanım) bellekte yeniden üretildi ama endeks dosyalarıyla aynı çıkmadı."""


# ---------------------------------------------------------------- A1: zincir x biçim
def zincir_grubu(z):
    if z in ON_ZINCIRLER:
        return z
    return "bilinmiyor" if z == "bilinmiyor" else "diğer zincir"


def _zincir_sirasi(m):
    diger = [z for z, _ in m["zincir"].value_counts().items() if z not in ON_ZINCIRLER and z != "bilinmiyor"]
    var = set(m["zincir"])
    return [z for z in ON_ZINCIRLER if z in var] + diger + (["bilinmiyor"] if "bilinmiyor" in var else [])


def capraz_tablolar(m):
    """Zincir x biçim (mağaza ve toptan ayrı), biçim toplamları, taxonomy.primary x zincir. Girdi sütunları:
    zincir, format, nokta_turu, tax_primary. Hiçbir işletme adı kullanılmaz."""
    sira = _zincir_sirasi(m)
    out = {"zincir_sirasi": sira}
    for ad, nt in (("magaza", "magaza"), ("toptan", "toptan")):
        a = m[m["nokta_turu"] == nt]
        t = {z: {f: int(((a["zincir"] == z) & (a["format"] == f)).sum()) for f in BICIM_SIRA} for z in sira}
        out[f"zincir_format_{ad}"] = t
        taxs = sorted(set(m["tax_primary"]))
        out[f"tax_zincir_{ad}"] = {x: {z: int(((a["tax_primary"] == x) & (a["zincir"] == z)).sum()) for z in sira} for x in taxs}
    b = {}
    for f in BICIM_SIRA:
        mg = m[(m["nokta_turu"] == "magaza") & (m["format"] == f)]
        tp = m[(m["nokta_turu"] == "toptan") & (m["format"] == f)]
        bil = int((mg["zincir"] != "bilinmiyor").sum())
        b[f] = {"magaza": int(len(mg)), "zinciri_bilinen": bil, "zinciri_bilinmeyen": int(len(mg)) - bil,
                "toptan": int(len(tp)), "toptan_zinciri_bilinen": int((tp["zincir"] != "bilinmiyor").sum())}
    out["bicim_toplam"] = b
    out["format_kategori_magaza"] = {x: {f: int(((m["nokta_turu"] == "magaza") & (m["tax_primary"] == x) & (m["format"] == f)).sum())
                                         for f in BICIM_SIRA} for x in sorted(set(m["tax_primary"]))}
    return out


# ---------------------------------------------------------------- senaryo kümeleri
def senaryo_kumeleri(m, senaryo):
    """{biçim anahtarı: mağaza tablosu}; toptan hariç. S0: bugünkü biçim. S1: BİM/A101/ŞOK->indirim,
    Migros/Macrocenter/CarrefourSA->süpermarket, kalanlar bugünkü kategori kuralı. S2: üç biçimde de bütün mağazalar."""
    mg = m[m["nokta_turu"] == "magaza"]
    if senaryo == "S0":
        return {fk: mg[mg["format"] == fad] for fk, fad in FORMATLAR.items()}
    if senaryo == "S1":
        yeni = mg["zincir"].map(S1_ESLEME).fillna(mg["format"])
        return {fk: mg[yeni == fad] for fk, fad in FORMATLAR.items()}
    if senaryo == "S2":
        return {fk: mg for fk in FORMATLAR}
    raise ValueError(f"senaryo geçersiz: {senaryo!r}")


# ---------------------------------------------------------------- yardımcılar
def ilk_k_indeks(skor, k):
    """En yüksek k skorun indeksleri; bağlarda hücre sırası (siralama.ilk_k_ortusme ile aynı kural)."""
    return np.argsort(-np.asarray(skor, dtype=float), kind="stable")[:k]


def ilk_yuzde_adet(n, oran=ORAN):
    """İlk %oran hücre sayısı (aşağı yuvarlama): 18.071 -> 1.807 (kesirli 1.807,1)."""
    return int(np.floor(n * oran + 1e-9))


def sifir_orani(x, idx=None):
    """(sıfır sayısı, taban sayısı, oran); idx verilirse yalnızca o hücrelerde."""
    x = np.asarray(x)
    if idx is not None:
        x = x[np.asarray(idx)]
    if len(x) == 0:
        raise ValueError("boş küme")
    s = int((x == 0).sum())
    return s, int(len(x)), s / len(x)


def _say(hlat, hlng, mk_lat, mk_lng, w, r_m):
    if len(mk_lat) == 0:
        return np.zeros(len(hlat))
    return yaricap_toplami(hlat, hlng, mk_lat, mk_lng, w, r_m)


def magaza_dagilimi(hlat, hlng, m, r_m):
    """Her hücre için r_m içindeki BÜTÜN mağaza (toptan hariç) sayısı: toplam, zincir grupları, biçim kırılımı; toptan ayrı."""
    hlat, hlng = np.asarray(hlat, dtype=float), np.asarray(hlng, dtype=float)
    mg = m[m["nokta_turu"] == "magaza"]
    tp = m[m["nokta_turu"] == "toptan"]
    sonuc = [dict() for _ in range(len(hlat))]
    grup = mg["zincir"].map(zincir_grubu).to_numpy()
    for g in GRUPLAR:
        v = _say(hlat, hlng, mg["lat"], mg["lon"], (grup == g).astype(float), r_m)
        for i, x in enumerate(v):
            sonuc[i][g] = int(x)
    for f in BICIM_SIRA:
        v = _say(hlat, hlng, mg["lat"], mg["lon"], (mg["format"].to_numpy() == f).astype(float), r_m)
        for i, x in enumerate(v):
            sonuc[i][f"format:{f}"] = int(x)
    top = _say(hlat, hlng, mg["lat"], mg["lon"], np.ones(len(mg)), r_m)
    tpt = _say(hlat, hlng, tp["lat"], tp["lon"], np.ones(len(tp)), r_m)
    for i in range(len(hlat)):
        sonuc[i]["toplam"] = int(top[i])
        sonuc[i]["toptan"] = int(tpt[i])
    return sonuc


def s0_fark(hesap, dosya):
    """Anahtar başına en büyük mutlak fark; şekil uyuşmazsa ValueError."""
    out = {}
    for k, a in hesap.items():
        b = dosya[k]
        a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
        if a.shape != b.shape:
            raise ValueError(f"{k}: şekil uyuşmuyor {a.shape} != {b.shape}")
        out[k] = float(np.abs(a - b).max()) if a.size else 0.0
    return out


def karar_izi_tara(kok, kayitlar):
    """Her kayıt {dosya, desen, not} için dosyada deseni (düz metin) içeren İLK satırı bulur; dosya/satır yoksa bulundu=False."""
    kok = pathlib.Path(kok)
    sonuc = []
    for k in kayitlar:
        yol = kok / k["dosya"]
        satir = None
        if yol.exists():
            for i, s in enumerate(yol.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if k["desen"] in s:
                    satir = i
                    break
        sonuc.append({"dosya": k["dosya"], "aranan": k["desen"], "satir": satir, "bulundu": satir is not None, "not": k["not"]})
    return sonuc


def acik_ifade_tara(kok, klasorler, haric=()):
    """Aynı satırda hem bir ön zincir (A101, ŞOK, BİM) hem 'mahalle market' geçen satırlar (yalnızca dosya:satır; metin yazılmaz)."""
    kok = pathlib.Path(kok)
    bulgu = []
    for kl in klasorler:
        for p in sorted((kok / kl).glob("*.md")):
            rel = f"{kl}/{p.name}"
            if rel in haric:
                continue
            for i, s in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                n = s.lower()
                if any(z in s for z in ("A101", "ŞOK", "BİM")) and ("mahalle market" in n or "mahalle_market" in n or "mahalle marketi" in n):
                    bulgu.append(f"{rel}:{i}")
    return bulgu


# ---------------------------------------------------------------- hücre özellikleri (S0/S1/S2 ortak)
def ozellik_uret(hucre, kumeler):
    """features/h3_ozellikler ile aynı yöntem: rakip_10dk_<biçim> (yaricap_toplami) ve cekim_<biçim>_a18 (aday_huff).
    hucre: h3, lat, lng, nufus sütunları (TÜM hücreler; talep = nufus > 0). Döner (DataFrame, en büyük Huff satır sapması)."""
    r10 = yurume_esigi_m(10)
    talep = hucre[hucre["nufus"] > 0]
    out = pd.DataFrame(index=hucre.index)
    sapma = 0.0
    for fk, mk in kumeler.items():
        out[f"rakip_10dk_{fk}"] = _say(hucre["lat"], hucre["lng"], mk["lat"], mk["lon"], np.ones(len(mk)), r10).astype("int64")
        o = aday_huff(talep["lat"], talep["lng"], talep["nufus"], hucre["lat"], hucre["lng"],
                      mk["lat"], mk["lon"], alfa=ALFA, d_max=D_MAX, d_min=D_MIN, cekicilik=CEKICILIK)
        out[f"cekim_{fk}_a18"] = o["beklenen_cekim"]
        sapma = max(sapma, o["maks_satir_sapma"])
    return out.reset_index(drop=True), float(sapma)


def endeks_bellek(aday, profil, fk, rakip, cekim):
    """Profil bileşenleri (sütun eşlemesi endeks.sutun_coz); rakip ve çekim sütunları verilenle değiştirilir.
    Döner: dict(ham_<bileşen>, p_<bileşen>, ham_skor, endeks, sira). Kümeleşme bileşeni market profilinde yoktur."""
    bil = profil["bilesenler"]
    jk, _ = en.kumelesme_ayari(profil)
    if jk is not None:
        raise ValueError("market profilinde kümeleşme bileşeni beklenmiyordu")
    w0 = np.array([b["agirlik"] for b in bil], dtype=float)
    adlar = [b["ad"] for b in bil]
    mevcut = set(aday.columns)
    cols = []
    for b in bil:
        s, _ = en.sutun_coz(b, profil["is_turu"], mevcut, fmt=fk)
        cols.append(s)
    d = aday.copy()
    d[f"rakip_10dk_{fk}"] = np.asarray(rakip)
    d[f"cekim_{fk}_a18"] = np.asarray(cekim)
    ham = np.column_stack([d[s].to_numpy(dtype=float) for s in cols])
    B = en.bilesen_matrisi(ham, [b["isaret"] for b in bil])
    skor, endeks_, sira = en.endeks_hesapla(B, w0)
    o = {"ham_skor": skor, "endeks": endeks_, "sira": sira, "sutunlar": cols, "adlar": adlar}
    for j, a in enumerate(adlar):
        o[f"ham_{a}"] = ham[:, j]
        o[f"p_{a}"] = B[:, j]
    return o


# ---------------------------------------------------------------- senaryo metrikleri
def _top10_hedef(skor):
    return ilk_k_indeks(skor, K10)


def senaryo_olc(s0, s, rakip, adm2, ilce_ad, n_mag, aday_n):
    """S0 sonuçlarına (s0) göre bir senaryonun (s) özeti. rakip: senaryodaki rakip_10dk (aday sırasıyla)."""
    k_yuzde = ilk_yuzde_adet(aday_n)
    idx10, idx20 = ilk_k_indeks(s["ham_skor"], K10), ilk_k_indeks(s["ham_skor"], K20)
    idxy = ilk_k_indeks(s["ham_skor"], k_yuzde)
    s0_idx10 = ilk_k_indeks(s0["ham_skor"], K10)
    sz, sn, so = sifir_orani(rakip)
    yz, yn, yo = sifir_orani(rakip, idxy)
    return {
        "magaza_sayisi": int(n_mag), "aday_hucre": int(aday_n),
        "rakip_sifir_aday": {"sayi": sz, "taban": sn, "oran": so},
        "rakip_sifir_yeni_ilk_yuzde10": {"sayi": yz, "taban": yn, "oran": yo},
        "rakip_sifir_yeni_ilk10": int((np.asarray(rakip)[idx10] == 0).sum()),
        "spearman": spearman(s0["ham_skor"], s["ham_skor"]),
        "ortaklik_ilk10": ilk_k_ortusme(s0["ham_skor"], s["ham_skor"], K10),
        "ortaklik_ilk20": ilk_k_ortusme(s0["ham_skor"], s["ham_skor"], K20),
        "ortaklik_ilk_yuzde10": ilk_k_ortusme(s0["ham_skor"], s["ham_skor"], k_yuzde),
        "ilk_yuzde10_hucre": int(k_yuzde),
        "yeni_ilk10_ilce": ec.ilce_dagilimi(adm2[idx10], ilce_ad),
        "yeni_ilk10_rakip_sayilari": [int(x) for x in np.asarray(rakip)[idx10]],
        "s0_ilk10_yeni_siralar": [int(s["sira"][i]) for i in s0_idx10],
        "yeni_ilk10_s0_siralari": [int(s0["sira"][i]) for i in idx10],
    }


# ---------------------------------------------------------------- karar izi kayıtları (aranan düz metin, dosya, not)
KARAR_IZI_KAYITLARI = [
    {"dosya": "tools/poi_cek.py", "desen": "Etiket kuralları: format yalnızca kaynağın kategori alanından",
     "not": "Kod başlığı: biçim yalnızca taxonomy.primary'den, zincirden biçim çıkarılmaz"},
    {"dosya": "tools/poi_cek.py", "desen": "FORMAT_ESLEME = {", "not": "Biçim eşlemesi: discount_store -> indirim; convenience_store, grocery_store -> mahalle market; superstore, supermarket -> süpermarket"},
    {"dosya": "tools/poi_cek.py", "desen": "def format_etiketi", "not": "Biçimin atandığı işlev (yalnızca kategori)"},
    {"dosya": "tasks/faz1-araclar.md", "desen": "`format` sütunu: YALNIZCA kaynağın kategori alanından",
     "not": "Faz 1 görev tanımı (model-ajani, kullanıcı isteği; satır 3): 'Zincir adından format ÇIKARMA' kuralı burada"},
    {"dosya": "tasks/faz1-araclar-degisiklik1.md", "desen": "**Format:** değişmiyor (seçenek a)",
     "not": "Kullanıcının yazılı kararı (2026-11-28, dosya başlığı): biçim yalnızca kategoriden, 'seçenek a'"},
    {"dosya": "tasks/faz1-araclar-degisiklik1.md", "desen": "**superstore → \"süpermarket\"**", "not": "Aynı karar listesi: superstore süpermarket olur"},
    {"dosya": "reports/degerlendirme-kapi1.md", "desen": "Market POI'leri zincir ve format sütunlarıyla etiketli",
     "not": "Kapı 1 kontrol maddesi 3: zincir ve biçim sütunlarının varlığı ve 'bilinmiyor' oranı denetlendi"},
    {"dosya": "tasks/faz2-kararlar.md", "desen": "Durum: ONAYLANDI (kullanıcı, 2026-11-29)", "not": "Faz 2 kararlarının onayı (kullanıcı, 2026-11-29)"},
    {"dosya": "tasks/faz2-kararlar.md", "desen": "| K5 |", "not": "K5: üç biçim ayrı; her biçim yalnızca kendi biçimindeki rakiplerle; kullanıcı: 'üç format da kalsın'"},
    {"dosya": "tasks/faz2-huff-izokron.md", "desen": "Format: ÜÇ FORMAT AYRI AYRI", "not": "Huff görevi: rakip yalnızca aynı biçimdeki mağazalar"},
    {"dosya": "tasks/faz2-ozellikler.md", "desen": "`rakip_10dk_<format>`", "not": "Rakip sütunu tanımı: o biçimdeki market noktası sayısı, toptan hariç (K4)"},
    {"dosya": "models/profiller/market.json", "desen": "format eşlemesi tools/poi_cek.py FORMAT_ESLEME'dedir",
     "not": "Faz 5 market profili (onay 2026-12-08, onaylayan kullanıcı): biçim eşlemesi koda atıf"},
    {"dosya": "models/profiller/market.json", "desen": "\"onay_tarihi\"", "not": "Market profilinin onay tarihi (2026-12-08)"},
    {"dosya": "models/profiller/market.json", "desen": "\"onaylayan\"", "not": "Market profilini onaylayan: kullanıcı"},
    {"dosya": "reports/model-araclar.md", "desen": "Format yalnızca kategoriden geldiği için çapraz tablodan zincir-format bağı çıkmaz",
     "not": "Faz 1 raporunda zincir x biçim tablosunun yorumu (eski sayılarla; A101'in indirimde 0 olduğu tabloda görünür, cümle olarak yazılı değil)"},
    {"dosya": "reports/rapor-taslak.md", "desen": "Rakip bileşeni seyrek.", "not": "Rapor taslağı sınırlılığı: indirimde %94,9, süpermarkette %89,4 hücrede aynı biçimde rakip yok (Faz 2 aday kümesi 19.405 hücre; bu raporda aday_f5 18.071); nedeni (zincirlerin başka biçimde olması) yazılı değil"},
    {"dosya": "reports/veri-faz5-sakarya-poi.md", "desen": "Zinciri bilinmeyen 481 kaydın \"mahalle market\" etiketi kategoriye dayanır",
     "not": "Sakarya: biçimin kategoriye dayandığı, gerçek mağaza biçiminin doğrulanmadığı yazılı (zinciri bilinmeyenler için)"},
    {"dosya": "tasks/kararlar-faz5.md", "desen": "49. **Kapı 5 beklemede", "not": "Kapı 5 bu inceleme için bekletiliyor (kullanıcı, 2026-12-16)"},
]
KARAR_IZI_HARIC = ("tasks/faz5-market-bicim-inceleme.md", f"reports/{RAPOR_AD}")
GIT_KAPILAR = ("a6b484a", "7cb0458")

ETKILENEN_ISLER = [
    {"is": "İleriye dönük kayıt (models/ileriye_kayit_istanbul.json, 14 dosya)", "neden": "Kayıt, endeks dosyalarının ve poi_cek.py'nin (FORMAT_ESLEME) SHA-256 değerlerini ve ilk %10 sınırlarını dondurdu; tanım değişirse üç market endeksi ve sınırları farklı olur."},
    {"is": "5.4 etiketleri (yerleşim pozitif/negatif etiket dosyaları)", "neden": "Pozitif küme market kategorilerinden kurulur; biçim ayrımı kullanılmaz, ancak market endeksiyle karşılaştırmalar (Spearman, ilk %10 Jaccard) endeks değişirse yeniden hesaplanırdı."},
    {"is": "Yaya akışı testi (geriye test A/B)", "neden": "Üç market endeksi ayrı ayrı sınandı; endeks tanımı değişirse üç satır da yeniden üretilirdi."},
    {"is": "Kapı 5 paketi (ilk 10 ve ayrışma haritaları, ön değerlendirme)", "neden": "Haritalar ve ilk 10 tabloları üç market endeksinden üretildi."},
    {"is": "Faz 2-4 raporu (rapor taslağı, uzman paketleri, Kapı 2-4 belgeleri)", "neden": "Üç biçimin skorları, Huff çekimi ve 'rakip bileşeni seyrek' sınırlılığı biçim tanımına dayanıyor."},
]


# ---------------------------------------------------------------- ana hesap
def _git_bilgi(kok, h):
    try:
        r = subprocess.run(["git", "-C", str(kok), "log", "-1", "--format=%h %ad %s", "--date=short", h],
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def hesapla(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM):
    """Tüm A ve B hesapları; dosya YAZMAZ. S0 tutmazsa S0Hatasi."""
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    kok = pathlib.Path(kok) if kok else sh.KOK
    h_yol, mk_yol = sh.h3_tablo(sehir, kok), sh.marketler_parquet(sehir, overture_surum, kok)
    eyol = {fk: kok / "features" / f"endeks_{sehir}_market_{fk}.parquet" for fk in FORMATLAR}
    profil_yol = kok / "models/profiller/market.json"
    sh.girdi_denetle(h_yol, mk_yol, sh.ozellik("h3_ozellikler", sehir, kok), sh.ozellik("kategori_10dk", sehir, kok),
                     profil_yol, *eyol.values())
    m = pd.read_parquet(mk_yol, columns=["format", "nokta_turu", "zincir", "tax_primary", "lat", "lon"])
    hucre = pd.read_parquet(h_yol, columns=["h3", "lat", "lng", "nufus"])
    ctx = ec._baglam(sehir, kok)
    aday = ctx["aday"]
    ilce_ad = ctx["ilce"]
    profil = en.profil_oku(profil_yol)
    n_hucre, n_aday = len(hucre), len(aday)
    ozel_dosya = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok))
    if not (ozel_dosya["h3"].to_numpy() == hucre["h3"].to_numpy()).all():
        raise S0Hatasi("h3_ozellikler ve h3 tablosu hücre sırası farklı")
    pos = pd.Series(np.arange(n_hucre), index=hucre["h3"]).loc[aday["h3"]].to_numpy()   # aday satırlarının tüm-hücre konumu
    adm2 = aday["adm2_pcode"].to_numpy()
    r10 = yurume_esigi_m(10)

    # --- S0: bellekte yeniden üret ve dosyalarla karşılaştır (senaryolardan önce)
    k0 = senaryo_kumeleri(m, "S0")
    oz0, sapma_max = ozellik_uret(hucre, k0)
    hesap, dosya = {}, {}
    s0 = {}
    for fk in FORMATLAR:
        hesap[f"rakip_10dk_{fk}"] = oz0[f"rakip_10dk_{fk}"].to_numpy()
        dosya[f"rakip_10dk_{fk}"] = ozel_dosya[f"rakip_10dk_{fk}"].to_numpy()
        hesap[f"cekim_{fk}_a18"] = oz0[f"cekim_{fk}_a18"].to_numpy()
        dosya[f"cekim_{fk}_a18"] = ozel_dosya[f"cekim_{fk}_a18"].to_numpy()
        s0[fk] = endeks_bellek(aday, profil, fk, oz0[f"rakip_10dk_{fk}"].to_numpy()[pos], oz0[f"cekim_{fk}_a18"].to_numpy()[pos])
        e = pd.read_parquet(eyol[fk])
        if not (e["h3"].to_numpy() == aday["h3"].to_numpy()).all():
            raise S0Hatasi(f"{fk}: endeks dosyası ve aday hücre sırası farklı")
        for c in ("ham_skor", "endeks", "sira"):
            hesap[f"{fk}:{c}"], dosya[f"{fk}:{c}"] = s0[fk][c], e[c].to_numpy()
        for a in s0[fk]["adlar"]:
            for onek in ("ham_", "p_"):
                hesap[f"{fk}:{onek}{a}"], dosya[f"{fk}:{onek}{a}"] = s0[fk][f"{onek}{a}"], e[f"{onek}{a}"].to_numpy()
    fark = s0_fark(hesap, dosya)
    en_buyuk = max(fark.values())
    tuttu = en_buyuk <= TOLERANS
    saglama = {"tuttu": bool(tuttu), "en_buyuk_mutlak_fark": float(en_buyuk), "tolerans": TOLERANS,
               "karsilastirilan_dizi_sayisi": len(fark), "kosul": "rakip, çekim, bileşen ham ve yüzdelik değerleri, ham skor, endeks ve sıra: hepsi için en büyük mutlak fark <= tolerans",
               "fark_anahtar_basina": {k: v for k, v in sorted(fark.items(), key=lambda kv: -kv[1])[:8]},
               "hucre_karsilastirilan": int(n_hucre), "aday_karsilastirilan": int(n_aday)}
    if not tuttu:
        raise S0Hatasi(f"S0 sağlaması tutmadı: en büyük mutlak fark {en_buyuk:.3e} (tolerans {TOLERANS:g}); en kötü: "
                       + ", ".join(f"{k}={v:.3e}" for k, v in list(saglama["fark_anahtar_basina"].items())[:3]))

    # --- A1
    a1 = capraz_tablolar(m)
    # --- A2 (S0): üç biçim için rakip = 0 oranları
    k_yuzde = ilk_yuzde_adet(n_aday)
    a2 = {}
    for fk in FORMATLAR:
        rk = oz0[f"rakip_10dk_{fk}"].to_numpy()[pos]
        sk = s0[fk]["ham_skor"]
        idxy, idx10 = ilk_k_indeks(sk, k_yuzde), ilk_k_indeks(sk, K10)
        sirali = np.sort(sk)[::-1]
        sinir = float(sirali[k_yuzde - 1])
        az, an, ao = sifir_orani(rk)
        yz, yn, yo = sifir_orani(rk, idxy)
        uz, un, uo = sifir_orani(rk, idx10)
        a2[fk] = {"aday": {"sayi": az, "taban": an, "oran": ao},
                  "ilk_yuzde10": {"sayi": yz, "taban": yn, "oran": yo, "sinir_ham_skor": sinir,
                                  "sinirda_bagli_hucre": int((sk == sinir).sum()),
                                  "sinirin_ustunde": int((sk > sinir).sum()),
                                  "tum_bagli_dahil_hucre": int((sk >= sinir).sum()),
                                  "tum_bagli_dahil_rakip_sifir": int((rk[sk >= sinir] == 0).sum())},
                  "ilk10": {"sayi": uz, "taban": un, "oran": uo, "rakip_sayilari": [int(x) for x in rk[idx10]],
                            "10_ve_11_sira_bagli": bool(sirali[K10 - 1] == sirali[K10])}}
    # --- A3: indirim ve süpermarket ilk 10 hücresinde 10 dk içindeki bütün mağazalar
    a3 = {"yaricap_m": r10, "hucreler": []}
    for fk in ("indirim", "supermarket"):
        idx10 = ilk_k_indeks(s0[fk]["ham_skor"], K10)
        d = magaza_dagilimi(aday["lat"].to_numpy()[idx10], aday["lng"].to_numpy()[idx10], m, r10)
        for r, i in enumerate(idx10):
            a3["hucreler"].append({"bicim": fk, "sira": int(s0[fk]["sira"][i]), "h3": str(aday["h3"].iat[i]),
                                   "ilce": ilce_ad.get(adm2[i], ("?",))[0], "rakip_10dk_kendi_bicimi": int(oz0[f"rakip_10dk_{fk}"].to_numpy()[pos][i]),
                                   **d[r]})
    hh = a3["hucreler"]
    toplamlar = [x["toplam"] for x in hh]
    a3["ozet"] = {"hucre_sayisi": len(hh), "benzersiz_hucre": len({x["h3"] for x in hh}),
                  "toplam_min": int(min(toplamlar)), "toplam_maks": int(max(toplamlar)), "toplam_ortanca": float(np.median(toplamlar)),
                  "sifir_magazali_hucre": int(sum(t == 0 for t in toplamlar)),
                  "zincir_dagilimi": {g: int(sum(x[g] for x in hh)) for g in GRUPLAR},
                  "bicim_dagilimi": {f: int(sum(x[f"format:{f}"] for x in hh)) for f in BICIM_SIRA},
                  "toplam_magaza_sayimi": int(sum(toplamlar)), "toptan_toplam": int(sum(x["toptan"] for x in hh))}
    for fk in ("indirim", "supermarket"):
        sub = [x for x in hh if x["bicim"] == fk]
        t = [x["toplam"] for x in sub]
        a3["ozet"][fk] = {"toplam_min": int(min(t)), "toplam_maks": int(max(t)),
                          "zincir_dagilimi": {g: int(sum(x[g] for x in sub)) for g in GRUPLAR},
                          "bicim_dagilimi": {f: int(sum(x[f"format:{f}"] for x in sub)) for f in BICIM_SIRA},
                          "kendi_bicimi_rakip_toplam": int(sum(x["rakip_10dk_kendi_bicimi"] for x in sub))}
    # --- A4
    a4 = {"kayitlar": karar_izi_tara(kok, KARAR_IZI_KAYITLARI),
          "acik_ifade_satirlari": acik_ifade_tara(kok, ("tasks", "reports"), KARAR_IZI_HARIC),
          "git_kapilar": {h: _git_bilgi(kok, h) for h in GIT_KAPILAR}}
    # --- B
    senaryolar = {}
    toplam_sure_notu = []
    ozel_s = {"S0": oz0}
    kum_s = {"S0": k0}
    for ad in ("S1", "S2"):
        kum_s[ad] = senaryo_kumeleri(m, ad)
        if ad == "S2":      # üç biçimde de aynı küme: bir kez hesapla
            tek, sp = ozellik_uret(hucre, {"indirim": kum_s[ad]["indirim"]})
            o = pd.DataFrame({f"rakip_10dk_{fk}": tek["rakip_10dk_indirim"] for fk in FORMATLAR}
                             | {f"cekim_{fk}_a18": tek["cekim_indirim_a18"] for fk in FORMATLAR})
        else:
            o, sp = ozellik_uret(hucre, kum_s[ad])
        sapma_max = max(sapma_max, sp)
        ozel_s[ad] = o
    sonuc_s = {"S0": s0}
    for ad in ("S1", "S2"):
        sonuc_s[ad] = {fk: endeks_bellek(aday, profil, fk, ozel_s[ad][f"rakip_10dk_{fk}"].to_numpy()[pos],
                                         ozel_s[ad][f"cekim_{fk}_a18"].to_numpy()[pos]) for fk in FORMATLAR}
    for ad in ("S0", "S1", "S2"):
        senaryolar[ad] = {}
        for fk in FORMATLAR:
            senaryolar[ad][fk] = senaryo_olc(s0[fk], sonuc_s[ad][fk], ozel_s[ad][f"rakip_10dk_{fk}"].to_numpy()[pos],
                                             adm2, ilce_ad, len(kum_s[ad][fk]), n_aday)
    s2 = sonuc_s["S2"]
    s2_ayni = bool(all(np.array_equal(s2["indirim"]["ham_skor"], s2[f]["ham_skor"]) for f in ("supermarket", "mahalle_market")))
    # S1 / S2 sınıflandırma sayıları
    s1_bicim_say = {}
    mg = m[m["nokta_turu"] == "magaza"]
    yeni = mg["zincir"].map(S1_ESLEME).fillna(mg["format"])
    for f in BICIM_SIRA:
        s1_bicim_say[f] = {"bugun": int((mg["format"] == f).sum()), "s1": int((yeni == f).sum())}
    s1_bicim_say["s1_zincirle_yeniden_atanan"] = int((mg["zincir"].isin(S1_ESLEME) & (mg["zincir"].map(S1_ESLEME) != mg["format"])).sum())
    # --- doğrulama
    tum_degerler = []
    negatif = nan = 0
    for ad, d in ozel_s.items():
        negatif += int((d.to_numpy(dtype=float) < 0).sum())
        nan += int(np.isnan(d.to_numpy(dtype=float)).sum())
    for ad in sonuc_s:
        for fk in FORMATLAR:
            x = sonuc_s[ad][fk]
            for c in ("ham_skor", "endeks"):
                negatif += int((x[c] < 0).sum())
                nan += int(np.isnan(x[c]).sum())
    dogrulama = {
        "huff_satir_toplami_1_maks_sapma": float(sapma_max),
        "negatif_deger": negatif, "nan": nan,
        "hucre_sayisi_girdi_ile_ayni": bool(all(len(d) == n_hucre for d in ozel_s.values()) and
                                           all(len(sonuc_sf[fk]["ham_skor"]) == n_aday for sonuc_sf in sonuc_s.values() for fk in FORMATLAR)),
        "hucre_sayisi": int(n_hucre), "aday_hucre": int(n_aday),
        "endeks_aralik": {ad: [float(min(sonuc_s[ad][fk]["endeks"].min() for fk in FORMATLAR)),
                               float(max(sonuc_s[ad][fk]["endeks"].max() for fk in FORMATLAR))] for ad in sonuc_s},
        "yaricap_birimi": ("metre (10 dk = %.1f m; 80 m/dk, dolaşım 1,3)" % r10).replace(".", ","),
        "huff_d_max_m": D_MAX, "huff_d_min_m": D_MIN, "alfa": ALFA,
        "magaza_toplamlari": {ad: {fk: int(len(kum_s[ad][fk])) for fk in FORMATLAR} for ad in kum_s},
        "magaza_toplam_magaza_noktasi": int(len(mg)), "toptan_noktasi": int((m["nokta_turu"] == "toptan").sum()),
        "s1_her_magaza_tek_bicimde": bool(sum(len(v) for v in kum_s["S1"].values()) == len(mg)),
        "s0_her_magaza_tek_bicimde": bool(sum(len(v) for v in kum_s["S0"].values()) == len(mg)),
    }
    return {
        "meta": {"sehir": sehir, "overture_surum": overture_surum, "alfa": ALFA, "yaricap_m": r10,
                 "uyari": "Göreli endeks incelemesi; ciro, satış, yaya sayısı veya model sonucu değildir. alfa, d_max, d_min, çekicilik, yürüme hızı ve dolaşım katsayısı kalibre edilmedi. Hiçbir veri, özellik, endeks, profil veya ağırlık dosyası değiştirilmedi.",
                 "ilk_yuzde10_kurali": f"ham skora göre azalan sıra, bağlarda hücre sırası; ilk {k_yuzde} hücre (kesirli değer {n_aday * ORAN:.1f}); sınırdaki bağlı grup A2'de ayrıca yazılı",
                 "s1_esleme": S1_ESLEME},
        "girdi": {"hucre": int(n_hucre), "aday_hucre": int(n_aday), "market_noktasi": int(len(m)), "magaza": int(len(mg)),
                  "toptan": int((m["nokta_turu"] == "toptan").sum())},
        "s0_saglama": saglama, "a1": a1, "a2": a2, "a3": a3, "a4": a4,
        "senaryolar": senaryolar, "s1_bicim_sayilari": s1_bicim_say, "s2_uc_bicim_ayni_endeks": s2_ayni,
        "etkilenen_isler": ETKILENEN_ISLER, "dogrulama": dogrulama,
    }


# ---------------------------------------------------------------- rapor
def _n(x):
    return f"{int(x):,}".replace(",", ".")


def _o(x, d=1):
    return "%" + f"{100 * x:.{d}f}".replace(".", ",")


def _f(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


def _fark(x):
    return "0 (birebir aynı)" if x == 0 else f"{x:.1e}"


def _tablo(basl, satirlar):
    t = ["| " + " | ".join(basl) + " |", "|" + "|".join("---" for _ in basl) + "|"]
    t += ["| " + " | ".join(str(c) for c in s) + " |" for s in satirlar]
    return "\n".join(t)


def rapor_yaz(s, dis=None):
    dis = dis or {}
    a1, a2, a3, a4 = s["a1"], s["a2"], s["a3"], s["a4"]
    bt = a1["bicim_toplam"]
    sifir = dict.fromkeys(BICIM_SIRA, 0)
    zm = {z: a1["zincir_format_magaza"].get(z, sifir) for z in set(ON_ZINCIRLER) | set(a1["zincir_format_magaza"])}
    zt = a1["zincir_format_toptan"]
    ind, sup, mah = BICIM_SIRA
    ind_bil = bt[ind]["zinciri_bilinen"]
    on_ind = sum(zm[z][ind] for z in ON_ZINCIRLER)
    ucu_ind = sum(zm[z][ind] for z in ("A101", "ŞOK", "BİM"))
    ucu_mah = sum(zm[z][mah] for z in ("A101", "ŞOK", "BİM"))
    ucu_top = sum(sum(zm[z].values()) for z in ("A101", "ŞOK", "BİM"))
    hh = a3["hucreler"]
    oz = a3["ozet"]
    s1, s2 = s["senaryolar"]["S1"], s["senaryolar"]["S2"]
    A = []
    w = A.append
    w("# Hesaplama raporu: faz5-market-bicim-inceleme (Kapı 5 öncesi)\n")
    w("## Durum\n")
    w(f"TAMAMLANDI (hesap), değerlendirici denetimi bekliyor. S0 sağlaması: **{'TUTTU' if s['s0_saglama']['tuttu'] else 'TUTMADI'}** "
      f"(en büyük mutlak fark {_fark(s['s0_saglama']['en_buyuk_mutlak_fark'])}). Bu rapor bulgu yazar; \"hatalı\" ya da \"doğru\" hükmü ve öneri içermez, karar kullanıcınındır. "
      "Hiçbir veri, özellik, endeks, profil veya ağırlık dosyası değiştirilmedi; senaryolar bellekte hesaplandı.\n")
    w("## Kısa yanıt: \"rakip 0\" neden çıkıyor?\n")
    ilk10_sifir = a2[ind]["ilk10"]["oran"] == 1 and a2["supermarket"]["ilk10"]["oran"] == 1
    if ilk10_sifir and oz["sifir_magazali_hucre"] == 0:
        w(f"**Kısa cevap:** İlk 10 hücrenin çevresinde mağaza yok değil: indirim ve süpermarket endekslerinin ilk 10 hücresinde 10 dk yürüme mesafesinde hücre başına {oz['toplam_min']} ile {oz['toplam_maks']} mağaza var. "
          "Sistem bunları \"rakip\" saymıyor, çünkü rakip olarak yalnızca aynı biçim etiketindeki mağazalar sayılıyor ve bu mağazaların çoğu \"mahalle market\" etiketli.\n")
    w("Sistem bir hücrenin çevresindeki rakipleri sayarken yalnızca **aynı biçimdeki** mağazaları sayıyor. Mağazanın hangi biçimde olduğu "
      "ise zincir adından değil, Overture'ün mağazaya verdiği kategori etiketinden (indirim mağazası, süpermarket, bakkal/mini market) geliyor.\n")
    w(f"- Toptan hariç {_n(s['girdi']['magaza'])} mağazanın yalnızca **{_n(bt[ind]['magaza'])}** tanesi \"indirim\" ve **{_n(bt[sup]['magaza'])}** tanesi \"süpermarket\" etiketli; "
      f"**{_n(bt[mah]['magaza'])}** tanesi \"mahalle market\" etiketli.")
    w(f"- İndirim etiketli {_n(bt[ind]['magaza'])} mağazanın zinciri bilinen sayısı **{_n(ind_bil)}**; A101, ŞOK ve BİM'den indirim etiketli olan sayısı **{_n(ucu_ind)}**. "
      f"Bu üç zincirin toptan hariç {_n(ucu_top)} mağazasından {_n(ucu_mah)}'i \"mahalle market\" etiketli "
      f"(A101 {_n(zm['A101'][mah])}, ŞOK {_n(zm['ŞOK'][mah])}, BİM {_n(zm['BİM'][mah])}).")
    w(f"- Sonuç olarak indirim endeksinde \"rakip\" yalnızca {_n(bt[ind]['magaza'])} noktadan sayılıyor"
      + (" ve bunların hiçbirinin zinciri bilinmiyor" if ind_bil == 0 else f" (zinciri bilinen {_n(ind_bil)})")
      + f"; aday {_n(s['girdi']['aday_hucre'])} hücrenin {_o(a2['indirim']['aday']['oran'])}'inde 10 dk içinde indirim etiketli mağaza yok. "
      f"Süpermarket için aynı oran {_o(a2['supermarket']['aday']['oran'])}, mahalle market için {_o(a2['mahalle_market']['aday']['oran'])}.")
    w(f"- İndirim ve süpermarket endekslerinin ilk 10'unda \"rakip 0\" oranı {_o(a2['indirim']['ilk10']['oran'], 0)} ve {_o(a2['supermarket']['ilk10']['oran'], 0)}. "
      f"Aynı 20 hücrede 10 dk içindeki **bütün** mağazalar (toptan hariç) sayılınca hücre başına {oz['toplam_min']} ile {oz['toplam_maks']} mağaza çıkıyor "
      f"(ortanca {_f(oz['toplam_ortanca'], 1)}); {oz['sifir_magazali_hucre']} hücrede hiç mağaza yok. Bu mağazaların çoğu \"mahalle market\" etiketli "
      f"({_n(oz['bicim_dagilimi'][mah])} / {_n(oz['toplam_magaza_sayimi'])}; hücre başına sayımlar toplanmıştır, aynı mağaza komşu hücrelerde birden çok kez sayılabilir).\n")
    w(f"**Bulgu:** \"Rakip 0\" sonucu, o hücrelerde hiç mağaza olmadığı anlamına gelmiyor; yalnızca aynı biçim etiketinde mağaza olmadığı anlamına geliyor. "
      f"A101, ŞOK ve BİM'in {_n(ucu_top)} mağazasının {_n(ucu_mah)} tanesi veride \"mahalle market\" etiketiyle duruyor. Bu tanımın doğru ya da hatalı olduğu hükmü verilmedi; "
      f"seçeneklerin sıralamaya etkisi B bölümünde. Karar kullanıcınındır.\n")
    w("---\n")
    w("## Girdi\n")
    w(f"- Market noktaları: Overture {s['meta']['overture_surum']} (sütunlar: zincir, format, nokta_turu, tax_primary, lat, lon; ad sütunu okunmadı): {_n(s['girdi']['market_noktasi'])} nokta ({_n(s['girdi']['magaza'])} mağaza, {_n(s['girdi']['toptan'])} toptan).")
    w(f"- Hücreler: {_n(s['girdi']['hucre'])} H3 hücresi (çözünürlük 9); aday (aday_f5) {_n(s['girdi']['aday_hucre'])}.")
    w("- features/h3_ozellikler, features/endeks_<şehir>_market_*, models/profiller/market.json, data/islenmis/h3_<şehir>.parquet (yalnızca okundu).")
    w("- Kod (içe aktarıldı): tools/huff_aday.py (aday_huff), tools/izokron.py (yaricap_toplami, yurume_esigi_m), tools/endeks.py ve tools/endeks_calistir.py (profil, bileşen normalizasyonu, endeks, ilçe adı), tools/siralama.py (spearman, ilk_k_ortusme).\n")
    w("## Çıktı\n")
    w(f"- tools/market_bicim_inceleme.py, tests/test_market_bicim_inceleme.py\n- models/market_bicim_inceleme_{s['meta']['sehir']}.json (özet sayılar)\n- reports/{RAPOR_AD} (bu rapor)\n")
    w("## Ne yapıldı\n")
    w(f"1. **S0 sağlaması** (senaryolardan önce): bugünkü tanım bellekte yeniden üretildi (rakip_10dk, Huff çekimi alfa 1,8, yüzdelik normalizasyon, ağırlıklı toplam, endeks, sıra) ve üç endeks dosyasıyla {_n(s['s0_saglama']['karsilastirilan_dizi_sayisi'])} dizide karşılaştırıldı: en büyük mutlak fark **{_fark(s['s0_saglama']['en_buyuk_mutlak_fark'])}** (tolerans {s['s0_saglama']['tolerans']:g}). "
      f"Karşılaştırma tüm {_n(s['s0_saglama']['hucre_karsilastirilan'])} hücrede (özellikler) ve {_n(s['s0_saglama']['aday_karsilastirilan'])} aday hücrede (endeks) yapıldı.")
    w("2. **A1-A3**: zincir x biçim çapraz tabloları, rakip = 0 oranları ve ilk 10 hücrelerdeki bütün mağaza sayımı (kodla).")
    w("3. **A4**: karar izi, tools/market_bicim_inceleme.py içindeki düz metin araması ile dosya:satır olarak bulundu (bulunamayan açıkça yazılı).")
    w(f"4. **B**: S1 ve S2'de yalnızca rakip ve çekim bileşenleri yeniden hesaplandı; ağırlıklar, alfa ({_f(ALFA, 1)}), yarıçap ({_f(s['meta']['yaricap_m'], 1)} m) ve yüzdelik normalizasyon aynı. "
      "Senaryolar yaya akışı, yerleşim modeli veya başka bir sonuçla karşılaştırılmadı.\n")
    # ---- A1
    w("## A1. Zincir x biçim çapraz tablosu\n")
    w("Biçim yalnızca Overture kategorisinden (taxonomy.primary) atanıyor (tools/poi_cek.py FORMAT_ESLEME). Satırlar ve sütunlar mağaza sayısıdır; toptan noktalar ayrı tabloda.\n")
    sira = a1["zincir_sirasi"]
    sat = [[z] + [_n(zm[z][f]) for f in BICIM_SIRA] + [_n(sum(zm[z].values()))] for z in sira]
    sat.append(["**Toplam mağaza**"] + [f"**{_n(bt[f]['magaza'])}**" for f in BICIM_SIRA] + [f"**{_n(sum(bt[f]['magaza'] for f in BICIM_SIRA))}**"])
    sat.append(["zinciri bilinen"] + [_n(bt[f]["zinciri_bilinen"]) for f in BICIM_SIRA] + [_n(sum(bt[f]["zinciri_bilinen"] for f in BICIM_SIRA))])
    sat.append(["zinciri bilinmeyen"] + [_n(bt[f]["zinciri_bilinmeyen"]) for f in BICIM_SIRA] + [_n(sum(bt[f]["zinciri_bilinmeyen"] for f in BICIM_SIRA))])
    w("**Mağazalar (toptan hariç)**\n")
    w(_tablo(["zincir", "indirim", "süpermarket", "mahalle market", "toplam"], sat))
    w("")
    st = [[z] + [_n(zt[z][f]) for f in BICIM_SIRA] + [_n(sum(zt[z].values()))] for z in sira if sum(zt[z].values())]
    st.append(["**Toplam toptan**"] + [f"**{_n(bt[f]['toptan'])}**" for f in BICIM_SIRA] + [f"**{_n(sum(bt[f]['toptan'] for f in BICIM_SIRA))}**"])
    w("\n**Toptan noktalar (rakip ve Huff dışı, K4)**\n")
    w(_tablo(["zincir", "indirim", "süpermarket", "mahalle market", "toplam"], st))
    w("")
    w("\n**taxonomy.primary x zincir (mağazalar; ilk beş zincir öne alındı)**\n")
    taxs = list(a1["tax_zincir_magaza"])
    st = [[z] + [_n(a1["tax_zincir_magaza"][x][z]) for x in taxs] + [_n(sum(a1["tax_zincir_magaza"][x][z] for x in taxs))] for z in sira]
    st.append(["**Toplam**"] + [f"**{_n(sum(a1['tax_zincir_magaza'][x].values()))}**" for x in taxs] + [f"**{_n(s['girdi']['magaza'])}**"])
    w(_tablo(["zincir"] + taxs + ["toplam"], st))
    w("")
    tt = [[x] + [_n(a1["format_kategori_magaza"][x][f]) for f in BICIM_SIRA] for x in taxs]
    w("\n**Kategori -> biçim (mağazalar)**\n")
    w(_tablo(["taxonomy.primary"] + list(BICIM_SIRA), tt))
    w("\n`supermarket` kategorisinin bu sürümde kaydı yoktur (satır yok); süpermarket biçimi yalnızca `superstore` ile beslenir.\n")
    # ---- A2
    w("## A2. Rakip = 0 oranı\n")
    w(f"Ölçü: kendi biçiminin `rakip_10dk_<biçim>` değeri (10 dk = {_f(s['meta']['yaricap_m'], 1)} m, kuş uçuşu). \"İlk %10\" kuralı: ham skora göre azalan sıra, bağlarda hücre sırası, ilk {_n(a2['indirim']['ilk_yuzde10']['taban'])} hücre "
      f"(kesirli değer {_f(s['girdi']['aday_hucre'] * ORAN, 1)}; ileriye dönük kayıttaki kesirli kuraldan farkı: son hücre tam sayılır). Sınır skorunda bağlı hücre sayısı aşağıdaki tabloda.\n")
    sat = []
    for fk, fad in FORMATLAR.items():
        x = a2[fk]
        sat.append([fad, f"{_n(x['aday']['sayi'])} / {_n(x['aday']['taban'])} ({_o(x['aday']['oran'])})",
                    f"{_n(x['ilk_yuzde10']['sayi'])} / {_n(x['ilk_yuzde10']['taban'])} ({_o(x['ilk_yuzde10']['oran'])})",
                    f"{x['ilk10']['sayi']} / {x['ilk10']['taban']} ({_o(x['ilk10']['oran'], 0)})",
                    f"{_n(x['ilk_yuzde10']['sinirda_bagli_hucre'])}"])
    w(_tablo(["biçim", "(a) aday hücrelerde", "(b) kendi endeksinin ilk %10'unda", "(c) kendi ilk 10'unda", "sınır skorunda bağlı hücre"], sat))
    w("")
    for fk, fad in FORMATLAR.items():
        x = a2[fk]["ilk_yuzde10"]
        if x["sinirda_bagli_hucre"] > 1:
            w(f"- {fad}: sınır skorunda {x['sinirda_bagli_hucre']} bağlı hücre var; tüm bağlılar dahil edilirse ilk %10 {_n(x['tum_bagli_dahil_hucre'])} hücre olur ve rakip = 0 sayısı {_n(x['tum_bagli_dahil_rakip_sifir'])}.")
    for fk, fad in FORMATLAR.items():
        w(f"- {fad}: ilk 10 hücrenin rakip sayıları {a2[fk]['ilk10']['rakip_sayilari']}; 10. ve 11. sıra {'bağlı' if a2[fk]['ilk10']['10_ve_11_sira_bagli'] else 'bağlı değil'}.")
    w("")
    # ---- A3
    w("## A3. İlk 10 hücrelerde 10 dk içindeki bütün mağazalar\n")
    w(f"İndirim endeksinin ve süpermarket endeksinin ilk 10'u ({oz['hucre_sayisi']} satır, {oz['benzersiz_hucre']} benzersiz hücre). Sayım: hücre merkezinden {_f(a3['yaricap_m'], 1)} m içindeki, "
      "**biçime bakılmaksızın bütün** mağazalar (toptan hariç); toptan ayrı sütunda. Aynı mağaza komşu hücrelerde birden çok kez sayılabilir.\n")
    bas = ["biçim", "sıra", "ilçe", "h3", "kendi biçimi rakip", "toplam mağaza"] + list(GRUPLAR) + ["toptan", "indirim", "süpermarket", "mahalle market"]
    sat = [[x["bicim"], x["sira"], x["ilce"], x["h3"], x["rakip_10dk_kendi_bicimi"], x["toplam"]] + [x[g] for g in GRUPLAR] +
           [x["toptan"], x["format:indirim"], x["format:süpermarket"], x["format:mahalle market"]] for x in hh]
    w(_tablo(bas, sat))
    w("")
    w("**Özet**\n")
    w(f"- Hücre başına toplam mağaza: en az {oz['toplam_min']}, en çok {oz['toplam_maks']}, ortanca {_f(oz['toplam_ortanca'], 1)}; mağazasız hücre sayısı {oz['sifir_magazali_hucre']}. "
      f"İndirim ilk 10: {oz['indirim']['toplam_min']}-{oz['indirim']['toplam_maks']}; süpermarket ilk 10: {oz['supermarket']['toplam_min']}-{oz['supermarket']['toplam_maks']}.")
    sat = [[g, _n(oz["indirim"]["zincir_dagilimi"][g]), _n(oz["supermarket"]["zincir_dagilimi"][g]), _n(oz["zincir_dagilimi"][g])] for g in GRUPLAR]
    sat.append(["**toplam**", _n(oz["indirim"]["zincir_dagilimi"] and sum(oz["indirim"]["zincir_dagilimi"].values())),
                _n(sum(oz["supermarket"]["zincir_dagilimi"].values())), _n(oz["toplam_magaza_sayimi"])])
    w("")
    w(_tablo(["zincir grubu", "indirim ilk 10 (toplam sayım)", "süpermarket ilk 10 (toplam sayım)", "20 hücre"], sat))
    w("")
    sat = [[f, _n(oz["indirim"]["bicim_dagilimi"][f]), _n(oz["supermarket"]["bicim_dagilimi"][f]), _n(oz["bicim_dagilimi"][f])] for f in BICIM_SIRA]
    w(_tablo(["biçim etiketi", "indirim ilk 10", "süpermarket ilk 10", "20 hücre"], sat))
    w("")
    w(f"- Kendi biçimindeki rakip toplamı: indirim ilk 10 = {oz['indirim']['kendi_bicimi_rakip_toplam']}, süpermarket ilk 10 = {oz['supermarket']['kendi_bicimi_rakip_toplam']}; "
      f"yani sistemin gördüğü \"rakip\" bu toplamdır. Toptan noktalar 20 hücrede toplam {oz['toptan_toplam']} kez sayıldı (rakip dışı).\n")
    # ---- A4
    w("## A4. Karar izi\n")
    w("Aşağıdaki satırlar düz metin araması ile dosyalarda bulundu (dosya:satır). \"Bulunamadı\" yazanlar yazılı kayıt bulunamadı demektir.\n")
    sat = [[f"`{k['dosya']}:{k['satir']}`" if k["bulundu"] else f"`{k['dosya']}` (bulunamadı)", k["not"]] for k in a4["kayitlar"]]
    w(_tablo(["dosya:satır", "içerik / anlamı"], sat))
    w("")
    g = a4["git_kapilar"]
    w(f"- Kapı onayları (git, kullanıcı onayıyla): Kapı 1 `{g.get('a6b484a') or 'bilgi alınamadı'}`; Kapı 2 `{g.get('7cb0458') or 'bilgi alınamadı'}`. Kapı 3-4 commit'leri de aynı biçimde \"kullanıcı onayıyla geçildi\" mesajlıdır.")
    w("- Biçim tanımı: kod `tools/poi_cek.py` (FORMAT_ESLEME, format_etiketi); kural Faz 1 görevinde (`tasks/faz1-araclar.md`) ve kullanıcının yazılı kararında (`tasks/faz1-araclar-degisiklik1.md`, 2026-11-28, \"seçenek a\": yalnızca kategori) bulunuyor. "
      "Üç biçimin ayrı endeks olması Faz 2 kararında (K5, kullanıcı 2026-11-29: \"üç format da kalsın\"); market profili 2026-12-08'de kullanıcı tarafından onaylanmış ve biçim eşlemesine koda atıfla yer veriyor.")
    ac = a4["acik_ifade_satirlari"]
    w(f"- **\"A101, ŞOK, BİM mahalle markete düşüyor\" sonucunun kullanıcıya açıkça yazılması:** tasks/ ve reports/ altında aynı satırda bu üç zincirden biri ve \"mahalle market\" geçen {len(ac)} satır bulundu "
      f"({', '.join('`' + x + '`' for x in ac) if ac else 'yok'}). Bu satırlar elle okundu: `tasks/faz1-h3-arac.md:30` ve `reports/degerlendirme-faz1-h3-arac.md:122` yalnızca ad-sadeleştirme (slug) testidir; "
      "`reports/degerlendirme-kapi1.md:132` Kapı 1 denetiminde yalnızca biçim sayımlarını (mahalle market 9.228 / süpermarket 264 / indirim 131) yazar; `reports/model-araclar.md:93` biçim sayımlarını, `:1340` ise \"çapraz tablodan zincir-biçim bağı çıkmaz\" yorumunu içerir. "
      "Hiçbirinde \"A101, ŞOK ve BİM mahalle market etiketine düşüyor\" ya da \"indirim biçiminde bu zincirler yok\" ifadesi bulunmadı. **Yazılı kayıt bulunamadı.** "
      "Not: Faz 1 raporunda zincir x biçim çapraz tablosu sayılarla yer alıyor (A101'in indirim sütunu 0), yani veri raporda görünür durumdaydı; sonucun yorum olarak yazılması ve kullanıcıya iletilmesi ise bu dosyalarda yok. Konuşma kayıtları bu incelemenin kapsamı dışındadır.")
    w("")
    # ---- B
    w("## B. Seçeneklerin etkisi (hiçbir dosyaya uygulanmaz)\n")
    w("Senaryolar sonuçtan önce `tasks/faz5-market-bicim-inceleme.md` içinde sabitlendi.\n")
    w("- **S0:** bugünkü tanım (S0 sağlaması yukarıda).")
    w("- **S1, zincire göre biçim:** BİM, A101, ŞOK -> indirim; Migros, Macrocenter, CarrefourSA -> süpermarket; geri kalanlar bugünkü kategori kuralında. Bu eşleme senaryo varsayımıdır (aynı zincirin küçük ve büyük mağazaları ayrılmaz).")
    w("- **S2, bütün marketler rakip:** üç biçimde de rakip sayısı ve Huff çekimi bütün mağazalarla (toptan hariç) hesaplanır.\n")
    b = s["s1_bicim_sayilari"]
    w(f"S1'de zincir eşlemesiyle biçimi değişen mağaza sayısı: {_n(b['s1_zincirle_yeniden_atanan'])}. Biçim başına mağaza sayısı (bugün -> S1 -> S2): "
      + "; ".join(f"{f} {_n(b[f]['bugun'])} -> {_n(b[f]['s1'])} -> {_n(s['senaryolar']['S2'][fk]['magaza_sayisi'])}" for fk, f in FORMATLAR.items()) + ".\n")
    sat = []
    for ad in ("S0", "S1", "S2"):
        for fk, fad in FORMATLAR.items():
            x = s["senaryolar"][ad][fk]
            sat.append([ad, fad, _n(x["magaza_sayisi"]),
                        f"{_o(x['rakip_sifir_aday']['oran'])}", f"{_o(x['rakip_sifir_yeni_ilk_yuzde10']['oran'])}",
                        _f(x["spearman"]), f"{x['ortaklik_ilk10'] * K10:.0f}/10", f"{x['ortaklik_ilk20'] * K20:.0f}/20",
                        f"{x['ortaklik_ilk_yuzde10']:.3f}".replace(".", ",")])
    w(_tablo(["senaryo", "biçim", "mağaza", "rakip=0 aday", "rakip=0 yeni ilk %10", "Spearman (S0'a göre)", "ilk 10 ortak", "ilk 20 ortak", "ilk %10 ortak"], sat))
    w("")
    w("**Yeni ilk 10'un ilçe dağılımı ve S0 ilk 10'un yeni sıraları**\n")
    sat = []
    for ad in ("S0", "S1", "S2"):
        for fk, fad in FORMATLAR.items():
            x = s["senaryolar"][ad][fk]
            ic = "; ".join(f"{k} {v}" for k, v in x["yeni_ilk10_ilce"].items())
            sat.append([ad, fad, ic, ", ".join(str(v) for v in x["s0_ilk10_yeni_siralar"]), ", ".join(str(v) for v in x["yeni_ilk10_rakip_sayilari"])])
    w(_tablo(["senaryo", "biçim", "yeni ilk 10 ilçeleri", "S0 ilk 10'un yeni sıraları (S0 sırasıyla)", "yeni ilk 10'un rakip sayıları"], sat))
    w("")
    if s["s2_uc_bicim_ayni_endeks"]:
        w("- **S2'de üç biçimin endeksi aynıdır:** rakip ve çekim sütunları üç biçimde aynı mağaza kümesinden hesaplandığı, diğer bileşenler de ortak olduğu için ham skor dizileri birebir aynı çıktı. S0'a göre farkları yalnızca S0'ın üç ayrı olmasından gelir.")
    else:
        w("- S2'de üç biçimin endeksi aynı çıkmadı.")
    w("- Karşılaştırma yalnızca S0 ile yapıldı; yaya akışı, yerleşim modeli veya uzman sonucu ile karşılaştırma yapılmadı ve bir tanım seçilmedi.\n")
    w("### Etkilenen donmuş işler (hesap yok)\n")
    for e in s["etkilenen_isler"]:
        w(f"- {e['is']}: {e['neden']}")
    w("")
    # ---- Doğrulama
    d = s["dogrulama"]
    w("## Doğrulama\n")
    w(f"- **S0 sağlaması:** {'tuttu' if s['s0_saglama']['tuttu'] else 'TUTMADI'}; en büyük mutlak fark {_fark(s['s0_saglama']['en_buyuk_mutlak_fark'])}; karşılaştırılan dizi sayısı {_n(s['s0_saglama']['karsilastirilan_dizi_sayisi'])} (rakip, çekim, bileşen ham/yüzdelik değerleri, ham skor, endeks, sıra; üç biçim).")
    w(f"- **Olasılıklar toplamı 1:** Huff olasılık satır toplamının 1'den en büyük sapması {d['huff_satir_toplami_1_maks_sapma']:.1e} (S0, S1, S2'nin bütün Huff çalıştırmaları; talep hücresi başına).")
    w(f"- **Negatif değer:** {d['negatif_deger']}; **NaN:** {d['nan']} (rakip, çekim, ham skor, endeks; bütün senaryolar).")
    w(f"- **Hücre sayısı:** özellik tabloları {_n(d['hucre_sayisi'])} hücre, endeks tabloları {_n(d['aday_hucre'])} aday hücre; girdiyle aynı: {'evet' if d['hucre_sayisi_girdi_ile_ayni'] else 'HAYIR'}.")
    w(f"- **Birimler:** {d['yaricap_birimi']}; Huff d_max {_n(d['huff_d_max_m'])} m, d_min {_n(d['huff_d_min_m'])} m (metre); endeks 0-100 aralığında (S0 {_f(d['endeks_aralik']['S0'][0], 2)}-{_f(d['endeks_aralik']['S0'][1], 2)}, S1 {_f(d['endeks_aralik']['S1'][0], 2)}-{_f(d['endeks_aralik']['S1'][1], 2)}, S2 {_f(d['endeks_aralik']['S2'][0], 2)}-{_f(d['endeks_aralik']['S2'][1], 2)}).")
    w(f"- **Mağaza toplamları:** S0 ve S1'de her mağaza tek biçimde ({_n(d['magaza_toplam_magaza_noktasi'])} mağaza; toptan {_n(d['toptan_noktasi'])} hariç): S0 {'tutarlı' if d['s0_her_magaza_tek_bicimde'] else 'TUTARSIZ'}, S1 {'tutarlı' if d['s1_her_magaza_tek_bicimde'] else 'TUTARSIZ'}.")
    w(f"- **Testler (tam pytest):** {dis.get('pytest', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **Ad taraması (tools/ad_taramasi.py):** {dis.get('ad_taramasi', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **Korunan dosyalar (tools/ileriye_kayit.py --dogrula):** {dis.get('ileriye_kayit', 'bu çalıştırmada bildirilmedi')}\n")
    w("## Bilinmeyenler\n")
    w("- Kategori etiketinin (grocery_store, convenience_store, discount_store, superstore) gerçek mağaza biçimini ne kadar yansıttığı doğrulanmadı; zinciri bilinmeyen kayıtların biçimi yalnızca kategoriye dayanıyor.")
    w("- S1 zincir eşlemesi bir senaryo varsayımıdır: aynı zincirin küçük ve büyük mağazaları ayrılmadı (örneğin CarrefourSA mini ve hiper, Migros jet ve büyük mağaza aynı biçimde sayıldı).")
    w("- Zinciri bilinmeyen market oranı yüksek (A1 tablosunda); bilinmeyen mağazaların bir kısmı A101, ŞOK veya BİM olabilir ve S1'de \"bilinmiyor\" olarak kategorisinde kaldı.")
    w("- Overture kapsamı: eksik ya da kapanmış mağazalar ayırt edilemiyor; ciro, satış veya yaya sayısı bilgisi yoktur.")
    w("- Yürüme eşiği (80 m/dk, dolaşım 1,3), Huff alfa (1,8), d_max, d_min ve çekicilik (1,0) **kalibre edilmedi**; kuş uçuşu mesafe köprü, Boğaz, demiryolu ve eğimi dikkate almaz.")
    w("- Sıralama iddialarının sıralama aralığı bu raporun konusu değildir; senaryo karşılaştırmaları yalnızca ham skor sırasındandır (ağırlık oynatma yapılmadı). Endeks bileşen ağırlıkları kalibre edilmedi.")
    w("- \"Kullanıcıya açıkça yazılmış mı\" sorusu yalnızca depodaki dosyalardan yanıtlandı; konuşma kayıtlarına bakılmadı.")
    w("- Bu rapordaki tüm sayılar tools/market_bicim_inceleme.py çıktısındandır; tools/ içindeki test edilmiş fonksiyonlar kullanıldı.\n")
    return "\n".join(A)


# ---------------------------------------------------------------- çalıştırma
def _json_hazirla(o):
    if isinstance(o, dict):
        return {str(k): _json_hazirla(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_json_hazirla(v) for v in o]
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return o


def main(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, dis=None):
    """Hesaplar ve YALNIZCA iki dosyayı yazar. S0 tutmazsa S0Hatasi (hiçbir şey yazılmaz)."""
    kok = pathlib.Path(kok) if kok else sh.KOK
    s = hesapla(sehir, kok, yapilandirma, overture_surum)
    s["dis_dogrulama"] = dis or {}
    (kok / "models").mkdir(exist_ok=True)
    (kok / "reports").mkdir(exist_ok=True)
    (kok / "models" / f"market_bicim_inceleme_{sehir}.json").write_text(
        json.dumps(_json_hazirla(s), ensure_ascii=False, indent=1), encoding="utf-8")
    (kok / "reports" / RAPOR_AD).write_text(rapor_yaz(s, dis), encoding="utf-8")
    return s


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sh.arg_ekle(ap)
    ap.add_argument("--overture-surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    ap.add_argument("--pytest", default=None, help="rapora yazılacak tam pytest özeti (komut çıktısından)")
    ap.add_argument("--ad-taramasi", default=None, help="rapora yazılacak ad taraması özeti")
    ap.add_argument("--ileriye-kayit", default=None, help="rapora yazılacak ileriye_kayit --dogrula özeti")
    a = ap.parse_args(argv)
    dis = {k: v for k, v in (("pytest", a.pytest), ("ad_taramasi", a.ad_taramasi), ("ileriye_kayit", a.ileriye_kayit)) if v}
    try:
        s = main(a.sehir, a.kok, a.yapilandirma, a.overture_surum, dis)
    except (sh.SehirHatasi, FileNotFoundError, en.EndeksHatasi) as hata:
        sh.hata_cik(hata)
    except S0Hatasi as hata:
        print(f"DUR: {hata}", file=sys.stderr)
        raise SystemExit(3)
    print("bitti; S0 en büyük mutlak fark", s["s0_saglama"]["en_buyuk_mutlak_fark"])
    return s


if __name__ == "__main__":
    cli()
