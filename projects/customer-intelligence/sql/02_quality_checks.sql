-- 02_quality_checks.sql
-- Each row: a check, how many records it found in the raw data, and how it was handled.
-- 'expect' = 0 means the check must be 0 in the cleaned model (asserted by run_pipeline.py).
CREATE OR REPLACE TABLE dq_results AS
SELECT * FROM (VALUES
 ('raw_duplicate_order_rows',
   (SELECT COUNT(*) FROM raw_orders) - (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders)),
   (SELECT COUNT(*) - COUNT(DISTINCT order_id) FROM stg_orders), 'Removed with SELECT DISTINCT'),
 ('test_account_orders',
   (SELECT COUNT(DISTINCT order_id) FROM raw_orders WHERE customer_id LIKE 'TEST%'),
   (SELECT COUNT(*) FROM stg_orders WHERE customer_id LIKE 'TEST%'), 'Excluded'),
 ('customers_missing_country',
   (SELECT COUNT(*) FROM raw_customers WHERE country IS NULL AND customer_id NOT LIKE 'TEST%'),
   (SELECT COUNT(*) FROM stg_customers WHERE country IS NULL), 'Labelled Unknown, kept'),
 ('lines_non_positive_quantity',
   (SELECT COUNT(*) FROM raw_order_items WHERE quantity <= 0),
   (SELECT COUNT(*) FROM stg_order_items WHERE quantity <= 0), 'Excluded'),
 ('lines_price_keyed_in_cents',
   (SELECT COUNT(*) FROM raw_order_items i JOIN raw_products p USING (product_id) WHERE i.unit_price > 20 * p.list_price),
   (SELECT COUNT(*) FROM stg_order_items i JOIN raw_products p USING (product_id) WHERE i.unit_price > 20 * p.list_price), 'Divided by 100, flagged'),
 ('orders_before_signup',
   (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_orders) o JOIN raw_customers c USING (customer_id) WHERE CAST(o.order_date AS DATE) < CAST(c.signup_date AS DATE)),
   (SELECT COUNT(*) FROM stg_orders o JOIN stg_customers c USING (customer_id) WHERE o.order_date < c.signup_date), 'Set to signup date, flagged'),
 -- Added after the first run failed: removing bad lines left some orders with no valid lines.
 ('orders_left_without_valid_lines',
   (SELECT COUNT(*) FROM stg_orders WHERE order_id NOT IN (SELECT order_id FROM stg_order_items)),
   (SELECT COUNT(*) FROM fct_orders WHERE n_lines = 0), 'Excluded from fct_orders'),
 ('orphan_order_customers',
   (SELECT COUNT(*) FROM raw_orders WHERE customer_id NOT IN (SELECT customer_id FROM raw_customers)),
   (SELECT COUNT(*) FROM fct_orders WHERE customer_id NOT IN (SELECT customer_id FROM stg_customers)), 'Checked'),
 ('orders_outside_period',
   (SELECT COUNT(*) FROM raw_orders WHERE CAST(order_date AS DATE) > DATE '2025-12-31'),
   (SELECT COUNT(*) FROM fct_orders WHERE order_date > DATE '2025-12-31' OR order_date < DATE '2023-01-01'), 'Checked')
) t(check_name, found_in_raw, remaining_in_model, handling);

-- Reconciliation: line-level revenue in staging equals order-level fact totals
CREATE OR REPLACE TABLE dq_reconciliation AS
SELECT
  (SELECT round(SUM(quantity * unit_price), 2) FROM stg_order_items)  AS staging_gross_value,
  (SELECT round(SUM(gross_value), 2) FROM fct_orders)                  AS fact_gross_value,
  (SELECT COUNT(*) FROM fct_orders)                                    AS fact_orders,
  (SELECT COUNT(DISTINCT customer_id) FROM fct_orders)                 AS customers_with_orders,
  (SELECT COUNT(*) FROM stg_customers)                                 AS customers;
