-- 03 One row per renewal decision (policy term that reached its renewal date by 31 Dec 2025).
-- Every feature is known on the renewal date: no information from after the decision is used.
CREATE OR REPLACE TABLE fct_renewals AS
WITH claims_term AS (
  SELECT policy_id, term_no, COUNT(*) AS claims_n, SUM(paid_amount) AS claims_paid,
         MAX(CASE WHEN poor_experience THEN 1 ELSE 0 END) AS poor_claim_experience
  FROM stg_claims GROUP BY ALL),
held AS (   -- policies the customer holds on the renewal date (incl. this one)
  SELECT t.policy_id, t.term_no, COUNT(*) AS products_held
  FROM stg_terms t
  JOIN stg_policies p USING (policy_id)
  JOIN stg_policies o ON o.customer_id = p.customer_id AND o.start_date <= t.term_end
  JOIN stg_policy_status s ON s.policy_id = o.policy_id AND (s.lapse_date IS NULL OR s.lapse_date >= t.term_end)
  WHERE t.outcome IN ('renewed', 'lapsed')
  GROUP BY ALL)
SELECT t.policy_id, p.customer_id, t.term_no, t.term_end AS renewal_date, year(t.term_end) AS renewal_year,
       p.product, p.channel, c.region, p.coverage, p.payment_method,
       year(t.term_end) - c.birth_year AS age,
       t.annual_premium, t.renewal_quote,
       CASE WHEN t.annual_premium > 0 THEN t.renewal_quote / t.annual_premium - 1 END AS premium_change,
       h.products_held,
       COALESCE(ct.claims_n, 0) AS claims_n, COALESCE(ct.claims_paid, 0) AS claims_paid,
       COALESCE(ct.poor_claim_experience, 0) AS poor_claim_experience,
       pl.pilot_group, pl.reached,
       CASE WHEN t.outcome = 'lapsed' THEN 1 ELSE 0 END AS lapsed
FROM stg_terms t
JOIN stg_policies p USING (policy_id)
JOIN stg_customers c USING (customer_id)
JOIN held h USING (policy_id, term_no)
LEFT JOIN claims_term ct USING (policy_id, term_no)
LEFT JOIN stg_pilot pl ON pl.policy_id = t.policy_id AND pl.renewal_date = t.term_end
WHERE t.outcome IN ('renewed', 'lapsed') AND t.term_end <= DATE '2025-12-31';
