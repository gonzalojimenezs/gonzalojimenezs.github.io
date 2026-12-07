/* Interactive retention & distribution dashboard.
   Data: window.IR_DATA (aggregates written by analysis/analysis.py from the DuckDB model).
   All filtering happens in the browser. Colours come from CSS variables (Tokyo Night, light/dark),
   text follows the page language (EN/ES) and re-renders when the language toggle changes it. */
(function () {
  var D = window.IR_DATA, el = document.getElementById('ir-dash');
  if (!D || !el) return;
  var root = document.documentElement;
  var Y0 = 2022, YEARS = [2022, 2023, 2024, 2025];
  var MONTHS = { en: 'JFMAMJJASOND', es: 'EFMAMJJASOND' };

  var T = {
    en: {
      all: 'All', year: 'Year', product: 'Product', channel: 'Channel', region: 'Region', reset: 'Reset filters',
      motor: 'Motor', home: 'Home', life: 'Life',
      tied_agent: 'Tied agents', broker: 'Brokers', bancassurance: 'Bancassurance', direct_online: 'Direct online',
      Madrid: 'Madrid', Catalonia: 'Catalonia', Andalusia: 'Andalusia', Valencia: 'Valencia', North: 'North', Unknown: 'Unknown',
      k_inforce: 'Policies in force', k_inforce_s: 'at 31 Dec', k_gwp: 'Written premium', k_gwp_s: 'new + renewals',
      k_ret: 'Policy retention', k_ret_s: 'renewals kept', k_pret: 'Premium retention', k_pret_s: 'premium kept at renewal',
      k_new: 'New policies', k_new_s: 'new business', k_lr: 'Loss ratio', k_lr_s: 'claims paid ÷ earned premium',
      vs: 'vs', pts: 'pts', na: 'no prior year',
      c_prem: 'Written premium by month', c_prem_new: 'New business', c_prem_ren: 'Renewals',
      c_chan: 'Policy retention by channel', c_chan_n: 'Click a bar to filter',
      c_chg: 'Lapse rate by renewal price change', c_chg_x: 'Premium change offered at renewal',
      c_ten: 'Lapse rate by renewal number', c_ten_x: 'Renewal number', c_single: 'Single product', c_multi: '2+ products',
      t_title: 'Region scorecard', t_n: 'Click a row to filter',
      t_region: 'Region', t_inforce: 'In force', t_gwp: 'Written premium', t_ret: 'Retention', t_dret: 'Δ vs prior yr', t_lr: 'Loss ratio',
      ren: 'renewals', lapsed: 'lapsed', tip_ret: 'retained', ren_n: ['1st', '2nd', '3rd', '4th+'], ren_lbl: 'renewal',
      empty: 'Nothing here. Try loosening a filter or two', filtered: 'Filtered view', live: 'filters apply to every panel'
    },
    es: {
      all: 'Todos', year: 'Año', product: 'Producto', channel: 'Canal', region: 'Región', reset: 'Quitar filtros',
      motor: 'Auto', home: 'Hogar', life: 'Vida',
      tied_agent: 'Agentes', broker: 'Corredores', bancassurance: 'Bancaseguros', direct_online: 'Directo online',
      Madrid: 'Madrid', Catalonia: 'Cataluña', Andalusia: 'Andalucía', Valencia: 'Valencia', North: 'Norte', Unknown: 'Desconocida',
      k_inforce: 'Pólizas en vigor', k_inforce_s: 'a 31 dic', k_gwp: 'Prima emitida', k_gwp_s: 'nueva + renovaciones',
      k_ret: 'Retención de pólizas', k_ret_s: 'renovaciones mantenidas', k_pret: 'Retención de prima', k_pret_s: 'prima mantenida al renovar',
      k_new: 'Pólizas nuevas', k_new_s: 'nueva producción', k_lr: 'Siniestralidad', k_lr_s: 'siniestros pagados ÷ prima devengada',
      vs: 'vs', pts: 'pts', na: 'sin año anterior',
      c_prem: 'Prima emitida por mes', c_prem_new: 'Nueva producción', c_prem_ren: 'Renovaciones',
      c_chan: 'Retención de pólizas por canal', c_chan_n: 'Pulsa una barra para filtrar',
      c_chg: 'Tasa de baja según subida de precio', c_chg_x: 'Cambio de prima ofrecido al renovar',
      c_ten: 'Tasa de baja por número de renovación', c_ten_x: 'Número de renovación', c_single: 'Un producto', c_multi: '2+ productos',
      t_title: 'Resumen por región', t_n: 'Pulsa una fila para filtrar',
      t_region: 'Región', t_inforce: 'En vigor', t_gwp: 'Prima emitida', t_ret: 'Retención', t_dret: 'Δ vs año ant.', t_lr: 'Siniestr.',
      ren: 'renovaciones', lapsed: 'bajas', tip_ret: 'retenidas', ren_n: ['1ª', '2ª', '3ª', '4ª+'], ren_lbl: 'renovación',
      empty: 'Aquí no hay nada. Prueba a quitar algún filtro', filtered: 'Vista filtrada', live: 'los filtros se aplican a todos los paneles'
    }
  };
  var CHG = [['a_lt3', '<3%'], ['b_3_7', '3–7%'], ['c_7_12', '7–12%'], ['d_12_20', '12–20%'], ['e_20p', '20%+']];
  var S = { year: 2025, p: -1, c: -1, r: -1 };
  var lang = function () { return root.lang === 'es' ? 'es' : 'en'; };
  var t = function (k) { return T[lang()][k] !== undefined ? T[lang()][k] : k; };

  // ---------------------------------------------------------------- formatting
  function num(v, d) {
    var s = v.toFixed(d || 0), parts = s.split('.');
    var sep = lang() === 'es' ? '.' : ',', dec = lang() === 'es' ? ',' : '.';
    if (lang() === 'es' && parts[0].replace('-', '').length <= 4) sep = '';   // RAE: no separator below 10.000
    parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, sep);
    return parts.join(dec);
  }
  function eur(v) {
    var a = Math.abs(v), s;
    if (a >= 1e6) s = num(v / 1e6, 1) + (lang() === 'es' ? ' M€' : 'M');
    else if (a >= 1e3) s = num(v / 1e3, a >= 1e5 ? 0 : 1) + (lang() === 'es' ? ' mil €' : 'k');
    else s = num(v, 0) + (lang() === 'es' ? ' €' : '');
    return lang() === 'es' ? s : '€' + s;
  }
  function pct(v, d) { return num(v * 100, d === undefined ? 1 : d) + '%'; }
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); }

  // ---------------------------------------------------------------- data access
  var RC = D.renewals_cols, MC = D.monthly_cols;
  var ri = {}, mi = {};
  RC.forEach(function (c, i) { ri[c] = i; }); MC.forEach(function (c, i) { mi[c] = i; });
  function keep(row, idx, ignore) {
    return (S.p < 0 || row[idx.p] === S.p) && (S.c < 0 || ignore === 'c' || row[idx.c] === S.c) &&
           (S.r < 0 || ignore === 'r' || row[idx.r] === S.r);
  }
  function renew(year, dim, val, ignore, extra) {
    var o = { due: 0, lapsed: 0, prem_due: 0, prem_lapsed: 0 };
    D.renewals.forEach(function (x) {
      if (x[0] !== dim || (val !== null && x[1] !== val) || (year !== null && x[2] !== year) || !keep(x, ri, ignore)) return;
      if (extra && !extra(x)) return;
      o.due += x[6]; o.lapsed += x[7]; o.prem_due += x[8]; o.prem_lapsed += x[9];
    });
    return o;
  }
  function monthly(ignore, extra) {
    var out = [];
    for (var i = 0; i < 48; i++) out.push({ new: 0, new_prem: 0, ren_prem: 0, earned: 0, in_force: 0, claims_paid: 0 });
    D.monthly.forEach(function (x) {
      if (!keep(x, mi, ignore) || (extra && !extra(x))) return;
      var o = out[x[0]];
      o.new += x[mi.new]; o.new_prem += x[mi.new_prem]; o.ren_prem += x[mi.ren_prem];
      o.earned += x[mi.earned]; o.in_force += x[mi.in_force]; o.claims_paid += x[mi.claims_paid];
    });
    return out;
  }
  function yearSum(ms, y, k) { var s = 0; for (var i = (y - Y0) * 12; i < (y - Y0 + 1) * 12; i++) s += ms[i][k]; return s; }

  // ---------------------------------------------------------------- tooltip
  var tip = document.createElement('div'); tip.className = 'ir-tip'; tip.setAttribute('role', 'status');
  document.body.appendChild(tip);
  document.addEventListener('mousemove', function (e) {   // any [data-tip] on the page (dashboard + static figures)
    var h = e.target.closest('[data-tip]');
    if (!h) { tip.style.opacity = 0; return; }
    tip.innerHTML = h.getAttribute('data-tip');
    var x = e.clientX + 14, y = e.clientY + 14, w = tip.offsetWidth;
    if (x + w > window.innerWidth - 8) x = e.clientX - w - 14;
    tip.style.transform = 'translate(' + x + 'px,' + y + 'px)'; tip.style.opacity = 1;
  });
  document.addEventListener('scroll', function () { tip.style.opacity = 0; }, { passive: true });

  // ---------------------------------------------------------------- filters
  function chips(key, label, opts) {
    var h = '<div class="ir-filter"><span class="ir-flabel">' + label + '</span><div class="ir-chips" role="group" aria-label="' + esc(label) + '">';
    opts.forEach(function (o) {
      h += '<button type="button" data-f="' + key + '" data-v="' + o[0] + '" aria-pressed="' + (S[key] === o[0]) + '">' + o[1] + '</button>';
    });
    return h + '</div></div>';
  }
  function select(key, label, opts) {
    var h = '<label class="ir-filter"><span class="ir-flabel">' + label + '</span><select data-f="' + key + '">';
    opts.forEach(function (o) { h += '<option value="' + o[0] + '"' + (S[key] === o[0] ? ' selected' : '') + '>' + o[1] + '</option>'; });
    return h + '</select></label>';
  }
  function opts(dim) {
    return [[-1, t('all')]].concat(D.dims[dim].map(function (v, i) { return [i, t(v)]; }));
  }

  // ---------------------------------------------------------------- KPI tiles
  function kpis() {
    var y = S.year, ms = monthly(), cur = renew(y, 'all', 'all'), prev = y > Y0 ? renew(y - 1, 'all', 'all') : null;
    var inf = function (yy) { return ms[(yy - Y0) * 12 + 11].in_force; };
    var gwp = function (yy) { return yearSum(ms, yy, 'new_prem') + yearSum(ms, yy, 'ren_prem'); };
    var lr = function (yy) { var e = yearSum(ms, yy, 'earned'); return e ? yearSum(ms, yy, 'claims_paid') / e : 0; };
    var ret = function (o) { return o.due ? 1 - o.lapsed / o.due : 0; };
    var pret = function (o) { return o.prem_due ? 1 - o.prem_lapsed / o.prem_due : 0; };
    function delta(c, p, mode, goodUp) {
      if (p === null || p === undefined || !p) return '<small class="ir-d">' + t('na') + '</small>';
      var d = mode === 'pts' ? (c - p) * 100 : (c / p - 1) * 100;
      var good = goodUp ? d >= 0 : d <= 0;
      var s = (d >= 0 ? '+' : '−') + num(Math.abs(d), 1) + (mode === 'pts' ? ' ' + t('pts') : '%');
      return '<small class="ir-d ' + (good ? 'up' : 'down') + '"><i aria-hidden="true">' + (d >= 0 ? '▲' : '▼') + '</i> ' + s + ' ' + t('vs') + ' ' + (y - 1) + '</small>';
    }
    var P = prev !== null;
    var tiles = [
      ['k_inforce', num(inf(y)), delta(inf(y), P ? inf(y - 1) : null, '%', true)],
      ['k_gwp', eur(gwp(y)), delta(gwp(y), P ? gwp(y - 1) : null, '%', true)],
      ['k_new', num(yearSum(ms, y, 'new')), delta(yearSum(ms, y, 'new'), P ? yearSum(ms, y - 1, 'new') : null, '%', true)],
      ['k_ret', cur.due ? pct(ret(cur)) : '–', delta(ret(cur), P ? ret(prev) : null, 'pts', true)],
      ['k_pret', cur.due ? pct(pret(cur)) : '–', delta(pret(cur), P ? pret(prev) : null, 'pts', true)],
      ['k_lr', pct(lr(y), 0), delta(lr(y), P ? lr(y - 1) : null, 'pts', false)]
    ];
    return '<div class="ir-kpis">' + tiles.map(function (k) {
      return '<div class="ir-kpi"><span class="ir-kl">' + t(k[0]) + '</span><b>' + k[1] + '</b>' + k[2] + '<span class="ir-ks">' + t(k[0] + '_s') + '</span></div>';
    }).join('') + '</div>';
  }

  // ---------------------------------------------------------------- charts
  function svg(w, h, body, label) {
    return '<svg class="ir-svg" viewBox="0 0 ' + w + ' ' + h + '" role="img" aria-label="' + esc(label) + '">' + body + '</svg>';
  }
  function yTicks(max, sy, x1, x2, fmt) {   // 4 or 5 round steps, depending on the scale's first digit
    var m = max / Math.pow(10, Math.floor(Math.log10(max))), n = Math.abs(m - 2) < 1e-9 ? 4 : 5, g = '';
    for (var i = 0; i <= n; i++) {
      var v = max * i / n;
      g += '<line class="ir-grid" x1="' + x1 + '" x2="' + x2 + '" y1="' + sy(v) + '" y2="' + sy(v) + '"/>';
      g += '<text class="ir-ax" x="' + (x1 - 6) + '" y="' + (sy(v) + 3.5) + '" text-anchor="end">' + fmt(v) + '</text>';
    }
    return g;
  }
  function niceMax(v) { var p = Math.pow(10, Math.floor(Math.log10(v || 1))); var n = v / p; return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * p; }
  function barPath(x, y, w, h, r) {   // rounded top, square base
    r = Math.min(r, w / 2, h); if (h <= 0) return '';
    return 'M' + x + ',' + (y + h) + 'V' + (y + r) + 'Q' + x + ',' + y + ' ' + (x + r) + ',' + y + 'H' + (x + w - r) +
           'Q' + (x + w) + ',' + y + ' ' + (x + w) + ',' + (y + r) + 'V' + (y + h) + 'Z';
  }
  function hbarPath(x, y, w, h, r) {  // rounded right end
    r = Math.min(r, h / 2, w); if (w <= 0) return '';
    return 'M' + x + ',' + y + 'H' + (x + w - r) + 'Q' + (x + w) + ',' + y + ' ' + (x + w) + ',' + (y + r) + 'V' + (y + h - r) +
           'Q' + (x + w) + ',' + (y + h) + ' ' + (x + w - r) + ',' + (y + h) + 'H' + x + 'Z';
  }

  function chartPremium() {
    var ms = monthly(), W = 1060, H = 260, L = 70, B = 30, Tp = 12, R = 6;
    var pw = W - L - R, ph = H - Tp - B, max = 0;
    ms.forEach(function (m) { max = Math.max(max, m.new_prem + m.ren_prem); });
    max = niceMax(max);
    var sy = function (v) { return Tp + ph - v / max * ph; }, bw = pw / 48, g = '';
    g += yTicks(max, sy, L, W - R, eur);
    ms.forEach(function (m, k) {
      var yr = Y0 + Math.floor(k / 12), x = L + k * bw + 1, w = bw - 2, on = yr === S.year;
      var hn = m.new_prem / max * ph, hr = m.ren_prem / max * ph;
      var mon = MONTHS[lang()][k % 12];
      var tipx = '<b>' + mon + ' ' + yr + '</b><br><i class="sw s2"></i>' + t('c_prem_new') + ': ' + eur(m.new_prem) +
                 '<br><i class="sw s1"></i>' + t('c_prem_ren') + ': ' + eur(m.ren_prem);
      g += '<g class="ir-col' + (on ? ' on' : '') + '" data-tip="' + esc(tipx) + '">' +
           '<rect class="ir-hit" x="' + (L + k * bw) + '" y="' + Tp + '" width="' + bw + '" height="' + ph + '"/>' +
           (hr > 0 ? '<rect class="ir-s1" x="' + x + '" y="' + (sy(0) - hr) + '" width="' + w + '" height="' + Math.max(hr - 1, 0) + '"/>' : '') +
           '<path class="ir-s2" d="' + barPath(x, sy(0) - hr - hn, w, Math.max(hn - 1, 0), 2) + '"/></g>';
      if (k % 12 === 0) g += '<text class="ir-ax' + (on ? ' strong' : '') + '" x="' + (L + (k + 6) * bw) + '" y="' + (H - 10) + '" text-anchor="middle">' + yr + '</text>';
      if (k % 12 === 0 && k) g += '<line class="ir-sep" x1="' + (L + k * bw) + '" x2="' + (L + k * bw) + '" y1="' + Tp + '" y2="' + (sy(0) + 6) + '"/>';
    });
    g += '<line class="ir-base" x1="' + L + '" x2="' + (W - R) + '" y1="' + sy(0) + '" y2="' + sy(0) + '"/>';
    return legend([['s2', t('c_prem_new')], ['s1', t('c_prem_ren')]]) + svg(W, H, g, t('c_prem'));
  }
  function legend(items) {
    return '<div class="ir-legend">' + items.map(function (i) { return '<span><i class="sw ' + i[0] + '"></i>' + i[1] + '</span>'; }).join('') + '</div>';
  }

  function chartChannels() {
    var W = 520, rowh = 40, L = 110, Tp = 6, R = 56, H = Tp + rowh * 4 + 4, pw = W - L - R, g = '';
    var rows = D.dims.channel.map(function (c, i) {
      var o = renew(S.year, 'all', 'all', 'c', function (x) { return x[4] === i; });
      return { i: i, name: t(c), ret: o.due ? 1 - o.lapsed / o.due : 0, o: o };
    });
    var lo = .5, sx = function (v) { return L + (v - lo) / (1 - lo) * pw; };
    [.5, .6, .7, .8, .9, 1].forEach(function (v) {
      g += '<line class="ir-grid" x1="' + sx(v) + '" x2="' + sx(v) + '" y1="' + Tp + '" y2="' + (H - 4) + '"/>';
    });
    rows.forEach(function (r, k) {
      var y = Tp + k * rowh, on = S.c < 0 || S.c === r.i, w = Math.max(sx(r.ret) - L, 0);
      var tipx = '<b>' + r.name + ' · ' + S.year + '</b><br>' + num(r.o.due) + ' ' + t('ren') + ' · ' + num(r.o.lapsed) + ' ' + t('lapsed') +
                 '<br>' + t('k_ret') + ': ' + pct(r.ret) + '<br>' + t('k_pret') + ': ' + pct(r.o.prem_due ? 1 - r.o.prem_lapsed / r.o.prem_due : 0);
      g += '<g class="ir-click' + (on ? '' : ' dim') + '" data-chan="' + r.i + '" data-tip="' + esc(tipx) + '" tabindex="0" role="button" aria-pressed="' + (S.c === r.i) + '">' +
           '<rect class="ir-hit" x="0" y="' + y + '" width="' + W + '" height="' + rowh + '"/>' +
           '<text class="ir-lbl" x="' + (L - 10) + '" y="' + (y + rowh / 2 + 4) + '" text-anchor="end">' + r.name + '</text>' +
           '<path class="ir-s1" d="' + hbarPath(L, y + 10, w, rowh - 20, 4) + '"/>' +
           '<text class="ir-val" x="' + (L + w + 8) + '" y="' + (y + rowh / 2 + 4) + '">' + (r.o.due ? pct(r.ret) : '–') + '</text></g>';
    });
    g += '<text class="ir-ax" x="' + sx(.5) + '" y="' + (H + 10) + '" text-anchor="middle">50%</text><text class="ir-ax" x="' + sx(1) + '" y="' + (H + 10) + '" text-anchor="middle">100%</text>';
    return svg(W, H + 14, g, t('c_chan'));
  }

  function chartChange() {
    var W = 520, H = 240, L = 40, B = 40, Tp = 16, R = 6, pw = W - L - R, ph = H - Tp - B, g = '';
    var rows = CHG.map(function (c) { var o = renew(S.year, 'chg', c[0]); return { lbl: c[1], o: o, v: o.due ? o.lapsed / o.due : null }; });
    var max = niceMax(Math.max.apply(null, rows.map(function (r) { return r.v || 0; }).concat([.1])));
    var sy = function (v) { return Tp + ph - v / max * ph; }, bw = pw / rows.length;
    g += yTicks(max, sy, L, W - R, function (v) { return pct(v, 0); });
    rows.forEach(function (r, k) {
      var x = L + k * bw + bw * .22, w = bw * .56;
      var tipx = '<b>' + r.lbl + '</b><br>' + num(r.o.due) + ' ' + t('ren') + ' · ' + num(r.o.lapsed) + ' ' + t('lapsed') + (r.v !== null ? '<br>' + pct(r.v) : '');
      g += '<g data-tip="' + esc(tipx) + '"><rect class="ir-hit" x="' + (L + k * bw) + '" y="' + Tp + '" width="' + bw + '" height="' + ph + '"/>';
      if (r.v !== null) {
        g += '<path class="ir-s2" d="' + barPath(x, sy(r.v), w, sy(0) - sy(r.v), 4) + '"/>';
        g += '<text class="ir-val" x="' + (x + w / 2) + '" y="' + (sy(r.v) - 6) + '" text-anchor="middle">' + pct(r.v, 0) + '</text>';
      }
      g += '<text class="ir-ax" x="' + (x + w / 2) + '" y="' + (H - B + 16) + '" text-anchor="middle">' + r.lbl + '</text></g>';
    });
    g += '<line class="ir-base" x1="' + L + '" x2="' + (W - R) + '" y1="' + sy(0) + '" y2="' + sy(0) + '"/>';
    g += '<text class="ir-ax" x="' + (L + pw / 2) + '" y="' + (H - 4) + '" text-anchor="middle">' + t('c_chg_x') + '</text>';
    return svg(W, H, g, t('c_chg'));
  }

  function chartTenure() {
    var W = 520, H = 240, L = 40, B = 40, Tp = 16, R = 6, pw = W - L - R, ph = H - Tp - B, g = '';
    var groups = ['1', '2', '3', '4'].map(function (n, k) {
      return ['single', 'multi'].map(function (h) {
        var o = renew(S.year, 'tenure_holding', n + '_' + h);
        return { h: h, o: o, v: o.due >= 20 ? o.lapsed / o.due : null };   // hide rates on fewer than 20 renewals
      });
    });
    var mx = 0; groups.forEach(function (gg) { gg.forEach(function (r) { mx = Math.max(mx, r.v || 0); }); });
    var max = niceMax(Math.max(mx, .1)), sy = function (v) { return Tp + ph - v / max * ph; }, gw = pw / 4;
    g += yTicks(max, sy, L, W - R, function (v) { return pct(v, 0); });
    groups.forEach(function (gg, k) {
      var x0 = L + k * gw + gw * .16, w = gw * .32;
      gg.forEach(function (r, j) {
        var x = x0 + j * (w + 3), cls = r.h === 'single' ? 'ir-s2' : 'ir-s1';
        var tipx = '<b>' + T[lang()].ren_n[k] + ' ' + t('ren_lbl') + ' · ' + t(r.h === 'single' ? 'c_single' : 'c_multi') + '</b><br>' +
                   num(r.o.due) + ' ' + t('ren') + (r.v !== null ? '<br>' + pct(r.v) : '');
        g += '<g data-tip="' + esc(tipx) + '"><rect class="ir-hit" x="' + x + '" y="' + Tp + '" width="' + w + '" height="' + ph + '"/>';
        if (r.v !== null) {
          g += '<path class="' + cls + '" d="' + barPath(x, sy(r.v), w, sy(0) - sy(r.v), 4) + '"/>';
          g += '<text class="ir-val sm" x="' + (x + w / 2) + '" y="' + (sy(r.v) - 5) + '" text-anchor="middle">' + pct(r.v, 0) + '</text>';
        }
        g += '</g>';
      });
      g += '<text class="ir-ax" x="' + (x0 + w + 1.5) + '" y="' + (H - B + 16) + '" text-anchor="middle">' + T[lang()].ren_n[k] + '</text>';
    });
    g += '<line class="ir-base" x1="' + L + '" x2="' + (W - R) + '" y1="' + sy(0) + '" y2="' + sy(0) + '"/>';
    g += '<text class="ir-ax" x="' + (L + pw / 2) + '" y="' + (H - 4) + '" text-anchor="middle">' + t('c_ten_x') + '</text>';
    return legend([['s2', t('c_single')], ['s1', t('c_multi')]]) + svg(W, H, g, t('c_ten'));
  }

  function table() {
    var y = S.year, h = '<div class="ir-tablewrap"><table class="ir-table"><thead><tr><th>' + t('t_region') + '</th><th class="n">' + t('t_inforce') +
      '</th><th class="n">' + t('t_gwp') + '</th><th class="n">' + t('t_ret') + '</th><th class="n">' + t('t_dret') + '</th><th class="n">' + t('t_lr') + '</th></tr></thead><tbody>';
    D.dims.region.forEach(function (rg, i) {
      var f = function (x) { return x[3] === i; }, ff = function (x) { return x[5] === i; };
      var ms = monthly('r', f), cur = renew(y, 'all', 'all', 'r', ff), prev = y > Y0 ? renew(y - 1, 'all', 'all', 'r', ff) : null;
      var ret = cur.due ? 1 - cur.lapsed / cur.due : null, pr = prev && prev.due ? 1 - prev.lapsed / prev.due : null;
      var e = yearSum(ms, y, 'earned'), lr = e ? yearSum(ms, y, 'claims_paid') / e : null;
      var d = ret !== null && pr !== null ? (ret - pr) * 100 : null;
      var on = S.r === i, dim = S.r >= 0 && !on;
      h += '<tr class="' + (on ? 'on' : '') + (dim ? ' dim' : '') + '" data-reg="' + i + '" tabindex="0" aria-pressed="' + on + '"><td>' + t(rg) + '</td>' +
           '<td class="n">' + num(ms[(y - Y0) * 12 + 11].in_force) + '</td>' +
           '<td class="n">' + eur(yearSum(ms, y, 'new_prem') + yearSum(ms, y, 'ren_prem')) + '</td>' +
           '<td class="n">' + (ret !== null ? pct(ret) : '–') + '</td>' +
           '<td class="n ' + (d === null ? '' : d >= 0 ? 'up' : 'down') + '">' + (d === null ? '–' : (d >= 0 ? '▲ +' : '▼ −') + num(Math.abs(d), 1)) + '</td>' +
           '<td class="n">' + (lr !== null ? pct(lr, 0) : '–') + '</td></tr>';
    });
    return h + '</tbody></table></div>';
  }

  function panel(title, note, body, cls) {
    return '<section class="ir-panel ' + (cls || '') + '"><header><h4>' + title + '</h4>' + (note ? '<span>' + note + '</span>' : '') + '</header>' + body + '</section>';
  }

  // ---------------------------------------------------------------- render
  function render() {
    var filtered = S.p >= 0 || S.c >= 0 || S.r >= 0;
    var html =
      '<div class="ir-bar"><span class="ir-dots" aria-hidden="true"><i></i><i></i><i></i></span><span class="ir-path">retention_dashboard · ' +
      'synthetic_insurer.duckdb</span><span class="ir-live"><i></i>' + t('live') + '</span></div>' +
      '<div class="ir-filters">' +
        chips('year', t('year'), YEARS.map(function (y) { return [y, String(y)]; })) +
        chips('p', t('product'), opts('product')) +
        select('c', t('channel'), opts('channel')) +
        select('r', t('region'), opts('region')) +
        '<button type="button" class="ir-reset"' + (filtered ? '' : ' disabled') + '>' + t('reset') + '</button>' +
      '</div>' + kpis() +
      '<div class="ir-grid2">' +
        panel(t('c_prem'), '', chartPremium(), 'wide') +
        panel(t('c_chan'), t('c_chan_n'), chartChannels()) +
        panel(t('c_chg'), String(S.year), chartChange()) +
        panel(t('c_ten'), String(S.year), chartTenure()) +
        panel(t('t_title') + ' · ' + S.year, t('t_n'), table()) +
      '</div>';
    el.innerHTML = html;
  }

  el.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-f]');
    if (b) { S[b.dataset.f] = +b.dataset.v; return render(); }
    if (e.target.closest('.ir-reset')) { S.p = S.c = S.r = -1; return render(); }
    var ch = e.target.closest('[data-chan]');
    if (ch) { var i = +ch.dataset.chan; S.c = S.c === i ? -1 : i; return render(); }
    var rg = e.target.closest('[data-reg]');
    if (rg) { var j = +rg.dataset.reg; S.r = S.r === j ? -1 : j; return render(); }
  });
  el.addEventListener('keydown', function (e) {
    if ((e.key === 'Enter' || e.key === ' ') && e.target.closest('[data-chan],[data-reg]')) { e.preventDefault(); e.target.click ? e.target.dispatchEvent(new MouseEvent('click', { bubbles: true })) : 0; }
  });
  el.addEventListener('change', function (e) {
    var s = e.target.closest('select[data-f]');
    if (s) { S[s.dataset.f] = +s.value; render(); }
  });
  new MutationObserver(render).observe(root, { attributes: true, attributeFilter: ['lang'] });
  render();
})();
