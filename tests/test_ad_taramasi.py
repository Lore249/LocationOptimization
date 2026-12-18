"""tools/ad_taramasi.py testleri (uydurma adlarla; gerçek işletme adı kullanılmaz)."""
import os
import subprocess
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import ad_taramasi as t  # noqa: E402


def test_zincir_adlari_serbest():
    assert t.zincir_mi("Şok")
    assert t.zincir_mi("Migros Türkiye")
    assert t.zincir_mi("A101")
    assert not t.zincir_mi("Örnek Kuruyemiş Kadıköy")


def test_ad_listesi_ayikla():
    tar, nz, nk, ns = t.ad_listesi_ayikla(["Şok", "Örnek Kuruyemiş", "Örnek Kuruyemiş", "abc", None, " ", "Uydurma Yazılım A.Ş."])
    assert tar == ["Uydurma Yazılım A.Ş.", "Örnek Kuruyemiş"]
    assert nz == 1 and nk == 1 and ns == 0


def _repo(tmp_path):
    def g(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    g("init", "-q")
    g("config", "user.email", "test@example.invalid")
    g("config", "user.name", "test")
    return g


def test_tara_bulur_ve_temiz_doner(tmp_path, monkeypatch):
    g = _repo(tmp_path)
    (tmp_path / "rapor.md").write_text("Satır 3: Örnek Kuruyemiş şüpheli.\n", encoding="utf-8")
    (tmp_path / "temiz.md").write_text("Market no 3 şüpheli.\n", encoding="utf-8")
    g("add", ".")
    g("commit", "-q", "-m", "x")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
    assert t.tara(["Örnek Kuruyemiş"], []) == {("Örnek Kuruyemiş", "rapor.md")}
    assert t.tara(["Örnek Kuruyemiş"], [rev]) == {("Örnek Kuruyemiş", f"{rev}:rapor.md")}
    assert t.tara(["Uydurma Pastanesi"], []) == set()
    assert t.tara([], []) == set()


def test_ad_kaynaklari_yalnizca_git_disi_adli_csv(tmp_path, monkeypatch):
    g = _repo(tmp_path)
    (tmp_path / ".gitignore").write_text("models/gizli*.csv\n", encoding="utf-8")
    (tmp_path / "models").mkdir()
    (tmp_path / "models" / "gizli_ornek.csv").write_text("no,ad\n1,Örnek Kuruyemiş\n", encoding="utf-8")
    (tmp_path / "models" / "gizli_sayi.csv").write_text("no,sayi\n1,5\n", encoding="utf-8")
    (tmp_path / "models" / "acik.csv").write_text("no,ad\n1,Başka Ad\n", encoding="utf-8")
    g("add", ".gitignore")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    assert t.ad_kaynaklari() == ["models/gizli_ornek.csv"]
    assert t.adlari_oku(t.ad_kaynaklari()) == ["Örnek Kuruyemiş"]


def test_kaynak_yoksa_taranamadi(tmp_path, monkeypatch, capsys):
    _repo(tmp_path)
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    assert t.main([]) == 2
    assert "TARANAMADI: kaynak yok" in capsys.readouterr().out


def test_kaynak_bossa_taranamadi(tmp_path, monkeypatch, capsys):
    g = _repo(tmp_path)
    (tmp_path / ".gitignore").write_text("models/gizli*.csv\n", encoding="utf-8")
    (tmp_path / "models").mkdir()
    # yalnızca başlık, ya da yalnızca zincir/kısa adlar: taranacak ad kalmaz
    (tmp_path / "models" / "gizli_bos.csv").write_text("no,ad\n", encoding="utf-8")
    (tmp_path / "models" / "gizli_zincir.csv").write_text("no,ad\n1,Şok\n2,abc\n", encoding="utf-8")
    g("add", ".gitignore")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    assert t.main([]) == 2
    cikti = capsys.readouterr().out
    assert "TARANAMADI: kaynak yok" in cikti and "TEMİZ" not in cikti


def test_main_temiz_ve_bulgu(tmp_path, monkeypatch, capsys):
    g = _repo(tmp_path)
    (tmp_path / ".gitignore").write_text("models/gizli*.csv\n", encoding="utf-8")
    (tmp_path / "models").mkdir()
    (tmp_path / "models" / "gizli_ornek.csv").write_text("no,ad\n1,Örnek Kuruyemiş\n", encoding="utf-8")
    (tmp_path / "temiz.md").write_text("Market no 1 şüpheli.\n", encoding="utf-8")
    g("add", ".")
    g("commit", "-q", "-m", "x")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    assert t.main([]) == 0
    assert "TEMİZ" in capsys.readouterr().out
    (tmp_path / "rapor.md").write_text("Örnek Kuruyemiş\n", encoding="utf-8")
    assert t.main([]) == 1  # izlenmeyen dosya
    assert "[çalışma ağacı] rapor.md" in capsys.readouterr().out
    g("add", "rapor.md")
    assert t.main([]) == 1
    assert "[index] rapor.md" in capsys.readouterr().out


@pytest.mark.parametrize("ad", ["İstanbul", "Istanbul", "istanbul", "ISTANBUL", "ıstanbul", " İSTANBUL ", "Sakarya", "SAKARYA", "Sakárya"])
def test_yalnizca_sehir_adi_atlanir(ad):
    assert t.sehir_adi_mi(ad)
    assert t.ad_listesi_ayikla([ad, "Örnek Kuruyemiş"]) == (["Örnek Kuruyemiş"], 0, 0, 1)


@pytest.mark.parametrize("ad", ["Örnek Market İstanbul", "İstanbul Örnek", "İstanbullu", "Sakarya Örnek Kafe", "İstanbul Sakarya", "Ankara", "Kadıköy"])
def test_sehir_adini_iceren_ad_taranir(ad):
    assert not t.sehir_adi_mi(ad)
    assert t.ad_listesi_ayikla([ad])[0] == [ad]


def test_atlanan_sehir_sayisi_ciktida(tmp_path, monkeypatch, capsys):
    g = _repo(tmp_path)
    (tmp_path / ".gitignore").write_text("models/gizli*.csv\n", encoding="utf-8")
    (tmp_path / "models").mkdir()
    csvy = tmp_path / "models" / "gizli_ornek.csv"
    csvy.write_text("no,ad\n1,Istanbul\n2,Örnek Kuruyemiş\n", encoding="utf-8")
    (tmp_path / "README.md").write_text("Istanbul projesi\n", encoding="utf-8")
    g("add", ".")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    assert t.main([]) == 0
    cikti = capsys.readouterr().out
    assert "yalnızca şehir adı (atlandı): 1" in cikti and "TEMİZ" in cikti
    # kaynakta yalnızca şehir adı kalırsa TEMİZ denmez
    csvy.write_text("no,ad\n1,Istanbul\n", encoding="utf-8")
    assert t.main([]) == 2
    assert "TEMİZ" not in capsys.readouterr().out


# --- karar 51: geçici ad listesi proje içi git dışı klasöre yazılır, sistem temp'ine değil ---

def _gecici_dosyalar():
    klasor = os.path.join(t.PROJE_KOKU, t.GECICI_GOREL)
    return set(os.listdir(klasor)) if os.path.isdir(klasor) else set()


def test_gecici_dosya_proje_icinde_olusur_ve_silinir():
    once = _gecici_dosyalar()
    with t.ad_listesi_dosyasi(["Örnek Kuruyemiş", "Uydurma Pastanesi"]) as yol:
        yol_tam = os.path.realpath(yol)
        klasor = os.path.realpath(os.path.join(t.PROJE_KOKU, t.GECICI_GOREL))
        assert os.path.dirname(yol_tam) == klasor
        assert os.path.commonpath([yol_tam, os.path.realpath(t.PROJE_KOKU)]) == os.path.realpath(t.PROJE_KOKU)
        assert os.path.isfile(yol)
        assert open(yol, encoding="utf-8").read() == "Örnek Kuruyemiş\nUydurma Pastanesi\n"
    assert not os.path.exists(yol)
    assert _gecici_dosyalar() == once


def test_gecici_dosya_hata_olsa_da_silinir():
    once = _gecici_dosyalar()
    yollar = []
    with pytest.raises(ValueError):
        with t.ad_listesi_dosyasi(["Örnek Kuruyemiş"]) as yol:
            yollar.append(yol)
            assert os.path.exists(yol)
            raise ValueError("deneme hatası")
    assert not os.path.exists(yollar[0])
    assert _gecici_dosyalar() == once


def test_tara_git_hatasinda_dosya_silinir(monkeypatch):
    once = _gecici_dosyalar()

    class R:
        returncode = 2
        stderr = "uydurma git hatası"
        stdout = ""
    monkeypatch.setattr(t, "_git", lambda *a, **k: R())
    with pytest.raises(RuntimeError):
        t.tara(["Örnek Kuruyemiş"], [])
    assert _gecici_dosyalar() == once


def test_sistem_tempdir_kullanilmaz(tmp_path, monkeypatch):
    # sistem temp klasörü yerine tuzak klasör: oraya hiçbir şey yazılmamalı
    tuzak = tmp_path / "sistem_temp"
    tuzak.mkdir()
    monkeypatch.setattr(tempfile, "tempdir", str(tuzak))
    with t.ad_listesi_dosyasi(["Örnek Kuruyemiş"]) as yol:
        assert not os.path.realpath(yol).startswith(os.path.realpath(tempfile.gettempdir()) + os.sep)
        assert os.listdir(tuzak) == []
    assert os.listdir(tuzak) == []


def test_tara_gecici_dosyayi_proje_iciden_kullanir(tmp_path, monkeypatch):
    g = _repo(tmp_path)
    (tmp_path / "rapor.md").write_text("Örnek Kuruyemiş\n", encoding="utf-8")
    g("add", ".")
    monkeypatch.setattr(t, "KOK", str(tmp_path))
    gorulen = []
    gercek_git = t._git

    def izle(*a, **k):
        if a and a[0] == "grep":
            gorulen.append(a[a.index("-f") + 1])
        return gercek_git(*a, **k)
    monkeypatch.setattr(t, "_git", izle)
    once = _gecici_dosyalar()
    assert t.tara(["Örnek Kuruyemiş"], []) == {("Örnek Kuruyemiş", "rapor.md")}
    klasor = os.path.realpath(os.path.join(t.PROJE_KOKU, t.GECICI_GOREL))
    assert len(gorulen) == 1 and os.path.dirname(os.path.realpath(gorulen[0])) == klasor
    assert _gecici_dosyalar() == once


def test_gecici_klasor_git_disi_degilse_durur(tmp_path, monkeypatch):
    _repo(tmp_path)  # .gitignore yok: gecici/ git dışı değil
    monkeypatch.setattr(t, "PROJE_KOKU", str(tmp_path))
    with pytest.raises(RuntimeError, match="git dışı"):
        with t.ad_listesi_dosyasi(["Örnek Kuruyemiş"]):
            pytest.fail("git dışı olmayan klasöre yazılmamalı")
    assert os.listdir(tmp_path / "gecici" / "ad_taramasi") == []


def test_gecici_klasor_yoksa_olusturulur_ve_cwd_bagimsiz(tmp_path, monkeypatch):
    _repo(tmp_path)
    (tmp_path / ".gitignore").write_text("gecici/\n", encoding="utf-8")
    monkeypatch.setattr(t, "PROJE_KOKU", str(tmp_path))
    baska = tmp_path / "baska_dizin"
    baska.mkdir()
    monkeypatch.chdir(baska)
    assert not (tmp_path / "gecici").exists()
    with t.ad_listesi_dosyasi(["Örnek Kuruyemiş"]) as yol:
        assert os.path.dirname(os.path.realpath(yol)) == os.path.realpath(tmp_path / "gecici" / "ad_taramasi")
    assert not os.path.exists(yol)
    assert not (baska / "gecici").exists()
