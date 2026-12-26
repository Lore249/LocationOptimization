"""Karar 64, 65 (tasks/faz6-sakarya-market-gizleme.md): Sakarya + Market ve Sakarya + Spor salonu sonuçları gösterilmez. Kural, sayılar ve metinler
config/sonuc_gosterim.json'dadır. Gerçek katmanlar yoksa ilgili testler atlanır; hata durumları uydurma köklerle sınanır."""
import ast
import inspect
import json
import re

import pytest

import test_sorgu as ts
from test_sorgu import _etken_sozlugu  # noqa: F401  (uydurma veride etken adlari; autouse)
from test_uygulama_metin import KOK, _karar_metni, _metin, _sec, _uygulama, kayitlar  # noqa: F401
from app import sorgu

MARKET_METNI = ("Sakarya'da market için bölge sıralaması şu an gösterilmiyor. Uydu görüntüsüne bakıldığında ilk 10 bölgenin 9'u sanayi alanı gibi "
                "görünüyor (yapay zekâ kontrolü, insan kontrolü değil). Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.")
SPOR_METNI = ("Sakarya'da spor salonu için bölge sıralaması şu an gösterilmiyor. Listenin başındaki bölgeler uydu görüntüsünde sanayi alanı gibi "
              "görünüyor. Ne yapabilirsiniz: başka bir iş türü ya da İstanbul'u seçin.")
GIZLI_METIN = {"market": MARKET_METNI, "spor_salonu": SPOR_METNI}           # Sakarya'da gizli iş türleri
SEHIRLER = {"istanbul": "İstanbul", "sakarya": "Sakarya"}
TUR = {"market": "Market", "kafe_restoran": "Kafe/Restoran", "ticari_ofis": "Ofis", "yazilim_ofisi": "Yazılım ofisi", "spor_salonu": "Spor salonu"}
KOMBO = [(s, t) for s in SEHIRLER for t in TUR]
gercek = pytest.mark.skipif(not all((KOK / f"data/uygulama/{s}/bolge_{t}_meta.json").is_file() for s, t in KOMBO),
                            reason="gerçek bölge katmanları yok (git dışı)")
KURAL_DOSYASI = KOK / "config/sonuc_gosterim.json"
GIZLI = [("sakarya", tur) for tur in GIZLI_METIN]


def _kayitlar_dosyadan():
    return json.loads(KURAL_DOSYASI.read_text(encoding="utf-8"))["kurallar"]


def gizli_ekran_denetle(at, tur="market"):
    """Gizli seçimin ekranı: tek uyarı kutusu gizleme metnidir; sonuç başlığı, kalite kutusu, harita, kart, indirme ve kapalı bölüm yoktur."""
    assert not at.exception
    assert [w.value for w in at.warning] == [GIZLI_METIN[tur]]
    assert not at.header and not at.subheader and not at.error and not at.info and not at.success
    assert not at.get("download_button") and not at.get("component_instance") and not at.checkbox and not at.expander
    assert not any(x.value.startswith("###") or sorgu.UYDU_METNI in x.value for x in at.markdown)
    assert "soru_adet" not in [r.key for r in at.radio]


def _ekran(sehir, tur):
    at = _uygulama().run()
    at.radio(key="soru_sehir").set_value(SEHIRLER[sehir]).run()
    return _sec(at, TUR[tur])


# ---------------------------------------------------------------- kural dosyası ve metinler
def test_iki_metin_aynen_ve_dosyada_yalnizca_bu_iki_secim_var():
    assert f'"{MARKET_METNI}"' in _karar_metni("64. **Sakarya market sonucu")
    assert f'"{SPOR_METNI}"' in _karar_metni("65. **Sakarya spor salonu sonucu")
    assert [(r["sehir"], r["is_turu"]) for r in _kayitlar_dosyadan()] == GIZLI
    assert sorgu.sonuc_kurallari() == {("sakarya", t): {"davranis": "gizle", "metin": m} for t, m in GIZLI_METIN.items()}
    assert sorgu.yasak_bul(MARKET_METNI + SPOR_METNI) == []


def test_market_sayilari_kaynak_raporun_tablosuyla_ayni():
    r = _kayitlar_dosyadan()[0]
    assert r["karar_no"] == 64 and r["tarih"] == "2026-12-25" and r["kontrol_turu"] == "yapay zekâ kontrolü, insan kontrolü değil"
    rapor = (KOK / r["kaynak"]["dosya"]).read_text(encoding="utf-8")
    bolum = rapor[rapor.index("### " + r["kaynak"]["tablo"]):].split("\n### ")[0]
    satirlar = [[h.strip() for h in s.strip().strip("|").split("|")] for s in bolum.splitlines() if s.startswith("|")]
    sutun = satirlar[0].index(r["kaynak"]["sutun"])
    deger = next(s[sutun] for s in satirlar if s[:2] == ["Sakarya", "market"])
    assert deger == f"{r['sanayi_bolge_sayisi']}/{r['ilk_n']}"


def test_spor_kaydi_sayisiz_ve_kaynagi_kullanicinin_gozle_kontrolu():
    r = _kayitlar_dosyadan()[1]
    assert r["karar_no"] == 65 and r["tarih"] == "2026-12-26" and r["kontrol_turu"] == "insan kontrolü"
    assert not set(r) & set(sorgu.KURAL_SAYI_ALANLARI) and "{" not in r["metin"]
    assert r["kaynak"]["dosya"] == "reports/kapi6-bolgeler.md"
    rapor = (KOK / r["kaynak"]["dosya"]).read_text(encoding="utf-8")
    bolum = rapor[rapor.index("## " + r["kaynak"]["tablo"]):].split("\n## ")[0]
    assert r["kaynak"]["sutun"] in bolum and "Kullanıcının gözle kontrolü (2026-12-26, insan kontrolü)" in rapor


def test_sayilar_kural_ve_metinler_uygulama_kodunda_yazili_degil():
    for yol in sorted((KOK / "app").glob("*.py")):
        agac = ast.parse(yol.read_text(encoding="utf-8"))
        belge = {id(d.body[0].value) for d in ast.walk(agac)
                 if isinstance(d, (ast.Module, ast.FunctionDef, ast.ClassDef)) and d.body and isinstance(d.body[0], ast.Expr)}
        sabitler = [d.value for d in ast.walk(agac) if isinstance(d, ast.Constant) and isinstance(d.value, str) and id(d) not in belge]
        for s in sabitler:
            assert not re.search(r"sakarya|9'u|4'ü|sanayi alanı gibi|sıralaması şu an|bölgenin \d", s, re.I), (yol.name, s)
    imza = list(inspect.signature(sorgu.sorgula).parameters) + list(inspect.signature(sorgu.ekran_olustur).parameters)
    assert not [p for p in imza if re.search("gizl|kural|atla", p)]


@gercek
def test_dosyadaki_sayi_ya_da_metin_degisince_ekran_degisir(kayitlar, monkeypatch, tmp_path):
    kayit = _kayitlar_dosyadan()
    kayit[0]["sanayi_bolge_sayisi"], kayit[1]["metin"] = 8, "uydurma spor metni"
    yol = tmp_path / "kural.json"
    yol.write_text(json.dumps({"kurallar": kayit}, ensure_ascii=False), encoding="utf-8")
    monkeypatch.setattr(sorgu, "SONUC_KURAL_DOSYASI", str(yol))
    at = _ekran("sakarya", "market")
    assert [w.value for w in at.warning] == [MARKET_METNI.replace("9'u", "8'i")]
    _sec(at, "Spor salonu")
    assert [w.value for w in at.warning] == ["uydurma spor metni"]


# ---------------------------------------------------------------- gizleme: sorgula düzeyi
@pytest.mark.parametrize("kw", [{}, {"ilce_adlari": ["Hendek"]}, {"rakip_toleransi": "dusuk"}, {"rakip_toleransi": "orta", "ilk": 20},
                                {"ilce_adlari": ["Uydurma ilçe"], "rakip_toleransi": "bilinmeyen"}])
@pytest.mark.parametrize("tur", GIZLI_METIN)
def test_sorgula_gizli_secimi_veri_okumadan_reddeder(monkeypatch, tur, kw):
    monkeypatch.setattr(sorgu, "katman_yukle", lambda *a, **k: pytest.fail("gizli seçimde katman okunmamalı"))
    with pytest.raises(sorgu.SonucGizliHatasi) as h:
        sorgu.sorgula("sakarya", tur, **kw)
    assert str(h.value) == GIZLI_METIN[tur] == sorgu.hata_sade(h.value)
    with pytest.raises(sorgu.SonucGizliHatasi):                      # ekran verisinin tek üreticisi de reddeder: CSV ve KML üretilemez
        sorgu.ekran_olustur(None, None, "sakarya", tur, [])


BOZUK_TUR = ["Market", "MARKET", "mArket", "Spor_salonu", "SPOR_SALONU", " market", "market ", "market\n", "market.", "./market", "market/",
             "../sakarya/market", "spor salonu", "spor-salonu", "mar\u212aet", "", None]
BOZUK_SEHIR = ["Sakarya", "SAKARYA", " sakarya", "sakarya ", "sakarya\n", "sakarya.", "./sakarya", "sakarya/", "sakarya\\", "../uygulama/sakarya", "", None]


@pytest.mark.parametrize("sehir,tur", [("sakarya", t) for t in BOZUK_TUR] + [(s, t) for s in BOZUK_SEHIR for t in GIZLI_METIN]
                         + [("Istanbul", "market"), ("istanbul", "Kafe_Restoran")])
def test_bicimi_gecersiz_kod_kuraldan_ve_veriden_once_reddedilir(monkeypatch, sehir, tur):
    monkeypatch.setattr(sorgu, "katman_yukle", lambda *a, **k: pytest.fail("geçersiz kodda katman okunmamalı"))
    monkeypatch.setattr(sorgu, "sonuc_kurali", lambda *a, **k: pytest.fail("geçersiz kodda kural aranmamalı"))
    for cagir in (lambda: sorgu.sorgula(sehir, tur), lambda: sorgu.ekran_olustur(None, None, sehir, tur, [])):
        with pytest.raises(sorgu.GirdiHatasi) as h:
            cagir()
        assert sorgu.hata_sade(h.value) == sorgu.HATA_GIRDI


def test_yeni_katman_kod_degismeden_listeye_girer_ve_sorgulanir(tmp_path):
    kok = ts._uydurma_kok(tmp_path)
    klasor = kok / "data/uygulama/deneme"
    for ek in (".parquet", "_deneme.npy", "_meta.json"):
        (klasor / f"bolge_yeni_tur_2{ek}").write_bytes((klasor / f"bolge_kafe_restoran{ek}").read_bytes())
    assert "yeni_tur_2" in [t for t, _ in sorgu.is_turu_listesi("deneme", kok)]
    assert sorgu.sorgula("deneme", "yeni_tur_2", kok=kok)["kartlar"]


# ---------------------------------------------------------------- gizleme: ekran
@gercek
@pytest.mark.parametrize("ilceler,rakip", [(None, None), (["Hendek"], None), (None, "Az olsun"), (["Adapazarı", "Serdivan"], "Orta düzeyde olabilir")])
@pytest.mark.parametrize("tur", GIZLI_METIN)
def test_gizli_secimde_sonuc_indirme_bolum_ve_kayit_yok(kayitlar, tur, ilceler, rakip):
    at = _uygulama().run()
    at.radio(key="soru_sehir").set_value("Sakarya").run()
    _sec(at, TUR[tur], ilceler, rakip)
    gizli_ekran_denetle(at, tur)
    assert at.toggle(key="kayit_ac").value and kayitlar == [] and "son_kayit" not in at.session_state


@gercek
@pytest.mark.parametrize("tur", GIZLI_METIN)
def test_baska_is_turu_ya_da_istanbul_secilince_sonuc_geri_gelir(kayitlar, tur):
    at = _ekran("sakarya", tur)
    gizli_ekran_denetle(at, tur)
    _sec(at, "Ofis")
    assert at.header[0].value.startswith("Sakarya'da Ofis") and len(at.get("download_button")) == 3 and at.expander
    _sec(at, TUR[tur])
    gizli_ekran_denetle(at, tur)
    at.radio(key="soru_sehir").set_value("İstanbul").run()
    assert not at.exception and at.header[0].value.startswith(f"İstanbul'da {TUR[tur]}") and len(at.get("download_button")) == 3
    assert GIZLI_METIN[tur] not in _metin(at, True) and kayitlar == ["ticari_ofis", tur]


@gercek
@pytest.mark.parametrize("sehir,tur", [k for k in KOMBO if k not in GIZLI])
def test_diger_secimlerde_gizleme_metni_yok(kayitlar, sehir, tur):
    at = _ekran(sehir, tur)
    m = _metin(at, True)
    assert at.header and len(at.get("download_button")) == 3 and at.get("component_instance")
    assert MARKET_METNI not in m and SPOR_METNI not in m


# ---------------------------------------------------------------- güvenli taraf: dosya sorunları
def _kayit(**degisen):
    r = {"sehir": "deneme", "is_turu": "market", "davranis": "gizle", "sanayi_bolge_sayisi": 2, "ilk_n": 3, "metin": "uydurma {ilk_n} {sanayi_iyelik}",
         "kaynak": {"dosya": "uydurma.md", "sutun": "uydurma"}, "tarih": "2000-01-01", "karar_no": 1, "kontrol_turu": "uydurma"}
    r.update(degisen)
    return r


def _kural_koku(tmp_path, icerik, sehirler=True):
    (tmp_path / "config").mkdir(parents=True, exist_ok=True)
    if sehirler:
        (tmp_path / "config/sehirler.json").write_text(json.dumps({"deneme": {}}), encoding="utf-8")
    if icerik is not None:
        (tmp_path / "config/sonuc_gosterim.json").write_text(icerik if isinstance(icerik, str) else json.dumps(icerik), encoding="utf-8")
    return tmp_path


def _sayisiz(**degisen):
    r = {k: v for k, v in _kayit(metin="uydurma metin").items() if k not in sorgu.KURAL_SAYI_ALANLARI}
    r.update(degisen)
    return r


BOZUK = {
    "dosya_yok": None,
    "liste_bos": {"kurallar": []},
    "json_bozuk": "{bozuk",
    "kurallar_yok": {},
    "liste_degil": {"kurallar": {}},
    "kayit_sozluk_degil": {"kurallar": ["x"]},
    **{f"eksik_{a}": {"kurallar": [{k: v for k, v in _kayit().items() if k != a}]} for a in _kayit()},
    "eksik_kaynak_sutunu": {"kurallar": [_kayit(kaynak={"dosya": "x"})]},
    "bos_metin": {"kurallar": [_kayit(metin="  ")]},
    "yazi_sayi": {"kurallar": [_kayit(sanayi_bolge_sayisi="2")]},
    "sayi_tutarsiz": {"kurallar": [_kayit(sanayi_bolge_sayisi=4)]},
    "taninmayan_davranis": {"kurallar": [_kayit(davranis="goster")]},
    "taninmayan_sehir": {"kurallar": [_kayit(sehir="denemee")]},
    "taninmayan_is_turu": {"kurallar": [_kayit(is_turu="markett")]},
    "yer_tutucu_eksik": {"kurallar": [_kayit(metin="uydurma {ilk_n}")]},
    "sayi_var_yer_tutucu_yok": {"kurallar": [_kayit(metin="uydurma")]},
    "tek_sayi_yer_tutucu_yok": {"kurallar": [{k: v for k, v in _kayit(metin="uydurma").items() if k != "sanayi_bolge_sayisi"}]},
    "yer_tutucu_var_sayi_yok": {"kurallar": [_sayisiz(metin="uydurma {ilk_n} {sanayi_iyelik}")]},
    "sayisiz_bilinmeyen_yer_tutucu": {"kurallar": [_sayisiz(metin="uydurma {baska}")]},
    "yer_tutucu_fazla": {"kurallar": [_kayit(metin="{ilk_n} {sanayi_iyelik} {baska}")]},
    "iki_kez": {"kurallar": [_kayit(), _sayisiz()]},
}


@pytest.mark.parametrize("ad", BOZUK)
def test_dosya_sorununda_sonuc_gosterilmez(tmp_path, ad):
    kok = _kural_koku(tmp_path, BOZUK[ad])
    with pytest.raises(sorgu.KuralHatasi) as h:
        sorgu.sonuc_kurallari(kok)
    assert sorgu.hata_sade(h.value) == sorgu.HATA_DOSYA
    with pytest.raises(sorgu.KuralHatasi):                           # hangi seçim olursa olsun, veri okunmadan
        sorgu.sorgula("deneme", "kafe_restoran", kok=kok)


def test_gecerli_uydurma_kural_ve_sehirler_dosyasi_olmayan_kok(tmp_path):
    assert sorgu.sonuc_kurallari(_kural_koku(tmp_path / "a", {"kurallar": [_kayit()]})) == {("deneme", "market"):
                                                                                           {"davranis": "gizle", "metin": "uydurma 3 2'si"}}
    assert sorgu.sonuc_kurallari(_kural_koku(tmp_path / "s", {"kurallar": [_sayisiz()]}))[("deneme", "market")]["metin"] == "uydurma metin"
    bos = _kural_koku(tmp_path / "b", None, sehirler=False)          # uydurma test kökü istisnası: iki dosya da yok
    assert sorgu.sonuc_kurallari(bos) == {}
    assert sorgu.sorgula("deneme", "market", kok=ts._uydurma_kok(tmp_path / "c"))["kartlar"]


@gercek
def test_gercek_kokte_dosya_yoksa_ekranda_dosya_hatasi(kayitlar, monkeypatch):
    monkeypatch.setattr(sorgu, "SONUC_KURAL_DOSYASI", "config/olmayan_dosya.json")
    with pytest.raises(sorgu.KuralHatasi):
        sorgu.sonuc_kurallari()
    at = _ekran("istanbul", "market")
    assert [x.value for x in at.error] == [sorgu.HATA_DOSYA]
    assert not at.header and not at.get("download_button") and not at.get("component_instance") and kayitlar == []
