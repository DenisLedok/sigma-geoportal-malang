-- =====================================================================
-- PRAKTIKUM M11 — Setelah impor: olah kolom turunan, index spasial, validasi, sinkron metadata
-- psql -d geoportal_saya -f 03_post_load.sql      (aman dijalankan berulang)
-- =====================================================================

-- 1. Kolom turunan --------------------------------------------------------
-- 1a. Luas dihitung dari geometri (EPSG:32749 -> m2)
UPDATE kecamatan     SET luas_km2 = round((ST_Area(geom) / 1000000)::numeric, 2);
UPDATE zona_bahaya   SET luas_ha  = round((ST_Area(geom) / 10000)::numeric, 2);
UPDATE tutupan_lahan SET luas_ha  = round((ST_Area(geom) / 10000)::numeric, 2);

-- 1b. kode_kec sekolah & faskes dari lokasi (spatial join)
UPDATE sekolah s SET kode_kec = k.kode_kec
FROM kecamatan k WHERE ST_Intersects(k.geom, s.geom);
UPDATE fasilitas_kesehatan f SET kode_kec = k.kode_kec
FROM kecamatan k WHERE ST_Intersects(k.geom, f.geom);

-- 1c. Kelas jalan dari kolom fungsi (periksa hasilnya pada bagian 4)
UPDATE jalan SET kelas = CASE
    WHEN fungsi ILIKE '%arteri%'   THEN 'Arteri'
    WHEN fungsi ILIKE '%kolektor%' THEN 'Kolektor'
    ELSE 'Lokal' END;

-- 1d. Jenjang sekolah dari tingkat asal (SD/Setingkat, Pendidikan Lain, dst.)
UPDATE sekolah SET jenjang = CASE
    WHEN tingkat_asal ILIKE 'SD%'                                         THEN 'SD'
    WHEN tingkat_asal ILIKE 'SMP%'  OR tingkat_asal ILIKE 'SLTP%'         THEN 'SMP'
    WHEN tingkat_asal ILIKE 'SMA%'  OR tingkat_asal ILIKE 'SMU%'
                                    OR tingkat_asal ILIKE 'SLTA%'         THEN 'SMA'
    WHEN tingkat_asal ILIKE 'SMK%'                                        THEN 'SMK'
    ELSE 'Lainnya' END;

-- 1e. Jenis faskes dari nilai asli
UPDATE fasilitas_kesehatan SET jenis = CASE
    WHEN jenis_asal ILIKE '%rumah sakit%'                         THEN 'Rumah Sakit'
    WHEN jenis_asal ILIKE '%pembantu%' OR jenis_asal ILIKE '%pustu%' THEN 'Puskesmas Pembantu'
    WHEN jenis_asal ILIKE '%puskesmas%'                           THEN 'Puskesmas'
    WHEN jenis_asal ILIKE '%klinik%'                              THEN 'Klinik'
    WHEN jenis_asal ILIKE '%prakt%'                               THEN 'Praktek Dokter'
    WHEN jenis_asal ILIKE '%yandu%'                               THEN 'Posyandu'
    ELSE 'Lainnya' END;

-- 1f. Setelah terisi, wajibkan kolom turunan
ALTER TABLE jalan               ALTER COLUMN kelas  SET NOT NULL;
ALTER TABLE sekolah             ALTER COLUMN jenjang SET NOT NULL;
ALTER TABLE fasilitas_kesehatan ALTER COLUMN jenis  SET NOT NULL;

-- 2. Index spasial GiST (wajib — kriteria minimum #1 tugas besar) ------------
CREATE INDEX IF NOT EXISTS kecamatan_geom_gix            ON kecamatan            USING gist (geom);
CREATE INDEX IF NOT EXISTS jalan_geom_gix                ON jalan                USING gist (geom);
CREATE INDEX IF NOT EXISTS sekolah_geom_gix              ON sekolah              USING gist (geom);
CREATE INDEX IF NOT EXISTS fasilitas_kesehatan_geom_gix  ON fasilitas_kesehatan  USING gist (geom);
CREATE INDEX IF NOT EXISTS zona_bahaya_geom_gix          ON zona_bahaya          USING gist (geom);
CREATE INDEX IF NOT EXISTS tutupan_lahan_geom_gix        ON tutupan_lahan        USING gist (geom);

-- Index atribut yang sering dipakai sebagai filter di aplikasi
CREATE INDEX IF NOT EXISTS sekolah_jenjang_idx      ON sekolah (jenjang);
CREATE INDEX IF NOT EXISTS faskes_jenis_idx         ON fasilitas_kesehatan (jenis);
CREATE INDEX IF NOT EXISTS zona_permasalahan_idx    ON zona_bahaya (permasalahan);
CREATE INDEX IF NOT EXISTS tutupan_kelas_idx        ON tutupan_lahan (kelas);

-- 3. Statistik untuk query planner
ANALYZE;

-- 4. Pemeriksaan kualitas: yang bertanda "harus 0" semestinya 0 ----------------
\echo '--- Geometri tidak valid per tabel (harus 0) ---'
SELECT 'kecamatan' AS tabel, count(*) FROM kecamatan WHERE NOT ST_IsValid(geom)
UNION ALL SELECT 'zona_bahaya', count(*) FROM zona_bahaya WHERE NOT ST_IsValid(geom)
UNION ALL SELECT 'tutupan_lahan', count(*) FROM tutupan_lahan WHERE NOT ST_IsValid(geom);

\echo '--- SRID dan tipe geometri terdaftar (geometry_columns) ---'
SELECT f_table_name, f_geometry_column, srid, type
FROM geometry_columns WHERE f_table_schema = 'public' ORDER BY 1;

\echo '--- Titik di luar seluruh kecamatan (harus 0; bila >0 cek batas kecamatan/koordinat) ---'
SELECT 'sekolah' AS tabel, count(*) FROM sekolah WHERE kode_kec IS NULL
UNION ALL
SELECT 'fasilitas_kesehatan', count(*) FROM fasilitas_kesehatan WHERE kode_kec IS NULL;

\echo '--- Tumpang tindih antar kecamatan (luas m2, harus ~0) ---'
SELECT round(coalesce(sum(ST_Area(ST_Intersection(a.geom, b.geom))), 0)::numeric, 1) AS luas_overlap_m2
FROM kecamatan a JOIN kecamatan b ON a.id < b.id AND ST_Intersects(a.geom, b.geom)
WHERE ST_Dimension(ST_Intersection(a.geom, b.geom)) = 2;

\echo '--- Kelengkapan atribut: nama kosong / "Tanpa nama" (temuan untuk laporan) ---'
SELECT 'sekolah' AS tabel, count(*) AS nama_kosong FROM sekolah
 WHERE nama IS NULL OR nama = '' OR nama ILIKE 'tanpa nama'
UNION ALL
SELECT 'fasilitas_kesehatan', count(*) FROM fasilitas_kesehatan
 WHERE nama IS NULL OR nama = '' OR nama ILIKE 'tanpa nama';

-- 5. Periksa hasil pemetaan nilai (baca dengan mata: apakah sudah masuk akal?) ----
\echo '--- Pemetaan jenjang sekolah (tingkat_asal -> jenjang) ---'
SELECT jenjang, tingkat_asal, count(*) FROM sekolah GROUP BY 1, 2 ORDER BY 1, 3 DESC;
\echo '--- Pemetaan jenis faskes (jenis_asal -> jenis) ---'
SELECT jenis, jenis_asal, count(*) FROM fasilitas_kesehatan GROUP BY 1, 2 ORDER BY 1, 3 DESC;
\echo '--- Pemetaan kelas jalan (fungsi -> kelas) ---'
SELECT kelas, fungsi, count(*) FROM jalan GROUP BY 1, 2 ORDER BY 1, 3 DESC;
\echo '--- Isi zona_bahaya per permasalahan ---'
SELECT permasalahan, tahun, count(*) AS jumlah, round(sum(luas_ha), 1) AS luas_ha FROM zona_bahaya GROUP BY 1, 2 ORDER BY 3 DESC;
\echo '--- Kelas penggunaan lahan ---'
SELECT kelas, count(*) AS jumlah, round(sum(luas_ha), 1) AS luas_ha FROM tutupan_lahan GROUP BY 1 ORDER BY 3 DESC;

-- 6. Sinkronkan jumlah_fitur di katalog metadata dengan isi tabel sebenarnya
--    (butuh metadata.csv: nama_tabel diisi kecamatan, jalan, sekolah, fasilitas_kesehatan,
--     zona_bahaya, tutupan_lahan, penduduk_kecamatan)
UPDATE dataset_metadata m SET jumlah_fitur = x.n
FROM (
  SELECT 'kecamatan' t, count(*) n FROM kecamatan UNION ALL
  SELECT 'jalan', count(*) FROM jalan UNION ALL
  SELECT 'sekolah', count(*) FROM sekolah UNION ALL
  SELECT 'fasilitas_kesehatan', count(*) FROM fasilitas_kesehatan UNION ALL
  SELECT 'zona_bahaya', count(*) FROM zona_bahaya UNION ALL
  SELECT 'tutupan_lahan', count(*) FROM tutupan_lahan UNION ALL
  SELECT 'penduduk_kecamatan', count(*) FROM penduduk_kecamatan
) x WHERE m.nama_tabel = x.t;

\echo '--- Ringkasan isi database ---'
SELECT dataset_id, nama_tabel, jumlah_fitur, tipe_geometri, lisensi FROM dataset_metadata ORDER BY 1;