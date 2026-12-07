"""Static, theme-aware, bilingual inline-SVG charts for the model and pilot sections.
Colours come from tokens.css variables via case-study.css classes (ir-s1 = --c1 blue, ir-s2 = --c2 orange,
ir-so = --c-other), so the charts follow light/dark. Translatable text carries data-i18n keys (ES strings in ES).
Hover text uses data-tip, shown by dashboard.js's page-wide tooltip."""
import math
from html import escape

ES = {}
def T(key, en, es, **a):
    ES[key] = es
    return f'<text {attrs(a)} data-i18n="{key}">{en}</text>'
def X(s, **a):
    return f'<text {attrs(a)}>{s}</text>'
def attrs(a):
    return " ".join(f'{k.rstrip("_").replace("_", "-")}="{v}"' for k, v in a.items())
def tip(s):
    return f'data-tip="{escape(s, quote=True)}"'
def svg(w, h, body, label):
    return f'<svg class="ir-svg" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">{body}</svg>'
def hbar(x, y, w, h, r=4):
    """bar anchored at x, rounded at the far end (works for negative w too)"""
    if abs(w) < .5: return ""
    s = 1 if w > 0 else -1; r = min(r, h / 2, abs(w))
    e = x + w
    return (f'M{x:.1f},{y:.1f}H{e - s*r:.1f}Q{e:.1f},{y:.1f} {e:.1f},{y + r:.1f}V{y + h - r:.1f}'
            f'Q{e:.1f},{y + h:.1f} {e - s*r:.1f},{y + h:.1f}H{x:.1f}Z')
def vbar(x, y0, w, h, r=4):
    """bar standing on baseline y0, rounded top"""
    if h < .5: return ""
    r = min(r, w / 2, h); y = y0 - h
    return (f'M{x:.1f},{y0:.1f}V{y + r:.1f}Q{x:.1f},{y:.1f} {x + r:.1f},{y:.1f}H{x + w - r:.1f}'
            f'Q{x + w:.1f},{y:.1f} {x + w:.1f},{y + r:.1f}V{y0:.1f}Z')
def legend(items):
    return '<div class="ir-legend">' + "".join(
        f'<span><i class="sw {c}"></i><span data-i18n="{k}">{en}</span></span>' for c, k, en, es in items) + "</div>"
def legend_es(items):
    for c, k, en, es in items: ES[k] = es

DRV = {
    "Poor claim experience": "Mala experiencia con un siniestro",
    "Direct online (vs bancassurance)": "Directo online (vs bancaseguros)",
    "Premium +10% at renewal (from 3%)": "Prima +10% al renovar (desde 3%)",
    "First renewal": "Primera renovación",
    "Pays monthly by card (vs annual debit)": "Paga mensual con tarjeta (vs domiciliación anual)",
    "Age under 30 (vs 30–44)": "Menor de 30 años (vs 30–44)",
    "Tied agent (vs bancassurance)": "Agente (vs bancaseguros)",
    "Life (vs home)": "Vida (vs hogar)",
    "Holds 2+ products": "Tiene 2+ productos",
}
def key(s): return "ir_l_" + "".join(c for c in s.lower() if c.isalnum())[:28]

def odds_chart(odds):
    """odds ratios on a log scale around 1 (no effect)"""
    W, rowh, L, Tp, R = 640, 30, 250, 10, 50
    items = sorted(odds.items(), key=lambda kv: -kv[1])
    H = Tp + rowh * len(items) + 30
    lo, hi = math.log(.35), math.log(3.2)
    sx = lambda v: L + (math.log(v) - lo) / (hi - lo) * (W - L - R)
    g = ""
    for v in (.5, 1, 2, 3):
        g += f'<line class="{"ir-ref" if v == 1 else "ir-grid"}" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{Tp}" y2="{H-24}"/>'
        g += X(f"{v:g}×", x=f"{sx(v):.1f}", y=H-10, text_anchor="middle")
    for i, (d, v) in enumerate(items):
        y = Tp + i * rowh
        cls = "ir-s2" if v > 1 else "ir-s1"
        g += (f'<g {tip(f"<b>{d}</b><br>odds of lapsing × {v:.2f}")}><rect class="ir-hit" x="0" y="{y}" width="{W}" height="{rowh}"/>'
              + T(key(d), d, DRV[d], x=L-12, y=y+rowh/2+4, text_anchor="end", class_="ir-lbl")
              + f'<path class="{cls}" d="{hbar(sx(1), y+8, sx(v)-sx(1), rowh-16)}"/>'
              + X(f"{v:.1f}×", x=f"{sx(v) + (8 if v > 1 else -8):.1f}", y=y+rowh/2+4, text_anchor="start" if v > 1 else "end", class_="ir-val")
              + "</g>")
    g += T("ir_or_lo", "← lowers lapse risk", "← reduce el riesgo de baja", x=f"{sx(1)-8:.1f}", y=H-24+14+12, text_anchor="end")
    g += T("ir_or_hi", "raises lapse risk →", "aumenta el riesgo de baja →", x=f"{sx(1)+8:.1f}", y=H-24+14+12)
    return svg(W, H + 14, g, "Effect of each factor on the odds of lapsing at renewal")

def decile_chart(dd):
    W, H, L, B, Tp, R = 640, 250, 44, 40, 14, 10
    pw, ph = W - L - R, H - Tp - B
    mx = max(dd.actual.max(), dd.predicted.max()); top = math.ceil(mx * 10) / 10
    sy = lambda v: Tp + ph - v / top * ph
    bw = pw / 10; g = ""
    step = .1 if top >= .3 else .05
    for k in range(int(round(top / step)) + 1):
        v = k * step
        g += f'<line class="ir-grid" x1="{L}" x2="{W-R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(f"{v:.0%}", x=L-6, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for r in dd.itertuples():
        x = L + (r.decile - 1) * bw
        g += (f'<g {tip(f"<b>Risk decile {r.decile}</b><br>actual {r.actual:.1%} · predicted {r.predicted:.1%}<br>{r.n:,} renewals")}>'
              f'<rect class="ir-hit" x="{x:.1f}" y="{Tp}" width="{bw:.1f}" height="{ph}"/>'
              f'<path class="ir-s1" d="{vbar(x+bw*.2, sy(0), bw*.6, sy(0)-sy(r.actual))}"/>'
              f'<circle class="ir-dot2" cx="{x+bw/2:.1f}" cy="{sy(r.predicted):.1f}" r="5"/>'
              + X(str(r.decile), x=f"{x+bw/2:.1f}", y=H-B+16, text_anchor="middle") + "</g>")
    g += f'<line class="ir-base" x1="{L}" x2="{W-R}" y1="{sy(0)}" y2="{sy(0)}"/>'
    g += T("ir_dec_x", "Risk decile in 2025 (1 = highest predicted risk)", "Decil de riesgo en 2025 (1 = mayor riesgo previsto)", x=L+pw/2, y=H-4, text_anchor="middle")
    it = [("s1", "ir_dec_la", "Actual lapse rate", "Tasa de baja real"), ("s2", "ir_dec_lp", "Predicted by the model", "Prevista por el modelo")]
    legend_es(it)
    return legend(it) + svg(W, H, g, "Actual and predicted lapse rate by risk decile")

BAND = {"Low": "Bajo", "Medium": "Medio", "High": "Alto", "Very high": "Muy alto"}
def uplift_chart(bands):
    W, H, L, B, Tp, R = 640, 260, 44, 44, 26, 10
    pw, ph = W - L - R, H - Tp - B
    top = .5; sy = lambda v: Tp + ph - v / top * ph
    gw = pw / len(bands); g = ""
    for k in range(6):
        v = top * k / 5
        g += f'<line class="ir-grid" x1="{L}" x2="{W-R}" y1="{sy(v):.1f}" y2="{sy(v):.1f}"/>' + X(f"{v:.0%}", x=L-6, y=f"{sy(v)+3.5:.1f}", text_anchor="end")
    for i, b in enumerate(bands):
        x0 = L + i * gw + gw * .2; w = gw * .28
        t = (f"<b>{b['band']} risk</b><br>no call: {b['lapse_control']:.1%} (n={b['n_control']:,.0f})<br>"
             f"call: {b['lapse_call']:.1%} (n={b['n_call']:,.0f})<br>saved {b['saved_pts']*100:.1f} pts (95% CI {b['lo']*100:.1f} to {b['hi']*100:.1f})")
        g += f'<g {tip(t)}><rect class="ir-hit" x="{L+i*gw:.1f}" y="{Tp}" width="{gw:.1f}" height="{ph}"/>'
        g += f'<path class="ir-so" d="{vbar(x0, sy(0), w, sy(0)-sy(b["lapse_control"]))}"/>'
        g += f'<path class="ir-s1" d="{vbar(x0+w+3, sy(0), w, sy(0)-sy(b["lapse_call"]))}"/>'
        g += X(f"{b['lapse_control']:.0%}", x=f"{x0+w/2:.1f}", y=f"{sy(b['lapse_control'])-5:.1f}", text_anchor="middle", class_="ir-val sm")
        g += X(f"{b['lapse_call']:.0%}", x=f"{x0+w*1.5+3:.1f}", y=f"{sy(b['lapse_call'])-5:.1f}", text_anchor="middle", class_="ir-val sm")
        sig = b["lo"] > 0
        g += X(f"−{b['saved_pts']*100:.1f} pts" + ("" if sig else " (n.s.)"), x=f"{x0+w+1.5:.1f}", y=f"{sy(b['lapse_control'])-20:.1f}",
               text_anchor="middle", class_="strong" if sig else "")
        g += T(f"ir_band_{i}", b["band"], BAND[b["band"]], x=f"{x0+w+1.5:.1f}", y=H-B+16, text_anchor="middle") + "</g>"
    g += f'<line class="ir-base" x1="{L}" x2="{W-R}" y1="{sy(0)}" y2="{sy(0)}"/>'
    g += T("ir_up_x", "Predicted lapse risk at renewal (quarters of the pilot)", "Riesgo de baja previsto al renovar (cuartiles del piloto)", x=L+pw/2, y=H-6, text_anchor="middle")
    it = [("so", "ir_up_lc", "Not called (control)", "Sin llamada (control)"), ("s1", "ir_up_lt", "Called (pilot)", "Con llamada (piloto)")]
    legend_es(it)
    return legend(it) + svg(W, H, g, "Lapse rate with and without a retention call, by predicted risk")

def value_chart(bands, cost):
    W, rowh, L, Tp, R = 640, 34, 110, 8, 60
    H = Tp + rowh * len(bands) + 28
    vals = [b["value_per_call"] for b in bands]
    lo, hi = min(min(vals), 0) - 5, max(vals) + 5
    sx = lambda v: L + (v - lo) / (hi - lo) * (W - L - R)
    g = ""
    for v in range(int(math.ceil(lo / 10) * 10), int(hi) + 1, 10):
        g += f'<line class="{"ir-ref" if v == 0 else "ir-grid"}" x1="{sx(v):.1f}" x2="{sx(v):.1f}" y1="{Tp}" y2="{H-22}"/>' + X(f"{'−' if v < 0 else ''}€{abs(v)}", x=f"{sx(v):.1f}", y=H-8, text_anchor="middle")
    for i, b in enumerate(bands):
        y = Tp + i * rowh; v = b["value_per_call"]
        cls = "ir-s1" if v > 0 else "ir-so"
        g += (f'<g {tip(f"<b>{b["band"]} risk</b><br>net value per call €{v:.1f}<br>(saved {b["saved_pts"]*100:.1f} pts × avg premium €{b["avg_premium"]:.0f} × margin × years − €{cost:.0f} call)")}>'
              f'<rect class="ir-hit" x="0" y="{y}" width="{W}" height="{rowh}"/>'
              + T(f"ir_band_{i}", b["band"], BAND[b["band"]], x=L-12, y=y+rowh/2+4, text_anchor="end", class_="ir-lbl")
              + f'<path class="{cls}" d="{hbar(sx(0), y+8, sx(v)-sx(0), rowh-16)}"/>'
              + X(f"{'+' if v > 0 else '−'}€{abs(v):.0f}", x=f"{sx(v)+(8 if v > 0 else -8):.1f}", y=y+rowh/2+4,
                  text_anchor="start" if v > 0 else "end", class_="ir-val") + "</g>")
    return svg(W, H, g, "Net value per retention call by predicted risk band")
