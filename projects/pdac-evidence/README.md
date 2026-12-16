# PDAC Evidence Atlas

## Checking the evidence before the next cancer experiment

A promising cancer target needs more support than elevated gene expression. This independent study helps researchers examine whether a signal repeats across patient cohorts, comes from malignant epithelium and corresponds to a functional dependency in cancer models.

The analysis compared 15,761 genes across public expression cohorts and added compartment and CRISPR-screen evidence. Of 1,739 replicated expression signals, 66 met the dependency gate and one, the already studied regulator KLF5, met all primary criteria. The useful finding was the limit of that result: KLF5 showed stronger dependency in pancreatic cancer than in a broad cancer comparator, but pancreatic preference was not supported against other gastrointestinal cancers. That closer comparison does not establish equivalence.

The project makes these distinctions inspectable through an interactive gene dashboard, reproducible Python analyses, source checksums and scientific figures. A later 70-scenario analysis found that the selected candidate persisted under specified assumptions about missing patient pairing. It did not resolve the missing identities or establish clinical value.

The justified next step is a fixed comparison in an independent, donor-mapped organoid cohort. Public metadata identify a promising source, but the required full scores and donor crosswalk remain unavailable through the inspected routes. No independent functional validation was added.

This is AI-assisted independent research, with a manuscript prepared for author review. It is not a published or peer-reviewed study, a new KLF5 discovery or evidence of treatment efficacy or safety.

## What the project contributes

- A traceable comparison of expression replication, epithelial localization, dependency and comparator choice.
- Separate primary results and exploratory controls, with effect sizes, uncertainty and measured donor counts.
- An explicit account of negative findings, source discrepancies and the evidence still needed before experimental prioritization can become a treatment claim.

## Key numerical finding

PDAC minus other-cancer Chronos effect: -0.293, nominal 95% CI -0.452 to -0.135; 43 versus 1,073 donor groups. PDAC minus other-GI effect: +0.029, nominal 95% CI -0.145 to +0.204; 43 versus 189 donor groups. Lower values indicate stronger dependency. The GI group is part of the broader comparator. Intervals are unadjusted for candidate selection; these are cancer-model contrasts, not tumor-versus-healthy safety comparisons.

## Methods and sources

The study uses processed GSE15471, GSE62165 and GSE93326 data plus DepMap 24Q4 Public v1. Assay-specific statistical contrasts, donor aggregation, full-layer Benjamini-Hochberg adjustment, fixed analysis gates and sensitivity checks keep the evidence interpretable. Known limitations include unresolved source QC/core identities, possible partial pairing, incomplete clinical covariates and culture effects. Full methods and source links accompany the manuscript and dashboard.

## Direct comparator refinement

A retrospective, planned extension compared disjoint GI and non-GI donor groups. KLF5 showed a -0.391 mean Chronos difference (nominal 95% CI -0.473 to -0.310; 189 versus 884 donors; BH q=8.37e-15 across 14,569 measured shared genes). This directly supports comparator dependence in the historical screen. Approximate gene-family intervals left PDAC-versus-GI specificity unresolved (-0.414 to +0.473). All five lineage omissions are reported. Independent validation remains a future question; the descriptive audit does not claim a new target or treatment.

Prior work already integrated these evidence layers, and all three expression/compartment datasets overlap with Nwosu et al. (JCI Insight e174264). The contribution is an explicit attrition, coverage and comparator audit, with limited biological novelty. See the [prior work comparison](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/PRIOR_WORK_COMPARISON.md) and [claim evidence table](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/CLAIM_EVIDENCE_TABLE.md). Current targeted checks do not constitute independent reproduction of the complete original raw-ingestion-to-output chain.


## Inspect the public evidence

[Interactive dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/dashboard/index.html) · [Comparator audit](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/comparator/index.html) · [Full working manuscript](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/output/pdf/pdac_evidence_manuscript.pdf)

The [dashboard code](dashboard/app.js) renders the previously computed aggregate evidence, applies the interactive filters and draws the comparison plots. For a local copy, save the public [aggregate data file](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/dashboard/data.js) as `dashboard/data.js` and open [dashboard/index.html](dashboard/index.html). Supporting documents, the diagram and the CSV download use the hosted study. These files cover the visualization layer. The underlying study used separate analysis pipelines.

[Study and distribution notes](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/LICENSE_NOTICE.md) · [Source register](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/SOURCE_REGISTER.md)
