-- 01_staging.sql: load raw CSVs, clean them, build the client-month fact table.
-- Every exclusion or fix here is counted in 02_quality_checks.sql.

CREATE OR REPLACE TABLE raw_clients      AS SELECT * FROM read_csv_auto('data/raw/clients.csv');
CREATE OR REPLACE TABLE raw_activity     AS SELECT * FROM read_csv_auto('data/raw/trading_activity.csv');
CREATE OR REPLACE TABLE raw_transactions AS SELECT * FROM read_csv_auto('data/raw/transactions.csv');
CREATE OR REPLACE TABLE raw_spend        AS SELECT * FROM read_csv_auto('data/raw/marketing_spend.csv');
CREATE OR REPLACE TABLE raw_calls        AS SELECT * FROM read_csv_auto('data/raw/retention_calls.csv');

-- Clients: drop internal test accounts, label missing countries.
CREATE OR REPLACE TABLE stg_clients AS
SELECT client_id,
       registration_date,
       date_trunc('month', registration_date)::DATE           AS reg_month,
       acquisition_channel,
       coalesce(country, 'Unknown')                           AS country,
       age_band, experience, platform, kyc_status,
       kyc_approved_date, first_deposit_date, first_trade_date,
       date_trunc('month', first_deposit_date)::DATE          AS funded_month,
       date_trunc('month', first_trade_date)::DATE            AS first_trade_month
FROM raw_clients
WHERE client_id NOT LIKE 'TEST%';

-- Trading activity (one row per client, month, asset class):
-- remove exact duplicate rows, test accounts, non-positive trade counts,
-- revenue keyed in cents (revenue above 5% of notional is impossible here), and rows dated before the client's first trade.
CREATE OR REPLACE TABLE stg_activity AS
WITH dedup AS (SELECT DISTINCT * FROM raw_activity)
SELECT a.client_id,
       strptime(a.month, '%Y-%m')::DATE                       AS month,
       a.asset_class, a.trades, a.notional_eur,
       CASE WHEN a.spread_revenue_eur / a.notional_eur > 0.05 THEN a.spread_revenue_eur / 100
            ELSE a.spread_revenue_eur END                     AS spread_revenue_eur,
       a.spread_revenue_eur / a.notional_eur > 0.05            AS fixed_cents,
       a.financing_revenue_eur, a.client_pnl_eur, a.last_trade_date
FROM dedup a
JOIN stg_clients c USING (client_id)
WHERE a.trades > 0
  AND a.last_trade_date >= c.first_trade_date;

-- Deposits and withdrawals in EUR. GBP converted at a fixed 1.17 (assumption);
-- withdrawals keyed with a negative sign are made positive.
CREATE OR REPLACE TABLE stg_transactions AS
SELECT t.txn_id, t.client_id, t.txn_date,
       date_trunc('month', t.txn_date)::DATE                  AS month,
       t.txn_type,
       abs(t.amount) * CASE WHEN t.currency = 'GBP' THEN 1.17 ELSE 1 END AS amount_eur,
       t.amount < 0                                           AS fixed_sign
FROM raw_transactions t
JOIN stg_clients c USING (client_id);

CREATE OR REPLACE TABLE stg_spend AS
SELECT DISTINCT strptime(month, '%Y-%m')::DATE AS month, channel, spend_eur FROM raw_spend;

-- Fact: one row per client and active month.
CREATE OR REPLACE TABLE fct_client_month AS
SELECT client_id, month,
       sum(trades)                                            AS trades,
       sum(notional_eur)                                      AS notional_eur,
       sum(spread_revenue_eur + financing_revenue_eur)        AS net_revenue_eur,
       sum(client_pnl_eur)                                    AS client_pnl_eur,
       count(DISTINCT asset_class)                            AS asset_classes,
       max(last_trade_date)                                   AS last_trade_date
FROM stg_activity
GROUP BY ALL;

-- Money in and out per client and month.
CREATE OR REPLACE TABLE fct_money_month AS
SELECT client_id, month,
       sum(CASE WHEN txn_type = 'deposit' THEN amount_eur ELSE 0 END)    AS deposits_eur,
       sum(CASE WHEN txn_type = 'withdrawal' THEN amount_eur ELSE 0 END) AS withdrawals_eur
FROM stg_transactions
GROUP BY ALL;
