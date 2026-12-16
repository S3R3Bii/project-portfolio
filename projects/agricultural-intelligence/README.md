# Agricultural Intelligence

## Should a soybean processor schedule an extra shift?

**Keep the last published spread as the planning benchmark.** Across 83 one-month decisions, a random forest made larger average forecast errors and gave up **$8,406 more contribution per month** in a simulated plant. The comparison was too uncertain to justify a switch. Price the extra beans and confirm buyers for both products before adding the shift. A simpler averaging rule merits a trial alongside the benchmark.

**James N. Jean IV** · Independent research · December 2026 study snapshot

[Open the project](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/) · [Try the dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/app/index.html) · [Read the study](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/report.pdf) · [One-page CFO brief](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/CFO.pdf) · [Executive slides](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Briefing.pdf) · [Excel workbook](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Planning.xlsx)

## The decision behind the score

The plant can process 600,000 or 800,000 bushels. The extra 200,000 cost an assumed $1.25 per bushel plus a $0.15 shift premium. The model adds the shift only if expected meal and oil revenue exceeds bean costs by **more than $1.40 per bushel**. Fixed costs are the same under both choices.

A forecast can miss by a wide margin and still choose the better schedule. **Regret** measures the additional contribution the plant could have earned by choosing the better schedule with hindsight. The table shows mean absolute error in dollars per bushel and simulated regret in dollars per target month.

| Forecast horizon | Last spread error | Forest error | Last spread regret | Forest regret |
|---|---:|---:|---:|---:|
| 1 month | $0.706 | $0.734 | $26,528 | $34,934 |
| 3 months | $0.997 | $0.938 | $39,297 | $64,882 |
| 6 months | $0.992 | $1.016 | $34,648 | $67,981 |

At three months the forest narrowed forecast errors but selected a costlier schedule on average. In the 49 high-volatility one-month cases, its error was also lower ($0.811 versus $0.845), while regret was higher ($39,540 versus $37,459). [All scores](results/metrics.csv) · [Volatility results](results/volatility.csv)

The primary one-month comparison required evidence of improvement on **both** measures. Paired 95% intervals for forest minus benchmark ran from −$0.094 to +$0.168 per bushel for error and −$14,159 to +$33,890 per month for regret. Both included zero. The forest’s nominal 80% range covered only 49 of 83 outcomes. [Decision protocol](PROTOCOL.md) · [Paired intervals](results/comparison.csv)

## When to challenge the model

A rule that reverted to the benchmark on any warning reduced one-month forest regret to $26,306 on average. It still worsened six individual decisions. Removing the warning about unstable explanations left the aggregate result unchanged. A planner can use the explanations to locate assumptions worth checking. This replay cannot establish the value of a person's judgment.

A separate rule averaged the last spread with the trailing annual mean. It reached $0.626 per bushel in one-month error and $17,824 in mean regret. Its paired one-month regret interval still included zero. Test it prospectively with timestamped local bids. [Intervention results](results/review_value.csv) · [Driver rankings](results/drivers.csv) · [Model card](docs/model-card.md)

## Reproduce the research

The **public dashboard** omits the underlying monthly quote history. The **local edition** retrieves the World Bank workbook from the provider, verifies SHA-256 checksums, refits the models and creates the detailed dashboard, Excel workbook, forecast ledger, model explanations and simulated stress paths. The repository includes aggregate results and a blank Excel template. No API key or paid service is needed.

Work from this project folder, including when it is nested inside a larger portfolio checkout. The tested environment uses 64-bit Python 3.10.11. Create a virtual environment with `python -m venv .venv`. Activate it using `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS or Linux.

```sh
python -m pip install -r requirements-lock.txt
python run.py refresh --core-only
python run.py serve
```

The first command installs the numerical packages. The second downloads the pinned release, runs the analysis and executes the tests. The third opens a local browser session. Use Ctrl+C to stop. Later, `python run.py rebuild --core-only` reuses the verified download without fetching it again. The hosted report and briefing are reading copies. The research build regenerates their underlying evidence.

The provider may update its workbook at the same URL. A hash mismatch stops the build. A matching December 2, 2026 vintage is required to reproduce the study. Leave the published checksums in place and treat a revised release as a new experiment. [Data dictionary and usage conditions](docs/data.md) · [Source manifest](data/manifest.json)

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

## What the study can establish

The backtest uses 335 monthly observations from January 1999 to November 2026. Development precedes the 2020–26 test targets. At each simulated planning meeting, models use only data assumed available through the prior month. This replay uses revised history. An extra month of publication delay changes the ranking. Since January 2025 the spread combines US Gulf soybeans and oil with Rotterdam meal. That geographic difference can materially affect a local decision.

All plant volumes, costs and financial outcomes are illustrative. No operating company supplied financial records. This independent project has no affiliation with or endorsement from Cargill or any data provider.
