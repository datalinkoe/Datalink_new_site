/* Datalink: διακόπτης εμφάνισης («Aa»), καρτέλες στην αρχική, εποχικά θέματα. Οδηγός: THEMES.md */
(function () {
  var d = document.documentElement, c = window.DL_LOOK || { t: [], L: {}, C: {}, S: [] };
  var l = document.querySelector('.look'), meta = document.querySelector('meta[name=theme-color]');
  var K = 'dl-look';
  function load() { try { return JSON.parse(localStorage.getItem(K) || '{}') || {}; } catch (e) { return {}; } }
  function save(o) { try { var s = load(); for (var k in o) s[k] = o[k]; localStorage.setItem(K, JSON.stringify(s)); } catch (e) {} }

  /* ---------- Εποχικό: ποιο ισχύει τώρα (το έχει ήδη βάλει το script του <head>) ---------- */
  function today() { var n = new Date(), p = function (x) { return (x < 10 ? '0' : '') + x; }; return n.getFullYear() + '-' + p(n.getMonth() + 1) + '-' + p(n.getDate()); }
  var forced = (location.search.match(/[?&]season=([a-z0-9-]+)/) || [])[1];
  var running = c.S.filter(function (x) { return forced ? forced === x[0] : (today() >= x[1] && today() <= x[2]); }).map(function (x) { return x[0]; })[0];
  function syncSeason() {
    var on = d.getAttribute('data-season');
    document.querySelectorAll('[data-season-bar]').forEach(function (b) { b.hidden = b.getAttribute('data-season-bar') !== on; });
    document.querySelectorAll('[data-season-opt]').forEach(function (o) {
      var id = o.getAttribute('data-season-opt'); o.hidden = id !== running; o.querySelector('input').checked = id === on;
    });
  }

  /* ---------- Καρτέλες (tabs) στην αρχική, για θέματα με layout "tabs" ---------- */
  var main = document.querySelector('main[data-page="home"]'), bar = null, panels = [];
  function label(el) {
    var e = el.querySelector('.eyebrow'); if (!e) return '';
    return e.textContent.split('·')[0].trim();
  }
  function show(i, focus) {
    panels.forEach(function (p, j) {
      p.el.hidden = j !== i; p.tab.setAttribute('aria-selected', j === i); p.tab.tabIndex = j === i ? 0 : -1;
    });
    if (focus) panels[i].tab.focus();
  }
  function buildTabs() {
    if (!main || bar) return;
    var hero = main.querySelector('.hero');
    var cand = Array.prototype.filter.call(main.children, function (el) { return el !== hero && label(el); });
    if (cand.length < 3) return;
    bar = document.createElement('div'); bar.className = 'tabbar';
    var wrap = document.createElement('div'); wrap.className = 'wrap'; wrap.setAttribute('role', 'tablist');
    wrap.setAttribute('aria-label', d.lang === 'en' ? 'Sections' : 'Ενότητες'); bar.appendChild(wrap);
    cand.forEach(function (el, i) {
      if (!el.id) el.id = 'enotita-' + (i + 1);
      var b = document.createElement('button'); b.type = 'button'; b.className = 'tab'; b.setAttribute('role', 'tab');
      b.id = 'tab-' + el.id; b.setAttribute('aria-controls', el.id); b.textContent = label(el);
      el.setAttribute('role', 'tabpanel'); el.setAttribute('aria-labelledby', b.id); el.classList.add('tabpanel');
      b.addEventListener('click', function () { show(i); history.replaceState(null, '', '#' + el.id); });
      wrap.appendChild(b); panels.push({ el: el, tab: b });
    });
    wrap.addEventListener('keydown', function (e) {
      var i = panels.findIndex(function (p) { return p.tab === document.activeElement; }); if (i < 0) return;
      var n = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: panels.length - 1 }[e.key];
      if (n === undefined) return; e.preventDefault(); show((n + panels.length) % panels.length, true);
    });
    cand[0].parentNode.insertBefore(bar, cand[0]);
    openFromHash();
  }
  function openFromHash() {
    if (!bar) return;
    var h = location.hash.slice(1), i = 0;
    if (h) panels.forEach(function (p, j) { if (p.el.id === h || p.el.querySelector('[id="' + h + '"]')) i = j; });
    show(i);
  }
  function dropTabs() {
    if (!bar) return;
    panels.forEach(function (p) { p.el.hidden = false; p.el.removeAttribute('role'); p.el.removeAttribute('aria-labelledby'); p.el.classList.remove('tabpanel'); });
    bar.remove(); bar = null; panels = [];
  }
  function syncLayout() { if (d.getAttribute('data-layout') === 'tabs') buildTabs(); else dropTabs(); }
  window.addEventListener('hashchange', openFromHash);

  /* ---------- Διακόπτης ---------- */
  function sync() {
    var t = d.getAttribute('data-theme'), z = d.getAttribute('data-density');
    d.setAttribute('data-layout', c.L[t] || 'page');
    if (l) l.querySelectorAll('input[type=radio]').forEach(function (i) { i.checked = (i.name === 'dl-t' ? t : z) === i.value; });
    if (meta && c.C[t]) meta.content = c.C[t];
    syncSeason(); syncLayout();
  }
  sync();
  if (!l) return;
  l.addEventListener('change', function (e) {
    var i = e.target;
    if (i.name === 'dl-s') {
      if (i.checked) d.setAttribute('data-season', i.value); else d.removeAttribute('data-season');
      save({ off: i.checked ? '' : i.value });
    } else {
      d.setAttribute(i.name === 'dl-t' ? 'data-theme' : 'data-density', i.value);
      save(i.name === 'dl-t' ? { t: i.value } : { d: i.value });
    }
    sync();
  });
  document.addEventListener('click', function (e) { if (l.open && !l.contains(e.target)) l.open = false; });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && l.open) { l.open = false; l.querySelector('summary').focus(); } });
})();
