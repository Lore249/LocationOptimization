"""Market noktaları hariç POI sayısı (vekil doğrulamada döngüselliği azaltmak için).
Market kategori listesi poi_cek.MARKET_KATEGORILERI'nden okunur (elle kopya yok)."""
import numpy as np
import pandas as pd

from poi_cek import MARKET_KATEGORILERI

# Market dışı gıda perakendesi (Faz 1'de market dışı bırakıldı, gıda satar). Görev dosyasındaki liste.
GIDA_KATEGORILERI = ["butcher_shop", "produce_store", "health_food_store", "organic_grocery_store",
                     "farmers_market", "warehouse_club_store", "wholesale_grocer", "market"]


def cikarma_maskeleri(ids, tax_primary, market_idleri, market_kategorileri=MARKET_KATEGORILERI,
                      gida_kategorileri=GIDA_KATEGORILERI):
    """Döner: (a, b, gida) boolean dizileri.
    a: id market dosyasında; b: market kategorisinde ama a değil; gida: a|b|gıda kategorisi."""
    ids = pd.Series(ids).reset_index(drop=True)
    tax = pd.Series(tax_primary).reset_index(drop=True)
    a = ids.isin(set(market_idleri)).to_numpy()
    kat = tax.isin(set(market_kategorileri)).to_numpy()
    b = kat & ~a
    gida = a | b | tax.isin(set(gida_kategorileri)).to_numpy()
    return a, b, gida
