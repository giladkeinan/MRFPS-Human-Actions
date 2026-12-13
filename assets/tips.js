// Tooltip for term links (same look as the MRFPS model site), with buttons to the
// extended definition, the template and the data entity's fields in the ontology app.
// The tooltip stays open while the pointer is over it, so its buttons can be clicked.
// On touch screens the first tap on a term opens the tooltip; a second tap follows the link.
(function () {
  var T = window.HA_TERMS || {};
  var tip = document.getElementById('tip');
  if (!tip) return;
  var cur = null, timer = null, touch = false;
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function btn(href, label, title, cls) {
    return '<a href="' + esc(href) + '"' + (href.charAt(0) === '#' ? '' : ' target="_blank" rel="noopener"') +
      (cls ? ' class="' + cls + '"' : '') + ' title="' + esc(title) + '">' + esc(label) + '</a>';
  }
  function show(a) {
    var c = T[a.getAttribute('data-c')];
    if (!c) return;
    clearTimeout(timer);
    cur = a;
    var b = [];
    if (touch) b.push(btn(a.getAttribute('href'), c.x ? 'להגדרה ↗' : 'לפרק במסמך', c.n));
    if (c.d) b.push(btn(c.d, 'הגדרה מורחבת ↗', c.n + ' – ההגדרה המורחבת באתר מושגי השלד והנתונים של MRFPS'));
    if (c.t) b.push(btn(c.t[0], 'תבנית ↗', c.t[1]));
    if (c.e) b.push(btn(c.e[0], 'מבנה/שדות ישות המידע ↗',
      'ישות ' + c.e[1] + ' (' + c.e[2] + '): ' + c.e[3] + ' שדות, ומי קורא וכותב אותה (מפת הכלים)', 'ent'));
    tip.innerHTML = '<b><span class="kind">' + esc(c.k) + '</span>' + esc(c.n) + '</b>' + esc(c.s || '') +
      (b.length ? '<div class="btns">' + b.join('') + '</div>' : '') +
      (touch ? '' : '<small>' + (c.x ? 'לחיצה על המושג מובילה להגדרה במפתח המושגים של MRFPS' : 'לחיצה על המושג מובילה לפרק במסמך הזה') + '</small>');
    tip.hidden = false;
    var r = a.getBoundingClientRect();
    var w = Math.min(380, window.innerWidth - 20);
    tip.style.maxWidth = w + 'px';
    tip.style.left = Math.max(10, Math.min(window.innerWidth - w - 10, r.right - w)) + 'px';
    var top = r.bottom + 6;
    tip.style.top = top + 'px';
    var th = tip.offsetHeight;
    if (top + th > window.innerHeight - 10) tip.style.top = Math.max(10, r.top - th - 6) + 'px';
  }
  function hide() { clearTimeout(timer); tip.hidden = true; cur = null; }
  function later() { clearTimeout(timer); timer = setTimeout(hide, 350); }
  function term(t) { return t && t.closest && t.closest('a.term[data-c]'); }

  document.addEventListener('pointerdown', function (ev) { touch = ev.pointerType === 'touch' || ev.pointerType === 'pen'; }, true);
  document.addEventListener('mouseover', function (ev) {
    if (touch) return;
    var a = term(ev.target);
    if (a) { if (a !== cur) show(a); else clearTimeout(timer); }
    else if (tip.contains(ev.target)) clearTimeout(timer);
  });
  document.addEventListener('mouseout', function (ev) {
    if (touch) return;
    if (term(ev.target) || tip.contains(ev.target)) {
      var to = ev.relatedTarget;
      if (to && (tip.contains(to) || term(to) === cur)) return;
      later();
    }
  });
  document.addEventListener('click', function (ev) {
    var a = term(ev.target);
    if (a && touch && a !== cur) { ev.preventDefault(); show(a); return; }
    if (!a && !tip.contains(ev.target)) hide();
  });
  document.addEventListener('focusin', function (ev) {
    var a = term(ev.target);
    if (a) show(a); else if (!tip.contains(ev.target)) hide();
  });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') hide(); });
  window.addEventListener('scroll', function () { if (!touch) hide(); }, { passive: true });
  window.addEventListener('resize', hide);
})();
