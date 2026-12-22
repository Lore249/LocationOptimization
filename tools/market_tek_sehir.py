"""Market tek endeksi, KARŞILAŞTIRMASIZ ŞEHİR MODU (Faz 6.4; karar 59, 60, 51).

tools/market_tek.py dondurulmuştur (karar 51; ikinci ileriye dönük kayıt kodun SHA-256 değerini saklar) ve bu dosya ona yazmaz. Bu araç market_tek'in
hesap parçalarını içe aktarır ve eski üç market biçimi, market yerleşim modeli ve biçim inceleme dosyası olmayan bir şehir (Sakarya) için aynı tek
endeksi üretir. Eski biçim ve yerleşim karşılaştırması YAPILMAZ; özet JSON'a "karşılaştırma yapılmadı" ve gerekçesi yazılır.

Kullanım:
  python tools/market_tek_sehir.py --sehir sakarya --karsilastirma-yok --kimliksiz [--yeniden]
Bayrak --karsilastirma-yok AÇIK verilmelidir: verilmezse araç durur (karşılaştırma yalnızca dosya eksik diye sessizce atlanmaz).
Okur: h3, Overture market noktaları, h3_ozellikler, kategori_10dk, models/profiller_v2/market.json, models/profiller/market.json (yalnızca bellek S2 sağlaması).
Yazar (yalnızca yeni dosyalar): features/market_tek_ozellik_<şehir>.parquet, features/endeks_market_tek_<şehir>.parquet, models/endeks_ozet_market_tek_<şehir>.json,
reports/endeks_hist_market_tek_<şehir>.png, reports/model-faz6-market-tek-<şehir>.md. İkinci ileriye dönük kayıt yazılmaz.
--kimliksiz: özet JSON ve raporda hücre kimliği ve konum yazılmaz (git'e girecek dosyalar)."""
import argparse
import json
import pathlib
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bolge_birlestir as bb
import endeks as en
import endeks_calistir as ec
import ileriye_kayit as ik
import market_bicim_inceleme as mb
import market_tek as mt
import sehir as sh
from izokron import yurume_esigi_m
from market_tek import (ESKI_PROFIL, FORMATLAR, K10, PROFIL, TOLERANS, MarketTekHatasi, _f, _fark, _ilce_metni, _json_hazirla, _n, _o, _tablo,
                        baglam_genislet, ilk_tablo, ozellik_hesapla, rakip_kumesi, rakip_sifir_ayristir)

KARSILASTIRMA_YOK_GEREKCE = ("Karşılaştırma yapılmadı: bu şehirde eski üç market biçimi, market yerleşim modeli ve biçim inceleme dosyası yoktur. Eski biçimler "
                             "karar 50 ile bırakıldı; yerleşim modeli aktarımı karar 60 ile çalıştırılmadı.")


def _kok(kok):
    return pathlib.Path(kok) if kok else sh.KOK


def rakip_notu(sehir, kok=None, surum=sh.VARSAYILAN_OVERTURE_SURUM, yapilandirma=None):
    """Karar 50 rakip notu, o şehrin market dosyasından üretilir; bulunma eki şehir kaydından okunur (eksikse SehirHatasi)."""
    return bb.rakip_notu_metni(bb.market_rakip_notu_sayilari(sehir, _kok(kok), surum), sh.sehir_bilgi(sehir, yol=yapilandirma)["ad"],
                               sh.bulunma_eki(sehir, yol=yapilandirma))


def yollar(sehir, kok=None, rapor=None):
    return mt.yollar(sehir, kok, rapor or f"reports/model-faz6-market-tek-{sehir}.md")      # İstanbul'un varsayılan raporunun üzerine yazılmaz


def saglama(hucre, m, aday, pos, adm2, ilce_ad, out, ozel, eski_profil, inceleme, eski_endeks):
    """A.2: (1) üretilen ham skor, bileşenler, endeks ve sıra; S2 bellek hesabıyla (senaryo_kumeleri, ozellik_uret, endeks_bellek, eski profil)
    birebir (<= TOLERANS). (2) models/market_bicim_inceleme_<şehir>.json içindeki kayıtlı S2 değerleriyle (rakip = 0 sayıları, Spearman,
    ortaklıklar, ilk 10 ilçe dağılımı ve rakip sayıları) aynı. Döner sözlük; 'tuttu' False ise çağıran durur."""
    k2 = mb.senaryo_kumeleri(m, "S2")
    ozs, _ = mb.ozellik_uret(hucre, {"indirim": k2["indirim"]})
    s2 = mb.endeks_bellek(aday, eski_profil, "indirim", ozs["rakip_10dk_indirim"].to_numpy()[pos], ozs["cekim_indirim_a18"].to_numpy()[pos])
    hesap, dosya = {}, {}
    hesap["rakip_10dk_market"], dosya["rakip_10dk_market"] = ozel["rakip_10dk_market"].to_numpy(), ozs["rakip_10dk_indirim"].to_numpy()
    hesap["cekim_market_a18"], dosya["cekim_market_a18"] = ozel["cekim_market_a18"].to_numpy(), ozs["cekim_indirim_a18"].to_numpy()
    for c in ("ham_skor", "endeks", "sira"):
        hesap[c], dosya[c] = out[c].to_numpy(), s2[c]
    for a in s2["adlar"]:
        for onek in ("ham_", "p_"):
            hesap[f"{onek}{a}"], dosya[f"{onek}{a}"] = out[f"{onek}{a}"].to_numpy(), s2[f"{onek}{a}"]
    fark = mb.s0_fark(hesap, dosya)
    en_buyuk = max(fark.values())
    kume_ayni = bool(len(k2["indirim"]) == len(rakip_kumesi(m)) and all(len(v) == len(k2["indirim"]) for v in k2.values()))
    # kayıtlı S2 değerleri (üç biçim için ayrı kayıt; hepsi karşılaştırılır)
    kayit_sonuc = {}
    prod = {"ham_skor": out["ham_skor"].to_numpy(), "sira": out["sira"].to_numpy()}
    rakip_aday = out["ham_rakip"].to_numpy()
    for fk in ():       # inceleme None: karşılaştırmasız mod, kayıtlı S2 karşılaştırması yok
        e = eski_endeks[fk]
        s0 = {"ham_skor": e["ham_skor"].to_numpy(), "sira": e["sira"].to_numpy()}
        hesap_ol = mb.senaryo_olc(s0, prod, rakip_aday, adm2, ilce_ad, len(rakip_kumesi(m)), len(aday))
        kayitli = inceleme["senaryolar"]["S2"][fk]
        farkli = [k for k in kayitli if not _esit(kayitli[k], hesap_ol[k])]
        kayit_sonuc[fk] = {"farkli_anahtar": farkli, "ozet": {k: hesap_ol[k] for k in (
            "rakip_sifir_aday", "rakip_sifir_yeni_ilk_yuzde10", "rakip_sifir_yeni_ilk10", "spearman", "ortaklik_ilk10",
            "ortaklik_ilk20", "ortaklik_ilk_yuzde10", "yeni_ilk10_ilce", "yeni_ilk10_rakip_sayilari")}}
    kayit_tuttu = all(not v["farkli_anahtar"] for v in kayit_sonuc.values())    # karşılaştırmasız modda boş sözlük: True, ama rapora "yapılmadı" yazılır
    tuttu = bool(en_buyuk <= TOLERANS and kume_ayni and kayit_tuttu)
    return {"tuttu": tuttu, "bellek_s2_en_buyuk_mutlak_fark": float(en_buyuk), "tolerans": TOLERANS,
            "karsilastirilan_dizi_sayisi": len(fark), "kume_buyuklugu_ayni": kume_ayni,
            "kayitli_s2_ayni": bool(kayit_tuttu), "kayitli_s2_karsilastirma": kayit_sonuc,
            **({} if inceleme is not None else {"kayitli_s2_yapildi": False}),
            "kayit_dosyasi": "models/market_bicim_inceleme_<şehir>.json (senaryolar.S2)",
            "hucre_karsilastirilan": int(len(hucre)), "aday_karsilastirilan": int(len(aday)),
            "en_buyuk_farklar": {k: v for k, v in sorted(fark.items(), key=lambda kv: -kv[1])[:6]}}


def hesapla(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, kimliksiz=False):
    """market_tek.hesapla ile aynı hat, karşılaştırma bölümü OLMADAN (eski üç biçim, yerleşim modeli ve inceleme dosyası okunmaz)."""
    sh.sehir_bilgi(sehir, yol=yapilandirma)
    y = yollar(sehir, kok)
    kok = y["kok"]
    h_yol, mk_yol = sh.h3_tablo(sehir, kok), sh.marketler_parquet(sehir, overture_surum, kok)
    sh.girdi_denetle(h_yol, mk_yol, sh.ozellik("h3_ozellikler", sehir, kok), sh.ozellik("kategori_10dk", sehir, kok), y["profil"], kok / ESKI_PROFIL)
    m = pd.read_parquet(mk_yol, columns=["format", "nokta_turu", "zincir", "tax_primary", "lat", "lon"])
    hucre = pd.read_parquet(h_yol, columns=["h3", "lat", "lng", "nufus"])
    ctx0 = ec._baglam(sehir, kok)
    ozel_dosya = pd.read_parquet(sh.ozellik("h3_ozellikler", sehir, kok), columns=["h3"])
    if not (ozel_dosya["h3"].to_numpy() == hucre["h3"].to_numpy()).all():
        raise MarketTekHatasi("h3_ozellikler ve h3 tablosu hücre sırası farklı")
    mk = rakip_kumesi(m)
    ozel, sapma = ozellik_hesapla(hucre, mk)
    ctx = baglam_genislet(ctx0, ozel)
    aday = ctx["aday"]
    pos = pd.Series(np.arange(len(hucre)), index=hucre["h3"]).loc[aday["h3"]].to_numpy()
    profil = en.profil_oku(y["profil"])
    ad, out, oz, (skor, endeks_) = ec.calistir_profil(profil, None, {}, ctx)
    adm2 = aday["adm2_pcode"].to_numpy()
    sag = saglama(hucre, m, aday, pos, adm2, ctx["ilce"], out, ozel, en.profil_oku(kok / ESKI_PROFIL), None, {})
    sag["kayitli_s2_yapildi"] = False
    if not sag["tuttu"]:
        raise MarketTekHatasi("A.2 sağlaması tutmadı; hiçbir dosya yazılmadı: " + json.dumps(
            {k: sag[k] for k in ("bellek_s2_en_buyuk_mutlak_fark", "kume_buyuklugu_ayni", "kayitli_s2_ayni", "en_buyuk_farklar")}, ensure_ascii=False))
    sifir = rakip_sifir_ayristir(out, aday, mk, ctx["ilce"])
    ilk = ilk_tablo(out, aday, ctx["ilce"])
    ilce10 = ec.ilce_dagilimi(adm2[np.argsort(out["sira"].to_numpy(), kind="stable")[:K10]], ctx["ilce"])
    rnot = rakip_notu(sehir, kok, overture_surum, yapilandirma)
    oz_json = {
        "meta": {"sehir": sehir, "overture_surum": overture_surum, "tanim": "karar 50: dört market kategorisindeki bütün mağazalar (toptan hariç) rakip",
                 "profil": PROFIL, "profil_sha256": ik.sha256_dosya(y["profil"]), "seed": ec.SEED, "deneme": ec.N_DENEME, "k": ec.K,
                 "aralik_ana": list(ec.ARALIK_ANA), "aralik_genis": list(ec.ARALIK_GENIS),
                 "alfa": mb.ALFA, "yaricap_m": float(yurume_esigi_m(10)),
                 "uyari": "Göreli endeks; ciro, satış veya yaya sayısı değildir. Ağırlıklar ve alfa kalibre edilmedi. " + rnot},
        "girdi": {"hucre": int(len(hucre)), "aday_hucre": int(len(aday)), "market_noktasi": int(len(m)), "magaza": int(len(mk)),
                  "toptan": int((m["nokta_turu"] == "toptan").sum()), "huff_en_buyuk_satir_sapmasi": float(sapma)},
        "profiller": {ad: oz}, "saglama": sag, "karsilastirma": None, "rakip_sifir": sifir, "ilk20_tablo": ilk,
        "eski_rakip_sifir": None, "ilk10_ilce": ilce10, "ilk20_ilce": oz["ilk20_ilce"],
    }
    oz_json["meta"]["sehir_adi"] = sh.sehir_bilgi(sehir, yol=yapilandirma)["ad"]
    oz_json["meta"]["karsilastirma"] = "yapılmadı"
    oz_json["meta"]["karsilastirma_gerekcesi"] = KARSILASTIRMA_YOK_GEREKCE
    oz_json["meta"]["rakip_notu_metni"] = rnot
    oz_json["karsilastirma"] = {"yapildi": False, "gerekce": KARSILASTIRMA_YOK_GEREKCE}
    if kimliksiz:
        oz_json = ec.kimliksiz_yap(oz_json)
        oz_json["meta"]["hucre_kimligi"] = "yazılmadı (git'e girecek dosya; hücre düzeyi çıktı features/ altındadır)"
    return {"out": out, "ozel": ozel, "ozet": oz_json, "skor": skor, "endeks": endeks_}


def calistir(sehir, kok=None, yapilandirma=None, overture_surum=sh.VARSAYILAN_OVERTURE_SURUM, rapor=None, dis=None, histogram_yaz=True, yeniden=False,
             kimliksiz=False):
    """Hesaplar, sağlar; sağlama tutarsa YENİ dosyaları yazar. Var olan çıktının üzerine yazmaz (MarketTekHatasi); yalnızca yeniden=True ise bu aracın kendi
    beş çıktısı yeniden üretilebilir. İkinci ileriye dönük kayıt bu araçta yazılmaz; kayıt dosyası varsa yeniden üretim reddedilir."""
    y = yollar(sehir, kok, rapor)
    if y["kayit"].exists() and yeniden:
        raise MarketTekHatasi("ikinci kayıt yazıldıktan sonra çıktılar yeniden üretilemez (kayıt SHA-256 değerleri bozulur)")
    var = [p.name for k, p in y.items() if k in ("ozellik", "endeks", "ozet", "hist", "rapor") and p.exists()]
    if var and not yeniden:
        raise MarketTekHatasi("çıktı zaten var; ezilmez: " + ", ".join(var))
    s = hesapla(sehir, kok, yapilandirma, overture_surum, kimliksiz)
    s["ozet"]["meta"]["dosyalar"] = {"ozellik": y["ozellik"].relative_to(y["kok"]).as_posix(), "endeks": y["endeks"].relative_to(y["kok"]).as_posix(),
                                     "ozet": y["ozet"].relative_to(y["kok"]).as_posix(), "histogram": y["hist"].relative_to(y["kok"]).as_posix(),
                                     "rapor": y["rapor"].relative_to(y["kok"]).as_posix()}
    rapor_metni = rapor_yaz_karsilastirmasiz(_json_hazirla(s["ozet"]), dis or {})          # önce üretilir: hata olursa hiçbir dosya yazılmaz
    for k in ("ozellik", "endeks", "ozet", "hist", "rapor"):
        y[k].parent.mkdir(parents=True, exist_ok=True)
    s["ozel"].to_parquet(y["ozellik"], index=False)
    s["out"].to_parquet(y["endeks"], index=False)
    if histogram_yaz:
        ec.histogram(y["hist"], s["skor"], s["endeks"], f"{sehir} market (tek endeks)")
    y["ozet"].write_text(json.dumps(_json_hazirla(s["ozet"]), ensure_ascii=False, indent=1), encoding="utf-8")
    y["rapor"].write_text(rapor_metni, encoding="utf-8")
    return s


def rapor_yaz_karsilastirmasiz(s, dis=None):
    """Karşılaştırmasız mod raporu (Faz 6.4; eski üç biçim, yerleşim modeli ve inceleme dosyası olmayan şehir). Hücre kimliği varsa tabloya yazılır,
    yoksa sütun çıkarılır. Ciro yazılmaz; her sıralama iddiası sıra aralığıyla verilir. Yaya akışı sınaması ve aktarım yapılmadı (karar 59, 60)."""
    dis = dis or {}
    oz = s["profiller"]["market"]
    sag, sf, g, meta = s["saglama"], s["rakip_sifir"], s["girdi"], s["meta"]
    ilk = s["ilk20_tablo"]
    n_aday, sg = g["aday_hucre"], sf["gruplar"]
    kimlik = bool(ilk) and "h3" in ilk[0]
    A = []
    w = A.append
    w(f"# Market endeksi, {meta.get('sehir_adi', meta['sehir'])} (karşılaştırmasız mod)\n")
    w("## Sade özet\n")
    p5min, p95max = min(r["sira_p5"] for r in ilk[:K10]), max(r["sira_p95"] for r in ilk[:K10])
    w(f"Market için tek bir göreli sıralama kuruldu: veri kaynağındaki {_n(g['magaza'])} market mağazasının hepsi (dört market kategorisi; toptan noktalar hariç) rakip sayıldı; "
      "biçim ya da zincir ayrımı yapılmadı. Sonuç, aday hücreleri birbirine göre dizen bir sıralamadır; ciro ya da yaya sayısı tahmini değildir.\n")
    w(f"- **Sıralamanın en üstü:** {_n(n_aday)} aday hücre arasında ilk 10 hücrenin ilçeleri: {_ilce_metni(s['ilk10_ilce'])}. Ağırlıklar biraz oynatılınca (0,8-1,2 katı) bu 10 hücrenin sırası "
      f"{_n(p5min)} ile {_n(p95max)} arasında değişiyor; hücrelerin ilk 10'da kalma oranı {_f(min(r['p_ilk10'] for r in ilk[:K10]), 2)} ile {_f(max(r['p_ilk10'] for r in ilk[:K10]), 2)} arasında. "
      "İlk 10 kesin bir liste olarak okunmamalıdır.")
    w(f"- **Veri kaynağında kayıtlı rakibi olmayan hücreler:** aday hücrelerin {_o(sg['aday']['oran'])}'inde, ilk %10'un {_o(sg['ilk_yuzde10']['oran'])}'unda ve ilk 10'un {sg['ilk10']['rakip_sifir']}/10'unda "
      "10 dk yürüme çevresinde kaynakta hiç market kaydı yok. Bu, orada market olmadığı anlamına gelmez; nedeni bu veriyle ayırt edilemiyor.")
    w(f"- **Sağlama:** üretilen sonuç, bellekte yeniden kurulan S2 hesabıyla birebir aynı çıktı: **{'TUTTU' if sag['tuttu'] else 'TUTMADI'}** (en büyük mutlak fark {_fark(sag['bellek_s2_en_buyuk_mutlak_fark'])}).")
    w("- **Karşılaştırma:** " + meta["karsilastirma_gerekcesi"])
    w("- Yaya akışı sınaması ve şehirler arası aktarım sınaması yapılmadı (karar 59, 60); bu raporda başarı ya da kalite hükmü verilmez.")
    w(f"- **Rakip notu (karar 50):** {meta['rakip_notu_metni']}\n")
    w("## Girdi ve çıktı\n")
    w(f"- Girdi: Overture {meta['overture_surum']} market noktaları ({_n(g['market_noktasi'])} nokta: {_n(g['magaza'])} mağaza, {_n(g['toptan'])} toptan; ad sütunu okunmadı), "
      f"{_n(g['hucre'])} H3 hücresi (çözünürlük 9), {_n(n_aday)} aday hücre (aday_f5), `models/profiller_v2/market.json`.")
    d = meta["dosyalar"]
    w(f"- Çıktı: `{d['ozellik']}`, `{d['endeks']}`, `{d['ozet']}`, `{d['histogram']}` ve bu rapor. İkinci ileriye dönük kayıt yazılmadı.\n")
    w("## 1. Tanım ve sağlama\n")
    w("- **Rakip kümesi:** nokta türü mağaza olan bütün kayıtlar; zincir ve biçim kullanılmaz. Çift kayıt ayıklanmadı.")
    w("- **Sütunlar:** `rakip_10dk_market` (hücre merkezinden 615,4 m içindeki mağaza sayısı), `cekim_market_a18` (Huff beklenen çekim, alfa 1,8, d_max 1.500 m, d_min 50 m).")
    w(f"- **Sağlama 1 (bellek S2):** `senaryo_kumeleri(S2)`, `ozellik_uret` ve `endeks_bellek` (eski profil) ile bellekte yeniden kurulan sonuç ile üretilen sonuç {_n(sag['karsilastirilan_dizi_sayisi'])} dizide karşılaştırıldı: "
      f"en büyük mutlak fark **{_fark(sag['bellek_s2_en_buyuk_mutlak_fark'])}** (tolerans {sag['tolerans']:g}); küme büyüklüğü aynı: {'evet' if sag['kume_buyuklugu_ayni'] else 'HAYIR'}.")
    w("- **Sağlama 2 (kayıtlı S2):** yapılmadı; bu şehirde biçim inceleme dosyası ve eski üç biçim endeksi yok.\n")
    w("## 2. İlk 10 ve ilk 20 (sıra aralığıyla)\n")
    w(f"Sıra aralığı: ağırlıklar ana aralıkta ({_f(ec.ARALIK_ANA[0], 1)}-{_f(ec.ARALIK_ANA[1], 1)} katı) {_n(ec.N_DENEME)} kez rastgele oynatıldı (seed {ec.SEED}); \"sıra aralığı\" bu denemelerin 5. ve 95. yüzdeliğidir. "
      "p(ilk 10) ve p(ilk 20): hücrenin o denemelerde ilk 10 ya da ilk 20'de kalma oranı. Bağlarda sıra, bağlı grubun en küçük sırasıdır.\n")
    bas = ["sıra", "ilçe"] + (["H3 hücresi"] if kimlik else []) + ["endeks", "sıra aralığı (p5-p95)", "ortanca sıra", "p(ilk 10)", "p(ilk 20)", "rakip (10 dk)", "nüfus (10 dk)"]
    sat = [[r["sira"], r["ilce"]] + ([f"`{r['h3']}`"] if kimlik else []) + [_f(r["endeks"], 2), f"{_n(r['sira_p5'])}-{_n(r['sira_p95'])}", _n(r["sira_p50"]),
            _f(r["p_ilk10"], 2), _f(r["p_ilk20"], 2), r["rakip_10dk_market"], _n(r["nufus_10dk"])] for r in ilk]
    w(_tablo(bas, sat))
    w("")
    w(f"- İlk 20'de sıra aralığı genişliği (p95 - p5): ortanca {_f(oz['ilk20_p5_p95_genislik']['ortanca'], 1)}, en geniş {_f(oz['ilk20_p5_p95_genislik']['maks'], 1)}; ilk 20'deki hücrelerden p(ilk 20) >= 0,5 olan sayı {oz['ilk20_p_ilk20_ge_0.5']}; sırası ayırt edilemeyen (bağlı) hücre sayısı (tüm aday) {_n(oz['ayirt_edilemez_sayisi'])}.")
    w(f"- Yoğunlaşma (ham skor): ilk 20 aralığı {_f(oz['yogunlasma']['ilk_k_aralik'], 4)}; p95-p5 aralığı {_f(oz['yogunlasma']['p95_p5_aralik'], 4)}; ham skorda benzersiz değer sayısı {_n(oz['ham_skor_benzersiz'])}, en büyük bağ grubu {_n(oz['ham_skor_en_buyuk_bag'])}.")
    w("- Rakip sayıları için karar 50 notu: " + meta["rakip_notu_metni"])
    w("")
    w("## 3. İlçe dağılımı\n")
    w(f"- İlk 10: {_ilce_metni(s['ilk10_ilce'])}.")
    w(f"- İlk 20: {_ilce_metni(s['ilk20_ilce'])}.")
    w("- Bunlar sıralama bilgisidir; ilk 10'un birkaç ilçeye toplanması, ağırlıklar ve alfa kalibre edilmediği için bu ilçelerin \"en iyi\" olduğu anlamına gelmez.\n")
    w("## 4. Ağırlık duyarlılığı ve bileşen çıkarma\n")
    dg = oz["duyarlilik_genis"]
    w(f"Geniş oynatma ({_f(dg['aralik'][0], 1)}-{_f(dg['aralik'][1], 1)} katı, {_n(dg['deneme'])} deneme, aynı seed): ana ham skorla Spearman ortanca {_f(dg['spearman']['ortanca'])} (en küçük {_f(dg['spearman']['min'])}); "
      f"ilk 20'nin korunan hücre sayısı ortanca {_f(dg['ilk20_korunan_hucre']['ortanca'], 1)} / 20 (en az {_f(dg['ilk20_korunan_hucre']['min'], 0)}).\n")
    sat = [[c["bilesen"], _f(oz["agirliklar"][c["bilesen"]], 2), _f(c["spearman"]), f"{round(c['ortusme'] * ec.K)}/{ec.K}"] for c in oz["bilesen_cikar"]]
    w("**Bileşen çıkarma** (kalan ağırlıklar 1'e normalize; ana ham skorla karşılaştırma):\n")
    w(_tablo(["çıkarılan bileşen", "ağırlığı", "Spearman", f"ilk {ec.K} ortak"], sat))
    w("")
    yk = oz["yuksek_ciftler_0.9"]
    w(("Ham sütunlar arasında Spearman >= 0,9 olan çiftler: " + "; ".join(f"{x['a']}-{x['b']}" for x in yk) + ".") if yk else "Ham sütunlar arasında Spearman >= 0,9 olan çift yok.")
    w("")
    w(f"Dağılım: ham skor ve endeks histogramı `{d['histogram']}` (endeks aday içi yüzdelik olduğu için düzdür).\n")
    w("## 5. Rakip = 0 oranı\n")
    w(f"Ölçü: `rakip_10dk_market` = 0 (10 dk = {_f(sf['yaricap_10dk_m'], 1)} m, kuş uçuşu). İlk %10 = ham skora göre ilk {_n(sg['ilk_yuzde10']['taban'])} hücre (bağlarda hücre sırası).\n")
    sat = [["Market (tek endeks)", f"{_n(sg['aday']['rakip_sifir'])} / {_n(sg['aday']['taban'])} ({_o(sg['aday']['oran'])})",
            f"{_n(sg['ilk_yuzde10']['rakip_sifir'])} / {_n(sg['ilk_yuzde10']['taban'])} ({_o(sg['ilk_yuzde10']['oran'])})",
            f"{sg['ilk10']['rakip_sifir']} / {sg['ilk10']['taban']} ({_o(sg['ilk10']['oran'], 0)})"]]
    w(_tablo(["endeks", "aday hücrelerde", "kendi ilk %10'unda", "kendi ilk 10'unda"], sat))
    w("")
    w(f"- Aday hücrelerde nüfus (10 dk) çeyreğine göre rakip = 0 oranı (çeyrek sınırları p25 {_n(sf['nufus_10dk_ceyrek_siniri']['p25'])}, p50 {_n(sf['nufus_10dk_ceyrek_siniri']['p50'])}, p75 {_n(sf['nufus_10dk_ceyrek_siniri']['p75'])}): "
      + "; ".join(f"{c['ceyrek']}. çeyrek {_o(c['oran'])} ({_n(c['rakip_sifir'])}/{_n(c['hucre'])})" for c in sf["ceyrek_oranlari"]) + ".")
    for adg, etiket in (("aday", "aday hücrelerde"), ("ilk_yuzde10", "ilk %10'da"), ("ilk10", "ilk 10'da")):
        x = sg[adg]
        if x["rakip_sifir"]:
            w(f"- Rakip = 0 olan {_n(x['rakip_sifir'])} hücre ({etiket}): nüfus (10 dk) sıfır olan {_n(x['nufus_10dk_sifir'])}; POI (10 dk) sıfır olan {_n(x['poi_10dk_sifir'])}; "
              f"20 dk ({_n(sf['yaricap_20dk_m'])} m) içinde en az bir mağaza olan {_n(x['yirmi_dk_icinde_en_az_bir_magaza'])}, hiç mağaza olmayan {_n(x['yirmi_dk_icinde_magaza_yok'])}; nüfus çeyreklerine dağılım (1. ... 4.) {x['ceyrek_dagilimi']}.")
    w("- Aday içinde rakip = 0 sayısı en yüksek ilçeler: " + "; ".join(f"{x['ilce']} {_n(x['rakip_sifir'])}/{_n(x['hucre'])} ({_o(x['oran'])})" for x in sf["ilce_ilk5"]) + ".")
    w("- **Neden:** bilinmiyor. Çevrede gerçekten market olmaması, kaynakta kayıt eksikliği (özellikle zinciri bilinmeyen ve küçük mağazalar) ve yürüme eşiğinin kuş uçuşu olması bu veriyle ayrılamıyor; kaynak dışı bir kontrol yapılmadı.\n")
    w("## 6. Eski üç biçim, yerleşim modeli ve inceleme dosyası\n")
    w(meta["karsilastirma_gerekcesi"] + " İstanbul'daki eski biçim karşılaştırması ve yerleşim modeli sonuçları bu şehir için okunmadı ve gösterilmedi.\n")
    w("## 7. Kontroller\n")
    w(f"- **Tam pytest:** {dis.get('pytest', 'bu çalıştırmada bildirilmedi')}")
    w(f"- **Ad taraması:** {dis.get('ad_taramasi', 'bu çalıştırmada bildirilmedi')}\n")
    w("## 8. Sınırlılıklar\n")
    w("- **Göreli endeks:** aday hücreleri birbirine göre sıralar; ciro, satış, yaya sayısı veya başarı ölçüsü değildir. Her sıralama iddiası sıra aralığıyla birlikte okunmalıdır.")
    w("- Ağırlıklar (nüfus 0,35, ışık 0,15, POI 0,10, rakip 0,15, çekim 0,25) ve Huff alfa (1,8), d_max, d_min, çekicilik ve yürüme eşiği (80 m/dk, dolaşım 1,3) **kalibre edilmedi**; İstanbul'dan alındı. Ağırlık oynatma yalnızca duyarlılık gösterir.")
    w(f"- **Karar 50 rakip notu:** {meta['rakip_notu_metni']}")
    w("- **Çift kayıt ayıklanmadı:** aynı mağazanın birden çok kaydı rakip sayısını şişirebilir; ne kadar olduğu bilinmiyor.")
    w("- Rakip = 0 oranı yüksek (bölüm 5); nedeni bilinmiyor.")
    w("- Kuş uçuşu mesafe köprü, nehir, demiryolu ve eğimi dikkate almaz.")
    w("- Yaya akışı sınaması yapılmadı (saha sayımı yapılmadı, karar 59); şehirler arası aktarım sınaması çalıştırılmadı (karar 60). Bu endeks İstanbul'daki sınama sonuçlarıyla desteklenmez.\n")
    w("## 9. Bilinmeyenler ve riskler\n")
    w("- **Döngüsellik:** rakip, çekim ve POI bileşenleri aynı kaynaktan (Overture); market kategorisi hem rakip sayımına hem POI sayımına girer. Endeks bağımsız bir etiketle sınanmadı.")
    w("- **Zaman:** girdilerin tamamı Overture 2026-11-18 ve WorldPop 2025 ile kuruldu; ileriye dönük kayıt yazılmadı.")
    w("- Kategori etiketlerinin gerçek mağaza türünü ne kadar yansıttığı ve kaynaktaki kapsam eksikliği bilinmiyor.")
    w("- Nüfus vekili (WorldPop) hane sayısı yerine kullanılıyor; refah vekili (VIIRS) sınanmadı.")
    return "\n".join(A)


# ---------------------------------------------------------------- ikinci ileriye dönük kayıt


def cli(argv=None):
    ap = argparse.ArgumentParser(description="Market tek endeksi, karşılaştırmasız şehir modu (market_tek.py dondurulmuştur)")
    sh.arg_ekle(ap)
    ap.add_argument("--karsilastirma-yok", action="store_true", help="ZORUNLU: eski üç biçim, yerleşim modeli ve inceleme dosyası olmayan şehirde karşılaştırma yapılmaz")
    ap.add_argument("--kimliksiz", action="store_true", help="özet JSON ve rapora hücre kimliği ve konum yazma (git'e girecek dosyalar)")
    ap.add_argument("--yeniden", action="store_true", help="bu aracın kendi çıktılarını yeniden üret")
    ap.add_argument("--rapor", default=None)
    ap.add_argument("--dis", default=None, help="rapora yazılacak dış kontrol sonuçları JSON'u")
    a = ap.parse_args(argv)
    if not a.karsilastirma_yok:
        print("HATA: --karsilastirma-yok açıkça verilmelidir; karşılaştırma dosya eksik diye sessizce atlanmaz. Karşılaştırmalı çalıştırma için tools/market_tek.py kullanılır.")
        return 2
    try:
        dis = json.loads(pathlib.Path(a.dis).read_text(encoding="utf-8")) if a.dis else {}
        s = calistir(a.sehir, a.kok, a.yapilandirma, rapor=a.rapor, dis=dis, yeniden=a.yeniden, kimliksiz=a.kimliksiz)
    except (MarketTekHatasi, sh.SehirHatasi, FileNotFoundError) as h:
        print("HATA:", h)
        return 1
    print("bitti; sağlama tuttu:", s["ozet"]["saglama"]["tuttu"], "en büyük mutlak fark:", s["ozet"]["saglama"]["bellek_s2_en_buyuk_mutlak_fark"])
    return 0


if __name__ == "__main__":
    sys.exit(cli())
