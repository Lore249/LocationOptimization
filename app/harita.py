"""Faz 6.2: uygulama haritası (folium). Yalnızca ekran verisini (app/sorgu.py `sorgula` çıktısı) çizer; hesap yapmaz.
OSM karosu yalnızca zemin görüntüsüdür (karar 9); veri olarak okunmaz. Atıf harita üzerinde ve altında yazılır."""
import folium
import h3

OSM_KARO = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_ATFI = "© OpenStreetMap contributors"
RENK = "#c0392b"


def harita_olustur(kartlar):
    """kartlar: ekran['kartlar'] (en az bir kart). Her bölge numaralı altıgen olarak çizilir; harita bölgelere sığdırılır."""
    if not kartlar:
        raise ValueError("harita için kart yok")
    lat = sum(k["lat"] for k in kartlar) / len(kartlar)
    lng = sum(k["lng"] for k in kartlar) / len(kartlar)
    m = folium.Map(location=[lat, lng], zoom_start=12, tiles=None, control_scale=True)
    folium.TileLayer(tiles=OSM_KARO, attr=OSM_ATFI, name="Harita zemini", max_zoom=19).add_to(m)
    noktalar = []
    for k in kartlar:
        halka = [[a, b] for a, b in h3.cell_to_boundary(k["bolge"])]
        noktalar += halka
        acik = f"<b>{k['sira_metni']}</b><br>{k['ilce_metni']}<br>{k['skor_metni']}"
        folium.Polygon(locations=halka, color=RENK, weight=2, fill=True, fill_color=RENK, fill_opacity=0.25,
                       tooltip=f"{k['sira_metni']} - {k['ilce']}", popup=folium.Popup(acik, max_width=320)).add_to(m)
        folium.Marker(location=[k["lat"], k["lng"]],
                      icon=folium.DivIcon(html=(f'<div style="background:{RENK};color:#fff;border-radius:50%;width:24px;height:24px;'
                                                f'text-align:center;line-height:24px;font-weight:bold;">{k["sira"]}</div>'),
                                          icon_size=(24, 24), icon_anchor=(12, 12))).add_to(m)
    m.fit_bounds([[min(p[0] for p in noktalar), min(p[1] for p in noktalar)], [max(p[0] for p in noktalar), max(p[1] for p in noktalar)]],
                 padding=(30, 30))
    return m
