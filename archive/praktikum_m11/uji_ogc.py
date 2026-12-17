from owslib.wms import WebMapService
from owslib.wfs import WebFeatureService
from owslib.wcs import WebCoverageService

# Alamat layanan GeoServer
base_url = "http://localhost:8080/geoserver/iig"

print("=" * 50)
print("PENGUJIAN LAYANAN OGC MENGGUNAKAN PYTHON")
print("=" * 50)

# 1. Pengujian WMS
print("\n[1] PENGUJIAN WMS")
try:
    wms = WebMapService(base_url + "/wms", version="1.1.1")
    print("Status: BERHASIL")
    print("Daftar layer WMS:")
    for layer in wms.contents:
        print("-", layer)
except Exception as e:
    print("Status: GAGAL")
    print("Keterangan:", e)

# 2. Pengujian WFS
print("\n[2] PENGUJIAN WFS")
try:
    wfs = WebFeatureService(base_url + "/ows", version="2.0.0")
    print("Status koneksi: BERHASIL")
    print("Daftar feature type:")
    for layer in wfs.contents:
        print("-", layer)

    # Mengambil satu fitur batas kecamatan
    hasil = wfs.getfeature(
        typename=["iig:batas_kecamatan"],
        maxfeatures=1,
        outputFormat="application/json"
    )

    with open("hasil_wfs.geojson", "wb") as file:
        file.write(hasil.read())

    print("Pengambilan fitur: BERHASIL")
    print("File hasil_wfs.geojson berhasil dibuat.")

except Exception as e:
    print("Status: GAGAL")
    print("Keterangan:", e)

# 3. Pengujian WCS
print("\n[3] PENGUJIAN WCS")
try:
    wcs = WebCoverageService(base_url + "/wcs", version="2.0.1")
    print("Status: BERHASIL")
    print("Daftar coverage:")
    for coverage in wcs.contents:
        print("-", coverage)
except Exception as e:
    print("Status: GAGAL")
    print("Keterangan:", e)

print("\n" + "=" * 50)
print("PENGUJIAN SELESAI")
print("=" * 50)