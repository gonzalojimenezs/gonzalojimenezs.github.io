/* Client Growth & Retention: interactive dashboard.
   Reads the pre-aggregated cube in window.TCG_DATA (built by analysis/analysis.py), filters and
   re-sums it in the browser, and draws everything as inline SVG using the site's theme tokens.
   Language follows <html lang>, so the EN/ES toggle re-renders it. */
(function () {
  var D = window.TCG_DATA, root = document.getElementById('tcg-dash');
  if (!D || !root) return;
  var T = {
    en: {
      period: 'Period', all: 'All', channel: 'Channel', country: 'Country', allc: 'All countries', reset: 'Reset',
      k_reg: 'Registrations', k_fr: 'Funding rate', k_nf: 'New funded clients', k_act: 'Avg monthly active traders',
      k_rev: 'Net revenue', k_arpu: 'Revenue / active trader / month', k_cac: 'Cost per funded client', k_ret: 'Still trading at month 3',
      vs: 'vs', na_cac: 'spend is tracked by channel only', na_ret: 'cohort not 3 months old yet',
      c_rev: 'Net revenue by month', c_rev_s: 'SPREAD + FINANCING, EUR',
      c_act: 'Active traders by month', c_act_s: 'CLIENTS WITH ≥1 TRADE IN THE MONTH',
      c_fun: 'Acquisition funnel', c_fun_s: 'REGISTERED IN THE PERIOD · % OF PREVIOUS STEP',
      c_coh: 'Retention by first-trade quarter', c_coh_s: '% OF COHORT TRADING N MONTHS AFTER THEIR FIRST TRADE',
      c_ast: 'Revenue by asset class', c_ast_s: 'SHARE OF NET REVENUE',
      c_ch: 'Channel scorecard', c_ch_s: 'SORTED BY COST PER FUNDED CLIENT',
      f_reg: 'Registered', f_kyc: 'KYC approved', f_fund: 'Funded', f_trade: 'First trade',
      th_ch: 'Channel', th_reg: 'Regs', th_fr: 'Fund rate', th_nf: 'Funded', th_sp: 'Spend', th_cac: 'Cost / funded', th_rev: 'Revenue', th_ret: 'M3 retention',
      months: 'months after first trade', cohort: 'Cohort', clients: 'clients', trades: 'trades', of: 'of',
      note: 'All figures synthetic. Revenue = spread + overnight financing (before costs). Cost per funded client = marketing spend ÷ clients who made a first deposit, same period.',
      MON: ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],
      CH: { paid_search: 'Paid search', affiliates: 'Affiliates', social_ads: 'Social ads', organic: 'Organic', webinars: 'Webinars', referral: 'Referral' },
      CO: { UK: 'UK', DE: 'Germany', ES: 'Spain', IT: 'Italy', FR: 'France', NL: 'Netherlands', Unknown: 'Unknown' },
      AS: { FX: 'FX', Indices: 'Indices', Commodities: 'Commodities', Shares: 'Shares', Crypto: 'Crypto' }
    },
    es: {
      period: 'Periodo', all: 'Todo', channel: 'Canal', country: 'País', allc: 'Todos los países', reset: 'Restablecer',
      k_reg: 'Registros', k_fr: 'Tasa de fondeo', k_nf: 'Nuevos clientes fondeados', k_act: 'Traders activos / mes (media)',
      k_rev: 'Ingresos netos', k_arpu: 'Ingreso / trader activo / mes', k_cac: 'Coste por cliente fondeado', k_ret: 'Siguen operando al mes 3',
      vs: 'vs', na_cac: 'la inversión solo se registra por canal', na_ret: 'la cohorte aún no tiene 3 meses',
      c_rev: 'Ingresos netos por mes', c_rev_s: 'SPREAD + FINANCIACIÓN, EUR',
      c_act: 'Traders activos por mes', c_act_s: 'CLIENTES CON ≥1 OPERACIÓN EN EL MES',
      c_fun: 'Embudo de captación', c_fun_s: 'REGISTRADOS EN EL PERIODO · % DEL PASO ANTERIOR',
      c_coh: 'Retención por trimestre de primera operación', c_coh_s: '% DE LA COHORTE QUE OPERA N MESES DESPUÉS DE SU PRIMERA OPERACIÓN',
      c_ast: 'Ingresos por clase de activo', c_ast_s: '% DE LOS INGRESOS NETOS',
      c_ch: 'Cuadro de mando por canal', c_ch_s: 'ORDENADO POR COSTE POR CLIENTE FONDEADO',
      f_reg: 'Registrados', f_kyc: 'KYC aprobado', f_fund: 'Fondeados', f_trade: 'Primera operación',
      th_ch: 'Canal', th_reg: 'Registros', th_fr: 'Fondeo', th_nf: 'Fondeados', th_sp: 'Inversión', th_cac: 'Coste / fondeado', th_rev: 'Ingresos', th_ret: 'Retención M3',
      months: 'meses tras la primera operación', cohort: 'Cohorte', clients: 'clientes', trades: 'operaciones', of: 'de',
      note: 'Todas las cifras son sintéticas. Ingresos = spread + financiación nocturna (antes de costes). Coste por cliente fondeado = inversión en marketing ÷ clientes con primer depósito, mismo periodo.',
      MON: ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'],
      CH: { paid_search: 'Búsqueda de pago', affiliates: 'Afiliados', social_ads: 'Anuncios en redes', organic: 'Orgánico', webinars: 'Webinars', referral: 'Recomendación' },
      CO: { UK: 'Reino Unido', DE: 'Alemania', ES: 'España', IT: 'Italia', FR: 'Francia', NL: 'Países Bajos', Unknown: 'Desconocido' },
      AS: { FX: 'Divisas', Indices: 'Índices', Commodities: 'Materias primas', Shares: 'Acciones', Crypto: 'Cripto' }
    }
  };
  var S = { period: '2025', ch: D.channels.map(function () { return true; }), co: -1 };
  var NM = D.months.length;
  function L() { return T[document.documentElement.lang === 'es' ? 'es' : 'en']; }
  function loc() { return document.documentElement.lang === 'es' ? 'es-ES' : 'en-GB'; }
  function fmt(v, d) { return new Intl.NumberFormat(loc(), { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 }).format(v); }
  function eur(v) {
    var a = Math.abs(v), s;
    if (a >= 1e6) s = fmt(v / 1e6, 2) + (loc() === 'es-ES' ? ' M€' : 'M');
    else if (a >= 1e4) s = fmt(v / 1e3, 0) + (loc() === 'es-ES' ? ' mil €' : 'k');
    else s = fmt(v, 0) + (loc() === 'es-ES' ? ' €' : '');
    return loc() === 'es-ES' ? s : '€' + s;
  }
  function pct(v, d) { return fmt(v * 100, d === undefined ? 0 : d) + '%'; }
  function mlabel(i, short) { var p = D.months[i].split('-'); var m = L().MON[+p[1] - 1]; return short ? m : m + ' ' + p[0]; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // ---------------------------------------------------------------- filtering
  function range(p) {
    if (p === 'all') return [0, NM - 1];
    var y = +p, a = D.months.indexOf(y + '-01'); return [a, a + 11];
  }
  function keep(r, mIdx) { return S.ch[r[1]] && (S.co < 0 || r[2] === S.co) && (mIdx === undefined || true); }
  function inR(i, R) { return i >= R[0] && i <= R[1]; }
  function agg(p) {
    var R = range(p), o = { reg: 0, kyc: 0, fund: 0, ft: 0, act: Array(NM).fill(0), trades: Array(NM).fill(0), rev: Array(NM).fill(0),
      nf: 0, spend: 0, ast: D.assets.map(function () { return 0; }), chan: D.channels.map(function () { return { reg: 0, fund: 0, nf: 0, sp: 0, rev: 0, c0: 0, c3: 0 }; }) };
    D.funnel.forEach(function (r) {
      if (!keep(r) || !inR(r[0], R)) return;
      o.reg += r[3]; o.kyc += r[4]; o.fund += r[5]; o.ft += r[6]; o.chan[r[1]].reg += r[3]; o.chan[r[1]].fund += r[5];
    });
    D.activity.forEach(function (r) {
      if (!keep(r)) return;
      o.act[r[0]] += r[3]; o.trades[r[0]] += r[4]; o.rev[r[0]] += r[5];
      if (inR(r[0], R)) { o.nf += r[6]; o.chan[r[1]].nf += r[6]; o.chan[r[1]].rev += r[5]; }
    });
    D.spend.forEach(function (r) { if (S.ch[r[1]] && inR(r[0], R)) { o.spend += r[2]; o.chan[r[1]].sp += r[2]; } });
    D.assets_rev.forEach(function (r) { if (keep(r) && inR(r[0], R)) o.ast[r[3]] += r[4]; });
    // cohorts: quarter index q covers months 3q..3q+2; fully observed at month k if 3q+2+k <= NM-1
    var qa = Math.floor(R[0] / 3), qb = Math.floor(R[1] / 3), nQ = D.quarters.length;
    o.coh = []; for (var q = 0; q < nQ; q++) o.coh.push({ n: 0, a: Array(13).fill(0) });
    D.cohort_sizes.forEach(function (r) { if (keep(r)) o.coh[r[0]].n += r[3]; });
    D.cohorts.forEach(function (r) { if (keep(r)) o.coh[r[0]].a[r[3]] += r[4]; });
    var c0 = 0, c3 = 0;
    D.cohort_sizes.forEach(function (r) { if (keep(r) && r[0] >= qa && r[0] <= qb && 3 * r[0] + 5 <= NM - 1) { c0 += r[3]; o.chan[r[1]].c0 += r[3]; } });
    D.cohorts.forEach(function (r) { if (keep(r) && r[3] === 3 && r[0] >= qa && r[0] <= qb && 3 * r[0] + 5 <= NM - 1) { c3 += r[4]; o.chan[r[1]].c3 += r[4]; } });
    o.ret3 = c0 ? c3 / c0 : null; o.qa = qa; o.qb = qb; o.R = R;
    var s = 0, n = 0; for (var i = R[0]; i <= R[1]; i++) { s += o.act[i]; n++; } o.avgAct = s / n;
    o.revSum = o.rev.slice(R[0], R[1] + 1).reduce(function (a, b) { return a + b; }, 0);
    o.arpu = s ? o.revSum / s : 0;
    return o;
  }

  // ---------------------------------------------------------------- tooltip
  var tip = document.createElement('div'); tip.className = 'tcg-tip'; tip.setAttribute('role', 'status'); root.appendChild(tip);
  function showTip(e, html) {
    tip.innerHTML = html; tip.style.opacity = 1;
    var b = root.getBoundingClientRect(), x = e.clientX - b.left + 14, y = e.clientY - b.top + 14;
    if (x + tip.offsetWidth > b.width - 6) x = e.clientX - b.left - tip.offsetWidth - 14;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function hideTip() { tip.style.opacity = 0; }
  root.addEventListener('mousemove', function (e) {
    var t = e.target.closest('[data-tip]'); if (t) showTip(e, t.getAttribute('data-tip')); else hideTip();
  });
  root.addEventListener('mouseleave', hideTip);

  // ---------------------------------------------------------------- charts
  function nice(max) { if (max <= 0) return 1; var p = Math.pow(10, Math.floor(Math.log10(max))), f = max / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; }
  function axisY(W, L0, T0, ph, max, f) {
    var g = ''; for (var k = 0; k <= 4; k++) { var v = max * k / 4, y = T0 + ph - ph * k / 4;
      g += '<line class="grid" x1="' + L0 + '" x2="' + W + '" y1="' + y + '" y2="' + y + '"/><text x="' + (L0 - 6) + '" y="' + (y + 3) + '" text-anchor="end">' + f(v) + '</text>'; }
    return g;
  }
  function monthly(series, R, kind, f, unit) {
    var W = 400, H = 190, L0 = 46, T0 = 8, B = 24, n = R[1] - R[0] + 1, pw = W - L0, ph = H - T0 - B;
    var vals = series.slice(R[0], R[1] + 1), max = nice(Math.max.apply(null, vals) * 1.05 / 4) * 4, bw = pw / n;
    var g = axisY(W, L0, T0, ph, max, f), pts = [];
    vals.forEach(function (v, j) {
      var x = L0 + j * bw, h = ph * v / max, y = T0 + ph - h;
      if (kind === 'bar') g += '<path class="b1" d="M' + (x + bw * .18) + ',' + (T0 + ph) + 'V' + (y + Math.min(3, h)) + 'q0,-3 3,-3H' + (x + bw * .82 - 3) + 'q3,0 3,3V' + (T0 + ph) + 'Z"/>';
      pts.push([x + bw / 2, y]);
      var step = n > 24 ? 6 : n > 12 ? 3 : 2;
      if (j % step === 0) g += '<text x="' + (x + bw / 2) + '" y="' + (H - 8) + '" text-anchor="middle">' + mlabel(R[0] + j, true) + (n > 12 ? ' ' + D.months[R[0] + j].slice(2, 4) : '') + '</text>';
    });
    if (kind === 'line') {
      g += '<path class="area" d="M' + pts[0][0] + ',' + (T0 + ph) + 'L' + pts.map(function (p) { return p.join(','); }).join('L') + 'L' + pts[pts.length - 1][0] + ',' + (T0 + ph) + 'Z"/>';
      g += '<path class="ln" d="M' + pts.map(function (p) { return p.join(','); }).join('L') + '"/>';
    }
    vals.forEach(function (v, j) {
      g += '<rect class="hit" x="' + (L0 + j * bw) + '" y="' + T0 + '" width="' + bw + '" height="' + ph + '" data-tip="<b>' + esc(mlabel(R[0] + j)) + '</b>' + esc(f(v, true) + (unit ? ' ' + unit : '')) + '"/>';
    });
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + g + '</svg>';
  }
  function funnel(o) {
    var t = L(), st = [[t.f_reg, o.reg], [t.f_kyc, o.kyc], [t.f_fund, o.fund], [t.f_trade, o.ft]];
    var W = 400, rh = 38, H = rh * 4 + 4, L0 = 104, pw = W - L0 - 92, g = '';
    st.forEach(function (s, i) {
      var w = o.reg ? pw * s[1] / o.reg : 0, y = i * rh + 6, conv = i ? (st[i - 1][1] ? s[1] / st[i - 1][1] : 0) : 1;
      g += '<text class="lab" x="0" y="' + (y + 17) + '">' + esc(s[0]) + '</text>';
      g += '<rect class="bm" x="' + L0 + '" y="' + y + '" width="' + pw + '" height="24" rx="2"/>';
      g += '<rect class="b1" x="' + L0 + '" y="' + y + '" width="' + Math.max(w, 1) + '" height="24" rx="3"/>';
      g += '<text class="v" x="' + (L0 + pw + 8) + '" y="' + (y + 16) + '">' + fmt(s[1]) + (i ? ' · ' + pct(conv) : '') + '</text>';
      g += '<rect class="hit" x="0" y="' + y + '" width="' + W + '" height="24" data-tip="<b>' + esc(s[0]) + '</b>' + fmt(s[1]) + ' ' + t.clients + (i ? ' · ' + pct(conv) + ' ' + t.of + ' ' + esc(st[i - 1][0].toLowerCase()) : '') + ' · ' + pct(o.reg ? s[1] / o.reg : 0, 1) + ' ' + t.of + ' ' + esc(t.f_reg.toLowerCase()) + '"/>';
    });
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + g + '</svg>';
  }
  function heat(o) {
    var t = L(), rows = [], nQ = D.quarters.length;
    for (var q = o.qa; q <= o.qb; q++) if (q < nQ && o.coh[q].n > 0) rows.push(q);
    var W = 620, L0 = 58, T0 = 18, ch = 21, cw = (W - L0) / 13, H = T0 + rows.length * ch + 18, g = '';
    for (var k = 0; k <= 12; k++) g += '<text x="' + (L0 + k * cw + cw / 2) + '" y="11" text-anchor="middle">' + k + '</text>';
    rows.forEach(function (q, i) {
      var y = T0 + i * ch, c = o.coh[q], lab = D.quarters[q].replace('Q', ' Q');
      g += '<text x="0" y="' + (y + 13) + '">' + lab + '</text>';
      for (var k = 0; k <= 12; k++) {
        var x = L0 + k * cw, obs = 3 * q + 2 + k <= NM - 1;
        if (!obs) { g += '<rect class="hna" x="' + (x + 1) + '" y="' + (y + 1) + '" width="' + (cw - 2) + '" height="' + (ch - 2) + '" rx="2"/>'; continue; }
        var v = c.a[k] / c.n, lv = v >= .8 ? 5 : v >= .6 ? 4 : v >= .4 ? 3 : v >= .2 ? 2 : 1;
        g += '<rect class="q' + lv + '" x="' + (x + 1) + '" y="' + (y + 1) + '" width="' + (cw - 2) + '" height="' + (ch - 2) + '" rx="2" data-tip="<b>' + lab + ' · ' + fmt(c.n) + ' ' + t.clients + '</b>' + k + ' ' + esc(t.months) + ': ' + pct(v) + '"/>';
        g += '<text class="hv' + (lv >= 4 ? ' on' : '') + '" x="' + (x + cw / 2) + '" y="' + (y + 15) + '" text-anchor="middle" pointer-events="none">' + fmt(v * 100) + '</text>';
      }
    });
    g += '<text x="' + (L0 + (W - L0) / 2) + '" y="' + (H - 2) + '" text-anchor="middle">' + esc(t.months) + ' →</text>';
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + g + '</svg>';
  }
  function assets(o) {
    var t = L(), tot = o.ast.reduce(function (a, b) { return a + b; }, 0) || 1, idx = D.assets.map(function (_, i) { return i; }).sort(function (a, b) { return o.ast[b] - o.ast[a]; });
    var W = 400, rh = 30, H = rh * idx.length + 4, L0 = 96, pw = W - L0 - 112, max = o.ast[idx[0]] / tot || 1, g = '';
    idx.forEach(function (a, i) {
      var v = o.ast[a] / tot, y = i * rh + 4, w = pw * v / max;
      g += '<text class="lab" x="0" y="' + (y + 13) + '">' + esc(t.AS[D.assets[a]]) + '</text>';
      g += '<rect class="b1" x="' + L0 + '" y="' + y + '" width="' + Math.max(w, 1) + '" height="18" rx="3"/>';
      g += '<text class="v" x="' + (L0 + w + 8) + '" y="' + (y + 13) + '">' + pct(v) + ' · ' + eur(o.ast[a]) + '</text>';
      g += '<rect class="hit" x="0" y="' + y + '" width="' + W + '" height="18" data-tip="<b>' + esc(t.AS[D.assets[a]]) + '</b>' + eur(o.ast[a]) + ' · ' + pct(v, 1) + '"/>';
    });
    return '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + g + '</svg>';
  }
  function chanTable(o) {
    var t = L(), rows = D.channels.map(function (c, i) { var x = o.chan[i]; return { i: i, c: c, x: x, cac: x.nf ? x.sp / x.nf : null }; })
      .filter(function (r) { return S.ch[r.i]; }).sort(function (a, b) { return (a.cac || 1e9) - (b.cac || 1e9); });
    var maxc = Math.max.apply(null, rows.map(function (r) { return r.cac || 0; })) || 1, cacOk = S.co < 0;
    var h = '<div class="ci-table-wrap"><table class="tcg-table"><thead><tr><th>' + t.th_ch + '</th><th>' + t.th_reg + '</th><th>' + t.th_fr + '</th><th>' + t.th_nf + '</th><th>' + t.th_sp + '</th><th>' + t.th_cac + '</th><th>' + t.th_rev + '</th><th>' + t.th_ret + '</th></tr></thead><tbody>';
    rows.forEach(function (r) {
      var x = r.x;
      h += '<tr><td>' + esc(t.CH[r.c]) + '</td><td>' + fmt(x.reg) + '</td><td>' + (x.reg ? pct(x.fund / x.reg) : '–') + '</td><td>' + fmt(x.nf) + '</td><td>' + (cacOk ? eur(x.sp) : '–') + '</td><td>'
        + (cacOk && r.cac ? '<span class="bar" style="width:' + Math.round(46 * r.cac / maxc) + 'px"></span>' + eur(r.cac) : '–') + '</td><td>' + eur(x.rev) + '</td><td>' + (x.c0 ? pct(x.c3 / x.c0) : '–') + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  }

  // ---------------------------------------------------------------- layout
  function kpi(lab, v, d, cls) { return '<div><span class="k-l">' + lab + '</span><span class="k-v">' + v + '</span><span class="k-d ' + (cls || '') + '">' + (d || '') + '</span></div>'; }
  function delta(cur, prev, isPct, invert) {
    if (prev === null || prev === undefined || !isFinite(prev) || prev === 0 || cur === null) return ['', ''];
    var d = isPct ? (cur - prev) * 100 : (cur / prev - 1) * 100, up = d >= 0, good = invert ? !up : up;
    return [(up ? '▲ ' : '▼ ') + fmt(Math.abs(d), isPct ? 1 : 0) + (isPct ? ' pp' : '%') + ' ' + L().vs + ' ' + (+S.period - 1), good ? 'up' : 'down'];
  }
  function render() {
    var t = L(), o = agg(S.period), p = /^\d{4}$/.test(S.period) && S.period !== '2023' ? agg(String(+S.period - 1)) : null;
    var per = ['2023', '2024', '2025', 'all'].map(function (y) { return '<button type="button" class="tcg-btn" data-p="' + y + '" aria-pressed="' + (S.period === y) + '">' + (y === 'all' ? t.all : y) + '</button>'; }).join('');
    var chs = D.channels.map(function (c, i) { return '<button type="button" class="tcg-btn" data-c="' + i + '" aria-pressed="' + S.ch[i] + '">' + esc(t.CH[c]) + '</button>'; }).join('');
    var cos = '<option value="-1">' + t.allc + '</option>' + D.countries.map(function (c, i) { return '<option value="' + i + '"' + (S.co === i ? ' selected' : '') + '>' + esc(t.CO[c]) + '</option>'; }).join('');
    var fr = o.reg ? o.fund / o.reg : 0, cac = o.nf ? o.spend / o.nf : 0;
    var dd = function (k, a, b, ip, inv) { return p ? delta(a, b, ip, inv) : ['', '']; };
    var K = [
      [t.k_reg, fmt(o.reg), dd(0, o.reg, p && p.reg)],
      [t.k_fr, pct(fr, 1), dd(0, fr, p && (p.reg ? p.fund / p.reg : null), true)],
      [t.k_nf, fmt(o.nf), dd(0, o.nf, p && p.nf)],
      [t.k_act, fmt(o.avgAct), dd(0, o.avgAct, p && p.avgAct)],
      [t.k_rev, eur(o.revSum), dd(0, o.revSum, p && p.revSum)],
      [t.k_arpu, eur(o.arpu), dd(0, o.arpu, p && p.arpu)],
      [t.k_cac, S.co < 0 ? eur(cac) : '–', S.co < 0 ? dd(0, cac, p && (p.nf ? p.spend / p.nf : null), false, true) : [t.na_cac, '']],
      [t.k_ret, o.ret3 === null ? '–' : pct(o.ret3), o.ret3 === null ? [t.na_ret, ''] : dd(0, o.ret3, p && p.ret3, true)]
    ];
    root.querySelector('.tcg-filters').innerHTML =
      '<div class="tcg-fgroup" role="group" aria-label="' + t.period + '"><span class="tcg-flabel">' + t.period + '</span>' + per + '</div>' +
      '<div class="tcg-fgroup"><label for="tcg-co">' + t.country + '</label><select id="tcg-co" class="tcg-select">' + cos + '</select></div>' +
      '<div class="tcg-fgroup" role="group" aria-label="' + t.channel + '"><span class="tcg-flabel">' + t.channel + '</span>' + chs + '<button type="button" class="tcg-btn" data-reset>' + t.reset + ' ↺</button></div>';
    root.querySelector('.tcg-kpis').innerHTML = K.map(function (k) { return kpi(k[0], k[1], k[2][0], k[2][1]); }).join('');
    var R = o.R;
    root.querySelector('.tcg-grid').innerHTML =
      '<div class="tcg-card"><h4>' + t.c_rev + '</h4><span class="sub">' + t.c_rev_s + '</span>' + monthly(o.rev, R, 'bar', function (v, full) { return eur(v); }) + '</div>' +
      '<div class="tcg-card"><h4>' + t.c_act + '</h4><span class="sub">' + t.c_act_s + '</span>' + monthly(o.act, R, 'line', function (v) { return fmt(v); }, t.clients) + '</div>' +
      '<div class="tcg-card"><h4>' + t.c_fun + '</h4><span class="sub">' + t.c_fun_s + '</span>' + funnel(o) + '</div>' +
      '<div class="tcg-card"><h4>' + t.c_ast + '</h4><span class="sub">' + t.c_ast_s + '</span>' + assets(o) + '</div>' +
      '<div class="tcg-card wide"><h4>' + t.c_ch + '</h4><span class="sub">' + t.c_ch_s + '</span>' + chanTable(o) + '</div>' +
      '<div class="tcg-card wide"><h4>' + t.c_coh + '</h4><span class="sub">' + t.c_coh_s + '</span>' + heat(o) + '</div>';
    root.querySelector('.tcg-note').textContent = t.note;
  }
  root.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.dataset.p) S.period = b.dataset.p;
    else if (b.dataset.c !== undefined) {
      var i = +b.dataset.c, on = S.ch.filter(Boolean).length;
      // first click on a channel while all are on isolates it; never allow zero channels
      if (on === S.ch.length) S.ch = S.ch.map(function (_, j) { return j === i; });
      else if (S.ch[i] && on === 1) S.ch = S.ch.map(function () { return true; });
      else S.ch[i] = !S.ch[i];
    } else if (b.hasAttribute('data-reset')) { S.ch = S.ch.map(function () { return true; }); S.co = -1; }
    render();
    var f = root.querySelector(b.dataset.p ? '[data-p="' + b.dataset.p + '"]' : b.dataset.c !== undefined ? '[data-c="' + b.dataset.c + '"]' : '[data-reset]'); if (f) f.focus();
  });
  root.addEventListener('change', function (e) { if (e.target.id === 'tcg-co') { S.co = +e.target.value; render(); var s = document.getElementById('tcg-co'); if (s) s.focus(); } });
  new MutationObserver(render).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
  render();
})();
