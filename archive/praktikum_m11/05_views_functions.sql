-- =====================================================================
-- PRAKTIKUM M11/M13 — View dan fungsi (versi Kota Malang)
-- psql -d geoportal_saya -f 05_views_functions.sql
-- =====================================================================

-- V1. Ringkasan per kecamatan (dipakai dashboard aplikasi dan layer WMS tematik)
--     Data penduduk yang tersedia: tahun 2020 (BPS Sensus Penduduk 2020)
CREATE OR REPLACE VIEW v_ringkasan_kecamatan AS
SELECT k.id, k.kode_kec, k.nama_kec, k.luas_km2,
       p.jumlah_penduduk,
       round(p.jumlah_penduduk / k.luas_km2, 1)                                  AS kepadatan_jiwa_km2,
       (SELECT count(*) FROM sekolah s WHERE ST_Intersects(k.geom, s.geom))             AS jumlah_sekolah,
       (SELECT count(*) FROM fasilitas_kesehatan f WHERE ST_Intersects(k.geom, f.geom)) AS jumlah_faskes,
       round(p.jumlah_penduduk::numeric /
             nullif((SELECT count(*) FROM fasilitas_kesehatan f WHERE ST_Intersects(k.geom, f.geom)), 0)) AS penduduk_per_faskes,
       k.geom
FROM kecamatan k
JOIN penduduk_kecamatan p ON p.kode_kec = k.kode_kec AND p.tahun = 2020;

-- V2. Sekolah + jumlah zona permasalahan yang memotongnya (satu baris per sekolah)
CREATE OR REPLACE VIEW v_sekolah_bahaya AS
SELECT s.id, s.id_sekolah, s.nama, s.jenjang, s.kode_kec,
       count(DISTINCT z.id)                       AS jumlah_zona,
       string_agg(DISTINCT z.permasalahan, '; ')  AS permasalahan,
       s.geom
FROM sekolah s
LEFT JOIN zona_bahaya z ON ST_Intersects(z.geom, s.geom)
GROUP BY s.id;

-- V3. Luas penggunaan lahan per kecamatan (tabel analisis — tema C)
CREATE OR REPLACE VIEW v_tutupan_per_kecamatan AS
SELECT k.kode_kec, k.nama_kec, t.kelas,
       round((sum(ST_Area(ST_Intersection(k.geom, t.geom))) / 10000)::numeric, 1) AS luas_ha
FROM kecamatan k JOIN tutupan_lahan t ON ST_Intersects(k.geom, t.geom)
GROUP BY k.kode_kec, k.nama_kec, t.kelas;

-- F1. Fasilitas dalam radius dari satu titik klik (lon/lat WGS84) — dipakai aplikasi M13
--     Input : lon, lat (derajat), radius (meter)
--     Output: fasilitas (sekolah + faskes) beserta jarak meter
CREATE OR REPLACE FUNCTION fn_fasilitas_dalam_radius(p_lon double precision,
                                                     p_lat double precision,
                                                     p_radius_m double precision DEFAULT 1000)
RETURNS TABLE (kategori text, nama text, jenis text, jarak_m numeric, geom geometry(Point, 32749))
LANGUAGE sql STABLE AS $$
  WITH p AS (SELECT ST_Transform(ST_SetSRID(ST_MakePoint(p_lon, p_lat), 4326), 32749) AS g)
  SELECT 'Sekolah', s.nama, s.jenjang, round(ST_Distance(s.geom, p.g)::numeric, 0), s.geom
  FROM sekolah s, p WHERE ST_DWithin(s.geom, p.g, p_radius_m)
  UNION ALL
  SELECT 'Faskes', f.nama, f.jenis, round(ST_Distance(f.geom, p.g)::numeric, 0), f.geom
  FROM fasilitas_kesehatan f, p WHERE ST_DWithin(f.geom, p.g, p_radius_m)
  ORDER BY 4;
$$;

-- F2. Objek (sekolah & faskes) yang berada di zona permasalahan tertentu — dipakai aplikasi M13
--     p_masalah dicocokkan sebagian dan tidak peka huruf besar/kecil, mis. 'sanitasi'
CREATE OR REPLACE FUNCTION fn_objek_terpapar(p_masalah text)
RETURNS TABLE (kategori text, nama text, jenis text, permasalahan text, kode_kec text, geom geometry(Point, 32749))
LANGUAGE sql STABLE AS $$
  SELECT DISTINCT ON (x.kategori, x.id) x.kategori, x.nama, x.jenis, z.permasalahan, x.kode_kec, x.geom
  FROM (
    SELECT 'Sekolah' AS kategori, id, nama, jenjang AS jenis, kode_kec, geom FROM sekolah
    UNION ALL
    SELECT 'Faskes', id, nama, jenis, kode_kec, geom FROM fasilitas_kesehatan
  ) x
  JOIN zona_bahaya z ON z.permasalahan ILIKE '%' || p_masalah || '%'
                    AND ST_Intersects(z.geom, x.geom)
  ORDER BY x.kategori, x.id, z.id;
$$;

-- Contoh pemakaian (koordinat di pusat Kota Malang, derajat; sesuaikan):
-- SELECT kategori, nama, jenis, jarak_m FROM fn_fasilitas_dalam_radius(112.63, -7.98, 1000);
-- SELECT kategori, count(*) FROM fn_objek_terpapar('sanitasi') GROUP BY 1;
