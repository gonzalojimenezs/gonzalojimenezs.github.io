/* Free-Month Experiment: interactive A/B test readout.
   Reads the pre-aggregated cube in window.AB_DATA (built by analysis/analysis.py), filters and
   re-sums it in the browser, recomputes every difference, confidence interval and p-value, and
   draws everything as inline SVG with the site's theme tokens. No libraries.
   Language follows <html lang>, so the EN/ES toggle re-renders it. */
(function () {
  var D = window.AB_DATA, root = document.getElementById('ab-dash');
  if (!D || !root) return;
  var T = {
    en: {
      metric: 'Metric', who: 'Who', plat: 'Platform', day: 'Stop the test on day', all: 'All', reset: 'Reset',
      M: { f14: 'Funded in 14 days', t14: 'First trade in 14 days', a90: 'Still trading, days 61–90', rev: 'Revenue per sign-up, 90 days', kyc: 'KYC approved' },
      E: ['Beginners', 'Some experience', 'Experienced'], P: ['iOS', 'Android', 'Web'],
      kA: 'A · €3 per trade', kB: 'B · free first month', kD: 'Difference (B − A)', kP: 'Chance B is better',
      users: 'sign-ups', ci: '95% CI', p: 'p', seqnote: 'sequential boundary',
      c_peek: 'The peeking chart', c_peek_s: 'CUMULATIVE B − A BY SIGN-UP DAY · DARK BAND 95% CI · LIGHT BAND PEEK-SAFE (SEQUENTIAL)',
      c_fun: 'Funnel, A vs B', c_fun_s: '% OF SIGN-UPS REACHING EACH STEP',
      c_srm: 'Sample-ratio monitor', c_srm_s: 'SHARE OF USERS IN B, BY DAY · SHOULD HUG 50%',
      c_rev: 'Cumulative revenue per sign-up', c_rev_s: 'EUR, DAYS SINCE SIGN-UP · FILTERED BY “WHO” ONLY',
      c_pow: 'Pocket power calculator', c_pow_s: 'HOW MANY SIGN-UPS BEFORE YOU’RE ALLOWED AN OPINION',
      f: ['Signed up', 'KYC approved', 'Funded (14d)', 'First trade (14d)', 'Active d61–90'],
      assigned: 'Assigned (server)', exposed: 'Exposed (app)', dayw: 'Day', srm_ok: 'Split looks healthy', srm_bad: 'Sample-ratio mismatch!',
      base: 'Baseline %', mde: 'Smallest lift worth finding (pp)', traffic: 'Sign-ups per day', need: 'per arm', days: 'days', pow80: 'power 80%',
      v_early: '<strong>Looks like a winner… but hold your horses.</strong> The naive p-value says yes, but it hasn’t crossed the peek-safe boundary yet. Stopping now is how you ship a false positive.',
      v_win: '<strong>Real effect.</strong> Clears the peek-safe boundary, so even with daily peeking this isn’t luck.',
      v_none: '<strong>Nothing to see (yet).</strong> The interval still straddles zero. Either the effect is small or you need more data.',
      v_naive: '<strong>Careful:</strong> p < 0.05 on the naive test, but checking every day inflates false positives. The peek-safe band still includes zero.',
      v_neg: '<strong>B is losing here.</strong> The difference is negative and clears the boundary. Free trades cost more than they bring in for this group.',
      v_rev: ' Remember: revenue takes 90 days to mature, so in real life you’d only see this line in June.',
      note: 'All figures synthetic. Analysis is intention-to-treat on server-side assignments. Revenue = commissions + FX fees in the first 90 days after sign-up, capped at the 99th percentile (€{cap}). Peek-safe band uses an O’Brien-Fleming-style boundary calibrated by simulation.',
      MON: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'], dsu: 'days since sign-up'
    },
    es: {
      metric: 'Métrica', who: 'Quién', plat: 'Plataforma', day: 'Parar el test el día', all: 'Todos', reset: 'Restablecer',
      M: { f14: 'Fondean en 14 días', t14: 'Primera operación en 14 días', a90: 'Siguen operando, días 61–90', rev: 'Ingreso por registro, 90 días', kyc: 'KYC aprobado' },
      E: ['Principiantes', 'Algo de experiencia', 'Expertos'], P: ['iOS', 'Android', 'Web'],
      kA: 'A · 3 € por operación', kB: 'B · primer mes gratis', kD: 'Diferencia (B − A)', kP: 'Probabilidad de que B sea mejor',
      users: 'registros', ci: 'IC 95%', p: 'p', seqnote: 'frontera secuencial',
      c_peek: 'El gráfico del «vistazo»', c_peek_s: 'B − A ACUMULADO POR DÍA DE REGISTRO · BANDA OSCURA IC 95% · BANDA CLARA A PRUEBA DE VISTAZOS',
      c_fun: 'Embudo, A vs B', c_fun_s: '% DE REGISTROS QUE LLEGAN A CADA PASO',
      c_srm: 'Monitor de reparto', c_srm_s: '% DE USUARIOS EN B, POR DÍA · DEBERÍA RONDAR EL 50%',
      c_rev: 'Ingreso acumulado por registro', c_rev_s: 'EUR, DÍAS DESDE EL REGISTRO · SOLO SE FILTRA POR «QUIÉN»',
      c_pow: 'Calculadora de potencia de bolsillo', c_pow_s: 'CUÁNTOS REGISTROS HACEN FALTA ANTES DE OPINAR',
      f: ['Registrados', 'KYC aprobado', 'Fondean (14d)', '1.ª operación (14d)', 'Activos d61–90'],
      assigned: 'Asignados (servidor)', exposed: 'Expuestos (app)', dayw: 'Día', srm_ok: 'El reparto pinta sano', srm_bad: '¡Desajuste de reparto (SRM)!',
      base: 'Base %', mde: 'Mejora mínima que buscas (pp)', traffic: 'Registros al día', need: 'por grupo', days: 'días', pow80: 'potencia 80%',
      v_early: '<strong>Parece un ganador… pero frena.</strong> El p-valor ingenuo dice que sí, pero aún no ha cruzado la frontera a prueba de vistazos. Parar ahora es la forma de lanzar un falso positivo.',
      v_win: '<strong>Efecto real.</strong> Supera la frontera a prueba de vistazos, así que aunque mires cada día no es suerte.',
      v_none: '<strong>Nada que ver (aún).</strong> El intervalo sigue cruzando el cero. O el efecto es pequeño o necesitas más datos.',
      v_naive: '<strong>Cuidado:</strong> p < 0,05 en el test ingenuo, pero mirar cada día infla los falsos positivos. La banda a prueba de vistazos todavía incluye el cero.',
      v_neg: '<strong>Aquí B pierde.</strong> La diferencia es negativa y supera la frontera. Para este grupo, las operaciones gratis cuestan más de lo que aportan.',
      v_rev: ' Ojo: el ingreso tarda 90 días en madurar, así que en la vida real esta línea no la verías hasta junio.',
      note: 'Todas las cifras son sintéticas. Análisis por intención de tratar sobre las asignaciones del servidor. Ingreso = comisiones + comisión de cambio en los 90 días tras el registro, con tope en el percentil 99 ({cap} €). La banda a prueba de vistazos usa una frontera tipo O’Brien-Fleming calibrada por simulación.',
      MON: ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'], dsu: 'días desde el registro'
    }
  };
  var MKEYS = ['f14', 't14', 'a90', 'rev', 'kyc'];
  var S = { m: 'f14', e: -1, p: -1, day: D.days.length };
  var C = {}; D.cols.forEach(function (c, i) { C[c] = i; });
  var NDAY = D.days.length;
  function es() { return document.documentElement.lang === 'es'; }
  function L() { return T[es() ? 'es' : 'en']; }
  function loc() { return es() ? 'es-ES' : 'en-GB'; }
  function fmt(v, d) { return new Intl.NumberFormat(loc(), { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 }).format(v); }
  function isRev() { return S.m === 'rev'; }
  function val(v, signed) { // format a metric value or difference
    var s;
    if (isRev()) { s = fmt(Math.abs(v), 2); s = es() ? s + ' €' : '€' + s; }
    else s = fmt(Math.abs(v) * 100, 1) + (signed ? ' pp' : '%');
    return (signed ? (v < 0 ? '−' : '+') : (v < 0 ? '−' : '')) + s;
  }
  function dlabel(i) { var p = D.days[i].split('-'); return +p[2] + ' ' + L().MON[+p[1] - 1]; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // normal CDF (Abramowitz-Stegun 7.1.26 via erf)
  function Phi(z) { var t = 1 / (1 + 0.3275911 * Math.abs(z) / Math.SQRT2), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-z * z / 2); return z >= 0 ? (1 + y) / 2 : (1 - y) / 2; }

  function ticks(lo, hi, n) {
    var raw = (hi - lo) / n, mag = Math.pow(10, Math.floor(Math.log10(raw))), st = [1, 2, 2.5, 5, 10].map(function (k) { return k * mag; }).find(function (k) { return k >= raw; });
    var out = []; for (var v = Math.ceil(lo / st) * st; v <= hi + 1e-12; v += st) out.push(Math.abs(v) < 1e-12 ? 0 : v); return out;
  }
  function pv(p) { return p < 0.001 ? 'p &lt; ' + fmt(0.001, 3) : 'p = ' + fmt(p, 3); }
  // ---------------------------------------------------------------- aggregation
  function keep(r, ignoreP) { return (S.e < 0 || r[C.e] === S.e) && (ignoreP || S.p < 0 || r[C.p] === S.p); }
  // per-day sums for each arm: [n, sum, sum2] for the chosen metric, plus funnel sums
  function daily() {
    var out = [[], []];
    for (var v = 0; v < 2; v++) for (var d = 0; d < NDAY; d++) out[v].push({ n: 0, s: 0, s2: 0, kyc: 0, f14: 0, t14: 0, a90: 0 });
    D.rows.forEach(function (r) {
      if (!keep(r)) return;
      var o = out[r[C.v]][r[C.day]], m = S.m;
      o.n += r[C.n]; o.kyc += r[C.kyc]; o.f14 += r[C.f14]; o.t14 += r[C.t14]; o.a90 += r[C.a90];
      if (m === 'rev') { o.s += r[C.rev]; o.s2 += r[C.rev2]; } else { o.s += r[C[m]]; o.s2 += r[C[m]]; }
    });
    return out;
  }
  function stat(a, b) { // a, b: {n, s, s2}
    var ma = a.s / a.n, mb = b.s / b.n;
    var va = (a.s2 / a.n - ma * ma) * a.n / (a.n - 1), vb = (b.s2 / b.n - mb * mb) * b.n / (b.n - 1);
    var se = Math.sqrt(va / a.n + vb / b.n), d = mb - ma, z = d / se;
    return { a: ma, b: mb, d: d, se: se, z: z, lo: d - 1.96 * se, hi: d + 1.96 * se, p: 2 * (1 - Phi(Math.abs(z))), prob: Phi(z), na: a.n, nb: b.n };
  }
  function cumulative(dl) {
    var res = [], A = { n: 0, s: 0, s2: 0 }, B = { n: 0, s: 0, s2: 0 }, ntot = 0;
    dl[0].forEach(function (o, i) { ntot += o.n + dl[1][i].n; });
    var run = 0;
    for (var d = 0; d < NDAY; d++) {
      var a = dl[0][d], b = dl[1][d];
      A.n += a.n; A.s += a.s; A.s2 += a.s2; B.n += b.n; B.s += b.s; B.s2 += b.s2; run += a.n + b.n;
      var st = A.n > 5 && B.n > 5 ? stat(A, B) : null;
      if (st) { st.bound = D.c / Math.sqrt(run / ntot); st.slo = st.d - st.bound * st.se; st.shi = st.d + st.bound * st.se; }
      res.push(st);
    }
    return res;
  }

  // ---------------------------------------------------------------- tooltip
  var tip = document.createElement('div'); tip.className = 'ab-tip'; root.appendChild(tip);
  function showTip(e, html) {
    tip.innerHTML = html; tip.style.opacity = 1;
    var r = root.getBoundingClientRect(), x = e.clientX - r.left + 14, y = e.clientY - r.top + 14;
    if (x + tip.offsetWidth > r.width - 8) x = e.clientX - r.left - tip.offsetWidth - 14;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function hideTip() { tip.style.opacity = 0; }
  root.addEventListener('mousemove', function (e) {
    var t = e.target.closest && e.target.closest('[data-tip]');
    if (t && root.contains(t)) showTip(e, t.getAttribute('data-tip')); else hideTip();
  });
  root.addEventListener('mouseleave', hideTip);

  // ---------------------------------------------------------------- filters
  var F = root.querySelector('.ab-filters');
  function btn(group, value, label, on) { return '<button type="button" class="ab-btn" data-g="' + group + '" data-v="' + value + '" aria-pressed="' + on + '">' + esc(label) + '</button>'; }
  function drawFilters() {
    var l = L(), h = '';
    h += '<div class="ab-fgroup"><span class="ab-flabel">' + l.metric + '</span><select class="ab-select" data-g="m" aria-label="' + l.metric + '">' +
      MKEYS.map(function (k) { return '<option value="' + k + '"' + (S.m === k ? ' selected' : '') + '>' + esc(l.M[k]) + '</option>'; }).join('') + '</select></div>';
    h += '<div class="ab-fgroup"><span class="ab-flabel">' + l.who + '</span>' + btn('e', -1, l.all, S.e < 0) + l.E.map(function (x, i) { return btn('e', i, x, S.e === i); }).join('') + '</div>';
    h += '<div class="ab-fgroup"><span class="ab-flabel">' + l.plat + '</span>' + btn('p', -1, l.all, S.p < 0) + l.P.map(function (x, i) { return btn('p', i, x, S.p === i); }).join('') + '</div>';
    h += '<div class="ab-slider"><span class="ab-flabel">' + l.day + '</span><input type="range" min="1" max="' + NDAY + '" value="' + S.day + '" aria-label="' + l.day + '"><output>' + S.day + ' / ' + NDAY + '</output></div>';
    h += '<button type="button" class="ab-btn" data-g="reset">' + l.reset + '</button>';
    F.innerHTML = h;
  }
  F.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var g = b.getAttribute('data-g');
    if (g === 'reset') { S = { m: 'f14', e: -1, p: -1, day: NDAY }; render(); return; }
    S[g] = +b.getAttribute('data-v'); render();
  });
  F.addEventListener('change', function (e) { if (e.target.matches('select')) { S.m = e.target.value; render(); } });
  F.addEventListener('input', function (e) {
    if (e.target.type === 'range') { S.day = +e.target.value; F.querySelector('.ab-slider output').textContent = S.day + ' / ' + NDAY; renderBody(); }
  });

  // ---------------------------------------------------------------- charts
  function peekChart(cum) {
    var W = 640, H = 230, Lm = 52, Rm = 14, Tp = 12, Bm = 26, pw = W - Lm - Rm, ph = H - Tp - Bm;
    // y range from the naive CI once a few days are in (day 1-3 bands are enormous; they get clipped)
    var lo = 0, hi = 0; cum.forEach(function (s, d) { if (s && d >= 3) { lo = Math.min(lo, s.lo); hi = Math.max(hi, s.hi); } });
    var pad = (hi - lo) * 0.35; lo -= pad; hi += pad;
    var sx = function (d) { return Lm + d / (NDAY - 1) * pw; }, sy = function (v) { return Tp + (hi - v) / (hi - lo) * ph; };
    var g = '';
    ticks(lo, hi, 4).forEach(function (v) { g += '<line class="grid" x1="' + Lm + '" x2="' + (W - Rm) + '" y1="' + sy(v).toFixed(1) + '" y2="' + sy(v).toFixed(1) + '"/><text x="' + (Lm - 6) + '" y="' + (sy(v) + 3).toFixed(1) + '" text-anchor="end">' + (v === 0 ? '0' : val(v, true)) + '</text>'; });
    g += '<clipPath id="abclip"><rect x="' + Lm + '" y="' + Tp + '" width="' + pw + '" height="' + ph + '"/></clipPath>';
    var first = cum.findIndex(function (s) { return s; });
    function area(a, b) {
      var up = [], dn = [];
      for (var d = first; d < NDAY; d++) { up.push(sx(d).toFixed(1) + ',' + sy(Math.min(2 * hi - lo, Math.max(2 * lo - hi, cum[d][a]))).toFixed(1)); dn.unshift(sx(d).toFixed(1) + ',' + sy(Math.min(2 * hi - lo, Math.max(2 * lo - hi, cum[d][b]))).toFixed(1)); }
      return 'M' + up.concat(dn).join(' L') + ' Z';
    }
    g += '<g clip-path="url(#abclip)"><path class="band2" d="' + area('shi', 'slo') + '"/><path class="band" d="' + area('hi', 'lo') + '"/>';
    g += '<line class="zero" x1="' + Lm + '" x2="' + (W - Rm) + '" y1="' + sy(0).toFixed(1) + '" y2="' + sy(0).toFixed(1) + '"/>';
    var pts = []; for (var d = first; d < NDAY; d++) pts.push(sx(d).toFixed(1) + ',' + sy(cum[d].d).toFixed(1));
    g += '<path class="ln" d="M' + pts.join(' L') + '"/></g>';
    var sd = S.day - 1; g += '<line class="day" x1="' + sx(sd).toFixed(1) + '" x2="' + sx(sd).toFixed(1) + '" y1="' + Tp + '" y2="' + (H - Bm) + '"/>';
    if (cum[sd]) g += '<circle cx="' + sx(sd).toFixed(1) + '" cy="' + sy(cum[sd].d).toFixed(1) + '" r="4.5" class="b1" stroke="var(--panel)" stroke-width="2"/>';
    for (d = 0; d < NDAY; d += 7) g += '<text x="' + sx(d).toFixed(1) + '" y="' + (H - 8) + '" text-anchor="middle">' + dlabel(d) + '</text>';
    var l = L(), cw = pw / NDAY;
    for (d = first; d < NDAY; d++) {
      var s = cum[d];
      g += '<rect class="hit" x="' + (sx(d) - cw / 2).toFixed(1) + '" y="' + Tp + '" width="' + cw.toFixed(1) + '" height="' + ph + '" data-tip="<b>' + l.dayw.toUpperCase() + ' ' + (d + 1) + ' · ' + dlabel(d) + '</b>' +
        l.kD + ': ' + val(s.d, true) + '<br>' + l.ci + ': ' + val(s.lo, true) + ' → ' + val(s.hi, true) + '<br>' + pv(s.p) + ' · |z| ' + fmt(Math.abs(s.z), 2) + ' vs ' + l.seqnote + ' ' + fmt(s.bound, 2) + '"/>';
    }
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(l.c_peek) + '">' + g + '</svg>';
  }
  function funnel(dl) {
    var l = L(), tot = [{}, {}], keys = ['n', 'kyc', 'f14', 't14', 'a90'];
    for (var v = 0; v < 2; v++) { keys.forEach(function (k) { tot[v][k] = 0; }); for (var d = 0; d < S.day; d++) keys.forEach(function (k) { tot[v][k] += dl[v][d][k]; }); }
    var W = 380, H = 200, Lm = 96, rh = 38, pw = W - Lm - 44, g = '';
    keys.forEach(function (k, i) {
      var y = 4 + i * rh;
      g += '<text class="lab" x="0" y="' + (y + 18) + '">' + esc(l.f[i]) + '</text>';
      [0, 1].forEach(function (v) {
        var r = tot[v][k] / tot[v].n, w = pw * r;
        g += '<rect class="' + (v ? 'bB' : 'bA') + '" x="' + Lm + '" y="' + (y + v * 14) + '" width="' + w.toFixed(1) + '" height="12" rx="2" data-tip="<b>' + (v ? 'B' : 'A') + ' · ' + esc(l.f[i]) + '</b>' + fmt(r * 100, 1) + '% · ' + fmt(tot[v][k]) + ' / ' + fmt(tot[v].n) + '"/>';
        g += '<text class="v" x="' + (Lm + w + 6).toFixed(1) + '" y="' + (y + v * 14 + 10) + '">' + fmt(r * 100, 1) + '%</text>';
      });
    });
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(l.c_fun) + '">' + g + '</svg>';
  }
  function srm() {
    var l = L(), a = [], x = [];
    for (var d = 0; d < NDAY; d++) { a.push([0, 0]); x.push([0, 0]); }
    D.srm.forEach(function (r) {
      var pi = ['ios', 'android', 'web'].indexOf(r[2]); if (S.p >= 0 && pi !== S.p) return;
      var v = r[1] === 'B' ? 1 : 0; a[r[0]][v] += r[4]; x[r[0]][v] += r[5];
    });
    var W = 380, H = 210, Lm = 34, Rm = 8, Tp = 30, Bm = 22, pw = W - Lm - Rm, ph = H - Tp - Bm, lo = 0.3, hi = 0.6;
    var sx = function (d) { return Lm + d / (NDAY - 1) * pw; }, sy = function (v) { return Tp + (hi - Math.max(lo, Math.min(hi, v))) / (hi - lo) * ph; };
    var g = '';
    [0.3, 0.4, 0.5, 0.6].forEach(function (v) { g += '<line class="' + (v === 0.5 ? 'zero' : 'grid') + '" x1="' + Lm + '" x2="' + (W - Rm) + '" y1="' + sy(v) + '" y2="' + sy(v) + '"/><text x="' + (Lm - 6) + '" y="' + (sy(v) + 3) + '" text-anchor="end">' + fmt(v * 100) + '%</text>'; });
    var pa = [], px = [], cA = 0, cB = 0;
    for (d = 0; d < NDAY; d++) {
      pa.push(sx(d).toFixed(1) + ',' + sy(a[d][1] / (a[d][0] + a[d][1])).toFixed(1));
      px.push(sx(d).toFixed(1) + ',' + sy(x[d][1] / (x[d][0] + x[d][1])).toFixed(1));
      if (d < S.day) { cA += x[d][0]; cB += x[d][1]; }
      g += '<rect class="hit" x="' + (sx(d) - pw / NDAY / 2).toFixed(1) + '" y="' + Tp + '" width="' + (pw / NDAY).toFixed(1) + '" height="' + ph + '" data-tip="<b>' + l.dayw.toUpperCase() + ' ' + (d + 1) + ' · ' + dlabel(d) + '</b>' +
        l.assigned + ': ' + fmt(a[d][1] / (a[d][0] + a[d][1]) * 100, 1) + '% B<br>' + l.exposed + ': ' + fmt(x[d][1] / (x[d][0] + x[d][1]) * 100, 1) + '% B"/>';
    }
    g += '<path class="ln" d="M' + pa.join(' L') + '"/><path class="lnB" d="M' + px.join(' L') + '"/>';
    g += '<line class="day" x1="' + sx(S.day - 1).toFixed(1) + '" x2="' + sx(S.day - 1).toFixed(1) + '" y1="' + Tp + '" y2="' + (H - Bm) + '"/>';
    for (d = 0; d < NDAY; d += 7) g += '<text x="' + sx(d).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="middle">' + dlabel(d) + '</text>';
    // chi-square on exposures up to the chosen day
    var n = cA + cB, chi = Math.pow(cA - n / 2, 2) / (n / 2) * 2, p = 2 * (1 - Phi(Math.sqrt(chi)));
    var bad = p < 0.001;
    g += '<rect class="b1" x="' + Lm + '" y="2" width="10" height="3"/><text x="' + (Lm + 14) + '" y="7">' + esc(l.assigned) + '</text>';
    g += '<rect class="b2" x="' + (Lm + 150) + '" y="2" width="10" height="3"/><text x="' + (Lm + 164) + '" y="7">' + esc(l.exposed) + '</text>';
    g += '<text x="' + Lm + '" y="21" class="v" style="fill:var(' + (bad ? '--bad' : '--good') + ')">' + esc(bad ? l.srm_bad : l.srm_ok) + ' · χ² ' + pv(p) + '</text>';
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(l.c_srm) + '">' + g + '</svg>';
  }
  function revCurve() {
    var l = L(), key = S.e < 0 ? 'all' : D.exps[S.e], A = D.curve[key + '_A'], B = D.curve[key + '_B'];
    var W = 380, H = 200, Lm = 34, Rm = 18, Tp = 10, Bm = 22, pw = W - Lm - Rm, ph = H - Tp - Bm;
    var hi = Math.max(A[89], B[89]) * 1.08;
    var sx = function (d) { return Lm + d / 89 * pw; }, sy = function (v) { return Tp + (1 - v / hi) * ph; };
    var g = '', k;
    ticks(0, hi, 4).forEach(function (v) { g += '<line class="grid" x1="' + Lm + '" x2="' + (W - Rm) + '" y1="' + sy(v).toFixed(1) + '" y2="' + sy(v).toFixed(1) + '"/><text x="' + (Lm - 6) + '" y="' + (sy(v) + 3).toFixed(1) + '" text-anchor="end">' + (es() ? fmt(v) + ' €' : '€' + fmt(v)) + '</text>'; });
    [0, 30, 60, 89].forEach(function (d) { g += '<text x="' + sx(d).toFixed(1) + '" y="' + (H - 6) + '" text-anchor="middle">' + (d + 1) + '</text>'; });
    var pa = A.map(function (v, i) { return sx(i).toFixed(1) + ',' + sy(v).toFixed(1); }), pb = B.map(function (v, i) { return sx(i).toFixed(1) + ',' + sy(v).toFixed(1); });
    g += '<path class="lnB" d="M' + pa.join(' L') + '"/><path class="ln" d="M' + pb.join(' L') + '"/>';
    g += '<text class="v" x="' + (W - Rm + 4) + '" y="' + (sy(A[89]) + 4).toFixed(1) + '" style="fill:var(--sB)">A</text><text class="v" x="' + (W - Rm + 4) + '" y="' + (sy(B[89]) + 4).toFixed(1) + '" style="fill:var(--sA)">B</text>';
    for (var d = 0; d < 90; d += 3) {
      g += '<rect class="hit" x="' + (sx(d) - 3).toFixed(1) + '" y="' + Tp + '" width="' + (pw / 30).toFixed(1) + '" height="' + ph + '" data-tip="<b>' + (d + 1) + ' ' + l.dsu.toUpperCase() + '</b>A: ' + (es() ? fmt(A[d], 2) + ' €' : '€' + fmt(A[d], 2)) + '<br>B: ' + (es() ? fmt(B[d], 2) + ' €' : '€' + fmt(B[d], 2)) + '"/>';
    }
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + esc(l.c_rev) + '">' + g + '</svg>';
  }
  function calcHTML() {
    var l = L();
    return '<div class="ab-calc"><label>' + l.base + '<input type="number" min="1" max="99" step="1" value="33" data-c="b"></label>' +
      '<label>' + l.mde + '<input type="number" min="0.2" max="20" step="0.1" value="2" data-c="m"></label>' +
      '<label>' + l.traffic + '<input type="number" min="50" step="50" value="1000" data-c="t"></label><output></output></div>';
  }
  function calc(card) {
    var q = function (k) { return +card.querySelector('[data-c="' + k + '"]').value; };
    var p1 = q('b') / 100, p2 = p1 + q('m') / 100, pb = (p1 + p2) / 2, l = L();
    var n = Math.pow(1.959964 * Math.sqrt(2 * pb * (1 - pb)) + 0.841621 * Math.sqrt(p1 * (1 - p1) + p2 * (1 - p2)), 2) / Math.pow(p2 - p1, 2);
    var o = card.querySelector('output');
    if (!isFinite(n) || p2 >= 1 || p1 <= 0) { o.innerHTML = '—'; return; }
    o.innerHTML = '<b>' + fmt(Math.ceil(n)) + ' ' + l.need + '</b>≈ ' + fmt(Math.ceil(2 * n / q('t'))) + ' ' + l.days + ' · α ' + fmt(0.05, 2) + ' · ' + l.pow80;
  }

  // ---------------------------------------------------------------- render
  var K = root.querySelector('.ab-kpis'), G = root.querySelector('.ab-grid'), V = root.querySelector('.ab-verdict'), N = root.querySelector('.ab-note');
  function renderBody() {
    var l = L(), dl = daily(), cum = cumulative(dl), s = cum[S.day - 1];
    if (!s) return;
    K.innerHTML =
      '<div><span class="k-l">' + esc(l.kA) + '</span><span class="k-v A">' + val(s.a) + '</span><span class="k-d">' + fmt(s.na) + ' ' + l.users + '</span></div>' +
      '<div><span class="k-l">' + esc(l.kB) + '</span><span class="k-v B">' + val(s.b) + '</span><span class="k-d">' + fmt(s.nb) + ' ' + l.users + '</span></div>' +
      '<div><span class="k-l">' + esc(l.kD) + '</span><span class="k-v">' + val(s.d, true) + '</span><span class="k-d ' + (s.lo > 0 ? 'up' : s.hi < 0 ? 'down' : '') + '">' + l.ci + ' ' + val(s.lo, true) + ' → ' + val(s.hi, true) + '</span></div>' +
      '<div><span class="k-l">' + esc(l.kP) + '</span><span class="k-v">' + (s.prob > 0.999 ? '&gt;' + fmt(99.9, 1) : s.prob < 0.001 ? '&lt;' + fmt(0.1, 1) : fmt(s.prob * 100, 0)) + '%</span><span class="k-d">' + pv(s.p) + '</span></div>';
    var crossed = Math.abs(s.z) > s.bound, naive = s.p < 0.05, cls, msg;
    if (crossed && s.d < 0) { cls = 'bad'; msg = l.v_neg; }
    else if (crossed) { cls = 'good'; msg = l.v_win; }
    else if (naive && S.day < NDAY) { cls = 'warn'; msg = l.v_early; }
    else if (naive) { cls = 'warn'; msg = l.v_naive; }
    else { cls = ''; msg = l.v_none; }
    V.className = 'ab-verdict ' + cls; V.innerHTML = msg + (isRev() ? l.v_rev : '');
    var M = l.M[S.m];
    G.querySelector('[data-c="peek"]').innerHTML = '<h4>' + esc(l.c_peek) + ' · ' + esc(M) + '</h4><span class="sub">' + esc(l.c_peek_s) + '</span>' + peekChart(cum);
    G.querySelector('[data-c="fun"]').innerHTML = '<h4>' + esc(l.c_fun) + '</h4><span class="sub">' + esc(l.c_fun_s) + '</span>' + funnel(dl);
    G.querySelector('[data-c="srm"]').innerHTML = '<h4>' + esc(l.c_srm) + '</h4><span class="sub">' + esc(l.c_srm_s) + '</span>' + srm();
    G.querySelector('[data-c="rev"]').innerHTML = '<h4>' + esc(l.c_rev) + '</h4><span class="sub">' + esc(l.c_rev_s) + '</span>' + revCurve();
  }
  function render() {
    var l = L();
    drawFilters();
    G.innerHTML = '<div class="ab-card wide" data-c="peek"></div><div class="ab-card" data-c="fun"></div><div class="ab-card" data-c="srm"></div>' +
      '<div class="ab-card" data-c="rev"></div><div class="ab-card" data-c="pow"><h4>' + esc(l.c_pow) + '</h4><span class="sub">' + esc(l.c_pow_s) + '</span>' + calcHTML() + '</div>';
    var pc = G.querySelector('[data-c="pow"]'); calc(pc); pc.addEventListener('input', function () { calc(pc); });
    N.textContent = l.note.replace('{cap}', fmt(D.cap));
    renderBody();
  }
  render();
  new MutationObserver(render).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
