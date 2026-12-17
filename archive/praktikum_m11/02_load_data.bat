REM =====================================================================
REM PRAKTIKUM M11 - Impor data Kota Malang ke PostGIS (Windows)
REM Jalankan dari "OSGeo4W Shell" (menu Start > QGIS > OSGeo4W Shell):
REM   set PATH=%PATH%;C:\Program Files\PostgreSQL\16\bin
REM   cd /d <folder berkas ini>
REM   02_load_data.bat
REM
REM SEBELUM MENJALANKAN, periksa 3 hal:
REM   1. PGPASSWORD di bawah = sandi PostgreSQL Anda
REM   2. DATA = folder tempat wilayah_saya.gpkg, metadata.csv, penduduk_kecamatan.csv
REM   3. Nama layer L_* di bawah = nama layer di dalam GPKG.
REM      Lihat daftarnya dengan:  ogrinfo "C:\iig\data_saya\wilayah_saya.gpkg"
REM Jalankan SEKALI saja. Bila gagal di tengah: psql -f 01_create_schema.sql lalu ulangi.
REM =====================================================================

@echo off
setlocal

set PGHOST=localhost
set PGPORT=5432
set PGUSER=postgres
set PGPASSWORD=
set PGDATABASE=geoportal_saya

set "DATA=C:\iig\data\data_mentah"
set "GPKG=%DATA%\malang.gpkg"

set "PG=PG:host=%PGHOST% port=%PGPORT% dbname=%PGDATABASE% user=%PGUSER% password=%PGPASSWORD%"

echo =========================================
echo MEMUAT DATA KE POSTGIS
echo =========================================

echo [1/3] Memuat metadata...
call psql -v ON_ERROR_STOP=1 -c "\copy dataset_metadata FROM '%DATA%\metadata.csv' WITH (FORMAT csv, HEADER true, DELIMITER ',', ENCODING 'UTF8')"
if errorlevel 1 goto :err

echo [2/3] Memuat layer spasial...

echo - Kecamatan
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT KECAMATAN AS nama_kec, kode_kec, luas_km2, geom FROM batas_kecamatan" -dialect SQLite -nln kecamatan -append -nlt PROMOTE_TO_MULTI -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo - Jalan
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT NAMA AS nama, FUNGSI AS fungsi, JENIS AS jenis_asal, SUMBER AS sumber, Shape_Leng AS shape_leng, geom FROM jalan" -dialect SQLite -nln jalan -append -nlt PROMOTE_TO_MULTI -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo - Sekolah
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT id_sekolah, TOPONIMI AS nama, JENISBANG AS tingkat_asal, JENIS AS jenis_asal, SUMBER AS sumber, geom FROM sekolah" -dialect SQLite -nln sekolah -append -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo - Fasilitas kesehatan
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT kode_faske AS kode_faskes, TOPONIMI AS nama, JENIS AS jenis_asal, JENISBANG AS jenis, SUMBER AS sumber, geom FROM faskes" -dialect SQLite -nln fasilitas_kesehatan -append -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo - Zona bahaya
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT PERMASALAH AS permasalahan, KECAMATAN AS kecamatan, KELURAHAN AS kelurahan, CAST(NULLIF(TRIM(Tahun),'') AS INTEGER) AS tahun, luas_ha, SUMBER AS sumber, PROVINSI AS provinsi, KABUPATEN AS kabupaten, DESA AS desa, geom FROM zona_bahaya" -dialect SQLite -nln zona_bahaya -append -nlt PROMOTE_TO_MULTI -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo - Tutupan lahan
call ogr2ogr -f PostgreSQL "%PG%" "%GPKG%" -sql "SELECT kode_kelas, Peng_Lahan AS kelas, luas_ha, SUMBER AS sumber, geom FROM penggunaan_lahan" -dialect SQLite -nln tutupan_lahan -append -nlt PROMOTE_TO_MULTI -dim 2 -t_srs EPSG:32749 --config PG_USE_COPY YES
if errorlevel 1 goto :err

echo [3/3] Memuat data penduduk...
call psql -v ON_ERROR_STOP=1 -c "\copy penduduk_kecamatan(kode_kec,tahun,jumlah_penduduk,laki_laki,perempuan,jumlah_kk,usia_sekolah_7_18,sumber) FROM '%DATA%\penduduk_kecamatan.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')"
if errorlevel 1 goto :err

echo.
echo =========================================
echo SEMUA DATA BERHASIL DIMUAT
echo =========================================
echo Lanjutkan dengan: psql -f 03_post_load.sql

endlocal
exit /b 0

:err
echo.
echo =========================================
echo TERJADI GALAT - proses dihentikan.
echo Periksa pesan error di atas.
echo =========================================
endlocal
exit /b 1