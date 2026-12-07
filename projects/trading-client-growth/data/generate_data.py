"""
Synthetic data generator for the Client Growth & Retention case study.

Creates a fictional online CFD / spread-betting broker ("Northbridge Markets")
with registrations, funding, monthly trading activity, deposits/withdrawals,
marketing spend by channel and a randomised retention-call pilot (Jan 2023 - Dec 2025).
Every record is generated; no real person, company, broker or employer data is used.

Behaviour is driven by a hidden client type and a hidden, drifting "engagement"
level (neither exported, except the type in data/_hidden_client_types.csv for
validation only), so the analysis has realistic structure to discover.
Known data-quality problems are injected on purpose (see INJECTED ISSUES).

Run:  python generate_data.py  -> writes CSVs to data/raw/
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 7
rng = np.random.default_rng(SEED)
OUT = Path(__file__).parent / "raw"
OUT.mkdir(parents=True, exist_ok=True)

MONTHS = pd.period_range("2023-01", "2025-12", freq="M")
NM = len(MONTHS)
# synthetic market-volatility index: drives trading and reactivations
vol = np.clip(1 + 0.12 * rng.standard_normal(NM).cumsum() * 0.3, 0.75, 1.4)
for m, bump in [(2, .45), (15, .35), (27, .55)]:          # fictional volatility spikes
    vol[m] += bump; vol[m + 1] += bump * .45

CHANNELS = {  # share of registrations, fund rate (given KYC), churn log-odds shift, cost per registration (EUR)
    "paid_search":   (0.27, 0.42, 0.00, 38),
    "affiliates":    (0.22, 0.40, 0.30, 80),
    "social_ads":    (0.18, 0.27, 0.35, 30),
    "organic":       (0.14, 0.50, -0.15, 12),
    "webinars":      (0.10, 0.49, -0.30, 30),
    "referral":      (0.09, 0.60, -0.35, 18),
}
CH = list(CHANNELS)
TYPES = ["casual", "engaged", "high_value", "bonus_hunter"]
TYPE_P = {  # client-type mix by channel
    "paid_search": [.56, .29, .07, .08], "affiliates": [.46, .22, .04, .28],
    "social_ads": [.62, .20, .03, .15], "organic": [.50, .35, .12, .03],
    "webinars": [.45, .41, .11, .03], "referral": [.45, .38, .15, .02]}
T_E0 = {"casual": -0.2, "engaged": 0.5, "high_value": 0.9, "bonus_hunter": -0.5}   # start engagement
T_H = {"casual": 0.1, "engaged": -0.3, "high_value": -0.5, "bonus_hunter": 0.9}     # churn log-odds
T_SIZE = {"casual": 0.8, "engaged": 1.3, "high_value": 3.6, "bonus_hunter": 0.5}    # revenue per trade multiplier
T_DEP = {"casual": 6.2, "engaged": 7.2, "high_value": 8.6, "bonus_hunter": 5.6}     # log first deposit
ASSETS = ["FX", "Indices", "Commodities", "Shares", "Crypto"]
REV_PER_TRADE = np.array([9.0, 12.0, 14.0, 6.0, 18.0])     # EUR, spread + commission
FIN_SHARE = np.array([.22, .30, .28, .10, .15])               # overnight financing on top
PREF = {"casual": [1, 1.2, .6, 2.2, 1.6], "engaged": [1.6, 2, 1, 1.2, .8],
        "high_value": [2.4, 2.6, 1.4, .7, .4], "bonus_hunter": [1.4, .8, .4, 1, 2.2]}
COUNTRIES = ["UK", "DE", "ES", "IT", "FR", "NL"]

# ---------------------------------------------------------------- registrations
base = 420 * 1.017 ** np.arange(NM) * (1 + 0.6 * (vol - 1)) * (1 + 0.08 * np.cos(2 * np.pi * (np.arange(NM) % 12) / 12))
n_reg = rng.poisson(base)
rows = []
cid = 0
for m, n in enumerate(n_reg):
    shares = np.array([c[0] for c in CHANNELS.values()])
    shares[2] *= 1 + 0.04 * m / 12 * 3          # social ads grows over time
    shares /= shares.sum()
    start = MONTHS[m].start_time
    days = rng.integers(0, MONTHS[m].days_in_month, n)
    ch = rng.choice(CH, n, p=shares)
    for i in range(n):
        cid += 1
        rows.append((f"N{cid:06d}", start + pd.Timedelta(days=int(days[i])), ch[i], m))
cl = pd.DataFrame(rows, columns=["client_id", "registration_date", "acquisition_channel", "reg_m"])
N = len(cl)
cl["country"] = rng.choice(COUNTRIES, N, p=[.30, .18, .15, .14, .13, .10])
cl["age_band"] = rng.choice(["18-24", "25-34", "35-44", "45-54", "55+"], N, p=[.14, .33, .26, .16, .11])
cl["experience"] = rng.choice(["beginner", "intermediate", "experienced"], N, p=[.5, .35, .15])
cl["platform"] = rng.choice(["mobile", "web"], N, p=[.62, .38])
cl["ctype"] = [rng.choice(TYPES, p=TYPE_P[c]) for c in cl.acquisition_channel]
exp_fund = cl.experience.map({"beginner": .85, "intermediate": 1.05, "experienced": 1.2})

kyc = rng.random(N) < 0.83
cl["kyc_status"] = np.where(kyc, "approved", rng.choice(["rejected", "pending"], N, p=[.6, .4]))
cl["kyc_approved_date"] = pd.NaT
cl.loc[kyc, "kyc_approved_date"] = cl.registration_date[kyc] + pd.to_timedelta(rng.integers(0, 6, kyc.sum()), "D")
fund_p = cl.acquisition_channel.map({k: v[1] for k, v in CHANNELS.items()}) * exp_fund
funded = kyc & (rng.random(N) < np.clip(fund_p, 0, .95))
cl["first_deposit_date"] = pd.NaT
cl.loc[funded, "first_deposit_date"] = cl.kyc_approved_date[funded] + pd.to_timedelta(rng.exponential(6, funded.sum()).astype(int), "D")
traded = funded & (rng.random(N) < 0.9)
cl["first_trade_date"] = pd.NaT
cl.loc[traded, "first_trade_date"] = cl.first_deposit_date[traded] + pd.to_timedelta(rng.exponential(3, traded.sum()).astype(int), "D")
END = pd.Timestamp("2025-12-31")
for c in ["first_deposit_date", "first_trade_date"]:     # anything after the end of data never happened
    late = cl[c] > END
    cl.loc[late, c] = pd.NaT
cl["dep0"] = np.round(np.exp(rng.normal(cl.ctype.map(T_DEP), 0.7)), -1).clip(100, 250_000)

# ---------------------------------------------------------------- monthly simulation
idx = np.where(cl.first_trade_date.notna())[0]
F = len(idx)
ftm = np.array([MONTHS.get_loc(pd.Period(d, "M")) for d in cl.first_trade_date.iloc[idx]])
ctype = cl.ctype.values[idx]
e = np.array([T_E0[t] for t in ctype]) + rng.normal(0, .5, F)
size = np.array([T_SIZE[t] for t in ctype]) * np.exp(rng.normal(0, .35, F))
h_base = (np.array([T_H[t] for t in ctype])
          + cl.acquisition_channel.iloc[idx].map({k: v[2] for k, v in CHANNELS.items()}).values
          + cl.experience.iloc[idx].map({"beginner": .25, "intermediate": 0, "experienced": -.2}).values)
pref = np.array([rng.dirichlet(np.array(PREF[t]) * 1.5) for t in ctype])
alive = np.zeros(F, bool); churn_next = np.zeros(F, bool); loss_prev = np.zeros(F)
call_answer = np.zeros(F, bool); call_month = np.full(F, -99)
dep0 = cl.dep0.values[idx]
act, tx, calls = [], [], []
avg3 = np.zeros((F, 3))  # trades in last three months, for the call-pilot flag
for m in range(NM):
    start = ftm == m
    alive |= start
    # dormant clients sometimes come back, more in volatile months
    wake = (~alive) & (ftm < m) & (rng.random(F) < 0.012 * vol[m] ** 3)
    alive |= wake; e[wake] = rng.normal(-0.3, .4, wake.sum())
    # retention call (pilot) placed this month can rescue a client who was about to go dormant
    called = (call_month == m) & call_answer
    rescue = called & churn_next & (rng.random(F) < 0.55)
    churn_next[rescue] = False
    # clients flagged to churn last month go dormant now
    gone = alive & churn_next & ~start
    alive &= ~gone
    churn_next[:] = False
    a = np.where(alive)[0]
    tenure = m - ftm[a]
    # hazard of going dormant next month
    lo = (-2.55 + h_base[a] + np.where(tenure < 3, .55, 0) - 0.9 * e[a] + 0.6 * loss_prev[a]
          - np.where((call_month[a] >= m - 2) & call_answer[a], .5, 0) - 0.4 * (vol[m] - 1))
    churn_next[a] = rng.random(len(a)) < 1 / (1 + np.exp(-lo))
    wind = np.where(churn_next[a], .55, 1)
    lam = np.exp(0.9 + e[a]) * vol[m] * wind
    trades = np.maximum(1, rng.poisson(lam))
    trades_full = np.zeros(F); trades_full[a] = trades
    avg3 = np.column_stack([avg3[:, 1:], trades_full])
    pnl_month = np.zeros(F)
    for j, i in enumerate(a):
        k = rng.multinomial(trades[j], pref[i])
        for c in np.nonzero(k)[0]:
            rev = k[c] * REV_PER_TRADE[c] * size[i] * np.exp(rng.normal(0, .3))
            fin = rev * FIN_SHARE[c] * np.exp(rng.normal(0, .5))
            pnl = rng.normal(-rev * 1.1, rev * 4 + 30)
            pnl_month[i] += pnl
            day = int(rng.integers(1, MONTHS[m].days_in_month + 1))
            act.append((idx[i], m, ASSETS[c], int(k[c]), round(k[c] * 2600 * size[i] * np.exp(rng.normal(0, .4)), 2),
                        round(rev, 2), round(fin, 2), round(pnl, 2), day))
    loss_prev[:] = 0
    loss_prev[a] = (pnl_month[a] < -0.35 * dep0[a]).astype(float)
    e[a] += rng.normal(-0.07, .25, len(a))
    # money movements
    for i in a:
        mstart = MONTHS[m].start_time
        if rng.random() < 0.22:
            tx.append((idx[i], mstart + pd.Timedelta(days=int(rng.integers(0, 28))), "deposit", round(dep0[i] * rng.uniform(.2, .8), -1)))
        p_w = 0.55 if churn_next[i] else 0.07
        if rng.random() < p_w:
            tx.append((idx[i], mstart + pd.Timedelta(days=int(rng.integers(0, 28))), "withdrawal", round(dep0[i] * rng.uniform(.3, 1.0), -1)))
    # retention-call pilot: flags at the end of Mar-Aug 2025, 50/50 random split
    if MONTHS[m] >= pd.Period("2025-03", "M") and MONTHS[m] <= pd.Period("2025-08", "M"):
        prev = avg3[:, :2].mean(1)
        flag = alive & (m - ftm >= 3) & (prev >= 2) & (trades_full < 0.5 * prev) & (call_month < m - 3)
        for i in np.where(flag)[0]:
            grp = "call" if rng.random() < .5 else "control"
            outcome = None
            if grp == "call":
                call_month[i] = m + 1
                ans = rng.random() < .58
                call_answer[i] = ans
                outcome = "answered" if ans else "no_answer"
            calls.append((idx[i], str(MONTHS[m]), grp, outcome))

act = pd.DataFrame(act, columns=["ci", "m", "asset_class", "trades", "notional_eur", "spread_revenue_eur",
                                 "financing_revenue_eur", "client_pnl_eur", "day"])
act["client_id"] = cl.client_id.values[act.ci]
act["month"] = [str(MONTHS[m]) for m in act.m]
act["last_trade_date"] = [MONTHS[m].start_time + pd.Timedelta(days=d - 1) for m, d in zip(act.m, act.day)]
# first trade month: make sure the date does not precede the first trade date
ftd = cl.first_trade_date.values[act.ci]
act["last_trade_date"] = np.maximum(act.last_trade_date.values, ftd)
act = act[["client_id", "month", "asset_class", "trades", "notional_eur", "spread_revenue_eur",
           "financing_revenue_eur", "client_pnl_eur", "last_trade_date"]]

first_dep = cl.loc[funded & cl.first_deposit_date.notna(), ["client_id", "first_deposit_date", "dep0"]]
tx = pd.DataFrame(tx, columns=["ci", "txn_date", "txn_type", "amount"])
tx["client_id"] = cl.client_id.values[tx.ci]
tx = pd.concat([pd.DataFrame({"client_id": first_dep.client_id, "txn_date": first_dep.first_deposit_date,
                              "txn_type": "deposit", "amount": first_dep.dep0}),
                tx[["client_id", "txn_date", "txn_type", "amount"]]])
tx = tx[tx.txn_date <= END]
uk = cl.set_index("client_id").country.reindex(tx.client_id).values == "UK"
tx["currency"] = np.where(uk, "GBP", "EUR")
tx.loc[uk, "amount"] = (tx.loc[uk, "amount"] / 1.17).round(2)
tx = tx.sort_values("txn_date").reset_index(drop=True)
tx.insert(0, "txn_id", [f"T{i:07d}" for i in range(1, len(tx) + 1)])

calls = pd.DataFrame(calls, columns=["ci", "flag_month", "group", "call_outcome"])
calls.insert(0, "client_id", cl.client_id.values[calls.ci]); calls = calls.drop(columns="ci")

# marketing spend: cost per registration with noise, by month and channel
reg_mc = cl.groupby(["reg_m", "acquisition_channel"]).size()
spend = [(str(MONTHS[m]), c, round(n * CHANNELS[c][3] * rng.uniform(.85, 1.15), 2)) for (m, c), n in reg_mc.items()]
spend = pd.DataFrame(spend, columns=["month", "channel", "spend_eur"])

# ---------------------------------------------------------------- INJECTED ISSUES
# 1) 25 internal test accounts with trading activity
test = pd.DataFrame({"client_id": [f"TEST{i:03d}" for i in range(25)],
                     "registration_date": pd.Timestamp("2024-02-01"), "acquisition_channel": "organic",
                     "country": "UK", "age_band": "25-34", "experience": "experienced", "platform": "web",
                     "kyc_status": "approved", "kyc_approved_date": pd.Timestamp("2024-02-01"),
                     "first_deposit_date": pd.Timestamp("2024-02-02"), "first_trade_date": pd.Timestamp("2024-02-02")})
tact = act.sample(400, random_state=1).copy(); tact["client_id"] = rng.choice(test.client_id, 400)
tact["month"] = rng.choice([str(p) for p in MONTHS[13:]], 400)
tact["last_trade_date"] = [pd.Period(p).start_time + pd.Timedelta(days=3) for p in tact.month]
act = pd.concat([act, tact])
# 2) duplicate activity rows (double load)
act = pd.concat([act, act.sample(350, random_state=2)])
# 3) revenue keyed in cents (100x) on 15 rows
act = act.reset_index(drop=True)
cents = rng.choice(len(act), 15, replace=False)
act.loc[cents, "spread_revenue_eur"] = (act.loc[cents, "spread_revenue_eur"] * 100).round(2)
# 4) zero / negative trade counts on 40 rows
neg = rng.choice(len(act), 40, replace=False)
act.loc[neg, "trades"] = rng.choice([0, -1, -2], 40)
# 5) 18 rows dated a couple of months before the client's first trade (mis-keyed dates)
ft = cl.set_index("client_id").first_trade_date
ok = act.index[~act.client_id.str.startswith("TEST")]
early = rng.choice(ok, 18, replace=False)
act.loc[early, "last_trade_date"] = [ft[c] - pd.Timedelta(days=60) for c in act.loc[early, "client_id"]]
act.loc[early, "month"] = [str(pd.Period(d, "M")) for d in act.loc[early, "last_trade_date"]]
# 6) withdrawals keyed with a negative sign on 30 rows
w = tx.index[tx.txn_type == "withdrawal"]
sg = rng.choice(w, 30, replace=False); tx.loc[sg, "amount"] = -tx.loc[sg, "amount"]
# 7) duplicated marketing-spend rows (entered twice) for 8 month-channels
spend = pd.concat([spend, spend.sample(8, random_state=4)])
# 8) 60 countries missing
mc = rng.choice(N, 60, replace=False); cl.loc[mc, "country"] = None

out_cl = pd.concat([cl.drop(columns=["reg_m", "ctype", "dep0"]), test]).sample(frac=1, random_state=5)
for c in ["registration_date", "kyc_approved_date", "first_deposit_date", "first_trade_date"]:
    out_cl[c] = pd.to_datetime(out_cl[c]).dt.date
act["last_trade_date"] = pd.to_datetime(act.last_trade_date).dt.date
tx["txn_date"] = pd.to_datetime(tx.txn_date).dt.date
out_cl.to_csv(OUT / "clients.csv", index=False)
act.sample(frac=1, random_state=6).to_csv(OUT / "trading_activity.csv", index=False)
tx.to_csv(OUT / "transactions.csv", index=False)
spend.sample(frac=1, random_state=7).to_csv(OUT / "marketing_spend.csv", index=False)
calls.to_csv(OUT / "retention_calls.csv", index=False)
cl[["client_id", "ctype"]].rename(columns={"ctype": "hidden_client_type"}).to_csv(OUT.parent / "_hidden_client_types.csv", index=False)
pd.DataFrame({"month": [str(p) for p in MONTHS], "volatility_index": vol.round(3)}).to_csv(OUT / "market_volatility.csv", index=False)
print(f"clients {len(out_cl)}, funded {funded.sum()}, traded {F}, activity rows {len(act)}, txns {len(tx)}, calls {len(calls)}")
