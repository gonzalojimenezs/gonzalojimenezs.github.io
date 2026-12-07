-- 02_quality_checks.sql: each check counts the problem in the raw data and
-- confirms that none of it is left in the model. run_pipeline.py fails if any remains.

CREATE OR REPLACE TABLE dq_results AS
SELECT 'duplicate_activity_rows' AS check_name,
       (SELECT count(*) FROM raw_activity) - (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_activity)) AS found_in_raw,
       (SELECT count(*) FROM (SELECT client_id, month, asset_class FROM stg_activity GROUP BY ALL HAVING count(*) > 1)) AS remaining_in_model
UNION ALL
SELECT 'test_account_activity',
       (SELECT count(*) FROM raw_activity WHERE client_id LIKE 'TEST%'),
       (SELECT count(*) FROM fct_client_month WHERE client_id LIKE 'TEST%')
UNION ALL
SELECT 'non_positive_trade_counts',
       (SELECT count(*) FROM raw_activity WHERE trades <= 0),
       (SELECT count(*) FROM stg_activity WHERE trades <= 0)
UNION ALL
SELECT 'revenue_keyed_in_cents',
       (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_activity) WHERE trades > 0 AND spread_revenue_eur / notional_eur > 0.05),
       (SELECT count(*) FROM stg_activity WHERE spread_revenue_eur / notional_eur > 0.05)
UNION ALL
SELECT 'activity_before_first_trade',
       (SELECT count(*) FROM raw_activity a JOIN stg_clients c USING (client_id) WHERE a.last_trade_date < c.first_trade_date),
       (SELECT count(*) FROM stg_activity a JOIN stg_clients c USING (client_id) WHERE a.last_trade_date < c.first_trade_date)
UNION ALL
SELECT 'negative_withdrawal_amounts',
       (SELECT count(*) FROM raw_transactions WHERE amount < 0),
       (SELECT count(*) FROM stg_transactions WHERE amount_eur < 0)
UNION ALL
SELECT 'duplicate_spend_rows',
       (SELECT count(*) FROM raw_spend) - (SELECT count(*) FROM (SELECT DISTINCT * FROM raw_spend)),
       (SELECT count(*) FROM (SELECT month, channel FROM stg_spend GROUP BY ALL HAVING count(*) > 1))
UNION ALL
SELECT 'clients_missing_country',
       (SELECT count(*) FROM raw_clients WHERE country IS NULL AND client_id NOT LIKE 'TEST%'),
       (SELECT count(*) FROM stg_clients WHERE country IS NULL)
UNION ALL
SELECT 'activity_without_client',
       (SELECT count(*) FROM raw_activity a ANTI JOIN raw_clients c USING (client_id)),
       (SELECT count(*) FROM fct_client_month a ANTI JOIN stg_clients c USING (client_id))
UNION ALL
SELECT 'trades_without_funding',
       (SELECT count(*) FROM raw_clients WHERE first_trade_date IS NOT NULL AND first_deposit_date IS NULL),
       (SELECT count(*) FROM stg_clients WHERE first_trade_date IS NOT NULL AND first_deposit_date IS NULL);

-- Revenue must reconcile between the cleaned activity rows and the client-month fact.
CREATE OR REPLACE TABLE dq_reconciliation AS
SELECT (SELECT round(sum(spread_revenue_eur + financing_revenue_eur), 2) FROM stg_activity) AS staging_revenue,
       (SELECT round(sum(net_revenue_eur), 2) FROM fct_client_month)                         AS fact_revenue;
