#!/usr/bin/env bash
# =====================================================================
# PRAKTIKUM M11 — Impor data Pulau Latihan ke PostGIS dengan ogr2ogr
# Linux/macOS: bash 02_load_data.sh
# Windows    : gunakan 02_load_data.bat dari "OSGeo4W Shell" (terpasang bersama QGIS)
# Ubah variabel koneksi di bawah sesuai komputer Anda.
# =====================================================================
set -euo pipefail
PGHOST=${PGHOST:-localhost}; PGPORT=${PGPORT:-5432}
PGUSER=${PGUSER:-postgres};  PGDATABASE=${PGDATABASE:-geoportal_latihan}
export PGPASSWORD=${PGPASSWORD:-postgres}
HERE="$(cd "$(dirname "$0")" && pwd)"
DATA="$HERE/../data"
GPKG="$DATA/clean/pulau_latihan.gpkg"
PG="PG:host=$PGHOST port=$PGPORT dbname=$PGDATABASE user=$PGUSER password=$PGPASSWORD"

echo "[1/3] Metadata dan tabel atribut (psql \\copy)"
psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -v ON_ERROR_STOP=1 \
  -c "\copy dataset_metadata FROM '$DATA/metadata/metadata.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"

echo "[2/3] Layer spasial (ogr2ogr -append ke tabel yang sudah dibuat di 01_create_schema.sql)"
# pasangan  <layer GPKG>:<tabel PostGIS>  — urutan penting (kecamatan sebelum tabel yang ber-FK)
for pair in wilayah_pulau:wilayah_pulau batas_kecamatan:kecamatan jalan:jalan sungai:sungai \
            sekolah:sekolah fasilitas_kesehatan:fasilitas_kesehatan zona_bahaya:zona_bahaya \
            tutupan_lahan:tutupan_lahan; do
  src=${pair%%:*}; dst=${pair##*:}
  echo "   - $src -> $dst"
  ogr2ogr -f PostgreSQL "$PG" "$GPKG" "$src" -nln "$dst" -append \
          -explodecollections -t_srs EPSG:32749 --config PG_USE_COPY YES
done

echo "[3/3] Tabel penduduk (setelah kecamatan ada, karena FK)"
psql -h "$PGHOST" -p "$PGPORT" -U "$PGUSER" -d "$PGDATABASE" -v ON_ERROR_STOP=1 \
  -c "\copy penduduk_kecamatan(kode_kec,tahun,jumlah_penduduk,laki_laki,perempuan,jumlah_kk,usia_sekolah_7_18,sumber) FROM '$DATA/tabular/penduduk_kecamatan_2025.csv' WITH (FORMAT csv, HEADER true)"
echo "Selesai. Lanjutkan: psql -d $PGDATABASE -f 03_post_load.sql"
