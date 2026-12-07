"""
Synthetic data generator for the Policyholder Retention case study.

Creates a fictional Spanish multi-line insurer (motor, home and term life) that sells
through tied agents, brokers, bancassurance and a direct online channel.
Policies start between Jan 2021 and Dec 2025 and renew every year; we observe every
renewal decision up to 31 Dec 2025, plus claims and a randomised retention-call pilot
run from March 2025. Every record is generated: no real person, company or employer data.

Behaviour is driven by documented rules (DRIVERS below) and one hidden trait
(price sensitivity, exported only to data/_hidden_traits.csv for validation), so the
analysis has realistic structure to discover. Known data-quality problems are planted
on purpose (see PLANTED ISSUES) so the SQL layer can show how they are handled.

Run:  python data/generate_data.py   -> writes CSVs to data/raw/
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 7
rng = np.random.default_rng(SEED)
HERE = Path(__file__).parent
OUT = HERE / "raw"
OUT.mkdir(parents=True, exist_ok=True)

FIRST_START = pd.Timestamp("2021-01-01")
LAST_START = pd.Timestamp("2025-12-31")
OBS_END = pd.Timestamp("2025-12-31")
N_CUSTOMERS = 30_000

REGIONS = ["Madrid", "Catalonia", "Andalusia", "Valencia", "North"]
REG_W = [0.24, 0.22, 0.20, 0.14, 0.20]
CHANNELS = ["tied_agent", "broker", "bancassurance", "direct_online"]
CH_W = [0.34, 0.20, 0.22, 0.24]
PRODUCTS = ["motor", "home", "life"]
FIRST_PRODUCT_W = {"tied_agent": [.50, .30, .20], "broker": [.60, .30, .10],
                   "bancassurance": [.20, .40, .40], "direct_online": [.70, .25, .05]}
# chance a customer later adds a second product (cross-sell), by channel
CROSS_SELL_P = {"tied_agent": .38, "broker": .16, "bancassurance": .30, "direct_online": .10}
PREMIUM_MED = {"motor": 430, "home": 250, "life": 310}           # EUR / year, first term
CLAIM_FREQ = {"motor": .17, "home": .11, "life": .004}            # claims per policy-year
SEVERITY_MED = {"motor": 1150, "home": 820, "life": 45000}        # EUR, lognormal median
SEVERITY_SIG = {"motor": 1.0, "home": 1.05, "life": .35}
# market-wide renewal price movement by product and renewal year
MARKET_CHANGE = {("motor", 2022): .03, ("motor", 2023): .11, ("motor", 2024): .09, ("motor", 2025): .05,
                 ("home", 2022): .03, ("home", 2023): .06, ("home", 2024): .05, ("home", 2025): .04,
                 ("life", 2022): .01, ("life", 2023): .02, ("life", 2024): .02, ("life", 2025): .02}

# ------------------------------------------------------------------ DRIVERS (lapse at renewal, logit scale)
BASE = -2.35
CH_EFF = {"tied_agent": -.45, "broker": 0.0, "bancassurance": -.15, "direct_online": .55}
PROD_EFF = {"motor": .30, "home": -.15, "life": -.70}
def lapse_logit(p):
    x = BASE + CH_EFF[p["channel"]] + PROD_EFF[p["product"]]
    x += 7.0 * max(0.0, p["chg"] - .03) * (1.8 if p["price_sensitive"] else 1.0)   # price shock
    x += .55 if p["term_no"] == 1 else (-.35 if p["term_no"] >= 4 else 0)        # first renewal is riskiest
    x += -.85 if p["products_held"] >= 2 else 0                                   # multi-product customers stay
    x += .35 if p["payment"] == "monthly_card" else 0
    x += .30 if p["age"] < 30 else (-.30 if p["age"] >= 60 else 0)
    x += .20 if p["coverage"] == "basic" else 0
    x += {0: 0, 1: -.10, 2: .95}[p["claim_exp"]]                                 # 2 = declined / slow claim
    x += .45 if p["price_sensitive"] else 0
    return x

# retention-call pilot: true effect on the lapse logit (hidden from the analysis)
def call_effect(p, base_prob):
    if base_prob > .60:
        return -.05          # mostly decided already
    return -1.00 if p["price_sensitive"] else -.35

# ------------------------------------------------------------------ customers
cust_ids = [f"CU{i:06d}" for i in range(1, N_CUSTOMERS + 1)]
age = np.clip(rng.normal(46, 14, N_CUSTOMERS), 19, 85).round().astype(int)
channel = rng.choice(CHANNELS, N_CUSTOMERS, p=CH_W)
age = np.where(channel == "direct_online", np.clip(age - 8, 19, 85), age)
region = rng.choice(REGIONS, N_CUSTOMERS, p=REG_W)
price_sensitive = rng.random(N_CUSTOMERS) < np.where(channel == "direct_online", .45, .25)
span = (LAST_START - FIRST_START).days
first_start = FIRST_START + pd.to_timedelta(rng.integers(0, span, N_CUSTOMERS), "D")

customers = pd.DataFrame(dict(customer_id=cust_ids, birth_year=(2021 - age + rng.integers(0, 2, N_CUSTOMERS)),
                              region=region, acquisition_channel=channel,
                              first_policy_date=first_start.date))
hidden = pd.DataFrame(dict(customer_id=cust_ids, price_sensitive=price_sensitive.astype(int)))

# ------------------------------------------------------------------ policies (first + cross-sold)
pol_rows = []
pid = 0
for i, cid in enumerate(cust_ids):
    ch = channel[i]
    first_prod = rng.choice(PRODUCTS, p=FIRST_PRODUCT_W[ch])
    starts = [(first_prod, first_start[i])]
    if rng.random() < CROSS_SELL_P[ch]:
        others = [p for p in PRODUCTS if p != first_prod]
        d2 = first_start[i] + pd.Timedelta(days=int(rng.integers(60, 900)))
        if d2 <= LAST_START:
            starts.append((rng.choice(others), d2))
            if rng.random() < .22:
                third = [p for p in PRODUCTS if p not in (first_prod, starts[1][0])][0]
                d3 = d2 + pd.Timedelta(days=int(rng.integers(60, 700)))
                if d3 <= LAST_START:
                    starts.append((third, d3))
    for prod, d in starts:
        pid += 1
        coverage = rng.choice(["basic", "standard", "premium"], p=[.35, .45, .20])
        cov_mult = {"basic": .8, "standard": 1.0, "premium": 1.35}[coverage]
        age_mult = 1.45 if (prod == "motor" and age[i] < 30) else (1 + max(0, age[i] - 40) * .025 if prod == "life" else 1.0)
        prem = PREMIUM_MED[prod] * cov_mult * age_mult * float(np.exp(rng.normal(0, .25)))
        pay = rng.choice(["annual_debit", "monthly_debit", "monthly_card"],
                         p=[.45, .35, .20] if ch != "direct_online" else [.30, .25, .45])
        pol_rows.append(dict(policy_id=f"PO{pid:06d}", customer_id=cid, product=prod, channel=ch,
                             start_date=d.normalize(), coverage=coverage, payment_method=pay,
                             _prem=round(prem, 2), _ci=i))
policies = pd.DataFrame(pol_rows)

# ------------------------------------------------------------------ terms, claims, pilot (simulated in time order)
# Customers can hold several policies, and "products held" at a renewal depends on whether the others are
# still active, so we simulate all renewals chronologically.
policies["_end"] = pd.NaT          # lapse date, set when the policy lapses
events = []                         # (renewal date, policy index, term_no)
for k, r in policies.iterrows():
    events.append((r.start_date + pd.DateOffset(years=1), k, 1))
import heapq
heap = [(d.value, k, t) for d, k, t in events]
heapq.heapify(heap)
by_customer = policies.groupby("customer_id").indices
term_rows, claim_rows, pilot_rows = [], [], []
prem_now = policies["_prem"].to_dict()
claim_id = 0

def simulate_claims(k, t0, t1, prem):
    """claims in one policy term; returns worst claim experience (0 none, 1 ok, 2 declined/slow)"""
    global claim_id
    r = policies.loc[k]
    freq = CLAIM_FREQ[r["product"]] * (1.4 if (r["product"] == "motor" and age[r["_ci"]] < 30) else 1.0)
    freq *= 1.15 if r["channel"] == "direct_online" and r["product"] == "motor" else 1.0
    days = (t1 - t0).days
    n = rng.poisson(freq * days / 365)
    worst = 0
    for _ in range(n):
        claim_id += 1
        cd = t0 + pd.Timedelta(days=int(rng.integers(0, max(days, 1))))
        sev = SEVERITY_MED[r["product"]] * float(np.exp(rng.normal(0, SEVERITY_SIG[r["product"]])))
        declined = rng.random() < .09
        slow = (not declined) and rng.random() < .10
        settle = int(rng.integers(75, 160)) if slow else int(rng.integers(5, 45))
        claim_rows.append(dict(claim_id=f"CL{claim_id:07d}", policy_id=r["policy_id"], claim_date=cd.date(),
                               status="declined" if declined else "paid",
                               paid_amount=0.0 if declined else round(sev, 2), days_to_settle=settle))
        worst = max(worst, 2 if (declined or slow) else 1)
    return worst

last_claim_exp = {}
while heap:
    v, k, t = heapq.heappop(heap)
    d = pd.Timestamp(v)
    r = policies.loc[k]
    t0 = d - pd.DateOffset(years=1)
    prem = prem_now[k]
    if d > OBS_END:                                   # term still running at end of observation
        exp = simulate_claims(k, t0, OBS_END, prem)
        term_rows.append(dict(policy_id=r["policy_id"], term_no=t, term_start=t0.date(), term_end=d.date(),
                              annual_premium=round(prem, 2), renewal_quote=None, outcome="in_force"))
        continue
    exp = simulate_claims(k, t0, d, prem)
    # renewal offer for the next term
    chg = MARKET_CHANGE[(r["product"], d.year)] + (.14 if (exp >= 1 and r["product"] == "motor") else 0) + rng.normal(0, .035)
    held = sum(1 for j in by_customer[r["customer_id"]]
               if policies.at[j, "start_date"] <= d and pd.isna(policies.at[j, "_end"]))
    feat = dict(channel=r["channel"], product=r["product"], chg=chg, term_no=t, products_held=held,
                payment=r["payment_method"], age=age[r["_ci"]], coverage=r["coverage"], claim_exp=exp,
                price_sensitive=price_sensitive[r["_ci"]])
    x = lapse_logit(feat)
    p0 = 1 / (1 + np.exp(-x))
    group = None
    if d >= pd.Timestamp("2025-03-01") and r["product"] in ("motor", "home") and chg > .04:
        group = "call" if rng.random() < .5 else "control"
        if group == "call" and rng.random() < .82:     # 82% of the call group were actually reached
            x += call_effect(feat, p0)
        pilot_rows.append(dict(policy_id=r["policy_id"], renewal_date=d.date(), group=group,
                               reached=int(group == "call" and x != lapse_logit(feat))))
    lapsed = rng.random() < 1 / (1 + np.exp(-x))
    term_rows.append(dict(policy_id=r["policy_id"], term_no=t, term_start=t0.date(), term_end=d.date(),
                          annual_premium=round(prem, 2), renewal_quote=round(prem * (1 + chg), 2),
                          outcome="lapsed" if lapsed else "renewed"))
    if lapsed:
        policies.at[k, "_end"] = d
    else:
        prem_now[k] = prem * (1 + chg)
        heapq.heappush(heap, ((d + pd.DateOffset(years=1)).value, k, t + 1))

terms = pd.DataFrame(term_rows).sort_values(["policy_id", "term_no"]).reset_index(drop=True)
claims = pd.DataFrame(claim_rows)
pilot = pd.DataFrame(pilot_rows)

# ------------------------------------------------------------------ PLANTED ISSUES
# 1. 18 internal test customers with policies
test = customers.sample(18, random_state=1).copy()
test["customer_id"] = [f"TEST{i:03d}" for i in range(18)]
tp = policies[policies.customer_id.isin(customers.customer_id.sample(18, random_state=2))].head(18).copy()
tp["customer_id"] = test["customer_id"].values[:len(tp)]
tp["policy_id"] = [f"POT{i:05d}" for i in range(len(tp))]
tt = terms[terms.policy_id.isin(policies.policy_id.head(0))]  # placeholder (empty)
tt = pd.DataFrame([dict(policy_id=p, term_no=1, term_start=s.date(), term_end=(s + pd.DateOffset(years=1)).date(),
                        annual_premium=1.0, renewal_quote=1.0, outcome="renewed") for p, s in zip(tp.policy_id, tp.start_date)])
customers = pd.concat([customers, test], ignore_index=True)
policies = pd.concat([policies, tp], ignore_index=True)
terms = pd.concat([terms, tt], ignore_index=True)
# 2. 2% of customers with no region
customers.loc[customers.sample(frac=.02, random_state=3).index, "region"] = None
# 3. 140 claim rows exported twice
claims = pd.concat([claims, claims.sample(140, random_state=4)], ignore_index=True)
# 4. 35 terms with zero or negative premium (keying errors)
bad = terms[terms.outcome != "in_force"].sample(35, random_state=5).index
terms.loc[bad, "annual_premium"] = -terms.loc[bad, "annual_premium"].where(np.arange(35) % 2 == 0, 0)
# 5. 60 claims dated outside any term of their policy (typo in year)
odd = claims.sample(60, random_state=6).index
claims.loc[odd, "claim_date"] = pd.to_datetime(claims.loc[odd, "claim_date"]) - pd.DateOffset(years=6)
claims["claim_date"] = pd.to_datetime(claims["claim_date"]).dt.date
# 6. policy channel written in mixed case / with spaces in 1% of rows
mix = policies.sample(frac=.01, random_state=8).index
policies.loc[mix, "channel"] = policies.loc[mix, "channel"].str.upper().str.replace("_", " ")

claims = claims.sample(frac=1, random_state=9).reset_index(drop=True)
policies["start_date"] = policies["start_date"].dt.date
policies = policies.drop(columns=["_prem", "_ci", "_end"])

customers.to_csv(OUT / "customers.csv", index=False)
policies.to_csv(OUT / "policies.csv", index=False)
terms.to_csv(OUT / "policy_terms.csv", index=False)
claims.to_csv(OUT / "claims.csv", index=False)
pilot.to_csv(OUT / "retention_pilot.csv", index=False)
hidden.to_csv(HERE / "_hidden_traits.csv", index=False)
for n, df in [("customers", customers), ("policies", policies), ("policy_terms", terms),
              ("claims", claims), ("retention_pilot", pilot)]:
    print(f"{n:16s} {len(df):>7,} rows")
