/* =====================================================================
   effects.js — small interactions that invite exploring the site.
   Load after script.js with `defer`. Everything is progressive:
   without JS (or with reduced motion) the site works and reads the same.

   1. Command palette   press "/" or Ctrl/⌘+K (or click the "Jump to" pill)
   2. Explorable charts  hover / drag on .mini[data-explore] charts
   3. Career chart       hover a bar to focus it, click to jump to the role
   4. Scroll reveals     sections ease in as they enter the screen
   5. Count-up numbers   headline stats count up when first seen
   6. Line charts draw   chart lines draw themselves when first seen
   7. Decoding headline  the highlighted word in the hero "decodes"
   8. Window spotlight   soft light follows the cursor on case cards
   9. Reading progress   thin bar on case-study pages
   ===================================================================== */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia && matchMedia('(pointer: fine)').matches;
  var inProjects = /\/projects\//.test(location.pathname);
  var base = inProjects ? '../' : '';
  function es() { return root.lang === 'es'; }
  function t(en, sp) { return es() ? sp : en; }
  function $(s, c) { return (c || document).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); }
  var IO = 'IntersectionObserver' in window;

  /* ---------- 1. Command palette ---------- */
  var cmds = [
    { en: 'Case study: Client Growth & Retention (trading)', es: 'Caso: Crecimiento y retención de clientes (trading)', href: base + 'projects/trading-client-growth.html', k: 'trading broker dashboard model' },
    { en: 'Case study: Client Retention (insurance)', es: 'Caso: Retención de clientes (seguros)', href: base + 'projects/insurance-retention.html', k: 'insurance seguros renewal' },
    { en: 'Case study: Customer Intelligence (retail)', es: 'Caso: Inteligencia de clientes (retail)', href: base + 'projects/customer-intelligence.html', k: 'customer cltv segmentation retail' },
    { en: 'All case studies', es: 'Todos los casos', href: base + 'index.html#work', k: 'work projects' },
    { en: 'How I work', es: 'Cómo trabajo', href: base + 'index.html#about', k: 'about' },
    { en: 'Experience', es: 'Experiencia', href: base + 'index.html#experience', k: 'ig group cv career' },
    { en: 'Download CV (PDF)', es: 'Descargar CV (PDF)', run: function () { var a = document.createElement('a'); a.href = base + 'cv/Gonzalo-Jimenez-Sauri-CV-' + (es() ? 'ES' : 'EN') + '.pdf'; a.download = ''; document.body.appendChild(a); a.click(); a.remove(); }, k: 'resume pdf' },
    { en: 'Download plain CV (ATS-friendly)', es: 'Descargar CV sencillo (para ATS)', run: function () { var a = document.createElement('a'); a.href = base + 'cv/Gonzalo-Jimenez-Sauri-CV-' + (es() ? 'ES' : 'EN') + '-ATS.pdf'; a.download = ''; document.body.appendChild(a); a.click(); a.remove(); }, k: 'resume pdf ats plain' },
    { en: 'Email Gonzalo', es: 'Escribir a Gonzalo', href: 'mailto:gonzajimenezsauri@gmail.com', k: 'contact mail' },
    { en: 'LinkedIn', es: 'LinkedIn', href: 'https://www.linkedin.com/in/gonzalojimenezsauri', ext: true, k: 'social' },
    { en: 'GitHub', es: 'GitHub', href: 'https://github.com/gonzalojimenezs', ext: true, k: 'code repo' },
    { en: 'Toggle light / dark', es: 'Cambiar claro / oscuro', run: function () { var b = $('[data-theme-toggle]'); if (b) b.click(); }, k: 'theme mode tokyo night' },
    { en: 'Ver en español', es: 'View in English', run: function () { var b = $('[data-lang-toggle]'); if (b) b.click(); }, k: 'language idioma english spanish' }
  ];
  if ($('#data')) cmds.splice(3, 0, { en: 'Download this case study\'s data (CSV)', es: 'Descargar los datos de este caso (CSV)', href: '#data', k: 'csv download synthetic' });

  var pal, input, list, sel = 0, shown = [], lastFocus;
  function buildPalette() {
    pal = document.createElement('div');
    pal.className = 'palette';
    pal.hidden = true;
    pal.innerHTML = '<div class="palette-box" role="dialog" aria-modal="true" aria-label="Jump to">' +
      '<div class="palette-in"><span class="palette-prompt" aria-hidden="true">›</span><input type="text" autocomplete="off" spellcheck="false" aria-controls="palette-list" aria-autocomplete="list"></div>' +
      '<ul id="palette-list" role="listbox"></ul><p class="palette-foot"></p></div>';
    document.body.appendChild(pal);
    input = $('input', pal); list = $('ul', pal);
    pal.addEventListener('mousedown', function (e) { if (e.target === pal) closePalette(); });
    input.addEventListener('input', function () { sel = 0; renderList(); });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { sel = Math.min(sel + 1, shown.length - 1); renderList(); e.preventDefault(); }
      else if (e.key === 'ArrowUp') { sel = Math.max(sel - 1, 0); renderList(); e.preventDefault(); }
      else if (e.key === 'Enter') { if (shown[sel]) runCmd(shown[sel]); e.preventDefault(); }
      else if (e.key === 'Escape') { closePalette(); }
      else if (e.key === 'Tab') { e.preventDefault(); }
    });
    list.addEventListener('click', function (e) { var li = e.target.closest('li'); if (li) runCmd(shown[+li.dataset.i]); });
    list.addEventListener('mousemove', function (e) { var li = e.target.closest('li'); if (li && +li.dataset.i !== sel) { sel = +li.dataset.i; renderList(); } });
  }
  function renderList() {
    var q = input.value.trim().toLowerCase();
    shown = cmds.filter(function (c) { return !q || (c.en + ' ' + c.es + ' ' + c.k).toLowerCase().indexOf(q) > -1; });
    list.innerHTML = shown.map(function (c, i) {
      return '<li role="option" id="pal-' + i + '" data-i="' + i + '"' + (i === sel ? ' aria-selected="true" class="on"' : '') + '>' +
        '<span>' + (es() ? c.es : c.en) + '</span><kbd>' + (c.ext ? '↗' : c.run ? '⏎' : '→') + '</kbd></li>';
    }).join('') || '<li class="empty">' + t('Nothing matches. Try “data” or “CV”.', 'Sin resultados. Prueba “datos” o “CV”.') + '</li>';
    input.setAttribute('aria-activedescendant', shown.length ? 'pal-' + sel : '');
  }
  function openPalette() {
    if (!pal) buildPalette();
    lastFocus = document.activeElement;
    input.placeholder = t('Jump to a case study, the CV, the data…', 'Ir a un caso, al CV, a los datos…');
    $('.palette-foot', pal).innerHTML = t('<kbd>↑</kbd><kbd>↓</kbd> move · <kbd>⏎</kbd> open · <kbd>esc</kbd> close', '<kbd>↑</kbd><kbd>↓</kbd> mover · <kbd>⏎</kbd> abrir · <kbd>esc</kbd> cerrar');
    input.value = ''; sel = 0; renderList();
    pal.hidden = false; root.classList.add('palette-open');
    requestAnimationFrame(function () { pal.classList.add('show'); input.focus(); });
  }
  function closePalette() {
    if (!pal || pal.hidden) return;
    pal.classList.remove('show'); pal.hidden = true; root.classList.remove('palette-open');
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function runCmd(c) {
    closePalette();
    if (c.run) return c.run();
    if (c.ext) return window.open(c.href, '_blank', 'noopener');
    location.href = c.href;
  }
  document.addEventListener('keydown', function (e) {
    var tag = (e.target.tagName || '').toLowerCase();
    var typing = tag === 'input' || tag === 'textarea' || tag === 'select' || e.target.isContentEditable;
    if ((e.key === 'k' || e.key === 'K') && (e.metaKey || e.ctrlKey)) { e.preventDefault(); pal && !pal.hidden ? closePalette() : openPalette(); }
    else if (e.key === '/' && !typing) { e.preventDefault(); openPalette(); }
  });
  // visible entry point in the top bar
  var toggles = $('.topbar .toggles');
  if (toggles) {
    var pill = document.createElement('button');
    pill.type = 'button'; pill.className = 'toggle jump-pill';
    pill.innerHTML = '<span class="jump-label" data-i18n-fx></span><kbd>/</kbd>';
    pill.addEventListener('click', openPalette);
    toggles.insertBefore(pill, toggles.firstChild);
  }
  function relabel() {
    $$('.jump-label').forEach(function (s) { s.textContent = finePointer ? t('Jump to', 'Ir a') : t('Menu', 'Menú'); });
    $$('.jump-pill').forEach(function (b) { b.setAttribute('aria-label', t('Open quick navigation (press /)', 'Abrir navegación rápida (pulsa /)')); });
    $$('.explore-hint').forEach(function (h) { h.textContent = finePointer ? t('↔ hover the chart to explore', '↔ pasa el ratón por el gráfico') : t('↔ drag across the chart', '↔ desliza sobre el gráfico'); });
    $$('.kbd-hint').forEach(function (h) { h.innerHTML = t('Press <kbd>/</kbd> to jump anywhere', 'Pulsa <kbd>/</kbd> para ir a cualquier parte'); });
  }
  // hint under the hero details (keyboard users only)
  var heroSide = $('.hero-side');
  if (heroSide && finePointer) { var hint = document.createElement('p'); hint.className = 'kbd-hint'; heroSide.appendChild(hint); }

  /* ---------- 2. Explorable mini charts ---------- */
  var NS = 'http://www.w3.org/2000/svg';
  function pts(path) {
    var nums = (path.getAttribute('d').match(/-?\d+(\.\d+)?/g) || []).map(Number), out = [];
    for (var i = 0; i + 1 < nums.length; i += 2) out.push([nums[i], nums[i + 1]]);
    // keep the curve itself (drop the closing corners of an area path)
    return out;
  }
  function yAt(p, x) {
    for (var i = 1; i < p.length; i++) {
      if (p[i][0] >= x) { var a = p[i - 1], b = p[i], f = b[0] === a[0] ? 0 : (x - a[0]) / (b[0] - a[0]); return a[1] + f * (b[1] - a[1]); }
    }
    return p[p.length - 1][1];
  }
  function el(name, attrs, parent) { var n = document.createElementNS(NS, name); for (var k in attrs) n.setAttribute(k, attrs[k]); parent.appendChild(n); return n; }
  $$('.mini[data-explore]').forEach(function (svg) {
    var W = 400, H = 200;
    var s1 = $('.ln.s1', svg), s2 = $('.ln.s2', svg);
    if (!s1) return;
    var p1 = pts(s1), p2 = s2 ? pts(s2) : null;
    var g = el('g', { 'class': 'explore', 'aria-hidden': 'true' }, svg);
    var vline = el('line', { 'class': 'x-line', y1: 0, y2: H }, g);
    var d2 = p2 ? el('circle', { 'class': 'x-dot s2', r: 4.5 }, g) : null;
    var d1 = el('circle', { 'class': 'x-dot s1', r: 5 }, g);
    var box = el('g', { 'class': 'x-box' }, g);
    var bg = el('rect', { rx: 5, ry: 5, height: p2 ? 44 : 28 }, box);
    var tx1 = el('text', { x: 10, y: 18 }, box);
    var tx2 = p2 ? el('text', { x: 10, y: 36, 'class': 'two' }, box) : null;
    var wrap = document.createElement('div'); wrap.className = 'mini-wrap';
    svg.parentNode.insertBefore(wrap, svg); wrap.appendChild(svg);
    var hint = document.createElement('p'); hint.className = 'explore-hint'; wrap.appendChild(hint);
    function pct(v) { return Math.round(v) + '%'; }
    function show(clientX) {
      var r = svg.getBoundingClientRect(), vb = svg.viewBox.baseVal;
      var x = vb.x + (clientX - r.left) / r.width * vb.width;
      x = Math.max(4, Math.min(W, x));
      var y1 = yAt(p1, x), y2 = p2 ? yAt(p2, x) : 0;
      vline.setAttribute('x1', x); vline.setAttribute('x2', x);
      d1.setAttribute('cx', x); d1.setAttribute('cy', y1);
      if (d2) { d2.setAttribute('cx', x); d2.setAttribute('cy', y2); }
      var xs = pct(x / W * 100), ys1 = pct((H - y1) / H * 100), ys2 = pct((H - y2) / H * 100);
      var tpl1 = svg.getAttribute(es() ? 'data-tpl-es' : 'data-tpl-en') || '{x} → {y}';
      var tpl2 = svg.getAttribute(es() ? 'data-tpl2-es' : 'data-tpl2-en') || '';
      tx1.textContent = tpl1.replace('{x}', xs).replace('{y}', ys1);
      if (tx2) tx2.textContent = tpl2.replace('{x}', xs).replace('{y}', ys2);
      var w = Math.max(tx1.getComputedTextLength(), tx2 ? tx2.getComputedTextLength() : 0) + 20;
      bg.setAttribute('width', w);
      // readout sits in the empty lower-right corner (curves run above the diagonal)
      var bx = W - w - 4, by = H - (p2 ? 54 : 38);
      box.setAttribute('transform', 'translate(' + bx + ',' + by + ')');
      g.classList.add('on'); svg.classList.add('exploring');
    }
    function hide() { g.classList.remove('on'); svg.classList.remove('exploring'); }
    svg.addEventListener('pointermove', function (e) { show(e.clientX); });
    svg.addEventListener('pointerdown', function (e) { show(e.clientX); });
    svg.addEventListener('pointerleave', hide);
    svg.style.touchAction = 'pan-y';
  });

  /* ---------- 3. Career chart: focus a bar, click to jump ---------- */
  var chart = $('.career-chart');
  if (chart) {
    $$('.cc-work .seg[data-job]', chart).forEach(function (seg) {
      seg.addEventListener('mouseenter', function () { chart.classList.add('focusing'); seg.classList.add('focus'); });
      seg.addEventListener('mouseleave', function () { chart.classList.remove('focusing'); seg.classList.remove('focus'); });
      seg.addEventListener('click', function () {
        var job = document.getElementById(seg.getAttribute('data-job'));
        if (!job) return;
        job.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
        job.classList.remove('flash'); void job.offsetWidth; job.classList.add('flash');
      });
    });
  }

  /* ---------- 9. Reading progress (case studies) ---------- */
  if ($('.project-hero')) {
    var bar = document.createElement('div'); bar.className = 'read-progress'; bar.setAttribute('aria-hidden', 'true');
    document.body.appendChild(bar);
    var ticking = false;
    function upd() { var h = document.documentElement.scrollHeight - innerHeight; bar.style.transform = 'scaleX(' + (h > 0 ? Math.min(1, scrollY / h) : 0) + ')'; ticking = false; }
    addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  }

  relabel();
  // script.js swaps text on language change; refresh our labels after it
  $$('[data-lang-toggle]').forEach(function (b) { b.addEventListener('click', function () { setTimeout(relabel, 0); }); });

  if (reduce) return;   /* ---- everything below is motion ---- */
  root.classList.add('fx');

  /* ---------- 8. Spotlight on case windows ---------- */
  if (finePointer) {
    $$('.case').forEach(function (c) {
      var w = $('.window', c); if (!w) return;
      c.addEventListener('pointermove', function (e) {
        var r = w.getBoundingClientRect();
        w.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        w.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });
  }

  /* ---------- 7. Decoding headline word ---------- */
  var glyphs = '0123456789%.,+−×';
  function decode(node) {
    if (!node || node.dataset.busy) return;
    var final = node.textContent, n = final.length, frame = 0, total = 18;
    node.dataset.busy = '1';
    node.style.minWidth = node.getBoundingClientRect().width + 'px';
    (function step() {
      frame++;
      var settled = Math.floor(frame / total * n);
      var s = '';
      for (var i = 0; i < n; i++) s += i < settled || final[i] === ' ' ? final[i] : glyphs[(Math.random() * glyphs.length) | 0];
      node.textContent = s;
      if (frame < total) setTimeout(step, 45); else { node.textContent = final; delete node.dataset.busy; node.style.minWidth = ''; }
    })();
  }
  var h1 = $('.hero h1');
  if (h1) {
    setTimeout(function () { decode($('.sel', h1)); }, 500);
    h1.addEventListener('mouseover', function (e) { if (e.target.classList && e.target.classList.contains('sel')) decode(e.target); });
  }

  if (!IO) return;

  /* ---------- 4. Scroll reveals ---------- */
  var revealSel = '.career, .section-head, .case, .rules li, .toolbox, .job, .contact, .project-body .brief-content > section, .ci-fig, .data-dl .dl-card';
  var rio = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); rio.unobserve(en.target); } });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
  $$(revealSel).forEach(function (n, i) {
    var r = n.getBoundingClientRect();
    if (r.top < innerHeight * 0.92) return;           // already on screen: leave it alone
    n.classList.add('rv');
    var sib = n.parentNode ? Array.prototype.indexOf.call(n.parentNode.children, n) : 0;
    if (n.matches('.rules li, .job')) n.style.transitionDelay = Math.min(sib, 4) * 70 + 'ms';
    rio.observe(n);
  });

  /* ---------- 5. Count-up numbers ---------- */
  function countUp(node) {
    var txt = node.textContent.trim();
    var m = txt.match(/^([^\d]*?)(\d[\d.,]*)(.*)$/);
    if (!m) return;
    var raw = m[2], sepThousands = /\d[.,]\d{3}(\D|$)/.test(raw) && !/[.,]\d{1,2}$/.test(raw);
    var decMatch = raw.match(/[.,](\d{1,2})$/);
    var dec = !sepThousands && decMatch ? decMatch[1].length : 0;
    var decSep = dec ? raw[raw.length - dec - 1] : '.';
    var thouSep = sepThousands ? raw.replace(/\d/g, '')[0] : '';
    var target = parseFloat(raw.replace(sepThousands ? /[.,]/g : /,/g, '').replace(decSep, '.'));
    if (!isFinite(target)) return;
    var start = performance.now(), dur = 1100;
    function fmt(v) {
      var s = v.toFixed(dec);
      var parts = s.split('.');
      if (thouSep) parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, thouSep);
      return parts.join(decSep);
    }
    (function tick(now) {
      var p = Math.min(1, (now - start) / dur), e = 1 - Math.pow(1 - p, 3);
      node.textContent = m[1] + fmt(target * e) + m[3];
      if (p < 1) requestAnimationFrame(tick); else node.textContent = txt;
    })(start);
  }
  var cio = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) { if (en.isIntersecting) { countUp(en.target); cio.unobserve(en.target); } });
  }, { threshold: 0.6 });
  $$('.stat b, .ci-kpis b, [data-count]').forEach(function (n) { cio.observe(n); });

  /* ---------- 6. Lines draw themselves ---------- */
  var lio = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      $$('.ln:not(.dash), .ci-chart .line', en.target).forEach(function (p, i) {
        if (!p.getTotalLength) return;
        var L = p.getTotalLength();
        p.style.strokeDasharray = L; p.style.strokeDashoffset = L;
        p.getBoundingClientRect();
        p.style.transition = 'stroke-dashoffset 1.3s cubic-bezier(.3,.7,.2,1) ' + (i * 0.15) + 's';
        p.style.strokeDashoffset = 0;
        p.addEventListener('transitionend', function () { p.style.strokeDasharray = ''; p.style.transition = ''; }, { once: true });
      });
      lio.unobserve(en.target);
    });
  }, { threshold: 0.35 });
  $$('.mini, .ci-chart').forEach(function (s) { lio.observe(s); });
})();
