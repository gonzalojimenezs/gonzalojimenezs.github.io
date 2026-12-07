-- 04_dashboard_marts.sql: small aggregates the dashboard re-sums in the browser.
-- Revenue is winsorised at the 99th percentile (set in analysis) for the readout, raw sums kept too.

CREATE OR REPLACE TABLE mart_cube AS
SELECT exp_day, variant, experience, platform,
       count(*) AS users, sum(exposed) AS exposed, sum(kyc_submitted) AS kyc_submitted, sum(kyc_approved) AS kyc_approved,
       sum(funded_14d) AS funded_14d, sum(first_trade_14d) AS first_trade_14d, sum(active_d61_90) AS active_d61_90,
       sum(revenue_90d) AS revenue_90d
FROM fct_users GROUP BY ALL ORDER BY ALL;

-- exposures vs assignments by day, arm and app version: where the sample-ratio mismatch lives
CREATE OR REPLACE TABLE mart_srm AS
SELECT exp_day, variant, platform, app_version, count(*) AS assigned, sum(exposed) AS exposed
FROM fct_users GROUP BY ALL ORDER BY ALL;
