"""Free-Month Experiment: the statistics.
Reads fct_users from free_month.duckdb (built by run_pipeline.py) and writes outputs/*.csv,
outputs/results.json (every number on the page) and outputs/dashboard_data.json.

    python analysis/analysis.py
"""
import json, os
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT = Path("outputs"); OUT.mkdir(exist_ok=True)
con = duckdb.connect("free_month.duckdb", read_only=True)
f = con.sql("SELECT * FROM fct_users").df()
srm_mart = con.sql("SELECT * FROM mart_srm").df()
curve = con.sql("SELECT * FROM mart_revenue_curve").df()
rng = np.random.default_rng(2026)
R = {}
Z = stats.norm.ppf(0.975)
EXPS = ["beginner", "some", "experienced"]
f["B"] = (f.variant == "B").astype(int)

# ------------------------------------------------------------------ 1. the plan (written before launch)
# Baseline and spread come from February 2026 sign-ups (assumption: the pre-period is not part of this dataset).
plan = dict(baseline=0.33, mde_pp=0.02, alpha=0.05, power=0.80, rev_sd=40.0, rev_mde=1.5, daily_signups=1000)
za, zb = stats.norm.ppf(1 - plan["alpha"] / 2), stats.norm.ppf(plan["power"])
p1, p2 = plan["baseline"], plan["baseline"] + plan["mde_pp"]
n_conv = (za * np.sqrt(2 * ((p1 + p2) / 2) * (1 - (p1 + p2) / 2)) + zb * np.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p2 - p1) ** 2
n_rev = 2 * (za + zb) ** 2 * plan["rev_sd"] ** 2 / plan["rev_mde"] ** 2
plan.update(n_per_arm_conversion=int(np.ceil(n_conv)), n_per_arm_revenue=int(np.ceil(n_rev)))
plan["days_needed"] = int(np.ceil(2 * max(n_conv, n_rev) / plan["daily_signups"]))
plan["days_planned"] = 28
R["plan"] = plan

# ------------------------------------------------------------------ 2. sample-ratio mismatch
def srm_p(a, b):
    return float(stats.chisquare([a, b]).pvalue)
nA, nB = int((f.variant == "A").sum()), int((f.variant == "B").sum())
eA, eB = int(f[f.variant == "A"].exposed.sum()), int(f[f.variant == "B"].exposed.sum())
s = srm_mart.copy()
s["bug"] = (s.app_version == "4.12") & s.exp_day.between(2, 9)
clean = s[~s.bug].groupby("variant")[["assigned", "exposed"]].sum()
bugv = s[s.bug].groupby("variant")[["assigned", "exposed"]].sum()
R["srm"] = dict(assigned_A=nA, assigned_B=nB, p_assigned=srm_p(nA, nB),
                exposed_A=eA, exposed_B=eB, share_B_exposed=eB / (eA + eB), p_exposed=srm_p(eA, eB),
                exposed_clean_A=int(clean.exposed["A"]), exposed_clean_B=int(clean.exposed["B"]),
                p_exposed_clean=srm_p(clean.exposed["A"], clean.exposed["B"]),
                bug_assigned_B=int(bugv.assigned["B"]), bug_exposed_B=int(bugv.exposed["B"]),
                bug_exposed_rate_B=float(bugv.exposed["B"] / bugv.assigned["B"]),
                bug_exposed_rate_A=float(bugv.exposed["A"] / bugv.assigned["A"]))
by_ver = s.groupby(["app_version", "variant"])[["assigned", "exposed"]].sum().unstack()
srm_ver = pd.DataFrame({"assigned_A": by_ver.assigned.A, "assigned_B": by_ver.assigned.B,
                        "exposed_A": by_ver.exposed.A, "exposed_B": by_ver.exposed.B})
srm_ver["share_B_exposed"] = srm_ver.exposed_B / (srm_ver.exposed_A + srm_ver.exposed_B)
srm_ver["p_value"] = [srm_p(a, b) for a, b in zip(srm_ver.exposed_A, srm_ver.exposed_B)]
srm_ver.round(5).to_csv(OUT / "srm_by_app_version.csv")
daily = s.groupby(["exp_day", "variant"])[["assigned", "exposed"]].sum().unstack()
srm_daily = pd.DataFrame({"share_B_assigned": daily.assigned.B / daily.assigned.sum(axis=1),
                          "share_B_exposed": daily.exposed.B / daily.exposed.sum(axis=1)})
srm_daily.round(4).to_csv(OUT / "srm_daily.csv")

# ------------------------------------------------------------------ 3. results, intention to treat
cap = float(f.revenue_90d.quantile(0.99))
f["rev_w"] = f.revenue_90d.clip(upper=cap)
R["winsor_cap"] = cap
METRICS = {"kyc_approved": "bin", "funded_14d": "bin", "first_trade_14d": "bin", "active_d61_90": "bin", "rev_w": "num"}

def diff(d, col):
    a, b = d[d.variant == "A"][col], d[d.variant == "B"][col]
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    dd = b.mean() - a.mean()
    return dict(A=float(a.mean()), B=float(b.mean()), diff=float(dd), lo=float(dd - Z * se), hi=float(dd + Z * se),
                rel=float(dd / a.mean()) if a.mean() else None, p=float(2 * stats.norm.sf(abs(dd / se))), se=float(se),
                nA=int(len(a)), nB=int(len(b)))

res = {m: diff(f, m) for m in METRICS}
fd = f[f.funded_ever == 1]
res["first_deposit_median"] = dict(A=float(fd[fd.variant == "A"].first_deposit_eur.median()),
                                   B=float(fd[fd.variant == "B"].first_deposit_eur.median()),
                                   p=float(stats.mannwhitneyu(fd[fd.variant == "A"].first_deposit_eur, fd[fd.variant == "B"].first_deposit_eur).pvalue))
R["results"] = res
seg = []
for e in EXPS:
    d = f[f.experience == e]
    for m in METRICS:
        seg.append(dict(experience=e, metric=m, **diff(d, m)))
seg = pd.DataFrame(seg)
seg.round(5).to_csv(OUT / "results_by_experience.csv", index=False)
pd.DataFrame([dict(metric=m, **v) for m, v in res.items() if m in METRICS]).round(5).to_csv(OUT / "results_overall.csv", index=False)

# exposure-based ("what the dashboard tool showed") vs assignment-based
fe = f[f.exposed == 1]
R["exposure_based"] = {m: diff(fe, m) for m in ["funded_14d", "rev_w"]}

# ------------------------------------------------------------------ 4. regression adjustment (pre-treatment covariates)
COV = ["experience", "deposit_intent", "platform", "channel", "country"]
def ols(d, y, extra=None):
    X = pd.get_dummies(d[COV], drop_first=True, dtype=float)
    X.insert(0, "B", d.B.astype(float))
    if extra is not None:
        for k, v in extra.items(): X[k] = v
    X.insert(0, "const", 1.0)
    Xv, yv = X.to_numpy(), d[y].to_numpy(float)
    XtX = np.linalg.inv(Xv.T @ Xv)
    beta = XtX @ Xv.T @ yv
    u = yv - Xv @ beta
    n, k = Xv.shape
    V = XtX @ (Xv.T * u ** 2) @ Xv @ XtX * n / (n - k)            # HC1 robust
    return pd.Series(beta, X.columns), pd.DataFrame(V, X.columns, X.columns)

adj = {}
for m in ["funded_14d", "rev_w"]:
    rows = []
    for e in ["all"] + EXPS:
        d = f if e == "all" else f[f.experience == e]
        b, V = ols(d, m)
        se = float(np.sqrt(V.loc["B", "B"]))
        raw = diff(d, m)
        rows.append(dict(segment=e, diff=float(b["B"]), lo=float(b["B"] - Z * se), hi=float(b["B"] + Z * se), se=se,
                         p=float(2 * stats.norm.sf(abs(b["B"] / se))), raw_diff=raw["diff"], raw_lo=raw["lo"], raw_hi=raw["hi"],
                         raw_se=raw["se"], ci_narrower=float(1 - se / raw["se"]), prob_B_better=float(stats.norm.cdf(b["B"] / se)),
                         n=int(len(d))))
    adj[m] = rows
    pd.DataFrame(rows).round(5).to_csv(OUT / f"adjusted_{m}.csv", index=False)
R["adjusted"] = adj
# interaction test: does the revenue effect differ by experience? (pre-registered segment)
b, V = ols(f, "rev_w", extra={"B_some": f.B * (f.experience == "some"), "B_exp": f.B * (f.experience == "experienced")})
idx = ["B_some", "B_exp"]; bb = b[idx].to_numpy(); W = float(bb @ np.linalg.inv(V.loc[idx, idx].to_numpy()) @ bb)
R["interaction"] = dict(wald=W, p=float(stats.chi2.sf(W, 2)))

# ------------------------------------------------------------------ 5. peeking: daily look at the cumulative result
NDAY = int(f.exp_day.max()) + 1
n_by_day = f.groupby("exp_day").size().reindex(range(NDAY)).cumsum().to_numpy()
t_frac = n_by_day / n_by_day[-1]
# sequential boundary c / sqrt(t): calibrate c by simulation so that 28 daily looks keep 5% false positives
sims = 40000
inc = rng.standard_normal((sims, NDAY)) * np.sqrt(np.diff(np.r_[0, t_frac]))
W_ = inc.cumsum(1); zpath = W_ / np.sqrt(t_frac)
cs = np.linspace(1.9, 3.5, 161)
fp = np.array([(np.abs(zpath) * np.sqrt(t_frac) > c).any(1).mean() for c in cs])
c_bound = float(cs[np.argmin(np.abs(fp - 0.05))])
R["seq"] = dict(c=c_bound, naive_fp_daily=float((np.abs(zpath) > Z).any(1).mean()))
look = []
for d_ in range(NDAY):
    dd = f[f.exp_day <= d_]
    r1, r2 = diff(dd, "funded_14d"), diff(dd, "rev_w")
    bound = c_bound / np.sqrt(t_frac[d_])
    look.append(dict(day=d_ + 1, n=len(dd), f_diff=r1["diff"], f_lo=r1["lo"], f_hi=r1["hi"], f_z=r1["diff"] / r1["se"], f_p=r1["p"],
                     r_diff=r2["diff"], r_lo=r2["lo"], r_hi=r2["hi"], r_z=r2["diff"] / r2["se"], r_p=r2["p"], bound=float(bound)))
look = pd.DataFrame(look)
look.round(5).to_csv(OUT / "daily_looks.csv", index=False)
R["peek"] = dict(first_day_funded_sig=int(look[look.f_p < .05].day.min()),
                 first_day_funded_seq=int(look[np.abs(look.f_z) > look.bound].day.min()),
                 day3=look.iloc[2][["f_diff", "f_p", "r_diff", "r_p", "n"]].to_dict())
# A/A test on real control users: split A at random 2,000 times and peek daily
A = f[f.variant == "A"].reset_index(drop=True)
y = A.funded_14d.to_numpy(float); day_ix = A.exp_day.to_numpy()
ever_naive = ever_seq = end_sig = 0
NS = 2000
for _ in range(NS):
    g = rng.random(len(A)) < .5
    s1 = np.bincount(day_ix[g], y[g], NDAY).cumsum(); n1 = np.bincount(day_ix[g], minlength=NDAY).cumsum()
    s0 = np.bincount(day_ix[~g], y[~g], NDAY).cumsum(); n0 = np.bincount(day_ix[~g], minlength=NDAY).cumsum()
    p1_, p0_ = s1 / n1, s0 / n0; pp = (s1 + s0) / (n1 + n0)
    z = (p1_ - p0_) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n0))
    ever_naive += (np.abs(z) > Z).any(); end_sig += abs(z[-1]) > Z
    ever_seq += (np.abs(z) > c_bound / np.sqrt(t_frac)).any()
R["aa"] = dict(sims=NS, fp_end=end_sig / NS, fp_daily_peek=ever_naive / NS, fp_sequential=ever_seq / NS)

# ------------------------------------------------------------------ 6. revenue curve and payback
ns = f.groupby(["variant", "experience"]).size()
cv = curve.pivot_table(index="day_since_signup", columns=["variant", "experience"], values="revenue_eur", aggfunc="sum").reindex(range(90)).fillna(0).cumsum()
per = cv / ns
per_all = cv.T.groupby(level=0).sum().T / f.groupby("variant").size()
rc = pd.DataFrame({"day": range(1, 91)})
for v in "AB":
    rc[f"all_{v}"] = per_all[v].to_numpy()
    for e in EXPS: rc[f"{e}_{v}"] = per[(v, e)].to_numpy()
rc.round(4).to_csv(OUT / "revenue_curve.csv", index=False)
def crossover(e):
    g = rc[f"{e}_B"] - rc[f"{e}_A"]
    neg = g[g < 0]
    if g.iloc[-1] <= 0: return None
    after = g.index[(g > 0) & (g.index > (neg.index.max() if len(neg) else -1))]
    return int(rc.day[after.min()])
R["breakeven_day"] = {e: crossover(e) for e in EXPS + ["all"]}
R["curve_end"] = {k: float(rc[k].iloc[-1]) for k in rc.columns if k != "day"}
# where B loses money: commission given away in the free month vs extra clients
R["free_month_commission_lost"] = float(f[f.variant == "B"].shape[0])  # placeholder overwritten below
fm = curve[curve.day_since_signup < 90].groupby(["variant", "experience"]).commission_eur.sum() / ns
R["commission_per_signup"] = {f"{v}_{e}": float(fm[(v, e)]) for v in "AB" for e in EXPS}
del R["free_month_commission_lost"]

# ------------------------------------------------------------------ 7. decision and size of the prize
per_month = 30 / NDAY
beg = f[f.experience == "beginner"]
adj_rev = {r["segment"]: r for r in adj["rev_w"]}
adj_fun = {r["segment"]: r for r in adj["funded_14d"]}
R["impact"] = dict(beginner_signups_month=float(len(beg) * per_month),
                   extra_funded_beginners_month=float(len(beg) * per_month * adj_fun["beginner"]["diff"]),
                   beginner_rev_month=float(len(beg) * per_month * adj_rev["beginner"]["diff"]),
                   others_rev_month_if_shipped=float(sum(len(f[f.experience == e]) * per_month * adj_rev[e]["diff"] for e in ["some", "experienced"])),
                   all_rev_month_if_shipped=float(len(f) * per_month * adj_rev["all"]["diff"]))
R["n_users"] = int(len(f)); R["n_days"] = NDAY
R["signups_per_day"] = float(len(f) / NDAY)
R["mix"] = f.experience.value_counts(normalize=True).to_dict()
R["dq_findings"] = pd.read_csv(OUT / "dq_findings.csv").iloc[0].to_dict()

# ------------------------------------------------------------------ 8. dashboard data
cube = f.groupby(["exp_day", "variant", "experience", "platform"]).agg(
    n=("user_id", "size"), ex=("exposed", "sum"), kyc=("kyc_approved", "sum"), f14=("funded_14d", "sum"),
    t14=("first_trade_14d", "sum"), a90=("active_d61_90", "sum"), rev=("rev_w", "sum"),
    rev2=("rev_w", lambda x: float((x ** 2).sum()))).reset_index()
dash = dict(
    days=[str((pd.Timestamp("2026-03-02") + pd.Timedelta(days=i)).date()) for i in range(NDAY)],
    exps=EXPS, plats=["ios", "android", "web"],
    cols=["day", "v", "e", "p", "n", "ex", "kyc", "f14", "t14", "a90", "rev", "rev2"],
    rows=[[int(r.exp_day), 0 if r.variant == "A" else 1, EXPS.index(r.experience), ["ios", "android", "web"].index(r.platform),
           int(r.n), int(r.ex), int(r.kyc), int(r.f14), int(r.t14), int(r.a90), round(float(r.rev), 2), round(float(r.rev2), 1)]
          for r in cube.itertuples()],
    curve={k: [round(v, 3) for v in rc[k]] for k in rc.columns if k != "day"},
    srm=[[int(r.exp_day), r.variant, r.platform, r.app_version, int(r.assigned), int(r.exposed)] for r in srm_mart.itertuples()],
    c=c_bound, cap=round(cap, 2), tfrac=[round(x, 5) for x in t_frac])
(OUT / "dashboard_data.json").write_text(json.dumps(dash, separators=(",", ":")))
(OUT / "results.json").write_text(json.dumps(R, indent=1, default=float))
print(json.dumps(R, indent=1, default=float)[:6000])
