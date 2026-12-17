# Checklist Uji Layanan OGC — Minggu 14

Isi satu baris per layer yang diterbitkan. Simpan tangkapan layar sebagai bukti (wajib untuk laporan akhir).

|No|Layer (workspace:nama)|WMS GetMap di QGIS|WMS GetFeatureInfo|WFS di QGIS (atribut terbaca)|WFS GetFeature JSON di browser|Gaya SLD tampil|CRS benar|Keterangan|
|-|-|-|-|-|-|-|-|-|
|1|iig:kecamatan|☑|☐|☐|☐|☑|☑|WMS sudah ditampilkan di QGIS dan SLD-nya sudah diterapkan.|
|2|iig:sekolah|☐|☐|☑|☐|☑|☑|WFS sudah ditampilkan di QGIS, atribut terbaca, dan SLD sudah diterapkan.|
|3|iig:faskes\_per\_jenis|☐|☐|☐|☐|☐|☑|SQL View berhasil dibuat dan diuji melalui WMS, tetapi belum diuji di QGIS.|
|4|iig:zona\_bahaya|☐|☐|☐|☐|☑|☑|WMS GetMap dan SLD sudah diuji, tetapi belum ada bukti bahwa layer ini diuji melalui QGIS.|
|5|iig:demnas|☐|☐|☐|☐|☐|☑|data raster sudah diterbitkan dan diuji melalui WCS.|

**Uji klien kedua** (pilih minimal satu selain QGIS): ☑ Python/OWSLib (`uji\_layanan\_owslib.py`) ☐ Leaflet/Folium di aplikasi ☐ R `sf::st\_read("WFS:...")` ☐ ArcGIS/klien lain

**Uji kinerja sederhana** (bandingkan dengan acuan QoS INSPIRE: respons awal GetMap ≤ 5 detik):

|Request|Ukuran gambar|Waktu respons (detik)|Catatan|
|-|-|-|-|
|GetMap iig:kecamatan|800×600; 50.058 byte|0,227 detik|Berhasil, PNG valid|
|GetMap iig:zona\_bahaya + CQL\_FILTER|800×600 (27.846 byte)|0,131 detik|Filter Kecamatan Klojen, HTTP 200, PNG valid|
|GetFeature iig:sekolah (JSON)|–|0,461 detik|HTTP 200, JSON valid; 1.238 fitur|

**Keamanan minimum** ☐ password admin GeoServer sudah diganti ☐ akun PostgreSQL untuk GeoServer bukan superuser (opsional) ☑ tidak ada kredensial di repositori Git


NARASI UNGUK LPORAN JANGAN LUPA HAPUS :

\*\*Uji Kinerja Sederhana\*\*



Pengujian kinerja layanan GeoServer dilakukan dengan mengukur waktu respons dan ukuran data yang diterima menggunakan pustaka Python Requests. Pengujian GetMap pada layer kecamatan dengan ukuran gambar 800 × 600 piksel menghasilkan file PNG sebesar 50.058 byte dengan waktu respons 0,227 detik. Pengujian GetMap pada layer zona bahaya menggunakan filter CQL berdasarkan Kecamatan Klojen menghasilkan file PNG sebesar 27.846 byte dengan waktu respons 0,131 detik. Sementara itu, pengujian GetFeature pada layer sekolah menghasilkan data berformat GeoJSON sebanyak 1.238 fitur dengan ukuran respons 462.834 byte dan waktu respons 0,461 detik. Kedua pengujian GetMap menunjukkan waktu respons di bawah acuan QoS INSPIRE sebesar 5 detik. Hasil tersebut menunjukkan bahwa layanan GeoServer dapat memberikan respons terhadap permintaan data spasial dengan baik pada lingkungan pengujian lokal.

