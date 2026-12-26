"""Faz 6.2 ve 6.2d: yerel Streamlit uygulaması (sade arayüz; karar 56, görev tasks/faz6-sade-arayuz.md).

BAŞLATMA (proje klasöründen, yani depo kökünden):  .venv/Scripts/python.exe -I -m streamlit run app/uygulama.py
.streamlit/config.toml (adres localhost, kullanım istatistiği kapalı) yalnızca çalışma klasörü proje kökü olduğunda okunur. Başka klasörden
başlatılırsa sunucu adresi yerel olmayabilir; uygulama bunu denetler, ekranda uyarı verir ve sonuç göstermez.

Uygulama hesap ve eğitim yapmaz; hazır katmanları (data/uygulama/<şehir>/) ve sonuç JSON'larını okur. Mantık app/sorgu.py'dedir;
bu dosya yalnızca ekranı çizer. Varsayılan ekran düz Türkçedir: üç soru, en iyi üç bölge kartı, kısa uyarılar. Teknik içerik yalnızca kapalı
"Teknik ayrıntılar", tam sınırlılık metinleri yalnızca kapalı "Ayrıntılar ve sınırlılıklar" bölümündedir. Kapsamı: göreli, açıklanabilir
ön eleme ve sıralama aracı (karar 52)."""
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))       # `app` paketi (tools/harita.py ile ad çakışmasını önlemek için paket adıyla içe aktarılır)

import streamlit as st  # noqa: E402
from streamlit_folium import st_folium  # noqa: E402

from app import harita, sorgu  # noqa: E402

st.set_page_config(page_title="Bölge karşılaştırma aracı", layout="wide")

ADET_ETIKETLERI = {f"{n} bölge": n for n in sorgu.ADET_SECENEKLERI}
RAKIP_ANAHTAR = {etiket: anahtar for anahtar, etiket in sorgu.RAKIP_SECENEKLERI}


def hata_goster(sade, teknik=None):
    """Düz dille hata ve 'Ne yapabilirsiniz'; teknik metin yalnızca kapalı bölümde."""
    st.error(sade)
    if teknik:
        with st.expander("Teknik ayrıntılar"):
            for t in ([teknik] if isinstance(teknik, str) else teknik):
                st.markdown(t)


def kalite_kutusu(k):
    """İş türü kalite etiketi (Kapı 6): düzey sonuç dosyasından; Zayıf kırmızı, Sınırlı turuncu, Orta yeşil, Henüz sınanmadı gri."""
    govde = f"**{k['baslik']}**\n\n{k['aciklama']}"
    if k["renk"] == "kirmizi":
        st.error(govde)
    elif k["renk"] == "turuncu":
        st.warning(govde)
    elif k["renk"] == "yesil":
        st.success(govde)
    else:
        st.info(govde)


def uydu_ciz(k):
    """Karar 62: düz dış bağlantı (Streamlit markdown bağlantıları yeni sekmede açılır); uygulama adrese istek yapmaz."""
    st.markdown(f"[{sorgu.UYDU_METNI}]({k['uydu']})")


def kart_ciz(k):
    with st.container(border=True):
        st.markdown(f"### {k['baslik']}")
        st.caption(k["harita_cumlesi"])
        st.markdown(k["gerekce"])
        for satir in k["sira_cumleleri"]:
            st.markdown(satir)
        st.markdown(k["rakip_cumlesi"])
        for u in k["kapsam_uyarilari"]:
            st.warning(u)
        uydu_ciz(k)


def kisa_ciz(k):
    """4. bölgeden sonrası: kart değil, aynı sade alanlarla kısa liste."""
    st.markdown(f"**{k['baslik']}**  \n{k['harita_cumlesi']}  \n{k['gerekce']}  \n" + "  \n".join(k["sira_cumleleri"]) + f"  \n{k['rakip_cumlesi']}")
    for u in k["kapsam_uyarilari"]:
        st.warning(u)
    uydu_ciz(k)


def _secili(anahtar, secenekler):
    """Oturumdaki seçim artık seçenekler arasında değilse (ör. başka şehir) temizler."""
    if anahtar in st.session_state and st.session_state[anahtar] not in secenekler:
        del st.session_state[anahtar]


def _adet():
    etiket = st.session_state.get("soru_adet")
    return ADET_ETIKETLERI.get(etiket, sorgu.ADET_SECENEKLERI[0])


def teknik_bolumu(ekran):
    with st.expander("Teknik ayrıntılar"):
        st.markdown("**Terimler**")
        for t in ekran["terimler"]:
            st.markdown(f"- {t}")
        k = ekran["kalite"]
        st.markdown(f"**İş türü kalite etiketi: {k['duzey']}**")
        st.markdown(k["metin"])
        for satir in k["ek_satirlar"]:
            st.markdown(f"- {satir}")
        st.markdown(f"**{ekran['agirlik_etiketi']}**")
        for a in ekran["agirliklar"]:
            st.markdown(f"- {a['ad']}: {sorgu.tr_ondalik(a['agirlik'], 2)} ({a['yon_metni']})")   # yön bolge_birlestir.YON_AD'dan (sorgu.yon_adi)
        st.markdown("**Süzgeç**")
        st.markdown(ekran["filtre_ozeti"])
        if ekran["bos"]:
            st.markdown(ekran["mesaj"])
        for kart in ekran["kartlar"]:
            st.markdown(f"**{kart['baslik']}**")
            st.markdown(kart["sira_metni"])
            if kart["sehir_sira_metni"]:
                st.markdown(kart["sehir_sira_metni"])
            st.markdown(kart["skor_metni"])
            st.markdown(kart["ilce_metni"])
            st.markdown(kart["aday_hucre_metni"])
            for satir in kart["kapsam"]:
                st.markdown(f"- {satir}")
            st.markdown(kart["rakip_metni"])
            for not_ in kart["ozel_notlar"]:
                st.markdown(f"- {not_}")
            st.markdown("Neden önerildi: skora en çok katkı veren üç etken")
            for e in kart["etkenler"]:
                st.markdown(f"- {e}")
        st.markdown("**Veri sürümü**")
        st.markdown(ekran["notlar"]["veri_surumu"])


def ayrintilar_bolumu(ekran):
    n = ekran["notlar"]
    with st.expander("Ayrıntılar ve sınırlılıklar"):
        if ekran.get("yaya_testi_yok"):
            # yaya akışı testi yapılamayan şehir (karar 59, 60): not, tek cümle, veri eksikliği dayanakları; İstanbul sınaması başlığı altında
            st.markdown(n["sinirlilik"])
            st.markdown(n["sinirlilik_ek"])
            for satir in n["kapsam_eksikligi"]:
                st.markdown(satir)
            st.markdown(f"**{n['istanbul_sinama']['baslik']}**")
            st.markdown(n["istanbul_sinama"]["metin"])
        else:
            st.markdown(n["sinirlilik"])
            if n.get("sinirlilik_ek"):
                st.markdown(n["sinirlilik_ek"])
        st.markdown(n["karar39"])
        st.markdown(n["kira_butce"])
        st.markdown(n["aralik"])
        if ekran["rakip_notu"]:
            st.markdown(ekran["rakip_notu"])
        for satir in n["atif"]:
            st.markdown(f"- {satir}")


def main():
    uyarilar = sorgu.sunucu_uyarilari(st.get_option("server.address"), st.get_option("browser.gatherUsageStats"))
    if uyarilar:                                   # yerel olmayan çalıştırma: sonuç gösterilmez
        hata_goster(sorgu.HATA_KLASOR, uyarilar)
        st.stop()
    st.title("Yeni işletme için bölge karşılaştırma")
    st.caption("Üç soruyu yanıtlayın; size uygun görünen bölgeleri gösterelim.")
    with st.sidebar:
        st.caption(sorgu.KAYIT_CUMLESI)
        kayit_acik = st.toggle("Aramaları kaydet", value=True, key="kayit_ac")

    sehirler = sorgu.sehir_listesi()
    if not sehirler:
        hata_goster(sorgu.HATA_VERI_HIC_YOK, "Hazır katman bulunamadı (data/uygulama/<şehir>/). Önce tools/bolge_birlestir.py çalıştırılmalı.")
        return

    # Ekran sırası: Ne açmak istiyorsunuz? / Nerede? / Çevrede ne kadar rakip olabilir? (araçlar sırayla doldurulur, görünüm sırası kaplardan gelir)
    k_tur, k_yer, k_rakip = st.container(), st.container(), st.container()
    with k_yer:
        sehir_ad = st.radio("Nerede?", [a for _, a in sehirler], horizontal=True, key="soru_sehir")
    sehir = next(kod for kod, a in sehirler if a == sehir_ad)
    turler = sorgu.is_turu_listesi(sehir)
    if not turler:
        hata_goster(sorgu.HATA_VERI_YOK, f"{sehir_ad} için iş türü katmanı yok.")
        return
    tur_adlari = [a for _, a in turler]
    _secili("soru_is_turu", tur_adlari)
    with k_tur:
        tur_ad = st.radio("Ne açmak istiyorsunuz?", tur_adlari, index=None, horizontal=True, key="soru_is_turu")
    is_turu = next((kod for kod, a in turler if a == tur_ad), None)

    try:
        _, _, meta = sorgu.katman_yukle(sehir, is_turu or turler[0][0])       # iş türü seçilmeden önce ilçe listesi ilk katmandan
        secilebilir, secilemez = sorgu.ilce_secenekleri(meta)
    except sorgu.UygulamaHatasi as h:
        hata_goster(sorgu.hata_sade(h), f"{type(h).__name__}: {h}")
        return
    ilce_adlari = [r["ad"] for r in secilebilir]
    etiket = {r["ad"]: (f"{r['ad']} (verisi eksik)" if r["durum"] == "kismi" else r["ad"]) for r in secilebilir}
    if "soru_ilce" in st.session_state:
        st.session_state["soru_ilce"] = [a for a in st.session_state["soru_ilce"] if a in ilce_adlari]
    with k_yer:
        ilceler = st.multiselect(f"İsterseniz ilçe seçin (seçmezseniz bütün {sehir_ad})", ilce_adlari, format_func=lambda a: etiket[a],
                                 key="soru_ilce", placeholder=f"Bütün {sehir_ad}")
        if secilemez:
            st.caption(f"Verisi olmadığı için seçilemeyen ilçe{'ler' if len(secilemez) > 1 else ''}: {', '.join(secilemez)}.")
    with k_rakip:
        if is_turu is None or meta["rakip_bileseni_var"]:
            rakip_etiket = st.radio("Çevrede ne kadar rakip olabilir?", [e for _, e in sorgu.RAKIP_SECENEKLERI], horizontal=True, key="soru_rakip")
            rakip = RAKIP_ANAHTAR[rakip_etiket]
            st.caption("Çevresinde çok rakip bulunan bölgeleri listeden çıkarmak için \"Az olsun\" ya da \"Orta düzeyde olabilir\" seçeneğini seçin.")
        else:
            rakip = "yuksek"
            st.caption(sorgu.RAKIP_SORUSU_YOK)

    if is_turu is None:
        st.info(sorgu.YONLENDIRME)
        return

    try:
        ekran = sorgu.sorgula(sehir, is_turu, ilce_adlari=ilceler, rakip_toleransi=rakip, ilk=_adet())
    except sorgu.SonucGizliHatasi as h:      # karar 64, 65: yalnızca kural dosyasındaki metin; sonuç, indirme, bölümler ve arama kaydı yok
        st.warning(str(h))
        return
    except (sorgu.UygulamaHatasi, sorgu.BolgeHatasi) as h:      # kalite, eksik madde ve girdi hataları: sonuç gösterilmez
        hata_goster(sorgu.hata_sade(h), f"{type(h).__name__}: {h}")
        return

    st.header(ekran["baslik"])
    for satir in ekran["filtre_sade"]:
        st.caption(satir)
    kalite_kutusu(ekran["kalite"])

    if ekran["bos"]:
        st.warning(ekran["bos_mesaji"])
    else:
        (st.warning if ekran["kapsam_eksik"] else st.info)("\n\n".join(ekran["kapsam_sade"]))
        st.warning(ekran["sanayi_notu"])                  # karar 62: görünür, haritadan ve kartlardan önce
        kartlar = ekran["kartlar"]
        diger_goster = st.checkbox("Diğer sıralanan bölgeleri de göster", value=False, key="harita_diger")
        diger = ekran["tum_kartlar"][len(kartlar):] if diger_goster else None
        st_folium(harita.harita_olustur(kartlar, diger), height=420, use_container_width=True, returned_objects=[])
        st.caption(sorgu.OSM_ATFI)
        st.caption(sorgu.bolge_alan_cumlesi())
        ilk3 = kartlar[:3]
        for sutun, k in zip(st.columns(len(ilk3)), ilk3):
            with sutun:
                kart_ciz(k)
        if ekran["kume_bolge_sayisi"] > len(ilk3):
            st.radio("Daha fazla bölge göster", list(ADET_ETIKETLERI), horizontal=True, key="soru_adet")
        for k in kartlar[3:]:
            kisa_ciz(k)
        if kayit_acik:
            anahtar = (sehir, is_turu, tuple(ilceler), rakip)
            if st.session_state.get("son_kayit") != anahtar:     # aynı sorgu yeniden çizilince (ya da bölge sayısı değişince) tekrar kaydedilmez
                sorgu.kullanim_kaydet(ekran)
                st.session_state["son_kayit"] = anahtar

    n = ekran["notlar"]
    st.divider()
    st.warning(n["sade"])
    for satir in n["sade_ek"]:
        st.caption(satir)
    st.caption(n["kaynak"])

    if not ekran["bos"]:
        st.subheader("İsterseniz sonuçları indirin")
        st.caption(f"Dosyalar, seçimlerinize uyan bütün sıralanan bölgeleri içerir ({sorgu.tr_sayi(len(ekran['tum_kartlar']))} bölge).")
        ad = f"{sehir}_{is_turu}"
        c1, c2, c3 = st.columns(3)
        c1.download_button("Özet (sade CSV)", sorgu.sade_csv_olustur(ekran).encode("utf-8-sig"), file_name=f"{ad}_ozet.csv", mime="text/csv",
                           on_click="ignore")
        c2.download_button("Ayrıntılı CSV", sorgu.csv_olustur(ekran).encode("utf-8-sig"), file_name=f"{ad}.csv", mime="text/csv",
                           on_click="ignore")
        c3.download_button("KML (Google Earth için)", sorgu.kml_olustur(ekran).encode("utf-8"), file_name=f"{ad}.kml",
                           mime="application/vnd.google-earth.kml+xml", on_click="ignore")

    ayrintilar_bolumu(ekran)
    teknik_bolumu(ekran)


main()
