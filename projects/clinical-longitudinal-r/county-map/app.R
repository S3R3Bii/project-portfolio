library(shiny)
library(sf)
library(ggplot2)

nc <- st_read(system.file("shape/nc.shp", package = "sf"), quiet = TRUE)
fields <- c("1974–78" = "BIR74", "1979–84" = "BIR79")
stopifnot(!anyDuplicated(nc$NAME), !any(st_is_empty(nc)),
          all(is.finite(nc$BIR74)), all(is.finite(nc$BIR79)))
# Keep the same legend across both historical windows.
limit <- max(nc$BIR74, nc$BIR79)
county_plot <- function(field, county) {
  stopifnot(field %in% fields, county %in% nc$NAME)
  nc$births <- nc[[field]]
  selected <- nc[nc$NAME == county, ]
  ggplot(nc) +
    geom_sf(aes(fill = births), color = "white", linewidth = .2) +
    geom_sf(data = selected, fill = NA, color = "#E64520", linewidth = 1.3) +
    scale_fill_gradient(low = "#D5F5EE", high = "#073862",
                        limits = c(0,limit), labels = scales::label_comma()) +
    labs(title = paste0(county, " County   /   ", scales::comma(selected$births), " births"),
         subtitle = paste("North Carolina  · ", names(fields)[match(field, fields)]),
         fill = "Total births", caption = "Source: sf / nc   •   County totals, not rates") +
    theme_void(base_size = 15) +
    theme(legend.position = "bottom", legend.key.width = grid::unit(2, "cm"),
          plot.title = element_text(face = "bold", color = "#073862"),
          plot.margin = margin(16,16,16,16))
}
ui <- fluidPage(
  titlePanel("Where were births concentrated?"),
  fluidRow(column(5, radioButtons("field", "Observation period", fields, inline = TRUE)),
           column(5, selectInput("county", "Highlight a county", sort(nc$NAME), "Wake"))),
  plotOutput("map"), textOutput("summary"),
  p("Periods differ in length. Compare counties within a period. Counts measure volume, not risk.")
)
server <- function(input, output, session) {
  selected <- reactive({
    req(input$field %in% fields, input$county %in% nc$NAME)
    nc[[input$field]][nc$NAME == input$county]
  })
  output$summary <- renderText(sprintf("%s accounted for %.1f%% of recorded births statewide.",
                                       input$county, 100 * selected() / sum(nc[[input$field]])))
  output$map <- renderPlot({
    req(selected())
    county_plot(input$field, input$county)
  })
}
shinyApp(ui, server)
