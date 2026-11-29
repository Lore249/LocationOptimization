import sys
import pathlib

import h3
import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from harita import hucre_haritasi, vurgulu_harita, cok_panel_yakin, kenar_secimi


def _hucreler(n=7):
    c = h3.latlng_to_cell(41.0, 29.0, 9)
    return list(h3.grid_disk(c, 1))[:n]


def test_dosya_olusur_ve_bos_degil(tmp_path):
    hs = _hucreler()
    yol = tmp_path / "a.png"
    hucre_haritasi(hs, np.arange(len(hs), dtype=float), yol, "deneme")
    assert yol.exists() and yol.stat().st_size > 1000
    assert yol.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_etiketli_ve_kategorik(tmp_path):
    hs = _hucreler()
    yol = tmp_path / "b.png"
    hucre_haritasi(hs, ["a", "b", "a", "c", "b", "a", "c"], yol, "kat",
                   etiketler=list("ABCDEFG"), kategorik=True)
    assert yol.stat().st_size > 1000


def test_nan_deger_cizilir(tmp_path):
    hs = _hucreler()
    v = np.arange(len(hs), dtype=float)
    v[0] = np.nan
    yol = tmp_path / "c.png"
    hucre_haritasi(hs, v, yol, "nan")
    assert yol.stat().st_size > 1000


def test_uzunluk_uyumsuz_hata(tmp_path):
    with pytest.raises(ValueError):
        hucre_haritasi(_hucreler(), [1.0, 2.0], tmp_path / "d.png", "x")
    with pytest.raises(ValueError):
        hucre_haritasi(_hucreler(), np.arange(7.0), tmp_path / "e.png", "x", etiketler=["A"])


def _alan(n_halka=3):
    c = h3.latlng_to_cell(41.0, 29.0, 9)
    hs = sorted(h3.grid_disk(c, n_halka))
    return hs, np.linspace(0.0, 100.0, len(hs))


def test_kenar_secimi_buyuk_sayida_sifir():
    assert kenar_secimi(2001, None) == 0
    assert kenar_secimi(40000, None) == 0
    assert kenar_secimi(2000, None) == 0.2   # mevcut davranış
    assert kenar_secimi(10, None) == 0.2
    assert kenar_secimi(40000, 0.5) == 0.5   # açık değer korunur


def test_hucre_haritasi_kenar_donusu_ve_yeni_parametreler(tmp_path):
    hs, v = _alan(3)
    kw = hucre_haritasi(hs, v, tmp_path / "k.png", "k", kenar_kalinligi=0.0, eksen_gizle=True)
    assert kw["kenar"] == 0.0 and (tmp_path / "k.png").stat().st_size > 1000
    # otomatik: küçük sayıda 0.2
    assert hucre_haritasi(hs, v, tmp_path / "k2.png", "k")["kenar"] == 0.2


def test_kapsam_penceresi(tmp_path):
    import matplotlib.pyplot as plt
    hs, v = _alan(5)
    kap = (28.995, 40.995, 29.005, 41.005)
    hucre_haritasi(hs, v, tmp_path / "w.png", "w", kapsam=kap, eksen_gizle=True)
    assert (tmp_path / "w.png").stat().st_size > 1000
    from harita import _pencere_ayarla
    fig, ax = plt.subplots()
    _pencere_ayarla(ax, kap)
    assert ax.get_xlim() == pytest.approx((kap[0], kap[2]))
    assert ax.get_ylim() == pytest.approx((kap[1], kap[3]))
    plt.close(fig)


def test_vurgulu_harita(tmp_path):
    hs, v = _alan(3)
    yol = tmp_path / "v.png"
    vurgulu_harita(hs, v, hs[:3], ["A", "B", "C"], yol, "vurgu")
    assert yol.stat().st_size > 1000
    yol2 = tmp_path / "v2.png"
    vurgulu_harita(hs, v, _merkez_yakin(2), ["1", "2"], yol2, "vurgu", kapsam=(28.99, 40.99, 29.01, 41.01))
    assert yol2.stat().st_size > 1000
    with pytest.raises(ValueError):
        vurgulu_harita(hs, v, hs[:3], ["A"], tmp_path / "x.png", "x")


def test_cok_panel_yakin(tmp_path):
    hs, v = _alan(6)
    yol = tmp_path / "p.png"
    cok_panel_yakin(hs, v, hs[:7], list("ABCDEFG"), yol, yaricap_m=500, sutun=3)
    assert yol.exists() and yol.stat().st_size > 1000
    assert yol.read_bytes()[1:4] == b"PNG"  # PNG imzası (ilk bayt 0x89)
    with pytest.raises(ValueError):
        cok_panel_yakin(hs, v, hs[:2], ["A"], tmp_path / "y.png")
    with pytest.raises(ValueError):
        cok_panel_yakin(hs, v, [], [], tmp_path / "z.png")


def test_pencere_yaricap_derece():
    from harita import pencere_m
    b, g, d, k = pencere_m(41.0, 29.0, 2000.0)
    assert k - g == pytest.approx(2 * 2000 / 111320, rel=1e-6)
    assert d - b == pytest.approx(2 * 2000 / (111320 * np.cos(np.radians(41.0))), rel=1e-6)


# --- Düzeltme 1: pencere dışı vurgu/etiket, lejant ---
def _yakala(monkeypatch):
    """_kaydet'i sarmalayıp çizilen Figure nesnesini yakalar (şekil kapatıldıktan sonra da okunur)."""
    import harita
    kayit = {}
    orijinal = harita._kaydet

    def sarmal(fig, yol):
        kayit["fig"] = fig
        orijinal(fig, yol)
    monkeypatch.setattr(harita, "_kaydet", sarmal)
    return kayit


def _png_boyut(yol):
    import matplotlib.image as mi
    a = mi.imread(str(yol))
    return a.shape[1], a.shape[0]   # genişlik, yükseklik (piksel)


def _merkez_yakin(n=2):
    c = h3.latlng_to_cell(41.0, 29.0, 9)
    return [c] + [x for x in h3.grid_ring(c, 1)][: n - 1]


def _uzak_vurgu():
    # pencere (29.000 civarı) içinde 2 hücre + çok uzakta (yaklaşık 20 km) 1 hücre
    ic = _merkez_yakin(2)
    uzak = h3.latlng_to_cell(41.2, 29.3, 9)
    return ic + [uzak]


def _metin_pencerede(ax):
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    for t in ax.texts:
        x, y = t.get_position()
        assert min(x0, x1) <= x <= max(x0, x1) and min(y0, y1) <= y <= max(y0, y1)
        assert t.get_clip_on()


def test_vurgulu_pencere_disi_uyari_ve_donus(tmp_path, monkeypatch):
    hs, v = _alan(5)
    vg = _uzak_vurgu()
    kap = (28.99, 40.99, 29.01, 41.01)
    kayit = _yakala(monkeypatch)
    with pytest.warns(UserWarning, match="C"):
        o = vurgulu_harita(hs, v, vg, ["A", "B", "C"], tmp_path / "w.png", "w", kapsam=kap)
    assert o["disarida_kalan"] == ["C"] and o["cizilen"] == ["A", "B"]
    # (c) çizilen tüm metinler pencere içinde
    ax = kayit["fig"].axes[0]
    assert len(ax.texts) == 2
    _metin_pencerede(ax)
    # (a) PNG boyutu taşmayla büyümez: tamamen pencere içindeki çağrıyla aynı boyut
    w1, h1 = _png_boyut(tmp_path / "w.png")
    vurgulu_harita(hs, v, vg[:2], ["A", "B"], tmp_path / "w2.png", "w", kapsam=kap)
    w2, h2 = _png_boyut(tmp_path / "w2.png")
    assert (w1, h1) == (w2, h2)
    assert w1 < 2000 and h1 < 2000   # eski hata: 4104 x 1204


def test_vurgulu_pencere_ici_uyari_yok(tmp_path):
    import warnings
    hs, v = _alan(5)
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        o = vurgulu_harita(hs, v, _merkez_yakin(2), ["A", "B"], tmp_path / "u.png", "u", kapsam=(28.99, 40.99, 29.01, 41.01))
    assert o["disarida_kalan"] == []


def test_hucre_haritasi_etiketler_pencere_icinde(tmp_path, monkeypatch):
    hs, v = _alan(8)
    kap = (28.998, 40.998, 29.002, 41.002)
    et = [f"e{i}" for i in range(len(hs))]
    kayit = _yakala(monkeypatch)
    o = hucre_haritasi(hs, v, tmp_path / "h.png", "h", etiketler=et, kapsam=kap, eksen_gizle=True)
    ax = kayit["fig"].axes[0]
    assert 0 < len(ax.texts) < len(hs)
    _metin_pencerede(ax)
    # (b) dışarıda kalan etiketler bildiriliyor ve çizilenlerle birlikte tümünü kapsıyor
    assert len(o["disarida_kalan"]) == len(hs) - len(ax.texts)
    assert not set(o["disarida_kalan"]) & {t.get_text() for t in ax.texts}
    # (a) boyut pencere dışı etiketlerle büyümez (tam kapsam çağrısıyla aynı figür boyutu sınırı)
    w, h = _png_boyut(tmp_path / "h.png")
    assert w < 2000 and h < 2000


def test_gri_arka_plan_renk_cubugu_ve_etiket(tmp_path, monkeypatch):
    hs, v = _alan(3)
    kayit = _yakala(monkeypatch)
    vurgulu_harita(hs, v, hs[:2], ["A", "B"], tmp_path / "g.png", "g")
    etiketler = [a.get_ylabel() for a in kayit["fig"].axes]
    assert "nüfus (10 dk yürüme)" in etiketler
    kayit2 = _yakala(monkeypatch)
    vurgulu_harita(hs, v, hs[:2], ["A", "B"], tmp_path / "g2.png", "g", arka_etiket="özel")
    assert "özel" in [a.get_ylabel() for a in kayit2["fig"].axes]


def test_cok_panel_ortak_renk_cubugu(tmp_path, monkeypatch):
    hs, v = _alan(5)
    kayit = _yakala(monkeypatch)
    o = cok_panel_yakin(hs, v, hs[:4], list("ABCD"), tmp_path / "c.png", yaricap_m=400, sutun=2)
    assert o["panel"] == 4
    fig = kayit["fig"]
    assert "nüfus (10 dk yürüme)" in [a.get_ylabel() for a in fig.axes]
    basliklar = [a.get_title() for a in fig.axes if a.get_title()]
    assert basliklar == list("ABCD")   # başlık yalnızca etiket
