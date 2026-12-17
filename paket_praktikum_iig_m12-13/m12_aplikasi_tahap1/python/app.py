
"""
PRAKTIKUM MINGGU 12
Aplikasi Mini Geoportal Kota Malang
Streamlit + Folium + PostgreSQL/PostGIS
"""

import html

import folium
import streamlit as st
from streamlit_folium import st_folium

from db import df, gdf


# ---------------------------------------------------------
# KONFIGURASI HALAMAN
# ---------------------------------------------------------

st.set_page_config(
    page_title="Geoportal Kota Malang",
    page_icon="🗺️",
    layout="wide"
)

st.title("Geoportal Kota Malang")
st.caption(
    "Aplikasi mini geoportal berbasis Streamlit, Folium, dan PostgreSQL/PostGIS"
)

TAHUN_PENDUDUK = 2020


# ---------------------------------------------------------
# DATA KECAMATAN DAN KATEGORI
# ---------------------------------------------------------

@st.cache_data(ttl=600)
def daftar_kecamatan():
    return df("""
        SELECT kode_kec, nama_kec
        FROM kecamatan
        ORDER BY nama_kec
    """)


@st.cache_data(ttl=600)
def daftar_jenjang():
    hasil = df("""
        SELECT DISTINCT jenjang
        FROM sekolah
        WHERE jenjang IS NOT NULL
        ORDER BY jenjang
    """)
    return hasil["jenjang"].tolist()

@st.cache_data(ttl=600)
def daftar_jenis_faskes():
    hasil = df("""
        SELECT DISTINCT jenis_asal
        FROM fasilitas_kesehatan
        WHERE jenis_asal IS NOT NULL
        ORDER BY jenis_asal
    """)
    return hasil["jenis_asal"].tolist()


# ---------------------------------------------------------
# QUERY KECAMATAN DAN PENDUDUK
# ---------------------------------------------------------

@st.cache_data(ttl=600)
def ambil_kecamatan(kode: str | None):
    return gdf("""
        SELECT
            k.kode_kec,
            k.nama_kec,
            k.luas_km2,
            COALESCE(p.jumlah_penduduk, 0) AS jumlah_penduduk,
            ST_Transform(k.geom, 4326) AS geom
        FROM kecamatan k
        LEFT JOIN penduduk_kecamatan p
            ON k.kode_kec = p.kode_kec
            AND p.tahun = :tahun
        WHERE (
            CAST(:kode AS text) IS NULL
            OR k.kode_kec = :kode
        )
        ORDER BY k.nama_kec
    """, {
        "kode": kode,
        "tahun": TAHUN_PENDUDUK
    })


# ---------------------------------------------------------
# QUERY SEKOLAH DAN FASILITAS KESEHATAN
# ---------------------------------------------------------

@st.cache_data(ttl=600)
def ambil_titik(tabel: str, kode: str | None, jenis: list[str]):

    # Daftar putih nama tabel dan kolom untuk mencegah
    # nama tabel berasal dari input bebas pengguna.
    konfigurasi = {
        "sekolah": "jenjang",
        "fasilitas_kesehatan": "jenis_asal"
    }

    if tabel not in konfigurasi:
        raise ValueError("Tabel tidak diizinkan")

    kolom_jenis = konfigurasi[tabel]

    sql = f"""
        SELECT
            COALESCE(t.nama, 'Tanpa nama') AS nama,
            t.{kolom_jenis} AS jenis,
            k.nama_kec,
            ST_Transform(t.geom, 4326) AS geom
        FROM {tabel} t
        JOIN kecamatan k
            ON ST_Intersects(k.geom, t.geom)
        WHERE (
            CAST(:kode AS text) IS NULL
            OR k.kode_kec = :kode
        )
        AND t.{kolom_jenis} = ANY(:jenis)
    """

    return gdf(sql, {
        "kode": kode,
        "jenis": jenis
    })

# ---------------------------------------------------------
# QUERY ZONA BAHAYA
# ---------------------------------------------------------

@st.cache_data(ttl=600)
def daftar_kategori_bahaya():
    hasil = df("""
        SELECT DISTINCT
            COALESCE(
                NULLIF(BTRIM(permasalahan), ''),
                'Tidak ada keterangan'
            ) AS kategori
        FROM zona_bahaya
        ORDER BY kategori
    """)
    return hasil["kategori"].tolist()


@st.cache_data(ttl=600)
def ambil_zona_bahaya(
    kode: str | None,
    kategori: list[str]
):
    return gdf("""
        SELECT
            z.id,
            COALESCE(
                NULLIF(BTRIM(z.permasalahan), ''),
                'Tidak ada keterangan'
            ) AS kategori,
            z.kelurahan,
            z.tahun,
            z.luas_ha,
            k.nama_kec,
            ST_Transform(z.geom, 4326) AS geom
        FROM zona_bahaya z
        JOIN kecamatan k
            ON ST_Intersects(k.geom, z.geom)
        WHERE (
            CAST(:kode AS text) IS NULL
            OR k.kode_kec = :kode
        )
        AND COALESCE(
            NULLIF(BTRIM(z.permasalahan), ''),
            'Tidak ada keterangan'
        ) = ANY(:kategori)
    """, {
        "kode": kode,
        "kategori": kategori
    })
# ---------------------------------------------------------
# QUERY JARINGAN JALAN
# ---------------------------------------------------------

@st.cache_data(ttl=600)
def ambil_jalan(kode: str | None):
    return gdf("""
        SELECT
            t.nama,
            ST_Transform(
                ST_CollectionExtract(
                    ST_Intersection(t.geom, k.geom), 2
                ),
                4326
            ) AS geom
        FROM jalan t
        JOIN kecamatan k
            ON ST_Intersects(k.geom, t.geom)
        WHERE (
            CAST(:kode AS text) IS NULL
            OR k.kode_kec = :kode
        )
    """, {
        "kode": kode
    })


# ---------------------------------------------------------
# SIDEBAR FILTER
# ---------------------------------------------------------

kec = daftar_kecamatan()
opsi_jenjang = daftar_jenjang()
opsi_faskes = daftar_jenis_faskes()
opsi_bahaya = daftar_kategori_bahaya()

with st.sidebar:
    st.header("Filter Data")

    pilih = st.selectbox(
        "Pilih Kecamatan",
        ["(Semua Kecamatan)"] + kec.nama_kec.tolist()
    )

    kode = (
        None
        if pilih == "(Semua Kecamatan)"
        else kec.loc[
            kec.nama_kec == pilih, "kode_kec"
        ].iloc[0]
    )

    jenjang = st.multiselect(
        "Jenjang Sekolah",
        opsi_jenjang,
        default=opsi_jenjang
    )

    jenis_fk = st.multiselect(
        "Kategori Fasilitas Kesehatan",
        opsi_faskes,
        default=opsi_faskes
    )

    kategori_bahaya = st.multiselect(
        "Kategori Zona Bahaya",
        opsi_bahaya,
        default=opsi_bahaya
    )

    st.subheader("Layer Peta")

    tampil_jalan = st.checkbox(
        "Jaringan Jalan",
        value=True
    )


# ---------------------------------------------------------
# PENGAMBILAN DATA
# ---------------------------------------------------------

g_kec = ambil_kecamatan(kode)

g_sek = ambil_titik(
    "sekolah",
    kode,
    jenjang
)

g_fk = ambil_titik(
    "fasilitas_kesehatan",
    kode,
    jenis_fk
)

g_bahaya = ambil_zona_bahaya(
    kode,
    kategori_bahaya
)


# ---------------------------------------------------------
# RINGKASAN DATA
# ---------------------------------------------------------

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Jumlah Kecamatan",
    len(g_kec)
)

c2.metric(
    f"Penduduk ({TAHUN_PENDUDUK})",
    f"{int(g_kec.jumlah_penduduk.sum()):,}".replace(",", ".")
)

c3.metric(
    "Jumlah Sekolah",
    len(g_sek)
)

c4.metric(
    "Fasilitas Kesehatan",
    len(g_fk)
)


# ---------------------------------------------------------
# PETA INTERAKTIF
# ---------------------------------------------------------

minx, miny, maxx, maxy = g_kec.total_bounds

m = folium.Map(
    tiles="OpenStreetMap",
    control_scale=True
)

m.fit_bounds([
    [miny, minx],
    [maxy, maxx]
])


# Layer kecamatan
folium.GeoJson(
    g_kec,
    name="Batas Kecamatan",
    style_function=lambda f: {
        "color": "#333333",
        "weight": 1.5,
        "fillOpacity": 0.05
    },
    tooltip=folium.GeoJsonTooltip(
        fields=[
            "nama_kec",
            "luas_km2",
            "jumlah_penduduk"
        ],
        aliases=[
            "Kecamatan",
            "Luas (km²)",
            "Penduduk (2020)"
        ]
    )
).add_to(m)


# Layer jalan
if tampil_jalan:
    folium.GeoJson(
        ambil_jalan(kode),
        name="Jaringan Jalan",
        style_function=lambda f: {
            "color": "#888888",
            "weight": 1
        }
    ).add_to(m)

# Layer zona bahaya
fg_bahaya = folium.FeatureGroup(
    name="Zona Bahaya",
    show=True
)

for _, r in g_bahaya.iterrows():
    kategori = html.escape(str(r["kategori"]))
    kecamatan = html.escape(str(r["nama_kec"]))
    kelurahan = html.escape(str(r["kelurahan"] or "-"))

    folium.GeoJson(
        r["geom"],
        style_function=lambda f: {
            "color": "#ff0000",
            "weight": 1.5,
            "fillColor": "#ff3333",
            "fillOpacity": 0.35
        },
        tooltip=f"Kategori: {kategori}",
        popup=folium.Popup(
            f"<b>Zona Bahaya</b><br>"
            f"Permasalahan: {kategori}<br>"
            f"Kecamatan: {kecamatan}<br>"
            f"Kelurahan: {kelurahan}",
            max_width=300
        )
    ).add_to(fg_bahaya)

fg_bahaya.add_to(m)

# Layer sekolah
fg_sekolah = folium.FeatureGroup(
    name="Sekolah"
)

for _, r in g_sek.iterrows():
    nama = html.escape(str(r["nama"]))
    jenis = html.escape(str(r["jenis"]))
    kecamatan = html.escape(str(r["nama_kec"]))

    folium.CircleMarker(
        location=[r.geom.y, r.geom.x],
        radius=5,
        color="#1f77b4",
        fill=True,
        fill_opacity=0.9,
        popup=folium.Popup(
            f"<b>{nama}</b><br>"
            f"Jenjang: {jenis}<br>"
            f"Kecamatan: {kecamatan}",
            max_width=250
        )
    ).add_to(fg_sekolah)

fg_sekolah.add_to(m)


# Layer fasilitas kesehatan
fg_faskes = folium.FeatureGroup(
    name="Fasilitas Kesehatan"
)

for _, r in g_fk.iterrows():
    nama = html.escape(str(r["nama"]))
    jenis = html.escape(str(r["jenis"]))
    kecamatan = html.escape(str(r["nama_kec"]))

    folium.CircleMarker(
        location=[r.geom.y, r.geom.x],
        radius=5,
        color="#d62728",
        fill=True,
        fill_opacity=0.9,
        popup=folium.Popup(
            f"<b>{nama}</b><br>"
            f"Kategori: {jenis}<br>"
            f"Kecamatan: {kecamatan}",
            max_width=250
        )
    ).add_to(fg_faskes)

fg_faskes.add_to(m)


# Kontrol layer peta
folium.LayerControl(
    collapsed=False
).add_to(m)


# Menampilkan peta pada Streamlit
st.subheader("Peta Interaktif Kota Malang")

st_folium(
    m,
    height=560,
    use_container_width=True,
    returned_objects=[]
)


# ---------------------------------------------------------
# TABEL HASIL QUERY
# ---------------------------------------------------------

with st.expander("Tabel Data Sekolah"):
    st.dataframe(
        g_sek.drop(columns="geom"),
        use_container_width=True
    )

with st.expander("Tabel Fasilitas Kesehatan"):
    st.dataframe(
        g_fk.drop(columns="geom"),
        use_container_width=True
    )

with st.expander("Tabel Ringkasan Kecamatan"):
    st.dataframe(
        g_kec.drop(columns="geom"),
        use_container_width=True
    )
