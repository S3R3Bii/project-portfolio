# Model card | Soybean processing spread, research release 1.0.0

**Keep the forest in parallel testing.** The controller should retain the latest known spread as a reference, price the additional shift with current local contracts and monitor a simple rule alongside it. The forest missed both replacement criteria. It underpredicted by $0.241/bu on average at one month and its nominal 80% range covered just 49 of 83 outcomes. No model here is approved to book inventory, execute a trade or authorize a shift.

[Locked protocol](../PROTOCOL.md) · [Data and licensing](data.md) · [Financial assumptions](finance.md) · [Interactive review](../app/README.md) · [All scores](../results/metrics.csv)

## What is predicted

At the 15th of month t, forecast the market proxy for t + h, for h of one, three and six months. The newest assumed observation is t − 1. For example, the January 2027 forecast uses November 2026 prices at the December meeting. This is a two-observation step from that price. A target month is a separate decision at each horizon. Never sum the three horizons as separate plants or adjacent months.

The observed series and estimation inputs are distinct. Each row carries the latest spread, its trailing three- and twelve-month means, one- and three-month changes and six-month sample standard deviation, all in USD/bu. It also carries the five [price fields](data.md) and two unitless calendar coordinates, sine and cosine of the target month's position in the year. Standardization fits inside each ridge training sample. Forest splits use raw fields. No operating assumption is a training feature.

## Selection and monitoring history

The [development grid](../results/tuning.csv) uses six January fits from 2013 to 2018 with expanding training histories, each scored on the next twelve origin rows including January. The latest development target is June 2019 for h = 6, observable at the first six-month test origin in July. The 2019 gap in the protocol refers to development **origins**. Training excludes outcomes later than the input cutoff. Test dates were reserved for sequential scoring. Later refits may use earlier outcomes once released. No setting was chosen by inspecting 2020–26 losses.

| Horizon | Ridge penalty | Maximum depth | Minimum leaf size |
|---|---:|---:|---:|
| One month | 10 | 6 | 12 |
| Three months | 100 | 3 | 4 |
| Six months | 10 | 6 | 12 |

Lowest development mean absolute error (MAE) wins within each family. Each random forest averages 100 trees with seed 339609. Depth and leaf limits constrain fitting on a short record. Other library choices use the pinned defaults. A wider search across boosting and time-series specifications would spend more of a small development set. This design leaves their comparative performance open.

- **Conventional.** Repeat the last known spread, repeat the target month a year earlier, use a three-month average, or fit simple exponential smoothing to the available history each month. Its level forecast is flat across horizons.
- **Learned.** Forecast the spread directly with ridge or the forest. The component system fits three prices with the same ridge design and penalty. Linear combination reproduces direct ridge up to numerical precision. It supplies line items. Agreement between these two fits supplies no independent evidence. Separate component forests are a nonlinear [sensitivity](../results/sensitivity.csv).
- **Planning policies.** The business rule averages the last spread and trailing annual mean. Consensus averages persistence, direct ridge and the forest. The review rule substitutes persistence for the forest on any warning. All five strategy families use the same two-volume choice.

The local fit log in `results/monitor.csv` identifies each version by snapshot, horizon and fit month. Fit the first test origin, January/April/July/October thereafter and the December 2026 planning run. The prior fit for a given input is the immediately preceding trained version. First test cases can therefore use a development-era comparison. The frozen first forest produced one-month MAE of $0.788 versus $0.734 with updating. This comparison alone does not establish an optimal cadence.

## How to score the policy

For each choice q, contribution = q × (realized spread − 1.25) − 0.15 × max(q − 600,000, 0). The extra 200,000 bushels earn their cost above $1.40/bu. A tie keeps 600,000. The simulation requires this minimum even in a loss. Real operations could have a shutdown option, minimum sales contracts or startup costs.

[Decision results](../results/decision.csv) show average contribution, loss below zero, fifth percentile, planned-volume budget misses and regret in monthly USD. Regret measures contribution forgone relative to the better of the same two choices with perfect information. Its mean is an upper bound on the value of learning the future spread within this problem. Perfect information still leaves losses when both choices lose. Alternative cost rows change the decision threshold. Asymmetric rows double either over- or under-planning penalties while holding the policy fixed. They measure exposure to changed preferences without optimizing a new policy.

For [forecast scores](../results/metrics.csv), signed error = prediction − outcome. RMSE squares before averaging and taking a square root. MASE divides each absolute miss by the available history's mean absolute annual difference. Direction compares signs relative to the last quote, with ties scored literally. Persistence can only match a flat move. Weighted error multiplies the miss by that forecast's own planned bushels. It can fall when volume falls. No score divides by the current spread.

A prediction range adds empirical 10th and 90th percentiles of the last 60 **matured** outcome-minus-forecast errors to the point estimate. Rolling origins back to 2013 warm the error bank using the selected specifications. Development errors are reused for early calibration, which can make initial ranges optimistic. Coverage measures realized inclusion. Pinball loss averages the two quantile losses, each charging probability p times a positive shortfall and 1 − p times the opposite miss. These ranges are distinct from intervals for **mean performance differences**.

[Paired comparisons](../results/comparison.csv) resample aligned monthly loss differences in 2,000 circular draws of 12-month blocks, truncating the last block to 83 months. The 2.5th and 97.5th percentiles give descriptive 95% intervals. [Six- and eighteen-month blocks](../results/block_sensitivity.csv) check sensitivity. Overlapping horizons and serial dependence make independent monthly draws misleading. With few blocks, changing definitions and no correction for secondary comparisons, small differences deserve caution. The high-volatility subgroup exceeds the fit sample's 75th percentile of six-month spread volatility, observable at the planning date.

## How to challenge a prediction

1. **Reconstruct it.** In `results/shap.csv` after a local build, the forest baseline plus 13 signed TreeSHAP values equals the predicted USD/bu. Each row repeats the baseline. Count it once. Tree paths supply the reference distribution. The baseline is an expected model output, separate from the last observed quote.
2. **Compare explanations.** For November 2026, the forest estimate rose from $1.868 in August to $2.186 in October. The latest-spread attribution rose $0.890, partly offset by smaller soybean oil and moving-average contributions. The two fits, horizons and observations all differ. This is an accounting of model revisions, not the effect of a market intervention.
3. **Challenge attribution.** In [drivers](../results/drivers.csv), one-month spread importance averages $0.334/bu in absolute terms. Twenty seeded nonzero circular shifts of that input increased held-out MAE by $0.169. Refitting without it increased MAE by only $0.033. The three-month mean correlates 0.908 with the current spread in the final training sample. Correlated features can substitute for each other, and shifting one can produce unusual combinations. These perturbations are diagnostics after scoring. They never enter a forecast.
4. **Look for fragile successes.** The August 2023 one-month prediction missed by only $0.029/bu, yet the sum of absolute attribution changes on identical inputs was about $0.47/bu, the highest scored one-month movement. The warning threshold of $0.50 missed it. Sign agreement across fits can hide such changes in magnitude.
5. **Inspect response shapes.** Local effects in `results/effects.csv` average the effect of moving inputs between adjacent empirical decile edges within each bin. Accumulated local effects are centered using bin counts and evaluated at midpoints. Partial dependence replaces the input for the entire training sample, risking implausible pairings. Both describe the final model, never causal price transmission. For an accounting shock use the scenario engine.

## Escalation and controls

Reject a failed hash, missing month, duplicate, invalid unit or incomplete quote. The saved exercise has no live feed. Compare the release and cutoff with the actual meeting date before reuse. Flags are illustrative review rules locked before scoring, without empirical validation as optimal intervention thresholds.

| Warning | Trigger | Ask before changing the plan |
|---|---|---|
| Wide | 80% width exceeds $2/bu | Can the low case fund the extra block? |
| Unstable | Sum of changes in absolute distance between old and new feature contributions exceeds $0.50/bu | What changed in the fitted rules? |
| Relationship | Monthly spread change exceeds two historical change standard deviations in magnitude | Are all three quotes comparable? |
| Extreme | Last spread exceeds two historical standard deviations from its mean in magnitude | Are contracts still available at those prices? |
| Definition break | First six known months of a flagged source change | Did location or grade change? |
| Disagreement | Forest and most recent spread differ by more than $0.50/bu | Would either choice cross the threshold? |
| Drift | Absolute average signed forest error over six matured cases exceeds $0.50/bu | Is bias persistent after controlling for the quotation change? |

The [residual audit](../results/residuals.csv) reports lag-one correlation, a six-lag Ljung–Box diagnostic, median signed error, 95th percentile absolute error and early versus last-year MAE. Rounded zero p-values are below display precision. Overlap alone can induce autocorrelation. At one month the last 12 misses average $1.147 versus $0.664 earlier. Pause automatic use, investigate local price alignment and recalibrate the range on future observations.

The [review policy summary](../results/review_value.csv) compares automatic substitution, unchanged forest, substitution without instability and an adverse doubled deviation from persistence. A positive change in loss means harm. Removing instability left every aggregate policy result unchanged. This limits claims about the incremental value of that warning. The practical value of explanations to people requires a blinded prospective comparison, a time budget, reasons logged before outcomes and evaluation of mistakes avoided.

The controller owns the dated budget and review reason. Procurement checks delivered bids and contracted sales. Operations verifies recoveries and feasible volume. A model owner records input vintage, environment, fit and residual checks, with independent sign-off for a changed threshold or retrain. Preserve each prior version and roll back to the reference if inputs or reconciliation fail. Browser history is mutable. A live system would need identity, access control, immutable storage and documented incident procedures.

## Methods and reproducibility

[Rolling-origin validation](https://otexts.com/fpp3/tscv.html) and [forecast accuracy](https://otexts.com/fpp3/accuracy.html) · [Dependent-data bootstrap](https://doi.org/10.1214/aos/1176347265) · [SHAP](https://arxiv.org/abs/1705.07874) and [TreeExplainer](https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html) · [Accumulated local effects](https://arxiv.org/abs/1612.08468). The circular block settings, planning constraints and flags are study choices.

After a local build, `results/forecasts.csv` is keyed by origin, target, horizon and method. Missing outcomes, errors and realized dollar totals identify open forecasts. `results/monitor.csv` has one row per origin and horizon. [Correlations](../results/correlations.csv) use final fitting samples. Summaries in `results/briefs.json` are rendered from the ledger, paired comparison, scores and additive explanation. The [reporter](../report.py) checks arithmetic and regenerates exact approved language. It can reject an edited narrative but cannot independently certify the input economics.
