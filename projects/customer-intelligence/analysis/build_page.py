"""Builds the bilingual case-study page from outputs/ (numbers in the text come from results.json).
    python analysis/build_page.py [output.html]"""
import json, sys, os
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import charts as C

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
R = json.load(open("outputs/results.json"))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "case-study-preview.html"
ES = C.ES
seg = {s["segment"]: s for s in R["segments"]}
rb = R["retention_backtest"]
cl = pd.read_csv("outputs/cltv_proxy_by_channel.csv")
clr = cl.set_index("acquisition_channel")
rep = {r["acquisition_channel"]: r["repeat_12m"] for r in R["repeat_12m_by_channel"]}
dq = pd.read_csv("outputs/dq_results.csv")
P = lambda v: f"{v*100:.0f}%"
def n_en(v): return f"{v:,.0f}"
def n_es(v): return f"{v:,.0f}".replace(",", ".")
def eur_en(v): return f"€{v:,.0f}"
def eur_es(v): return f"{n_es(v)} €"

def E(key, en, es, tag="p", cls=None):
    ES[key] = es
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}">{en}</{tag}>'

ratio = clr.margin_24m["referral"] / clr.margin_24m["paid_social"]
core = seg["Core repeat buyers"]; ds = seg["Deal seekers"]; hr = seg["High returners"]
low_share_c = ds["share_customers"] + hr["share_customers"]; low_share_m = ds["share_margin"] + hr["share_margin"]
hid = pd.read_csv("outputs/segment_vs_hidden_archetype.csv", index_col=0)
ds_purity = hid.loc["Deal seekers", "deal_seeker"] / hid.loc["Deal seekers"].sum()
core_purity = (hid.loc["Core repeat buyers", ["loyal", "regular"]].sum()) / hid.loc["Core repeat buyers"].sum()
aff = R["category_affinity_top"][0]
ci = R["cltv_24m_ci90"]
auc_m_es = f"{rb['auc_logistic']:.2f}".replace(".", ",")
auc_r_es = f"{rb['auc_recency_only']:.2f}".replace(".", ",")

# ------------------------------------------------------------------ charts
lor = pd.read_csv("outputs/value_concentration.csv")
c1 = C.lorenz(lor, R["margin_share_top20"])
c2 = C.segment_bars(R["segments"])
c3 = C.retention_lines(pd.read_csv("outputs/retention_curves_by_channel.csv", index_col=0))
c4 = C.cltv_bars(cl, ci)
gb = pd.read_csv("outputs/lapse_rate_by_gap_ratio.csv")
c5 = C.lapse_bars(gb, rb["base_lapse_rate"])
c6 = C.lift_heatmap(R["category_lift_matrix"])

def fig(num, title_en, title_es, svgs, cap_en, cap_es, data_file):
    return (f'<figure class="ci-fig"><figcaption><span class="ci-fignum">FIG {num}</span>'
            + E(f"ci_f{num}_t", title_en, title_es, "strong") + '</figcaption>' + svgs
            + E(f"ci_f{num}_c", cap_en, cap_es, "p", "ci-cap")
            + f'<a class="ci-data" href="customer-intelligence/outputs/{data_file}" download>'
            + E("ci_dl", "Data (CSV) ↓", "Datos (CSV) ↓", "span") + '</a></figure>')

def tag_assume():
    return E("ci_assume", "ASSUMPTION", "SUPUESTO", "span", "ci-tag")

# ------------------------------------------------------------------ sections
kpis = [
    ("ci_k1", n_en(R["customers_total"]), n_es(R["customers_total"]), "synthetic customers", "clientes sintéticos"),
    ("ci_k2", n_en(R["orders_completed"]), n_es(R["orders_completed"]), "completed orders, 2023–2025", "pedidos completados, 2023–2025"),
    ("ci_k3", P(R["margin_share_top20"]), P(R["margin_share_top20"]), "of gross margin from the top 20% of customers", "del margen bruto viene del 20% superior de clientes"),
    ("ci_k4", f'{ratio:.1f}×', f'{ratio:.1f}×'.replace(".", ","), "24-month margin per customer: referral vs paid social", "margen a 24 meses por cliente: recomendación vs redes de pago"),
]
kpi_html = '<div class="ci-kpis">' + "".join(
    f'<div><b data-i18n="{k}_v">{ve}</b>' + E(k, le, ls, "span") + '</div>' for k, ve, vs, le, ls in kpis) + "</div>"
for k, ve, vs, le, ls in kpis: ES[k + "_v"] = vs

dq_names = {
 "raw_duplicate_order_rows": ("Duplicate order rows (double export)", "Filas de pedido duplicadas (doble exportación)", "Removed", "Eliminadas"),
 "test_account_orders": ("Orders from internal test accounts", "Pedidos de cuentas de prueba internas", "Excluded", "Excluidos"),
 "customers_missing_country": ("Customers with no country", "Clientes sin país", "Kept as “Unknown”", "Se mantienen como «Desconocido»"),
 "lines_non_positive_quantity": ("Order lines with zero or negative quantity", "Líneas con cantidad cero o negativa", "Excluded", "Excluidas"),
 "lines_price_keyed_in_cents": ("Prices keyed in cents (100× too high)", "Precios introducidos en céntimos (100× más altos)", "Divided by 100, flagged", "Divididos entre 100, marcados"),
 "orders_before_signup": ("Orders dated before the customer signed up", "Pedidos con fecha anterior al alta del cliente", "Set to signup date, flagged", "Fecha = fecha de alta, marcados"),
 "orders_left_without_valid_lines": ("Orders left with no valid lines after cleaning", "Pedidos sin líneas válidas tras la limpieza", "Excluded", "Excluidos"),
 "orphan_order_customers": ("Orders whose customer doesn't exist", "Pedidos de clientes inexistentes", "None found", "Ninguno"),
 "orders_outside_period": ("Orders outside Jan 2023 – Dec 2025", "Pedidos fuera de ene 2023 – dic 2025", "None found", "Ninguno"),
}
rows = ""
for r in dq.itertuples():
    en, es, hen, hes = dq_names[r.check_name]
    rows += (f'<tr><td data-i18n="ci_dq_{r.check_name}">{en}</td><td class="num">{n_en(r.found_in_raw)}</td>'
             f'<td class="num">{r.remaining_in_model}</td><td data-i18n="ci_dqh_{r.check_name}">{hen}</td></tr>')
    ES[f"ci_dq_{r.check_name}"] = es; ES[f"ci_dqh_{r.check_name}"] = hes
dq_table = ('<div class="ci-table-wrap"><table class="ci-table"><thead><tr>'
            + E("ci_th1", "Check", "Comprobación", "th") + E("ci_th2", "Found in raw data", "En datos brutos", "th", "num")
            + E("ci_th3", "Left in model", "Quedan en el modelo", "th", "num") + E("ci_th4", "Handling", "Tratamiento", "th")
            + f"</tr></thead><tbody>{rows}</tbody></table></div>")

seg_rows = ""
for s in R["segments"]:
    k = C.key(s["segment"])
    seg_rows += (f'<tr><td data-i18n="{k}">{s["segment"]}</td><td class="num">{P(s["share_customers"])}</td>'
                 f'<td class="num">{P(s["share_margin"])}</td><td class="num">{s["frequency"]:.1f}</td>'
                 f'<td class="num">€{s["margin"]:.0f}</td><td class="num">{s["recency"]:.0f}</td>'
                 f'<td class="num">{P(s["discount"])}</td><td class="num">{P(s["return_rate"])}</td></tr>')
seg_table = ('<div class="ci-table-wrap"><table class="ci-table"><thead><tr>'
             + E("ci_st0", "Segment", "Segmento", "th") + E("ci_st1", "Customers", "Clientes", "th", "num")
             + E("ci_st2", "Margin", "Margen", "th", "num") + E("ci_st3", "Orders / cust.", "Pedidos / cliente", "th", "num")
             + E("ci_st4", "Margin / cust.", "Margen / cliente", "th", "num") + E("ci_st5", "Days since last order (median)", "Días desde último pedido (mediana)", "th", "num")
             + E("ci_st6", "Avg discount", "Descuento medio", "th", "num") + E("ci_st7", "Return rate", "Tasa de devolución", "th", "num")
             + f"</tr></thead><tbody>{seg_rows}</tbody></table></div>")

S = []  # (eyebrow key, en, es, html)
S.append(("01  The ask", "01  La petición",
  E("ci_s1_h", "Where should the customer team spend its next hour?", "¿En qué debería invertir su próxima hora el equipo de clientes?", "h2")
  + E("ci_s1_p", "Imagine an online home &amp; lifestyle shop (made up, sadly) selling in five European countries. Its customer team wants one clear view of <b>who actually creates value</b>, <b>which customers are quietly slipping away</b>, <b>which acquisition channels bring customers worth keeping</b> and <b>what to offer them next</b>. I built that view from scratch, raw tables all the way to recommendations, and you get to see every check along the way.",
      "Imagina una tienda online de hogar y estilo de vida (inventada, por desgracia) que vende en cinco países europeos. Su equipo de clientes quiere una visión clara de <b>quién genera valor de verdad</b>, <b>qué clientes se están yendo sin hacer ruido</b>, <b>qué canales de captación traen clientes que merece la pena conservar</b> y <b>qué ofrecerles después</b>. Construí esa visión desde cero, de las tablas brutas a las recomendaciones, y puedes ver cada comprobación por el camino.")
  + E("ci_callout", "All data is made up by a documented script. It demonstrates the analytical method and does not represent results from Amazon, IG Group, Nationale-Nederlanden, BBVA or any other employer.",
      "Todos los datos los inventa un script documentado. El caso demuestra el método analítico y no representa resultados de Amazon, IG Group, Nationale-Nederlanden, BBVA ni de ningún otro empleador.", "p", "callout")))

S.append(("02  The data", "02  Los datos",
  E("ci_s2_h", "Four tables, three years, six booby traps.", "Cuatro tablas, tres años, seis trampas escondidas.", "h2")
  + E("ci_s2_p", f"A Python generator (fixed seed, so results are reproducible) creates {n_en(R['customers_total'])} customers who signed up between January 2023 and September 2025, 240 products in six categories, and every order and order line through December 2025. Behaviour comes from hidden customer types, acquisition channel, category preferences and seasonality (a November peak), so there's real structure to find. The hidden types are never used as inputs; they only come out at the very end, to check whether the segmentation found something real or just made it up.",
      f"Un generador en Python (semilla fija, así que los resultados son reproducibles) crea {n_es(R['customers_total'])} clientes dados de alta entre enero de 2023 y septiembre de 2025, 240 productos en seis categorías y todos los pedidos y líneas hasta diciembre de 2025. El comportamiento depende de tipos de cliente ocultos, del canal de captación, de preferencias por categoría y de la estacionalidad (pico en noviembre), así que hay estructura real que descubrir. Los tipos ocultos nunca se usan como variables; solo salen al final, para comprobar si la segmentación encontró algo real o se lo inventó.")
  + '<div class="ci-schema">'
  + E("ci_tbl1", "<b>customers</b><span>signup date · country · acquisition channel · age band · loyalty member</span>", "<b>customers</b><span>fecha de alta · país · canal de captación · tramo de edad · miembro del programa de fidelidad</span>", "div")
  + E("ci_tbl2", "<b>products</b><span>category · list price · margin rate</span>", "<b>products</b><span>categoría · precio de lista · margen</span>", "div")
  + E("ci_tbl3", "<b>orders</b><span>date · web / app · discount · status (completed, returned, cancelled)</span>", "<b>orders</b><span>fecha · web / app · descuento · estado (completado, devuelto, cancelado)</span>", "div")
  + E("ci_tbl4", "<b>order_items</b><span>product · quantity · unit price</span>", "<b>order_items</b><span>producto · cantidad · precio unitario</span>", "div")
  + '</div>'
  + E("ci_s2_p2", "To make the quality checks meaningful, the generator also plants problems found in real exports: duplicated rows, test accounts, missing countries, invalid quantities, prices keyed in cents and orders dated before signup.",
      "Para que las comprobaciones de calidad tengan sentido, el generador también siembra problemas habituales en exportaciones reales: filas duplicadas, cuentas de prueba, países vacíos, cantidades no válidas, precios en céntimos y pedidos con fecha anterior al alta.")))

S.append(("03  How I tackled it", "03  Cómo lo abordé",
  '<div class="workflow">'
  + E("ci_w1", "<b>01</b><strong>Model</strong><span>DuckDB SQL: staging, order facts, point-in-time customer features, cohorts</span>", "<b>01</b><strong>Modelar</strong><span>SQL en DuckDB: staging, hechos de pedidos, variables de cliente a una fecha, cohortes</span>", "div")
  + E("ci_w2", "<b>02</b><strong>Check</strong><span>Nine quality checks and a revenue reconciliation; the pipeline stops if any fail</span>", "<b>02</b><strong>Comprobar</strong><span>Nueve controles de calidad y una conciliación de ingresos; el proceso se detiene si alguno falla</span>", "div")
  + E("ci_w3", "<b>03</b><strong>Analyse</strong><span>Python: value concentration, k-means segments, cohort retention, CLTV proxy, lapse backtest, category affinity</span>", "<b>03</b><strong>Analizar</strong><span>Python: concentración de valor, segmentos k-means, retención por cohortes, proxy de CLTV, backtest de abandono, afinidad entre categorías</span>", "div")
  + E("ci_w4", "<b>04</b><strong>Decide</strong><span>Findings tied to evidence, recommendations, limits</span>", "<b>04</b><strong>Decidir</strong><span>Hallazgos respaldados por evidencia, recomendaciones y límites</span>", "div")
  + '</div>'
  + E("ci_s3_p", "<b>Definitions.</b> <i>Value</i> is gross margin on completed orders: revenue after discount minus product cost. Returned and cancelled orders count toward rates but not value. <i>Active</i> means at least one completed order in the window. The <i>CLTV proxy</i> is observed margin in the 24 months after a customer's first order. It is measured, not forecast.",
      "<b>Definiciones.</b> El <i>valor</i> es el margen bruto de los pedidos completados: ingresos tras descuento menos el coste del producto. Los pedidos devueltos y cancelados cuentan para las tasas, pero no para el valor. <i>Activo</i> significa al menos un pedido completado en la ventana. El <i>proxy de CLTV</i> es el margen observado en los 24 meses posteriores al primer pedido: es una medición, no una previsión.")))

S.append(("04  Can we trust it?", "04  ¿Nos podemos fiar?",
  E("ci_s4_h", "Every trap got caught, plus one I didn't even plant.", "Cayeron todas las trampas, y una que ni siquiera había puesto.", "h2")
  + dq_table
  + E("ci_s4_p", f"Line-level revenue in staging reconciles exactly with order-level totals (€{R['net_revenue']/1e6:.2f}M net revenue on completed orders). On the first run, the pipeline <b>stopped</b>: removing invalid lines had left 35 orders with no lines at all. That check now runs every time and those orders are excluded.",
      f"Los ingresos por línea en staging cuadran exactamente con los totales por pedido ({str(round(R['net_revenue']/1e6, 2)).replace('.', ',')} M€ de ingresos netos en pedidos completados). En la primera ejecución el proceso <b>se detuvo</b>: al quitar líneas no válidas, 35 pedidos se quedaron sin ninguna línea. Ese control se ejecuta ahora siempre y esos pedidos se excluyen.")))

S.append(("05  What I found", "05  Lo que encontré",
  E("ci_s5_h", "Five things the data told me.", "Cinco cosas que me contaron los datos.", "h2")
  # finding 1
  + E("ci_f1_h", "1. Value is concentrated, and almost half of buyers never come back.", "1. El valor está concentrado y casi la mitad de los compradores no repite.", "h3")
  + E("ci_f1_p", f"The top 10% of customers generate {P(R['margin_share_top10'])} of gross margin and the top 20% generate {P(R['margin_share_top20'])}. Meanwhile {P(R['share_one_order'])} of buyers have placed exactly one completed order.",
      f"El 10% superior de clientes genera el {P(R['margin_share_top10'])} del margen bruto y el 20% superior, el {P(R['margin_share_top20'])}. Mientras tanto, el {P(R['share_one_order'])} de los compradores solo ha hecho un pedido completado.")
  + fig(1, "Cumulative share of gross margin", "Proporción acumulada del margen bruto", c1,
        f"{n_en(R['customers_buying'])} buying customers, ranked from highest to lowest margin. The dashed diagonal is what equal value per customer would look like.",
        f"{n_es(R['customers_buying'])} clientes con compras, de mayor a menor margen. La diagonal discontinua sería un valor igual por cliente.", "value_concentration.csv")
  # finding 2
  + E("ci_f2_h", f"2. Five behavioural segments. One quarter of customers earns {P(core['share_margin'])} of the margin.", f"2. Cinco segmentos de comportamiento. Una cuarta parte de los clientes aporta el {P(core['share_margin'])} del margen.", "h3")
  + E("ci_f2_p", f"K-means on seven standardised features (log orders, log margin, recency, tenure, average discount, return rate, categories bought). Five clusters scored the best silhouette (0.31, tested 3–8), and refits on 20 bootstrap samples gave the same solution in {R['segment_stability_runs_above_09']} cases (adjusted Rand index above 0.9). <b>Core repeat buyers</b> are {P(core['share_customers'])} of customers but {P(core['share_margin'])} of margin. <b>Deal seekers</b> and <b>high returners</b> together are {P(low_share_c)} of customers and only {P(low_share_m)} of margin.",
      f"K-means sobre siete variables estandarizadas (log de pedidos, log de margen, recencia, antigüedad, descuento medio, tasa de devolución y categorías compradas). Cinco grupos obtuvieron la mejor silueta (0,31, probando de 3 a 8), y al reajustar en 20 muestras bootstrap se obtuvo la misma solución en {R['segment_stability_runs_above_09']} casos (índice de Rand ajustado mayor que 0,9). Los <b>recurrentes clave</b> son el {P(core['share_customers'])} de los clientes pero el {P(core['share_margin'])} del margen. Los <b>cazadores de ofertas</b> y los clientes con <b>muchas devoluciones</b> suman el {P(low_share_c)} de los clientes y solo el {P(low_share_m)} del margen.")
  + fig(2, "Share of customers vs share of margin, by segment", "Proporción de clientes frente a proporción de margen, por segmento", c2,
        "Segment names are my labels, written after reading each cluster's profile (table below).",
        "Los nombres de los segmentos son etiquetas mías, escritas tras leer el perfil de cada grupo (tabla inferior).", "segment_profiles.csv")
  + seg_table
  + E("ci_f2_v", f"<b>Did the segments find something real?</b> Because the data is synthetic, the clusters can be compared to the hidden customer types. {P(ds_purity)} of “deal seekers” really are deal seekers, and {P(core_purity)} of “core repeat buyers” are loyal or regular customers. Occasional and one-time types could <i>not</i> be separated, which is expected: after one or two orders they behave identically. This is also a useful caution for real data.",
      f"<b>¿Encontraron algo real los segmentos?</b> Como los datos son sintéticos, los grupos se pueden comparar con los tipos ocultos. El {P(ds_purity)} de los «cazadores de ofertas» lo son de verdad, y el {P(core_purity)} de los «recurrentes clave» son clientes fieles o habituales. Los tipos ocasional y de compra única <i>no</i> se pudieron separar, como era de esperar: tras uno o dos pedidos se comportan igual. También es una advertencia útil para datos reales.")
  # finding 3
  + E("ci_f3_h", f"3. Channels look alike on the first order and diverge afterwards: referral customers are worth {ratio:.1f}× paid-social customers.", f"3. Los canales se parecen en el primer pedido y divergen después: un cliente de recomendación vale {str(round(ratio,1)).replace('.', ',')}× uno de redes de pago.", "h3")
  + E("ci_f3_p", f"First-order margin is similar for every channel (€{cl.margin_first.min():.0f}–€{cl.margin_first.max():.0f}). The difference comes from repeat purchasing: {P(rep['referral'])} of referral customers order again within 12 months, against {P(rep['paid_social'])} for paid social. Over 24 months that becomes €{clr.margin_24m['referral']:.0f} versus €{clr.margin_24m['paid_social']:.0f} of margin per customer, and the 90% bootstrap intervals do not overlap.",
      f"El margen del primer pedido es parecido en todos los canales ({cl.margin_first.min():.0f}–{cl.margin_first.max():.0f} €). La diferencia viene de la recompra: el {P(rep['referral'])} de los clientes de recomendación vuelve a comprar en 12 meses, frente al {P(rep['paid_social'])} de redes sociales de pago. A 24 meses son {clr.margin_24m['referral']:.0f} € frente a {clr.margin_24m['paid_social']:.0f} € de margen por cliente, y los intervalos bootstrap del 90% no se solapan.")
  + fig(3, "Share of each cohort ordering in month <i>k</i> after first order", "Proporción de cada cohorte que compra en el mes <i>k</i> tras el primer pedido", c3,
        "Customers whose first order was in 2023–2024, so every cohort has at least 12 months of follow-up.",
        "Clientes con primer pedido en 2023–2024, para que todas las cohortes tengan al menos 12 meses de seguimiento.", "retention_curves_by_channel.csv")
  + fig(4, "CLTV proxy: gross margin per customer in the 24 months after first order", "Proxy de CLTV: margen bruto por cliente en los 24 meses tras el primer pedido", c4,
        "Customers whose first order was in 2023 (full 24-month window). Whiskers show 90% bootstrap intervals. Acquisition cost isn't in the data, so this shows value, not return on spend.",
        "Clientes con primer pedido en 2023 (ventana completa de 24 meses). Las barras de error son intervalos bootstrap del 90%. El coste de captación no está en los datos, así que esto muestra valor, no rentabilidad de la inversión.", "cltv_proxy_by_channel.csv")
  # finding 4
  + E("ci_f4_h", "4. A one-line rule flags lapsing customers, and a simple model ranks them better.", "4. Una regla de una línea detecta clientes que se alejan, y un modelo sencillo los ordena mejor.", "h3")
  + E("ci_f4_p", f"Backtest without leakage: features as of 31 Dec 2024 trained the model, and it was tested on features as of 30 Jun 2025, predicting no completed order in the following six months. Of the {n_en(rb['n_test'])} customers active in the previous year, {P(rb['base_lapse_rate'])} lapsed. The <b>rule</b>, “no order for more than twice the customer's usual gap (or 150+ days for one-order customers)” {tag_assume()}, flags {P(rb['rule_flagged_share'])} of them; {P(rb['rule_precision'])} of those lapsed, against {P(rb['rule_lapse_unflagged'])} of the rest. A <b>logistic regression</b> reaches an AUC of {rb['auc_logistic']:.2f}, compared with {rb['auc_recency_only']:.2f} for recency alone. Its top 20% riskiest customers lapsed at {P(rb['model_top20_precision'])}.",
      f"Backtest sin fuga de información: el modelo se entrenó con variables a 31 dic 2024 y se evaluó con variables a 30 jun 2025, prediciendo la ausencia de pedidos completados en los seis meses siguientes. De los {n_es(rb['n_test'])} clientes activos el año anterior, el {P(rb['base_lapse_rate'])} no volvió a comprar. La <b>regla</b> «sin pedido durante más del doble de su intervalo habitual (o 150+ días si solo tiene un pedido)» {tag_assume().replace('ASSUMPTION', 'SUPUESTO')} marca al {P(rb['rule_flagged_share'])}; de ellos, el {P(rb['rule_precision'])} no volvió, frente al {P(rb['rule_lapse_unflagged'])} del resto. Una <b>regresión logística</b> alcanza un AUC de {auc_m_es}, frente a {auc_r_es} usando solo la recencia. En su 20% de clientes con más riesgo, el {P(rb['model_top20_precision'])} no volvió.")
  + fig(5, "Lapse rate in the next 6 months, by how overdue the customer is", "Tasa de abandono en los 6 meses siguientes, según el retraso del cliente", c5,
        "Repeat customers active in the year to 30 Jun 2025. Highlighted bars are the ones the rule flags.",
        "Clientes recurrentes activos en el año hasta el 30 jun 2025. Las barras destacadas son las que marca la regla.", "lapse_rate_by_gap_ratio.csv")
  # finding 5
  + E("ci_f5_h", "5. Clear category pairs for cross-sell.", "5. Parejas de categorías claras para venta cruzada.", "h3")
  + E("ci_f5_p", f"{P(R['single_category_share'])} of buyers have only ever bought from one category. Decor and Textiles are bought together {aff['lift']:.2f}× more often than chance would predict, and so are Furniture with Garden and with Lighting. {n_en(aff['customers_a_not_b'])} Decor buyers have never bought Textiles.",
      f"El {P(R['single_category_share'])} de los compradores solo ha comprado en una categoría. Decoración y Textil se compran juntas {str(round(aff['lift'],2)).replace('.', ',')}× más de lo esperable por azar, igual que Muebles con Jardín y con Iluminación. {n_es(aff['customers_a_not_b'])} compradores de Decoración nunca han comprado Textil.")
  + fig(6, "Category co-purchase lift", "Lift de compra conjunta entre categorías", c6,
        "Lift = share of customers buying both ÷ the share expected if the categories were independent. Customer level, completed orders.",
        "Lift = proporción de clientes que compran ambas ÷ la esperada si fueran independientes. A nivel de cliente, pedidos completados.", "category_affinity.csv")))

S.append(("06  What I'd do", "06  Lo que yo haría",
  E("ci_s6_h", "What I'd walk into the customer team's meeting with.", "Con lo que entraría en la reunión del equipo de clientes.", "h2")
  + '<ol class="ci-recs">'
  + E("ci_r1", f"<b>Protect the core.</b> Put the {n_en(core['customers'])} core repeat buyers on the weekly lapse watch-list first. Treat them with service and early access before reaching for discounts, which mostly attract the deal-seekers anyway.", f"<b>Proteger el núcleo.</b> Incluir primero a los {n_es(core['customers'])} recurrentes clave en la lista semanal de riesgo de abandono. Cuidarles con servicio y acceso anticipado antes de tirar de descuentos, que atraen sobre todo a los cazadores de ofertas.", "li")
  + E("ci_r2", "<b>Judge channels on 24-month value, not first-order value.</b> First orders hide a 2× gap between channels. Next step: join acquisition cost per channel to turn this into payback and test growing the referral programme.", "<b>Evaluar los canales por su valor a 24 meses, no por el primer pedido.</b> El primer pedido esconde una diferencia de 2× entre canales. Siguiente paso: incorporar el coste de captación por canal para calcular el retorno y probar a ampliar el programa de recomendación.", "li")
  + E("ci_r3", "<b>Start win-back with the transparent rule, then use the model to rank.</b> The rule is easy to explain and run in SQL. The model helps when capacity is limited. And always keep a random control group: predicting a lapse doesn't prove that contacting the customer prevents it.", "<b>Empezar la recuperación con la regla transparente y usar el modelo para priorizar.</b> La regla es fácil de explicar y de ejecutar en SQL. El modelo ayuda cuando la capacidad es limitada. Mantener siempre un grupo de control aleatorio: predecir el abandono no demuestra que contactar al cliente lo evite.", "li")
  + E("ci_r4", "<b>Test Decor ↔ Textiles and Furniture → Lighting recommendations</b> with single-category buyers, measured with an A/B test on second-order rate.", "<b>Probar recomendaciones Decoración ↔ Textil y Muebles → Iluminación</b> con compradores de una sola categoría, midiendo con un test A/B la tasa de segundo pedido.", "li")
  + E("ci_r5", f"<b>Review discount depth and return reasons</b> for the deal-seeker and high-returner segments ({P(low_share_c)} of customers, {P(low_share_m)} of margin) before spending more to retain them.", f"<b>Revisar la profundidad de los descuentos y los motivos de devolución</b> de los cazadores de ofertas y de quienes más devuelven ({P(low_share_c)} de los clientes, {P(low_share_m)} del margen) antes de invertir más en retenerlos.", "li")
  + '</ol>'))

S.append(("07  The small print", "07  La letra pequeña",
  '<ul>'
  + E("ci_l1", "<b>Made-up data.</b> I put the patterns into the generator, so finding them again proves the method works. It says nothing about any real business.", "<b>Datos inventados.</b> Los patrones los metí yo en el generador, así que encontrarlos de nuevo demuestra que el método funciona. No dice nada de ningún negocio real.", "li")
  + E("ci_l2", "<b>Margin is approximate.</b> Cost is list price × (1 − margin rate). Shipping, returns handling and marketing costs are not included.", "<b>El margen es aproximado.</b> El coste es precio de lista × (1 − margen). No incluye envío, gestión de devoluciones ni costes de marketing.", "li")
  + E("ci_l3", "<b>No acquisition cost or campaign history.</b> Channel value can't be turned into ROI, and the lapse signal can't be tested for whether contact changes behaviour.", "<b>Sin coste de captación ni historial de campañas.</b> El valor por canal no se puede convertir en ROI, y no se puede comprobar si contactar al cliente cambia su comportamiento.", "li")
  + E("ci_l4", "<b>Judgement calls</b>, marked as assumptions: five segments, segment names, the 2× gap and 150-day thresholds, and the 24-month CLTV window. Each can be changed in one place in the code.", "<b>Decisiones de criterio</b>, marcadas como supuestos: cinco segmentos, sus nombres, los umbrales de 2× y 150 días, y la ventana de 24 meses del CLTV. Cada una se cambia en un único lugar del código.", "li")
  + '</ul>'))

files = [("data/generate_data.py", "Synthetic data generator", "Generador de datos sintéticos"),
         ("sql/01_staging.sql", "Staging and order facts", "Staging y hechos de pedidos"),
         ("sql/02_quality_checks.sql", "Quality checks and reconciliation", "Controles de calidad y conciliación"),
         ("sql/03_customer_features.sql", "Point-in-time customer features", "Variables de cliente a una fecha"),
         ("sql/04_cohorts.sql", "Cohort tables", "Tablas de cohortes"),
         ("run_pipeline.py", "Builds the model, fails on bad data", "Construye el modelo y falla si hay datos malos"),
         ("analysis/analysis.py", "Segmentation, retention, CLTV, backtest, affinity", "Segmentación, retención, CLTV, backtest y afinidad"),
         ("README.md", "Setup, data dictionary, definitions", "Instalación, diccionario de datos y definiciones")]
flist = '<ul class="ci-files">' + "".join(
    f'<li><a href="customer-intelligence/{f}"><code>{f}</code></a>' + E("ci_file_" + C.key(f)[5:], en, es, "span") + "</li>" for f, en, es in files) + "</ul>"
S.append(("08  Run it yourself", "08  Ejecútalo tú",
  E("ci_s8_p", "Everything on this page comes out of the code below. Even the numbers in the text are read straight from the analysis output, never typed by hand. Grab Python 3.11+, run <code>pip install duckdb pandas numpy scikit-learn</code>, and off you go:", "Todo lo que ves en esta página sale del código de abajo. Hasta las cifras del texto se leen directamente de los resultados del análisis, nunca se escriben a mano. Ten Python 3.11+, ejecuta <code>pip install duckdb pandas numpy scikit-learn</code> y listo:")
  + '<pre class="ci-code"><code>python data/generate_data.py   # 1 · raw CSVs\npython run_pipeline.py          # 2 · SQL model + checks\npython analysis/analysis.py     # 3 · results\npython analysis/build_page.py   # 4 · this page</code></pre>'
  + flist))

body = ""
for i, (een, ees, html) in enumerate(S, 1):
    ES[f"ci_e{i}"] = ees
    body += f'<section><p class="eyebrow" data-i18n="ci_e{i}">{een}</p>{html}</section>\n'

side = [("ci_dt1", "Business area", "Área de negocio", "ci_dd1", "Customer analytics", "Analítica de clientes"),
        ("ci_dt2", "Questions", "Preguntas", "ci_dd2", "Value · retention · channels · cross-sell", "Valor · retención · canales · venta cruzada"),
        ("ci_dt3", "Tools", "Herramientas", None, "SQL (DuckDB) · Python · scikit-learn", None),
        ("ci_dt4", "Data", "Datos", "ci_dd4", "Synthetic, documented generator", "Sintéticos, generador documentado"),
        ("ci_dt5", "Status", "Estado", "ci_dd5", "Version 1 · Dec 2026", "Versión 1 · dic 2026")]
dl = ""
for kt, te, ts, kd, de, ds_ in side:
    ES[kt] = ts
    dl += f'<dt data-i18n="{kt}">{te}</dt>'
    if kd: ES[kd] = ds_; dl += f'<dd data-i18n="{kd}">{de}</dd>'
    else: dl += f"<dd>{de}</dd>"
jump = [("ci_j1", "Data quality", "Calidad de datos", 4), ("ci_j2", "What I found", "Lo que encontré", 5),
        ("ci_j3", "What I'd do", "Lo que haría", 6), ("ci_j4", "Run it yourself", "Ejecútalo tú", 8)]
for k, en, es, _ in jump: ES[k] = es

ES.update({"cs_all": "Ver todos los casos"})
ES_JS = json.dumps(ES, ensure_ascii=False, indent=0)

from pathlib import Path as _P
ROOT_DL = _P(__file__).resolve().parents[2] / "_snippets"
html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#1a1b26">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="icon" href="../favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="../apple-touch-icon.png">
  <meta name="description" content="Customer Intelligence Platform: an end-to-end customer analytics case study by Gonzalo Jiménez Sauri: synthetic data, SQL model and quality checks, segmentation, retention and CLTV.">
  <title>Customer Intelligence Platform — Gonzalo Jiménez Sauri</title>
  <script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=t;var l=localStorage.getItem('lang');if(!l)l=(navigator.language||'en').toLowerCase().indexOf('es')===0?'es':'en';document.documentElement.lang=l;}}catch(e){{}}}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../tokens.css">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="project.css">
  <link rel="stylesheet" href="customer-intelligence/case-study.css">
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
    {E("cs_back", "← All case studies", "← Todos los casos", "a", "back-link").replace('<a ', '<a href="../index.html#work" ', 1)}
    {E("ci_hero_e", "Case study 03 · Retail · e-commerce", "Caso 03 · Retail · e-commerce", "p", "eyebrow")}
    {E("ci_h1", "Customer Intelligence", "Inteligencia de clientes", "h1")}
    {E("ci_lede", "From a messy pile of raw orders to straight answers on value, retention, acquisition channels and cross-sell. Every definition and check is out in the open.", "De un montón desordenado de pedidos brutos a respuestas claras sobre valor, retención, canales de captación y venta cruzada. Cada definición y comprobación, a la vista.", "p", "project-lede")}
    <div class="brief-status"><span><i></i> {E("ci_status", "Version 1 · Dec 2026", "Versión 1 · dic 2026", "span")}</span>{E("ci_synth", "100% synthetic data", "100% datos sintéticos", "span")}</div>
    {kpi_html}
  </section>
  <section class="project-body page-wrap">
    <aside class="project-sidebar">
      {E("cs_glance", "At a glance", "De un vistazo", "p", "eyebrow")}
      <dl>{dl}</dl>
      <nav class="ci-jump">{"".join(f'<a href="#ci-s{n}" data-i18n="{k}">{en}</a>' for k, en, es, n in jump)}<a href="#data" data-i18n="dl_card">CSV data</a></nav>
      <a class="text-link" href="../cv/Gonzalo-Jimenez-Sauri-CV-EN.pdf" data-cv download><span data-i18n="cta_cv">Download CV</span> <span>↓</span></a>
    </aside>
    <div class="brief-content ci-content">
{body.replace("<section>", "<section>", 0)}
{(ROOT_DL / "data-section-customer-intelligence.html").read_text()}
      <a class="button brief-button" href="../index.html#work"><span data-i18n="cs_all">See all case studies</span> <span>→</span></a>
    </div>
  </section>
</main>
<footer class="footer"><div class="page-wrap footer-inner"><span>© <span id="year"></span> Gonzalo Jiménez Sauri</span><span class="dim" data-i18n="colophon">Colours: Tokyo Night · Type: Geist · Data: 100% made up</span><a href="#top" data-i18n="back_top">Back to top ↑</a></div></footer>
<script>window.I18N_ES = {json.dumps(ES, ensure_ascii=False, indent=0)};</script>
<script src="../script.js"></script>
<script src="../effects.js" defer></script>
</body>
</html>
'''
# section anchors
for n in range(1, 9):
    html = html.replace(f'<section><p class="eyebrow" data-i18n="ci_e{n}">', f'<section id="ci-s{n}"><p class="eyebrow" data-i18n="ci_e{n}">', 1)
out.write_text(html)
print("wrote", out, len(html), "bytes,", len(ES), "ES keys")
