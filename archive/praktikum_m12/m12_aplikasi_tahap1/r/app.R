# =====================================================================
# PRAKTIKUM M12 — Aplikasi mini geoportal TAHAP 1 (R Shiny + Leaflet + PostGIS)
# Target checkpoint: peta interaktif yang MEMBACA PostGIS + filter dasar.
# Instal  : install.packages(c("shiny","leaflet","sf","DBI","RPostgres"))
# Jalankan: buka folder ini di RStudio -> Run App, atau shiny::runApp("m12_aplikasi_tahap1/r")
# =====================================================================
library(shiny); library(leaflet); library(sf)
source("db.R")

con <- koneksi()
onStop(function() DBI::dbDisconnect(con))      # tutup koneksi saat aplikasi berhenti
kec_list <- daftar_kecamatan(con)

ui <- fluidPage(
  titlePanel("Geoportal Pulau Latihan — Tahap 1"),
  tags$p(tags$small("Sumber data: PostgreSQL/PostGIS geoportal_latihan · DATA SIMULASI untuk praktikum")),
  sidebarLayout(
    sidebarPanel(width = 3,
      selectInput("kec", "Kecamatan", c("(Semua)" = "", setNames(kec_list$kode_kec, kec_list$nama_kec))),
      checkboxGroupInput("jenjang", "Jenjang sekolah", c("SD", "SMP", "SMA", "SMK"),
                         selected = c("SD", "SMP", "SMA", "SMK"), inline = TRUE),
      checkboxGroupInput("jenis_fk", "Jenis faskes",
                         c("Rumah Sakit", "Puskesmas", "Puskesmas Pembantu", "Klinik"),
                         selected = c("Rumah Sakit", "Puskesmas", "Puskesmas Pembantu", "Klinik")),
      checkboxInput("jalan", "Tampilkan jalan", TRUE),
      checkboxInput("sungai", "Tampilkan sungai & irigasi", FALSE)
    ),
    mainPanel(width = 9,
      fluidRow(column(3, h4("Kecamatan"), textOutput("n_kec")),
               column(3, h4("Penduduk"), textOutput("n_pend")),
               column(3, h4("Sekolah"), textOutput("n_sek")),
               column(3, h4("Faskes"), textOutput("n_fk"))),
      leafletOutput("peta", height = 560),
      tableOutput("tabel")
    )
  )
)

server <- function(input, output, session) {
  # Setiap reactive memanggil query PostGIS -> hasil filter BERASAL DARI DATABASE
  g_kec <- reactive(ambil_kecamatan(con, input$kec))
  g_sek <- reactive(ambil_titik(con, "sekolah", input$kec, input$jenjang))
  g_fk  <- reactive(ambil_titik(con, "fasilitas_kesehatan", input$kec, input$jenis_fk))

  output$n_kec  <- renderText(nrow(g_kec()))
  output$n_pend <- renderText(format(sum(g_kec()$jumlah_penduduk), big.mark = ".", decimal.mark = ","))
  output$n_sek  <- renderText(nrow(g_sek()))
  output$n_fk   <- renderText(nrow(g_fk()))

  output$peta <- renderLeaflet({
    bb <- st_bbox(g_kec())
    m <- leaflet() |>
      addTiles() |>
      fitBounds(bb[["xmin"]], bb[["ymin"]], bb[["xmax"]], bb[["ymax"]]) |>
      addPolygons(data = g_kec(), color = "#333", weight = 1.5, fillOpacity = 0.05,
                  label = ~paste0(nama_kec, " — ", jumlah_penduduk, " jiwa"), group = "Kecamatan")
    if (input$jalan)  m <- addPolylines(m, data = ambil_garis(con, "jalan", input$kec),
                                        color = "#888", weight = 1, group = "Jalan")
    if (input$sungai) m <- addPolylines(m, data = ambil_garis(con, "sungai", input$kec),
                                        color = "#2b7bba", weight = 1.5, group = "Sungai")
    if (nrow(g_sek()) > 0) m <- addCircleMarkers(m, data = g_sek(), radius = 5, color = "#1f77b4",
                     fillOpacity = 0.9, stroke = FALSE, group = "Sekolah",
                     popup = ~paste0("<b>", nama, "</b><br>", jenis, "<br>Kec. ", nama_kec))
    if (nrow(g_fk()) > 0) m <- addCircleMarkers(m, data = g_fk(), radius = 5, color = "#d62728",
                     fillOpacity = 0.9, stroke = FALSE, group = "Faskes",
                     popup = ~paste0("<b>", nama, "</b><br>", jenis, "<br>Kec. ", nama_kec))
    addLayersControl(m, overlayGroups = c("Kecamatan", "Jalan", "Sungai", "Sekolah", "Faskes"),
                     options = layersControlOptions(collapsed = FALSE))
  })

  output$tabel <- renderTable(st_drop_geometry(g_sek()))
}

shinyApp(ui, server)
