"""Koneksi PostgreSQL/PostGIS untuk aplikasi SIGMA.

Atur PGHOST, PGPORT, PGUSER, PGPASSWORD, dan PGDATABASE lewat variabel
lingkungan atau sebagai entri tingkat atas di Streamlit Secrets.
Jangan simpan kata sandi di kode atau repository.
"""

import os

import geopandas as gpd
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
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
    """Baca hasil kueri spasial dengan kolom geometri bernama geom."""
    with engine().connect() as con:
        return gpd.read_postgis(text(sql), con, geom_col="geom", params=params or {})


@st.cache_data(ttl=600)
def df(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Baca hasil kueri tabular. Kirim parameter secara terpisah dari SQL."""
    with engine().connect() as con:
        return pd.read_sql(text(sql), con, params=params or {})
