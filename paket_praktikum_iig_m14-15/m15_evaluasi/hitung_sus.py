"""
PRAKTIKUM M15 — Menghitung skor System Usability Scale (SUS) dan ringkasan uji pengguna
Isi dulu templates/uji_pengguna_sus.csv (satu baris per penguji), lalu:
    python m15_evaluasi/hitung_sus.py templates/uji_pengguna_sus.csv
Rumus SUS (Brooke, 1996): butir ganjil (skor-1), butir genap (5-skor), jumlahkan, kali 2,5 -> 0..100.
"""
import csv
import statistics
import sys

berkas = sys.argv[1] if len(sys.argv) > 1 else "templates/uji_pengguna_sus.csv"
with open(berkas, encoding="utf-8-sig") as f:
    data = [r for r in csv.DictReader(f) if r.get("penguji", "").strip() and not r["penguji"].startswith("#")]
if not data:
    sys.exit("Belum ada data penguji di " + berkas)

skor = []
for r in data:
    q = [int(r[f"q{i}"]) for i in range(1, 11)]
    if not all(1 <= v <= 5 for v in q):
        sys.exit(f"Penguji {r['penguji']}: semua jawaban q1..q10 harus 1-5")
    s = sum((v - 1) if i % 2 == 0 else (5 - v) for i, v in enumerate(q)) * 2.5
    skor.append(s)
    tugas = [r.get(f"t{i}_berhasil", "").strip().lower() for i in range(1, 6)]
    waktu = [r.get(f"t{i}_detik", "").strip() for i in range(1, 6)]
    print(f"{r['penguji']:<12} SUS = {s:5.1f}   tugas berhasil = {tugas.count('ya')}/5   waktu (detik) = {', '.join(waktu)}")

rata = statistics.mean(skor)
kategori = ("sangat baik" if rata >= 80.3 else "baik" if rata >= 68 else "cukup" if rata >= 51 else "kurang")
print(f"\nRata-rata SUS = {rata:.1f} dari {len(skor)} penguji -> {kategori}")
print("Acuan umum: 68 = rata-rata; >= 80,3 = sangat baik (Sauro & Lewis).")
for i in range(1, 6):
    hasil = [r.get(f"t{i}_berhasil", "").strip().lower() for r in data]
    if any(hasil):
        waktu = [float(r[f"t{i}_detik"]) for r in data if r.get(f"t{i}_detik", "").strip()]
        med = f"{statistics.median(waktu):.0f} s" if waktu else "-"
        print(f"Tugas {i}: keberhasilan {hasil.count('ya')}/{len(hasil)}, median waktu {med}")
