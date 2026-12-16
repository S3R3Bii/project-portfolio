# Epilepsy surgery access

Among 6,552 people admitted primarily for epilepsy in one Minnesota health system, **132 underwent surgery**. After adjustment, the odds of surgery were lower for Black patients and higher for patients from the most deprived areas, each relative to the study’s comparison group. For a health system reviewing access, the first question is where the pathways to surgery differ locally.

## What the adjusted comparisons show

| Patient or area characteristic | Adjusted odds ratio for surgery | 95% confidence interval |
|---|---:|---:|
| Black patients | 0.46 | 0.22–0.96 |
| Highest deprivation quartile (ADI 4) | 2.32 | 1.10–4.91 |

*An odds ratio below one indicates lower odds relative to the reference group. A value above one indicates higher odds. The rows describe separate comparisons.* [Published estimates](epilepsy_odds_ratios.csv)

The [paper](https://doi.org/10.3171/2025.8.jns25841) defines the reference groups used in the adjusted model. The public abstract reports the estimates without naming those groups. The area deprivation measure describes where a patient lives. It cannot establish an individual patient’s circumstances.

The geographic pattern differed from national reports. A local review could examine how patients progress from admission to evaluation and surgery. The retrospective records describe utilization within one system. They do not establish why the differences arose, who was clinically eligible or what another system should expect.

## My contribution

I cleaned records, built statistical models and mapped geographic patterns as part of a University of Minnesota research team.

## Recreate the figure

The [R script](build_epilepsy_figure.R) plots the reported odds ratios and their confidence intervals on a logarithmic scale. Use R with ggplot2 and a Cairo graphics device. From this project directory, run the following command.

~~~sh
Rscript build_epilepsy_figure.R .
~~~

The script produces a screen image and a high-resolution forest plot. The public files allow a reader to reproduce the figure. The patient records and original model fit remain outside the public package. The county map on the portfolio uses illustrative values.

## Publication

Moore J, Jean J, Hanson J, et al. *Race, socioeconomic status, and geography influence utilization of surgery in Minnesota epilepsy patients.* Journal of Neurosurgery, 2026. [DOI 10.3171/2025.8.jns25841](https://doi.org/10.3171/2025.8.jns25841) · [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41569707/)
