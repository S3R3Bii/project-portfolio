# Tracing a $68,092 plan gap back to the ledger

<a id="decision-and-value"></a>

Start the FY 2025 variance review with Industrial materials. In this synthetic ledger, that single account finished **$55,177 over budget** against an operating shortfall of **$68,092** across the business. Ask the unit for invoice prices, quantities used and posting dates before revising its cost assumptions.

| FY 2025 operating result | Amount |
|---|---:|
| Budget | $1,690,260.00 |
| Actual | $1,622,167.93 |
| Unfavorable variance | $68,092.07 |
| Industrial materials, included in that variance | $55,176.72 unfavorable |

*Industrial materials is the largest unfavorable unit and account combination. Other accounts can offset the shortfall or add to it.*

[Dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/dashboard/dist/index.html) · [executed notebook](notebooks/finance_variance.ipynb) · [Snowflake results](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/snowflake-executive.jpg)

## Which part of the gap can a controller explain?

The dashboard lets a reviewer go from the annual result to the monthly account comparison. The example places extra materials costs in the second half of the year. The test is whether the accounting logic recovers its size when the ledger contains repeated deliveries and corrections.

A higher materials expense could reflect a higher purchase price, more material consumed or an invoice landing in a different month. The journal totals identify where to investigate. They cannot distinguish those explanations.

<a id="modeling-decisions"></a>

## How the budget stays intact when invoices change

A journal can contain several lines for the same month, unit and account. Joining the budget to each line first would repeat the planned amount. The [variance query](sql/04_variance.sql) sums accepted lines before joining them to the single budget entry. Across three units, five accounts and twelve months, 360 accepted lines become 180 comparable cells.

A newer revision replaces an older line. An exact repeat or an older delivery leaves the balance unchanged. Invalid references and missing amounts go into quarantine. The Python transaction wrapper also rejects different amounts submitted under the same revision. Only the local workflow tested that extra check.

Amounts stay in integer cents. For revenue, actual above budget is favorable. For expenses, the sign reverses. A missing plan or actual stays missing. With a zero budget the dollar difference remains meaningful while the percentage is undefined. Operating result excludes tax, interest and depreciation.

<a id="what-was-executed"></a>

## Did Snowflake and DuckDB agree?

Every monthly comparison matched across the two engines for actual, budget, favorable variance, year-to-date variance, previous-month actual and adverse rank. An independent calculation from CSV files checked each monthly amount outside the SQL. The dashboard displays the checked local snapshot.

<details>
<summary>How to trace the SQL and the checks</summary>

The query starts from every possible month, unit and account so absent records remain visible. Common table expressions separate aggregation from comparison. The load selects revisions with `ROW_NUMBER` and `QUALIFY`. A running `SUM`, `LAG` and `DENSE_RANK` supply the time and rank comparisons.

The [Snowflake run record](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/snowflake-run.json) records five passing controls in Snowflake 10.36.101 through Snowsight. The [local receipt](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/evidence/latest-local-run.json) records 19 checks in DuckDB 1.5.6, including deliberately corrupted inputs. The notebook contains six code cells and two figures.

</details>

<a id="practical-limits"></a>

This single-currency exercise leaves currency translation, intercompany eliminations, production permissions, scheduling and performance at scale untested.

## Run the local analysis

Use a fresh Python environment in this project directory.

~~~sh
python -m pip install -r requirements.txt
python src/pipeline.py
~~~

The pipeline builds the example inputs and writes the local checks and monthly results to the evidence directory. The Snowflake run is documented separately in the [public source and evidence archive](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/finance-variance-20261007/source-and-evidence.zip).
