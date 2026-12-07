"""Theme-aware, bilingual inline-SVG charts for the case-study page.
Colours come from the site's CSS variables (see case-study.css), so charts follow light/dark mode.
Text that needs translating carries data-i18n keys; their Spanish strings are collected in ES."""
import json
import pandas as pd

ES = {}
def T(key, en, es, **attrs):
    """translatable <text>"""
    ES[key] = es
    a = " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<text {a} data-i18n="{key}">{en}</text>'
def X(en, **attrs):
    a = " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in attrs.items())
    return f'<text {a}>{en}</text>'

CH = {"referral": ("Referral", "Recomendación"), "email_newsletter": ("Email newsletter", "Newsletter"),
      "organic_search": ("Organic search", "Búsqueda orgánica"), "marketplace": ("Marketplace", "Marketplace"),
      "paid_social": ("Paid social", "Redes sociales de pago")}
SEG = {"Core repeat buyers": "Recurrentes clave", "High returners": "Muchas devoluciones",
       "Deal seekers": "Cazadores de ofertas", "Recent low-frequency buyers": "Recientes, poco frecuentes",
       "Lapsed one-time buyers": "Compra única, inactivos"}
CAT = {"Kitchen": "Cocina", "Textiles": "Textil", "Decor": "Decoración", "Lighting": "Iluminación",
       "Furniture": "Muebles", "Garden": "Jardín"}
def key(s): return "ci_l_" + "".join(c for c in s.lower() if c.isalnum())

def svg(w, h, body, label):
    return (f'<svg class="ci-chart" viewBox="0 0 {w} {h}" role="img" aria-label="{label}" '
            f'preserveAspectRatio="xMidYMid meet">{body}</svg>')

def lorenz(df, top20):
    W, H, L, B, Tp, Rr = 640, 300, 48, 36, 14, 16
    pw, ph = W - L - Rr, H - Tp - B
    sx = lambda v: L + v * pw; sy = lambda v: Tp + (1 - v) * ph
    g = ""
    for v in (0, .25, .5, .75, 1):
        g += f'<line class="grid" x1="{L}" x2="{W-Rr}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
        g += X(f"{int(v*100)}%", x=L-8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
        g += X(f"{int(v*100)}%", x=f"{sx(v):.1f}", y=H-B+16, text_anchor="middle")
    g += f'<line class="ref" x1="{sx(0)}" y1="{sy(0)}" x2="{sx(1)}" y2="{sy(1)}"/>'
    g += T("ci_c1_eq", "equal value", "valor igual", x=f"{sx(.62):.1f}", y=f"{sy(.62)+16:.1f}")
    pts = [(0, 0)] + list(zip(df.customer_pct, df.margin_cum_share)) + [(1, 1)]
    d = " ".join(f"{'M' if i == 0 else 'L'}{sx(x):.1f},{sy(y):.1f}" for i, (x, y) in enumerate(pts))
    g += f'<path class="line accent" d="{d}"/>'
    g += f'<line class="guide" x1="{sx(.2):.1f}" x2="{sx(.2):.1f}" y1="{sy(0)}" y2="{sy(top20):.1f}"/>'
    g += f'<line class="guide" x1="{L}" x2="{sx(.2):.1f}" y1="{sy(top20):.1f}" y2="{sy(top20):.1f}"/>'
    g += f'<circle class="dot accent" cx="{sx(.2):.1f}" cy="{sy(top20):.1f}" r="5"><title>Top 20% of customers: {top20:.0%} of gross margin</title></circle>'
    g += T("ci_c1_note", f"Top 20% of customers → {top20:.0%} of margin", f"El 20% superior de clientes → {top20:.0%} del margen",
           x=f"{sx(.2)+12:.1f}", y=f"{sy(top20)+18:.1f}", class_="strong")
    g += T("ci_c1_x", "Customers, ranked by gross margin", "Clientes, ordenados por margen bruto", x=L+pw/2, y=H-2, text_anchor="middle")
    return svg(W, H, g, "Cumulative share of gross margin by share of customers")

def segment_bars(segs):
    W, rowh, L, Tp = 640, 46, 190, 26
    H = Tp + rowh * len(segs) + 8
    pw = W - L - 60
    g = (f'<rect class="sw muted" x="{L}" y="4" width="10" height="10" rx="2"/>'
         + T("ci_c2_lc", "Share of customers", "% de clientes", x=L+16, y=13)
         + f'<rect class="sw accent" x="{L+150}" y="4" width="10" height="10" rx="2"/>'
         + T("ci_c2_lm", "Share of gross margin", "% del margen bruto", x=L+166, y=13))
    for i, s in enumerate(segs):
        y = Tp + i * rowh
        g += T(key(s["segment"]), s["segment"], SEG[s["segment"]], x=L-12, y=y+19, text_anchor="end", class_="lbl")
        for j, (k, cls) in enumerate((("share_customers", "muted"), ("share_margin", "accent"))):
            v = s[k]; w = max(v * pw / .75, 2)
            yy = y + 6 + j * 15
            g += (f'<rect class="bar {cls}" x="{L}" y="{yy}" width="{w:.1f}" height="12" rx="2">'
                  f'<title>{s["segment"]}: {v:.0%}</title></rect>')
            g += X(f"{v:.0%}", x=f"{L+w+6:.1f}", y=yy+10)
    return svg(W, H, g, "Share of customers and gross margin by segment")

def retention_lines(curve):
    W, H, L, B, Tp, Rr = 640, 300, 44, 36, 14, 130
    pw, ph = W - L - Rr, H - Tp - B
    ymax = .25
    sx = lambda m: L + (m - 1) / 11 * pw; sy = lambda v: Tp + (1 - v / ymax) * ph
    g = ""
    for v in (0, .05, .1, .15, .2, .25):
        g += f'<line class="grid" x1="{L}" x2="{L+pw}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
        g += X(f"{v:.0%}", x=L-8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for m in (1, 3, 6, 9, 12):
        g += X(str(m), x=f"{sx(m):.1f}", y=H-B+16, text_anchor="middle")
    style = {"referral": "accent", "paid_social": "violet"}
    order = sorted(curve.columns, key=lambda c: c in style)  # highlighted lines drawn last
    ends = []
    for c in order:
        cls = style.get(c, "muted")
        ys = curve[c]
        d = " ".join(f"{'M' if i == 0 else 'L'}{sx(m):.1f},{sy(v):.1f}" for i, (m, v) in enumerate(ys.items()))
        g += f'<path class="line {cls}" d="{d}"/>'
        for m, v in ys.items():
            g += f'<circle class="hit" cx="{sx(m):.1f}" cy="{sy(v):.1f}" r="7"><title>{CH[c][0]}, month {m}: {v:.1%}</title></circle>'
        ends.append([sy(ys.iloc[-1]), c, cls])
    ends.sort()
    for i in range(1, len(ends)):  # avoid overlapping end labels
        if ends[i][0] - ends[i-1][0] < 13: ends[i][0] = ends[i-1][0] + 13
    for y, c, cls in ends:
        g += T(key(c), CH[c][0], CH[c][1], x=L+pw+8, y=f"{y+3.5:.1f}", class_="lbl " + ("strong" if cls != "muted" else ""))
    g += T("ci_c3_x", "Months after first order", "Meses tras el primer pedido", x=L+pw/2, y=H-2, text_anchor="middle")
    return svg(W, H, g, "Share of each acquisition cohort ordering again, by month after first order")

def cltv_bars(cl, ci):
    W, rowh, L, Tp = 640, 34, 150, 8
    H = Tp + rowh * len(cl) + 26
    pw = W - L - 70; vmax = 350
    sx = lambda v: L + v / vmax * pw
    g = ""
    for v in (0, 100, 200, 300):
        g += f'<line class="grid" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{Tp}" y2="{H-24}"/>'
        g += X(f"€{v}", x=f"{sx(v):.1f}", y=H-8, text_anchor="middle")
    for i, r in enumerate(cl.itertuples()):
        y = Tp + i * rowh + 6
        cls = "accent" if i == 0 else ("violet" if i == len(cl) - 1 else "muted")
        lo, hi = ci[r.acquisition_channel]
        g += T(key(r.acquisition_channel), *CH[r.acquisition_channel], x=L-12, y=y+13, text_anchor="end", class_="lbl")
        g += (f'<rect class="bar {cls}" x="{L}" y="{y}" width="{sx(r.margin_24m)-L:.1f}" height="18" rx="2">'
              f'<title>{CH[r.acquisition_channel][0]}: €{r.margin_24m:.0f} per customer (90% CI €{lo:.0f}–€{hi:.0f}, n={r.n})</title></rect>')
        g += f'<line class="whisker" x1="{sx(lo):.1f}" x2="{sx(hi):.1f}" y1="{y+9}" y2="{y+9}"/>'
        g += f'<line class="whisker" x1="{sx(lo):.1f}" x2="{sx(lo):.1f}" y1="{y+4}" y2="{y+14}"/><line class="whisker" x1="{sx(hi):.1f}" x2="{sx(hi):.1f}" y1="{y+4}" y2="{y+14}"/>'
        g += X(f"€{r.margin_24m:.0f}", x=f"{sx(hi)+8:.1f}", y=y+13, class_="strong")
    return svg(W, H, g, "Observed 24-month gross margin per customer by acquisition channel")

def lapse_bars(gb, base):
    W, H, L, B, Tp, Rr = 640, 260, 44, 40, 14, 16
    pw, ph = W - L - Rr, H - Tp - B
    sy = lambda v: Tp + (1 - v) * ph
    n = len(gb); bw = pw / n
    g = ""
    for v in (0, .25, .5, .75, 1):
        g += f'<line class="grid" x1="{L}" x2="{L+pw}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>'
        g += X(f"{int(v*100)}%", x=L-8, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for i, r in enumerate(gb.itertuples()):
        x = L + i * bw + 8
        cls = "accent" if r.gap_ratio_band in ("2-3", "3-5", "5+") else "muted"
        g += (f'<rect class="bar {cls}" x="{x:.1f}" y="{sy(r.lapse_rate):.1f}" width="{bw-16:.1f}" height="{sy(0)-sy(r.lapse_rate):.1f}" rx="2">'
              f'<title>Gap ratio {r.gap_ratio_band}: {r.lapse_rate:.0%} lapsed (n={r.customers})</title></rect>')
        g += X(f"{r.lapse_rate:.0%}", x=f"{x+(bw-16)/2:.1f}", y=f"{sy(r.lapse_rate)+15:.1f}", text_anchor="middle",
               class_="inbar" + ("" if cls == "accent" else " m"))
        g += X(r.gap_ratio_band.replace("-", "–") + "×", x=f"{x+(bw-16)/2:.1f}", y=H-B+16, text_anchor="middle")
    g += f'<line class="ref" x1="{L}" x2="{L+pw}" y1="{sy(base):.1f}" y2="{sy(base):.1f}"/>'
    g += T("ci_c5_base", f"all active customers: {base:.0%}", f"todos los clientes activos: {base:.0%}", x=L+6, y=f"{sy(base)-6:.1f}")
    g += T("ci_c5_x", "Days since last order ÷ customer's usual gap between orders",
           "Días desde el último pedido ÷ intervalo habitual del cliente", x=L+pw/2, y=H-4, text_anchor="middle")
    return svg(W, H, g, "Share of repeat customers with no order in the next 6 months, by gap ratio")

def lift_heatmap(lm):
    cats = ["Kitchen", "Textiles", "Decor", "Lighting", "Furniture", "Garden"]
    W, L, Tp, c = 640, 110, 40, 70
    H = Tp + 6 * 44 + 30
    ch = 44
    g = ""
    for j, b in enumerate(cats):
        g += T(key(b), b, CAT[b], x=L + j * c + c / 2, y=Tp - 10, text_anchor="middle", class_="lbl")
    for i, a in enumerate(cats):
        g += T(key(a), a, CAT[a], x=L - 10, y=Tp + i * ch + ch / 2 + 4, text_anchor="end", class_="lbl")
        for j, b in enumerate(cats):
            x, y = L + j * c, Tp + i * ch
            if a == b:
                g += f'<rect class="cell-empty" x="{x+1}" y="{y+1}" width="{c-2}" height="{ch-2}" rx="2"/>'
                continue
            v = lm[b][a]
            op = max(0.06, min(1, (v - 0.85) / 0.5))
            g += (f'<rect class="cell" x="{x+1}" y="{y+1}" width="{c-2}" height="{ch-2}" rx="2" style="fill-opacity:{op:.2f}">'
                  f'<title>Bought {a} → also bought {b}: lift {v:.2f}</title></rect>')
            g += X(f"{v:.2f}", x=x + c / 2, y=y + ch / 2 + 4, text_anchor="middle", class_="cellv" + (" on" if op > .55 else ""))
    g += T("ci_c6_note", "Rows: bought this category · Columns: also bought · 1.00 = no affinity",
           "Filas: compró esta categoría · Columnas: también compró · 1,00 = sin afinidad",
           x=L, y=H - 6, class_="side")
    return svg(W, H, g, "Category co-purchase lift matrix")
