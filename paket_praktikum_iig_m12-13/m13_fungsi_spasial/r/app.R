# =====================================================================
# PRAKTIKUM M13 — Mini geoportal TAHAP 2 (R Shiny): komponen geoportal + fungsi spasial
#   Tab 1 Peta & filter        -> ST_Intersects
#   Tab 2 Radius layanan       -> ST_DWithin (fn_fasilitas_dalam_radius) — klik peta
#   Tab 3 Keterpaparan bahaya  -> ST_Intersects (fn_objek_terpapar)
#   Tab 4 Tutupan lahan        -> ST_Intersection + ST_Area (v_tutupan_per_kecamatan)
#   Tab 5 Katalog metadata     -> dataset_metadata + unduh
# Prasyarat: m11_postgis/05_views_functions.sql sudah dijalankan.
# Instal: install.packages(c("shiny","leaflet","sf","DBI","RPostgres"))
# =====================================================================
library(shiny); library(leaflet); library(sf)
source("db.R")
con <- koneksi()
onStop(function() DBI::dbDisconnect(con))
kec_list <- daftar_kecamatan(con)
g_kec_all <- ambil_kecamatan(con, "")
warna_kelas <- colorFactor(c("#fdd49e", "#fc8d59", "#d7301f"), levels = c("Rendah", "Sedang", "Tinggi"))

peta_dasar <- function() {
  leaflet() |> addTiles() |>
    addPolygons(data = g_kec_all, color = "#444", weight = 1, fillOpacity = 0, label = ~nama_kec)
}
# Komponen unduh: CSV atribut + GeoJSON
unduh_csv <- function(f, nama) downloadHandler(paste0(nama, ".csv"),
  function(file) write.csv(st_drop_geometry(f()), file, row.names = FALSE))
unduh_geojson <- function(f, nama) downloadHandler(paste0(nama, ".geojson"),
  function(file) st_write(f(), file, driver = "GeoJSON", quiet = TRUE, delete_dsn = TRUE))

ui <- navbarPage("Geoportal Pulau Latihan",
  tabPanel("Peta & Filter",
    sidebarLayout(sidebarPanel(width = 3,
        selectInput("kec", "Kecamatan", c("(Semua)" = "", setNames(kec_list$kode_kec, kec_list$nama_kec))),
        checkboxGroupInput("jenjang", "Jenjang", c("SD", "SMP", "SMA", "SMK"), c("SD", "SMP", "SMA", "SMK")),
        h4(textOutput("n_sek")), downloadButton("dl_sek_csv", "CSV"), downloadButton("dl_sek_gj", "GeoJSON")),
      mainPanel(width = 9, leafletOutput("peta1", height = 560)))),
  tabPanel("Radius Layanan",
    sidebarLayout(sidebarPanel(width = 3,
        p("Klik peta untuk memilih titik."),
        sliderInput("radius", "Radius (meter)", 250, 5000, 1500, step = 250),
        h4(textOutput("n_radius")), downloadButton("dl_rad_csv", "CSV")),
      mainPanel(width = 9, leafletOutput("peta2", height = 520), tableOutput("tab_radius")))),
  tabPanel("Keterpaparan Bahaya",
    sidebarLayout(sidebarPanel(width = 3,
        tags$div(class = "alert alert-warning", "DATA LATIHAN — bukan peta bahaya resmi"),
        radioButtons("jenis", "Jenis bahaya", c("Banjir", "Tsunami", "Tanah Longsor")),
        selectInput("kelas", "Kelas minimum", c("Rendah" = 1, "Sedang" = 2, "Tinggi" = 3)),
        h4(textOutput("n_papar")), downloadButton("dl_pap_csv", "CSV"), downloadButton("dl_pap_gj", "GeoJSON")),
      mainPanel(width = 9, leafletOutput("peta3", height = 520), tableOutput("tab_papar")))),
  tabPanel("Tutupan Lahan",
    fluidRow(column(3, checkboxGroupInput("tl_kelas", "Kelas", choices = NULL)),
             column(9, plotOutput("grafik_tl", height = 380), tableOutput("tab_tl")))),
  tabPanel("Katalog Metadata",
    tableOutput("tab_meta"), selectInput("ds", "Detail dataset", choices = NULL), tableOutput("detail_meta"))
)

server <- function(input, output, session) {
  # ---------------- 1. Peta & filter
  g_sek <- reactive(ambil_titik(con, "sekolah", input$kec, input$jenjang))
  output$n_sek <- renderText(paste(nrow(g_sek()), "sekolah"))
  output$peta1 <- renderLeaflet({
    m <- peta_dasar()
    if (nrow(g_sek()) > 0) m <- addCircleMarkers(m, data = g_sek(), radius = 5, stroke = FALSE,
                                                 fillOpacity = .9, popup = ~paste0("<b>", nama, "</b><br>", jenis))
    m
  })
  output$dl_sek_csv <- unduh_csv(g_sek, "sekolah_terfilter")
  output$dl_sek_gj  <- unduh_geojson(g_sek, "sekolah_terfilter")

  # ---------------- 2. Radius layanan (ST_DWithin)
  titik <- reactiveVal(c(lng = 113.29, lat = -6.36))
  observeEvent(input$peta2_click, titik(c(lng = input$peta2_click$lng, lat = input$peta2_click$lat)))
  hasil_radius <- reactive(q_sf(con,
    "SELECT kategori, nama, jenis, jarak_m, ST_Transform(geom, 4326) AS geom
     FROM fn_fasilitas_dalam_radius(?lon, ?lat, ?r)",
    lon = titik()[["lng"]], lat = titik()[["lat"]], r = input$radius))
  output$n_radius <- renderText(paste(nrow(hasil_radius()), "fasilitas dalam radius"))
  output$peta2 <- renderLeaflet(peta_dasar())
  observe({                           # perbarui layer tanpa menggambar ulang peta
    h <- hasil_radius()
    p <- leafletProxy("peta2") |> clearGroup("hasil") |>
      addCircles(lng = titik()[["lng"]], lat = titik()[["lat"]], radius = input$radius,
                 color = "#7b3294", fillOpacity = .08, group = "hasil") |>
      addMarkers(lng = titik()[["lng"]], lat = titik()[["lat"]], group = "hasil")
    if (nrow(h) > 0) addCircleMarkers(p, data = h, radius = 6, stroke = FALSE, fillOpacity = .9, group = "hasil",
                                      color = ~ifelse(kategori == "Sekolah", "#1f77b4", "#d62728"),
                                      popup = ~paste0("<b>", nama, "</b><br>", jenis, "<br>", jarak_m, " m"))
  })
  output$tab_radius <- renderTable(st_drop_geometry(hasil_radius()))
  output$dl_rad_csv <- unduh_csv(hasil_radius, "fasilitas_dalam_radius")

  # ---------------- 3. Keterpaparan bahaya
  zona <- reactive(q_sf(con, "SELECT kelas, luas_ha, ST_Transform(geom, 4326) AS geom
                              FROM zona_bahaya WHERE jenis_bahaya = ?j AND skor >= ?s",
                        j = input$jenis, s = as.integer(input$kelas)))
  papar <- reactive(q_sf(con, "SELECT kategori, nama, jenis, kelas_bahaya, kode_kec, ST_Transform(geom, 4326) AS geom
                               FROM fn_objek_terpapar(?j, ?s)", j = input$jenis, s = as.integer(input$kelas)))
  output$n_papar <- renderText(sprintf("%d sekolah, %d faskes terpapar",
                                       sum(papar()$kategori == "Sekolah"), sum(papar()$kategori == "Faskes")))
  output$peta3 <- renderLeaflet({
    m <- peta_dasar()
    if (nrow(zona()) > 0) m <- addPolygons(m, data = zona(), fillColor = ~warna_kelas(kelas), fillOpacity = .55,
                                           weight = .5, color = ~warna_kelas(kelas), label = ~kelas)
    if (nrow(papar()) > 0) m <- addMarkers(m, data = papar(), label = ~paste(nama, "-", kelas_bahaya))
    addLegend(m, pal = warna_kelas, values = c("Rendah", "Sedang", "Tinggi"), title = input$jenis)
  })
  output$tab_papar  <- renderTable(st_drop_geometry(papar()))
  output$dl_pap_csv <- unduh_csv(papar, "objek_terpapar")
  output$dl_pap_gj  <- unduh_geojson(papar, "objek_terpapar")

  # ---------------- 4. Tutupan lahan
  tl <- q_df(con, "SELECT nama_kec, kelas, luas_ha FROM v_tutupan_per_kecamatan")
  updateCheckboxGroupInput(session, "tl_kelas", choices = sort(unique(tl$kelas)),
                           selected = c("Sawah", "Permukiman", "Hutan"))
  tl_wide <- reactive({
    x <- tl[tl$kelas %in% input$tl_kelas, ]
    xtabs(luas_ha ~ nama_kec + kelas, data = x)
  })
  output$grafik_tl <- renderPlot({
    req(length(input$tl_kelas) > 0)
    barplot(t(tl_wide()), beside = TRUE, legend.text = TRUE, las = 2, ylab = "Luas (ha)",
            args.legend = list(x = "topright", bty = "n"), cex.names = .8)
  })
  output$tab_tl <- renderTable(as.data.frame.matrix(tl_wide()), rownames = TRUE)

  # ---------------- 5. Katalog metadata
  meta <- q_df(con, "SELECT * FROM dataset_metadata ORDER BY dataset_id")
  output$tab_meta <- renderTable(meta[, c("dataset_id", "judul", "nama_tabel", "tipe_geometri", "lisensi")])
  updateSelectInput(session, "ds", choices = setNames(meta$dataset_id, paste(meta$dataset_id, meta$judul)))
  output$detail_meta <- renderTable({
    req(input$ds)
    d <- meta[meta$dataset_id == input$ds, ]
    data.frame(Elemen = names(d), Nilai = vapply(d, function(v) ifelse(is.na(v), "-", as.character(v)), ""))
  })
}

shinyApp(ui, server)
