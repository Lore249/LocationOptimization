"""Faz 6.2: yerel Streamlit uygulaması (İstanbul, dört iş türü).

BAŞLATMA (proje klasöründen, yani depo kökünden):  .venv/Scripts/python.exe -I -m streamlit run app/uygulama.py
.streamlit/config.toml (adres localhost, kullanım istatistiği kapalı) yalnızca çalışma klasörü proje kökü olduğunda okunur. Başka klasörden
başlatılırsa sunucu adresi yerel olmayabilir; uygulama bunu denetler, ekranda uyarı verir ve sonuç göstermez.

Uygulama hesap ve eğitim yapmaz; hazır katmanları (data/uygulama/<şehir>/) ve sonuç JSON'larını okur. Mantık app/sorgu.py'dedir;
bu dosya yalnızca ekranı çizer. Kapsamı: göreli, açıklanabilir ön eleme ve sıralama aracı (karar 52)."""
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))       # `app` paketi (tools/harita.py ile ad çakışmasını önlemek için paket adıyla içe aktarılır)

import streamlit as st  # noqa: E402
from streamlit_folium import st_folium  # noqa: E402

from app import harita, sorgu  # noqa: E402

st.set_page_config(page_title="Lokasyon ön eleme aracı", layout="wide")


def kalite_kutusu(k):
    govde = f"**İş türü kalite etiketi: {k['duzey']}**\n\n{k['metin']}"
    if k["renk"] == "kirmizi":
        st.error(govde)
    elif k["renk"] == "turuncu":
        st.warning(govde)
    elif k["renk"] == "yesil":
        st.success(govde)
    else:
        st.info(govde)
    for satir in k["ek_satirlar"]:
        st.caption(satir)


def kart_ciz(k):
    with st.container(border=True):
        st.markdown(f"### {k['baslik']}")
        st.markdown(f"**{k['sira_metni']}**")
        if k["sehir_sira_metni"]:
            st.markdown(k["sehir_sira_metni"])
        st.caption(k["aralik_notu"])
        st.markdown(k["skor_metni"])
        st.markdown(k["ilce_metni"])
        st.caption(k["aday_hucre_metni"])
        for satir in k["kapsam"]:
            (st.warning if "kısmi kapsam" in satir else st.caption)(satir)
        st.markdown(k["rakip_metni"])
        for not_ in k["ozel_notlar"]:
            st.caption(not_)
        st.markdown("**Neden önerildi:** skora en çok katkı veren üç etken")
        for e in k["etkenler"]:
            st.markdown(f"- {e}")


def main():
    uyarilar = sorgu.sunucu_uyarilari(st.get_option("server.address"), st.get_option("browser.gatherUsageStats"))
    if uyarilar:                                   # yerel olmayan çalıştırma: sonuç gösterilmez
        for u in uyarilar:
            st.error(u)
        st.stop()
    st.title("Lokasyon ön eleme aracı")
    st.caption("Açıklanabilir ön eleme ve sıralama aracı: göreli ilgili-insan endeksi. Hesap yapmaz; hazır katmanları okur.")

    sehirler = sorgu.sehir_listesi()
    if not sehirler:
        st.error("Hazır katman bulunamadı (data/uygulama/<şehir>/). Önce tools/bolge_birlestir.py çalıştırılmalı.")
        return
    with st.sidebar:
        st.header("Seçimler")
        sehir_ad = st.selectbox("Şehir", [a for _, a in sehirler])
        sehir = next(kod for kod, a in sehirler if a == sehir_ad)
        turler = sorgu.is_turu_listesi(sehir)
        if not turler:
            st.error("Bu şehir için iş türü katmanı yok.")
            return
        tur_ad = st.selectbox("İş türü", [a for _, a in turler])
        is_turu = next(kod for kod, a in turler if a == tur_ad)
        try:
            _, _, meta = sorgu.katman_yukle(sehir, is_turu)
        except sorgu.UygulamaHatasi as h:
            st.error(str(h))
            return
        secilebilir, secilemez = sorgu.ilce_secenekleri(meta)
        etiket = {r["ad"]: (f"{r['ad']} (kısmi kapsam)" if r["durum"] == "kismi" else r["ad"]) for r in secilebilir}
        ilceler = st.multiselect("İlçe (boş bırakılırsa bütün şehir)", [r["ad"] for r in secilebilir], format_func=lambda a: etiket[a])
        if secilemez:
            st.caption("Hiç kapsanmadığı için seçilemeyen ilçe: " + ", ".join(secilemez))
        if meta["rakip_bileseni_var"]:
            rakip = st.radio("Rakip toleransı", [k for k, _ in sorgu.RAKIP_SECENEKLERI], format_func=dict(sorgu.RAKIP_SECENEKLERI).get,
                             help="Ağırlıkları değiştirmez; düşük seçilirse çevresinde market mağazası çok olan bölgeler listelenmez.")
        else:
            rakip = "yuksek"
            st.caption("Rakip toleransı bu iş türünde uygulanmaz.")
        kayit_acik = st.toggle("Kullanım kaydı (yalnızca bu bilgisayarda)", value=True,
                               help="Tarih, iş türü, ilçe süzgeci ve dönen bölgeler yerelde, git dışı data/uygulama/kullanim/ altına yazılır. "
                                    "Kişisel bilgi tutulmaz.")

    try:
        ekran = sorgu.sorgula(sehir, is_turu, ilce_adlari=ilceler, rakip_toleransi=rakip)
    except (sorgu.UygulamaHatasi, sorgu.BolgeHatasi) as h:      # kalite, eksik madde ve girdi hataları: sonuç gösterilmez
        st.error(f"Sonuç gösterilemiyor: {h}")
        return

    st.subheader(f"{ekran['sehir_adi']} / {ekran['is_turu_adi']}")
    st.markdown(ekran["filtre_ozeti"])
    with st.expander("Terimler", expanded=True):
        for t in ekran["terimler"]:
            st.markdown(f"- {t}")
    kalite_kutusu(ekran["kalite"])
    st.caption(ekran["agirlik_etiketi"])
    with st.expander("Ağırlıklar"):
        for a in ekran["agirliklar"]:
            st.markdown(f"- {a['ad']}: {sorgu.tr_ondalik(a['agirlik'], 2)} ({a['yon_metni']})")   # yön bolge_birlestir.YON_AD'dan (sorgu.yon_adi)

    if ekran["bos"]:
        st.warning(ekran["mesaj"])
    else:
        kapsam_uyarisi = any(k["kapsam_uyarisi"] for k in ekran["kartlar"])
        if kapsam_uyarisi:
            st.warning("Kapsam uyarısı: " + " ".join(s for s in ekran["kapsam"] if "kısmi kapsam" in s))
        else:
            st.info("Kapsam: " + " ".join(ekran["kapsam"]))
        st_folium(harita.harita_olustur(ekran["kartlar"]), height=420, use_container_width=True, returned_objects=[])
        st.caption(sorgu.OSM_ATFI)
        for sutun, k in zip(st.columns(len(ekran["kartlar"])), ekran["kartlar"]):
            with sutun:
                kart_ciz(k)
        if ekran["rakip_notu"]:
            st.info(ekran["rakip_notu"])
        c1, c2 = st.columns(2)
        ad = f"{sehir}_{is_turu}"
        c1.download_button("CSV indir", sorgu.csv_olustur(ekran).encode("utf-8-sig"), file_name=f"{ad}.csv", mime="text/csv")
        c2.download_button("KML indir", sorgu.kml_olustur(ekran).encode("utf-8"), file_name=f"{ad}.kml",
                           mime="application/vnd.google-earth.kml+xml")
        if kayit_acik:
            anahtar = (sehir, is_turu, tuple(ilceler), rakip, tuple(k["bolge"] for k in ekran["kartlar"]))
            if st.session_state.get("son_kayit") != anahtar:     # aynı sorgu yeniden çizilince tekrar kaydedilmez
                sorgu.kullanim_kaydet(ekran)
                st.session_state["son_kayit"] = anahtar

    n = ekran["notlar"]
    st.divider()
    st.warning(n["sinirlilik"])
    if n.get("sinirlilik_ek"):
        st.warning(n["sinirlilik_ek"])
    st.caption(n["karar39"])
    st.caption(n["kira_butce"])
    st.caption(n["aralik"])
    st.caption(n["veri_surumu"])
    for satir in n["atif"]:
        st.caption(satir)


main()
