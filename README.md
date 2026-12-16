# James Jean · Projects in use

I build analytical tools and applications that make complex work easier to inspect, explain and use. This gallery connects each project to a concrete problem, an interface or result, and the evidence behind it.

**Research data · Python · R · SQL · Statistical analysis · Product engineering**

[Professional profile](https://github.com/S3R3Bii) · [Publications](https://github.com/S3R3Bii/S3R3Bii/blob/main/PUBLICATIONS.md) · [Interactive portfolio](https://james-jean-data-science.s3r3bii.chatgpt.site)

## Clinical analytics · Choosing charts for review

A team can review one in ten discharge charts. Does a model using 13 inputs find more early returns than a simple count of prior stays? At the same review budget the model found **226 vs. 212** in 13,733 held-out records. The uncertainty interval includes zero. I would test the ranking on later discharges before changing the workflow.

[Interactive comparison](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/readmission-review/index.html) · [Full study](projects/readmission-review/REPORT.md) · [SQL, Python, R and JavaScript](projects/readmission-review)

<a href="projects/readmission-review/REPORT.md"><img src="projects/readmission-review/results/review-yield.png" width="680" alt="Reviewing 1,373 charts from each list finds 212 early returns using prior stays, 219 using visit counts and 226 using the full model."></a>

## Featured study: Doppler geolocation

**From a passing aircraft's sound to constraints on the recording location.** I connected 62 measured harmonic-spacing observations with public flight trajectories and a three-dimensional acoustic propagation model in an independent, AI-assisted study.

The supplied aircraft ranked **1st of 358 refined candidates** by curve RMS under both source models. The two curve-optimal observer estimates were **56.5 m and 79.1 m** from an approximate reference point.

[Explore the visual case study](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/aircraft-doppler/index.html) · [Read the manuscript](https://github.com/S3R3Bii/project-portfolio/blob/main/projects/aircraft-doppler-geolocation/Audio_Location_Public.pdf) · [Open the executed Python notebook](https://github.com/S3R3Bii/project-portfolio/blob/main/projects/aircraft-doppler-geolocation/notebooks/Aircraft_Audio_Geolocation.ipynb) · [Inspect methods and code](https://github.com/S3R3Bii/project-portfolio/blob/main/aircraft-audio-geolocation.md)

**Candidate-match scatterplot**

<a href="https://raw.githubusercontent.com/S3R3Bii/project-portfolio/main/projects/aircraft-doppler-geolocation/figures/score_scatter.png"><img src="https://raw.githubusercontent.com/S3R3Bii/project-portfolio/main/projects/aircraft-doppler-geolocation/figures/score_scatter.png" width="760" alt="Candidate-match scatterplot for 358 ranked aircraft under two source models: curve RMS error versus spectral contrast; a star marks reference aircraft A-27."></a>

Lower curve error and higher spectral contrast are better. The star marks the supplied reference aircraft, ranked first by curve RMS under both source models. Open the figure for full-size detail.

**Search and filtering funnel**

<a href="https://raw.githubusercontent.com/S3R3Bii/project-portfolio/main/projects/aircraft-doppler-geolocation/figures/flow_counts.png"><img src="https://raw.githubusercontent.com/S3R3Bii/project-portfolio/main/projects/aircraft-doppler-geolocation/figures/flow_counts.png" width="760" alt="Search and filtering funnel from 75,222 daily aircraft trajectories through source-time and coverage filters to 358 ranked aircraft per source model; spatial search grids are schematic."></a>

The funnel shows the screening and refinement stages; the spatial grids are schematic, not confidence regions. Open the figure for full-size detail.

*One retrospective event; identity and approximate location were disclosed before analysis but excluded from fitting inputs. This is not blind identification, a unique-location result or a validated accuracy guarantee. The notebook reproduces retained-data figures and synthetic physics checks; the original private audio extraction and full trajectory/environment search are outside its scope.*

## Featured NLP project: Banking Intent Atlas

**Knowing when an NLP router should defer.** An executed Python/SQL workflow compares word TF-IDF with frozen MiniLM embeddings across 77 banking intents, calibrates probabilities and locks a human-review policy before final testing.

The encoder reached **91.7% top-1 accuracy** on 3,080 test queries. Its frozen policy accepted **89.4%** with **3.5% error among accepted suggestions** (95% Wilson interval: 2.9–4.2%). Two of twelve synthetic non-banking probes were also accepted: a visible reason to add a validated domain gate before a supervised pilot.

[Explore the interactive decisions](https://james-jean-data-science.s3r3bii.chatgpt.site/assets/banking-intent-atlas/index.html) · [Read the visual paper](projects/banking-intent-atlas/showcase/Banking_Intent_Atlas.pdf) · [Code, SQL and evidence](projects/banking-intent-atlas/README.md)

[![Held-out coverage and accepted-error tradeoff](projects/banking-intent-atlas/showcase/risk_coverage.webp)](banking-intent-atlas.md)

*Independent, substantially AI-assisted benchmark work. No production adoption, banking automation, cost saving or prior professional NLP tenure is claimed.*

## Grant evaluation and AI adoption

- **Pricing a vaccination incentive.** In a Rajasthan trial, adding an incentive to reliable camps raised completion by 20.8 percentage points. A grant officer can enter a local bid and see the coverage gain needed to justify the extra spending. [Grant analysis and bid calculator](https://github.com/S3R3Bii/immunization-incentive-budget)
- **Comparing AI adoption across survey years.** EU enterprise AI use rose 6.47 points under the published questionnaires. A survey redesign complicates the comparison. This study quantifies the possible change for six comparable technologies and identifies the missing survey tabulation. [Survey analysis and reproducible bounds](https://github.com/S3R3Bii/ai-survey-comparability)

## Parcel loading and fleet planning

**Which trucks should each station run?** On 1,231 later routes, a mixed fleet cost **8.4% less in simulation** than letting each station pick a single vehicle type. For the sampled workload at 17 stations, the model selected **237 vehicles**. That includes 127 step vans with 14-foot bodies, 109 with 20-foot bodies and one Ford Transit. Contractors still handled 220 whole routes and 1,060 parcels from other routes. Raising the assumed full-route price from $310 to $465 increased the fleet to 281 vehicles. Get a local quote before committing to leases.

[Read the eight-page report](https://github.com/S3R3Bii/parcel-load-planner/blob/main/parcel-loading-report.pdf) · [Follow the executed Python notebook](https://github.com/S3R3Bii/parcel-load-planner/blob/main/parcel_loading.ipynb) · [Compare stations](https://github.com/S3R3Bii/parcel-load-planner/blob/main/results/fleet_by_station.csv)

<a href="https://github.com/S3R3Bii/parcel-load-planner"><img src="https://raw.githubusercontent.com/S3R3Bii/parcel-load-planner/main/figures/vehicle-fit.png" width="760" alt="Three proposed vehicle interiors, with shelves flanking a center aisle. The 14-foot and 20-foot step vans fit 1,794 and 5,010 complete manifests respectively out of 6,112."></a>

**Why check shelf dimensions?** On 3,942 of 6,112 historical routes, the measured parcels fit within the 14-foot truck’s total cargo volume but the proposed shelves left at least one box out. Grouping same-stop boxes reduced simulated obstructions by **5.9%** on 674 routes that fit the modeled 20-foot truck. [Try the scanner exercise](https://github.com/S3R3Bii/parcel-load-planner/blob/main/figures/scanner-example.png)

*Independent, AI-assisted analysis of historical Amazon routes. Racks, weights, access rules and prices are hypothetical. Handling time and picking errors need a physical trial.*

## Agricultural Intelligence

**Should a soybean processor run an extra shift?** Across 83 monthly tests, a random forest made smaller three-month forecast errors than carrying forward the last processing spread. Its production decisions still gave up **$25,585 more contribution per month** in simulation. The uncertainty interval includes zero. I would check local bids and run a simple averaging rule alongside the benchmark before relying on the model.

[Explore the project and 14 figures](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/) · [Open the planning desk](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/app/index.html) · [Read the paper](https://james-jean-data-science.s3r3bii.chatgpt.site/agricultural-intelligence/report.pdf) · [Inspect the code and reproduce the results](projects/agricultural-intelligence/)

## Research directed at demanding data roles

The [50-study research register](research-program/README.md) connects specific business questions to public data and measurable tests. The [skills map](research-program/SKILLS_AND_SEQUENCE.md) emphasizes SQL, data validation, temporal evaluation, model tuning, kinematics and decision communication. All fifty scoped studies have public independent manuscripts, with results, reproducible evidence and limits stated in each repository. Every model-selection claim requires retained optimization and independent metric evidence. The [research manuscripts](research-program/RESEARCH_PAPERS.md) explain the released studies and link their checked source editions.


## Start here

| Project | What to look for |
|---|---|
| [Complaint capacity forecasting](https://github.com/S3R3Bii/complaint-capacity-forecasting) | SQL lineage, 15-candidate model comparison, temporal validation and decision uncertainty |
| [Acceleration reconstruction across roads](https://github.com/S3R3Bii/brake-signal-transfer) | 246,144 source rows, 18-candidate search, held-out-road MSE and the tradeoff between error and missed braking frames |
| [Funding-alert burden](https://github.com/S3R3Bii/funding-alert-burden) | Exact SQL rate joins, 18 monitoring configurations, a protected later period and independent case-level detection checks |
| [Maintenance inspection capture](https://github.com/S3R3Bii/maintenance-warning-horizons) | Fifteen retained model trials, engine-held-out calibration, inspection-budget decisions and preserved numerical corrections |
| [Auction-demand transfer](https://github.com/S3R3Bii/auction-demand-transfer) | Every feature independently reconstructed in SQL, fourteen retained candidate losses and calendar-quarter uncertainty |
| [Decision-changing pipeline faults](https://github.com/S3R3Bii/decision-changing-pipeline-faults) | Exact public aggregate fixture, fourteen monitor settings, independent SQL/decision arithmetic and an explicit review-budget failure |
| [Tuning-budget transfer](https://github.com/S3R3Bii/tuning-budget-transfer) | Whole-group splits, all 1,200 trial losses, an extra validation audit and independent checks of 1.56 million validation predictions |
| [Prior-shift calibration](https://github.com/S3R3Bii/prior-shift-recalibration) | Convex optimization certificates, all 340 fits and 10,000 group draws, plus probability-versus-decision tradeoffs |
| [Sensor-loss abstention](https://github.com/S3R3Bii/sensor-loss-abstention) | Participant-held evaluation, complete threshold/model trials, independent Newton convergence checks and a quantified confident-error failure |
| [Demand explanation stability](https://github.com/S3R3Bii/demand-explanation-stability) | Protected-year prediction error, 24 retained settings, 56 convex fitting certificates and a weather-driver headline that changes in 7 of 12 boosted refits |
| [Cross-language forecast transfer](https://github.com/S3R3Bii/cross-language-attention) | 645 independently certified fits, protected-year losses and a Japanese held-topic reversal despite three of four page wins; all conditional intervals retained |
| [Manufacturing energy price-basis sensitivity](https://github.com/S3R3Bii/manufacturing-energy-exposure) | 82 of 608 industry trend signs change with the output denominator, while every 2023 top-five industry set stays the same; four countries, full exclusions and independent accounting checks |
| [Storm-damage ranking sensitivity](https://github.com/S3R3Bii/storm-damage-ranking) | Six fixed reporting/tail scenarios change Illinois from rank 2 to 6; full episode/event resampling, original-to-subset verification and all conditional limits retained |
| [Recall counting granularity](https://github.com/S3R3Bii/recall-count-granularity) | Matched product/event calibration changes 41-versus-one flagged months to one each, while selecting different months; lossless records, frozen evaluation and full sensitivity accounting |
| [State fatality denominator sensitivity](https://github.com/S3R3Bii/road-safety-denominators) | 222 of 1,275 state-pair orders reverse under population versus vehicle miles; exact source cells, full precision ranges and an enhanced-report exact-count comparator retained |
| [Closure-time summaries with unfinished requests](https://github.com/S3R3Bii/closure-time-censoring) | Eight primary held panels: 0.033-day restricted-mean MAE versus 1.689 for capped completed cases; complete endpoint/cutoff/horizon grid and observation bounds retained |
| [Monthly means and reported temperature extremes](https://github.com/S3R3Bii/weather-aggregation-extremes) | Monthly means hide 53.9% of reported 30 C exceedance slots; all three thresholds, missing-slot bounds, complete confusion counts and shared-year resampling retained |
| [Freight entry-state substitution](https://github.com/S3R3Bii/freight-substitution-stress) | All 512 hypothetical freight allocations carry exact flow/cut certificates; complete 16-case held primary table and declared capacity/support sensitivities |
| [Airport pickup capacity](https://github.com/S3R3Bii/airport-pickup-capacity) | Frozen quantile policies, all declared capacity/cost scenarios and retained holiday failures under an explicit retrospective availability assumption |
| [Transit reporting gaps](https://github.com/S3R3Bii/transit-reporting-missingness) | Complete synthetic reporting-gap comparisons with explicit unit/volume coverage and independently checked component-cap failures |
| [Station count transfer](https://github.com/S3R3Bii/station-geography-transfer) | Complete cold-start model-bundle comparison with all held groups, worse cases and fixed coordinate sensitivities independently checked |
| [Cancellation-aware reliability](https://github.com/S3R3Bii/cancellation-aware-reliability) | Complete fixed denominator and airport-mix comparisons with original source blanks, explicit cohort coverage and independently checked synthetic conversions |
| [Establishment growth signals](https://github.com/S3R3Bii/establishment-growth-signals) | Fixed past-input pooling comparison with all held-sector/local failures, explicit unavailable components and independently checked denominators |
| [Paper trail recommendation engine](https://github.com/S3R3Bii/research-paper-recommender) | Working explainable UI/CLI/API and implementation exercise, with independently checked citation-proxy results and an explicit held baseline tie |
| [Choose buildings for an energy review](https://github.com/S3R3Bii/building-energy-review) | Twenty review slots yield only two shared buildings across peer and consumption objectives; local CSV scorer and full missing-follow-up accounting |
| [Know where inspection labels are missing](https://github.com/S3R3Bii/inspection-label-coverage) | Only 13,613 of 183,500 current sources have recorded pass/fail stack-test results in the fixed window; coverage audit prevents absent records becoming passing labels |
| [Evaluate GDP forecasts with the data available then](https://github.com/S3R3Bii/gdp-vintage-forecast-audit) | Historical GDP snapshots separate input hindsight from target revisions; the development-selected rule loses to a simple mean on held quarters |
| [Budget a buffer for day-ahead wind shortfalls](https://github.com/S3R3Bii/wind-shortfall-buffer) | Wind shortfall buffers improve a stated hypothetical loss, while lower penalties reverse the decision and point-forecast bias correction can worsen accuracy |
| [Check a modeled retrofit choice against another weather case](https://github.com/S3R3Bii/retrofit-weather-choice) | A list of modeled choices to review: 17 of 112 held IDs change their unique top retrofit across two supplied cases; costs and field validation remain necessary |
| [Check a solar-resource shortlist](https://github.com/S3R3Bii/solar-resource-shortlist) | A solar-resource review showing stable western choices, weaker eastern transfer and shortlist changes under explicitly artificial daily gaps |
| [Keep cotton quality in price alerts](https://github.com/S3R3Bii/cotton-grade-price-alerts) | A runnable cotton quote comparison showing how an added grade creates false price alerts, with explicit unknown-identity handling |
| [Compare employment on a consistent population base](https://github.com/S3R3Bii/japan-employment-vintages) | Shows how mixing employment dataset versions can reverse a growth signal, with an offline guard and explicit rounding ambiguity |
| [Check the denominator before claiming coverage gains](https://github.com/S3R3Bii/broadband-map-denominators) | Checks whether broadband coverage gains reflect changing denominators, with exact accounting, preserved infeasible cases and an offline exercise |
| [Test false rejections before using an ECG quality gate](https://github.com/S3R3Bii/ecg-quality-gate-transfer) | Shows why ECG noise detection can fail a clean-signal rejection budget, with complete negative results and a runnable offline guard exercise |
| [A better cadence score can still leave the review queue empty](https://github.com/S3R3Bii/release-cadence-review) | Shows why lower retrospective probability error can still miss every gap at a fixed dependency-review threshold, with complete negative policy results and an offline exercise |
| [Check the evidence before reporting a research-data link as broken](https://github.com/S3R3Bii/research-data-link-triage) | An offline maintenance exercise that preserves uncertain DOI responses, with a transparent no-reduction comparison and exact observation times |
| [A traffic filter changes counts without changing these alerts](https://github.com/S3R3Bii/download-spike-context) | Shows how to check native and filtered download counters before interpreting a spike, preserving a zero-change result and both teaching directions |
| [Check a simple baseline before refitting a cache forecast](https://github.com/S3R3Bii/cache-change-forecast-audit) | Tests a cache-change forecast against a simple baseline, with recorded requests, an MAE baseline win and the opposing MSE result |
| [Keep flight replay timing accurate when reducing trajectory storage](https://github.com/S3R3Bii/flight-compression-query-audit) | Tests whether a smaller trajectory still answers route and timing queries correctly; preserves the measured failures and the keep-original recommendation |
| [Test what a second river gauge adds before changing monitoring](https://github.com/S3R3Bii/gauge-information-budget) | Tests one extra river-gauge feed against local history, with a log-error gain, a physical-unit reversal and transparent source redesign |
| [Read reported heat-rate change before making efficiency claims](https://github.com/S3R3Bii/heat-rate-composition) | Separates reported fuel/output change into within, mix and cohort terms, with transparent ambiguous-plant quarantine and complete influence evidence |
| [Check forecast publication deadlines before scoring scheduling errors](https://github.com/S3R3Bii/load-forecast-deadline-audit) | Shows how later forecast files change the reported error while missing the decision deadline,with complete timing evidence and a local guard |
| [Audit recall notification dates before building a remedy-time model](https://github.com/S3R3Bii/recall-date-role-audit) | Finds a 23-day source discrepancy and preserves planned, generic and unresolved recall events before they become model labels |
| [Check disaster snapshots before publishing county comparisons](https://github.com/S3R3Bii/disaster-snapshot-audit) | Shows why refresh dates cannot recover historical funding and flags 22 mixed county/Statewide source groups before geographic comparison |
| [Contract action counts and net obligations](https://github.com/S3R3Bii/contract-action-accounting) | Shows how count and dollar queues differ: three of five cases overlap, with zero-dollar actions and signed adjustments retained |
| [Arrival-delay labels at the minute boundary](https://github.com/S3R3Bii/arrival-label-boundaries) | Shows 275 changed labels on unchanged flights and keeps cancellation/diversion denominators visible |
| [Reported injury rates depend on exposure](https://github.com/S3R3Bii/injury-rate-denominators) | Five records carry 92.53% of reported hours: a concrete reason to audit denominators before smoothing |
| [Financial facts need their full context](https://github.com/S3R3Bii/financial-fact-contexts) | Shows how a short financial key collapses 247 facts into 27 groups by mixing durations and segment context |
| [Fiscal labels do not guarantee a better revenue forecast](https://github.com/S3R3Bii/revenue-reporting-calendars) | Tests fiscal versus calendar growth pooling on 13 protected forecasts; the small aggregate ordering changes across company/year checks |
| [Return a range when supplier data are incomplete](https://github.com/S3R3Bii/wheat-supplier-stress) | Returns conditional replacement ranges; 41 of 456 positive-loss configurations need outside-capacity evidence before a full-replacement claim |
| [PikiVu](pikivu.md) | A compact recording interface and validated edit/export workflow |
| [Model Evidence](model-evidence.md) | Statistical diagnostics presented as readable reports |
| [Open Research Commons](open-research-commons.md) | Shared human/agent workflow with independent release checks |
| [PostgreSQL Data Integrity](postgresql-data-integrity.md) | Executed SQL, rollback tests and Python reconciliation |
| [Mathematical Portfolio Study](mathematical-portfolio-study.md) | A real negative result that changes the recommended method |

## See the work

<table><tr><td width="50%"><a href="mimic-the-living-card-game.md"><img src="images/mimic-gameplay.png" alt="Actual MIMIC gameplay interface"></a><br><b>MIMIC — game engineering</b></td><td width="50%"><a href="pdac-genomics-evidence.md"><img src="images/pdac-genomics-evidence.jpg" alt="PDAC evidence atlas interface"></a><br><b>PDAC — an evidence-first research interface</b></td></tr><tr><td><a href="snowflake-finance-analytics.md"><img src="images/snowflake-finance-analytics.jpg" alt="Synthetic finance variance dashboard"></a><br><b>Finance analytics — synthetic decision case</b></td><td><a href="model-evidence.md"><img src="images/model-evidence-synthetic-report.png" alt="Model Evidence synthetic diagnostic report"></a><br><b>Model Evidence — readable statistical checks</b></td></tr></table>

## Product engineering

| Project | Demonstrated work |
|---|---|
| [PikiVu](pikivu.md) | A Windows recording and editing application that preserves original media while turning captured sessions into reviewable exports. |
| [JeanAcres Owner Reporting](jeanacres-owner-reporting.md) | Built an owner-reporting application that assembles operational summaries from normalized sales and stock inputs. The example report was generated by the application using an explicitly synthetic test fixture. |
| [MIMIC — The Living Card Game](mimic-the-living-card-game.md) | Built a deterministic TypeScript card-game system with 306 governed cards, legal-action enumeration, shared action reduction and replay state hashes. The Vite interface and Electron package use the same runtime. |
| [THE MANY](the-many.md) | Built a deterministic asymmetric survival game with React/Vite presentation and a Fastify authority, separating authoritative state from player projections. |
| [Patient Data Tracking Dashboard](patient-data-tracking-dashboard.md) | Created a Streamlit recording-inventory interface to summarize gait and pull-table processing status. The demonstration uses synthetic records. |
| [WiFi Signal Lab](wifi-signal-lab.md) | Explored read-only WLAN signal strength, channel and link-rate collection on a Windows PC. |
| [HUD234](hud234.md) | A compact Windows overlay showing task completion, blockers and requested user actions. A local collector reads specific task receipts and file updates. |
| [Agent Aegis](agent-aegis.md) | A browser application for organizing marketing-review workflows, audit events and evidence packets. |
| [Current Snapshot Finance Dashboard](current-snapshot-finance-dashboard.md) | A personal-finance interface that brings accounts, spending, cash flow and financial goals into one navigable view. |
| [Data Science Video Studio](data-science-video-studio.md) | A local prototype for turning analytical material into structured teaching-video previews. |
| [Data Science Portfolio Website](data-science-portfolio-website.md) | A frontend that makes research and product work browsable through concise explanations, visuals and supporting evidence. |
| [Cluey Product Briefing](cluey-product-briefing.md) | A structured product-briefing package that organizes a proposed assistant workflow and its intended use. |

## Research and data tools

| Project | Demonstrated work |
|---|---|
| [Model Evidence](model-evidence.md) | A Python and R toolkit that turns supported fitted-model checks into readable diagnostic reports and traceable result tables. |
| [Open Research Commons](open-research-commons.md) | A shared research record for people and agents: define a question, attach evidence, run a supported analysis, inspect independent checks and publish a frozen result. |
| [Battery-to-Aircraft Feasibility](battery-to-aircraft-feasibility.md) | Built ingestion and feasibility-analysis workflows for cell measurements and aircraft mission constraints. A historical quality report records 21 partial time-series parses and a failed voltage-range check. |
| [Kalshi Weather Evidence and Paper Models](kalshi-weather-evidence-and-paper-models.md) | Built coherent weather-threshold probability and settlement-evidence workflows, with chronological paper-ledger checks and freshness-based abstention. |
| [International Migration Visualization](international-migration-visualization.md) | Combined ACS, UN DESA, DEMIG and World Bank material while keeping migration stocks, flows and their definitions distinct. |
| [Data Science Decision Reference](data-science-decision-reference.md) | Created a 38-page decision guide connecting analytical questions to methods, evidence requirements and delivery checks. The atlas presents 22 routes, 137 decision nodes and 274 yes/no branches. |
| [Snowflake Finance Analytics](snowflake-finance-analytics.md) | Turn a reconciled ledger into a focused variance review, with the evidence available for inspection. |
| [Mathematical Portfolio Study](mathematical-portfolio-study.md) | Separate numerical accuracy, identification and predictive adequacy before choosing a remedy. |
| [PDAC Genomics Evidence](pdac-genomics-evidence.md) | Make evidence attrition, coverage and comparator sensitivity explicit before advancing a biological claim. |
| [Optimizer Budget and Measurement Study](optimizer-budget-and-measurement-study.md) | Four controlled experiments compare how to spend a limited optimization budget, including 100, 500 and 1,000 variables. |
| [PostgreSQL Data Integrity](postgresql-data-integrity.md) | Transactional batch loading, analytical SQL and independent reconciliation using a fictional research-data fixture. |
| [Universal EDA Pipeline](universal-eda-pipeline.md) | Reusable Python helpers for inspecting missingness, duplicates, distributions and early modeling assumptions. |
| [Agent Evaluation Workbench](agent-evaluation-workbench.md) | A local workbench for comparing agent outputs against explicit task evidence and keeping failed checks visible. |
| [Certified Analysis Decision Revision](certified-analysis-decision-revision.md) | Research on checking whether locked analytical decisions change after bounded updates to their supporting evidence. |
| [Market Data Observatory](market-data-observatory.md) | A research pipeline for monitoring public financial data, source freshness and paper-only analytical results. |
| [Video Visualization Toolkit](video-visualization-toolkit.md) | Reusable visual-production work supporting data explanations and video-based presentation. |
| [Pokemon TCG Strategy Research](pokemon-tcg-strategy-research.md) | Independent work on game-state representation, simulation and strategy analysis. |

## Public-data analysis

| Project | Demonstrated work |
|---|---|
| [Daily Data Stories: Global Clean Electricity](daily-data-stories-global-clean-electricity.md) | Analyzed Ember annual global electricity-generation history from 2000 through 2025, comparing fossil and clean generation. |
| [Daily Data Stories: Digital Divide](daily-data-stories-digital-divide.md) | Compared ITU internet-use estimates by income group. |
| [Daily Data Stories: Safe Water Gap](daily-data-stories-safe-water-gap.md) | Compared rural and urban safely managed drinking-water estimates. |
| [Daily Data Stories: Temperature Record](daily-data-stories-temperature-record.md) | Analyzed NASA GISTEMP annual temperature anomalies over 146 complete years, preserving published ties and comparing the recent decade with the historical distribution. |
| [Daily Data Stories: GDP and Longevity](daily-data-stories-gdp-and-longevity.md) | Compared PPP GDP per person with life expectancy across 195 economies in 2024 using a descriptive log-linear fit and an illustrative Sri Lanka–South Africa comparison. |
| [Daily Data Stories: World Population Projections](daily-data-stories-world-population-projections.md) | Explained the UN World Population Prospects 2024 median projection and its 80% and 95% prediction intervals, distinguishing historical estimates from model-based projections. |
| [Daily Data Stories: Growth Across Incomes](daily-data-stories-growth-across-incomes.md) | Compared Brazil’s 2019 and 2024 income distributions using the March 2026 World Bank PIP release. Compound growth of group means was 4.8% per year for the lower 40% and 0.7% for the upper 10%. |
| [Daily Data Stories: Food Price Forecast Test](daily-data-stories-food-price-forecast-test.md) | Tested retrospective one-step food-price forecasts against simple baselines. |
| [Daily Data Stories: Child Survival](daily-data-stories-child-survival.md) | Compared 1990 and 2024 under-five mortality point estimates for 196 matched economies. Estimates were lower in 194, while distribution summaries retained equal economy weights. |
| [Daily Data Stories: R Demographic Trajectories](daily-data-stories-r-demographic-trajectories.md) | Used an executed R workflow to compare selected demographic trajectories. |
| [Daily Data Stories: Minimum Wage and Jobs](daily-data-stories-minimum-wage-and-jobs.md) | Reproduced a historical border-county restaurant-employment analysis and checked prediction baselines. |

## Creative and scholarly work

| Project | Demonstrated work |
|---|---|
| [A Vessel for a Soul](a-vessel-for-a-soul.md) | A book-length inquiry into consciousness, physical organization and moral responsibility, with computational reader companions. |

## About the evidence

Screenshots are actual interface captures or generated analytical outputs, not invented product mockups. Synthetic examples and historical snapshots are labeled on their project pages. Independent projects include AI-assisted development; professional research contributions are documented separately in the publications list.

This repository is a public showcase. Proprietary product code, client and patient data, private recordings, financial information, credentials, job-search records and school assignments are not included. Selected safe source projects are linked separately.

© James N. Jean IV. Product images and original prose are provided for portfolio review. Linked projects and third-party data retain their own licenses.

## Aircraft audio and geolocation

[Aircraft Doppler case study](aircraft-audio-geolocation.md): signal extraction, public flight-path comparison, terrain/weather modeling and sensitivity analysis. The capture-time analysis ranks the supplied aircraft first of 358 by curve RMS under both source models, with inferred points 56.5 m and 79.1 m from the approximate reference. Includes a visual technical manuscript, direct competing-fit comparison and one executed Python notebook with embedded public inputs. This is a post-disclosure retrospective analysis, not a blind experiment or a unique-location claim.

