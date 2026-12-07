-- 02 Quality checks: what each check found in the raw data and what is left in the model (must be 0).
CREATE OR REPLACE TABLE dq_results AS
SELECT 'test_customer_policies' AS check_name,
       (SELECT COUNT(*) FROM raw_policies WHERE customer_id LIKE 'TEST%') AS found_in_raw,
       (SELECT COUNT(*) FROM stg_policies WHERE customer_id LIKE 'TEST%') AS remaining_in_model
UNION ALL SELECT 'customers_missing_region',
       (SELECT COUNT(*) FROM raw_customers WHERE region IS NULL OR region = ''),
       (SELECT COUNT(*) FROM stg_customers WHERE region IS NULL)
UNION ALL SELECT 'channel_label_variants',
       (SELECT COUNT(*) FROM raw_policies WHERE channel NOT IN ('tied_agent','broker','bancassurance','direct_online')),
       (SELECT COUNT(*) FROM stg_policies WHERE channel NOT IN ('tied_agent','broker','bancassurance','direct_online'))
UNION ALL SELECT 'terms_non_positive_premium',
       (SELECT COUNT(*) FROM raw_terms WHERE CAST(annual_premium AS DOUBLE) <= 0),
       (SELECT COUNT(*) FROM stg_terms WHERE annual_premium <= 0)
UNION ALL SELECT 'duplicate_claim_rows',
       (SELECT COUNT(*) - COUNT(DISTINCT claim_id) FROM raw_claims),
       (SELECT COUNT(*) - COUNT(DISTINCT claim_id) FROM stg_claims)
UNION ALL SELECT 'claims_outside_policy_term',
       (SELECT COUNT(*) FROM (SELECT DISTINCT * FROM raw_claims) r
            WHERE (claim_id, CAST(claim_date AS DATE)) NOT IN (SELECT (claim_id, claim_date) FROM stg_claims)),
       (SELECT COUNT(*) FROM stg_claims c JOIN stg_terms t USING (policy_id, term_no)
            WHERE c.claim_date < t.term_start OR c.claim_date >= t.term_end)
UNION ALL SELECT 'terms_without_policy',
       (SELECT COUNT(*) FROM raw_terms WHERE policy_id NOT IN (SELECT policy_id FROM raw_policies)),
       (SELECT COUNT(*) FROM stg_terms WHERE policy_id NOT IN (SELECT policy_id FROM stg_policies))
UNION ALL SELECT 'renewals_after_lapse',
       0,
       (SELECT COUNT(*) FROM stg_terms t JOIN stg_policy_status s USING (policy_id) WHERE t.term_start > s.lapse_date);

-- reconciliation: paid claims, staged vs raw after de-duplication (test policies have no claims)
CREATE OR REPLACE TABLE dq_reconciliation AS
SELECT (SELECT ROUND(SUM(CAST(paid_amount AS DOUBLE)), 2) FROM (SELECT DISTINCT * FROM raw_claims)) AS raw_paid_dedup,
       (SELECT ROUND(SUM(paid_amount), 2) FROM stg_claims) AS model_paid,
       (SELECT ROUND(SUM(CAST(paid_amount AS DOUBLE)), 2) FROM (SELECT DISTINCT * FROM raw_claims)
         WHERE (claim_id, CAST(claim_date AS DATE)) NOT IN (SELECT (claim_id, claim_date) FROM stg_claims)) AS excluded_paid;
