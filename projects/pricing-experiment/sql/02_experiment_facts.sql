-- 02_experiment_facts.sql: one row per user in the experiment, with every metric in the test plan.
-- Outcome windows are counted from sign-up, so both arms get exactly the same time to convert.

CREATE OR REPLACE TABLE fct_users AS
WITH ev AS (
  SELECT user_id,
         min(event_at) FILTER (WHERE event = 'kyc_submitted') AS kyc_submitted_at,
         min(event_at) FILTER (WHERE event = 'kyc_approved')  AS kyc_approved_at,
         min(event_at) FILTER (WHERE event = 'first_deposit') AS first_deposit_at,
         min(amount_eur) FILTER (WHERE event = 'first_deposit') AS first_deposit_eur,
         min(event_at) FILTER (WHERE event = 'first_trade')   AS first_trade_at
  FROM stg_events GROUP BY user_id),
tr AS (
  SELECT t.user_id,
         sum(t.trades)          FILTER (WHERE t.trade_date < CAST(u.signup_at AS DATE) + 90) AS trades_90d,
         sum(t.commission_eur)  FILTER (WHERE t.trade_date < CAST(u.signup_at AS DATE) + 90) AS commission_90d,
         sum(t.fx_fee_eur)      FILTER (WHERE t.trade_date < CAST(u.signup_at AS DATE) + 90) AS fx_fee_90d,
         count(*) FILTER (WHERE t.trade_date BETWEEN CAST(u.signup_at AS DATE) + 60 AND CAST(u.signup_at AS DATE) + 89) AS active_days_61_90
  FROM stg_trades t JOIN stg_users u USING (user_id) GROUP BY t.user_id),
charged AS (   -- B clients charged commission inside their free month (billing bug)
  SELECT DISTINCT t.user_id
  FROM stg_trades t JOIN stg_assignments a USING (user_id) JOIN ev USING (user_id)
  WHERE a.variant = 'B' AND t.commission_eur > 0
    AND t.trade_date BETWEEN CAST(ev.first_deposit_at AS DATE) AND CAST(ev.first_deposit_at AS DATE) + 29)
SELECT u.user_id, a.variant, u.exp_day, CAST(u.signup_at AS DATE) AS signup_date,
       u.platform, u.app_version, u.country, u.channel, u.experience, u.age_band, u.deposit_intent,
       (x.user_id IS NOT NULL)::INT AS exposed,
       (ev.kyc_submitted_at IS NOT NULL)::INT AS kyc_submitted,
       (ev.kyc_approved_at  IS NOT NULL)::INT AS kyc_approved,
       (ev.first_deposit_at IS NOT NULL AND ev.first_deposit_at < u.signup_at + INTERVAL 14 DAY)::INT AS funded_14d,
       (ev.first_deposit_at IS NOT NULL)::INT AS funded_ever,
       ev.first_deposit_eur,
       (ev.first_trade_at IS NOT NULL AND ev.first_trade_at < u.signup_at + INTERVAL 14 DAY)::INT AS first_trade_14d,
       coalesce(tr.trades_90d, 0) AS trades_90d,
       coalesce(tr.commission_90d, 0) AS commission_90d,
       coalesce(tr.fx_fee_90d, 0) AS fx_fee_90d,
       coalesce(tr.commission_90d, 0) + coalesce(tr.fx_fee_90d, 0) AS revenue_90d,
       (coalesce(tr.active_days_61_90, 0) > 0)::INT AS active_d61_90,
       (c.user_id IS NOT NULL)::INT AS charged_in_free_month
FROM stg_users u
JOIN stg_assignments a USING (user_id)
LEFT JOIN stg_exposures x USING (user_id)
LEFT JOIN ev USING (user_id)
LEFT JOIN tr USING (user_id)
LEFT JOIN charged c USING (user_id);

-- daily revenue curve: revenue per sign-up by days since sign-up (0-89), arm and experience
CREATE OR REPLACE TABLE mart_revenue_curve AS
SELECT f.variant, f.experience, date_diff('day', f.signup_date, t.trade_date) AS day_since_signup,
       sum(t.revenue_eur) AS revenue_eur, sum(t.commission_eur) AS commission_eur
FROM stg_trades t JOIN fct_users f USING (user_id)
WHERE t.trade_date < f.signup_date + 90
GROUP BY ALL;
