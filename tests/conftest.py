"""Ortak test ayarları (karar 57, 2026-12-22): testler ve denemeler gerçek kullanım kaydına (data/uygulama/kullanim/) yazmaz.
İleriye dönük test yalnızca gerçek kullanımı sayar.

- Her testte `sorgu.kullanim_yolu`, kök verilmediğinde pytest'in geçici (uydurma veri) klasörüne yönlendirilir; kök verilen çağrılar (uydurma kök) aynen çalışır.
- Test oturumu bitince gerçek kullanım klasöründe testten kaynaklanan yeni satır ya da dosya varsa oturum hata verir."""
import pathlib
import sys

import pytest

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))
GERCEK_KAYIT = KOK / "data" / "uygulama" / "kullanim"


def kayit_durumu():
    """Gerçek kullanım klasöründeki dosyalar ve satır sayıları (klasör yoksa boş sözlük)."""
    if not GERCEK_KAYIT.is_dir():
        return {}
    return {p.name: len(p.read_bytes().splitlines()) for p in sorted(GERCEK_KAYIT.iterdir()) if p.is_file()}


@pytest.fixture(scope="session", autouse=True)
def _gercek_kayit_degismemeli():
    once = kayit_durumu()
    yield
    assert kayit_durumu() == once, "test oturumu gerçek kullanım kaydına yazdı (data/uygulama/kullanim/); karar 57"


@pytest.fixture(autouse=True)
def _kullanim_kaydi_gecici_klasore(monkeypatch, tmp_path_factory):
    from app import sorgu
    gercek = sorgu.kullanim_yolu
    gecici = tmp_path_factory.mktemp("kullanim")

    def yonlendir(kok=None):
        return gecici if kok is None else gercek(kok)
    monkeypatch.setattr(sorgu, "kullanim_yolu", yonlendir)


@pytest.fixture
def gizlemeyi_kapat(monkeypatch):
    """Karar 64, 65: gizli sonucun altındaki metin ve sıra denetimleri sürsün diye gizleme kuralını yalnızca test içinde devre dışı bırakan
    çağrılabilir döner. Uygulama kodunda böyle bir parametre yoktur."""
    from app import sorgu
    return lambda: monkeypatch.setattr(sorgu, "sonuc_kurali", lambda *a, **k: None)
