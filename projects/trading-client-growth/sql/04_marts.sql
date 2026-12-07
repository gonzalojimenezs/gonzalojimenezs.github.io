-- 04_marts.sql: small aggregate tables behind the dashboard. Each one is additive
-- across channel and country (every client has exactly one of each), so the
-- dashboard can filter and re-sum them in the browser.

-- Acquisition funnel by registration month.
CREATE OR REPLACE TABLE mart_funnel AS
SELECT reg_month AS month, acquisition_channel AS channel, country,
       count(*)                                        AS registrations,
       count(kyc_approved_date)                        AS kyc_approved,
       count(first_deposit_date)                       AS funded,
       count(first_trade_date)                         AS first_trade
FROM stg_clients GROUP BY ALL;

-- Activity, revenue and money flows by calendar month.
CREATE OR REPLACE TABLE mart_activity AS
WITH new_funded AS (SELECT funded_month AS month, acquisition_channel AS channel, country, count(*) AS new_funded
                    FROM stg_clients WHERE funded_month IS NOT NULL GROUP BY ALL),
act AS (SELECT f.month, c.acquisition_channel AS channel, c.country,
               count(*) AS active_clients, sum(f.trades) AS trades, sum(f.net_revenue_eur) AS net_revenue_eur
        FROM fct_client_month f JOIN stg_clients c USING (client_id) GROUP BY ALL),
mon AS (SELECT m.month, c.acquisition_channel AS channel, c.country,
               sum(deposits_eur) AS deposits_eur, sum(withdrawals_eur) AS withdrawals_eur
        FROM fct_money_month m JOIN stg_clients c USING (client_id) GROUP BY ALL)
SELECT * FROM act
FULL JOIN new_funded USING (month, channel, country)
FULL JOIN mon USING (month, channel, country);

CREATE OR REPLACE TABLE mart_asset_revenue AS
SELECT a.month, c.acquisition_channel AS channel, c.country, a.asset_class,
       sum(a.spread_revenue_eur + a.financing_revenue_eur) AS net_revenue_eur
FROM stg_activity a JOIN stg_clients c USING (client_id) GROUP BY ALL;

-- Retention by first-trade quarter: clients active k months after their first trade month.
CREATE OR REPLACE TABLE mart_cohorts AS
SELECT date_trunc('quarter', c.first_trade_month)::DATE AS cohort_q,
       c.acquisition_channel AS channel, c.country,
       datediff('month', c.first_trade_month, f.month) AS k,
       count(*) AS active_clients,
       sum(f.net_revenue_eur) AS net_revenue_eur
FROM fct_client_month f JOIN stg_clients c USING (client_id)
GROUP BY ALL;

CREATE OR REPLACE TABLE mart_cohort_sizes AS
SELECT date_trunc('quarter', first_trade_month)::DATE AS cohort_q, acquisition_channel AS channel, country,
       count(*) AS clients
FROM stg_clients WHERE first_trade_month IS NOT NULL GROUP BY ALL;
