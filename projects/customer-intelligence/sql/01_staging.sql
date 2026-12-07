-- 01_staging.sql
-- Load raw CSVs and build cleaned staging tables.
-- Every exclusion below is counted in 02_quality_checks.sql so totals reconcile.

CREATE OR REPLACE TABLE raw_customers   AS SELECT * FROM read_csv_auto('data/raw/customers.csv');
CREATE OR REPLACE TABLE raw_products    AS SELECT * FROM read_csv_auto('data/raw/products.csv');
CREATE OR REPLACE TABLE raw_orders      AS SELECT * FROM read_csv_auto('data/raw/orders.csv');
CREATE OR REPLACE TABLE raw_order_items AS SELECT * FROM read_csv_auto('data/raw/order_items.csv');

-- Customers: drop internal test accounts, keep missing country as explicit 'Unknown'
CREATE OR REPLACE TABLE stg_customers AS
SELECT customer_id,
       CAST(signup_date AS DATE)             AS signup_date,
       COALESCE(country, 'Unknown')          AS country,
       acquisition_channel,
       age_band,
       loyalty_member
FROM raw_customers
WHERE customer_id NOT LIKE 'TEST%';

-- Orders: de-duplicate exact duplicate rows, drop test-account orders,
-- and clamp orders dated before signup to the signup date (flagged, not dropped)
CREATE OR REPLACE TABLE stg_orders AS
WITH dedup AS (
    SELECT DISTINCT order_id, customer_id, CAST(order_date AS DATE) AS order_date,
           channel, discount_pct, status
    FROM raw_orders
)
SELECT o.order_id, o.customer_id,
       GREATEST(o.order_date, c.signup_date)         AS order_date,
       o.order_date < c.signup_date                  AS date_fixed_flag,
       o.channel, o.discount_pct, o.status
FROM dedup o
JOIN stg_customers c USING (customer_id);

-- Order lines: drop non-positive quantities; repair prices keyed in cents
-- (unit price > 20x list price is treated as a cents typo and divided by 100)
CREATE OR REPLACE TABLE stg_order_items AS
SELECT i.line_id, i.order_id, i.product_id, i.quantity,
       CASE WHEN i.unit_price > 20 * p.list_price THEN round(i.unit_price / 100, 2)
            ELSE i.unit_price END                    AS unit_price,
       i.unit_price > 20 * p.list_price              AS price_fixed_flag,
       p.category, p.margin_rate
FROM raw_order_items i
JOIN raw_products p USING (product_id)
WHERE i.quantity > 0
  AND i.order_id IN (SELECT order_id FROM stg_orders);

-- Order-level facts. Net revenue = gross line value after order discount.
-- Gross margin = net revenue - cost (cost = list price x (1 - margin rate)).
-- Only 'completed' orders count toward value; returned/cancelled kept for rates.
CREATE OR REPLACE TABLE fct_orders AS
SELECT o.order_id, o.customer_id, o.order_date, o.channel, o.discount_pct, o.status,
       COUNT(*)                                                          AS n_lines,
       COUNT(DISTINCT i.category)                                        AS n_categories,
       SUM(i.quantity * i.unit_price)                                    AS gross_value,
       SUM(i.quantity * i.unit_price) * (1 - o.discount_pct)             AS net_revenue,
       SUM(i.quantity * i.unit_price) * (1 - o.discount_pct)
         - SUM(i.quantity * i.unit_price * (1 - i.margin_rate))          AS gross_margin
FROM stg_orders o
JOIN stg_order_items i USING (order_id)
GROUP BY o.order_id, o.customer_id, o.order_date, o.channel, o.discount_pct, o.status;
