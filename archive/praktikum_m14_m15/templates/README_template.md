# Mini Geoportal <Tema> — <Wilayah Studi>

Kelompok <X> · Infrastruktur Informasi Geospasial (CM234971) · Departemen Teknik Geomatika ITS
Anggota: <Nama (NRP) — peran>, <…>

## 1. Ringkasan
<2–3 kalimat: masalah publik yang dijawab, pengguna sasaran, pertanyaan spasial utama.>

## 2. Arsitektur
<Gambar diagram: sumber data → audit → PostGIS → (aplikasi | GeoServer) → pengguna.>

## 3. Kebutuhan perangkat lunak
| Perangkat | Versi yang dipakai |
|---|---|
| PostgreSQL / PostGIS | |
| GeoServer | |
| Python / R + paket | |
| QGIS | |

## 4. Cara menjalankan (dari nol)
1. Pulihkan basis data: `createdb <nama_db>` lalu `pg_restore -d <nama_db> database/backup.dump`
2. Set variabel koneksi `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`
3. GeoServer: <langkah memulihkan workspace atau menjalankan skrip publikasi>
4. Aplikasi: `python -m streamlit run app/app.py` atau `shiny::runApp("app")`
5. Uji: buka `<URL GetCapabilities>` di QGIS

## 5. Data dan lisensi
| Dataset | Sumber | Tahun | CRS | Lisensi |
|---|---|---|---|---|

## 6. Query spasial utama
| No | Pertanyaan | Fungsi PostGIS | Lokasi di kode |
|---|---|---|---|

## 7. Layanan OGC
| Layer | WMS | WFS |
|---|---|---|

## 8. Keterbatasan
<Kelengkapan data, data simulasi (bila ada), hal yang belum diuji.>
