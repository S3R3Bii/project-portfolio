# Agricultural Intelligence

## Should a soybean processor schedule an extra shift?

**Keep the last published processing spread as the planning benchmark.** Across 83 one-month decisions, the random forest missed by more and gave up **$8,406 more per month** in simulated contribution. The difference is too uncertain to justify a switch. Confirm the cost of the extra beans and the prices buyers will pay for the meal and oil before scheduling overtime.

[Open the project](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/) · [Try the dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/app/index.html) · [One-page CFO brief](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/CFO.pdf)

<a id="the-decision-behind-the-score"></a>

## Why a more accurate forecast can cost more

The spread is the value of the meal and oil minus the cost of soybeans. The plant can process 600,000 or 800,000 bushels. The additional 200,000 bushels cost $1.25 each to process plus a $0.15 shift premium. Fixed costs stay the same. The extra shift therefore pays only when the expected spread exceeds **$1.40 per bushel**.

A large miss can leave the production schedule unchanged. A small miss across $1.40 can lead the plant to choose the wrong volume. The table measures that cost as the contribution forgone relative to the better of the same two schedules in hindsight.

| Lead time | Last spread error per bushel | Forest error per bushel | Last spread cost per month | Forest cost per month |
|---|---:|---:|---:|---:|
| 1 month | $0.706 | $0.734 | $26,528 | $34,934 |
| 3 months | $0.997 | $0.938 | $39,297 | $64,882 |
| 6 months | $0.992 | $1.016 | $34,648 | $67,981 |

*At three months, the forest reduced mean absolute error but made costlier production choices. The same trade-off appeared in 49 volatile one-month cases, when error fell from $0.845 to $0.811 per bushel while monthly contribution forgone rose from $37,459 to $39,540.* [All scores](results/metrics.csv) · [Volatility results](results/volatility.csv)

The primary one-month test required improvement on both measures. The paired 95% intervals for the forest minus the benchmark included zero for both error (−$0.094 to +$0.168 per bushel) and contribution forgone (−$14,159 to +$33,890 per month). [Decision protocol](PROTOCOL.md) · [Paired intervals](results/comparison.csv)

## When to challenge the model

The forest’s intended 80% range covered only 49 of 83 one-month outcomes. A planner looking at the forecast should check whether the low end of the range still covers the extra shift.

Automatically reverting to the last spread on a warning reduced average monthly regret to $26,306. It also worsened six production decisions. Removing the warning about unstable feature explanations left the result unchanged. This comparison measures a rule, so it cannot tell us how much an analyst would benefit from seeing an explanation. [Intervention results](results/review_value.csv) · [Driver rankings](results/drivers.csv)

A simpler alternative averaged the latest spread and its trailing annual mean. It recorded $0.626 per bushel in error and $17,824 in monthly regret. Its regret advantage remained uncertain. Run that rule alongside the benchmark using dated local bids before changing the approval process.

## What the study can establish

The backtest uses 335 monthly World Bank observations from January 1999 through November 2026. Model selection preceded the 2020–26 test targets. At each planning date the models used prices through the prior month, reconstructed from one revised price history. An additional month of publication delay changes the ranking.

Since January 2025, the spread combines US Gulf beans and oil with Rotterdam meal. A plant buying and selling locally may face different prices. The operating assumptions and financial outcomes are simulated. Neither Cargill nor any data provider sponsored or endorsed this work. [Model card](docs/model-card.md) · [Data dictionary and usage conditions](docs/data.md)

## Reproduce the research

[Read the study](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/report.pdf) · [Executive slides](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Briefing.pdf) · [Excel workbook](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Planning.xlsx) · [Results guide](results/README.md)

The public dashboard omits the raw monthly quotes. To reproduce the full analysis, use a fresh environment in this project folder. The tested setup used 64-bit Python 3.10.11.

```sh
python -m pip install -r requirements-lock.txt
python run.py refresh --core-only
python run.py serve
```

The refresh downloads the pinned December 2, 2026 World Bank release, verifies its checksum, refits the models and runs the tests. The build creates the forecast ledger, explanations, simulated stress paths and Excel workbook. Stop the local server with Ctrl+C. The SHA-256 check stops a changed download. If that happens, obtain the matching release before proceeding. [Source manifest](data/manifest.json)

<details>
<summary>Local setup, source files and independent financial checks</summary>

Create the environment with `python -m venv .venv`. Activate it with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux. No API key or paid service is required. After the first refresh, `python run.py rebuild --core-only` reuses the verified local data. This public package rebuilds the evidence underlying the hosted report and slides. The supplied Excel template is blank until the build fills it.

| Review task | Entry point |
|---|---|
| Inspect the price units and source checks | [Ingestion](ingest.py) and [DuckDB conversion](transform.sql) |
| Trace each historical forecast | [Rolling models](forecast.py) and [diagnostics](diagnose.py) |
| Verify production economics | [Industry context](docs/industry.md), [plant model](finance.py), [financial assumptions](docs/finance.md) and [workbook builder](workbook.py) |
| Inspect the executive narratives | [Deterministic reporting](report.py) and [report checks](tests/test_study.py) |
| Recheck the saved local run | `python run.py verify` and `python run.py hashes` |
| Independently reprice 2,490 scored choices and verify model-level errors | `Rscript validation.R` with [base R](validation.R) |
| Exercise the seven dashboard pages | [Local guide and browser tests](app/README.md) |
| Follow the evidence without installing software | [Results guide](results/README.md) |

</details>
