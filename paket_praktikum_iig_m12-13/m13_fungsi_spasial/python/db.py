"""
Modul koneksi PostGIS untuk aplikasi geoportal (dipakai M12 dan M13).
Atur koneksi lewat variabel lingkungan (JANGAN menulis password di kode yang diunggah ke Git):
    Windows (PowerShell):  $env:PGPASSWORD="postgres"
    Linux/macOS        :  export PGPASSWORD=postgres
"""
import os
import streamlit as st

import geopandas as gpd
import pandas as pd
from sqlalchemy.engine import URL

DB_URL = URL.create(
    "postgresql+psycopg",
    username=os.getenv("PGUSER", "postgres"),
    password=os.getenv("PGPASSWORD"),
    host=os.getenv("PGHOST", "localhost"),
    port=int(os.getenv("PGPORT", "5432")),
    database=os.getenv("PGDATABASE", "geoportal_saya"),
)

_engine = None


def engine():
    global _engine
    if _engine is None:
        _engine = create_engine(DB_URL, pool_pre_ping=True)
    return _engine


@st.cache_data(ttl=600)
def gdf(sql: str, params: dict | None = None) -> gpd.GeoDataFrame:
    """Jalankan query yang menghasilkan kolom 'geom' -> GeoDataFrame.
    Parameter SELALU dikirim terpisah (:nama) — bukan disambung ke string SQL — untuk mencegah SQL injection."""
    with engine().connect() as con:
        return gpd.read_postgis(text(sql), con, geom_col="geom", params=params or {})


@st.cache_data(ttl=600)
def df(sql: str, params: dict | None = None) -> pd.DataFrame:
    with engine().connect() as con:
        return pd.read_sql(text(sql), con, params=params or {})