"""Aday hücreye aynı formatta yeni mağaza: beklenen Huff çekimi (nüfus birimi) ve payı (oran).
Yöntem: her talep hücresinde {d_max içindeki mevcut mağazalar + aday} üzerinde huff_olasiliklari.
Ciro/satış değildir. alfa, d_max, d_min, çekicilik varsayılandır (kalibre edilmedi)."""
import numpy as np
from sklearn.neighbors import BallTree

from huff import huff_olasiliklari
from mesafe import YARICAP_M


def aday_huff(talep_lat, talep_lng, talep_nufus, aday_lat, aday_lng, rakip_lat, rakip_lng,
              alfa=1.8, d_max=1500.0, d_min=50.0, cekicilik=1.0):
    """Döner dict: beklenen_cekim (nüfus), beklenen_pay (oran; d_max içinde talep yoksa 0),
    rakip_sayisi (aday merkezinden d_max içindeki rakip), maks_satir_sapma (max |satır toplamı - 1|)."""
    talep_nufus = np.asarray(talep_nufus, dtype=float)
    n_aday = len(aday_lat)
    rad = lambda la, ln: np.radians(np.column_stack([la, ln]))
    t_rad, a_rad = rad(talep_lat, talep_lng), rad(aday_lat, aday_lng)
    r = d_max / YARICAP_M
    aday_agac = BallTree(a_rad, metric="haversine")
    if len(rakip_lat):
        r_rad = rad(rakip_lat, rakip_lng)
        rakip_agac = BallTree(r_rad, metric="haversine")
        t_rakip, t_rakip_d = rakip_agac.query_radius(t_rad, r, return_distance=True)
        rakip_sayisi = rakip_agac.query_radius(a_rad, r, count_only=True)
    else:
        t_rakip = [np.array([], dtype=int)] * len(t_rad)
        t_rakip_d = [np.array([])] * len(t_rad)
        rakip_sayisi = np.zeros(n_aday, dtype=int)
    t_aday, t_aday_d = aday_agac.query_radius(t_rad, r, return_distance=True)

    cekim = np.zeros(n_aday)
    toplam_talep = np.zeros(n_aday)
    sapma = 0.0
    for j in range(len(t_rad)):
        c = t_aday[j]
        if len(c) == 0:
            continue
        dr = np.maximum(t_rakip_d[j] * YARICAP_M, d_min)
        da = np.maximum(t_aday_d[j] * YARICAP_M, d_min)
        mesafe = np.empty((len(c), 1 + len(dr)))
        mesafe[:, 0] = da
        mesafe[:, 1:] = dr[None, :]
        w = np.full(1 + len(dr), float(cekicilik))
        p = huff_olasiliklari(w, mesafe, alfa)
        sapma = max(sapma, float(np.abs(p.sum(axis=1) - 1.0).max()))
        cekim[c] += talep_nufus[j] * p[:, 0]
        toplam_talep[c] += talep_nufus[j]
    pay = np.divide(cekim, toplam_talep, out=np.zeros(n_aday), where=toplam_talep > 0)
    return {"beklenen_cekim": cekim, "beklenen_pay": pay,
            "rakip_sayisi": np.asarray(rakip_sayisi), "maks_satir_sapma": sapma}
