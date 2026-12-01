import sys
import pathlib

import numpy as np
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from uzman_uyum import yz_oku, anahtar_oku, spearman_ci_p

YZ = """YZ uzman görüşü

| sıra | harf | tahmini semt | güven | gerekçe |
|---|---|---|---|---|
| 1 | B | x | orta | a |
| 2 | A | y | düşük | b |
| 3 | C | z | düşük | c |

## Tanımıyorum

- D: bilmiyorum
- E: bilmiyorum
"""

ANAHTAR = """# a
## indirim

| harf | h3 | lat | lng | katman | skor | aday evren sırası | B/P içi yüzdelik | sira_p5 | sira_p95 | p_ilk20 |
|---|---|---|---|---|---|---|---|---|---|---|
| A | h_a | 1 | 2 | orta | 0.5 | 10 | 0.1 | 1 | 2 | 0 |
| B | h_b | 1 | 2 | yüksek | 0.5 | 3 | - | 1 | 2 | 0 |

## mahalle_market

| harf | h3 | lat | lng | katman | skor | aday evren sırası | B/P içi yüzdelik | sira_p5 | sira_p95 | p_ilk20 |
|---|---|---|---|---|---|---|---|---|---|---|
| A | h_x | 1 | 2 | orta | 0.5 | 7 | 0.1 | 1 | 2 | 0 |
| B | h_y | 1 | 2 | yüksek | 0.5 | 2 | - | 1 | 2 | 0 |
"""


def test_yz_oku():
    sira, tan = yz_oku(YZ)
    assert sira == {"B": 1, "A": 2, "C": 3}
    assert tan == ["D", "E"]


def test_anahtar_oku_yalniz_bolum():
    d = anahtar_oku(ANAHTAR, "mahalle_market")
    assert d["A"] == {"h3": "h_x", "katman": "orta", "sira": 7}
    assert d["B"]["sira"] == 2 and len(d) == 2


def test_anahtar_bolum_yok():
    with pytest.raises(KeyError):
        anahtar_oku(ANAHTAR, "yok")


def test_spearman_ci_p_mukemmel_ve_sabit_tohum():
    x = np.arange(1, 21)
    r, lo, hi, p = spearman_ci_p(x, x, seed=1)
    assert r == pytest.approx(1.0) and lo <= r <= hi and p < 0.01
    a = spearman_ci_p(x, x[::-1] * 1.0, seed=1)
    b = spearman_ci_p(x, x[::-1] * 1.0, seed=1)
    assert a == b and a[0] == pytest.approx(-1.0)
