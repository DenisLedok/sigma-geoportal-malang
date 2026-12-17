# Paket Praktikum IIG Minggu 12–13 — Aplikasi Mini Geoportal

Lanjutan dari paket Minggu 10–11. Ikuti langkahnya di dokumen *Panduan Praktikum IIG Minggu 12 & 13* dari dosen.

**Prasyarat:** basis data `geoportal_latihan` hasil Minggu 11 sudah ada dan berisi data.
Bila basis data Anda rusak atau hilang, pulihkan dengan berkas di folder `basis_data/` (lihat panduan, bagian 0.3).

> ⚠️ Seluruh data Pulau Latihan adalah **simulasi** dan tidak boleh dipakai untuk keputusan nyata.

## Isi paket

```
paket_praktikum_iig_m12-13/
├─ m12_aplikasi_tahap1/
│  ├─ python/   app.py, db.py, requirements.txt   (Streamlit + Folium)
│  └─ r/        app.R, db.R                       (Shiny + Leaflet)
├─ m13_fungsi_spasial/
│  ├─ python/   app.py, db.py, requirements.txt   (6 tab: peta, radius, bahaya, tutupan lahan, ringkasan, katalog)
│  └─ r/        app.R, db.R
├─ basis_data/
│  ├─ 05_views_functions.sql          view + fungsi yang dibutuhkan aplikasi Minggu 13
│  └─ geoportal_latihan_cadangan.sql  cadangan lengkap basis data (jalur darurat)
├─ templates/   lembar_evaluasi_geoportal.csv (evaluasi geoportal Minggu 12)
├─ requirements.txt
└─ LICENSE, LICENSE-CODE (MIT), LICENSE-DATA (CC BY 4.0)
```

## Menjalankan aplikasi
Python: `python -m pip install -r requirements.txt`, lalu `python -m streamlit run app.py` dari folder aplikasinya.
R: `install.packages(c("shiny","leaflet","sf","DBI","RPostgres"))`, lalu `shiny::runApp("m12_aplikasi_tahap1/r")`.

Koneksi basis data dibaca dari variabel lingkungan `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`.
Basemap: © OpenStreetMap contributors (ODbL).

## Lisensi
Kode: MIT (`LICENSE-CODE`). Data dan materi: CC BY 4.0 (`LICENSE-DATA`).
