# Which subscribers return?

**62.6% were active in month three** among synthetic accounts with a complete three-month window. Including recent signups in that denominator would understate retention.

![Monthly retention among mature cohorts](retention.svg)

## Run locally

Run `python -m pip install -r requirements.txt` then `python run.py` in this directory. DuckDB runs in memory. The seeded generator creates signup events, monthly activity and delivery replays.

[SQL](retention.sql) → [cohort detail](cohorts.csv) → [KPI summary](kpi.csv)

- Deduplicate events with ROW_NUMBER. Count distinct account-months after signup. An account may return after a lapse.
- Build each eligible denominator from signups, including accounts without activity. Exclude unclosed windows before the left join. Sum counts across cohorts before division.
- Validate source keys, signup uniqueness, timing, window maturity and counts. Inject a conflicting signup, confirm rejection and roll back. Reconcile each KPI with a separate Python set calculation.

The three windows cover different cohort mixes. Inspect cohort rows before interpreting a change over time.
