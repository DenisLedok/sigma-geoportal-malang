# Panduan Layanan OGC GeoServer — Geoportal Kota Malang

**Kelompok 10 · Infrastruktur Informasi Geospasial (CM234971)**  
**Workspace GeoServer:** `iig`  
**Database sumber:** `geoportal_saya` (PostgreSQL/PostGIS)  
**CRS data vektor:** EPSG:32749 (WGS 84 / UTM zone 49S)

> Panduan ini disusun dari dokumentasi praktikum, checklist uji layanan, dan endpoint yang pernah tercatat pada tabel `dataset_metadata`. Nama layer dan coverage perlu dicocokkan kembali dengan daftar **Layer Preview / GetCapabilities** pada GeoServer yang sedang berjalan. Jangan menganggap nama pada contoh praktikum lama otomatis sama dengan nama publikasi terakhir.

---

## 1. Tujuan

GeoServer digunakan untuk menerbitkan data geospasial Geoportal Kota Malang melalui layanan Open Geospatial Consortium (OGC):

- **WMS (Web Map Service):** menampilkan peta sebagai gambar.
- **WFS (Web Feature Service):** menyediakan fitur vektor beserta atributnya.
- **WCS (Web Coverage Service):** menyediakan data raster/coverage, termasuk DEMNAS.

Layanan dapat digunakan dari browser, QGIS, dan klien Python.

## 2. Konfigurasi layanan

Konfigurasi yang tercatat pada dokumentasi praktikum:

| Komponen | Konfigurasi |
|---|---|
| Alamat GeoServer lokal | `http://localhost:8080/geoserver` |
| Workspace | `iig` |
| Database PostGIS | `geoportal_saya` |
| Host database | `localhost` |
| Port database | `5432` |
| Schema | `public` |
| Data store PostGIS | `postgis_geoportal` |
| Pengguna database | `postgres` |
| CRS data vektor | `EPSG:32749` |

Password database dan password administrator GeoServer **tidak dicantumkan** dalam panduan atau repositori. Simpan kredensial pada konfigurasi lokal yang tidak ikut dikumpulkan.

### 2.1 Memastikan GeoServer aktif

Jalankan GeoServer sesuai instalasi kelompok, kemudian buka:

`http://localhost:8080/geoserver`

Masuk ke halaman utama GeoServer. Jika halaman tidak terbuka, periksa apakah layanan GeoServer sudah dijalankan dan port `8080` tidak sedang digunakan aplikasi lain.

### 2.2 Memeriksa workspace dan data store

Di antarmuka GeoServer:

1. Buka **Data → Workspaces** dan pastikan workspace `iig` tersedia.
2. Buka **Data → Stores** dan periksa PostGIS data store `postgis_geoportal`.
3. Pastikan data store mengarah ke database `geoportal_saya`, host `localhost`, port `5432`, dan schema `public`.
4. Pastikan koneksi berhasil sebelum memeriksa atau menerbitkan layer.

Dokumentasi praktikum juga mencatat DEM disediakan melalui store GeoTIFF yang digunakan untuk layanan WCS. Periksa store raster tersebut secara terpisah dari PostGIS data store.

## 3. Daftar layer dan status pengujian

Nama berikut diambil dari checklist dan endpoint metadata yang pernah ditampilkan selama praktikum.

| Layer / coverage | Jenis data | Layanan yang tercatat | Catatan |
|---|---|---|---|
| `iig:kecamatan` | Vektor poligon | WMS, WFS | WMS dan SLD telah dicatat diuji; WMS/WFS pernah diuji melalui QGIS pada dokumentasi praktikum. |
| `iig:sekolah` | Vektor titik | WMS, WFS | WFS dan atribut telah dicatat terbaca di QGIS; WMS/WFS diuji melalui klien. |
| `iig:faskes_per_jenis` | SQL View / vektor | WMS, WFS | SQL View berhasil dibuat dan diuji melalui WMS; periksa kembali dukungan WFS dan tampilannya di QGIS. |
| `iig:zona_bahaya` | Vektor poligon | WMS, WFS | WMS, filter CQL, dan SLD telah diuji; bukti uji QGIS perlu dipastikan. |
| DEMNAS | Raster | WCS; WMS jika coverage dipublikasikan untuk tampilan | Raster telah diuji melalui WCS. Nama coverage harus diambil dari `DescribeCoverage`. |

**Catatan perbedaan nama layer:** dokumentasi publikasi awal M10–11 menyebut layer batas kecamatan dengan nama `batas_kecamatan`, sedangkan checklist dan endpoint metadata yang lebih baru mencatat `iig:kecamatan`. Gunakan nama yang benar-benar muncul di **Layer Preview** dan respons **GetCapabilities** pada GeoServer saat ini. Jangan mengganti nama layer hanya berdasarkan panduan lama.

Metadata yang pernah ditampilkan menunjukkan endpoint WMS/WFS untuk DS01, DS03, DS04, dan DS05. DS02 (jalan) dan DS06 (tutupan lahan) belum memiliki endpoint pada hasil metadata yang ditampilkan. DS07 (DEMNAS) memiliki WMS dan layanan raster WCS, bukan WFS. Pastikan kondisi terakhir melalui GeoServer sebelum menyatakan semua layer telah diterbitkan.

## 4. Endpoint layanan

Gunakan alamat berikut ketika GeoServer berjalan pada komputer yang sama:

### 4.1 WMS

**GetCapabilities:**

`http://localhost:8080/geoserver/iig/wms?service=WMS&version=1.3.0&request=GetCapabilities`

GetCapabilities menampilkan informasi layanan, layer yang tersedia, CRS, dan operasi yang didukung.

**GetMap:**

GetMap meminta gambar peta untuk layer yang dipilih. Contoh pola permintaan:

```text
http://localhost:8080/geoserver/iig/wms
?service=WMS
&version=1.3.0
&request=GetMap
&layers=iig:kecamatan
&styles=
&crs=EPSG:32749
&bbox=<xmin>,<ymin>,<xmax>,<ymax>
&width=800
&height=600
&format=image/png
```

Ganti nilai `<xmin>,<ymin>,<xmax>,<ymax>` dengan batas wilayah yang sesuai. Jangan memakai angka BBOX dari wilayah atau CRS lain. QGIS dapat membentuk permintaan GetMap secara otomatis saat layer WMS ditampilkan.

**GetFeatureInfo:**

GetFeatureInfo digunakan untuk meminta informasi fitur pada lokasi piksel tertentu dari peta WMS. Operasi ini dijalankan melalui fungsi **Identify Features** di QGIS setelah layer WMS aktif, selama layer mendukung query dan atribut yang ingin ditampilkan.

### 4.2 WFS

**GetCapabilities:**

`http://localhost:8080/geoserver/iig/ows?service=WFS&version=2.0.0&request=GetCapabilities`

**GetFeature dalam format GeoJSON:**

Contoh untuk layer sekolah:

`http://localhost:8080/geoserver/iig/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=iig:sekolah&outputFormat=application/json`

Untuk layer lain, ganti `typeNames` dengan nama layer yang benar-benar tersedia, misalnya `iig:kecamatan` atau `iig:zona_bahaya`.

**DescribeFeatureType:**

Operasi ini digunakan untuk memeriksa struktur atribut layer WFS:

`http://localhost:8080/geoserver/iig/ows?service=WFS&version=2.0.0&request=DescribeFeatureType&typeNames=iig:sekolah`

### 4.3 Filter CQL pada WMS

Praktikum menguji filter CQL pada layer sekolah berdasarkan atribut `tingkat_asal`, untuk menampilkan jenjang `SMA / Setingkat`.

Pola parameter filter:

```text
CQL_FILTER=tingkat_asal='SMA / Setingkat'
```

Tambahkan parameter tersebut pada permintaan GetMap. Jika membuat URL secara manual, karakter khusus dan spasi pada nilai filter harus di-URL-encode. Pastikan nama atribut sama persis dengan atribut layer di GeoServer.

### 4.4 WCS untuk DEMNAS

WCS digunakan untuk mengakses coverage raster DEMNAS. Endpoint umum workspace:

`http://localhost:8080/geoserver/iig/wcs`

**GetCapabilities:**

`http://localhost:8080/geoserver/iig/wcs?service=WCS&version=2.0.1&request=GetCapabilities`

**DescribeCoverage:**

```text
http://localhost:8080/geoserver/iig/wcs
?service=WCS
&version=2.0.1
&request=DescribeCoverage
&coverageId=<COVERAGE_ID_DARI_GETCAPABILITIES>
```

**GetCoverage:**

Gunakan `coverageId` yang persis sama dengan hasil GetCapabilities/DescribeCoverage. Pilih format dan batas area sesuai opsi yang diumumkan oleh GeoServer.

> Jangan menggunakan `iig__dem_pulau_latihan` dari skrip template praktikum jika coverage tersebut bukan coverage DEMNAS Kota Malang milik kelompok. Nama coverage DEMNAS final belum dapat dipastikan dari bukti endpoint yang tersedia; ambil langsung dari GetCapabilities GeoServer.

## 5. Menghubungkan layanan ke QGIS

### 5.1 Menambahkan WMS

1. Pastikan GeoServer aktif.
2. Buka QGIS.
3. Pilih **Layer → Add Layer → Add WMS/WMTS Layer**.
4. Klik **New**.
5. Isi nama koneksi, misalnya `GeoServer Kota Malang WMS`.
6. Isi URL:

   `http://localhost:8080/geoserver/iig/wms`

7. Klik **OK**, kemudian **Connect**.
8. Pilih layer yang tersedia, misalnya `iig:kecamatan`.
9. Klik **Add** dan periksa tampilan peta.

### 5.2 Menambahkan WFS

1. Pilih **Layer → Add Layer → Add WFS Layer** (nama menu dapat berbeda menurut versi QGIS).
2. Buat koneksi baru dengan nama `GeoServer Kota Malang WFS`.
3. Isi URL:

   `http://localhost:8080/geoserver/iig/ows`

4. Klik **Connect**.
5. Pilih layer vektor yang tersedia, misalnya `iig:sekolah`.
6. Klik **Add**.
7. Buka tabel atribut dan pastikan atribut fitur dapat dibaca.

### 5.3 Memeriksa informasi fitur

Aktifkan layer WMS atau WFS yang sesuai, gunakan **Identify Features**, lalu klik objek pada peta. Untuk WFS, periksa juga tabel atribut agar nilai atribut dapat dibaca.

## 6. Menguji layanan melalui browser dan Python

### 6.1 Pengujian browser

Buka URL GetCapabilities WMS dan WFS pada bagian 4. Respons yang diharapkan adalah dokumen XML berisi informasi layanan. Untuk WFS GetFeature, respons yang diharapkan adalah GeoJSON dengan objek `features`.

### 6.2 Pengujian Python

Dokumentasi praktikum mencatat pengujian klien Python menggunakan skrip `uji_layanan_owslib.py` dengan OWSLib, GeoPandas, Rasterio, dan Requests. Pengujian mencakup:

- WMS GetCapabilities dan GetMap (PNG).
- WFS GetFeature, termasuk keluaran GeoJSON dan filter CQL.
- WCS DescribeCoverage dan GetCoverage untuk raster DEMNAS.

Jalankan skrip dari folder proyek sesuai lokasi file dan petunjuk pada skrip. Pastikan dependensi Python telah dipasang dari `requirements.txt` yang sesuai.

### 6.3 Pengujian kinerja

Skrip `m15_evaluasi/uji_kinerja.py` mengukur waktu respons awal dan total untuk permintaan WMS GetMap dan WFS GetFeature. Contoh menjalankan sepuluh pengulangan:

```cmd
python m15_evaluasi\uji_kinerja.py --n 10
```

Skrip menggunakan endpoint default:

`http://localhost:8080/geoserver/iig/ows`

Hasil disimpan sebagai `m15_evaluasi/hasil_kinerja.csv` dan ringkasan median, P95, serta maksimum ditampilkan di terminal. Acuan yang digunakan dalam praktikum adalah respons awal GetMap tidak lebih dari 5 detik.

## 7. Mengakses layanan dari komputer lain dalam jaringan lokal

Alamat `localhost` hanya menunjuk ke komputer tempat browser atau QGIS dijalankan. Jika layanan akan diuji oleh teman dari komputer lain pada jaringan Wi-Fi/LAN yang sama:

1. Pastikan komputer server dan komputer penguji berada pada jaringan yang sama.
2. Pada komputer server, jalankan `ipconfig` dan catat IPv4 adapter Wi-Fi/Ethernet yang aktif.
3. Dari komputer penguji, ganti `localhost` dengan IPv4 komputer server, misalnya pola `http://<IP-KOMPUTER-SERVER>:8080/geoserver`.
4. Pastikan GeoServer menerima koneksi dari jaringan, bukan hanya loopback.
5. Izinkan koneksi masuk pada Windows Firewall untuk port `8080` jika diperlukan.
6. Uji terlebih dahulu halaman GeoServer dan GetCapabilities dari komputer penguji.

Alamat IP lokal dapat berubah ketika perangkat tersambung ulang ke jaringan. Karena itu, gunakan alamat IPv4 terkini dari `ipconfig`. Akses LAN ini tidak otomatis membuat GeoServer dapat diakses melalui internet.

## 8. Style SLD

Style SLD diunggah melalui **Data → Styles → Add a new style**, divalidasi, lalu disimpan. Style yang sesuai ditetapkan sebagai **Default Style** pada layer.

Checklist praktikum mencatat SLD telah diterapkan pada `iig:kecamatan`, `iig:sekolah`, dan `iig:zona_bahaya`. Untuk layer lain, periksa kembali pengaturan **Publishing → Default Style** pada halaman konfigurasi layer.

## 9. Keamanan dan pemeliharaan

- Jangan menulis password PostgreSQL atau GeoServer di README, skrip, atau repositori Git.
- Jangan membagikan akun administrator GeoServer kepada penguji.
- Gunakan akun dengan hak minimum yang diperlukan untuk koneksi layanan.
- Pastikan atribusi dan lisensi setiap dataset dicantumkan pada katalog metadata.
- Simpan backup database dan konfigurasi/workspace GeoServer di lokasi aman.
- Setelah perubahan data, style, atau konfigurasi layanan, ulangi pengujian GetCapabilities, GetMap, GetFeature, dan WCS yang relevan.

## 10. Pemecahan masalah

| Gejala | Hal yang perlu diperiksa |
|---|---|
| Browser menampilkan `Connection refused` | GeoServer belum berjalan, port salah, atau firewall memblokir koneksi. |
| HTTP 404 | Periksa path `/geoserver`, nama workspace, dan endpoint layanan. |
| Layer tidak ditemukan | Periksa nama workspace:layer pada Layer Preview dan GetCapabilities. |
| WMS menghasilkan XML exception, bukan PNG | Periksa nama layer, CRS, BBOX, ukuran gambar, dan parameter GetMap. |
| WFS tidak menghasilkan GeoJSON | Periksa `typeNames`, versi WFS, `outputFormat`, dan status publikasi layer. |
| QGIS tidak dapat terhubung | Uji URL GetCapabilities dari browser dan periksa alamat koneksi QGIS. |
| Teman tidak dapat membuka `localhost` | Gunakan IPv4 komputer server pada jaringan lokal, bukan `localhost`. |
| WCS coverage tidak ditemukan | Ambil nama coverage aktual dari GetCapabilities dan DescribeCoverage; jangan menebak coverageId. |

## 11. Bukti pengujian yang disimpan

Untuk dokumentasi penyerahan, simpan tangkapan layar atau keluaran berikut pada folder `docs/hasil_uji/`:

1. Halaman GeoServer yang menunjukkan workspace `iig` dan layer yang diterbitkan.
2. Respons GetCapabilities WMS dan WFS.
3. Tampilan WMS pada QGIS.
4. Layer WFS pada QGIS beserta tabel atribut.
5. Respons GetFeature GeoJSON di browser.
6. Pengujian WCS DEMNAS melalui DescribeCoverage/GetCoverage.
7. Hasil skrip `uji_layanan_owslib.py`.
8. Hasil `uji_kinerja.py` dan file `hasil_kinerja.csv`.

Simpan hanya bukti pengujian yang benar-benar dilakukan. Jika suatu operasi belum diuji, tandai sebagai belum diuji pada checklist.

---

## 12. Acuan dokumentasi proyek

Panduan ini disusun dengan mengacu pada:

- `iig langkah.pdf`, bagian publikasi PostGIS melalui GeoServer, pengaturan SLD, Layer Preview, pengujian WMS/WFS/WCS, dan pembaruan metadata layanan.
- `checklist_uji_layanan.md` / checklist uji layanan OGC praktikum Minggu 14.
- `m15_evaluasi/uji_kinerja.py`.
- Struktur database `geoportal_saya` dan tabel `dataset_metadata`.
- Hasil pengujian layanan dan endpoint yang ditampilkan selama praktikum.

**Catatan akhir:** sebelum panduan ini dijadikan dokumentasi final, cocokkan kembali nama semua layer dan coverage dengan GetCapabilities GeoServer yang sedang aktif. Endpoint lokal pada panduan ini perlu diganti dengan alamat IP server jika layanan diakses dari komputer lain.
