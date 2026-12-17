"""Koneksi PostgreSQL/PostGIS untuk aplikasi SIGMA.

Konfigurasi dapat dibaca dari environment variables atau Streamlit Secrets.
Jangan menyimpan kredensial database di kode sumber maupun repository.
"""

import os

import geopandas as gpd
import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


def _setting(name: str, default=None):
    """Ambil konfigurasi dari environment, lalu Streamlit Secrets."""
    value = os.getenv(name)
    if value is not None and str(value).strip():
        return value

    try:
        secrets = st.secrets
        value = secrets.get(name)
        if value is not None and str(value).strip():
            return value

        aliases = {
            "PGHOST": "host",
            "PGPORT": "port",
            "PGUSER": "username",
            "PGPASSWORD": "password",
            "PGDATABASE": "database",
        }
        section = secrets.get("postgresql", {})
        value = section.get(aliases.get(name, name)) if section else None
        if value is not None and str(value).strip():
            return value
    except Exception:
        # Secrets tidak wajib tersedia saat pengembangan lokal.
        pass

    return default


_engine = None


def engine():
    """Buat engine SQLAlchemy sekali dan gunakan kembali."""
    global _engine

    if _engine is None:
        host = _setting("PGHOST", "localhost")
        port_value = _setting("PGPORT", "5432")
        try:
            port = int(port_value)
        except (TypeError, ValueError) as exc:
            raise ValueError("PGPORT harus berupa angka, misalnya 5432.") from exc

        db_url = URL.create(
            "postgresql+psycopg",
            username=_setting("PGUSER", "postgres"),
            password=_setting("PGPASSWORD"),
            host=host,
            port=port,
            database=_setting("PGDATABASE", "geoportal_saya"),
        )

        # Neon dan database remote menggunakan SSL. Localhost tetap fleksibel.
        connect_args = {"connect_timeout": 10}
        if host not in ("localhost", "127.0.0.1", "::1"):
            connect_args["sslmode"] = "require"

        _engine = create_engine(
            db_url,
            pool_pre_ping=True,
            pool_timeout=10,
            pool_recycle=1800,
            connect_args=connect_args,
        )

    return _engine


@st.cache_data(ttl=600)
def gdf(sql: str, params: dict | None = None) -> gpd.GeoDataFrame:
    """Baca hasil kueri spasial dengan kolom geometri bernama geom."""
    with engine().connect() as con:
        return gpd.read_postgis(text(sql), con, geom_col="geom", params=params or {})


@st.cache_data(ttl=600)
def df(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Baca hasil kueri tabular. Kirim parameter terpisah dari SQL."""
    with engine().connect() as con:
        return pd.read_sql(text(sql), con, params=params or {})
