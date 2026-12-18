"""tools/kapi5_gorsel_2.py testleri (karar 50, görev C). Veri tamamen sentetiktir; ilçe ve işletme adı uydurmadır; gerçek dosya ve ağ yok."""
import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
import kapi5_gorsel_2 as k2

KOK_GERCEK = pathlib.Path(__file__).resolve().parents[1]


def test_rakip_metni_2():
    r = pd.DataFrame({"rakip_10dk_market": [0, 7, np.nan, 2.5]}, index=["a", "b", "c", "d"])
    assert k2.rakip_metni_2(r, "a", "market_tek") == "veri kaynağında kayıtlı rakip yok"
    assert k2.rakip_metni_2(r, "b", "market_tek") == "7"
    assert k2.rakip_metni_2(r, "c", "market_tek") == "bilinmiyor"
    assert k2.rakip_metni_2(r, "d", "market_tek") == "2,50"
    assert k2.rakip_metni_2(r, "zz", "market_tek") == "bilinmiyor"
    assert k2.rakip_metni_2(r, "b", "kafe_restoran") == "-"
    assert k2.rakip_metni_2(None, "b", "market_tek") == "bilinmiyor"
    # eski türler (market_indirim vb.) bu sürümde rakip sütunu üretmez
    assert k2.rakip_metni_2(r, "b", "market_indirim") == "-"


def test_ek_blogu_cikar_ve_uygula_idempotent():
    eski = "# Başlık\n\nmetin satırı\r\nikinci satır\n"
    blok = k2.ek_blok_metni("istanbul", "kapi5-ilk10-istanbul-2.md")
    assert blok.startswith(k2.EK_BASLA) and blok.endswith(k2.EK_BITIR)
    assert "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)" in blok
    assert "(kapi5-ilk10-istanbul-2.md)" in blok
    yeni = k2.ek_blogunu_uygula(eski, blok)
    assert yeni.startswith(k2.EK_BASLA) and yeni.endswith(eski)
    assert k2.ek_blogunu_cikar(yeni) == eski                     # yalnızca blok çıkar, alttaki metin bayt bayt aynı
    assert k2.ek_blogunu_uygula(yeni, blok) == yeni              # yinelenmez
    assert k2.ek_blogunu_cikar(eski) == eski                     # blok yoksa değişmez
    with pytest.raises(ValueError):
        k2.ek_blogunu_cikar(k2.EK_BASLA + "\nkapanmamış")


def test_rakip_notu_sehir_parametreli():
    ist = k2.rakip_notu("istanbul")
    assert "75 kayıt" in ist and "3.593" in ist and "0, çevrede market olmadığı anlamına gelmez" in ist
    sak = k2.rakip_notu("sakarya")
    assert "75" not in sak and "3.593" not in sak and "Sakarya" in sak and "0, çevrede market olmadığı anlamına gelmez" in sak


def test_gercek_metinler_karar_48_50():
    kar48, ek, rakip, yan = k2._metinler()
    assert ek == "Bu cümle eski üç market biçimini kapsar; yeni Market endeksinin sonucu ayrıca verilir."
    assert "altı endeksin hiçbiri" in kar48
    assert yan == "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)"


def test_ek_blogunu_cikar_crlf():
    blok = k2.EK_BASLA + "\r\n> x\r\n" + k2.EK_BITIR
    assert k2.ek_blogunu_cikar(blok + "\r\n\r\nalt\r\nmetin\r\n") == "alt\r\nmetin\r\n"
    assert k2.ek_blogunu_cikar(blok + "\r\nalt") == "alt"
    assert k2.ek_blogunu_cikar(blok + "\n\nalt") == "alt"


def test_karar_51_metni():
    assert k2.KARAR_51.endswith("(dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi); göreli, doğrulanmamış bir ön eleme göstergesidir.")
    assert "altı endeksin" not in k2.KARAR_51


# ---- Uçtan uca (sentetik şehir) ----

def _sentetik(kok, sehir="deneme"):
    (kok / "features").mkdir()
    (kok / "reports").mkdir()
    (kok / "data/islenmis").mkdir(parents=True)
    c = h3.latlng_to_cell(41.0, 29.0, 8)
    hs = sorted(h3.grid_disk(c, 14))
    n = len(hs)
    ll = [h3.cell_to_latlng(h) for h in hs]
    rng = np.random.default_rng(7)
    pc = np.where(np.arange(n) % 2 == 0, "P1", "P2")

    def endeks(ad_kat, tohum):
        r = np.random.default_rng(tohum)
        e = r.random(n)
        sira = (-e).argsort().argsort() + 1
        d = pd.DataFrame({"h3": hs, "lat": [x[0] for x in ll], "lng": [x[1] for x in ll], "adm2_pcode": pc,
                          "ham_nufus": rng.random(n) * 100, "endeks": e * 100, "sira": sira,
                          "sira_p5": np.maximum(sira - 2, 1), "sira_p95": sira + 3})
        for a in ad_kat:
            d[f"katki_{a}"] = r.random(n)
        return d
    endeks(["nufus", "isik", "poi"], 1).to_parquet(kok / "features" / f"endeks_market_tek_{sehir}.parquet")
    for k, t in (("kafe_restoran", 2), ("ticari_ofis", 3), ("yazilim_ofisi", 4), ("market_indirim", 5),
                 ("market_supermarket", 6), ("market_mahalle_market", 7)):
        endeks(["nufus", "isik"], t).to_parquet(kok / "features" / f"endeks_{sehir}_{k}.parquet")
    rk = np.zeros(n)
    rk[::3] = 4
    pd.DataFrame({"h3": hs, "rakip_10dk_market": rk, "cekim_market_a18": rng.random(n)}).to_parquet(
        kok / "features" / f"market_tek_ozellik_{sehir}.parquet")
    pd.DataFrame({"h3": hs, "skor_ana": rng.random(n)}).to_parquet(kok / "features" / f"yerlesim_{sehir}_market.parquet")
    pd.DataFrame({"h3": hs}).to_parquet(kok / "data/islenmis" / f"hucre_ilce_{sehir}.parquet")
    pd.DataFrame({"adm2_pcode": ["P1", "P2"], "adm2_name": ["Alfa", "Beta"], "durum": ["tam", "kismi"],
                  "kapsama_orani": [1.0, 0.8]}).to_csv(kok / "data/islenmis" / f"ilce_kapsam_{sehir}.csv", index=False)
    (kok / "reports" / f"kapi5-ilk10-{sehir}.md").write_bytes("# Eski sürüm\n\neski içerik\n".encode("utf-8"))
    return hs


def test_calistir_sentetik(tmp_path):
    _sentetik(tmp_path)
    eski_png_adlari = set(p.name for p in (tmp_path / "reports").iterdir())
    r = k2.calistir("deneme", tmp_path)
    rapor = r["rapor"].read_text(encoding="utf-8")
    assert r["rapor"].name == "kapi5-ilk10-deneme-2.md"
    assert [p.name for p in r["png"]] == ["kapi5-ilk10-deneme-2.png", "kapi5-ayrisma-deneme-2.png"]
    assert all(p.exists() and p.stat().st_size > 2000 for p in r["png"])
    assert list(r["ilk10"]) == ["market_tek", "kafe_restoran", "ticari_ofis", "yazilim_ofisi"]
    assert all(len(d) == 10 for d in r["ilk10"].values())
    assert list(r["eski"]) == ["market_indirim", "market_supermarket", "market_mahalle_market"]
    # metin: sınırlılık, rakip, yanıltıcı not, bağlantı, tablolar
    assert k2.KARAR_51 in rapor and "(dört iş türünün hiçbiri: market, kafe-restoran, ticari ofis, yazılım ofisi)" in rapor
    assert "Market satırı yeni tek Market endeksinin sonucudur (reports/geriye-test-market-tek.md)." in rapor
    assert "altı endeksin hiçbiri" not in rapor and "Bu cümle eski üç market biçimini kapsar" not in rapor
    assert "Rakip notu (karar 50)" in rapor and "Sakarya" not in rapor
    assert "tanım hatası nedeniyle yanıltıcı (A101, ŞOK, BİM mahalle market etiketli)" in rapor
    assert "(kapi5-ilk10-deneme.md)" in rapor
    assert "Ortak hücreler" in rapor and "| Kullanıcı notu |" in rapor
    assert "mahalle market endeksi dosyası kullanıldı" not in rapor and "altı listede" not in rapor.lower()
    assert "Kısmi kapsam" in rapor or "kısmi kapsam" in rapor
    assert "veri kaynağında kayıtlı rakip yok" in rapor            # sentetik rakip sayıları 0 içerir
    assert rapor.count("[uydu](") == 40 + 20                        # 4 x 10 ilk 10 + 2 x 10 ayrışma
    assert "yaya akışı" in rapor.lower() and "ayrı raporda" in rapor
    # eski dosyaya yalnızca EK bloğu eklendi; alttaki metin aynı
    eski_md = (tmp_path / "reports" / "kapi5-ilk10-deneme.md").read_bytes().decode("utf-8")
    assert eski_md.startswith(k2.EK_BASLA)
    assert k2.ek_blogunu_cikar(eski_md) == "# Eski sürüm\n\neski içerik\n"
    # eski adlı PNG ya da md yazılmadı
    assert set(p.name for p in (tmp_path / "reports").iterdir()) - eski_png_adlari == {
        "kapi5-ilk10-deneme-2.md", "kapi5-ilk10-deneme-2.png", "kapi5-ayrisma-deneme-2.png"}
    # üzerine yazma yok
    with pytest.raises(SystemExit):
        k2.calistir("deneme", tmp_path)
    r2 = k2.calistir("deneme", tmp_path, yeniden=True)                  # yalnızca -2 çıktıları yenilenir
    assert r2["rapor"].read_text(encoding="utf-8") == rapor
    eski_md2 = (tmp_path / "reports" / "kapi5-ilk10-deneme.md").read_bytes().decode("utf-8")
    assert eski_md2 == eski_md and eski_md2.count(k2.EK_BASLA) == 1


def test_eksik_endeks_dosyasi_hata(tmp_path):
    (tmp_path / "features").mkdir()
    with pytest.raises(SystemExit):
        k2.tur_yollari_2("deneme", tmp_path)


def test_ilce_dagilimi_siralama():
    d = pd.DataFrame({"adm2_pcode": ["P2", "P1", "P1", "P3"]})
    il = {"P1": ("Alfa", "tam", 1.0), "P2": ("Beta", "tam", 1.0), "P3": ("Gama", "tam", 1.0)}
    assert k2.ilce_dagilimi(d, il) == "Alfa 2, Beta 1, Gama 1"
