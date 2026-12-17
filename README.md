# SIGMA Geoportal Kota Malang

**Mini Geoportal Kota Malang** adalah aplikasi Sistem Informasi Geografis berbasis web untuk menampilkan, mengeksplorasi, dan menganalisis informasi geospasial Kota Malang. Aplikasi dikembangkan menggunakan Python dan Streamlit, dengan PostgreSQL/PostGIS sebagai basis data spasial serta Folium untuk visualisasi peta interaktif.

Proyek ini disusun oleh **Kelompok 10** untuk mata kuliah **Infrastruktur Informasi Geospasial (CM234971)**, Departemen Teknik Geomatika, Institut Teknologi Sepuluh Nopember (ITS).

## Anggota Kelompok

| No. | Nama | NRP |
|---:|---|---:|
| 1 | Adella Faizah Rihaadatul Aisy | 5016231010 |
| 2 | Anggun Citra Ramadhani | 5016231038 |
| 3 | Intan Nur Fadhilla | 5016231116 |
| 4 | Yuditya Denis Fitran Syah | 5016241056 |
| 5 | Arya Agung Suryokusumo | 5016241066 |

## Fitur Aplikasi

Aplikasi memiliki halaman beranda dan enam modul utama. Setiap modul mengambil data dari PostgreSQL/PostGIS sesuai kebutuhan analisis.

| Modul | Fungsi |
|---|---|
| **Peta & Filter** | Menampilkan sebaran sekolah pada peta, memfilter kecamatan dan jenjang pendidikan, serta mencari fasilitas. |
| **Radius Layanan** | Menemukan fasilitas di sekitar titik koordinat berdasarkan radius yang ditentukan dan menampilkan jaraknya. |
| **Keterpaparan Bahaya** | Menampilkan zona bahaya berdasarkan jenis permasalahan dan mengidentifikasi objek yang berada di area terdampak. |
| **Tutupan Lahan** | Membandingkan luas kelas tutupan lahan antarkecamatan dan menganalisis area sawah di sekitar badan sungai. |
| **Ringkasan Kecamatan** | Menyajikan indikator luas wilayah, jumlah dan kepadatan penduduk, sekolah, serta fasilitas kesehatan dalam bentuk peta dan tabel. |
| **Katalog Metadata** | Menampilkan informasi dataset, sumber, tahun, CRS, lisensi, batasan penggunaan, serta tautan layanan geospasial jika tersedia. |

Aplikasi juga menyediakan unduhan data hasil tampilan dalam format CSV dan metadata terpilih dalam format JSON.

## Teknologi

| Teknologi | Peran |
|---|---|
| Python | Bahasa pemrograman aplikasi |
| Streamlit | Antarmuka aplikasi web |
| PostgreSQL | Pengelolaan basis data |
| PostGIS | Penyimpanan dan pemrosesan data spasial |
| GeoPandas dan Pandas | Pengolahan data spasial dan tabular |
| Folium dan Streamlit-Folium | Peta interaktif |
| SQLAlchemy dan Psycopg | Koneksi aplikasi ke PostgreSQL |
| GeoServer | Publikasi layanan geospasial OGC, jika dikonfigurasi |

## Arsitektur Sistem

Alur kerja aplikasi secara ringkas:

1. Data spasial dan tabular disiapkan serta diperiksa.
2. Data disimpan dan dikelola di PostgreSQL dengan ekstensi PostGIS.
3. Aplikasi Streamlit mengirim kueri SQL ke basis data melalui modul `db.py`.
4. Hasil kueri diolah menggunakan Pandas atau GeoPandas.
5. Hasil analisis ditampilkan sebagai peta, tabel, grafik, dan indikator pada aplikasi.

GeoServer merupakan komponen publikasi layanan OGC yang terpisah dari proses utama aplikasi. Fitur inti SIGMA mengambil data langsung dari PostgreSQL/PostGIS. Tautan WMS, WFS, atau WCS pada katalog ditampilkan apabila alamat layanan tersedia di metadata dan telah dikonfigurasi dengan benar.

## Struktur Repository

```text
sigma-geoportal-malang/
├── app.py                  # Halaman dan logika utama aplikasi Streamlit
├── db.py                   # Konfigurasi koneksi dan fungsi akses database
├── requirements.txt        # Dependensi Python
├── .gitignore              # Daftar file yang tidak disertakan Git
├── .streamlit/
│   └── secrets.toml        # Konfigurasi rahasia lokal (tidak di-commit)
├── assets/
│   └── malang.webp         # Gambar untuk tampilan beranda
├── data/
│   ├── raw/
│   │   ├── vector/         # Data spasial vektor
│   │   ├── raster/         # Data raster
│   │   └── tabular/        # Data tabular dan metadata
│   └── qgis/               # Proyek QGIS
├── database/               # Berkas pendukung database
├── docs/                   # Dokumentasi, diagram, dan panduan
└── archive/                # Arsip berkas proyek
```

Berkas data berukuran besar dan cadangan database tidak harus disimpan di GitHub. Perhatikan aturan pada `.gitignore` sebelum menambahkan data baru ke repository.

## Persyaratan

- Python 3.10 atau lebih baru. Disarankan menggunakan versi Python yang sama dengan lingkungan pengembangan.
- PostgreSQL dengan ekstensi PostGIS.
- Akses ke database yang berisi tabel, view, dan fungsi yang digunakan aplikasi.
- Koneksi internet untuk memasang dependensi dan mengakses layanan peta dasar.

Daftar pustaka paket Python terdapat pada `requirements.txt`.

## Menjalankan Aplikasi di Komputer Lokal

### 1. Unduh repository

Clone repository dan masuk ke folder proyek:

```powershell
git clone https://github.com/DenisLedok/sigma-geoportal-malang.git
cd sigma-geoportal-malang
```

Jika repository sudah tersedia di komputer, pastikan berada pada folder utama proyek yang memuat `app.py`, `db.py`, dan `requirements.txt`.

### 2. Buat lingkungan Python

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Jika PowerShell memblokir aktivasi lingkungan, jalankan perintah berikut hanya untuk sesi terminal saat ini, lalu aktifkan kembali:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 3. Pasang dependensi

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Atur koneksi database

Buat file bernama `.streamlit/secrets.toml` di dalam folder proyek. Jika folder `.streamlit` belum tersedia, buat terlebih dahulu.

Untuk PostgreSQL lokal, gunakan format berikut dan sesuaikan nilainya dengan konfigurasi database:

```toml
[postgresql]
host = "localhost"
port = 5432
username = "postgres"
password = "PASSWORD_POSTGRES_ANDA"
database = "geoportal_saya"
```

Untuk database cloud seperti Neon, isi `host`, `port`, `username`, `password`, dan `database` menggunakan detail koneksi yang diberikan penyedia database. Gunakan host dan port dari panel koneksi database, bukan `localhost`.

Modul `db.py` membaca konfigurasi dari environment variables atau Streamlit Secrets. Untuk koneksi ke host selain `localhost`, `127.0.0.1`, atau `::1`, koneksi SSL diwajibkan oleh konfigurasi aplikasi.

**Keamanan:** jangan mengunggah `.streamlit/secrets.toml`, password, connection string, atau file cadangan database ke GitHub. File rahasia lokal telah dicantumkan dalam `.gitignore`.

### 5. Jalankan aplikasi

Pastikan terminal masih berada di folder utama proyek dan lingkungan Python sudah aktif:

```powershell
python -m streamlit run app.py
```

Streamlit akan menampilkan alamat lokal, umumnya:

```text
http://localhost:8501
```

Buka alamat tersebut melalui browser.

## Konfigurasi Deployment Streamlit

Untuk menjalankan aplikasi melalui Streamlit Community Cloud:

1. Hubungkan repository GitHub ini ke Streamlit Community Cloud.
2. Pilih branch `main` dan file utama `app.py`.
3. Buka pengaturan aplikasi, lalu pilih bagian **Secrets**.
4. Masukkan konfigurasi database dengan format TOML berikut. Gunakan kredensial database cloud yang aktif.

```toml
[postgresql]
host = "HOST_DATABASE"
port = 5432
username = "USERNAME_DATABASE"
password = "PASSWORD_DATABASE"
database = "NAMA_DATABASE"
```

5. Simpan konfigurasi dan lakukan restart atau redeploy aplikasi.

Jangan memasukkan kredensial database ke dalam kode atau commit Git. Jika alamat layanan GeoServer yang digunakan pada metadata masih berupa alamat lokal, aplikasi tidak dapat menjadikannya tautan publik secara otomatis. Untuk menampilkan layanan GeoServer dari deployment, atur environment variable `GEOSERVER_BASE_URL` menggunakan alamat HTTPS publik GeoServer yang dapat diakses dari internet.

## Kebutuhan Struktur Database

Aplikasi mengakses objek database berikut. Nama objek harus tersedia pada database yang dikonfigurasi agar menu terkait dapat berjalan.

| Jenis | Nama objek | Kegunaan |
|---|---|---|
| Tabel | `kecamatan` | Batas dan identitas kecamatan |
| Tabel | `sekolah` | Data lokasi dan atribut sekolah |
| Tabel | `fasilitas_kesehatan` | Data fasilitas kesehatan |
| Tabel | `zona_bahaya` | Informasi zona bahaya |
| Tabel | `tutupan_lahan` | Kelas tutupan lahan |
| Tabel | `dataset_metadata` | Katalog metadata dataset |
| View | `v_tutupan_per_kecamatan` | Rekap luas tutupan lahan per kecamatan |
| View | `v_ringkasan_kecamatan` | Indikator ringkasan tiap kecamatan |
| Fungsi | `fn_fasilitas_dalam_radius` | Pencarian fasilitas berdasarkan radius |
| Fungsi | `fn_objek_terpapar` | Identifikasi objek yang terpapar zona bahaya |

Selain ketersediaan objek tersebut, pastikan kolom atribut dan tipe geometri sesuai dengan kueri pada `app.py`. Aplikasi tidak membuat skema atau mengimpor dataset secara otomatis. Penyiapan dan pemulihan database dilakukan secara terpisah.

## Dokumentasi Tambahan

Dokumentasi pendukung disimpan pada folder `docs/`:

- [Diagram arsitektur sistem](docs/system_architecture.png)
- [Entity Relationship Diagram (ERD)](docs/database_erd.png)
- [Panduan layanan OGC](docs/ogc_services_guide.md)
- [Persona pengguna dan user stories](docs/user_personas_and_stories.md)

## Pemeliharaan dan Pemecahan Masalah

| Kendala | Hal yang perlu diperiksa |
|---|---|
| Aplikasi tidak dapat terhubung ke database | Periksa host, port, nama database, username, password, akses jaringan, dan status database. |
| Muncul pesan tabel atau relasi tidak ditemukan | Pastikan tabel, view, dan fungsi yang dibutuhkan sudah dibuat pada database yang benar. |
| Peta atau data tidak tampil | Periksa ketersediaan data, kolom geometri, sistem koordinat, dan hasil kueri. |
| Modul tertentu gagal dimuat | Periksa objek database yang dipakai modul tersebut serta log kesalahan Streamlit. |
| Tautan layanan OGC tidak dapat dibuka | Pastikan URL layanan benar, dapat dijangkau dari internet, dan konfigurasi `GEOSERVER_BASE_URL` sesuai jika diperlukan. |

Aplikasi menggunakan cache Streamlit untuk beberapa hasil kueri. Setelah melakukan perubahan langsung pada data database, muat ulang aplikasi. Jika hasil lama masih terlihat, bersihkan cache melalui menu Streamlit atau restart aplikasi.

## Lisensi dan Sumber Data

Informasi sumber, atribusi, lisensi, tahun, dan batasan penggunaan data mengikuti metadata masing-masing dataset pada katalog aplikasi. Pastikan ketentuan dari penyedia data dipenuhi sebelum data digunakan ulang atau didistribusikan. Jangan menganggap semua dataset memiliki lisensi yang sama.

---

**SIGMA Geoportal Kota Malang**  
Kelompok 10 · Infrastruktur Informasi Geospasial (CM234971)  
Departemen Teknik Geomatika · Institut Teknologi Sepuluh Nopember (ITS)
