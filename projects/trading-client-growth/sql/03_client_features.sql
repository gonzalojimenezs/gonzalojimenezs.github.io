-- 03_client_features.sql: point-in-time features for the dormancy model.
-- $asof (a month-end date) and $table are filled in by the scripts, so a model
-- trained at one snapshot never sees anything that happened after it.
-- Population: clients who traded in the snapshot month (still active at $asof).
-- Label: dormant = no trade at all in the 3 months after $asof.

CREATE OR REPLACE TABLE $table AS
WITH p AS (SELECT $asof AS asof, date_trunc('month', $asof)::DATE AS m0),
hist AS (SELECT f.* FROM fct_client_month f, p WHERE f.month <= p.m0),
l3 AS (SELECT client_id, sum(trades) AS trades_l3m, count(*) AS active_months_l3m,
              sum(net_revenue_eur) AS revenue_l3m, sum(client_pnl_eur) AS pnl_l3m,
              max(asset_classes) AS max_asset_classes_l3m
       FROM hist, p WHERE month > p.m0 - INTERVAL 3 MONTH GROUP BY ALL),
prev3 AS (SELECT client_id, sum(trades) AS trades_prev3m
          FROM hist, p WHERE month <= p.m0 - INTERVAL 3 MONTH AND month > p.m0 - INTERVAL 6 MONTH GROUP BY ALL),
life AS (SELECT client_id, sum(net_revenue_eur) AS revenue_lifetime, max(last_trade_date) AS last_trade_date,
                count(*) AS active_months_lifetime FROM hist GROUP BY ALL),
ac AS (SELECT client_id, count(DISTINCT asset_class) AS asset_classes_l3m
       FROM stg_activity, p WHERE month <= p.m0 AND month > p.m0 - INTERVAL 3 MONTH GROUP BY ALL),
money AS (SELECT client_id,
                 sum(deposits_eur) AS deposits_lifetime,
                 sum(withdrawals_eur) AS withdrawals_lifetime,
                 sum(CASE WHEN month > p.m0 - INTERVAL 3 MONTH THEN withdrawals_eur ELSE 0 END) AS withdrawals_l3m,
                 sum(CASE WHEN month > p.m0 - INTERVAL 3 MONTH THEN deposits_eur ELSE 0 END) AS deposits_l3m
          FROM fct_money_month, p WHERE month <= p.m0 GROUP BY ALL),
future AS (SELECT DISTINCT client_id FROM fct_client_month, p
           WHERE month > p.m0 AND month <= p.m0 + INTERVAL 3 MONTH)
SELECT c.client_id, c.acquisition_channel, c.country, c.age_band, c.experience, c.platform,
       datediff('month', c.first_trade_month, p.m0)                       AS tenure_months,
       l3.trades_l3m, coalesce(prev3.trades_prev3m, 0)                     AS trades_prev3m,
       l3.trades_l3m / (coalesce(prev3.trades_prev3m, 0) + 1)              AS trade_trend,
       l3.active_months_l3m, ac.asset_classes_l3m,
       l3.revenue_l3m, life.revenue_lifetime, life.active_months_lifetime,
       l3.pnl_l3m,
       l3.pnl_l3m / nullif(money.deposits_lifetime, 0)                     AS pnl_to_deposits_l3m,
       datediff('day', life.last_trade_date, p.asof)                       AS days_since_last_trade,
       coalesce(money.deposits_l3m, 0)                                     AS deposits_l3m,
       coalesce(money.withdrawals_l3m, 0)                                  AS withdrawals_l3m,
       coalesce(money.withdrawals_l3m, 0) / nullif(money.deposits_lifetime, 0) AS withdrawal_ratio_l3m,
       coalesce(money.deposits_lifetime, 0) - coalesce(money.withdrawals_lifetime, 0) AS net_funding_eur,
       (future.client_id IS NULL)::INT                                     AS dormant_next_3m
FROM l3
JOIN (SELECT client_id FROM fct_client_month, p WHERE month = p.m0) now USING (client_id)
JOIN stg_clients c USING (client_id)
JOIN life USING (client_id)
LEFT JOIN prev3 USING (client_id)
LEFT JOIN ac USING (client_id)
LEFT JOIN money USING (client_id)
LEFT JOIN future USING (client_id)
CROSS JOIN p;
