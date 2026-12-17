-- =====================================================================
-- PRAKTIKUM M15 — Pemeriksaan kualitas (QA) akhir basis data geoportal
-- Bekerja untuk basis data latihan MAUPUN basis data kelompok (membaca katalog PostgreSQL).
--   psql -d <nama_database> -f m15_evaluasi/qa_akhir.sql
-- Semua baris berstatus OK = siap demo. Baris PERIKSA = perlu ditindaklanjuti.
-- =====================================================================
CREATE OR REPLACE FUNCTION pg_temp.qa_akhir()
RETURNS TABLE (no int, pemeriksaan text, objek text, nilai text, status text)
LANGUAGE plpgsql AS $$
DECLARE
  r record; n bigint; ada_meta boolean; k int := 0;
BEGIN
  ada_meta := to_regclass('public.dataset_metadata') IS NOT NULL;

  -- 1. Jumlah tabel spasial (kriteria minimum: >= 4)
  SELECT count(*) INTO n FROM geometry_columns WHERE f_table_schema = 'public'
     AND f_table_name IN (SELECT tablename FROM pg_tables WHERE schemaname = 'public');
  no := 1; pemeriksaan := 'Jumlah tabel spasial (min. 4)'; objek := 'basis data'; nilai := n::text;
  status := CASE WHEN n >= 4 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;

  FOR r IN SELECT g.f_table_name AS t, g.f_geometry_column AS c, g.srid, g.type
           FROM geometry_columns g JOIN pg_tables p ON p.schemaname = 'public' AND p.tablename = g.f_table_name
           WHERE g.f_table_schema = 'public' ORDER BY 1 LOOP
    -- 2. Primary key
    no := 2; pemeriksaan := 'Primary key'; objek := r.t;
    SELECT count(*) INTO n FROM pg_index i WHERE i.indrelid = format('public.%I', r.t)::regclass AND i.indisprimary;
    nilai := CASE WHEN n > 0 THEN 'ada' ELSE 'tidak ada' END;
    status := CASE WHEN n > 0 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    -- 3. Index spasial GiST pada kolom geometri
    no := 3; pemeriksaan := 'Index GiST pada ' || r.c;
    SELECT count(*) INTO n FROM pg_index i JOIN pg_class ic ON ic.oid = i.indexrelid
      JOIN pg_am am ON am.oid = ic.relam
      JOIN pg_attribute att ON att.attrelid = i.indrelid AND att.attnum = ANY(i.indkey)
      WHERE i.indrelid = format('public.%I', r.t)::regclass AND am.amname = 'gist' AND att.attname = r.c;
    nilai := CASE WHEN n > 0 THEN 'ada' ELSE 'tidak ada' END;
    status := CASE WHEN n > 0 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    -- 4. SRID dan tipe geometri tegas
    no := 4; pemeriksaan := 'SRID / tipe geometri';
    nilai := r.srid || ' / ' || r.type;
    status := CASE WHEN r.srid > 0 AND r.type <> 'GEOMETRY' THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    -- 5. Jumlah fitur dan geometri tidak valid / kosong
    EXECUTE format('SELECT count(*) FROM public.%I', r.t) INTO n;
    no := 5; pemeriksaan := 'Jumlah fitur'; nilai := n::text;
    status := CASE WHEN n > 0 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    EXECUTE format('SELECT count(*) FROM public.%I WHERE %I IS NULL OR ST_IsEmpty(%I) OR NOT ST_IsValid(%I)',
                   r.t, r.c, r.c, r.c) INTO n;
    no := 6; pemeriksaan := 'Geometri kosong / tidak valid'; nilai := n::text;
    status := CASE WHEN n = 0 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    -- 7. Tercatat di katalog metadata
    IF ada_meta THEN
      no := 7; pemeriksaan := 'Tercatat di dataset_metadata';
      EXECUTE 'SELECT count(*) FROM dataset_metadata WHERE nama_tabel = $1' INTO n USING r.t;
      nilai := CASE WHEN n > 0 THEN 'ya' ELSE 'tidak' END;
      status := CASE WHEN n > 0 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    END IF;
  END LOOP;

  IF ada_meta THEN
    -- 8. Kelengkapan elemen metadata wajib
    FOR r IN EXECUTE $q$
      SELECT dataset_id,
             concat_ws(', ',
               CASE WHEN coalesce(judul,'') = '' THEN 'judul' END,
               CASE WHEN coalesce(produsen,'') = '' THEN 'produsen' END,
               CASE WHEN tahun_data IS NULL THEN 'tahun_data' END,
               CASE WHEN crs_epsg IS NULL AND tipe_geometri <> 'TANPA GEOMETRI' THEN 'crs_epsg' END,
               CASE WHEN coalesce(lisensi,'') = '' THEN 'lisensi' END,
               CASE WHEN coalesce(atribusi,'') = '' THEN 'atribusi' END) AS kurang,
             layanan_wms
      FROM dataset_metadata ORDER BY 1 $q$ LOOP
      no := 8; pemeriksaan := 'Elemen metadata wajib'; objek := r.dataset_id;
      nilai := CASE WHEN r.kurang = '' THEN 'lengkap' ELSE 'kosong: ' || r.kurang END;
      status := CASE WHEN r.kurang = '' THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
    END LOOP;
    -- 9. Minimal satu dataset sudah tercatat endpoint WMS/WFS (hasil Minggu 14)
    EXECUTE 'SELECT count(*) FROM dataset_metadata WHERE coalesce(layanan_wms, '''') <> ''''' INTO n;
    no := 9; pemeriksaan := 'Dataset dengan endpoint WMS tercatat'; objek := 'dataset_metadata'; nilai := n::text;
    status := CASE WHEN n >= 1 THEN 'OK' ELSE 'PERIKSA' END; RETURN NEXT;
  ELSE
    no := 7; pemeriksaan := 'Tabel dataset_metadata'; objek := 'basis data'; nilai := 'tidak ada'; status := 'PERIKSA'; RETURN NEXT;
  END IF;
END $$;

\pset footer off
SELECT * FROM pg_temp.qa_akhir();
SELECT status, count(*) AS jumlah FROM pg_temp.qa_akhir() GROUP BY status ORDER BY status;
