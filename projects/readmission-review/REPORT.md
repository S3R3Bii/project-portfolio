# Does a more complex ranking find more early hospital returns?

**James N. Jean IV · Independent data science study · December 2026**

[Explore the review budgets](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/readmission-review/index.html) · [Reproduce the analysis](README.md) · [Aggregate results](results/results.json)

## The decision

A quality team can review one in ten discharge charts. Is it worth collecting ten extra fields to rank the charts, or would prior hospital use do nearly as well?

**Keep the simple ranking as a benchmark and test the richer model on newer records before changing the workflow.** In a held-out set of 13,733 people, the full logistic model selected 226 charts with an early return in 1,373 slots (16.5% yield). Ranking by prior inpatient stays alone found 212 in the same number of slots (15.4% yield). The gain was **14 charts**, or **1.02 percentage points of review yield**. The 95% bootstrap interval ranged from −0.44 to +2.40 points. Either a small loss or a modest gain is consistent with this comparison.

![At 1,373 reviews, the prior-stay ranking includes 212 early returns, the three-count model 219 and the full model 226.](results/review-yield.png)

This is a retrospective comparison of lists. A chart counts as a hit when the dataset records a return in fewer than 30 days. No one received an intervention in this analysis. The study cannot measure preventable admissions, clinical benefit or cost savings.

## What would change for reviewers?

Both lists contain 1,373 charts and share **936**. Changing the ranking would replace **437 charts**. Of those added by the model, 63 have a recorded early return. Of those dropped, 49 do. The net change of 14 hides substantial turnover. Examining the two sets of disagreements would be more useful to a review team than inspecting only the cases both methods select.

The full model includes **226 of 1,053 recorded early returns** (21.5% recall). It misses 827. The other 1,147 selected charts have no recorded early return. Even the best observed yield here is too low to treat exclusion from the list as reassurance about an individual patient.

| Share reviewed | Charts per list | Prior inpatient stays | Three visit counts | Full logistic model | Full model recall |
|---:|---:|---:|---:|---:|---:|
| 5% | 686 | 118 | 129 | 133 | 12.6% |
| **10%** | **1,373** | **212** | **219** | **226** | **21.5%** |
| 20% | 2,746 | 337 | 349 | 360 | 34.2% |
| 30% | 4,119 | 423 | 443 | 469 | 44.5% |

The three middle method columns count charts with the recorded outcome. Capacity is rounded down. Ten percent is the primary illustrative scenario, chosen to make review workload explicit. The other budgets are descriptive and do not establish an optimal staffing level. At 20%, the model includes 134 more early returns than at 10%, but requires 1,373 more reviews.

## Population and outcome

The [UCI diabetes dataset](https://doi.org/10.24432/C5230J) covers encounters in 130 US hospitals and integrated delivery networks from 1999 through 2008. Its inclusion criteria already restrict the population to inpatient stays with a diabetes diagnosis, laboratory testing, medication and a stay of one to fourteen days.

| Step | Remaining | Reason |
|---|---:|---|
| Source encounters | 101,766 | File integrity and unique encounter identifiers checked |
| Home discharges | 73,244 | Disposition 1, 6 or 8, including home health and home IV care |
| One eligible encounter per person | 54,932 | Lowest eligible numeric encounter ID for reproducible selection |
| Development set | 41,199 | 3,159 recorded early returns |
| Holdout set | 13,733 | 1,053 recorded early returns (7.67%) |

The two final rows partition the 54,932 people. The lowest ID is a selection rule. It does not establish that this was a person's first admission. The SQL query uses a window function and a fixed allowlist of columns. An independent pandas selection checks the IDs, count fields and outcomes. IDs serve only to build and check the cohort.

The outcome is the source label `<30`. Both `>30` and `NO` are negative for this endpoint. Unobserved events elsewhere and incomplete follow-up can make these labels imperfect. Discharges to other facilities are outside the study. Nothing here establishes performance across individual hospitals or later years.

## Analysis plan

I treated discharge as the information cutoff. The script makes one patient-disjoint, outcome-stratified 75/25 split with seed 2703. It fits transformations on development data only. Three fixed rankings answer progressively more demanding questions.

1. **Inpatient stays.** Rank directly by the count of inpatient visits in the preceding year. This is an interpretable operational benchmark.
2. **Three visit counts.** Fit logistic regression using prior inpatient, emergency and outpatient counts. This separates the effect of including other visits from the effect of adding discharge details.
3. **Full model.** Add stay length and counts of laboratory procedures, other procedures, medications and diagnoses. Include categorical discharge disposition, admission type, insulin status, diabetes medication use and medication change. No identifier, race, sex or age enters the ranking. Omitting demographic variables cannot rule out proxies or establish fairness.

For both regressions, a log(1 + count) transform compresses large values. Standardization puts numeric inputs on a similar scale before regularization. One-hot encoding retains coded admission categories, including missing or unmapped codes. New categories map to zeros. The selected columns have no blank or question-mark values. The wider release does contain missing data.

I chose L2-regularized logistic regression as a transparent probability benchmark. The analysis fixes scikit-learn's default inverse regularization strength at C = 1 with the L-BFGS solver. The stricter tolerance (10⁻⁸) and 1,000-iteration cap support numerical convergence. Both fits terminated below the cap. There was no hyperparameter search, feature selection on the test set or calibration refit. No decision threshold was tuned to maximize the observed difference.

## Uncertainty and ties

![At 10% capacity both 95% intervals for the change in yield cross zero.](results/uncertainty.png)

The main estimand is the paired difference in the share of selected charts with an early return. Across 2,000 bootstrap resamples of the same held-out people, each method refills exactly 1,373 positions with replacement. The 2.5th and 97.5th percentiles form the intervals. This preserves comparison within a sample while allowing the composition of the top tenth to change.

| Contrast | Difference in yield | 95% interval, percentage points |
|---|---:|---:|
| Full minus prior inpatient stays | +1.02 points | −0.44 to +2.40 |
| Full minus three visit counts | +0.51 points | −0.80 to +1.75 |

Those intervals condition on the fitted models, the split and the random tie order. They do not capture retraining, site differences, changes in coding or time drift. Bootstrap seed 7402 and shared tie seed 813 make the comparisons reproducible.

**Tie handling matters.** At 10% capacity, 588 people have more than one previous inpatient stay. That leaves 785 slots for 1,412 people tied at one stay, 190 of whom had an early return. A uniform tie lottery averages 104 + 785 × 190 / 1,412 = **209.6** early returns overall. The seeded ranking selected 212. The small difference between these two numbers provides a useful check on how much the comparator depends on that draw.

## Ranking and probability checks

| Method | ROC AUC | Average precision | Brier score |
|---|---:|---:|---:|
| Development event rate | 0.500 | 0.0767 | 0.07080 |
| Prior inpatient stays | 0.574 | 0.1060 | — |
| Three visit counts | 0.581 | 0.1160 | 0.06973 |
| Full logistic model | 0.610 | 0.1291 | 0.06958 |

ROC AUC summarizes ranking across thresholds. Average precision emphasizes the rarer positive class. The Brier score is mean squared probability error, so lower is better. A count is not a probability. A constant forecast ties every pair and has average precision equal to the test prevalence.

![Mean predicted and observed early-return rates by tenth of predicted risk. The highest group averaged 15.79% predicted and 16.46% observed.](results/calibration.png)

In the highest tenth, the model predicted 15.79% on average and 16.46% were recorded. The modest improvement over the constant forecast and the overlap in review yield support further evaluation. Agreement in broad groups cannot establish calibration for a particular patient or subgroup.

## A practical next check

Before a prospective evaluation, freeze the SQL and verify when each candidate field actually becomes available. Compare both queues silently on later discharges at held-out sites. Define a minimum worthwhile gain with reviewers before observing outcomes. Audit disagreements, missing follow-up, subgroup coverage and reviewer time. A separate intervention study would be needed to estimate any change in care.

## Source and reproducibility

Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The tables and figures are new aggregate analyses of a filtered, transformed version of the source data. The repository contains no patient rows or individual scores.

The [SQL cohort](cohort.sql), [Python workflow](analyze.py), [independent R metric checks](validate.R), [figures](figures.py) and [aggregate outputs](results/results.json) accompany the report. I used AI tools to assist this analysis of historical public data. The study had no institutional sponsor or clinical deployment.
