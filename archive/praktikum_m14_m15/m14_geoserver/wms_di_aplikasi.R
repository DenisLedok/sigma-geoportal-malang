# =====================================================================
# PRAKTIKUM M14 — Konsumsi WMS GeoServer di Shiny/Leaflet
# Tempelkan ke app.R M13 (mis. tabPanel "Layanan OGC") atau jalankan sendiri:
#   shiny::runApp("m14_geoserver/wms_di_aplikasi.R")
# =====================================================================
library(shiny); library(leaflet)
WMS <- "http://localhost:8080/geoserver/iig/wms"

ui <- fluidPage(
  titlePanel("Layer dari GeoServer (WMS)"),
  selectInput("jenis", "Filter zona bahaya (CQL_FILTER)", c("Banjir", "Tsunami", "Tanah Longsor")),
  leafletOutput("peta", height = 600),
  tags$img(src = paste0(WMS, "?service=WMS&version=1.1.1&request=GetLegendGraphic&format=image/png&layer=iig:zona_bahaya"))
)
server <- function(input, output, session) {
  output$peta <- renderLeaflet({
    leaflet() |> addTiles() |> setView(113.30, -6.39, 11) |>
      addWMSTiles(WMS, layers = "iig:tutupan_lahan", group = "Tutupan lahan",
                  options = WMSTileOptions(format = "image/png", transparent = TRUE, opacity = 0.7)) |>
      addWMSTiles(WMS, layers = "iig:zona_bahaya", group = "Zona bahaya",
                  # parameter vendor GeoServer diteruskan lewat WMSTileOptions
                  options = WMSTileOptions(format = "image/png", transparent = TRUE, opacity = 0.75,
                                           cql_filter = paste0("jenis_bahaya='", input$jenis, "'"))) |>
      addWMSTiles(WMS, layers = "iig:batas_kecamatan,iig:sekolah,iig:fasilitas_kesehatan", group = "Fasilitas",
                  options = WMSTileOptions(format = "image/png", transparent = TRUE)) |>
      addLayersControl(overlayGroups = c("Tutupan lahan", "Zona bahaya", "Fasilitas"),
                       options = layersControlOptions(collapsed = FALSE)) |>
      hideGroup("Tutupan lahan")
  })
}
shinyApp(ui, server)
