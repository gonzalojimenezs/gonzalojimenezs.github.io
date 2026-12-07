-- 01 Staging: typed, cleaned copies of the raw CSVs. Every fix here is counted in 02_quality_checks.sql.
CREATE OR REPLACE TABLE raw_customers AS SELECT * FROM read_csv_auto('data/raw/customers.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_policies  AS SELECT * FROM read_csv_auto('data/raw/policies.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_terms     AS SELECT * FROM read_csv_auto('data/raw/policy_terms.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_claims    AS SELECT * FROM read_csv_auto('data/raw/claims.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_pilot     AS SELECT * FROM read_csv_auto('data/raw/retention_pilot.csv', all_varchar=true);

-- customers: drop internal test accounts, keep missing region as 'Unknown'
CREATE OR REPLACE TABLE stg_customers AS
SELECT customer_id, CAST(birth_year AS INT) AS birth_year,
       COALESCE(NULLIF(region, ''), 'Unknown') AS region,
       acquisition_channel, CAST(first_policy_date AS DATE) AS first_policy_date
FROM raw_customers WHERE customer_id NOT LIKE 'TEST%';

-- policies: only real customers; channel labels normalised ('TIED AGENT' -> 'tied_agent')
CREATE OR REPLACE TABLE stg_policies AS
SELECT p.policy_id, p.customer_id, p.product,
       lower(replace(trim(p.channel), ' ', '_')) AS channel,
       CAST(p.start_date AS DATE) AS start_date, p.coverage, p.payment_method
FROM raw_policies p JOIN stg_customers c USING (customer_id);

-- policy terms: premiums <= 0 are keying errors -> premium set to NULL (term kept for retention counts)
CREATE OR REPLACE TABLE stg_terms AS
SELECT t.policy_id, CAST(t.term_no AS INT) AS term_no,
       CAST(t.term_start AS DATE) AS term_start, CAST(t.term_end AS DATE) AS term_end,
       CASE WHEN CAST(t.annual_premium AS DOUBLE) > 0 THEN CAST(t.annual_premium AS DOUBLE) END AS annual_premium,
       CAST(t.annual_premium AS DOUBLE) <= 0 AS premium_error,
       CAST(t.renewal_quote AS DOUBLE) AS renewal_quote, t.outcome
FROM raw_terms t JOIN stg_policies p USING (policy_id);

-- policy end = renewal date it lapsed at (NULL if still in force)
CREATE OR REPLACE TABLE stg_policy_status AS
SELECT policy_id, MAX(CASE WHEN outcome = 'lapsed' THEN term_end END) AS lapse_date
FROM stg_terms GROUP BY policy_id;

-- claims: exact duplicate rows removed; each claim matched to the policy term it falls in
-- (claims dated outside every term of their policy are excluded and listed for correction)
CREATE OR REPLACE TABLE stg_claims AS
WITH d AS (SELECT DISTINCT * FROM raw_claims)
SELECT d.claim_id, d.policy_id, CAST(d.claim_date AS DATE) AS claim_date, d.status,
       CAST(d.paid_amount AS DOUBLE) AS paid_amount, CAST(d.days_to_settle AS INT) AS days_to_settle,
       t.term_no,
       (d.status = 'declined' OR CAST(d.days_to_settle AS INT) > 60) AS poor_experience
FROM d JOIN stg_terms t
  ON t.policy_id = d.policy_id
 AND CAST(d.claim_date AS DATE) >= t.term_start AND CAST(d.claim_date AS DATE) < t.term_end;

CREATE OR REPLACE TABLE stg_pilot AS
SELECT policy_id, CAST(renewal_date AS DATE) AS renewal_date, "group" AS pilot_group, CAST(reached AS INT) AS reached
FROM raw_pilot JOIN stg_policies USING (policy_id);
