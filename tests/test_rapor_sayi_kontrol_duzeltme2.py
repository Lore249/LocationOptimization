"""Duzeltme 2 testleri: dizin yorumunda haric/yasak listesi, acik hariç uyarisi, yasak dosya reddi."""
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


def taslak_yaz(kok, metin):
    return dosya(kok, "reports/rapor-taslak.md", metin)


def calis(kok, metin):
    return rk.kontrol(taslak_yaz(kok, metin), None, kok=kok)


def yok(s):
    return [x["metin"] for x in s["eslesmeyen"]]


def kod(kok, yorum_yolu):
    t = taslak_yaz(kok, f"## A\n<!-- kaynak: {yorum_yolu} -->\nDeger 4242.\n")
    return rk.main(["--taslak", str(t), "--kok", str(kok)])


def kur_reports(kok):
    dosya(kok, "reports/ozet.md", "111\n")
    dosya(kok, "reports/siralama_h3.csv", "x\n222\n")
    dosya(kok, "reports/degerlendirme-x.md", "333\n")
    dosya(kok, "reports/uzman-anahtar.md", "444\n")
    dosya(kok, "reports/hesaplama-rapor-araci.md", "555\n")
    dosya(kok, "reports/uzman-paketi/a.md", "666\n")


def test_dizin_yorumu_reports_haric_ve_yasak_listesini_uygular(tmp_path):
    kur_reports(tmp_path)
    s = calis(tmp_path, "## A\n<!-- kaynak: reports -->\n111 222 333 444 555 666\n")
    assert yok(s) == ["222", "333", "444", "555", "666"]
    assert s["uyarilar"] == [] or not any("açık hariç" in u for u in s["uyarilar"])


def test_dizin_yorumu_models_yasak_dosyalari_sessizce_disarida(tmp_path):
    for ad in ["uzman-anahtar", "uzman-secim", "uzman-sizinti", "uzman-duzeltme2-tani"]:
        dosya(tmp_path, f"models/{ad}.json", '{"v": 777}')
    dosya(tmp_path, "models/m.json", '{"v": 888}')
    s = calis(tmp_path, "## A\n<!-- kaynak: models -->\n777 888\n")
    assert yok(s) == ["777"]


def test_gitignore_yollari_dizin_acilirken_disarida(tmp_path):
    dosya(tmp_path, ".gitignore", "# yorum\nmodels/gizli.json\n*.gizli.md\ncache/\n")
    dosya(tmp_path, "models/gizli.json", '{"v": 11}')
    dosya(tmp_path, "models/a.gizli.md", "22\n")
    dosya(tmp_path, "models/cache/x.json", '{"v": 33}')
    dosya(tmp_path, "models/tamam.json", '{"v": 44}')
    s = calis(tmp_path, "## A\n<!-- kaynak: models -->\n11 22 33 44\n")
    assert yok(s) == ["11", "22", "33"]


@pytest.mark.parametrize("yol", [
    "models/uzman-anahtar.json", "models/uzman-secim.json", "models/uzman-sizinti.json",
    "models/uzman-duzeltme2-tani.json", "reports/uzman-anahtar.md",
    "data/firma/x.csv", "data/ham/y.csv", "data/firma", "models/gizli.json",
])
def test_yasak_dosya_acik_verilince_kod_3(tmp_path, yol):
    dosya(tmp_path, ".gitignore", "models/gizli.json\n")
    dosya(tmp_path, yol if "." in Path(yol).name else yol + "/z.csv", "4242\n")
    assert kod(tmp_path, yol) == 3


def test_firma_icerigi_okunmaz(tmp_path):
    dosya(tmp_path, "data/firma/x.csv", "4242\n")
    dosya(tmp_path, "data/ham/y.csv", "4242\n")
    dosya(tmp_path, "reports/ozet.md", "1\n")
    s = calis(tmp_path, "## A\n<!-- kaynak: data -->\n4242\n")
    assert yok(s) == ["4242"]


def test_acik_verilen_haric_dosya_kabul_ve_uyari(tmp_path):
    kur_reports(tmp_path)
    s = calis(tmp_path, "## A\n<!-- kaynak: reports/siralama_h3.csv -->\n222\n")
    assert yok(s) == []
    assert any("açık hariç dosya kullanıldı" in u and "siralama_h3.csv" in u for u in s["uyarilar"])
    s = calis(tmp_path, "## A\n<!-- kaynak: reports/hesaplama-rapor-araci.md; reports/degerlendirme-x.md -->\n555 333\n")
    assert yok(s) == []
    assert len([u for u in s["uyarilar"] if "açık hariç" in u]) == 2


def test_cli_kaynak_yasak_dizin_kod_3(tmp_path):
    t = taslak_yaz(tmp_path, "42\n")
    dosya(tmp_path, "data/firma/x.csv", "42\n")
    assert rk.main(["--taslak", str(t), "--kok", str(tmp_path), "--kaynak", str(tmp_path / "data" / "firma")]) == 3


def test_gercek_gitignore_ve_adlar():
    kok = rk.KOK
    for y in ["reports/uzman-anahtar.md", "models/uzman-secim.json", "models/uzman-sizinti.json",
              "models/uzman-duzeltme2-tani.json", "data/firma/a.csv", "data/ham/a.csv",
              "models/uzman-anahtar.json", "reports/uzman-secim-ozet.md"]:
        assert rk.yasak_mi(kok / y, kok), y
    for y in ["reports/hesaplama-huff.md", "features/a.csv", "models/skor.json"]:
        assert not rk.yasak_mi(kok / y, kok), y


def test_help_yasak_listesi(capsys):
    with pytest.raises(SystemExit):
        rk.main(["--help"])
    out = capsys.readouterr().out
    assert "uzman-secim" in out and "data/firma" in out and "data/ham" in out and ".gitignore" in out
    assert "hesaplama-rapor-araci.md" in out
