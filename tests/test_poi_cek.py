import pathlib
import sys

import pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "tools"))
from poi_cek import BILINMIYOR, format_etiketi, market_sureci, zincir_etiketi, zincir_ve_kaynak, magaza_disi_mi, nokta_turu, siyasi_mi, siyasi_maske, places_suz, siyasi_ad_mi


def kayit(i, ad, tax, brand=None, durum=None):
    return {"id": i, "names": {"primary": ad}, "brand": brand, "basic_category": "x",
            "taxonomy": {"primary": tax}, "operating_status": durum, "confidence": 0.9}


def brand(ad=None, wd=None):
    return {"wikidata": wd, "names": {"primary": ad} if ad else None}


def ornek():
    return pd.DataFrame([
        kayit("1", "A101 Kadıköy", "grocery_store", brand("A101", "Q6034496")),
        kayit("2", "BİM Üsküdar", "grocery_store", None),  # isimde BİM var, brand yok
        kayit("3", "Bir Şok", "discount_store", brand("Şok Marketler")),
        kayit("4", "Köşe Bakkal", "convenience_store", brand("Bilinmeyen Zincir")),
        kayit("5", "Kapanmış Market", "grocery_store", None, "permanently_closed"),
        kayit("6", "Geçici Kapalı", "grocery_store", None, "temporarily_closed"),
        kayit("7", "Kafe", "cafe", brand("A101")),  # market değil
        kayit("8", "Büyük", "superstore", brand("Migros", None)),
        kayit("9", "Boş brand", "grocery_store", {}),
    ])


def test_market_suzgeci_ve_kapali_cikarma():
    m, o = market_sureci(ornek())
    assert set(m["id"]) == {"1", "2", "3", "4", "6", "8", "9"}
    assert o["kapali_diye_cikarilan"] == 1
    assert o["toplam_poi"] == 9 and o["market_poi"] == 7


def test_zincir_brand_varsa():
    assert zincir_etiketi(brand("A101")) == "A101"
    assert zincir_etiketi(brand("Şok Marketler")) == "ŞOK"
    assert zincir_etiketi(brand(None, "Q1754510")) == "Migros"
    assert zincir_etiketi(brand("BİM")) == "BİM"


def test_isimde_bim_brand_yok_isim_kurali():
    m, _ = market_sureci(ornek())
    r = m.set_index("id").loc["2"]
    assert r["zincir"] == "BİM" and r["zincir_kaynak"] == "isim_kurali"


def test_brand_yok_veya_tabloda_yok():
    assert zincir_etiketi(None) == BILINMIYOR
    assert zincir_etiketi({}) == BILINMIYOR
    assert zincir_etiketi(brand("Bilinmeyen Zincir")) == BILINMIYOR


def test_format_yalniz_kategoriden():
    assert format_etiketi("discount_store") == "indirim"
    assert format_etiketi("supermarket") == "süpermarket"
    assert format_etiketi("superstore") == "süpermarket"
    assert format_etiketi("convenience_store") == "mahalle market"
    assert format_etiketi("grocery_store") == "mahalle market"
    assert format_etiketi("cafe") == BILINMIYOR
    assert format_etiketi(None) == BILINMIYOR
    m, _ = market_sureci(ornek())
    f = m.set_index("id")["format"]
    assert f["3"] == "indirim" and f["1"] == "mahalle market"


def test_ozet_oranlari():
    m, o = market_sureci(ornek())
    assert o["zincir_bilinmiyor_oran"] == (m["zincir"] == BILINMIYOR).mean()
    assert sum(o["zincir_sayim"].values()) == o["market_poi"]


def test_bim_ve_metro_turkiye_brand_esleme():
    assert zincir_etiketi(brand("BİM Türkiye")) == "BİM"
    assert zincir_etiketi(brand("Metro Türkiye")) == "Metro"
    assert zincir_etiketi(brand("Metro Market")) == "Metro"
    # isim değil brand: brand yoksa yine bilinmiyor
    assert zincir_etiketi(None) == BILINMIYOR


def test_isim_kurali_ve_kaynak():
    assert zincir_ve_kaynak(None, "BİM") == ("BİM", "isim_kurali")
    assert zincir_ve_kaynak(None, "BİM Kadıköy") == ("BİM", "isim_kurali")
    assert zincir_ve_kaynak({}, "bim-kadikoy") == ("BİM", "isim_kurali")
    assert zincir_ve_kaynak(None, "Bimar Ltd") == (BILINMIYOR, BILINMIYOR)
    assert zincir_ve_kaynak(None, "Şok Market") == ("ŞOK", "isim_kurali")
    assert zincir_ve_kaynak(None, "A101 Market") == ("A101", "isim_kurali")
    assert zincir_ve_kaynak(None, "Yeni A101") == (BILINMIYOR, BILINMIYOR)  # başlamıyor
    assert zincir_ve_kaynak(None, None) == (BILINMIYOR, BILINMIYOR)


def test_brand_dolu_ise_brand_kazanir():
    assert zincir_ve_kaynak(brand("A101"), "BİM Kadıköy") == ("A101", "brand")
    assert zincir_ve_kaynak(brand("BİM Türkiye"), "Şok") == ("BİM", "brand")
    # brand dolu ama tabloda yok: isim kuralı uygulanmaz
    assert zincir_ve_kaynak(brand("A101İletisim"), "A101 Market") == (BILINMIYOR, BILINMIYOR)
    assert zincir_ve_kaynak(brand("Migros Sanal Market"), "Migros Sanal") == (BILINMIYOR, BILINMIYOR)


def test_magaza_disi_cikarilir():
    assert magaza_disi_mi("Metro Genel Merkez")
    assert magaza_disi_mi("A101 Avrupa Bölge Müdürlüğü")
    assert magaza_disi_mi("Migros Sanalmarket")
    assert magaza_disi_mi("Metro Grosmarket Genel Merkez")
    assert not magaza_disi_mi("A101 Kadıköy")
    assert not magaza_disi_mi("Ofisim Market")  # ofis != ofisim (tam kelime)
    assert not magaza_disi_mi(None)


def test_nokta_turu():
    assert nokta_turu("Metro Cash & Carry Bayrampaşa") == "toptan"
    assert nokta_turu("Migros Kıraç Toptan") == "toptan"
    assert nokta_turu("Metro Gross Market") == "toptan"
    assert nokta_turu("A101 Kadıköy") == "magaza"
    assert nokta_turu("Toptanevi Market") == "magaza"  # tam kelime


def test_market_sureci_cikarma_ve_nokta_turu():
    df = pd.DataFrame([
        kayit("1", "A101 Kadıköy", "grocery_store", brand("A101")),
        kayit("2", "Metro Genel Merkez", "grocery_store", brand("Metro")),   # brand dolu bile çıkar
        kayit("3", "Metro Grosmarket Genel Merkez", "grocery_store", None),   # çakışma: mağaza dışı kazanır
        kayit("4", "Migros Kıraç Toptan", "grocery_store", None),
    ])
    m, o = market_sureci(df)
    assert set(m["id"]) == {"1", "4"}
    assert o["magaza_disi_cikarilan"] == 2
    f = m.set_index("id")
    assert f.loc["4", "nokta_turu"] == "toptan" and f.loc["1", "nokta_turu"] == "magaza"
    assert f.loc["4", "format"] == "mahalle market"  # format nokta_turunden etkilenmez


def test_revizyon_a_group_ve_depo_cikarilmaz():
    assert not magaza_disi_mi("Aydınlı Group Marketleri")
    assert nokta_turu("Aydınlı Group Marketleri") == "magaza"
    assert not magaza_disi_mi("Depo Market")
    assert magaza_disi_mi("Metro Group GmbH")  # gmbh ile çıkar
    assert magaza_disi_mi("Metro Group Int. GMBH")


def test_guvenli_ek_ifadeler():
    assert magaza_disi_mi("Migros E-Ticaret")
    assert magaza_disi_mi("X Holding")
    assert magaza_disi_mi("Y Genel Merkezi")
    assert not magaza_disi_mi("Holdingstore Market")  # tam kelime
    assert not magaza_disi_mi("Aydınlı Group Marketleri")  # group geri eklenmedi
    assert not magaza_disi_mi("Depo Market")  # depo geri eklenmedi


def test_siyasi_kategori_suzgeci():
    tax = lambda p, h=(), a=(): {"primary": p, "hierarchy": list(h), "alternates": list(a)}
    assert siyasi_mi("political_organization", tax("political_organization"))
    assert siyasi_mi("x", tax("political_party_office"))
    assert siyasi_mi("x", tax("y", h=["z", "political_organization"]))   # hierarchy
    assert siyasi_mi("x", tax("y", a=["political_party_office"]))       # alternates
    assert not siyasi_mi("government_office", tax("government_office", h=["government_office"]))
    assert not siyasi_mi("event_or_party_service", tax("party_and_event_planning"))  # etkinlik, siyasi değil
    assert not siyasi_mi(None, None)


def test_places_suz_yerinde_yeniden_yazar(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    tablo = pa.table({
        "id": ["1", "2", "3"],
        "basic_category": ["political_organization", "government_office", "x"],
        "taxonomy": [{"primary": "political_organization", "hierarchy": ["political_organization"], "alternates": None},
                     {"primary": "government_office", "hierarchy": ["government_office"], "alternates": None},
                     {"primary": "y", "hierarchy": ["a", "political_party_office"], "alternates": None}],
    })
    yol = tmp_path / "p.parquet"
    pq.write_table(tablo, yol)
    assert places_suz(yol) == (3, 1, 2)
    assert pq.read_table(yol).column("id").to_pylist() == ["2"]
    assert places_suz(yol) == (1, 1, 0)  # tekrar çalıştırma zararsız
    assert [p.name for p in tmp_path.iterdir()] == ["p.parquet"]  # ayrı dosya yok


def test_siyasi_ad_suzgeci():
    assert siyasi_ad_mi("Örnek Partisi İlçe Başkanlığı")
    assert siyasi_ad_mi("Örnek Partisi Gençlik Kolları")
    assert siyasi_ad_mi("ÖRNEK PARTİSİ GENEL MERKEZİ")
    assert siyasi_ad_mi("Örnek Partisi Seçim İrtibat Bürosu")
    assert not siyasi_ad_mi("Doğum Günü Partisi Organizasyon")  # teşkilat ifadesi yok
    assert not siyasi_ad_mi("Partisiz Kafe")                    # tam kelime
    assert not siyasi_ad_mi("Genel Merkez Ofisi")               # partisi yok
    assert not siyasi_ad_mi(None)


def test_siyasi_ad_maske_ve_places_suz(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    tax = {"primary": "social_or_community_service", "hierarchy": ["social_or_community_service"], "alternates": None}
    tablo = pa.table({
        "id": ["1", "2", "3"],
        "basic_category": ["x", "x", "x"],
        "taxonomy": [tax, tax, tax],
        "names": [{"primary": "Örnek Partisi İlçe Başkanlığı"}, {"primary": "Doğum Günü Partisi Organizasyon"}, {"primary": "Partisiz Kafe"}],
    })
    yol = tmp_path / "p.parquet"
    pq.write_table(tablo, yol)
    assert places_suz(yol) == (3, 2, 1)
    assert pq.read_table(yol).column("id").to_pylist() == ["2", "3"]
    assert [p.name for p in tmp_path.iterdir()] == ["p.parquet"]
