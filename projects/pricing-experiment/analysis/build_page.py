"""Builds the bilingual Free-Month Experiment case-study page from outputs/.
Every number in the text comes from outputs/results.json or the output CSVs.
    python analysis/build_page.py [output.html]     (default: ../pricing-experiment.html)"""
import json, re, sys, os
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
R = json.load(open("outputs/results.json"))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "pricing-experiment.html"
ES = {}

def P(v, d=0): return f"{v*100:.{d}f}%"
def Pes(v, d=0): return P(v, d).replace(".", ",")
def pp(v, d=1): return f"{v*100:+.{d}f} pp"
def ppes(v, d=1): return pp(v, d).replace(".", ",")
def n_en(v): return f"{v:,.0f}"
def n_es(v): return f"{v:,.0f}".replace(",", ".")
def eur(v, d=2): return ("−" if v < 0 else "") + f"€{abs(v):,.{d}f}"
def eur_es(v, d=2): return ("−" if v < 0 else "") + f"{abs(v):,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"
def eurs(v, d=2): return ("+" if v >= 0 else "") + eur(v, d)
def eurs_es(v, d=2): return ("+" if v >= 0 else "") + eur_es(v, d)
def prob(v, es=False):
    s = "&gt;99.9%" if v > .999 else ("&lt;0.1%" if v < .001 else f"{v*100:.1f}%")
    return s.replace(".", ",") if es else s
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
def tag_assume(): return E("ab_assume", "ASSUMPTION", "SUPUESTO", "span", "ci-tag")
def fig(num, ten, tes, body, cen, ces, data=None):
    dl = (f'<a class="ci-data" href="pricing-experiment/outputs/{data}" download>' + E("ab_dl", "Data (CSV) ↓", "Datos (CSV) ↓", "span") + "</a>") if data else ""
    return (f'<figure class="ci-fig"><figcaption><span class="ci-fignum">FIG {num}</span>' + E(f"ab_f{num}_t", ten, tes, "strong")
            + "</figcaption>" + body + E(f"ab_f{num}_c", cen, ces, "p", "ci-cap") + dl + "</figure>")

RS, AD, PL, SRM, AA, PK, IM = R["results"], R["adjusted"], R["plan"], R["srm"], R["aa"], R["peek"], R["impact"]
F14, REV = RS["funded_14d"], RS["rev_w"]
AR = {r["segment"]: r for r in AD["rev_w"]}
AF = {r["segment"]: r for r in AD["funded_14d"]}
BE = R["breakeven_day"]["beginner"]
FD = RS["first_deposit_median"]
DQF = R["dq_findings"]
SEG = {"beginner": ("Beginners", "Principiantes"), "some": ("Some experience", "Algo de experiencia"), "experienced": ("Experienced", "Expertos"),
       "all": ("Everyone", "Todos")}

# ------------------------------------------------------------------ static charts
def srm_chart():
    s = pd.read_csv("outputs/srm_by_app_version.csv")
    names = {"4.11": "Android 4.11", "4.12": "Android 4.12", "4.12.1": "Android 4.12.1", "7.3": "iOS 7.3", "7.4": "iOS 7.4", "web": "Web"}
    W, L, rh = 640, 120, 30; H = 26 + rh * len(s) + 22; pw = W - L - 120
    sx = lambda v: L + v / .6 * pw
    g = ""
    for v in (0, .2, .4, .6):
        g += f'<line class="grid" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="14" y2="{H-22}"/>' + X(f"{int(v*100)}%", x=f"{sx(v):.1f}", y=H - 8, text_anchor="middle")
    g += f'<line class="guide" x1="{sx(.5):.1f}" x2="{sx(.5):.1f}" y1="6" y2="{H-22}"/>' + T("ab_c1_fair", "fair split 50%", "reparto justo 50%", x=f"{sx(.5)+5:.1f}", y=10)
    for i, r in enumerate(s.itertuples()):
        y = 22 + i * rh; bad = r.p_value < .001; w = sx(r.share_B_exposed) - L
        g += X(names.get(str(r.app_version), r.app_version), x=0, y=y + 13, class_="lbl")
        g += f'<rect class="bar {"s2" if bad else "mbar"}" x="{L}" y="{y}" width="{w:.1f}" height="18" rx="3"><title>{names.get(str(r.app_version))}: {r.share_B_exposed:.1%} of exposures in B, χ² p = {r.p_value:.2g}</title></rect>'
        txt_en = f"{r.share_B_exposed:.1%}" + (f" · p &lt; 0.0001" if bad else f" · p = {r.p_value:.2f}")
        txt_es = txt_en.replace(".", ",")
        ES[f"ab_c1_v{i}"] = txt_es
        g += f'<text x="{L+w+8:.1f}" y="{y+13}" class="strong" data-i18n="ab_c1_v{i}">{txt_en}</text>'
    return svg(W, H, g, "Share of logged exposures in arm B by app version")

def aa_chart():
    items = [("ab_c2_a", "Look once, at the end", "Mirar una vez, al final", AA["fp_end"], "mbar"),
             ("ab_c2_b", "Peek every day, stop at p < 0.05", "Mirar cada día, parar con p < 0,05", AA["fp_daily_peek"], "bar s2"),
             ("ab_c2_c", "Peek every day, sequential boundary", "Mirar cada día, frontera secuencial", AA["fp_sequential"], "bar s1")]
    W, L = 640, 250; pw = W - L - 60; H = 14 + 36 * 3 + 20; sx = lambda v: L + v / .3 * pw; g = ""
    for v in (0, .05, .1, .2, .3):
        g += f'<line class="{"guide" if v == .05 else "grid"}" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="4" y2="{H-20}"/>' + X(f"{int(v*100)}%", x=f"{sx(v):.1f}", y=H - 6, text_anchor="middle")
    for i, (k, en, es, v, cls) in enumerate(items):
        y = 8 + i * 36
        g += T(k, en, es, x=0, y=y + 15, class_="lbl")
        g += f'<rect class="{cls}" x="{L}" y="{y}" width="{sx(v)-L:.1f}" height="22" rx="3"><title>{en}: {v:.1%} of A/A tests declared a winner</title></rect>'
        g += f'<text x="{sx(v)+8:.1f}" y="{y+15}" class="strong">{v:.1%}</text>'.replace(".", "." )
    return svg(W, H, g, "False-positive rate in 2,000 A/A tests by analysis rule")

def forest(rows, W=640, L=230, unit="rel", lo_=-.2, hi_=.6, ticks=(-.2, 0, .2, .4, .6), key="ab_c3"):
    rh = 34; H = 10 + rh * len(rows) + 26; pw = W - L - 150
    sx = lambda v: L + (v - lo_) / (hi_ - lo_) * pw; g = ""
    for v in ticks:
        lab = f"{v*100:+.0f}%" if unit == "rel" else (f"{'+' if v > 0 else ('−' if v < 0 else '')}€{abs(v):.0f}")
        g += f'<line class="{"zero" if v == 0 else "grid"}" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="4" y2="{H-24}"/>' + X(lab.replace("+0%", "0%").replace("€0", "0"), x=f"{sx(v):.1f}", y=H - 10, text_anchor="middle")
    for i, (k, en, es, d, lo, hi, txt_en, txt_es) in enumerate(rows):
        y = 14 + i * rh; cls = "pos" if lo > 0 else ("neg" if hi < 0 else "mbar")
        g += T(f"{key}_{k}", en, es, x=0, y=y + 4, class_="lbl")
        g += f'<line class="whisk {"l1" if lo > 0 else ("l2" if hi < 0 else "zero")}" x1="{sx(max(lo, lo_)):.1f}" x2="{sx(min(hi, hi_)):.1f}" y1="{y}" y2="{y}"/>'
        g += f'<circle class="dot {"s1" if lo > 0 else ("s2" if hi < 0 else "mbar")}" cx="{sx(d):.1f}" cy="{y}" r="6"><title>{en}: {txt_en}</title></circle>'
        ES[f"{key}_v{i}"] = txt_es
        g += f'<text x="{W}" y="{y+4}" text-anchor="end" class="strong" data-i18n="{key}_v{i}">{txt_en}</text>'
    return H, g

def scorecard():
    rows = []
    for k, en, es in [("kyc_approved", "KYC approved", "KYC aprobado"), ("funded_14d", "Funded within 14 days", "Fondean en 14 días"),
                      ("first_trade_14d", "First trade within 14 days", "1.ª operación en 14 días"), ("active_d61_90", "Still trading, days 61–90", "Siguen operando, días 61–90"),
                      ("rev_w", "Revenue per sign-up, 90 days", "Ingreso por registro, 90 días")]:
        r = RS[k]; a = r["A"]
        t_en = f"{r['rel']*100:+.0f}% ({r['lo']/a*100:+.0f}% to {r['hi']/a*100:+.0f}%)"
        t_es = f"{r['rel']*100:+.0f}% ({r['lo']/a*100:+.0f}% a {r['hi']/a*100:+.0f}%)"
        rows.append((k, en, es, r["rel"], r["lo"] / a, r["hi"] / a, t_en, t_es))
    H, g = forest(rows)
    return svg(640, H, g, "Relative difference B vs A with 95% confidence intervals, by metric")

def seg_rev():
    rows = []
    for k in ["all", "beginner", "some", "experienced"]:
        r = AR[k]
        rows.append((k, SEG[k][0], SEG[k][1], r["diff"], r["lo"], r["hi"],
                     f"{eurs(r['diff'])} ({eurs(r['lo'])} to {eurs(r['hi'])})", f"{eurs_es(r['diff'])} ({eurs_es(r['lo'])} a {eurs_es(r['hi'])})"))
    H, g = forest(rows, L=170, unit="eur", lo_=-9, hi_=3, ticks=(-9, -6, -3, 0, 3), key="ab_c4", W=640)
    return svg(640, H, g, "Difference in 90-day revenue per sign-up, B minus A, by experience, regression-adjusted")

def gap_chart():
    rc = pd.read_csv("outputs/revenue_curve.csv")
    W, H, L, B, Tp, Rr = 640, 260, 48, 34, 14, 130
    pw, ph = W - L - Rr, H - Tp - B
    lo, hi = -9, 3
    sx = lambda d: L + (d - 1) / 89 * pw; sy = lambda v: Tp + (hi - v) / (hi - lo) * ph
    g = ""
    for v in (-9, -6, -3, 0, 3):
        g += f'<line class="{"zero" if v == 0 else "grid"}" x1="{L}" x2="{W-Rr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(("+" if v > 0 else ("−" if v < 0 else "")) + f"€{abs(v)}" if v else "0", x=L - 8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for d in (1, 30, 60, 90): g += X(str(d), x=f"{sx(d):.1f}", y=H - B + 16, text_anchor="middle")
    g += T("ab_c5_x", "Days since sign-up", "Días desde el registro", x=L + pw / 2, y=H - 2, text_anchor="middle")
    g += f'<rect class="band" x="{sx(1):.1f}" y="{Tp}" width="{sx(30)-sx(1):.1f}" height="{ph}" style="opacity:.06"/>' + T("ab_c5_fm", "free month", "mes gratis", x=f"{sx(15):.1f}", y=Tp + 12, text_anchor="middle")
    labs = []
    for e, lc, sc in [("beginner", "l1", "s1"), ("some", "l3", "s3"), ("experienced", "l2", "s2")]:
        gap = rc[f"{e}_B"] - rc[f"{e}_A"]
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(day):.1f},{sy(v):.1f}" for i, (day, v) in enumerate(zip(rc.day, gap)))
        g += f'<path class="line {lc}" d="{d}"><title>{SEG[e][0]}: {eurs(gap.iloc[-1])} per sign-up after 90 days</title></path>'
        g += f'<circle class="dot {sc}" cx="{sx(90):.1f}" cy="{sy(gap.iloc[-1]):.1f}" r="4"/>'
        labs.append((sy(gap.iloc[-1]), e, gap.iloc[-1], sc))
    last = -99
    for y, e, v, sc in sorted(labs):
        y = max(y, last + 16); last = y
        ES[f"ab_c5_{e}"] = f"{SEG[e][1]} {eurs_es(v)}"
        g += f'<text x="{sx(90)+10:.1f}" y="{y+4:.1f}" class="strong" data-i18n="ab_c5_{e}">{SEG[e][0]} {eurs(v)}</text>'
    if BE:
        g += f'<line class="guide" x1="{sx(BE):.1f}" x2="{sx(BE):.1f}" y1="{sy(0)-30:.1f}" y2="{sy(0):.1f}"/>'
        g += T("ab_c5_be", f"beginners break even, day {BE}", f"los principiantes recuperan, día {BE}", x=f"{sx(BE)-4:.1f}", y=f"{sy(0)-34:.1f}", text_anchor="end")
    return svg(W, H, g, "Cumulative revenue per sign-up, B minus A, by experience over 90 days")

# ------------------------------------------------------------------ hero numbers
kpis = [("ab_k1", pp(F14["diff"]), ppes(F14["diff"]), f"more sign-ups funded their account within 14 days ({P(F14['A'],1)} → {P(F14['B'],1)})",
         f"más registros fondearon su cuenta en 14 días ({Pes(F14['A'],1)} → {Pes(F14['B'],1)})"),
        ("ab_k2", f"{REV['rel']*100:+.1f}%", f"{REV['rel']*100:+.1f}%".replace(".", ","), "revenue per sign-up over 90 days. The free month isn't free",
         "de ingreso por registro a 90 días. El mes gratis no sale gratis"),
        ("ab_k3", eurs(AR["beginner"]["diff"]), eurs_es(AR["beginner"]["diff"]), f"more revenue per beginner sign-up, but {eur(AR['experienced']['diff'])} per experienced one",
         f"más de ingreso por cada principiante, pero {eur_es(AR['experienced']['diff'])} por cada experto"),
        ("ab_k4", P(AA["fp_daily_peek"]), Pes(AA["fp_daily_peek"]), "of fake A/A tests “win” if you peek daily and stop at p < 0.05",
         "de los tests A/A falsos «ganan» si miras cada día y paras con p < 0,05")]
kpi_html = '<div class="ci-kpis">' + "".join(f'<div><b data-i18n="{k}_v">{ve}</b>' + E(k, le, ls, "span") + "</div>" for k, ve, vs, le, ls in kpis) + "</div>"
for k, ve, vs, le, ls in kpis: ES[k + "_v"] = vs

# ------------------------------------------------------------------ data quality table
dq = pd.read_csv("outputs/dq_results.csv")
dq_names = {
 "duplicate_assignment_rows": ("Duplicate assignment rows (app retries)", "Filas de asignación duplicadas (reintentos de la app)", "Collapsed", "Agrupadas"),
 "qa_test_accounts": ("QA testers in the experiment", "Testers de QA dentro del experimento", "Excluded", "Excluidos"),
 "users_in_both_arms": ("Users assigned to both A and B (reinstalls)", "Usuarios asignados a A y a B (reinstalaciones)", "Excluded", "Excluidos"),
 "duplicate_events": ("Duplicate funnel events", "Eventos del embudo duplicados", "Removed", "Eliminados"),
 "deposits_keyed_in_cents": ("First deposits in cents (SEPA Instant, 14–17 Mar)", "Primeros depósitos en céntimos (SEPA Instant, 14–17 mar)", "Divided by 100", "Divididos entre 100"),
 "events_before_signup": ("Events stamped before sign-up (device clock)", "Eventos con fecha anterior al registro (reloj del móvil)", "Clamped to sign-up", "Ajustados al registro"),
 "trades_without_deposit": ("Trades with no deposit", "Operaciones sin depósito", "None found", "Ninguna"),
 "users_without_assignment": ("Sign-ups never assigned to an arm", "Registros sin grupo asignado", "None found", "Ninguno"),
}
rows = ""
for r in dq.itertuples():
    en, es, hen, hes = dq_names[r.check_name]
    rows += (f'<tr><td data-i18n="ab_dq_{r.check_name}">{en}</td><td class="num">{n_en(r.found_in_raw)}</td>'
             f'<td class="num">{r.remaining_in_model}</td><td data-i18n="ab_dqh_{r.check_name}">{hen}</td></tr>')
    ES[f"ab_dq_{r.check_name}"] = es; ES[f"ab_dqh_{r.check_name}"] = hes
dq_table = ('<div class="ci-table-wrap"><table class="ci-table"><thead><tr>' + E("ab_th1", "Check", "Comprobación", "th")
            + E("ab_th2", "Found in raw data", "En datos brutos", "th", "num") + E("ab_th3", "Left in model", "Quedan en el modelo", "th", "num")
            + E("ab_th4", "Handling", "Tratamiento", "th") + f"</tr></thead><tbody>{rows}</tbody></table></div>")

# ------------------------------------------------------------------ findings "slides"
def slide(n, key, h_en, h_es, big, body_en, body_es, so_en, so_es, chart=""):
    bg = '<div class="ab-big">' + "".join(f'<div><b data-i18n="{key}_b{i}">{ve}</b>' + E(f"{key}_bl{i}", le, ls, "span") + "</div>"
                                           for i, (ve, vs, le, ls) in enumerate(big)) + "</div>"
    for i, (ve, vs, le, ls) in enumerate(big): ES[f"{key}_b{i}"] = vs
    return (f'<article class="ab-slide"><span class="snum">{n:02d} / 04</span>' + E(key + "_h", h_en, h_es, "h3") + bg
            + E(key + "_p", body_en, body_es) + chart + '<div class="so">' + E(key + "_so", so_en, so_es) + "</div></article>")

T14, A90 = RS["first_trade_14d"], RS["active_d61_90"]
slides = (
 slide(1, "ab_s1", "Everybody loves free stuff. Conversion went up across the board.",
       "A todo el mundo le gusta lo gratis. La conversión subió en todos los frentes.",
       [(pp(F14["diff"]), ppes(F14["diff"]), "funded within 14 days", "fondean en 14 días"),
        (pp(T14["diff"]), ppes(T14["diff"]), "placed a first trade within 14 days", "hacen su 1.ª operación en 14 días"),
        (pp(A90["diff"]), ppes(A90["diff"]), "still trading in days 61–90", "siguen operando en los días 61–90")],
       f"Of {n_en(R['n_users'])} sign-ups split 50/50, the free-month group funded more ({P(F14['B'],1)} vs {P(F14['A'],1)}), traded sooner and was still around two months later. Every one of these is way past any reasonable doubt (p &lt; 0.001).",
       f"De {n_es(R['n_users'])} registros repartidos 50/50, el grupo del mes gratis fondeó más ({Pes(F14['B'],1)} vs {Pes(F14['A'],1)}), operó antes y seguía ahí dos meses después. Todas estas diferencias están muy lejos de ser casualidad (p &lt; 0,001).",
       "If the brief had been “get more funded clients”, we'd be done by lunch. It wasn't.",
       "Si el encargo hubiera sido «consigue más clientes fondeados», habríamos terminado antes de comer. No lo era."),
 slide(2, "ab_s2", "…but the money didn't follow. Not for everyone, anyway.",
       "…pero el dinero no acompañó. Al menos, no para todos.",
       [(eurs(REV["diff"]), eurs_es(REV["diff"]), "revenue per sign-up, 90 days", "ingreso por registro, 90 días"),
        (f"{REV['rel']*100:+.1f}%", f"{REV['rel']*100:+.1f}%".replace(".", ","), "vs control", "vs control"),
        (f"{FD['B']/FD['A']-1:+.0%}", f"{FD['B']/FD['A']-1:+.0%}", "median first deposit (guardrail)", "mediana del primer depósito (métrica de control)")],
       f"Thirty days of free trades means thirty days of commission you don't collect. Across everyone, 90-day revenue per sign-up came in at {eur(REV['B'])} vs {eur(REV['A'])}. The interval ({eurs(REV['lo'])} to {eurs(REV['hi'])}) just about touches zero, so “it's flat” is the generous read. The new clients also put in smaller first deposits.",
       f"Treinta días de operaciones gratis son treinta días de comisiones que no cobras. En global, el ingreso por registro a 90 días fue {eur_es(REV['B'])} frente a {eur_es(REV['A'])}. El intervalo ({eurs_es(REV['lo'])} a {eurs_es(REV['hi'])}) apenas roza el cero, así que «está plano» es la lectura generosa. Además, los nuevos clientes hicieron primeros depósitos más pequeños.",
       "A win on the metric that's quick to move isn't a win on the metric that pays the bills.",
       "Ganar en la métrica que se mueve rápido no es ganar en la que paga las facturas."),
 slide(3, "ab_s3", f"Beginners pay it back by day {BE}. Experienced investors just pocket the free trades.",
       f"Los principiantes lo devuelven hacia el día {BE}. Los expertos simplemente se embolsan las operaciones gratis.",
       [(eurs(AR["beginner"]["diff"]), eurs_es(AR["beginner"]["diff"]), "per beginner sign-up", "por registro principiante"),
        (eurs(AR["experienced"]["diff"]), eurs_es(AR["experienced"]["diff"]), "per experienced sign-up", "por registro experto"),
        (f"p &lt; 0.0001", "p &lt; 0,0001", "the difference between groups is real", "la diferencia entre grupos es real")],
       "We wrote down before launch that we'd split results by self-declared experience, so this isn't a fishing trip. For beginners, the free month removes the “will fees eat my €200?” fear: more of them fund, they build a habit and keep trading after it ends. Experienced investors were going to fund anyway; for them it's just a discount.",
       "Antes de lanzar dejamos por escrito que separaríamos los resultados por experiencia declarada, así que esto no es ir de pesca. A los principiantes el mes gratis les quita el miedo a que «las comisiones se coman mis 200 €»: fondean más, cogen el hábito y siguen operando cuando acaba. Los expertos iban a fondear igualmente; para ellos es solo un descuento.",
       "Same offer, opposite outcome. The average hid both stories.",
       "La misma oferta, resultados opuestos. La media escondía las dos historias.",
       fig(1, "Who actually pays for the free month", "Quién paga realmente el mes gratis", gap_chart(),
           "Cumulative revenue per sign-up, B minus A. Below zero, the free month is still costing money. Beginners dip during the free month and climb out; experienced investors never do. Raw averages, so the end points differ a little from the capped, adjusted numbers above.",
           "Ingreso acumulado por registro, B menos A. Por debajo de cero, el mes gratis sigue costando dinero. Los principiantes caen durante el mes gratis y luego remontan; los expertos nunca. Son medias brutas, por eso los valores finales difieren un poco de las cifras ajustadas y con tope de arriba.", "revenue_curve.csv")),
 slide(4, "ab_s4", "Two bugs tried to ruin the party. The checks caught both.",
       "Dos bugs intentaron aguar la fiesta. Los controles pillaron los dos.",
       [(P(SRM["bug_exposed_rate_B"]), Pes(SRM["bug_exposed_rate_B"]), "of B users on Android 4.12 were logged as exposed", "de los usuarios B en Android 4.12 quedaron registrados como expuestos"),
        (n_en(DQF["users"]), n_es(DQF["users"]), f"clients charged during their free month ({eur(DQF['eur_to_refund'],0)} to refund)", f"clientes cobrados durante su mes gratis ({eur_es(DQF['eur_to_refund'],0)} a devolver)")],
       f"The analytics tool showed {P(SRM['share_B_exposed'],1)} of users in B instead of 50% (p = {SRM['p_exposed']:.4f}). A 1-point gap sounds harmless; with this many users it's a red siren. The culprit: Android 4.12 crashed on B's welcome screen before logging the view. The server-side assignment was fine, so the analysis uses that. Separately, a billing rule charged some B clients during their free month.",
       f"La herramienta de analítica mostraba un {Pes(SRM['share_B_exposed'],1)} de usuarios en B en vez del 50% (p = {dec(SRM['p_exposed'],4)[1]}). Un punto de diferencia parece poca cosa; con tantos usuarios es una sirena roja. El culpable: Android 4.12 se colgaba en la pantalla de bienvenida de B antes de registrar la visita. La asignación del servidor estaba bien, así que el análisis usa esa. Aparte, una regla de facturación cobró a algunos clientes de B durante su mes gratis.",
       "Check the plumbing before you read the results. Then read the results.",
       "Revisa las tuberías antes de leer los resultados. Luego lee los resultados."),
)

# ------------------------------------------------------------------ the page body
plan_grid = '<div class="ab-plan">' + "".join(
    f'<div class="{c}">' + E(f"ab_pl{i}_k", k_en, k_es, "b") + E(f"ab_pl{i}_v", v_en, v_es, "span") + "</div>" for i, (c, k_en, k_es, v_en, v_es) in enumerate([
    ("wide", "Hypothesis", "Hipótesis", "A free first month removes the fear of fees, so more new sign-ups fund their account, and the extra clients more than pay for the commissions we give away.",
     "Un primer mes gratis quita el miedo a las comisiones: más registros nuevos fondean su cuenta y los clientes extra compensan con creces las comisiones que regalamos."),
    ("", "Primary metric", "Métrica principal", "Funded within 14 days of sign-up", "Fondean en los 14 días siguientes al registro"),
    ("", "The metric that decides", "La métrica que decide", "Revenue per sign-up over 90 days (commissions + FX fees)", "Ingreso por registro a 90 días (comisiones + cambio de divisa)"),
    ("", "Guardrails", "Métricas de control", "KYC approval rate, median first deposit, no billing errors", "Tasa de KYC aprobado, mediana del primer depósito, sin errores de facturación"),
    ("", "Pre-registered split", "Segmentación registrada antes", "Self-declared experience: beginner / some / experienced", "Experiencia declarada: principiante / algo / experto"),
    ("", "Sample size", "Tamaño de muestra",
     f"{n_en(PL['n_per_arm_conversion'])} per arm to spot {PL['mde_pp']*100:.0f} pp on a {P(PL['baseline'])} baseline; {n_en(PL['n_per_arm_revenue'])} per arm for €{PL['rev_mde']:.2f} of revenue. α 0.05, power 80%.",
     f"{n_es(PL['n_per_arm_conversion'])} por grupo para detectar {PL['mde_pp']*100:.0f} pp sobre una base del {Pes(PL['baseline'])}; {n_es(PL['n_per_arm_revenue'])} por grupo para {dec(PL['rev_mde'])[1]} € de ingreso. α 0,05, potencia 80%."),
    ("", "Duration", "Duración", f"{PL['days_needed']} days needed, so we ran {PL['days_planned']}: four full weeks, so every weekday counts the same. No stopping early.",
     f"Hacían falta {PL['days_needed']} días, así que lo dejamos {PL['days_planned']}: cuatro semanas completas, para que cada día de la semana pese igual. Sin parar antes."),
    ("wide", "Decision rule", "Regla de decisión", "Ship if 90-day revenue per sign-up is not worse than control and the primary metric improves. If segments disagree, ship only where it pays.",
     "Lanzar si el ingreso por registro a 90 días no es peor que el control y la métrica principal mejora. Si los segmentos no coinciden, lanzar solo donde sale rentable.")]) ) + "</div>"

arms = ('<div class="ab-arms"><div class="ab-arm a"><span class="tag">A · CONTROL</span>' + E("ab_armA_h", "€3 per trade, from day one", "3 € por operación, desde el primer día", "h4")
        + E("ab_armA_p", "Today's sign-up flow. Plus the 0.25% FX fee on non-euro shares.", "El flujo de registro actual. Más la comisión del 0,25% por cambio de divisa en acciones fuera del euro.")
        + '</div><div class="ab-arm b"><span class="tag">B · FREE MONTH</span>' + E("ab_armB_h", "Your first 30 days of trades are free", "Tus primeros 30 días de operaciones, gratis", "h4")
        + E("ab_armB_p", "Same flow, with the offer up front. No commission for 30 days after the first deposit, then €3. FX fee still applies.", "El mismo flujo, con la oferta bien visible. Sin comisión durante 30 días tras el primer depósito y luego 3 €. La comisión de cambio se mantiene.")
        + "</div></div>")

look3 = PK["day3"]
body = f'''
<section id="ab-s1">
  <p class="eyebrow" data-i18n="ab_e1">01  The brief</p>
  {E("ab_h1", "Free trades for a month: genius growth hack or expensive gift?", "Un mes de operaciones gratis: ¿truco de crecimiento genial o regalo caro?", "h2")}
  {E("ab_p1a", "Kumo Invest is a fictional app for buying shares and ETFs. It charges €3 a trade. The growth team was sure that a free first month would get more new sign-ups to actually fund their account. Finance was sure it would just give money away. Both were a bit right.", "Kumo Invest es una app ficticia para comprar acciones y ETF. Cobra 3 € por operación. El equipo de crecimiento estaba convencido de que un primer mes gratis haría que más registros nuevos fondearan su cuenta. Finanzas estaba convencido de que solo serviría para regalar dinero. Los dos tenían algo de razón.")}
  {E("ab_p1b", "So we ran a proper A/B test: four weeks, a written plan before launch, and an honest readout at the end. This page walks through the whole thing: the plan, a dashboard you can play with, what we found, the stats underneath, and the two bugs that almost fooled us.", "Así que hicimos un test A/B como es debido: cuatro semanas, un plan por escrito antes de lanzar y una lectura honesta al final. Esta página lo recorre entero: el plan, un dashboard con el que puedes jugar, lo que encontramos, la estadística de debajo y los dos bugs que casi nos engañan.")}
  {E("ab_callout", "All data is synthetic, made by a documented script. Kumo Invest doesn't exist. Nothing here comes from, or describes results at, IG Group, Amazon, Nationale-Nederlanden, BBVA or any other employer.", "Todos los datos son sintéticos, creados con un script documentado. Kumo Invest no existe. Nada de esto procede de IG Group, Amazon, Nationale-Nederlanden, BBVA ni de ningún otro empleador, ni describe sus resultados.", "p", "callout")}
</section>
<section id="ab-s2">
  <p class="eyebrow" data-i18n="ab_e2">02  The plan</p>
  {E("ab_h2", "Write it down before you look", "Escríbelo antes de mirar", "h2")}
  {E("ab_p2", "Every new sign-up between 2 and 29 March 2026 was randomly put into A or B by the server, 50/50. Everything below was agreed before the first user saw anything, so nobody could move the goalposts later. Not even me.", "Cada registro nuevo entre el 2 y el 29 de marzo de 2026 fue asignado al azar a A o B por el servidor, al 50%. Todo lo de abajo se acordó antes de que el primer usuario viera nada, para que nadie pudiera mover la portería después. Ni siquiera yo.")}
  {arms}
  {plan_grid}
</section>
<section id="ab-s3">
  <p class="eyebrow" data-i18n="ab_e3">03  The dashboard</p>
  {E("ab_h3", "The experiment readout", "El panel del experimento", "h2")}
  {E("ab_p3", "Pick a metric and a group, then drag the slider back to an early day to see what you'd have concluded if you'd stopped there. Spoiler: the early days are very convincing and quite wrong about the size. Hover anything for the exact numbers.", "Elige una métrica y un grupo, y arrastra el control a un día temprano para ver qué habrías concluido si hubieras parado ahí. Spoiler: los primeros días son muy convincentes y se equivocan bastante con el tamaño del efecto. Pasa el ratón por cualquier sitio para ver las cifras exactas.")}
  <div class="ab-dash tcg-dash" id="ab-dash">
    <div class="ab-dash-head"><strong>Kumo Invest · Free-month test</strong><span data-i18n="ab_dash_tag">Synthetic data · sign-ups 2–29 Mar 2026</span></div>
    <div class="ab-filters"></div><div class="ab-verdict"></div><div class="ab-kpis"></div><div class="ab-grid"></div><p class="ab-note"></p>
  </div>
  <noscript><p>The interactive dashboard needs JavaScript.</p></noscript>
</section>
<section id="ab-s4">
  <p class="eyebrow" data-i18n="ab_e4">04  What happened</p>
  {E("ab_h4", "Four slides for the Monday meeting", "Cuatro diapositivas para la reunión del lunes", "h2")}
  {E("ab_p4", "Headline first, then the evidence, then what it means. The way I'd actually present it.", "Primero el titular, luego la evidencia y después qué significa. Tal y como lo presentaría de verdad.")}
  <div class="ab-slides">{"".join(slides)}</div>
  {E("ab_h4b", "So, what do we do?", "Entonces, ¿qué hacemos?", "h3")}
  <ol class="ci-recs">
    {E("ab_r1", f"<strong>Ship the free month to beginners only.</strong> That's about {n_en(IM['extra_funded_beginners_month'])} extra funded beginners and {eur(IM['beginner_rev_month'],0)} of extra 90-day revenue a month, at today's sign-up volume.", f"<strong>Lanzar el mes gratis solo para principiantes.</strong> Son unos {n_es(IM['extra_funded_beginners_month'])} principiantes fondeados más y {eur_es(IM['beginner_rev_month'],0)} de ingreso extra a 90 días al mes, con el volumen de registros actual.", "li")}
    {E("ab_r2", f"<strong>Keep €3 a trade for everyone else.</strong> Rolling it out to all would cost roughly {eur(-IM['all_rev_month_if_shipped'],0)} a month in 90-day revenue. Next test for them: a cheaper hook, like the first five trades free.", f"<strong>Mantener 3 € por operación para el resto.</strong> Lanzarlo a todos costaría unos {eur_es(-IM['all_rev_month_if_shipped'],0)} al mes en ingreso a 90 días. Siguiente test para ellos: un gancho más barato, como las cinco primeras operaciones gratis.", "li")}
    {E("ab_r3", f"<strong>Keep a 10% holdout</strong> of beginners on €3 for a quarter, to confirm the payback holds beyond 90 days. And refund the {n_en(DQF['users'])} clients the billing bug charged.", f"<strong>Mantener un 10% de principiantes como grupo de control</strong> con 3 € durante un trimestre, para confirmar que la recuperación se mantiene más allá de 90 días. Y devolver el dinero a los {n_es(DQF['users'])} clientes a los que cobró el bug de facturación.", "li")}
  </ol>
</section>
<section id="ab-s5">
  <p class="eyebrow" data-i18n="ab_e5">05  Under the hood</p>
  {E("ab_h5", "The stats, without the hand-waving", "La estadística, sin rodeos", "h2")}
  {E("ab_h5a", "Step zero: is the split actually 50/50?", "Paso cero: ¿el reparto es de verdad 50/50?", "h3")}
  {E("ab_p5a", f"A sample-ratio mismatch (SRM) check is a chi-square test on how many users landed in each arm. Server-side assignments: {n_en(SRM['assigned_A'])} vs {n_en(SRM['assigned_B'])}, p = {SRM['p_assigned']:.2f}. Fine. Client-side exposures: {n_en(SRM['exposed_A'])} vs {n_en(SRM['exposed_B'])}, p = {SRM['p_exposed']:.4f}. Not fine. Splitting by app version pointed straight at Android 4.12, between its release and the hot-fix.", f"Un control de desajuste de reparto (SRM) es un test chi-cuadrado sobre cuántos usuarios cayeron en cada grupo. Asignaciones del servidor: {n_es(SRM['assigned_A'])} vs {n_es(SRM['assigned_B'])}, p = {dec(SRM['p_assigned'])[1]}. Bien. Exposiciones registradas por la app: {n_es(SRM['exposed_A'])} vs {n_es(SRM['exposed_B'])}, p = {dec(SRM['p_exposed'],4)[1]}. Mal. Al separar por versión de la app, todo apuntaba a Android 4.12, entre su lanzamiento y el parche.")}
  {fig(2, "Spot the broken app version", "Encuentra la versión rota de la app", srm_chart(),
       "Share of logged exposures that were in B, by app version. Every version sits near 50% except one. Fix: analyse on server-side assignment (intention-to-treat), which the crash couldn't touch.",
       "Porcentaje de exposiciones registradas que estaban en B, por versión de la app. Todas rondan el 50% menos una. Solución: analizar sobre la asignación del servidor (intención de tratar), que el fallo no podía tocar.", "srm_by_app_version.csv")}
  {E("ab_h5b", "Why you shouldn't peek (and how to peek safely)", "Por qué no deberías mirar antes de tiempo (y cómo hacerlo con seguridad)", "h3")}
  {E("ab_p5b", f"On day 3, with only {n_en(look3['n'])} sign-ups, funding was up {pp(look3['f_diff'])} with p &lt; 0.001. Tempting! The final answer was {pp(F14['diff'])}: real, but much smaller. Early results exaggerate. And when there's no effect at all, peeking every day and stopping at the first p &lt; 0.05 manufactures winners. I checked by running {n_en(AA['sims'])} fake A/A tests on the control group:", f"El día 3, con solo {n_es(look3['n'])} registros, el fondeo subía {ppes(look3['f_diff'])} con p &lt; 0,001. ¡Tentador! La respuesta final fue {ppes(F14['diff'])}: real, pero bastante menor. Los primeros resultados exageran. Y cuando no hay ningún efecto, mirar cada día y parar en el primer p &lt; 0,05 fabrica ganadores. Lo comprobé con {n_es(AA['sims'])} tests A/A falsos sobre el grupo de control:")}
  {fig(3, "How often a test with no real effect “wins”", "Con qué frecuencia «gana» un test sin efecto real", aa_chart(),
       f"Control users split at random into two fake arms, {n_en(AA['sims'])} times, and checked daily for 28 days. The sequential rule only calls a winner when |z| beats {R['seq']['c']:.2f} ÷ √(share of data seen), a boundary calibrated by simulation to keep the false-positive rate at 5%. It's the light band in the dashboard.",
       f"Usuarios de control repartidos al azar en dos grupos falsos, {n_es(AA['sims'])} veces, y revisados cada día durante 28 días. La regla secuencial solo declara un ganador cuando |z| supera {dec(R['seq']['c'])[1]} ÷ √(fracción de datos vista), una frontera calibrada por simulación para mantener los falsos positivos en el 5%. Es la banda clara del dashboard.")}
  {E("ab_h5c", "The full scorecard", "El marcador completo", "h3")}
  {fig(4, "B vs A on every metric in the plan", "B vs A en todas las métricas del plan", scorecard(),
       "Relative difference with 95% confidence interval, intention-to-treat, all sign-ups. Blue: B clearly better. Grey: can't tell. Revenue is capped at the 99th percentile so a couple of whales can't swing the answer.",
       "Diferencia relativa con intervalo de confianza del 95%, por intención de tratar, todos los registros. Azul: B claramente mejor. Gris: no se puede saber. El ingreso tiene un tope en el percentil 99 para que un par de «ballenas» no decidan el resultado.", "results_overall.csv")}
  {E("ab_h5d", "Same offer, three different stories", "La misma oferta, tres historias distintas", "h3")}
  {E("ab_p5d", f"To get tighter intervals for free, I used regression adjustment (the idea behind CUPED): model revenue on things known <em>before</em> the user saw A or B (experience, stated deposit plans, platform, channel, country) and read the treatment effect from that model. It can't add bias, because those inputs can't be affected by the variant. Here it narrowed the revenue interval by {P(AR['all']['ci_narrower'])}, worth about {P(1/(1-AR['all']['ci_narrower'])**2-1)} more sample. The interaction test (does the effect differ by experience?) gives p &lt; 0.0001.", f"Para estrechar los intervalos gratis usé ajuste por regresión (la idea detrás de CUPED): modelar el ingreso con datos conocidos <em>antes</em> de que el usuario viera A o B (experiencia, depósito previsto, plataforma, canal, país) y leer el efecto del tratamiento en ese modelo. No puede añadir sesgo, porque esas variables no pueden verse afectadas por la variante. Aquí estrechó el intervalo del ingreso un {Pes(AR['all']['ci_narrower'])}, el equivalente a un {Pes(1/(1-AR['all']['ci_narrower'])**2-1)} más de muestra. El test de interacción (¿el efecto cambia según la experiencia?) da p &lt; 0,0001.")}
  {fig(5, "Revenue effect by experience", "Efecto en ingreso según experiencia", seg_rev(),
       f"Difference in 90-day revenue per sign-up, B minus A, regression-adjusted, 95% CI. Chance B is better: beginners {prob(AR['beginner']['prob_B_better'])}, experienced {prob(AR['experienced']['prob_B_better'])}.",
       f"Diferencia en ingreso por registro a 90 días, B menos A, ajustada por regresión, IC 95%. Probabilidad de que B sea mejor: principiantes {prob(AR['beginner']['prob_B_better'], True)}, expertos {prob(AR['experienced']['prob_B_better'], True)}.", "adjusted_rev_w.csv")}
  {E("ab_p5e", f"<strong>Limits.</strong> 90 days is the window we can see; beginners only break even around day {BE}, so the long-term case relies on the habit sticking (hence the holdout). Revenue excludes the cost of serving clients. “Experience” is self-declared, so a few people who called themselves experts probably weren't. And this is one test in one month; March markets might not be typical.", f"<strong>Limitaciones.</strong> 90 días es lo que podemos ver; los principiantes no recuperan hasta el día {BE} aproximadamente, así que el caso a largo plazo depende de que el hábito se mantenga (de ahí el grupo de control). El ingreso no descuenta el coste de atender a los clientes. La «experiencia» es declarada, así que alguno que se dijo experto probablemente no lo era. Y es un solo test en un solo mes; puede que los mercados de marzo no fueran los típicos.")}
</section>
<section id="ab-s6">
  <p class="eyebrow" data-i18n="ab_e6">06  Data and quality</p>
  {E("ab_h6", "Trust the plumbing first", "Primero, fíate de las tuberías", "h2")}
  {E("ab_p6", "Five raw tables, loaded into DuckDB and cleaned in SQL into one row per sign-up with every metric in the plan. Each known problem is counted, handled and checked again; the pipeline stops if anything is left or revenue doesn't reconcile.", "Cinco tablas brutas, cargadas en DuckDB y limpiadas en SQL hasta una fila por registro con todas las métricas del plan. Cada problema conocido se cuenta, se trata y se vuelve a comprobar; el proceso se para si queda algo o si el ingreso no cuadra.")}
  <div class="ci-schema">
    <div><b>users</b>{E("ab_sc1", "One row per sign-up: platform, app version, country, channel, experience, stated deposit plans.", "Una fila por registro: plataforma, versión de la app, país, canal, experiencia, depósito previsto.", "span")}</div>
    <div><b>assignments</b>{E("ab_sc2", "Server-side: which arm each user was put in. The source of truth.", "Del servidor: a qué grupo se asignó cada usuario. La fuente de verdad.", "span")}</div>
    <div><b>exposures</b>{E("ab_sc3", "App-side: when the user actually saw the welcome screen. Used only to check the plumbing.", "De la app: cuándo vio el usuario la pantalla de bienvenida. Solo sirve para revisar las tuberías.", "span")}</div>
    <div><b>events</b>{E("ab_sc4", "Funnel events: KYC submitted and approved, first deposit (amount, method), first trade.", "Eventos del embudo: KYC enviado y aprobado, primer depósito (importe, método), primera operación.", "span")}</div>
    <div><b>trades</b>{E("ab_sc5", "User × day: trades, notional, commission and FX fee.", "Usuario × día: operaciones, nominal, comisión y cambio de divisa.", "span")}</div>
  </div>
  {dq_table}
  {E("ab_dqf", f"<strong>Also found:</strong> {n_en(DQF['users'])} B clients were charged commission inside their free month ({eur(DQF['eur_to_refund'],0)} in total). Kept in revenue, since it's what they actually paid, and sent to billing for refunds.", f"<strong>También encontrado:</strong> a {n_es(DQF['users'])} clientes de B se les cobró comisión dentro de su mes gratis ({eur_es(DQF['eur_to_refund'],0)} en total). Se mantiene en el ingreso, porque es lo que pagaron de verdad, y se ha pasado a facturación para devolverlo.")}
  {E("ab_h6b", "Definitions and judgement calls", "Definiciones y decisiones de criterio", "h3")}
  <ul>
    {E("ab_d1", "<strong>Funded</strong> = first deposit within 14 days of sign-up. Both arms get exactly the same window.", "<strong>Fondea</strong> = primer depósito en los 14 días siguientes al registro. Los dos grupos tienen exactamente la misma ventana.", "li")}
    {E("ab_d2", f"<strong>Revenue</strong> = commissions + FX fees in the 90 days after sign-up, capped at the 99th percentile ({eur(R['winsor_cap'])}). " + tag_assume(), f"<strong>Ingreso</strong> = comisiones + cambio de divisa en los 90 días tras el registro, con tope en el percentil 99 ({eur_es(R['winsor_cap'])}). " + tag_assume(), "li")}
    {E("ab_d3", "<strong>Intention-to-treat</strong>: everyone counts in the arm the server assigned, whether or not their app logged the screen.", "<strong>Intención de tratar</strong>: cada usuario cuenta en el grupo que le asignó el servidor, lo registrara su app o no.", "li")}
    {E("ab_d4", f"<strong>Plan inputs</strong>: {P(PL['baseline'])} baseline funding and a €{PL['rev_sd']:.0f} revenue spread came from February's sign-ups. " + tag_assume(), f"<strong>Datos del plan</strong>: la base del {Pes(PL['baseline'])} de fondeo y la dispersión de ingreso de {PL['rev_sd']:.0f} € salen de los registros de febrero. " + tag_assume(), "li")}
    {E("ab_d5", "<strong>Experience</strong> is what the user said at sign-up, before seeing A or B, so it's safe to split on.", "<strong>La experiencia</strong> es lo que el usuario declaró al registrarse, antes de ver A o B, así que es seguro segmentar por ella.", "li")}
  </ul>
</section>
<section id="ab-s7">
  <p class="eyebrow" data-i18n="ab_e7">07  Reproduce</p>
  {E("ab_h7", "Run it yourself", "Ejecútalo tú mismo", "h2")}
  <pre class="ci-code">pip install duckdb pandas numpy scipy
python data/generate_data.py     # synthetic raw data (seed 11)
python run_pipeline.py           # DuckDB model + quality checks, fails on bad data
python analysis/analysis.py      # stats, outputs/*.csv, results.json, dashboard data
python analysis/build_page.py    # rebuilds this page</pre>
  <ul class="ci-files">
    <li><a href="pricing-experiment/sql/01_staging.sql">sql/01_staging.sql</a>{E("ab_fl1", "Cleaning, and why the server log wins", "Limpieza, y por qué gana el registro del servidor", "span")}</li>
    <li><a href="pricing-experiment/sql/02_experiment_facts.sql">sql/02_experiment_facts.sql</a>{E("ab_fl2", "One row per sign-up with every metric", "Una fila por registro con todas las métricas", "span")}</li>
    <li><a href="pricing-experiment/sql/03_quality_checks.sql">sql/03_quality_checks.sql</a>{E("ab_fl3", "Data-quality checks and revenue reconciliation", "Controles de calidad y conciliación de ingresos", "span")}</li>
    <li><a href="pricing-experiment/sql/04_dashboard_marts.sql">sql/04_dashboard_marts.sql</a>{E("ab_fl4", "Aggregates behind the dashboard", "Agregados que alimentan el dashboard", "span")}</li>
    <li><a href="pricing-experiment/analysis/analysis.py">analysis/analysis.py</a>{E("ab_fl5", "Power, SRM, A/A simulation, sequential boundary, regression adjustment", "Potencia, SRM, simulación A/A, frontera secuencial, ajuste por regresión", "span")}</li>
    <li><a href="pricing-experiment/dashboard.js">dashboard.js</a>{E("ab_fl6", "The dashboard: plain JavaScript and SVG, stats recomputed live", "El dashboard: JavaScript y SVG puros, estadística recalculada en vivo", "span")}</li>
    <li><a href="pricing-experiment/data/generate_data.py">data/generate_data.py</a>{E("ab_fl7", "How the synthetic data is made, including the planted bugs", "Cómo se generan los datos sintéticos, con los bugs sembrados", "span")}</li>
  </ul>
</section>'''
snip = ROOT.parent / "_snippets" / "data-section-pricing-experiment.html"
if snip.exists(): body += "\n" + snip.read_text()

side = [("Role", "Analyst: design, analysis, readout", "Rol", "Analista: diseño, análisis y presentación"),
        ("Audience", "Growth, finance and product leads", "Público", "Responsables de crecimiento, finanzas y producto"),
        ("Tools", "SQL (DuckDB) · Python · SciPy · JavaScript/SVG", "Herramientas", "SQL (DuckDB) · Python · SciPy · JavaScript/SVG"),
        ("Data", "Synthetic investing app, Mar–Jun 2026", "Datos", "App de inversión sintética, mar–jun 2026")]
dl = "".join(f'<dt data-i18n="ab_dt{i}">{a}</dt><dd data-i18n="ab_dd{i}">{b}</dd>' for i, (a, b, _, _) in enumerate(side))
for i, (_, _, c, d) in enumerate(side): ES[f"ab_dt{i}"] = c; ES[f"ab_dd{i}"] = d
jump = [("ab_j1", "The brief", "El encargo", 1), ("ab_j2", "The plan", "El plan", 2), ("ab_j3", "Dashboard", "Dashboard", 3),
        ("ab_j4", "What happened", "Qué pasó", 4), ("ab_j5", "Under the hood", "La estadística", 5), ("ab_j6", "Data and quality", "Datos y calidad", 6),
        ("ab_j7", "Reproduce", "Reprodúcelo", 7), ("ab_j8", "Download the data", "Descarga los datos", "data")]
for k, en, es, _ in jump: ES[k] = es
ES.update({"ab_e1": "01  El encargo", "ab_e2": "02  El plan", "ab_e3": "03  El dashboard", "ab_e4": "04  Qué pasó",
           "ab_e5": "05  La estadística", "ab_e6": "06  Datos y calidad", "ab_e7": "07  Reprodúcelo",
           "ab_dash_tag": "Datos sintéticos · registros 2–29 mar 2026",
           "ab_hero_e": "Caso 04 · Fintech · test A/B de precios", "ab_status": "Versión 1 · dic 2026", "ab_synth": "Datos 100% sintéticos",
           "ab_title": "El experimento del mes gratis"})

cube = Path("outputs/dashboard_data.json").read_text()
Path("dashboard-data.js").write_text("window.AB_DATA=" + cube + ";\n")

# header (with the site logo) is copied from a sibling page so it stays in sync with the site
sib = (ROOT.parent / "insurance-retention.html").read_text()
header = re.search(r'<header class="topbar">.*?</header>', sib, re.S).group(0)

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#1a1b26">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="icon" href="../favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="../apple-touch-icon.png">
  <meta name="description" content="The Free-Month Experiment: an A/B test case study by Gonzalo Jiménez Sauri. Test plan, power, an interactive readout dashboard, sample-ratio mismatch, peeking, regression adjustment and a clear call, on synthetic data.">
  <title>The Free-Month Experiment — Gonzalo Jiménez Sauri</title>
  <script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=t;var l=localStorage.getItem('lang');if(!l)l=(navigator.language||'en').toLowerCase().indexOf('es')===0?'es':'en';document.documentElement.lang=l;}}catch(e){{}}}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../tokens.css">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="project.css">
  <link rel="stylesheet" href="customer-intelligence/case-study.css">
  <link rel="stylesheet" href="pricing-experiment/abt.css">
</head>
<body>
{header}
<main id="top">
  <section class="project-hero page-wrap">
    <a href="../index.html#work" class="back-link" data-i18n="cs_back">← All case studies</a>
    <p class="eyebrow" data-i18n="ab_hero_e">Case study 04 · Fintech · pricing A/B test</p>
    <h1 data-i18n="ab_title">The Free-Month Experiment</h1>
    {E("ab_lede", "An investing app gave new clients a month of free trades. More of them signed up and funded. But did it make any money? A full A/B test, from the plan to the call, with two bugs caught along the way.", "Una app de inversión regaló a sus nuevos clientes un mes de operaciones gratis. Más gente se registró y fondeó. Pero ¿ganó dinero? Un test A/B completo, del plan a la decisión, con dos bugs cazados por el camino.", "p", "project-lede")}
    <div class="brief-status"><span><i></i> <span data-i18n="ab_status">Version 1 · Dec 2026</span></span><span data-i18n="ab_synth">100% synthetic data</span></div>
    {kpi_html}
  </section>
  <section class="project-body page-wrap">
    <aside class="project-sidebar">
      <p class="eyebrow" data-i18n="cs_glance">At a glance</p>
      <dl>{dl}</dl>
      <nav class="ci-jump">{"".join(f'<a href="#{n if n == "data" else "ab-s" + str(n)}" data-i18n="{k}">{en}</a>' for k, en, es, n in jump)}</nav>
      <a class="text-link" href="../cv/Gonzalo-Jimenez-Sauri-CV-EN.pdf" data-cv download><span data-i18n="cta_cv">Download CV</span> <span>↓</span></a>
    </aside>
    <div class="brief-content ci-content">
{body}
      <a class="button brief-button" href="../index.html#work"><span data-i18n="cs_all">See all case studies</span> <span>→</span></a>
    </div>
  </section>
</main>
<footer class="footer"><div class="page-wrap footer-inner"><span>© <span id="year"></span> Gonzalo Jiménez Sauri</span><span class="dim" data-i18n="colophon">Colours: Tokyo Night · Type: Geist · Data: synthetic</span><a href="#top" data-i18n="back_top">Back to top ↑</a></div></footer>
<script>window.I18N_ES = {json.dumps(ES, ensure_ascii=False, indent=0)};</script>
<script src="pricing-experiment/dashboard-data.js"></script>
<script src="pricing-experiment/dashboard.js"></script>
<script src="../script.js"></script>
<script src="../effects.js" defer></script>
</body>
</html>
'''
out.write_text(html)
print("wrote", out, f"{len(html)/1024:.0f} KB,", len(ES), "ES strings")
