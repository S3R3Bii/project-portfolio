# Consumer Lending Capstone

**Keep each applicant in a single fold.** The Boston University project compared logistic regression, random forest and gradient boosting on 60,000 Home Credit applications. Each training fold learned its own preprocessing before scoring other applicants.

![Applicant separation precedes preprocessing](folds.svg)

## Decision

Compare capture under a fixed review budget before adopting a ranking model. Reserve the final sample until the model and review policy are locked. The current reserve is unscored.

## Synthetic replay

Run `python -m pip install -r requirements.txt` followed by `OMP_NUM_THREADS=1 python run.py` here. The example intentionally repeats fictional applicants and inserts missing data. Assertions check group isolation, training-only imputation, and one out-of-fold score per row. It also demonstrates LightGBM as a separate extension. All console scores describe the simulation alone.

[Project context](https://james-jean-data-science.s3r3bii.chatgpt.site/#consumer-lending)
