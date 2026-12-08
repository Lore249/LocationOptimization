"""Overture Maps Places: bbox için ham POI indirme, market süzgeci, zincir ve format etiketi.
Kaynak: Overture Maps Places (şema v2.0.0), varsayılan sürüm 2026-11-18.0.
Lisans: çoğu kaynak CDLA-Permissive-2.0; Foursquare kayıtları Apache-2.0 (NOTICE gerekir); AllThePlaces CC0.
Atıf: "Overture Maps Foundation, overturemaps.org". OSM verisi kullanılmaz.
Etiket kuralları: format yalnızca kaynağın kategori alanından (taxonomy.primary); zincirden format çıkarılmaz.
Zincir: (1) brand alanı doluysa yalnızca brand (tabloda yoksa "bilinmiyor"; isim kuralı uygulanmaz);
(2) brand BOŞSA açık isim kuralı: normalize ad, tablodaki bir takma adla tam kelime sınırında BAŞLIYORSA o zincir.
Sütun zincir_kaynak: brand | isim_kurali | bilinmiyor.
Kullanım: python tools/poi_cek.py --sehir istanbul --surum 2026-11-18.0 --cikti-dizin data/ham/overture [--bbox 28.5 40.8 29.5 41.3]
--sehir zorunlu; --bbox verilmezse config/sehirler.json'daki bbox okunur (null ise çıkış kodu 2).
bbox sırası: batı güney doğu kuzey (derece)
"""
import argparse
import json
import pathlib
import unicodedata

import pandas as pd

import sehir as sh

BILINMIYOR = "bilinmiyor"

# Market sayılan taxonomy.primary değerleri (indirilen verideki değer sayımlarına bakılarak seçildi;
# "supermarket" bu sürümde veride yok ama şemada olabilir diye listede tutuldu).
MARKET_KATEGORILERI = [
    "supermarket",
    "grocery_store",
    "convenience_store",
    "discount_store",
    "superstore",
]

# Format eşlemesi: yalnızca kaynağın taxonomy.primary değerinden.
FORMAT_ESLEME = {
    "discount_store": "indirim",
    "supermarket": "süpermarket",
    "convenience_store": "mahalle market",
    "grocery_store": "mahalle market",
    "superstore": "süpermarket",
}

# Zincir eşlemesi: yalnızca brand.names.primary (normalize edilmiş) veya brand.wikidata'dan.
ZINCIR_ADLARI = {
    "bim": "BİM",
    "bim turkiye": "BİM",
    "a101": "A101",
    "sok": "ŞOK",
    "sok marketler": "ŞOK",
    "migros": "Migros",
    "migros turkiye": "Migros",
    "macrocenter": "Macrocenter",
    "carrefoursa": "CarrefourSA",
    "gurme carrefoursa": "CarrefourSA",
    "carrefour": "CarrefourSA",
    "ekomini": "Ekomini",
    "happy center": "Happy Center",
    "onur market": "Onur Market",
    "onur hipermarketleri": "Onur Market",
    "file": "File",
    "file marketleri": "File",
    "hakmar": "Hakmar",
    "hakmar express": "Hakmar",
    "kim market": "Kim Market",
    "bizim toptan": "Bizim Toptan",
    "metro": "Metro",
    "metro turkiye": "Metro",
    "metro market": "Metro",
}
# Yalnızca verideki brand alanında görülüp doğrulanan Wikidata kimlikleri.
ZINCIR_WIKIDATA = {
    "Q6034496": "A101",
    "Q19613992": "ŞOK",
    "Q1754510": "Migros",
}


def normalize(metin):
    """Küçük harf, Türkçe karakter ve aksan sadeleştirme."""
    if not isinstance(metin, str):
        return ""
    metin = metin.replace("İ", "i").replace("I", "i").replace("ı", "i")
    metin = unicodedata.normalize("NFKD", metin.lower())
    metin = "".join(c for c in metin if not unicodedata.combining(c))
    return " ".join(metin.replace("ş", "s").replace("ğ", "g").split())


def brand_alanlari(brand):
    """brand struct'ından (dict veya None) (ad, wikidata) döndürür."""
    if not isinstance(brand, dict):
        return None, None
    names = brand.get("names")
    ad = names.get("primary") if isinstance(names, dict) else None
    return ad, brand.get("wikidata")


def zincir_etiketi(brand):
    """Yalnızca brand alanından zincir; yoksa veya tabloda yoksa 'bilinmiyor'."""
    ad, wd = brand_alanlari(brand)
    if wd in ZINCIR_WIKIDATA:
        return ZINCIR_WIKIDATA[wd]
    return ZINCIR_ADLARI.get(normalize(ad), BILINMIYOR)


def normalize_isim(metin):
    """normalize + noktalama -> boşluk + fazla boşluk tek."""
    n = normalize(metin)
    return " ".join("".join(c if c.isalnum() else " " for c in n).split())


def isim_kurali_zincir(ad):
    """Brand boşken uygulanan açık kural: normalize ad, tablodaki bir takma adla tam kelime sınırında
    başlıyorsa (takma addan sonra ad biter veya boşluk gelir) zincir; yoksa None."""
    n = normalize_isim(ad)
    if not n:
        return None
    for takma in sorted(ZINCIR_ADLARI, key=len, reverse=True):
        if n == takma or n.startswith(takma + " "):
            return ZINCIR_ADLARI[takma]
    return None


def brand_dolu(brand):
    ad, wd = brand_alanlari(brand)
    return bool((isinstance(ad, str) and ad.strip()) or (isinstance(wd, str) and wd.strip()))


def zincir_ve_kaynak(brand, ad):
    """(zincir, zincir_kaynak). Brand doluysa brand kazanır; boşsa isim kuralı."""
    if brand_dolu(brand):
        z = zincir_etiketi(brand)
        return z, ("brand" if z != BILINMIYOR else BILINMIYOR)
    z = isim_kurali_zincir(ad)
    return (z, "isim_kurali") if z else (BILINMIYOR, BILINMIYOR)


# Mağaza dışı süzgeç: normalize adda TAM KELİME (kelime dizisi) olarak geçerse kayıt market kümesinden çıkarılır.
MAGAZA_DISI_IFADELER = [
    "genel mudurluk", "genel merkez", "bolge mudurlugu", "mudurlugu", "merkez ofis", "ofis",
    "marketing", "gmbh", "online", "sanal market", "sanalmarket",
    "dagitim merkezi", "lojistik", "genel merkezi", "holding", "e ticaret",
]
# Toptan etiketi: normalize adda tam kelime olarak geçerse nokta_turu = "toptan", yoksa "magaza".
TOPTAN_IFADELER = [
    "toptan", "toptanci", "cash carry", "cash and carry", "gross market", "grossmarket", "grosmarket",
]


def ifade_iceriyor(ad, ifadeler):
    """Normalize ad, ifadelerden birini tam kelime (kelime dizisi) olarak içeriyor mu."""
    n = " " + normalize_isim(ad) + " "
    return any(" " + i + " " in n for i in ifadeler)


def magaza_disi_mi(ad):
    return ifade_iceriyor(ad, MAGAZA_DISI_IFADELER)


def nokta_turu(ad):
    return "toptan" if ifade_iceriyor(ad, TOPTAN_IFADELER) else "magaza"


# Siyasi kategori süzgeci (proje kararı: siyasi değişken kapalı). Kategori alanlarından biri bu kümeden
# bir değer içeriyorsa kayıt places çıktısından çıkarılır; ayrı dosyaya KAYDEDİLMEZ.
# Kaynak: places dosyasında "politic/party/campaign/election" içeren tüm kategori değerleri kodla listelendi;
# yalnızca açıkça siyasi olanlar buraya alındı (party_and_event_planning vb. etkinlik kategorileridir, siyasi değil).
SIYASI_KATEGORILER = frozenset({"political_organization", "political_party_office"})


def _liste(x):
    if x is None:
        return []
    try:
        return [v for v in list(x) if isinstance(v, str)]
    except TypeError:
        return []


def siyasi_mi(basic_category, taxonomy):
    """basic_category, taxonomy.primary, taxonomy.hierarchy veya taxonomy.alternates siyasi kümeden değer içeriyor mu."""
    degerler = []
    if isinstance(basic_category, str):
        degerler.append(basic_category)
    if isinstance(taxonomy, dict):
        if isinstance(taxonomy.get("primary"), str):
            degerler.append(taxonomy["primary"])
        degerler += _liste(taxonomy.get("hierarchy"))
        degerler += _liste(taxonomy.get("alternates"))
    return any(v in SIYASI_KATEGORILER for v in degerler)


# Ad tabanlı siyasi teşkilat süzgeci: normalize ad TAM KELİME "partisi" içerir VE aşağıdaki teşkilat
# ifadelerinden birini (tam kelime/ifade) içerirse kayıt çıkarılır. Yalnızca "partisi" içerenler tutulur.
SIYASI_AD_IFADELERI = frozenset({
    "il baskanligi", "ilce baskanligi", "belde baskanligi", "genel merkezi", "genel merkez", "teskilati",
    "genclik kollari", "kadin kollari", "secim irtibat burosu", "irtibat burosu",
})


def partisi_iceriyor(ad):
    return " partisi " in " " + normalize_isim(ad) + " "


def eslesen_teskilat_ifadeleri(ad):
    n = " " + normalize_isim(ad) + " "
    return [i for i in sorted(SIYASI_AD_IFADELERI) if " " + i + " " in n]


def siyasi_ad_mi(ad):
    return partisi_iceriyor(ad) and bool(eslesen_teskilat_ifadeleri(ad))


def _ad(names):
    return names.get("primary") if isinstance(names, dict) else None


def siyasi_maske(df):
    """Kategori süzgeci (Değişiklik 3) VEYA ad tabanlı teşkilat süzgeci (Değişiklik 4)."""
    kat = [siyasi_mi(b, t) for b, t in zip(df["basic_category"], df["taxonomy"])]
    if "names" in df.columns:
        ad = [siyasi_ad_mi(_ad(n)) for n in df["names"]]
        return pd.Series([a or b for a, b in zip(kat, ad)], index=df.index)
    return pd.Series(kat, index=df.index)


def places_suz(yol):
    """Places parquet dosyasından siyasi kategorili kayıtları çıkarıp dosyayı YERİNDE yeniden yazar.
    Çıkarılan kayıtlar başka yere yazılmaz. Döndürür: (once, sonra, cikarilan) sayıları."""
    import os
    import pyarrow as pa
    import pyarrow.parquet as pq

    tablo = pq.read_table(yol)
    kolonlar = [c for c in ("basic_category", "taxonomy", "names") if c in tablo.column_names]
    maske = siyasi_maske(tablo.select(kolonlar).to_pandas())
    once = tablo.num_rows
    cikan = int(maske.sum())
    if cikan:
        tablo = tablo.filter(pa.array(~maske.to_numpy()))
        gecici = str(yol) + ".tmp"
        pq.write_table(tablo, gecici)
        os.replace(gecici, yol)
    return once, tablo.num_rows, cikan


def format_etiketi(taxonomy_primary):
    """Yalnızca kaynağın kategori alanından format."""
    return FORMAT_ESLEME.get(taxonomy_primary, BILINMIYOR)


def taxonomy_primary(taxonomy):
    return taxonomy.get("primary") if isinstance(taxonomy, dict) else None


def market_sureci(df):
    """Ham POI DataFrame'inden market alt kümesini üretir.
    Girdi sütunları: id, names, brand, basic_category, taxonomy, operating_status, confidence.
    Döndürür: (market_df, ozet_sozluk). permanently_closed çıkarılır; sayısı özette.
    """
    df = df.copy()
    df = df[~siyasi_maske(df)]  # savunma amaçlı; places dosyası zaten süzülmüş olmalı
    df["tax_primary"] = df["taxonomy"].map(taxonomy_primary)
    market = df[df["tax_primary"].isin(MARKET_KATEGORILERI)].copy()
    kapali = market["operating_status"] == "permanently_closed"
    kapali_sayi = int(kapali.sum())
    market = market[~kapali].copy()
    market["format"] = market["tax_primary"].map(format_etiketi)
    market["ad"] = market["names"].map(lambda n: n.get("primary") if isinstance(n, dict) else None)
    dis = market["ad"].map(magaza_disi_mi)  # çakışmada (toptan + mağaza dışı) mağaza dışı kazanır
    zk_dis = [zincir_ve_kaynak(b, a) for b, a in zip(market.loc[dis, "brand"], market.loc[dis, "ad"])]
    cikarilan = [{"id": i, "ad": a, "zincir": z[0], "zincir_kaynak": z[1]}
                 for i, a, z in zip(market.loc[dis, "id"], market.loc[dis, "ad"], zk_dis)]
    market = market[~dis].copy()
    market["nokta_turu"] = market["ad"].map(nokta_turu)
    zk = [zincir_ve_kaynak(b, a) for b, a in zip(market["brand"], market["ad"])]
    market["zincir"] = [x[0] for x in zk]
    market["zincir_kaynak"] = [x[1] for x in zk]
    market["brand_ad"] = market["brand"].map(lambda b: brand_alanlari(b)[0])
    market["brand_wikidata"] = market["brand"].map(lambda b: brand_alanlari(b)[1])
    market = market.drop(columns=["names", "brand", "taxonomy"])
    ozet = {
        "toplam_poi": int(len(df)),
        "market_kategorili_kayit": int(len(market)) + len(cikarilan) + kapali_sayi,
        "kapali_diye_cikarilan": kapali_sayi,
        "magaza_disi_cikarilan": len(cikarilan),
        "magaza_disi_kayitlar": cikarilan,
        "market_poi": int(len(market)),
        "nokta_turu_sayim": market["nokta_turu"].value_counts().to_dict(),
        "zincir_bilinmiyor_oran": float((market["zincir"] == BILINMIYOR).mean()) if len(market) else None,
        "format_bilinmiyor_oran": float((market["format"] == BILINMIYOR).mean()) if len(market) else None,
        "zincir_kaynak_sayim": market["zincir_kaynak"].value_counts().to_dict(),
        "zincir_sayim": market["zincir"].value_counts().to_dict(),
        "format_sayim": market["format"].value_counts().to_dict(),
    }
    return market, ozet


def indir_ham(bbox, surum, hedef):
    """Ağ çağrısı: Overture Places'i bbox için indirip geoparquet olarak yazar."""
    import pyarrow.parquet as pq
    from overturemaps import core

    okuyucu = core.record_batch_reader("place", tuple(bbox), release=surum)
    tablo = okuyucu.read_all()
    hedef.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(tablo, hedef)
    return tablo.num_rows


def cikti_yollari(sehir, surum, cikti_dizin):
    """(ham places, market) yolları; adlar sehir.py'de üretilir (ağ yok)."""
    d = pathlib.Path(cikti_dizin)
    return d / sh.places_dosya_adi(sehir, surum), d / sh.marketler_dosya_adi(sehir, surum)


def calistir(bbox, surum, cikti_dizin, sehir):
    import geopandas as gpd

    ham, mkt = cikti_yollari(sehir, surum, cikti_dizin)
    if ham.exists() and ham.stat().st_size > 0:
        print(f"Ham dosya var, tekrar indirilmiyor: {ham}")
    else:
        indir_ham(bbox, surum, ham)
    once, sonra, cikan = places_suz(ham)
    print(f"Siyasi kategori süzgeci: places {once} -> {sonra} (çıkarılan {cikan})")
    gdf = gpd.read_parquet(ham)
    market, ozet = market_sureci(pd.DataFrame(gdf))
    market = gpd.GeoDataFrame(market, geometry="geometry", crs=gdf.crs)
    market["lon"] = market.geometry.x
    market["lat"] = market.geometry.y
    market.to_parquet(mkt)
    ozet.update({"sehir": sehir, "surum": surum, "bbox": list(bbox), "ham_dosya": str(ham),
                 "ham_bayt": ham.stat().st_size, "market_dosya": str(mkt),
                 "market_bayt": mkt.stat().st_size})
    print(json.dumps({k: v for k, v in ozet.items() if k != "magaza_disi_kayitlar"}, ensure_ascii=False, indent=2))
    return ozet


def cli(argv=None):
    p = argparse.ArgumentParser()
    sh.arg_ekle(p)
    p.add_argument("--bbox", nargs=4, type=float, default=None, help="verilmezse şehir yapılandırmasından")
    p.add_argument("--surum", default=sh.VARSAYILAN_OVERTURE_SURUM)
    p.add_argument("--cikti-dizin", default="data/ham/overture")
    a = p.parse_args(argv)
    try:
        bbox = sh.bbox_coz(a.sehir, a.bbox, yol=a.yapilandirma)
    except sh.SehirHatasi as e:
        sh.hata_cik(e)
    return calistir(bbox, a.surum, a.cikti_dizin, a.sehir)


if __name__ == "__main__":
    cli()
