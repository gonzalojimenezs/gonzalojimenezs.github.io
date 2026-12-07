-- 04_cohorts.sql
-- Monthly acquisition cohorts: share of each cohort placing a completed order
-- in month k after the first order (k = 0 is the first-order month).
CREATE OR REPLACE TABLE cohort_activity AS
WITH firsts AS (
    SELECT customer_id, date_trunc('month', MIN(order_date)) AS cohort_month
    FROM fct_orders WHERE status = 'completed' GROUP BY 1
),
act AS (
    SELECT DISTINCT o.customer_id, f.cohort_month,
           datediff('month', f.cohort_month, date_trunc('month', o.order_date)) AS month_k,
           o.gross_margin
    FROM fct_orders o JOIN firsts f USING (customer_id)
    WHERE o.status = 'completed'
)
SELECT f.cohort_month, c.acquisition_channel, a.month_k,
       COUNT(DISTINCT a.customer_id) AS active_customers,
       SUM(a.gross_margin)           AS margin
FROM act a JOIN firsts f USING (customer_id, cohort_month)
JOIN stg_customers c USING (customer_id)
GROUP BY f.cohort_month, c.acquisition_channel, a.month_k;

CREATE OR REPLACE TABLE cohort_sizes AS
SELECT date_trunc('month', MIN(o.order_date)) AS cohort_month, c.acquisition_channel,
       o.customer_id
FROM fct_orders o JOIN stg_customers c USING (customer_id)
WHERE o.status = 'completed' GROUP BY o.customer_id, c.acquisition_channel;
