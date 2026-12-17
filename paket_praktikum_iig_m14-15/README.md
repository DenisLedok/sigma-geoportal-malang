# Paket Praktikum IIG Minggu 14–15 — Layanan, Evaluasi, dan Penyerahan

Paket terakhir praktikum. Ikuti langkahnya di *Panduan Praktikum IIG Minggu 14 & 15* dari dosen.

**Prasyarat:** basis data `geoportal_latihan` (Minggu 11) dan GeoServer dengan workspace `iig` (Minggu 10) sudah ada.
Bila basis data rusak, pulihkan dengan `basis_data/geoportal_latihan_cadangan.sql`.

> ⚠️ Seluruh data Pulau Latihan adalah **simulasi** dan tidak boleh dipakai untuk keputusan nyata.

## Isi paket

```
paket_praktikum_iig_m14-15/
├─ m14_geoserver/
│  ├─ publish_geoserver.py        otomatisasi REST: store PostGIS, 8 layer, 7 gaya SLD, DEM
│  ├─ sld/                        7 gaya SLD
│  ├─ uji_layanan_owslib.py       uji WMS/WFS/WCS dari Python (klien kedua)
│  ├─ wms_di_aplikasi.py / .R     menampilkan WMS GeoServer di aplikasi
│  └─ update_metadata_layanan.sql mencatat endpoint ke katalog metadata
├─ m15_evaluasi/
│  ├─ uji_kinerja.py              waktu respons WMS/WFS (median, P95) vs acuan 5 detik
│  ├─ qa_akhir.sql                QA akhir basis data (latihan maupun kelompok)
│  ├─ hitung_sus.py               skor System Usability Scale + ringkasan uji pengguna
│  └─ hitung_kesiapan.py          indeks kesiapan IIG (5 komponen, bobot BIG)
├─ templates/                     checklist uji layanan, persona & user story, uji pengguna (SUS),
│                                 evaluasi kesiapan, README, kerangka laporan, checklist penyerahan
├─ data/raster/                   DEM (dibutuhkan bila DEM diterbitkan ulang)
├─ basis_data/                    cadangan basis data latihan (jalur darurat)
├─ requirements.txt
└─ LICENSE, LICENSE-CODE (MIT), LICENSE-DATA (CC BY 4.0)
```

Koneksi basis data dibaca dari `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`.
Kata sandi admin GeoServer diberikan lewat `--password` atau variabel `GS_PASSWORD`, bukan ditulis di kode.

## Lisensi
Kode: MIT (`LICENSE-CODE`). Data dan materi: CC BY 4.0 (`LICENSE-DATA`). Basemap: © OpenStreetMap contributors.
