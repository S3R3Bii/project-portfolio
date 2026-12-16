# Results guide

Start with [metrics](metrics.csv) for the score of each method and [comparison](comparison.csv) for paired differences from the last published spread. Each horizon covers the same 83 target months. A negative difference in error or regret favors the challenger. Horizons share observations and represent separate decisions.

## Read the scorecard

- `h` counts months forward from the planning meeting. The newest assumed input is already one month old.
- `mae`, `rmse` and `bias` measure absolute, root mean square and signed errors in USD per bushel. Positive bias means the forecast ran high. `mase` scales absolute errors by a historical seasonal benchmark.
- `direction` counts agreement on change from the last spread. `coverage` counts outcomes inside the nominal 80% range. Both are fractions. `pinball` scores the lower and upper quantile forecasts.
- `weighted` is the absolute miss times chosen volume. `regret` is contribution lost relative to the better schedule with perfect information. `contribution` is the selected schedule’s modeled contribution. `downside` averages the loss below zero. These are monthly USD amounts. `negative` is the fraction with negative contribution.

| What to examine | Evidence |
|---|---|
| How a method was chosen | [Development fits](tuning.csv) and [model card](../docs/model-card.md) |
| Whether conclusions depend on sampling | [Six- and eighteen-month blocks](block_sensitivity.csv) alongside the primary [twelve-month comparison](comparison.csv) |
| When forecasts fail | [Price definitions](regime.csv), [volatility](volatility.csv), [error persistence](residuals.csv) and [sensitivity tests](sensitivity.csv) |
| What the forest used | [Importance, permutation, removal and stability](drivers.csv) and [training correlations](correlations.csv) |
| What intervention changed | [Review policies](review_value.csv) and [decision costs](decision.csv) |
| Which financial assumptions matter | [Price and cost changes](finance_sensitivity.csv), [two-price stress grid](finance_heatmap.csv) and [variance bridge](finance_bridge.csv) |
| How much risk comes from the assumed history | [Simulated scenarios](finance_risk.csv) and [lookback comparison](finance_window.csv) |

In the methods column, `naive` carries the last spread forward, `seasonal` copies the same month a year earlier, `mean3` averages three recent observations and `ets` smooths the series. `ridge` forecasts the spread directly with regularization. `components` estimates prices separately. `ml` is the random forest. `rule` averages the last spread and trailing annual mean. `override` reverts to the latest spread on a warning. `ensemble` averages the forest, direct ridge and persistence.

## Trace a single decision locally

Follow the [rebuild steps](../README.md), then match `origin`, `target` and `h` in `results/forecasts.csv`. Choose one method and check its recommended volume against the $1.40 threshold. For forest forecasts, group `results/shap.csv` by origin and horizon. The baseline plus the signed feature contributions recovers the prediction. Check the last training and calibration months in `results/monitor.csv`. The [tests](../tests/test_study.py) automate these checks.

The local run creates the detailed price panel, per-month ledgers, forecast paths and application snapshot. Review source terms before sharing those files. All operating results are simulations.
