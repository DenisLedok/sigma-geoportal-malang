# Mini Geoportal Kota Malang

## Kelompok 10 — Infrastruktur Informasi Geospasial

**Mata kuliah:** Infrastruktur Informasi Geospasial (CM234971)  
**Departemen:** Teknik Geomatika, Institut Teknologi Sepuluh Nopember (ITS)

### Anggota Kelompok

|No.|Nama|NRP|Peran|
|-:|-|-|-|
|1|Adella Faizah Rihaadatul Aisy|5016231010|Anggota|
|2|Anggun Citra Ramadhani|5016231038|Anggota|
|3|Intan Nur Fadhilla|5016231116|Anggota|
|4|Yuditya Denis Fitran Syah|5016241056|Anggota|
|5|Arya Agung Suryokusumo|5016241066|Anggota|

\---

## 1\. Ringkasan

Mini Geoportal Kota Malang dikembangkan untuk menyediakan akses dan visualisasi informasi geospasial wilayah Kota Malang. Data yang dikelola mencakup batas kecamatan, jaringan jalan, fasilitas pendidikan, fasilitas kesehatan, zona bahaya, tutupan lahan, dan data elevasi.

Geoportal ditujukan bagi masyarakat, mahasiswa, analis GIS, dan instansi yang membutuhkan informasi spasial untuk eksplorasi data serta mendukung analisis wilayah. Aplikasi menyediakan antarmuka peta berbasis web, sedangkan GeoServer menyediakan layanan geospasial standar agar data dapat diakses melalui perangkat lunak GIS seperti QGIS.

## 2\. Arsitektur

Alur umum sistem:

```text
Sumber data geospasial
        |
        v
Pemeriksaan dan validasi data
        |
        v
PostgreSQL + PostGIS
        |
        +--------------------------+
        |                          |
        v                          v
Aplikasi Streamlit             GeoServer
        |                       WMS/WFS/WCS
        |                          |
        +-------------+------------+
                      |
                      v
          Pengguna / QGIS / browser
```

### Komponen sistem

|Komponen|Fungsi|
|-|-|
|PostgreSQL|Sistem manajemen basis data|
|PostGIS|Menyimpan, mengelola, dan memproses data spasial|
|Python|Bahasa pemrograman aplikasi dan pengujian layanan|
|Streamlit|Menyediakan antarmuka aplikasi Geoportal|
|GeoPandas dan Pandas|Pengolahan data tabular dan geospasial|
|Folium dan Streamlit-Folium|Visualisasi peta interaktif|
|GeoServer|Menerbitkan layanan geospasial OGC|
|QGIS|Mengakses dan memeriksa layer melalui layanan OGC|

## 3\. Kebutuhan Perangkat Lunak

|Perangkat lunak|Versi yang digunakan|
|-|-|
|PostgreSQL|16.16|
|PostGIS|Perlu diisi sesuai versi yang terpasang|
|GeoServer|Perlu diisi sesuai versi yang terpasang|
|Python|3.12|
|Streamlit|Perlu diisi sesuai versi yang terpasang|
|GeoPandas|Perlu diisi sesuai versi yang terpasang|
|Pandas|Perlu diisi sesuai versi yang terpasang|
|Folium|Perlu diisi sesuai versi yang terpasang|
|Streamlit-Folium|Perlu diisi sesuai versi yang terpasang|
|SQLAlchemy|Perlu diisi sesuai versi yang terpasang|
|Psycopg|Perlu diisi sesuai versi yang terpasang|
|QGIS|Perlu diisi sesuai versi yang terpasang|

Paket Python yang digunakan aplikasi tercantum di `requirements.txt`.

## 4\. Cara Menjalankan (Dari Nol)

### 4.1. Persiapan perangkat lunak

Pastikan PostgreSQL 16, PostGIS, GeoServer, dan Python sudah terpasang. Pastikan layanan PostgreSQL dan GeoServer dapat dijalankan.

### 4.2. Menyiapkan basis data

Nama basis data yang digunakan:

```text
geoportal\_saya
```

Jika tersedia berkas backup basis data, buat basis data dan pulihkan backup dengan perintah berikut. Sesuaikan nama dan lokasi berkas backup dengan berkas yang benar-benar tersedia.

```cmd
createdb -U postgres geoportal\_saya
pg\_restore -U postgres -d geoportal\_saya "lokasi\\database\\backup.dump"
```

Jika basis data sudah tersedia dan berisi data praktikum, langkah pemulihan tidak perlu dilakukan ulang.

### 4.3. Mengatur koneksi database

Aplikasi membaca konfigurasi database dari environment variables atau Streamlit Secrets. Untuk menjalankan secara lokal, buat file `.streamlit/secrets.toml` di root repository dengan format berikut:

```toml
[postgresql]
host = "localhost"
port = 5432
username = "postgres"
password = "ISI_PASSWORD_POSTGRES"
database = "geoportal_saya"
```

Ganti nilai contoh sesuai konfigurasi PostgreSQL milik pengguna. File `secrets.toml` tidak boleh diunggah ke GitHub dan telah dikecualikan melalui `.gitignore`.

Untuk deployment Streamlit, masukkan konfigurasi yang sama melalui menu **App settings → Secrets**. Jangan menaruh password database di `app.py`, `db.py`, README, atau file yang di-commit. Modul `db.py` mendukung format bagian `[postgresql]` maupun environment variables dengan nama `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, dan `PGDATABASE`.

### 4.4. Menjalankan GeoServer

1. Jalankan layanan GeoServer.
2. Buka halaman GeoServer melalui browser:

   `http://localhost:8080/geoserver/web`

3. Masuk menggunakan akun GeoServer.
4. Pastikan workspace `iig` dan data store yang terhubung ke basis data sudah tersedia.
5. Pastikan layer yang diperlukan sudah diterbitkan dan gaya SLD telah diterapkan.
6. Uji layanan melalui URL GetCapabilities pada bagian [Layanan OGC](#7-layanan-ogc).

### 4.5. Menjalankan aplikasi Streamlit

Buka terminal pada folder utama repository, yaitu folder yang berisi `app.py`, `db.py`, dan `requirements.txt`.

Pasang dependensi:

```powershell
python -m pip install -r requirements.txt
```

Pastikan konfigurasi database sudah tersedia melalui `.streamlit/secrets.toml` atau environment variables, kemudian jalankan aplikasi:


```cmd
python -m streamlit run app.py
```

Untuk mengizinkan perangkat lain pada jaringan lokal yang sama mengakses aplikasi, jalankan:

```cmd
python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501
```

Aplikasi dapat dibuka pada komputer server melalui:

`http://localhost:8501`

Perangkat lain pada jaringan lokal yang sama dapat menggunakan alamat IP lokal komputer server, misalnya:

`http://192.168.18.27:8501`

Alamat IP dapat berbeda jika komputer terhubung ke jaringan lain. Akses jaringan juga bergantung pada pengaturan firewall Windows.

## 5\. Data dan Lisensi

Daftar berikut merangkum dataset yang digunakan dalam proyek. Informasi sumber, tahun, dan lisensi harus mengikuti metadata atau dokumentasi sumber data asli.

|Dataset|Sumber|Tahun|CRS|Lisensi|
|-|-|-|-|-|
|Batas administrasi kecamatan|Perlu dilengkapi dari sumber data|Perlu diverifikasi|EPSG:32749|Perlu diverifikasi|
|Jaringan jalan|Perlu dilengkapi dari sumber data|Perlu diverifikasi|EPSG:32749|Perlu diverifikasi|
|Fasilitas pendidikan/sekolah|Perlu dilengkapi dari sumber data|Perlu diverifikasi|EPSG:32749|Perlu diverifikasi|
|Fasilitas kesehatan|Perlu dilengkapi dari sumber data|Perlu diverifikasi|EPSG:32749|Perlu diverifikasi|
|Zona bahaya|Perlu dilengkapi dari sumber data|Perlu diverifikasi|EPSG:32749|Perlu diverifikasi|
|Tutupan lahan|Perlu dilengkapi dari sumber data|Belum terisi pada metadata DS06|EPSG:32749|Perlu diverifikasi|
|DEMNAS|Perlu dilengkapi dari sumber data|Perlu diverifikasi|Periksa CRS raster|Perlu diverifikasi|

**Catatan:** Hasil QA akhir sebelumnya menunjukkan metadata dataset DS06 belum memiliki nilai `tahun\_data`. Lengkapi informasi tersebut berdasarkan sumber data sebelum menyatakan metadata seluruh dataset lengkap. CRS tabel vektor yang diperiksa pada QA adalah EPSG:32749; CRS raster DEMNAS perlu diperiksa tersendiri.

## 6\. Query Spasial Utama

Tabel berikut mencantumkan operasi yang relevan dengan pengelolaan dan pemeriksaan data. Lokasi query aplikasi perlu dicocokkan kembali dengan kode sumber sebelum dokumentasi dinyatakan final.

|No.|Pertanyaan / kebutuhan spasial|Fungsi atau operasi PostGIS/SQL|Lokasi di kode|
|-:|-|-|-|
|1|Mengambil data fasilitas kesehatan berdasarkan jenis|`SELECT`, `GROUP BY`|`m13\_fungsi\_spasial/python/app.py` dan/atau `db.py`|
|2|Memilih objek berdasarkan hubungan spasial dengan wilayah|`ST\_Intersects`|Perlu diverifikasi pada query aplikasi|
|3|Memeriksa geometri kosong atau tidak valid|`ST\_IsEmpty`, `ST\_IsValid`|`m15\_evaluasi/qa\_akhir.sql`|
|4|Menghitung jumlah fitur pada tabel|`COUNT(\*)`|`m15\_evaluasi/qa\_akhir.sql`|
|5|Memeriksa referensi sistem koordinat dan tipe geometri|`geometry\_columns`|`m15\_evaluasi/qa\_akhir.sql`|

## 7\. Layanan OGC

GeoServer menggunakan workspace `iig`. Endpoint berikut menggunakan `localhost`, sehingga alamat tersebut berlaku pada komputer yang menjalankan GeoServer. Untuk akses dari komputer lain di jaringan lokal, ganti `localhost` dengan alamat IP komputer server.

### 7.1. Endpoint GetCapabilities

**WMS**

```text
http://localhost:8080/geoserver/iig/wms?service=WMS\&version=1.3.0\&request=GetCapabilities
```

**WFS**

```text
http://localhost:8080/geoserver/iig/ows?service=WFS\&version=2.0.0\&request=GetCapabilities
```

**WCS**

```text
http://localhost:8080/geoserver/iig/wcs?service=WCS\&version=2.0.1\&request=GetCapabilities
```

### 7.2. Layer yang diterbitkan

|Layer|WMS|WFS/WCS|
|-|-|-|
|`iig:kecamatan`|GetMap|WFS GetFeature|
|`iig:sekolah`|GetMap|WFS GetFeature|
|`iig:faskes\_per\_jenis`|GetMap|WFS GetFeature|
|`iig:zona\_bahaya`|GetMap|WFS GetFeature|
|`iig:tutupan\_lahan`|Periksa ketersediaan layer|Periksa ketersediaan layer|
|DEMNAS|Periksa nama coverage yang diterbitkan|WCS|

Gunakan nama layer atau coverage yang benar-benar tampil pada daftar Layers/Coverages GeoServer. Untuk DEMNAS, layanan unduh raster menggunakan WCS, bukan WFS.

## 8\. Keterbatasan

1. Kelengkapan metadata masih memerlukan pemeriksaan. Pada hasil QA yang diperoleh, dataset DS06 memiliki kolom `tahun\_data` yang belum terisi.
2. Pengujian kinerja dilakukan terhadap layer yang tercantum pada keluaran `uji\_kinerja.py`. Hasil yang diperoleh menunjukkan waktu respons awal berada di bawah ambang 5 detik untuk request yang diuji.
3. Akses menggunakan `localhost` hanya berlaku pada komputer server. Akses dari perangkat lain memerlukan alamat IP lokal, jaringan yang sama, serta konfigurasi firewall yang sesuai.
4. Sumber data, tahun data, lisensi, dan beberapa versi perangkat lunak perlu dilengkapi berdasarkan dokumentasi sumber dan instalasi yang sebenarnya.
5. Nama layer dan coverage untuk setiap layanan harus diperiksa kembali pada GeoServer sebelum endpoint dibagikan kepada pengguna.

\---

**Mini Geoportal Kota Malang — Kelompok 10**  
Infrastruktur Informasi Geospasial (CM234971)  
Departemen Teknik Geomatika, ITS

