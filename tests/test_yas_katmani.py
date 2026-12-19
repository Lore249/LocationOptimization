"""Yaş katmanı ölçümü (tools/yas_katmani.py): yüzdelik, 0 nüfus, 10 hücre sınırı, yarı eşitliği, 2,0 puan sınırı.
Tamamı uydurma veri; ağ yok; geçici dosyalar pytest tmp_path altında (yalnızca uydurma)."""
import json
import pathlib
import sys

import h3
import numpy as np
import pandas as pd
import pytest
import rasterio
from rasterio.transform import from_origin

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "tools"))
import yas_katmani as yk  # noqa: E402
import h3_indirge  # noqa: E402


def _ilce(kod, paylar, toplam=100.0):
    """Verilen pay (yüzde) listesinden hücre tablosu: toplam sabit, yas = pay*toplam/100."""
    return pd.DataFrame({"adm2_pcode": kod, "yas_2034": [p * toplam / 100.0 for p in paylar],
                         "toplam": toplam})


def _tablo(*parcalar):
    return pd.concat(parcalar, ignore_index=True)


def test_yuzdelik_ve_genislik_numpy_dogrusal():
    paylar = list(range(0, 21))          # 0..20; doğrusal aradeğerlemeyle p10 = 2, p90 = 18
    s = yk.olc(_tablo(_ilce("A", paylar)))
    r = s["ilceler"][0]
    assert r["hucre"] == 21
    assert r["p10"] == pytest.approx(2.0) and r["p90"] == pytest.approx(18.0)
    assert r["genislik_puan"] == pytest.approx(16.0) and r["dar"] is False
    assert s["karar"] == yk.KARAR_DEGISIYOR and (s["sayilan"], s["dar"]) == (1, 0)


def test_sifir_toplam_hucre_disarida_ve_sayilir():
    t = _tablo(_ilce("A", [20.0] * 10))
    sifir = pd.DataFrame({"adm2_pcode": ["A"] * 3, "yas_2034": [0.0, 5.0, 0.0], "toplam": [0.0, 0.0, -1.0]})
    s = yk.olc(_tablo(t, sifir))
    assert s["dislanan_sifir_toplam"] == 3
    assert s["kullanilan_hucre"] == 10
    assert s["ilceler"][0]["hucre"] == 10
    assert s["ilceler"][0]["p10"] == pytest.approx(20.0)      # sıfır toplamlı hücreler paya girmedi


def test_sifir_yas_ama_pozitif_toplam_hucre_paya_girer():
    t = _tablo(_ilce("A", [0.0] * 5 + [10.0] * 5))
    s = yk.olc(t)
    assert s["ilceler"][0]["p10"] == pytest.approx(0.0) and s["dislanan_sifir_toplam"] == 0


def test_on_hucre_siniri_dokuz_sayilmaz_on_sayilir():
    t = _tablo(_ilce("A", [20.0] * 10), _ilce("B", [20.0] * 9))
    s = yk.olc(t)
    assert [r["adm2_pcode"] for r in s["ilceler"]] == ["A"]
    assert s["sayilmayan"] == [{"adm2_pcode": "B", "hucre": 9}]
    assert s["sayilan"] == 1


def test_yok_sayilacak_ilce_hata():
    with pytest.raises(yk.YasHatasi):
        yk.olc(_tablo(_ilce("A", [20.0] * 9)))


def test_iki_puan_siniri_kesin_kucuktur():
    # genişlik tam 2,0 olamayacağı için p10/p90 ikili değerlerle elde edilir: 10 hücre 20, 10 hücre 22 -> p10=20, p90=22
    tam = _ilce("A", [20.0] * 10 + [22.0] * 10)
    s = yk.olc(tam)
    assert s["ilceler"][0]["genislik_puan"] == pytest.approx(2.0)
    assert s["ilceler"][0]["dar"] is False                      # 2,0 < 2,0 değil
    dar = yk.olc(_ilce("A", [20.0] * 10 + [21.99] * 10))
    assert dar["ilceler"][0]["dar"] is True
    assert yk.olc(tam, esik_puan=2.0001)["ilceler"][0]["dar"] is True


def test_en_az_yarisi_dar_esitlik_degismiyor():
    dar = lambda k: _ilce(k, [20.0] * 10)                                   # noqa: E731
    genis = lambda k: _ilce(k, list(range(0, 20)))                          # noqa: E731
    # 2 dar / 4 sayılan: tam yarı -> değişmiyor
    s = yk.olc(_tablo(dar("A"), dar("B"), genis("C"), genis("D")))
    assert (s["sayilan"], s["dar"], s["karar"]) == (4, 2, yk.KARAR_DEGISMIYOR)
    # 1 dar / 3 sayılan: yarıdan az -> değişiyor
    s = yk.olc(_tablo(dar("A"), genis("C"), genis("D")))
    assert (s["sayilan"], s["dar"], s["karar"]) == (3, 1, yk.KARAR_DEGISIYOR)
    # 2 dar / 3 sayılan -> değişmiyor
    s = yk.olc(_tablo(dar("A"), dar("B"), genis("C")))
    assert s["karar"] == yk.KARAR_DEGISMIYOR
    # sayılmayan ilçe (9 hücre) yarım hesabına girmez
    s = yk.olc(_tablo(dar("A"), genis("C"), _ilce("Z", [20.0] * 9)))
    assert (s["sayilan"], s["dar"], s["karar"]) == (2, 1, yk.KARAR_DEGISMIYOR)


def test_duyarlilik_kucuk_toplamli_hucreler_cikar():
    buyuk = _ilce("A", [20.0] * 10, toplam=100.0)
    kucuk = _ilce("A", [0.0, 50.0] * 5, toplam=10.0)      # toplam < 50, geniş pay dağılımı
    t = _tablo(buyuk, kucuk)
    assert yk.olc(t)["karar"] == yk.KARAR_DEGISIYOR       # 20 hücre, geniş
    d = yk.olc(t, min_toplam=50.0)
    assert d["kullanilan_hucre"] == 10 and d["karar"] == yk.KARAR_DEGISMIYOR


def test_pay_ozeti():
    o = yk.pay_ozeti(_tablo(_ilce("A", [10.0, 20.0, 30.0]), _ilce("B", [40.0])))
    assert o["hucre"] == 4 and o["min"] == pytest.approx(10.0) and o["maks"] == pytest.approx(40.0)


# ---- uçtan uca (küçük sahte raster; mevcut h3_indirge piksel-hücre kuralı) ----
BBOX = [29.000, 41.000, 29.100, 41.100]
N = 100


def _yaz(yol, f):
    veri = np.fromfunction(f, (N, N)).astype("float32")
    tr = from_origin(BBOX[0], BBOX[3], 0.001, 0.001)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(yol, "w", driver="GTiff", height=N, width=N, count=1, dtype="float32",
                       crs="EPSG:4326", transform=tr, nodata=-99999.0) as d:
        d.write(veri, 1)
    return veri


@pytest.fixture
def kok(tmp_path):
    cfg = {"deneme": {"ad": "Deneme", "adm1_pcode": "TUR999", "alan_turu": "dikdortgen", "bbox": BBOX,
                      "bbox_kaynagi": "test"}}
    (tmp_path / "cfg.json").write_text(json.dumps(cfg), encoding="utf-8")
    d = yk.ham_dizin(tmp_path)
    # toplam: T_F = 3, T_M = 2 her piksel; ilk satır (üst) sıfır; yas gruplarının her biri 1 -> pay = 6/5 değil:
    # yas toplamı 6 x 1 = 6 > 5 olamaz; yas gruplarına 0,5 ver -> 3,0 / 5,0 = %60
    _yaz(d / yk.ham_dosya_adi("T_F"), lambda i, j: np.where(i < 5, 0.0, 3.0))
    _yaz(d / yk.ham_dosya_adi("T_M"), lambda i, j: np.where(i < 5, 0.0, 2.0))
    for k in yk.YAS_KODLARI:
        _yaz(d / yk.ham_dosya_adi(k), lambda i, j: np.where(i < 5, 0.0, 0.5))
    # h3 tablosu ve aday kümesi
    nuf, _ = h3_indirge.nufus_hucre(_kirp_toplam(tmp_path), 9)
    h3t = pd.DataFrame({"h3": nuf.index, "nufus": nuf.to_numpy()})
    (tmp_path / "data/islenmis").mkdir(parents=True, exist_ok=True)
    h3t.to_parquet(tmp_path / "data/islenmis/h3_deneme.parquet", index=False)
    adaylar = h3t["h3"].tolist()
    lng = [h3.cell_to_latlng(h)[1] for h in adaylar]
    pc = ["D1" if x < 29.05 else "D2" for x in lng]
    (tmp_path / "features").mkdir(exist_ok=True)
    pd.DataFrame({"h3": adaylar, "adm2_pcode": pc}).to_parquet(
        tmp_path / "features/endeks_market_tek_deneme.parquet", index=False)
    return tmp_path


def _kirp_toplam(kok):
    """Mevcut nüfus rasteri yerine T_F + T_M'yi kırpıp toplayan geçici yardımcı (yalnızca test kurulumu)."""
    import nufus_cek
    d = yk.ham_dizin(kok)
    a = d / "tmp_tf.tif"
    b = d / "tmp_tm.tif"
    nufus_cek.kirp(d / yk.ham_dosya_adi("T_F"), a, BBOX)
    nufus_cek.kirp(d / yk.ham_dosya_adi("T_M"), b, BBOX)
    with rasterio.open(a) as ra, rasterio.open(b) as rb:
        prof = ra.profile
        veri = ra.read(1) + rb.read(1)
    c = d / "tmp_toplam.tif"
    with rasterio.open(c, "w", **prof) as w:
        w.write(veri, 1)
    return c


def test_uctan_uca_sabit_pay_dar_degismiyor(kok):
    o = yk.calistir("deneme", kok=kok, yapilandirma=kok / "cfg.json")
    assert o["karar"] == yk.KARAR_DEGISMIYOR
    assert o["sayilan_ilce"] == 2 and o["dar_ilce"] == 2
    for r in o["ilceler"]:
        assert r["p10"] == pytest.approx(60.0, abs=1e-4) and r["genislik_puan"] < 1e-4
    nk = o["nufus_karsilastirma"]
    assert abs(nk["aday_goreli_fark_yuzde"]) < 1e-6 and nk["fark_esigi_asildi"] is False
    # üst 5 satır (0,5 km civarı) sıfır nüfuslu: hücrelerin bir kısmı toplam 0 olarak dışarıda
    assert o["dislanan_toplam_sifir_hucre"] > 0
    assert o["aday_hucre_sayisi"] == o["kullanilan_hucre"] + o["dislanan_toplam_sifir_hucre"]
    # çıktılar: hücre kimliği yalnızca parquet'te; JSON'da yok
    js = (kok / "models/yas_katmani_deneme.json").read_text(encoding="utf-8")
    pq = pd.read_parquet(kok / "data/islenmis/yas_2034_deneme.parquet")
    assert not any(h in js for h in pq["h3"].head(50))
    assert len(pq) == o["aday_hucre_sayisi"] and pq["pay_yuzde"].dropna().between(0, 100).all()


def test_ciktilarin_ustune_yazmaz(kok):
    yk.calistir("deneme", kok=kok, yapilandirma=kok / "cfg.json")
    with pytest.raises(yk.YasHatasi):
        yk.calistir("deneme", kok=kok, yapilandirma=kok / "cfg.json")
    yk.calistir("deneme", kok=kok, yapilandirma=kok / "cfg.json", ustune_yaz=True)


def test_bilinmeyen_sehir_hata(kok):
    with pytest.raises(yk.YasHatasi):
        yk.calistir("yok", kok=kok, yapilandirma=kok / "cfg.json")
