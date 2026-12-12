# Which visits belong in a survival model?

**285 of 312 participants contributed repeat measurements.** Use all visits to estimate trajectories. Use only baseline measurements for baseline survival modeling.

![Availability of repeat measurements](coverage.svg)

## Reproduce

Use an R session in this directory. Run `install.packages(c("lme4","survival","ggplot2"))` once, then `Rscript --vanilla analysis.R`. The script checks participant and visit grain, exports model tables, renders a coverage chart and records the session.

[Public Mayo PBC data](https://github.com/therneau/survival/blob/master/data/pbc.rda) · [Variable definitions](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/pbcseq.html)

The longitudinal model uses log2 bilirubin with participant-specific intercepts and time slopes. Differential follow-up can bias trajectories. The cause-specific Cox model uses one baseline row per person, treating transplant as censoring. Check proportional hazards and convergence before interpreting coefficients. This is an analysis scaffold. The coverage figure reports input counts only.
