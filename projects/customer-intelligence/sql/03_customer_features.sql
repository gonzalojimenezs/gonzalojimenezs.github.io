-- 03_customer_features.sql
-- One row per customer as of a snapshot date. $asof and $table are filled in by
-- run_pipeline.py (and by the backtest in analysis.py).
-- Only completed orders on or before $asof are used, so the same query can build
-- point-in-time features for backtesting without leaking future activity.
CREATE OR REPLACE TABLE $table AS
WITH done AS (
    SELECT * FROM fct_orders WHERE status = 'completed' AND order_date <= $asof
),
allo AS (  -- all orders incl. returns, for return rate
    SELECT customer_id,
           AVG(CASE WHEN status = 'returned' THEN 1 ELSE 0 END) AS return_rate
    FROM fct_orders WHERE order_date <= $asof AND status <> 'cancelled' GROUP BY 1
),
cat AS (
    SELECT o.customer_id, COUNT(DISTINCT i.category) AS n_categories_bought
    FROM done o JOIN stg_order_items i USING (order_id) GROUP BY 1
),
gaps AS (
    SELECT customer_id, median(gap) AS median_gap_days FROM (
      SELECT customer_id, order_date - LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date) AS gap
      FROM done) WHERE gap IS NOT NULL GROUP BY 1
),
last12 AS (
    SELECT customer_id, COUNT(*) AS orders_last_12m, SUM(gross_margin) AS margin_last_12m
    FROM done WHERE order_date > $asof - INTERVAL 365 DAY GROUP BY 1
),
prev12 AS (
    SELECT customer_id, COUNT(*) AS orders_prev_12m
    FROM done WHERE order_date >  $asof - INTERVAL 730 DAY
                AND order_date <= $asof - INTERVAL 365 DAY GROUP BY 1
)
SELECT c.customer_id, c.signup_date, c.country, c.acquisition_channel, c.age_band, c.loyalty_member,
       CAST($asof AS DATE) - c.signup_date                       AS tenure_days,
       COUNT(d.order_id)                                        AS frequency,
       COALESCE(SUM(d.net_revenue), 0)                          AS net_revenue,
       COALESCE(SUM(d.gross_margin), 0)                         AS gross_margin,
       COALESCE(AVG(d.net_revenue), 0)                          AS avg_order_value,
       COALESCE(AVG(d.discount_pct), 0)                         AS avg_discount,
       MIN(d.order_date)                                        AS first_order_date,
       MAX(d.order_date)                                        AS last_order_date,
       CAST($asof AS DATE) - MAX(d.order_date)                   AS recency_days,
       COALESCE(ANY_VALUE(a.return_rate), 0)                    AS return_rate,
       COALESCE(ANY_VALUE(k.n_categories_bought), 0)            AS n_categories_bought,
       ANY_VALUE(g.median_gap_days)                             AS median_gap_days,
       COALESCE(ANY_VALUE(l.orders_last_12m), 0)                AS orders_last_12m,
       COALESCE(ANY_VALUE(l.margin_last_12m), 0)                AS margin_last_12m,
       COALESCE(ANY_VALUE(p.orders_prev_12m), 0)                AS orders_prev_12m
FROM stg_customers c
LEFT JOIN done   d USING (customer_id)
LEFT JOIN allo   a USING (customer_id)
LEFT JOIN cat    k USING (customer_id)
LEFT JOIN gaps   g USING (customer_id)
LEFT JOIN last12 l USING (customer_id)
LEFT JOIN prev12 p USING (customer_id)
WHERE c.signup_date <= $asof
GROUP BY c.customer_id, c.signup_date, c.country, c.acquisition_channel, c.age_band, c.loyalty_member;
