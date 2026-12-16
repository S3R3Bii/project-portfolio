# Chart review under a fixed budget

**Keep prior inpatient stays as the benchmark until the full model proves useful on newer records.** With the same 1,373 review slots, the model found 226 recorded early returns (16.5% yield) versus 212 (15.4%) using prior stays alone. Changing the ranking would replace 437 charts for a net gain of 14. The uncertainty interval for the difference in yield includes zero.

[Read the full analysis](REPORT.md) · [Explore the four budgets](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/readmission-review/index.html) · [Portfolio card](https://james-jean-data-science.s3r3bii.chatgpt.site/#readmission-review)

![At equal capacity, the list selected by inpatient count included 212 recorded early returns, the three-count list 219, and the full model 226.](results/review-yield.png)

## Reproduce the study

From this directory, in a clean Python environment with Rscript on your path, run the commands below. The original run used Python 3.10.11 and R 4.6.1. SQLite comes with Python. R needs only its base installation.

```sh
python -m pip install -r requirements.txt
python analyze.py
python figures.py
python verify.py
```

The analysis downloads the [original archive](https://archive.ics.uci.edu/static/public/296/diabetes+130-us+hospitals+for+years+1999-2008.zip) into memory. Alternatively use `python analyze.py --input /path/to/diabetes.zip --rscript /path/to/Rscript`. Never commit that archive or source rows. Without Rscript the Python run explicitly reports that it skipped the R check. The archive's data CSV must match the SHA-256 in the script.

- **SQL** selects one home discharge per person. A separate pandas path checks the selection.
- **Python** fits two logistic regressions, compares them with prior inpatient counts and runs 2,000 paired bootstrap resamples.
- **R** independently derives 12 queue counts, rank-based ROC AUC and Brier score from temporary scores. It does not refit the models. A temporary directory holds the non-identified inputs only during the check.
- **JavaScript** drives the [interactive comparison](index.html). Open it locally in a browser. Run `python verify.py` to check that the published interactive values match the analysis. The page contains aggregate counts only.

Inspect [the results file](results/results.json) and [the queue table](results/queues.csv) for machine-readable values. Small floating-point differences are possible across library builds. The test is internal, with one record per person and no temporal or hospital holdout. These lists support a retrospective methods comparison only.

**Attribution.** Clore, J., Cios, K., DeShazo, J., & Strack, B. (2014). [Diabetes 130-US Hospitals for Years 1999–2008](https://doi.org/10.24432/C5230J). UCI Machine Learning Repository. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This study filters the encounters and reports new aggregate results. James N. Jean IV conducted the analysis with AI assistance.
