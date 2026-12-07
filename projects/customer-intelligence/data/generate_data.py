"""
Synthetic data generator for the Customer Intelligence case study.

Creates a fictional European online home & lifestyle retailer with
customers, products, orders and order items (Jan 2023 - Dec 2025).
Every record is generated; no real person, company or employer data is used.

Behaviour is driven by hidden customer "archetypes" (not exported) so the
analysis has realistic structure to discover. Known data-quality problems
are injected on purpose (see INJECTED ISSUES below) so the SQL layer can
show how they are detected and handled.

Run:  python generate_data.py  -> writes CSVs to data/raw/
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
rng = np.random.default_rng(SEED)
OUT = Path(__file__).parent / "raw"
OUT.mkdir(parents=True, exist_ok=True)

START = pd.Timestamp("2023-01-01")
SIGNUP_END = pd.Timestamp("2025-09-30")
END = pd.Timestamp("2025-12-31")
N_CUSTOMERS = 12_000

# ---------------------------------------------------------------- products
CATEGORIES = {
    #             n,  median price, sigma, margin rate
    "Kitchen":   (60, 28, 0.55, 0.42),
    "Textiles":  (50, 35, 0.50, 0.55),
    "Decor":     (50, 22, 0.60, 0.60),
    "Lighting":  (30, 65, 0.50, 0.45),
    "Furniture": (30, 240, 0.55, 0.32),
    "Garden":    (20, 45, 0.60, 0.40),
}
cat_names = list(CATEGORIES)
rows = []
pid = 1
for cat, (n, med, sig, m) in CATEGORIES.items():
    for _ in range(n):
        price = round(float(np.exp(np.log(med) + rng.normal(0, sig))), 2)
        rows.append(dict(product_id=f"P{pid:04d}", category=cat,
                         list_price=max(price, 4.99),
                         margin_rate=round(float(np.clip(m + rng.normal(0, .05), .15, .75)), 3)))
        pid += 1
products = pd.DataFrame(rows)
prod_by_cat = {c: products[products.category == c] for c in cat_names}

# Category affinity: buying from one category raises the chance of a paired one
AFFINITY = {"Kitchen": "Textiles", "Textiles": "Decor", "Furniture": "Lighting",
            "Lighting": "Decor", "Decor": "Textiles", "Garden": "Furniture"}

# --------------------------------------------------------------- customers
CHANNELS = ["organic_search", "paid_social", "referral", "email_newsletter", "marketplace"]
CH_W = [0.30, 0.28, 0.10, 0.17, 0.15]
COUNTRIES = ["ES", "PT", "FR", "IT", "DE"]
CO_W = [0.42, 0.12, 0.18, 0.16, 0.12]
AGE = ["18-24", "25-34", "35-44", "45-54", "55+"]
AGE_W = [0.10, 0.30, 0.27, 0.19, 0.14]

ARCH = ["loyal", "regular", "occasional", "one_time", "deal_seeker"]
# archetype mix by acquisition channel (hidden driver)
MIX = {
    "organic_search":   [0.08, 0.22, 0.38, 0.26, 0.06],
    "paid_social":      [0.03, 0.13, 0.34, 0.40, 0.10],
    "referral":         [0.16, 0.30, 0.34, 0.16, 0.04],
    "email_newsletter": [0.10, 0.27, 0.36, 0.17, 0.10],
    "marketplace":      [0.04, 0.15, 0.33, 0.33, 0.15],
}
#               orders/month, monthly churn hazard, discount mean, return prob, items mean
BEHAVIOUR = {
    "loyal":       (0.55, 0.015, 0.05, 0.04, 2.2),
    "regular":     (0.28, 0.035, 0.07, 0.05, 1.8),
    "occasional":  (0.11, 0.050, 0.08, 0.06, 1.5),
    "one_time":    (0.02, 0.200, 0.10, 0.07, 1.3),
    "deal_seeker": (0.25, 0.060, 0.28, 0.13, 1.9),
}

span_days = (SIGNUP_END - START).days
# signups grow over time (business growth) with a Q4 bump
u = rng.random(N_CUSTOMERS) ** 0.85
signup = START + pd.to_timedelta((u * span_days).astype(int), unit="D")
channel = rng.choice(CHANNELS, N_CUSTOMERS, p=CH_W)
customers = pd.DataFrame({
    "customer_id": [f"C{i:06d}" for i in range(1, N_CUSTOMERS + 1)],
    "signup_date": signup,
    "country": rng.choice(COUNTRIES, N_CUSTOMERS, p=CO_W),
    "acquisition_channel": channel,
    "age_band": rng.choice(AGE, N_CUSTOMERS, p=AGE_W),
})
arche = np.array([rng.choice(ARCH, p=MIX[c]) for c in channel])
customers["loyalty_member"] = np.where(
    np.isin(arche, ["loyal", "regular"]), rng.random(N_CUSTOMERS) < 0.55,
    rng.random(N_CUSTOMERS) < 0.15)

SEASON = {1: .85, 2: .8, 3: .9, 4: .95, 5: 1.0, 6: .95, 7: .9, 8: .8,
          9: 1.0, 10: 1.05, 11: 1.6, 12: 1.3}

orders, items = [], []
oid = 1
months = pd.period_range(START, END, freq="M")
for i, c in customers.iterrows():
    a = arche[i]
    rate, hazard, disc_mu, ret_p, items_mu = BEHAVIOUR[a]
    rate *= float(np.exp(rng.normal(0, 0.35)))          # individual heterogeneity
    pref = rng.dirichlet(np.ones(len(cat_names)) * 0.6)  # category preference
    dates = [c.signup_date + pd.Timedelta(days=int(rng.integers(0, 4)))]  # first order
    alive = True
    for m in months:
        ms = m.to_timestamp()
        if ms < c.signup_date.to_period("M").to_timestamp() + pd.offsets.MonthBegin(1):
            continue
        if rng.random() < hazard:
            alive = False
        if not alive:
            break
        k = rng.poisson(rate * SEASON[m.month])
        for _ in range(k):
            d = ms + pd.Timedelta(days=int(rng.integers(0, m.days_in_month)))
            if d <= END:
                dates.append(d)
    for d in sorted(dates):
        if d > END:
            continue
        disc = float(np.clip(rng.normal(disc_mu + (0.08 if d.month == 11 else 0), 0.05), 0, 0.6))
        disc = round(disc * 20) / 20  # 5% steps
        r = rng.random()
        status = "returned" if r < ret_p else ("cancelled" if r < ret_p + 0.03 else "completed")
        orders.append((f"O{oid:07d}", c.customer_id, d.date(), rng.choice(["web", "app"], p=[.62, .38]),
                       disc, status))
        n_items = 1 + rng.poisson(items_mu - 1)
        last_cat = None
        for _ in range(n_items):
            if last_cat and rng.random() < 0.35:
                cat = AFFINITY[last_cat]
            else:
                cat = rng.choice(cat_names, p=pref)
            p = prod_by_cat[cat].sample(1, random_state=int(rng.integers(1e9))).iloc[0]
            q = 1 if cat == "Furniture" else int(1 + rng.poisson(0.3))
            items.append((f"O{oid:07d}", p.product_id, q, p.list_price))
            last_cat = cat
        oid += 1

orders = pd.DataFrame(orders, columns=["order_id", "customer_id", "order_date", "channel",
                                       "discount_pct", "status"])
items = pd.DataFrame(items, columns=["order_id", "product_id", "quantity", "unit_price"])
items.insert(0, "line_id", [f"L{i:08d}" for i in range(1, len(items) + 1)])

# ------------------------------------------------------- INJECTED ISSUES
# 1. 25 internal test accounts with orders (customer_id starts with 'TEST')
test = customers.sample(25, random_state=1).copy()
test["customer_id"] = [f"TEST{i:03d}" for i in range(25)]
customers = pd.concat([customers, test], ignore_index=True)
t_orders = orders.sample(60, random_state=2).copy()
t_orders["customer_id"] = rng.choice(test.customer_id, 60)
t_orders["order_id"] = [f"OT{i:06d}" for i in range(60)]
t_items = pd.DataFrame({"line_id": [f"LT{i:07d}" for i in range(60)], "order_id": t_orders.order_id,
                        "product_id": rng.choice(products.product_id, 60), "quantity": 1, "unit_price": 1.0})
orders = pd.concat([orders, t_orders], ignore_index=True)
items = pd.concat([items, t_items], ignore_index=True)
# 2. ~0.4% of orders duplicated (exact duplicate rows, e.g. a double export)
dup = orders.sample(frac=0.004, random_state=3)
orders = pd.concat([orders, dup], ignore_index=True)
# 3. ~1.5% of customers missing country
customers.loc[customers.sample(frac=0.015, random_state=4).index, "country"] = None
# 4. ~0.2% of order lines with zero / negative quantity
bad = items.sample(frac=0.002, random_state=5).index
items.loc[bad, "quantity"] = rng.choice([0, -1], len(bad))
# 5. 12 unit prices keyed in cents instead of euros (x100)
typo = items.sample(12, random_state=6).index
items.loc[typo, "unit_price"] = (items.loc[typo, "unit_price"] * 100).round(2)
# 6. ~0.3% of orders dated before the customer's signup (timezone/backfill bug)
sd = customers.set_index("customer_id").signup_date
early = orders.sample(frac=0.003, random_state=7).index
orders.loc[early, "order_date"] = [
    (sd[cid] - pd.Timedelta(days=int(rng.integers(1, 30)))).date() for cid in orders.loc[early, "customer_id"]]

orders = orders.sample(frac=1, random_state=8).reset_index(drop=True)  # source order is unsorted
customers["signup_date"] = customers.signup_date.dt.date
customers.to_csv(OUT / "customers.csv", index=False)
products.to_csv(OUT / "products.csv", index=False)
orders.to_csv(OUT / "orders.csv", index=False)
items.to_csv(OUT / "order_items.csv", index=False)
# hidden archetype kept only for validation of the segmentation (never used as a feature)
pd.DataFrame({"customer_id": customers.customer_id[:N_CUSTOMERS], "archetype": arche}).to_csv(
    OUT.parent / "_hidden_archetypes.csv", index=False)
print({k: len(v) for k, v in dict(customers=customers, products=products, orders=orders, items=items).items()})
