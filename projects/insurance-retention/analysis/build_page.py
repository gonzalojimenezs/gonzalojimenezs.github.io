"""Builds the bilingual case-study page from outputs/ (every number in the text comes from results.json).
    python analysis/build_page.py [output.html]     (default: ../insurance-retention.html)"""
import json, sys, os
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import charts as C

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
R = json.load(open("outputs/results.json"))
out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT.parent / "insurance-retention.html"
ES = C.ES
A = "insurance-retention/"          # asset folder, relative to the page

# ------------------------------------------------------------------ number helpers
def n_en(v, d=0): return f"{v:,.{d}f}"
def n_es(v, d=0):
    s = f"{v:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return s.replace(".", "") if abs(v) < 10000 and d == 0 else s
def p_en(v, d=0): return f"{v*100:.{d}f}%"
def p_es(v, d=0): return f"{v*100:.{d}f}".replace(".", ",") + "%"
def eur_en(v): return f"€{v/1e6:.1f}M" if v >= 1e6 else f"€{v/1e3:,.0f}k"
def eur_es(v): return (f"{v/1e6:.1f}".replace(".", ",") + " M€") if v >= 1e6 else f"{n_es(v/1e3)} mil €"
def E(key, en, es, tag="p", cls=None):
    ES[key] = es
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-i18n="{key}">{en}</{tag}>'
def tag_assume(): return E("ir_assume", "ASSUMPTION", "SUPUESTO", "span", "ir-tag")

b25 = R["book"]["2025"]; b23 = R["book"]["2023"]
chg = R["lapse_by_chg_band"]; ch = R["lapse_by_channel"]; hold = R["lapse_by_holding"]; ms = R["multi_share_by_channel"]
mo = R["model"]; pi = R["pilot"]; plan = R["plan"]; od = R["odds_ratios"]
bands = pi["bands"]; bmap = {b["band"]: b for b in bands}
prem_lapsed = R["premium_lapsed_2025"]
cube = pd.read_csv("outputs/cube_renewals.csv")
c25 = cube[(cube.dim == "all") & (cube.renewal_year == 2025)]
prem_share_lapsed = c25.prem_lapsed.sum() / c25.prem_due.sum()
value_gain = plan["value_target"] / plan["value_all"] - 1
call_share = plan["calls_target"] / plan["calls_all"]
chg_ratio = chg["12–20%"] / chg["3–7%"]
hold_ratio = hold["single"] / hold["multi"]

# ------------------------------------------------------------------ hero
kpis = [
    ("ir_k1", n_en(R["renewals_total"]), n_es(R["renewals_total"]), "renewal decisions crunched, 2022–2025", "decisiones de renovación analizadas, 2022–2025"),
    ("ir_k2", p_en(chg["12–20%"]), p_es(chg["12–20%"]), f"lapse when the renewal price rises 12–20% (vs {p_en(chg['3–7%'])} at 3–7%)",
     f"de bajas cuando el precio sube un 12–20% (frente al {p_es(chg['3–7%'])} con 3–7%)"),
    ("ir_k3", f"−{pi['saved_pts']*100:.1f} pts", f"−{pi['saved_pts']*100:.1f} pts".replace(".", ","), "lapse rate when someone picks up the phone (randomised pilot)", "de tasa de baja cuando alguien coge el teléfono (piloto aleatorio)"),
    ("ir_k4", f"+{value_gain*100:.0f}%", f"+{value_gain*100:.0f}%", f"net value from calling only the riskier half ({call_share:.0%} of the calls)",
     f"de valor neto llamando solo a la mitad de más riesgo ({p_es(call_share)} de las llamadas)"),
]
kpi_html = '<div class="ir-hero-kpis">' + "".join(
    f'<div><b data-i18n="{k}_v">{ve}</b>' + E(k, le, ls, "span") + "</div>" for k, ve, vs, le, ls in kpis) + "</div>"
for k, ve, vs, le, ls in kpis: ES[k + "_v"] = vs

# ------------------------------------------------------------------ slides
slides = [
    ("01 · SITUATION", "01 · SITUACIÓN", "", eur_en(prem_lapsed), eur_es(prem_lapsed),
     "of renewal premium walked out the door in 2025", "de prima de renovación se fue por la puerta en 2025",
     f"That is {p_en(prem_share_lapsed)} of all premium up for renewal. Lapse peaked in 2023 ({p_en(b23['lapse'])}) when motor prices rose about 11%.",
     f"Es el {p_es(prem_share_lapsed)} de toda la prima que vencía. Las bajas tocaron techo en 2023 ({p_es(b23['lapse'])}), con subidas de auto de un 11%."),
    ("02 · WHY THEY LEAVE", "02 · POR QUÉ SE VAN", "alt", f"{chg_ratio:.1f}×".replace(".", "."), f"{chg_ratio:.1f}×".replace(".", ","),
     "more lapse at a 12–20% price rise than at 3–7%", "más bajas con subidas del 12–20% que con 3–7%",
     f"Price is the biggest lever, then a poor claim experience (odds ×{od['Poor claim experience']:.1f}) and the first renewal.",
     f"El precio es la palanca principal, seguido de una mala experiencia con un siniestro (probabilidad ×{od['Poor claim experience']:.1f}".replace(".", ",") + ") y la primera renovación."),
    ("03 · WHERE IT HAPPENS", "03 · DÓNDE OCURRE", "", f"{hold_ratio:.0f}×", f"{hold_ratio:.0f}×",
     "lower lapse for clients holding 2+ products", "menos bajas en clientes con 2+ productos",
     f"Direct online loses {p_en(ch['direct_online'])} at renewal vs {p_en(ch['tied_agent'])} via agents, and agents cross-sell far more ({p_en(ms['tied_agent'])} multi-product vs {p_en(ms['direct_online'])}).",
     f"El canal directo online pierde el {p_es(ch['direct_online'])} al renovar frente al {p_es(ch['tied_agent'])} con agentes, que además venden mucho más cruzado ({p_es(ms['tied_agent'])} multiproducto frente al {p_es(ms['direct_online'])})."),
    ("04 · WHAT TO DO", "04 · QUÉ HACER", "alt", f"½", "½",
     "the calls, more value: just ring the riskier half", "de las llamadas, más valor: basta con llamar a la mitad de más riesgo",
     f"The pilot cut lapse by {pi['saved_pts']*100:.1f} pts overall, but nearly all of that comes from the two higher-risk quarters. Targeting them keeps €{plan['value_target']/1e3:.0f}k of net value a year vs €{plan['value_all']/1e3:.0f}k from calling everyone.",
     f"El piloto redujo las bajas {n_es(pi['saved_pts']*100, 1)} pts en total, pero casi todo el efecto está en los dos cuartiles de más riesgo. Centrarse en ellos genera {n_es(plan['value_target']/1e3)} mil € de valor neto al año frente a {n_es(plan['value_all']/1e3)} mil € llamando a todos."),
]
deck = '<div class="ir-deck" tabindex="0" aria-label="Executive summary slides">'
for i, (en_s, es_s, cls, big_en, big_es, h_en, h_es, p_en_, p_es_) in enumerate(slides, 1):
    ES[f"ir_sl{i}_s"] = es_s; ES[f"ir_sl{i}_b"] = big_es
    deck += (f'<article class="ir-slide {cls}"><small data-i18n="ir_sl{i}_s">{en_s}</small>'
             + f'<div class="big" data-i18n="ir_sl{i}_b">{big_en}</div>'
             + E(f"ir_sl{i}_h", h_en, h_es, "h3")
             + E(f"ir_sl{i}_p", p_en_, p_es_)
             + f'<footer><span data-i18n="ir_sl_f">Board summary</span><span>{i} / {len(slides)}</span></footer></article>')
ES["ir_sl_f"] = "Resumen ejecutivo"
deck += "</div>"

# ------------------------------------------------------------------ figures
def fig(num, t_en, t_es, body, cap_en, cap_es, data_file):
    return (f'<figure class="ir-fig"><figcaption><span class="ir-fignum">FIG {num}</span>' + E(f"ir_f{num}_t", t_en, t_es, "strong")
            + "</figcaption>" + body + E(f"ir_f{num}_c", cap_en, cap_es, "p", "ir-cap")
            + f'<a class="ir-data" href="{A}outputs/{data_file}" download>' + E("ir_dl", "Data (CSV) ↓", "Datos (CSV) ↓", "span") + "</a></figure>")

dd = pd.read_csv("outputs/model_deciles.csv")
f1 = fig(1, "What moves the odds of lapsing", "Qué cambia la probabilidad de baja", C.odds_chart(od),
         "Logistic regression trained on 2022–2024 renewals. Each bar is the multiplier on the odds of lapsing, holding the other factors equal. Log scale; 1× = no effect.",
         "Regresión logística entrenada con renovaciones de 2022–2024. Cada barra es el multiplicador sobre la probabilidad (odds) de baja, con el resto de factores iguales. Escala logarítmica; 1× = sin efecto.",
         "lapse_odds_ratios.csv")
f2 = fig(2, "The model ranks 2025 renewals it never saw", "El modelo ordena renovaciones de 2025 que no vio",
         C.decile_chart(dd),
         f"Out-of-time test on {n_en(mo['test_n'])} renewals in 2025. The riskiest 10% lapse at {p_en(dd.actual.iloc[0])}, {mo['top_decile_lift']:.1f}× the average; predicted and actual rates line up, so the scores can be read as probabilities.",
         f"Prueba fuera de periodo con {n_es(mo['test_n'])} renovaciones de 2025. El 10% de más riesgo se da de baja en un {p_es(dd.actual.iloc[0])}, {n_es(mo['top_decile_lift'], 1)}× la media; la tasa prevista y la real coinciden, así que las puntuaciones se pueden leer como probabilidades.",
         "model_deciles.csv")
f3 = fig(3, "Who a call actually keeps", "A quién retiene de verdad una llamada", C.uplift_chart(bands),
         f"Randomised pilot, Mar–Dec 2025: {n_en(pi['n'])} motor and home renewals with a price rise above 4%, split 50/50. Pilot renewals were scored by the model trained on 2022–2024, then grouped into four equal risk bands. n.s. = 95% interval includes zero.",
         f"Piloto aleatorio, mar–dic 2025: {n_es(pi['n'])} renovaciones de auto y hogar con subida superior al 4%, repartidas 50/50. Cada renovación se puntuó con el modelo entrenado en 2022–2024 y se agrupó en cuatro bandas de riesgo iguales. n.s. = el intervalo del 95% incluye el cero.",
         "pilot_uplift_by_risk.csv")
f4 = fig(4, "Net value per call", "Valor neto por llamada", C.value_chart(bands, pi["call_cost"]),
         f"Lapse points saved × average premium × {pi['margin']:.0%} margin × {pi['years']} years kept − €{pi['call_cost']:.0f} per call. Margin, years kept and call cost are assumptions; change them in one place in analysis.py.",
         f"Puntos de baja evitados × prima media × margen del {pi['margin']:.0%} × {pi['years']} años de permanencia − {pi['call_cost']:.0f} € por llamada. Margen, años y coste por llamada son supuestos; se cambian en un único lugar de analysis.py.",
         "pilot_uplift_by_risk.csv")

dq = pd.read_csv("outputs/dq_results.csv"); rec = pd.read_csv("outputs/dq_reconciliation.csv")
dq_names = {
 "test_customer_policies": ("Policies of internal test clients", "Pólizas de clientes de prueba internos", "Excluded", "Excluidas"),
 "customers_missing_region": ("Clients with no region", "Clientes sin región", "Kept as “Unknown”", "Se mantienen como «Desconocida»"),
 "channel_label_variants": ("Channel typed differently (“TIED AGENT”)", "Canal escrito de otra forma («TIED AGENT»)", "Normalised", "Normalizado"),
 "terms_non_positive_premium": ("Policy terms with zero or negative premium", "Anualidades con prima cero o negativa", "Premium set to blank; renewal kept", "Prima en blanco; se mantiene la renovación"),
 "duplicate_claim_rows": ("Claim rows exported twice", "Siniestros exportados dos veces", "Removed", "Eliminados"),
 "claims_outside_policy_term": ("Claims dated outside the policy's cover", "Siniestros con fecha fuera de la cobertura", "Excluded, listed for correction", "Excluidos, listados para corregir"),
 "terms_without_policy": ("Policy terms with no policy", "Anualidades sin póliza", "None found", "Ninguna"),
 "renewals_after_lapse": ("Renewals after a policy lapsed", "Renovaciones tras una baja", "None found", "Ninguna"),
}
rows = ""
for r in dq.itertuples():
    en, es, hen, hes = dq_names[r.check_name]
    ES[f"ir_dq_{r.check_name}"] = es; ES[f"ir_dqh_{r.check_name}"] = hes
    rows += (f'<tr><td data-i18n="ir_dq_{r.check_name}">{en}</td><td class="n">{n_en(r.found_in_raw)}</td>'
             f'<td class="n">{r.remaining_in_model}</td><td data-i18n="ir_dqh_{r.check_name}">{hen}</td></tr>')
dq_table = ('<div class="ir-tablewrap"><table class="ir-dq"><thead><tr>' + E("ir_th1", "Check", "Comprobación", "th")
            + E("ir_th2", "Found in raw data", "En datos brutos", "th", "n") + E("ir_th3", "Left in model", "Quedan en el modelo", "th", "n")
            + E("ir_th4", "Handling", "Tratamiento", "th") + f"</tr></thead><tbody>{rows}</tbody></table></div>")

schema = [("customers", f"{n_en(R['customers_total'])} clients · region, birth year, first channel", f"{n_es(R['customers_total'])} clientes · región, año de nacimiento, canal de entrada"),
          ("policies", f"{n_en(R['policies_total'])} policies · motor, home, life · channel, cover, payment", f"{n_es(R['policies_total'])} pólizas · auto, hogar, vida · canal, cobertura, pago"),
          ("policy_terms", "One row per policy year · premium, renewal quote, outcome", "Una fila por anualidad · prima, oferta de renovación, resultado"),
          ("claims", f"{n_en(R['claims_total'])} claims · paid / declined, days to settle", f"{n_es(R['claims_total'])} siniestros · pagado / rechazado, días hasta pago"),
          ("retention_pilot", f"{n_en(pi['n'])} renewals randomly assigned to a call or no call", f"{n_es(pi['n'])} renovaciones asignadas al azar a llamada o no llamada"),
          ("fct_renewals (SQL)", "One row per renewal decision, with only what was known that day", "Una fila por decisión de renovación, solo con lo que se sabía ese día")]
schema_html = '<div class="ir-schema">' + "".join(
    f'<div><b>{t}</b>' + E("ir_sc_" + C.key(t)[5:], en, es, "span") + "</div>" for t, en, es in schema) + "</div>"

metrics = [("ir_m1", f"{mo['auc_logistic']:.2f}", "AUC on 2025 (out of time)", "AUC en 2025 (fuera de periodo)"),
           ("ir_m2", f"{mo['auc_price_only']:.2f}", "AUC of price change alone", "AUC solo con el cambio de precio"),
           ("ir_m3", p_en(mo["top20_capture_logistic"]), "of 2025 lapses found in the top 20% of scores", "de las bajas de 2025 están en el 20% de mayor puntuación"),
           ("ir_m4", f"{mo['auc_gbm']:.2f}", "AUC of gradient boosting (not kept)", "AUC de gradient boosting (descartado)")]
metrics_html = '<div class="ir-metrics">' + "".join(
    f'<div><b data-i18n="{k}_v">{v}</b>' + E(k, en, es, "span") + "</div>" for k, v, en, es in metrics) + "</div>"
for k, v, en, es in metrics: ES[k + "_v"] = v.replace(".", ",")

# ------------------------------------------------------------------ sections
S = []
S.append(("01  The business question", "01  La pregunta de negocio",
  E("ir_s1_h", "Who's about to leave at renewal, and is it worth picking up the phone?", "¿Quién está a punto de irse al renovar y merece la pena llamarle?", "h2")
  + E("ir_s1_p", "Picture a (made-up) Spanish insurer selling motor, home and term life through tied agents, brokers, bancassurance and a direct online channel. Prices went up in 2023, clients started leaving, and the sales and client teams came to me with three asks: <b>one dashboard they can filter themselves</b>, a straight answer on <b>why clients lapse</b>, and a verdict on the <b>retention-call programme</b>. Does calling clients before renewal actually keep them? And if so, who should get the call?",
      "Imagina una aseguradora española (inventada) que vende auto, hogar y vida riesgo a través de agentes, corredores, bancaseguros y un canal directo online. En 2023 subieron los precios, los clientes empezaron a irse y los equipos comercial y de clientes vinieron con tres peticiones: <b>un dashboard que puedan filtrar ellos mismos</b>, una respuesta clara sobre <b>por qué se dan de baja los clientes</b> y un veredicto sobre el <b>programa de llamadas de retención</b>. ¿Llamar antes de la renovación retiene de verdad? Y si es así, ¿a quién hay que llamar?")
  + E("ir_s1_p2", "What they got: the dashboard up top, a four-slide story for leadership, a lapse-risk model, and an honest read of the randomised call pilot.",
      "Lo que se llevaron: el dashboard de arriba, una historia de cuatro diapositivas para dirección, un modelo de riesgo de baja y una lectura honesta del piloto aleatorio de llamadas.")))
S.append(("02  Data and quality", "02  Datos y calidad",
  E("ir_s2_h", "Fake data, real headaches", "Datos falsos, quebraderos de cabeza reales", "h2")
  + E("ir_s2_p", "Every record comes from a generator I wrote, so there's no real client, insurer or employer data anywhere. Lapse behaviour follows my own rules (price change, channel, tenure, products held, claims), plus a hidden price-sensitivity trait the analysis never gets to see. I also planted the kind of mess real extracts come with, and the SQL layer has to find and deal with every bit of it.",
      "Cada registro sale de un generador que escribí yo, así que no hay datos reales de clientes, aseguradoras ni empleadores. Las bajas siguen mis propias reglas (cambio de precio, canal, antigüedad, productos contratados, siniestros), más un rasgo oculto de sensibilidad al precio que el análisis nunca llega a ver. También planté el tipo de desorden que traen las extracciones reales, y la capa SQL tiene que encontrarlo y resolverlo todo.")
  + schema_html + dq_table
  + E("ir_s2_rec", f"Reconciliation: paid claims in the model (€{rec.model_paid[0]:,.0f}) plus excluded claims (€{rec.excluded_paid[0]:,.0f}) equal the de-duplicated raw total. The pipeline stops if any check fails.",
      f"Conciliación: los siniestros pagados del modelo ({n_es(rec.model_paid[0])} €) más los excluidos ({n_es(rec.excluded_paid[0])} €) suman el total bruto sin duplicados. El proceso se detiene si falla cualquier control.", "p", "ir-cap")))
S.append(("03  Data science: who's going to leave?", "03  Ciencia de datos: ¿quién se va a ir?",
  E("ir_s3_h", "A risk score the retention team can trust (and explain to their boss)", "Una puntuación de riesgo en la que el equipo de retención pueda confiar (y explicar a su jefe)", "h2")
  + E("ir_s3_p", f"Each renewal gets a probability of lapsing, using only what is known on the renewal date: the price change offered, channel, product, tenure, products held, payment method, age band and the last year's claims. I trained on {n_en(mo['train_n'])} renewals from 2022–2024 and tested on 2025, a year the model had never seen. Gradient boosting scored exactly the same as a plain logistic regression, so the simpler model won: every factor has a clear effect a sales manager can read without a data science degree.",
      f"Cada renovación recibe una probabilidad de baja usando solo lo que se sabe el día de la renovación: el cambio de precio ofrecido, canal, producto, antigüedad, productos contratados, forma de pago, tramo de edad y siniestros del último año. Entrené con {n_es(mo['train_n'])} renovaciones de 2022–2024 y probé con 2025, un año que el modelo no había visto. Gradient boosting puntuó exactamente igual que una regresión logística sencilla, así que ganó el modelo simple: cada factor tiene un efecto claro que un responsable comercial puede leer sin ser data scientist.")
  + metrics_html + f1 + f2
  + E("ir_s3_p2", "Renewals that were part of the call group are left out of training and testing, because the call itself changes the outcome.",
      "Las renovaciones del grupo con llamada quedan fuera del entrenamiento y la prueba, porque la propia llamada cambia el resultado.", "p", "ir-cap")))
S.append(("04  Data science: who to call", "04  Ciencia de datos: a quién llamar",
  E("ir_s4_h", "Spotting a leaver isn't the same as keeping them", "Detectar a quien se va no es lo mismo que retenerle", "h2")
  + E("ir_s4_p", f"In 2025 the retention team ran a randomised pilot: half of the eligible renewals got a call before the renewal date, half did not. Overall, the call cut the lapse rate from {p_en(pi['lapse_control'], 1)} to {p_en(pi['lapse_call'], 1)} (−{pi['saved_pts']*100:.1f} pts, 95% interval {pi['lo']*100:.1f} to {pi['hi']*100:.1f}). Nice, but the fun part is <b>where</b> it works.",
      f"En 2025 el equipo de retención hizo un piloto aleatorio: la mitad de las renovaciones elegibles recibió una llamada antes de la fecha de renovación y la otra mitad no. En conjunto, la llamada bajó la tasa de baja del {p_es(pi['lapse_control'], 1)} al {p_es(pi['lapse_call'], 1)} (−{n_es(pi['saved_pts']*100, 1)} pts, intervalo del 95% de {n_es(pi['lo']*100, 1)} a {n_es(pi['hi']*100, 1)}). Bien, pero lo divertido es <b>dónde</b> funciona.")
  + f3
  + E("ir_s4_p2", f"Low-risk clients mostly stay anyway, so calling them barely moves the needle ({bmap['Low']['saved_pts']*100:.1f} pts, not significant). In the two higher-risk bands, though, a call saves about {bmap['High']['saved_pts']*100:.0f} pts. In euros:",
      f"Los clientes de riesgo bajo se quedan casi siempre, así que llamarles apenas cambia nada ({n_es(bmap['Low']['saved_pts']*100, 1)} pts, no significativo). En cambio, en las dos bandas de más riesgo una llamada evita unos {bmap['High']['saved_pts']*100:.0f} pts de bajas. En euros:")
  + f4
  + E("ir_s4_p3", f"<b>Plan:</b> calling every eligible renewal means about {n_en(plan['calls_all'], 0)} calls a year for €{plan['value_all']/1e3:.0f}k of net value. Calling only the High and Very high bands means {n_en(plan['calls_target'], 0)} calls for €{plan['value_target']/1e3:.0f}k: half the work, {value_gain:.0%} more value. Not a bad trade. " + tag_assume(),
      f"<b>Plan:</b> llamar a todas las renovaciones elegibles supone unas {n_es(plan['calls_all'])} llamadas al año y {n_es(plan['value_all']/1e3)} mil € de valor neto. Llamar solo a las bandas Alto y Muy alto supone {n_es(plan['calls_target'])} llamadas y {n_es(plan['value_target']/1e3)} mil €: la mitad de trabajo y un {value_gain:.0%} más de valor. Nada mal. " + '<span class="ir-tag">SUPUESTO</span>', "p", "ir-callout")))
S.append(("05  What I'd do next", "05  Lo que haría ahora",
  '<ul class="ir-recs">'
  + E("ir_r1", f"<b>Put the risk score on the weekly renewal list</b> and call the High and Very high bands first. Leave a random 10% uncalled so we keep measuring whether it still works.",
      "<b>Incluir la puntuación de riesgo en el listado semanal de renovaciones</b> y llamar primero a las bandas Alto y Muy alto. Dejar un 10% aleatorio sin llamar para seguir midiendo el efecto.", "li")
  + E("ir_r2", f"<b>Review renewal pricing above 12%.</b> Lapse jumps from {p_en(chg['7–12%'])} to {p_en(chg['12–20%'])} across that line. Worth sitting down with pricing to test capped increases for multi-product and long-tenure clients.",
      f"<b>Revisar las subidas de renovación por encima del 12%.</b> La tasa de baja salta del {p_es(chg['7–12%'])} al {p_es(chg['12–20%'])} al cruzar esa línea. Probar con el equipo de tarificación subidas limitadas para clientes multiproducto y de larga antigüedad.", "li")
  + E("ir_r3", f"<b>Push cross-sell in the direct online channel.</b> Only {p_en(ms['direct_online'])} of its clients hold a second product vs {p_en(ms['tied_agent'])} via agents, and a second product cuts lapse about {hold_ratio:.0f}×. Next step: test a bundle offer at the first renewal.",
      f"<b>Impulsar la venta cruzada en el canal directo online.</b> Solo el {p_es(ms['direct_online'])} de sus clientes tiene un segundo producto, frente al {p_es(ms['tied_agent'])} con agentes, y un segundo producto reduce las bajas unas {hold_ratio:.0f} veces. Siguiente paso: probar una oferta de paquete en la primera renovación.", "li")
  + E("ir_r4", "<b>Check in on every declined or slow claim before renewal.</b> It's the single loudest lapse signal, and the claims team already knows exactly who these clients are.",
      "<b>Hacer seguimiento de cada siniestro rechazado o lento antes de la renovación.</b> Es la señal de baja más fuerte, y el equipo de siniestros ya sabe quiénes son.", "li")
  + "</ul>"))
S.append(("06  The small print", "06  La letra pequeña",
  '<ul>'
  + E("ir_l1", "<b>Made-up data.</b> I put the patterns into the generator, so finding them again proves the method works. It says nothing about any real insurer.",
      "<b>Datos inventados.</b> Los patrones los metí yo en el generador, así que encontrarlos de nuevo demuestra que el método funciona. No dice nada de ninguna aseguradora real.", "li")
  + E("ir_l2", f"<b>Value per call uses assumptions:</b> {pi['margin']:.0%} margin on premium, {pi['years']} extra years kept, €{pi['call_cost']:.0f} per call. The ranking of the bands holds across reasonable values; the euro amounts move with them.",
      f"<b>El valor por llamada usa supuestos:</b> margen del {pi['margin']:.0%} sobre la prima, {pi['years']} años más de permanencia y {pi['call_cost']:.0f} € por llamada. El orden de las bandas se mantiene con valores razonables; los importes cambian con ellos.", "li")
  + E("ir_l3", "<b>The pilot covers motor and home renewals with a price rise above 4%.</b> The effect of calls on life policies or small price changes is not measured.",
      "<b>El piloto cubre renovaciones de auto y hogar con subida superior al 4%.</b> No se mide el efecto de las llamadas en vida ni con subidas pequeñas.", "li")
  + E("ir_l4", "<b>Loss ratio is simplified:</b> paid claims ÷ premium earned evenly over each policy year, with no reserves or expenses.",
      "<b>La siniestralidad está simplificada:</b> siniestros pagados ÷ prima devengada de forma lineal en cada anualidad, sin reservas ni gastos.", "li")
  + "</ul>"))
files = [("data/generate_data.py", "Synthetic data generator", "Generador de datos sintéticos"),
         ("sql/01_staging.sql", "Staging: typed and cleaned tables", "Staging: tablas tipadas y limpias"),
         ("sql/02_quality_checks.sql", "Quality checks and reconciliation", "Controles de calidad y conciliación"),
         ("sql/03_renewal_features.sql", "One row per renewal decision", "Una fila por decisión de renovación"),
         ("sql/04_dashboard_cubes.sql", "Aggregates behind the dashboard", "Agregados del dashboard"),
         ("run_pipeline.py", "Builds the model, fails on bad data", "Construye el modelo y falla si hay datos malos"),
         ("analysis/analysis.py", "Drivers, model, pilot, dashboard data", "Factores, modelo, piloto y datos del dashboard"),
         ("dashboard.js", "The interactive dashboard (no libraries)", "El dashboard interactivo (sin librerías)"),
         ("README.md", "Setup, data dictionary, definitions", "Instalación, diccionario de datos y definiciones")]
flist = '<ul class="ir-files">' + "".join(
    f'<li><a href="{A}{f}"><code>{f}</code></a>' + E("ir_file_" + C.key(f)[5:], en, es, "span") + "</li>" for f, en, es in files) + "</ul>"
S.append(("07  Run it yourself", "07  Ejecútalo tú",
  E("ir_s7_p", "Everything on this page comes out of the code below. Even the numbers in the text are read straight from the analysis output, never typed by hand. Grab Python 3.11+, run <code>pip install duckdb pandas numpy scikit-learn</code>, and off you go:",
      "Todo lo que ves en esta página sale del código de abajo. Hasta las cifras del texto se leen directamente de los resultados del análisis, nunca se escriben a mano. Ten Python 3.11+, ejecuta <code>pip install duckdb pandas numpy scikit-learn</code> y listo:")
  + '<pre class="ir-code"><code>python data/generate_data.py   # 1 · raw CSVs\npython run_pipeline.py          # 2 · SQL model + checks\npython analysis/analysis.py     # 3 · results + dashboard data\npython analysis/build_page.py   # 4 · this page</code></pre>'
  + flist))

body = ""
for i, (een, ees, html) in enumerate(S, 1):
    ES[f"ir_e{i}"] = ees
    body += f'<section id="ir-s{i}"><p class="eyebrow" data-i18n="ir_e{i}">{een}</p>{html}</section>\n'

side = [("ir_dt1", "Business area", "Área de negocio", "ir_dd1", "Insurance · sales &amp; retention", "Seguros · comercial y retención"),
        ("ir_dt2", "Questions", "Preguntas", "ir_dd2", "Lapse drivers · channels · who to call", "Causas de baja · canales · a quién llamar"),
        ("ir_dt3", "Tools", "Herramientas", None, "SQL (DuckDB) · Python · scikit-learn · JavaScript", None),
        ("ir_dt4", "Methods", "Métodos", "ir_dd4", "Dashboard · logistic regression · A/B test", "Dashboard · regresión logística · test A/B"),
        ("ir_dt5", "Data", "Datos", "ir_dd5", "Synthetic, documented generator", "Sintéticos, generador documentado"),
        ("ir_dt6", "Status", "Estado", "ir_dd6", "Version 1 · Dec 2026", "Versión 1 · dic 2026")]
dl = ""
for kt, te, ts, kd, de, ds_ in side:
    ES[kt] = ts
    dl += f'<dt data-i18n="{kt}">{te}</dt>'
    if kd: ES[kd] = ds_; dl += f'<dd data-i18n="{kd}">{de}</dd>'
    else: dl += f"<dd>{de}</dd>"
jump = [("ir_j0", "Dashboard", "Dashboard", "ir-dashboard"), ("ir_j00", "Summary slides", "Resumen", "ir-slides"),
        ("ir_j1", "Data quality", "Calidad de datos", "ir-s2"), ("ir_j2", "Lapse model", "Modelo de bajas", "ir-s3"),
        ("ir_j3", "Who to call", "A quién llamar", "ir-s4"), ("ir_j4", "What I'd do", "Lo que haría", "ir-s5"),
        ("ir_j5", "Run it yourself", "Ejecútalo tú", "ir-s7"), ("ir_j6", "Download the data", "Descarga los datos", "data")]
for k, en, es, _ in jump: ES[k] = es
ES.update({"brand_role": "/ANALISTA DE DATOS"})

dash_head = ('<div class="ir-band-head"><div><p class="eyebrow" data-i18n="ir_dash_e">The dashboard  ·  live</p>'
             + E("ir_dash_h", "Go on, click around", "Venga, trastea", "h2") + "</div>"
             + E("ir_dash_p", "Built for the sales and client teams, but it's yours to break now. Pick a year, product, channel or region, or click a channel bar or region row to cross-filter. Every number is worked out live in your browser from the SQL model's aggregates.",
                 "Pensado para los equipos comercial y de clientes, pero ahora es tuyo para romperlo. Elige año, producto, canal o región, o pulsa una barra de canal o una fila de región para filtrar. Cada cifra se calcula al momento en tu navegador a partir de los agregados del modelo SQL.") + "</div>")
ES["ir_dash_e"] = "El dashboard  ·  en vivo"
deck_head = ('<div class="ir-band-head"><div><p class="eyebrow" data-i18n="ir_deck_e">The story in four slides</p>'
             + E("ir_deck_h", "If I had five minutes with the board", "Si tuviera cinco minutos con dirección", "h2") + "</div>"
             + E("ir_deck_p", "One idea per slide, number first, no waffle. Swipe sideways on small screens.",
                 "Una idea por diapositiva, primero la cifra, sin rodeos. Desliza en horizontal en pantallas pequeñas.") + "</div>")
ES["ir_deck_e"] = "La historia en cuatro diapositivas"
dash_note = E("ir_dash_n", "Synthetic data. Loss ratio = claims paid ÷ earned premium (no reserves). Rates on fewer than 20 renewals are hidden.",
              "Datos sintéticos. Siniestralidad = siniestros pagados ÷ prima devengada (sin reservas). Se ocultan tasas con menos de 20 renovaciones.", "p", "ir-note")

# "Download the data" section, shared design from the site redesign (styles in project.css, ES strings in script.js)
snip = ROOT.parent / "_snippets" / "data-section-insurance-retention.html"
DATA_SECTION = snip.read_text() if snip.exists() else ""
ES_JS = json.dumps(ES, ensure_ascii=False, indent=0)
DATA = Path("outputs/dashboard_data.json").read_text()

html = f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#1a1b26">
  <link rel="icon" href="../favicon.svg" type="image/svg+xml">
  <link rel="icon" href="../favicon-32.png" sizes="32x32" type="image/png">
  <link rel="apple-touch-icon" href="../apple-touch-icon.png">
  <meta name="description" content="Client Retention &amp; Distribution: an insurance analytics case study by Gonzalo Jiménez Sauri with an interactive dashboard, executive summary, lapse-risk model and a randomised retention-call pilot, on synthetic data.">
  <title>Client Retention &amp; Distribution — Gonzalo Jiménez Sauri</title>
  <script>(function(){{try{{var t=localStorage.getItem('theme');if(!t)t=matchMedia('(prefers-color-scheme: light)').matches?'light':'dark';document.documentElement.dataset.theme=t;var l=localStorage.getItem('lang');if(!l)l=(navigator.language||'en').toLowerCase().indexOf('es')===0?'es':'en';document.documentElement.lang=l;}}catch(e){{}}}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@300..700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../tokens.css">
  <link rel="stylesheet" href="../styles.css">
  <link rel="stylesheet" href="project.css">
  <link rel="stylesheet" href="{A}case-study.css">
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
    {E("ir_hero_e", "Case study 02 · Insurance · renewals", "Caso 02 · Seguros · renovaciones", "p", "eyebrow")}
    <h1 data-i18n="ir_title">Client Retention &amp; Distribution</h1>
    {E("ir_lede", "A dashboard the sales team can play with, a four-slide story for the bosses, and the data science behind one simple question: which clients are about to leave, and which ones a well-timed phone call can actually keep?", "Un dashboard con el que el equipo comercial puede jugar, una historia en cuatro diapositivas para los jefes y la ciencia de datos detrás de una pregunta sencilla: ¿qué clientes están a punto de irse y a cuáles una llamada a tiempo puede retener de verdad?", "p", "project-lede")}
    <div class="brief-status"><span><i></i> <span data-i18n="ir_status">Version 1 · Dec 2026</span></span><span data-i18n="ir_synth">100% synthetic data</span></div>
    {kpi_html}
  </section>
  <section class="ir-band page-wrap" id="ir-dashboard">
    {dash_head}
    <div id="ir-dash" aria-live="polite"></div>
    {dash_note}
  </section>
  <section class="ir-band page-wrap" id="ir-slides">
    {deck_head}
    {deck}
  </section>
  <section class="project-body page-wrap">
    <aside class="project-sidebar">
      <p class="eyebrow" data-i18n="cs_glance">At a glance</p>
      <dl>{dl}</dl>
      <nav class="ir-jump">{"".join(f'<a href="#{a}" data-i18n="{k}">{en}</a>' for k, en, es, a in jump)}</nav>
      <a class="text-link" href="../cv/Gonzalo-Jimenez-Sauri-CV-EN.pdf" data-cv download><span data-i18n="cta_cv">Download CV</span> <span>↓</span></a>
    </aside>
    <div class="brief-content ir-content">
{body}{DATA_SECTION}
      <a class="button brief-button" href="../index.html#work"><span data-i18n="cs_all">See all case studies</span> <span>→</span></a>
    </div>
  </section>
</main>
<footer class="footer"><div class="page-wrap footer-inner"><span>© <span id="year"></span> Gonzalo Jiménez Sauri</span><span class="dim" data-i18n="colophon">Colours: Tokyo Night · Type: Geist · Data: 100% made up</span><a href="#top" data-i18n="back_top">Back to top ↑</a></div></footer>
<script>window.I18N_ES = {ES_JS};</script>
<script src="../script.js"></script>
<script src="../effects.js" defer></script>
<script>window.IR_DATA = {DATA};</script>
<script src="{A}dashboard.js"></script>
</body>
</html>
'''
ES.update({"ir_title": "Retención de clientes y distribución",
           "ir_status": "Versión 1 · dic 2026", "ir_synth": "100% datos sintéticos"})
html = html.replace("window.I18N_ES = " + ES_JS, "window.I18N_ES = " + json.dumps(ES, ensure_ascii=False, indent=0))
out.write_text(html)
print("wrote", out, f"{len(html)/1024:.0f} KB,", len(ES), "ES keys")
