"""Policyholder retention analysis: book KPIs, lapse drivers, lapse-risk model, retention-call pilot.
Reads the DuckDB model built by run_pipeline.py, writes outputs/*.csv, outputs/results.json and
outputs/dashboard_data.json (the aggregates the interactive dashboard filters in the browser).
    python analysis/analysis.py"""
import json, os
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
con = duckdb.connect("insurance_retention.duckdb", read_only=True)
R = {}
rng = np.random.default_rng(0)

# ------------------------------------------------------------------ assumptions (one place to change them)
CALL_COST = 12.0          # EUR per retention call attempt (agent time)                    ASSUMPTION
MARGIN = 0.30             # share of a year's premium that is profit after claims & costs  ASSUMPTION
YEARS = 3                 # extra years a saved policy stays on the book                   ASSUMPTION
TRAIN_END = "2025-01-01"  # train on renewals before 2025, test on 2025 (out of time)

# ------------------------------------------------------------------ book KPIs (2025, whole book)
m = con.sql("SELECT * FROM cube_monthly").df()
m["year"] = pd.to_datetime(m.month).dt.year
y = m.groupby("year").agg(new_policies=("new_policies", "sum"), written=("new_premium", "sum"),
                          renewal_written=("renewal_premium", "sum"), earned=("earned_premium", "sum"),
                          claims=("claims_paid", "sum"))
y["written"] += y.renewal_written
y["loss_ratio"] = y.claims / y.earned
dec = m[pd.to_datetime(m.month).dt.month == 12].groupby("year").in_force.sum()
y["in_force_dec"] = dec
f = con.sql("SELECT * FROM fct_renewals").df()
f["renewal_date"] = pd.to_datetime(f.renewal_date)
ret = f.groupby("renewal_year").agg(due=("lapsed", "size"), lapse=("lapsed", "mean"))
y = y.join(ret)
y.to_csv(OUT / "book_by_year.csv")
R["book"] = {int(k): {c: float(v) for c, v in row.items()} for k, row in y.iterrows()}
R["renewals_total"] = int(len(f))
R["customers_total"] = int(con.execute("SELECT COUNT(*) FROM stg_customers").fetchall()[0][0])
R["policies_total"] = int(con.execute("SELECT COUNT(*) FROM stg_policies").fetchall()[0][0])
R["claims_total"] = int(con.execute("SELECT COUNT(*) FROM stg_claims").fetchall()[0][0])

# ------------------------------------------------------------------ lapse drivers (descriptive)
def rate(df, by):
    g = df.groupby(by).agg(renewals=("lapsed", "size"), lapse_rate=("lapsed", "mean"),
                           premium_due=("annual_premium", "sum"))
    return g.reset_index()
bands = [-1, .03, .07, .12, .20, 9]
labels = ["<3%", "3–7%", "7–12%", "12–20%", "20%+"]
f["chg_band"] = pd.cut(f.premium_change, bands, labels=labels, right=False)
f["holding"] = np.where(f.products_held >= 2, "multi", "single")
f["tenure"] = f.term_no.clip(upper=4)
drv = {
    "channel": rate(f, "channel"),
    "chg_band": rate(f.dropna(subset=["chg_band"]), "chg_band"),
    "holding": rate(f, "holding"),
    "tenure": rate(f, "tenure"),
    "claim": rate(f.assign(claim=np.select([f.poor_claim_experience == 1, f.claims_n > 0], ["poor", "ok"], "none")), "claim"),
    "product": rate(f, "product"),
}
for k, d in drv.items():
    d.to_csv(OUT / f"lapse_by_{k}.csv", index=False)
    R[f"lapse_by_{k}"] = {str(r[k]): float(r.lapse_rate) for _, r in d.iterrows()}
R["lapse_overall"] = float(f.lapsed.mean())
R["premium_lapsed_2025"] = float((f.annual_premium * f.lapsed)[f.renewal_year == 2025].sum())
# multi-product share of in-force customers by channel (cross-sell)
cs = con.sql("""
  SELECT p.channel, COUNT(DISTINCT p.customer_id) AS customers,
         COUNT(DISTINCT CASE WHEN n.k >= 2 THEN p.customer_id END) AS multi
  FROM stg_policies p JOIN stg_policy_status s USING (policy_id)
  JOIN (SELECT p2.customer_id, COUNT(*) k FROM stg_policies p2 JOIN stg_policy_status s2 USING (policy_id)
        WHERE s2.lapse_date IS NULL GROUP BY 1) n USING (customer_id)
  WHERE s.lapse_date IS NULL GROUP BY 1 ORDER BY 1""").df()
cs["multi_share"] = cs.multi / cs.customers
cs.to_csv(OUT / "multi_product_by_channel.csv", index=False)
R["multi_share_by_channel"] = dict(zip(cs.channel, cs.multi_share.astype(float)))

# ------------------------------------------------------------------ lapse-risk model
f["age_band"] = pd.cut(f.age, [0, 30, 45, 60, 120], labels=["<30", "30-44", "45-59", "60+"], right=False).astype(str)
f["chg_missing"] = f.premium_change.isna().astype(int)
f["chg"] = f.premium_change.fillna(f.premium_change.median())
f["chg_over3"] = (f.chg - .03).clip(lower=0)              # price reaction starts above ~3%
f["log_premium"] = np.log(f.annual_premium.fillna(f.annual_premium.median()))
f["first_renewal"] = (f.term_no == 1).astype(int)
f["long_tenure"] = (f.term_no >= 4).astype(int)
f["multi_product"] = (f.products_held >= 2).astype(int)
f["had_claim"] = (f.claims_n > 0).astype(int)
CAT = ["product", "channel", "region", "coverage", "payment_method", "age_band"]
NUM = ["chg", "chg_over3", "chg_missing", "log_premium", "first_renewal", "long_tenure", "multi_product",
       "had_claim", "poor_claim_experience"]
treated = f.pilot_group.eq("call")                         # calls change the outcome: never train/test on them
train = f[(f.renewal_date < TRAIN_END) & ~treated]
test = f[(f.renewal_date >= TRAIN_END) & ~treated]
pre = ColumnTransformer([("cat", OneHotEncoder(drop="first", handle_unknown="ignore"), CAT),
                         ("num", StandardScaler(), NUM)])
logit = make_pipeline(pre, LogisticRegression(max_iter=2000, C=1.0)).fit(train[CAT + NUM], train.lapsed)
gbm = make_pipeline(ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT)], remainder="passthrough"),
                    HistGradientBoostingClassifier(max_iter=300, learning_rate=.05, max_leaf_nodes=15,
                                                   l2_regularization=1.0, random_state=0)
                    ).fit(train[CAT + NUM], train.lapsed)
pl = logit.predict_proba(test[CAT + NUM])[:, 1]
pg = gbm.predict_proba(test[CAT + NUM])[:, 1]
# simple baseline a retention team could run without a model: price change only
base = roc_auc_score(test.lapsed, test.chg)
def top_capture(p, yv, q=.2):
    cut = np.quantile(p, 1 - q)
    return float(yv[p >= cut].sum() / yv.sum())
R["model"] = dict(train_n=int(len(train)), test_n=int(len(test)),
                  train_period="2022–2024", test_period="2025",
                  auc_logistic=float(roc_auc_score(test.lapsed, pl)), auc_gbm=float(roc_auc_score(test.lapsed, pg)),
                  auc_price_only=float(base),
                  brier_logistic=float(brier_score_loss(test.lapsed, pl)), brier_gbm=float(brier_score_loss(test.lapsed, pg)),
                  top20_capture_logistic=top_capture(pl, test.lapsed.values),
                  top20_capture_gbm=top_capture(pg, test.lapsed.values),
                  test_lapse_rate=float(test.lapsed.mean()))
# the two models score almost the same, so we keep the logistic model: explainable to a retention team
use = "logistic"
p_test = pl
dec = pd.DataFrame({"p": p_test, "y": test.lapsed.values})
dec["decile"] = 10 - pd.qcut(dec.p.rank(method="first"), 10, labels=False)    # 1 = highest risk
dd = dec.groupby("decile").agg(predicted=("p", "mean"), actual=("y", "mean"), n=("y", "size")).reset_index()
dd["lift"] = dd.actual / dec.y.mean()
dd.to_csv(OUT / "model_deciles.csv", index=False)
R["model"]["top_decile_lift"] = float(dd.lift.iloc[0])
# effects on the odds of lapsing (logistic, per one-hot level or per realistic step of a numeric)
lr = logit[-1]; names = logit[0].get_feature_names_out()
coef = dict(zip(names, lr.coef_[0]))
sc = logit[0].named_transformers_["num"]
sd = dict(zip(NUM, sc.scale_))
eff = {
    "Premium +10% at renewal (from 3%)": coef["num__chg"] * .10 / sd["chg"] + coef["num__chg_over3"] * .10 / sd["chg_over3"],
    "Holds 2+ products": coef["num__multi_product"] / sd["multi_product"],
    "First renewal": coef["num__first_renewal"] / sd["first_renewal"],
    "Poor claim experience": coef["num__poor_claim_experience"] / sd["poor_claim_experience"],
    "Direct online (vs bancassurance)": coef["cat__channel_direct_online"],
    "Tied agent (vs bancassurance)": coef["cat__channel_tied_agent"],
    "Pays monthly by card (vs annual debit)": coef["cat__payment_method_monthly_card"],
    "Age under 30 (vs 30–44)": coef["cat__age_band_<30"],
    "Life (vs home)": coef["cat__product_life"],
}
odds = pd.DataFrame({"driver": list(eff), "odds_ratio": np.exp(list(eff.values()))}).sort_values("odds_ratio", ascending=False)
odds.to_csv(OUT / "lapse_odds_ratios.csv", index=False)
R["odds_ratios"] = dict(zip(odds.driver, odds.odds_ratio.astype(float)))

# ------------------------------------------------------------------ retention-call pilot (randomised, 2025)
pil = f[f.pilot_group.notna()].copy()
pil["risk"] = logit.predict_proba(pil[CAT + NUM])[:, 1]
pil["band"] = pd.qcut(pil.risk, 4, labels=["Low", "Medium", "High", "Very high"])
def diff_ci(g):
    c, t = g[g.pilot_group == "control"].lapsed, g[g.pilot_group == "call"].lapsed
    d = c.mean() - t.mean()
    se = np.sqrt(c.var(ddof=1) / len(c) + t.var(ddof=1) / len(t))
    prem = g.annual_premium.mean()
    return pd.Series(dict(n_call=len(t), n_control=len(c), lapse_control=c.mean(), lapse_call=t.mean(),
                          saved_pts=d, lo=d - 1.96 * se, hi=d + 1.96 * se, avg_premium=prem, risk_mean=g.risk.mean(),
                          value_per_call=d * prem * MARGIN * YEARS - CALL_COST))
up = pil.groupby("band", observed=True).apply(diff_ci, include_groups=False).reset_index()
up.to_csv(OUT / "pilot_uplift_by_risk.csv", index=False)
tot = diff_ci(pil)
R["pilot"] = dict(n=int(len(pil)), n_call=int(tot.n_call), n_control=int(tot.n_control),
                  reached=float(pil[pil.pilot_group == "call"].reached.mean()),
                  lapse_control=float(tot.lapse_control), lapse_call=float(tot.lapse_call),
                  saved_pts=float(tot.saved_pts), lo=float(tot.lo), hi=float(tot.hi),
                  bands=[{k: (float(v) if not isinstance(v, str) else v) for k, v in r.items()} for r in up.to_dict("records")],
                  call_cost=CALL_COST, margin=MARGIN, years=YEARS)
# validation against the generator's hidden trait (never a feature)
hid = pd.read_csv("data/_hidden_traits.csv")
pv = pil.merge(hid, on="customer_id").groupby("band", observed=True).price_sensitive.mean()
R["pilot_hidden_price_sensitive"] = {str(k): float(v) for k, v in pv.items()}
# targeting plan: which bands are worth a call, scaled to a year of eligible renewals like the pilot's
worth = up[up.value_per_call > 0]
R["pilot"]["worth_bands"] = [str(b) for b in worth.band]
yr = pil.assign(m=pil.renewal_date.dt.month).m.nunique()
scale = 12 / yr
R["plan"] = dict(calls_all=float(len(pil) * scale),
                 value_all=float((up.value_per_call * (up.n_call + up.n_control)).sum() * scale),
                 calls_target=float((worth.n_call + worth.n_control).sum() * scale),
                 value_target=float((worth.value_per_call * (worth.n_call + worth.n_control)).sum() * scale))

# ------------------------------------------------------------------ dashboard data (compact)
cr = con.sql("SELECT * FROM cube_renewals").df()
dims = {k: sorted(set(cr[k]) | set(m[k] if k in m else [])) for k in ["product", "channel", "region"]}
def code(s, k): return s.map({v: i for i, v in enumerate(dims[k])})
cr_rows = []
for r in cr.itertuples():
    cr_rows.append([r.dim, r.val, int(r.renewal_year), dims["product"].index(r.product), dims["channel"].index(r.channel),
                    dims["region"].index(r.region), int(r.due), int(r.lapsed), round(float(r.prem_due or 0)), round(float(r.prem_lapsed or 0))])
mm = m.copy(); mm["mi"] = (pd.to_datetime(mm.month).dt.year - 2022) * 12 + pd.to_datetime(mm.month).dt.month - 1
mo_rows = [[int(r.mi), dims["product"].index(r.product), dims["channel"].index(r.channel), dims["region"].index(r.region),
            int(r.new_policies), round(r.new_premium), round(r.renewal_premium), round(r.earned_premium),
            int(r.in_force), int(r.claims_n), round(r.claims_paid)] for r in mm.itertuples()]
json.dump({"dims": dims, "renewals_cols": ["dim", "val", "year", "p", "c", "r", "due", "lapsed", "prem_due", "prem_lapsed"],
           "renewals": cr_rows,
           "monthly_cols": ["m", "p", "c", "r", "new", "new_prem", "ren_prem", "earned", "in_force", "claims_n", "claims_paid"],
           "monthly": mo_rows}, open(OUT / "dashboard_data.json", "w"), separators=(",", ":"))
cr.to_csv(OUT / "cube_renewals.csv", index=False); m.drop(columns="year").to_csv(OUT / "cube_monthly.csv", index=False)

json.dump(R, open(OUT / "results.json", "w"), indent=1, default=float)
print(json.dumps({k: R[k] for k in ["model", "pilot", "plan", "odds_ratios", "lapse_by_chg_band", "lapse_by_holding",
                                     "lapse_by_channel", "multi_share_by_channel", "pilot_hidden_price_sensitive"]}, indent=1, default=float))
