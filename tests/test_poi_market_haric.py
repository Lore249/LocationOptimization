import sys
import pathlib

import numpy as np
import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from poi_market_haric import cikarma_maskeleri, GIDA_KATEGORILERI
from poi_cek import MARKET_KATEGORILERI


def _df():
    return pd.DataFrame({
        "id": ["a", "b", "c", "d", "e", "f"],
        "tax": ["grocery_store", "grocery_store", "discount_store", "butcher_shop", "cafe", None],
    })


def test_maskeler_ayri_ve_dogru():
    d = _df()
    # a: market dosyasında; b: market kategorisinde ama dosyada yok; c: dosyada
    m_a, m_b, m_gida = cikarma_maskeleri(d["id"], d["tax"], {"a", "c"}, MARKET_KATEGORILERI)
    assert m_a.tolist() == [True, False, True, False, False, False]
    assert m_b.tolist() == [False, True, False, False, False, False]
    assert (m_a & m_b).sum() == 0
    # gıda maskesi (a)+(b)+gıda kategorileri; kafe ve None kalır
    assert m_gida.tolist() == [True, True, True, True, False, False]


def test_gida_listesi_market_kategorileriyle_cakismaz_ve_market_ici_var():
    assert "butcher_shop" in GIDA_KATEGORILERI
    assert not set(GIDA_KATEGORILERI) & set(MARKET_KATEGORILERI) - {"market"}
