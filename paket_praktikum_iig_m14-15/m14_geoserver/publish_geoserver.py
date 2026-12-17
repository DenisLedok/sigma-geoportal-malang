
"""
PRAKTIKUM M14 — Otomatisasi publikasi GeoServer REST API
Data: Kota Malang

Fitur:
1. Memeriksa workspace iig.
2. Menggunakan store PostGIS postgis_geoportal.
3. Memublikasikan layer kecamatan, sekolah, dan zona_bahaya.
4. Mengunggah dan memasang SLD Kota Malang.
5. Opsional: memublikasikan DEMNAS Kota Malang.
6. Memeriksa objek yang sudah ada agar tidak membuat duplikat.

Instalasi:
    pip install requests

Jalankan:
    python publish_geoserver.py

Dengan DEM:
    python publish_geoserver.py --dem
"""

import argparse
import os
from pathlib import Path

import requests


# =====================================================
# 1. KONFIGURASI
# =====================================================

p = argparse.ArgumentParser(
    description="Publikasi data Kota Malang ke GeoServer"
)

p.add_argument(
    "--gs",
    default="http://localhost:8080/geoserver"
)

p.add_argument("--user", default="admin")

p.add_argument(
    "--password",
    default=os.getenv("GS_PASSWORD", "geoserver")
)

p.add_argument("--ws", default="iig")

p.add_argument("--store", default="postgis_geoportal")

p.add_argument(
    "--dem",
    action="store_true",
    help="Publikasikan DEMNAS Kota Malang"
)

a = p.parse_args()

REST = f"{a.gs}/rest"

S = requests.Session()
S.auth = (a.user, a.password)

JSON = {
    "Content-Type": "application/json",
    "Accept": "application/json"
}

HERE = Path(__file__).resolve().parent

# Folder SLD Kota Malang
SLD_DIR = HERE / "sld_malang"

# Lokasi DEMNAS
DEM_FILE = Path(
    r"C:\iig\data\data_mentah\demnas.tif"
)

# Store DEM yang sudah digunakan
DEM_STORE = "dem_saya"
DEM_LAYER = "demnas"


# =====================================================
# 2. KONFIGURASI DATABASE
# =====================================================

DB = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": os.getenv("PGPORT", "5432"),
    "database": os.getenv("PGDATABASE", "geoportal_saya"),
    "user": os.getenv("PGUSER", "postgres"),
    "passwd": os.getenv("PGPASSWORD", "")
}


# =====================================================
# 3. KONFIGURASI LAYER KOTA MALANG
# =====================================================

# nama layer:
# (nama tabel, judul, abstrak, keywords, file SLD, nama style)

LAYERS = {
    "kecamatan": (
        "kecamatan",
        "Batas Kecamatan Kota Malang",
        "Batas administrasi kecamatan di Kota Malang.",
        ["administrasi", "kecamatan", "Kota Malang"],
        "batas_kecamatan.sld",
        "batas_kecamatan"
    ),

    "sekolah": (
        "sekolah",
        "Persebaran Sekolah Kota Malang",
        "Distribusi fasilitas pendidikan di Kota Malang.",
        ["pendidikan", "sekolah", "Kota Malang"],
        "sekolah.sld",
        "sekolah"
    ),

    "zona_bahaya": (
        "zona_bahaya",
        "Zona Bahaya Kota Malang",
        "Sebaran zona bahaya pada wilayah Kota Malang.",
        ["kebencanaan", "zona bahaya", "Kota Malang"],
        "zona_bahaya.sld",
        "zona_bahaya"
    )
}


# =====================================================
# 4. FUNGSI PEMBANTU
# =====================================================

def ada(url):
    """Memeriksa apakah resource GeoServer tersedia."""
    r = S.get(
        url,
        headers={"Accept": "application/json"}
    )
    return r.status_code == 200


def cek(r, kegiatan):
    """Memeriksa hasil permintaan REST API."""
    if r.status_code >= 300:
        raise SystemExit(
            f"GAGAL {kegiatan}: HTTP {r.status_code}\n"
            f"{r.text[:1000]}"
        )

    print(f"  [OK] {kegiatan}")


# =====================================================
# 5. MEMERIKSA GEOSERVER
# =====================================================

print("\n=== 1. PEMERIKSAAN GEOSERVER ===")

r = S.get(f"{REST}/about/version.json")

if r.status_code != 200:
    raise SystemExit(
        "GeoServer tidak dapat diakses. "
        "Periksa apakah GeoServer berjalan dan password benar."
    )

ver = [
    x for x in r.json()["about"]["resource"]
    if x["@name"] == "GeoServer"
][0]["Version"]

print(f"GeoServer versi {ver}")
print(f"Alamat: {a.gs}")


# =====================================================
# 6. WORKSPACE
# =====================================================

print("\n=== 2. WORKSPACE ===")

if ada(f"{REST}/workspaces/{a.ws}"):
    print(f"  Workspace {a.ws} sudah tersedia.")
else:
    r = S.post(
        f"{REST}/workspaces",
        json={"workspace": {"name": a.ws}},
        headers=JSON
    )

    cek(r, f"Membuat workspace {a.ws}")


# =====================================================
# 7. STORE POSTGIS
# =====================================================

print("\n=== 3. STORE POSTGIS ===")

STORE_URL = (
    f"{REST}/workspaces/{a.ws}/datastores/{a.store}"
)

if ada(STORE_URL):
    print(f"  Store {a.store} sudah tersedia.")
    print(f"  Menggunakan database {DB['database']} yang telah dikonfigurasi.")
else:
    if not DB["passwd"]:
        raise SystemExit(
            "PGPASSWORD belum diatur. Atur password PostgreSQL "
            "pada terminal sebelum membuat store baru."
        )

    entries = [
        {"@key": k, "$": v}
        for k, v in {
            "dbtype": "postgis",
            "host": DB["host"],
            "port": DB["port"],
            "database": DB["database"],
            "schema": "public",
            "user": DB["user"],
            "passwd": DB["passwd"],
            "Expose primary keys": "true",
            "Loose bbox": "true",
            "Estimated extends": "false"
        }.items()
    ]

    body = {
        "dataStore": {
            "name": a.store,
            "description": "PostGIS Geoportal Kota Malang",
            "connectionParameters": {
                "entry": entries
            }
        }
    }

    r = S.post(
        f"{REST}/workspaces/{a.ws}/datastores",
        json=body,
        headers=JSON
    )

    cek(r, f"Membuat store {a.store}")


# =====================================================
# 8. PUBLIKASI LAYER
# =====================================================

print("\n=== 4. PUBLIKASI LAYER KOTA MALANG ===")

FT_URL = (
    f"{REST}/workspaces/{a.ws}/datastores/"
    f"{a.store}/featuretypes"
)

for nama, data in LAYERS.items():

    tabel, judul, abstrak, keywords, _, _ = data

    feature_url = f"{FT_URL}/{nama}"
    layer_url = f"{REST}/layers/{a.ws}:{nama}"

    if ada(feature_url):
        print(f"  Layer {a.ws}:{nama} sudah tersedia.")
        continue

    if ada(layer_url):
        raise SystemExit(
            f"Layer {a.ws}:{nama} sudah ada, tetapi bukan "
            f"feature type pada store {a.store}. "
            "Periksa konfigurasi layer di GeoServer."
        )

    body = {
        "featureType": {
            "name": nama,
            "nativeName": tabel,
            "title": judul,
            "abstract": abstrak,
            "keywords": {
                "string": keywords + ["IIG", "WMS", "WFS"]
            },
            "srs": "EPSG:32749",
            "projectionPolicy": "FORCE_DECLARED",
            "enabled": True
        }
    }

    r = S.post(
        FT_URL,
        json=body,
        headers=JSON
    )

    cek(
        r,
        f"Publikasi {a.ws}:{nama} dari tabel {tabel}"
    )


# =====================================================
# 9. PUBLIKASI DAN PEMASANGAN SLD
# =====================================================

print("\n=== 5. STYLE SLD KOTA MALANG ===")

for nama, data in LAYERS.items():

    _, _, _, _, file_sld, gaya = data

    sld_path = SLD_DIR / file_sld

    if not sld_path.exists():
        raise SystemExit(
            f"File SLD tidak ditemukan: {sld_path}"
        )

    sld = sld_path.read_bytes()

       # Periksa style pada workspace terlebih dahulu
    # Periksa style pada workspace terlebih dahulu
    workspace_style_url = (
        f"{REST}/workspaces/{a.ws}/styles/{gaya}"
    )
    workspace_style_update_url = workspace_style_url + ".sld"

    global_style_url = f"{REST}/styles/{gaya}"
    global_style_update_url = global_style_url + ".sld"

    if ada(workspace_style_url):

        r = S.put(
            workspace_style_update_url,
            data=sld,
            headers={
                "Content-Type": "application/vnd.ogc.sld+xml"
            }
        )

        cek(r, f"Memperbarui style workspace {gaya}")

        style_config = {
            "name": gaya,
            "workspace": a.ws
        }

    elif ada(global_style_url):

        r = S.put(
            global_style_update_url,
            data=sld,
            headers={
                "Content-Type": "application/vnd.ogc.sld+xml"
            }
        )

        cek(r, f"Memperbarui style {gaya}")

        style_config = {
            "name": gaya
        }

    else:

        r = S.post(
            f"{REST}/workspaces/{a.ws}/styles",
            params={"name": gaya},
            data=sld,
            headers={
                "Content-Type": "application/vnd.ogc.sld+xml"
            }
        )

        cek(r, f"Mengunggah style {gaya}")

        style_config = {
            "name": gaya,
            "workspace": a.ws
        }
    # Memasang style sebagai Default Style
    r = S.put(
        f"{REST}/layers/{a.ws}:{nama}",
        json={
            "layer": {
                "defaultStyle": style_config
            }
        },
        headers=JSON
    )

    cek(
        r,
        f"Memasang style {gaya} pada layer {nama}"
    )


# =====================================================
# 10. DEMNAS (OPSIONAL)
# =====================================================

if a.dem:

    print("\n=== 6. PUBLIKASI DEMNAS KOTA MALANG ===")

    dem_store_url = (
        f"{REST}/workspaces/{a.ws}/coveragestores/"
        f"{DEM_STORE}"
    )

    if ada(dem_store_url):

        print(
            f"  Coverage store {DEM_STORE} sudah tersedia."
        )

        print(
            f"  Layer {DEM_LAYER} yang sudah ada "
            "dipertahankan."
        )

    else:

        if not DEM_FILE.exists():
            raise SystemExit(
                f"File DEM tidak ditemukan: {DEM_FILE}"
            )

        r = S.put(
            f"{REST}/workspaces/{a.ws}/coveragestores/"
            f"{DEM_STORE}/external.geotiff",
            params={
                "configure": "first",
                "coverageName": DEM_LAYER
            },
            data=DEM_FILE.as_uri(),
            headers={
                "Content-Type": "text/plain"
            }
        )

        cek(
            r,
            f"Publikasi DEMNAS dari {DEM_FILE}"
        )


# =====================================================
# 11. RINGKASAN ENDPOINT
# =====================================================

ows = f"{a.gs}/{a.ws}/ows"

print("\n=== 7. RINGKASAN LAYANAN ===")

print("\nPublikasi Kota Malang selesai.")

print(
    f"\nWMS GetCapabilities:\n"
    f"{ows}?service=WMS&version=1.3.0&request=GetCapabilities"
)

print(
    f"\nWFS GetCapabilities:\n"
    f"{ows}?service=WFS&version=2.0.0&request=GetCapabilities"
)

print(
    f"\nWCS GetCapabilities:\n"
    f"{ows}?service=WCS&version=2.0.1&request=GetCapabilities"
)

print(
    f"\nGeoServer:\n{a.gs}/web/"
)

print("\n=== SELESAI ===")

