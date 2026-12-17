# Kerangka Laporan Akhir Tugas Besar (maks. 15 halaman di luar lampiran)

1. **Pendahuluan** — masalah publik, pengguna sasaran (persona), tujuan geoportal, wilayah studi.
2. **Data** — daftar dataset, hasil audit kualitas (Minggu 10), metadata, lisensi.
3. **Desain sistem** — arsitektur 3 lapis, ERD, desain antarmuka (wireframe), daftar komponen geoportal.
4. **Implementasi**
   - Basis data: skema, PK/FK, SRID, index, hasil `qa_akhir.sql`
   - Query spasial: ≥3 query beserta penjelasan dan hasilnya
   - Aplikasi: tangkapan layar tiap fitur dan alur input → query → peta
   - Layanan OGC: daftar layer, gaya SLD, endpoint, bukti uji di ≥2 klien
5. **Pengujian dan evaluasi**
   - Uji kinerja layanan (tabel median/P95 dan perbandingan dengan acuan 5 detik)
   - Uji pengguna (tugas, tingkat keberhasilan, waktu, skor SUS)
   - Indeks kesiapan IIG (lima komponen) dan rencana perbaikan
6. **Pengelolaan** — peran anggota, prosedur pemutakhiran, cadangan dan pemulihan.
7. **Kesimpulan dan keterbatasan.**
8. **Lampiran** — `queries.sql`, `metadata.csv`, keluaran skrip uji, kontribusi tiap anggota.
