/* Hero portrait: the real photo by default; hover plays the AI-styled versions, click/tap steps through them.
   Markup: figure[data-portrait] > .portrait-frame > img[data-file] (first one = real photo). */
(function () {
  var fig = document.querySelector('[data-portrait]');
  if (!fig) return;
  var imgs = Array.prototype.slice.call(fig.querySelectorAll('.portrait-frame img'));
  var file = fig.querySelector('.portrait-file');
  var hint = fig.querySelector('.portrait-hint');
  var count = fig.querySelector('.portrait-count');
  var root = document.documentElement;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia && matchMedia('(hover: hover) and (pointer: fine)').matches;
  var i = 0, timer = null, touched = false;

  function es() { return root.lang === 'es'; }
  function show(n) {
    i = (n + imgs.length) % imgs.length;
    imgs.forEach(function (im, k) { im.classList.toggle('on', k === i); });
    var im = imgs[i];
    if (file) file.textContent = im.getAttribute('data-file');
    if (count) count.textContent = (i + 1) + '/' + imgs.length;
    fig.classList.toggle('is-ai', i !== 0);
    setHint();
  }
  function setHint() {
    if (!hint) return;
    var im = imgs[i];
    if (i !== 0) { hint.textContent = '// ' + (es() ? im.getAttribute('data-es') : im.getAttribute('data-en')); return; }
    if (touched) { hint.textContent = es() ? '// el de verdad' : '// the real one'; return; }
    hint.textContent = fine && !still ? (es() ? '// pasa el ratón' : '// hover me') : (es() ? '// toca la foto' : '// tap me');
  }
  function play() {
    if (still || timer) return;
    touched = true;
    show(i === 0 ? 1 : i + 1 >= imgs.length ? 1 : i + 1);
    timer = setInterval(function () { show(i + 1 >= imgs.length ? 1 : i + 1); }, 1100);
  }
  function stop(reset) { clearInterval(timer); timer = null; if (reset) show(0); }

  if (fine) {
    fig.addEventListener('mouseenter', play);
    fig.addEventListener('mouseleave', function () { stop(true); });
  }
  fig.addEventListener('click', function () { touched = true; var was = !!timer; stop(false); show(i + 1); if (was) play(); });
  fig.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); touched = true; stop(false); show(i + 1); }
    if (e.key === 'Escape') { stop(true); }
  });
  new MutationObserver(setHint).observe(root, { attributes: true, attributeFilter: ['lang'] });
  show(0);
})();
