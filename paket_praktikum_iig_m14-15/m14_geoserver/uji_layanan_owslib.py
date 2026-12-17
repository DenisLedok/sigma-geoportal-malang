"""
PRAKTIKUM M14 — Uji layanan WMS/WFS/WCS kelompok dari klien Python (bukti interoperabilitas #2 selain QGIS)
Menguji WMS, WFS, dan WCS dari GeoServer lokal (atau server OGC lain).

Instal :  pip install owslib geopandas rasterio requests
Jalankan:  python m14_geoserver/uji_layanan_owslib.py
           python m14_geoserver/uji_layanan_owslib.py --url http://localhost:8080/geoserver/iig/ows
Hasil  :  m10_layanan_ogc/hasil_klien/  (PNG peta, GeoJSON fitur, GeoTIFF potongan DEM)
"""
import argparse
import io
from pathlib import Path

import geopandas as gpd
import rasterio
import requests
from owslib.wcs import WebCoverageService
from owslib.wfs import WebFeatureService
from owslib.wms import WebMapService

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://localhost:8080/geoserver/iig/ows",
               help="endpoint OWS (GeoServer: .../geoserver/<workspace>/ows)")
p.add_argument("--layer-wms", default="iig:kecamatan")
p.add_argument("--layer-wfs", default="iig:sekolah")
p.add_argument("--coverage", default="iig__demnas",
               help="WCS 2.0 coverageId (GeoServer: <workspace>__<layer>)")
a = p.parse_args()
OUT = Path(__file__).parent / "hasil_klien"
OUT.mkdir(exist_ok=True)
BBOX_4326 = (112.5688415, -8.0518791, 112.6940592, -7.9105878)  # Kota Malang

# ------------------------------------------------------------------ 1. WMS
print("=" * 70, "\n1) WMS 1.3.0 — GetCapabilities")
wms = WebMapService(a.url, version="1.3.0", timeout=60)
print("Judul layanan :", wms.identification.title)
print("Operasi       :", [op.name for op in wms.operations])
print("Format GetMap :", wms.getOperationByName("GetMap").formatOptions[:5], "...")
for nama, lyr in list(wms.contents.items())[:15]:
    print(f"   - {nama:<35} {lyr.title}")

print("\n   GetMap ->", a.layer_wms)
# PERHATIAN: WMS 1.3.0 + EPSG:4326 memakai urutan sumbu LINTANG,BUJUR.
# OWSLib menangani urutan ini otomatis bila bbox diberikan sebagai (minx, miny, maxx, maxy) + srs.
img = wms.getmap(layers=[a.layer_wms], srs="EPSG:4326", bbox=BBOX_4326,
                 size=(800, 560), format="image/png", transparent=True)
(OUT / "wms_getmap.png").write_bytes(img.read())
print("   tersimpan:", OUT / "wms_getmap.png")
print("   URL request :", img.geturl()[:160], "...")

# ------------------------------------------------------------------ 2. WFS
print("=" * 70, "\n2) WFS 2.0.0 — GetCapabilities + GetFeature")
wfs = WebFeatureService(a.url, version="2.0.0", timeout=60)
print("Feature types :", list(wfs.contents)[:15])
schema = wfs.get_schema(a.layer_wfs)
print("Skema", a.layer_wfs, ":", schema["properties"] if schema else "-")

resp = wfs.getfeature(typename=[a.layer_wfs], outputFormat="application/json", maxfeatures=500)
gdf = gpd.read_file(io.BytesIO(resp.read()))
print(f"   {len(gdf)} fitur diterima, CRS = {gdf.crs}")
print(gdf.drop(columns="geometry").head())
gdf.to_file(OUT / "wfs_sekolah.geojson", driver="GeoJSON")

# Filter di sisi server (GeoServer vendor parameter CQL_FILTER) — dibandingkan dengan filter di klien
r = requests.get(a.url, params={
    "service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": a.layer_wfs,
    "outputFormat": "application/json", "CQL_FILTER": "tingkat_asal='SMA / Setingkat'"}, timeout=60)
r.raise_for_status()
sma = gpd.read_file(io.BytesIO(r.content))
print(f"   CQL_FILTER SMA / Setingkat -> {len(sma)} fitur  | URL: {r.url[:150]}...")
if len(sma) == len(gdf):
    print("   (catatan: CQL_FILTER adalah parameter khusus GeoServer; server lain mengabaikannya)")

# ------------------------------------------------------------------ 3. WCS
print("=" * 70, "\n3) WCS 2.0.1 — DescribeCoverage + GetCoverage")
try:
    wcs = WebCoverageService(a.url, version="2.0.1", timeout=60)
    print("Coverage tersedia:", list(wcs.contents))

    meta = wcs.contents[a.coverage]
    print("Coverage:", a.coverage)
    print("Bounding box:", meta.boundingboxes[0]["bbox"])

    cov = wcs.getCoverage(
        identifier=a.coverage,
        format="image/tiff"
    )

    tif = OUT / "wcs_dem_kota_malang.tif"
    data = cov.read()

    if data[:1] == b"<":
        raise RuntimeError(data[:400].decode(errors="ignore"))

    tif.write_bytes(data)

    with rasterio.open(tif) as src:
        arr = src.read(1, masked=True)
        print(
            f"   GeoTIFF {src.width}x{src.height} px, CRS {src.crs}, "
            f"elevasi min/maks/rata2 = "
            f"{arr.min():.1f} / {arr.max():.1f} / {arr.mean():.1f} m"
        )

except Exception as e:
    print("   WCS belum tersedia / gagal:", type(e).__name__, str(e)[:300])

print("\nSelesai. Buka folder", OUT, "untuk melihat hasilnya.")
