# The Free-Month Experiment: case study code

A pricing A/B test on **synthetic data** for a fictional stock & ETF investing app ("Kumo Invest"):
generator → DuckDB SQL model with quality checks → Python statistics → bilingual page with an
interactive experiment readout (`../pricing-experiment.html`).

No real client, company or employer data is used. Kumo Invest does not exist.

**The test (2–29 March 2026, 50/50 server-side split):**
A = €3 per trade from day one (control). B = the first 30 days after the first deposit are commission-free.

## Run it (Python 3.11+)

```bash
pip install duckdb pandas numpy scipy
python data/generate_data.py   # data/raw/*.csv (seed 11, a few seconds)
python run_pipeline.py          # free_month.duckdb + checks; fails on bad data
python analysis/analysis.py     # outputs/*.csv, results.json, dashboard_data.json
python analysis/build_page.py   # rebuilds ../pricing-experiment.html and dashboard-data.js
```

Page numbers come from `outputs/results.json`; edit `analysis/build_page.py` (text and static charts)
or `dashboard.js` (interactive readout), not the HTML. Styles: `abt.css` on top of `../../tokens.css`.
Do not publish `free_month.duckdb` (rebuildable).

## Raw tables (`data/raw/`)

| Table | Grain | Notes |
|---|---|---|
| users | one row per sign-up | platform, app version, country, channel, self-declared experience, stated deposit plans (`deposit_intent`); `QA…` = internal testers |
| assignments | one row per assignment event | server-side arm (A/B). Source of truth. Has retries and a few reinstalls in both arms |
| exposures | one row per logged welcome-screen view | client-side; Android 4.12 lost most B views (the SRM) |
| events | one row per funnel event | signup, kyc_submitted, kyc_approved, first_deposit (amount, payment method), first_trade |
| trades | user × day | trades, notional, commission, FX fee (EUR) |

`data/_hidden_user_traits.csv` holds the generator's hidden propensity; used only to sanity-check.

**Planted problems:** duplicate assignment rows, QA accounts, users in both arms, duplicate events,
SEPA Instant deposits reported in cents (14–17 Mar), events stamped before sign-up, an SRM in exposures,
and a billing bug that charged some B clients inside their free month. See `sql/03_quality_checks.sql`.

## Definitions and assumptions

- Funded = first deposit within 14 days of sign-up. First trade within 14 days. Active = any trade on days 61–90.
- Revenue = commissions + FX fees in the 90 days after sign-up, winsorised at the 99th percentile for tests.
- Intention-to-treat on server-side assignments; exposures are only used for the SRM check.
- Plan inputs (33% baseline, €40 revenue SD) are assumed to come from February sign-ups.
- Peek-safe ("sequential") boundary: |z| > c / √t with c calibrated by simulation for 28 daily looks at α = 5%.
- Regression adjustment: OLS with HC1 robust errors on pre-treatment covariates (experience, deposit intent,
  platform, channel, country).
