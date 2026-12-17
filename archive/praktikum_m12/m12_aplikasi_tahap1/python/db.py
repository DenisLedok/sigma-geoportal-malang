
"""
Modul koneksi PostGIS untuk Geoportal Kota Malang.
Digunakan pada praktikum Minggu 12 dan 13.
Koneksi diatur melalui environment variables PostgreSQL.
"""

import os

import geopandas as gpd
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

DB_URL = URL.create(
    drivername="postgresql+psycopg",
    username=os.getenv("PGUSER", "postgres"),
    password=os.getenv("PGPASSWORD", "postgres"),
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


def gdf(sql: str, params: dict | None = None) -> gpd.GeoDataFrame:
    """Menjalankan query spasial dan menghasilkan GeoDataFrame."""
    with engine().connect() as con:
        return gpd.read_postgis(
            text(sql),
            con,
            geom_col="geom",
            params=params or {}
        )


def df(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Menjalankan query biasa dan menghasilkan DataFrame."""
    with engine().connect() as con:
        return pd.read_sql(
            text(sql),
            con,
            params=params or {}
        )
