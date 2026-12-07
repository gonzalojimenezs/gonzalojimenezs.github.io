"""Analysis for the Client Growth & Retention case study.
Reads the DuckDB model built by run_pipeline.py and writes outputs/*.csv, outputs/results.json
and outputs/dashboard_data.json (the pre-aggregated cube the interactive dashboard filters in the browser).
    python analysis/analysis.py"""
import json, os
from pathlib import Path
import duckdb, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
con = duckdb.connect("trading_clients.duckdb")
q = lambda s: con.sql(s).df()
R = {}

# ------------------------------------------------------------------ dashboard cube
months = pd.period_range("2023-01", "2025-12", freq="M").astype(str).tolist()
CH = ["paid_search", "affiliates", "social_ads", "organic", "webinars", "referral"]
CO = ["UK", "DE", "ES", "IT", "FR", "NL", "Unknown"]
AS = ["FX", "Indices", "Commodities", "Shares", "Crypto"]
mi = {m: i for i, m in enumerate(months)}
def mstr(s): return pd.to_datetime(s).dt.strftime("%Y-%m")

fun = q("SELECT * FROM mart_funnel"); fun["m"] = mstr(fun.month)
act = q("SELECT * FROM mart_activity").fillna(0); act["m"] = mstr(act.month)
ast = q("SELECT * FROM mart_asset_revenue"); ast["m"] = mstr(ast.month)
coh = q("SELECT * FROM mart_cohorts"); coh["q"] = pd.to_datetime(coh.cohort_q).dt.to_period("Q").astype(str)
csz = q("SELECT * FROM mart_cohort_sizes"); csz["q"] = pd.to_datetime(csz.cohort_q).dt.to_period("Q").astype(str)
spend = q("SELECT * FROM stg_spend"); spend["m"] = mstr(spend.month)
quarters = sorted(csz.q.unique())

# rows: [month_idx, channel_idx, country_idx, values...] -> compact arrays the browser can re-sum
cube = {"months": months, "channels": CH, "countries": CO, "assets": AS, "quarters": quarters,
        "funnel": [[mi[r.m], CH.index(r.channel), CO.index(r.country), int(r.registrations), int(r.kyc_approved), int(r.funded), int(r.first_trade)]
                   for r in fun.itertuples()],
        "activity": [[mi[r.m], CH.index(r.channel), CO.index(r.country), int(r.active_clients), int(r.trades), round(r.net_revenue_eur),
                      int(r.new_funded), round(r.deposits_eur), round(r.withdrawals_eur)] for r in act.itertuples() if r.m in mi],
        "assets_rev": [[mi[r.m], CH.index(r.channel), CO.index(r.country), AS.index(r.asset_class), round(r.net_revenue_eur)] for r in ast.itertuples()],
        "cohorts": [[quarters.index(r.q), CH.index(r.channel), CO.index(r.country), int(r.k), int(r.active_clients)] for r in coh.itertuples() if r.k <= 12],
        "cohort_sizes": [[quarters.index(r.q), CH.index(r.channel), CO.index(r.country), int(r.clients)] for r in csz.itertuples()],
        "spend": [[mi[r.m], CH.index(r.channel), round(r.spend_eur)] for r in spend.itertuples()]}
json.dump(cube, open(OUT / "dashboard_data.json", "w"), separators=(",", ":"))

# ------------------------------------------------------------------ headline numbers
R["registrations"] = int(fun.registrations.sum()); R["funded"] = int(fun.funded.sum())
R["first_trade"] = int(fun.first_trade.sum()); R["funding_rate"] = R["funded"] / R["registrations"]
R["revenue_total"] = float(act.net_revenue_eur.sum())
a_m = act.groupby("m")[["active_clients", "net_revenue_eur"]].sum()
R["active_dec_2025"] = int(a_m.loc["2025-12", "active_clients"]); R["active_dec_2023"] = int(a_m.loc["2023-12", "active_clients"])
R["revenue_2025"] = float(a_m.loc[a_m.index.str.startswith("2025"), "net_revenue_eur"].sum())
R["revenue_2024"] = float(a_m.loc[a_m.index.str.startswith("2024"), "net_revenue_eur"].sum())

# ------------------------------------------------------------------ channel economics (2023-24 cohorts, so 12 months are observed)
cm = q("""SELECT c.acquisition_channel AS channel, c.client_id, c.funded_month,
                 datediff('month', c.funded_month, f.month) AS k, f.net_revenue_eur
          FROM stg_clients c JOIN fct_client_month f USING (client_id)
          WHERE c.funded_month < DATE '2025-01-01'""")
fund24 = q("""SELECT acquisition_channel AS channel, count(*) AS registrations, count(first_deposit_date) AS funded
              FROM stg_clients WHERE reg_month < DATE '2025-01-01' GROUP BY ALL""").set_index("channel")
fc = q("""SELECT acquisition_channel AS channel, count(*) AS funded_clients FROM stg_clients
          WHERE funded_month < DATE '2025-01-01' GROUP BY ALL""").set_index("channel")
sp24 = spend[spend.m < "2025-01"].groupby("channel").spend_eur.sum()
rows = []
cum_curves = {}
for ch in CH:
    d = cm[cm.channel == ch]
    n = fc.funded_clients[ch]
    by_k = d[d.k <= 23].groupby("k").net_revenue_eur.sum().reindex(range(24), fill_value=0)
    # 2023 cohorts for the 24-month curve so every month is observed
    d23 = d[d.funded_month < pd.Timestamp("2024-01-01")]
    n23 = cm[(cm.channel == ch) & (cm.funded_month < pd.Timestamp("2024-01-01"))].client_id.nunique()
    n23 = q(f"SELECT count(*) AS n FROM stg_clients WHERE acquisition_channel='{ch}' AND funded_month < DATE '2024-01-01'").n[0]
    cum = (d23[d23.k <= 23].groupby("k").net_revenue_eur.sum().reindex(range(24), fill_value=0).cumsum() / n23)
    cum_curves[ch] = cum.round(1).tolist()
    cac = sp24[ch] / fund24.funded[ch]
    rev12 = d[d.k <= 11].net_revenue_eur.sum() / n
    payback = next((k + 1 for k, v in enumerate(cum) if v >= cac), None)
    rows.append(dict(channel=ch, registrations=int(fund24.registrations[ch]), funding_rate=fund24.funded[ch] / fund24.registrations[ch],
                     spend_eur=sp24[ch], cac_eur=cac, revenue_12m_per_funded=rev12, ltv_to_cac_12m=rev12 / cac,
                     payback_months=payback, share_of_funded=fc.funded_clients[ch] / fc.funded_clients.sum()))
ch_df = pd.DataFrame(rows); ch_df.to_csv(OUT / "channel_economics.csv", index=False)
pd.DataFrame(cum_curves).rename_axis("months_since_funding").to_csv(OUT / "cumulative_revenue_by_channel.csv")
R["channels"] = ch_df.round(4).to_dict("records")

# ------------------------------------------------------------------ retention curves (first-trade cohorts 2023-24)
ret = q("""SELECT c.acquisition_channel AS channel, datediff('month', c.first_trade_month, f.month) AS k, count(*) AS active
           FROM stg_clients c JOIN fct_client_month f USING (client_id)
           WHERE c.first_trade_month < DATE '2025-01-01' GROUP BY ALL""")
base = q("""SELECT acquisition_channel AS channel, count(*) AS n FROM stg_clients
            WHERE first_trade_month < DATE '2025-01-01' GROUP BY ALL""").set_index("channel").n
rc = ret[ret.k <= 12].pivot(index="k", columns="channel", values="active").div(base).round(4)[CH]
rc.to_csv(OUT / "retention_by_channel.csv")
allr = ret[ret.k <= 12].groupby("k").active.sum() / base.sum()
R["retention_m3_all"] = float(allr[3]); R["retention_m12_all"] = float(allr[12])
R["retention_m3"] = rc.loc[3].to_dict(); R["retention_m12"] = rc.loc[12].to_dict()

# ------------------------------------------------------------------ early behaviour: breadth in the first month (correlation, not cause)
eb = q("""SELECT c.client_id, f0.asset_classes AS ac0, f0.trades AS tr0,
                 EXISTS (SELECT 1 FROM fct_client_month f6 WHERE f6.client_id = c.client_id
                         AND f6.month = c.first_trade_month + INTERVAL 6 MONTH) AS active_m6
          FROM stg_clients c JOIN fct_client_month f0 ON f0.client_id = c.client_id AND f0.month = c.first_trade_month
          WHERE c.first_trade_month < DATE '2025-06-01'""")
eb["breadth"] = np.where(eb.ac0 >= 2, "2+ asset classes", "1 asset class")
eb_t = eb.groupby("breadth").agg(clients=("client_id", "size"), active_m6=("active_m6", "mean"))
eb_t.to_csv(OUT / "early_breadth_vs_m6.csv")
R["breadth"] = eb_t.round(4).reset_index().to_dict("records")

# ------------------------------------------------------------------ dormancy model
SQL3 = Path("sql/03_client_features.sql").read_text()
def snapshot(asof):
    t = "feat_" + asof.replace("-", "")
    con.execute(SQL3.replace("$table", t).replace("$asof", f"DATE '{asof}'"))
    d = q(f"SELECT * FROM {t}"); d["asof"] = asof; return d
train_dates = ["2023-12-31", "2024-03-31", "2024-06-30", "2024-09-30", "2024-12-31", "2025-03-31"]
train = pd.concat([snapshot(d) for d in train_dates]); test = snapshot("2025-09-30")
NUM = ["tenure_months", "trades_l3m", "trades_prev3m", "trade_trend", "active_months_l3m", "asset_classes_l3m",
       "revenue_l3m", "revenue_lifetime", "pnl_to_deposits_l3m", "days_since_last_trade",
       "deposits_l3m", "withdrawal_ratio_l3m", "net_funding_eur"]
CAT = ["acquisition_channel", "experience", "platform", "age_band"]
for d in (train, test):
    d[NUM] = d[NUM].astype(float).fillna(0)
    for c in ["trades_l3m", "trades_prev3m", "revenue_l3m", "revenue_lifetime", "deposits_l3m", "net_funding_eur"]:
        d[c + "_log"] = np.sign(d[c]) * np.log1p(np.abs(d[c]))
NUMX = [c + "_log" if c in ["trades_l3m", "trades_prev3m", "revenue_l3m", "revenue_lifetime", "deposits_l3m", "net_funding_eur"] else c for c in NUM]
pre = ColumnTransformer([("n", StandardScaler(), NUMX), ("c", OneHotEncoder(handle_unknown="ignore"), CAT)])
y, yt = train.dormant_next_3m, test.dormant_next_3m
logit = make_pipeline(pre, LogisticRegression(max_iter=2000, C=0.5)).fit(train[NUMX + CAT], y)
gbm = make_pipeline(ColumnTransformer([("n", "passthrough", NUMX), ("c", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT)]),
                    HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=300, random_state=0)).fit(train[NUMX + CAT], y)
p_l = logit.predict_proba(test[NUMX + CAT])[:, 1]; p_g = gbm.predict_proba(test[NUMX + CAT])[:, 1]
auc_l, auc_g = roc_auc_score(yt, p_l), roc_auc_score(yt, p_g)
auc_rec = roc_auc_score(yt, -test.trades_l3m)          # simple rule: least trading in the last 3 months first
# keep the simpler, explainable model unless boosting is clearly better
best, p = ("logistic", p_l) if auc_l >= auc_g - 0.01 else ("gradient_boosting", p_g)
model = logit if best == "logistic" else gbm
test["p_dormant"] = p
test["decile"] = pd.qcut(test.p_dormant.rank(method="first"), 10, labels=False)
cal = test.groupby("decile").agg(predicted=("p_dormant", "mean"), actual=("dormant_next_3m", "mean"), clients=("client_id", "size"))
cal.to_csv(OUT / "model_calibration_by_decile.csv")
top = test.decile == 9
R["model"] = dict(train_snapshots=train_dates, test_snapshot="2025-09-30", n_train=int(len(train)), n_test=int(len(test)),
                  base_rate_test=float(yt.mean()), auc_logistic=float(auc_l), auc_gbm=float(auc_g), auc_rule_low_trading=float(auc_rec),
                  chosen=best, brier=float(brier_score_loss(yt, p)),
                  top_decile_rate=float(test[top].dormant_next_3m.mean()),
                  top_decile_lift=float(test[top].dormant_next_3m.mean() / yt.mean()),
                  top3_deciles_capture=float(test[test.decile >= 7].dormant_next_3m.sum() / yt.sum()))
pi = permutation_importance(model, test[NUMX + CAT], yt, scoring="roc_auc", n_repeats=15, random_state=0)
imp = pd.DataFrame({"feature": NUMX + CAT, "auc_drop": pi.importances_mean}).sort_values("auc_drop", ascending=False)
imp.to_csv(OUT / "feature_importance.csv", index=False)
R["importance"] = imp.head(8).round(4).to_dict("records")
if best == "logistic":
    names = logit[0].get_feature_names_out(); coefs = logit[1].coef_[0]
    R["logit_coefs"] = {n: float(c) for n, c in zip(names, coefs)}

# ------------------------------------------------------------------ who to call: risk x value vs simpler rules
test["value_at_risk"] = test.p_dormant * test.revenue_l3m
test["lost_rev"] = test.revenue_l3m * test.dormant_next_3m          # quarterly revenue that actually went dormant
tot = test.lost_rev.sum()
rng = np.random.default_rng(0)
curves = {}
for name, score in [("Model: risk × value", test.value_at_risk), ("Model: risk only", test.p_dormant),
                    ("Rule: least trading", -test.trades_l3m + rng.random(len(test)) * 1e-6)]:
    o = test.loc[score.sort_values(ascending=False).index, "lost_rev"].cumsum().values / tot
    curves[name] = o
xs = np.linspace(0, 1, 21)
n = len(test)
cap = pd.DataFrame({"share_called": xs, **{k: [0 if x == 0 else v[int(round(x * n)) - 1] for x in xs] for k, v in curves.items()}})
cap["Random"] = xs
cap.to_csv(OUT / "call_targeting_capture.csv", index=False)
R["targeting"] = {k: float(cap.loc[cap.share_called.round(2) == 0.2, k].iloc[0]) for k in cap.columns if k != "share_called"}
R["revenue_at_risk_q"] = float(tot)

# ------------------------------------------------------------------ retention-call pilot (randomised)
pil = q("""SELECT r."group", r.call_outcome, r.client_id, r.flag_month,
                  EXISTS (SELECT 1 FROM fct_client_month f WHERE f.client_id = r.client_id
                          AND f.month > strptime(r.flag_month, '%Y-%m')::DATE
                          AND f.month <= strptime(r.flag_month, '%Y-%m')::DATE + INTERVAL 2 MONTH) AS active_next_2m,
                  coalesce((SELECT sum(net_revenue_eur) FROM fct_client_month f WHERE f.client_id = r.client_id
                          AND f.month > strptime(r.flag_month, '%Y-%m')::DATE
                          AND f.month <= strptime(r.flag_month, '%Y-%m')::DATE + INTERVAL 3 MONTH), 0) AS revenue_next_3m
           FROM raw_calls r JOIN stg_clients c USING (client_id)""")
g = pil.groupby("group").agg(n=("client_id", "size"), active=("active_next_2m", "mean"), rev=("revenue_next_3m", "mean"))
pc, pk = g.loc["call", "active"], g.loc["control", "active"]; nc, nk = g.loc["call", "n"], g.loc["control", "n"]
diff = pc - pk; se = np.sqrt(pc * (1 - pc) / nc + pk * (1 - pk) / nk)
answer = (pil[pil.group == "call"].call_outcome == "answered").mean()
rv = pil.groupby("group").revenue_next_3m
rdiff = rv.mean()["call"] - rv.mean()["control"]
rse = np.sqrt(rv.var()["call"] / nc + rv.var()["control"] / nk)
from math import erf, sqrt
pval = 2 * (1 - 0.5 * (1 + erf(abs(diff / se) / sqrt(2))))
R["pilot"] = dict(n_call=int(nc), n_control=int(nk), active_call=float(pc), active_control=float(pk), uplift=float(diff),
                  ci95=[float(diff - 1.96 * se), float(diff + 1.96 * se)], p_value=float(pval), answer_rate=float(answer),
                  uplift_if_answered=float(diff / answer), rev_uplift_3m=float(rdiff),
                  rev_ci95=[float(rdiff - 1.96 * rse), float(rdiff + 1.96 * rse)],
                  months=sorted(pil.flag_month.unique().tolist()))
g.to_csv(OUT / "retention_call_pilot.csv")

# check: the dormancy model ranks the hidden client types sensibly (validation only)
hid = pd.read_csv("data/_hidden_client_types.csv")
R["hidden_type_mean_risk"] = test.merge(hid).groupby("hidden_client_type").p_dormant.mean().round(3).to_dict()

json.dump(R, open(OUT / "results.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["model", "targeting", "pilot", "retention_m3_all", "retention_m12_all", "breadth", "hidden_type_mean_risk"]}, indent=1, default=float))
print(ch_df.round(3).to_string())
