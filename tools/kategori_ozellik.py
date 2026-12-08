"""Kategori özellikleri (Faz 5, Adım 5.3a): profillerdeki "uretilecek" bileşenlerin taxonomy.primary kümeleri,
yürüme eşiği içi POI sayımı ve aday_f5 işareti. Saf fonksiyonlar; dosya/şehir yolları çalıştırıcıdadır.
Sayım kuş uçuşudur (yol ağı yok); eşik ve hız kalibre edilmedi."""
import json
import pathlib
import re
import warnings

import numpy as np
import pandas as pd

from izokron import yaricap_toplami

_KUME_LISTE = re.compile(r"taxonomy\.primary\s*∈\s*(\[[^\]]*\])")
_KUME_TEKIL = re.compile(r"taxonomy\.primary\s*=\s*([A-Za-z0-9_]+)")


class ProfilHatasi(ValueError):
    """Profil/bileşen tanımı ayrıştırılamadı veya sütun adı çakıştı."""


def kume_ayikla(tanim):
    """'taxonomy.primary ∈ [...]' veya 'taxonomy.primary = x' -> sıralı kategori demeti."""
    m = _KUME_LISTE.search(tanim)
    if m:
        try:
            ogeler = json.loads(m.group(1).replace("'", '"'))
        except ValueError as e:
            raise ProfilHatasi(f"küme listesi okunamadı: {tanim!r}") from e
        if not ogeler or not all(isinstance(o, str) for o in ogeler):
            raise ProfilHatasi(f"küme boş veya metin değil: {tanim!r}")
        return tuple(sorted(set(ogeler)))
    m = _KUME_TEKIL.search(tanim)
    if m:
        return (m.group(1),)
    raise ProfilHatasi(f"tanımda taxonomy.primary kümesi yok: {tanim!r}")


def profil_kumeleri(dizin):
    """dizin/*.json içindeki veri_durumu == 'uretilecek' bileşenler -> [{sutun, is_turu, bilesen, kume}]."""
    kayitlar, gorulen = [], set()
    for yol in sorted(pathlib.Path(dizin).glob("*.json")):
        p = json.loads(yol.read_text(encoding="utf-8"))
        for b in p["bilesenler"]:
            if b.get("veri_durumu") != "uretilecek":
                continue
            sutun = f"kat10_{p['is_turu']}_{b['ad']}"
            if sutun in gorulen:
                raise ProfilHatasi(f"sütun adı çakışıyor: {sutun}")
            gorulen.add(sutun)
            kayitlar.append({"sutun": sutun, "is_turu": p["is_turu"], "bilesen": b["ad"],
                             "kume": kume_ayikla(b["tanim"])})
    return kayitlar


def tekil_kumeler(kayitlar):
    """Aynı kategori kümesini bir kez saymak için: {kume(demet): [sütun, ...]}."""
    t = {}
    for r in kayitlar:
        t.setdefault(tuple(sorted(r["kume"])), []).append(r["sutun"])
    return t


def kategori_say(hedef_lat, hedef_lng, poi_lat, poi_lng, poi_kategori, kumeler, r_m):
    """Her küme için hedef başına r_m (dahil) içindeki POI sayısı. kumeler: {anahtar: kategori demeti}.
    POI verisinde hiç bulunmayan kategori için UserWarning verilir (sıfır sayılır)."""
    poi_lat = np.asarray(poi_lat, dtype=float)
    poi_lng = np.asarray(poi_lng, dtype=float)
    poi_kategori = np.asarray(poi_kategori)
    mevcut = set(np.unique(poi_kategori[~pd.isna(poi_kategori)]).tolist())
    sonuc = {}
    for anahtar, kume in kumeler.items():
        eksik = [k for k in kume if k not in mevcut]
        if eksik:
            warnings.warn(f"{anahtar}: POI verisinde bulunmayan kategori(ler): {', '.join(eksik)}", UserWarning)
        mask = np.isin(poi_kategori, list(kume))
        if not mask.any():
            sonuc[anahtar] = np.zeros(len(np.asarray(hedef_lat)), dtype="int64")
            continue
        sonuc[anahtar] = np.rint(yaricap_toplami(hedef_lat, hedef_lng, poi_lat[mask], poi_lng[mask],
                                                  np.ones(int(mask.sum())), r_m)).astype("int64")
    return sonuc


def aday_f5_isaretle(ilcesiz, nufus, poi_toplam):
    """aday_f5 = il içi (ilcesiz == False) ve (nufus > 0 veya poi_toplam > 0); NaN nüfus 0 sayılır."""
    il_ici = ~np.asarray(ilcesiz, dtype=bool)
    nuf = np.nan_to_num(np.asarray(nufus, dtype=float), nan=0.0) > 0
    poi = np.asarray(poi_toplam, dtype=float) > 0
    return il_ici & (nuf | poi)
