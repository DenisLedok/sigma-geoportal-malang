"""
PRAKTIKUM M15 — Uji kinerja layanan WMS/WFS kelompok
Mengukur waktu respons GetMap dan GetFeature berulang kali, lalu membandingkannya dengan
acuan kualitas layanan INSPIRE (Regulasi EC 976/2009): respons awal GetMap <= 5 detik.

Jalankan:
  python m15_evaluasi/uji_kinerja.py
  python m15_evaluasi/uji_kinerja.py --url http://localhost:8080/geoserver/iig/ows \
      --wms iig:tutupan_lahan iig:zona_bahaya --wfs iig:sekolah --n 10
Hasil: m15_evaluasi/hasil_kinerja.csv + ringkasan di layar.
"""
import argparse
import csv
import re
import statistics
import time
from pathlib import Path

import requests

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://localhost:8080/geoserver/iig/ows")
p.add_argument("--wms", nargs="*", default=["iig:kecamatan", "iig:sekolah", "iig:zona_bahaya"])
p.add_argument("--wfs", nargs="*", default=["iig:sekolah", "iig:zona_bahaya", "iig:kecamatan", "iig:faskes_per_jenis"])
p.add_argument("--bbox", default="112.5688415,-8.0518791,112.6940592,-7.9105878", help="lon_min,lat_min,lon_max,lat_max (EPSG:4326)")
help="lon_min,lat_min,lon_max,lat_max (EPSG:4326)",
p.add_argument("--n", type=int, default=10, help="jumlah pengulangan per request")
p.add_argument("--batas", type=float, default=5.0, help="batas waktu respons awal (detik)")
a = p.parse_args()

x0, y0, x1, y1 = [float(v) for v in a.bbox.split(",")]
OUT = Path(__file__).parent / "hasil_kinerja.csv"
S = requests.Session()
baris = []


def ukur(jenis, layer, params, cek):
    for i in range(a.n):
        t0 = time.perf_counter()
        try:
            r = S.get(a.url, params=params, timeout=60, stream=True)
            t_awal = r.elapsed.total_seconds()          # waktu sampai header respons diterima
            isi = r.content
            t_total = time.perf_counter() - t0
            ok, ket = cek(r, isi)
        except requests.RequestException as e:
            t_awal = t_total = float("nan"); ok, ket, isi = False, type(e).__name__, b""
        baris.append(dict(jenis=jenis, layer=layer, ulangan=i + 1, respons_awal_s=round(t_awal, 3),
                          total_s=round(t_total, 3), ukuran_kb=round(len(isi) / 1024, 1), berhasil=ok, keterangan=ket))


def pesan_galat(isi):
    """Ambil teks pesan dari ServiceExceptionReport/ExceptionReport XML."""
    teks = re.findall(r">\s*([^<>]{5,}?)\s*<", isi.decode(errors="ignore"))
    return " ".join(teks)[:150] or isi[:150].decode(errors="ignore")


def cek_gambar(r, isi):
    ct = r.headers.get("Content-Type", "")
    return (ct.startswith("image/"), ct if ct.startswith("image/") else pesan_galat(isi))


def cek_json(r, isi):
    try:
        n = len(r.json().get("features", []))
        return True, f"{n} fitur"
    except ValueError:
        return False, pesan_galat(isi)


print(f"Uji {a.n}x per request ke {a.url}\n")
for lyr in a.wms:
    ukur("WMS GetMap 800x600", lyr, {
        "service": "WMS", "version": "1.1.1", "request": "GetMap", "layers": lyr, "styles": "",
        "srs": "EPSG:4326", "bbox": f"{x0},{y0},{x1},{y1}", "width": 800, "height": 600,
        "format": "image/png"}, cek_gambar)
for lyr in a.wfs:
    ukur("WFS GetFeature JSON", lyr, {
        "service": "WFS", "version": "2.0.0", "request": "GetFeature", "typeNames": lyr,
        "outputFormat": "application/json"}, cek_json)

with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(baris[0].keys()))
    w.writeheader(); w.writerows(baris)


def p95(v):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(0.95 * (len(v) - 1))))]


print(f"{'Request':<22}{'Layer':<26}{'Berhasil':>9}{'Median (s)':>12}{'P95 (s)':>10}{'Maks (s)':>10}  Status")
for (jenis, lyr) in dict.fromkeys((b["jenis"], b["layer"]) for b in baris):
    grup = [b for b in baris if b["jenis"] == jenis and b["layer"] == lyr]
    sukses = [b["respons_awal_s"] for b in grup if b["berhasil"]]
    if not sukses:
        print(f"{jenis:<22}{lyr:<26}{'0/' + str(len(grup)):>9}{'-':>12}{'-':>10}{'-':>10}  GAGAL: {grup[0]['keterangan'][:60]}")
        continue
    med, q95, mx = statistics.median(sukses), p95(sukses), max(sukses)
    status = "MEMENUHI" if q95 <= a.batas else "PERLU PERBAIKAN"
    print(f"{jenis:<22}{lyr:<26}{f'{len(sukses)}/{len(grup)}':>9}{med:>12.3f}{q95:>10.3f}{mx:>10.3f}  {status}")
print(f"\nAcuan: respons awal <= {a.batas} detik (INSPIRE view service). Data mentah: {OUT}")
