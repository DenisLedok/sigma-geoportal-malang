"""
PRAKTIKUM M14 — Konsumsi layanan WMS GeoServer di aplikasi Streamlit (jalur kedua dari database yang sama)
Tempelkan potongan ini ke app M13 Anda (mis. sebagai tab "Layanan OGC"), atau jalankan sendiri:
    streamlit run m14_geoserver/wms_di_aplikasi.py
"""
import folium
import streamlit as st
from streamlit_folium import st_folium

GS = st.sidebar.text_input("URL GeoServer", "http://localhost:8080/geoserver")
WMS = f"{GS}/iig/wms"
st.title("Layer dari GeoServer (WMS)")
jenis = st.sidebar.selectbox("Filter zona bahaya (CQL_FILTER)", ["Banjir", "Tsunami", "Tanah Longsor"])

m = folium.Map(location=[-6.39, 113.30], zoom_start=11, tiles="OpenStreetMap")
folium.raster_layers.WmsTileLayer(url=WMS, layers="iig:tutupan_lahan", name="Tutupan lahan (WMS)",
                                  fmt="image/png", transparent=True, version="1.1.1", opacity=0.7, show=False).add_to(m)
# Parameter tambahan (cql_filter) diteruskan apa adanya ke request GetMap -> filter dijalankan di GeoServer
folium.raster_layers.WmsTileLayer(url=WMS, layers="iig:zona_bahaya", name=f"Zona {jenis} (WMS)",
                                  fmt="image/png", transparent=True, version="1.1.1", opacity=0.75,
                                  cql_filter=f"jenis_bahaya='{jenis}'").add_to(m)
for lyr in ["iig:jalan", "iig:batas_kecamatan", "iig:sekolah", "iig:fasilitas_kesehatan"]:
    folium.raster_layers.WmsTileLayer(url=WMS, layers=lyr, name=lyr, fmt="image/png",
                                      transparent=True, version="1.1.1").add_to(m)
folium.LayerControl(collapsed=False).add_to(m)
st_folium(m, height=600, use_container_width=True, returned_objects=[])
st.caption(f"Legenda: {WMS}?service=WMS&request=GetLegendGraphic&format=image/png&layer=iig:zona_bahaya")
st.image(f"{WMS}?service=WMS&version=1.1.1&request=GetLegendGraphic&format=image/png&layer=iig:zona_bahaya")
