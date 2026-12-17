-- =====================================================================
-- PRAKTIKUM M11 (dipakai lagi di M13) — Query spasial Kota Malang
-- Seluruh geometri dalam EPSG:32749 (meter) -> ST_Area/ST_Length/ST_DWithin
-- langsung menghasilkan meter / m2. JANGAN menghitung jarak di EPSG:4326.
-- Tema: A fasilitas publik, B zona permasalahan (BPBD), C penggunaan lahan
-- =====================================================================

-- Q1 [Tema A] Jumlah fasilitas kesehatan per kecamatan (point-in-polygon)
--    LEFT JOIN agar kecamatan tanpa faskes tetap muncul dengan nilai 0.
SELECT k.kode_kec, k.nama_kec,
       count(f.id)                                           AS jumlah_faskes,
       count(f.id) FILTER (WHERE f.jenis = 'Rumah Sakit')    AS rumah_sakit,
       count(f.id) FILTER (WHERE f.jenis = 'Puskesmas')      AS puskesmas,
       count(f.id) FILTER (WHERE f.jenis = 'Klinik')         AS klinik
FROM kecamatan k
LEFT JOIN fasilitas_kesehatan f ON ST_Intersects(k.geom, f.geom)
GROUP BY k.kode_kec, k.nama_kec
ORDER BY jumlah_faskes DESC;

-- Q2 [Tema A] Rasio penduduk (2020) per faskes dan per sekolah (spasial + tabel atribut)
WITH f AS (
  SELECT k.kode_kec, count(f.id) AS n_faskes
  FROM kecamatan k LEFT JOIN fasilitas_kesehatan f ON ST_Intersects(k.geom, f.geom)
  GROUP BY k.kode_kec
), s AS (
  SELECT k.kode_kec, count(s.id) AS n_sekolah
  FROM kecamatan k LEFT JOIN sekolah s ON ST_Intersects(k.geom, s.geom) AND s.jenjang <> 'Lainnya'
  GROUP BY k.kode_kec
)
SELECT k.nama_kec, p.jumlah_penduduk, f.n_faskes, s.n_sekolah,
       round(p.jumlah_penduduk::numeric / nullif(f.n_faskes,0))   AS penduduk_per_faskes,
       round(p.jumlah_penduduk::numeric / nullif(s.n_sekolah,0))  AS penduduk_per_sekolah
FROM kecamatan k
JOIN penduduk_kecamatan p ON p.kode_kec = k.kode_kec AND p.tahun = 2020
JOIN f ON f.kode_kec = k.kode_kec
JOIN s ON s.kode_kec = k.kode_kec
ORDER BY penduduk_per_faskes DESC NULLS FIRST;

-- Q3 [Tema A] Sekolah (SD/SMP/SMA/SMK) yang TIDAK memiliki faskes dalam radius 500 m (celah layanan)
--    Kota padat: radius 2 km hampir pasti 0 hasil. Ubah angka 500 sesuai kebutuhan.
SELECT s.id_sekolah, s.nama, s.jenjang, s.kode_kec
FROM sekolah s
WHERE s.jenjang <> 'Lainnya'
  AND NOT EXISTS (
    SELECT 1 FROM fasilitas_kesehatan f
    WHERE ST_DWithin(s.geom, f.geom, 500)      -- 500 meter, karena SRID 32749
  )
ORDER BY s.kode_kec, s.nama;

-- Q4 [Tema A] Faskes terdekat untuk setiap sekolah (KNN: operator <-> + LATERAL)
SELECT s.nama AS sekolah, n.nama AS faskes_terdekat, n.jenis,
       round(ST_Distance(s.geom, n.geom)) AS jarak_m
FROM sekolah s
CROSS JOIN LATERAL (
  SELECT f.nama, f.jenis, f.geom
  FROM fasilitas_kesehatan f
  ORDER BY f.geom <-> s.geom
  LIMIT 1
) n
WHERE s.jenjang <> 'Lainnya'
ORDER BY jarak_m DESC
LIMIT 10;

-- Q5 [Tema B] Fasilitas penting yang berada di zona permasalahan, per jenis permasalahan
SELECT z.permasalahan, 'Sekolah' AS objek, count(DISTINCT s.id) AS jumlah
FROM zona_bahaya z JOIN sekolah s ON ST_Intersects(z.geom, s.geom)
GROUP BY z.permasalahan
UNION ALL
SELECT z.permasalahan, 'Faskes', count(DISTINCT f.id)
FROM zona_bahaya z JOIN fasilitas_kesehatan f ON ST_Intersects(z.geom, f.geom)
GROUP BY z.permasalahan
ORDER BY 1, 2;

-- Q6 [Tema B] Daftar sekolah yang berada di zona permasalahan "sanitasi" beserta kecamatannya
--    Ganti kata kunci sanitasi dengan permasalahan lain yang ada pada tabel zona_bahaya.
SELECT DISTINCT s.nama, s.jenjang, z.permasalahan, k.nama_kec
FROM sekolah s
JOIN zona_bahaya z ON z.permasalahan ILIKE '%sanitasi%' AND ST_Intersects(z.geom, s.geom)
JOIN kecamatan k   ON ST_Intersects(k.geom, s.geom)
ORDER BY k.nama_kec, s.nama;

-- Q7 [Tema B] Panjang jalan (km) yang berada di zona permasalahan, per permasalahan & kelas jalan
SELECT z.permasalahan, j.kelas AS kelas_jalan,
       round((sum(ST_Length(ST_Intersection(j.geom, z.geom))) / 1000)::numeric, 2) AS panjang_km
FROM jalan j JOIN zona_bahaya z ON ST_Intersects(j.geom, z.geom)
GROUP BY z.permasalahan, j.kelas
ORDER BY 1, 2;

-- Q8 [Tema C] Luas (ha) setiap kelas penggunaan lahan per kecamatan (overlay ST_Intersection)
--    Bisa memakan waktu puluhan detik karena ada ribuan poligon lahan.
SELECT k.nama_kec, t.kelas,
       round((sum(ST_Area(ST_Intersection(k.geom, t.geom))) / 10000)::numeric, 1) AS luas_ha
FROM kecamatan k JOIN tutupan_lahan t ON ST_Intersects(k.geom, t.geom)
GROUP BY k.nama_kec, t.kelas
ORDER BY k.nama_kec, luas_ha DESC;

-- Q9 [Tema C] Luas penggunaan lahan (ha) yang berada di zona permasalahan (zona digabung dulu
--    dengan ST_Union supaya zona yang saling tumpang tindih tidak dihitung ganda)
WITH z AS (SELECT ST_Union(geom) AS g FROM zona_bahaya)
SELECT t.kelas,
       round((sum(ST_Area(ST_Intersection(t.geom, z.g))) / 10000)::numeric, 1) AS luas_terpapar_ha
FROM tutupan_lahan t, z
WHERE ST_Intersects(t.geom, z.g)
GROUP BY t.kelas
ORDER BY luas_terpapar_ha DESC;

-- Q10 [Tema C] Luas zona permasalahan (ha) per kecamatan
SELECT k.nama_kec, z.permasalahan,
       round((sum(ST_Area(ST_Intersection(k.geom, z.geom))) / 10000)::numeric, 1) AS luas_ha
FROM zona_bahaya z JOIN kecamatan k ON ST_Intersects(k.geom, z.geom)
GROUP BY k.nama_kec, z.permasalahan
ORDER BY k.nama_kec, luas_ha DESC;

-- Q11 [Kualitas data] Mengisi/memeriksa kode_kec dengan spatial join (sudah dilakukan di 03_post_load.sql)
-- UPDATE sekolah s SET kode_kec = k.kode_kec
-- FROM kecamatan k WHERE ST_Intersects(k.geom, s.geom) AND s.kode_kec IS DISTINCT FROM k.kode_kec;

-- Q12 [Web] Ubah ke EPSG:4326 dan GeoJSON untuk dikirim ke peta web (Leaflet/Folium)
SELECT json_build_object(
  'type', 'FeatureCollection',
  'features', json_agg(ST_AsGeoJSON(t.*, 'geom', 6)::json)
) AS geojson
FROM (
  SELECT id, nama, jenis, ST_Transform(geom, 4326) AS geom
  FROM fasilitas_kesehatan WHERE jenis = 'Puskesmas'
) t;

-- Q13 [Performa] Buktikan index GiST dipakai (cari "Index Scan using ..._geom_gix")
EXPLAIN ANALYZE
SELECT count(*) FROM sekolah s
JOIN zona_bahaya z ON ST_Intersects(z.geom, s.geom)
WHERE z.permasalahan ILIKE '%sanitasi%';