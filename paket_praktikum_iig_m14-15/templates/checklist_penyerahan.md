# Checklist Penyerahan Tugas Besar (Minggu 15 → demo Minggu 16)

## Struktur folder
```
mini-geoportal/
├─ data/              sumber_data.csv, metadata.csv (data mentah TIDAK perlu bila lisensi melarang distribusi)
├─ database/          create_tables.sql, queries.sql, backup.dump
├─ app/               app.py ATAU app.R, requirements.txt / daftar paket R
├─ geoserver/         panduan_layanan.md, sld/, (opsional) cadangan workspace
├─ docs/              erd.png, arsitektur.png, laporan_akhir.pdf, hasil_uji/
└─ README.md          langkah menjalankan dari nol
```

## Delapan kriteria minimum
- [ ] 01 DATABASE — ≥4 tabel spasial + primary key + index GiST
- [ ] 02 SQL — ≥3 query spasial, termasuk intersection/proximity
- [ ] 03 APLIKASI — peta, filter wilayah, popup, statistik ringkas
- [ ] 04 DINAMIS — hasil filter berasal dari query PostGIS
- [ ] 05 METADATA — ≥4 dataset: sumber, tahun, CRS, lisensi
- [ ] 06 WMS/WFS — ≥1 layer PostGIS diterbitkan GeoServer
- [ ] 07 UJI KLIEN — layanan berhasil dibuka dari QGIS
- [ ] 08 REPRODUKSI — kode, SQL, data sah, README + demo lokal

## Keamanan dan kebersihan
- [ ] Tidak ada kata sandi di kode, README, atau zip (`.Renviron`, `.env`)
- [ ] Kata sandi admin GeoServer bukan `geoserver`
- [ ] Atribusi semua data dan basemap tercantum
- [ ] Zip diuji: diekstrak di folder baru dan dijalankan mengikuti README
