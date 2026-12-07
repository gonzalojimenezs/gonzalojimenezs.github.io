-- 04 Small aggregate tables that feed the interactive dashboard (filtered in the browser).
-- Renewal outcomes by year/product/channel/region, broken down by one driver at a time.
CREATE OR REPLACE TABLE cube_renewals AS
WITH r AS (
  SELECT *,
    CASE WHEN premium_change IS NULL THEN 'unknown'
         WHEN premium_change < 0.03 THEN 'a_lt3' WHEN premium_change < 0.07 THEN 'b_3_7'
         WHEN premium_change < 0.12 THEN 'c_7_12' WHEN premium_change < 0.20 THEN 'd_12_20' ELSE 'e_20p' END AS chg_band,
    CASE WHEN term_no >= 4 THEN '4' ELSE CAST(term_no AS VARCHAR) END AS tenure,
    CASE WHEN products_held >= 2 THEN 'multi' ELSE 'single' END AS holding
  FROM fct_renewals)
SELECT 'all' AS dim, 'all' AS val, renewal_year, product, channel, region,
       COUNT(*) AS due, SUM(lapsed) AS lapsed, SUM(annual_premium) AS prem_due, SUM(annual_premium * lapsed) AS prem_lapsed
FROM r GROUP BY ALL
UNION ALL
SELECT 'chg', chg_band, renewal_year, product, channel, region, COUNT(*), SUM(lapsed), SUM(annual_premium), SUM(annual_premium * lapsed)
FROM r WHERE chg_band <> 'unknown' GROUP BY ALL
UNION ALL
SELECT 'tenure_holding', tenure || '_' || holding, renewal_year, product, channel, region, COUNT(*), SUM(lapsed), SUM(annual_premium), SUM(annual_premium * lapsed)
FROM r GROUP BY ALL;

-- Monthly book: new business, renewal premium written, earned premium, claims, policies in force.
CREATE OR REPLACE TABLE cube_monthly AS
WITH months AS (SELECT CAST(m AS DATE) AS month FROM range(DATE '2021-01-01', DATE '2026-01-01', INTERVAL 1 MONTH) t(m)),
tp AS (SELECT t.*, p.product, p.channel, c.region
       FROM stg_terms t JOIN stg_policies p USING (policy_id) JOIN stg_customers c USING (customer_id)),
written AS (
  SELECT date_trunc('month', term_start) AS month, product, channel, region,
         SUM(CASE WHEN term_no = 1 THEN 1 ELSE 0 END) AS new_policies,
         SUM(CASE WHEN term_no = 1 THEN annual_premium ELSE 0 END) AS new_premium,
         SUM(CASE WHEN term_no > 1 THEN annual_premium ELSE 0 END) AS renewal_premium
  FROM tp GROUP BY ALL),
earned AS (   -- premium earned evenly over each term; in force = term covers the last day of the month
  SELECT m.month, product, channel, region,
         SUM(annual_premium / 12) AS earned_premium,
         SUM(CASE WHEN term_start <= last_day(m.month) AND term_end > last_day(m.month) THEN 1 ELSE 0 END) AS in_force
  FROM tp JOIN months m ON m.month >= date_trunc('month', term_start) AND m.month < date_trunc('month', term_end)
  GROUP BY ALL),
cl AS (
  SELECT date_trunc('month', claim_date) AS month, product, channel, region, COUNT(*) AS claims_n, SUM(paid_amount) AS claims_paid
  FROM stg_claims JOIN tp USING (policy_id, term_no) GROUP BY ALL)
SELECT month, product, channel, region,
       COALESCE(new_policies, 0) AS new_policies, COALESCE(new_premium, 0) AS new_premium,
       COALESCE(renewal_premium, 0) AS renewal_premium, COALESCE(earned_premium, 0) AS earned_premium,
       COALESCE(in_force, 0) AS in_force, COALESCE(claims_n, 0) AS claims_n, COALESCE(claims_paid, 0) AS claims_paid
FROM earned FULL JOIN written USING (month, product, channel, region)
     FULL JOIN cl USING (month, product, channel, region)
WHERE month >= DATE '2022-01-01' AND month <= DATE '2025-12-01';
