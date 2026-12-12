# Which visits belong in a survival model?

**285 of 312 participants contributed repeat measurements.** Use all visits to estimate trajectories. Use only baseline measurements for baseline survival modeling.

![Availability of repeat measurements](coverage.svg)

## Reproduce

Use an R session in this directory. Run `install.packages(c("lme4","survival","ggplot2"))` once, then `Rscript --vanilla analysis.R`. The script checks participant and visit grain, exports model tables, renders a coverage chart and records the session.

[Public Mayo PBC data](https://github.com/therneau/survival/blob/master/data/pbc.rda) · [Variable definitions](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/pbcseq.html)

The longitudinal model uses log2 bilirubin with participant-specific intercepts and time slopes. Differential follow-up can bias trajectories. The cause-specific Cox model uses one baseline row per person, treating transplant as censoring.

## What the models show

Across 1,945 visits, the estimated annual change in log2 bilirubin was 0.259 in the reference arm. The other arm’s slope differed by −0.006 (standard error 0.036). Uneven follow-up limits comparisons.

Among 312 participants with 140 deaths, a doubling of baseline bilirubin was associated with a **hazard ratio of 2.12** for death (95% CI 1.87–2.41), adjusting for age and trial arm. This describes an association within this cohort. It does not estimate individual risk or demonstrate external prediction performance.

The mixed model converged with a nonsingular fit. The global proportional hazards test gave p = 0.832. [Fixed effects](mixed-effects.csv) · [Hazard ratios](hazard-ratios.csv) · [Diagnostics](diagnostics.csv) · [R environment](session.txt)

## Separate dashboard example

[Explore county birth volumes in Shiny](county-map/). This example uses independent public county aggregates and shares no records with the clinical models.
