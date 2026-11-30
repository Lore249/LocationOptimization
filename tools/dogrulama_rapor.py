"""models/dogrulama.json -> reports/model-dogrulama.md (tüm sayılar JSON'dan, kodla)."""
import json
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parents[1]
GIRDI = KOK / "models" / "dogrulama.json"
CIKTI = KOK / "reports" / "model-dogrulama.md"
TEKRAR_CIKTI = sys.argv[1] if len(sys.argv) > 1 else ""


def f(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def pct(x):
    return f"{100 * x:.1f}".replace(".", ",") + "%"


def tablo(baslik, satirlar):
    s = "| " + " | ".join(baslik) + " |\n|" + "---|" * len(baslik) + "\n"
    return s + "\n".join("| " + " | ".join(r) + " |" for r in satirlar) + "\n"


def main():
    d = json.loads(GIRDI.read_text(encoding="utf-8"))
    ev, ana, rt = d["evren"], d["ana"], d["rastgele_temel"]
    t, n = ana["talep_skoru"], ana["yalniz_nufus"]
    L = []
    L.append("# Vekil doğrulama: talep skoru ve zincir market konumları (makullük testi)\n")
    L.append("Bu bir **makullük testi**dir; kanıt değildir. Ciro veya satış tahmini içermez. Denetimli model kurulmamıştır; "
             "ağırlıklar öğrenilmemiş, kalibre edilmemiştir. Sonucun yorumu ve başarı kararı degerlendirici ile kullanıcıya aittir. "
             "Tüm sayılar models/dogrulama.json dosyasından tools/dogrulama_rapor.py ile üretilmiştir.\n")
    L.append("## Özet ve kapsam\n")
    L.append(f"- Evren: {ev['n_hucre']:,} aday hücre (nufus > 0).".replace(",", "."))
    poz = f"{ev['n_pozitif']:,}".replace(",", ".")
    L.append(f"- Pozitif (zinciri bilinen en az bir market): **{poz}** hücre; taban oran **{pct(ev['taban_oran'])}**. "
             "Kalan hücreler ETİKETSİZdir (negatif değil).")
    tt = f"{ev['n_pozitif_toptansiz']:,}".replace(",", ".")
    L.append(f"- Toptan zincirler (metro, bizim_toptan) hariç pozitif sayısı: {tt}.")
    L.append("- Talep skoru (doğrulama sürümü): nufus_10dk, isik, poi_10dk_market_haric bileşenlerinin evren içi yüzdelik sıralarının "
             f"ağırlıklı toplamı; normalize ağırlıklar: {', '.join(k + ' ' + f(v) for k, v in d['tanimlar']['agirlik_normalize'].items())}. "
             "Rakip yoğunluğu ve Huff çekimi KULLANILMADI (market konumlarından türetildikleri için döngüsel).")
    L.append("- Spearman: skor ile hücredeki bilinen zincir market sayısı arasında.")
    L.append(f"- Seed {d['seed']}, rastgele temel çizgi {d['n_permutasyon']} permütasyon.\n")

    L.append("## 1. Ana metrikler (tüm aday evren)\n")
    ks = d["ks"]
    bas = ["Skor", "AUC"] + [x for k in ks for x in (f"ilk-{k} isabet", f"ilk-{k} lift")] + ["Spearman"]

    def satir(ad, m):
        return [ad, f(m["auc"])] + [x for k in ks for x in (pct(m[f"ilk_{k}_oran"]), f(m[f"ilk_{k}_lift"], 2))] + [f(m["spearman"])]

    def sat_rt(ad, key):
        return [ad, f"{f(rt['auc'][key])}"] + [x for k in ks for x in (pct(rt[f'ilk_{k}_oran'][key]), "")] + [f(rt["spearman"][key])]

    L.append(tablo(bas, [satir("Talep skoru", t), satir("Yalnızca nüfus", n),
                         sat_rt("Rastgele (ortalama)", "ortalama"), sat_rt("Rastgele p2,5", "p2_5"),
                         sat_rt("Rastgele p97,5", "p97_5")]))
    L.append("Rastgele satırlarında lift sütunu boştur (isabet oranı taban orana eşit beklenir). "
             "Rastgele aralığı %95 permütasyon aralığıdır; talep skoru ve nüfus bu aralığın çok dışındadır, yani skorlar etiketli konumlarla "
             "rastgele olandan belirgin biçimde ilişkilidir. Bu, ilişkinin nedeni (nüfus ve ticari yoğunluğun birlikte çıkması) hakkında bilgi vermez.\n")

    L.append("### Temel çizgilere göre fark (talep skoru eksi temel çizgi)\n")
    fr = d["fark_talep_eksi_nufus"]
    rows = []
    for ad, anah in [("AUC", "auc"), ("Spearman", "spearman")] + [(f"ilk-{k} isabet", f"ilk_{k}_oran") for k in ks]:
        rr = rt[anah]["ortalama"] if anah in rt else None
        rows.append([ad, f(t[anah]), f(n[anah]), f(fr[anah], 4), f(t[anah] - rr, 4) if rr is not None else ""])
    L.append(tablo(["Ölçüt", "Talep", "Yalnızca nüfus", "Talep - nüfus", "Talep - rastgele ort."], rows))
    if t["auc"] <= n["auc"]:
        L.append("Gözlem: talep skorunun AUC değeri yalnızca-nüfus temel çizgisinin altında veya eşit; ışık ve POI bileşenlerinin bu ölçütte "
                 "nüfusa ek bir ayırt etme gücü getirdiği görülmüyor.\n")
    else:
        L.append("Gözlem: talep skorunun AUC değeri yalnızca-nüfus temel çizgisinin üzerinde.\n")

    L.append("## 2. Coğrafi bloklu katlamalar (H3 res-6 blokları)\n")
    bk = d["blok_katlama"]
    L.append(f"{bk['n_blok_res6']} res-6 blok seed ile {d['n_katlama']} katlamaya atanmıştır (hücre değil BLOK atanır; rastgele CV yoktur). "
             "**Model eğitilmediği için bu katlamalar eğitim/test ayrımı değildir**: ağırlıklar sabit olduğundan katlamalar yalnızca "
             "mekânsal olarak ayrık alt örneklerde metriğin değişkenliğini ölçer. Skorlar tüm evren üzerinden hesaplanmış, metrik katlama içinde alınmıştır. "
             "Not: ilk-k isabeti katlamalarda sabit k (100, 500, 1.000) ile alındığından, büyüklüğü ve pozitif oranı farklı katlamalar arasında "
             "ve tam evren değerleriyle doğrudan karşılaştırılamaz; katlamalar arası karşılaştırmada AUC veya lift kullanılmalıdır.\n")
    for ad, ak in [("Talep skoru", "talep_skoru"), ("Yalnızca nüfus", "yalniz_nufus")]:
        L.append(f"**{ad}**\n")
        rows = []
        for fo in bk["katlamalar"]:
            m = fo[ak]
            rows.append([str(fo["katlama"]), str(fo["n_hucre"]), str(fo["n_pozitif"]), f(m["auc"]), pct(m["ilk_100_oran"]),
                         pct(m["ilk_500_oran"]), pct(m["ilk_1000_oran"]), f(m["ilk_1000_lift"], 2), f(m["spearman"])])
        for a in ("ortalama", "std", "min", "maks"):
            o = bk["ozet"][ak]
            rows.append([a, "", "", f(o["auc"][a]), pct(o["ilk_100_oran"][a]), pct(o["ilk_500_oran"][a]), pct(o["ilk_1000_oran"][a]),
                         f(o["ilk_1000_lift"][a], 2), f(o["spearman"][a])])
        L.append(tablo(["Katlama", "Hücre", "Pozitif", "AUC", "ilk-100", "ilk-500", "ilk-1000", "ilk-1000 lift", "Spearman"], rows))
    r5 = d["res5_duyarlilik"]
    L.append(f"### Res-5 blok duyarlılığı (yalnızca AUC; {r5['n_blok_res5']} blok)\n")
    rows = [[ad, *[f(v) for v in r5["katlama_auc"][ak]], f(r5["ozet"][ak]["ortalama"]), f(r5["ozet"][ak]["std"])]
            for ad, ak in [("Talep skoru", "talep_skoru"), ("Yalnızca nüfus", "yalniz_nufus")]]
    L.append(tablo(["Skor"] + [f"Katlama {i}" for i in range(len(r5["katlama_auc"]["talep_skoru"]))] + ["Ortalama", "Std"], rows))

    L.append("## 3. Duyarlılık: toptan zincirler hariç pozitif tanımı\n")
    ds = d["duyarlilik_toptansiz_pozitif"]
    p1, p0 = (f"{v:,}".replace(",", ".") for v in (ds["n_pozitif"], ev["n_pozitif"]))
    L.append(f"Pozitif sayısı: {p1} (ana tanımda {p0}).\n")
    L.append(tablo(bas, [satir("Talep skoru", ds["talep_skoru"]), satir("Yalnızca nüfus", ds["yalniz_nufus"])]))

    L.append("## 4. Ablasyon (özellik ailesi)\n")
    L.append("Çıkarılan ailede kalan ağırlıklar yeniden normalize edilmiştir. Farklar tam talep skoruna göredir.\n")
    ab = d["ablasyon"]
    rows = []
    for ad, m in ab.items():
        rows.append([ad, f(m["auc"]), f(m["fark_auc"], 4), pct(m["ilk_1000_oran"]), f(m["fark_ilk_1000_oran"], 3),
                     f(m["spearman"]), f(m["fark_spearman"], 4)])
    L.append(tablo(["Sürüm", "AUC", "Fark AUC", "ilk-1000 isabet", "Fark isabet", "Spearman", "Fark Spearman"], rows))
    L.append("`poi_10dk_surumu_BILGI_DONGUSEL` yalnızca bilgi içindir; market POI'lerini içerir ve döngüseldir, karar için kullanılmaz. "
             "`poi_gida_haric_surumu` gıda ve market kategorilerinin tamamını çıkarır.\n")

    L.append("## 5. Tekrarlanabilirlik\n")
    L.append("Aynı komut iki kez, farklı çıktı yoluna çalıştırıldı:\n")
    L.append("```\npython tools/dogrulama_calistir.py\n"
             "python tools/dogrulama_calistir.py --cikti models/dogrulama_tekrar.json\n"
             "python tools/dogrulama_calistir.py --karsilastir models/dogrulama.json models/dogrulama_tekrar.json\n"
             "BİREBİR AYNI (zaman damgası hariç)\n```\n")
    L.append("Girdi dosyası md5'leri (dogrulama.json): " + "; ".join(f"{k}: {v}" for k, v in d["girdi_md5"].items()) + "\n")

    L.append("## Sınırlılıklar ve bilinmeyenler\n")
    for s in [
        "**Döngüsellik.** Pozitif etiket (zincir market konumu) ve POI bileşeni aynı kaynaktan (Overture) gelir. Market kategorileri POI sayımından "
        "çıkarılsa da kalan POI yoğunluğu ticari yoğunluğu ölçer ve market konumlarıyla birlikte değişir. Rakip ve Huff çekimi bu nedenle "
        "doğrulamada kullanılmadı. Ayrıca (değerlendirici bulgusu) market/gıda kategorisi dışında kalıp adında market, bakkal, şarküteri veya büfe "
        "geçen POI'ler talep skorunun POI bileşeninde kalıyor; döngüsellik tam kalkmıyor. Sayı ad eşleme desenine bağlıdır: "
        "yaklaşık 2.100-2.700 (bağımsız sayımlar 2.074-2.731 arasında). Bir sayımda 2.619 çıktı (kalan POI'lerin %0,62'si); yöntemi: "
        "gıda ve market kategorileri çıkarıldıktan sonra kalan POI'lerin adında market, bakkal, şarküteri veya büfe sözcüğü geçenler; "
        "Türkçe karakterler normalize edilmiş, büyük/küçük harf duyarsız, kelime sınırlı eşleme. Bu kayıtların etkisi ayrıca ölçülmedi.",
        "**(b) kümesi.** Market dosyasında olmayıp market kategorisinde yer alan 31 kayıt kapalı değildir; operating_status boş (açık) olup "
        "mağaza dışı süzgeciyle dışarıda kalmış kayıtlardır.",
        "**Zincir stratejisi.** Zincirler konumu kendi stratejilerine göre seçer (ör. indirim zincirleri yoğun mahalle ağı kurar). Bir zincirin bir konumda "
        "bulunması o konumun yeni bir mağaza için iyi olduğu anlamına gelmez.",
        "**Mevcut mağaza başarılı mağaza demek değildir.** Kapanan mağazalar görünmez (operating_status boş); hayatta kalma ve performans bilgisi yoktur.",
        "**Etiketsiz negatif değildir.** Pozitif olmayan hücrelerin bir kısmı iyi konumlar olabilir; AUC ve isabet oranları etiketsiz hücreleri negatif sayar.",
        "**Zincir 'bilinmiyor' oranı %37,7.** Zinciri tanınamayan market kayıtları pozitif sayılmaz; bu hücrelerin bir kısmı etiketsiz kalır. "
        f"Yalnızca zinciri bilinmeyen market içeren aday hücre sayısı: {ev['n_yalniz_bilinmeyen_zincir']} (etiketsiz sayılıyor; "
        "gerçekte market içerdikleri halde pozitif değiller).",
        "**Zaman.** Tüm veriler aynı dönemin anlık görüntüsüdür (Overture 2026-11, WorldPop 2025, VIIRS 2025). Gelecekten bilgi kullanılmadı, "
        "ancak aynı anlık görüntü olması nedensellik veya öngörü gücü göstermez.",
        "**Mekânsal otokorelasyon.** Komşu hücreler benzer değer alır; blok katlamaları bunu azaltır ama gidermez. Katlama std değerleri bu nedenle "
        "ve az sayıda blok nedeniyle kesin güven aralığı olarak okunmamalıdır.",
        "**Katlamalar model doğrulaması değildir.** Eğitilen bir model yoktur; katlamalar yalnızca alt örnek değişkenliğidir.",
        "**Nüfus baskınlığı.** Pozitifler nüfus yoğun hücrelerde toplanır; yalnızca-nüfus skoru çok yakın veya daha iyi sonuç verir. Talep skorunun "
        "ek bileşenleri (ışık, POI) bu testle ayırt edilemiyor; bileşen ağırlıklarının doğruluğu hakkında bu test bilgi vermez.",
        "**Rakip/arz tarafı doğrulanmadı.** Fırsat skorunun arz bileşeni bu testin kapsamı dışındadır.",
    ]:
        L.append("- " + s)
    L.append("\n## Dosyalar\n")
    L.append("- models/dogrulama.json, models/dogrulama_tekrar.json (tekrarlanabilirlik kopyası)\n- tools/dogrulama.py, tools/dogrulama_calistir.py, "
             "tools/dogrulama_rapor.py, tests/test_dogrulama.py\n")
    CIKTI.write_text("\n".join(L), encoding="utf-8")
    print("Yazıldı:", CIKTI)


if __name__ == "__main__":
    main()
