# PDAC Evidence Atlas

KLF5 was the only gene to meet all primary screening criteria. Pancreatic cancer models appeared more dependent on KLF5 than the broad group of other cancer models, but the comparison with other gastrointestinal cancers was inconclusive. For a research team choosing what to study next, **pancreatic specificity remains an open question**.

[Interactive dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/dashboard/index.html) · [Comparator audit](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/comparator/index.html) · [Full working manuscript](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/output/pdf/pdac_evidence_manuscript.pdf)

<a id="key-numerical-finding"></a>

<a id="checking-the-evidence-before-the-next-cancer-experiment"></a>

## What changed when the comparison group narrowed?

The analysis compared pancreatic ductal adenocarcinoma (PDAC) models with two groups of other cancer models. A lower Chronos score indicates a stronger dependency in the screen. Each difference below subtracts the comparator mean from the PDAC mean.

| KLF5 comparison | Donor groups, PDAC vs comparator | Mean difference | Nominal 95% interval |
|---|---:|---:|---:|
| All other cancers | 43 vs 1,073 | −0.293 | −0.452 to −0.135 |
| Other gastrointestinal cancers | 43 vs 189 | +0.029 | −0.145 to +0.204 |

*The interval for the narrower comparison includes zero and allows differences in either direction. It cannot establish equivalence.*

The gastrointestinal group is part of the broader comparison group. These estimates share observations. Their intervals also omit uncertainty from selecting a candidate. Neither comparison includes healthy tissue.

<a id="what-the-project-contributes"></a>

## Why did the candidate list shrink?

Across 15,761 genes, 1,739 expression signals repeated across cohorts. Of those, 66 met the dependency criterion. Only KLF5 also passed the remaining primary criteria, which included evidence on the location of expression within the tissue. A gene can be more active in a tumor sample without the evidence showing that the malignant cells depend on it.

KLF5 was already studied. All three expression and compartment datasets overlap with Nwosu et al. (JCI Insight e174264). The contribution here is a record of which signals survived each comparison and where the evidence stopped. [Compare prior work](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/PRIOR_WORK_COMPARISON.md) · [Trace the claims](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/CLAIM_EVIDENCE_TABLE.md)

<details>
<summary>How the comparison and sensitivity checks were run</summary>

<a id="methods-and-sources"></a>

The study used processed GSE15471, GSE62165 and GSE93326 data with DepMap 24Q4 Public v1. The analysis used separate contrasts for each assay, grouped measurements by donor and applied the Benjamini–Hochberg adjustment across each evidence layer to account for testing many genes.

A later analysis examined 70 scenarios for missing patient pairing. KLF5 continued to meet the criteria under those assumptions. The scenarios cannot recover unknown pairings, resolve all sample quality and core identifiers, or fill missing clinical information. Culture conditions may also influence the measured dependencies.

<a id="direct-comparator-refinement"></a>

The retrospective extension compared two disjoint groups. The gastrointestinal group had a lower mean KLF5 score than the non-gastrointestinal group (189 vs 884 donors, difference −0.391, nominal 95% interval −0.473 to −0.310). The adjusted q-value was 8.37e-15 across 14,569 shared measured genes. All five lineage omissions are reported. An approximate interval accounting for the family of genes left the PDAC versus gastrointestinal contrast unresolved (−0.414 to +0.473).

</details>

## What evidence is still missing?

An independent comparison in an organoid cohort would require the full scores and a way to match samples to donors. The public metadata reviewed did not provide both. No independent functional validation was added. The evidence cannot establish treatment efficacy or safety.

This AI-assisted portfolio study has a working manuscript prepared for author review. It has not been peer reviewed or published. [Study and distribution notes](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/LICENSE_NOTICE.md) · [Source register](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/docs/SOURCE_REGISTER.md)

## Inspect the public evidence

The [dashboard code](dashboard/app.js) displays previously computed aggregates. To view it locally, save the [aggregate data file](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/pdac-evidence-v8/dashboard/data.js) as `dashboard/data.js` and open [dashboard/index.html](dashboard/index.html). The supporting documents, diagram and CSV download use the hosted study.

The public dashboard lets readers inspect the filtered results. Rebuilding the original analysis from raw inputs requires separate pipelines. The targeted checks here cover only part of that process.
