# Template Persona, User Story, dan Skenario Uji Pengguna — Geoportal Kota Malang

## 1\. Persona (buat 2–3 persona untuk geoportal kelompok)

|Elemen|Persona 1|Persona 2|Persona 3|
|-|-|-|-|
|Nama \& peran|Bu Rina, staf Bappeda|Dimas, mahasiswa geomatika|Pak Arif, analis GIS dinas|
|Kategori pengguna|pengambil keputusan / analis / publik / pengembang aplikasi|||
|Tujuan utama||||
|Kemampuan GIS (rendah/sedang/tinggi)||||
|Perangkat yang dipakai||||
|Kebutuhan data||||
|Cara mengakses (portal web / WMS-WFS / unduh)||||

## 2\. User story (format: Sebagai <peran>, saya ingin <fungsi>, agar <manfaat>)

|ID|User story|Kriteria penerimaan (dapat diuji)|Komponen geoportal|Query/layanan terkait|Prioritas (W/S/C)|
|-|-|-|-|-|-|
|US-01|Sebagai staf BPBD, saya ingin melihat sekolah di zona banjir tinggi, agar dapat memprioritaskan sosialisasi evakuasi|Daftar sekolah tampil < 5 detik, dapat diunduh CSV|Peta + analisis + unduh|fn\_objek\_terpapar / ST\_Intersects|W|
|US-02|Sebagai analis GIS di dinas lain, saya ingin memuat layer zona bahaya ke QGIS, agar dapat menggabungkannya dengan data saya|Layer terbuka via WMS/WFS di QGIS tanpa unduh manual|Layanan OGC|GeoServer WMS/WFS|W|
|US-03||||||

W = wajib, S = sebaiknya, C = jika sempat

## 3\. Skenario uji pengguna (minta 3 orang di luar kelompok mencoba)

|Tugas|Penguji 1 (berhasil? waktu)|Penguji 2|Penguji 3|Masalah yang ditemukan|
|-|-|-|-|-|
|T1. Temukan jumlah faskes di Kecamatan X|||||
|T2. Cari fasilitas dalam radius 1 km dari titik yang diklik|||||
|T3. Unduh daftar objek terpapar dalam GeoJSON|||||
|T4. Temukan lisensi dan tahun dataset sekolah|||||
|T5. Salin URL WMS dan buka di QGIS|||||

Skor kepuasan (1–5) dan komentar penguji: …

## 4\. Diagram proses bisnis

Gambarkan alur: **sumber data → validasi → PostGIS → (aplikasi | GeoServer) → pengguna → umpan balik/koreksi → pemutakhiran**.
Tandai siapa pelakunya (produsen, wali data, pengelola portal, pengguna) di setiap langkah.

