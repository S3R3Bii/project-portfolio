# Soybean planning desk

A controller can compare two production volumes, inspect a model forecast, test a procurement shock and document a review decision. The model uses public commodity quotations. Every plant expense, volume and action is illustrative.

## Start a local session

[Try the public dashboard](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/app/index.html) for a quick review. It omits the underlying monthly quote series. These source files implement the fuller local edition. Complete the [one-time data and modeling steps](../README.md) first. The local build creates `app/data.js` with the historical inputs needed for detailed diagnosis.

Run `python run.py serve` from the project folder. Open the printed loopback address in a browser. Use Ctrl+C to stop. You can also open [index.html](index.html) directly after building. The same loopback address and browser profile give review entries a consistent storage location.

The local edition reads one saved study snapshot produced by [report.py](../report.py). Its calculations run offline. Documentation links to external sources and the hosted executive PDFs require a connection. The Excel download comes from your local run.

| View | What to check |
| --- | --- |
| Overview | Read the one-month replacement decision first. Changing the horizon updates the plan below it. The flat budget applies the last published spread to the same throughput as the challenger. |
| Forecasts | Select a method and move along the date slider with the arrow keys. Each point is a separate forecast for a target month. Gaps separate the retrospective test from the latest planning run. |
| Drivers | Select a month. A waterfall reconstructs the forest estimate from its average prediction and the signed contributions of its inputs. Inspect previous-fit stability and error after removing an input before relying on a ranking. |
| FP&A | Reconcile the budget to a simulated close. Separate product and bean forecasts support the income statement. The direct spread model alone cannot separate revenues and purchases. Download the workbook to inspect the formulas. |
| Scenarios | Try a combined shock, then change one field. A value of 5 means five percentage points. Each edit reprices the same joint price draws, isolating the effect of the assumption. Export the assumptions and path outcomes before closing. |
| Analyst review | Save an accept, adjustment or rejection with a reason. Compare the replay of automatic interventions across all months and the subset where a warning fired. No simulated rule measures analyst skill. |
| Governance | Check source coverage, model fits, calibration, paired uncertainty and guardrails. A fresh snapshot here means complete through the month required at the saved planning date. |

The [protocol](../PROTOCOL.md) locks the original two-volume decision. The [financial note](../docs/finance.md) documents units, overtime, fixed costs, inventory, price transmission and joint stress sampling. Scenario changes affect that page and its CSV exports only. They do not rewrite the forecasts, test scores, manual decisions or the Excel download. The historical budget in FP&A and the forward flat budget answer different questions.

## Keep a review record

The simulated policies are independent of the manual log. Each manual save creates a new local browser entry with a timestamp, event identifier, model version, snapshot hash, origin, target, horizon, forecast, interval, warnings, action, alternative spread, reason and volumes. Reject records no replacement. Historical exercises are identified separately from decisions entered before an outcome was present in the snapshot.

Reopen the same address after a new verified build. The log joins each target month to the currently loaded spread series. It preserves the outcome known at entry alongside the current observed proxy and the change in absolute error. A negative change means a smaller miss. A later revision can change the current proxy.

**Export the JSON for retention.** Entries stay in this browser profile and origin. Clearing site data removes them. Anyone with local access can edit storage, so the log is unsuitable for regulated approvals. It does not authenticate an analyst or synchronize across devices. Use fictional review reasons only. Keep exports outside version control.

## Verify the browser experience

The optional [browser checks](../tests/check_dashboard.py) use a disposable Chromium profile and local files. From the project folder, with Python Playwright 1.60.0 and its Chromium browser installed, run `python tests/check_dashboard.py`. Add `--screenshots` to regenerate the four desktop images before any test review is entered.

The checks compare the browser's calculations with Python outputs in [results](../results/), examine six viewport widths, exercise keyboard interaction and local review history, confirm the workbook download and reject damaged inputs. They do not establish cross-browser compatibility, full accessibility compliance or effectiveness with actual analysts.
