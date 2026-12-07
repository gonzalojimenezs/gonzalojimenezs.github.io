"""
Customer Intelligence analysis. Run after run_pipeline.py:
    python analysis/analysis.py
Reads the DuckDB model, writes result tables to outputs/ and a summary to outputs/results.json.
"""
import json, os
from pathlib import Path
import duckdb, numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score, roc_auc_score
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
con = duckdb.connect("customer_intelligence.duckdb")
R = {}  # results summary

# ------------------------------------------------------------ 1. value concentration
m = con.sql("SELECT * FROM mart_customers WHERE frequency > 0").df()
R["customers_total"] = int(con.sql("SELECT COUNT(*) FROM stg_customers").fetchall()[0][0])
R["customers_buying"] = len(m)
R["orders_completed"] = int(con.sql("SELECT COUNT(*) FROM fct_orders WHERE status='completed'").fetchall()[0][0])
R["net_revenue"] = round(float(m.net_revenue.sum()), 0)
R["gross_margin"] = round(float(m.gross_margin.sum()), 0)
v = np.sort(m.gross_margin.clip(lower=0).values)[::-1]
cum = np.cumsum(v) / v.sum()
pct = np.arange(1, len(v) + 1) / len(v)
R["margin_share_top10"] = round(float(cum[int(.1 * len(v)) - 1]), 3)
R["margin_share_top20"] = round(float(cum[int(.2 * len(v)) - 1]), 3)
R["share_one_order"] = round(float((m.frequency == 1).mean()), 3)
lorenz = pd.DataFrame({"customer_pct": pct, "margin_cum_share": cum}).iloc[::max(1, len(v)//100)]
lorenz.to_csv(OUT / "value_concentration.csv", index=False)

# ------------------------------------------------------------ 2. segmentation
feat_cols = ["log_frequency", "log_margin", "recency_days", "tenure_days", "avg_discount",
             "return_rate", "n_categories_bought"]
seg = m.copy()
seg["log_frequency"] = np.log1p(seg.frequency)
seg["log_margin"] = np.log1p(seg.gross_margin.clip(lower=0))
X = StandardScaler().fit_transform(seg[feat_cols])
sil = {}
for k in range(3, 9):
    km = KMeans(k, n_init=10, random_state=0).fit(X)
    sil[k] = round(float(silhouette_score(X, km.labels_, sample_size=4000, random_state=0)), 3)
R["silhouette_by_k"] = sil
K = 5  # chosen: close to best silhouette and gives segments a team can act on (see README)
km = KMeans(K, n_init=20, random_state=0).fit(X)
seg["cluster"] = km.labels_
# stability: refit on bootstrap samples, compare labels on full data
aris = []
for b in range(20):
    idx = np.random.default_rng(b).choice(len(X), len(X), replace=True)
    kb = KMeans(K, n_init=10, random_state=b).fit(X[idx])
    aris.append(adjusted_rand_score(km.labels_, kb.predict(X)))
R["segment_stability_ari_mean"] = round(float(np.mean(aris)), 3)
R["segment_stability_ari_min"] = round(float(np.min(aris)), 3)
R["segment_stability_runs_above_09"] = f"{sum(a > 0.9 for a in aris)}/{len(aris)}"

prof = seg.groupby("cluster").agg(
    customers=("customer_id", "size"), frequency=("frequency", "mean"),
    margin=("gross_margin", "mean"), recency=("recency_days", "median"),
    discount=("avg_discount", "mean"), return_rate=("return_rate", "mean"),
    categories=("n_categories_bought", "mean"), total_margin=("gross_margin", "sum"))
prof["share_customers"] = prof.customers / prof.customers.sum()
prof["share_margin"] = prof.total_margin / prof.total_margin.sum()

# name clusters from their profile (rules written after inspecting centroids)
def name(r):
    if r.discount > 0.18: return "Deal seekers"
    if r.return_rate > 0.20: return "High returners"
    if r.frequency >= 5: return "Core repeat buyers"
    if r.recency >= 500: return "Lapsed one-time buyers"
    return "Recent low-frequency buyers"
prof["segment"] = prof.apply(name, axis=1)
assert prof.segment.is_unique, prof
seg["segment"] = seg.cluster.map(prof.segment)
prof = prof.sort_values("margin", ascending=False)
prof.round(3).to_csv(OUT / "segment_profiles.csv")
seg[["customer_id", "segment"]].to_csv(OUT / "customer_segments.csv", index=False)
# validation against the generator's hidden archetypes (possible only because data is synthetic)
hid = pd.read_csv("data/_hidden_archetypes.csv")
R["segment_vs_hidden_ari"] = round(float(adjusted_rand_score(
    hid.set_index("customer_id").loc[seg.customer_id, "archetype"], seg.segment)), 3)
pd.crosstab(seg.segment, hid.set_index("customer_id").loc[seg.customer_id, "archetype"].values).to_csv(
    OUT / "segment_vs_hidden_archetype.csv")
R["segments"] = prof[["segment", "customers", "share_customers", "share_margin", "frequency",
                      "margin", "recency", "discount", "return_rate", "categories"]].round(3).to_dict("records")

# ------------------------------------------------------------ 3. retention by channel
cs = con.sql("""
  SELECT s.acquisition_channel, a.month_k, COUNT(DISTINCT a.customer_id)::DOUBLE AS active
  FROM (SELECT customer_id, acquisition_channel, cohort_month FROM cohort_sizes) s
  JOIN (SELECT DISTINCT o.customer_id,
          datediff('month', date_trunc('month', f.first), date_trunc('month', o.order_date)) AS month_k
        FROM fct_orders o JOIN (SELECT customer_id, MIN(order_date) AS first FROM fct_orders
                                WHERE status='completed' GROUP BY 1) f USING (customer_id)
        WHERE o.status='completed') a USING (customer_id)
  WHERE s.cohort_month <= DATE '2024-12-01'          -- cohorts with >= 12 months of follow-up
  GROUP BY 1, 2 ORDER BY 1, 2""").df()
sizes = con.sql("""SELECT acquisition_channel, COUNT(*)::DOUBLE n FROM cohort_sizes
                   WHERE cohort_month <= DATE '2024-12-01' GROUP BY 1""").df().set_index("acquisition_channel").n
cs["rate"] = cs.active / cs.acquisition_channel.map(sizes)
curve = cs[(cs.month_k >= 1) & (cs.month_k <= 12)].pivot(index="month_k", columns="acquisition_channel", values="rate").fillna(0)
curve.round(4).to_csv(OUT / "retention_curves_by_channel.csv")
# 12-month repeat rate: share of customers with a 2nd completed order within 365 days of first
rep = con.sql("""
  WITH o AS (SELECT customer_id, order_date, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) rn
             FROM fct_orders WHERE status='completed'),
  f AS (SELECT customer_id, MAX(CASE WHEN rn=1 THEN order_date END) d1, MAX(CASE WHEN rn=2 THEN order_date END) d2 FROM o GROUP BY 1)
  SELECT c.acquisition_channel, COUNT(*) n,
         AVG(CASE WHEN d2 IS NOT NULL AND d2 - d1 <= 365 THEN 1 ELSE 0 END) repeat_12m
  FROM f JOIN stg_customers c USING (customer_id)
  WHERE d1 <= DATE '2024-12-31' GROUP BY 1 ORDER BY repeat_12m DESC""").df()
rep.round(4).to_csv(OUT / "repeat_rate_by_channel.csv", index=False)
R["repeat_12m_by_channel"] = rep.round(3).to_dict("records")
R["repeat_12m_overall"] = round(float(np.average(rep.repeat_12m, weights=rep.n)), 3)

# ------------------------------------------------------------ 4. CLTV proxy (observed 24-month margin)
cl = con.sql("""
  WITH f AS (SELECT customer_id, MIN(order_date) first FROM fct_orders WHERE status='completed' GROUP BY 1)
  SELECT c.acquisition_channel, COUNT(DISTINCT f.customer_id) n,
         SUM(CASE WHEN o.order_date < f.first + INTERVAL 24 MONTH THEN o.gross_margin ELSE 0 END) / COUNT(DISTINCT f.customer_id) margin_24m,
         SUM(CASE WHEN o.order_date < f.first + INTERVAL 12 MONTH THEN o.gross_margin ELSE 0 END) / COUNT(DISTINCT f.customer_id) margin_12m,
         SUM(CASE WHEN o.order_date = f.first THEN o.gross_margin ELSE 0 END) / COUNT(DISTINCT f.customer_id) margin_first
  FROM f JOIN fct_orders o USING (customer_id) JOIN stg_customers c USING (customer_id)
  WHERE o.status='completed' AND f.first <= DATE '2023-12-31'
  GROUP BY 1 ORDER BY margin_24m DESC""").df()
cl.round(2).to_csv(OUT / "cltv_proxy_by_channel.csv", index=False)
R["cltv_24m_by_channel"] = cl.round(1).to_dict("records")

# bootstrap 90% interval for the 24-month margin per channel (are the gaps real?)
cust24 = con.sql("""
  WITH f AS (SELECT customer_id, MIN(order_date) first FROM fct_orders WHERE status='completed' GROUP BY 1)
  SELECT c.acquisition_channel, f.customer_id,
         SUM(CASE WHEN o.order_date < f.first + INTERVAL 24 MONTH THEN o.gross_margin ELSE 0 END) m24
  FROM f JOIN fct_orders o USING (customer_id) JOIN stg_customers c USING (customer_id)
  WHERE o.status='completed' AND f.first <= DATE '2023-12-31' GROUP BY 1, 2""").df()
ci = {}
for ch, g in cust24.groupby("acquisition_channel"):
    r = np.random.default_rng(0)
    bs = [r.choice(g.m24.values, len(g)).mean() for _ in range(1000)]
    ci[ch] = [round(float(np.percentile(bs, 5)), 1), round(float(np.percentile(bs, 95)), 1)]
R["cltv_24m_ci90"] = ci

# ------------------------------------------------------------ 5. retention signal backtest
tmpl = Path("sql/03_customer_features.sql").read_text()
def features(asof, table):
    con.execute(tmpl.replace("$table", table).replace("$asof", f"DATE '{asof}'"))
    return con.sql(f"SELECT * FROM {table}").df()
def label(asof, horizon_end):
    return con.sql(f"""SELECT DISTINCT customer_id FROM fct_orders WHERE status='completed'
                       AND order_date > DATE '{asof}' AND order_date <= DATE '{horizon_end}'""").df().customer_id
def build(asof, end, table):
    f = features(asof, table)
    f = f[f.orders_last_12m > 0].copy()          # customers active in the last 12 months
    f["lapsed"] = (~f.customer_id.isin(label(asof, end))).astype(int)
    f["gap_ratio"] = f.recency_days / f.median_gap_days.fillna(f.recency_days.median()).clip(lower=14)
    f["trend"] = f.orders_last_12m - f.orders_prev_12m
    f["log_frequency"] = np.log1p(f.frequency)
    return f
train = build("2024-12-31", "2025-06-30", "feat_2024h2")
test = build("2025-06-30", "2025-12-31", "feat_2025h1")
cols = ["recency_days", "gap_ratio", "trend", "log_frequency", "avg_discount", "return_rate", "n_categories_bought", "tenure_days"]
sc = StandardScaler().fit(train[cols])
lr = LogisticRegression(max_iter=1000).fit(sc.transform(train[cols]), train.lapsed)
p = lr.predict_proba(sc.transform(test[cols]))[:, 1]
auc_model = roc_auc_score(test.lapsed, p)
auc_recency = roc_auc_score(test.lapsed, test.recency_days)
# transparent rule: flag if no order for > 2x the customer's usual gap, or > 150 days for 1-order customers
rule = ((test.gap_ratio > 2) & (test.frequency > 1)) | ((test.frequency == 1) & (test.recency_days > 150))
base = test.lapsed.mean()
top = test.assign(p=p).nlargest(int(.2 * len(test)), "p")
R["retention_backtest"] = dict(
    train_asof="2024-12-31", test_asof="2025-06-30", horizon_months=6,
    n_test=len(test), base_lapse_rate=round(float(base), 3),
    auc_logistic=round(float(auc_model), 3), auc_recency_only=round(float(auc_recency), 3),
    rule_flagged_share=round(float(rule.mean()), 3),
    rule_precision=round(float(test.lapsed[rule].mean()), 3),
    rule_recall=round(float(rule[test.lapsed == 1].mean()), 3),
    model_top20_precision=round(float(top.lapsed.mean()), 3),
    rule_lapse_unflagged=round(float(test.lapsed[~rule].mean()), 3),
    coefficients=dict(zip(cols, np.round(lr.coef_[0], 3).tolist())))
# lapse rate by gap-ratio band for the chart
bands = pd.cut(test.gap_ratio, [0, 0.5, 1, 1.5, 2, 3, 5, np.inf], labels=["<0.5", "0.5-1", "1-1.5", "1.5-2", "2-3", "3-5", "5+"])
gb = test[test.frequency > 1].groupby(bands, observed=True).lapsed.agg(["mean", "size"]).reset_index()
gb.columns = ["gap_ratio_band", "lapse_rate", "customers"]
gb.round(4).to_csv(OUT / "lapse_rate_by_gap_ratio.csv", index=False)

# ------------------------------------------------------------ 6. cross-sell affinity
cc = con.sql("""SELECT DISTINCT o.customer_id, i.category FROM fct_orders o JOIN stg_order_items i USING (order_id)
                WHERE o.status='completed'""").df()
mat = pd.crosstab(cc.customer_id, cc.category).clip(upper=1)
n = len(mat); sup = mat.mean()
pairs = []
for a in mat.columns:
    for b in mat.columns:
        if a == b: continue
        both = (mat[a] & mat[b]).mean()
        pairs.append(dict(if_bought=a, also_bought=b, confidence=both / sup[a], lift=both / (sup[a] * sup[b]),
                          customers_a_not_b=int(((mat[a] == 1) & (mat[b] == 0)).sum())))
pairs = pd.DataFrame(pairs).sort_values("lift", ascending=False)
pairs.round(3).to_csv(OUT / "category_affinity.csv", index=False)
R["category_affinity_top"] = pairs.head(6).round(3).to_dict("records")
R["category_lift_matrix"] = pairs.pivot(index="if_bought", columns="also_bought", values="lift").round(2).fillna(0).to_dict()
R["single_category_share"] = round(float((mat.sum(axis=1) == 1).mean()), 3)

json.dump(R, open(OUT / "results.json", "w"), indent=2, default=str)
print(json.dumps(R, indent=1, default=str))
