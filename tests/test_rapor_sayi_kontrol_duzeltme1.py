"""Duzeltme 1 testleri: bolum bazli kaynak, hariclik, Turkce kesin bicim, tam esleme,
tanimlayici kelime siniri, belirsiz sinifi, saglamlik, gercekci buyuk CSV."""
import json
import random
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import rapor_sayi_kontrol as rk  # noqa: E402


def dosya(kok, yol, metin):
    p = kok / yol
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(metin, encoding="utf-8")
    return p


def calis(kok, taslak_metni, kaynaklar=None):
    t = dosya(kok, "reports/rapor-taslak.md", taslak_metni)
    return rk.kontrol(t, kaynaklar, kok=kok)


def yok(s):
    return [x["metin"] for x in s["eslesmeyen"]]


def belirsiz(s):
    return [x["metin"] for x in s["belirsiz"]]


# ---------- gercekci buyuk CSV ----------

@pytest.fixture
def buyuk(tmp_path):
    rnd = random.Random(7)
    satirlar = ["h3,skor"] + [f"h{i},{rnd.random():.5f}" for i in range(6000)]
    dosya(tmp_path, "reports/siralama_h3.csv", "\n".join(satirlar) + "\n")
    dosya(tmp_path, "reports/ozet.md", "rho = 0.5 ve n = 42\n")
    ilk = satirlar[1].split(",")[1]
    uydurma = f"{float(ilk):.3f}".replace(".", ",")
    return tmp_path, uydurma


def test_varsayilan_haric_listesi_buyuk_csv_maskelemez(buyuk):
    kok, uydurma = buyuk
    s = calis(kok, f"## Sonuc\nDeger {uydurma} burada.\n")
    assert yok(s) == [uydurma]
    assert any("kaynaksiz" in u.lower() or "kaynaksız" in u.lower() for u in s["uyarilar"])


def test_acik_yorumla_buyuk_csv_eslesir_ama_baska_dosya_maskelemez(buyuk):
    kok, uydurma = buyuk
    s = calis(kok, f"## A\n<!-- kaynak: reports/siralama_h3.csv -->\nDeger {uydurma}.\n")
    assert yok(s) == []
    assert s["eslesenler"][0]["dosya"].endswith("siralama_h3.csv")
    # ayni sayi, bolum yalniz ozet.md'ye bagli: yakalanir
    s2 = calis(kok, f"## A\n<!-- kaynak: reports/ozet.md -->\nDeger {uydurma}.\n")
    assert yok(s2) == [uydurma]


def test_bolum_kapsami_alt_baslik_miras_ve_sonraki_bolum(tmp_path):
    dosya(tmp_path, "reports/a.md", "deger 111\n")
    dosya(tmp_path, "reports/b.md", "deger 222\n")
    taslak = ("## A\n<!-- kaynak: reports/a.md -->\n111 ve 222\n### Alt\n111 ve 222\n"
              "## B\n<!-- kaynak: reports/b.md; reports/a.md -->\n222 ve 111\n## C\n222\n")
    s = calis(tmp_path, taslak)
    # A ve Alt: 222 yok (2 kez); B: ikisi de var; C: kaynaksiz, varsayilan kume (a.md+b.md) -> 222 var
    assert [(x["satir"], x["metin"]) for x in s["eslesmeyen"]] == [(3, "222"), (5, "222")]
    assert any("C" in u for u in s["uyarilar"])
    assert not any("## A" in u or "'A'" in u for u in s["uyarilar"])


def test_json_eslesen_dosya(tmp_path):
    dosya(tmp_path, "reports/a.md", "42\n")
    dosya(tmp_path, "features/b.csv", "x\n42\n")
    s = calis(tmp_path, "Deger 42.\n")
    e = s["eslesenler"][0]
    assert e["dosya_sayisi"] == 2
    assert e["dosya"].endswith((".md", ".csv"))


def test_kaynak_yolu_yoksa_hata_kodu_3(tmp_path, capsys):
    t = dosya(tmp_path, "reports/rapor-taslak.md", "## A\n<!-- kaynak: reports/yok.md -->\n42\n")
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path)]) == 3


def test_uzman_anahtar_her_durumda_reddedilir(tmp_path):
    dosya(tmp_path, "reports/uzman-anahtar.md", "42\n")
    t = dosya(tmp_path, "reports/rapor-taslak.md", "## A\n<!-- kaynak: reports/uzman-anahtar.md -->\n42\n")
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path)]) == 3
    # varsayilan kumede de yok
    t.write_text("42\n", encoding="utf-8")
    s = rk.kontrol(t, None, kok=tmp_path)
    assert yok(s) == ["42"]


def test_haric_listesi_varsayilan_kume(tmp_path):
    for y in ["reports/degerlendirme-x.md", "reports/uzman-paketi/a/b.md", "reports/uzman-anahtar.md",
              "reports/siralama_h3.csv"]:
        dosya(tmp_path, y, "5555\n")
    dosya(tmp_path, "reports/iyi.md", "6666\n")
    s = calis(tmp_path, "5555 ve 6666\n")
    assert yok(s) == ["5555"]
    assert s["kaynak_dosya_sayisi"] == 1


# ---------- Turkce kesin bicim, tam esleme ----------

def test_binlik_kesin_1_234_ile_1_2341(tmp_path):
    dosya(tmp_path, "reports/a.md", "x 1.2341 ve 19.4049\n")
    s = calis(tmp_path, "Hucre 1.234 ve 19.405.\n")
    assert yok(s) == ["1.234", "19.405"]


def test_binlik_dogru_ve_ingilizce_ondalik_uyarisi(tmp_path):
    dosya(tmp_path, "reports/a.md", "19405 ve 0.914\n")
    s = calis(tmp_path, "Hucre 19.405 ve rho 0.914 ve 0,914.\n")
    assert yok(s) == []
    assert [u["metin"] for u in s["bicim_uyarisi"]] == ["0.914"]


def test_tamsayi_tam_esleme(tmp_path):
    dosya(tmp_path, "reports/a.md", "87.6 ve 0.73 ve 4.25 ve 12\n")
    s = calis(tmp_path, "88, 1, 4 ve 12 ve 0,73\n")
    assert yok(s) == ["88", "1", "4"]


# ---------- tanimlayici kelime siniri ----------

def test_tanimlayici_kelime_siniri(tmp_path):
    dosya(tmp_path, "reports/a.md", "H3 res 10 ve v20 ve R2025A\n")
    s = calis(tmp_path, "H3 res 1, v2, H3 res 10, v20, R2025A\n")
    assert set(yok(s)) == {"H3 res 1", "v2"}


def test_turkce_harf_kelime_sinirinda(tmp_path):
    dosya(tmp_path, "reports/a.md", "gece İ2025 x\n")
    s = calis(tmp_path, "Ek R2025A.\n")
    assert yok(s) == ["R2025A"]


# ---------- belirsiz sinif ve kapanis ----------

def test_belirsiz_ornekleri(tmp_path):
    dosya(tmp_path, "reports/a.md", "0.914 ve 1\n")
    s = calis(tmp_path, "ışık2 ve AUC0,914 ve 12abc ve x\n")
    assert set(belirsiz(s)) >= {"ışık2", "AUC0,914", "12abc"}
    assert s["kapanis"]["tutarli"] is True


def test_belirsiz_ayirici_bicimleri(tmp_path):
    dosya(tmp_path, "reports/a.md", "1\n")
    s = calis(tmp_path, "1,234,567 ve 1.234,5 ve 1.2.3\n")
    assert "1,234,567" in belirsiz(s) and "1.2.3" in belirsiz(s)
    assert "1.234,5" not in belirsiz(s)  # gecerli Turkce: binlik nokta + ondalik virgul


def test_sayim_kapanisi(tmp_path):
    dosya(tmp_path, "reports/a.md", "42 0.5 R2025A\n")
    taslak = ("# Baslik 7\n## 3. Yontem\n1. madde 42\n2) 0,5 ve %17,8 ve -3,25\nhttps://x.org/a/123/456\n"
              "<!-- kaynak: reports/a.md -->\nR2025A, 2026-11-18, H3 res 9, ışık2, AUC0,914, 12abc, 1,234,567, 5e\n"
              "oran%17,8 ve 2020-2025 ve v20\n")
    t = dosya(tmp_path, "reports/rapor-taslak.md", taslak)
    s = rk.kontrol(t, None, kok=tmp_path)
    toplam = len(re.findall(r"\d+", taslak))
    k = s["kapanis"]
    assert k["rakam_dizisi_toplam"] == toplam
    assert (k["sayisal"] + k["tanimlayici"] + k["belirsiz"] + k["atlanan"]) == toplam
    assert k["tutarli"] is True


# ---------- saglamlik ----------

def test_cokme_yok_buyuk_ussu(tmp_path):
    dosya(tmp_path, "features/k.json", json.dumps({"a": "x"}).replace('"x"', "9e6820") + "\n")
    dosya(tmp_path, "features/k.csv", "a\n1e999999\n42\n")
    s = calis(tmp_path, "Deger 42 ve 43.\n")
    assert yok(s) == ["43"]
    assert s["atlanan_kaynak_deger"] >= 1


def test_cikis_kodlari(tmp_path):
    dosya(tmp_path, "reports/a.md", "42\n")
    t = dosya(tmp_path, "reports/rapor-taslak.md", "42\n")
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path)]) == 0
    t.write_text("43\n", encoding="utf-8")
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path)]) == 1
    assert rk.main(["--taslak", str(tmp_path / "yok.md"), "--kok", str(tmp_path)]) == 2
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path), "--kaynak", str(tmp_path / "yokdizin")]) == 3
    assert rk.main(["--bilinmeyen-arguman"]) == 3


def test_help_haric_listesini_yazar(capsys):
    with pytest.raises(SystemExit) as e:
        rk.main(["--help"])
    assert e.value.code == 0
    out = capsys.readouterr().out
    assert "siralama_h3.csv" in out and "uzman-anahtar.md" in out and "kaynak:" in out
