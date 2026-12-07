-- 01_staging.sql: load the raw CSVs and clean them into staging tables.
-- Rule of thumb for an experiment: the server-side assignment log is the source of truth
-- for who is in which arm. Client-side exposures are only used to check the plumbing (SRM).

CREATE OR REPLACE TABLE raw_users       AS SELECT * FROM read_csv_auto('data/raw/users.csv', all_varchar = false);
CREATE OR REPLACE TABLE raw_assignments AS SELECT * FROM read_csv_auto('data/raw/assignments.csv');
CREATE OR REPLACE TABLE raw_exposures   AS SELECT * FROM read_csv_auto('data/raw/exposures.csv', types = {'app_version': 'VARCHAR'});
CREATE OR REPLACE TABLE raw_events      AS SELECT * FROM read_csv_auto('data/raw/events.csv');
CREATE OR REPLACE TABLE raw_trades      AS SELECT * FROM read_csv_auto('data/raw/trades.csv');

-- experiment window: sign-ups from Mon 2 Mar to Sun 29 Mar 2026
CREATE OR REPLACE TABLE stg_users AS
SELECT user_id, signup_at, platform, CAST(app_version AS VARCHAR) AS app_version, country, channel, experience, age_band,
       deposit_intent,
       date_diff('day', DATE '2026-03-02', CAST(signup_at AS DATE)) AS exp_day
FROM raw_users
WHERE user_id NOT LIKE 'QA%'                                  -- internal QA testers
  AND signup_at >= TIMESTAMP '2026-03-02' AND signup_at < TIMESTAMP '2026-03-30';

-- users who show up in both arms (app reinstalls) are excluded: we can't say which experience they had
CREATE OR REPLACE TABLE stg_crossovers AS
SELECT user_id FROM raw_assignments GROUP BY user_id HAVING count(DISTINCT variant) > 1;

CREATE OR REPLACE TABLE stg_assignments AS
SELECT user_id, min(assigned_at) AS assigned_at, any_value(variant) AS variant
FROM raw_assignments
WHERE user_id NOT LIKE 'QA%'
  AND user_id NOT IN (SELECT user_id FROM stg_crossovers)
  AND user_id IN (SELECT user_id FROM stg_users)
GROUP BY user_id;                                              -- collapses retry duplicates

CREATE OR REPLACE TABLE stg_exposures AS
SELECT user_id, min(exposed_at) AS exposed_at, any_value(variant) AS variant, any_value(app_version) AS app_version
FROM raw_exposures
WHERE user_id IN (SELECT user_id FROM stg_assignments)
GROUP BY user_id;

-- events: drop exact duplicates, fix the SEPA Instant amounts reported in cents (days 12-15),
-- and clamp device-clock timestamps that fall before sign-up
CREATE OR REPLACE TABLE stg_events AS
WITH d AS (SELECT DISTINCT user_id, event, event_at, amount_eur, payment_method FROM raw_events)
SELECT d.user_id, d.event,
       greatest(d.event_at, u.signup_at) AS event_at,
       CASE WHEN d.event = 'first_deposit' AND d.payment_method = 'sepa_instant'
                 AND CAST(d.event_at AS DATE) BETWEEN DATE '2026-03-14' AND DATE '2026-03-17'
            THEN d.amount_eur / 100 ELSE d.amount_eur END AS amount_eur,
       d.payment_method
FROM d JOIN stg_users u USING (user_id)
WHERE d.user_id IN (SELECT user_id FROM stg_assignments);

CREATE OR REPLACE TABLE stg_trades AS
SELECT t.*, (commission_eur + fx_fee_eur) AS revenue_eur
FROM raw_trades t
WHERE user_id IN (SELECT user_id FROM stg_assignments);
