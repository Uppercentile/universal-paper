/* FAQ search, set like the Research page's: the first answers show right under the search as you type, and the list below
   filters with it. Weighted by where a word is found (question, then topic, then answer). A phrase in quotes is one term.
   A word no answer has is swapped for the nearest word one does have, and the page says so. Learn's longer answers are
   found too. The search is kept in the address (?q=), so a search can be shared. Enter goes to the list, the arrow keys
   move through the results, Escape clears, and the slash key comes back to the search.
   Needs window.FAQ_DATA, which the build writes into the page. */
(function () {
  var D = window.FAQ_DATA, q = document.getElementById('faqq'), st = document.getElementById('faqStatus'), quick = document.getElementById('fq-quick');
  var list = document.getElementById('faqList');
  if (!D || !q || !list) return;
  var all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var low = function (s) { return String(s || '').toLowerCase(); };
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;'); };
  var items = all('#faqList .qa'), groups = all('#faqList .faqg'), cats = all('#faqCats a');
  var E = D.faq.map(function (e) { return { k: 'faq', u: '#' + e.id, id: e.id, q: e.q, g: e.g, a: e.a }; })
    .concat((D.learn || []).map(function (e) { return { k: 'learn', u: e.u, q: e.q, g: e.g, a: e.a }; }));
  E.forEach(function (e) { e.f = [[8, low(e.q)], [4, low(e.g)], [2, low(e.a)]]; e.all = e.f.map(function (x) { return x[1]; }).join(' \n '); });
  var vocab = {};
  E.forEach(function (e) { (e.all.match(/[a-z][a-z0-9_:-]{3,}/g) || []).forEach(function (w) { vocab[w] = (vocab[w] || 0) + 1; }); });
  var words = Object.keys(vocab), FAQN = D.faq.length, QUICK = 6;

  function terms(s) {
    var out = [], m, re = /"([^"]+)"|(\S+)/g;
    while ((m = re.exec(low(s)))) { var t = (m[1] || m[2]).replace(/^"|"$/g, '').trim(); if (t) out.push(t); }
    return out;
  }
  function dist(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var p2 = null, p = [], c, i, j;
    for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++) {
      c = [i]; var best = c[0];
      for (j = 1; j <= b.length; j++) {
        c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) c[j] = Math.min(c[j], p2[j - 2] + 1);
        if (c[j] < best) best = c[j];
      }
      if (best > max) return max + 1;
      p2 = p; p = c;
    }
    return p[b.length];
  }
  function repair(ts) {
    var fixed = [];
    var out = ts.map(function (t) {
      if (t.length < 4 || / /.test(t) || E.some(function (e) { return e.all.indexOf(t) >= 0; })) return t;  // short terms are never swapped
      var max = t.length >= 8 ? 2 : 1, best = null, bd = max + 1;
      words.forEach(function (w) { var d = dist(t, w, max); if (d < bd || (d === bd && best && vocab[w] > vocab[best])) { bd = d; best = w; } });
      if (best && bd <= max) { fixed.push([t, best]); return best; }
      return t;
    });
    return { terms: out, fixed: fixed };
  }
  // A term under four letters (AI, MCP, EDI) is found only as a whole word, so "ai" does not match "said".
  function word(text, t) {
    var i = -1;
    while ((i = text.indexOf(t, i + 1)) >= 0) if (!/[a-z0-9]/.test(text[i - 1] || '') && !/[a-z0-9]/.test(text[i + t.length] || '')) return i;
    return -1;
  }
  function score(e, ts) {
    var s = 0;
    for (var i = 0; i < ts.length; i++) {
      var t = ts[i], best = 0;
      for (var k = 0; k < e.f.length; k++) {
        var at = t.length < 4 ? word(e.f[k][1], t) : e.f[k][1].indexOf(t);
        if (at >= 0) { var w = e.f[k][0] + (at === 0 || /[\s|("]/.test(e.f[k][1][at - 1]) ? 1 : 0); if (w > best) best = w; }
      }
      if (!best) return 0;
      s += best;
    }
    return s;
  }
  function marked(text, ts) {
    var l = low(text), r = [];
    ts.forEach(function (t) { var i = -1; while ((i = l.indexOf(t, i + 1)) >= 0) if (t.length > 3 || (!/[a-z0-9]/.test(l[i - 1] || '') && !/[a-z0-9]/.test(l[i + t.length] || ''))) r.push([i, i + t.length]); });
    r.sort(function (a, b) { return a[0] - b[0]; });
    var m = [], out = '', at = 0;
    r.forEach(function (x) { if (m.length && x[0] <= m[m.length - 1][1]) m[m.length - 1][1] = Math.max(m[m.length - 1][1], x[1]); else m.push(x); });
    m.forEach(function (x) { out += esc(text.slice(at, x[0])) + '<mark>' + esc(text.slice(x[0], x[1])) + '</mark>'; at = x[1]; });
    return out + esc(text.slice(at));
  }
  function snippet(e, ts) {  // the part of the answer where the first term is found
    var l = low(e.a), at = -1;
    ts.some(function (t) { at = t.length < 4 ? word(l, t) : l.indexOf(t); return at >= 0; });
    if (at < 0) return esc(e.a.slice(0, 150)) + (e.a.length > 150 ? '\u2026' : '');  // the match is in the question: show how the answer starts
    var from = Math.max(0, l.lastIndexOf(' ', Math.max(0, at - 50)) + 1);
    return (from ? '…' : '') + marked(e.a.slice(from, from + 170), ts) + (from + 170 < e.a.length ? '…' : '');
  }

  var cur = { terms: [], fixed: [] }, hits = [], open = false, text = '';
  function run() {
    text = q.value.trim();
    cur = text ? repair(terms(text)) : { terms: [], fixed: [] };
    hits = [];
    if (cur.terms.length) E.forEach(function (e) { var s = score(e, cur.terms); if (s) hits.push({ e: e, s: s }); });
    hits.sort(function (a, b) { return b.s - a.s || (a.e.k === 'faq' ? 0 : 1) - (b.e.k === 'faq' ? 0 : 1); });
    // The list below: the answers that match, opened, in the page's order.
    var on = {}, n = 0;
    hits.forEach(function (h) { if (h.e.k === 'faq') on[h.e.id] = 1; });
    items.forEach(function (d) {
      var hit = !text || !!on[d.id];
      d.classList.toggle('hide', !hit); if (hit) n++;
      if (text && hit) d.open = true;
    });
    groups.forEach(function (g) { g.hidden = !g.querySelector('.qa:not(.hide)'); });
    cats.forEach(function (a) { var g = document.getElementById(a.getAttribute('href').slice(1)); a.classList.toggle('empty', !!text && !!g && g.hidden); });
    st.textContent = text ? (n ? n + ' of ' + FAQN + ' answers match' + (cur.fixed.length ? ' ' + cur.fixed.map(function (x) { return '“' + x[1] + '”'; }).join(', ') : '') + '.' : hits.length ? 'No FAQ answer matches. ' + hits.length + (hits.length === 1 ? ' longer answer in Learn does' : ' longer answers in Learn do') + ', under the search.' : 'No answers match. Try a shorter word, or the search in the header.') : '';
    try { history.replaceState(null, '', location.href.replace(/[?#].*$/, '') + (text ? '?q=' + encodeURIComponent(text) : '') + location.hash); } catch (e) {}
    draw();
  }
  function draw() {
    if (!quick) return;
    var on = open && !!text;
    quick.hidden = !on; q.setAttribute('aria-expanded', on);
    if (!on) return;
    var nf = hits.filter(function (h) { return h.e.k === 'faq'; }).length, nl = hits.length - nf, ts = cur.terms;
    var h = '<p class="fq-quick-h"><b>' + nf + '</b> ' + (nf === 1 ? 'answer' : 'answers') + (nl ? ' and <b>' + nl + '</b> in Learn' : '') + ' for <b>' + esc(text) + '</b></p>';
    if (cur.fixed.length) h += '<p class="fq-quick-fix">' + cur.fixed.map(function (x) { return 'No answer has <b>' + esc(x[0]) + '</b>. Showing <b>' + esc(x[1]) + '</b>.'; }).join(' ') + '</p>';
    if (hits.length) {
      h += '<ol>' + hits.slice(0, QUICK).map(function (x) {
        var e = x.e;
        return '<li><a href="' + esc(e.u) + '"' + (e.k === 'faq' ? ' data-open="' + esc(e.id) + '"' : '') + '><b>' + marked(e.q, ts) + '</b><span' + (e.k === 'learn' ? ' class="lrn">Learn' : '>' + esc(e.g)) + '</span>'
          + '<small>' + snippet(e, ts) + '</small></a></li>';
      }).join('') + '</ol>';
      if (nf) h += '<button type="button" class="fq-quick-all">' + (nf > 1 ? 'See all ' + nf + ' answers below' : 'See it below') + '<kbd>Enter</kbd></button>';
    } else h += '<p class="fq-quick-none">Nothing matches. Try a word such as Mandate, EDI or license.</p>';
    quick.innerHTML = h;
  }
  function toList() {
    open = false; draw();
    var f = list.querySelector('.qa:not(.hide)') || list;
    f.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' });
  }

  var ask = q.closest('.fq-ask');
  // Typing brings the search up under the header when its first answers would fall below the screen.
  var head = document.querySelector('header.hx');
  function lift() {
    var r = ask.getBoundingClientRect(), top = head ? Math.max(0, head.getBoundingClientRect().bottom) : 0;
    if (r.bottom + 380 > innerHeight && r.top > top + 16) window.scrollTo({ top: window.pageYOffset + r.top - top - 16, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  q.addEventListener('input', function () { open = true; run(); if (text) lift(); });
  q.addEventListener('focus', function () { open = true; draw(); });
  q.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && q.value) { e.preventDefault(); q.value = ''; run(); }
    if (e.key === 'Enter') { e.preventDefault(); if (text) toList(); }
  });
  if (quick) {
    ask.addEventListener('focusout', function (e) { if (!ask.contains(e.relatedTarget)) { open = false; draw(); } });
    quick.addEventListener('mousedown', function (e) { if (!e.target.closest('a, button')) e.preventDefault(); });
    quick.addEventListener('click', function (e) {
      if (e.target.closest('.fq-quick-all')) { toList(); return; }
      var a = e.target.closest('a[data-open]');
      if (a) { var d = document.getElementById(a.dataset.open); if (d) d.open = true; open = false; draw(); }
    });
    ask.addEventListener('keydown', function (e) {
      var ls = all('a, .fq-quick-all', quick), i = ls.indexOf(document.activeElement);
      if (e.key === 'Escape' && !quick.hidden && i >= 0) { e.preventDefault(); q.focus(); return; }
      if (quick.hidden || (e.key !== 'ArrowDown' && e.key !== 'ArrowUp')) return;
      e.preventDefault(); e.stopPropagation();
      if (e.key === 'ArrowUp' && i <= 0) q.focus(); else (ls[i + (e.key === 'ArrowDown' ? 1 : -1)] || ls[ls.length - 1]).focus();
    }, true);
  }
  // Shortcuts put their word in the search; popular questions open their answer.
  all('.fq-try [data-q]').forEach(function (b) { b.addEventListener('click', function () { q.value = b.dataset.q; open = true; run(); q.focus(); }); });
  all('.fq-topics a[data-open]').forEach(function (a) { a.addEventListener('click', function () { var d = document.getElementById(a.dataset.open); if (d) d.open = true; }); });
  document.addEventListener('keydown', function (e) {
    var t = e.target.tagName;
    if (e.key === '/' && !e.metaKey && !e.ctrlKey && t !== 'INPUT' && t !== 'TEXTAREA' && t !== 'SELECT') { e.preventDefault(); q.focus(); }
  });
  // A shared search (?q=) is applied as the page opens; an answer's own link (#id) opens that answer.
  try { var p = new URLSearchParams(location.search).get('q'); if (p) { q.value = p.slice(0, 80); open = true; run(); } } catch (e) {}
  var o = function () { var h = decodeURIComponent(location.hash.slice(1)), d = h && document.getElementById(h); if (d && d.tagName === 'DETAILS') d.open = true; };
  o(); addEventListener('hashchange', o);
})();
