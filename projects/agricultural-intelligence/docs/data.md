# What was knowable at the planning meeting?

A December 15, 2026 decision uses the November observation. The source workbook is dated December 2. This cutoff can be checked for the final forecast. Earlier planning meetings are reconstructed from one December file. Old quotes may have changed after the fact. The exercise tests forecasting on revised history under a release-delay assumption. An actual approval system needs time-stamped first releases and a record of later corrections.

## Source register

The World Bank, **Commodity Price Data (The Pink Sheet)**, Prospects Group. [Monthly workbook](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx) · [December release](https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Pink-Sheet-December-2026.pdf) · [version, UTC receipt and SHA-256 hashes](../data/manifest.json). Public download without credentials. The workbook supplies every observed series. Other references in the [industry review](industry.md) inform interpretation and scenario design.

[World Bank dataset terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets) specify a default CC BY 4.0 framework with additional conditions and exceptions, including third-party material. The workbook credits S&P Global, Bloomberg, Oil World, USDA and the World Bank among soybean sources. Gas credits include Bloomberg, Thomson Reuters Datastream and The Wall Street Journal. The public files contain aggregate results and code. The [local build](../README.md) retrieves the workbook from the provider and derives the monthly panel, full dashboard and detailed exports on your machine. Check applicable terms before sharing those outputs. No provider has approved this analysis.

The manifest records the study download. Each successful HTTP response adds a separate UTC receipt under `.local/downloads.jsonl`. The rebuild requires both the released workbook hash and the transformed panel hash to match. If the provider replaces the file, the historical analysis remains auditable from the published tables, but reproducing the fits requires the matching release. A newer vintage calls for a separately documented rerun.

## Monthly panel

The local panel in `data/prices.csv` selects January 1999 through November 2026, when the meal specification is approximately 48% protein. One record per month. All prices are nominal USD. A field labeled **actual** in a backtest means the arithmetic proxy at the target month. All plant accounts and volumes are illustrative.

| Field | Physical meaning | Source in Monthly Prices |
|---|---|---|
| month | Calendar month YYYY-MM | A, reformatted |
| beans | Soybeans, USD per metric ton | Y |
| meal | Soybean meal, USD per metric ton | AA |
| oil | Crude soybean oil, USD per metric ton | Z |
| gas | Henry Hub spot price, Louisiana, USD per million Btu | H |
| crude | Equal-weight Brent, Dubai and West Texas Intermediate, USD per barrel | B |
| spread | USD per bushel, 0.00045359237 × (44 × meal + 11 × oil − 60 × beans) | Calculated in [DuckDB](../transform.sql) |

A metric ton is 1,000 kilograms. The factor converts pounds to metric tons. Crude oil and soybean oil are distinct inputs. Gas and crude are market indicators. They never automatically set plant utility or freight rates.

## Changing delivery terms

The workbook's **Description** sheet defines the series. CIF includes cost, insurance and freight to destination. FOB identifies a loading location. Ex works places the product at the seller's premises. These prices cannot be exchanged one for one.

| Months | Beans | Meal | Soybean oil |
|---|---|---|---|
| 1999–Nov 2007 | US origin, nearest forward | Brazilian pellets, CIF Rotterdam | Dutch crude degummed, FOB northwest Europe |
| Dec 2007–2020 | US, CIF Rotterdam, ambiguous label below | Same as preceding row | Same as preceding row |
| 2021–24 | US Gulf No. 2 yellow, CIF Rotterdam | Brazilian pellets, CIF Rotterdam | Dutch crude degummed, ex works |
| 2025 onward | US FOB Gulf | US meal, weekly average FOB Rotterdam | US crude degummed, FOB Gulf |

The December 2007–2020 soybean description contains the word “meal.” We preserve the series headed Soybeans and record this unresolved metadata inconsistency. The labels Europe, Transition and Gulf in [regime results](../results/regime.csv) denote target periods through 2020, 2021–24 and 2025 onward. Gulf still includes European meal. [Sensitivity tests](../results/sensitivity.csv) shorten training history, shift the realized post-2024 margin by ±$0.50/bu while keeping forecasts unchanged, and retest with another month's information delay. These shifts are illustrative local price gaps. They do not estimate a location-specific adjustment.

## Audit and corrections

- [Ingestion](../ingest.py) checks source bytes, release date, names, units, complete calendar, uniqueness, positive prices, derived arithmetic and the processed file hash. The matching 335 rows contain no gaps or duplicates. No missing quote is filled. A changed upstream file stops the refresh before replacing the panel. Download attempts with a response are recorded locally after HTTP success.
- The local exception register in `results/outliers.csv` identifies 17 large log changes at least four scaled median absolute deviations from their series median. October 2008 has simultaneous bean, oil and petroleum declines. The February–March 2021 gas jump reverses. Both patterns appear in the workbook. A large move alone cannot establish a transcription error. Keep all flagged values and expose the tails to testing.
- The **Mismatch Details** sheet gives two July 2026 sets. The sensitivity code checks that the primary values match the sheet’s Current Display column, then reruns with the corresponding Uploaded Display cells. Neither set is a verified first release. Replacing all three and rebuilding the affected forest fits raises one-month MAE from $0.734 to $0.737/bu. Mean decision regret stays at $34,934 after rounding.
- For an update, archive the dated file, reconcile revisions and units, append a signed-off manifest and rerun development separately from future evaluation. Log the observed publication timestamp before a quote can enter live inputs. Never silently advance this frozen exercise.

See the [model output dictionary](model-card.md) and [plant output guide](finance.md) for keys, forecast horizons, units and the boundary between measurements and simulation.
