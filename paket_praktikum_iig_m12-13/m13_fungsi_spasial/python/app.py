"""
PRAKTIKUM M13 — Mini geoportal TAHAP 2: komponen geoportal + fungsi spasial aktif
  1. Peta & filter wilayah (dari M12)        -> ST_Intersects
  2. Analisis radius layanan (klik peta)      -> ST_DWithin  (fungsi fn_fasilitas_dalam_radius)
  3. Keterpaparan bahaya                      -> ST_Intersects (fungsi fn_objek_terpapar)
  4. Tutupan lahan per kecamatan              -> ST_Intersection + ST_Area
  5. Ringkasan kecamatan (choropleth)         -> view v_ringkasan_kecamatan
  6. Katalog metadata + unduh data            -> tabel dataset_metadata

Prasyarat: m11_postgis/05_views_functions.sql sudah dijalankan.
Jalankan  : streamlit run app.py
"""
import json

import folium
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from db import df, gdf

st.set_page_config(
    page_title="Geoportal Kota Malang",
    page_icon="🗺️",
    layout="wide"
)

st.title("Geoportal Kota Malang")
st.caption("Aplikasi mini geoportal berbasis Streamlit dan PostgreSQL/PostGIS")

PUSAT = [-7.9666, 112.6326]
WARNA_KELAS = {"Rendah": "#fdd49e", "Sedang": "#fc8d59", "Tinggi": "#d7301f"}


def tombol_unduh(g, nama: str):
    """Komponen 'unduh data' geoportal: CSV atribut + GeoJSON (EPSG:4326)."""
    if g is None or len(g) == 0:
        return
    c1, c2 = st.columns(2)
    c1.download_button("⬇️ CSV", g.drop(columns="geom").to_csv(index=False).encode("utf-8"),
                       f"{nama}.csv", "text/csv", key=f"csv_{nama}")
    c2.download_button("⬇️ GeoJSON", g.to_crs(4326).to_json().encode("utf-8"),
                       f"{nama}.geojson", "application/geo+json", key=f"gj_{nama}")


def tampilkan_sql(sql: str):
    with st.expander("SQL yang dijalankan"):
        st.code(sql.strip(), language="sql")


@st.cache_data(ttl=600)
def kecamatan_4326():
    return gdf("SELECT kode_kec, nama_kec, ST_Transform(geom, 4326) AS geom FROM kecamatan")


def peta_dasar(zoom=11):
    m = folium.Map(location=PUSAT, zoom_start=zoom, tiles="OpenStreetMap", control_scale=True)
    folium.GeoJson(kecamatan_4326(), name="Kecamatan",
                   style_function=lambda f: {"color": "#444", "weight": 1, "fillOpacity": 0},
                   tooltip=folium.GeoJsonTooltip(["nama_kec"], aliases=["Kecamatan"])).add_to(m)
    return m


tab = st.tabs(["🗺️ Peta & Filter", "📍 Radius Layanan", "⚠️ Keterpaparan Bahaya",
               "🌾 Tutupan Lahan", "📊 Ringkasan Kecamatan", "📚 Katalog Metadata"])

# ======================================================================= 1. Peta & filter

# ======================================================================= 1. Peta & filter
with tab[0]:
    kec = df("""
        SELECT kode_kec, nama_kec
        FROM kecamatan
        ORDER BY nama_kec
    """)

    c1, c2 = st.columns([1, 3])

    pilih = c1.selectbox(
        "Kecamatan",
        ["(Semua)"] + kec.nama_kec.tolist(),
        key="f_kec"
    )

    kode = (
        None
        if pilih == "(Semua)"
        else kec.loc[kec.nama_kec == pilih, "kode_kec"].iloc[0]
    )

    opsi_jenjang = df("""
        SELECT DISTINCT jenjang
        FROM sekolah
        WHERE jenjang IS NOT NULL
        ORDER BY jenjang
    """)["jenjang"].tolist()

    jenjang = c1.multiselect(
        "Jenjang",
        opsi_jenjang,
        default=opsi_jenjang,
        key="f_jenjang"
    )

    SQL_FILTER = """
        SELECT
            s.id_sekolah,
            COALESCE(s.nama, 'Tanpa nama') AS nama,
            s.jenjang,
            s.tingkat_asal,
            k.nama_kec,
            ST_Transform(s.geom, 4326) AS geom
        FROM sekolah s
        JOIN kecamatan k
            ON ST_Intersects(k.geom, s.geom)
        WHERE (
            CAST(:kode AS text) IS NULL
            OR k.kode_kec = :kode
        )
        AND s.jenjang = ANY(:jenjang)
        ORDER BY s.nama
    """

    g_sek = gdf(SQL_FILTER, {
        "kode": kode,
        "jenjang": jenjang
    })

    c1.metric("Jumlah Sekolah", len(g_sek))

    m = peta_dasar()

    for _, r in g_sek.iterrows():
        folium.CircleMarker(
            [r.geom.y, r.geom.x],
            radius=5,
            color="#1f77b4",
            fill=True,
            fill_opacity=0.9,
            popup=(
                f"<b>{r['nama']}</b><br>"
                f"Jenjang: {r.jenjang}<br>"
                f"Tingkat asal: {r.tingkat_asal}<br>"
                f"Kecamatan: {r.nama_kec}"
            )
        ).add_to(m)

    if len(g_sek):
        b = g_sek.total_bounds
        m.fit_bounds([
            [b[1], b[0]],
            [b[3], b[2]]
        ])

    with c2:
        st_folium(
            m,
            height=520,
            use_container_width=True,
            returned_objects=[],
            key="peta_filter"
        )

    tampilkan_sql(SQL_FILTER)
    tombol_unduh(g_sek, "sekolah_terfilter")

# ======================================================================= 2. Radius layanan
with tab[1]:
    st.markdown("**Klik peta** untuk memilih titik, lalu atur radius. Query: `ST_DWithin(geom, titik, radius)`.")
    c1, c2 = st.columns([1, 3])
    radius = c1.slider("Radius (meter)", 250, 5000, 1500, step=250)
    titik = st.session_state.get(
    "titik_klik",
    {"lat": -7.9666, "lng": 112.6326}
)
    SQL_RADIUS = "SELECT kategori, nama, jenis, jarak_m, ST_Transform(geom, 4326) AS geom " \
                 "FROM fn_fasilitas_dalam_radius(:lon, :lat, :r)"
    hasil = gdf(SQL_RADIUS, {"lon": titik["lng"], "lat": titik["lat"], "r": radius})
    c1.metric("Sekolah dalam radius", int((hasil.kategori == "Sekolah").sum()))
    c1.metric("Faskes dalam radius", int((hasil.kategori == "Faskes").sum()))
    c1.caption(f"Titik: {titik['lat']:.5f}, {titik['lng']:.5f}")
    m = peta_dasar()
    folium.Circle([titik["lat"], titik["lng"]], radius=radius, color="#7b3294", fill=True, fill_opacity=.08).add_to(m)
    folium.Marker([titik["lat"], titik["lng"]], icon=folium.Icon(color="purple")).add_to(m)
    for _, r in hasil.iterrows():
        folium.CircleMarker([r.geom.y, r.geom.x], radius=6, fill=True, fill_opacity=.9,
                            color="#1f77b4" if r.kategori == "Sekolah" else "#d62728",
                            popup=f"<b>{r['nama']}</b><br>{r.jenis}<br>{r.jarak_m:.0f} m").add_to(m)
    with c2:
        out = st_folium(m, height=520, use_container_width=True, returned_objects=["last_clicked"], key="peta_radius")
    if out and out.get("last_clicked") and out["last_clicked"] != st.session_state.get("titik_klik"):
        st.session_state["titik_klik"] = out["last_clicked"]
        st.rerun()
    st.dataframe(hasil.drop(columns="geom"), width="stretch", hide_index=True)
    tampilkan_sql(SQL_RADIUS)
    tombol_unduh(hasil, "fasilitas_dalam_radius")

# ======================================================================= 3. Keterpaparan bahaya

# ======================================================================= 3. Keterpaparan bahaya
with tab[2]:
    st.info(
        "Analisis menampilkan sekolah dan fasilitas kesehatan "
        "yang beririsan dengan zona permasalahan."
    )

    c1, c2 = st.columns([1, 3])

    opsi_masalah = df("""
        SELECT DISTINCT
            COALESCE(
                NULLIF(BTRIM(permasalahan), ''),
                'Tidak ada keterangan'
            ) AS masalah
        FROM zona_bahaya
        ORDER BY masalah
    """)["masalah"].tolist()

    masalah = c1.selectbox(
        "Jenis permasalahan",
        opsi_masalah
    )

    SQL_ZONA = """
        SELECT
            id,
            COALESCE(
                NULLIF(BTRIM(permasalahan), ''),
                'Tidak ada keterangan'
            ) AS permasalahan,
            kecamatan,
            kelurahan,
            tahun,
            luas_ha,
            ST_Transform(geom, 4326) AS geom
        FROM zona_bahaya
        WHERE COALESCE(
            NULLIF(BTRIM(permasalahan), ''),
            'Tidak ada keterangan'
        ) = :masalah
    """

    zona = gdf(SQL_ZONA, {"masalah": masalah})

    SQL_PAPAR = """
        SELECT
            kategori,
            nama,
            jenis,
            permasalahan,
            kode_kec,
            ST_Transform(geom, 4326) AS geom
        FROM fn_objek_terpapar(:masalah)
        ORDER BY kategori, nama
    """

    papar = gdf(SQL_PAPAR, {"masalah": masalah})

    c1.metric(
        "Sekolah terpapar",
        int((papar.kategori == "Sekolah").sum())
    )

    c1.metric(
        "Faskes terpapar",
        int((papar.kategori == "Faskes").sum())
    )

    c1.metric(
        "Jumlah zona",
        len(zona)
    )

    c1.metric(
        "Luas zona (ha)",
        f"{zona.luas_ha.fillna(0).sum():,.1f}".replace(",", ".")
    )

    m = peta_dasar()

    if len(zona):
        folium.GeoJson(
            zona,
            name="Zona Permasalahan",
            style_function=lambda f: {
                "color": "#d62728",
                "weight": 1,
                "fillColor": "#ff6666",
                "fillOpacity": 0.35
            },
            tooltip=folium.GeoJsonTooltip(
                fields=["permasalahan", "kecamatan", "kelurahan", "luas_ha"],
                aliases=[
                    "Permasalahan",
                    "Kecamatan",
                    "Kelurahan",
                    "Luas (ha)"
                ]
            )
        ).add_to(m)

    for _, r in papar.iterrows():
        warna = "blue" if r.kategori == "Sekolah" else "red"

        folium.Marker(
            [r.geom.y, r.geom.x],
            tooltip=f"{r['nama']} ({r.kategori})",
            popup=(
                f"<b>{r['nama'] or 'Tanpa nama'}</b><br>"
                f"Kategori: {r.kategori}<br>"
                f"Jenis: {r.jenis or '-'}<br>"
                f"Permasalahan: {r.permasalahan}<br>"
                f"Kode kecamatan: {r.kode_kec or '-'}"
            ),
            icon=folium.Icon(color=warna)
        ).add_to(m)

    with c2:
        st_folium(
            m,
            height=520,
            use_container_width=True,
            returned_objects=[],
            key="peta_bahaya"
        )

    st.subheader("Daftar objek terpapar")
    st.dataframe(
        papar.drop(columns="geom"),
        use_container_width=True,
        hide_index=True
    )

    tampilkan_sql(SQL_ZONA + ";\n" + SQL_PAPAR)
    tombol_unduh(papar, "objek_terpapar")
# ======================================================================= 4. Tutupan lahan

# ======================================================================= 4. Tutupan lahan
with tab[3]:
    SQL_TL = """
        SELECT
            nama_kec,
            kelas,
            luas_ha
        FROM v_tutupan_per_kecamatan
        ORDER BY nama_kec, kelas
    """

    tl = df(SQL_TL)

    opsi_kelas = sorted(tl.kelas.dropna().unique().tolist())

    kelas_default = [
        x for x in ["Sawah", "Permukiman", "Hutan Kota"]
        if x in opsi_kelas
    ]

    kelas = st.multiselect(
        "Kelas tutupan lahan",
        opsi_kelas,
        default=kelas_default
    )

    piv = tl[tl.kelas.isin(kelas)].pivot_table(
        index="nama_kec",
        columns="kelas",
        values="luas_ha",
        fill_value=0
    )

    if not piv.empty:
        st.bar_chart(
            piv,
            y_label="Luas (ha)",
            stack=False
        )
        st.dataframe(
            piv.round(2),
            use_container_width=True
        )
    else:
        st.warning("Pilih minimal satu kelas tutupan lahan.")

    st.divider()
    st.subheader("Analisis kedekatan sawah dengan badan sungai")

    SQL_SAWAH = """
        WITH sawah AS (
            SELECT ST_Union(geom) AS geom
            FROM tutupan_lahan
            WHERE kelas = 'Sawah'
        ),
        badan_sungai AS (
            SELECT ST_Union(ST_Buffer(geom, :jarak)) AS geom
            FROM tutupan_lahan
            WHERE kelas = 'Badan Sungai'
        )
        SELECT
            round((ST_Area(sawah.geom) / 10000)::numeric, 2)
                AS luas_sawah_ha,
            round((
                ST_Area(
                    ST_Intersection(sawah.geom, badan_sungai.geom)
                ) / 10000
            )::numeric, 2) AS dekat_air_ha
        FROM sawah, badan_sungai
        WHERE sawah.geom IS NOT NULL
          AND badan_sungai.geom IS NOT NULL
    """

    jarak = st.slider(
        "Jarak maksimum dari badan sungai (meter)",
        100, 2000, 500, step=100
    )

    r = df(
        SQL_SAWAH,
        {"jarak": jarak}
    ).iloc[0]

    luas_sawah = float(r.luas_sawah_ha or 0)
    dekat_air = float(r.dekat_air_ha or 0)

    persentase = (
        100 * dekat_air / luas_sawah
        if luas_sawah > 0 else 0
    )

    st.metric(
        f"Sawah dalam jarak {jarak} m dari badan sungai",
        f"{dekat_air:,.2f} ha".replace(",", "."),
        f"{persentase:.1f}% dari {luas_sawah:,.2f} ha".replace(",", ".")
    )

    st.caption(
        "Analisis menggunakan buffer poligon kelas Badan Sungai "
        "pada tabel tutupan_lahan. Hasil menunjukkan kedekatan "
        "spasial, bukan jarak jaringan aliran sungai."
    )

    tampilkan_sql(SQL_TL + ";\n" + SQL_SAWAH)

    st.download_button(
        "⬇️ CSV tutupan per kecamatan",
        tl.to_csv(index=False).encode("utf-8"),
        "tutupan_per_kecamatan.csv",
        "text/csv"
    )

# ======================================================================= 5. Ringkasan kecamatan

# ======================================================================= 5. Ringkasan kecamatan
with tab[4]:
    SQL_RINGKASAN = """
        SELECT
            kode_kec,
            nama_kec,
            luas_km2,
            jumlah_penduduk,
            kepadatan_jiwa_km2,
            jumlah_sekolah,
            jumlah_faskes,
            penduduk_per_faskes,
            ST_Transform(geom, 4326) AS geom
        FROM v_ringkasan_kecamatan
        ORDER BY nama_kec
    """

    rk = gdf(SQL_RINGKASAN)

    indikator_opsi = {
        "Jumlah penduduk": "jumlah_penduduk",
        "Kepadatan penduduk (jiwa/km²)": "kepadatan_jiwa_km2",
        "Jumlah sekolah": "jumlah_sekolah",
        "Jumlah fasilitas kesehatan": "jumlah_faskes",
        "Penduduk per fasilitas kesehatan": "penduduk_per_faskes"
    }

    label = st.selectbox(
        "Indikator",
        list(indikator_opsi.keys())
    )

    indikator = indikator_opsi[label]

    m = folium.Map(
        location=PUSAT,
        zoom_start=11,
        tiles="OpenStreetMap",
        control_scale=True
    )

    folium.Choropleth(
        geo_data=rk,
        data=rk.drop(columns="geom"),
        columns=["kode_kec", indikator],
        key_on="feature.properties.kode_kec",
        fill_color="YlOrRd",
        fill_opacity=0.75,
        line_opacity=0.6,
        legend_name=label,
        nan_fill_color="lightgray"
    ).add_to(m)

    folium.GeoJson(
        rk,
        name="Batas Kecamatan",
        style_function=lambda f: {
            "fillOpacity": 0,
            "color": "#444444",
            "weight": 1
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["nama_kec", indikator],
            aliases=["Kecamatan", label]
        )
    ).add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)

    st_folium(
        m,
        height=480,
        use_container_width=True,
        returned_objects=[],
        key="peta_ringkas"
    )

    st.subheader("Tabel Ringkasan Kecamatan")

    st.dataframe(
        rk.drop(columns="geom"),
        use_container_width=True,
        hide_index=True
    )

    tampilkan_sql(SQL_RINGKASAN)

    st.info(
        "Jumlah fasilitas kesehatan saja belum cukup untuk "
        "menilai kecukupan layanan. Analisis lebih lanjut "
        "memerlukan data kapasitas fasilitas dan populasi."
    )

# ======================================================================= 6. Katalog metadata

# ======================================================================= 6. Katalog metadata
with tab[5]:
    SQL_META = """
        SELECT *
        FROM dataset_metadata
        ORDER BY dataset_id
    """

    meta = df(SQL_META)

    kolom_tampil = [
        "dataset_id",
        "judul",
        "nama_tabel",
        "tipe_geometri",
        "tahun_data",
        "lisensi"
    ]

    st.subheader("Katalog Dataset")

    st.dataframe(
        meta[kolom_tampil],
        use_container_width=True,
        hide_index=True
    )

    pilihan = {
        f"{row.dataset_id} — {row.judul}": row.dataset_id
        for _, row in meta.iterrows()
    }

    pilih = st.selectbox(
        "Pilih dataset untuk melihat metadata",
        list(pilihan.keys())
    )

    dataset_id = pilihan[pilih]
    d = meta[meta.dataset_id == dataset_id].iloc[0]

    st.subheader(str(d.judul))
    st.write(d.abstrak if pd.notna(d.abstrak) else "Tidak tersedia.")

    elemen = [
        "Produsen",
        "Kontak",
        "Tahun data",
        "Tanggal rilis",
        "Periode pembaruan",
        "CRS",
        "Skala/resolusi",
        "Format distribusi",
        "Kualitas",
        "Lisensi",
        "Atribusi",
        "Batasan penggunaan",
        "Layanan WMS",
        "Layanan WFS"
    ]

    nilai = [
        d.produsen,
        d.kontak,
        d.tahun_data,
        d.tanggal_rilis,
        f"EPSG:{d.crs_epsg}" if pd.notna(d.crs_epsg) else None,
        d.skala_resolusi,
        d.format_distribusi,
        d.kualitas_catatan,
        d.lisensi,
        d.atribusi,
        d.batasan_penggunaan,
        d.layanan_wms,
        d.layanan_wfs
    ]

    # Tambahkan metadata ke dalam tabel detail.
    nilai = [
        d.produsen,
        d.kontak,
        d.tahun_data,
        d.tanggal_rilis,
        d.periode_pembaruan,
        f"EPSG:{d.crs_epsg}" if pd.notna(d.crs_epsg) else None,
        d.skala_resolusi,
        d.format_distribusi,
        d.kualitas_catatan,
        d.lisensi,
        d.atribusi,
        d.batasan_penggunaan,
        d.layanan_wms,
        d.layanan_wfs
    ]

    st.table(
        pd.DataFrame({
            "Elemen": elemen,
            "Nilai": [
                str(v) if pd.notna(v) and str(v).strip() else "-"
                for v in nilai
            ]
        })
    )

    st.download_button(
        "⬇️ Unduh Metadata (JSON)",
        json.dumps(
            d.dropna().to_dict(),
            default=str,
            indent=2,
            ensure_ascii=False
        ).encode("utf-8"),
        f"{dataset_id}.json",
        "application/json"
    )

    tampilkan_sql(SQL_META)
