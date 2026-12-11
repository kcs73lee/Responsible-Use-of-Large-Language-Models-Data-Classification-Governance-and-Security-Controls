// ## Book behavior: theme, text size, contents panel and offline search.
// ## Theme and text size travel in the page links (?theme=dark&fs=1.1) so they carry from page to page even when the
// ## browser blocks storage for local files. They are also kept in localStorage and window.name as a backup.
(function () {
  var root = document.documentElement;
  var $ = function (id) { return document.getElementById(id); };
  var prefs = window.__bookPrefs || {};

  // ## True when the page is currently shown in the dark theme.
  function isDark() { return root.getAttribute('data-theme') === 'dark'; }

  // ## Apply the saved choices to the page.
  function apply() {
    if (prefs.theme) root.setAttribute('data-theme', prefs.theme);
    if (prefs.scale) root.style.setProperty('--scale', prefs.scale);
    $('theme').setAttribute('aria-pressed', isDark() ? 'true' : 'false');
  }

  // ## Remember the choices in storage and in the window name (some browsers drop one or the other).
  function save() {
    var text = JSON.stringify(prefs);
    try { localStorage.setItem('book-prefs', text); } catch (e) {}
    window.name = window.name.replace(/book-prefs=[^;]*;?/, '') + 'book-prefs=' + text + ';';
  }

  // ## Put the current choices into every link to another book page, so the next page opens the same way.
  function decorate(scope) {
    if (!prefs.theme && !prefs.scale) return;
    var q = [];
    if (prefs.theme) q.push('theme=' + prefs.theme);
    if (prefs.scale) q.push('fs=' + prefs.scale);
    var links = (scope || document).querySelectorAll('a[href]');
    for (var i = 0; i < links.length; i++) {
      var href = links[i].getAttribute('href');
      if (!/^[^:#?]+\.html(\?[^#]*)?(#.*)?$/.test(href)) continue;
      var hash = href.indexOf('#') >= 0 ? href.slice(href.indexOf('#')) : '';
      var path = href.replace(/[?#].*$/, '');
      links[i].setAttribute('href', path + '?' + q.join('&') + hash);
    }
    try { history.replaceState(null, '', location.pathname + '?' + q.join('&') + location.hash); } catch (e) {}
  }

  apply();
  if (prefs.theme || prefs.scale) { save(); decorate(); }

  // ## Switch between light and dark on every page.
  $('theme').addEventListener('click', function () {
    prefs.theme = isDark() ? 'light' : 'dark';
    apply(); save(); decorate();
  });

  // ## Make text larger or smaller within sensible limits (a multiple of the browser's own text size).
  function setScale(delta) {
    var cur = parseFloat(prefs.scale || getComputedStyle(root).getPropertyValue('--scale')) || 1;
    prefs.scale = Math.round(Math.max(0.8, Math.min(1.6, cur + delta)) * 100) / 100;
    apply(); save(); decorate();
  }
  $('font-up').addEventListener('click', function () { setScale(0.1); });
  $('font-down').addEventListener('click', function () { setScale(-0.1); });

  // ## Show or hide the contents panel. On small screens it slides over the page.
  var toggle = $('toggle-side');
  // ## True on narrow screens, where the contents panel slides over the page.
  function small() { return window.matchMedia('(max-width: 900px)').matches; }
  // ## Keep the contents button's expanded or collapsed state in step with the panel.
  function syncToggle() {
    var open = small() ? document.body.classList.contains('sideopen') : !document.body.classList.contains('nosidebar');
    toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  toggle.addEventListener('click', function () {
    document.body.classList.toggle(small() ? 'sideopen' : 'nosidebar');
    syncToggle();
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && small() && document.body.classList.contains('sideopen')) {
      document.body.classList.remove('sideopen'); syncToggle(); toggle.focus();
    }
  });
  window.matchMedia('(max-width: 900px)').addEventListener('change', syncToggle);
  syncToggle();

  // ## Keep the current chapter in view inside the contents panel.
  var active = document.querySelector('.sidebar li.chapter.active');
  if (active) $('sidebar').scrollTop = Math.max(0, active.offsetTop - 70);

  // ## Search: every typed word must appear in the section; title matches rank higher.
  var box = $('search'), out = $('results'), status = $('search-status');
  // ## Escape text so search results cannot inject markup.
  function esc(s) { return s.replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }
  // ## Run the search for what is typed, show up to 12 ranked results and announce the count to screen readers.
  function run() {
    var q = box.value.trim().toLowerCase();
    if (q.length < 2) { out.hidden = true; status.textContent = ''; return; }
    var words = q.split(/\s+/);
    var hits = [];
    (window.SEARCH_INDEX || []).forEach(function (d) {
      var t = d.t.toLowerCase(), x = d.x.toLowerCase(), score = 0;
      for (var i = 0; i < words.length; i++) {
        var inT = t.indexOf(words[i]) >= 0, inX = x.indexOf(words[i]) >= 0;
        if (!inT && !inX) return;
        score += (inT ? 5 : 0) + (inX ? 1 : 0);
      }
      var pos = x.indexOf(words[0]), start = Math.max(0, pos - 50);
      hits.push({ d: d, score: score, snip: pos >= 0 ? (start ? '...' : '') + d.x.substr(start, 150) + '...' : '' });
    });
    hits.sort(function (a, b) { return b.score - a.score; });
    out.innerHTML = hits.length ? hits.slice(0, 12).map(function (h) {
      return '<a href="' + h.d.u + '"><b>' + esc(h.d.t) + '</b><small>' + esc(h.d.c) + '</small>' +
        (h.snip ? '<p>' + esc(h.snip) + '</p>' : '') + '</a>';
    }).join('') : '<div class="none">No matches.</div>';
    out.hidden = false;
    decorate(out);
    status.textContent = hits.length ? Math.min(hits.length, 12) + ' of ' + hits.length + ' results shown' : 'No results';
  }
  box.addEventListener('input', run);
  box.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { box.value = ''; out.hidden = true; status.textContent = ''; }
    if (e.key === 'ArrowDown') { var first = out.querySelector('a'); if (first) { e.preventDefault(); first.focus(); } }
  });
  out.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') { out.hidden = true; box.focus(); }
  });
  document.addEventListener('click', function (e) { if (!out.contains(e.target) && e.target !== box) out.hidden = true; });
})();
