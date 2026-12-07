-- 03_quality_checks.sql: each check counts the problem in the raw data and confirms none of it is
-- left in the model. run_pipeline.py fails if anything remains (the billing check is a finding,
-- reported to the billing team, and is kept in revenue because it is what clients actually paid).

CREATE OR REPLACE TABLE dq_results AS
SELECT 'duplicate_assignment_rows' AS check_name,
       (SELECT count(*) FROM raw_assignments) - (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_assignments)) AS found_in_raw,
       (SELECT count(*) - count(DISTINCT user_id) FROM fct_users) AS remaining_in_model
UNION ALL SELECT 'qa_test_accounts',
       (SELECT count(DISTINCT user_id) FROM raw_assignments WHERE user_id LIKE 'QA%'),
       (SELECT count(*) FROM fct_users WHERE user_id LIKE 'QA%')
UNION ALL SELECT 'users_in_both_arms',
       (SELECT count(*) FROM stg_crossovers),
       (SELECT count(*) FROM fct_users WHERE user_id IN (SELECT user_id FROM stg_crossovers))
UNION ALL SELECT 'duplicate_events',
       (SELECT count(*) FROM raw_events) - (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_events)),
       (SELECT count(*) FROM (SELECT user_id, event, event_at FROM stg_events GROUP BY ALL HAVING count(*) > 1))
UNION ALL SELECT 'deposits_keyed_in_cents',
       (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_events) WHERE event = 'first_deposit' AND payment_method = 'sepa_instant'
          AND CAST(event_at AS DATE) BETWEEN DATE '2026-03-14' AND DATE '2026-03-17' AND user_id NOT LIKE 'QA%'),
       (SELECT count(*) FROM stg_events WHERE event = 'first_deposit' AND amount_eur > 300000)
UNION ALL SELECT 'events_before_signup',
       (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_events) e JOIN raw_users u USING (user_id) WHERE e.event_at < u.signup_at),
       (SELECT count(*) FROM stg_events e JOIN stg_users u USING (user_id) WHERE e.event_at < u.signup_at)
UNION ALL SELECT 'trades_without_deposit',
       (SELECT count(DISTINCT user_id) FROM raw_trades WHERE user_id NOT IN (SELECT user_id FROM raw_events WHERE event = 'first_deposit')),
       (SELECT count(*) FROM fct_users WHERE trades_90d > 0 AND funded_ever = 0)
UNION ALL SELECT 'users_without_assignment',
       (SELECT count(*) FROM raw_users WHERE user_id NOT IN (SELECT user_id FROM raw_assignments)),
       (SELECT count(*) FROM fct_users WHERE variant IS NULL);

CREATE OR REPLACE TABLE dq_findings AS
SELECT 'charged_in_free_month' AS check_name,
       (SELECT sum(charged_in_free_month) FROM fct_users) AS users,
       (SELECT round(sum(t.commission_eur), 2) FROM stg_trades t JOIN fct_users f USING (user_id) JOIN stg_events e USING (user_id)
         WHERE f.charged_in_free_month = 1 AND e.event = 'first_deposit'
           AND t.trade_date BETWEEN CAST(e.event_at AS DATE) AND CAST(e.event_at AS DATE) + 29) AS eur_to_refund;

-- revenue reconciliation: staging trades within the 90-day window = sum of user facts
CREATE OR REPLACE TABLE dq_reconciliation AS
SELECT (SELECT round(sum(t.revenue_eur), 2) FROM stg_trades t JOIN fct_users f USING (user_id) WHERE t.trade_date < f.signup_date + 90) AS staging_revenue,
       (SELECT round(sum(revenue_90d), 2) FROM fct_users) AS fact_revenue;
