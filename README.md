# SIGMA Geoportal Kota Malang

**SIGMA (Geospatial Intelligence)** adalah geoportal untuk eksplorasi informasi geospasial Kota Malang. Aplikasi dibangun menggunakan Python dan Streamlit, dengan PostgreSQL/PostGIS sebagai basis data spasial. SIGMA menyajikan peta interaktif, pencarian fasilitas pendidikan dan kesehatan, analisis spasial, katalog metadata, pencarian kampus, serta eksplorasi wilayah dalam tampilan 3D.

- **Aplikasi:** https://sigma-geopunkmalang-kelompok10.streamlit.app/
- **Repository:** https://github.com/DenisLedok/sigma-geoportal-malang
- **Branch deployment:** `main`
- **Framework:** Streamlit Community Cloud

Proyek ini dikembangkan oleh **Kelompok 10** untuk mata kuliah **Infrastruktur Informasi Geospasial (CM234971)**, Departemen Teknik Geomatika, Institut Teknologi Sepuluh Nopember (ITS).

## Anggota Kelompok

| No. | Nama | NRP |
|---:|---|---:|
| 1 | Adella Faizah Rihaadatul Aisy | 5016231010 |
| 2 | Anggun Citra Ramadhani | 5016231038 |
| 3 | Intan Nur Fadhilla | 5016231116 |
| 4 | Yuditya Denis Fitran Syah | 5016241056 |
| 5 | Arya Agung Suryokusumo | 5016241066 |

## Fitur SIGMA

SIGMA menyediakan tujuh modul analisis dan satu pengalaman eksplorasi 3D. Ketersediaan data pada setiap modul mengikuti dataset dan objek database yang telah disiapkan.

| Modul | Kemampuan |
|---|---|
| **Peta & Filter** | Menjelajahi persebaran sekolah dan fasilitas, menyaring data berdasarkan kecamatan dan jenjang pendidikan, serta melihat lokasi pada peta interaktif. |
| **Radius Layanan** | Menelusuri fasilitas berdasarkan radius dari lokasi yang dipilih dan menampilkan hasil analisis jangkauan. |
| **Keterpaparan Bahaya** | Menampilkan zona bahaya berdasarkan jenis ancaman dan mengidentifikasi fasilitas atau objek yang beririsan dengan zona terpilih. |
| **Tutupan Lahan** | Membandingkan luas kelas tutupan lahan antarkecamatan dan menyajikan ringkasan dalam bentuk grafik serta tabel. |
| **Ringkasan Kecamatan** | Menyajikan indikator wilayah, penduduk, sekolah, dan fasilitas kesehatan dalam bentuk ringkasan, peta, dan tabel. |
| **Katalog Metadata** | Menelusuri informasi dataset, produsen, tahun, CRS, resolusi, lisensi, atribusi, batasan penggunaan, dan layanan geospasial jika tersedia. |
| **Cari Universitas** | Mencari nama perguruan tinggi atau kata kunci kampus di Kota Malang, melihat hasil pada peta, dan mengunduh hasil pencarian dalam CSV. |
| **Mode 3D** | Mengeksplorasi wilayah Kota Malang melalui tampilan globe dan peta 3D, citra satelit, batas administrasi, serta relief/elevasi terrain. |

### Detail Mode 3D

Mode 3D menggunakan **MapLibre GL JS** untuk menampilkan peta berbasis WebGL. Pengguna dapat mengubah sudut pandang, beralih ke tampilan 2D, menggunakan citra satelit, mengaktifkan relief terrain, dan mengulangi animasi tur masuk dari tampilan global menuju Kota Malang.

Batas administrasi kota ditampilkan dari geometri kecamatan yang tersedia pada sumber data SIGMA. Citra satelit dan elevasi terrain berasal dari layanan eksternal, sehingga tampilan dapat dipengaruhi koneksi internet, ketersediaan tile, kebijakan layanan, dan atribusi penyedia.

### Pencarian Universitas

Pencarian kampus menggunakan layanan **OpenStreetMap Nominatim** dengan cakupan pencarian yang dibatasi pada Kota Malang. Hasil bergantung pada kelengkapan dan kualitas data yang tersedia di OpenStreetMap. Hasil pencarian bukan daftar resmi perguruan tinggi dan perlu diverifikasi ke sumber institusi terkait apabila digunakan untuk keperluan formal.

## Teknologi

| Teknologi | Peran |
|---|---|
| Python | Bahasa pemrograman aplikasi |
| Streamlit | Antarmuka aplikasi web dan deployment |
| PostgreSQL | Pengelolaan basis data |
| PostGIS | Penyimpanan dan pemrosesan data spasial |
| GeoPandas dan Pandas | Pengolahan data spasial dan tabular |
| Folium dan Streamlit-Folium | Peta interaktif pada modul 2D |
| MapLibre GL JS | Visualisasi peta 3D berbasis WebGL |
| SQLAlchemy dan Psycopg | Koneksi aplikasi ke PostgreSQL |
| OpenStreetMap Nominatim | Pencarian lokasi kampus |
| Esri World Imagery | Sumber tile citra satelit pada mode 3D |
| AWS Terrain Tiles | Sumber data elevasi untuk relief terrain |
| GeoServer | Publikasi layanan geospasial OGC apabila dikonfigurasi |

## Arsitektur Sistem

Alur kerja SIGMA secara ringkas:

1. Data spasial dan tabular disiapkan, diperiksa, dan dimuat ke basis data.
2. PostgreSQL/PostGIS menyimpan data, geometri, tabel, view, dan fungsi spasial yang diperlukan.
3. Aplikasi Streamlit memanggil fungsi akses data pada `db.py`.
4. Hasil kueri diproses menggunakan Pandas atau GeoPandas.
5. Modul 2D menyajikan hasil menggunakan Folium dan Streamlit-Folium.
6. Mode 3D menyajikan batas administrasi dan peta melalui MapLibre GL JS.
7. Pencarian kampus meminta hasil dari layanan Nominatim OpenStreetMap.

GeoServer merupakan layanan publikasi OGC yang terpisah dari proses inti aplikasi. Tautan WMS, WFS, atau WCS ditampilkan apabila URL layanan tersedia dan dapat diakses.

## Struktur Repository

```text
sigma-geoportal-malang/
├── app.py                  # Halaman, navigasi, dan logika utama Streamlit
├── db.py                   # Koneksi dan fungsi akses PostgreSQL/PostGIS
├── requirements.txt        # Dependensi Python
├── .gitignore              # Aturan file yang tidak dilacak Git
├── .streamlit/
│   └── config.toml         # Konfigurasi tampilan Streamlit
├── assets/
│   └── malang.webp         # Aset visual beranda
├── data/
│   ├── raw/
│   │   ├── vector/         # Data spasial vektor
│   │   ├── raster/         # Data raster dan elevasi
│   │   └── tabular/        # Data tabular dan metadata
│   └── qgis/               # Proyek QGIS
├── database/
│   └── schema_erd.sql      # Dokumentasi/pendukung struktur database
├── docs/
│   ├── database_erd.png
│   ├── ogc_services_guide.md
│   ├── system_architecture.png
│   └── user_personas_and_stories.md
└── archive/                # Arsip berkas proyek
```

Struktur dan isi repository dapat berkembang. Tidak semua dataset operasional harus disimpan di GitHub. Periksa ukuran, lisensi, dan aturan `.gitignore` sebelum menambahkan data baru.

## Persyaratan

- Python 3.10 atau lebih baru. Gunakan versi Python yang kompatibel dengan dependensi di `requirements.txt`.
- PostgreSQL dengan ekstensi PostGIS.
- Tabel, view, kolom geometri, dan fungsi spasial yang dibutuhkan aplikasi.
- Koneksi internet untuk mengakses layanan peta, pencarian kampus, citra satelit, dan elevasi terrain.
- Browser modern dengan dukungan JavaScript dan WebGL untuk pengalaman peta 3D.

## Menjalankan Aplikasi Secara Lokal

### 1. Clone repository

```bash
git clone https://github.com/DenisLedok/sigma-geoportal-malang.git
cd sigma-geoportal-malang
```

### 2. Buat dan aktifkan virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Jika PowerShell memblokir aktivasi, jalankan perintah berikut hanya untuk sesi terminal saat ini:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instal dependensi

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Konfigurasikan koneksi database

Buat file `.streamlit/secrets.toml` di komputer lokal. Buat folder `.streamlit` jika belum tersedia.

Contoh konfigurasi:

```toml
[postgresql]
host = "HOST_DATABASE"
port = 5432
username = "USERNAME_DATABASE"
password = "PASSWORD_DATABASE"
database = "NAMA_DATABASE"
```

Untuk PostgreSQL lokal, host dapat menggunakan `localhost`. Untuk database cloud seperti Neon, gunakan detail koneksi yang disediakan oleh penyedia database.

Modul `db.py` membaca konfigurasi dari environment variables atau Streamlit Secrets. Koneksi ke host selain `localhost`, `127.0.0.1`, atau `::1` menggunakan SSL.

**Keamanan kredensial:**
- Jangan memasukkan password, connection string, atau file `secrets.toml` ke GitHub.
- Jangan menampilkan kredensial pada screenshot, log, atau laporan.
- Jika kredensial terlanjur terunggah, segera rotasi password pada penyedia database.
- Pastikan file rahasia tetap dikecualikan oleh `.gitignore`.

### 5. Jalankan Streamlit

```bash
python -m streamlit run app.py
```

Buka alamat lokal yang ditampilkan Streamlit, biasanya:

```text
http://localhost:8501
```

## Deployment Streamlit Community Cloud

Aplikasi produksi menggunakan Streamlit Community Cloud dengan repository GitHub ini.

1. Hubungkan repository `DenisLedok/sigma-geoportal-malang` ke Streamlit Community Cloud.
2. Pilih branch `main`.
3. Atur file utama menjadi `app.py`.
4. Buka pengaturan aplikasi dan masuk ke bagian **Secrets**.
5. Tambahkan konfigurasi database menggunakan format TOML berikut.

```toml
[postgresql]
host = "HOST_DATABASE"
port = 5432
username = "USERNAME_DATABASE"
password = "PASSWORD_DATABASE"
database = "NAMA_DATABASE"
```

6. Simpan konfigurasi. Streamlit Cloud akan memasang dependensi dari `requirements.txt` dan menjalankan aplikasi.
7. Periksa log aplikasi apabila deployment atau pemuatan halaman gagal.

Jangan pernah menaruh rahasia database pada file Python atau commit Git. Untuk GeoServer, environment variable `GEOSERVER_BASE_URL` dapat digunakan apabila alamat layanan HTTPS publik telah tersedia dan dapat diakses.

## Kebutuhan Struktur Database

Nama objek berikut merupakan objek yang dirujuk oleh modul aplikasi. Pastikan objek dan kolom yang digunakan kueri tersedia pada database yang terhubung.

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

Mode 3D menggunakan geometri batas administrasi yang dibaca aplikasi dari data kecamatan. Pencarian kampus menggunakan Nominatim dan tidak memerlukan tabel kampus khusus pada database SIGMA.

Aplikasi tidak membuat skema atau mengimpor dataset secara otomatis. Penyiapan, migrasi, dan pemulihan database harus dilakukan secara terpisah. Periksa `app.py` dan `db.py` sebelum mengubah nama tabel, view, fungsi, atau kolom.

## Dokumentasi Tambahan

Dokumentasi teknis dan pendukung tersedia pada folder `docs/`:

- [Diagram arsitektur sistem](docs/system_architecture.png)
- [Entity Relationship Diagram (ERD)](docs/database_erd.png)
- [Panduan layanan OGC](docs/ogc_services_guide.md)
- [Persona pengguna dan user stories](docs/user_personas_and_stories.md)

## Pemeriksaan dan Pemecahan Masalah

| Gejala | Pemeriksaan yang disarankan |
|---|---|
| Aplikasi tidak dapat terhubung ke database | Periksa Secrets, host, port, nama database, username, password, SSL, akses jaringan, dan status penyedia database. |
| Tabel, view, atau fungsi tidak ditemukan | Pastikan objek tersedia pada database yang benar dan nama kolom sesuai kueri aplikasi. |
| Peta tidak menampilkan data | Periksa hasil kueri, geometri, CRS, dan ketersediaan data. |
| Pencarian universitas tidak menghasilkan data | Periksa koneksi internet, kata kunci, cakupan Kota Malang, serta ketersediaan layanan Nominatim. |
| Mode 3D tidak tampil sempurna | Periksa dukungan WebGL browser, JavaScript, koneksi internet, serta akses ke layanan tile eksternal. |
| Citra satelit atau relief tidak muncul | Periksa koneksi ke layanan Esri dan AWS Terrain Tiles serta pembatasan jaringan/browser. |
| Deployment Streamlit gagal | Buka **Manage app → Logs** dan periksa traceback. Jangan membagikan isi Secrets atau password saat meminta bantuan. |
| Data yang tampil belum berubah | Beberapa kueri menggunakan cache Streamlit. Muat ulang aplikasi atau bersihkan cache setelah memastikan perubahan database berhasil. |

### Checklist sebelum mengubah aplikasi

- Ambil salinan atau catat commit terakhir yang diketahui berjalan baik.
- Periksa perubahan pada `app.py`, `db.py`, dan `requirements.txt`.
- Jangan mengubah skema database tanpa memeriksa ketergantungan modul.
- Uji aplikasi lokal dan setiap modul yang terdampak.
- Periksa log deployment setelah perubahan masuk ke branch `main`.
- Jangan menganggap deployment berhasil hanya karena commit sudah masuk ke GitHub.

## Sumber Data, Atribusi, dan Lisensi

Sumber, tahun, atribusi, lisensi, dan batasan penggunaan data spasial mengikuti metadata dataset masing-masing. Penggunaan layanan eksternal mengikuti ketentuan penyedia:

- [OpenStreetMap](https://www.openstreetmap.org/copyright) dan [Nominatim Usage Policy](https://operations.osmfoundation.org/policies/nominatim/).
- [Esri World Imagery](https://www.arcgis.com/home/item.html?id=10df2279f9684e4a9f6a7f08febac2a9).
- [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/).
- [MapLibre GL JS](https://maplibre.org/maplibre-gl-js/docs/).

Atribusi dan ketentuan layanan dapat berubah. Periksa kebijakan terbaru sebelum penggunaan skala besar atau penggunaan di luar kebutuhan akademik. Jangan menganggap seluruh dataset SIGMA memiliki lisensi yang sama.

---

**SIGMA Geoportal Kota Malang**  
Kelompok 10 · Infrastruktur Informasi Geospasial (CM234971)  
Departemen Teknik Geomatika · Institut Teknologi Sepuluh Nopember (ITS)
