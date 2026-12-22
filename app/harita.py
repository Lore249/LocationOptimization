"""Faz 6.2 ve 6.2d: uygulama haritası (folium). Yalnızca ekran verisini (app/sorgu.py `sorgula` çıktısı) çizer; hesap yapmaz.
Varsayılan olarak yalnızca gösterilen bölgeler (3, 10 ya da 20) numaralı çizilir; isteğe bağlı olarak süzgece uyan diğer sıralanan bölgeler
numarasız ve soluk gösterilir. Açıklama balonları sade metin taşır (teknik terim yok).
OSM karosu yalnızca zemin görüntüsüdür (karar 9); veri olarak okunmaz. Atıf harita üzerinde ve altında yazılır."""
import html

import folium
import h3

OSM_KARO = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
OSM_ATFI = "© OpenStreetMap contributors"
RENK = "#c0392b"
SOLUK_RENK = "#7f8c8d"


def _halka(bolge):
    return [[a, b] for a, b in h3.cell_to_boundary(bolge)]


def harita_olustur(kartlar, diger=None):
    """kartlar: ekran['kartlar'] (en az bir kart); her bölge numaralı altıgen olarak çizilir, harita bunlara sığdırılır.
    diger: ekran['tum_kartlar'] içinden gösterilmeyen bölgeler (isteğe bağlı); numarasız, soluk altıgenler."""
    if not kartlar:
        raise ValueError("harita için kart yok")
    lat = sum(k["lat"] for k in kartlar) / len(kartlar)
    lng = sum(k["lng"] for k in kartlar) / len(kartlar)
    m = folium.Map(location=[lat, lng], zoom_start=12, tiles=None, control_scale=True)
    folium.TileLayer(tiles=OSM_KARO, attr=OSM_ATFI, name="Harita zemini", max_zoom=19).add_to(m)
    if diger:
        ozellikler = [{"type": "Feature", "properties": {},
                       "geometry": {"type": "Polygon", "coordinates": [[[b, a] for a, b in _halka(k["bolge"])]]}} for k in diger]
        folium.GeoJson({"type": "FeatureCollection", "features": ozellikler},
                       style_function=lambda _: {"color": SOLUK_RENK, "weight": 1, "fillColor": SOLUK_RENK, "fillOpacity": 0.12},
                       name="Diğer sıralanan bölgeler").add_to(m)
    noktalar = []
    for k in kartlar:
        halka = _halka(k["bolge"])
        noktalar += halka
        acik = f"<b>{html.escape(k['baslik'])}</b><br>{html.escape(k['sira_cumleleri'][0])}<br>{html.escape(k['gerekce'])}"
        folium.Polygon(locations=halka, color=RENK, weight=2, fill=True, fill_color=RENK, fill_opacity=0.25,
                       tooltip=k["baslik"], popup=folium.Popup(acik, max_width=320)).add_to(m)
        folium.Marker(location=[k["lat"], k["lng"]],
                      icon=folium.DivIcon(html=(f'<div style="background:{RENK};color:#fff;border-radius:50%;width:24px;height:24px;'
                                                f'text-align:center;line-height:24px;font-weight:bold;">{k["no"]}</div>'),
                                          icon_size=(24, 24), icon_anchor=(12, 12))).add_to(m)
    m.fit_bounds([[min(p[0] for p in noktalar), min(p[1] for p in noktalar)], [max(p[0] for p in noktalar), max(p[1] for p in noktalar)]],
                 padding=(30, 30))
    return m
