```
PERSONA, USER STORY, DAN SKENARIO UJI PENGGUNA
GEOPORTAL KOTA MALANG
Praktikum Minggu 14
```

# `Catatan:` 

```
Persona di bawah merupakan gambaran calon pengguna (fiktif) untuk membantu
mengidentifikasi kebutuhan Geoportal Kota Malang. Nama dan profil bukan data
responden nyata. Bagian skenario uji pengguna harus diisi setelah pengujian
langsung oleh tiga orang di luar kelompok.
```

```
======================================================================
```

# `1. PERSONA` 

```
======================================================================
```

|`PERSONA 1`<br>`Nama dan peran`|`: Adella Faizah — Staf perencanaan Bappeda Kota Malang`|
|---|---|
|`Kategori pengguna`<br>`Tujuan utama`<br>|`: Pengambil keputusan`<br>`: Melihat persebaran fasilitas umum dan zona bahaya`<br>`sebagai bahan pertimbangan perencanaan wilayah.`|
|`Kemampuan GIS`|`: Rendah`|
|`Perangkat`<br>`Kebutuhan data`<br>|`: Laptop dan telepon pintar`<br>`: Batas kecamatan, fasilitas kesehatan, sekolah,`<br>`zona bahaya, dan DEMNAS.`|
|`Cara mengakses`<br>|`: Portal web untuk melihat peta dan informasi; unduh`<br>`data apabila tersedia.`|
|`PERSONA 2`||
|`Nama dan peran`<br>`Kategori pengguna`<br>`Tujuan utama`<br>|`: Anggun Citra — Mahasiswa Geomatika`<br>`: Publik / analis`<br>`: Memperoleh data spasial Kota Malang untuk keperluan`<br>`pembelajaran dan analisis SIG.`|
|`Kemampuan GIS`|`: Tinggi`|
|`Perangkat`|`: Laptop dengan QGIS dan browser.`|
|`Kebutuhan data`<br>|`: Batas kecamatan, sekolah, fasilitas kesehatan,`<br>`zona bahaya, dan DEMNAS beserta atribut dan metadata.`|
|`Cara mengakses`<br>|`: QGIS melalui layanan WMS/WFS dan browser untuk`<br>`melihat informasi layanan.`|
|`PERSONA 3`||
|`Nama dan peran`<br>`Kategori pengguna`<br>`Tujuan utama`<br>|`: Hams Condud — Analis GIS pada instansi pemerintah`<br>`: Analis`<br>`: Mengintegrasikan data Geoportal Kota Malang dengan`<br>`data spasial lain untuk mendukung analisis wilayah.`|
|`Kemampuan GIS`|`: Tinggi`|
|`Perangkat`<br>`Kebutuhan data`<br>|`: Komputer/laptop dengan QGIS dan browser.`<br>`: Layer batas kecamatan, sekolah, fasilitas kesehatan,`<br>`zona bahaya, serta DEMNAS.`|
|`Cara mengakses`<br>`===================`<br>`2. USER STORY`|`: Layanan OGC WMS/WFS; WCS untuk data raster DEMNAS.`<br>`===================================================`|



```
======================================================================
```

# `US-01` 

# `User story:` 

```
Sebagai staf perencanaan, saya ingin melihat persebaran sekolah dan fasilitas
kesehatan berdasarkan batas kecamatan, agar dapat memahami distribusi
fasilitas umum di Kota Malang.
```

# `Kriteria penerimaan:` 

- `Layer sekolah, fasilitas kesehatan, dan kecamatan dapat ditampilkan.` 

- `Informasi atribut dapat diperiksa pada layer yang tersedia.` 

- `Tampilan peta memiliki cakupan wilayah Kota Malang.` 

```
Komponen geoportal : Peta dan informasi layer
Query/layanan       : WMS dan WFS GeoServer
Prioritas           : W (Wajib)
```

```
US-02
User story:
Sebagai analis GIS, saya ingin membuka layer zona bahaya melalui QGIS
menggunakan layanan OGC, agar dapat mengintegrasikannya dengan data spasial
lain untuk analisis lanjutan.
```

```
Kriteria penerimaan:
```

- `Layer zona bahaya dapat diakses melalui endpoint WMS/WFS.` 

- `Layer dapat dimuat pada klien GIS yang mendukung layanan tersebut.` 

- `Sistem koordinat dan informasi atribut dapat dibaca dengan benar.` 

```
Komponen geoportal : Layanan OGC
Query/layanan       : GeoServer WMS/WFS
Prioritas           : W (Wajib)
```

```
US-03
User story:
Sebagai mahasiswa, saya ingin melihat informasi metadata suatu dataset,
agar dapat mengetahui judul, sumber, tahun data, dan layanan yang tersedia
sebelum menggunakan data tersebut.
```

```
Kriteria penerimaan:
```

- `Metadata menampilkan identitas dan informasi dasar dataset.` 

- `Informasi tahun data dan sumber dapat dibaca apabila tersedia.` 

- `Endpoint layanan WMS/WFS ditampilkan apabila sudah terdaftar.` 

```
Komponen geoportal : Katalog metadata
Query/layanan       : Tabel dataset_metadata pada PostgreSQL
Prioritas           : W (Wajib)
```

```
US-04
```

```
User story:
Sebagai analis GIS, saya ingin memperoleh data elevasi DEMNAS melalui
layanan raster, agar dapat menggunakannya untuk analisis topografi.
```

```
Kriteria penerimaan:
```

- `Coverage DEMNAS tersedia pada layanan WCS GeoServer.` 

- `DescribeCoverage dapat menampilkan informasi coverage.` 

- `GetCoverage dapat menghasilkan data raster GeoTIFF yang dapat dibaca.` 

```
Komponen geoportal : Layanan data raster
Query/layanan       : WCS 2.0.1, coverage iig__demnas
Prioritas           : S (Sebaiknya)
```

```
Keterangan prioritas:
W = Wajib, S = Sebaiknya, C = Jika sempat.
```

```
======================================================================
3. SKENARIO UJI PENGGUNA
======================================================================
```

```
Petunjuk:
```

```
Mintalah tiga orang di luar kelompok untuk mencoba geoportal/aplikasi yang
benar-benar sudah tersedia. Catat keberhasilan, waktu, dan kendala sesuai
hasil pengamatan. Jangan mengisi hasil sebelum pengujian dilakukan.
```

```
T1. Menemukan jumlah fasilitas kesehatan di salah satu kecamatan.
Penguji 1: Belum diuji
Penguji 2: Belum diuji
Penguji 3: Belum diuji
```

```
Masalah yang ditemukan: Diisi setelah pengujian.
```

```
T2. Mencari fasilitas dalam radius 1 km dari titik yang dipilih.
Penguji 1: Belum diuji
Penguji 2: Belum diuji
Penguji 3: Belum diuji
Masalah yang ditemukan: Diisi setelah pengujian.
Catatan: Isi tugas ini hanya jika fitur pencarian radius tersedia pada aplikasi.
T3. Mengunduh daftar objek terpapar dalam format GeoJSON.
Penguji 1: Belum diuji
Penguji 2: Belum diuji
Penguji 3: Belum diuji
Masalah yang ditemukan: Diisi setelah pengujian.
Catatan: Isi tugas ini hanya jika fitur analisis objek terpapar dan unduh
GeoJSON tersedia. Jika belum tersedia, catat sebagai fitur yang belum dapat
diuji.
T4. Menemukan informasi lisensi dan tahun dataset sekolah.
Penguji 1: Belum diuji
Penguji 2: Belum diuji
Penguji 3: Belum diuji
Masalah yang ditemukan: Diisi setelah pengujian.
T5. Menyalin URL WMS dan membuka layer melalui QGIS.
Penguji 1: Belum diuji
Penguji 2: Belum diuji
Penguji 3: Belum diuji
Masalah yang ditemukan: Diisi setelah pengujian.
Format pencatatan setiap penguji:
- Berhasil / tidak berhasil:
- Waktu pengerjaan:
- Kendala atau komentar:
Skor kepuasan (1–5) dan komentar penguji:
Penguji 1: Belum diisi setelah pengujian.
Penguji 2: Belum diisi setelah pengujian.
Penguji 3: Belum diisi setelah pengujian.
```

```
======================================================================
4. DIAGRAM PROSES BISNIS
======================================================================
```

```
ALUR PROSES:
```

```
1. SUMBER DATA
   Pelaku : Produsen data
   Kegiatan:
   Menyediakan data batas administrasi, sekolah, fasilitas kesehatan,
   zona bahaya, dan DEMNAS Kota Malang.
```

```
                         |
                         v
```

```
2. VALIDASI DAN PENYIAPAN DATA
   Pelaku : Wali data
   Kegiatan:
   Memeriksa kelengkapan atribut, geometri, sistem koordinat, sumber,
   tahun data, dan kesesuaian data sebelum disimpan.
```

```
                         |
                         v
```

`3. PENYIMPANAN DATA SPASIAL Pelaku : Pengelola basis data Kegiatan: Menyimpan dan mengelola data pada PostgreSQL/PostGIS serta menghubungkan data dengan informasi metadata dataset.` 

```
                         |
                         v
```

```
4. PUBLIKASI LAYANAN
   Pelaku : Pengelola GeoServer
   Kegiatan:
   Mempublikasikan layer melalui GeoServer sebagai layanan WMS dan WFS.
   Data raster DEMNAS disediakan melalui layanan WCS.
```

`5. AKSES DAN PEMANFAATAN DATA Pelaku : Pengguna Kegiatan:` 

```
   Mengakses peta dan informasi melalui klien GIS atau aplikasi yang
   mendukung layanan OGC. Pengguna dapat memanfaatkan data sesuai
   ketersediaan layanan dan hak penggunaannya.
```

```
                         |
                         v
```

```
6. UMPAN BALIK DAN KOREKSI
   Pelaku : Pengguna dan pengelola geoportal
   Kegiatan:
   Pengguna menyampaikan kesalahan informasi, kebutuhan data, atau
   kendala layanan kepada pengelola untuk ditindaklanjuti.
```

```
                         |
                         v
```

`7. PEMUTAKHIRAN DATA Pelaku : Produsen data, wali data, dan pengelola geoportal Kegiatan:` 

```
   Melakukan perbaikan atau pembaruan data, memperbarui basis data dan
   metadata, kemudian memperbarui layanan apabila diperlukan.
```

```
Alur berulang kembali ke tahap validasi dan penyiapan data.
```

```
======================================================================
CATATAN PENYESUAIAN DENGAN HASIL PRAKTIKUM
======================================================================
```

```
Layer/layanan yang telah muncul pada hasil pengujian:
```

- `iig:kecamatan` 

- `iig:sekolah` 

- `iig:faskes_per_jenis` 

- `iig:zona_bahaya` 

- `iig__demnas (coverage WCS)` 

```
Pengujian Python/OWSLib yang telah berhasil berdasarkan keluaran CMD:
```

- `WMS GetCapabilities dan GetMap berhasil; gambar PNG tersimpan.` 

- `WFS GetCapabilities dan GetFeature untuk iig:sekolah berhasil; 500 fitur diterima pada pengujian tersebut.` 

- `CQL_FILTER jenjang SMA/SMK menghasilkan 82 fitur.` 

- `WCS DescribeCoverage dan GetCoverage untuk iig__demnas berhasil; GeoTIFF 1660 x 1881 piksel terbaca dengan CRS EPSG:32749.` 

# `Catatan:` 

```
Hasil pengujian teknis di atas bukan pengganti skenario uji pengguna.
Hasil uji pengguna tetap harus diperoleh dari tiga orang yang mencoba
secara langsung. Jangan menyatakan fitur radius, unduh objek terpapar,
atau fungsi aplikasi lain berhasil jika belum benar-benar tersedia
dan diuji.
```

