# Client Growth & Retention: case study code

Trading-client analytics on **synthetic data** for a fictional online CFD broker ("Northbridge Markets"):
generator → DuckDB SQL model with quality checks → Python analysis and dormancy model → bilingual page
with an interactive dashboard (`../trading-client-growth.html`).

No real client, broker or employer data is used. Northbridge Markets does not exist.

## Run it (Python 3.11+)

```bash
pip install duckdb pandas numpy scikit-learn
python data/generate_data.py   # data/raw/*.csv (seed 7, ~10 s)
python run_pipeline.py          # trading_clients.duckdb + checks; fails on bad data
python analysis/analysis.py     # outputs/*.csv, results.json, dashboard_data.json
python analysis/build_page.py   # rebuilds ../trading-client-growth.html and dashboard-data.js
```

Page numbers come from `outputs/results.json`; edit `analysis/build_page.py` (static text and charts)
or `dashboard.js` (interactive dashboard), not the HTML. Styles: `tcg.css` on top of `../../tokens.css`.
Do not publish `trading_clients.duckdb` (rebuildable, large).

## Raw tables (`data/raw/`)

| Table | Grain | Notes |
|---|---|---|
| clients | one row per registration | channel, country, age band, experience, platform, KYC, first deposit / first trade dates; `TEST…` = internal test accounts |
| trading_activity | client × month × asset class | trades, notional, spread & financing revenue, client P&L, last trade date |
| transactions | one row per deposit / withdrawal | EUR, or GBP for UK clients |
| marketing_spend | month × channel | EUR |
| retention_calls | one row per pilot flag | random group (call / control), call outcome |
| market_volatility | month | synthetic index that drives trading |

`data/_hidden_client_types.csv` holds the generator's hidden client types; used only to sanity-check the model.

**Planted problems:** duplicate activity rows, test accounts, zero/negative trade counts, revenue keyed in cents,
activity dated before first trade, negative withdrawals, duplicated spend rows, missing countries. See `sql/02_quality_checks.sql`.

## Definitions and assumptions

- Net revenue = spread + overnight financing, before cost to serve and hedging (assumption).
- Active = ≥1 trade in the month. Dormant = no trade in the 3 months after a snapshot.
- Cost per funded client = channel spend ÷ first deposits in the same period (spend not tracked by country).
- Payback = months until cumulative revenue per funded client (2023 cohorts) exceeds cost per funded client.
- GBP → EUR at a fixed 1.17 (assumption).
- Dormancy model: logistic regression on six quarter-end snapshots (Dec 2023 – Mar 2025), tested out of time on Sep 2025.
  Gradient boosting is fitted for comparison; the simpler model is kept unless boosting wins by > 0.01 AUC.
- Retention-call pilot: monthly flags Mar–Aug 2025 (trading < 50% of recent average), 50/50 random split; outcome = any trade in the next 2 months.
