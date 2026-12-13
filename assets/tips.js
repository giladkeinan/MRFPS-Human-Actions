// Tooltip for term links (same look as the MRFPS model site).
(function () {
  var T = window.HA_TERMS || {};
  var tip = document.getElementById('tip');
  if (!tip) return;
  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function show(a) {
    var c = T[a.getAttribute('data-c')];
    if (!c) return;
    tip.innerHTML = '<b><span class="kind">' + esc(c.k) + '</span>' + esc(c.n) + '</b>' + esc(c.s || '') +
      '<small>' + (c.x ? 'לחיצה מובילה להגדרה במפתח המושגים של MRFPS' : 'לחיצה מובילה לפרק במסמך הזה') + '</small>';
    tip.hidden = false;
    var r = a.getBoundingClientRect();
    var w = Math.min(380, window.innerWidth - 20);
    tip.style.maxWidth = w + 'px';
    tip.style.left = Math.max(10, Math.min(window.innerWidth - w - 10, r.right - w)) + 'px';
    var top = r.bottom + 8;
    tip.style.top = top + 'px';
    var th = tip.offsetHeight;
    if (top + th > window.innerHeight - 10) tip.style.top = Math.max(10, r.top - th - 8) + 'px';
  }
  function hide() { tip.hidden = true; }
  function term(ev) { return ev.target.closest && ev.target.closest('a.term[data-c]'); }
  document.addEventListener('mouseover', function (ev) { var a = term(ev); if (a) show(a); });
  document.addEventListener('mouseout', function (ev) { if (term(ev)) hide(); });
  document.addEventListener('focusin', function (ev) { var a = term(ev); if (a) show(a); else hide(); });
  document.addEventListener('focusout', hide);
  window.addEventListener('scroll', hide, { passive: true });
})();
