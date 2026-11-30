"""rapor_sayi_kontrol testleri: sentetik kaynak dizini ve taslak kullanir."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import rapor_sayi_kontrol as rk  # noqa: E402


def kur(tmp_path, taslak_metni):
    (tmp_path / "reports").mkdir()
    (tmp_path / "features").mkdir()
    (tmp_path / "reports" / "ozet.md").write_text(
        "Spearman rho = 0.91423\nHucre sayisi 19405\nOran 0.178\nR2025A surumu V2.2 tarih 2026-11-18, H3 res 9\n",
        encoding="utf-8")
    (tmp_path / "features" / "tablo.csv").write_text(
        "h3,skor,n\na,0.5,-3.25\nb,12.0,7\n", encoding="utf-8")
    (tmp_path / "features" / "meta.json").write_text(
        json.dumps({"k": 42, "oran": 0.6667, "ic": {"x": [1.5, 2.5]}}), encoding="utf-8")
    taslak = tmp_path / "reports" / "rapor-taslak.md"
    taslak.write_text(taslak_metni, encoding="utf-8")
    return taslak


def calistir(tmp_path, taslak_metni):
    taslak = kur(tmp_path, taslak_metni)
    return rk.kontrol(taslak, [tmp_path / "reports", tmp_path / "features"])


def eslesmeyen_metinler(s):
    return [x["metin"] for x in s["eslesmeyen"]]


def test_dogru_sayilar_eslesir(tmp_path):
    s = calistir(tmp_path, "Hucre sayisi 19.405 ve rho 0,914. Skor 0.5, n=-3,25 ve 42.\n")
    assert s["eslesmeyen"] == []
    assert s["eslesen"] == s["toplam"] > 0


def test_bilerek_yanlis_sayi_yakalanir(tmp_path):
    s = calistir(tmp_path, "Hucre sayisi 19.405. Ortalama 777,77 ve 42.\n")
    assert eslesmeyen_metinler(s) == ["777,77"]
    assert s["eslesmeyen"][0]["satir"] == 1
    assert "Ortalama" in s["eslesmeyen"][0]["baglam"]


def test_ingilizce_ve_turkce_biclem(tmp_path):
    s = calistir(tmp_path, "19405 ve 19.405 ve 0.914 ve 0,914\n")
    assert s["eslesmeyen"] == []


def test_yuvarlama_kurali(tmp_path):
    # kaynak 0.91423: 0,914 eslesir; 0,92 eslesmez (kaynakta 0.914 var)
    s = calistir(tmp_path, "rho 0,914 ve rho 0,92\n")
    assert eslesmeyen_metinler(s) == ["0,92"]


def test_yuzde_iki_bicimde_aranir(tmp_path):
    # %17,8 -> 0.178 ; %50 -> 0.5 ; %66,67 -> 0.6667
    s = calistir(tmp_path, "Oran %17,8, %50 ve %66,67 ile %99,9\n")
    assert eslesmeyen_metinler(s) == ["%99,9"]


def test_tanimlayicilar_ayri_sinif(tmp_path):
    s = calistir(tmp_path, "Surum R2025A, V2.2, 2026-11-18, H3 res 9 kullanildi.\n")
    assert s["eslesmeyen"] == []
    assert s["sayisal_toplam"] == 0
    assert len(s["tanimlayici"]) == 4
    assert all(t["bulundu"] for t in s["tanimlayici"])


def test_tanimlayici_bulunamazsa_eslesmeyen(tmp_path):
    s = calistir(tmp_path, "Surum R2031Z ve tarih 2030-01-01.\n")
    assert set(eslesmeyen_metinler(s)) == {"R2031Z", "2030-01-01"}


def test_taslak_kendisi_kaynak_sayilmaz(tmp_path):
    # 31337 yalnizca taslakta var; kaynak sayilsaydi eslesirdi
    s = calistir(tmp_path, "Uydurma 31337 burada.\n")
    assert eslesmeyen_metinler(s) == ["31337"]


def test_liste_isareti_ve_baslik_numarasi_sayilmaz(tmp_path):
    s = calistir(tmp_path, "## 3. Yontem\n1. madde 42\n2) madde\n")
    assert s["eslesmeyen"] == []
    assert s["toplam"] == 1


def test_binlik_belirsizligi(tmp_path):
    # 1.5 -> ondalik 1.5 (kaynakta var); 19.405 binlik
    s = calistir(tmp_path, "1,5 ve 1.5 ve 19.405\n")
    assert s["eslesmeyen"] == []


def test_cikis_kodu_ve_json(tmp_path, capsys):
    taslak = kur(tmp_path, "Dogru 42. Yanlis 888.\n")
    jyol = tmp_path / "cikti.json"
    kod = rk.main(["--taslak", str(taslak), "--kaynak", str(tmp_path / "reports"),
                   "--kaynak", str(tmp_path / "features"), "--json", str(jyol)])
    assert kod == 1
    veri = json.loads(jyol.read_text(encoding="utf-8"))
    assert [x["metin"] for x in veri["eslesmeyen"]] == ["888"]
    assert "888" in capsys.readouterr().out
    taslak.write_text("Dogru 42.\n", encoding="utf-8")
    assert rk.main(["--taslak", str(taslak), "--kaynak", str(tmp_path / "reports"),
                    "--kaynak", str(tmp_path / "features")]) == 0


def test_taslak_degistirilmez(tmp_path):
    taslak = kur(tmp_path, "Yanlis 888.\n")
    once = taslak.read_bytes()
    rk.kontrol(taslak, [tmp_path / "reports"])
    assert taslak.read_bytes() == once
