# What would put a soybean processing plan at risk?

For the illustrative January 2027 plan, a **1% increase in the bean quote cuts monthly operating profit by $108,774** if meal and oil prices stay flat. A 1% improvement in meal alone adds $72,622. Before adding a shift, get local bids for all three commodities and confirm that the additional output is sold. The workbook values a hypothetical plant using published market proxies. It contains no company accounts.

[Open the planning workbook](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/release/Planning.xlsx) · [Trace the calculation](../finance.py) · [Inspect the sensitivity table](../results/finance_sensitivity.csv)

## Use the model

1. In **Overview**, read each forecast as a single target month. The columns are neither cumulative nor three successive months. Costs appear as positive amounts. Parentheses indicate losses or adverse changes in the bridge.
2. Use a copy of the workbook. Replace the shaded **Prices** cells with comparable delivered bean and realizable product quotes in USD per metric ton. Account for differences in origin, grade and transportation exactly once. Keep a copy of the original benchmark case.
3. Enter plant assumptions in the shaded **Assumptions** cells. A zero input is meaningful. A blank requires review. Ignore all totals while the status is anything other than *Ready*. Inspect the **Forecast** formulas and verify the bridge reconciles to within one cent.
4. Compare the incremental threshold with the spread on the extra production. Check the loss distribution in the application separately. The workbook has no live link to the app, and workbook edits do not change the stored simulation or historical decisions.

The component model supplies separate price forecasts for revenue and purchases. A direct spread forecast alone cannot identify those line items. Using components for this breakdown does not imply the model won the forecasting comparison. See the [locked decision test](../PROTOCOL.md) and [all forecast scores](../results/metrics.csv).

## What a spread buys

The [World Bank monthly workbook](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx) supplies nominal USD per metric ton. The [snapshot manifest](../data/manifest.json) identifies the December 2, 2026 release. Its Description sheet specifies U.S. Gulf soybeans and oil alongside Rotterdam meal from January 2025. Freight terms differ across earlier periods. For December 2007 through December 2020, the bean description itself includes the word “meal.” The analysis uses the column explicitly headed Soybeans, flags that ambiguity and excludes changes across that boundary from the shock library.

Let B, M and O be the bean, meal and **soybean oil** quotes in USD per metric ton. The conventional processing proxy values 44 lb of meal and 11 lb of oil from 60 lb of beans. It assigns no revenue to hulls or other residuals. A plant may have different moisture, recovery, protein grade or by-product credits. The remaining five pounds do not identify physical waste.

| Measure | Formula |
| --- | --- |
| Metric tons per pound, k | 0.45359237 / 1,000 |
| Bean procurement per bushel | k × 60 × B |
| Revenue per bushel | k × (44 × M + 11 × O) |
| Gross spread per bushel, S | Revenue per bushel − bean procurement per bushel |
| Gross processing margin dollars | S × throughput q |

The [CME quotation convention](https://www.cmegroup.com/trading/agricultural/grain-and-oilseed/soybean-crush-spreads.html) also gives a cross-check. Meal in USD per **short ton** gets a multiplier of 0.022. Oil in **cents per pound** gets a multiplier of 0.11. In the [CME guide, p. 5](https://www.cmegroup.com/content/dam/cmegroup/education/files/soybean-crush-reference-guide.pdf#page=5), $304 meal contributes $6.688 and 33.58¢ oil contributes $3.6938. Subtracting $9.44 beans gives $0.9418 per bushel, matching the displayed $0.94 after rounding. Use the listed quotes and units because an intermediate parenthesis in the example is inconsistent. [NIST Handbook 44, Appendix C](https://www.nist.gov/system/files/documents/2026/12/08/appc-27-HB44-20261202.pdf#page=17) gives the unit relationships. The [unit test](../tests/test_finance.py) translates the example back to metric quotes.

## From gross margin to operating profit

All assumptions below are simulated. They define a transparent operating case, with no claim to represent typical costs. The [EIA annual industrial price table, U.S. total](https://www.eia.gov/electricity/annual/html/epa_02_10.html) reports 8.51¢/kWh for 2025, a scale check for the assumed 8¢. The plant's tariff, electricity use, fuel use and contract terms are unknown.

| Input | Monthly base case |
| --- | --- |
| Throughput q | 1,000,000 bu capacity × 80% utilization × (1 − disruption), initially 800,000 bu |
| Energy | 3 kWh/bu × $0.08 plus 0.2 therm/bu × $0.65 = $0.37/bu |
| Direct conversion d | Energy + $0.26 labor + $0.21 other = $0.84/bu |
| Freight | $0.35/bu incremental logistics expense |
| Inventory carrying cost | $12 assumed inventory value × 6% annually × 30/360 = $0.06/bu |
| Regular variable cost v | Conversion + freight + carrying = $1.25/bu, excluding beans |
| Extra shift cost P(q) | $0.15 × max(q − 600,000, 0) |
| Fixed cost F | $150,000/month |

The model sells all output in the target month. It holds the inventory valuation basis fixed when spot prices move. It excludes taxes, hedging, depreciation schedules, capital expenditure, financing structure, outages outside the specified disruption and intermonth inventory flows. These are management measures. An audited income statement could classify fixed production overhead, carrying costs and freight differently.

- **Gross profit** deducts conversion and premium from gross processing margin, giving q × (S − d) − P(q).
- **Contribution** also deducts freight and carrying costs, giving q × (S − v) − P(q).
- **Operating profit** subtracts F. Downside in a single case is the positive part of the resulting loss.

For a given positive volume, the break-even spread equals v + [P(q) + F] / q. At 800,000 bushels that is **$1.475/bu**. The decision to add 200,000 bushels breaks even at **$1.40/bu** because either schedule pays the same fixed costs. A spread between those thresholds favors adding the block while still leaving a monthly loss. Neither option models shutting the plant down.

For break-even volume, let m = S − v, T = 600,000 and p = $0.15. If F is zero, zero bushels suffice. Otherwise, with positive m and F ≤ mT, use F / m. Beyond T, use T + (F − mT) / (m − p) only if m exceeds p. Where no solution exists the workbook reports “n.a.” A required volume above available capacity is flagged separately.

## Why the November plan missed

The August-origin plan for November 2026 uses the three-month component prediction and base assumptions. The close uses published November prices plus a simulated 75% utilization, $0.40 freight and $160,000 fixed cost. Only the market quotes were observed.

| [Operating profit bridge](../results/finance_bridge.csv) | USD, rounded |
| --- | ---: |
| Planned profit | 686,001 |
| Meal price | −306,499 |
| Oil price | +387,892 |
| Bean cost | −154,797 |
| Lower volume | −42,037 |
| Higher unit costs | −37,500 |
| Higher fixed cost | −10,000 |
| Modeled close | 523,060 |

Profit fell $162,942 short of plan, including $73,404 from net commodity prices. Oil strength did not fully offset weaker meal and higher procurement costs. Apply all price differences to planned volume first. Then change volume at the close spread using planned cost rates, including the premium on the revised volume. Apply cost changes at close volume and fixed cost changes last. This assigns price–volume interactions to volume. The bridge reconciles before rounding.

## Stress testing without independent price draws

The [scenario output](../results/finance_risk.csv) uses the latest component forecast for each horizon. From a December planning origin, November is the last available price month. A January target therefore spans two monthly changes. More generally, each block spans h + 1 changes. The simulation samples entire three-commodity terminal/start price ratios from overlapping historical windows. It excludes windows crossing December 2007, January 2021 or January 2025.

For each horizon, sample 2,000 blocks with replacement using NumPy’s generator seeded at 339609 + h. For each commodity, divide the sampled ratios by their sample mean and multiply by its forecast. This keeps relative co-movement within draws and sets the simulated arithmetic mean equal to the forecast by construction. The same draws feed every shock at that horizon. The draws model individual target months and cannot support cumulative cash-flow or multi-month path claims.

| Case | Simulated changes from base |
| --- | --- |
| Squeeze | Beans +8%, meal −4%, oil −8% |
| Supply cut | Lost production 20%, beans +5%, freight $0.45/bu |
| Export drag | Export demand −15%, adverse currency realization −5%, meal demand −3% |
| High costs | $0.12/kWh, $0.975/therm, $0.32 labor and $0.50 freight per bushel, 10% annual inventory rate |

Bean costs scale by one plus the bean shock. Each product's price scales by its own price factor, its own demand factor, (1 + 0.30 × FX change) and (1 + 0.30 × export demand change), multiplied together. Demand shifts are assumed price pass-throughs. Positive FX means more USD realized on exposed sales. The 30% exposure and pass-throughs are hypothetical. Do not apply these shocks twice if local quotes already reflect them.

At one month, the base case produces $668,847 mean modeled profit with losses in 12.85% of draws. The fifth percentile is −$257,174. The average result at or below that percentile is −$524,090. The worst sampled result, −$938,063, is no absolute bound. Under the squeeze, losses occur in 93.35% of draws. Compare these conditional scenarios without assigning a likelihood to the squeeze itself.

The [lookback check](../results/finance_window.csv) finds a fifth percentile of −$414,014 using 2015 onward even though the simulated mean stays fixed. The January 2025 quotation regime alone supplies just 21, 19 and 16 eligible blocks. The model suppresses windows with fewer than 60 blocks, a practical minimum that would still leave only about three observations in a 5% tail. Overlap reduces effective information further. Resampling does not create more historical evidence. Treat these simulated shares as sensitivities. Calibration of the forecast intervals is assessed separately in the backtest.

### Output guide

- [Risk](../results/finance_risk.csv) gives the mean spread, share below zero spread, share below zero operating profit, and monthly profit summaries. The forward reference budget holds November prices and base operations flat at $612,597. This differs from the historical August plan. The below-budget share counts misses against that reference. Expected shortfall to plan averages max(reference − profit, 0) across **all** draws.
- The local replay in `results/finance_historical.csv` applies the same illustrative costs throughout the price record. The app highlights October 2008, August 2012, April 2020 and March 2022 as contrasting examples. The calculations do not explain why prices moved or reconstruct operating costs at the time.
- [Heatmap](../results/finance_heatmap.csv) varies bean and oil prices in 5 percentage point increments through ±20% from the one-month price plan. Meal and operations stay fixed. Each cell gives monthly modeled operating profit.
- Locally generated `results/finance_forecast.csv` and `results/finance_close.csv` store USD/metric ton for raw prices, USD/bu for per-bushel fields and spreads, bushels for volume and USD/month for totals. Missing break-even volume denotes no finite solution.
- The locally generated `results/finance.json` stores the assumptions, scenarios, and sampled prices in bean, meal, oil order. The January, March and June forecasts are scenarios conditional on a December 2026 planning date.

## Rebuild and check

For the full process use [the setup instructions](../README.md). To repeat only the finance work after generating local forecasts, run from this project folder.

```sh
python finance.py
python workbook.py
python -m unittest discover -s tests -p test_finance.py -v
Rscript validation.R
```

The [Excel template](Planning-template.xlsx) holds native formulas, layout, input checks and source hyperlinks. The [build script](../workbook.py) fills quotes, assumptions, dates and preview values. Excel recalculates after edits. The [base R check](../validation.R) independently converts units, reconstructs operating results and reprices the competing production decisions against realized spreads. It verifies the arithmetic conditional on the exported forecasts and actions. It does not refit the models.
