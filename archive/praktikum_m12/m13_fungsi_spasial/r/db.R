# =====================================================================
# Fungsi koneksi & query PostGIS untuk aplikasi Shiny (dipakai M12 dan M13)
# Paket: DBI, RPostgres, sf   ->  install.packages(c("DBI", "RPostgres", "sf"))
# Kredensial dibaca dari variabel lingkungan; isi di file .Renviron (jangan di-commit):
#   PGHOST=localhost  PGPORT=5432  PGUSER=postgres  PGPASSWORD=postgres  PGDATABASE=geoportal_latihan
# =====================================================================
suppressPackageStartupMessages({ library(DBI); library(sf) })

koneksi <- function() {
  # RPostgres adalah driver yang disarankan; RPostgreSQL dipakai hanya bila RPostgres tidak tersedia
  drv <- if (requireNamespace("RPostgres", quietly = TRUE)) RPostgres::Postgres() else RPostgreSQL::PostgreSQL()
  dbConnect(drv,
            host     = Sys.getenv("PGHOST", "localhost"),
            port     = as.integer(Sys.getenv("PGPORT", "5432")),
            user     = Sys.getenv("PGUSER", "postgres"),
            password = Sys.getenv("PGPASSWORD", "postgres"),
            dbname   = Sys.getenv("PGDATABASE", "geoportal_latihan"))
}

# sqlInterpolate() memasukkan nilai sebagai literal yang sudah di-escape -> aman dari SQL injection
# Nilai placeholder dikirim lewat .dots dan argumen diberi awalan titik agar tidak "partial match"
# dengan nama placeholder (mis. ?s akan cocok sebagian dengan argumen `sql` bila dikirim langsung)
q_sf <- function(.con, .sql, ...) {
  st_read(.con, query = sqlInterpolate(.con, .sql, .dots = list(...)), geometry_column = "geom", quiet = TRUE)
}
q_df <- function(.con, .sql, ...) dbGetQuery(.con, sqlInterpolate(.con, .sql, .dots = list(...)))

# Vektor R -> literal array SQL, mis. c("SD","SMP") -> ARRAY['SD','SMP']
sql_array <- function(con, x) {
  if (length(x) == 0) return(SQL("ARRAY[]::text[]"))
  SQL(paste0("ARRAY[", paste(dbQuoteString(con, x), collapse = ","), "]::text[]"))
}

daftar_kecamatan <- function(con) {
  q_df(con, "SELECT kode_kec, nama_kec FROM kecamatan ORDER BY nama_kec")
}

ambil_kecamatan <- function(con, kode = "") {
  q_sf(con, "SELECT kode_kec, nama_kec, luas_km2, jumlah_penduduk, ST_Transform(geom, 4326) AS geom
             FROM kecamatan WHERE (?kode = '' OR kode_kec = ?kode)", kode = kode)
}

# tabel dibatasi daftar putih -> nama tabel tidak pernah berasal dari input bebas
ambil_titik <- function(con, tabel = c("sekolah", "fasilitas_kesehatan"), kode = "", jenis = character()) {
  tabel <- match.arg(tabel)
  kol <- c(sekolah = "jenjang", fasilitas_kesehatan = "jenis")[[tabel]]
  sql <- paste0(
    "SELECT t.nama, t.", kol, " AS jenis, k.nama_kec, ST_Transform(t.geom, 4326) AS geom
     FROM ", tabel, " t JOIN kecamatan k ON ST_Intersects(k.geom, t.geom)
     WHERE (?kode = '' OR k.kode_kec = ?kode) AND t.", kol, " = ANY(?jenis)")
  q_sf(con, sql, kode = kode, jenis = sql_array(con, jenis))
}

ambil_garis <- function(con, tabel = c("jalan", "sungai"), kode = "") {
  tabel <- match.arg(tabel)
  q_sf(con, paste0(
    "SELECT t.nama, ST_Transform(ST_CollectionExtract(ST_Intersection(t.geom, k.geom), 2), 4326) AS geom
     FROM ", tabel, " t JOIN kecamatan k ON ST_Intersects(k.geom, t.geom)
     WHERE (?kode = '' OR k.kode_kec = ?kode)"), kode = kode)
}
