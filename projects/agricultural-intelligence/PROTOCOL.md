# Study protocol · December 15, 2026

This protocol records the design chosen before scoring the final periods. The World Bank workbook was inspected for metadata, date range, units and quality notes before modeling. Forecasts are reconstructed in chronological order on revised records. They were never issued to an operating plant. See the [model card](docs/model-card.md) for the fit schedule and [source register](docs/data.md) for limitations.

## Question and loss

Would a controller improve the next month's soybean processing plan by replacing a last-known spread with a random forest? The primary comparison is the difference in mean absolute error (MAE) at one month, subtracting the last-spread benchmark from the forest across the same target months. Second gate is mean monthly decision regret for the same pair. Support replacement only if the upper endpoints of both paired 95% intervals are below zero. Secondary horizons, regimes, alternative policies and sensitivities are exploratory. A negative difference favors the challenger. Neither historical performance nor model explanations establish returns.

## Timeline

Use nominal USD per metric tonne for beans, meal and oil from 1999-01, the start of the current 48% meal era. US gas and a three-benchmark crude average are energy context. Target gross proxy in USD per bushel = 0.00045359237 × (44 meal + 11 oil − 60 beans). Post-2024 inputs span different delivery points. Use month t's 15th as planning date, month t−1 as the newest assumed complete observation and month t+h as target. Features end at that observed month. Rolling training includes only labels whose target month is already observable. Repeat with an extra month of delay. Separate target periods through 2020, 2021–24 and 2025 onward. Report a location basis stress, a historical definition restriction and sensitivity to the July 2026 workbook discrepancy.

Tune using expanding annual origins on 2013–18 development data. The 2019 gap keeps selection labels clear of the first test. Freeze the model family, grid, loss and policy before test scoring. Use 2020-01 through 2026-11 targets for every horizon, h = 1, 3, 6. Refit on the first test origin for each horizon and each calendar quarter thereafter. Refit at the final December 2026 planning cutoff too. Forecast, log and advance. Matured earlier test labels may enter later fits. Compare with a frozen starting fit. No tuning to final losses.

## Candidates and explanations

A persistence forecast faces target-month seasonal naive, trailing three-month mean, simple exponential smoothing, standardized ridge, a shallow direct random forest, a separate price ridge system, a business rule (equal weight on last spread and trailing annual mean), flagged ML replaced by persistence and an equal blend of ML, persistence and direct ridge. Choose ridge penalty from 0.1, 1, 10, 100, forest depth 3 or 6 and minimum leaf size 4 or 12 by lowest development MAE. Use 100 trees and deterministic seeds. A few hundred monthly observations warrant constrained fits. No deep networks or broad model search.

Use spread level, trailing 3/12 means, 1/3 changes, six-month standard deviation, three commodity levels, gas, crude and target calendar sine/cosine. Compare path-dependent tree SHAP, held-out permutation, one-feature deletion and local effects. Test explanation movement for identical inputs between successive fits. Report errors by high volatility (six-month standard deviation above trailing training 75th percentile) and normal. Report adverse override cases. Explanations are descriptive.

## Guardrails

Use only matured rolling signed errors, most recent 60, to set empirical 10th/90th error quantiles. Warm up on earlier rolling origins. Flag wide bands (width > 2 USD/bu), total absolute SHAP movement > 0.50 USD/bu, absolute one-month spread change > 2 historical standard deviations of changes, spread > 2 SD from training mean in either direction, first six observations after known quotation changes, absolute ML versus persistence gap > 0.50, or absolute mean of the last six matured ML errors > 0.50. Any flag triggers the simulated substitution. Compare flags without SHAP and with it. Fail closed for missing, duplicate, nonpositive or stale inputs. Thresholds represent proposed review tolerances. Their ability to identify consequential mistakes requires separate testing.

Report MAE, RMSE, training seasonal MASE, signed bias, direction from last known value, coverage, quantile loss and dollar error at planned volume. Use paired circular blocks of 12 target months, 2,000 draws, sensitivity to 6/18. Dependence and changing market definitions limit precision. Do not imply joint significance across secondary comparisons.

## Financial decision

Each month commit 600,000 bushels or 800,000 within one million capacity. All production costs a simulated $1.25/bu plus $0.15 per extra bushel above 600,000. Fixed costs cancel in the choice. Run the extra block only above $1.40 gross. Regret equals best feasible realized contribution less selected contribution. Underproduction forgoes upside, overproduction locks in losses. Also test asymmetric shortfall penalties, variable costs and the value of clairvoyance. No actual planner decisions, trades or corporate performance are observed. A measured time test or controlled planner study is needed to infer human value.

## Sequence

Validate the snapshot and formula before selecting models on the development period. Score the rolling experiment, examine the explanations and replay the operating decisions. Generate the planning workbook and local dashboard, then independently reconcile the data and decisions. The [results guide](results/README.md) identifies the published aggregate tables and the detailed files a local run generates.
