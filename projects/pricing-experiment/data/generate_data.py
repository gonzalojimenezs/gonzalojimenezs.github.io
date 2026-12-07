"""
Synthetic data generator for the Free-Month Experiment case study (A/B test).

Kumo Invest is a FICTIONAL European stock & ETF investing app that charges EUR 3 per trade
plus a 0.25% FX fee on non-euro shares. In March 2026 it ran a 4-week randomised test:

    A (control)  current sign-up flow, EUR 3 per trade from day one
    B (variant)  sign-up flow that sells "your first 30 days of trades are free",
                 then commission-free trading for 30 days after the first deposit

Everything here is generated. No real person, company, app or employer data is used.
Behaviour is driven by a hidden "propensity" per user (exported only in
data/_hidden_user_traits.csv, to sanity-check the analysis) so there is real structure to find.

INJECTED ISSUES (the SQL pipeline has to find and handle them):
  * Android app 4.12 (rolled out on day 3, hot-fixed on day 10) crashed on the variant B welcome
    screen before the client-side exposure event fired -> sample-ratio mismatch in exposures.
    Server-side assignments are complete and correct.
  * duplicate assignment rows (retries), QA test accounts (user_id 'QA…'), users assigned to both
    arms (reinstalls), duplicate events, first deposits keyed in cents by one payment
    integration, events timestamped before
    sign-up (device clock), and a billing bug that charged some B clients during their free month.

Run:  python generate_data.py  -> writes CSVs to data/raw/
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 11
rng = np.random.default_rng(SEED)
OUT = Path(__file__).parent / "raw"
OUT.mkdir(parents=True, exist_ok=True)

START = pd.Timestamp("2026-03-02")      # Monday
DAYS = 28
HORIZON = 90                             # revenue window after sign-up
COMMISSION = 3.0
FX_FEE = 0.0025
# true effects planted in the data (the analysis has to recover them without peeking here)
HL = 4.0                                   # log half-life of engagement, days
HB = [1.45, 1.25, 1.0]                     # B trading after the free month: beginner, some, experienced
FREE_MULT = 1.5                            # B trades 1.5x more while trades are free
LIFT = {"beginner": 0.36, "some": 0.20, "experienced": 0.03}   # log-odds lift in funding for B

# ---------------------------------------------------------------- sign-ups
dow = np.array([1.0, 1.0, 0.98, 0.97, 0.95, 0.78, 0.82])          # Mon..Sun
daily = rng.poisson(1060 * dow[np.arange(DAYS) % 7] * (1 + 0.04 * rng.standard_normal(DAYS)))
n = int(daily.sum())
day = np.repeat(np.arange(DAYS), daily)
signup_at = START + pd.to_timedelta(day, "D") + pd.to_timedelta(rng.uniform(0, 86400, n), "s")

def pick(opts, p, size=n):
    return np.array(opts)[rng.choice(len(opts), size=size, p=p)]

platform = pick(["ios", "android", "web"], [.42, .38, .20])
country = pick(["ES", "DE", "IT", "FR", "NL", "PT"], [.34, .20, .15, .15, .09, .07])
channel = pick(["paid_social", "search", "referral", "organic", "affiliates"], [.30, .24, .14, .20, .12])
experience = pick(["beginner", "some", "experienced"], [.50, .32, .18])
age_band = pick(["18-24", "25-34", "35-44", "45-54", "55+"], [.20, .36, .24, .13, .07])
# stated at sign-up, before the variant is shown: a pre-treatment covariate
intent_levels = ["<500", "500-2k", "2k-10k", "10k+"]
ip = {"beginner": [.48, .33, .15, .04], "some": [.30, .36, .25, .09], "experienced": [.14, .28, .36, .22]}
intent = np.empty(n, dtype=object)
for e, p in ip.items():
    m = experience == e
    intent[m] = pick(intent_levels, p, m.sum())
intent_i = pd.Series(intent).map({k: i for i, k in enumerate(intent_levels)}).to_numpy()

# Android app version: 4.11 until day 2, then 4.12 rolls out, hot-fix 4.12.1 from day 10
app_version = np.where(platform == "web", "web", "")
ios_v = np.where(day < 14, "7.3", "7.4")
app_version = np.where(platform == "ios", ios_v, app_version)
share_412 = np.clip((day - 2) / 3, 0, 0.85)
andr = np.where(rng.random(n) < share_412, "4.12", "4.11")
andr = np.where(day >= 10, np.where(rng.random(n) < .9, "4.12.1", "4.11"), andr)
app_version = np.where(platform == "android", andr, app_version)

# ---------------------------------------------------------------- assignment (server side, 50/50 hash)
import hashlib
uid = np.array([f"U{100000 + i}" for i in range(n)])
# deterministic hash bucketing, as an experimentation platform would do it
variant = np.array(["B" if int(hashlib.md5(f"free_month_2026_03:{u}".encode()).hexdigest(), 16) % 2 else "A" for u in uid])
isB = variant == "B"

# hidden propensity
prop = (rng.normal(0, 0.8, n) + 0.35 * intent_i
        + pd.Series(experience).map({"beginner": -0.35, "some": 0.05, "experienced": 0.5}).to_numpy()
        + pd.Series(channel).map({"paid_social": -0.25, "search": 0.05, "referral": 0.35, "organic": 0.15, "affiliates": -0.1}).to_numpy()
        + pd.Series(platform).map({"ios": 0.1, "android": -0.05, "web": -0.1}).to_numpy())

# ---------------------------------------------------------------- funnel
def logit(x): return 1 / (1 + np.exp(-x))
p_kyc_sub = logit(1.1 + 0.6 * prop + 0.25 * isB)
kyc_sub = rng.random(n) < p_kyc_sub
p_kyc_ok = np.where(country == "PT", .88, .93)
kyc_ok = kyc_sub & (rng.random(n) < p_kyc_ok)
# funding given KYC approval: treatment effect largest for beginners (the free month removes the fear of fees)
lift = pd.Series(experience).map(LIFT).to_numpy()
p_fund = logit(-0.55 + 0.9 * prop + lift * isB)
funded = kyc_ok & (rng.random(n) < p_fund)
# time to first deposit (days after sign-up)
fund_delay = np.minimum(rng.gamma(1.1, 3.2 - 0.6 * isB, n), 40)
kyc_sub_delay = rng.uniform(0.002, 0.08, n)
kyc_ok_delay = kyc_sub_delay + rng.gamma(1.2, 0.5, n)
fund_d = np.maximum(fund_delay, kyc_ok_delay + 0.01)
funded14 = funded & (fund_d <= 14)
dep = np.exp(4.9 + 0.75 * intent_i + 0.25 * prop + rng.normal(0, 0.7, n)) * np.where(isB & (experience == "beginner"), 0.92, 1)
dep = np.round(np.clip(dep, 50, 250000), 2)

# ---------------------------------------------------------------- trading, 90 days after sign-up
# daily trade probability decays as people drift away; B trades more while trades are free
F = np.where(funded)[0]
nf = len(F)
d_since = np.arange(HORIZON)
start = np.ceil(fund_d[F]).astype(int)
base_rate = logit(-2.4 + 0.55 * prop[F] + 0.25 * (experience[F] == "experienced"))
half_life = np.exp(rng.normal(HL + 0.25 * prop[F], 0.6))         # days until engagement halves
first_trade_p = logit(1.4 + 0.5 * prop[F] + 0.35 * isB[F])
will_trade = rng.random(nf) < first_trade_p
k = d_since[None, :] - start[:, None]                              # days since funding
alive = (k >= 0)
rate = base_rate[:, None] * 0.5 ** (np.clip(k, 0, None) / half_life[:, None])
free = isB[F][:, None] & (k >= 0) & (k < 30)
habit = np.where(experience[F] == "beginner", HB[0], np.where(experience[F] == "some", HB[1], HB[2]))
rate = rate * np.where(free, FREE_MULT, np.where(isB[F][:, None] & (k >= 30), habit[:, None], 1.0))
rate = np.clip(rate, 0, 0.95)
active = alive & (rng.random((nf, HORIZON)) < rate) & will_trade[:, None]
# force the first trade to be on the funding day or soon after for traders
first_day = np.where(active.any(1), active.argmax(1), -1)
trades_n = np.where(active, 1 + rng.poisson(0.4 + 0.25 * np.clip(prop[F], 0, None)[:, None], (nf, HORIZON)), 0)
ticket = np.exp(5.6 + 0.45 * intent_i[F] + rng.normal(0, 0.5, nf))         # EUR notional per trade
fx_share = np.clip(rng.beta(2, 3, nf), 0, 1)

ii, dd = np.nonzero(trades_n)
t = trades_n[ii, dd]
notional = t * ticket[ii] * np.exp(rng.normal(0, 0.35, len(ii)))
is_free = free[ii, dd]
comm = np.where(is_free, 0.0, t * COMMISSION)
fxf = notional * fx_share[ii] * FX_FEE
trades = pd.DataFrame({"user_id": uid[F][ii], "trade_date": (signup_at[F][ii].normalize() + pd.to_timedelta(dd, "D")).date,
                       "trades": t, "notional_eur": notional.round(2), "commission_eur": comm.round(2), "fx_fee_eur": fxf.round(2)})

# ---------------------------------------------------------------- exposures (client side, buggy)
exp_p = np.full(n, 0.985)
exp_p[(platform == "web")] = 0.99
bug = isB & (app_version == "4.12") & (day >= 2) & (day < 10)
exp_p[bug] = 0.30
exposed = rng.random(n) < exp_p

# ---------------------------------------------------------------- assemble tables
users = pd.DataFrame({"user_id": uid, "signup_at": signup_at.round("s"), "platform": platform, "app_version": app_version,
                      "country": country, "channel": channel, "experience": experience, "age_band": age_band,
                      "deposit_intent": intent})
assign = pd.DataFrame({"user_id": uid, "experiment": "free_month_2026_03",
                       "assigned_at": (signup_at + pd.to_timedelta(rng.uniform(1, 20, n), "s")).round("s"), "variant": variant})
expo = pd.DataFrame({"user_id": uid[exposed], "variant": variant[exposed],
                     "exposed_at": (signup_at[exposed] + pd.to_timedelta(rng.uniform(5, 90, exposed.sum()), "s")).round("s"),
                     "app_version": app_version[exposed]})

ev = []
def add(mask, name, delay_days, amount=None):
    idx = np.where(mask)[0]
    ts = signup_at[idx] + pd.to_timedelta(delay_days[idx] * 86400, "s")
    d = pd.DataFrame({"user_id": uid[idx], "event": name, "event_at": ts.round("s")})
    d["amount_eur"] = amount[idx] if amount is not None else np.nan
    ev.append(d)
add(np.ones(n, bool), "signup", np.zeros(n))
add(kyc_sub, "kyc_submitted", kyc_sub_delay)
add(kyc_ok, "kyc_approved", kyc_ok_delay)
add(funded, "first_deposit", fund_d, dep)
ft = np.full(n, np.nan); ft[F[first_day >= 0]] = first_day[first_day >= 0] + rng.uniform(0.1, 0.9, (first_day >= 0).sum())
add(~np.isnan(ft), "first_trade", np.nan_to_num(np.maximum(ft, fund_d + 0.001)))
events = pd.concat(ev, ignore_index=True)
events["payment_method"] = np.where(events.event == "first_deposit", pick(["card", "sepa", "sepa_instant"], [.55, .30, .15], len(events)), None)

# hidden traits (answer key, not for analysis)
pd.DataFrame({"user_id": uid, "propensity": prop.round(3), "true_funded": funded, "true_funded_14d": funded14}).to_csv(
    Path(__file__).parent / "_hidden_user_traits.csv", index=False)

# ---------------------------------------------------------------- INJECTED ISSUES
# QA accounts: 60 internal testers, mostly forced into B, with fake deposits
qa = pd.DataFrame({"user_id": [f"QA{900 + i}" for i in range(60)]})
qa_signup = START + pd.to_timedelta(rng.integers(0, DAYS, 60), "D") + pd.to_timedelta(rng.uniform(32400, 64800, 60), "s")
qa_users = pd.DataFrame({"user_id": qa.user_id, "signup_at": qa_signup.round("s"), "platform": pick(["ios", "android"], [.5, .5], 60),
                         "app_version": "internal", "country": "ES", "channel": "organic", "experience": "experienced",
                         "age_band": "25-34", "deposit_intent": "<500"})
users = pd.concat([users, qa_users], ignore_index=True)
qa_var = np.where(rng.random(60) < .8, "B", "A")
assign = pd.concat([assign, pd.DataFrame({"user_id": qa.user_id, "experiment": "free_month_2026_03", "assigned_at": qa_users.signup_at, "variant": qa_var})])
expo = pd.concat([expo, pd.DataFrame({"user_id": qa.user_id, "variant": qa_var, "exposed_at": qa_users.signup_at, "app_version": "internal"})])
events = pd.concat([events, pd.DataFrame({"user_id": qa.user_id, "event": "first_deposit", "event_at": qa_users.signup_at, "amount_eur": 1.0, "payment_method": "card"})])
# reinstalls: 45 users get a second assignment row with the other variant
ri = rng.choice(n, 45, replace=False)
assign = pd.concat([assign, pd.DataFrame({"user_id": uid[ri], "experiment": "free_month_2026_03",
                                          "assigned_at": (signup_at[ri] + pd.to_timedelta(rng.uniform(2, 9, 45), "D")).round("s"),
                                          "variant": np.where(variant[ri] == "A", "B", "A")})])
# duplicate assignment rows (retries) and duplicate events
assign = pd.concat([assign, assign.sample(310, random_state=SEED)])
events = pd.concat([events, events[events.event != "signup"].sample(420, random_state=SEED)], ignore_index=True)
# payment method on first deposits; the new SEPA Instant integration reported amounts in cents
# for four days (days 12-15) before it was fixed
dmask = events.event == "first_deposit"
d_day = (pd.to_datetime(events.event_at) - START).dt.days
cents = dmask & (events.payment_method == "sepa_instant") & d_day.between(12, 15) & ~events.user_id.str.startswith("QA")
events.loc[cents, "amount_eur"] = events.loc[cents, "amount_eur"] * 100
# device clock: some kyc_submitted events stamped before sign-up
ks = events[events.event == "kyc_submitted"].sample(140, random_state=SEED + 2).index
events.loc[ks, "event_at"] = events.loc[ks, "event_at"].to_numpy() - pd.to_timedelta(rng.uniform(600, 7200, len(ks)), "s").to_numpy()
# billing bug: some B clients charged commission inside their free month
fm = trades.merge(assign.drop_duplicates("user_id")[["user_id", "variant"]], on="user_id")
fm = fm[(fm.variant == "B") & (fm.commission_eur == 0)]
bad_users = rng.choice(fm.user_id.unique(), 38, replace=False)
bix = trades.index[trades.user_id.isin(bad_users) & (trades.commission_eur == 0)]
bix = trades.loc[bix][trades.loc[bix].index.isin(fm.index)].index
trades.loc[bix, "commission_eur"] = trades.loc[bix, "trades"] * COMMISSION

events = events.sample(frac=1, random_state=SEED).reset_index(drop=True)
assign = assign.sample(frac=1, random_state=SEED).reset_index(drop=True)
users.to_csv(OUT / "users.csv", index=False)
assign.to_csv(OUT / "assignments.csv", index=False)
expo.to_csv(OUT / "exposures.csv", index=False)
events["amount_eur"] = events["amount_eur"].round(2)
events["event_at"] = pd.to_datetime(events["event_at"]).dt.floor("s")
events.to_csv(OUT / "events.csv", index=False)
trades.sort_values(["trade_date", "user_id"]).to_csv(OUT / "trades.csv", index=False)
for name, d in [("users", users), ("assignments", assign), ("exposures", expo), ("events", events), ("trades", trades)]:
    print(f"{name:12s} {len(d):>8,} rows")
print(f"funded A {funded[~isB].mean():.3f}  B {funded[isB].mean():.3f}   funded14 A {funded14[~isB].mean():.3f} B {funded14[isB].mean():.3f}")
