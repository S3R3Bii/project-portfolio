# Where were births concentrated?

Select a North Carolina county and period to see its birth count and share of the state total. A common color scale keeps the map consistent. Period lengths differ, so compare counties within each period.

![Wake County highlighted on a map of birth volumes](dashboard.png)

## Reproduce

From this directory, install dependencies once with `install.packages(c("shiny","sf","ggplot2","scales","htmltools"))`. Run `Rscript --vanilla test.R` to test county selection across both periods and render the image. Launch locally with `shiny::runApp(".")` in R.

The public nc shapefile comes with sf. [GeoDa variable definitions](https://geodacenter.github.io/data-and-lab/sids2/) identify BIR74 and BIR79 as live birth counts for 1974–78 and 1979–84. The app uses county boundaries and aggregate counts only.
