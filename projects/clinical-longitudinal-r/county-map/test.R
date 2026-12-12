source("app.R", encoding = "UTF-8")
stopifnot(nrow(nc) == 100, nzchar(htmltools::renderTags(ui)$html))
testServer(server, {
  for (field in unname(fields)) {
    for (county in c("Wake","Dare")) {
      session$setInputs(field = field, county = county)
      stopifnot(selected() == nc[[field]][match(county, nc$NAME)],
                startsWith(output$summary, county), nzchar(output$map$src))
    }
  }
})
ggsave("dashboard.png", county_plot("BIR79", "Wake"), width = 9, height = 4.6, dpi = 130)
