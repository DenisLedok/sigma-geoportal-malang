"""
PRAKTIKUM M15 — Indeks kesiapan IIG mini geoportal (penilaian mandiri kelompok)
Struktur mengikuti lima komponen IIG yang dipakai BIG untuk menilai simpul jaringan
(kebijakan, kelembagaan, teknologi, SDM, standar) dengan bobot 15/15/20/25/25.
Skala tiap indikator: 0 = belum ada, 1 = sebagian, 2 = lengkap dan ada bukti.
    python m15_evaluasi/hitung_kesiapan.py templates/evaluasi_kesiapan_iig.csv
"""
import csv
import sys
from collections import defaultdict

berkas = sys.argv[1] if len(sys.argv) > 1 else "templates/evaluasi_kesiapan_iig.csv"
BOBOT = {"Kebijakan": 15, "Kelembagaan": 15, "Teknologi": 20, "SDM": 25, "Standar": 25}
skor, maks, kosong = defaultdict(float), defaultdict(float), []
with open(berkas, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        komp = r["komponen"].strip()
        if komp not in BOBOT:
            continue
        if not r["skor"].strip():
            kosong.append(r["no"]); continue
        v = float(r["skor"])
        if v not in (0, 1, 2):
            sys.exit(f"Indikator {r['no']}: skor harus 0, 1, atau 2")
        skor[komp] += v; maks[komp] += 2
if kosong:
    print("Peringatan: indikator belum diisi:", ", ".join(kosong))
total = 0.0
print(f"{'Komponen':<13}{'Skor':>7}{'Maks':>7}{'Capaian':>10}{'Bobot':>7}{'Nilai':>8}")
for k, b in BOBOT.items():
    cap = skor[k] / maks[k] if maks[k] else 0
    total += cap * b
    print(f"{k:<13}{skor[k]:>7.0f}{maks[k]:>7.0f}{cap:>9.0%}{b:>7}{cap * b:>8.1f}")
print(f"\nIndeks kesiapan = {total:.1f} / 100")
print("Komponen dengan capaian terendah adalah prioritas perbaikan sebelum demo Minggu 16.")
