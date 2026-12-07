"""Builds the bilingual Client Growth & Retention case-study page from outputs/.
Every number in the text comes from outputs/results.json or the output CSVs.
    python analysis/build_page.py [output.html]     (default: ../trading-client-growth.html)"""
import json, sys, os
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
R = json.load(open("outputs/results.json"))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "trading-client-growth.html"
ES = {}
CH = {"paid_search": ("Paid search", "Búsqueda de pago"), "affiliates": ("Affiliates", "Afiliados"),
      "social_ads": ("Social ads", "Anuncios en redes"), "organic": ("Organic", "Orgánico"),
      "webinars": ("Webinars", "Webinars"), "referral": ("Referral", "Recomendación")}

def P(v, d=0): return f"{v*100:.{d}f}%"
def Pes(v, d=0): return P(v, d).replace(".", ",")
def n_en(v): return f"{v:,.0f}"
def n_es(v): return f"{v:,.0f}".replace(",", ".")
def eur_en(v): return f"€{v:,.0f}"
def eur_es(v): return f"{n_es(v)} €"
def dec(v, d=2): return f"{v:.{d}f}", f"{v:.{d}f}".replace(".", ",")

def E(key, en, es, tag="p", cls=None):
    ES[key] = es
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}">{en}</{tag}>'
def T(key, en, es, **a):
    ES[key] = es
    at = " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<text {at} data-i18n="{key}">{en}</text>'
def X(s, **a):
    at = " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in a.items())
    return f'<text {at}>{s}</text>'
def svg(w, h, body, label): return f'<svg class="ci-chart" viewBox="0 0 {w} {h}" role="img" aria-label="{label}">{body}</svg>'
def tag_assume(): return E("tc_assume", "ASSUMPTION", "SUPUESTO", "span", "ci-tag")
def fig(num, ten, tes, body, cen, ces, data=None):
    dl = (f'<a class="ci-data" href="trading-client-growth/outputs/{data}" download>' + E("tc_dl", "Data (CSV) ↓", "Datos (CSV) ↓", "span") + "</a>") if data else ""
    return (f'<figure class="ci-fig"><figcaption><span class="ci-fignum">FIG {num}</span>' + E(f"tc_f{num}_t", ten, tes, "strong")
            + "</figcaption>" + body + E(f"tc_f{num}_c", cen, ces, "p", "ci-cap") + dl + "</figure>")
def legend(items, x0=0, y=10):
    g, x = "", x0
    for cls, key, en, es, w in items:
        g += f'<rect class="{cls}" x="{x}" y="{y-8}" width="10" height="10" rx="2"/>' + T(key, en, es, x=x + 15, y=y + 1)
        x += w
    return g

_m0, _m1 = pd.Period(R["pilot"]["months"][0]), pd.Period(R["pilot"]["months"][-1])
MES = ["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
MO_EN = (_m0.strftime("%B"), _m1.strftime("%B %Y"))
MO_ES = (MES[_m0.month-1], f"{MES[_m1.month-1]} de {_m1.year}")
ch = pd.DataFrame(R["channels"]).set_index("channel")
M, PL, TG = R["model"], R["pilot"], R["targeting"]
aff, ref = ch.loc["affiliates"], ch.loc["referral"]
spend_share_aff = ch.spend_eur["affiliates"] / ch.spend_eur.sum()
b1, b2 = R["breadth"][0], R["breadth"][1]

# ------------------------------------------------------------------ static charts
def dumbbell():
    order = ch.sort_values("ltv_to_cac_12m").index.tolist()
    W, rh, L, Tp = 640, 40, 130, 34
    H = Tp + rh * len(order) + 26; pw = W - L - 165
    mx = 750; sx = lambda v: L + v / mx * pw
    g = legend([("s2", "tc_lg_cac", "Cost per funded client", "Coste por cliente fondeado", 190),
                ("s1", "tc_lg_rev", "Revenue per funded client, first 12 months", "Ingreso por cliente fondeado, primeros 12 meses", 300)], L)
    for v in range(0, 751, 250):
        g += f'<line class="grid" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{Tp-6}" y2="{H-24}"/>' + X(f"€{v}", x=f"{sx(v):.1f}", y=H - 10, text_anchor="middle")
    for i, c in enumerate(order):
        r = ch.loc[c]; y = Tp + i * rh + rh / 2
        g += T(f"tc_ch_{c}", CH[c][0], CH[c][1], x=0, y=y + 4, class_="lbl")
        g += f'<line class="conn" x1="{sx(r.cac_eur):.1f}" x2="{sx(r.revenue_12m_per_funded):.1f}" y1="{y}" y2="{y}"/>'
        g += f'<circle class="dot s2" cx="{sx(r.cac_eur):.1f}" cy="{y}" r="6"><title>{CH[c][0]}: cost per funded client €{r.cac_eur:.0f}</title></circle>'
        g += f'<circle class="dot s1" cx="{sx(r.revenue_12m_per_funded):.1f}" cy="{y}" r="6"><title>{CH[c][0]}: 12-month revenue per funded client €{r.revenue_12m_per_funded:.0f}</title></circle>'
        ES[f"tc_pb_{c}"] = f"{dec(r.ltv_to_cac_12m,1)[1]}× · recupera en {int(r.payback_months)} m"
        g += f'<text x="{W}" y="{y+4}" text-anchor="end" class="strong" data-i18n="tc_pb_{c}">{r.ltv_to_cac_12m:.1f}× · payback {int(r.payback_months)} mo</text>'
    return svg(W, H, g, "Cost per funded client vs 12-month revenue per funded client, by channel")

def retention():
    rc = pd.read_csv("outputs/retention_by_channel.csv", index_col=0)
    W, H, L, B, Tp, Rr = 640, 270, 44, 34, 30, 110
    pw, ph = W - L - Rr, H - Tp - B
    sx = lambda k: L + k / 12 * pw; sy = lambda v: Tp + (1 - v) * ph
    g = ""
    for v in (0, .25, .5, .75, 1):
        g += f'<line class="grid" x1="{L}" x2="{W-Rr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(f"{int(v*100)}%", x=L - 8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for k in range(0, 13, 3): g += X(str(k), x=f"{sx(k):.1f}", y=H - B + 16, text_anchor="middle")
    g += T("tc_c2_x", "Months after first trade", "Meses tras la primera operación", x=L + pw / 2, y=H - 2, text_anchor="middle")
    hi = {"referral": "l1", "affiliates": "l2"}
    for c in [c for c in rc.columns if c not in hi] + list(hi):
        cls = hi.get(c, "lm")
        d = " ".join(f"{'M' if k == 0 else 'L'}{sx(k):.1f},{sy(v):.1f}" for k, v in rc[c].items())
        g += f'<path class="line {cls}" d="{d}"><title>{CH[c][0]}: {rc[c][12]:.0%} still trading at month 12</title></path>'
    lab = [(c, rc[c][12]) for c in hi]
    for c, v in lab:
        g += f'<circle class="dot {hi[c].replace("l","s")}" cx="{sx(12):.1f}" cy="{sy(v):.1f}" r="4"/>'
        ES[f"tc_c2_{c}"] = f"{CH[c][1]} {Pes(v)}"
        g += f'<text x="{sx(12)+10:.1f}" y="{sy(v)+4:.1f}" class="strong" data-i18n="tc_c2_{c}">{CH[c][0]} {P(v)}</text>'
    others = rc.drop(columns=list(hi)).iloc[-1]
    g += T("tc_c2_oth", f"Other channels {P(others.min())}–{P(others.max())}", f"Otros canales {Pes(others.min())}–{Pes(others.max())}",
           x=f"{sx(12)+10:.1f}", y=f"{sy(others.mean())+4:.1f}")
    return svg(W, H, g, "Share of clients still trading by months since first trade, by channel")

def breadth():
    W, H, L = 640, 120, 170
    pw = W - L - 70; g = ""
    for i, (b, en, es) in enumerate([(b1, "1 asset class", "1 clase de activo"), (b2, "2+ asset classes", "2+ clases de activo")]):
        y = 14 + i * 50; w = pw * b["active_m6"]
        g += T(f"tc_c3_l{i}", en, es, x=0, y=y + 15, class_="lbl")
        g += f'<rect class="bar {"s1" if i else "s2"}" x="{L}" y="{y}" width="{w:.1f}" height="22" rx="3"><title>{en} in first month: {b["active_m6"]:.0%} still trading at month 6 ({b["clients"]:,} clients)</title></rect>'
        ES[f"tc_c3_v{i}"] = f"{Pes(b['active_m6'])} · {n_es(b['clients'])} clientes"
        g += f'<text x="{L+w+8:.1f}" y="{y+15}" class="strong" data-i18n="tc_c3_v{i}">{P(b["active_m6"])} · {n_en(b["clients"])} clients</text>'
    return svg(W, H, g, "Share still trading at month 6 by number of asset classes traded in the first month")

def auc_bars():
    items = [("tc_m_rule", "Rule: least trading in last 3 months", "Regla: menos operaciones en 3 meses", M["auc_rule_low_trading"], "mbar"),
             ("tc_m_log", "Logistic regression (chosen)", "Regresión logística (elegida)", M["auc_logistic"], "bar s1"),
             ("tc_m_gbm", "Gradient boosting", "Gradient boosting", M["auc_gbm"], "mbar")]
    W, L = 640, 250; pw = W - L - 50; H = 14 + 34 * 3 + 20
    sx = lambda v: L + (v - .5) / .5 * pw; g = ""
    for v in (.5, .6, .7, .8, .9, 1):
        g += f'<line class="grid" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="6" y2="{H-20}"/>' + X(dec(v, 1)[0], x=f"{sx(v):.1f}", y=H - 6, text_anchor="middle")
    for i, (k, en, es, v, cls) in enumerate(items):
        y = 10 + i * 34
        g += T(k, en, es, x=0, y=y + 15, class_="lbl")
        g += f'<rect class="{cls}" x="{L}" y="{y}" width="{sx(v)-L:.1f}" height="20" rx="3"><title>{en}: AUC {v:.3f}</title></rect>'
        g += X(dec(v)[0], x=f"{sx(v)+7:.1f}", y=y + 14, class_="strong")
    return svg(W, H, g, "Out-of-time AUC of the dormancy models")

def calib():
    c = pd.read_csv("outputs/model_calibration_by_decile.csv")
    W, H, L, B, Tp, Rr = 640, 250, 44, 34, 24, 20
    pw, ph = W - L - Rr, H - Tp - B
    sx = lambda d: L + (d + .5) / 10 * pw; mx = .6; sy = lambda v: Tp + (1 - v / mx) * ph
    g = legend([("sw2", "tc_c5_lp", "Predicted", "Previsto", 100), ("sw1", "tc_c5_la", "Actual", "Real", 100)], L, 8)
    for v in (0, .2, .4, .6):
        g += f'<line class="grid" x1="{L}" x2="{W-Rr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(f"{int(v*100)}%", x=L - 8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for r in c.itertuples():
        x = sx(r.decile)
        g += f'<rect class="bar s1" x="{x-14:.1f}" y="{sy(r.actual):.1f}" width="28" height="{sy(0)-sy(r.actual):.1f}" rx="3"><title>Decile {r.decile+1}: {r.actual:.1%} actually went dormant, model said {r.predicted:.1%}</title></rect>'
        g += f'<line class="l2 line" x1="{x-18:.1f}" x2="{x+18:.1f}" y1="{sy(r.predicted):.1f}" y2="{sy(r.predicted):.1f}" style="stroke-width:3"/>'
        g += X(str(r.decile + 1), x=f"{x:.1f}", y=H - B + 16, text_anchor="middle")
    g += T("tc_c5_x", "Risk decile (1 = lowest predicted risk, 10 = highest)", "Decil de riesgo (1 = menor riesgo previsto, 10 = mayor)", x=L + pw / 2, y=H - 2, text_anchor="middle")
    return svg(W, H, g, "Predicted vs actual dormancy rate by risk decile")

FEAT = {"revenue_lifetime_log": ("Lifetime revenue", "Ingresos acumulados"), "trades_l3m_log": ("Trades, last 3 months", "Operaciones, últimos 3 meses"),
        "withdrawal_ratio_l3m": ("Withdrawals ÷ deposits, last 3 months", "Retiradas ÷ depósitos, últimos 3 meses"),
        "tenure_months": ("Months since first trade", "Meses desde la primera operación"), "acquisition_channel": ("Acquisition channel", "Canal de captación"),
        "active_months_l3m": ("Active months, last 3", "Meses activos, últimos 3"), "revenue_l3m_log": ("Revenue, last 3 months", "Ingresos, últimos 3 meses"),
        "experience": ("Self-declared experience", "Experiencia declarada"), "pnl_to_deposits_l3m": ("Client P&L ÷ deposits, last 3 months", "P&G del cliente ÷ depósitos, 3 meses"),
        "trade_trend": ("Trading trend vs prior 3 months", "Tendencia vs 3 meses anteriores"), "trades_prev3m_log": ("Trades, prior 3 months", "Operaciones, 3 meses anteriores"),
        "net_funding_eur_log": ("Net funding", "Fondeo neto"), "days_since_last_trade": ("Days since last trade", "Días desde la última operación"),
        "deposits_l3m_log": ("Deposits, last 3 months", "Depósitos, últimos 3 meses"), "asset_classes_l3m": ("Asset classes, last 3 months", "Clases de activo, 3 meses"),
        "platform": ("Platform", "Plataforma"), "age_band": ("Age band", "Tramo de edad")}
def importance():
    imp = R["importance"][:7]
    W, L, rh = 640, 250, 30; H = rh * len(imp) + 26; pw = W - L - 60; mx = max(i["auc_drop"] for i in imp)
    g = ""
    for i, it in enumerate(imp):
        y = 4 + i * rh; w = pw * it["auc_drop"] / mx; en, es = FEAT.get(it["feature"], (it["feature"], it["feature"]))
        g += T(f"tc_fi_{i}", en, es, x=0, y=y + 14, class_="lbl")
        g += f'<rect class="bar s1" x="{L}" y="{y}" width="{w:.1f}" height="18" rx="3"><title>{en}: AUC falls by {it["auc_drop"]:.3f} when shuffled</title></rect>'
        g += X(f"{it['auc_drop']:.3f}", x=f"{L+w+7:.1f}", y=y + 13, class_="strong")
    g += T("tc_fi_x", "Drop in AUC when the feature is shuffled (permutation importance, test set)", "Caída del AUC al barajar la variable (importancia por permutación, test)", x=0, y=H - 4)
    return svg(W, H, g, "Permutation importance of the top features")

def capture():
    c = pd.read_csv("outputs/call_targeting_capture.csv")
    W, H, L, B, Tp, Rr = 640, 290, 44, 34, 14, 150
    pw, ph = W - L - Rr, H - Tp - B
    sx = lambda v: L + v * pw; sy = lambda v: Tp + (1 - v) * ph
    g = ""
    for v in (0, .25, .5, .75, 1):
        g += f'<line class="grid" x1="{L}" x2="{W-Rr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(f"{int(v*100)}%", x=L - 8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
        g += X(f"{int(v*100)}%", x=f"{sx(v):.1f}", y=H - B + 16, text_anchor="middle")
    g += T("tc_c7_x", "Share of active clients called, highest score first", "% de clientes activos llamados, de mayor a menor puntuación", x=L + pw / 2, y=H - 2, text_anchor="middle")
    g += f'<line class="ref" x1="{sx(0)}" y1="{sy(0)}" x2="{sx(1)}" y2="{sy(1)}"/>'
    g += f'<line class="guide" x1="{sx(.2):.1f}" x2="{sx(.2):.1f}" y1="{sy(0)}" y2="{sy(TG["Model: risk × value"]):.1f}"/>'
    series = [("Model: risk × value", "l1", "s1", "tc_c7_a", "Model: risk × value", "Modelo: riesgo × valor"),
              ("Model: risk only", "l3", "s3", "tc_c7_b", "Model: risk only", "Modelo: solo riesgo"),
              ("Rule: least trading", "l2", "s2", "tc_c7_c", "Rule: least trading", "Regla: menos operaciones")]
    ends = []
    for col, lc, sc, k, en, es in series:
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(x):.1f},{sy(y):.1f}" for i, (x, y) in enumerate(zip(c.share_called, c[col])))
        g += f'<path class="line {lc}" d="{d}"><title>{en}: {TG[col]:.0%} of revenue at risk reached with 20% of calls</title></path>'
        g += f'<circle class="dot {sc}" cx="{sx(.2):.1f}" cy="{sy(TG[col]):.1f}" r="5"><title>{en}: {TG[col]:.0%} at 20% called</title></circle>'
        ends.append((c[col].iloc[-6], k, en, es, sc, TG[col]))
    # direct labels on the right at the 20% value, spaced apart
    ys = sorted([(sy(v), k, en, es, sc, v) for _, k, en, es, sc, v in ends])
    last = -99
    for y, k, en, es, sc, v in ys:
        y = max(y, last + 16); last = y
        ES[k] = f"{es}: {Pes(v)}"
        g += f'<rect class="{sc}" x="{W-Rr+12}" y="{y-8:.1f}" width="10" height="10" rx="2"/><text x="{W-Rr+27}" y="{y+1:.1f}" class="strong" data-i18n="{k}">{en}: {P(v)}</text>'
    g += T("tc_c7_r", "Random: 20%", "Al azar: 20%", x=W - Rr + 27, y=f"{max(sy(.2), last+16)+1:.1f}")
    return svg(W, H, g, "Share of revenue at risk reached by share of clients called, three targeting methods")

def pilot():
    W, H, L = 640, 150, 170; pw = W - L - 70
    g = ""
    for i, (k, en, es, v, n, cls) in enumerate([("tc_c8_k", "Control (no call)", "Control (sin llamada)", PL["active_control"], PL["n_control"], "mbar"),
                                               ("tc_c8_c", "Call group", "Grupo con llamada", PL["active_call"], PL["n_call"], "bar s1")]):
        y = 10 + i * 40; w = pw * v
        g += T(k, en, es, x=0, y=y + 15, class_="lbl")
        g += f'<rect class="{cls}" x="{L}" y="{y}" width="{w:.1f}" height="22" rx="3"><title>{en}: {v:.1%} traded in the next 2 months (n={n})</title></rect>'
        ES[k + "v"] = f"{Pes(v,1)} · n = {n}"
        g += f'<text x="{L+w+8:.1f}" y="{y+15}" class="strong" data-i18n="{k}v">{P(v,1)} · n = {n}</text>'
    lo, hi = PL["ci95"]; sxd = lambda v: L + (v + .02) / .12 * pw
    y = 118
    g += T("tc_c8_u", "Uplift (95% CI)", "Mejora (IC 95%)", x=0, y=y + 4, class_="lbl")
    g += f'<line class="zero" x1="{sxd(0):.1f}" x2="{sxd(0):.1f}" y1="{y-12}" y2="{y+12}"/>' + X("0", x=f"{sxd(0):.1f}", y=y + 26, text_anchor="middle")
    g += f'<line class="ci-whisk" x1="{sxd(lo):.1f}" x2="{sxd(hi):.1f}" y1="{y}" y2="{y}"/>'
    g += f'<circle class="dot s1" cx="{sxd(PL["uplift"]):.1f}" cy="{y}" r="6"><title>Uplift {PL["uplift"]*100:+.1f} pp, 95% CI {lo*100:+.1f} to {hi*100:+.1f} pp</title></circle>'
    ES["tc_c8_uv"] = f"{PL['uplift']*100:+.1f} pp ({lo*100:+.1f} a {hi*100:+.1f})".replace(".", ",")
    g += f'<text x="{sxd(hi)+10:.1f}" y="{y+4}" class="strong" data-i18n="tc_c8_uv">{PL["uplift"]*100:+.1f} pp ({lo*100:+.1f} to {hi*100:+.1f})</text>'
    return svg(W, H, g, "Retention-call pilot: share still trading in call vs control group")

# ------------------------------------------------------------------ text blocks
kpis = [("tc_k1", n_en(R["registrations"]), n_es(R["registrations"]), "synthetic registrations, 2023–2025", "registros sintéticos, 2023–2025"),
        ("tc_k2", P(R["retention_m3_all"]), Pes(R["retention_m3_all"]), "of new traders still trading 3 months later", "de los nuevos traders sigue operando 3 meses después"),
        ("tc_k3", P(spend_share_aff), Pes(spend_share_aff), "of marketing spend went to affiliates, the slowest payback", "de la inversión en marketing fue a afiliados, el canal que más tarda en recuperarse"),
        ("tc_k4", P(TG["Model: risk × value"]), Pes(TG["Model: risk × value"]), "of revenue at risk reached by calling the model's top 20%", "de los ingresos en riesgo, llamando al 20% que prioriza el modelo")]
kpi_html = '<div class="ci-kpis">' + "".join(f'<div><b data-i18n="{k}_v">{ve}</b>' + E(k, le, ls, "span") + "</div>" for k, ve, vs, le, ls in kpis) + "</div>"
for k, ve, vs, le, ls in kpis: ES[k + "_v"] = vs

dq = pd.read_csv("outputs/dq_results.csv")
dq_names = {
 "duplicate_activity_rows": ("Duplicate activity rows (double load)", "Filas de actividad duplicadas (doble carga)", "Removed", "Eliminadas"),
 "test_account_activity": ("Trading by internal test accounts", "Operativa de cuentas de prueba internas", "Excluded", "Excluida"),
 "non_positive_trade_counts": ("Zero or negative trade counts", "Número de operaciones cero o negativo", "Excluded", "Excluidas"),
 "revenue_keyed_in_cents": ("Revenue keyed in cents (100× too high)", "Ingresos introducidos en céntimos (100× más altos)", "Divided by 100", "Divididos entre 100"),
 "activity_before_first_trade": ("Activity dated before the client's first trade", "Actividad con fecha anterior a la primera operación", "Excluded", "Excluida"),
 "negative_withdrawal_amounts": ("Withdrawals keyed with a minus sign", "Retiradas introducidas con signo negativo", "Sign fixed", "Signo corregido"),
 "duplicate_spend_rows": ("Marketing spend entered twice", "Inversión en marketing introducida dos veces", "De-duplicated", "Deduplicada"),
 "clients_missing_country": ("Clients with no country", "Clientes sin país", "Kept as “Unknown”", "Se mantienen como «Desconocido»"),
 "activity_without_client": ("Activity for clients that don't exist", "Actividad de clientes inexistentes", "None found", "Ninguna"),
 "trades_without_funding": ("Clients who traded without a deposit", "Clientes que operaron sin depósito", "None found", "Ninguno"),
}
rows = ""
for r in dq.itertuples():
    en, es, hen, hes = dq_names[r.check_name]
    rows += (f'<tr><td data-i18n="tc_dq_{r.check_name}">{en}</td><td class="num">{n_en(r.found_in_raw)}</td>'
             f'<td class="num">{r.remaining_in_model}</td><td data-i18n="tc_dqh_{r.check_name}">{hen}</td></tr>')
    ES[f"tc_dq_{r.check_name}"] = es; ES[f"tc_dqh_{r.check_name}"] = hes
dq_table = ('<div class="ci-table-wrap"><table class="ci-table"><thead><tr>' + E("tc_th1", "Check", "Comprobación", "th")
            + E("tc_th2", "Found in raw data", "En datos brutos", "th", "num") + E("tc_th3", "Left in model", "Quedan en el modelo", "th", "num")
            + E("tc_th4", "Handling", "Tratamiento", "th") + f"</tr></thead><tbody>{rows}</tbody></table></div>")

def slide(n, key, h_en, h_es, big, body_en, body_es, so_en, so_es, chart=""):
    bg = '<div class="tcg-big">' + "".join(f'<div><b data-i18n="{key}_b{i}">{ve}</b>' + E(f"{key}_bl{i}", le, ls, "span") + "</div>"
                                            for i, (ve, vs, le, ls) in enumerate(big)) + "</div>"
    for i, (ve, vs, le, ls) in enumerate(big): ES[f"{key}_b{i}"] = vs
    return (f'<article class="tcg-slide"><span class="snum">{n:02d} / 04</span>' + E(key + "_h", h_en, h_es, "h3") + bg
            + E(key + "_p", body_en, body_es) + chart + '<div class="so">' + E(key + "_so", so_en, so_es) + "</div></article>")

slides = (
 slide(1, "tc_s1", "Growth is real, but four in ten new traders have vanished by month three.",
       "El crecimiento es real, pero cuatro de cada diez nuevos traders se han esfumado al tercer mes.",
       [(n_en(R["active_dec_2025"]), n_es(R["active_dec_2025"]), "active traders, Dec 2025", "traders activos, dic 2025"),
        (n_en(R["active_dec_2023"]), n_es(R["active_dec_2023"]), "active traders, Dec 2023", "traders activos, dic 2023"),
        (P(1 - R["retention_m3_all"]), Pes(1 - R["retention_m3_all"]), "stop trading within 3 months", "dejan de operar en 3 meses")],
       f"Active traders grew {R['active_dec_2025']/R['active_dec_2023']-1:.0%} in two years and 2025 revenue was {R['revenue_2025']/R['revenue_2024']-1:.0%} above 2024. Almost all of that came from adding new clients: only {P(R['retention_m12_all'])} of a cohort is still trading after a year.",
       f"Los traders activos crecieron un {Pes(R['active_dec_2025']/R['active_dec_2023']-1)} en dos años y los ingresos de 2025 superaron en un {Pes(R['revenue_2025']/R['revenue_2024']-1)} a los de 2024. Casi todo vino de captar clientes nuevos: solo el {Pes(R['retention_m12_all'])} de una cohorte sigue operando al cabo de un año.",
       "So what: every point of early retention is worth more than another acquisition campaign. The first 90 days are where to act.",
       "Conclusión: cada punto de retención temprana vale más que otra campaña de captación. Hay que actuar en los primeros 90 días."),
 slide(2, "tc_s2", "Affiliates take the biggest share of spend and pay back the slowest.",
       "Los afiliados se llevan la mayor parte de la inversión y son los que más tardan en recuperarla.",
       [(P(spend_share_aff), Pes(spend_share_aff), "of 2023–24 marketing spend", "de la inversión 2023–24"),
        (P(aff.share_of_funded), Pes(aff.share_of_funded), "of funded clients", "de los clientes fondeados"),
        (f"{int(aff.payback_months)} mo", f"{int(aff.payback_months)} meses", "to pay back (referral: 1)", "para recuperarse (recomendación: 1)")],
       f"An affiliate client costs {eur_en(aff.cac_eur)} to fund and brings {eur_en(aff.revenue_12m_per_funded)} of revenue in a year ({aff.ltv_to_cac_12m:.1f}×). A referred client costs {eur_en(ref.cac_eur)} and brings {eur_en(ref.revenue_12m_per_funded)}. Affiliate clients also leave faster: {P(R['retention_m12']['affiliates'])} still trade at month 12, against {P(R['retention_m12']['referral'])} for referrals.",
       f"Un cliente de afiliados cuesta {eur_es(aff.cac_eur)} y genera {eur_es(aff.revenue_12m_per_funded)} en un año ({dec(aff.ltv_to_cac_12m,1)[1]}×). Uno recomendado cuesta {eur_es(ref.cac_eur)} y genera {eur_es(ref.revenue_12m_per_funded)}. Además, los de afiliados se van antes: el {Pes(R['retention_m12']['affiliates'])} sigue operando al mes 12, frente al {Pes(R['retention_m12']['referral'])} de los recomendados.",
       "So what: move part of the affiliate budget to referral rewards and webinars, and pay affiliates on 90-day activity rather than on first deposit.",
       "Conclusión: pasar parte del presupuesto de afiliados a recompensas por recomendación y webinars, y pagar a los afiliados por actividad a 90 días, no por primer depósito.",
       fig(1, "Cost to fund a client vs what they bring in", "Coste de fondear un cliente vs lo que aporta", dumbbell(),
           "2023–24 cohorts, so a full 12 months is observed. Revenue is before cost to serve; the ratio is 12-month revenue ÷ cost per funded client.",
           "Cohortes 2023–24, con 12 meses completos observados. Ingresos antes del coste de servicio; el ratio es ingresos a 12 meses ÷ coste por cliente fondeado.", "channel_economics.csv")),
 slide(3, "tc_s3", "Clients who try more than one market in month one stay much longer.",
       "Los clientes que prueban más de un mercado en su primer mes se quedan mucho más tiempo.",
       [(P(b2["active_m6"]), Pes(b2["active_m6"]), "still trading at month 6 (2+ asset classes)", "siguen al mes 6 (2+ clases de activo)"),
        (P(b1["active_m6"]), Pes(b1["active_m6"]), "still trading at month 6 (one asset class)", "siguen al mes 6 (una clase de activo)")],
       "Fair warning: this is a correlation, not proof. Engaged clients explore more and stay longer anyway. Still, it's the best early signal the onboarding team can act on, and it's cheap to test.",
       "Ojo: es una correlación, no una prueba. Los clientes comprometidos exploran más y también se quedan más. Aun así, es la mejor señal temprana sobre la que puede actuar el equipo de onboarding, y probarlo sale barato.",
       "So what: A/B test an onboarding journey that introduces a second market in the first two weeks, measured on month-3 retention.",
       "Conclusión: probar con un A/B un onboarding que presente un segundo mercado en las dos primeras semanas, medido por la retención al mes 3.",
       fig(2, "Breadth in the first month vs still trading at month 6", "Amplitud en el primer mes vs siguen operando al mes 6", breadth(),
           "Clients whose first trade was before June 2025. Correlation only.", "Clientes con primera operación antes de junio de 2025. Solo correlación.", "early_breadth_vs_m6.csv")),
 slide(4, "tc_s4", "Calls keep clients trading. Calling the right ones matters way more.",
       "Las llamadas retienen clientes. Elegir bien a quién llamar importa más.",
       [(f"+{PL['uplift']*100:.1f} pp", f"+{PL['uplift']*100:.1f} pp".replace(".", ","), "still trading after a call (randomised pilot)", "siguen operando tras una llamada (piloto aleatorizado)"),
        (P(TG["Model: risk × value"]), Pes(TG["Model: risk × value"]), "of revenue at risk, calling the model's top 20%", "de los ingresos en riesgo, llamando al 20% del modelo"),
        (P(TG["Rule: least trading"]), Pes(TG["Rule: least trading"]), "with a 'least active first' rule", "con la regla «menos activos primero»")],
       f"In a randomised pilot ({PL['n_call'] + PL['n_control']:,} flagged clients, {MO_EN[0]} to {MO_EN[1]}), a call raised the share still trading two months later from {P(PL['active_control'],1)} to {P(PL['active_call'],1)}. The effect is small and only just significant (p = {PL['p_value']:.2f}). The 'least active first' rule finds clients who will leave, but they are mostly low-value. Ranking by risk × value reaches far more of the revenue at stake.",
       f"En un piloto aleatorizado ({n_es(PL['n_call'] + PL['n_control'])} clientes marcados, de {MO_ES[0]} a {MO_ES[1]}), una llamada subió del {Pes(PL['active_control'],1)} al {Pes(PL['active_call'],1)} la proporción que seguía operando dos meses después. El efecto es pequeño y apenas significativo (p = {dec(PL['p_value'])[1]}). La regla «menos activos primero» encuentra clientes que se van, pero casi todos de poco valor. Ordenar por riesgo × valor llega a muchos más ingresos en juego.",
       "So what: give the client team a weekly call list ranked by risk × value, and keep a random control group so the effect keeps being measured.",
       "Conclusión: dar al equipo de clientes una lista semanal ordenada por riesgo × valor, y mantener un grupo de control aleatorio para seguir midiendo el efecto."),
)

body = f'''
<section id="tc-s1">
  <p class="eyebrow" data-i18n="tc_e1">01  The ask</p>
  {E("tc_h1", "Where do the good clients come from, and how do we stop them wandering off?", "¿De dónde vienen los buenos clientes y cómo evitamos que se vayan?", "h2")}
  {E("tc_p1a", "Meet Northbridge Markets, an online broker I made up, offering CFDs on FX, indices, commodities, shares and crypto. The marketing and client-management leads want one place to keep an eye on acquisition, activity and revenue, plus answers to three questions: which channels bring clients worth paying for, where clients drop off, and who the team should call before they go quiet.", "Te presento a Northbridge Markets, un bróker online que me he inventado y que ofrece CFD sobre divisas, índices, materias primas, acciones y cripto. Los responsables de marketing y de gestión de clientes quieren un único sitio donde vigilar captación, actividad e ingresos, y respuesta a tres preguntas: qué canales traen clientes que compensan, dónde se pierden los clientes y a quién debería llamar el equipo antes de que se queden callados.")}
  {E("tc_p1b", "It's the whole journey, start to finish: a SQL model with data-quality checks, a dashboard for the day-to-day, a four-slide briefing for the bosses, and a dormancy model put to the test against a randomised call pilot.", "Es el viaje completo, de principio a fin: un modelo SQL con controles de calidad, un dashboard para el día a día, un briefing de cuatro diapositivas para los jefes y un modelo de inactividad puesto a prueba con un piloto de llamadas aleatorizado.")}
  {E("tc_callout", "All data is made up by a documented script. Northbridge Markets doesn't exist (sadly). Nothing here comes from, or describes results at, IG Group, Amazon, Nationale-Nederlanden, BBVA or any other employer.", "Todos los datos los inventa un script documentado. Northbridge Markets no existe (por desgracia). Nada de esto procede de IG Group, Amazon, Nationale-Nederlanden, BBVA ni de ningún otro empleador, ni describe sus resultados.", "p", "callout")}
</section>
<section id="tc-s2">
  <p class="eyebrow" data-i18n="tc_e2">02  The dashboard</p>
  {E("tc_h2", "Go on, have a play", "Venga, trastea un poco", "h2")}
  {E("tc_p2", "Built for a weekly review, but have a play. Pick a year, a country or a channel and every tile, chart and table updates. Hover over any bar, point or cell for the exact number. Click a channel to isolate it, or click a few to compare.", "Pensado para la revisión semanal, pero juega todo lo que quieras. Elige un año, un país o un canal y todos los indicadores, gráficos y tablas se actualizan. Pasa el ratón por cualquier barra, punto o celda para ver la cifra exacta. Pulsa un canal para aislarlo, o varios para compararlos.")}
  <div class="tcg-dash" id="tcg-dash">
    <div class="tcg-dash-head"><strong>Northbridge Markets · Client growth</strong><span data-i18n="tc_dash_tag">Synthetic data · Jan 2023 – Dec 2025</span></div>
    <div class="tcg-filters"></div><div class="tcg-kpis"></div><div class="tcg-grid"></div><p class="tcg-note"></p>
  </div>
  <noscript><p>The interactive dashboard needs JavaScript.</p></noscript>
</section>
<section id="tc-s3">
  <p class="eyebrow" data-i18n="tc_e3">03  The five-minute version</p>
  {E("tc_h3", "Four things the bosses need to hear", "Cuatro cosas que los jefes tienen que oír", "h2")}
  {E("tc_p3", "Just how I'd present them in the room: headline first, then the evidence, then what we should actually do about it.", "Tal cual las presentaría en la sala: primero el titular, luego la evidencia y después qué deberíamos hacer.")}
  <div class="tcg-slides">{"".join(slides)}</div>
  {E("tc_h3b", "What I'd do", "Lo que yo haría", "h3")}
  <ol class="ci-recs">
    {E("tc_r1", "<strong>Rebalance acquisition.</strong> Cap affiliate spend and move it to referral rewards and webinars, which fund more clients per euro and keep them longer. Re-negotiate affiliate deals to pay on 90-day activity.", "<strong>Reequilibrar la captación.</strong> Limitar la inversión en afiliados y pasarla a recompensas por recomendación y webinars, que fondean más clientes por euro y los retienen más. Renegociar con afiliados para pagar por actividad a 90 días.", "li")}
    {E("tc_r2", "<strong>Own the first 90 days.</strong> Track month-3 retention as a headline KPI next to new funded clients, and test an onboarding journey that introduces a second market early.", "<strong>Cuidar los primeros 90 días.</strong> Seguir la retención al mes 3 como KPI principal junto a los nuevos clientes fondeados, y probar un onboarding que presente pronto un segundo mercado.", "li")}
    {E("tc_r3", "<strong>Call by value at risk, not by inactivity.</strong> Ship the model as a weekly ranked list, keep 10–20% as a random control, and review the uplift every quarter.", "<strong>Llamar según el valor en riesgo, no según la inactividad.</strong> Poner el modelo en producción como lista semanal, mantener un 10–20% como control aleatorio y revisar el efecto cada trimestre.", "li")}
  </ol>
</section>
<section id="tc-s4">
  <p class="eyebrow" data-i18n="tc_e4">04  Data science</p>
  {E("tc_h4", "Who's going to go quiet next quarter?", "¿Quién se va a quedar callado el próximo trimestre?", "h2")}
  {E("tc_p4a", f"Target: a client who traded in the snapshot month and then makes no trade in the next three months. Features are built in SQL as of each snapshot date, so the model never sees the future. It is trained on six quarter-end snapshots ({M['train_snapshots'][0]} to {M['train_snapshots'][-1]}, {n_en(M['n_train'])} rows) and tested out of time on {M['test_snapshot']} ({n_en(M['n_test'])} clients, {P(M['base_rate_test'])} went dormant).", f"Objetivo: un cliente que operó en el mes de corte y no hace ninguna operación en los tres meses siguientes. Las variables se calculan en SQL a fecha de cada corte, así que el modelo nunca ve el futuro. Se entrena con seis cortes trimestrales ({M['train_snapshots'][0]} a {M['train_snapshots'][-1]}, {n_es(M['n_train'])} filas) y se prueba fuera de periodo en {M['test_snapshot']} ({n_es(M['n_test'])} clientes, el {Pes(M['base_rate_test'])} quedó inactivo).")}
  {fig(3, "Model accuracy on an unseen quarter", "Precisión del modelo en un trimestre no visto", auc_bars(),
       f"AUC on the out-of-time test set. Gradient boosting was only {M['auc_gbm']-M['auc_logistic']:.3f} better, so I kept the logistic regression: it is easier to explain to the client team and to monitor.",
       f"AUC en el test fuera de periodo. El gradient boosting solo era {dec(M['auc_gbm']-M['auc_logistic'],3)[1]} mejor, así que me quedé con la regresión logística: es más fácil de explicar al equipo y de monitorizar.")}
  {fig(4, "Is the predicted risk honest?", "¿Es fiable el riesgo previsto?", calib(),
       f"Predicted (orange line) vs actual (blue bar) dormancy by risk decile. The top decile is {M['top_decile_lift']:.1f}× the average rate; the top three deciles hold {P(M['top3_deciles_capture'])} of the clients who went dormant.",
       f"Inactividad prevista (línea naranja) vs real (barra azul) por decil de riesgo. El decil superior multiplica por {dec(M['top_decile_lift'],1)[1]} la tasa media; los tres deciles superiores concentran el {Pes(M['top3_deciles_capture'])} de los clientes que quedaron inactivos.", "model_calibration_by_decile.csv")}
  {fig(5, "What drives the prediction", "Qué impulsa la predicción", importance(),
       "Low recent trading, a big chunk of deposits withdrawn and low lifetime revenue all push risk up. Withdrawals are the most useful signal: a client cashing out is a client with one foot out the door.",
       "Poca operativa reciente, gran parte de los depósitos retirada y pocos ingresos acumulados elevan el riesgo. Las retiradas son la señal más útil: un cliente que saca su dinero es un cliente con un pie fuera.", "feature_importance.csv")}
  {E("tc_h4b", "Turning the score into a call list", "De la puntuación a la lista de llamadas", "h3")}
  {E("tc_p4b", "A shiny model isn't the point; reaching the revenue at risk is. Expected value at risk = probability of going dormant × last-quarter revenue. Ranking by that reaches far more of the revenue that actually went dormant than ranking by risk alone, or than the simple rule of calling the least active clients.", "La gracia no es tener un modelo bonito, sino llegar a los ingresos en riesgo. Valor esperado en riesgo = probabilidad de quedar inactivo × ingresos del último trimestre. Ordenar por eso llega a muchos más ingresos realmente perdidos que ordenar solo por riesgo o que la regla simple de llamar a los menos activos.")}
  {fig(6, "Revenue at risk reached, by targeting method", "Ingresos en riesgo alcanzados, por método de selección", capture(),
       "Test quarter. Y axis: share of the last-quarter revenue of clients who then went dormant. The dashed line is random calling.",
       "Trimestre de test. Eje Y: % de los ingresos del último trimestre de los clientes que después quedaron inactivos. La línea discontinua es llamar al azar.", "call_targeting_capture.csv")}
  {E("tc_h4c", "But does a call actually help? Let's test it", "Pero ¿sirve de algo una llamada? Pongámoslo a prueba", "h3")}
  {E("tc_p4c", f"Each month from {MO_EN[0]} to {MO_EN[1]}, clients whose trading fell below half of their recent average were flagged and split 50/50 at random into a call group and a control group. {P(PL['answer_rate'])} of calls were answered. Outcome: any trade in the following two months.", f"Cada mes de {MO_ES[0]} a {MO_ES[1]}, los clientes cuya operativa cayó por debajo de la mitad de su media reciente se marcaron y se repartieron al azar, 50/50, entre grupo con llamada y grupo de control. Se contestó el {Pes(PL['answer_rate'])} de las llamadas. Resultado: alguna operación en los dos meses siguientes.")}
  {fig(7, "Retention-call pilot result", "Resultado del piloto de llamadas", pilot(),
       f"Intention-to-treat: everyone assigned to a call counts, answered or not. Two-sided p = {PL['p_value']:.2f}. Scaled to answered calls only, the effect is about +{PL['uplift_if_answered']*100:.0f} pp. The revenue effect over three months (€{PL['rev_uplift_3m']:+.0f} per client, 95% CI €{PL['rev_ci95'][0]:.0f} to €{PL['rev_ci95'][1]:.0f}) is not distinguishable from zero at this sample size.",
       f"Por intención de tratar: cuentan todos los asignados a llamada, contestaran o no. p bilateral = {dec(PL['p_value'])[1]}. Escalado solo a llamadas contestadas, el efecto ronda +{PL['uplift_if_answered']*100:.0f} pp. El efecto en ingresos a tres meses ({PL['rev_uplift_3m']:+.0f} € por cliente, IC 95% {PL['rev_ci95'][0]:.0f} € a {PL['rev_ci95'][1]:.0f} €) no se distingue de cero con este tamaño de muestra.", "retention_call_pilot.csv")}
  {E("tc_p4d", "<strong>Limits.</strong> One test quarter; calls in the pilot also touched some test-quarter clients; revenue is before cost to serve; and the call effect is assumed to be the same for every client. Next step: a larger pilot that assigns calls by model score, to estimate the effect per risk band (uplift modelling).", "<strong>Limitaciones.</strong> Un único trimestre de test; algunas llamadas del piloto afectaron a clientes del trimestre de test; los ingresos son antes del coste de servicio; y se asume el mismo efecto de la llamada para todos. Siguiente paso: un piloto mayor que asigne llamadas según la puntuación del modelo, para estimar el efecto por tramo de riesgo (uplift modelling).")}
</section>
<section id="tc-s5">
  <p class="eyebrow" data-i18n="tc_e5">05  Under the hood</p>
  {E("tc_h5", "Numbers you can trust (because I checked)", "Cifras de fiar (porque las comprobé)", "h2")}
  {E("tc_p5", "Six raw tables, loaded into DuckDB and cleaned in SQL into a client-month fact table and small marts that the dashboard reads. Every known problem in the raw data is counted, handled and then checked again; the pipeline stops if any check fails or revenue does not reconcile.", "Seis tablas brutas, cargadas en DuckDB y limpiadas en SQL hasta una tabla de hechos cliente-mes y pequeños marts que lee el dashboard. Cada problema conocido en los datos brutos se cuenta, se trata y se vuelve a comprobar; el pipeline se detiene si falla algún control o si los ingresos no cuadran.")}
  <div class="ci-schema">
    <div><b>clients</b>{E("tc_sc1", "One row per registration: channel, country, experience, platform, KYC, first deposit and first trade dates.", "Una fila por registro: canal, país, experiencia, plataforma, KYC, fechas de primer depósito y primera operación.", "span")}</div>
    <div><b>trading_activity</b>{E("tc_sc2", "Client × month × asset class: trades, notional, spread and financing revenue, client P&amp;L.", "Cliente × mes × clase de activo: operaciones, nominal, ingresos por spread y financiación, P&amp;G del cliente.", "span")}</div>
    <div><b>transactions</b>{E("tc_sc3", "Deposits and withdrawals in EUR or GBP.", "Depósitos y retiradas en EUR o GBP.", "span")}</div>
    <div><b>marketing_spend</b>{E("tc_sc4", "Spend by month and channel.", "Inversión por mes y canal.", "span")}</div>
    <div><b>retention_calls</b>{E("tc_sc5", "Pilot flags, random group and call outcome.", "Marcas del piloto, grupo aleatorio y resultado de la llamada.", "span")}</div>
    <div><b>market_volatility</b>{E("tc_sc6", "A synthetic monthly volatility index that drives trading.", "Un índice de volatilidad mensual sintético que mueve la operativa.", "span")}</div>
  </div>
  {dq_table}
  {E("tc_h5b", "Definitions and judgement calls", "Definiciones y decisiones de criterio", "h3")}
  <ul>
    {E("tc_d1", "<strong>Net revenue</strong> = spread + overnight financing, before cost to serve and hedging. " + tag_assume(), "<strong>Ingresos netos</strong> = spread + financiación nocturna, antes del coste de servicio y de cobertura. " + tag_assume(), "li")}
    {E("tc_d2", "<strong>Active trader</strong> = at least one trade in the month. <strong>Dormant</strong> = no trade for three full months.", "<strong>Trader activo</strong> = al menos una operación en el mes. <strong>Inactivo</strong> = ninguna operación en tres meses completos.", "li")}
    {E("tc_d3", "<strong>Cost per funded client</strong> = channel spend ÷ clients making a first deposit in the same period. Spend is not tracked by country. " + tag_assume(), "<strong>Coste por cliente fondeado</strong> = inversión del canal ÷ clientes con primer depósito en el mismo periodo. La inversión no se registra por país. " + tag_assume(), "li")}
    {E("tc_d4", "<strong>Payback</strong> = months until cumulative revenue per funded client (2023 cohorts) passes the cost per funded client.", "<strong>Recuperación</strong> = meses hasta que los ingresos acumulados por cliente fondeado (cohortes 2023) superan el coste por cliente fondeado.", "li")}
    {E("tc_d5", "<strong>GBP</strong> converted at a fixed 1.17 EUR. " + tag_assume(), "<strong>GBP</strong> convertidas a un tipo fijo de 1,17 EUR. " + tag_assume(), "li")}
  </ul>
</section>
<section id="tc-s6">
  <p class="eyebrow" data-i18n="tc_e6">06  Run it yourself</p>
  {E("tc_h6", "Run it yourself", "Ejecútalo tú mismo", "h2")}
  <pre class="ci-code">pip install duckdb pandas numpy scikit-learn
python data/generate_data.py     # synthetic raw data (seed 7)
python run_pipeline.py           # DuckDB model + quality checks, fails on bad data
python analysis/analysis.py      # outputs/*.csv, results.json, dashboard data
python analysis/build_page.py    # rebuilds this page</pre>
  <ul class="ci-files">
    <li><a href="trading-client-growth/sql/01_staging.sql">sql/01_staging.sql</a>{E("tc_fl1", "Cleaning and the client-month fact table", "Limpieza y tabla de hechos cliente-mes", "span")}</li>
    <li><a href="trading-client-growth/sql/02_quality_checks.sql">sql/02_quality_checks.sql</a>{E("tc_fl2", "Data-quality checks and revenue reconciliation", "Controles de calidad y conciliación de ingresos", "span")}</li>
    <li><a href="trading-client-growth/sql/03_client_features.sql">sql/03_client_features.sql</a>{E("tc_fl3", "Point-in-time model features and label", "Variables del modelo a fecha de corte y etiqueta", "span")}</li>
    <li><a href="trading-client-growth/sql/04_marts.sql">sql/04_marts.sql</a>{E("tc_fl4", "Aggregates behind the dashboard", "Agregados que alimentan el dashboard", "span")}</li>
    <li><a href="trading-client-growth/analysis/analysis.py">analysis/analysis.py</a>{E("tc_fl5", "Channel economics, model, targeting, pilot", "Economía por canal, modelo, selección, piloto", "span")}</li>
    <li><a href="trading-client-growth/dashboard.js">dashboard.js</a>{E("tc_fl6", "The dashboard: plain JavaScript and SVG, no libraries", "El dashboard: JavaScript y SVG puros, sin librerías", "span")}</li>
    <li><a href="trading-client-growth/data/generate_data.py">data/generate_data.py</a>{E("tc_fl7", "How the synthetic data is made, including planted errors", "Cómo se generan los datos sintéticos, con errores sembrados", "span")}</li>
  </ul>
</section>'''
# "Download the data" section, shared design from the site redesign (projects/_snippets/)
snip = ROOT.parent / "_snippets" / "data-section-trading-client-growth.html"
if snip.exists(): body += "\n" + snip.read_text()

dl = "".join(f'<dt data-i18n="tc_dt{i}">{a}</dt><dd data-i18n="tc_dd{i}">{b}</dd>' for i, (a, b, _, _) in enumerate([
    ("Role", "Analyst, end to end", "Rol", "Analista, de principio a fin"),
    ("Audience", "Marketing and client-management leads", "Público", "Responsables de marketing y gestión de clientes"),
    ("Tools", "SQL (DuckDB) · Python · scikit-learn · JavaScript/SVG", "Herramientas", "SQL (DuckDB) · Python · scikit-learn · JavaScript/SVG"),
    ("Data", "Synthetic broker, 2023–2025", "Datos", "Bróker sintético, 2023–2025")]))
for i, (a, b, c, d) in enumerate([("Role", "", "Rol", "Analista, de principio a fin"), ("Audience", "", "Público", "Responsables de marketing y gestión de clientes"),
                                  ("Tools", "", "Herramientas", "SQL (DuckDB) · Python · scikit-learn · JavaScript/SVG"), ("DATA", "", "Datos", "Bróker sintético, 2023–2025")]):
    ES[f"tc_dt{i}"] = c; ES[f"tc_dd{i}"] = d
jump = [("tc_j1", "The brief", "El encargo", 1), ("tc_j2", "Dashboard", "Dashboard", 2), ("tc_j3", "Executive briefing", "Briefing ejecutivo", 3),
        ("tc_j4", "Data science", "Ciencia de datos", 4), ("tc_j5", "Data and quality", "Datos y calidad", 5), ("tc_j6", "Reproduce", "Reprodúcelo", 6), ("tc_j7", "Download the data", "Descarga los datos", "data")]
for k, en, es, _ in jump: ES[k] = es
ES.update({"tc_e1": "01  La petición", "tc_e2": "02  El dashboard", "tc_e3": "03  La versión en cinco minutos", "tc_e4": "04  Ciencia de datos",
           "tc_e5": "05  Bajo el capó", "tc_e6": "06  Ejecútalo tú", "tc_dash_tag": "Datos sintéticos · ene 2023 – dic 2025",
           "tc_hero_e": "CASE STUDY / TRADING · CLIENTS · MARKETING", "tc_status": "Versión 1 · dic 2026", "tc_synth": "Datos 100% sintéticos",
           "tc_title": "Crecimiento y retención de clientes"})
ES["tc_hero_e"] = "Caso 01 · Trading · bróker online"

# the dashboard data goes in its own script so the browser can cache it
cube = Path("outputs/dashboard_data.json").read_text()
Path("dashboard-data.js").write_text("window.TCG_DATA=" + cube + ";\n")

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#1a1b26">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="icon" href="../favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="../apple-touch-icon.png">
  <meta name="description" content="Client Growth &amp; Retention: a trading-client analytics case study by Gonzalo Jiménez Sauri. Interactive dashboard, executive briefing, dormancy model and a randomised retention-call pilot, all on synthetic data.">
  <title>Client Growth &amp; Retention — Gonzalo Jiménez Sauri</title>
  <script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=t;var l=localStorage.getItem('lang');if(!l)l=(navigator.language||'en').toLowerCase().indexOf('es')===0?'es':'en';document.documentElement.lang=l;}}catch(e){{}}}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../tokens.css">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="project.css">
  <link rel="stylesheet" href="customer-intelligence/case-study.css">
  <link rel="stylesheet" href="trading-client-growth/tcg.css">
</head>
<body>
<header class="topbar">
  <div class="page-wrap topbar-inner">
    <a class="brand" href="../index.html" aria-label="Gonzalo Jiménez Sauri, home"><span class="logo" aria-hidden="true"><i>&lt;</i>g<b>.</b>j<b>.</b>s<em>/</em><i>&gt;</i></span><span class="brand-name">Gonzalo Jiménez Sauri</span><span class="caret" aria-hidden="true"></span></a>
    <nav aria-label="Main navigation">
      <a href="../index.html#work" data-i18n="nav_work">Work</a>
      <a href="../index.html#about" data-i18n="nav_about">About</a>
      <a href="../index.html#experience" data-i18n="nav_experience">Experience</a>
      <a href="mailto:gonzajimenezsauri@gmail.com" data-i18n="nav_email">Email</a>
      <span class="toggles">
        <button type="button" class="toggle lang-toggle" data-lang-toggle aria-label="Cambiar a español"><span data-lang="en">EN</span><span data-lang="es">ES</span></button>
        <button type="button" class="toggle theme-toggle" data-theme-toggle aria-label="Switch to light mode"><svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg></button>
      </span>
    </nav>
  </div>
</header>
<main id="top">
  <section class="project-hero page-wrap">
    <a href="../index.html#work" class="back-link" data-i18n="cs_back">← All case studies</a>
    <p class="eyebrow" data-i18n="tc_hero_e">Case study 01 · Trading · online broker</p>
    <h1 data-i18n="tc_title">Client Growth &amp; Retention</h1>
    {E("tc_lede", "A dashboard for poking around an online broker's clients, a quick briefing on where growth comes from (and where it leaks out), and a model that tells the client team who to call first.", "Un dashboard para curiosear entre los clientes de un bróker online, un briefing rápido sobre de dónde viene el crecimiento (y por dónde se escapa) y un modelo que le dice al equipo a quién llamar primero.", "p", "project-lede")}
    <div class="brief-status"><span><i></i> <span data-i18n="tc_status">Version 1 · Dec 2026</span></span><span data-i18n="tc_synth">100% synthetic data</span></div>
    {kpi_html}
  </section>
  <section class="project-body page-wrap">
    <aside class="project-sidebar">
      <p class="eyebrow" data-i18n="cs_glance">At a glance</p>
      <dl>{dl}</dl>
      <nav class="ci-jump">{"".join(f'<a href="#{n if n == "data" else "tc-s" + str(n)}" data-i18n="{k}">{en}</a>' for k, en, es, n in jump)}</nav>
      <a class="text-link" href="../cv/Gonzalo-Jimenez-Sauri-CV-EN.pdf" data-cv download><span data-i18n="cta_cv">Download CV</span> <span>↓</span></a>
    </aside>
    <div class="brief-content ci-content">
{body}
      <a class="button brief-button" href="../index.html#work"><span data-i18n="cs_all">See all case studies</span> <span>→</span></a>
    </div>
  </section>
</main>
<footer class="footer"><div class="page-wrap footer-inner"><span>© <span id="year"></span> Gonzalo Jiménez Sauri</span><span class="dim" data-i18n="colophon">Colours: Tokyo Night · Type: Geist · Data: 100% made up</span><a href="#top" data-i18n="back_top">Back to top ↑</a></div></footer>
<script>window.I18N_ES = {json.dumps(ES, ensure_ascii=False, indent=0)};</script>
<script src="trading-client-growth/dashboard-data.js"></script>
<script src="trading-client-growth/dashboard.js"></script>
<script src="../script.js"></script>
<script src="../effects.js" defer></script>
</body>
</html>
'''
out.write_text(html)
print("wrote", out, f"{len(html)/1024:.0f} KB,", len(ES), "ES strings")
