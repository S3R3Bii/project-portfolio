# Tracing a $68,092 plan gap back to the ledger

## Decision and value

A finance leader needs to know where a missed plan deserves attention, and whether the comparison survives corrections and repeated data deliveries. This project connects an annual operating-result gap to its monthly account detail, with inspectable controls beneath the dashboard.

The synthetic FY 2025 operating result was **$1,622,167.93** against a **$1,690,260.00** budget, a **$68,092.07 shortfall**. Industrial materials contributes **$55,176.72 unfavorable**, the largest business-unit/account shortfall. Start the variance review there. Request invoice price, consumption and timing detail before revising the budget. The ledger alone cannot distinguish those causes.

The amounts describe a fictional business. Materials pressure was deliberately encoded in Industrial during the second half. The analysis traces the size of that contribution back to the ledger.

## What was executed

The same dimensional finance SQL ran in **Snowflake 10.36.101** through Snowsight and **DuckDB 1.5.6** locally. All **180 monthly cells** matched on actual, budget, favorable variance, YTD variance, prior-month actual and adverse rank. Snowflake's five recorded controls passed. The local pipeline passed 19 finite checks, including mutation tests and an independent CSV dictionary calculation.

The dashboard uses the local snapshot validated against Snowflake. The executed notebook contains six code cells and two figures. See [cloud receipt](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/snowflake-run.json), [real screenshot](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/snowflake-executive.jpg), [local receipt](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/latest-local-run.json) and [notebook](notebooks/finance_variance.ipynb).

## Modeling decisions

**Respect the grain.** Actuals have one row per accepted journal line. Budget has one row per month, unit and account. Aggregate the ledger before joining the plan so two journal lines cannot double its budget. Three units, five accounts and twelve months produce 180 comparisons from 360 accepted journal lines.

**Keep currency exact.** Store integer cents and convert to dollars only for display. Favorable variance equals (actual minus budget) times +1 for revenue or -1 for expenses. Operating result excludes tax, interest and depreciation.

**Make retries safe.** A later version replaces the accepted line. Exact or older deliveries leave every fact unchanged. Invalid references and missing amounts are quarantined. The local transaction wrapper also rejects conflicting payloads under an existing revision. This additional check ran only in Python.

**Expose missing coverage.** A dimensional spine retains missing actuals or plan as null. The zero-budget cell retains its dollar variance and an undefined percentage. CTEs and joins establish grain. ROW_NUMBER/QUALIFY selects revisions. Cumulative SUM, LAG and DENSE_RANK explain the period sequence.

**Check independently.** CSV dictionaries recompute every monthly amount outside the analytical SQL. Snowflake then compares the six outputs against the locally checked reference. The fixture percentages are scenario choices.

## Practical limits

This is a small, single-currency management P&L exercise. Multi-currency translation, intercompany elimination, access administration, orchestration and performance at scale remain untested.

## Run the local analysis

From this project folder, install the dependencies and run the DuckDB pipeline.

~~~sh
python -m pip install -r requirements.txt
python src/pipeline.py
~~~

The pipeline generates the synthetic inputs and writes its checks and monthly results to an evidence directory. The [executed notebook](notebooks/finance_variance.ipynb) shows the calculations and figures. The [variance query](sql/04_variance.sql) calculates each account's contribution.

[Dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/dashboard/dist/index.html) · [Full public source and evidence archive](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/source-and-evidence.zip)
