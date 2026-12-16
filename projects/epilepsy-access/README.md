# Epilepsy surgery access

**Surgery use varied across patient groups in a Minnesota health system.** Of 6,552 people admitted primarily for epilepsy, 132 underwent surgery. The study identified two adjusted associations that warrant a closer look at local access to care.

| Patient or area characteristic | Adjusted odds ratio for surgery | 95% confidence interval |
| --- | ---: | ---: |
| Black patients | 0.46 | 0.22–0.96 |
| Highest deprivation quartile (ADI 4) | 2.32 | 1.10–4.91 |

Each row uses the comparison group defined in the paper. The direction of these associations differed across characteristics. The geographic patterns also differed from national reports. This retrospective study covers one health system, so the findings cannot explain why surgery use differed or predict access elsewhere.

## My contribution

I cleaned records, built statistical models and mapped geographic patterns as part of a University of Minnesota research team.

## Recreate the figure

The [R script](build_epilepsy_figure.R) reads [two published estimates](epilepsy_odds_ratios.csv) and plots their confidence intervals on a log scale. It requires R, ggplot2 and a Cairo graphics device. From this directory run the following command.

~~~sh
Rscript build_epilepsy_figure.R .
~~~

The output includes a screen image and a high-resolution forest plot. The public code covers figure reproduction. Patient records and the original clinical model fit are outside this public package. The county map on the portfolio uses illustrative values.

## Publication

Moore J, Jean J, Hanson J, et al. *Race, socioeconomic status, and geography influence utilization of surgery in Minnesota epilepsy patients.* Journal of Neurosurgery, 2026. DOI 10.3171/2025.8.jns25841. [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41569707/)
